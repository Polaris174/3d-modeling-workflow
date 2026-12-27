"""Read an exported GLB without Blender or third-party dependencies."""
import argparse
import hashlib
import json
import struct
from pathlib import Path


def inspect(path: Path):
    blob = path.read_bytes()
    magic, version, length = struct.unpack_from('<4sII', blob)
    if magic != b'glTF' or version != 2 or length != len(blob):
        raise ValueError(f'Invalid glTF 2.0 binary: {path.name}')
    size, kind = struct.unpack_from('<II', blob, 12)
    if kind != 0x4E4F534A:
        raise ValueError('First chunk is not JSON')
    gltf = json.loads(blob[20:20 + size])
    accessors = gltf['accessors']
    counts = []
    for mesh in gltf.get('meshes', []):
        triangles = 0
        for primitive in mesh.get('primitives', []):
            mode = primitive.get('mode', 4)
            if mode not in (4, 5, 6):
                continue
            accessor = primitive.get('indices', primitive['attributes']['POSITION'])
            count = accessors[accessor]['count']
            if mode == 4 and count % 3:
                raise ValueError('Invalid triangle-list index count')
            triangles += count // 3 if mode == 4 else max(0, count - 2)
        counts.append(triangles)
    nodes = gltf.get('nodes', [])
    def walk(index):
        node = nodes[index]
        if 'extensions' in node and 'EXT_mesh_gpu_instancing' in node['extensions']:
            raise ValueError('GPU instancing is not supported by this simple counter')
        return (counts[node['mesh']] if 'mesh' in node else 0) + sum(walk(child) for child in node.get('children', []))
    scenes = gltf.get('scenes', [])
    scene_triangles = sum(walk(i) for i in scenes[gltf.get('scene', 0)].get('nodes', [])) if scenes else None
    return {'file': path.name, 'bytes': len(blob), 'sha256': hashlib.sha256(blob).hexdigest(),
            'meshes': len(counts), 'primitives': sum(len(m['primitives']) for m in gltf.get('meshes', [])),
            'unique_mesh_triangles': sum(counts), 'default_scene_triangles': scene_triangles,
            'embedded_images': sum('bufferView' in img for img in gltf.get('images', []))}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('glb', type=Path, nargs='+')
    args = parser.parse_args()
    print(json.dumps([inspect(path) for path in args.glb], indent=2))
