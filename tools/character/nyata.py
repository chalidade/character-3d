"""The close-up copy of the main character: python3 nyata.py ../../assets/character.glb ../../assets/pemuda-detail.glb

Same person, same bones, same face shapes, made from the finished model alone: finer triangles, a skin picture in which
the face gets most of the room (pores, single brow hairs, lip creases), finer hair, eyes with depth, and stitched cloth.
Brings no clips: `Character.load(file, { clips: pemuda })` lends him those of character.glb.
"""
import sys
import tempfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import nyata_kain
import nyata_kulit
import nyata_mata
import nyata_rambut
from film import film
from glb import GLB
from ringan import File
from subdiv import Mesh, loop, normals, raster

WIDE = 4096                                                  # side of the skin picture


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def atlas(m):
    """New places in the skin picture: the head spread out, most room round eyes, nose and mouth; hands, arms and neck beside it."""
    n = len(m.uv); e = m.uvt[:, [0, 1, 1, 2]].reshape(-1, 2)
    part = connected_components(coo_matrix((np.ones(len(e)), e.T), (n, n)), directed=False)[1]
    out = np.zeros((n, 2)); head = np.bincount(part).argmax(); on = part == head; u, v = m.uv[on].T
    d = v - .5165
    out[on, 0] = 24 + np.interp(u, [.63, .78, .93, 1.], [0, 330, 1680, 2050])
    out[on, 1] = 2048 + np.sign(d) * np.interp(np.abs(d), [0, .12, .17, .345], [0, 1080, 1380, 1990])
    boxes = []
    for p in range(part.max() + 1):
        if p == head: continue
        q = m.uv[part == p]; lo, hi = q.min(0), q.max(0); mid = (lo + hi) / 2
        k = 4500 if mid[1] > .84 and mid[0] < .8 else 5000 if (hi - lo)[1] < .12 and mid[1] < .25 else 3000
        boxes.append((p, lo, (hi - lo) * k, k))
    x, y, row = 2130, 24, 0
    for p, lo, size, k in sorted(boxes, key=lambda b: -b[2][1]):
        if x + size[0] > WIDE - 16: x, y, row = 2130, y + row + 28, 0
        out[part == p] = (m.uv[part == p] - lo) * k + [x, y]; x += size[0] + 28; row = max(row, size[1])
    assert y + row < WIDE, "the skin picture is full"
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


def main(src, out):
    f = File(src); g = GLB(); g.g["asset"]["generator"] = "character-3d tools/character/nyata.py"
    joints = f.g["skins"][0]["joints"]; nodes = f.g["nodes"]; g.g["nodes"] = [dict(n) for n in nodes[:len(joints)]]; g.joint0 = 0; assert joints == list(range(len(joints)))
    g.g["scenes"][0]["nodes"] = [i for i in f.g["scenes"][0]["nodes"] if i < len(joints)]
    g.g["skins"].append(dict(f.g["skins"][0], inverseBindMatrices=g.acc(f.acc(f.g["skins"][0]["inverseBindMatrices"]).astype(np.float32), "MAT4")))
    part = {m["name"]: Part(f, m["name"]) for m in f.g["meshes"]}; pic = lambda n, k="baseColorTexture": np.asarray(f.image(part[n].material["pbrMetallicRoughness"].get(k, part[n].material.get(k))["index"]))
    bone = {n["name"]: i for i, n in enumerate(g.g["nodes"])}
    body = part["Body"].finer(); old = body.mesh.uv.copy(); body.mesh.uv = atlas(body.mesh)
    per = np.zeros((len(body.mesh.uv), 3)); per[body.mesh.uvt.ravel()] = body.mesh.pos[body.mesh.tri.ravel()]
    nor = np.zeros_like(per); nor[body.mesh.uvt.ravel()] = body.normal[body.mesh.tri.ravel()]
    hand = np.zeros((len(per), 1)); hand[body.mesh.uvt.ravel(), 0] = body.w[:, [i for n, i in bone.items() if "Hand" in n]].sum(1)[body.mesh.tri.ravel()]
    tip = np.zeros((len(per), 1)); tip[body.mesh.uvt.ravel(), 0] = body.w[:, [i for n, i in bone.items() if n.endswith("3") and "Hand" in n]].sum(1)[body.mesh.tri.ravel()]
    R, hit = raster(body.mesh.uv, body.mesh.uvt, np.column_stack([old, per, nor, hand, tip]), WIDE // 2)
    colour, relief, rough = nyata_kulit.paint(pic("Body"), R, hit, WIDE)
    skin = g.material("Skin", g.texture(colour, quality=92), rough=1, normal=g.texture(relief, quality=90), roughmap=g.texture(rough, quality=88)); g.g["materials"][skin]["extras"] = dict(detail=1)
    for n in ("Teeth", "Tongue", "Lashes"): part[n].finer(3)
    expressions([body, part["Teeth"], part["Tongue"], part["Lashes"]])
    body.put(g, skin)
    nyata_mata.build(g, part, pic)
    nyata_rambut.build(g, part, pic, bone["Head"])
    nyata_kain.build(g, part, pic)
    g.occlude(lambda n: n not in ("Hair", "HairCap", "Lashes", "Basah", "Kancing"), rays=48)
    with tempfile.TemporaryDirectory() as d:
        g.save(f"{d}/{Path(out).name}"); film(f"{d}/{Path(out).name}", out, side=dict(Body=WIDE), cloth=2048, quality=88, creases=True)
    print(sum(len(t) for _, _, _, t, _ in g.placed), "triangles")


if __name__ == "__main__":
    main(*sys.argv[1:3])
