"""Clothes, long hair and small things of a close-up copy, whatever they are: rounder, woven, same colours and pictures."""
import numpy as np
from PIL import Image
from nyata_rambut import picture

NOT_WOVEN = ("Straps", "Sole", "Locks")
KNOWN = ("Body", "Eyes", "Teeth", "Tongue", "Lashes")
MOST = 10000                                                 # triangles a piece may have before it is made finer
THREAD = .0066                                               # metres for sixteen threads


def weave(m):
    """How often the picture of one square of cloth repeats over this piece."""
    e = lambda p: np.linalg.norm(p[:, 1] - p[:, 0], axis=1); a, b = e(m.pos[m.tri]), e(m.uv[m.uvt]); on = b > 1e-6; return float(np.median(a[on] / b[on]) / THREAD)


def strands(g, p, mat):
    """The ribbons of the first model with a sharper picture, and thin airy ones a little above them."""
    q = p.mesh; uv = q.uv * [1, -1] + [0, 1]; low, high = uv * [.5, 1], uv * [.5, 1] + [.5, 0]; n = len(q.uv); m = len(q.pos)
    faces = list(zip(q.tri, q.uvt)) + list(zip(q.tri + m, q.uvt + n)); up = q.pos + p.normal * .0022
    k = g.material("Hair", g.texture(picture(), "PNG"), rough=.6, alpha="MASK", cutoff=.35, double=True); g.g["materials"][k]["extras"] = dict(detail=1)
    g.mesh("Hair", np.concatenate([q.pos, up]), np.concatenate([low, high]), faces, np.concatenate([p.w] * 2), k, np.concatenate([p.normal] * 2))


def build(g, f, part, pic):
    for name, p in part.items():
        if name in KNOWN: continue
        old = p.material; pbr = old["pbrMetallicRoughness"]
        if name == "Hair": strands(g, p, old); continue
        if name == "HairCap":
            p.finer(3).put(g, g.material(name, g.texture(Image.fromarray(pic(name)), "PNG"), rough=.75, alpha="MASK", cutoff=.4, double=True)); continue
        prop = name.startswith("Prop_"); tex = g.texture(Image.fromarray(pic(name)), "PNG") if "baseColorTexture" in pbr else None
        nor = g.texture(Image.fromarray(pic(name, "normalTexture")), "PNG") if "normalTexture" in old else None
        if not prop and len(p.mesh.tri) < MOST: p.finer(0 if name == "Hijab" else 1)
        k = g.material(old["name"], tex, pbr.get("baseColorFactor", (1, 1, 1, 1)), pbr.get("roughnessFactor", .8), nor, old.get("normalTexture", {}).get("scale", 1), old.get("alphaMode"), old.get("alphaCutoff", .5), bool(old.get("doubleSided")))
        g.g["materials"][k]["pbrMetallicRoughness"]["metallicFactor"] = pbr.get("metallicFactor", 0); extra = dict(old.get("extras", {}))
        if nor and not name.startswith(NOT_WOVEN): extra.update(detail=1, weave=round(weave(p.mesh), 1))
        if extra: g.g["materials"][k]["extras"] = extra
        p.put(g, k)
