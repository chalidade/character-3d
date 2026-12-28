"""Four-legged animals besides the cat: dogs, cattle, goats. python3 kaki4.py out-folder [name...] [--no-anim]

Decimetres, y up, z towards the nose, +x is its left; the GLB is in metres. An animal is a dictionary: where its joints are, the balls and
rods its body is melted together from, eyes, ears, horns and a painter for the coat. Bones and clips have the names of the cat's."""
import sys
from pathlib import Path
import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent.parent / "character"))
from glb import GLB
from sculpt import ball, solid
from tailor import Piece, ease, join, smin, tidy, tube, unit, waves
from kucing import hairs, mirror, rods
import gerak

A = np.array
hexa = lambda s: A([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
mix = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]


class Beast:
    """Joints, forms and all that hangs on them. Subclasses fill in the numbers; `hs` enlarges the head round its joint."""
    kind = "dog"; scale = 1.; hs = 1.; tris = 26000; step = .07; fluff = 0.; lock = 1.1; horns = None; toes = "paw"; droop = False; gaze = (.45, .03, .9); eye_r = .14; lid = "8a5a30"; ear_wide = .3; ear_cup = .12; tail_r = (.2,) * 7; iris = ("5a3416", "2a160a"); thick = {}; fur_len, fur_fine = .28, .016

    def h(self, p):
        """A place on the head, in the head's own size."""
        H = A(self.joints["Head"], float); return H + (A(p, float) - H) * self.hs

    def prepare(self):
        J_ = self.joints; b = [("Hips", None), ("Spine", "Hips"), ("Chest", "Spine"), ("Neck", "Chest"), ("Head", "Neck"), ("EarL", "Head"), ("EarR", "Head")]; pos = {**{n: A(J_[n], float) for n in ("Hips", "Spine", "Chest", "Neck", "Head")}}
        e = self.h(self.ear[0][0]); pos["EarL"], pos["EarR"] = e, e * [-1, 1, 1]
        for s, k in (("L", 1), ("R", -1)):
            for n, p in (("Arm", "Chest"), ("Fore", "Arm" + s), ("Hand", "Fore" + s), ("Thigh", "Hips"), ("Shin", "Thigh" + s), ("Hock", "Shin" + s), ("Toe", "Hock" + s)): b.append((n + s, p)); pos[n + s] = A(J_[n], float) * [k, 1, 1]
        from scipy.interpolate import CubicSpline
        c = CubicSpline(np.arange(7), A(self.tail_path, float)); self.tail = c(np.linspace(0, 6, 31)); self.tail_w = np.interp(np.linspace(0, 6, 31), np.arange(7), self.tail_r)
        for i in range(6): b.append((f"Tail{i}", f"Tail{i - 1}" if i else "Hips")); pos[f"Tail{i}"] = self.tail[5 * i]
        self.names = [n for n, _ in b]; self.J = {n: i for i, n in enumerate(self.names)}; self.parent = [self.J[p] if p else -1 for _, p in b]; self.heads = A([pos[n] for n in self.names]); self.EYE = self.h(self.eye); self.ER = self.eye_r * self.hs; self.GAZE = unit(A(self.gaze, float))
        self.run_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.tail, axis=0), axis=1))]
        self.paws = {}
        for n in ("HandL", "HandR", "ToeL", "ToeR"): self.paws[n] = pos[n] * [1, 0, 1]

    # --- form
    def head(self, q):
        """The head field: `self.skull` in head size, then sockets for the eyes."""
        H = A(self.joints["Head"], float); u = (q - H) / self.hs + H; d = None
        for kind, *a, k in self.skull:
            e = ball(u, *a) if kind == "b" else rods(u, *a); d = e if d is None else smin(d, e, k)
        d = d * self.hs; return -smin(-d, ball(q, self.EYE + self.GAZE * self.ER * .30, (self.ER * .99,) * 3), .25 * self.ER)

    def body(self, p):
        q = mirror(p); d = None
        for kind, *a, k in self.trunk:
            e = ball(q, *a) if kind == "b" else rods(q, *a); d = e if d is None else smin(d, e, k)
        d = smin(d, self.head(q), self.join)
        for kind, *a, k in self.legs:
            e = ball(q, *a) if kind == "b" else rods(q, *a); d = smin(d, e, k)
        for n in ("Hand", "Toe"):
            c = A(self.joints[n], float); d = smin(d, self.foot(q, c[0], c[2] + self.foot_out[n == "Toe"]), self.foot_k)
        return smin(d, rods(p, self.tail, self.tail_w), self.tail_k)

    def foot(self, q, x, z):
        r = self.foot_r
        if self.toes == "paw":
            d = ball(q, (x, .75 * r, z), (r, .78 * r, 1.2 * r))
            for i, a in enumerate((-.68, -.24, .24, .68)): d = smin(d, ball(q, (x + a * r, .52 * r, z + (1.0 - .22 * (i in (0, 3))) * r), (.32 * r, .50 * r, .52 * r)), .14 * r)
        else:                                                      # two claws and the pastern above them
            d = 9.
            for s in (-1, 1): d = np.minimum(d, rods(q, [(x + s * .40 * r, 1.55 * r, z - .55 * r), (x + s * .46 * r, .38 * r, z + .18 * r)], (.44 * r, .50 * r)))
        return np.maximum(d, -q[..., 1])

    def tail_at(self, P):
        best = np.full(P.shape[:-1], 1e9); s = np.zeros(P.shape[:-1]); r = np.zeros(P.shape[:-1])
        for i in range(len(self.tail) - 1):
            a, b = self.tail[i], self.tail[i + 1]; t = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(P - a - t[..., None] * (b - a), axis=-1); m = d < best
            best = np.where(m, d, best); s = np.where(m, self.run_[i] + t * (self.run_[i + 1] - self.run_[i]), s); r = np.where(m, self.tail_w[i] + t * (self.tail_w[i + 1] - self.tail_w[i]), r)
        l = self.run_[-1]; return s / l, (1 - ease(best / r, 1.25, 1.8)) * ease(s / l, .06, .16)

    def lie(self, P):
        """Which way the hair lies: back along the trunk, down the legs."""
        y, z = P[..., 1], P[..., 2]; leg = 1 - ease(y, .42 * self.back, .62 * self.back); H = self.joints["Head"]; hd = ease(z + .5 * (y - H[1]), H[2] - .1, H[2] + .3)
        return unit(np.stack([.2 * np.sign(P[..., 0]) * hd, -.35 - .9 * leg + .5 * hd, -1 + .7 * leg + 0 * y], -1))

    # --- weights
    def skin(self, v, f=None):
        J, H, N = self.J, self.heads, len(self.names); ends = {"Hips": H[J["Spine"]], "Spine": H[J["Chest"]], "Chest": H[J["Neck"]], "Neck": H[J["Head"]], "Head": self.h(self.nose)}
        for s in "LR":
            ends.update({"Arm" + s: H[J["Fore" + s]], "Fore" + s: H[J["Hand" + s]], "Hand" + s: self.paws["Hand" + s] + [0, .1, self.foot_out[0] + self.foot_r], "Thigh" + s: H[J["Shin" + s]], "Shin" + s: H[J["Hock" + s]], "Hock" + s: H[J["Toe" + s]], "Toe" + s: self.paws["Toe" + s] + [0, .1, self.foot_out[1] + self.foot_r]})
        w = np.zeros((len(v), N)); u = self.back / 2.6
        for n, b in ends.items():
            a = H[J[n]]; t = np.clip(((v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(v - a - t[:, None] * (b - a), axis=1) / self.thick[n.rstrip("LR") if n[-1] in "LR" and n not in ("Chest",) else n]; w[:, J[n]] = 1 / (d + .25) ** 7
            if n[-1] in "LR": w[:, J[n]] *= ease(v[:, 0] * (1 if n[-1] == "L" else -1), -.02 * u, .16 * u)
        lo, hi = self.arm_top; [w.__setitem__((slice(None), J[n]), w[:, J[n]] * (1 - ease(v[:, 1], lo, hi))) for n in ("ArmL", "ArmR")]; lo, hi = self.leg_top; [w.__setitem__((slice(None), J[n]), w[:, J[n]] * (1 - ease(v[:, 1], lo, hi))) for n in ("ThighL", "ThighR")]
        w /= w.sum(1, keepdims=True); n0, n1 = self.head_from; hd = ease((v - A(self.joints["Neck"])) @ unit(A(self.joints["Head"], float) - self.joints["Neck"]) / np.linalg.norm(A(self.joints["Head"], float) - self.joints["Neck"]), n0, n1)[:, None]; w = w * (1 - hd) + np.eye(N)[J["Head"]] * hd
        s, on = self.tail_at(v); x = np.clip(s * 6, 0, 5.999); i = x.astype(int); g = x - i; tw = np.zeros_like(w); tw[np.arange(len(v)), J["Tail0"] + i] = 1 - ease(g, .6, 1.4); tw[np.arange(len(v)), J["Tail0"] + np.minimum(i + 1, 5)] += ease(g, .6, 1.4); w = w * (1 - on[:, None]) + tw * on[:, None]
        if f is not None:
            e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); M = coo_matrix((np.ones(len(e)), e.T), (len(v),) * 2).tocsr(); M.data[:] = 1; deg = np.maximum(np.asarray(M.sum(1)), 1)
            for _ in range(10): w = .5 * w + .5 * (M @ w) / deg
        return w / w.sum(1, keepdims=True)

    def only(self, n, v):
        return np.tile(np.eye(len(self.names))[self.J[n]], (len(v), 1))

    # --- paint that all share
    def coat(self, P, N):
        x, y, z = np.moveaxis(P, -1, 0); q = np.abs(x); lie = self.lie(P); fur = hairs(P, lie, self.fur_len, self.fur_fine); u = self.back / 5.; broad = waves(P / u, (.35,) * 3, 21); fine = waves(P / u, (1.4,) * 3, 22); H = A(self.joints["Head"], float); Q = (mirror(P) - H) / self.hs + H
        c = dict(x=x, y=y, z=z, q=q, fur=fur, broad=broad, fine=fine, Q=Q, N=N, P=P, tail=self.tail_at(P)); c["head"] = ease((P - A(self.joints["Neck"])) @ unit(H - self.joints["Neck"]) / np.linalg.norm(H - self.joints["Neck"]), .7, 1.0)
        a = self.paint(c); a = a * (1 + self.streak * fur + .05 * broad)[..., None]; a = a * (1 - .16 * ease(-N[..., 1], .3, 1.) * (1 - c["head"]))[..., None]
        e = np.linalg.norm(mirror(P) - self.EYE - self.GAZE * self.ER * .3, axis=-1); a = a * (1 - .90 * (1 - ease(e, self.ER * 1.0, self.ER * self.rim)))[..., None]
        a, bare = self.face(a, c); foot = self.hoof(P, c); a = mix(a, foot[0], foot[1]); keep = (1 - bare) * (1 - foot[1])
        return a, (.010 * u * self.relief * fur * keep + .010 * u * fine * keep)

    def hoof(self, P, c):
        r = self.foot_r
        if self.toes == "paw":
            m = np.zeros(c["x"].shape)
            for n in ("Hand", "Toe"):
                jx, _, jz = self.joints[n]; jz = jz + self.foot_out[n == "Toe"]
                for k in (-.46, 0, .46): m = np.maximum(m, np.exp(-((c["q"] - jx - k * r) / (.06 * r)) ** 2) * (np.abs(c["z"] - jz - r) < .9 * r) * (c["y"] < .95 * r))
                for k in (-.68, -.24, .24, .68): m = np.maximum(m, 1.0 * ease(-(ball(c["P"] * [0, 1, 1] + np.stack([c["q"], 0 * c["q"], 0 * c["q"]], -1), (jx + k * r, .30 * r, jz + (1.5 - .22 * (abs(k) > .5)) * r), (.12 * r, .13 * r, .18 * r))), -.03 * r, .02 * r))
            return A([.10, .08, .07]), m * .75
        m = 1 - ease(c["y"] + .10 * r * c["fine"], 1.12 * r, 1.26 * r); g = np.zeros(c["x"].shape)
        for n in ("Hand", "Toe"): g = np.maximum(g, np.exp(-((c["q"] - self.joints[n][0]) / (.09 * r)) ** 2) * (np.abs(c["z"] - self.joints[n][2] - self.foot_out[n == "Toe"]) < 1.6 * r))
        return hexa(self.hoof_colour) * (1 + .12 * np.sin(c["y"] / r * 16) + .1 * c["fine"])[..., None] * (1 - .6 * g)[..., None], m

    def eyes(self, P, N):
        d = mirror(P) - self.EYE; d = d / np.linalg.norm(d, axis=-1, keepdims=True); side = unit(np.cross([0, 1., 0], self.GAZE)); up = np.cross(self.GAZE, side); a, b, f = d @ side, d @ up, d @ self.GAZE; r = np.where(f > 0, np.hypot(a, b), 2)
        out_, in_ = hexa(self.iris[0]), hexa(self.iris[1]); c = mix(np.broadcast_to(in_, P.shape), np.broadcast_to(out_, P.shape), ease(r, .30, .70) * (.75 - .25 * np.sign(b) * ease(np.abs(b), 0, .5))) * (1 + .10 * np.sin(np.arctan2(b, a) * 40))[..., None]
        w, t = self.pupil; pupil = 1 - ease(np.hypot(a / w, b / t), .92, 1.06); c = c * (1 - pupil)[..., None] + .012; rim = ease(r, .78, .90)[..., None]; c = c * (1 - rim) + A([.045, .032, .025]) * rim
        for (u, v, s, k) in ((-.26, .34, .150, .95), (.22, -.22, .07, .35)): c = mix(c, np.ones(3) * .97, k * (1 - ease(np.hypot(a * np.sign(P[..., 0]) - u, b - v), s * .6, s)))
        return c, 0 * a

    # --- parts
    def lids(self, s):
        side = unit(np.cross([0, 1., 0], self.GAZE)); up = np.cross(self.GAZE, side); R = self.ER * 1.05; m, n = 13, 17; e, a = np.meshgrid(np.linspace(-1., 1., m), np.linspace(-1.35, 1.35, n), indexing="ij")
        pts = lambda el: (self.EYE + R * (np.cos(el) * np.cos(a))[..., None] * self.GAZE + R * (np.cos(el) * np.sin(a))[..., None] * side + R * np.sin(el)[..., None] * up).reshape(-1, 3) * [s, 1, 1]
        i = np.arange(m * n).reshape(m, n); p, b, c, d = (k.ravel() for k in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); f = np.vstack([np.stack([p, b, c], 1), np.stack([p, c, d], 1)]); return pts(np.linspace(.86, 1.5, m)[:, None] + 0 * e), pts(e), f if s > 0 else f[:, ::-1]

    def ear_mesh(self, s, m=22, n=15):
        """A leaf along a path. self.ear: (place, the way its hollow side looks) from base to tip."""
        from scipy.interpolate import PchipInterpolator
        k = np.linspace(0, 1, len(self.ear)); t = np.linspace(0, 1, m); c = PchipInterpolator(k, A([self.h(e[0]) for e in self.ear]))(t); o = unit(PchipInterpolator(k, A([e[1] for e in self.ear], float))(t)); d = unit(np.gradient(c, axis=0)); o = unit(o - d * (o * d).sum(1, keepdims=True)); a = np.cross(d, o); q = np.linspace(-1, 1, n)
        w = np.interp(t, *zip(*self.ear_shape)) * self.ear_wide * self.hs; g = c[:, None] + a[:, None] * (q[None] * w[:, None])[..., None] - o[:, None] * (self.ear_cup * self.hs * (1 - q[None] ** 2) * (w / w.max())[:, None])[..., None]; th = .10 * self.ear_wide * self.hs; back = (g - o[:, None] * th * (1 - .7 * np.abs(q[None, :, None]) ** 4)).reshape(-1, 3); front = g.reshape(-1, 3)
        i = np.arange(m * n).reshape(m, n); p, b, c_, e = (v.ravel() for v in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); f = np.vstack([np.stack([p, b, c_], 1), np.stack([p, c_, e], 1)]); fn = np.cross(front[f[:, 1]] - front[f[:, 0]], front[f[:, 2]] - front[f[:, 0]])
        if (fn * o[f[:, 0] // n]).sum() < 0: f = f[:, ::-1]
        K = len(front); r = np.concatenate([i[:, 0], i[-1, 1:], i[::-1, -1][1:]]); side = np.vstack([[(x, y, y + K), (x, y + K, x + K)] for x, y in zip(r[:-1], r[1:])]); F_ = np.vstack([f, f[:, ::-1] + K, side]); v = np.vstack([front, back]); T = trimesh.Trimesh(v, F_, process=False)
        if (np.cross(v[side[:, 1]] - v[side[:, 0]], v[side[:, 2]] - v[side[:, 0]]) * (v[side[:, 0]] - v[K // 2])).sum() < 0: F_[-len(side):] = F_[-len(side):][:, ::-1]
        self.ear_line = (c, o); return v * [s, 1, 1], F_ if s > 0 else F_[:, ::-1]

    def ear_coat(self, P, N):
        c, o = self.ear_line; Q = mirror(P); i = cKDTree(c).query(Q.reshape(-1, 3))[1].reshape(P.shape[:-1]); t = i / (len(c) - 1); n = N * np.where(P[..., :1] < 0, A([-1, 1, 1]), 1); inside = ease((n * o[i]).sum(-1), .0, .4); fur = hairs(P, unit(np.gradient(c, axis=0))[i], self.fur_len * .7, self.fur_fine)
        a, b = (hexa(v) for v in self.ear_colour); tuft = ease(.3 * fur + .32 - t, -.05, .25) * .6; b = mix(np.broadcast_to(b, P.shape), np.broadcast_to(a, P.shape), tuft); e = a * (1 - self.ear_tip * ease(t, .7, 1.))[..., None]; return mix(e, b, inside) * (1 + .10 * fur)[..., None], 0 * fur

    # --- things on it
    def onto(self, p, lift, n=30):
        """Move points onto the skin, `lift` above it."""
        p = A(p, float).copy(); h = .02 * self.back / 5
        for _ in range(n):
            d = self.body(p); g = np.stack([self.body(p + h * e) - self.body(p - h * e) for e in np.eye(3)], -1) / (2 * h); p -= (g * ((d - lift) / np.maximum((g * g).sum(-1), .2))[:, None]) * .8
        return p

    def near(self, v):
        return self.w[cKDTree(self.v).query(v)[1]]

    def round(self, c, axis, reach, n=60):
        """Places on the skin round an axis through c."""
        ax = unit(A(axis, float)); a = unit(np.cross(ax, [1., 0, 0])); b = np.cross(ax, a); t = np.linspace(0, 2 * np.pi, n, endpoint=False); d = a * np.cos(t)[:, None] + b * np.sin(t)[:, None]; c = A(c, float); r = np.linspace(0, reach, 90)
        P = c + d[:, None] * r[None, :, None]; F_ = self.body(P.reshape(-1, 3)).reshape(P.shape[:2]); k = (F_ > 0).argmax(1); k = np.where(k == 0, 89, k); r0 = r[k - 1] - F_[np.arange(n), k - 1] * (r[k] - r[k - 1]) / (F_[np.arange(n), k] - F_[np.arange(n), k - 1] - 1e-9)
        r1 = r0
        for _ in range(6): r0 = (np.roll(r0, 1) + 2 * r0 + np.roll(r0, -1)) / 4
        return c, d, np.maximum(r0, r1), ax

    def add(self, name, parts, colour, rough=.6, metal=0, w=None, paint=None):
        v, f = join(*parts) if isinstance(parts, list) else parts; Piece(name, v, f, self.near(v) if w is None else w(v), paint, 512, rough, thick=0, colour=colour, metal=metal).sew(self.g, self.world)

    def collar(self, c, axis, wide, thick, colour, reach=3.):
        """A flat band round the neck, with a buckle ring under the throat. Returns the lowest place on it."""
        c, d, r, ax = self.round(c, axis, reach); n = len(d); rows = []
        for u, l in ((-1, .3), (-1, 1.), (-.6, 1.25), (.6, 1.25), (1, 1.), (1, .3)): rows.append(c + d * (r + thick * l)[:, None] + ax * wide * .5 * u)
        v = A(rows).reshape(-1, 3); m = len(rows); i = np.arange(m * n).reshape(m, n); a, b, e, g = (x.ravel() for x in (i, np.roll(i, -1, 1), np.roll(np.roll(i, -1, 0), -1, 1), np.roll(i, -1, 0))); f = np.vstack([np.stack([a, b, e], 1), np.stack([a, e, g], 1)]); f = f if trimesh.Trimesh(v, f, process=False).volume > 0 else f[:, ::-1]; self.add("Collar", (v, f), colour, .7); k = (c + d * r[:, None])[:, 1].argmin(); return c + d[k] * (r[k] + thick), d[k]

    def rope(self, name, pts, r, colour, w=None, closed=False, segs=8):
        self.add(name, tube(A(pts), r, segs, closed=closed), colour, .9, w=w)

    def bell(self, at, r, colour=(.75, .50, .12)):
        at = A(at, float); t = np.linspace(0, 2 * np.pi, 20, endpoint=False); prof = [(0, .02), (0, .35), (-.12, .62), (-.6, .80), (-1.05, 1.0), (-1.2, 1.12), (-1.25, 1.05), (-1.1, .85), (-.3, .5)]; v = A([[at + [r * q * np.cos(k), r * y, r * q * np.sin(k)] for k in t] for y, q in prof]).reshape(-1, 3); m, n = len(prof), 20; i = np.arange(m * n).reshape(m, n); a, b, c, d = (x.ravel() for x in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); f = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); f = f if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * (v[f[:, 0]] - at + [0, r * .6, 0]))[:n * 4].sum() > 0 else f[:, ::-1]; s = trimesh.creation.icosphere(2, r * .32); self.add("Bell", [(v, f), (s.vertices + at + [0, -r * 1.2, 0], s.faces)], colour, .3, .85)

    def horn(self, s, n=26, segs=12):
        from scipy.interpolate import CubicSpline
        p = A([self.h(q) for q in self.horns], float); t = np.linspace(0, 1, n); c = CubicSpline(np.linspace(0, 1, len(p)), p)(t); r = self.horn_r * self.hs * (1 - t) ** .75 * (1 + self.ring * np.sin(t * self.rings * 2 * np.pi) * (1 - t)) + .012 * self.hs; v, f = tube(c, r, segs); return v * [s, 1, 1], f if s > 0 else f[:, ::-1]

    def horn_paint(self, P, N):
        p = A([self.h(q) for q in self.horns], float); d = np.linalg.norm(mirror(P) - p[0], axis=-1) / np.linalg.norm(p[-1] - p[0]); a, b = (hexa(c) for c in self.horn_colour); return mix(np.broadcast_to(a, P.shape), np.broadcast_to(b, P.shape), ease(d, .35, .95)) * (1 + .10 * np.sin(d * 60))[..., None], .003 * np.sin(d * 60)

    def extras(self): pass

    def build(self, path, anim=True):
        self.prepare(); self.g = g = GLB(); self.world = world = lambda p: p * .1 * self.scale; g.skeleton(self.names, self.parent, world(self.heads)); H = self.heads; lo, hi = np.minimum(H.min(0), self.h(self.nose)) - 1, np.maximum(H.max(0), self.h(self.nose)) + 1; w_ = self.width; lo = [-w_, -.06, min(lo[2], self.tail[:, 2].min() - .6)]; hi = [w_, max(self.h(self.crown)[1], self.tail[:, 1].max() + .6), self.h(self.nose)[2] + .5 * self.hs]
        v, f = solid(self.body, lo, hi, self.step, self.tris)
        if self.fluff:                                             # locks of long hair stand out from the skin
            n = trimesh.Trimesh(v, f, process=False).vertex_normals; k = self.fluffy(v); a = hairs(v, self.lie(v), self.lock, self.lock * .12); b = hairs(v, self.lie(v), self.lock * .7, self.lock * .07); v = v + n * (self.fluff * k * (a + .5 * b))[:, None]; v[:, 1] = np.maximum(v[:, 1], 0)
        self.v = v; self.w = self.skin(v, f); p = Piece("Fur", v, f, self.w, self.coat, 2048, .9, thick=0)
        q = mirror(v); Hq = A(self.joints["Head"], float); u = (q - Hq) / self.hs + Hq; cor, front = self.mouth; ym = self.lip(u[:, 2]); hinge = self.h((0, cor[1] + .35 * (front[2] - cor[2]), cor[2] - .3 * (front[2] - cor[2]))); a = .30; R = A([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); L = front[2] - cor[2]
        low = (ease(ym - u[:, 1], -.02 * L, .03 * L) * ease(u[:, 2], cor[2] - .1 * L, cor[2] + .25 * L) * ease(u[:, 1], cor[1] - 1.1 * L, cor[1] - .75 * L) * self.w[:, self.J["Head"]])[:, None]; drop = ((v - hinge) @ R.T + hinge - v) * low
        mat = g.material("Fur", g.texture(p.pic, quality=90), rough=self.gloss, normal=g.texture(p.bump, quality=88), nscale=.5); p.shine(g, mat); g.mesh("Body", world(p.v), p.uv, [(tuple(a), tuple(b)) for a, b in zip(p.vm[p.t], p.t)], p.w, mat, p.n, dict(mouthOpen=(world(drop), 0 * drop)))
        for s, n in ((1, "L"), (-1, "R")):
            ve, fe = self.ear_mesh(s); Piece("Ear" + n, ve, fe, self.only("Ear" + n, ve), self.ear_coat, 512, .92, thick=0).sew(g, world)
            m = trimesh.creation.icosphere(4, self.ER); keep = m.faces[(m.vertices[m.faces].mean(1) @ (self.GAZE * [s, 1, 1])) > -.2 * self.ER]; ve, fe = tidy(m.vertices, keep); ve = ve + self.EYE * [s, 1, 1]; Piece("Eyes", ve, fe, self.only("Head", ve), self.eyes, 512, .06, thick=0, fine=0).sew(g, world)
            a, b, fe = self.lids(s); na, nb = unit(a - self.EYE * [s, 1, 1]), unit(b - self.EYE * [s, 1, 1]); g.mesh("Lid" + n, world(a), np.zeros((len(a), 2)), [(tuple(t), (0, 0, 0)) for t in fe], self.only("Head", a), g.material("Lid", color=(*(hexa(self.lid) ** 2.2), 1), rough=.9, double=True), na, {"blink": (world(b - a), nb - na), "squint": (world((b - a) * .45), (nb - na) * .45)})
            if self.horns: ve, fe = self.horn(s); Piece("Horn", ve, fe, self.only("Head", ve), self.horn_paint, 256, .5, thick=0).sew(g, world)
        self.extras()
        if anim: gerak.clips(g, self.names, self.parent, self.heads, self.paws, **self.motion())
        g.occlude(lambda n: True, reach=.03 * self.back * self.scale)
        for name, p, _, _, at in g.placed:
            if name.startswith("Lid"):
                rest = world(self.lids(1 if name == "LidL" else -1)[0]); row = np.linalg.norm(p[:, None] - rest[None], axis=2).argmin(1) // 17; c = np.full((len(p), 4), 255, np.uint8); c[:, :3] = np.interp(row, [0, 2, 3, 4, 6], [235, 215, 18, 150, 250])[:, None]; at["COLOR_0"] = g.acc(c, "VEC4", 34962, normalized=True)
        g.save(path); print(path, len(g.bin) // 1024, "KB,", sum(len(t) for _, _, _, t, _ in g.placed), "segitiga", flush=True)


# --- dogs ---------------------------------------------------------------------------------------------------------------------------------------
class Dog(Beast):
    back = 5.; width = 1.25; join = .35; foot_r = .30; foot_out = (.12, .16); foot_k = .10; tail_k = .14; rim = 1.22; relief = .5; streak = .09; gloss = .85; arm_top = (3.4, 4.4); leg_top = (3.7, 4.8); head_from = (.55, 1.0); nose = (0, 5.42, 5.0); crown = (0, 7.5, 3.2); eye = (.36, 5.90, 4.02); pupil = (.42, .42); mouth = ((.36, 5.20, 4.05), (0, 5.18, 5.0))
    joints = dict(Hips=(0, 4.25, -2.2), Spine=(0, 4.4, -.6), Chest=(0, 4.3, 1.0), Neck=(0, 4.55, 2.15), Head=(0, 5.5, 3.1), Arm=(.60, 3.6, 2.0), Fore=(.60, 2.5, 1.55), Hand=(.56, .55, 1.95), Thigh=(.60, 3.95, -2.3), Shin=(.70, 2.65, -1.75), Hock=(.60, 1.45, -2.95), Toe=(.58, .34, -2.75))
    thick = dict(Hips=1.05, Spine=1.25, Chest=1.35, Neck=.85, Head=1.0, Arm=.55, Fore=.34, Hand=.30, Thigh=.62, Shin=.40, Hock=.26, Toe=.30)
    tail_path = [(0, 4.72, -3.0), (0, 5.15, -3.38), (0, 5.72, -3.52), (0, 6.25, -3.38), (0, 6.58, -3.0), (0, 6.58, -2.55), (0, 6.3, -2.25)]; tail_r = (.26, .22, .22, .23, .22, .17, .06)
    trunk = [("b", (0, 3.68, 1.45), (.88, 1.24, 1.40), 0), ("b", (0, 3.88, .1), (.82, .98, 1.7), .5), ("b", (0, 4.08, -1.5), (.72, .78, 1.4), .5), ("b", (0, 4.05, -2.35), (.74, .86, .85), .4), ("r", [(0, 4.55, 1.9), (0, 4.5, 0), (0, 4.45, -2.3)], (.46, .40, .42), .4), ("r", [(0, 4.05, 1.8), (0, 4.75, 2.5), (0, 5.45, 3.05)], (.98, .74, .62), .45), ("b", (0, 3.3, 2.35), (.52, .72, .55), .4)]
    skull = [("b", (0, 5.72, 3.35), (.66, .60, .80), 0), ("b", (.30, 5.48, 3.45), (.38, .40, .50), .2), ("r", [(0, 5.95, 3.75), (0, 5.62, 4.2), (0, 5.48, 4.88)], (.36, .30, .20), .28), ("b", (.10, 5.32, 4.55), (.22, .20, .48), .14), ("r", [(.12, 5.18, 3.75), (.05, 5.10, 4.62)], (.26, .15), .14), ("r", [(.12, 6.08, 3.98), (.40, 6.06, 3.86)], (.13, .10), .16)]
    legs = [("b", (.48, 3.55, 1.85), (.36, 1.05, .72), .3), ("r", [(.58, 3.1, 1.75), (.60, 2.45, 1.62), (.58, 1.5, 1.88), (.56, .72, 1.95), (.56, .35, 2.0)], (.46, .33, .23, .205, .24), .2), ("b", (.50, 3.55, -2.15), (.42, 1.05, .82), .3), ("r", [(.66, 3.0, -1.95), (.68, 2.35, -2.2), (.61, 1.5, -2.88)], (.56, .38, .20), .25), ("r", [(.61, 1.5, -2.9), (.59, .9, -2.86), (.58, .35, -2.68)], (.205, .19, .23), .1)]
    ear = [((.38, 6.10, 3.25), (.35, .05, .93)), ((.52, 6.60, 3.24), (.42, .05, .9)), ((.66, 7.18, 3.22), (.35, -.05, .93))]; ear_shape = [(0, .62), (.25, 1.), (.6, .72), (.85, .36), (1, .06)]; ear_wide = .36; ear_cup = .20; ear_tip = .15; ear_colour = ("c98a4c", "e0ab92"); fur_len, fur_fine = .30, .020
    lip = staticmethod(lambda z: np.interp(z, [4.0, 4.3, 4.7, 5.0], [5.30, 5.20, 5.16, 5.165]))
    kindred = dict(speed=(1.1, .60), run=(4.4, .42))

    def face(self, a, c):
        Q, q = c["Q"], c["Q"][..., 0]; y, z = Q[..., 1], Q[..., 2]; hd = c["head"]; line = np.exp(-((y - self.lip(z)) / .022) ** 2) * (z > 4.0) * hd; line = np.maximum(line, np.exp(-(q / .014) ** 2) * (y > 5.17) * (y < 5.42) * (z > 4.9)); a = a * (1 - .80 * line)[..., None]
        n = ease(-ball(Q, (0, 5.50, 5.04), (.165, .125, .16)), -.012, .02) * hd; nostril = np.exp(-(((q - .075) / .030) ** 2 + ((y - 5.475) / .026) ** 2)) * (z > 4.9); a = mix(a, A([.085, .07, .068]), n) * (1 - .8 * nostril)[..., None]
        dots = np.zeros(q.shape)
        for i in range(3):
            for j in range(3): dots = np.maximum(dots, np.exp(-((z - 4.55 - .10 * j) ** 2 + (y - 5.42 + .07 * i) ** 2) / .013 ** 2) * (q > .1))
        return a * (1 - .5 * dots * hd)[..., None], np.maximum(n, line)

    def motion(self):
        s = self.back / 5 * 2.05; return dict(kind="dog", size=s, scale=self.scale, leg=(self.joints["Thigh"][1] - self.joints["Toe"][1]), walk=self.kindred["speed"], run=self.kindred["run"], swish=.12, graze=self.graze, tail=dict(bend=self.sit_tail))
    sit_tail = dict(Tail0=30, Tail1=6); graze = (31, 62, -22)


class Kampung(Dog):
    name = "anjing-kampung"
    def paint(self, c):
        x, y, z, q, fur, Q = (c[k] for k in ("x", "y", "z", "q", "fur", "Q")); n1, n2 = c["broad"], c["fine"]; f = lambda v, lo, hi: ease(v + .05 * fur + .06 * n2, lo, hi); tan, dark, white = hexa("cd8c4a"), hexa("a4642c"), hexa("f1ebe0"); s, on = c["tail"]
        a = mix(np.broadcast_to(tan, c["P"].shape), np.broadcast_to(dark, c["P"].shape), .55 * f(y - 4.35 + .2 * n1, 0, .7) * (1 - c["head"]) * (z < 2.2)); w = f(1.25 + .25 * n1 - y, 0, .30) * (1 - on); w = np.maximum(w, f(.42 - q + .35 * (z - 2.2), 0, .25) * ease(c["N"][..., 2] - .4 * c["N"][..., 1], .05, .5) * (y < 5.1) * (z > 1.6)); w = np.maximum(w, f(2.85 - y, 0, .3) * ease(-c["N"][..., 1], .3, .8) * (q < .7))
        w = np.maximum(w, on * f(s, .52, .70)); yh, zh, qh = Q[..., 1], Q[..., 2], Q[..., 0]; hd = c["head"]; w = np.maximum(w, hd * f(.11 + .16 * ease(zh, 4.2, 4.6) - qh, 0, .07) * (zh > 3.6)); w = np.maximum(w, hd * f(5.42 - yh, -.05, .10) * ease(zh, 3.7, 4.2)); return mix(a, white, np.clip(w, 0, 1))
    def extras(self): self.collar((0, 4.95, 2.62), (0, .72, .52), .24, .035, (.45, .02, .02)); self.tag((.75, .60, .30))
    def tag(self, colour):
        c, d, r, ax = self.round((0, 4.95, 2.62), (0, .72, .52), 3.); k = (c + d * r[:, None])[:, 2].argmax(); p = c + d[k] * (r[k] + .10) - [0, .16, 0]; t = np.linspace(0, 2 * np.pi, 16, endpoint=False); self.add("Tag", tube([p - [0, 0, .012], p + [0, 0, .012]], .085, 14, out=[[0, 1, 0]] * 2), colour, .3, .8)


class Kintamani(Dog):
    name = "anjing-kintamani"; fluff = .032; tris = 34000; step = .06; iris = ("4a2c14", "20100a"); lid = "d8d2c6"; ear_colour = ("ece7dc", "e4b9ae"); ear_tip = 0; relief = .5; streak = .035; width = 1.5; fur_len, fur_fine = .55, .028; rim = 1.28
    trunk = [("b", (0, 3.55, 1.45), (1.05, 1.52, 1.55), 0), ("b", (0, 3.70, .1), (1.02, 1.30, 1.7), .5), ("b", (0, 3.85, -1.5), (.98, 1.12, 1.45), .5), ("b", (0, 3.95, -2.4), (.92, 1.02, .95), .4), ("r", [(0, 4.55, 1.9), (0, 4.55, 0), (0, 4.5, -2.3)], (.62, .55, .55), .4), ("r", [(0, 3.95, 1.9), (0, 4.75, 2.45), (0, 5.45, 3.0)], (1.28, 1.05, .82), .5), ("b", (0, 3.35, 2.4), (.80, .95, .75), .4), ("b", (.42, 5.2, 3.1), (.42, .52, .42), .3)]
    legs = [("b", (.52, 3.4, 1.85), (.46, 1.15, .82), .3), ("r", [(.60, 3.1, 1.75), (.60, 2.35, 1.60), (.58, 1.5, 1.80), (.56, .78, 1.93), (.56, .35, 2.0)], (.58, .46, .33, .27, .27), .2), ("b", (.55, 3.35, -2.2), (.54, 1.15, .95), .3), ("r", [(.66, 2.9, -2.05), (.68, 2.25, -2.35), (.61, 1.5, -2.92)], (.70, .54, .32), .25), ("r", [(.61, 1.5, -2.92), (.59, .9, -2.86), (.58, .35, -2.68)], (.32, .26, .26), .1)]
    skull = [("b", (0, 5.72, 3.35), (.74, .66, .82), 0), ("b", (.36, 5.45, 3.4), (.46, .46, .52), .2), ("r", [(0, 5.95, 3.78), (0, 5.62, 4.2), (0, 5.48, 4.84)], (.40, .33, .21), .28), ("b", (.10, 5.32, 4.5), (.24, .21, .48), .14), ("r", [(.12, 5.18, 3.75), (.05, 5.10, 4.58)], (.30, .17), .14), ("r", [(.12, 6.10, 3.98), (.42, 6.08, 3.86)], (.14, .11), .16)]
    tail_path = [(0, 4.75, -3.05), (0, 5.25, -3.50), (0, 5.90, -3.62), (0, 6.50, -3.30), (0, 6.68, -2.65), (0, 6.35, -2.12), (0, 5.88, -2.12)]; tail_r = (.36, .40, .48, .52, .50, .40, .18); ear = [((.42, 6.14, 3.25), (.35, .05, .93)), ((.56, 6.55, 3.24), (.42, .05, .9)), ((.68, 6.98, 3.22), (.35, -.05, .93))]
    fluffy = lambda self, v: np.clip(1 - 1.0 * ease(v[:, 2], 3.9, 4.2) * (v[:, 1] > 4.8), 0, 1) * ease(v[:, 1], .4, 1.1) * (1 - np.exp(-((v - [0, 4.85, 2.62]) @ [0, .81, .585] / .30) ** 4) * (v[:, 2] > .8))
    def paint(self, c): return mix(np.broadcast_to(hexa("f0ebe0"), c["P"].shape), np.broadcast_to(hexa("dfcfb2"), c["P"].shape), np.clip(.35 + .5 * c["broad"] + .25 * c["fur"], 0, .8) * (.35 + .5 * ease(c["y"], 3.8, 5.)))
    def extras(self): self.collar((0, 4.85, 2.62), (0, .72, .52), .24, .06, (.03, .12, .38))
    tag = Kampung.tag


class Hitam(Dog):
    name = "anjing-hitam"; lid = "231c18"; iris = ("6a3c16", "2c160a"); ear_colour = ("28221f", "6a4634"); ear_tip = 0; streak = .08; relief = .5; rim = 1.15; gloss = .62
    ear = [((.36, 6.12, 3.22), (.25, .10, .95)), ((.60, 6.38, 3.30), (.05, -.75, .65)), ((.79, 6.18, 3.52), (-.85, -.45, .10)), ((.83, 5.82, 3.66), (-.98, -.05, .05)), ((.79, 5.52, 3.72), (-.98, .0, .05))]; ear_shape = [(0, .70), (.3, 1.), (.65, .88), (.9, .45), (1, .08)]; ear_wide = .32; ear_cup = .05
    tail_path = [(0, 4.72, -3.0), (0, 4.95, -3.48), (0, 5.40, -3.85), (0, 5.92, -4.0), (0, 6.42, -3.95), (0, 6.85, -3.75), (0, 7.15, -3.45)]; tail_r = (.25, .20, .19, .18, .16, .12, .05)
    def paint(self, c):
        y, z, q, fur, Q, N = (c[k] for k in ("y", "z", "q", "fur", "Q", "N")); black, tan = hexa("2a2523"), hexa("a86c3c"); f = lambda v, lo, hi: ease(v + .05 * fur + .06 * c["fine"], lo, hi); s, on = c["tail"]; hd = c["head"]; yh, zh, qh = Q[..., 1], Q[..., 2], Q[..., 0]
        w = f(1.35 + .2 * c["broad"] - y, 0, .35) * (1 - on); w = np.maximum(w, f(2.6 - y, 0, .5) * ease(-N[..., 0] * np.sign(c["x"]), .2, .7) * (1 - on)); w = np.maximum(w, (1 - hd) * f(.28 - np.hypot((q - .42) / 1.2, (y - 3.55) / .9), -.02, .1) * (z > 2.2) * (N[..., 2] > .2)); w = np.maximum(w, .85 * f(4.35 - y, 0, .4) * ease(.4 - q, 0, .2) * (z < -2.9) * (1 - on))
        w = np.maximum(w, hd * f(5.56 - .55 * qh - yh + .10 * (zh - 4.2), 0, .10) * ease(zh, 3.55, 3.95)); w = np.maximum(w, hd * (1 - ease(np.hypot((qh - .24) / 1.2, (yh - 6.14)), .06, .13)) * (zh > 3.7)); return mix(np.broadcast_to(black, c["P"].shape), np.broadcast_to(tan, c["P"].shape), np.clip(w, 0, 1))
    def extras(self): self.collar((0, 4.95, 2.62), (0, .72, .52), .24, .035, (.03, .24, .06)); self.tag((.55, .56, .58))
    tag = Kampung.tag


stub = lambda p: (p[0], p[1] - 1.20, (p[2] if p[2] < 3.8 else 3.8 + .58 * (p[2] - 3.8)) - 1.35)       # the head of the grown dog, lower, further back and with a stub of a muzzle
stubby = lambda k, a, b, c: (k, [stub(p) for p in a], b, c) if k == "r" else (k, stub(a), (b[0], b[1], b[2] * (.7 if a[2] > 4 else 1)), c)


class Anak(Hitam):
    """A puppy: the same dog with a large head, short legs and a round belly."""
    name = "anak-anjing"; scale = .46; hs = 1.42; back = 4.1; graze = (26, 52, -14); fluff = .010; lock = .8; kindred = dict(speed=(.45, .44), run=(1.9, .34)); eye_r = .125; ear_wide = .25; width = 1.6; fur_fine = .034; fur_len = .4; crown = (0, 6.2, 2.6); join = .5; iris = ("4a2a12", "1c0e08"); foot_r = .36
    fluffy = lambda self, v: ease(v[:, 1], .4, 1.) * (1 - ease(v[:, 2], 2.9, 3.3))
    joints = dict(Hips=(0, 3.15, -1.25), Spine=(0, 3.25, -.35), Chest=(0, 3.25, .55), Neck=(0, 3.5, 1.2), Head=(0, 4.30, 1.75), Arm=(.62, 2.6, 1.15), Fore=(.62, 1.75, .85), Hand=(.60, .52, 1.12), Thigh=(.64, 2.9, -1.30), Shin=(.76, 1.9, -.88), Hock=(.66, 1.1, -1.70), Toe=(.64, .34, -1.55))
    thick = dict(Hips=1.05, Spine=1.2, Chest=1.2, Neck=.9, Head=1.3, Arm=.52, Fore=.36, Hand=.34, Thigh=.6, Shin=.42, Hock=.32, Toe=.34); arm_top = (2.5, 3.3); leg_top = (2.7, 3.5)
    trunk = [("b", (0, 2.62, .80), (.98, 1.18, 1.0), 0), ("b", (0, 2.50, -.1), (1.04, 1.10, 1.1), .5), ("b", (0, 2.70, -1.0), (.94, 1.0, .92), .5), ("r", [(0, 3.35, 1.0), (0, 3.28, -1.25)], (.5, .48), .4), ("r", [(0, 2.95, 1.0), (0, 3.6, 1.35), (0, 4.25, 1.7)], (.95, .84, .76), .45)]
    legs = [("r", [(.60, 2.3, 1.0), (.62, 1.7, .92), (.60, 1.0, 1.08), (.60, .4, 1.15)], (.52, .43, .34, .34), .25), ("b", (.58, 2.30, -1.2), (.50, .90, .72), .3), ("r", [(.72, 1.95, -1.05), (.68, 1.15, -1.65), (.64, .4, -1.5)], (.54, .35, .33), .25)]
    tail_path = [(0, 3.25, -1.75), (0, 3.42, -2.02), (0, 3.65, -2.24), (0, 3.92, -2.36), (0, 4.18, -2.38), (0, 4.40, -2.30), (0, 4.55, -2.16)]; tail_r = (.27, .23, .21, .19, .16, .12, .05)
    skull = [stubby(*d) for d in Dog.skull] + [("b", (0, 4.72, 2.02), (.70, .64, .72), .2)]
    eye = (.36, 4.66, 2.60); nose = stub(Dog.nose); mouth = (stub(Dog.mouth[0]), stub(Dog.mouth[1])); lip = staticmethod(lambda z: Dog.lip(Anak.grown(z)) - 1.20); ear = [((.36 + .80 * (p[0] - .36) + .06, 4.94 + .72 * (p[1] - 6.12), 1.95 + .8 * (p[2] - 3.22)), d) for p, d in Hitam.ear]
    grown = staticmethod(lambda z: np.where(z + 1.35 < 3.8, z + 1.35, 3.8 + (z + 1.35 - 3.8) / .645))
    def old(self, Q): return np.stack([Q[..., 0], Q[..., 1] + 1.20, self.grown(Q[..., 2])], -1)
    def paint(self, c): return Hitam.paint(self, dict(c, y=c["y"] * 5 / 4.1, z=c["z"] * 1.7, Q=self.old(c["Q"])))
    def face(self, a, c): self.lip = Dog.lip; r = Hitam.face(self, a, dict(c, Q=self.old(c["Q"]))); del self.lip; return r
    def extras(self): pass


ALL = {k.name: k for k in (Kampung, Kintamani, Hitam, Anak)}
if __name__ == "__main__":
    sys.modules["kaki4"] = sys.modules[__name__]; import sapi, kambing
    ALL.update(sapi.ALL); ALL.update(kambing.ALL)
    a = [v for v in sys.argv[2:] if v[0] != "-"]
    for n in a or ALL: ALL[n]().build(f"{sys.argv[1]}/{n}.glb", "--no-anim" not in sys.argv)
