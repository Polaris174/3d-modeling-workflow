"""Read-only Blender validation of the actual baked receiver and current GLB.
Run in background with --factory-startup --disable-autoexec. Writes fresh JSON only.
This verifies scope/mesh/UV association and sampled proximity, not visual fidelity or exact bake ray coverage.
"""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).parent))
import bake_normal
import bake_scope as bs


def import_normal_triangles(asset):
    """Fresh GLB import; only faces with a linked, nonzero normal-map image and UV."""
    if asset.suffix.lower()!='.glb':
        raise ValueError('portable bake validation currently supports GLB import only')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if 'FINISHED' not in bpy.ops.import_scene.gltf(filepath=str(asset)):
        raise ValueError('GLB import failed')
    image_cache={}; materials={}; maps={}; unknown=[]; disabled=set()
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH': continue
        mesh=ob.data;mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            poly=mesh.polygons[tri.polygon_index]
            index=poly.material_index
            if index>=len(mesh.materials):continue
            mat=mesh.materials[index]
            if not mat:continue
            if mat.name not in materials:
                bindings=[]
                if mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type!='NORMAL_MAP' or node.space!='TANGENT': continue
                        if not any(k.to_node.type=='BSDF_PRINCIPLED' and k.to_socket.name=='Normal' for k in node.outputs['Normal'].links):continue
                        links=node.inputs['Color'].links
                        if len(links)!=1 or links[0].from_node.type!='TEX_IMAGE':
                            unknown.append(f'{mat.name}: indirect normal source');continue
                        texture=links[0].from_node;img=texture.image
                        if not img or not img.packed_file:
                            unknown.append(f'{mat.name}: normal not packed');continue
                        if img.name not in image_cache:image_cache[img.name]=hashlib.sha256(bytes(img.packed_file.data)).hexdigest()
                        sha=image_cache[img.name]; strength=node.inputs['Strength']
                        if strength.is_linked:
                            unknown.append(f'{mat.name}: driven normal strength');continue
                        if strength.default_value<=0:
                            disabled.add(sha);continue
                        uvname=None; vlinks=texture.inputs['Vector'].links
                        if vlinks:
                            if len(vlinks)!=1 or vlinks[0].from_node.type!='UVMAP':
                                unknown.append(f'{mat.name}: transformed or non-UV normal coordinates');continue
                            uvname=vlinks[0].from_node.uv_map
                        if node.uv_map and uvname and node.uv_map!=uvname:
                            unknown.append(f'{mat.name}: map UV and tangent UV differ');continue
                        bindings.append((sha,uvname or node.uv_map or None, bool(uvname),bool(node.uv_map)))
                materials[mat.name]=bindings
            for sha,uvname,explicit_image,explicit_tangent in materials[mat.name]:
                active=next((x for x in mesh.uv_layers if x.active_render),None)
                uv=mesh.uv_layers.get(uvname) if uvname else active
                if not uv or (explicit_image!=explicit_tangent and active and active.name!=uv.name):
                    unknown.append(f'{mat.name}: unable to establish same image/tangent UV');continue
                corners=tuple(tuple(ob.matrix_world @ mesh.vertices[vi].co)+tuple(uv.data[li].uv) for vi,li in zip(tri.vertices,tri.loops))
                if not all(math.isfinite(x) for c in corners for x in c):
                    raise ValueError('nonfinite final mesh/normal UV coordinates')
                maps.setdefault(sha,[]).append(corners)
    return maps,sorted(set(unknown)),disabled


def source_receiver(root, receipt, *, legacy=False):
    """Measure actual named low in original bake input and verify stored fingerprints."""
    src=bs.checked_file(root,receipt['input'])
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
    scene=bpy.context.scene
    lowinfo=receipt['low']; ob=bpy.context.view_layer.objects.get(lowinfo['name'])
    if not ob or ob.type!='MESH' or ob.modifiers:
        raise ValueError('prepared receiver missing, not mesh or no longer modifier-free')
    uv=ob.data.uv_layers.get(lowinfo['uv_name'])
    if not uv:raise ValueError('prepared receiver UV missing')
    mesh=ob.data;mesh.calc_loop_triangles()
    if len(mesh.loop_triangles)!=lowinfo['evaluated_triangles'] or any(len(p.vertices)!=3 for p in mesh.polygons):
        raise ValueError('prepared receiver triangle count/triangulation changed')
    # Use same evaluated snapshot semantics as bake helper. This is read-only in memory.
    snap=bake_normal.snapshot(ob,bpy.context.evaluated_depsgraph_get(),'D13_validation_receiver')
    if bake_normal.fingerprint(snap.data,snap.matrix_world)!=lowinfo.get('geometry_sha256'):
        raise ValueError('prepared receiver geometry fingerprint differs from receipt')
    uv_hash,_,_ = bake_normal.uv_snapshot(snap.data,lowinfo['uv_name'])
    if uv_hash!=lowinfo.get('uv_sha256'):
        raise ValueError('prepared receiver UV fingerprint differs from receipt')
    uv=snap.data.uv_layers.get(lowinfo['uv_name']);mesh=snap.data
    corners=[tuple(tuple(snap.matrix_world @ mesh.vertices[vi].co)+tuple(uv.data[li].uv) for vi,li in zip(t.vertices,t.loops)) for t in mesh.loop_triangles]
    if not all(math.isfinite(x) for t in corners for c in t for x in c):raise ValueError('nonfinite prepared receiver geometry')
    return corners


def uv_samples(triangles, limit=12000):
    # Representative deterministic interior sample points, not exact coverage measure.
    step=max(1,math.ceil(len(triangles)*4/limit))
    for tri in triangles[::step]:
        for weights in ((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
            yield Vector(tuple(sum(w*c[d] for w,c in zip(weights,tri)) for d in (3,4))+(0.0,))


def match_uv_coverage(low, final):
    if not final:raise ValueError('no final triangles assigned the actual normal map')
    if len(final)>500000:raise ValueError('UV validation adapter limit exceeded (500k bound triangles); use a verified alternative')
    vs=[Vector((c[3],c[4],0)) for t in final for c in t]
    polys=[(i,i+1,i+2) for i in range(0,len(vs),3)]
    tree=BVHTree.FromPolygons(vs,polys,all_triangles=True)
    count=covered=0;worst=0.0
    for p in uv_samples(low):
        q,n,i,d=tree.find_nearest(p);count+=1
        if d is not None:
            worst=max(worst,d)
            if d<=2e-5:covered+=1
    return {'status':'PASS' if count and covered==count else 'FAIL','kind':'sampled_receiver_uv_coverage','uv_samples':count,'uv_samples_covered':covered,'max_sample_uv_distance':worst,'uv_tolerance':2e-5,'spatial_correspondence':'NOT REQUESTED','scope':'receiver UV coverage on final faces using exact baked normal image; samples only, not full area, visual or physical correspondence'}


def geometric_tolerance(low):
    ext=max(max(c[d] for t in low for c in t)-min(c[d] for t in low for c in t) for d in range(3))
    absolute=max(abs(c[d]) for t in low for c in t for d in range(3))
    return max(1e-8,ext*1e-6,absolute*2e-7)


def match_world_triangles(low,final):
    """Triangle-corner multiset subset: order/split-independent, positions and actual UV."""
    tol=geometric_tolerance(low);uvtol=2e-5
    def cell(t):return tuple(math.floor(sum(c[d] for c in t)/(3*tol)) for d in range(3))
    grid={}
    for i,tri in enumerate(final):grid.setdefault(cell(tri),[]).append(i)
    used=set();count=0
    for tri in low:
        a=cell(tri); found=None
        for offset in itertools.product((-1,0,1),repeat=3):
            dst=tuple(p+q for p,q in zip(a,offset))
            for i in grid.get(dst,()):
                if i in used:continue
                t=final[i]
                if any(all(all(abs(c[d]-f[d])<=(tol if d<3 else uvtol) for d in range(5)) for c,f in zip(tri,perm)) for perm in itertools.permutations(t)):
                    found=i;break
            if found is not None:break
        if found is not None:used.add(found);count+=1
    return {'matched_low_triangles':count,'expected_low_triangles':len(low),'position_tolerance_world':tol,'uv_tolerance':uvtol}


def source_proximity(receipt,low,maxdist):
    """Sample receiver points in world coordinates against named evaluated high surfaces."""
    # Bound memory; for larger source provide a separately verified adapter, not false PASS.
    if receipt['high']['evaluated_triangles']>1500000:
        raise ValueError('spatial source exceeds 1.5M triangle diagnostic cap; correspondence remains NOT RUN')
    dg=bpy.context.evaluated_depsgraph_get();trees=[]
    for h in receipt['high']['objects']:
        ob=bpy.context.view_layer.objects.get(h['name'])
        if not ob or ob.type!='MESH':raise ValueError('named high source missing')
        snap=bake_normal.snapshot(ob,dg,'D13_validation_source')
        mesh=snap.data;mesh.calc_loop_triangles()
        if len(mesh.loop_triangles)!=h['evaluated_triangles'] or bake_normal.fingerprint(mesh,snap.matrix_world)!=h['geometry_sha256']:
            raise ValueError('actual evaluated high fingerprint differs from receipt')
        verts=[snap.matrix_world @ v.co for v in mesh.vertices]
        polys=[tuple(t.vertices) for t in mesh.loop_triangles]
        trees.append(BVHTree.FromPolygons(verts,polys,all_triangles=True))
    if not trees:raise ValueError('no high surfaces to test')
    count=close=0;maxobserved=0.0;missing=0
    step=max(1,math.ceil(len(low)*4/12000))
    for tri in low[::step]:
        for weights in ((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
            p=Vector(tuple(sum(w*c[d] for w,c in zip(weights,tri)) for d in range(3)))
            ds=[tree.find_nearest(p)[3] for tree in trees];ds=[d for d in ds if d is not None and math.isfinite(d)];count+=1
            if not ds:missing+=1;continue
            d=min(ds);maxobserved=max(maxobserved,d)
            if d<=maxdist:close+=1
    return {'source_samples':count,'source_samples_within_locked_distance':close,'source_samples_missing':missing,'max_source_distance_observed':maxobserved,'max_source_distance_locked':maxdist,'source_scope':'sampled nearest high surface proximity, not bake-ray hit coverage or fidelity'}


def inspect_region(root,rec,region,normal_triangles,unknown,disabled):
    """Can also be called read-only for a legacy diagnostic; no contract PASS inferred."""
    ident=region['id'];scope=region['scope'];sha=rec['normal']['sha256']
    row={'id':ident,'scope':scope,'source_sha256':rec['input']['sha256'],'normal_sha256':sha}
    try:
        bs.checked_file(root,rec['normal'])
        final=normal_triangles.get(sha,[])
        bind={'status':'PASS' if final else 'NOT RUN','normal_sha256':sha,'triangles_with_map':len(final),'scope':'actual imported faces with used material normal map and its UV layer','unsupported_bindings':unknown}
        row['export_binding']=bind
        if not final:
            if sha in disabled:row.update(bs.result('FAIL','normal map assigned but strength disabled on export'));bind['status']='FAIL'
            else:row.update(bs.result('NOT RUN','cannot establish normal map assignment and UV on actual final triangles'))
            return row
        low=source_receiver(root,rec)
        if scope=='surface_relief':
            corr=match_uv_coverage(low,final)
        else:
            corr={'kind':'world_triangle_uv_multiset_and_source_proximity',**match_world_triangles(low,final)}
            if corr['matched_low_triangles']!=corr['expected_low_triangles']:
                corr['status']='FAIL';corr['source_proximity']='NOT RUN'
                row['correspondence']=corr
                row.update(bs.result('FAIL','prepared receiver world positions/UV triangles are not the matching final normal-bearing mesh; spatial claim rejected'))
                return row
            corr.update(source_proximity(rec,low,region['max_source_distance']))
            corr['status']='PASS' if corr['source_samples'] and corr['source_samples']==corr['source_samples_within_locked_distance'] else 'FAIL'
        row['correspondence']=corr
        row.update(bs.result(corr['status'],'scoped measured correspondence; no claim of source fidelity or visual truth' if corr['status']=='PASS' else 'scoped correspondence mismatch'))
    except (OSError,ValueError,TypeError,AttributeError,KeyError,ArithmeticError,RuntimeError) as exc:
        row.update(bs.result('NOT RUN',f'correspondence unavailable: {exc}'))
    return row


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',required=True,type=Path);p.add_argument('--review',help='Relative review JSON; optional while measuring, required for final PASS')
    p.add_argument('--output',required=True,help='Fresh relative bake_validation path locked in contract')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=a.root.resolve(strict=True)
    lock=bs.read(bs.inside(root,'.3d-delivery-lock.json'));contract_path=bs.inside(root,lock['contract_path']);contract=bs.read(contract_path)
    if bs.digest(contract_path)!=lock.get('contract_sha256') or contract!=lock.get('contract'):raise ValueError('contract changed after lock')
    regions=bs.by_id(bs.validate_contract_scope(root,contract)['regions'])
    if not regions:raise ValueError('no locked bake regions')
    asset=bs.inside(root,contract['asset']);manifest,receipts=bs.read_receipts(root,contract['evidence']['bake_receipt'])
    if set(receipts)!=set(regions):raise ValueError('receipt region set differs from lock')
    out=(root/a.output).resolve()
    if out!=(root/contract['evidence']['bake_validation']).resolve() or not out.is_relative_to(root) or out.exists():raise ValueError('output must be fresh locked validation path inside root')
    binding={'artifact_sha256':bs.digest(asset),'contract_sha256':lock['contract_sha256'],'receipt_manifest_sha256':bs.digest(manifest)}
    maps,unknown,disabled=import_normal_triangles(asset)
    rows=[]
    for ident,region in regions.items():
        path,rec=receipts[ident]
        if rec.get('transfer_scope')!=region['scope']:
            row={'id':ident,'scope':region['scope'],'source_sha256':rec['input']['sha256'],'normal_sha256':rec['normal']['sha256'],**bs.result('FAIL','receipt scope differs from locked region')}
        else:row=inspect_region(root,rec,region,maps,unknown,disabled)
        row['receipt_sha256']=bs.digest(path);rows.append(row)
    state='FAIL' if any(r['status']=='FAIL' for r in rows) else 'NOT RUN' if any(r['status']!='PASS' for r in rows) else 'PASS'
    report={'schema':1,'generator':bs.GENERATOR,**binding,'status':state,'regions':rows,'scope':'Blender actual exported map association, matched receiver geometry/UV or sampled UV coverage, sampled high-source proximity; not visual/target runtime certification'}
    if a.review:
        review=bs.inside(root,a.review); report['review']={'path':review.relative_to(root).as_posix(),'sha256':bs.digest(review)}
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2,ensure_ascii=False)
    print(json.dumps({'status':state,'regions':[{'id':r['id'],'status':r['status'],'reason':r['reason']} for r in rows]},ensure_ascii=False))


if __name__=='__main__':main()
