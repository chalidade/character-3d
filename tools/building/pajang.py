"""Put light copies of finished vehicles inside a building's file: a showroom needs its motorbikes. Each stands as one node with its own name."""
import io
import json
import struct
import sys
from pathlib import Path
import meshoptimizer as mo
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent), str(HERE.parent / "character")]
from ringan import File

ASET = HERE.parent.parent / "assets"
_kept = {}


def _place(n):
    m = np.eye(4); x, y, z, w = n.get("rotation", (0, 0, 0, 1)); s = np.array(n.get("scale", (1, 1, 1)))
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * s; m[:3, 3] = n.get("translation", (0, 0, 0)); return m


def ringkas(name, keep=.22, err=.004, stand=True):
    """The parts of a vehicle by material, fewer triangles, its side stand down."""
    if name in _kept:
        return _kept[name]
    f = File(str(ASET / f"{name}.glb")); g = f.g; parts = {}; info = g["nodes"][g["scenes"][0]["nodes"][0]].get("extras", {})

    def walk(i, m):
        n = g["nodes"][i]; m = m @ _place(n)
        if n.get("name") == "Stand" and stand and "standAngle" in info:
            a = info["standAngle"]; r = np.eye(4); r[1:3, 1:3] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]; m = m @ r
        for p in g["meshes"][n["mesh"]]["primitives"] if "mesh" in n else ():
            at = p["attributes"]; q = f.acc(at["POSITION"]) @ m[:3, :3].T + m[:3, 3]; nn = f.acc(at["NORMAL"]) @ m[:3, :3].T; c = f.acc(at["COLOR_0"])[:, :3] if "COLOR_0" in at else np.ones((len(q), 3)); uv = f.acc(at["TEXCOORD_0"]) if "TEXCOORD_0" in at else None; parts.setdefault(p["material"], []).append((q, nn, c, uv, f.acc(p["indices"]).reshape(-1, 3).astype(int)))
        for c in n.get("children", ()):
            walk(c, m)
    walk(g["scenes"][0]["nodes"][0], np.eye(4)); out = []
    for k, ps in parts.items():
        b = np.cumsum([0] + [len(p[0]) for p in ps]); q, nn, c = (np.vstack([p[i] for p in ps]) for i in range(3)); t = np.vstack([p[4] + v for p, v in zip(ps, b)]); uv = np.vstack([p[3] for p in ps]) if ps[0][3] is not None else None; m = json.loads(json.dumps(g["materials"][k]))
        t = t.astype(np.uint32).ravel(); goal = max(36, int(len(t) * keep) // 3 * 3)
        if len(t) > 900:
            dest = np.zeros(len(t), np.uint32); size = np.zeros(1, np.float32); pp = q.astype(np.float32).copy(); n = mo.simplify_sloppy(dest, t, pp, target_index_count=goal, target_error=err * 3) if m["name"] == "Rubber" else mo.simplify(dest, t, pp, target_index_count=goal, target_error=err); t = dest[:n]
        use, t = np.unique(t, return_inverse=True); out.append(dict(mat=m, p=q[use], n=nn[use] / np.maximum(np.linalg.norm(nn[use], axis=1, keepdims=True), 1e-9), c=c[use], uv=None if uv is None else uv[use], t=t.ravel(), im={x: f.image(m["pbrMetallicRoughness"]["baseColorTexture"]["index"]) for x in ("b",) if "baseColorTexture" in m["pbrMetallicRoughness"]}))
    _kept[name] = out; return out


def pajang(path, things):
    """things: (node name, asset, x, y, z, yaw in degrees, {material: colour in linear light})."""
    d = open(path, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; g = json.loads(d[20:20 + n]); bin_ = bytearray(d[28 + n:]); mats, geo, pics = {}, {}, {}

    def view(b, target=None):
        while len(bin_) % 4:
            bin_.append(0)
        g["bufferViews"].append({**dict(buffer=0, byteOffset=len(bin_), byteLength=len(b)), **(dict(target=target) if target else {})}); bin_.extend(b); return len(g["bufferViews"]) - 1

    def acc(a, kind, ct, target, norm=False, bounds=False):
        a = np.ascontiguousarray(a); s = a.dtype.itemsize * (a.shape[1] if a.ndim > 1 else 1); v = view(a.tobytes(), target)
        if target == 34962:
            g["bufferViews"][v]["byteStride"] = s
        q = dict(bufferView=v, componentType=ct, count=len(a), type=kind)
        if norm:
            q["normalized"] = True
        if bounds:
            q["min"], q["max"] = a.min(0).tolist(), a.max(0).tolist()
        g["accessors"].append(q); return len(g["accessors"]) - 1
    tri = 0
    for name, asset, x, y, z, yaw, colours in things:
        prims = []
        for i, o in enumerate(ringkas(asset)):
            m = json.loads(json.dumps(o["mat"])); tint = colours.get(m["name"]); key = (asset, i, str(tint))
            if key not in mats:
                m["name"] = f"{asset} {m['name']}" + (f" {len(mats)}" if tint else ""); m.pop("normalTexture", None); m.pop("occlusionTexture", None)
                if tint:
                    m["pbrMetallicRoughness"]["baseColorFactor"] = [*tint, 1]
                for im in o["im"].values():
                    k = 384 / max(im.size); im = im.resize([max(4, round(v * k)) for v in im.size], Image.LANCZOS) if k < 1 else im; b = io.BytesIO(); clear = im.mode == "RGBA"; im.save(b, "PNG") if clear else im.convert("RGB").save(b, "JPEG", quality=85); h = hash(b.getvalue())
                    if h not in pics:
                        g.setdefault("images", []).append(dict(bufferView=view(b.getvalue()), mimeType="image/png" if clear else "image/jpeg")); g.setdefault("textures", []).append(dict(source=len(g["images"]) - 1, sampler=0)); pics[h] = len(g["textures"]) - 1
                    m["pbrMetallicRoughness"]["baseColorTexture"] = dict(index=pics[h])
                if "emissiveTexture" in m:
                    m.pop("emissiveTexture"); m["emissiveFactor"] = [0, 0, 0]
                mats[key] = len(g["materials"]); g["materials"].append(m); g["extensionsUsed"] = sorted(set(g.get("extensionsUsed", [])) | set(m.get("extensions", {})))
            if (asset, i) not in geo:
                nn = np.pad(np.round(o["n"] * 127).astype(np.int8), ((0, 0), (0, 1))); c = np.pad(np.round(o["c"].clip(0, 1) * 255).astype(np.uint8), ((0, 0), (0, 1)), constant_values=255); at = dict(POSITION=acc(o["p"].astype(np.float32), "VEC3", 5126, 34962, bounds=True), NORMAL=acc(nn, "VEC3", 5120, 34962, True), COLOR_0=acc(c, "VEC4", 5121, 34962, True))
                if o["uv"] is not None and o["im"]:
                    at["TEXCOORD_0"] = acc(o["uv"].astype(np.float32), "VEC2", 5126, 34962)
                big = len(o["p"]) > 65535; geo[asset, i] = (at, acc(o["t"].astype(np.uint32 if big else np.uint16), "SCALAR", 5125 if big else 5123, 34963))
            at, idx = geo[asset, i]; prims.append(dict(attributes=at, indices=idx, material=mats[key])); tri += len(o["t"]) // 3
        a = np.radians(yaw) / 2; g["meshes"].append(dict(name=name, primitives=prims)); g["nodes"].append(dict(name=name, mesh=len(g["meshes"]) - 1, translation=[float(x), float(y), float(z)], rotation=[0, float(np.sin(a)), 0, float(np.cos(a))])); g["nodes"][g["scenes"][0]["nodes"][0]]["children"].append(len(g["nodes"]) - 1)
    g["extensionsUsed"] = sorted(set(g.get("extensionsUsed", [])) | {"KHR_mesh_quantization"}); g["extensionsRequired"] = sorted(set(g.get("extensionsRequired", [])) | {"KHR_mesh_quantization"})
    while len(bin_) % 4:
        bin_.append(0)
    g["buffers"][0]["byteLength"] = len(bin_); j = json.dumps(g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_)); print(path, len(bin_) // 1024, "KB,", tri, "triangles of vehicles added")
