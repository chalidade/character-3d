"""Builds the pocong: a skull in a shroud tied at the neck, waist, knees and ankles. python3 pocong.py out.glb

Decimetres, y up, z forward, +x is its left; the GLB is in metres. It has its own bones (one chain, it can't
part its legs) but the clip names are those of the people, so `Character` moves it: it hops.
"""
import sys
from pathlib import Path
import numpy as np
import trimesh
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as Rot
from skimage.measure import marching_cubes

sys.path.insert(0, str(Path(__file__).parent.parent / "character"))
from glb import GLB
from tailor import Piece, ease, join, smin, tidy, tube, unit, waves
import fast_simplification

# --- bones ----------------------------------------------------------------------
BONES = [("Hips", -1, (0, 9.3, 0)), ("Spine", 0, (0, 10.6, 0)), ("Chest", 1, (0, 12.0, 0)), ("Neck", 2, (0, 13.65, 0)), ("Head", 3, (0, 14.1, 0)),
         ("FlapL", 4, (.22, 16.95, -.12)), ("FlapR", 4, (-.22, 16.95, -.12)), ("Legs", 0, (0, 8.7, 0)), ("Knee", 7, (0, 5.7, 0)), ("Foot", 8, (0, 1.7, 0))]
NAMES = [b[0] for b in BONES]; J = {n: i for i, n in enumerate(NAMES)}
PARENT = [b[1] for b in BONES]; HEADS = np.array([b[2] for b in BONES], float)
TIES = dict(neck=13.62, waist=9.3, knee=5.68, ankle=1.70)


def along(p):
    """Bone weights by height: the body bends like a rolled-up carpet."""
    order, at, soft = ["Foot", "Knee", "Legs", "Hips", "Spine", "Chest", "Neck", "Head"], [1.7, 5.7, 8.5, 9.6, 10.6, 12.0, 13.6], [.35, 1.0, .5, .5, .7, .8, .25]
    w = np.zeros((len(p), len(NAMES))); left = np.ones(len(p))
    for n, y, s in zip(order, at, soft):
        up = ease(p[:, 1], y - s, y + s)
        w[:, J[n]] += left * (1 - up); left = left * up
    w[:, J["Head"]] += left
    return w


def only(name):
    return lambda p: np.tile(np.eye(len(NAMES))[J[name]], (len(p), 1))


# --- cloth ----------------------------------------------------------------------
# height, half-width, reach to the front and to the back, measured on the sheet
SHAPE = np.array([(0.0, 1.50, 1.55, 1.48), (.30, 1.48, 1.45, 1.42), (.80, 1.26, 1.05, 1.32), (1.25, 1.02, .72, 1.20), (1.70, .86, .60, .92), (2.15, 1.04, .72, 1.06), (3.0, 1.36, .88, 1.30),
                  (3.9, 1.54, 1.05, 1.34), (4.8, 1.52, 1.18, 1.22), (5.3, 1.47, 1.14, 1.05), (5.68, 1.40, .98, .92), (6.1, 1.58, 1.30, 1.14), (7.0, 1.80, 1.48, 1.36), (7.9, 1.88, 1.55, 1.50), (8.6, 1.78, 1.48, 1.34),
                  (9.3, 1.62, 1.28, 1.08), (9.65, 2.25, 1.55, 1.24), (10.1, 2.62, 1.86, 1.38), (10.8, 2.56, 1.66, 1.56), (11.5, 2.42, 1.44, 1.66), (12.2, 2.24, 1.14, 1.58), (12.8, 1.90, .88, 1.46), (13.2, 1.40, .72, 1.25), (13.62, .84, .62, .92), (13.9, .95, .70, 1.0)])
CREAM = np.array([.80, .755, .665]); EARTH = np.array([.43, .30, .19])


def gather(u, y, seed):
    """Folds that start at every tie and fade out between them."""
    r = np.random.default_rng(seed); s = 0
    for t in TIES.values():
        f = sum(np.sin(u * k + r.uniform(0, 6.28) + .25 * np.sin((y - t) * 1.3 + r.uniform(0, 6))) / 3 ** .5 for k in (9, 14, 21))
        d = np.abs(y - t)
        s = s + f * np.exp(-d / 1.25) * ease(d, -.12, .30)
    return s


def shroud():
    ys = np.unique(np.concatenate([np.linspace(0, 13.9, 118)] + [t + np.array([-.16, -.08, 0, .08, .16]) for t in TIES.values()]))
    n = 112; u = np.arange(n) / n * 2 * np.pi
    U, Y = np.meshgrid(u, ys)
    w, f, b = (np.interp(Y, SHAPE[:, 0], SHAPE[:, k]) for k in (1, 2, 3))
    s, c = np.sin(U), np.cos(U)
    pw = lambda a, e: np.sign(a) * np.abs(a) ** e
    X, Z = w * pw(s, .92), np.where(c > 0, f, b) * pw(c, .92)
    k = 1 + .042 * gather(U, Y, 4) + .022 * waves(np.stack([X, Y, Z], -1), (.35, .16, .35), 9)
    X, Z = X * k, Z * k
    Z = Z - .24 * np.exp(-(X / .22) ** 2) * (c > 0) * ease(Y, 1.9, 3.0) * (1 - ease(Y, 4.6, 5.6))              # between the legs
    Y = Y + .10 * (1 - ease(Y, 0, .8)) * np.maximum(np.sin(U * 5 + 1) + .6 * np.sin(U * 9), 0)                  # uneven hem
    v = np.stack([X, Y, Z], -1).reshape(-1, 3); rows = len(ys)
    quad = lambda i, j: [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)]
    tri = [t for i in range(rows - 1) for j in range(n) for t in quad(i, j)]
    inner = v[:n] * [.72, 0, .72] + [0, .22, 0]                                                                # the bundle closes under the feet
    a = len(v); v = np.vstack([v, inner, [[0, .26, 0]]])
    tri += [t for j in range(n) for t in ((a + j, a + (j + 1) % n, (j + 1) % n), (a + j, (j + 1) % n, j), (a + n, a + (j + 1) % n, a + j))]
    return v, np.array(tri)


HOOD = np.array([(13.30, 1.16, .95, 1.22), (13.62, .84, .66, .92), (13.95, .96, .92, 1.02), (14.4, 1.08, 1.00, 1.12), (15.0, 1.16, .98, 1.18), (15.6, 1.15, .90, 1.16), (16.1, 1.02, .78, 1.02), (16.45, .80, .62, .82), (16.75, .48, .40, .52), (16.95, .20, .16, .22)])


def hood():
    ys = np.concatenate([np.linspace(13.30, 13.8, 7), np.linspace(13.86, 16.95, 58)]); n = 97
    spline = [CubicSpline(HOOD[:, 0], HOOD[:, k]) for k in (1, 2, 3)]
    t = np.clip((ys - 13.86) / (16.46 - 13.86), 0, 1)
    a = .80 * np.minimum(ease(t, -.02, .30) ** .5, np.minimum((1 - t) / .52, 1) ** .72)                          # the opening: round below, pointed above
    a = a * (t > 0) * (t < 1)
    s = np.linspace(0, 1, n)
    U = a[:, None] + (2 * np.pi - 2 * a[:, None]) * s; Y = np.repeat(ys[:, None], n, 1)
    w, f, b = (sp(Y) for sp in spline)
    X, Z = w * np.sin(U), np.where(np.cos(U) > 0, f, b) * np.cos(U)
    edge = np.minimum(s, 1 - s)[None] * 2 * np.pi
    k = 1 + .030 * np.sin(edge * 9 + (Y - 15) * .8) * np.exp(-edge / .9) * ease(edge, 0, .1) + .016 * waves(np.stack([X, Y, Z], -1), (.5, .22, .5), 21) + .04 * gather(U, Y, 8) * (Y < 14.5)
    P = np.stack([X * k, Y, Z * k], -1)
    P[..., 2] += .12 * np.exp(-edge / .25) * (a[:, None] > 0)                                                   # the edge stands out a little
    v = P.reshape(-1, 3); tri = []
    for i in range(len(ys) - 1):
        for j in range(n - 1):
            q = i * n + j; tri += [(q, q + 1, q + n + 1), (q, q + n + 1, q + n)]
    m = trimesh.Trimesh(v, np.array(tri), process=False); m.merge_vertices(digits_vertex=4)
    return tidy(np.array(m.vertices), np.array(m.faces))


def linen(seed, folds=True):
    def paint(P, N):
        x, y, z = np.moveaxis(P, -1, 0)
        w1, w2, w3 = waves(P, (.16, .13, .16), seed), waves(P, (.55, .45, .55), seed + 1), waves(P, (1.7, 1.7, 1.7), seed + 2)
        a = CREAM * (1 + .05 * w2 + .02 * w3)[..., None]
        soil = ease(w1 + .45 * w2 + .20 * w3, .50, 1.35) * .55 + .55 * ease(1.6 - y, 0, 1.7) * (.6 + .4 * w2)
        near = min_tie(y)
        soil = np.clip(soil + .22 * np.exp(-near / .18), 0, .8)[..., None]
        a = a * (1 - soil) + EARTH * (1 + .25 * w3[..., None]) * soil
        u = np.arctan2(x, z)
        h = .030 * waves(P, (.9, .22, .9), seed + 3) + (.040 * gather(u * 1.0, y, seed) if folds else 0) + .010 * waves(P, (2.4, 1.0, 2.4), seed + 4)
        return a, h
    return paint


def min_tie(y):
    return np.min([np.abs(y - t) for t in TIES.values()], 0)


def ring(y, table, out=.05, r=.085, n=72):
    """A strip of cloth wound twice round the body, with its knot at `side` and two loose ends."""
    u = np.arange(n) / n * 2 * np.pi
    w, f, b = (np.interp(y, table[:, 0], table[:, k]) + out for k in (1, 2, 3))
    d = np.stack([np.sin(u), 0 * u, np.cos(u)], 1)
    p = np.stack([w * np.sin(u), 0 * u + y, np.where(np.cos(u) > 0, f, b) * np.cos(u)], 1)
    parts = [tube(p + np.outer(np.sin(u + k) * .05 + o, [0, 1, 0]), r, 8, .62, d, closed=True) for k, o in ((0, -.055), (2.2, .06))]
    return parts, (w, f, b)


def ends(y, table, u, length=1.0):
    parts, (w, f, b) = ring(y, table)
    d = np.array([np.sin(u), 0, np.cos(u)]); side = np.array([np.cos(u), 0, -np.sin(u)])
    at = np.array([w * np.sin(u), y, (f if np.cos(u) > 0 else b) * np.cos(u)]) + d * .10
    ball = trimesh.creation.icosphere(2, .17); parts.append((ball.vertices * [1, .85, 1] + at, ball.faces))
    for s, l in ((1, length), (-1, length * .75)):
        t = np.linspace(0, 1, 14)[:, None]
        path = at + side * s * (.75 * l * t ** .8) + d * (.35 * np.sin(t * 2.6)) - np.array([0, 1, 0]) * (.55 * l * t ** 2 + .05 * np.sin(t * 9))
        parts.append(tube(path, np.interp(t[:, 0], [0, .15, .9, 1], [.05, .11, .15, .11]), 8, .22, np.tile(d + [0, .5, 0], (14, 1))))
    return join(*parts)


def flap(s):
    """A corner of the shroud that sticks out of the knot on top of the head and droops to the side and back."""
    m, n = 26, 15
    t, q = np.meshgrid(np.linspace(0, 1, m), np.linspace(-1, 1, n), indexing="ij")
    base = np.array([.16 * s, 16.98, -.10]); go = np.array([.92 * s, 0, -.62])
    c = base + go * (t[..., None] * (1.12 if s > 0 else 1.0)); c[..., 1] += .52 * np.sin(t * 2.0) - .92 * t ** 2.2 - (.12 * t if s < 0 else 0)
    wide = np.interp(t, [0, .15, 1], [.12, .26, .62]) * (1 + .12 * np.sin(q * 3) * t)
    across = np.array([-.42 * s, .55, -.70]); across /= np.linalg.norm(across)
    face = unit(np.cross(across, unit(go))) * s
    v = c + across * (q * wide)[..., None] + face * (.10 * np.cos(q * 7 + t * 1.5) * ease(t, 0, .3) + .05 * np.sin(q * 11 - t * 3))[..., None]
    v += unit(go) * (.10 * t * np.cos(q * 2.4))[..., None]
    i = np.arange(m * n).reshape(m, n); a, b, c_, d = (k.ravel() for k in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]))
    f = np.vstack([np.stack([a, b, c_], 1), np.stack([a, c_, d], 1)])
    return v.reshape(-1, 3), f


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


def knot():
    F = lambda p: smin(smin(ball(p, (-.20, 17.0, .02), (.30, .26, .30)), ball(p, (.18, 17.04, -.06), (.32, .24, .30)), .05), rod(p, (-.05, 17.26, .10), (.04, 17.05, .26), (.06, 16.82, .16), r=.11), .04) + .02 * np.sin((p[..., 0] * 3 + p[..., 1] * 2 - p[..., 2]) * 7)
    return solid(F, (-.7, 16.5, -.6), (.7, 17.5, .7), .03, 2600)


# --- skull ----------------------------------------------------------------------
mirror = lambda p: np.concatenate([np.abs(p[..., :1]), p[..., 1:]], -1)
SOCKET = ((.375, 15.30, 1.00), (.30, .27, .46)); NOSE = ((.075, 14.90, 1.10), (.085, .165, .42))


def cranium(p):
    q = mirror(p)
    d = ball(q, (0, 15.62, -.05), (.88, .92, 1.0))
    d = smin(d, rod(q, (.0, 15.62, .84), (.36, 15.66, .82), (.68, 15.50, .52), r=.14), .20)
    d = smin(d, rod(q, (.30, 14.96, .86), (.58, 15.02, .72), (.78, 15.12, .30), r=.12), .14)
    d = smin(d, ball(q, (0, 14.72, .58), (.44, .36, .40)), .14)
    d = smin(d, rod(q, (0, 15.55, .86), (0, 15.14, 1.03), r=.085), .10)
    d = -smin(-d, ball(q, *SOCKET), .07)
    d = -smin(-d, ball(q, *NOSE), .035)
    d = -smin(-d, ball(q, (1.00, 15.42, .52), (.24, .36, .34)), .12)
    d = -smin(-d, ball(q, (.66, 14.52, .72), (.20, .34, .34)), .10)
    return d + .012 * np.sin(p[..., 0] * 13 + p[..., 1] * 5) * np.sin(p[..., 1] * 11 - p[..., 2] * 7)


def jaw(p):
    q = mirror(p)
    d = rod(q, (.64, 14.85, -.02), (.60, 14.30, .16), (.36, 14.02, .66), (.0, 13.98, .84), r=.125)
    return smin(d, ball(q, (0, 13.98, .82), (.24, .15, .17)), .10)


def teeth(y, down, n=12, seed=2):
    r = np.random.default_rng(seed); parts = []
    for i in range(n):
        a = (i + .5 - n / 2) / n * 2.5
        c = np.array([.385 * np.sin(a), y + r.uniform(-.012, .012), .52 + .42 * np.cos(a)])
        m = trimesh.creation.icosphere(2, 1.0); v = np.sign(m.vertices) * np.abs(m.vertices) ** .72
        v = v * [.043 * r.uniform(.88, 1.08), .125 * r.uniform(.85, 1.1), .05]; v[:, 0] *= 1 + .25 * down * v[:, 1] / .12
        parts.append((v @ Rot.from_euler("y", a).as_matrix().T + c, m.faces))
    return join(*parts)


def bone(P, N):
    q = mirror(P); w1, w2 = waves(P, (.8, .8, .8), 31), waves(P, (2.6, 2.6, 2.6), 32)
    crack = np.maximum(waves(P, (1.1, 1.1, 1.1), 33, sharp=9), 0) ** 3
    a = np.array([.40, .305, .225]) * (1 + .14 * w1 + .10 * w2)[..., None]
    a = a * (1 + .30 * ease(N[..., 1] + .5 * N[..., 2], .3, 1.1))[..., None] * (1 - .45 * crack)[..., None]
    deep = np.maximum(ease(-ball(q, SOCKET[0], np.array(SOCKET[1]) * 1.04), -.05, .025), ease(-ball(q, NOSE[0], np.array(NOSE[1]) * 1.05), -.015, .03))
    deep = np.maximum(deep, .85 * ease(.62 - P[..., 2], 0, .5) * (P[..., 1] < 14.9))
    return a * (1 - .97 * deep[..., None]), .010 * w2 - .02 * crack


def tooth(P, N):
    w = waves(P, (3, 3, 3), 41); y = np.minimum(np.abs(P[..., 1] - 14.52), np.abs(P[..., 1] - 14.13))
    return np.array([.70, .60, .42]) * (1 + .10 * w - .55 * ease(.07 - y, -.02, .07))[..., None], 0 * w


def build(out, anim=True):
    g = GLB(); world = lambda p: p * .1
    g.skeleton(NAMES, PARENT, world(HEADS))
    small = dict(size=512, thick=0, rough=.95)
    parts = []
    v, f = shroud(); parts.append(Piece("Shroud", v, f, along(v), linen(50), 2048, .95, thick=0))
    v, f = hood(); parts.append(Piece("Hood", v, f, np.where(v[:, 1:2] < 13.7, along(v), only("Head")(v)), linen(60), 1024, .95, thick=.07, turn=.30))
    v, f = knot(); parts.append(Piece("Knot", v, f, only("Head")(v), linen(70, False), **small))
    for s, n in ((1, "FlapL"), (-1, "FlapR")):
        v, f = flap(s); k = ease(np.abs(v[:, 0]), .15, .5)[:, None]
        parts.append(Piece(n, v, f, only(n)(v) * k + only("Head")(v) * (1 - k), linen(80 + s, False), 512, .95, thick=.05, turn=.12))
    v, f = join(*[ends(y, SHAPE, u, l) for y, u, l in ((13.62, 2.75, .8), (9.3, -2.2, 1.15), (5.68, 1.9, .9), (1.70, 2.2, .85))])
    parts.append(Piece("Ties", v, f, along(v), linen(90, False), 1024, .95, thick=0))
    v, f = solid(cranium, (-1.1, 14.1, -1.2), (1.1, 16.7, 1.35), .035, 9000)
    keep = (v[f].mean(1) @ [0, 0, 1.0]) > -.25; v, f = tidy(v, f[keep])                                          # the back never shows
    parts.append(Piece("Skull", v, f, only("Head")(v), bone, 1024, .8, thick=0))
    m = trimesh.creation.icosphere(3, 1.0)                                                                      # nothing but dark behind the jaws
    v = m.vertices * [.92, 1.0, .78] + [0, 14.75, -.12]; parts.append(Piece("Dark", v, m.faces, only("Head")(v), None, thick=0, rough=1, colour=(.012, .010, .010)))
    v, f = teeth(14.50, 1); parts.append(Piece("TeethUpper", v, f, only("Head")(v), tooth, 512, .45, thick=0))
    low = []
    v, f = solid(jaw, (-.9, 13.7, -.3), (.9, 15.1, 1.2), .035, 2400); low.append(Piece("Jaw", v, f, only("Head")(v), bone, 512, .8, thick=0))
    v, f = teeth(14.17, -1, seed=5); low.append(Piece("TeethLower", v, f, only("Head")(v), tooth, 512, .45, thick=0))
    for p in parts:
        p.sew(g, world)
    R = Rot.from_euler("x", .17).as_matrix(); hinge = np.array([0, 14.9, -.05])
    for p in low:                                                                                               # the jaw drops when it talks
        mat = g.material(p.name, g.texture(p.pic), rough=p.rough, normal=g.texture(p.bump), nscale=.8)
        g.mesh(p.name, world(p.v), p.uv, [(tuple(a), tuple(b)) for a, b in zip(p.vm[p.t], p.t)], p.w, mat, p.n,
               dict(mouthOpen=(world((p.v - hinge) @ R.T + hinge - p.v), p.n @ R.T - p.n)))
    if anim:
        clips(g)
    g.occlude()
    g.save(out)
    print(out, len(g.bin) // 1024, "KB,", sum(len(t) for _, _, _, t, _ in g.placed), "segitiga")


# --- movement -------------------------------------------------------------------
FPS = 30
BENDS = ["Hips", "Legs", "Knee", "Foot", "Spine", "Chest", "Neck", "Head"]


def pose(bend, lean=None, turn=0, flap_=0.0):
    """Joint rotations. bend: degrees forward per bone; lean: degrees to its left per bone."""
    e = np.zeros((len(NAMES), 3))
    for n, a in bend.items(): e[J[n], 0] = a
    for n, a in (lean or {}).items(): e[J[n], 2] = -a
    e[J["Hips"], 1] = turn
    e[J["FlapL"], 2] += 40 * flap_; e[J["FlapR"], 2] -= 40 * flap_
    return Rot.from_euler("yxz", e[:, [1, 0, 2]], degrees=True)


def carry(rot, point, bone_):
    """Where `point` of the rest pose goes, with the hips at the origin."""
    chain, i = [], J[bone_]
    while i >= 0:
        chain.append(i); i = PARENT[i]
    p = np.array(point, float) - HEADS[chain[0]]
    for i in chain:
        p = rot[i].apply(p) + (HEADS[i] - HEADS[PARENT[i]] if PARENT[i] >= 0 else 0)
    return p


def clips(g):
    def emit(name, rots, roots, **extra):
        q = np.array([r.as_quat() for r in rots]); roots = np.array(roots)
        for i in range(1, len(q)):
            q[i] *= np.where((q[i] * q[i - 1]).sum(1, keepdims=True) < 0, -1, 1)
        g.animation(name, np.arange(len(q)) / FPS, q, roots * .1, dict(duration=round((len(q) - 1) / FPS, 3), **extra))
        print(f"  {name:9s} {(len(q) - 1) / FPS:.2f}s", extra)

    def stand(rot, at=(0, 0, 0)):
        """Hips position that puts the soles at `at`."""
        return np.array(at, float) - carry(rot, (0, 0, 0), "Foot")

    def level(b, k=1.0):
        """Turn the feet flat to the ground again."""
        b["Foot"] = -k * (b.get("Hips", 0) + b.get("Legs", 0) + b.get("Knee", 0)) + b.get("Foot", 0); return b

    # hopping: on the ground for the first part of the cycle, then a curve through the air
    keys = lambda at, rows, loop=True: {n: CubicSpline([*at, 1] if loop else at, [*r, r[0]] if loop else r, bc_type="periodic" if loop else "clamped") for n, r in rows.items()}
    for name, speed, T, ground, high, k in (("Walk", 1.45, .60, .42, 1.5, 1.0), ("Run", 3.9, .60, .30, 2.6, 1.25)):
        n = round(T * FPS); c = keys((0, ground * .5, ground, (1 + ground) / 2), dict(Hips=(6, 10, 12, 8), Legs=(-16, -32, 6, -24), Knee=(24, 58, 2, 56), Spine=(4, 10, -2, 12), Chest=(3, 9, -4, 14), Neck=(0, -5, 2, -6), Head=(-4, -14, 0, -16), flap=(1.0, -.2, -.8, .2)))
        rots, roots, step = [], [], speed * 10 * T
        for i in range(n + 1):
            t = i / n % 1; air = max(0, (t - ground) / (1 - ground))
            b = {m: float(c[m](t)) * (k if m != "flap" else 1) for m in c}; fl = b.pop("flap")
            r = pose(level(b, 1 - .55 * np.sin(np.pi * air)), flap_=fl)
            z = step * (ease(air, -.12, 1.12) - ease(0, -.12, 1.12)) / (ease(1, -.12, 1.12) - ease(0, -.12, 1.12)) - step * t
            rots.append(r); roots.append(stand(r, (0, 4 * high * air * (1 - air), z + step * ground * .5)))
        emit(name, rots, roots, speed=speed, loop=True)

    def loop(name, seconds, f, **extra):
        n = round(seconds * FPS); rots, roots = zip(*[f(i / n * 2 * np.pi) for i in range(n + 1)]); emit(name, rots, roots, loop=True, **extra)

    def idle(a):
        r = pose(level(dict(Hips=.8 * np.sin(a + 1), Legs=.3, Spine=1 + 1.0 * np.sin(2 * a), Chest=1.2 * np.sin(2 * a - .5), Head=2 + 1.5 * np.sin(a - 1))),
                 dict(Hips=1.3 * np.sin(a), Foot=-1.3 * np.sin(a), Chest=1.0 * np.sin(a - .6), Head=3.5 * np.sin(a - 1.1)), flap_=.05 * np.sin(2 * a))
        return r, stand(r)
    loop("Idle", 6, idle)

    def hover(a):
        r = pose(dict(Hips=-4 + 2 * np.sin(a), Legs=8 + 3 * np.sin(a - .8), Knee=14 + 5 * np.sin(a - 1.4), Foot=12 + 5 * np.sin(a - 2), Spine=4 + 2 * np.sin(a), Chest=6, Head=6 + 3 * np.sin(a + 1)),
                 dict(Hips=3 * np.sin(a + .5), Knee=3 * np.sin(a - .8), Chest=2 * np.sin(a), Head=5 * np.sin(a - 1)), flap_=.25 + .25 * np.sin(2 * a))
        p = stand(r); return r, np.array([0, HEADS[0][1] + 4.6 + .5 * np.sin(a), p[2] * 0])
    loop("Float", 3, hover)

    def once(name, seconds, f, **extra):
        n = round(seconds * FPS); rots, roots = zip(*[f(i / FPS) for i in range(n + 1)]); emit(name, rots, roots, **extra)

    def sway(t):                                                     # leans over like the sheet, further than it should be able to
        k = ease(t, 0, .8) * (1 - ease(t, 5.2, 6)); a = t / 6 * 2 * np.pi * 3
        s, l = np.sin(a), np.sin(a - .7)
        r = pose(level(dict(Hips=5 * k * np.cos(a), Legs=2 * k, Spine=4 * k * abs(s), Head=6 * k)), dict(Hips=13 * k * s, Foot=-9 * k * s, Knee=-4 * k * s, Spine=5 * k * l, Chest=7 * k * l, Head=12 * k * np.sin(a - 1.2)),
                 turn=10 * k * np.sin(a / 3), flap_=.4 * k * np.cos(2 * a))
        return r, stand(r)
    once("Dance", 6, sway)

    J_ = keys((0, .16, .30, .36, .62, .88, .95, 1.10, 1.4), dict(Hips=(0, 8, 14, 4, -4, 4, 10, 6, 0), Legs=(0, -20, -44, 4, -26, -8, -34, -14, 0), Knee=(0, 36, 80, 0, 66, 10, 60, 24, 0), Spine=(1, 8, 16, -6, 10, 2, 14, 6, 1), Chest=(0, 6, 12, -6, 12, 0, 10, 4, 0),
              Head=(2, -8, -20, 4, -10, 2, -14, -4, 2), flap=(0, .2, .1, -.9, .2, 1.1, .5, -.2, 0)), loop=False)

    def jump(t):
        b = {m: float(J_[m](t)) for m in J_}; fl = b.pop("flap"); air = np.clip((t - .36) / .54, 0, 1)
        r = pose(level(b, 1 - .5 * np.sin(np.pi * air)), flap_=fl); return r, stand(r, (0, 4 * 4.6 * air * (1 - air), 0))
    once("Jump", 1.4, jump)

    def struck(t):
        w = np.exp(-t * 3.2) * np.sin(t * 9) * ease(t, 0, .06)
        r = pose(level(dict(Hips=-20 * w, Legs=4 * w, Spine=-12 * w, Chest=-14 * w, Head=22 * w)), dict(Hips=5 * w, Foot=-5 * w, Head=10 * w), flap_=w); return r, stand(r)
    once("HitReact", 1.3, struck)

    def plank(a, b=None, fl=0.0):
        """Stiff as a board, tipped back by `a` degrees over the heels."""
        r = pose({**(b or {}), "Hips": -a}, flap_=fl); p = stand(r)
        heel = np.array([0, .0, -1.0]); lift = -min(0, *(carry(r, q, n)[1] + p[1] for q, n in (((0, 0, -1.42), "Foot"), ((0, 0, 1.4), "Foot"), ((0, 11.0, -1.6), "Spine"), ((0, 7.9, -1.5), "Legs"), ((0, 15, -1.2), "Head"))))
        return r, p + [0, lift, heel[2] * np.sin(np.radians(a)) * .5]
    down = CubicSpline([0, .12, .35, .62, .78, .90, 1.0, 1.4], [0, -3, 14, 62, 90, 84, 90, 90], bc_type="clamped")
    once("Fall", 1.4, lambda t: plank(float(np.clip(down(t), -4, 90)), dict(Head=-6 * np.exp(-((t - .8) / .1) ** 2)), .8 * np.exp(-((t - .6) / .2) ** 2)))
    up = CubicSpline([0, .25, .95, 1.15, 1.35, 1.6], [90, 86, 6, -5, 1.5, 0], bc_type="clamped")
    once("GetUp", 1.6, lambda t: plank(float(up(t)), dict(Head=8 * np.sin(np.pi * np.clip(t / 1.2, 0, 1))), -.5 * np.exp(-((t - .8) / .2) ** 2)))
    loop("Lying", 3, lambda a: plank(90, dict(Chest=.6 * np.sin(a))))


if __name__ == "__main__":
    build(sys.argv[1], "--no-anim" not in sys.argv)
