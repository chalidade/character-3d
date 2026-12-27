"""Builds the orange tabby cat. python3 kucing.py out.glb [--no-anim]

Decimetres, y up, z towards the nose, +x is its left; the GLB is in metres. Four legs with their own bones and
clips, under the clip names `Character` uses for people, so the same controls work.
"""
import sys
from pathlib import Path
import numpy as np
import trimesh
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates
from scipy.sparse import coo_matrix
from scipy.spatial.transform import Rotation as Rot

sys.path.insert(0, str(Path(__file__).parent.parent / "character"))
from glb import GLB
from sculpt import ball, rod, solid
from tailor import Piece, ease, join, smin, tidy, tube, unit, waves

# --- bones ----------------------------------------------------------------------
BONES = [("Hips", None, (0, 2.10, -1.25)), ("Spine", "Hips", (0, 2.20, -.45)), ("Chest", "Spine", (0, 2.15, .40)), ("Neck", "Chest", (0, 2.35, .88)), ("Head", "Neck", (0, 2.68, 1.18)),
         ("EarL", "Head", (.38, 3.08, 1.28)), ("EarR", "Head", (-.38, 3.08, 1.28))]
for s_, k_ in (("L", 1), ("R", -1)):
    BONES += [("Arm" + s_, "Chest", (.34 * k_, 1.85, .82)), ("Fore" + s_, "Arm" + s_, (.31 * k_, 1.30, .46)), ("Hand" + s_, "Fore" + s_, (.27 * k_, .34, .76)),
              ("Thigh" + s_, "Hips", (.36 * k_, 1.92, -1.25)), ("Shin" + s_, "Thigh" + s_, (.42 * k_, 1.22, -.82)), ("Hock" + s_, "Shin" + s_, (.36 * k_, .74, -1.72)), ("Toe" + s_, "Hock" + s_, (.33 * k_, .20, -1.58))]
TAIL = np.array([(0, 2.24, -1.72), (0, 2.02, -1.98), (0, 1.66, -2.20), (0, 1.27, -2.38), (0, .95, -2.58), (0, .76, -2.84), (0, .74, -3.12)])
BONES += [(f"Tail{i}", f"Tail{i - 1}" if i else "Hips", tuple(p)) for i, p in enumerate(TAIL[:-1])]
NAMES = [b[0] for b in BONES]; J = {n: i for i, n in enumerate(NAMES)}
PARENT = [J[b[1]] if b[1] else -1 for b in BONES]; HEADS = np.array([b[2] for b in BONES], float)
PAWS = {"HandL": (.27, .0, .76), "HandR": (-.27, .0, .76), "ToeL": (.33, .0, -1.58), "ToeR": (-.33, .0, -1.58)}

# --- body -----------------------------------------------------------------------
mirror = lambda p: np.concatenate([np.abs(p[..., :1]), p[..., 1:]], -1)
EYE = np.array([.243, 2.80, 1.645]); EYE_R = .134; GAZE = unit(np.array([.30, .02, .95]))


def rods(p, pts, radii, k=.12):
    """A limb: rods of changing thickness melted together."""
    d = 9.0
    for a, b, ra, rb in zip(pts[:-1], pts[1:], radii[:-1], radii[1:]):
        a, b = np.array(a, float), np.array(b, float)
        t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        d = smin(d, np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - (ra + (rb - ra) * t), k * .5) if np.ndim(d) else np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - (ra + (rb - ra) * t)
    return d


def paw(q, x, z):
    d = ball(q, (x, .115, z), (.165, .115, .20))
    for i, a in enumerate((-.115, -.04, .04, .115)):
        d = smin(d, ball(q, (x + a, .085, z + .17 - .035 * (i in (0, 3))), (.050, .078, .085)), .022)
    return np.maximum(d, -q[..., 1])


def head_field(q):
    d = ball(q, (0, 2.80, 1.28), (.545, .515, .54))
    d = smin(d, ball(q, (.25, 2.60, 1.42), (.32, .27, .30)), .14)
    d = smin(d, rods(q, [(0, 3.0, 1.62), (0, 2.78, 1.76), (0, 2.60, 1.92)], (.16, .13, .085)), .16)
    d = smin(d, ball(q, (.095, 2.475, 1.80), (.155, .125, .185)), .06)
    d = smin(d, ball(q, (0, 2.36, 1.72), (.14, .095, .155)), .05)
    d = smin(d, rods(q, [(.10, 3.02, 1.62), (.36, 2.99, 1.50)], (.07, .07)), .14)
    d = smin(d, ball(q, (.35, 3.02, 1.27), (.19, .12, .10)), .24)
    d = -smin(-d, ball(q, EYE + GAZE * .035, (EYE_R * .98,) * 3), .035)
    cut = np.maximum(np.abs(q[..., 0]) - .010, np.maximum(np.abs(q[..., 1] - 2.52) - .06, 1.86 - q[..., 2]))
    return -smin(-d, cut, .02)


def body(p):
    q = mirror(p)
    d = ball(q, (0, 1.90, .42), (.54, .68, .98))
    d = smin(d, ball(q, (0, 1.86, -.50), (.53, .73, 1.0)), .25)
    d = smin(d, ball(q, (0, 1.97, -1.18), (.50, .64, .70)), .25)
    d = smin(d, ball(q, (0, 1.88, .95), (.40, .56, .46)), .20)
    d = smin(d, rods(q, [(0, 1.98, .62), (0, 2.38, .98), (0, 2.70, 1.22)], (.52, .43, .42)), .22)
    d = smin(d, head_field(q), .16)
    d = smin(d, ball(q, (.36, 1.75, .72), (.20, .52, .36)), .16)
    d = smin(d, rods(q, [(.34, 1.70, .70), (.31, 1.32, .60), (.28, .80, .74), (.27, .34, .77), (.27, .16, .80)], (.26, .205, .150, .122, .125)), .13)
    d = smin(d, paw(q, .27, .87), .05)
    th = Rot.from_euler("x", 28, degrees=True)
    d = smin(d, ball(th.inv().apply((q - (.36, 1.55, -1.12)).reshape(-1, 3)).reshape(q.shape), (0, 0, 0), (.215, .60, .44)), .14)
    d = smin(d, rods(q, [(.40, 1.24, -.92), (.38, 1.00, -1.34), (.355, .74, -1.68)], (.27, .195, .115)), .12)
    d = smin(d, rods(q, [(.355, .76, -1.70), (.335, .40, -1.64), (.33, .16, -1.56)], (.118, .108, .115)), .06)
    d = smin(d, paw(q, .33, -1.44), .05)
    d = smin(d, rods(p, TAIL, (.17, .145, .135, .130, .125, .120, .105)), .10)
    return d + .006 * np.sin(p[..., 0] * 17 + p[..., 1] * 9) * np.sin(p[..., 2] * 13 + p[..., 1] * 21)


def ear(s):
    m, n = 20, 17
    t, q = np.meshgrid(np.linspace(0, 1, m), np.linspace(-1, 1, n), indexing="ij")
    base, tip = np.array([.345, 2.93, 1.30]), np.array([.535, 3.50, 1.27])
    wide = .265 * (1 - t) ** .72 * (1 + .18 * np.sin(np.pi * t)) * ease(t, -.30, .22) + .012
    across = unit(np.array([.86, -.12, -.36])); back = unit(np.cross(across, tip - base)); back = back * -np.sign(back[2])
    c = base + (tip - base) * t[..., None] + across * (q * wide)[..., None] + back * (.21 * (1 - q ** 2) * (1 - t) ** .8 - .02)[..., None]
    i = np.arange(m * n).reshape(m, n); a, b, c_, d = (k.ravel() for k in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]))
    f = np.vstack([np.stack([a, b, c_], 1), np.stack([a, c_, d], 1)])
    out, v = c.reshape(-1, 3), None
    inn = (c - back * .035).reshape(-1, 3)
    if trimesh.triangles.normals(out[f])[0][:, 2].mean() > 0:
        f = f[:, ::-1]                                       # the outside looks back
    k = len(out); rim = np.concatenate([i[:, 0], i[-1, 1:], i[::-1, -1][1:]])
    side = np.vstack([[(a, b, b + k), (a, b + k, a + k)] for a, b in zip(rim[:-1], rim[1:])])
    v, f = np.vstack([out, inn]), np.vstack([f, f[:, ::-1] + k, side])
    v = v * [s, 1, 1]
    return v, (f if s > 0 else f[:, ::-1])


# --- fur ------------------------------------------------------------------------
ORANGE, DARK, WHITE, PINK = (np.array(c) for c in ([.83, .575, .325], [.61, .33, .135], [.92, .89, .83], [.84, .53, .48]))


NOISE = np.random.default_rng(8).normal(size=(72, 72, 72)).astype(np.float32)


def hairs(P, along, length=.20, fine=.0115):
    """Strokes along the lie of the fur: noise smeared in that direction."""
    s = 0; steps = 11
    for t in np.linspace(-.5, .5, steps):
        q = ((P + along * (t * length)) / fine).reshape(-1, 3).T.astype(np.float32)
        s = s + map_coordinates(NOISE, q, order=1, mode="grid-wrap")
    return np.clip(s.reshape(P.shape[:-1]) / 1.6, -1.6, 1.6)


def stripes(P):
    """How dark the tabby markings are, 0 to 1."""
    x, y, z = np.moveaxis(P, -1, 0); q = np.abs(x)
    w1, w2, w3 = waves(P, (.35, .35, .35), 11), waves(P, (.9, .9, .9), 12), waves(P, (.45, .35, .6), 13)
    band = lambda v, thin=.1: ease(np.sin(v), thin, thin + .5)
    v = z * 17 + 1.3 * w1 + 1.4 * w2 + 1.5 * np.sin(y * 2.4) + 2.2 * np.sign(x) * np.sin(y * 3 + 2 * z)
    trunk = band(v + 1.1 * waves(P, (.5, 1.4, .5), 14), .0) * ease(waves(P, (.55, 1.0, .75), 15) + .55 * w2 + .55 * (y - 1.45), -.75, -.05) * (.72 + .28 * w3)
    legs = band(y * 17 + 1.3 * w1 + 1.5 * w2 + 1.4 * z, .1) * ease(waves(P, (.9, .5, .9), 16) + .5, -.6, .2)
    low = 1 - ease(y, 1.15, 1.55)
    out = trunk * (1 - low) + legs * low * .95
    spine = ease(-q, -.10, -.03) * (y > 2.3) * (z < .6); out = np.maximum(out, .75 * spine)
    # head: lines over the forehead, on the cheeks and round the back of the head
    hd = ease(z + .55 * (y - 2.6), .95, 1.2)
    top = ease(y, 2.93, 3.06)
    lines = np.maximum(ease(np.cos(q * 34 + .5 * w2) - .15, .1, .5) * (q < .40), 0) * top
    cheek = ease(np.sin((y - 2.62 + .55 * (z - 1.35)) * 30 + .8 * w2), .25, .7) * ease(q, .33, .43) * (y < 2.86) * (y > 2.42) * (z < 1.68)
    return np.clip(out * (1 - hd) + np.maximum(lines, cheek) * hd, 0, 1)


RINGS = (TAIL, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(TAIL, axis=0), axis=1))]))


def tail_at(P):
    """Length along the tail, and how surely a point belongs to it."""
    best = np.full(P.shape[:-1], 9.0); s = np.zeros(P.shape[:-1])
    for i in range(len(TAIL) - 1):
        a, b = TAIL[i], TAIL[i + 1]; t = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        d = np.linalg.norm(P - a - t[..., None] * (b - a), axis=-1); m = d < best
        best = np.where(m, d, best); s = np.where(m, RINGS[1][i] + t * (RINGS[1][i + 1] - RINGS[1][i]), s)
    return s, (best < .24) * ease(s, .18, .45)


def coat(P, N):
    x, y, z = np.moveaxis(P, -1, 0); q = np.abs(x)
    w1, w2 = waves(P, (.5, .5, .5), 21), waves(P, (1.6, 1.6, 1.6), 22)
    s, on = tail_at(P)
    head = ease(z + .55 * (y - 2.6), .95, 1.2)
    leg = (1 - ease(y, .9, 1.3))
    lie = unit(np.stack([.25 * np.sign(x) * head, -.35 - .9 * leg + .9 * head * (y > 2.8), -1 + .7 * leg + 0 * x], -1))
    fur = hairs(P, lie)
    m = stripes(P) * (1 - on) + on * ease(np.sin(s * 11.5 + .5 * w1), -.05, .45)
    m = np.clip(m * (1 + .30 * fur) + .10 * fur, 0, 1)
    a = ORANGE * (1 - m[..., None]) + DARK * m[..., None]
    a = a * (1 + .10 * ease(y, 1.2, 2.4) * 0 + .06 * w1)[..., None]
    f = lambda v, lo, hi: ease(v + .035 * fur + .05 * w2, lo, hi)
    white = f(.30 - q + .25 * (z - 1.05), 0, .12) * ease(N[..., 2] - .45 * N[..., 1], .10, .55) * (y < 2.36) * (y > 1.15) * (z > .55)       # bib
    white = np.maximum(white, f(1.42 - y, 0, .16) * ease(-N[..., 1], .25, .7) * (z > -1.35) * (z < .75))                                      # belly
    white = np.maximum(white, f(.30 + .05 * (z < 0) - y, 0, .10) * (1 - on))                                                                  # paws
    muzzle = ball(P * [1, 1, 1], (0, 2.44, 1.86), (.27, .175, .33))
    muzzle = np.minimum(muzzle, ball(mirror(P), (0, 2.27, 1.55), (.36, .13, .42)))
    white = np.maximum(white, ease(-(muzzle - .012 * fur), -.02, .035))
    white = np.maximum(white, .55 * ease(-(ball(mirror(P), EYE + [0, .015, 0], (.235, .215, .24))), -.02, .06) * (y > 2.62))                   # lighter round the eyes
    white = np.maximum(white, on * ease(s + .03 * fur, RINGS[1][-1] - .52, RINGS[1][-1] - .36))[..., None]
    a = a * (1 - white) + WHITE * white
    e = np.linalg.norm(mirror(P) - EYE - GAZE * .035, axis=-1)
    a = a * (1 - .93 * (1 - ease(e, EYE_R * 1.00, EYE_R * 1.17)))[..., None]                                                                  # dark rims
    lip = np.exp(-(np.abs(y - (2.445 - .10 * ease(q, .02, .17) + .16 * ease(q, .15, .28))) / .010) ** 2) * (z > 1.70) * (q < .21)
    lip = np.maximum(lip, np.exp(-(q / .010) ** 2) * (y > 2.44) * (y < 2.56) * (z > 1.80))
    a = a * (1 - .72 * lip)[..., None]
    dots = np.zeros(x.shape)
    for i in range(3):
        for j in range(3):
            c = np.array([.115 + .055 * j, 2.50 - .042 * i, 0]); dots = np.maximum(dots, np.exp(-((q - c[0]) ** 2 + (y - c[1] - .01 * j) ** 2) / .009 ** 2) * (z > 1.75))
    a = a * (1 - .6 * dots)[..., None]
    nose = ease(-ball(mirror(P), (0, 2.605, 1.99), (.088, .062, .10)) - .25 * np.maximum(q - .9 * (y - 2.545), 0), -.004, .014)[..., None]
    nostril = np.exp(-(((q - .042) / .016) ** 2 + ((y - 2.585) / .011) ** 2)) * (z > 1.9)
    a = a * (1 - nose) + PINK * nose; a = a * (1 - .8 * nostril)[..., None]
    toe = np.zeros(x.shape)
    for cx, cz in ((.27, .87), (.33, -1.44)):
        for k in (-.0775, 0, .0775):
            toe = np.maximum(toe, np.exp(-((q - cx - k) / .011) ** 2) * (np.abs(z - cz - .19) < .14) * (y < .15))
    a = a * (1 - .5 * toe)[..., None]
    a = a * (1 + .07 * fur * (1 - nose[..., 0]))[..., None]
    return a, .0028 * fur * (1 - nose[..., 0]) + .006 * w2


def ear_coat(P, N):
    x, y, z = np.moveaxis(P, -1, 0); q = np.abs(x)
    inside = ease(N[..., 2] + .35 * N[..., 0] * np.sign(x), .05, .35)[..., None]
    fur = hairs(P, unit(np.array([.1, 1, 0]) + 0 * P)); tuft = ease(.32 * fur + 3.05 - y + .35 * (.36 - q), -.05, .18)[..., None]
    skin = PINK * [.98, 1.02, 1.0] * (1 + .05 * fur[..., None]); skin = skin * (1 - .45 * tuft) + WHITE * .45 * tuft
    back = (ORANGE * .92) * (1 + .13 * fur)[..., None] * (1 - .35 * ease(y, 3.30, 3.52))[..., None]
    return back * (1 - inside) + skin * inside, .0 * fur


def eye_paint(P, N):
    d = mirror(P) - EYE; d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    side = unit(np.cross([0, 1.0, 0], GAZE)); up = np.cross(GAZE, side)
    a, b, f = d @ side, d @ up, d @ GAZE
    r = np.where(f > 0, np.hypot(a, b), 2)
    iris = np.array([.40, .56, .13]) * (1 - .45 * ease(r, .45, .86))[..., None] + np.array([.55, .50, .08]) * (.55 * (1 - ease(r, .18, .5)))[..., None]
    iris = iris * (1 + .12 * np.sin(np.arctan2(b, a) * 46) * np.sin(np.arctan2(b, a) * 17))[..., None]
    pupil = 1 - ease(np.hypot(a / .20, b / .50), .90, 1.06)
    out = ease(r, .80, .92)[..., None]
    return (iris * (1 - out) + np.array([.03, .025, .02]) * out) * (1 - pupil)[..., None] + .008, 0 * a


def lid(s):
    """An eyelid: part of a shell just outside the eye. It is tucked away above it and turns down to blink."""
    side = unit(np.cross([0, 1.0, 0], GAZE)); up = np.cross(GAZE, side); R = EYE_R * 1.045
    m, n = 13, 17; e, a = np.meshgrid(np.linspace(-1.0, 1.0, m), np.linspace(-1.35, 1.35, n), indexing="ij")
    pts = lambda el: (EYE + R * (np.cos(el) * np.cos(a))[..., None] * GAZE + R * (np.cos(el) * np.sin(a))[..., None] * side + R * (np.sin(el) + .05 * np.sin(a) * np.cos(el))[..., None] * up).reshape(-1, 3) * [s, 1, 1]
    shut, open_ = pts(e), pts(np.linspace(.74, 1.45, m)[:, None] + 0 * e) * 1.0
    i = np.arange(m * n).reshape(m, n); p, b, c, d = (k.ravel() for k in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]))
    f = np.vstack([np.stack([p, b, c], 1), np.stack([p, c, d], 1)])
    return open_, shut, f if s > 0 else f[:, ::-1]


# --- weights --------------------------------------------------------------------
def skin(v, f):
    """Bones pull on what is near them, thick bones from further; then smoothed over the surface."""
    ends = {"Hips": HEADS[J["Spine"]], "Spine": HEADS[J["Chest"]], "Chest": HEADS[J["Neck"]], "Neck": HEADS[J["Head"]], "Head": np.array([0, 2.72, 1.75])}
    for s, k in (("L", 1), ("R", -1)):
        ends.update({"Arm" + s: HEADS[J["Fore" + s]], "Fore" + s: HEADS[J["Hand" + s]], "Hand" + s: np.array([.27 * k, .10, .98]),
                     "Thigh" + s: HEADS[J["Shin" + s]], "Shin" + s: HEADS[J["Hock" + s]], "Hock" + s: HEADS[J["Toe" + s]], "Toe" + s: np.array([.33 * k, .10, -1.36])})
    for i in range(6): ends[f"Tail{i}"] = TAIL[i + 1]
    thick = {"Hips": .60, "Spine": .72, "Chest": .72, "Neck": .46, "Head": .55, "Arm": .26, "Fore": .17, "Hand": .16, "Thigh": .30, "Shin": .19, "Hock": .13, "Toe": .16}
    w = np.zeros((len(v), len(NAMES)))
    for n, b in ends.items():
        a = HEADS[J[n]]; t = np.clip(((v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        d = np.linalg.norm(v - a - t[:, None] * (b - a), axis=1) / thick.get(n.rstrip("LR"), .15)
        w[:, J[n]] = 1 / (d + .25) ** 7
        if n[-1] in "LR" and n[:3] != "Ear":
            w[:, J[n]] *= ease(v[:, 0] * (1 if n[-1] == "L" else -1), -.02, .16)
        if n.startswith("Tail"):
            w[:, J[n]] *= ease(-v[:, 2], 1.70, 1.90) * (1 - ease(np.abs(v[:, 0]), .20, .26))
    for n in ("ArmL", "ArmR"): w[:, J[n]] *= 1 - ease(v[:, 1], 1.7, 2.2)
    for n in ("ThighL", "ThighR"): w[:, J[n]] *= 1 - ease(v[:, 1], 1.8, 2.3)
    head = ease(v[:, 2] + .45 * (v[:, 1] - 2.6), 1.02, 1.32)[:, None]; w /= w.sum(1, keepdims=True)
    w = w * (1 - head) + np.eye(len(NAMES))[J["Head"]] * head
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]])
    A = coo_matrix((np.ones(len(e)), e.T), (len(v),) * 2).tocsr(); A.data[:] = 1; deg = np.maximum(np.asarray(A.sum(1)), 1)
    for _ in range(10):
        w = .5 * w + .5 * (A @ w) / deg
    return w / w.sum(1, keepdims=True)


only = lambda n, v: np.tile(np.eye(len(NAMES))[J[n]], (len(v), 1))


def build(out, anim=True):
    g = GLB(); world = lambda p: p * .1
    g.skeleton(NAMES, PARENT, world(HEADS))
    v, f = solid(body, (-.85, -.06, -3.35), (.85, 3.45, 2.20), .036, 22000)
    p = Piece("Fur", v, f, skin(v, f), coat, 2048, .92, thick=0)
    # talking: the chin goes down
    q = mirror(v); hinge = np.array([0, 2.52, 1.35]); R = Rot.from_euler("x", .34).as_matrix()
    low = (ease(2.435 + .12 * ease(np.abs(v[:, 0]), .1, .3) - v[:, 1], -.012, .02) * ease(v[:, 2], 1.42, 1.62) * (1 - ease(q[:, 0], .16, .32)) * ease(v[:, 1], 2.12, 2.28))[:, None]
    drop = ((v - hinge) @ R.T + hinge - v) * low
    mat = g.material("Fur", g.texture(p.pic, quality=90), rough=.92, normal=g.texture(p.bump, quality=88), nscale=.38)
    g.mesh("Body", world(p.v), p.uv, [(tuple(a), tuple(b)) for a, b in zip(p.vm[p.t], p.t)], p.w, mat, p.n, dict(mouthOpen=(world(drop), 0 * drop)))
    for s, n in ((1, "L"), (-1, "R")):
        v, f = ear(s); Piece("Ear" + n, v, f, only("Ear" + n, v), ear_coat, 512, .92, thick=0).sew(g, world)
        m = trimesh.creation.icosphere(4, EYE_R); keep = m.faces[(m.vertices[m.faces].mean(1) @ (GAZE * [s, 1, 1])) > -.02]
        v, f = tidy(m.vertices, keep); v = v + EYE * [s, 1, 1]
        Piece("Eyes", v, f, only("Head", v), eye_paint, 512, .06, thick=0, fine=0).sew(g, world)
        a, b, f = lid(s); nn = unit(a - EYE * [s, 1, 1]); nb = unit(b - EYE * [s, 1, 1])
        g.mesh("Lid" + n, world(a), np.zeros((len(a), 2)), [(tuple(t), (0, 0, 0)) for t in f], only("Head", a), g.material("Lid", color=(.58, .275, .10, 1), rough=.9, double=True), nn, {"blink": (world(b - a), nb - nn), "squint": (world((b - a) * .45), (nb - nn) * .45)})
    r = np.random.default_rng(4); hair = []
    for s in (1, -1):
        for i in range(7):
            a = np.array([s * (.15 + .02 * (i % 3)), 2.51 - .035 * (i // 2), 1.83 - .02 * (i % 3)]); L = r.uniform(.55, .85); t = np.linspace(0, 1, 9)[:, None]
            hair.append(tube(a + np.array([s, .30 - .13 * i, .20 - .10 * (i % 3)]) * t * L + np.array([0, -.16, -.10]) * t ** 2 * L, np.linspace(.0075, .0018, 9), 4))
        for i in range(3):
            a = np.array([s * (.20 + .04 * i), 2.99, 1.62 - .02 * i]); t = np.linspace(0, 1, 8)[:, None]
            hair.append(tube(a + np.array([s * (.2 + .25 * i), .75, .35]) * t * .48 + np.array([0, -.10, -.18]) * t ** 2 * .5, np.linspace(.0065, .0018, 8), 4))
    v, f = join(*hair); Piece("Whiskers", v, f, only("Head", v), None, thick=0, rough=.5, colour=(.93, .91, .87)).sew(g, world)
    if anim:
        import gerak
        gerak.clips(g, NAMES, PARENT, HEADS, PAWS)
    g.occlude(lambda n: n != "Whiskers", reach=.06)
    for name, p, _, _, at in g.placed:                        # lids are lit as when shut, not as folded away, and the closed eye is a dark line
        if name.startswith("Lid"):
            rest = world(lid(1 if name == "LidL" else -1)[0]); row = np.linalg.norm(p[:, None] - rest[None], axis=2).argmin(1) // 17
            c = np.full((len(p), 4), 255, np.uint8); c[:, :3] = np.interp(row, [0, 2, 3, 4, 6], [235, 215, 18, 150, 250])[:, None]; at["COLOR_0"] = g.acc(c, "VEC4", 34962, normalized=True)
    g.save(out)
    print(out, len(g.bin) // 1024, "KB,", sum(len(t) for _, _, _, t, _ in g.placed), "segitiga")


if __name__ == "__main__":
    build(sys.argv[1], "--no-anim" not in sys.argv)
