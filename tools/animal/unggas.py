"""Birds: chickens, ducks and wild birds. python3 unggas.py out-folder [name...]

Each is drawn in units of its own (some four or five high), y up, z towards the beak, +x its left; `scale` makes them decimetres. The body is
melted together from balls and rods, feathers are painted on it like tiles, and wings and tail carry real feathers. A wing lies folded on the
body; four bones at the shoulder, W0 on the inner feathers to W3 on the outermost, open it like a fan."""
import sys
from pathlib import Path
import numpy as np
import trimesh
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent.parent / "character"))
from glb import GLB
from sculpt import ball, solid
from tailor import Piece, ease, join, smin, tidy, tube, unit, waves
from kucing import hairs, mirror, rods
from kaki4 import A, Beast, hexa
import kepak

mix = lambda a, b, k: a + (b - a) * (k[..., None] if np.ndim(k) else k)
wide = lambda P, c: np.broadcast_to(hexa(c), P.shape)


def tiles(a, b, seed=0):
    """Feathers laid like roof tiles, one row per unit of a, one across per unit of b. Returns how far along its feather a point is,
    across it (-1..1), a number of the feather's own, and the shade under the edge above."""
    i = np.floor(a); f = a - i; off = lambda i: b + .5 * (i % 2); c = np.floor(off(i)); q = 2 * (off(i) - c) - 1; tip = .30 + .68 * np.sqrt(np.clip(1 - q * q, 0, 1)); under = f > tip; c2 = np.floor(off(i + 1)); q2 = 2 * (off(i + 1) - c2) - 1
    t = np.where(under, .35 * (f - tip), .35 + .65 * f / tip); q = np.where(under, q2, q); n = np.where(under, i + 1, i) * 127.1 + np.where(under, c2, c) * 311.7 + seed; h = np.sin(n) * 43758.5; return t, q, h - np.floor(h), np.where(under, 1 - ease(f - tip, 0, .28), 0)


class Bird(Beast):
    scale = 1.; tris = 13000; step = .06; gaze = (.93, .10, .34); eye_r = .11; iris = ("3a2414", "140a06"); pupil = (.6, .6); lid = "c8a080"; rim = 1.2; relief = .55; gloss = .8; fuzz = False; rows = 3.2; across = 5.; join = .3; tips = 11; wing_wide = .42; flap = False; hop = False; web = 0; spur = False; crow = False; waddle = 0; ring_eye = None
    toe = .75; toe_r = .085; shank = .10; leg_colour = ("d8a83c", "a87822"); claw = "4a3c30"; beak_colour = ("c89a4a", "8a6428"); belly = 1.0; walk, run = (.5, .5), (1.8, .3); sit_y = .25; cover = "7a5a3a"; tail_sheen = 0.; comb = None; tail_n = 0

    def prepare(self):
        J = self.joints; b = [("Hips", None), ("Chest", "Hips"), ("Neck", "Chest"), ("Neck2", "Neck"), ("Head", "Neck2"), ("Tail", "Hips")]; pos = {n: A(J[n], float) for n, _ in b}
        for s, k in (("L", 1), ("R", -1)):
            for n, p in (("Thigh", "Hips"), ("Shin", "Thigh" + s), ("Toe", "Shin" + s)): b.append((n + s, p)); pos[n + s] = A(J[n], float) * [k, 1, 1]
            for i in range(4): b.append((f"W{i}{s}", "Chest")); pos[f"W{i}{s}"] = A(self.wing[0], float) * [k, 1, 1]
        self.names = [n for n, _ in b]; self.J = {n: i for i, n in enumerate(self.names)}; self.parent = [self.J[p] if p else -1 for _, p in b]; self.heads = A([pos[n] for n in self.names]); self.hs = 1.; self.EYE = A(self.eye, float); self.ER = self.eye_r; self.GAZE = unit(A(self.gaze, float))
        self.spine = CubicSpline(np.arange(len(self.line)), A(self.line, float))(np.linspace(0, len(self.line) - 1, 60)); self.along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.spine, axis=0), axis=1))]

    # --- body
    def body(self, p):
        q = mirror(p); d = None
        for kind, *a, k in self.trunk:
            e = ball(q, *a) if kind == "b" else rods(q, *a); d = e if d is None else smin(d, e, k)
        return -smin(-d, ball(q, self.EYE + self.GAZE * self.ER * .35, (self.ER * 1.0,) * 3), .2 * self.ER)

    def skin(self, v, f=None):
        J, H, N = self.J, self.heads, len(self.names); w = np.zeros((len(v), N)); L = A(self.line, float); ends = dict(Hips=(H[0], H[J["Chest"]]), Chest=(H[J["Chest"]], H[J["Neck"]]), Neck=(H[J["Neck"]], H[J["Neck2"]]), Neck2=(H[J["Neck2"]], H[J["Head"]]), Head=(H[J["Head"]], A(self.nose, float)), Tail=(H[J["Tail"]], L[-1]))
        for s in "LR": ends["Thigh" + s] = (H[J["Thigh" + s]], H[J["Shin" + s]])
        for n, (a, b) in ends.items():
            t = np.clip(((v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(v - a - t[:, None] * (b - a), axis=1) / self.thick.get(n.rstrip("LR") if n.startswith("Thigh") else n, .5); w[:, J[n]] = 1 / (d + .2) ** 6
            if n.startswith("Thigh"): y = H[J["Thigh" + n[-1]]][1]; w[:, J[n]] *= ease(v[:, 0] * (1 if n[-1] == "L" else -1), .0, .25) * (1 - ease(v[:, 1], y - .35, y + .35))
        w /= w.sum(1, keepdims=True); hd = ease((v - H[J["Neck2"]]) @ unit(H[J["Head"]] - H[J["Neck2"]]) / np.linalg.norm(H[J["Head"]] - H[J["Neck2"]]), .55, 1.05)[:, None] * (v[:, 1:2] > H[J["Neck2"]][1] - .4); return w * (1 - hd) + np.eye(N)[J["Head"]] * hd

    def place(self, P):
        """Where on the bird: a from the crown back along the spine, the angle round it (0 on the back, pi on the belly), and the spot itself."""
        i = cKDTree(self.spine).query((P * [0, 1, 1]).reshape(-1, 3))[1].reshape(P.shape[:-1]); T = unit(np.gradient(self.spine, axis=0))[i]; d = P - self.spine[i]; up = np.stack([0 * T[..., 0], T[..., 2], -T[..., 1]], -1); up = up * -np.sign(up[..., 1:2] + 1e-9) * -1; up = np.where((T[..., 2] > -.2)[..., None] & (T[..., 1] < 0)[..., None], np.stack([0 * T[..., 0], 0 * T[..., 0], -1 + 0 * T[..., 0]], -1), up)
        return self.along[i] + (d * T).sum(-1), np.arctan2(np.abs(P[..., 0]), (d * up).sum(-1))

    def coat(self, P, N):
        a, th = self.place(P); q = np.abs(P[..., 0]); wob = .12 * waves(P, (.9,) * 3, 5); big = self.rows; t, s, r, sh = tiles(a * big + wob * big, th * self.across, 3); lie = unit(np.stack([0 * a, -.4 + 0 * a, -1 + 0 * a], -1)); fur = hairs(P, lie, .30, .020)
        c = dict(P=P, N=N, x=P[..., 0], y=P[..., 1], z=P[..., 2], q=q, a=a, th=th, t=t, s=s, r=r, sh=sh, fur=fur, broad=waves(P, (.35,) * 3, 21), fine=waves(P, (1.6,) * 3, 22)); col = self.paint(c); tile = 0 if self.fuzz else self.tiled(c)
        col = col * (1 + .07 * fur - .30 * tile * sh + .05 * c["broad"])[..., None]; col = col * (1 - .15 * ease(-N[..., 1], .3, 1.))[..., None]; e = np.linalg.norm(mirror(P) - self.EYE - self.GAZE * self.ER * .35, axis=-1)
        if self.ring_eye: col = mix(col, wide(P, self.ring_eye), 1 - ease(e, self.ER * 1.35, self.ER * 1.6))
        col = col * (1 - .85 * (1 - ease(e, self.ER * 1.0, self.ER * self.rim)))[..., None]; return col, .010 * self.relief * (fur * (1.4 if self.fuzz else .4) + tile * (1.6 * t - 1.2 * sh))

    def tiled(self, c): return ease(c["a"], self.smooth, self.smooth + .8)
    smooth = 1.2

    # --- feathers
    def blades(self, name, list_, paint, w, size=1024, thick=.02, rough=.6):
        """list_: (path, half width, the way its upper face looks, profile). paint(t along, q across, k which, P) gives the colour."""
        vs, fs, C, D, W, K, T = [], [], [], [], [], [], []; m, n = 14, 5; base = 0
        for k, (path, hw, out, prof) in enumerate(list_):
            p = A(path, float); c = CubicSpline(np.linspace(0, 1, len(p)), p)(np.linspace(0, 1, m)); d = unit(np.gradient(c, axis=0)); o = A(out, float); o = np.broadcast_to(o, c.shape); o = unit(o - d * (o * d).sum(1, keepdims=True)); s = np.cross(d, o); t = np.linspace(0, 1, m); h = hw * np.interp(t, *zip(*prof)); x = np.linspace(-1, 1, n)
            g = c[:, None] + s[:, None] * (x[None] * h[:, None])[..., None] - o[:, None] * (.22 * h[:, None] * x[None] ** 2)[..., None]; i = np.arange(m * n).reshape(m, n) + base; a, b, e, f = (v.ravel() for v in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); F_ = np.vstack([np.stack([a, b, e], 1), np.stack([a, e, f], 1)]); v = g.reshape(-1, 3); G = F_[0] - base
            if (np.cross(v[G[1]] - v[G[0]], v[G[2]] - v[G[0]]) @ o[0]) < 0: F_ = F_[:, ::-1]
            vs.append(v); fs.append(F_); base += m * n; C.append(c); D.append(s); W.append(h); K.append(np.full(m, k)); T.append(t)
        v, f = np.vstack(vs), np.vstack(fs); C, D, W, K, T = np.vstack(C), np.vstack(D), np.concatenate(W), np.concatenate(K), np.concatenate(T); who = np.repeat(np.arange(len(list_)), m * n)
        fine = [np.vstack([C[K == k] + D[K == k] * (W[K == k] * u)[:, None] for u in (-.75, 0, .75)]) for k in range(len(list_))]; tree = cKDTree(np.vstack(fine)); own = np.repeat(np.arange(len(list_)), 3 * m)
        def coat(P, N):
            k = own[tree.query(P.reshape(-1, 3))[1]]; Q = P.reshape(-1, 3); t = np.zeros(len(Q)); q = np.zeros(len(Q))
            for j in np.unique(k):
                e = k == j; c = C[K == j]; i = cKDTree(c).query(Q[e])[1]; d = Q[e] - c[i]; ax = unit(np.gradient(c, axis=0))[i]; t[e] = np.clip(T[K == j][i] + (d * ax).sum(1) / np.linalg.norm(np.diff(c, axis=0), axis=1).sum(), 0, 1); q[e] = (d * D[K == j][i]).sum(1) / np.maximum(W[K == j][i], .02)
            t, q, k = (v.reshape(P.shape[:-1]) for v in (t, q, k)); shaft = np.exp(-(q / .10) ** 2); barb = np.sin((t * 90 - np.abs(q) * 7)); col = paint(t, q, k, P); return col * (1 + .06 * barb + .18 * shaft - .20 * ease(np.abs(q), .75, 1.))[..., None], .006 * shaft + .0015 * barb
        Piece(name, v, f, w(v, who), coat, size, rough, thick=thick).sew(self.g, self.world)

    def side(self, y, z, lift):
        """The x of the bird's left flank at these heights and depths, `lift` out from the skin."""
        x = np.linspace(2.2, 0, 90); s = np.shape(y); P = np.stack(np.broadcast_arrays(x[:, None], np.ravel(y)[None], np.ravel(z)[None]), -1); d = self.body(P.reshape(-1, 3)).reshape(P.shape[:2]); inside = d < 0; i = np.where(inside.any(0), inside.argmax(0), 0); r = np.where(i > 0, x[i] + (x[0] - x[1]) * (d[i, np.arange(d.shape[1])] / np.minimum(d[i, np.arange(d.shape[1])] - d[np.maximum(i - 1, 0), np.arange(d.shape[1])], -1e-6)), 0)
        return np.maximum(r.reshape(s), self.wing_x) + lift

    def wing_at(self, r, u):
        """Folded wing: r from the shoulder to the tips, u from the upper edge (inner feathers) to the lower (the outermost)."""
        S, top, low, tip = (A(p, float) for p in self.wing); e = lambda m: CubicSpline([0, .45, 1], [S[1:], m[1:], tip[1:]])(r); a, b = e(top), e(low); return a * (1 - u[..., None]) + b * u[..., None]

    def wings(self):
        ranks = A([0, 1 / 3, 2 / 3, 1]); N = len(self.names)
        for s, n in ((1, "L"), (-1, "R")):
            def weigh(u):
                w = np.zeros((len(u), N)); x = np.clip(u * 3, 0, 2.9999); i = x.astype(int); g = x - i; I = np.arange(len(u)); k = A([self.J[f"W{j}{n}"] for j in range(4)]); w[I, k[i]] = 1 - g; w[I, k[i + 1]] += g; return w
            us = np.linspace(.06, .94, self.tips); L = A([np.interp(u, *zip(*self.quill)) for u in us]); list_ = []
            for i, (u, l) in enumerate(zip(us, L)):
                r = np.linspace(.12, l, 9); c = self.wing_at(r, np.full(9, u)); x = gaussian_filter(self.side(c[:, 0], c[:, 1], .05 + .075 * (1 - u)), 1.2, mode="nearest"); path = np.stack([x, c[:, 0], c[:, 1]], -1) * [s, 1, 1]; list_.append((path, self.wing_wide * (1 - .25 * u), (s, .25, 0), [(0, .5), (.35, .9), (.8, 1.), (.93, .72), (1, .22)]))
            self.blades("Wing" + n, list_, self.quills, lambda v, who: weigh(us[who]), self.res)
            m, k = 26, 19; r, u = np.meshgrid(np.linspace(-.035, self.covert, m), np.linspace(-.05, 1.05, k), indexing="ij"); edge = 1 - .20 * (np.abs(2 * u - 1) ** 2.2); r = np.where(r > 0, r * edge, r); c = self.wing_at(np.maximum(r, 0) + .0, u); S = A(self.wing[0], float); nose = np.minimum(r, 0)[..., None] * A([0, -1.]) * 4; c = c + nose; spread = np.minimum(1, .30 + 2.6 * np.maximum(r + .035, 0) ** .6)[..., None]; mid = self.wing_at(np.maximum(r, 0), np.full(u.shape, .5)); c = mid + (c - mid) * np.maximum(spread, 0) + (self.wing_at(np.maximum(r, 0) + .12, u) - self.wing_at(np.maximum(r, 0) + .12, np.full(u.shape, .5))) * (.55 * (1 - ease(r, 0, .22)))[..., None]
            x = gaussian_filter(self.side(c[..., 0], c[..., 1], .16), 1.4, mode="nearest"); x = x - .13 * ease(np.abs(2 * u - 1), .70, 1.08) - .15 * (1 - ease(r, -.035, .05)); g = np.stack([x * s, c[..., 0], c[..., 1]], -1); i = np.arange(m * k).reshape(m, k); a, b, e, f = (v.ravel() for v in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); F_ = np.vstack([np.stack([a, b, e], 1), np.stack([a, e, f], 1)]); v = g.reshape(-1, 3)
            if (np.cross(v[F_[:, 1]] - v[F_[:, 0]], v[F_[:, 2]] - v[F_[:, 0]])[:, 0] * s).sum() < 0: F_ = F_[:, ::-1]
            R, U = r.ravel(), u.ravel(); tree = cKDTree(v)
            def coat(P, N_):
                d, i = tree.query(P.reshape(-1, 3), k=4); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); rr, uu = ((V[i] * w).sum(1).reshape(P.shape[:-1]) for V in (R, U)); t, q, h, sh = tiles(rr / max(self.covert, .01) * self.cover_rows + .25 * np.abs(2 * uu - 1), uu * self.cover_across * (.6 + .5 * rr), 9); fur = hairs(P, A([0, -.3, -1.]) / 1.044 + 0 * P, .25, .018); col = self.coverts(rr / self.covert, uu, t, q, h, P)
                if self.fuzz: return col * (1 + .08 * fur)[..., None], .012 * fur
                return col * (1 + .05 * fur - .32 * sh + .10 * np.exp(-(q / .08) ** 2) * (t > .4))[..., None], .012 * (1.5 * t - 1.2 * sh)
            Piece("Covert" + n, v, F_, weigh(np.clip(U, 0, 1)), coat, self.res, self.gloss, thick=.03).sew(self.g, self.world)
    cover_rows = 4.; cover_across = 5.; covert = .62; wing_x = .22; res = 512; quill = [(0, .62), (.35, .78), (.7, 1.), (1, .97)]

    # --- beak, legs, comb
    def beak(self):
        """Two halves on oval rings along the bill; `bill`: (y middle, z, half width, height above, depth below) from the face to the tip."""
        B = A(self.bill, float); t = np.linspace(0, 1, len(B)); c = CubicSpline(t, B)(np.linspace(0, 1, 20)); c[:, 2:] = np.maximum(c[:, 2:], .004); J = lambda v: self.only("Head", v); a = np.linspace(0, np.pi, 13); hinge = A([0, B[0][0], B[0][1]]); ro = .42; R = A([[1, 0, 0], [0, np.cos(ro), -np.sin(ro)], [0, np.sin(ro), np.cos(ro)]]); c1, c2 = (hexa(q) for q in self.beak_colour)
        for up in (1, -1):
            h = c[:, 3 if up > 0 else 4]; k = 1. if up > 0 else .93; ring = np.stack([np.cos(a)[None] * c[:, 2:3] * k, c[:, :1] + up * np.sin(a)[None] * h[:, None] + (.004 * up), np.broadcast_to(c[:, 1:2] - (0 if up > 0 else .03) * (c[-1, 1] - c[0, 1]), (20, 13))], -1); flat = ring.copy(); flat[..., 1] = c[:, :1] - (.004 * up); g = np.concatenate([ring, flat[:, ::-1][:, 1:-1]], 1); n = g.shape[1]; i = np.arange(20 * n).reshape(20, n); p, q, r, s = (v.ravel() for v in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); f = np.vstack([np.stack([p, q, r], 1), np.stack([p, r, s], 1), np.stack([np.full(n, i[-1, 0]), i[-1], np.roll(i[-1], -1)], 1)]); v = g.reshape(-1, 3)
            if trimesh.Trimesh(v, f, process=False).volume < 0: f = f[:, ::-1]
            def paint(P, N, up=up):
                z = (P[..., 2] - B[0][1]) / (B[-1][1] - B[0][1]); col = c1 + (c2 - c1) * ease(z, .45, 1.)[..., None]; hole = np.exp(-(((z - self.nostril[0]) / .055) ** 2 + ((P[..., 1] - self.nostril[1]) / (.16 * B[0][3])) ** 2)) * (up > 0); return col * (1 - .75 * hole + .05 * waves(P, (3,) * 3, 4))[..., None], 0 * z
            p_ = Piece("Beak", v, f, J(v), paint, 256, .35, thick=0); mat = self.g.material("Beak" + str(up), self.g.texture(p_.pic, quality=90), rough=.38); d = ((p_.v - hinge) @ R.T + hinge - p_.v) if up < 0 else 0 * p_.v; self.g.mesh("Beak" + ("Up" if up > 0 else "Low"), self.world(p_.v), p_.uv, [(tuple(x), tuple(y)) for x, y in zip(p_.vm[p_.t], p_.t)], p_.w, mat, p_.n, dict(mouthOpen=(self.world(d), 0 * d)))
    nostril = (.25, 0)

    def legs(self):
        J = self.joints; an, ft = A(J["Shin"], float), A(J["Toe"], float); c1, c2 = (hexa(c) for c in self.leg_colour); R, r = self.shank, self.toe_r; N = len(self.names)
        for s, n in ((1, "L"), (-1, "R")):
            m = [s, 1, 1]; parts = [tube(np.linspace(an + [0, .12, .05], ft + [0, -.02, 0], 10), np.interp(np.linspace(0, 1, 10), [0, .12, .3, .85, 1], [1.15 * R, 1.2 * R, .92 * R, .95 * R, 1.15 * R]), 10)]; claws = []; ends = []
            for k, (a, l) in enumerate(((-.42 - .13 * self.web, .88), (0, 1.05), (.45 + .13 * self.web, .92), (np.pi - .2, .48))):
                d = A([np.sin(a), 0, np.cos(a)]); p = ft + d * A([0, .33, .66, 1.])[:, None] * self.toe * l; p[:, 1] = [ft[1], r * 1.25, r * 1.0, r * .85]; t = np.linspace(0, 1, 14); c = CubicSpline([0, .33, .66, 1.], p)(t); parts.append(tube(c, r * (1.15 - .4 * t) * (1 + .13 * np.sin(t * 6 * np.pi)), 8)); e = c[-1]; claws.append(tube(np.stack([e, e + d * r * 1.3 + [0, r * .25, 0], e + d * r * 2.6 - [0, r * .55, 0]]), [r * .62, r * .45, r * .06], 6)); ends.append(c)
            if self.spur: claws.append(tube(A([ft + [-.04, .42, -.05], ft + [-.10, .44, -.24], ft + [-.12, .52, -.40]]), [.07, .055, .008], 7))
            if self.web:
                for i, j in ((0, 1), (1, 2)):
                    a, b = ends[i][2:], ends[j][2:]; q = np.linspace(0, 1, 7)[None, :, None]; g = a[:, None] * (1 - q) + b[:, None] * q; k = np.linspace(0, 1, 12)[:, None]; g = ft * [1, 0, 1] + (g - ft * [1, 0, 1]) * (1 - .16 * k * np.sin(np.pi * q[..., 0]))[..., None]; g[..., 1] = r * .75; v = np.concatenate([g.reshape(-1, 3), g.reshape(-1, 3) - [0, r * .45, 0]]); I = np.arange(84).reshape(12, 7); x, y, z, w_ = (o.ravel() for o in (I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1])); f = np.vstack([np.stack([x, y, z], 1), np.stack([x, z, w_], 1)]); f = f if np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])[:, 1].sum() > 0 else f[:, ::-1]; parts.append((v, np.vstack([f, f[:, ::-1] + 84])))
            def w(v):
                k = ease(v[:, 1], r * 2.6, r * 5.); o = np.zeros((len(v), N)); o[:, self.J["Shin" + n]] = k; o[:, self.J["Toe" + n]] = 1 - k; return o
            def paint(P, N_):
                y = P[..., 1]; far = np.linalg.norm((P - ft * m)[..., [0, 2]], axis=-1); band = np.where(y > r * 3, y / (1.1 * R), far / (1.0 * r)); g = np.abs(band - np.floor(band) - .5) * 2; col = c1 + (c2 - c1) * (ease(g, .72, 1.) * .8)[..., None]; return col * (1 + .06 * waves(P, (2,) * 3, 8))[..., None], .004 * (1 - ease(g, .7, 1.))
            v, f = join(*parts); f = f if s > 0 else f[:, ::-1]; v = v * m; Piece("Leg", v, f, w(v), paint, 512, .55, thick=0).sew(self.g, self.world); v, f = join(*claws); f = f if s > 0 else f[:, ::-1]; v = v * m; Piece("Claw", v, f, w(v), None, 64, .5, thick=0, colour=tuple(hexa(self.claw) ** 2.2)).sew(self.g, self.world)

    def red(self):
        """Comb and wattles, melted from rods and flat drops."""
        if not self.comb: return
        def f(p):
            q = mirror(p); d = 9.
            for a in self.comb["blade"]: e = rods(q, *a); d = e if np.isscalar(d) else smin(d, e, .05)
            for c, r in self.comb["drops"]: d = np.minimum(d, ball(q, c, r))
            return d
        P = np.vstack([A(a[0], float) for a in self.comb["blade"]] + [A([c], float) for c, _ in self.comb["drops"]]); v, t = solid(f, [-.45, P[:, 1].min() - .5, P[:, 2].min() - .4], [.45, P[:, 1].max() + .3, P[:, 2].max() + .4], .022, 3000)
        Piece("Comb", v, t, self.only("Head", v), lambda P, N: (mix(wide(P, "b81f22"), wide(P, "8e1218"), np.clip(.4 + .5 * waves(P, (3.,) * 3, 6), 0, 1)), .004 * waves(P, (9.,) * 3, 7)), 512, .45, thick=0).sew(self.g, self.world)

    def tails(self): pass
    def extras(self): pass

    def build(self, path, anim=True):
        self.prepare(); self.g = g = GLB(); self.world = lambda p: p * .1 * self.scale; world = self.world; g.skeleton(self.names, self.parent, world(self.heads)); lo, hi = self.box; v, f = solid(self.body, lo, hi, self.step, self.tris); self.v = v; self.w = self.skin(v, f); Piece("Feathers", v, f, self.w, self.coat, 2048 if not self.fuzz else 1024, self.gloss, thick=0).sew(g, world)
        for s, n in ((1, "L"), (-1, "R")):
            m = trimesh.creation.icosphere(4, self.ER); ve, fe = tidy(m.vertices, m.faces[(m.vertices[m.faces].mean(1) @ (self.GAZE * [s, 1, 1])) > -.2 * self.ER]); ve = ve + self.EYE * [s, 1, 1]; Piece("Eyes", ve, fe, self.only("Head", ve), self.eyes, 256, .06, thick=0, fine=0).sew(g, world)
            a, b, fe = self.lids(s); na, nb = unit(a - self.EYE * [s, 1, 1]), unit(b - self.EYE * [s, 1, 1]); g.mesh("Lid" + n, world(a), np.zeros((len(a), 2)), [(tuple(t), (0, 0, 0)) for t in fe], self.only("Head", a), g.material("Lid", color=(*(hexa(self.lid) ** 2.2), 1), rough=.9, double=True), na, {"blink": (world(b - a), nb - na), "squint": (world((b - a) * .45), (nb - na) * .45)})
        self.wings(); self.beak(); self.legs(); self.red(); self.tails(); self.extras()
        if anim: kepak.clips(self)
        g.occlude(lambda n: True, reach=.12 * self.scale); g.save(path); print(path, len(g.bin) // 1024, "KB,", sum(len(t) for _, _, _, t, _ in g.placed), "segitiga", flush=True)

    # --- the tail most birds have: flat feathers in a stack
    def stack(self, n, base, tip, spread, hw, drop=0., tent=0.):
        b, e = A(base, float), A(tip, float); out = []
        for i, u in enumerate(np.linspace(-1, 1, n)):
            lift = .035 * (1 - abs(u)) * n / 4; m = (b + e) / 2; o = (.9 * tent * u, 1., .3); out.append(([b + [.10 * u, lift - tent * .25 * abs(u), 0], m + [spread * .55 * u, lift - tent * .6 * abs(u) * spread, 0], e + [spread * u, lift + drop * abs(u) - tent * abs(u) * spread, .25 * abs(u)]], hw, o, [(0, .6), (.4, .9), (.85, 1.), (.95, .75), (1, .3)]))
        return out


ALL = {}
if __name__ == "__main__":
    sys.modules["unggas"] = sys.modules[__name__]
    import ayam
    ALL.update(ayam.ALL)
    for m in ("bebek", "burung"):
        if (Path(__file__).parent / f"{m}.py").exists(): ALL.update(__import__(m).ALL)
    a = [v for v in sys.argv[2:] if v[0] != "-"]
    for n in a or ALL: ALL[n]().build(f"{sys.argv[1]}/{n}.glb", "--no-anim" not in sys.argv)
