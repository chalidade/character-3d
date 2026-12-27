"""Light copies of the characters, for scenes full of people. python3 ringan.py assets out-folder [name...]

One mesh, one picture, about a sixth of the triangles and half a megabyte. People keep the bones of
character.glb and bring no clips: `Character.light()` lends them his. Ghosts and animals keep their own.
"""
import ctypes
import io
import json
import struct
import sys
from pathlib import Path
import meshoptimizer as mo
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent / "character"))
from glb import GLB

_f, _u, _z = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint), ctypes.c_size_t
mo.simplifier.lib.meshopt_simplifyWithAttributes.argtypes = [_u, _u, _z, _f, _z, _z, _f, _z, _f, _z, ctypes.POINTER(ctypes.c_ubyte), _z, ctypes.c_float, ctypes.c_uint, _f]    # the package forgets to say so
mo.simplifier.lib.meshopt_simplifyWithAttributes.restype = _z

TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
DROP = {"Teeth", "Tongue", "Lashes", "Whiskers", "Buckle"}
SHAPES = ("blinkL", "blinkR", "blink", "mouthOpen", "smile", "browDown")
BUDGET = 10000


class File:
    def __init__(self, path):
        b = Path(path).read_bytes(); n = struct.unpack("<I", b[12:16])[0]
        self.g, self.bin = json.loads(b[20:20 + n]), b[28 + n:]

    def raw(self, view):
        v = self.g["bufferViews"][view]; o = v.get("byteOffset", 0); return self.bin[o:o + v["byteLength"]]

    def acc(self, i):
        a = self.g["accessors"][i]; w = WIDE[a["type"]]; t = TYPES[a["componentType"]]
        d = np.zeros((a["count"], w), t) if "bufferView" not in a else np.frombuffer(self.raw(a["bufferView"]), t, a["count"] * w, a.get("byteOffset", 0)).reshape(-1, w).copy()
        if "sparse" in a:
            s = a["sparse"]; i = np.frombuffer(self.raw(s["indices"]["bufferView"]), TYPES[s["indices"]["componentType"]], s["count"])
            d[i] = np.frombuffer(self.raw(s["values"]["bufferView"]), t, s["count"] * w).reshape(-1, w)
        return d / np.iinfo(t).max if a.get("normalized") else d

    def image(self, tex):
        return Image.open(io.BytesIO(self.raw(self.g["images"][self.g["textures"][tex]["source"]]["bufferView"])))


def linear(c):
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055)


def light(src, out, lent):
    """lent: names of the clips it can borrow, which are left out."""
    f = File(src); g = f.g; parts, tiles = [], []
    for m in g["meshes"]:
        for p in m["primitives"]:
            mat = g["materials"][p["material"]]; name = mat["name"]
            if m["name"].startswith("Prop_") or name in DROP or m["name"] in DROP or (name == "Hair" and m["name"] == "Hair"):
                continue
            pbr = mat["pbrMetallicRoughness"]; at = p["attributes"]
            part = dict(name=name, idx=f.acc(p["indices"]).ravel().astype(np.uint32), **{k: f.acc(at[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0", "COLOR_0")})
            part["morph"] = {n: f.acc(t["POSITION"]) for n, t in zip(m.get("extras", {}).get("targetNames", []), p.get("targets", [])) if n in SHAPES}
            if name == "Skin":                                # a coarser shirt must not let the arm through
                names = [g["nodes"][i]["name"] for i in g["skins"][0]["joints"]]; bare = np.array([any(k in n for k in ("Head", "Neck", "Hand", "Foot", "Toe")) for n in names])
                own = (part["WEIGHTS_0"] * ~bare[part["JOINTS_0"].astype(int)]).sum(1, keepdims=True)
                part["POSITION"] = part["POSITION"] - part["NORMAL"] * .003 * own
            pic, factor = None, np.array(pbr.get("baseColorFactor", [1, 1, 1, 1]))
            if "baseColorTexture" in pbr:
                pic = f.image(pbr["baseColorTexture"]["index"])
                if mat.get("alphaMode"):                      # strands and stubble: keep what is mostly solid
                    a = np.asarray(pic.convert("RGBA").resize((256, 256)))[..., 3] / 255
                    uv = part["TEXCOORD_0"][part["idx"]].reshape(-1, 3, 2).mean(1) % 1
                    part["idx"] = part["idx"].reshape(-1, 3)[a[(uv[:, 1] * 255).astype(int), (uv[:, 0] * 255).astype(int)] > .45].ravel()
                    if not len(part["idx"]): continue
                pic = pic.convert("RGB")
                if "emissiveTexture" in mat:                      # eyes that shine
                    pic = Image.fromarray(np.maximum(np.asarray(pic), np.asarray(f.image(mat["emissiveTexture"]["index"]).convert("RGB").resize(pic.size))))
            t = part["POSITION"][part["idx"]].reshape(-1, 3, 3)
            area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum()
            size = 8 if pic is None else 1024 if name in ("Skin", "Fur") else 512 if area > .45 else 256 if area > .06 or name == "Skull" else 128
            if name == "Eyes": size = 128
            if pic is None:
                pic = Image.new("RGB", (8, 8), tuple(int(x * 255 + .5) for x in linear(factor[:3])))
            part.update(size=size, pic=pic, area=area, factor=factor); parts.append(part)

    # one picture: squares of 2^n fill a big square in reading order, largest first
    parts.sort(key=lambda p: -p["size"]); big = 2048; at = 0; sheet = Image.new("RGB", (big, big), (128, 128, 128)); used = [0, 0]
    for p in parts:
        n = p["size"]; k = at // 64; x = sum(((k >> 2 * b) & 1) << b for b in range(12)) * 8; y = sum(((k >> 2 * b + 1) & 1) << b for b in range(12)) * 8
        at += n * n; pad = 2 if n > 8 else 0
        q = np.asarray(p["pic"].resize((n - 2 * pad,) * 2, Image.LANCZOS)); sheet.paste(Image.fromarray(np.pad(q, ((pad, pad), (pad, pad), (0, 0)), mode="edge")), (x, y))
        p["to"] = (x + pad, y + pad, n - 2 * pad); used = [max(used[0], x + n), max(used[1], y + n)]
    sheet = sheet.crop((0, 0, *used))

    fine = lambda p: {"Skin": .22, "Eyes": .12, "Fur": .45, "Skull": .45, "Jaw": .45, "TeethUpper": .3, "TeethLower": .3}.get(p["name"], 1.0)
    total = sum(len(p["idx"]) for p in parts) / 3

    def thin(p, err):
        if p["name"] == "Lid":                                # folded away at rest, so it looks like nothing worth keeping
            return p["idx"]
        pos = p["POSITION"].astype(np.float32); e = err * fine(p)
        attr = np.hstack([p["NORMAL"], p["TEXCOORD_0"]]).astype(np.float32)
        dst = np.zeros(len(p["idx"]), np.uint32); w = np.array([.4 * e] * 3 + [30 * e] * 2, np.float32)
        k = mo.simplify_with_attributes(dst, p["idx"], pos, attr, w, target_index_count=12, target_error=e, options=mo.SIMPLIFY_ERROR_ABSOLUTE | mo.SIMPLIFY_PRUNE)
        return dst[:k]
    lo, hi = .0004, .02                                       # the error that just fits the budget
    for _ in range(9):
        mid = (lo * hi) ** .5; cut = [thin(p, mid) for p in parts]
        lo, hi = (mid, hi) if sum(map(len, cut)) / 3 > BUDGET else (lo, mid)
    cut = [thin(p, hi) for p in parts]

    cols = {k: [] for k in ("pos", "nor", "uv", "j", "w", "c")}; idx = []; morph = {n: [] for n in SHAPES if any(n in p["morph"] for p in parts)}; n0 = 0
    for p, i in zip(parts, cut):
        keep, i = np.unique(i, return_inverse=True); idx.append(i.ravel() + n0); n0 += len(keep)
        x, y, s = p["to"]; uv = np.clip(p["TEXCOORD_0"][keep], 0, 1) if s > 8 else np.full((len(keep), 2), .5)   # one plain colour: stay off the edge
        cols["uv"].append((np.array([x, y]) + uv * s) / used); cols["pos"].append(p["POSITION"][keep]); cols["nor"].append(p["NORMAL"][keep])
        cols["j"].append(p["JOINTS_0"][keep]); cols["w"].append(p["WEIGHTS_0"][keep]); cols["c"].append(p["COLOR_0"][keep])
        for n in morph: morph[n].append(p["morph"][n][keep] if n in p["morph"] else np.zeros((len(keep), 3)))
    c = {k: np.vstack(v) for k, v in cols.items()}; idx = np.concatenate(idx).astype(np.uint16)
    order = np.empty(n0, np.int64)                            # draw order that suits the vertex cache
    first = np.full(n0, len(idx)); np.minimum.at(first, idx, np.arange(len(idx))); rank = np.argsort(first); order[rank] = np.arange(n0)
    c = {k: v[rank] for k, v in c.items()}; idx = order[idx].astype(np.uint16)

    o = GLB(); o.g["asset"]["generator"] = "character-3d tools/ringan.py"
    joints = g["skins"][0]["joints"]; mesh_nodes = {i for i, n in enumerate(g["nodes"]) if "mesh" in n}; new = {i: k for k, i in enumerate(i for i in range(len(g["nodes"])) if i not in mesh_nodes)}
    for i in new:
        n = {k: v for k, v in g["nodes"][i].items() if k != "children"}
        if "children" in g["nodes"][i]: n["children"] = [new[c_] for c_ in g["nodes"][i]["children"] if c_ in new]
        o.g["nodes"].append(n)
    o.g["scenes"][0]["nodes"] = [new[i] for i in g["scenes"][0]["nodes"] if i in new]
    o.g["skins"].append(dict(joints=[new[j] for j in joints], skeleton=new[g["skins"][0].get("skeleton", joints[0])], inverseBindMatrices=o.acc(f.acc(g["skins"][0]["inverseBindMatrices"]).astype(np.float32), "MAT4")))
    b = io.BytesIO(); sheet.save(b, "JPEG", quality=84)
    o.g["images"].append(dict(bufferView=o.view(b.getvalue()), mimeType="image/jpeg")); o.g["textures"].append(dict(source=0, sampler=0))
    o.material("Light", dict(index=0), rough=.85, double=True)
    byte4 = lambda a, t, k: np.pad(np.round(a * k), ((0, 0), (0, 4 - a.shape[1]))).astype(t)
    w = np.round(c["w"] * 255).astype(int); w[np.arange(n0), c["w"].argmax(1)] += 255 - w.sum(1)
    j = c["j"].astype(np.uint8); j[w == 0] = 0

    def packed(a, kind, normalized=False, **k):
        i = o.acc(a, "VEC4", 34962, normalized=normalized)
        if kind == "VEC3": o.g["accessors"][i]["type"] = "VEC3"; o.g["bufferViews"][o.g["accessors"][i]["bufferView"]]["byteStride"] = 4 * a.dtype.itemsize
        return i
    prim = dict(material=0, indices=o.acc(idx, "SCALAR", 34963), attributes=dict(
        POSITION=o.acc(c["pos"].astype(np.float32), "VEC3", 34962, True), NORMAL=packed(byte4(c["nor"], np.int8, 127), "VEC3", True), TEXCOORD_0=o.acc(np.round(c["uv"] * 65535).astype(np.uint16), "VEC2", 34962, normalized=True),
        JOINTS_0=packed(j, "VEC4"), WEIGHTS_0=packed(w.astype(np.uint8), "VEC4", True), COLOR_0=packed(np.round(c["c"] * 255).astype(np.uint8), "VEC4", True)))
    m = dict(name="Body", primitives=[prim])
    if morph:
        prim["targets"] = [dict(POSITION=o.sparse(np.vstack(v)[rank])) for v in morph.values()]
        m["weights"] = [0] * len(morph); m["extras"] = dict(targetNames=list(morph))
    o.g["meshes"].append(m); o.g["nodes"].append(dict(name="Body", mesh=0, skin=0)); o.g["scenes"][0]["nodes"].append(len(o.g["nodes"]) - 1)
    o.g["extensionsUsed"] = o.g["extensionsRequired"] = ["KHR_mesh_quantization"]
    for a in g["animations"]:
        if a["name"] not in lent:
            seen = {}; n = dict(name=a["name"], samplers=[], channels=[], **({"extras": a["extras"]} if "extras" in a else {}))
            for ch in a["channels"]:
                s = a["samplers"][ch["sampler"]]; ids = []
                for k in ("input", "output"):
                    if s[k] not in seen:
                        q = g["accessors"][s[k]]; raw = np.frombuffer(f.raw(q["bufferView"]), TYPES[q["componentType"]], q["count"] * WIDE[q["type"]]).reshape(-1, WIDE[q["type"]])
                        seen[s[k]] = o.acc(raw, q["type"], bounds=k == "input", normalized=q.get("normalized", False))
                    ids.append(seen[s[k]])
                n["samplers"].append(dict(input=ids[0], output=ids[1], interpolation="LINEAR")); n["channels"].append(dict(sampler=len(n["samplers"]) - 1, target=dict(node=new[ch["target"]["node"]], path=ch["target"]["path"])))
            o.g["animations"].append(n)
    o.save(out)
    print(f"{Path(out).stem:22s} {Path(out).stat().st_size // 1024:5d} KB  {len(idx) // 3} dari {total:.0f} segitiga  gambar {used[0]}x{used[1]} {len(b.getvalue()) // 1024} KB  selisih {hi * 1000:.1f} mm", flush=True)


if __name__ == "__main__":
    src, out, *names = sys.argv[1:]; Path(out).mkdir(parents=True, exist_ok=True)
    him = File(f"{src}/character.glb").g; bones = lambda g: [g["nodes"][j]["name"] for j in g["skins"][0]["joints"]]; clips = {a["name"] for a in him["animations"]}
    for p in sorted(Path(src).glob("*.glb")):
        f = File(p)
        if "skins" not in f.g or (names and p.stem not in names): continue
        child = any(a["name"] == "Idle" and a.get("extras", {}).get("peaceful") for a in f.g["animations"])       # shorter: sits in his own way
        light(p, f"{out}/{p.stem}.glb", set() if bones(f.g) != bones(him) else clips - {"Idle", "SitDown", "SitIdle", "StandUp"} if child else clips)
