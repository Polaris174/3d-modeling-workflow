"""Read-only Blender scene audit for .blend, .glb, .gltf; no save/export.
Call via trusted local Blender with --factory-startup --disable-autoexec.
Usage: blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python blender_mesh_audit.py --
       --input model.glb --output audit.json --texture-width 4096 --texture-height 4096 --uv-grid 128
UV coverage is an optional bounded cell-center sample, not proof of overlap or packing.
Explicit texture dimensions enable bounded local UV stretch measurements on evaluated triangles.
"""
import argparse
import hashlib
import heapq
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import sys
import time

import bpy

EPS_UV = 1e-12
EPS_WORLD = 1e-14


def name_only(s):
    # Blender names are usually labels, but do not disclose embedded path-like labels.
    s = str(s)
    if s.startswith(('/', '\\')) or (len(s) > 2 and s[1] == ':' and s[2] in '/\\'):
        return s.replace('\\', '/').rstrip('/').split('/')[-1]
    return s


def file_sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def material_key(mat):
    return mat.as_pointer() if mat else None


class UVSampler:
    """Coarse strict-interior occupancy in unit UV square, grouped by material.
       Samples active-render UV (or active fallback), not shader UV mappings.
       Skips outside-tile triangles; bounded cells, time, material grids.
    """
    def __init__(self, grid, max_checks, seconds):
        self.grid = grid
        self.max_checks = max_checks
        self.seconds = seconds
        self.start = None
        self.checks = self.sampled = self.skipped_outside = self.skipped_zero = 0
        self.no_centers = 0
        self.reason = None
        self.groups = {}

    def mark(self, material, label, uv, zero, outside):
        if not self.grid or self.reason:
            return
        if self.start is None:
            self.start = time.monotonic()
        if time.monotonic() - self.start > self.seconds:
            self.reason = 'time_limit'
            return
        if zero:
            self.skipped_zero += 1
            return
        if outside:
            self.skipped_outside += 1
            return
        (ax, ay), (bx, by), (cx, cy) = uv
        g = self.grid
        x0 = max(0, math.ceil(min(ax, bx, cx) * g - 0.5))
        y0 = max(0, math.ceil(min(ay, by, cy) * g - 0.5))
        x1 = min(g - 1, math.floor(max(ax, bx, cx) * g - 0.5))
        y1 = min(g - 1, math.floor(max(ay, by, cy) * g - 0.5))
        if x1 < x0 or y1 < y0:
            self.sampled += 1
            self.no_centers += 1
            return
        n = (x1 - x0 + 1) * (y1 - y0 + 1)
        if self.checks + n > self.max_checks:
            self.reason = 'cell_check_limit'
            return
        if material not in self.groups:
            # Keep memory bounded even if every object has a different material.
            if len(self.groups) >= 128:
                self.reason = 'material_grid_limit'
                return
            self.groups[material] = (label, bytearray(g * g))
        cells = self.groups[material][1]
        den = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        hit = 0
        self.checks += n
        self.sampled += 1
        for y in range(y0, y1 + 1):
            py = (y + 0.5) / g - ay
            for x in range(x0, x1 + 1):
                px = (x + 0.5) / g - ax
                b = (px * (cy - ay) - py * (cx - ax)) / den
                c = ((bx - ax) * py - (by - ay) * px) / den
                a = 1.0 - b - c
                # Exclude exact edge hits so adjacent triangles do not look overlapping.
                if min(a, b, c) > 1e-9:
                    i = y * g + x
                    cells[i] = min(2, cells[i] + 1)
                    hit += 1
        self.no_centers += int(not hit)

    def report(self):
        return {
            'status': 'NOT REQUESTED' if not self.grid else ('PARTIAL' if self.reason else 'SAMPLED'),
            'grid': self.grid, 'max_cell_checks': self.max_checks, 'max_seconds': self.seconds,
            'cell_checks': self.checks, 'sampled_triangles': self.sampled,
            'skipped_outside_unit_square': self.skipped_outside, 'skipped_zero_area': self.skipped_zero,
            'sampled_triangles_without_interior_center': self.no_centers, 'stop_reason': self.reason,
            'groups': [{'material': label, 'occupied_cells': cells.count(1) + cells.count(2),
                        'multiply_covered_cells': cells.count(2),
                        'occupied_fraction': round((cells.count(1) + cells.count(2)) / len(cells), 6)}
                       for label, cells in self.groups.values()],
            'scope': 'Approximate only: strict interior cell centers in active-render/active UV, same material ID across evaluated mesh objects. Intentional overlap, mirrored UV, tiled/UDIM, alternative shader UV, tiny triangles and excluded instances can change interpretation. No pass/fail.'}



def triangle_uv_stretch(points, uv, width, height):
    """Local 3D tangent -> UV pixel-space Jacobian, independent of global scale.

    Return (singular ratio, max angle error degrees, pixel area/world area,
    maximum/minimum directional pixel density, signed UV orientation).
    Degenerate/invalid triangles are excluded by caller.
    """
    a,b,c=points
    ab=[b[i]-a[i] for i in range(3)]
    ac=[c[i]-a[i] for i in range(3)]
    length=math.hypot(*ab)
    cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0])
    height3=math.hypot(*cross)/length if length else 0.0
    if length <= 0 or height3 <= 0:
        return None
    x3=sum(ab[i]*ac[i] for i in range(3))/length
    u=((uv[1][0]-uv[0][0])*width,(uv[1][1]-uv[0][1])*height)
    v=((uv[2][0]-uv[0][0])*width,(uv[2][1]-uv[0][1])*height)
    j00,j10=u[0]/length,u[1]/length
    j01,j11=(v[0]-x3*j00)/height3,(v[1]-x3*j10)/height3
    # Scale the Jacobian first; hypot identity gives stable 2x2 SVD max.
    peak=max(abs(j00),abs(j01),abs(j10),abs(j11))
    if not math.isfinite(peak) or peak<=0:
        return None
    A,B,C,D=(j00/peak,j01/peak,j10/peak,j11/peak)
    det=A*D-B*C
    hi=(math.hypot(A+D,C-B)+math.hypot(A-D,C+B))*0.5
    lo=abs(det)/hi if hi else 0.0
    if lo<=0:
        return None
    def angles(x,y):
        # angles at A/B/C for triangle (0,0), x, y.
        def ang(p,q):
            return math.degrees(math.atan2(abs(p[0]*q[1]-p[1]*q[0]), p[0]*q[0]+p[1]*q[1]))
        return (ang(x,y),ang((-x[0],-x[1]),(y[0]-x[0],y[1]-x[1])),
                ang((-y[0],-y[1]),(x[0]-y[0],x[1]-y[1])))
    world_angles=angles((length,0.0),(x3,height3)); uv_angles=angles(u,v)
    result=(max(1.0,hi/lo),max(abs(x-y) for x,y in zip(world_angles,uv_angles)),
            abs(det)*peak*peak,hi*peak,lo*peak,1 if det<0 else 0)
    return result if all(math.isfinite(x) for x in result) else None


def percentile_summary(values):
    if not values:
        return {'p50':None,'p95':None,'max':None,'min':None}
    xs=sorted(values)
    def p(q):
        t=(len(xs)-1)*q; a=math.floor(t); b=math.ceil(t)
        return xs[a]+(xs[b]-xs[a])*(t-a)
    return {k:round(v,6) for k,v in {'p50':p(.50),'p95':p(.95),'max':xs[-1],'min':xs[0]}.items()}


class UVStretch:
    """Bounded per-triangle diagnostic; no universal numeric acceptance threshold."""
    KEYS=('anisotropy_ratio','max_corner_angle_error_deg','area_scale_px2_per_scene_unit2',
          'sigma_max_px_per_scene_unit','sigma_min_px_per_scene_unit')
    def __init__(self,width,height,limit,seconds):
        self.width=width; self.height=height; self.limit=limit; self.seconds=seconds
        self.start=None; self.reason=None; self.examined=0; self.groups={}
        self.enabled=bool(width is not None and height is not None and limit)
        self.expected=0; self.missing_uv=0
    def begin(self,name,expected,uv_ok):
        if not self.enabled:
            return None
        self.expected+=expected
        if not uv_ok:
            self.missing_uv+=expected
        if self.reason or len(self.groups)>=128:
            if not self.reason:
                self.reason='component_limit'
            return None
        rec={'component':name_only(name),'expected_triangles':expected,'values':[], 'counts':Counter(), 'worst':[], 'angle_worst':[], 'area_min':None, 'area_max':None}
        if not uv_ok:
            rec['counts']['missing_uv_triangles']=expected
        self.groups[name]=rec
        return rec
    def mark(self,rec,tri,points,uv,world_good,zero):
        if not self.enabled or self.reason or rec is None:
            return
        if self.start is None:
            self.start=time.monotonic()
        if self.examined>=self.limit:
            self.reason='triangle_limit'; return
        if time.monotonic()-self.start>self.seconds:
            self.reason='time_limit'; return
        self.examined+=1; counts=rec['counts']; counts['examined_triangles']+=1
        if not all(math.isfinite(x) for p in points for x in p):
            counts['nonfinite_world_triangles']+=1; return
        if not world_good:
            counts['degenerate_world_triangles']+=1; return
        if not all(math.isfinite(x) for p in uv for x in p):
            counts['nonfinite_uv_triangles']+=1; return
        if zero:
            counts['degenerate_uv_triangles']+=1; return
        v=triangle_uv_stretch(points,uv,self.width,self.height)
        if v is None:
            counts['numeric_unmeasured_triangles']+=1; return
        counts['negative_uv_orientation_triangles']+=v[-1]
        rec['values'].append(v[:-1]); counts['measured_triangles']+=1
        want_ratio=len(rec['worst'])<8 or v[0]>rec['worst'][0][0]
        want_angle=len(rec['angle_worst'])<4 or v[1]>rec['angle_worst'][0][0]
        want_min=rec['area_min'] is None or v[2]<rec['area_min'][0]
        want_max=rec['area_max'] is None or v[2]>rec['area_max'][0]
        if not (want_ratio or want_angle or want_min or want_max):
            return
        item={'mesh_polygon_index':int(tri.polygon_index),'loop_triangle_index':int(tri.index),
              'vertex_indices':[int(i) for i in tri.vertices],
              'world_xyz':[[round(float(x),9) for x in point] for point in points],
              'uv':[[round(float(x),9) for x in point] for point in uv],
              'material_slot':int(tri.material_index),
              'negative_uv_orientation':bool(v[-1]),
              **{k:round(x,6) for k,x in zip(self.KEYS,v[:-1])}}
        # Bounded worst-by-ratio and angle plus density extremes (not defects).
        for wanted,key,score,capacity in ((want_ratio,'worst',v[0],8), (want_angle,'angle_worst',v[1],4)):
            if wanted:
                heap=rec[key]; entry=(score,self.examined,item)
                if len(heap)<capacity: heapq.heappush(heap,entry)
                else: heapq.heapreplace(heap,entry)
        if want_min: rec['area_min']=(v[2],item)
        if want_max: rec['area_max']=(v[2],item)
    def stats(self,values):
        return {key:percentile_summary([v[i] for v in values]) for i,key in enumerate(self.KEYS)}
    def report(self):
        total=Counter(); values=[]; components=[]
        count_keys=('examined_triangles','measured_triangles','missing_uv_triangles','degenerate_world_triangles',
                    'degenerate_uv_triangles','nonfinite_world_triangles','nonfinite_uv_triangles',
                    'numeric_unmeasured_triangles','negative_uv_orientation_triangles')
        for name,rec in self.groups.items():
            ct=rec['counts']; total.update(ct); compvalues=rec['values']; values.extend(compvalues)
            metrics=self.stats(compvalues); median=metrics['area_scale_px2_per_scene_unit2']['p50']
            def annotate(item):
                item=dict(item)
                item['area_scale_relative_to_component_p50']=round(item['area_scale_px2_per_scene_unit2']/median,6) if median else None
                return item
            def top(heap):
                return [annotate(item) for _,__,item in sorted(heap,key=lambda x:x[:2],reverse=True)]
            components.append({'component':rec['component'],'expected_triangles':rec['expected_triangles'],
                **{k:ct[k] for k in count_keys},'metrics':metrics,'worst_by_anisotropy':top(rec['worst']),
                'worst_by_angle':top(rec['angle_worst']),
                'area_scale_extremes':{'min':annotate(rec['area_min'][1]) if rec['area_min'] else None,
                                       'max':annotate(rec['area_max'][1]) if rec['area_max'] else None}})
        measured=total['measured_triangles']
        if not self.limit:
            status='NOT REQUESTED'
        elif not self.enabled or not measured:
            status='NOT RUN'
        elif measured!=self.expected or self.reason:
            status='PARTIAL'
        else:
            status='MEASURED'
        total['missing_uv_triangles']=self.missing_uv
        global_metrics=self.stats(values)
        return {'status':status,'texture_size_px':[self.width,self.height] if self.width is not None else None,
            'expected_triangles':self.expected,'max_triangles':self.limit,'max_seconds':self.seconds,
            **{k:total[k] for k in count_keys},'stop_reason':self.reason,
            'global':global_metrics, 'components':components,
            'scope':'Evaluated viewport loop triangles on active-render/active UV, transformed world geometry, supplied image pixel size. Unweighted per-triangle percentiles; area scale is absolute pixel area/world area and reflects texel density, not error by itself. Ratio sigma_max/sigma_min=1 for isotropic mapping; angle difference reports shape distortion. Negative UV orientation can be intentional (mirror / coordinate convention), not an error. Bounded prefix, no interpolation of skipped samples. Neither coverage nor stretch proves artwork registration, normal-bake quality, padding, overlap, shader mapping, runtime or fidelity. Inspect worst localized faces with checker, angle/area overlay and final artwork in matched views; no universal numeric PASS.'}

def uv_layer(mesh):
    for layer in mesh.uv_layers:
        if getattr(layer, 'active_render', False):
            return layer, 'active_render'
    return mesh.uv_layers.active, 'active_fallback'


def mesh_info(mesh, slots, world, width, height, unit_scale, sampler=None, stretch=None, component=None):
    mesh.calc_loop_triangles()
    triangles = mesh.loop_triangles
    counts = Counter(len(p.vertices) for p in mesh.polygons)
    face_use = Counter(int(p.material_index) for p in mesh.polygons)
    tri_use = Counter(int(tri.material_index) for tri in triangles)
    actual = set()
    slot_rows = []
    for index in sorted(set(range(len(slots))) | set(face_use) | set(tri_use)):
        mat = slots[index] if index < len(slots) else None
        used = bool(face_use[index] or tri_use[index])
        if used and mat:
            actual.add(material_key(mat))
        slot_rows.append({'index': index, 'material': name_only(mat.name) if mat else None,
                          'defined': index < len(slots), 'used': used,
                          'faces': face_use[index], 'triangles': tri_use[index]})
    layer, kind = uv_layer(mesh)
    uv_ok = layer is not None and len(layer.data) == len(mesh.loops)
    uv_zero = uv_outside = invalid_uv = degenerate_world = 0
    density_world_area = density_uv_px_area = 0.0
    has_tex_size = width is not None and height is not None
    stretch_rec=stretch.begin(component,len(triangles),uv_ok) if stretch else None
    if uv_ok:
        coords = [tuple(x.uv) for x in layer.data]
        verts = [world @ v.co for v in mesh.vertices]
        for tri in triangles:
            uv = [coords[i] for i in tri.loops]
            a, b, c = [verts[i] for i in tri.vertices]
            world_area = (b-a).cross(c-a).length * 0.5
            world_good = math.isfinite(world_area) and world_area > EPS_WORLD
            degenerate_world += int(not world_good)
            if not all(math.isfinite(x) for v in uv for x in v):
                if stretch: stretch.mark(stretch_rec,tri,(a,b,c),uv,world_good,False)
                invalid_uv += 1
                continue
            (ax, ay), (bx, by), (cx, cy) = uv
            uv_area = abs((bx-ax)*(cy-ay)-(by-ay)*(cx-ax)) * 0.5
            zero = uv_area <= EPS_UV
            outside = any(x < -1e-7 or x > 1.0000001 for v in uv for x in v)
            uv_zero += int(zero)
            uv_outside += int(outside)
            if stretch: stretch.mark(stretch_rec,tri,(a,b,c),uv,world_good,zero)
            if has_tex_size and not zero and world_good:
                density_world_area += world_area
                density_uv_px_area += uv_area * width * height
            if sampler:
                index = int(tri.material_index)
                mat = slots[index] if index < len(slots) else None
                sampler.mark(material_key(mat), name_only(mat.name) if mat else None, uv, zero, outside)
    else:
        verts = [world @ v.co for v in mesh.vertices]
        for tri in triangles:
            a, b, c = [verts[i] for i in tri.vertices]
            area = (b-a).cross(c-a).length * 0.5
            degenerate_world += int(not math.isfinite(area) or area <= EPS_WORLD)
    density = math.sqrt(density_uv_px_area/density_world_area) if density_world_area else None
    info = {'vertices': len(mesh.vertices), 'faces': len(mesh.polygons), 'triangles': len(triangles),
            'face_types': {'tris': counts[3], 'quads': counts[4], 'ngons': sum(v for n,v in counts.items() if n>4)},
            'material_slots': slot_rows, 'used_material_slots': sum(r['used'] for r in slot_rows),
            'unused_defined_slots': sum(r['defined'] and not r['used'] for r in slot_rows),
            'unique_used_materials': sorted({r['material'] for r in slot_rows if r['used'] and r['material']}),
            'material_primitive_slot_proxy': sum(n>0 for n in tri_use.values()),
            'uv': {'layers': [name_only(x.name) for x in mesh.uv_layers],
                   'checked_layer': name_only(layer.name) if layer else None,
                   'selection': kind if layer else None, 'missing_or_invalid_layer': not uv_ok,
                   'zero_area_uv_triangles': uv_zero if uv_ok else None,
                   'nonfinite_uv_triangles': invalid_uv if uv_ok else None,
                   'outside_0_1_uv_triangles': uv_outside if uv_ok else None,
                   'world_degenerate_triangles': degenerate_world,
                   'density_px_per_scene_unit_area_weighted': round(density, 3) if density is not None else None,
                   'density_px_per_meter_if_physical_units': round(density/unit_scale,3) if density is not None and unit_scale else None,
                   'density_assumed_texture_size': [width,height] if has_tex_size else None,
                   'density_scope': 'sqrt(sum(UV triangle area * supplied pixel area)/sum(world triangle area)); excludes invalid/zero triangles; one assumed resolution for all UVs including tiles; no overlap correction. Scene units may not represent physical meters.'}}
    return info, actual


def image_inventory(materials):
    im_refs = defaultdict(set)
    def scan(tree, seen, material):
        if not tree or tree.as_pointer() in seen:
            return
        seen.add(tree.as_pointer())
        for node in tree.nodes:
            im = getattr(node, 'image', None)
            if isinstance(im, bpy.types.Image):
                im_refs[im.as_pointer()].add(name_only(material.name))
            scan(getattr(node, 'node_tree', None), seen, material)
    for mat in materials:
        if mat.use_nodes:
            scan(mat.node_tree, set(), mat)
    rows = []
    for im in bpy.data.images:
        if im.source == 'VIEWER' or im.type in ('RENDER_RESULT','COMPOSITING'):
            continue
        packed_n = len(im.packed_files) if hasattr(im,'packed_files') else int(bool(im.packed_file))
        missing = None
        checked = 0
        status = 'not_a_file_source'
        if im.source in ('FILE','SEQUENCE','MOVIE','TILED'):
            if packed_n and im.source != 'TILED':
                status = 'packed'; missing = 0
            else:
                raw = bpy.path.abspath(im.filepath, library=im.library) if im.filepath else ''
                if im.source == 'TILED':
                    tiles = [t.number for t in im.tiles]
                    if '<UDIM>' in raw or '<UVTILE>' in raw:
                        paths = [raw.replace('<UDIM>', str(n)).replace('<UVTILE>',f'u{(n-1001)%10+1}_v{(n-1001)//10+1}') for n in tiles]
                        checked = len(paths)
                        # Without per-tile packed mapping, ambiguous partial packing is not a missing verdict.
                        if packed_n >= checked and checked:
                            missing = 0; status = 'all_tiles_packed_count'
                        elif packed_n:
                            status = 'partial_pack_presence_ambiguous'
                        else:
                            missing = sum(not Path(p).is_file() for p in paths); status = 'external_tiles_checked'
                    else:
                        status = 'tiled_path_pattern_not_checked'
                else:
                    checked=1; missing=int(not raw or not Path(raw).is_file()); status='external_first_path_checked'
        rows.append({'name':name_only(im.name),'source':im.source,'size_px':[int(im.size[0]),int(im.size[1])],
                     'color_space':im.colorspace_settings.name, 'packed_file_count':packed_n,
                     'checked_external_paths':checked,'missing_file_count':missing,'presence_check':status,
                     'referenced_in_used_material_graphs': sorted(im_refs[im.as_pointer()]),
                     'tile_count':len(im.tiles) if im.source=='TILED' else None})
    return rows


def run(args):
    if not bpy.app.background or not any(a in sys.argv for a in ('--disable-autoexec','-Y')):
        raise ValueError('Run in Blender background with --disable-autoexec')
    if bpy.context.preferences.filepaths.use_scripts_auto_execute:
        raise ValueError('Automatic scripts enabled. Invoke with --disable-autoexec.')
    path=args.input.resolve(); output=args.output.resolve()
    if not path.is_file() or path.suffix.lower() not in ('.blend','.glb','.gltf'):
        raise ValueError('Input must be an existing .blend/.glb/.gltf file')
    if output.suffix.lower() != '.json' or output == path:
        raise ValueError('Output must be a separate .json file')
    sha=file_sha(path)
    if path.suffix.lower()=='.blend':
        bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.use_scripts_auto_execute=False
        bpy.ops.import_scene.gltf(filepath=str(path))
    scene=bpy.context.scene
    layer=bpy.context.view_layer
    deps=bpy.context.evaluated_depsgraph_get()
    unit_scale=scene.unit_settings.scale_length if scene.unit_settings.system in ('METRIC','IMPERIAL') else None
    sampler=UVSampler(args.uv_grid,args.max_cell_checks,args.uv_sample_seconds)
    stretch=UVStretch(args.texture_width,args.texture_height,args.uv_stretch_limit,args.uv_stretch_seconds)
    results=[]; raw_mats=set(); eval_mats=set(); instances=sum(bool(i.is_instance) for i in deps.object_instances)
    def slots(o, mesh):
        # Object-linked overrides take precedence; evaluated geometry may add slots.
        obj_slots=[s.material for s in o.material_slots]
        return [obj_slots[i] if i<len(obj_slots) else mesh.materials[i]
                for i in range(max(len(obj_slots),len(mesh.materials)))]
    for o in scene.objects:
        if o.type!='MESH': continue
        raw, rm=mesh_info(o.data,slots(o,o.data),o.matrix_world,args.texture_width,args.texture_height,unit_scale)
        raw_mats.update(rm)
        row={'name':name_only(o.name),'mesh_data':name_only(o.data.name),
             'modifiers':[{'type':m.type,'viewport_enabled':m.show_viewport,'render_enabled':m.show_render} for m in o.modifiers],
             'hidden_viewport':o.hide_viewport,'hidden_render':o.hide_render,'raw':raw,
             'evaluated_viewport':None,'evaluation_status':'NOT IN ACTIVE VIEW LAYER'}
        if layer.objects.get(o.name) is not None:
            eo=o.evaluated_get(deps); em=None
            try:
                em=eo.to_mesh(preserve_all_data_layers=True,depsgraph=deps)
                if em is not None:
                    ev, used=mesh_info(em,slots(eo,em),eo.matrix_world,args.texture_width,args.texture_height,unit_scale,sampler,stretch,o.name)
                    eval_mats.update(used); row['evaluated_viewport']=ev;row['evaluation_status']='MEASURED'
                else:row['evaluation_status']='NO MESH'
            except (RuntimeError,ValueError,TypeError) as e:
                row['evaluation_status']='NOT RUN: '+type(e).__name__
            finally:
                if em is not None: eo.to_mesh_clear()
        results.append(row)
    results.sort(key=lambda r:r['name'])
    images=image_inventory([m for m in bpy.data.materials if material_key(m) in raw_mats|eval_mats])
    def sums(field, mats):
        present=[r[field] for r in results if r[field] is not None]
        return {'measured_mesh_objects':len(present),'triangles':sum(m['triangles'] for m in present),
                'faces':sum(m['faces'] for m in present),'vertices':sum(m['vertices'] for m in present),
                'used_material_slots':sum(m['used_material_slots'] for m in present),
                'unused_defined_slots':sum(m['unused_defined_slots'] for m in present),
                'unique_used_materials':len(mats),
                'material_primitive_slot_proxy_sum':sum(m['material_primitive_slot_proxy'] for m in present),
                'mesh_objects_missing_uv':sum(m['uv']['missing_or_invalid_layer'] for m in present)}
    result={'status':'MEASURED' if results and all(r['evaluated_viewport'] is not None for r in results) else 'PARTIAL',
            'file':path.name,'sha256':sha,'blender_version':bpy.app.version_string,
            'scene':name_only(scene.name),'frame':scene.frame_current,'unit_system':scene.unit_settings.system,
            'meters_per_scene_unit_if_physical_units':unit_scale,
            'active_scene_mesh_objects':len(results),'active_scene_objects_by_type':dict(Counter(o.type for o in scene.objects)),
            'depsgraph_instance_records_not_added_to_mesh_totals':instances,
            'raw_totals':sums('raw',raw_mats),'evaluated_viewport_totals':sums('evaluated_viewport',eval_mats),
            'components':results,'images':images,'evaluated_uv_coarse_sampling':sampler.report(),
            'evaluated_uv_stretch':stretch.report(),
            'limitations':['Read-only active-scene measurement of mesh objects (including hidden objects with applicable scope); evaluated viewport only for active view layer and current frame. No source save, export, animation/deformation sweep, target app or runtime. Other scenes, excluded objects, collection/object instances, geometry-node instances, non-mesh objects and rig/LOD/render modifier settings may change actual counts.',
            'Material primitive proxy is count of triangle-used slots per mesh object, not runtime draw calls, exact exported primitives or batching. Null/empty slots can represent default shading.',
            'UV checked on active-render (fallback active) layer only. Zero area thresholds and coarse overlap flags are signals, not universal defects; deliberate mirrors, overlap, tiling, trim sheets, UDIM and other UV maps may be valid. No exact overlap, padding, actual texture-to-UV mapping or shading validation. Stretch and area-scale diagnostics are bounded local geometry/UV measurements, not visual or shading acceptance.',
            'Image graph reference is not proof of connected active shader or texture use. External paths are not disclosed; for partial packed tiles and sequence/movie only limited presence checks. Generated and unused datablocks may be present.',
            'A newer source Blender version or missing add-on/library may make evaluated data incomplete. Inspect Blender console warnings. Results cannot prove accuracy to original references or fidelity of a normal-map bake.']}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    print(json.dumps({'status':result['status'],'file':result['file'],'raw_triangles':result['raw_totals']['triangles'],'evaluated_viewport_triangles':result['evaluated_viewport_totals']['triangles'],'uv_sample_status':result['evaluated_uv_coarse_sampling']['status'],'uv_stretch_status':result['evaluated_uv_stretch']['status']},ensure_ascii=False))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
    p.add_argument('--texture-width',type=int);p.add_argument('--texture-height',type=int)
    p.add_argument('--uv-grid',type=int,default=0,help='0 disables coarse sampling; 16..256 samples same-material active UV')
    p.add_argument('--max-cell-checks',type=int,default=1000000,help='maximum coarse candidate cell checks, 1..2000000')
    p.add_argument('--uv-sample-seconds',type=float,default=5.0,help='coarse sampling budget, 0.1..10 seconds')
    p.add_argument('--uv-stretch-limit',type=int,default=100000,help='0 disables, default 100000 evaluated triangles; max 200000')
    p.add_argument('--uv-stretch-seconds',type=float,default=5.0,help='bounded local stretch measurement time, 0.1..10 seconds')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if (args.texture_width is None)!=(args.texture_height is None) or (args.texture_width is not None and not (1<=args.texture_width<=65536 and 1<=args.texture_height<=65536)):
        p.error('supply both positive texture dimensions (max 65536), or neither')
    if not (args.uv_grid==0 or 16<=args.uv_grid<=256) or not (1<=args.max_cell_checks<=2000000) or not (0.1<=args.uv_sample_seconds<=10):
        p.error('invalid bounded UV sampler limits')
    if not (0<=args.uv_stretch_limit<=200000 and 0.1<=args.uv_stretch_seconds<=10):
        p.error('invalid bounded UV stretch limits')
    run(args)

if __name__=='__main__':
    main()