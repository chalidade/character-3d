"""Light copies of buildings that stand in rows. python3 ringan-bangunan.py model.glb out.glb [picture size]

Everything without a picture becomes one part, `Polos`, with its colour on the corners; what has a picture keeps its own material
and name (`Cat` the paint, `Papan` the sign, `Kaca` the windows), so a town can still recolour it. Parts that move are left as they stand.
The windows are dark here: raise their `emissive` to white in the evening."""
import io
import sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "character")]
from glb import GLB
from ringan import File


def place(n):
    """The matrix of a node."""
    m = np.eye(4); x, y, z, w = n.get("rotation", (0, 0, 0, 1)); s = np.array(n.get("scale", (1, 1, 1)))
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * s
    m[:3, 3] = n.get("translation", (0, 0, 0)); return m


def light(src, out, size=512):
    f = File(src); g = f.g; parts = {}

    def walk(i, m):
        n = g["nodes"][i]; m = m @ place(n)
        for p in g["meshes"][n["mesh"]]["primitives"] if "mesh" in n else ():
            mat = g["materials"][p["material"]]; pbr = mat["pbrMetallicRoughness"]; at = p["attributes"]; plain = "baseColorTexture" not in pbr and mat.get("alphaMode") != "BLEND"; pos = f.acc(at["POSITION"]) @ m[:3, :3].T + m[:3, 3]
            nor = f.acc(at["NORMAL"]) @ m[:3, :3].T; col = f.acc(at["COLOR_0"])[:, :3] if "COLOR_0" in at else np.ones((len(pos), 3)); fac = np.array(pbr.get("baseColorFactor", (1, 1, 1, 1)))
            idx = f.acc(p["indices"]).reshape(-1, 3).astype(int)
            if plain and mat.get("doubleSided"):                # cloth on a line: the same again from behind
                idx = np.vstack([idx, idx[:, ::-1] + len(pos)]); pos, nor, col = np.vstack([pos, pos]), np.vstack([nor, -nor]), np.vstack([col, col])
            parts.setdefault(None if plain else p["material"], []).append((pos, nor, col * (fac[:3] if plain else 1), None if plain else f.acc(at["TEXCOORD_0"]) if "TEXCOORD_0" in at else np.zeros((len(pos), 2)), idx))
        for c in n.get("children", ()):
            walk(c, m)
    root = g["scenes"][0]["nodes"][0]; walk(root, np.eye(4))
    o = GLB(); o.g["asset"]["generator"] = "character-3d tools/ringan-bangunan.py"; o.g["samplers"][0].update(wrapS=10497, wrapT=10497); o.g["nodes"].append(dict(name=g["nodes"][root]["name"], extras=g["nodes"][root].get("extras", {}), children=[])); o.g["scenes"][0]["nodes"] = [0]; count = 0; done = {}

    def picture(tex, big):
        if (tex, big) not in done:
            im = f.image(tex); k = big / max(im.size); im = im.resize([max(4, round(v * k)) for v in im.size], Image.LANCZOS) if k < 1 else im; b = io.BytesIO(); clear = im.mode == "RGBA"
            im.save(b, "PNG") if clear else im.convert("RGB").save(b, "JPEG", quality=82)
            o.g["images"].append(dict(bufferView=o.view(b.getvalue()), mimeType="image/png" if clear else "image/jpeg")); o.g["textures"].append(dict(source=len(o.g["images"]) - 1, sampler=0)); done[tex, big] = len(o.g["textures"]) - 1
        return done[tex, big]

    def packed(a, kind):
        a = np.pad(a, ((0, 0), (0, 4 - a.shape[1]))); i = o.acc(a, "VEC4", 34962, normalized=True)
        if kind == "VEC3": o.g["accessors"][i]["type"] = "VEC3"; o.g["bufferViews"][o.g["accessors"][i]["bufferView"]]["byteStride"] = 4 * a.dtype.itemsize
        return i
    for key, ps in parts.items():
        k = np.cumsum([0] + [len(p[0]) for p in ps]); pos, nor, col = (np.vstack([p[i] for p in ps]) for i in range(3)); idx = np.vstack([p[4] + b for p, b in zip(ps, k)]); uv = None if key is None else np.vstack([p[3] for p in ps])
        same = np.round(np.hstack([pos * 2000, nor * 60, col * 255] + ([] if uv is None else [uv * 2048]))).astype(np.int64); _, first, back = np.unique(same, axis=0, return_index=True, return_inverse=True)
        idx = back.ravel()[idx]; idx = idx[(idx[:, 0] != idx[:, 1]) & (idx[:, 1] != idx[:, 2]) & (idx[:, 0] != idx[:, 2])]; pos, nor, col = pos[first], nor[first], col[first]; nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
        at = dict(POSITION=o.acc(pos.astype(np.float32), "VEC3", 34962, True), NORMAL=packed(np.round(nor * 127).astype(np.int8), "VEC3"), COLOR_0=packed(np.round(np.hstack([col, np.ones((len(col), 1))]).clip(0, 1) * 65535).astype(np.uint16) if uv is None else np.round(np.hstack([col, np.ones((len(col), 1))]).clip(0, 1) * 255).astype(np.uint8), "VEC4"))
        if uv is not None:
            at["TEXCOORD_0"] = o.acc(uv[first].astype(np.float32), "VEC2", 34962); m = {a: b for a, b in g["materials"][key].items() if a not in ("extensions", "normalTexture", "occlusionTexture")}; pbr = m["pbrMetallicRoughness"] = dict(m["pbrMetallicRoughness"]); pbr.pop("metallicRoughnessTexture", None)
            big = size if m["name"] in ("Cat", "Papan", "Tiles") else size // 2
            if "baseColorTexture" in pbr: pbr["baseColorTexture"] = dict(index=picture(pbr["baseColorTexture"]["index"], big))
            if "emissiveTexture" in m: m["emissiveTexture"] = dict(index=picture(m["emissiveTexture"]["index"], big)); m["emissiveFactor"] = [0, 0, 0]
            name = m["name"]; o.g["materials"].append(m)
        else:
            name = "Polos"; o.g["materials"].append(dict(name=name, pbrMetallicRoughness=dict(metallicFactor=.1, roughnessFactor=.65)))
        o.g["meshes"].append(dict(name=name, primitives=[dict(attributes=at, material=len(o.g["materials"]) - 1, indices=o.acc(idx.ravel().astype(np.uint16 if len(pos) < 65535 else np.uint32), "SCALAR", 34963))]))
        o.g["nodes"].append(dict(name=name, mesh=len(o.g["meshes"]) - 1)); o.g["nodes"][0]["children"].append(len(o.g["nodes"]) - 1); count += len(idx)
    o.g["extensionsUsed"] = o.g["extensionsRequired"] = ["KHR_mesh_quantization"]; o.save(out)
    print(f"{Path(out).stem:28s} {Path(out).stat().st_size // 1024:5d} KB  {count} segitiga  {len(parts)} bagian: {', '.join(m['name'] for m in o.g['meshes'])}", flush=True)


if __name__ == "__main__":
    light(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 512)
