"""Read GLB 2.0 metadata and count triangles, without dependencies or opening Blender.
This is a budget/metadata check, NOT geometry, image, UV or runtime validation.
Usage: python verify_glb.py asset.glb --max-tris 10000 --max-bytes 40000000
"""
import argparse, hashlib, json, struct
from pathlib import Path


def inspect(path):
    data = path.read_bytes()
    if len(data) < 20:
        raise ValueError("Truncated GLB")
    magic, version, length = struct.unpack_from("<4sII", data)
    if (magic, version, length) != (b"glTF", 2, len(data)):
        raise ValueError("Invalid GLB header")
    size, kind = struct.unpack_from("<II", data, 12)
    if kind != 0x4E4F534A or 20 + size > len(data):
        raise ValueError("Invalid JSON chunk")
    g = json.loads(data[20:20+size]); a = g.get("accessors", [])
    meshes = g.get("meshes", []); nodes = g.get("nodes", []); counts=[]; modes={}
    for mesh in meshes:
        tris=0
        for p in mesh["primitives"]:
            mode=p.get("mode",4); modes[str(mode)]=modes.get(str(mode),0)+1
            if mode not in (4,5,6): continue
            count=a[p["indices"] if "indices" in p else p["attributes"]["POSITION"]]["count"]
            if mode==4 and count%3: raise ValueError("Invalid TRIANGLES count")
            tris += count//3 if mode==4 else max(0,count-2)
        counts.append(tris)
    def walk(i, ancestors):
        if i in ancestors: raise ValueError("Cycle in scene nodes")
        n=nodes[i]
        if "EXT_mesh_gpu_instancing" in n.get("extensions",{}):
            raise ValueError("GPU instancing requires a dedicated counter")
        return (counts[n["mesh"]] if "mesh" in n else 0)+sum(walk(j,ancestors|{i}) for j in n.get("children",[]))
    scenes=g.get("scenes",[])
    scene_counts=[sum(walk(i,set()) for i in s.get("nodes",[])) for s in scenes]
    default=scene_counts[g.get("scene",0)] if scenes else None
    if not scenes: raise ValueError("No scene; cannot certify scene budget")
    return {"file":path.name,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
        "default_scene_triangles":default,"scene_triangles":scene_counts,"unique_mesh_triangles":sum(counts),
        "mesh_count":len(meshes),"primitive_modes":modes,"materials":len(g.get("materials",[])),
        "images":len(g.get("images",[])),"embedded_images":sum("bufferView" in i or str(i.get("uri", "")).startswith("data:") for i in g.get("images",[])),
        "scope":"metadata/budget only; no visual or runtime validation"}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("glb",type=Path)
    p.add_argument("--max-tris",type=int); p.add_argument("--max-bytes",type=int)
    p.add_argument("--scene",type=int,help="Scene index; default checks largest exported scene")
    args=p.parse_args()
    try:
        r=inspect(args.glb)
        t=max(r["scene_triangles"]) if args.scene is None else r["scene_triangles"][args.scene]
        r["budget_triangles"]=t; r["budget_scene"]=args.scene if args.scene is not None else "largest scene"
        r["triangle_budget"]="NOT RUN" if args.max_tris is None else "PASS" if t<=args.max_tris else "FAIL"
        r["byte_budget"]="NOT RUN" if args.max_bytes is None else "PASS" if r["bytes"]<=args.max_bytes else "FAIL"
        print(json.dumps(r,separators=(",",":")))
        return int("FAIL" in (r["triangle_budget"],r["byte_budget"]))
    except (OSError,ValueError,KeyError,IndexError,TypeError,struct.error,RecursionError) as e:
        print(json.dumps({"status":"NOT RUN","error":str(e)},separators=(",",":"))); return 2

if __name__=="__main__": raise SystemExit(main())
