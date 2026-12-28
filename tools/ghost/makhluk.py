"""Creatures that walk like people: sculpted bodies on the bones of the first character, with any proportions, moved by his movements.
A creature is a class with numbers and a few painters; see raksasa.py and tuyul.py.

Decimetres, y up, z to the front, +x its left; the GLB is in metres. The bones have his names plus `Jaw`; the clips are his, bent to the
creature's stance (`stance`): a hunch, arms held off the body, soft knees, a fist round a club."""
import sys
from pathlib import Path
import numpy as np
import fast_simplification
import trimesh
from scipy.interpolate import CubicSpline
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
from skimage.measure import marching_cubes

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "character"), str(HERE.parent / "animal")]
from glb import GLB
from sculpt import ball
from tailor import Piece, ease, join, smin, tidy, tube, unit, waves
from kucing import hairs, mirror, rods
from ringan import File

A = np.array; tau = 2 * np.pi; X, Y, Z = np.eye(3)
hexa = lambda s: A([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
mix = lambda a, b, k: a * (1 - np.asarray(k)[..., None]) + b * np.asarray(k)[..., None]
bump = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
smax = lambda a, b, k: -smin(-a, -b, k)
from kucing import NOISE
from scipy.ndimage import map_coordinates


def strands(P, along, length, fine, steps=20):
    """Hair as streaks along a direction, longer than `hairs` can make them."""
    s = sum(map_coordinates(NOISE, ((P + along * (t * length)) / fine).reshape(-1, 3).T.astype(np.float32), order=1, mode="grid-wrap") for t in np.linspace(-.5, .5, steps)).reshape(P.shape[:-1]); return np.clip(s / max(s.std(), 1e-6) / 1.6, -1.6, 1.6)


FINGERS = ("Index", "Middle", "Ring", "Pinky")
MAN = File(HERE.parent.parent / "assets" / "character.glb")


def man():
    g = MAN.g; j = g["skins"][0]["joints"]; names = [g["nodes"][i]["name"] for i in j]; up = {c: i for i in j for c in g["nodes"][i].get("children", [])}; parent = [names.index(g["nodes"][up[i]]["name"]) if i in up else -1 for i in j]; off = A([g["nodes"][i].get("translation", [0, 0, 0]) for i in j], float) * 10
    for i, n in enumerate(names):                                  # the same left and right
        if n.startswith("Left"): off[names.index("Right" + n[4:])] = off[i] * [-1, 1, 1]
        elif not n.startswith("Right"): off[i][0] = 0
    return names, parent, off


def carve(field, lo, hi, h, tris=None, block=8):
    """The surface of a field, looked for only where it can be."""
    lo, hi = A(lo, float), A(hi, float); n = np.ceil((hi - lo) / h / block).astype(int); c = np.stack(np.meshgrid(*[lo[i] + (np.arange(n[i]) + .5) * h * block for i in range(3)], indexing="ij"), -1); near = np.abs(field(c)) < h * block * 1.05; N_ = n * block + 1; F_ = np.full(N_, 9., np.float32); k = np.arange(block + 1)
    F_ = np.where(np.repeat(np.repeat(np.repeat(field(c) < 0, block, 0), block, 1), block, 2), -9., 9.).astype(np.float32); F_ = np.pad(F_, ((0, 1),) * 3, constant_values=9.); B = np.argwhere(near)
    g = np.stack(np.meshgrid(k, k, k, indexing="ij"), -1)
    for s in range(0, len(B), 400):
        b = B[s:s + 400]; i = b[:, None, None, None] * block + g; v = field(lo + i * h); F_[i[..., 0], i[..., 1], i[..., 2]] = v
    v, f, *_ = marching_cubes(np.pad(F_, 1, constant_values=9.), 0); v = (v - 1) * h + lo
    if trimesh.Trimesh(v, f, process=False).volume < 0: f = f[:, ::-1]
    if tris and len(f) > tris: v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=tris)
    v, f = tidy(np.asarray(v, float), np.asarray(f)); m = trimesh.Trimesh(v, f, process=False); lab = trimesh.graph.connected_component_labels(m.face_adjacency, node_count=len(f)); big = np.bincount(lab); keep = big[lab] > .02 * len(f); return tidy(v, f[keep])


def lathe(prof, c=(0, 0, 0), R=None, n=24):
    """prof: (height, radius) round the y axis, turned by R and put at c."""
    t = np.linspace(0, tau, n, endpoint=False); v = A([[r * np.sin(k), y, r * np.cos(k)] for y, r in prof for k in t]); m = len(prof); i = np.arange(m * n).reshape(m, n); a, b, d, e = (x.ravel() for x in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); f = np.vstack([np.stack([a, b, d], 1), np.stack([a, d, e], 1)]); return (R.apply(v) if R is not None else v) + c, f


def onto(a, b):
    """The turn that takes direction a to b."""
    a, b = unit(A(a, float)), unit(A(b, float)); c = np.cross(a, b); s = np.linalg.norm(c); return Rot.identity() if s < 1e-6 and a @ b > 0 else Rot.from_rotvec(c / max(s, 1e-9) * np.arctan2(s, a @ b))


def leaf(base, way, out, l, w, curl=.25, n=9, thick=.2, shape=((0, .45), (.15, .85), (.4, 1.), (.7, .62), (1, .02))):
    """A pointed, ridged leaf from `base` along `way`, its face towards `out`, the tip curling that way."""
    base, d, o = A(base, float), unit(A(way, float)), A(out, float); o = unit(o - d * (o @ d)); a = np.cross(d, o); t = np.linspace(0, 1, n); c = base + d * (t * l)[:, None] + o * (curl * l * t ** 2.2)[:, None]; r = w * np.interp(t, *zip(*shape)); rim = c[:, None] + a * (np.linspace(-1, 1, 3)[None, :, None] * r[:, None, None])
    v = np.vstack([(rim + o * (A([0, .32, 0])[None, :, None] * r[:, None, None])).reshape(-1, 3), (rim - o * (A([0, thick, 0])[None, :, None] * r[:, None, None]) - o * .02 * w).reshape(-1, 3)]); i = np.arange(3 * n).reshape(n, 3); p, q, s, u = (k.ravel() for k in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); f = np.vstack([np.stack([p, q, s], 1), np.stack([p, s, u], 1)]); K = 3 * n
    side = np.vstack([[(i[j, 0], i[j + 1, 0], i[j + 1, 0] + K), (i[j, 0], i[j + 1, 0] + K, i[j, 0] + K), (i[j, 2], i[j + 1, 2] + K, i[j + 1, 2]), (i[j, 2], i[j, 2] + K, i[j + 1, 2] + K)] for j in range(n - 1)]); f = np.vstack([f, f[:, ::-1] + K, side]); return (v, f) if trimesh.Trimesh(v, f, process=False).volume > 0 else (v, f[:, ::-1])


def cone(p, way, l, r, bend=(0, 0, 0), segs=9, n=8, blunt=.0):
    """A tooth, tusk, claw or horn: from p along `way`, its tip pulled along `bend`."""
    t = np.linspace(0, 1, n)[:, None]; d = unit(A(way, float)); c = A(p, float) + d * t * l + A(bend, float) * t ** 2 * l; return tube(c, r * (1 - (1 - blunt) * t[:, 0] ** 1.6) + .01 * r, segs, out=np.tile(np.cross(d, X if abs(d[0]) < .8 else Y), (n, 1)))


class Makhluk:
    """`size`: factors on the first character's bones. `r`: how thick it is. Head numbers are in units of `hs` from the head joint."""
    size = dict(leg=1., foot=1., torso=1., wide=1., hip=1., arm=1., hand=1., neck=1.); hs = 1.2; step = .06; head_step = .035; tris = 46000; head_tris = 26000; toes = 5; claws = None; gloss = .72; clips = ("Idle", "Walk", "Run", "Jump", "Punch", "Kick", "HitReact", "Fall", "Lying", "GetUp", "Dance", "Wave", "HandsUp"); skin_px = 2048; grip = None; iris = ("d8a018", "7a2408"); glow = None; pupil = .34; lids = "4a6a34"; white = "e8dcc0"
    stance = dict(hunch=0, head=0, arms=0, knees=0, spread=0); jaw_open = 3.; roar = 20.; ear = None

    # --- bones
    def prepare(self):
        names, parent, off = man(); s = self.size; k = np.ones((len(names), 3)); J = {n: i for i, n in enumerate(names)}
        for i, n in enumerate(names):
            m = n.replace("Left", "").replace("Right", "")
            if m in ("Leg", "Foot"): k[i] = s["leg"]
            elif m == "ToeBase": k[i] = (s["foot"], s["leg"] ** .5 if s["leg"] < 1 else 1, s["foot"])
            elif m == "UpLeg": k[i] = (s["hip"], s["torso"], s["torso"])
            elif m in ("Spine", "Spine1", "Spine2"): k[i] = s["torso"]
            elif m == "Shoulder": k[i] = (s["wide"], s["torso"], s["torso"])
            elif m == "Arm": k[i] = (s["wide"], s["torso"] * s.get("slope", 1), s["torso"])
            elif m in ("ForeArm", "Hand"): k[i] = s["arm"]
            elif "Hand" in m: k[i] = s["hand"]
            elif m == "Neck": k[i] = s["torso"]
            elif m == "Head": k[i] = s["neck"]
        off = off * k; heads = np.zeros_like(off)
        for i, p in enumerate(parent): heads[i] = off[i] + (heads[p] if p >= 0 else 0)
        foot = J["LeftToeBase"]; heads[:, 1] += self.sole() - heads[foot, 1]; names = names + ["Jaw"]; parent = parent + [J["Head"]]; self.H0 = heads[J["Head"]].copy(); self.J = J = {n: i for i, n in enumerate(names)}; self.names, self.parent, self.heads = names, parent, np.vstack([heads, self.H0 + A([0, *self.hinge]) * self.hs]); self.at = {n: self.heads[i] for n, i in J.items()}; self.off = off
    def sole(self): return self.r["foot"] * .62
    hinge = (.12, .10)
    on = lambda self, p: A(p, float) * self.hs + self.H0
    def __getitem__(self, n): return self.at[n if n in self.at else "Left" + n]

    # --- form
    def limbs(self):
        """Forms of the body, left side only."""
        r, P = self.r, self; S, E, W = P["Arm"], P["ForeArm"], P["Hand"]; U, K, F, T = P["UpLeg"], P["Leg"], P["Foot"], P["ToeBase"]; mid = lambda a, b, t: a + (b - a) * t; c = P["Spine2"]; rw, rh, rd = r["rib"]; bw, bh, bd = r["belly"]; hw, hh, hd = r["hip"]; z0 = r.get("z", 0)
        trunk = [("b", (0, c[1] - .25 * rh, z0), r["rib"], 0), ("b", (0, P["Spine"][1] + .5 * (P["Spine1"][1] - P["Spine"][1]), z0 + r.get("belly_z", .1) * bd), r["belly"], .45 * bw), ("b", (0, P["Hips"][1] - .15 * hh, z0 - .06 * hd), r["hip"], .4 * hw), ("r", [(0, c[1] + .5 * rh, z0 - .15 * rd), P["Neck"] + [0, 0, -.1 * rd], P.H0 + [0, .12 * P.hs, 0]], (r["neck"] * 1.45, r["neck"] * 1.12, r["neck"]), .35 * rw),
                 ("r", [P["Neck"] + [.25 * r["neck"], -.1 * rh, -.25 * rd], S + [-.25 * rw, .12 * r["delt"], -.1 * rd]], (r["trap"], r["trap"] * .85), .3 * rw), ("b", (.47 * rw, c[1] + .10 * rh, z0 + .64 * rd), (.48 * rw * r["pec"], .36 * rh, .40 * rd), .09 * rw), ("b", (.50 * rw, c[1] - .1 * rh, z0 - .55 * rd), (.52 * rw, .75 * rh, .45 * rd), .3 * rw)]
        if r.get("abs"): b0, b1 = P["Hips"][1] + .35 * hh, c[1] - .32 * rh; trunk += [("b", (.17 * bw, y, z0 + r.get("belly_z", .1) * bd + bd * (.98 * (1 - ((y - P["Spine"][1] - .5 * (P["Spine1"][1] - P["Spine"][1])) / bh) ** 2) ** .5) - .55 * r["abs"]), (.155 * bw, .16 * (b1 - b0), r["abs"]), .06 * bw) for y in np.linspace(b0, b1, 4)]
        a = r["arm"]; arm = [("b", S + [.02 * rw, -.12 * r["delt"], 0], (r["delt"] * .95, r["delt"] * 1.12, r["delt"]), .30 * rw), ("r", [S, mid(S, E, .45), E], (a[0] * .95, a[1], a[2]), .3 * a[0]), ("b", mid(S, E, .52) + [0, 0, .34 * a[1]], (a[1] * .72, a[1] * 1.2, a[1] * .75), .4 * a[1]), ("r", [E, mid(E, W, .28), mid(E, W, .75), W], (a[2] * .95, a[3], a[4] * 1.15, a[4]), .35 * a[2])]
        l = r["leg"]; leg = [("r", [U + [.12 * l[0], -.1 * l[0], 0], mid(U, K, .4), K], (l[0], l[0] * .95, l[1]), .5 * l[0]), ("b", mid(U, K, .4) + [.1 * l[0], 0, .35 * l[0]], (l[0] * .75, (U - K)[1] * .36, l[0] * .72), .4 * l[0]), ("b", K + [0, .05 * l[1], .35 * l[1]], (l[1] * .72, l[1] * .85, l[1] * .72), .3 * l[1]), ("r", [K, mid(K, F, .30) + [0, 0, -.25 * l[2]], mid(K, F, .75), F], (l[1] * .92, l[2], l[3] * 1.2, l[3]), .4 * l[1])]
        f = r["foot"]; d = (T - F) * [1, 0, 1]; d = d / np.linalg.norm(d); sd = np.cross(Y, d); y0 = f * .62; tip = T * [1, 0, 1]; fw = f * r.get("foot_wide", 1.)
        foot = [("r", [F * [1, 0, 1] - d * .75 * f + [0, .80 * f, 0], F * [1, 0, 1] + d * .5 * f + [0, 1.0 * f, 0]], (.80 * f, .95 * f), .5 * f), ("r", [F * [1, 0, 1] - [0, -.75 * f, 0] + sd * .15 * fw, tip + sd * .34 * fw + [0, .55 * f, 0]], (.72 * f, .58 * f), .35 * f), ("r", [F * [1, 0, 1] - [0, -.75 * f, 0] - sd * .15 * fw, tip - sd * .42 * fw + [0, .5 * f, 0]], (.70 * f, .50 * f), .35 * f)]; self.toe_tips = []
        n = self.toes; tr = f * (.42 if n == 5 else .55)
        for i in range(n):
            u = np.linspace(-.72, .78, n)[i] if n == 5 else np.linspace(-.66, .66, n)[i]; big = 1.25 - .12 * (n - 1 - i) * (5 / n) if n == 5 else 1.; q = tip + sd * u * fw * -1 * -1; e = q + d * f * (1.0 - .35 * abs(u - .5)) + sd * u * .10 * fw + [0, .32 * f, 0]; foot.append(("r", [q + [0, .5 * f, 0], (q + e) / 2 + [0, .52 * f, 0], e + [0, .06 * f, 0]], (tr * .95 * big, tr * 1.0 * big, tr * .85 * big), .10 * f)); self.toe_tips.append((e, d, tr * big))
        pr = r["palm"]; hand = [("r", [mid(W, P[f"Hand{n_}1"], .10), P[f"Hand{n_}1"]], (pr * 1.05, pr * .90), .7 * pr) for n_ in FINGERS]; self.tips = []; fr = r["finger"]
        for n_, q in (("Thumb", 1.25), ("Index", 1.0), ("Middle", 1.05), ("Ring", 1.), ("Pinky", .85)): a_, b_, c_ = (P[f"Hand{n_}{i}"] for i in (1, 2, 3)); e = c_ + (c_ - b_) * .95; hand.append(("r", ([mid(W, a_, .35)] if n_ == "Thumb" else []) + [a_, b_, c_, e], ((fr * q * 1.35,) if n_ == "Thumb" else ()) + (fr * q * 1.05, fr * q, fr * q * .95, fr * q * .80), .25 * pr)); self.tips.append((n_, e, unit(c_ - b_), fr * q * .8))
        return trunk + self.more_trunk(), arm, leg + foot, hand
    def more_trunk(self): return []

    def melt(self, q, forms, d=None):
        for kind, *a, k in forms:
            e = ball(q, *a) if kind == "b" else rods(q, *a, .4 * min(a[1])) if kind == "r" else self.slab(q, *a); d = e if d is None else smin(d, e, k) if k else np.minimum(d, e)
        return d
    @staticmethod
    def slab(q, c, r, turn):
        """An ellipsoid, turned."""
        return ball((q - c) @ Rot.from_euler("YXZ", turn, degrees=True).as_matrix(), (0, 0, 0), r)

    def trunk(self, p): return self.melt(mirror(p), self.F[0] + self.F[2])          # without arms: what cloth hangs on
    def body(self, p):
        q = mirror(p); t = self.melt(q, self.F[0]); t = self.melt(q, self.F[1], t); h = self.melt(q, self.F[3]); t = smin(t, h, .5 * self.r["palm"]); l = self.melt(q, self.F[2]); return np.maximum(smin(t, l, .30 * self.r["leg"][0]), -q[..., 1])

    def ears(self, u):
        b, way, out, l, w = self.ear; way, out = unit(A(way, float)), A(out, float); out = unit(out - way * (out @ way)); s = np.cross(way, out); p = u - A(b, float); a = (p @ way) / l; q = p @ s; o = p @ out + .10 * l * np.clip(a, 0, 1) ** 2; W = w * np.interp(a, [-.2, .15, .45, .8, 1.], [.55, .95, 1., .5, .05]); t = .07 * w ** .5 * np.interp(a, [0, 1], [1.2, .5]) + .015
        d = (np.sqrt((q / W) ** 2 + (o / t) ** 2) - 1) * np.minimum(W, t) * .8; d = np.maximum(d, np.maximum(-.25 - a, a - 1) * l); hollow = (np.sqrt((q / (W * .70)) ** 2 + ((o - .9 * t) / (t * .95)) ** 2 + ((a - .42) / .46) ** 2) - 1) * t * .7; return smax(d, -hollow, .03)

    def face_field(self, u):
        """The head in its own units, right half folded over the left."""
        d = self.melt(u, self.skull)
        if self.ear: d = smin(d, self.ears(u), .07)
        for kind, *a, k in self.hollows: d = smax(d, -(ball(u, *a) if kind == "b" else rods(u, *a) if kind == "r" else self.slab(u, *a)), k)
        e, r = A(self.eye[0], float), self.eye[1]; return smax(d, -(np.linalg.norm(u - e, axis=-1) - r * 1.02), .03)
    def head(self, p):
        q = mirror(p); d = self.face_field((q - self.H0) / self.hs) * self.hs; N = self["Neck"]; nr = self.r["neck"]; n = rods(p, [N + [0, -.8 * nr, -.05 * nr], N, self.H0 + [0, .12 * self.hs, 0]], (nr * 1.3, nr * 1.12, nr)); n = np.maximum(n, (N[1] - .35 * nr) - p[..., 1]); return smin(d, n, .35 * nr)

    # --- weights
    def ends(self):
        P = self; e = {"Hips": P["Spine"], "Spine": P["Spine1"], "Spine1": P["Spine2"], "Spine2": P["Neck"], "Neck": P["Head"], "Head": self.H0 + [0, 1.2 * self.hs, .2 * self.hs]}; r = self.r; t = {"Hips": r["hip"][0] * .8, "Spine": r["belly"][0] * .9, "Spine1": r["belly"][0], "Spine2": r["rib"][0] * .95, "Neck": r["neck"], "Head": self.hs * .8}
        for s in ("Left", "Right"):
            k = A([1 if s == "Left" else -1, 1, 1]); q = lambda n: P["Left" + n] * k; f = r["finger"]
            for a, b, w in (("Shoulder", "Arm", r["trap"] * .8), ("Arm", "ForeArm", r["arm"][0]), ("ForeArm", "Hand", r["arm"][2]), ("Hand", "HandMiddle1", r["palm"] * 1.6), ("UpLeg", "Leg", r["leg"][0]), ("Leg", "Foot", r["leg"][2]), ("Foot", "ToeBase", r["foot"])): e[s + a] = q(b); t[s + a] = w
            T, F = q("ToeBase"), q("Foot"); e[s + "ToeBase"] = T + unit((T - F) * [1, 0, 1]) * r["foot"]; t[s + "ToeBase"] = r["foot"] * .7
            for n in ("Thumb",) + FINGERS:
                for i in (1, 2): e[f"{s}Hand{n}{i}"] = q(f"Hand{n}{i + 1}"); t[f"{s}Hand{n}{i}"] = f
                e[f"{s}Hand{n}3"] = q(f"Hand{n}3") * 2 - q(f"Hand{n}2"); t[f"{s}Hand{n}3"] = f
        return e, t

    def skin(self, v, f=None, rounds=8):
        w = np.zeros((len(v), len(self.names))); e, t = self.ends(); sx = self.r["hip"][0]
        for n, b in e.items():
            a = self.at[n]; k = np.clip(((v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(v - a - k[:, None] * (b - a), axis=1) / t[n]; q = 1 / (d + .22) ** 7
            if n.startswith(("Left", "Right")): q = q * ease(v[:, 0] * (1 if n[0] == "L" else -1), -.02 * sx, .22 * sx)
            if "UpLeg" in n: q = q * (1 - ease(v[:, 1], self["UpLeg"][1] - .1 * sx, self["UpLeg"][1] + .75 * sx))
            if n in ("Head",): q = q * ease(v[:, 1], self.H0[1] - .5 * self.r["neck"], self.H0[1] + .3 * self.r["neck"]) * 6
            w[:, self.J[n]] = q
        w /= w.sum(1, keepdims=True)
        if f is not None:
            g = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); g = np.vstack([g, g[:, ::-1]]); M = coo_matrix((np.ones(len(g)), g.T), (len(v),) * 2).tocsr(); M.data[:] = 1; deg = np.maximum(np.asarray(M.sum(1)), 1)
            for _ in range(rounds): w = .5 * w + .5 * (M @ w) / deg
        return w / w.sum(1, keepdims=True)
    def only(self, n, v): return np.tile(np.eye(len(self.names))[self.J[n]], (len(v), 1))
    def near(self, v): return self.w[cKDTree(self.v).query(v)[1]]
    def loose(self, v):
        """For hair: stiff on the head, then lying on the body."""
        k = ease(v[:, 1], self["Neck"][1] - .2 * self.hs, self.H0[1] + .35 * self.hs)[:, None]; w = self.near(v); keep = [self.J[n] for n in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder")]; q = np.zeros_like(w); q[:, keep] = w[:, keep]; q[:, self.J["Spine2"]] += 1 - q.sum(1); return q * (1 - k) + self.only("Head", v) * k

    def stiff(self, v, w):
        """The skull and face turn as one, with the eyes and teeth in them; only the neck below bends."""
        u = (v - self.H0) / self.hs; k = np.maximum(ease(u[:, 1], -.32, .05), ease(u[:, 2], .15, .42))[:, None]; return w * (1 - k) + self.only("Head", v) * k

    def jawed(self, v, w):
        u = (mirror(v) - self.H0) / self.hs; y, z = u[:, 1], u[:, 2]; hy, hz = self.hinge; lip = self.lip(u[:, 0]); k = ease(lip - y, -.015, .05) * ease(z, hz - .05, hz + .35) * (1 - ease(lip - y, self.jaw_deep, self.jaw_deep * 1.9)); k = (k * (w[:, self.J["Head"]] + w[:, self.J["Neck"]]))[:, None]; return w * (1 - k) + self.only("Jaw", v) * k
    jaw_deep = .75

    # --- paint
    def coat(self, P, N):
        c = self.ground(P, N); a, h = self.paint(c); m = np.zeros(P.shape[:-1]) if not self.claws else np.max([np.exp(-(np.linalg.norm(mirror(P) - e, axis=-1) / (r * 1.3)) ** 2) for _, e, _, r in self.tips] + [np.exp(-(np.linalg.norm(mirror(P) - e, axis=-1) / (r * 1.3)) ** 2) for e, _, r in self.toe_tips], 0); return a * (1 - .25 * m)[..., None], h
    def ground(self, P, N):
        u = self.r["rib"][0]; return dict(P=P, N=N, q=mirror(P), x=np.abs(P[..., 0]), y=P[..., 1], z=P[..., 2], broad=waves(P / u, (.9,) * 3, 21), mid=waves(P / u, (2.6,) * 3, 22), fine=waves(P / u, (9.,) * 3, 23, 20), u=(mirror(P) - self.H0) / self.hs, unit=u)
    def face_coat(self, P, N):
        c = self.ground(P, N); a, h = self.paint(c); u = c["u"]; a, h2 = self.features(a, c); d = np.linalg.norm(u - A(self.eye[0]), axis=-1); a = a * (1 - .62 * (1 - ease(d, self.eye[1] * 1.0, self.eye[1] * 1.55)))[..., None]; e = max((ease(-(ball(u, *f[1:-1]) if f[0] == "b" else rods(u, *f[1:-1]) if f[0] == "r" else self.slab(u, *f[1:-1])), -.004, .02) for f in self.hollows if f[0] != "x"), key=lambda m: m.sum()) if False else self.inside(u)
        a = mix(a, mix(np.broadcast_to(hexa("2a0608"), P.shape), np.broadcast_to(hexa("8a3230"), P.shape), ease(u[..., 2], self.mouth[2] - .30, self.mouth[2] + .05)), e); return a, (h + h2) * (1 - e)
    def inside(self, u): return ease(-self.melt(u, [f[:-1] + (0,) for f in self.hollows[:self.mouths]]), -.012, .012) if self.mouths else np.zeros(u.shape[:-1])
    mouths = 1
    def features(self, a, c): return a, 0 * c["x"]

    def eyes(self, P, N):
        e = self.on(self.eye[0]); g = unit(A(self.eye[2], float)); d = unit(mirror(P) - e); side = unit(np.cross(Y, g)); up = np.cross(g, side); a, b, f = d @ side, d @ up, d @ g; r = np.where(f > 0, np.hypot(a, b), 2); R = self.eye[3]; hi, lo = hexa(self.iris[0]), hexa(self.iris[1]); w = np.broadcast_to(hexa(self.white), P.shape) * (1 - .35 * ease(r, .55, 1.))[..., None]; w = mix(w, hexa("a83224"), .35 * np.clip(waves(P / self.hs, (9, 9, 9), 3, sharp=4), 0, 1) * ease(r, .3, .8))
        c = mix(np.broadcast_to(hi, P.shape), np.broadcast_to(lo, P.shape), ease(r / R, .45, 1.)) * (1 + .15 * np.sin(np.arctan2(b, a) * 30))[..., None]; c = mix(c, w, ease(r / R, .95, 1.08)); c = c * (1 - .7 * bump(r / R, 1., .10))[..., None]; c = mix(c, A([.01, .008, .008]), 1 - ease(r / R, self.pupil * .9, self.pupil * 1.1)) if self.pupil else c
        return mix(c, np.ones(3), .92 * (1 - ease(np.hypot(a * np.sign(P[..., 0]) - .20 * R / .5, b - .24 * R / .5), .07, .12))), 0 * a

    # --- parts
    def add(self, name, parts, colour, w, rough=.5, metal=0., paint=None, size=512, glow=None, soft=0):
        v, f = join(*parts) if isinstance(parts, list) else parts; p = Piece(name, v, f, w(v) if callable(w) else self.only(w, v), paint, size, rough, thick=0, colour=colour); p.sew(self.g, self.world); m = self.g.g["materials"][-1]
        if metal: m["pbrMetallicRoughness"]["metallicFactor"] = metal
        if glow: m["emissiveFactor"] = list(glow)
        return p

    def rays(self, c, axis, field=None, n=48, reach=None, inner=False):
        """Distances from c to the surface, all round an axis. inner: the first way out instead of the last."""
        ax = unit(A(axis, float)); a = unit(np.cross(ax, X if abs(ax[0]) < .8 else Z)); b = np.cross(ax, a); t = np.linspace(0, tau, n, endpoint=False); d = a * np.cos(t)[:, None] + b * np.sin(t)[:, None]; reach = reach or 2.2 * self.r["rib"][0]; r = np.linspace(0, reach, 160); F_ = (field or self.body)((A(c, float) + d[:, None] * r[None, :, None]).reshape(-1, 3)).reshape(n, -1); k = np.maximum((F_ > 0).argmax(1), 1) if inner else np.minimum(159 - (F_[:, ::-1] < 0).argmax(1) + 1, 159); k = np.where((F_ < 0).any(1), k, 1); i = np.arange(n); f0, f1 = F_[i, k - 1], F_[i, k]; return d, r[k - 1] + (r[1]) * np.clip(-f0 / np.where(np.abs(f1 - f0) < 1e-6, 1, f1 - f0), 0, 1), ax

    def cuff(self, a, b, t0, t1, thick, rows=(( 0, .2), (.04, 1.), (.5, 1.15), (.96, 1.), (1, .2)), n=40, field=None):
        """A band round a limb from a to b."""
        a, b = A(a, float), A(b, float); v = []
        for t, k in rows: c = a + (b - a) * (t0 + (t1 - t0) * t); d, r, _ = self.rays(c, b - a, field, n, 2.6 * np.linalg.norm(b - a) * .5, True); r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4; v.append(c + d * (np.maximum(r, r.mean() * .85) + thick * k)[:, None])
        return self.loft(A(v))
    @staticmethod
    def loft(v):
        """Rings of points, each closed: a surface facing outwards."""
        m, n = v.shape[:2]; i = np.arange(m * n).reshape(m, n); a, b, c, d = (x.ravel() for x in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); f = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); p = v.reshape(-1, 3); t = trimesh.Trimesh(p, f, process=False); mid = v.mean(1)[f[:, 0] // n]; return p, f if ((p[f].mean(1) - mid) * t.face_normals).sum() > 0 else f[:, ::-1]

    def wrap(self, y1, hem, gap, flare=0., folds=0., seed=1, n=150, rows=26, over=None):
        """Cloth hanging from the waist at y1. hem(th): how far down it reaches; th 0 in front, growing to its left. Returns v, f and (th, how far down 0..1) per point."""
        th = np.linspace(0, tau, n, endpoint=False); d = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); ys = np.linspace(y1, min(hem(th)), 22); c = A([0, 0, self.r.get("z", 0)]); R = []
        for y in ys:
            q = np.linspace(0, 2.4 * self.r["hip"][0], 140); F_ = self.trunk((c + [0, y, 0] + d[:, None] * q[None, :, None]).reshape(-1, 3)).reshape(n, -1); k = 139 - (F_[:, ::-1] < 0).argmax(1); R.append(np.where((F_ < 0).any(1), q[k], 0))
        R = A(R); p = np.stack([R * np.sin(th), R * np.cos(th)], -1)
        from scipy.spatial import ConvexHull
        for i in range(len(ys)):                                       # hanging cloth spans the gap between the legs
            h = p[i][R[i] > 0]; h = h[ConvexHull(h).vertices]; e = np.roll(h, -1, 0) - h; nn = np.stack([e[:, 1], -e[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); o = (nn * h).sum(1); D = np.stack([np.sin(th), np.cos(th)], 1) @ nn.T; R[i] = np.where(D > 1e-6, o / np.maximum(D, 1e-6), 9e9).min(1)
        for i in range(1, len(ys)): R[i] = np.maximum(R[i], R[i - 1] * (1 - .012))
        rng = np.random.default_rng(seed); ph = rng.uniform(0, tau, 4); t = np.linspace(0, 1, rows)[:, None]; low = hem(th); y = y1 + (low - y1) * t; r = np.stack([np.interp(-y[:, i], -ys, R[:, i]) for i in range(n)], 1); wv = sum(np.sin(th * k + s) for k, s in zip((9, 13, 17, 22), ph)) / 2; dn = (y1 - y) / (y1 - ys[-1]); r = r + gap * (1 + .4 * dn) + flare * dn ** 1.3 + folds * wv * ease(dn, .02, .5) * (.35 + dn); v = np.stack([r * np.sin(th), y, r * np.cos(th) + c[2]], -1); p, f = self.loft(v); return p, f, np.stack([np.broadcast_to(th, y.shape), dn * 1.], -1).reshape(-1, 2)
    follow = -.15
    def hang(self, v):
        """Weights of a loincloth: with the hips, lower down more and more with the thigh of that side."""
        y0 = self["UpLeg"][1]; L = y0 - self["Leg"][1]; dn = ease((y0 - v[:, 1]) / L, self.follow, .9) * .93; s = ease(v[:, 0] / self["UpLeg"][0], -1.3, 1.3); w = np.zeros((len(v), len(self.names))); w[:, self.J["Hips"]] = 1 - dn; w[:, self.J["LeftUpLeg"]] = dn * s; w[:, self.J["RightUpLeg"]] = dn * (1 - s); up = ease(v[:, 1], self["Spine"][1], self["Spine1"][1])[:, None]; return w * (1 - up) + self.only("Spine", v) * up

    def push(self, p, lift, field=None, n=14):
        """Points inside the body come out, to `lift` above it."""
        f = field or self.whole; p = A(p, float).copy(); h = .03
        for _ in range(n):
            d = f(p); m = d < lift
            if not m.any(): break
            q = p[m]; g = unit(np.stack([f(q + h * e) - f(q - h * e) for e in np.eye(3)], -1)); p[m] = q + g * (np.minimum(lift - d[m], .3 * self.hs))[:, None]
        return p
    def whole(self, p): return np.minimum(self.body(p), self.head(p))

    def lock(self, root, way, l, r, fall=1., lift=.05, n=9, segs=5, wave=.12, seed=0, flat=.45):
        """A lock of hair: starts along `way`, falls, and lies on whatever is under it."""
        g = np.random.default_rng(seed); t = np.linspace(0, 1, n); d = unit(A(way, float)); s = l / (n - 1); p = [A(root, float)]; ph = g.uniform(0, 6)
        for i in range(1, n): d = unit(d + fall * A([0, -.42, 0]) + wave * A([np.sin(ph + i * 1.3), 0, np.cos(ph + i * 1.1)])); p.append(self.push((p[-1] + d * s)[None], lift + r * .35)[0]); d = unit(p[-1] - p[-2])
        c = CubicSpline(t, A(p)); q = np.linspace(0, 1, n + 4); c = c(q); T = np.gradient(c, axis=0); o = np.cross(T, np.cross(c - self.H0, T) + 1e-6); return tube(c, r * np.interp(q, [0, .15, .6, 1], [.7, 1., .8, .04]), segs, flat=flat, out=unit(o))

    def hair_paint(self, dark, light, parts=None):
        """parts: the locks, each a tube; the streaks follow every one of them."""
        if parts:
            v = np.vstack([p[0] for p in parts]); a, i = [], []
            for k, (p, f) in enumerate(parts): sg = next((s for s in (5, 6, 4, 8, 18) if len(p) % s == 0 or (len(p) - 2) % s == 0), 5); a.append((np.arange(len(p)) % sg) * tau / sg); i.append(np.full(len(p), k))
            a, i, tree = np.concatenate(a), np.concatenate(i), cKDTree(v)
        def f(P, N):
            if parts: d, j = tree.query(P.reshape(-1, 3), 3); w = 1 / (d + 1e-3); w = w * (i[j] == i[j[:, :1]]); w /= w.sum(1, keepdims=True); q = np.arctan2((np.sin(a[j]) * w).sum(1), (np.cos(a[j]) * w).sum(1)); m = i[j[:, 0]]; k = (.8 * np.sin(3 * q + m * 1.7) + .8 * np.sin(7 * q + m * 2.3) + .6 * np.sin(13 * q + m) + .5 * np.sin(m * 12.9)).reshape(P.shape[:-1]) / 1.4
            else: k = strands(P, np.broadcast_to(A([.05, -1., .05]), P.shape), .9 * self.hs, .022 * self.hs)
            return mix(np.broadcast_to(hexa(dark), P.shape), np.broadcast_to(hexa(light), P.shape), np.clip(.35 + .5 * k, 0, 1)), .012 * k
        return f

    def nails(self, l, colour, hand=1., rough=.4, down=.0):
        out = {}
        for s in (1, -1):
            for n_, e, d, r in self.tips: out.setdefault(("Left" if s > 0 else "Right") + f"Hand{n_}3", []).append(cone((e - d * r * .3) * [s, 1, 1], d * [s, 1, 1], l * hand + r * .5, r * .72, A([0, -.0, 0]) + unit(np.cross(d, [0, 0, 1.])) * [s, 1, 1] * 0))
            for e, d, r in self.toe_tips: out.setdefault(("Left" if s > 0 else "Right") + "ToeBase", []).append(cone((e + d * r * .35 + [0, r * .25, 0]) * [s, 1, 1], d * [s, 1, 1] + [0, -.12, 0], l * .8 + r * .4, r * .62, (0, -.35, 0)))
        v, f = join(*[p for q in out.values() for p in q]); w = np.vstack([self.only(b, p[0]) for b, q in out.items() for p in q]); self.add("Kuku", (v, f), colour, lambda _: w, rough)

    def lid_mesh(self, s):
        e, r, g = self.on(self.eye[0]), self.eye[1] * self.hs * 1.045, unit(A(self.eye[2], float)); side = unit(np.cross(Y, g)); up = np.cross(g, side); m, n = 12, 17; k, a = np.meshgrid(np.linspace(-1., 1., m), np.linspace(-1.45, 1.45, n), indexing="ij"); tilt = np.radians(self.lid_tilt)
        def pts(el): u, v = np.cos(el) * np.sin(a), np.sin(el); u, v = u * np.cos(tilt) - v * np.sin(tilt), u * np.sin(tilt) + v * np.cos(tilt); return (e + r * ((np.cos(el) * np.cos(a))[..., None] * g + u[..., None] * side + v[..., None] * up)).reshape(-1, 3) * [s, 1, 1]
        i = np.arange(m * n).reshape(m, n); p, b, c, d = (q.ravel() for q in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); f = np.vstack([np.stack([p, b, c], 1), np.stack([p, c, d], 1)]); return pts(np.linspace(self.lid_at, 1.5, m)[:, None] + 0 * k), pts(np.linspace(-.95, 1.5, m)[:, None] + 0 * k), f if s > 0 else f[:, ::-1]
    lid_at = .62; lid_tilt = 0.

    # --- movements
    def movements(self):
        """His clips, bent to this stance."""
        J, P_, N = self.J, self.parent, len(self.names); st = {**dict(hunch=0, head=0, arms=0, knees=0, spread=0), **self.stance}; g = self.g; off = np.diff(np.r_[0]); H = self.heads; o0 = np.vstack([man()[2], [0, 0, 0]]); on = A([H[i] - (H[p] if p >= 0 else 0) for i, p in enumerate(P_)]); eul = lambda *a: Rot.from_euler("xyz", a, degrees=True)
        leg_n, leg_o = H[J["LeftUpLeg"]][1] - H[J["LeftFoot"]][1], 8.32; ratio = leg_n / leg_o; n0 = N - 1; low = [J[a + b] for a in ("Left", "Right") for b in ("Foot", "ToeBase")]; r = self.r; thick = {"Hips": r["hip"][2] * .9, "Spine2": r["rib"][2] * .95, "Head": self.hs * .7, "LeftForeArm": r["arm"][2], "RightForeArm": r["arm"][2], "LeftLeg": r["leg"][1], "RightLeg": r["leg"][1]}
        def fk(loc, off_):
            W, p = [None] * N, [None] * N
            for i in range(N):
                q = P_[i]; W[i] = loc[i] if q < 0 else W[q] * loc[i]; p[i] = np.zeros((len(loc[0]), 3)) if q < 0 else p[q] + W[q].apply(off_[i])
            return W, p
        for a in MAN.g["animations"]:
            name = a["name"]
            if name not in self.clips: continue
            t = MAN.acc(a["samplers"][0]["input"])[:, 0]; tr = {}
            for c in a["channels"]: tr[c["target"]["path"], c["target"]["node"]] = MAN.acc(a["samplers"][c["sampler"]]["output"])
            j0 = MAN.g["skins"][0]["joints"]; F_ = len(t); full = lambda v: v if len(v) == F_ else np.repeat(v, F_, 0); root = full(tr["translation", j0[0]]) * 10; loc = [Rot.from_quat(full(tr["rotation", j0[i]])) for i in range(n0)] + [Rot.identity(F_)]; W0, p0 = fk(loc, o0); flat = name in ("Fall", "Lying", "GetUp"); up_ = np.clip(W0[0].apply(Y)[:, 1], 0, 1) if flat else np.ones(F_); h = st["hunch"]; L = list(loc); E = lambda ang, ax=X: Rot.from_rotvec(np.outer(np.radians(ang) * up_, ax))
            for n, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)): L[J[n]] = L[J[n]] * E(h * k)
            L[J["Neck"]] = L[J["Neck"]] * E(st["head"] - h * .45); L[J["Head"]] = L[J["Head"]] * E(-h * .55)
            for s, k in (("Left", 1), ("Right", -1)):                  # the arms keep hanging as they did, only further out
                W, _ = fk(L, on); i = J[s + "Arm"]; yaw = W0[0]; want = yaw * Rot.from_rotvec(np.outer(np.full(F_, np.radians(st["arms"] * k)), Z)) * yaw.inv() * W0[i]; L[i] = W[P_[i]].inv() * want
                kn, sp = st["knees"], st["spread"] * k; i, j, f = J[s + "UpLeg"], J[s + "Leg"], J[s + "Foot"]; a_, b_ = E(-kn) * E(sp, Z), E(kn * .85) * E(sp * .4, Z); L[i], L[j], L[f] = loc[i] * a_, a_.inv() * loc[j] * b_, b_.inv() * loc[f]
            if name in self.holding:                                  # hands that carry something stay up in front
                for side, (up, fore, palm) in self.hold.items():
                    k = A([1 if side == "Left" else -1, 1, 1]); S_, E_, W_ = (self["Left" + n] * k for n in ("Arm", "ForeArm", "Hand")); pn = self.palm_way(side); q1 = onto(E_ - S_, A(up, float) * k); fo = unit(A(fore, float) * k); q2 = onto(W_ - E_, fo); now = q2.apply(pn); want = A(palm, float) * k; flat_ = lambda v: unit(v - fo * (v @ fo)); now, want = flat_(now), flat_(want); q2 = Rot.from_rotvec(fo * np.arctan2(np.cross(now, want) @ fo, now @ want)) * q2; W, _ = fk(L, on); c = W[J["Spine2"]]; i = J[side + "Arm"]; sway = Rot.from_rotvec(np.outer(np.radians(3.5) * np.sin(tau * t / t[-1] * (1 if name == "Idle" else 2)), X)); L[i] = W[P_[i]].inv() * c * sway * q1; L[J[side + "ForeArm"]] = Rot.from_quat(np.repeat((q1.inv() * q2).as_quat()[None], F_, 0)); L[J[side + "Hand"]] = Rot.identity(F_)
            if self.grip:
                for n, q in self.grip_turns().items(): L[J[n]] = Rot.from_quat(np.repeat(q.as_quat()[None], F_, 0))
            roar = {"Punch": bump(t / t[-1], .45, .3), "Kick": bump(t / t[-1], .45, .3), "HitReact": bump(t / t[-1], .3, .3), "Dance": .25 + .25 * np.sin(t * 6), "HandsUp": ease(t / t[-1], .1, .4)}.get(name, 0 * t); breath = .5 + .5 * np.sin(tau * t / t[-1]) if name == "Idle" else 0 * t; L[J["Jaw"]] = Rot.from_rotvec(np.outer(np.radians(self.jaw_open * breath + self.roar * roar), X))
            W, p = fk(L, on); c0 = root[:, 1] + np.min([p0[i][:, 1] - o0_ for i, o0_ in zip(low, (.86, .45) * 2)], 0); y = c0 * ratio - np.min([p[i][:, 1] - H[i][1] for i in low], 0); y = np.maximum(y, np.max([v - p[J[n]][:, 1] for n, v in thick.items()], 0)); R = np.stack([root[:, 0] * ratio, y, root[:, 2] * ratio], 1)
            q = A([w.as_quat() for w in L]).transpose(1, 0, 2)
            for i in range(1, F_): q[i] = np.where((q[i] * q[i - 1]).sum(1)[:, None] < 0, -q[i], q[i])
            x = dict(a["extras"]); 
            if "speed" in x: x["speed"] = round(x["speed"] * ratio * self.pace, 3); x["own"] = True
            step = 2 if t[-1] > 1.6 and name != "Jump" else 1; k = np.unique(np.r_[np.arange(0, F_, step), F_ - 1]); g.animation(name, t[k] * (1 if name in ("Fall", "GetUp") or not self.slow else self.slow), q[k], self.world(R[k]), {**x, **({"duration": round(x["duration"] * self.slow, 3)} if self.slow and name not in ("Fall", "GetUp") else {}), **({"hit": round(x["hit"] * self.slow, 3)} if self.slow and "hit" in x else {}), **({"speed": round(x["speed"] / self.slow, 3)} if self.slow and "speed" in x else {})})
    pace = 1.; slow = None; hold = {}; holding = ("Idle", "Walk", "Run", "Jump")

    def palm_way(self, s):
        """The way the palm of the open hand faces."""
        k = A([1 if s == "Left" else -1, 1, 1]); i, p, w = (self.at["LeftHand" + n] * k for n in ("Index1", "Pinky1", "")); pn = np.cross(unit(i - p), unit((i + p) / 2 - w)); return pn if pn @ (self.at["LeftHandMiddle2"] * k - self.at["LeftHandMiddle1"] * k) > 0 else -pn

    def fist(self, s="Right"):
        """Where a rod lies in the closed hand, and which way it points (out on the side of the thumb)."""
        k = A([1 if s == "Left" else -1, 1, 1]); i, p, w = (self["Hand" + n] * k for n in ("Index1", "Pinky1", "")) if False else (self.at["LeftHandIndex1"] * k, self.at["LeftHandPinky1"] * k, self.at["LeftHand"] * k); ax = unit(i - p); fw = unit((i + p) / 2 - w); th = self.at["LeftHandThumb1"] * k; pn = np.cross(ax, fw); pn = pn if pn @ (self.at["LeftHandMiddle2"] * k - self.at["LeftHandMiddle1"] * k) > 0 else -pn; return (i + p) / 2 - fw * .35 * self.r["finger"] + pn * (self.r["palm"] * .95 + self.grip), ax, pn, fw
    def grip_turns(self, s="Right", deg=(62, 74, 40)):
        _, ax, pn, fw = self.fist(s); t = {}; turn = np.sign(np.cross(ax, fw) @ pn)
        for n in FINGERS:
            for i, d in zip((1, 2, 3), deg): t[f"{s}Hand{n}{i}"] = Rot.from_rotvec(ax * turn * np.radians(d))
        for i, d in zip((1, 2, 3), (18, 28, 30)): t[f"{s}HandThumb{i}"] = Rot.from_rotvec(ax * turn * np.radians(d) * .8)
        t[f"{s}Hand"] = Rot.identity(); return t

    # --- all together
    def build(self, path, anim=True):
        self.prepare(); self.F = self.limbs(); g = self.g = GLB(); world = self.world = lambda p: p * .1; g.skeleton(self.names, self.parent, world(self.heads)); w_ = max(e[0] for _, e, _, _ in self.tips) + 1.0 * self.r["palm"]; w_ = max(w_, self["Arm"][0] + self.r["delt"] * 1.3); dp = max(self.r["rib"][2], self.r["belly"][2]) * 1.6; front = max(max(e[2] for _, e, _, _ in self.tips), max(e[2] + r * 1.5 for e, _, r in self.toe_tips), dp) + .3 * self.r["palm"]
        v, f = carve(self.body, [-w_, 0, -dp - .3], [w_, self.H0[1] + .1, front], self.step, self.tris); v, f = self.shag(v, f, False); self.v, self.bf, self.w = v, f, self.skin(v, f)
        self.surface("Kulit", v, f, self.w, self.coat, self.skin_px); self.face()
        self.extras()
        if anim: self.movements()
        self.finish(path)
    def finish(self, path):
        g = self.g; g.occlude(lambda n: n != "Api", reach=.05 * self.r["rib"][0]); g.save(path); print(path, len(g.bin) // 1024, "KB,", sum(len(t) for _, _, _, t, _ in g.placed), "segitiga", flush=True)

    def surface(self, name, v, f, w, paint, size, morph=None):
        """A painted part of the skin."""
        g, world = self.g, self.world; p = Piece(name, v, f, w, paint, size, self.gloss, thick=0, fine=.5); mat = g.material(name, g.texture(p.pic, quality=90), rough=self.gloss, normal=g.texture(p.bump, quality=88), nscale=1.); p.shine(g, mat); g.mesh(name, world(p.v), p.uv, [(tuple(a), tuple(b)) for a, b in zip(p.vm[p.t], p.t)], p.w, mat, p.n, morph)

    def face(self):
        """Head, eyes and lids."""
        g, world = self.g, self.world; b = self.box; v, f = carve(self.head, self.H0 + A([-b[0], -.75, -b[2]]) * self.hs, self.H0 + A([b[0], b[1], b[3]]) * self.hs, self.head_step, self.head_tris); v, f = self.shag(v, f, True); w = self.jawed(v, self.stiff(v, self.skin(v, f, 4))); R = Rot.from_euler("x", 14, degrees=True); at = self.heads[self.J["Jaw"]]; k = w[:, [self.J["Jaw"]]]; u = (mirror(v) - self.H0) / self.hs; ey, ez = self.eye[0][1], self.eye[0][2]; brow = ease(u[:, 1], ey + .4 * self.eye[1], ey + 1.4 * self.eye[1]) * (1 - ease(u[:, 1], ey + 2.5 * self.eye[1], ey + 4.5 * self.eye[1])) * ease(u[:, 2], ez - .4, ez); smile = np.exp(-(np.linalg.norm(u - A([self.mouth[3], self.mouth[1], self.mouth[2] - .08]), axis=1) / .24) ** 2); o = lambda d: (world(d), 0 * d)
        self.surface("Kepala", v, f, w, self.face_coat, 1536, {"mouthOpen": o((R.apply(v - at) + at - v) * k), "browDown": o(np.stack([-.10 * v[:, 0] * brow, -.10 * self.hs * brow * (1 - .5 * u[:, 0]), .02 * brow], 1)), "smile": o(np.stack([np.sign(v[:, 0]) * .05 * self.hs * smile, .07 * self.hs * smile, 0 * smile], 1))})
        for s, n in ((1, "L"), (-1, "R")):
            m = trimesh.creation.icosphere(4, self.eye[1] * self.hs); gz = unit(A(self.eye[2], float)) * [s, 1, 1]; ve, fe = tidy(m.vertices, m.faces[(m.vertices[m.faces].mean(1) @ gz) > -.2 * self.eye[1] * self.hs]); ve = ve + self.on(self.eye[0]) * [s, 1, 1]; Piece("Eyes", ve, fe, self.only("Head", ve), self.eyes, 256, .08, thick=0, fine=0).sew(g, world)
            if self.glow: m_ = g.g["materials"][-1]; m_["emissiveFactor"] = list(self.glow); m_["emissiveTexture"] = m_["pbrMetallicRoughness"]["baseColorTexture"]
            a, b_, fe = self.lid_mesh(s); c = self.on(self.eye[0]) * [s, 1, 1]; na, nb = unit(a - c), unit(b_ - c); g.mesh("Lid" + n, world(a), np.zeros((len(a), 2)), [(tuple(t), (0, 0, 0)) for t in fe], self.only("Head", a), g.material("Lid", color=(*(hexa(self.lids) ** 2.2), 1), rough=.8, double=True), na, {"blink": (world(b_ - a), nb - na), "squint": (world((b_ - a) * .3), (nb - na) * .3)})
    box = (1.3, 1.7, 1.2, 1.5)
    def shag(self, v, f, head): return v, f
    def extras(self): pass


def main(all_):
    a = [v for v in sys.argv[2:] if v[0] != "-"]
    for n in a or all_: all_[n]().build(f"{sys.argv[1]}/{n}.glb", "--no-anim" not in sys.argv)
