"""Moulded things: a form is written as a distance (negative inside) and turned into one smooth skin. Metres, x right, y up, z to the viewer."""
import fast_simplification
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from perabot import turn_in, unit


def smin(a, b, k):
    """The nearer of two forms, melted together over the width k."""
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def rbox(p, half, r):
    """Distance to a rounded box round the origin; works in two or three dimensions."""
    q = np.abs(p) - (np.asarray(half) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def path(points, n=70):
    """A smooth curve through points (any number of columns), evenly spaced."""
    from scipy.interpolate import PchipInterpolator
    q = np.array(points, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; t = np.linspace(0, s[-1], n); out = PchipInterpolator(s, q)(t)
    return out


def strip(p, curve, up, wide, thick, r, far=.05):
    """Distance to a flat strip along a curve. up: the way its flat side looks (one or per point); wide, thick: half sizes (one or per point)."""
    c = np.asarray(curve, float)[:, :3]; n = len(c); t = unit(np.gradient(c, axis=0)); u = np.broadcast_to(np.asarray(up, float), (n, 3)); u = unit(u - (u * t).sum(1)[:, None] * t); s = np.cross(u, t)
    w, h = (np.broadcast_to(np.asarray(v, float), (n,)) for v in (wide, thick)); out = np.full(p.shape[:-1], far * 2, np.float32); m = w.max() + h.max() + far; near = ((p > c.min(0) - m) & (p < c.max(0) + m)).all(-1); q = p[near]
    if not len(q):
        return out
    _, i = cKDTree(c).query(q, distance_upper_bound=m * 1.5, workers=4); ok = i < n; q, i = q[ok], i[ok]; d = q - c[i]; a, b, e = (d * s[i]).sum(1), (d * u[i]).sum(1), (d * t[i]).sum(1)
    e = np.where((i == 0) | (i == n - 1), np.abs(e), 0); k = np.stack([np.abs(a) - w[i] + r, np.abs(b) - h[i] + r], -1); v = np.linalg.norm(np.maximum(k, 0), axis=1) + np.minimum(k.max(1), 0) - r; v = np.where(e > 0, np.hypot(np.maximum(v, 0), e) + np.minimum(v, 0), v)
    z = np.full(len(near.ravel()[near.ravel()]), far * 2, np.float32); z[ok] = v; out[near] = z; return out


def mould(field, lo, hi, step, tris, sharp=None, soft=.8):
    """The skin of a form: points, triangles, normals taken from the form itself. soft: how much its edges are rounded, in steps."""
    lo, hi = np.array(lo, float), np.array(hi, float); ax = [np.arange(a, b + step, step) for a, b in zip(lo, hi)]; g = np.stack(np.meshgrid(*ax, indexing="ij"), -1).astype(np.float32)
    F = np.pad(np.clip(field(g), -4 * step, 4 * step).astype(np.float32), 2, constant_values=4 * step); F = gaussian_filter(F, soft) if soft else F; v, f, _, _ = marching_cubes(F, 0)
    if tris and tris < len(f):
        v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=int(tris)); v = v.astype(float)
    at = lambda q: map_coordinates(F, q.T, order=1, mode="nearest"); o = np.eye(3) * .7; slope = lambda q: np.stack([at(q + o[i]) - at(q - o[i]) for i in range(3)], 1) / 1.4 + 1e-9
    for _ in range(3):                                      # thinning the mesh moved the points: back onto the form
        g = slope(v); v = v - (np.clip(at(v) / np.maximum((g * g).sum(1), (.4 * step) ** 2), -.6 / step, .6 / step))[:, None] * g
    n = unit(slope(v)); v = lo + (v - 2) * step
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (c * n[f].mean(1)).sum() < 0:
        f = f[:, ::-1]; c = -c
    fn = unit(c + 1e-12); cn = n[f]; bad = (cn * fn[:, None]).sum(-1) < (.35 if sharp is None else sharp); cn[bad] = np.repeat(fn[:, None], 3, 1)[bad]
    return v, f, cn, fn


def pour(H, mat, skin, tex=1., node="Building", at=(0, 0, 0), turn=None, keep=None):
    """Put such a skin into a model, its picture laid on from the side that each triangle looks to. keep: which triangles."""
    v, f, cn, fn = skin
    if keep is not None:
        f, cn, fn = f[keep], cn[keep], fn[keep]
    k = np.abs(fn).argmax(1); p = v[f]
    if turn is not None:
        T = np.asarray(turn, float); q, cn = p @ T.T, cn @ T.T
    else:
        q = p
    uv = np.where((k == 1)[:, None, None], p[..., [0, 2]], np.where((k == 0)[:, None, None], p[..., [2, 1]], p[..., [0, 1]])) / tex
    P = (q + np.array(at, float)).reshape(-1, 3); H.put(mat, turn_in(P, np.arange(len(P)).reshape(-1, 3), unit(cn.reshape(-1, 3)), uv.reshape(-1, 2)), node=node)
