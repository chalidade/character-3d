"""Shapes made by melting balls and rods together, for heads and animals. A field is negative inside."""
import fast_simplification
import numpy as np
import trimesh
from skimage.measure import marching_cubes
from tailor import tidy


def solid(field, lo, hi, h, tris):
    n = [int(np.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi)]
    x = np.stack(np.meshgrid(*[a + np.arange(k) * h for a, k in zip(lo, n)], indexing="ij"), -1)
    v, f, *_ = marching_cubes(np.pad(field(x), 1, constant_values=9), 0)
    v = (v - 1) * h + lo
    if trimesh.Trimesh(v, f, process=False).volume < 0:
        f = f[:, ::-1]
    v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=tris)
    return tidy(np.asarray(v, float), np.asarray(f))


def ball(p, c, r):
    r = np.array(r, float); return (np.linalg.norm((p - c) / r, axis=-1) - 1) * r.min()


def rod(p, *pts, r=.1):
    d = 9.0
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float)
        t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        d = np.minimum(d, np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - r)
    return d
