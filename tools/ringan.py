"""Light copies of the characters, for scenes full of people. python3 ringan.py assets out-folder [name...]

One mesh, one picture, about a sixth of the triangles and half a megabyte. People keep the bones of
character.glb and bring no clips: `Character.light()` lends them his. Ghosts and animals keep their own.
With --fine: for a strong computer and seen from close by. Three times the triangles, the face in its own
sharp picture, and hair and beard as see-through strands in a second mesh.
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

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "character")]
from glb import GLB

_f, _u, _z = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint), ctypes.c_size_t
mo.simplifier.lib.meshopt_simplifyWithAttributes.argtypes = [_u, _u, _z, _f, _z, _z, _f, _z, _f, _z, ctypes.POINTER(ctypes.c_ubyte), _z, ctypes.c_float, ctypes.c_uint, _f]    # the package forgets to say so
mo.simplifier.lib.meshopt_simplifyWithAttributes.restype = _z

TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
DROP = {"Teeth", "Tongue", "Lashes", "Whiskers", "Buckle"}
SHAPES = ("blinkL", "blinkR", "blink", "mouthOpen", "smile", "browDown")
BUDGET = 10000
FINE = False
STRANDS = {"Hair", "HairCap", "Beard", "Moustache", "Locks"}      # with FINE: kept see-through
# those that need more than the usual care: more triangles, parts kept finer, and a collar: on which part, above which height
CARE = {**{f"anak-sd-{n}": dict(budget=14800, smile=.62, fine=dict(Skin=.12, BagStrap=.25, Shirt=.42, Collar=.45, Tie=.5, Skirt=1.4, Locks=.45, HairClip=.12, HairTie=.3, HairCap=.55), lids=True, pad=8, sharp={"Locks"}) for n in ("cepak", "poni", "kuncir", "bob")},      # round faces that are seen from close by
        "ular-welang": dict(budget=9000), **{n: dict(budget=13000, cap=.045, leave={"Bulu"}, fine=dict(Kepala=.3, Emas=.4, Teeth=.35, Daun=2., Ranting=2.)) for n in ("buto-ijo-klasik", "buto-ijo-raksasa", "buto-ijo-hutan", "genderuwo-hutan", "genderuwo-beringin", "genderuwo-pendekar")}, **{f"ular-{n}": dict(budget=9000) for n in ("sanca", "naga", "kobra")}, "ibu-kos": dict(budget=15000, fine=dict(Robe=.3, Collar=.01, Bow=.12, RollerA=.6, RollerB=.6, RollerC=.6), collar=("Robe", 1.2)),
        **{f"banaspati-{n}": dict(budget=b, cap=.06, shine=True, fine=dict(Kepala=.3, Teeth=.5, Api=1.6, Kuku=.6)) for n, b in (("kepala", 13000), ("merangkak", 19000), ("raksasa", 20000))},
        **{f"pembunuh-{n}": dict(budget=12500, fine=dict(Mask=.12, Skin=.15)) for n in ("jubah", "taktis", "compang")}, **{f"biarawati-{n}": dict(budget=11500, fine=dict(Skin=.22, Wimpel=.35, Beads=.4, Kalung=.4, Untaian=.4)) for n in ("retak", "cakar", "bayangan")},
        **{n: dict(budget=12500, fine=dict(Skin=.12, HairCap=.4)) for n in ("character", *(f"pemuda-{k}" for k in ("batik", "koko", "komuter", "kuli", "ojol", "pedagang", "pns", "pramuka", "satpam", "sma", "surjan")))},
        **{f"rangda-{n}": dict(budget=15800, cap=.045, fine=dict(Kepala=.3, Emas=.12, Teeth=.15)) for n in ("calonarang", "pura", "murka")},
        "bayi": dict(budget=15000, fine=dict(Skin=.1, Hijab=.2), lids=True),
        "adik": dict(budget=18500, fine=dict(Skin=.12), lids=True, smile=.62), "pemain-ojol": dict(budget=22000), "kakek-darmo": dict(budget=8500),
        "bapak-petani": dict(budget=13500), "anak-sma": dict(budget=14000), "pemulung": dict(budget=14000),
        **{f"mbak-{n}": dict(budget=14000) for n in ("kardigan-biru", "kardigan-pink", "rajut-krem", "sweter-biru", "hijab-cokelat", "terakota", "kaus-garis", "kebaya", "mustard", "kaus-hitam", "jamu")}}
# further light copies with some parts left out: the copy's name -> (whose, without)
ALSO = {"pemain-ojol": ("pengemudi-ojol", set())}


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


def collar(parts, name, low, around=72):
    """A lace band over the neckline. It hides a jagged cut and closes the gap to the skin."""
    robe, skin = (next(p for p in parts if p["name"] == n) for n in (name, "Skin")); pos = robe["POSITION"]
    same = np.unique(pos.round(5), axis=0, return_inverse=True)[1].ravel(); e = np.sort(same[robe["idx"]].reshape(-1, 3)[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1)
    e, n = np.unique(e, axis=0, return_counts=True); hem = pos[np.isin(same, e[n == 1]) & (pos[:, 1] > low)]; mid = (hem.min(0) + hem.max(0)) / 2
    turn = np.arctan2(hem[:, 0] - mid[0], hem[:, 2] - mid[2]); at = np.arange(around) * 2 * np.pi / around; line = []
    for a in at:                                              # the open edge, evened out
        w = np.exp(-(np.angle(np.exp(1j * (turn - a))) / .13) ** 2); line.append((hem * w[:, None]).sum(0) / w.sum())
    line = np.array(line); close = lambda p, v: ((p["POSITION"][None] - v[:, None]) ** 2).sum(2).argmin(1)
    on = close(robe, line); up = skin["NORMAL"][close(skin, line)]; up = sum(np.roll(up, k, 0) for k in range(-4, 5)); up /= np.linalg.norm(up, axis=1, keepdims=True)
    along = np.roll(line, -1, 0) - np.roll(line, 1, 0); side = np.cross(up, along); side /= np.linalg.norm(side, axis=1, keepdims=True); side *= np.sign((side * (line - mid)).sum(1))[:, None]
    even = lambda x: sum(np.roll(x, k, 0) for k in range(-2, 3)) / 5

    def lay(v):                                               # put a line on top of the cloth, which folds in at its edge
        near = ((pos[None] - v[:, None]) ** 2).sum(2) < .02 ** 2
        return v + up * even(np.array([((pos[m] - q) @ n).max(initial=0) for m, q, n in zip(near, v, up)]))[:, None]
    wave = .002 * np.sin(at * 18)[:, None]; s = close(skin, line - side * .02); n = skin["NORMAL"][s]; inner = line - side * .02; inner = even(inner - n * (((inner - skin["POSITION"][s]) * n).sum(1, keepdims=True)))
    line, outer = lay(line), lay(line + side * .018)
    rows = [inner - up * .012, inner + up * .003, line - side * .004 + up * .009, (line + outer) / 2 + up * .005, outer + side * wave + up * .001]
    flat = np.vstack(rows); k = np.arange(around); q = np.roll(k, -1); idx = np.concatenate([np.stack([k + r, k + r + around, q + r, q + r, k + r + around, q + r + around], 1).ravel() for r in range(0, around * (len(rows) - 1), around)])
    f = flat[idx].reshape(-1, 3, 3); g = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])
    if (g * np.tile(up, (len(rows) - 1, 1)).repeat(2, 0)).sum() < 0: idx = idx.reshape(-1, 3)[:, ::-1].ravel(); g = -g
    nor = np.zeros_like(flat); np.add.at(nor, idx, g.repeat(3, 0)); nor /= np.linalg.norm(nor, axis=1, keepdims=True); on = np.tile(on, len(rows))
    return dict(name="Collar", idx=idx.astype(np.uint32), POSITION=flat, NORMAL=nor, TEXCOORD_0=np.full((len(flat), 2), .5), JOINTS_0=robe["JOINTS_0"][on], WEIGHTS_0=robe["WEIGHTS_0"][on], COLOR_0=np.ones((len(flat), 4)), morph={},
                size=8, pic=Image.new("RGB", (8, 8), (244, 243, 238)), area=0, factor=np.ones(4))


def face(skin, names):
    """Cut the face out of the skin: its own part, with that corner of the picture at full size."""
    head = names.index("Head"); on = (skin["WEIGHTS_0"] * (skin["JOINTS_0"] == head)).sum(1) > .5
    t = skin["idx"].reshape(-1, 3); uv = skin["TEXCOORD_0"]; mine = on[t].all(1)
    pos = skin["POSITION"]; front = pos[:, 2] > np.median(pos[on][:, 2]); core = uv[t[mine & front[t].all(1)]].reshape(-1, 2)
    lo, hi = np.quantile(core, .02, 0), np.quantile(core, .98, 0); lo, hi = np.maximum(lo - .01, 0), np.minimum(hi + .01, 1); side = max(hi - lo)
    if side > .6: return []
    mine &= ((uv[t] >= lo) & (uv[t] <= hi)).all((1, 2)); w, h = skin["pic"].size
    pic = skin["pic"].crop((int(lo[0] * w), int(lo[1] * h), int(np.ceil(hi[0] * w)), int(np.ceil(hi[1] * h))))
    edge = np.zeros(len(uv), bool); edge[np.intersect1d(t[mine], t[~mine])] = True
    mate = {}                                                 # doubled points along a seam belong to the edge too
    for i in np.flatnonzero(edge): mate[tuple(np.round(pos[i], 5))] = True
    edge |= np.fromiter((tuple(q) in mate for q in np.round(pos, 5)), bool, len(pos))
    a = np.array([int(lo[0] * w) / w, int(lo[1] * h) / h]); b = np.array([np.ceil(hi[0] * w) / w, np.ceil(hi[1] * h) / h])
    cut = {**skin, "name": "Face", "idx": t[mine].ravel(), "TEXCOORD_0": (uv - a) / (b - a), "pic": pic, "edge": edge}
    skin["idx"] = t[~mine].ravel(); skin["edge"] = edge
    return [cut]


def hair(o, strands):
    """Hair and beard with their see-through strands: a mesh of its own named Hair, one picture."""
    strands.sort(key=lambda p: -p["size"]); big = max(p["size"] for p in strands); wide = big + (big // 2 if len(strands) > 1 else 0)
    sheet = Image.new("RGBA", (wide, big)); at = [(0, 0), (big, 0), (big, big // 2)]; cols = {k: [] for k in ("p", "n", "u", "j", "w", "c")}; idx = []; n0 = 0
    for p, (x, y) in zip(strands, at):
        n = big if x == 0 else big // 2; sheet.paste(p["strand"].resize((n, n), Image.LANCZOS), (x, y)); f = p["factor"][:3]
        pos = p["POSITION"].astype(np.float32); e = .0009; dst = np.zeros(len(p["idx"]), np.uint32)
        k = mo.simplify_with_attributes(dst, p["idx"], pos, np.hstack([p["NORMAL"], p["TEXCOORD_0"]]).astype(np.float32), np.array([.0004] * 3 + [.03] * 2, np.float32), target_index_count=12, target_error=e, options=mo.SIMPLIFY_ERROR_ABSOLUTE)
        keep, i = np.unique(dst[:k], return_inverse=True); idx.append(i.ravel() + n0); n0 += len(keep)
        cols["p"].append(pos[keep]); cols["n"].append(p["NORMAL"][keep]); cols["u"].append((np.array([x, y]) + np.clip(p["TEXCOORD_0"][keep], .002, .998) * n) / (wide, big))
        cols["j"].append(p["JOINTS_0"][keep]); cols["w"].append(p["WEIGHTS_0"][keep]); cols["c"].append(p["COLOR_0"][keep] * [*f, 1])
    c = {k: np.vstack(v) for k, v in cols.items()}; b = io.BytesIO(); sheet.save(b, "PNG")
    o.g["images"].append(dict(bufferView=o.view(b.getvalue()), mimeType="image/png")); o.g["textures"].append(dict(source=len(o.g["images"]) - 1, sampler=0))
    o.g["materials"].append(dict(name="Hair", alphaMode="MASK", alphaCutoff=.42, doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.6, baseColorTexture=dict(index=len(o.g["textures"]) - 1))))
    w = np.round(c["w"] * 255).astype(int); w[np.arange(n0), c["w"].argmax(1)] += 255 - w.sum(1)
    prim = dict(material=len(o.g["materials"]) - 1, indices=o.acc(np.concatenate(idx).astype(np.uint16), "SCALAR", 34963), attributes=dict(
        POSITION=o.acc(c["p"].astype(np.float32), "VEC3", 34962, True), NORMAL=o.acc(c["n"].astype(np.float32), "VEC3", 34962), TEXCOORD_0=o.acc(c["u"].astype(np.float32), "VEC2", 34962),
        JOINTS_0=o.acc(c["j"].astype(np.uint8), "VEC4", 34962), WEIGHTS_0=o.acc(w.astype(np.uint8), "VEC4", 34962, normalized=True), COLOR_0=o.acc(np.round(np.clip(c["c"], 0, 1) * 255).astype(np.uint8), "VEC4", 34962, normalized=True)))
    o.g["meshes"].append(dict(name="Hair", primitives=[prim])); o.g["nodes"].append(dict(name="Hair", mesh=len(o.g["meshes"]) - 1, skin=0)); o.g["scenes"][0]["nodes"].append(len(o.g["nodes"]) - 1)


def light(src, out, lent):
    """lent: names of the clips it can borrow, which are left out."""
    f = File(src); g = f.g; parts = []; care = CARE.get(Path(out).stem, {}); without = (DROP - {"Teeth"} if "shine" in care or any(m["name"] == "Kepala" for m in g["meshes"]) else DROP) | ALSO.get(Path(out).stem, ("", set()))[1] | care.get("leave", set())
    for m in g["meshes"]:
        for p in m["primitives"]:
            mat = g["materials"][p["material"]]; name = mat["name"]
            if m["name"].startswith("Prop_") and not m["name"].startswith("Prop_Cane") or name in without or m["name"] in without or (name == "Hair" and m["name"] == "Hair"):
                continue
            pbr = mat["pbrMetallicRoughness"]
            if mat.get("alphaMode") == "BLEND" and pbr.get("baseColorFactor", [1] * 4)[3] < .5:
                continue                                      # clear glass: one plain picture can't be seen through
            at = p["attributes"]
            part = dict(name=name, idx=f.acc(p["indices"]).ravel().astype(np.uint32), **{k: f.acc(at[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0", "COLOR_0")})
            part["morph"] = {n: f.acc(t["POSITION"]) for n, t in zip(m.get("extras", {}).get("targetNames", []), p.get("targets", [])) if n in SHAPES}
            if "smile" in care and "smile" in part["morph"]: part["morph"]["smile"] = part["morph"]["smile"] * care["smile"]      # she also frowns with it, further than the lips can close
            if "lids" in care and name == "Skin":             # closed eyes seen from close by: no shade from the fold that the lids come out of
                far = np.maximum(*(np.linalg.norm(part["morph"][n], axis=1) for n in ("blinkL", "blinkR"))); k = np.clip(far / (.25 * far.max()), 0, 1)[:, None]; part["COLOR_0"] = part["COLOR_0"] * (1 - k) + np.maximum(part["COLOR_0"], .92) * k
            if m["name"] == "Hair":                           # locks seen edge on must not pick up the blurred colours of the clothes: only the middle of each strand picture
                u = part["TEXCOORD_0"][:, 0] * 4; mid = np.clip(np.floor(u), 0, 3) + .5; part["TEXCOORD_0"] = np.stack([(mid + (u - mid) * .2) / 4, part["TEXCOORD_0"][:, 1]], 1)
            if name == "Skin":                                # a coarser shirt must not let the arm through
                names = [g["nodes"][i]["name"] for i in g["skins"][0]["joints"]]; bare = np.array([any(k in n for k in ("Head", "Neck", "Hand", "Foot", "Toe")) for n in names])
                own = (part["WEIGHTS_0"] * ~bare[part["JOINTS_0"].astype(int)]).sum(1, keepdims=True)
                part["POSITION"] = part["POSITION"] - part["NORMAL"] * .003 * own
            pic, own, factor = None, None, np.array(pbr.get("baseColorFactor", [1, 1, 1, 1]))
            if "baseColorTexture" in pbr:
                pic = f.image(pbr["baseColorTexture"]["index"])
                if FINE and mat.get("alphaMode") == "MASK" and name in STRANDS:
                    part["strand"] = pic.convert("RGBA")
                elif mat.get("alphaMode"):                      # strands and stubble: keep what is mostly solid
                    a = np.asarray(pic.convert("RGBA").resize((256, 256)))[..., 3] / 255
                    uv = part["TEXCOORD_0"][part["idx"]].reshape(-1, 3, 2).mean(1) % 1
                    part["idx"] = part["idx"].reshape(-1, 3)[a[(uv[:, 1] * 255).astype(int), (uv[:, 0] * 255).astype(int)] > .45].ravel()
                    if not len(part["idx"]): continue
                pic = pic.convert("RGB")
                if "emissiveTexture" in mat and "shine" in care:  # fire and embers: a second picture of the same layout
                    own = Image.fromarray((np.asarray(f.image(mat["emissiveTexture"]["index"]).convert("RGB")) * np.array(mat.get("emissiveFactor", [1, 1, 1]))).astype(np.uint8))
                elif "emissiveTexture" in mat:                    # eyes that shine
                    pic = Image.fromarray(np.maximum(np.asarray(pic), np.asarray(f.image(mat["emissiveTexture"]["index"]).convert("RGB").resize(pic.size))))
            t = part["POSITION"][part["idx"]].reshape(-1, 3, 3)
            area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum()
            size = 8 if pic is None else 1024 if name in ("Skin", "Fur") else 512 if area > .45 else 256 if area > .06 or name == "Skull" else 128
            if name == "Eyes": size = 128
            if name in care.get("sharp", ()): size = 1024
            if name == "Feathers": size = 1024                  # birds are small, but looked at from close by
            if name.startswith(("Wing", "Covert", "Tail")) and pic is not None: size = 256
            if pic is None:
                pic = Image.new("RGB", (8, 8), tuple(int(x * 255 + .5) for x in linear(factor[:3])))
            if FINE and pic.size != (8, 8) and size < 1024: size *= 2
            part.update(size=size, pic=pic, own=own, area=area, factor=factor); parts.append(part)
            if FINE and name == "Skin": parts.extend(face(part, [g["nodes"][i]["name"] for i in g["skins"][0]["joints"]]))

    if "collar" in care: parts.append(collar(parts, *care["collar"]))

    strands = [p for p in parts if "strand" in p]; parts = [p for p in parts if "strand" not in p]
    while FINE and sum(p["size"] ** 2 for p in parts) > 2048 ** 2:                 # clothes give way, the face doesn't
        max((p for p in parts if p["name"] not in ("Skin", "Face")), key=lambda p: (p["size"], -p["area"]))["size"] //= 2

    # one picture: squares of 2^n fill a big square in reading order, largest first
    parts.sort(key=lambda p: (-p["size"], p["name"] != "Skin")); big = 2048; at = 0; sheet = Image.new("RGB", (big, big), (128, 128, 128)); lit = Image.new("RGB", (big, big)); used = [0, 0]
    for p in parts:
        n = p["size"]; k = at // 64; x = sum(((k >> 2 * b) & 1) << b for b in range(12)) * 8; y = sum(((k >> 2 * b + 1) & 1) << b for b in range(12)) * 8
        at += n * n; pad = care.get("pad", 2) if n > 8 else 0
        for on, pic in ((sheet, p["pic"]), (lit, p["own"])):
            if pic: q = np.asarray(pic.resize((n - 2 * pad,) * 2, Image.LANCZOS)); on.paste(Image.fromarray(np.pad(q, ((pad, pad), (pad, pad), (0, 0)), mode="edge")), (x, y))
        p["to"] = (x + pad, y + pad, n - 2 * pad); used = [max(used[0], x + n), max(used[1], y + n)]
    assert max(used) <= big, f"{Path(out).stem}: the pictures don't fit"
    sheet = sheet.crop((0, 0, *used))

    fine = lambda p: {"Skin": .22, "Face": .12, "Eyes": .12, "Fur": .45, "Skull": .45, "Jaw": .45, "TeethUpper": .3, "TeethLower": .3, **care.get("fine", {})}.get(p["name"], 1.0)
    total = sum(len(p["idx"]) for p in parts) / 3

    def thin(p, err):
        if p["name"] == "Lid":                                # folded away at rest, so it looks like nothing worth keeping
            return p["idx"]
        pos = p["POSITION"].astype(np.float32); e = err * fine(p)
        attr = np.hstack([p["NORMAL"], p["TEXCOORD_0"]]).astype(np.float32)
        dst = np.zeros(len(p["idx"]), np.uint32); w = np.array([.4 * e] * 3 + [30 * e] * 2, np.float32)
        lips = np.linalg.norm(p["morph"]["smile"], axis=1) if "smile" in p["morph"] else np.zeros(len(pos)); keep = lips > max(.2 * lips.max(), 1e-6)   # else the inside of the mouth shows at its corners
        if "lids" in care and "blinkL" in p["morph"]: keep |= np.maximum(*(np.linalg.norm(p["morph"][n], axis=1) for n in ("blinkL", "blinkR"))) > .0008
        if "edge" in p: keep |= p["edge"]
        keep = keep.astype(np.uint8)
        k = mo.simplify_with_attributes(dst, p["idx"], pos, attr, w, vertex_lock=keep, target_index_count=12, target_error=e, options=mo.SIMPLIFY_ERROR_ABSOLUTE | mo.SIMPLIFY_PRUNE)
        return dst[:k]
    lo, hi = .0004, care.get("cap", .02)                                       # the error that just fits the budget
    for _ in range(9):
        mid = (lo * hi) ** .5; cut = [thin(p, mid) for p in parts]
        lo, hi = (mid, hi) if sum(map(len, cut)) / 3 > (BUDGET if FINE else care.get("budget", BUDGET)) else (lo, mid)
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
    b = io.BytesIO(); sheet.save(b, "JPEG", quality=90 if FINE else 84)
    if b.tell() > 390_000 and not FINE: b = io.BytesIO(); sheet.save(b, "JPEG", quality=78)      # a very busy picture: keep the file under a megabyte
    o.g["images"].append(dict(bufferView=o.view(b.getvalue()), mimeType="image/jpeg")); o.g["textures"].append(dict(source=0, sampler=0))
    o.material("Light", dict(index=0), rough=.85, double=True)
    if FINE:                                                  # where each part sits in the picture, as fractions, and whether it is skin
        o.g["materials"][0]["extras"] = dict(parts=[[round(v, 5) for v in (p["to"][0] / used[0], p["to"][1] / used[1], (p["to"][0] + p["to"][2]) / used[0], (p["to"][1] + p["to"][2]) / used[1])] + [int(p["name"] in ("Skin", "Face"))] for p in parts if p["size"] > 8])
    if "shine" in care:
        o.g["materials"][0].update(emissiveTexture=o.texture(lit.crop((0, 0, *used)).resize((used[0] // 2, used[1] // 2), Image.LANCZOS), quality=80), emissiveFactor=[1, 1, 1])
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
    if strands: hair(o, strands)
    o.g["extensionsUsed"] = o.g["extensionsRequired"] = ["KHR_mesh_quantization"]
    for a in g.get("animations", []):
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
            o.g.setdefault("animations", []).append(n)
    o.save(out)
    print(f"{Path(out).stem:22s} {Path(out).stat().st_size // 1024:5d} KB  {len(idx) // 3} dari {total:.0f} segitiga  gambar {used[0]}x{used[1]} {len(b.getvalue()) // 1024} KB  selisih {hi * 1000:.1f} mm", flush=True)


if __name__ == "__main__":
    if "--fine" in sys.argv: sys.argv.remove("--fine"); FINE = True; BUDGET = 30000
    src, out, *names = sys.argv[1:]; Path(out).mkdir(parents=True, exist_ok=True)
    him = File(f"{src}/character.glb").g; bones = lambda g: [g["nodes"][j]["name"] for j in g["skins"][0]["joints"]]; clips = {a["name"] for a in him.get("animations", [])}
    for p in sorted(Path(src).glob("*.glb")):
        f = File(p)
        if "skins" not in f.g: continue
        child = any(a["name"] == "Idle" and a.get("extras", {}).get("peaceful") for a in f.g.get("animations", []))       # shorter: sits in his own way
        own = {a["name"] for a in f.g.get("animations", []) if any(b["extras"].get("own") for b in f.g["animations"])}       # giants keep what a fight needs
        staff = {a["name"] for a in f.g.get("animations", []) if a.get("extras", {}).get("prop") == "Cane"}       # he walks and sits leaning on it
        for name in (p.stem, *(k for k, (of, _) in ALSO.items() if of == p.stem)):
            if not names or name in names: light(p, f"{out}/{name}.glb", ({"Dance", "Wave", "HandsUp", "Jump"} if "Kick" in own else set()) if bones(f.g) != bones(him) else set() if any(a["name"] == "Walk" and a["extras"].get("own") for a in f.g.get("animations", [])) else clips - {"Idle", "SitDown", "SitIdle", "StandUp"} if child else clips - staff)
