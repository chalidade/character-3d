"""The engine for close-up copies. Of the main character: python3 nyata.py ../../assets/character.glb ../../assets/pemuda-detail.glb
Of anybody else in characters/: python3 nyata.py ../../assets/ibu.glb ../../assets/ibu-detail.glb

Same person, same bones, same face shapes, made from the finished model alone: finer triangles, a skin picture in which
the face gets most of the room (pores, single brow hairs, lip creases), finer hair, eyes with depth, and stitched cloth.
Every person here is a shape of one body, so a place in the skin picture is the same place on every face: where the main
character has his lips, all have theirs. Age, sex and beard come from characters/<name>.json; `detail` there overrules them.
Brings no clips: `Character.load(file, { clips: pemuda })` lends him those of character.glb.
"""
import json
import sys
import tempfile
import zlib
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import nyata_kain
import nyata_kulit
import nyata_mata
import nyata_rambut
import nyata_sandang
from film import film
from glb import GLB
from ringan import File
from subdiv import Mesh, edges, loop, normals, raster

WIDE = 4096                                                  # side of the skin picture


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


HOME = Path(__file__).parent
MAIN = HOME.parent.parent / "assets/character.glb"           # whose face the places in nyata_kulit.py were measured on


def know(name):
    """What the skin has to know about a person."""
    d = json.loads((HOME / "characters" / f"{name}.json").read_text()); t = d["targets"]; macro = {k: v for k, v in t.items() if k.startswith("macrodetails/")}
    old = sum(v for k, v in macro.items() if "-old" in k and "universal" not in k); rng = np.random.default_rng(zlib.crc32(name.encode()))
    return dict(dict(woman=any("female" in k for k in macro), age=min(old, 1.), beard=bool(d.get("beard")), iron=60,
                     moles=[(rng.choice([-1, 1]) * rng.uniform(.02, .055), y, rng.uniform(3, 5)) for y in rng.permutation([1.52, 1.572, 1.60])[:2]]), **d.get("detail", {}))


def places(uv):
    """Where each of these places of the skin picture lies on the main character."""
    m = Part(File(MAIN), "Body").mesh; at = np.zeros((len(m.uv), 3)); at[m.uvt.ravel()] = m.pos[m.tri.ravel()]; k = 2048
    pic, hit = raster(m.uv, m.uvt, at, k); q = np.clip(np.round(uv * k - .5).astype(int), 0, k - 1); return pic[q[:, 1], q[:, 0]]


def atlas(m):
    """New places in the skin picture: the head spread out, most room round eyes, nose and mouth; hands, arms and neck beside it."""
    n = len(m.uv); e = m.uvt[:, [0, 1, 1, 2]].reshape(-1, 2)
    part = connected_components(coo_matrix((np.ones(len(e)), e.T), (n, n)), directed=False)[1]
    out = np.zeros((n, 2)); head = np.bincount(part).argmax(); on = part == head; u, v = m.uv[on].T
    d = v - .5165
    out[on, 0] = 24 + np.interp(u, [.63, .78, .93, 1.], [0, 330, 1680, 2050])
    out[on, 1] = 2048 + np.sign(d) * np.interp(np.abs(d), [0, .12, .17, .345], [0, 1080, 1380, 1990])
    for less in np.arange(1, .3, -.04):                     # bare legs and feet need room too: then everything beside the head shrinks
        boxes = []
        for p in range(part.max() + 1):
            if p == head: continue
            q = m.uv[part == p]; lo, hi = q.min(0), q.max(0); mid = (lo + hi) / 2
            k = (4500 if mid[1] > .84 and .36 < mid[0] < .8 else 5000 if (hi - lo)[1] < .12 and mid[1] < .25 else 3000) * less
            boxes.append((p, lo, (hi - lo) * k, k))
        x, y, row = 2130, 24, 0
        for p, lo, size, k in sorted(boxes, key=lambda b: -b[2][1]):
            if x + size[0] > WIDE - 16: x, y, row = 2130, y + row + 28, 0
            out[part == p] = (m.uv[part == p] - lo) * k + [x, y]; x += size[0] + 28; row = max(row, size[1])
        if y + row < WIDE: break
    else: raise ValueError("the skin picture is full")
    return out / WIDE


class Part:
    def __init__(self, f, name):
        self.name = name; m = next(m for m in f.g["meshes"] if m["name"] == name); p = m["primitives"][0]; a = {k: f.acc(v) for k, v in p["attributes"].items()}
        self.names = m.get("extras", {}).get("targetNames", []); self.mesh = Mesh(a["POSITION"], a["TEXCOORD_0"], f.acc(p["indices"]).reshape(-1, 3).astype(int)); s = self.mesh.share
        w = np.zeros((len(a["POSITION"]), 52)); np.put_along_axis(w, a["JOINTS_0"].astype(int), a["WEIGHTS_0"], 1); w = np.zeros_like(w) if w is None else w
        w[:] = 0
        for k in range(4): np.add.at(w, (np.arange(len(w)), a["JOINTS_0"][:, k].astype(int)), a["WEIGHTS_0"][:, k])
        self.w = s(w); self.normal = s(a["NORMAL"]); self.shapes = {n: s(f.acc(t["POSITION"])) for n, t in zip(self.names, p.get("targets", []))}; self.material = f.g["materials"][p["material"]]

    def finer(self, exact=6):
        self.mesh, move = loop(self.mesh, exact); self.w = np.clip(move(self.w, False), 0, None); self.w /= self.w.sum(1, keepdims=True)
        self.shapes = {n: move(d) for n, d in self.shapes.items()}; self.normal = normals(self.mesh.pos, self.mesh.tri); return self

    def put(self, g, material):
        m = self.mesh; uv = m.uv * [1, -1] + [0, 1]              # the writer turns pictures upside down
        morphs = {n: (d, normals(m.pos + d, m.tri) - self.normal) for n, d in self.shapes.items()} or None
        g.mesh(self.name, m.pos, uv, list(zip(m.tri, m.uvt)), self.w, material, self.normal, morphs)


def expressions(body):
    """More face shapes, made from the ones he has: each side by itself, and a few the first set lacks."""
    for s in body:
        x = s.mesh.pos[:, 0]; left = smooth(x, -.012, .012)[:, None]
        for n in ("smile", "browUp", "browDown", "sneer", "squint"):
            if n in s.shapes: s.shapes[f"{n}L"], s.shapes[f"{n}R"] = s.shapes[n] * left, s.shapes[n] * (1 - left)


def cheeks(body, can, times):
    """The coarse cheeks have dents that read as dirt in low sun: iron them, not the lips, nose and lids."""
    m = body.mesh; x, y, z = np.abs(can[:, 0]), can[:, 1], can[:, 2]; w = smooth(x, .026, .036) * (1 - smooth(x, .070, .080)) * smooth(y, 1.515, 1.535) * (1 - smooth(y, 1.588, 1.602)) * smooth(z, .04, .07) * (np.linalg.norm(can, axis=1) > 0)
    u = edges(m.tri)[0]; n = len(m.pos); near = coo_matrix((np.ones(2 * len(u)), (u.T.ravel(), u[:, ::-1].T.ravel())), (n, n)).tocsr(); deg = np.maximum(np.asarray(near.sum(1)), 1)
    for _ in range(times):                                   # in and back out again, so that round cheeks stay round
        for k in (.5, -.46): m.pos += k * w[:, None] * (near @ m.pos / deg - m.pos)
    body.normal = normals(m.pos, m.tri)


def main(src, out, bare=None):
    """bare: the same person built without make-up. The skin is read from that one, and the make-up goes on top at the end."""
    name = Path(src).stem; who = None if name == MAIN.stem else know(name); f = File(src); g = GLB(); g.g["asset"]["generator"] = "character-3d tools/character/nyata.py"
    joints = f.g["skins"][0]["joints"]; nodes = f.g["nodes"]; g.g["nodes"] = [dict(n) for n in nodes[:len(joints)]]; g.joint0 = 0; assert joints == list(range(len(joints)))
    g.g["scenes"][0]["nodes"] = [i for i in f.g["scenes"][0]["nodes"] if i < len(joints)]
    g.g["skins"].append(dict(f.g["skins"][0], inverseBindMatrices=g.acc(f.acc(f.g["skins"][0]["inverseBindMatrices"]).astype(np.float32), "MAT4")))
    part = {m["name"]: Part(f, m["name"]) for m in f.g["meshes"]}; pic = lambda n, k="baseColorTexture": np.asarray(f.image(part[n].material["pbrMetallicRoughness"].get(k, part[n].material.get(k))["index"]))
    bone = {n["name"]: i for i, n in enumerate(g.g["nodes"])}
    body = part["Body"].finer(); old = body.mesh.uv.copy(); body.mesh.uv = atlas(body.mesh)
    per = np.zeros((len(body.mesh.uv), 3)); per[body.mesh.uvt.ravel()] = body.mesh.pos[body.mesh.tri.ravel()]
    dark = np.zeros((len(per), 1))
    if who:
        who["cover"] = "Hijab" in part; locks = [part[n].mesh.pos for n in ("Locks", "Hair") if n in part]
        if locks: dark[body.mesh.uvt.ravel(), 0] = (1 - smooth(cKDTree(np.concatenate(locks)).query(body.mesh.pos)[0], .004, .013))[body.mesh.tri.ravel()]
        per = places(old); can = np.zeros_like(body.mesh.pos); can[body.mesh.tri.ravel()] = per[body.mesh.uvt.ravel()]
        lip = (np.abs(can - [0, 1.5505, .154]) < [.012, .004, .012]).all(1); who["lips"] = (body.mesh.pos - can)[lip].mean(0) * [0, 1, 1]      # how far away his lips are from the main character's
        cheeks(body, can, who["iron"])
    nor = np.zeros_like(per); nor[body.mesh.uvt.ravel()] = body.normal[body.mesh.tri.ravel()]
    hand = np.zeros((len(per), 1)); hand[body.mesh.uvt.ravel(), 0] = body.w[:, [i for n, i in bone.items() if "Hand" in n]].sum(1)[body.mesh.tri.ravel()]
    tip = np.zeros((len(per), 1)); tip[body.mesh.uvt.ravel(), 0] = body.w[:, [i for n, i in bone.items() if n.endswith("3") and "Hand" in n]].sum(1)[body.mesh.tri.ravel()]
    R, hit = raster(body.mesh.uv, body.mesh.uvt, np.column_stack([old, per, nor, hand, tip, dark]), WIDE // 2)
    old_skin = pic("Body")
    if bare:
        b = File(bare); bm = b.g["materials"][next(m for m in b.g["meshes"] if m["name"] == "Body")["primitives"][0]["material"]]; who["made_up"] = old_skin; old_skin = np.asarray(b.image(bm["pbrMetallicRoughness"]["baseColorTexture"]["index"]))
    colour, relief, rough = nyata_kulit.paint(old_skin, R, hit, WIDE, who)
    skin = g.material("Skin", g.texture(colour, quality=92), rough=1, normal=g.texture(relief, quality=90), roughmap=g.texture(rough, quality=88)); g.g["materials"][skin]["extras"] = dict(detail=1, **(dict(folds=.18) if who else {}))
    if who:                                                  # fitting a face to a drawing pulled the rows of teeth apart: take the main character's, at this mouth
        r = File(MAIN); wide = np.ptp(part["Teeth"].mesh.pos[:, 0]); real = lambda n: part[n].mesh.share(r.acc(next(m for m in r.g["meshes"] if m["name"] == n)["primitives"][0]["attributes"]["POSITION"]))
        for n in ("Tongue", "Teeth"): q = real(n); part[n].shapes["like"] = q; part[n].mesh.pos = q * [wide / np.ptp(real("Teeth")[:, 0]), 1, 1] + who["lips"] - [0, .004 if n == "Teeth" else .007, .004]      # these lips are thinner
        part["Tongue"].shapes.pop("like")
    for n in ("Teeth", "Tongue", "Lashes")[1 if who else 0:]: part[n].finer(3)
    expressions([body, part["Teeth"], part["Tongue"], part["Lashes"]])
    body.put(g, skin)
    nyata_mata.build(g, part, pic)
    if who: nyata_sandang.build(g, f, part, pic)
    else: nyata_rambut.build(g, part, pic, bone["Head"]); nyata_kain.build(g, part, pic)
    g.occlude(lambda n: n not in ("Hair", "HairCap", "Lashes", "Basah", "Kancing"), rays=48)
    with tempfile.TemporaryDirectory() as d:
        g.save(f"{d}/{Path(out).name}"); film(f"{d}/{Path(out).name}", out, side=dict(Body=WIDE), cloth=2048 if not who else 1024, quality=88 if not who else 84, creases=True)
    print(sum(len(t) for _, _, _, t, _ in g.placed), "triangles")


if __name__ == "__main__":
    main(*sys.argv[1:4])
