"""Bake geometry-only Cycles tangent normals from explicit high meshes to one final low mesh.

Run inside Blender with --factory-startup --disable-autoexec --python-exit-code 1.
The prepared BLEND is read only; high/low/cage are in-memory snapshots. Only a
fresh PNG and receipt are written inside --root. This is a geometry transfer
receipt, not evidence of high-source fidelity, bake ray coverage or good shading.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import tempfile

import bpy
import numpy as np


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def within(root, value, *, exists=False):
    path = (root / value).resolve()
    if not path.is_relative_to(root) or path == root:
        raise ValueError(f'path must remain inside QA root: {value}')
    if exists and not path.is_file():
        raise ValueError(f'input file not found: {value}')
    if not exists and path.exists():
        raise ValueError(f'refusing to overwrite: {value}')
    return path


def fingerprint(mesh, world):
    """Deterministic snapshot of actual local mesh, triangle order and transform."""
    mesh.calc_loop_triangles()
    d = hashlib.sha256()
    d.update(struct.pack('<III', len(mesh.vertices), len(mesh.loop_triangles), len(mesh.loops)))
    for r in world:
        d.update(struct.pack('<4d', *r))
    for v in mesh.vertices:
        d.update(struct.pack('<3d', *v.co))
    for t in mesh.loop_triangles:
        d.update(struct.pack('<6I', *t.vertices, *t.loops))
    for p in mesh.polygons:
        d.update(bytes((p.use_smooth,)))
    for n in mesh.corner_normals:
        d.update(struct.pack('<3d', *n.vector))
    return d.hexdigest()


def uv_snapshot(mesh, name):
    layer = mesh.uv_layers.get(name)
    if not layer:
        raise ValueError(f'missing low UV map {name!r}')
    mesh.uv_layers.active = layer
    layer.active_render = True
    d = hashlib.sha256()
    verts = np.empty((len(mesh.loops), 2), dtype=np.float64)
    for i, loop_uv in enumerate(layer.data):
        u, v = loop_uv.uv
        if not math.isfinite(u) or not math.isfinite(v) or not (-1e-6 <= u <= 1 + 1e-6 and -1e-6 <= v <= 1 + 1e-6):
            raise ValueError('bake helper requires finite 0–1 atlas UV')
        verts[i] = (u, v)
        d.update(struct.pack('<2d', u, v))
    mesh.calc_loop_triangles()
    triangles = verts[np.array([tuple(t.loops) for t in mesh.loop_triangles], dtype=np.int64)]
    u = triangles[:, 1] - triangles[:, 0]
    v = triangles[:, 2] - triangles[:, 0]
    areas = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / 2
    if not len(areas) or np.any(areas <= 1e-12):
        raise ValueError('low UV has zero-area triangles; resolve before baking')
    return d.hexdigest(), triangles, areas


def plain_material(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return mat


def snapshot(obj, depsgraph, label):
    """Freeze evaluated geometry and actual matrix; no source shader bump is baked."""
    evaluated = obj.evaluated_get(depsgraph)
    mesh = bpy.data.meshes.new_from_object(evaluated, preserve_all_data_layers=True, depsgraph=depsgraph)
    if not mesh or not mesh.polygons:
        raise ValueError(f'empty evaluated mesh: {obj.name}')
    frozen = bpy.data.objects.new(label, mesh)
    bpy.context.scene.collection.objects.link(frozen)
    frozen.matrix_world = evaluated.matrix_world.copy()
    return frozen


def set_plain(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.material_index = 0


def sample_variation(img, triangles, areas):
    """Bounded deterministic area-weighted triangle-interior sampling, not coverage proof."""
    rng = np.random.default_rng(20261228)
    n = 32768
    chosen = rng.choice(len(triangles), size=n, p=areas / areas.sum())
    # Sample inside UV triangles; avoid testing the blank/unmapped background.
    a = rng.random(n)
    b = rng.random(n)
    a, b = np.where(a + b > 1, 1-a, a), np.where(a + b > 1, 1-b, b)
    uv = triangles[chosen, 0] * (1-a-b)[:, None] + triangles[chosen, 1]*a[:, None] + triangles[chosen, 2]*b[:, None]
    w, h = img.size
    x = np.clip(np.floor(uv[:, 0] * w).astype(np.int64), 0, w-1)
    y = np.clip(np.floor(uv[:, 1] * h).astype(np.int64), 0, h-1)
    ids = np.unique(y * w + x)
    data = np.empty(w*h*4, dtype=np.float32)
    img.pixels.foreach_get(data)
    rgb = data.reshape(-1,4)[ids,:3]
    finite = np.isfinite(rgb).all(axis=1)
    norms = np.linalg.norm(2*rgb-1, axis=1)
    valid = finite & (norms >= 0.70) & (norms <= 1.30)
    rgb = rgb[valid]
    if not len(rgb):
        raise RuntimeError('bake yielded no sampled valid normal pixels')
    nonneutral = (np.abs(rgb[:,0]-0.5)>0.02) | (np.abs(rgb[:,1]-0.5)>0.02) | (rgb[:,2]<0.98)
    excursion = np.ptp(rgb, axis=0)
    stats = {'sampled_unique_uv_pixels':int(len(ids)), 'valid_normal_pixels':int(len(rgb)),
             'nonneutral_valid_pixels':int(nonneutral.sum()), 'rgb_range':[float(i) for i in excursion],
             'valid_ratio':float(len(rgb)/len(ids)),
             'scope':'sampled triangle interiors; variation only, not ray-hit coverage, visual or seam validation'}
    # Require genuine variation, not a constant colorspace error/neutral fill.
    nontrivial = len(rgb) / len(ids) >= .9 and bool(nonneutral.any()) and float(max(excursion)) > .02
    return nontrivial, stats


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', required=True, type=Path)
    p.add_argument('--input', required=True, type=Path)
    p.add_argument('--high', action='append', required=True, help='Exact source mesh name; repeat for multiple sources')
    p.add_argument('--low', required=True, help='Exact triangulated receiver mesh name; apply modifiers first')
    p.add_argument('--uv', required=True, help='Exact target UV layer name')
    p.add_argument('--image-name', default='baked_normal')
    p.add_argument('--region-id', help='Locked semantic bake region ID')
    p.add_argument('--transfer-scope', choices=('surface_relief','spatial_shape_transfer'), help='Locked region scope; legacy operation-only if omitted')
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--receipt', required=True, type=Path)
    p.add_argument('--resolution', type=int, default=2048)
    p.add_argument('--margin', type=int, default=16)
    p.add_argument('--samples', type=int, default=8)
    p.add_argument('--cage-object', help='Exact optional explicit cage mesh name; same topology as low')
    p.add_argument('--cage-extrusion', type=float, default=0.0, help='Measured distance in scene units')
    p.add_argument('--max-ray-distance', type=float, required=True, help='Measured positive distance in scene units')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if bool(a.region_id) != bool(a.transfer_scope):
        raise ValueError('region-id and transfer-scope must be supplied together')
    root = a.root.resolve(strict=True)
    inp = within(root, a.input, exists=True)
    out = within(root, a.output)
    receipt = within(root, a.receipt)
    if inp.suffix.lower() != '.blend' or out.suffix.lower() != '.png' or receipt.suffix.lower() != '.json' or out == receipt:
        raise ValueError('expected one prepared .blend, fresh .png and .json')
    if len(set(a.high)) != len(a.high) or a.low in a.high or (a.cage_object and a.cage_object in [a.low,*a.high]):
        raise ValueError('source, receiver and optional cage must be distinct named objects')
    if not (64 <= a.resolution <= 4096 and 0 <= a.margin <= a.resolution//8 and 1 <= a.samples <= 64):
        raise ValueError('helper supports square 64–4096px, margin <= size/8, samples 1–64')
    if not math.isfinite(a.max_ray_distance) or not math.isfinite(a.cage_extrusion) or not (a.max_ray_distance > 0 and a.cage_extrusion >= 0):
        raise ValueError('explicit finite positive max ray and nonnegative extrusion required')
    original_hash = sha(inp)
    bpy.ops.wm.open_mainfile(filepath=str(inp), use_scripts=False)
    scene = bpy.context.scene
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    def named(name):
        obj = bpy.context.view_layer.objects.get(name)
        if not obj or obj.type != 'MESH':
            raise ValueError(f'not a mesh object in current view layer: {name}')
        return obj
    sources = [named(n) for n in a.high]
    receiver = named(a.low)
    if receiver.modifiers or not receiver.data.polygons or any(len(f.vertices) != 3 for f in receiver.data.polygons):
        raise ValueError('low must already be triangulated and modifier-free (prepared export mesh)')
    dg = bpy.context.evaluated_depsgraph_get()
    low = snapshot(receiver,dg,'D12_RECEIVER')
    high = [snapshot(o,dg,f'D12_SOURCE_{i}') for i,o in enumerate(sources)]
    if not low.data.polygons or any(len(f.vertices) != 3 for f in low.data.polygons):
        raise ValueError('evaluated receiver is not triangulated')
    low.data.calc_loop_triangles()
    low_count = len(low.data.loop_triangles)
    low_geom = fingerprint(low.data, low.matrix_world)
    uv_hash, triangles, areas = uv_snapshot(low.data,a.uv)
    high_info = [{'name':o.name,'evaluated_triangles':len(h.data.loop_triangles),
                  'geometry_sha256':fingerprint(h.data,h.matrix_world)} for o,h in zip(sources,high)]
    high_count = sum(i['evaluated_triangles'] for i in high_info)
    if high_count <= low_count:
        raise ValueError('explicit detailed source must have more evaluated triangles than this receiver; isolate the meaningful patch or use another method')
    cage = None
    if a.cage_object:
        cage = snapshot(named(a.cage_object),dg,'D12_CAGE')
        if len(cage.data.vertices)!=len(low.data.vertices) or [tuple(f.vertices) for f in cage.data.polygons] != [tuple(f.vertices) for f in low.data.polygons]:
            raise ValueError('cage topology differs from triangulated low')
    # Geometry-only: prepared evaluated geometry and custom normals retained;
    # source material normal/height tricks cannot substitute for geometry.
    source_mat = plain_material('D12_source_geometry_only')
    for h in high:
        set_plain(h,source_mat)
    low_mat = plain_material('D12_receiver_geometry_only')
    set_plain(low,low_mat)
    img = bpy.data.images.new(a.image_name,width=a.resolution,height=a.resolution,alpha=False,float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    node = low_mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    low_mat.node_tree.nodes.active = node
    for n in low_mat.node_tree.nodes:
        n.select = n == node
    # Isolate the frozen transfer; originals remain intact on disk.
    active = {low, *high}
    for obj in bpy.context.view_layer.objects:
        obj.select_set(False)
        if obj.type == 'MESH' and obj not in active and obj != cage:
            obj.hide_render = True
    for obj in active:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = low
    if set(bpy.context.selected_objects) != active:
        raise RuntimeError('unable to isolate the specified high/low selection')
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = a.samples
    kwargs = dict(type='NORMAL',normal_space='TANGENT',normal_r='POS_X',normal_g='POS_Y',normal_b='POS_Z',
                  use_selected_to_active=True, use_cage=bool(cage),cage_extrusion=a.cage_extrusion,
                  max_ray_distance=a.max_ray_distance,margin=a.margin,use_clear=True,uv_layer=a.uv)
    if cage:
        kwargs['cage_object']=cage.name
    result=bpy.ops.object.bake(**kwargs)
    if 'FINISHED' not in result:
        raise RuntimeError(f'Cycles bake did not finish: {result}')
    nontrivial, variation = sample_variation(img,triangles,areas)
    if not nontrivial:
        raise RuntimeError(f'bake succeeded but map variation test did not pass: {variation}')
    if sha(inp) != original_hash:
        raise RuntimeError('source file changed during execution; receipt cannot PASS')
    out.parent.mkdir(parents=True,exist_ok=True)
    receipt.parent.mkdir(parents=True,exist_ok=True)
    # Persist only PNG; byte-copy via exclusive mode, never overwrite a file.
    with tempfile.TemporaryDirectory(prefix='d12-normal-',dir=out.parent) as tmp:
        tmp_png = Path(tmp)/'normal.png'
        img.filepath_raw = str(tmp_png)
        img.file_format = 'PNG'
        img.save()
        with out.open('xb') as dest, tmp_png.open('rb') as source:
            while chunk:=source.read(1024*1024):
                dest.write(chunk)
    payload = {'schema':1,'method':'cycles_selected_to_active_tangent_normal','status':'PASS',
               'region_id':a.region_id,'transfer_scope':a.transfer_scope,
               'input':{'path':inp.relative_to(root).as_posix(),'sha256':original_hash},
               'high':{'objects':high_info,'evaluated_triangles':high_count},
               'low':{'name':receiver.name,'evaluated_triangles':low_count,'geometry_sha256':low_geom,
                      'uv_name':a.uv,'uv_sha256':uv_hash},
               'configuration':{'engine':'CYCLES','device':'CPU','normal_space':'TANGENT','normal_swizzle':['POS_X','POS_Y','POS_Z'],
                                'resolution_px':[a.resolution,a.resolution],'margin_px':a.margin,'cage_object':a.cage_object,
                                'cage_extrusion':a.cage_extrusion,'max_ray_distance':a.max_ray_distance,'samples':a.samples,
                                'blender_version':bpy.app.version_string,'frame':scene.frame_current,'source_shading':'geometry-only temporary plain materials','source_evaluation':'view-layer evaluated snapshot at current frame',
                                'cage_geometry_sha256':fingerprint(cage.data,cage.matrix_world) if cage else None},
               'operation':{'result':sorted(result)},
               'normal':{'path':out.relative_to(root).as_posix(),'sha256':sha(out),'width':a.resolution,'height':a.resolution,
                         'nontrivial':True,'variation':variation},
               'scope':'Actual selected-to-active geometry-normal operation and sampled variation only. Source fidelity, ray-hit coverage, seams, silhouette and final export use/UV compatibility require separate checks. No source scene saved.'}
    with receipt.open('x',encoding='utf-8') as file:
        json.dump(payload,file,indent=2,ensure_ascii=False)
    print(json.dumps({'status':'PASS','receipt':receipt.relative_to(root).as_posix(),'high_triangles':high_count,'low_triangles':low_count,
                      'normal_sha256':payload['normal']['sha256'],'variation':variation},ensure_ascii=False))


if __name__ == '__main__':
    main()
