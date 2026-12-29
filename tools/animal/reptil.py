"""Reptiles with legs: monitors, a crocodile, lizards, geckos, turtles. python3 reptil.py out-folder [name...] [--no-anim]

The head is made like a snake's (see ular.py): its joint sits at (0, lift, 0), the snout points along +z. Behind it a trunk whose width and height change
with s, the distance from the head, and four legs that stand out sideways. The feet are planted and the legs bend to reach them."""
import sys
import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
from ular import A, FPS, GLB, Piece, Snake, ball, bump, ease, hexa, join, mirror, mix, rods, smin, solid, tau, tidy, tube, unit, waves

LEGS = [(a, b, c, s) for a, b, c in (("Arm", "Fore", "Hand"), ("Thigh", "Shin", "Toe")) for s in "LR"]
flat = lambda c, P: np.broadcast_to(hexa(c), P.shape)


class Reptile(Snake):
    scale = 1.; step = .06; tris = 34000; open0 = 24.; mouth = 1.; gloss = .62; big = 1.; hiss = 0.; eye_r = .040; pupil = (.42, .42); cream = "cbbb98"; cell = .16; relief = 1.; tiny = 1.; toe_l, toe_r = .95, .13; pad = 0.; claw = .30; claws = "1c1713"; wrist = .30; fan = (-58, -28, -4, 20, 46); soft = .16; shell = None; tongue_on = True; fine = 4
    walk = (.62, .95, .66); run = (2.0, .46, .5); wag = 1.; low = None; blend_ = .45; bite_label = "Gigit"; chest_yaw, look = 9., 1.; flying = False; lead = .6

    # --- form
    def prepare(self):
        s, y, w, h = A(self.trunk_, float).T; self.L = s[-1]; self.y_, self.w_, self.h_ = PchipInterpolator(s, y), PchipInterpolator(s, w), PchipInterpolator(s, h); on = lambda s: A([0, float(self.y_(s)), -s]); hip, back, chest, neck = self.spine; tail = np.linspace(self.tail_from, self.L, 9)[:-1]; self.tails = tail
        n = [("Hips", None, on(hip)), ("Spine", "Hips", on(back)), ("Chest", "Spine", on(chest)), ("Neck", "Chest", on(neck)), ("Head", "Neck", A([0, self.lift, 0]))]; self.hinge = self.on_head((0, *self.corner)); self.root_t = self.on_head((0, self.corner[0] - .03, .30)); n += [("Jaw", "Head", self.hinge), ("Tongue", "Head", self.root_t)]
        for (a, b, c, side), p in zip(LEGS, (self.front, self.front, self.hind, self.hind)):
            k = [1 if side == "L" else -1, 1, 1]; n += [(a + side, "Chest" if a == "Arm" else "Hips", A(p[0]) * k), (b + side, a + side, A(p[1]) * k), (c + side, b + side, A(p[2]) * k)]
        n += [(f"Tail{i}", f"Tail{i - 1}" if i else "Hips", on(t)) for i, t in enumerate(tail)]; n += self.more()
        self.names = [k[0] for k in n]; self.J = {k: i for i, k in enumerate(self.names)}; self.parent = [self.J[k[1]] if k[1] else -1 for k in n]; self.heads = A([k[2] for k in n])

    def more(self): return []

    def core(self, p):
        """The trunk, neck and tail: ellipses strung along s."""
        s = np.clip(-p[..., 2], 0, self.L); w, h = self.w_(s), self.h_(s); y = p[..., 1] - self.y_(s); d = (np.hypot(p[..., 0] / w, y / h) - 1) * np.minimum(w, h); return np.maximum(d, np.maximum(p[..., 2] - .3, -p[..., 2] - self.L))

    def toes(self, p, k=1.):
        """Lines of the toes of a foot whose ankle is at p, on the left side."""
        o = []; r = self.toe_r
        for i, a in enumerate(self.fan):
            l = self.toe_l * k * (.72, .95, 1.05, 1.0, .74)[i]; d = A([np.sin(np.radians(a + 22)), 0, np.cos(np.radians(a + 22))]); q = A([p[0], r * 1.1, p[2]]) + d * .12; o.append([q + [0, .16 * p[1], 0], q + d * l * .55 + [0, r * .55, 0], q + d * l])
        return o

    def limb(self, q, which):
        j, r = (self.front, self.front_r) if which == 0 else (self.hind, self.hind_r); a = rods(q, [j[0], (A(j[0]) + j[1]) / 2, j[1]], (r[0], (r[0] + r[1]) / 2 * 1.04, r[1])); b = rods(q, [j[1], (A(j[1]) * .6 + A(j[2]) * .4), j[2]], (r[1], (r[1] * .55 + r[2] * .45), r[2])); f = ball(q, (j[2][0] + .12, self.toe_r * 1.6, j[2][2] + .12), (r[2] * 1.25, max(self.toe_r * 1.5, r[2] * .6), r[2] * 1.35)); f = smin(f, rods(q, [j[2], (j[2][0], self.toe_r * 1.5, j[2][2] + .05)], (r[2], r[2])), .1)
        for t in self.toes(j[2], 1. if which == 0 else 1.15):
            f = smin(f, rods(q, t, (self.toe_r * 1.15, self.toe_r, self.toe_r * .62)), .10)
            if self.pad: f = smin(f, ball(q, t[2] - [0, self.toe_r * .5, 0], (self.pad, self.toe_r * .5, self.pad * 1.1)), .05)
        return a, b, f

    def skin_field(self, p): return self.core(p)

    def field(self, p):
        q = mirror(p); u = (q - [0, self.lift, 0]) / self.hl; near = u[..., 2] > -.7; d = np.full(p.shape[:-1], 9.); m = u[near]; lip = self.lip(m[..., 2]); U = np.maximum(self.forms(m, self.upper), np.minimum(lip - m[..., 1], m[..., 2] - self.corner[1])); v = (self.jaw_turn(q[near], -self.open0) - [0, self.lift, 0]) / self.hl; D = np.maximum(self.forms(v, self.lower), v[..., 1] - self.lip(v[..., 2]) + .004); d[near] = smin(U, D, .035) * self.hl
        d = smin(d, self.skin_field(p), self.blend_); 
        for i in (0, 1):
            a, b, f = self.limb(q, i); d = smin(d, smin(smin(a, b, .12), f, .12), self.limb_k)
        d = -smin(-d, np.linalg.norm(q - self.EYE, axis=-1) - self.ER * 1.02, .3 * self.ER); return np.maximum(d, -p[..., 1])
    limb_k = .5

    # --- weights
    def along(self, v):
        """Weights along the trunk and tail by s."""
        s = -v[:, 2]; hip, back, chest, neck = self.spine; at = [0, neck, chest, back, hip, *self.tails[1:]]; names = ["Head", "Neck", "Chest", "Spine", "Hips", *[f"Tail{i}" for i in range(1, 8)]]; w = np.zeros((len(v), len(self.names)))
        mid = [(a + b) / 2 for a, b in zip(at[:-1], at[1:])]; mid[0] = .25 * neck; seq = ["Head", "Neck", "Chest", "Spine", "Hips", "Tail0", *names[5:]]; cut = [mid[0], neck, chest, back, (hip + self.tails[0]) / 2 + .0, *self.tails[1:]]; gap = [.4 * neck, *(np.minimum(np.diff([0, neck, chest, back])[:3], 9) * .5), (self.tails[0] - hip) * .5 + .25, *([(self.tails[1] - self.tails[0]) * .5] * 7)]; left = np.ones(len(v))
        for n, c, g in zip(seq, cut, gap): k = ease(s, c - g, c + g); w[:, self.J[n]] += left * (1 - k); left = left * k
        w[:, self.J["Tail7"]] += left; return w

    def skinning(self, v, f):
        q = mirror(v); w0 = self.jawed(v); ds = [self.core(v)]; kinds = [None]
        for i, (a, b, c) in enumerate((("Arm", "Fore", "Hand"), ("Thigh", "Shin", "Toe"))):
            for n, d in zip((a, b, c), self.limb(q, i)):
                for s, k in (("L", 1), ("R", -1)): ds.append(d + 9 * (v[:, 0] * k < 0)); kinds.append(n + s)
        ds = np.stack(ds, 1); ds[:, 0] = np.where(v[:, 2] > -.02, -9, ds[:, 0]); e = np.exp(-(ds - ds.min(1, keepdims=True)) / self.soft); e /= e.sum(1, keepdims=True); w = w0 * e[:, :1]
        for j, n in enumerate(kinds):
            if n: w[:, self.J[n]] += e[:, j]
        n = len(v); a = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); M = coo_matrix((np.ones(2 * len(a)), (np.r_[a[:, 0], a[:, 1]], np.r_[a[:, 1], a[:, 0]])), (n, n)).tocsr(); M.data[:] = 1; deg = np.maximum(np.asarray(M.sum(1)), 1); keep = (v[:, 2] > 0)[:, None]
        for _ in range(4): w = np.where(keep, w, .4 * w + .6 * (M @ w) / deg)
        return w / w.sum(1, keepdims=True)

    # --- skin
    def scales(self, P):
        """Small scales spread over the whole skin: how far from the edge (0..1) and the middle of the scale."""
        if not hasattr(self, "seeds"): m = trimesh.Trimesh(self.v0, self.f0, process=False); q, _ = trimesh.sample.sample_surface_even(m, int(m.area / self.cell ** 2 / .62), seed=4); self.seeds = cKDTree(q)
        d, i = self.seeds.query(P.reshape(-1, 3), 2, workers=-1); return np.clip((d[:, 1] - d[:, 0]) / (.8 * self.cell), 0, 1).reshape(P.shape[:-1]), self.seeds.data[i[:, 0]].reshape(P.shape)

    def on_leg(self, P):
        q = mirror(P).reshape(-1, 3); return ease(-np.minimum(*(np.minimum(np.minimum(*self.limb(q, i)[:2]), self.limb(q, i)[2]) for i in (0, 1))), -.22, -.04).reshape(P.shape[:-1])

    def body_paint(self, P, N):
        edge, mid = self.scales(P); s = np.clip(-P[..., 2], 0, self.L); y = (P[..., 1] - self.y_(s)) / self.h_(s); leg = self.leg_; c = self.pattern(P, mid, s, y, leg); under = ease(-N[..., 1], .25, .75) * (1 - .6 * leg); c = mix(c, hexa(self.cream) * (1 + .07 * waves(P, (.6,) * 3, 4))[..., None], under * self.pale); k = self.groove; c = c * (1 - k + (k + .10) * ease(edge, 0, .55))[..., None]
        return c * (1 - .22 * ease(-N[..., 1], .2, .9))[..., None], .028 * self.relief * ease(edge, 0, .7)
    pale = .85; groove = .32

    def head_paint(self, P, N):
        self.leg_ = self.on_leg(P); c, h = super().head_paint(P, N); far = ease(np.abs(P[..., 0]), .75 * self.hl, .85 * self.hl) * (P[..., 2] > -.13 * self.hl); far = np.maximum(far, self.leg_ * (np.abs(P[..., 0]) > .45 * self.hl)); 
        if far.max() > 0: b, hb = self.body_paint(P, N); c, h = mix(c, b, far), h * (1 - far) + hb * far
        return c, h

    def head_pattern(self, m, u, P, N): return self.pattern(P, P, 0 * P[..., 0], u[..., 1] * 3, 0 * P[..., 0])

    def eyes(self, P, N):
        d = unit(mirror(P) - self.EYE); side = unit(np.cross([0, 1., 0], self.GAZE)); up = np.cross(self.GAZE, side); a, b, f = d @ side, d @ up, d @ self.GAZE; r = np.where(f > 0, np.hypot(a, b), 2); c = mix(flat(self.iris[1], P), flat(self.iris[0], P), ease(r, .35, .85)) * (1 + .12 * np.sin(np.arctan2(b, a) * 30))[..., None]; c = c * ease(np.hypot(a / self.pupil[0], b / self.pupil[1]), .9, 1.06)[..., None]; c = c * (1 - ease(r, .84, .96))[..., None] + .012
        return mix(c, np.ones(3) * .97, .9 * (1 - ease(np.hypot(a * np.sign(P[..., 0]) - .28, b - .34), .07, .13))), 0 * a

    # --- parts
    def cones(self, name, items, colour, w, rough=.4):
        """Little spikes: (foot, way, length, width, bend)."""
        o = []
        for p, d, l, r, k in items: t = np.linspace(0, 1, 6)[:, None]; d = unit(A(d, float)); o.append(tube(A(p) + d * t * l + A([0, -1., 0]) * k * l * t ** 2, r * (1 - t[:, 0] ** 1.4) + .003, 7))
        self.add(name, o, colour, w, rough)

    def nails(self):
        if not self.claw: return
        for i, (j, n) in enumerate(((self.front, "Hand"), (self.hind, "Toe"))):
            for s, k in (("L", 1), ("R", -1)): self.cones("Kuku", [((t[2] + (t[2] - t[1]) * .02) * [k, 1, 1] + [0, .03, 0], unit(t[2] - t[1]) * [k, 1, 1] + [0, .28, 0], self.claw * (1 + .15 * i), self.toe_r * .62, .55) for t in self.toes(j[2], 1 + .15 * i)], tuple(hexa(self.claws) ** 2.2), n + s)

    # --- poses
    def pose(self, at=(0, 0, 0), turn=None, feet=None, jaw=0., tongue=0., flick=0., tip=0., move=None, loose=0.):
        """turn: {bone: (yaw, nose down, roll)}. feet: {bone: (dx, dy, dz, pitch, yaw)} from where it stands. tip: rolled over, degrees. move: {bone: offset}."""
        J, H, n = self.J, self.heads, len(self.names); turn, feet, move = turn or {}, feet or {}, move or {}; W, P, loc = [None] * n, np.zeros((n, 3)), [None] * n; T = Rot.from_euler("z", tip, degrees=True); shift = np.zeros((n, 3)); done = {k for a, b, c, s in LEGS for k in (a + s, b + s, c + s)}
        for k, d in move.items(): shift[J[k]] = d
        for i, name in enumerate(self.names):
            if name in done: continue
            r = Rot.from_euler("YXZ", turn.get(name, (0, 0, 0)), degrees=True)
            if name == "Jaw": r = Rot.from_euler("x", jaw + self.mouth - self.open0, degrees=True)
            if name == "Tongue": r = Rot.from_euler("x", flick, degrees=True)
            p = self.parent[i]
            if p < 0: W[i], P[i] = T * r, H[0] + A(at, float)
            else: W[i], P[i] = W[p] * r, P[p] + W[p].apply(H[i] - H[p] + shift[i])
            loc[i] = r if p >= 0 else W[i]
        for a, b, c, s in LEGS:
            i, j, k = J[a + s], J[b + s], J[c + s]; p = self.parent[i]; root = P[p] + W[p].apply(H[i] - H[p]); f = (*feet.get(c + s, ()), 0, 0, 0, 0, 0)[:5]; goal = H[k] + A(f[:3], float) + A([at[0], 0, at[2]]) * 0; foot = Rot.from_euler("YX", (f[4], f[3]), degrees=True)
            if loose: goal = goal * (1 - loose) + (P[p] + W[p].apply(H[k] * [.96, 1, 1] + A(f[:3]) - H[p])) * loose; foot = Rot.from_quat((1 - loose) * foot.as_quat() + loose * (W[p]).as_quat() * np.sign((foot.as_quat() * W[p].as_quat()).sum() + 1e-9))
            u, l = H[j] - H[i], H[k] - H[j]; la, lb = np.linalg.norm(u), np.linalg.norm(l); d = goal - root; ld = np.clip(np.linalg.norm(d), abs(la - lb) + .05, (la + lb) * .995); dn = unit(d); x = (la * la + ld * ld - lb * lb) / (2 * ld); hh = np.sqrt(max(la * la - x * x, 0)); pole = W[p].apply(u) + A([0, .25 * la, 0]); pole = unit(pole - dn * (pole @ dn)); knee = root + dn * x + pole * hh
            def turnto(r0, r1, x0, x1):
                F = lambda a, b: (lambda a, c: np.stack([a, c, np.cross(a, c)], 1))(unit(a), unit(np.cross(a, b))); return Rot.from_matrix(F(r1, x1) @ F(r0, x0).T)
            U = turnto(u, knee - root, l, goal - knee); Lw = turnto(l, root + dn * ld - knee, u, knee - root); W[i], W[j], W[k] = U, Lw, foot; loc[i] = W[p].inv() * U; loc[j] = U.inv() * Lw; loc[k] = Lw.inv() * foot
        m = {J["Tongue"]: H[J["Tongue"]] - H[J["Head"]] + [0, 0, -(1 - tongue) * 1.15 * self.hl]}
        for k in self.moved: m[J[k]] = H[J[k]] - H[self.parent[J[k]]] + shift[J[k]]
        return A([r.as_quat() for r in loc]), P[0], m
    moved = ()

    def tail(self, yaw=0., wave=0., ph=0., drop=0., tipdrop=0.):
        """The tail swept sideways; drop: how much lower the hips are than when standing (the far end stays on the ground)."""
        o = {}; g = np.degrees(np.arctan2(drop, (self.tails[3] - self.tails[0])))
        for i in range(8): o[f"Tail{i}"] = (yaw / 8 + wave * np.sin(tau * ph - i * .75) * (.5 + .12 * i), (g if i == 0 else -g if i == 3 else 0) * -1 * -1 * (-1) * -1, 0)
        return o

    def clips(self, only=True):
        g, sc, J = self.g, self.scale * .1, self.J
        def emit(name, fr, **x):
            q = A([f[0] for f in fr])
            for i in range(1, len(q)): q[i] = np.where((q[i] * q[i - 1]).sum(1)[:, None] < 0, -q[i], q[i])
            g.animation(name, np.arange(len(q)) / FPS, q, A([f[1] for f in fr]) * sc, dict(duration=round((len(q) - 1) / FPS, 3), **x), {k: A([f[2][k] for f in fr]) * sc for k in fr[0][2]}); print(f"  {name:8s}{(len(q) - 1) / FPS:.2f}s", x)
        self.emit = emit
        def loop(name, T, f, **x): n = round(T * FPS); emit(name, [f(i / n % 1) for i in range(n + 1)], loop=True, **x)
        def once(name, T, f, **x): n = round(T * FPS); emit(name, [f(min(i / FPS, T)) for i in range(n + 1)], **x)
        self.loop, self.once = loop, once; D = self.low if self.low is not None else min(self.y_(s) - self.h_(s) for s in np.linspace(self.spine[2], self.spine[0], 9)) - .08; self.D = D; lick = lambda t: sum(bump(t, c, .035) for c in self.licks) * self.tongue_on; L = self.look
        def rest(k, t=0., head=1.):
            a = tau * t; return self.pose((0, -D * k + .02 * np.sin(2 * a) * D, 0), {**self.tail(8 * np.sin(a) * self.wag, 1.6 * self.wag, t, D * k), "Chest": (2 * np.sin(a) * L, .7 * np.sin(2 * a), 0), "Neck": (9 * np.sin(a) * L * head, (4 - 6 * k) * np.sin(2 * a + 1) * L + 5 * k * head, 0), "Head": (10 * np.sin(a + .5) * L * head, 3 * np.sin(2 * a) * L - 4 * k * head, 3 * np.sin(a) * L)}, jaw=3 * lick(t), tongue=lick(t), flick=12 * np.sin(t * 190) * lick(t))
        self.rest = rest; loop("Idle", 6., lambda t: rest(0, t))
        def gait(speed, T, duty, up, swing, bob=0.):
            stride = speed * T / sc
            def foot(ph):
                ph = ph % 1
                if ph < duty: return A([0, 0, stride * duty * (.5 - ph / duty), 0, 0])
                x = (ph - duty) / (1 - duty); e = x * x * (3 - 2 * x); return A([.12 * np.sin(np.pi * x), up * np.sin(np.pi * x), stride * duty * (-.5 + e), 34 * np.sin(np.pi * x) * (1 - .6 * x), 0])
            def f(t):
                a = tau * t; c = np.cos(tau * (t - duty / 2)); y = -c * swing; pf = dict(HandL=foot(t + duty / 2 - .0), HandR=foot(t + .5 + duty / 2), ToeR=foot(t + self.lag + duty / 2), ToeL=foot(t + .5 + self.lag + duty / 2)); y = -swing * np.cos(a)
                return self.pose((0, bob * abs(np.sin(a)), 0), {"Hips": (-.9 * y * self.chest_yaw * 0 + .8 * y, 0, 1.6 * np.sin(a)), "Spine": (-.8 * y, 0, 0), "Chest": (-.8 * y, 0, -1.6 * np.sin(a)), "Neck": (.55 * y, -2, 0), "Head": (.40 * y, 1.5 * np.sin(2 * a), 0), **self.tail(-1.2 * y, .5 * swing * self.wag, t + .1)}, pf, jaw=0)
            return f
        self.gait = gait; v, T, d = self.walk; loop("Walk", T, gait(v, T, d, self.step_up, self.chest_yaw), speed=v); v, T, d = self.run; loop("Run", T, gait(v, T, d, self.step_up * 1.3, self.chest_yaw * 1.25, .1), speed=v)
        once("SitDown", 1., lambda t: rest(ease(t, .05, .95))); loop("SitIdle", 6., lambda t: rest(1, t), floor=True, back=0, seat=.05); once("StandUp", .8, lambda t: rest(1 - ease(t, .05, .75)))
        self.act()
        def bite(t): b = ease(t, 0, .24) * (1 - ease(t, .28, .38)); s = ease(t, .28, .40) * (1 - ease(t, .55, .95)); o = ease(t, .16, .34) * (1 - ease(t, .42, .48)); z = self.lead; return self.pose((0, -.16 * D * b, (.9 * s - .5 * b) * z), {"Chest": (0, 5 * b - 4 * s, 0), "Neck": (0, -14 * b + 12 * s, 0), "Head": (6 * s, -8 * b - 6 * s, 8 * s), **self.tail(14 * s * self.wag, 0)}, jaw=self.gape * o)
        once("Punch", 1., bite, hit=.40, label=self.bite_label)
        def hurt(t): b = ease(t, 0, .10) * (1 - ease(t, .22, .7)); return self.pose((0, -.3 * D * b, -.5 * b * self.lead), {"Chest": (8 * b, 4 * b, 0), "Neck": (16 * b, 10 * b, 0), "Head": (12 * b, -8 * b, 10 * b), **self.tail(-24 * b * self.wag, 0)}, jaw=.6 * self.gape * b)
        once("HitReact", .75, hurt)
        def fallen(k):
            h = self.heads[0][1]; r = float(self.w_(self.spine[0])); y = r * 1.02 - h; g = np.degrees(np.arctan2(r * .85, self.L - self.tails[0])); roll = self.roll * k
            return self.pose((0, y * k + 1.0 * np.sin(np.pi * k) * r * .5 if self.roll < 120 else (self.back_y - h + (self.cy + self.up + .6 * self.lump - h if self.roll > 120 else 0)) * k + np.sin(np.pi * k) * r * .5, 0), {"Neck": (-14 * k, 4 * k, 0), "Head": (-10 * k, 0, 0), **{f"Tail{i}": ((g / 1.8 * k * (i == 0)) * -1, 0, 0) for i in range(8)}}, {n + s: (0, 0, 0, 0, 0) for n in ("Hand", "Toe") for s in "LR"}, jaw=.45 * self.gape * k, tip=-roll, loose=ease(k, 0, .5))
        once("Fall", 1.1, lambda t: fallen(ease(t, .05, .75))); once("GetUp", 1.3, lambda t: fallen(1 - ease(t, .1, 1.2)))
        def dance(t): a = tau * t / 1.2; k = ease(t, 0, .4) * (1 - ease(t, 4.4, 4.8)); return self.pose((0, -.45 * D * k * (.5 - .5 * np.cos(2 * a)), 0), {"Hips": (6 * np.sin(a) * k, 0, 5 * np.sin(a) * k), "Chest": (-10 * np.sin(a) * k, 0, -6 * np.sin(a) * k), "Neck": (12 * np.sin(a) * k, -10 * abs(np.sin(a)) * k, 0), "Head": (8 * np.sin(a) * k, 6 * np.cos(2 * a) * k, 10 * np.sin(a) * k), **self.tail(40 * np.sin(a) * k * self.wag, 3 * k * self.wag, t / 1.2)})
        once("Dance", 4.8, dance)
    lag = .06; step_up = .75; gape = 30.; roll = 82.; back_y = 0.

    def act(self): pass
    def extras(self): pass
    def bite(self): return [], []

    def build(self, path, anim=True):
        self.EYE = self.on_head(self.eye); self.ER = self.eye_r * self.hl; self.GAZE = unit(A(self.gaze, float)); self.prepare(); self.g = g = GLB(); self.world = world = lambda p: p * .1 * self.scale; g.skeleton(self.names, self.parent, world(self.heads)); f_, h_ = A(self.front), A(self.hind); wide = max(f_[:, 0].max(), h_[:, 0].max()) + 1.6 * self.toe_l + .3; hi = max(self.lift + .6 * self.hl, max(self.y_(s) + self.h_(s) for s in np.linspace(0, self.L, 60)) + self.above)
        v, f = solid(self.field, [-wide, -.05, -self.L - .2], [wide, hi, 1.12 * self.hl], self.step, self.tris); lab = trimesh.graph.connected_component_labels(trimesh.Trimesh(v, f, process=False).face_adjacency, node_count=len(f)); v, f = tidy(v, f[lab == np.bincount(lab).argmax()]); self.v0, self.f0 = v, f; hm = v[f].mean(1); self.hv, self.hf = v, f[(hm[:, 2] > -.2 * self.hl) & (np.abs(hm[:, 0]) < .7 * self.hl)]
        jaw = lambda p, w: {"mouthOpen": (world((self.jaw_turn(p, 16) - p) * w[:, [self.J["Jaw"]]]), 0 * p)}; p = Piece("Skin", v, f, self.skinning(v, f), self.head_paint, self.size, self.gloss, thick=0, fine=.2); mat = g.material("Skin", g.texture(p.pic, quality=90), rough=self.gloss, normal=g.texture(p.bump, quality=88), nscale=1.); g.mesh("Body", world(p.v), p.uv, [(tuple(a), tuple(b)) for a, b in zip(p.vm[p.t], p.t)], p.w, mat, p.n, jaw(p.v, p.w))
        for s in (1, -1): m = trimesh.creation.icosphere(4, self.ER); keep = m.faces[(m.vertices[m.faces].mean(1) @ (self.GAZE * [s, 1, 1])) > -.3 * self.ER]; ve, fe = tidy(m.vertices, keep); ve = ve + self.EYE * [s, 1, 1]; Piece("Eyes", ve, fe, self.only("Head", ve), self.eyes, 256, .06, thick=0, fine=0).sew(g, world)
        if self.tongue_on: self.tongue()
        up, lo = self.bite(); up and self.add("Teeth", up, (.86, .80, .66), "Head", .35); lo and self.add("Teeth", lo, (.86, .80, .66), "Jaw", .35); self.nails(); self.extras()
        if anim: self.clips(anim)
        g.occlude(lambda n: True, reach=self.shade * self.scale); g.save(path); print(path, len(g.bin) // 1024, "KB,", sum(len(t) for _, _, _, t, _ in g.placed), "segitiga", flush=True)
    shade = .10; above = .3; size = 2048


class Komodo(Reptile):
    name = "komodo"; hl = 3.1; lift = 4.35; cream = "a08f78"; iris = ("8a5a20", "2a1a0c"); eye = (.150, .088, .50); gaze = (.86, .18, .42); nostril = (.072, .030, .90); corner = (-.045, .14); licks = (.22, .62, .74); soft = .2
    trunk_ = [(0, 4.35, .60, .60), (1.2, 4.05, .74, .82), (2.4, 3.60, .98, 1.10), (3.7, 3.25, 1.28, 1.32), (5.6, 3.10, 1.58, 1.45), (7.6, 3.05, 1.52, 1.40), (9.2, 3.05, 1.18, 1.22), (10.4, 2.90, .92, 1.10), (12, 2.35, .70, .92), (14.4, 1.45, .48, .68), (17, .74, .34, .48), (20, .34, .20, .27), (23, .12, .05, .06)]
    spine = (9.2, 7., 4.6, 2.2); tail_from = 10.4; front = [(1.10, 3.05, -3.9), (2.05, 2.55, -4.5), (2.00, .62, -3.8)]; hind = [(.95, 2.95, -9.3), (2.10, 2.55, -8.5), (2.05, .60, -9.5)]; front_r = (.62, .44, .30); hind_r = (.80, .52, .32)
    lip = staticmethod(lambda z: -.040 + .012 * np.sin(np.clip((z - .2) / .7, 0, 1) * np.pi * 1.6))
    upper = [("b", (0, .015, .10), (.215, .150, .30), 0), ("b", (.12, -.01, .16), (.11, .11, .20), .06), ("r", [(0, .045, .25), (0, .030, .60), (0, .0, .88)], (.140, .115, .085), .08), ("r", [(.07, .0, .40), (.062, -.010, .70), (.036, -.010, .90)], (.090, .076, .062), .05), ("r", [(.09, .105, .34), (.125, .112, .50), (.085, .075, .66)], (.032, .032, .02), .05)]
    lower = [("r", [(.14, -.075, .04), (.120, -.085, .35), (.068, -.078, .75), (.0, -.072, .87)], (.075, .054, .044, .042), 0), ("r", [(0, -.085, .1), (0, -.080, .5), (0, -.070, .86)], (.110, .080, .045), .06)]

    def skin_field(self, p):                                      # folds of loose skin on the neck
        d = self.core(p); s = -p[..., 2]; return d + .035 * np.sin(s * 7 + 1.2 * np.sin(p[..., 1] * 2)) * ease(s, .3, 1.2) * (1 - ease(s, 2.8, 4.0))
    def pattern(self, P, mid, s, y, leg):
        c = mix(flat("6f5f4e", P), flat("8b7862", P), np.clip(.5 + .5 * waves(P, (.28,) * 3, 5) + .25 * waves(mid, (3,) * 3, 6), 0, 1)); c = mix(c, flat("54473a", P), .5 * ease(y, .3, 1.)); return mix(c, flat("4a3d33", P), .55 * leg * (1 - ease(P[..., 1], .5, 1.8)))
    def head_pattern(self, m, u, P, N): c = mix(flat("8d7c66", P), flat("a8967c", P), np.clip(.5 + .5 * waves(m, (5,) * 3, 3), 0, 1)); return mix(c, flat("b9a88c", P), ease(-u[..., 1], .02, .07))
    def bite(self):
        a, b = [], []
        for z in np.linspace(.42, .84, 7): a += self.fang((np.interp(z, [.4, .7, .9], [.115, .090, .045]), -.040, z), .17, .040); b += self.fang((np.interp(z, [.4, .7, .9], [.105, .068, .025]), -.050, z - .01), .14, .034, True, (0, 1, -.25))
        return a, b


class Biawak(Komodo):
    name = "biawak"; scale = .62; hl = 2.55; lift = 3.55; cream = "c8b878"; gloss = .5; cell = .15; iris = ("7a5a28", "20140a"); corner = (-.045, .14)
    trunk_ = [(0, 3.55, .44, .46), (1.2, 3.35, .52, .60), (2.4, 3.05, .70, .80), (3.7, 2.75, .95, .98), (5.6, 2.55, 1.18, 1.08), (7.6, 2.50, 1.12, 1.05), (9.2, 2.50, .88, .94), (10.4, 2.40, .70, .86), (12.4, 1.90, .50, .74), (15, 1.15, .34, .58), (18, .62, .23, .42), (22, .30, .13, .24), (27, .10, .04, .06)]
    front = [(.85, 2.45, -3.9), (1.70, 2.05, -4.5), (1.70, .50, -3.8)]; hind = [(.75, 2.40, -9.3), (1.80, 2.05, -8.5), (1.80, .50, -9.5)]; front_r = (.46, .32, .22); hind_r = (.60, .38, .24); toe_l = .95; toe_r = .10; walk = (.55, .8, .64); run = (2.1, .4, .5); step = .055
    def pattern(self, P, mid, s, y, leg):
        c = mix(flat("2b2926", P), flat("3d3a33", P), np.clip(.5 + .5 * waves(P, (.4,) * 3, 5), 0, 1)); p = 1.15; k = s / p; row = np.exp(-((k - np.round(k)) / .20) ** 2); x = P[..., 0] / self.w_(s); an = np.arctan2(x, y) * 3.2; spot = row * ease(np.cos(an * 2 + np.round(k) * np.pi), -.1, .35); spot = np.where(s > 10.6, ease(row, .35, .7), spot) * (y > -.9) * (1 - leg); fleck = ease(waves(mid, (1.5,) * 3, 9), .35, .6) * leg; return mix(c, flat("cdb552", P), np.clip(.9 * spot + .8 * fleck, 0, 1) * (.75 + .25 * waves(mid, (3,) * 3, 6)))
    def head_pattern(self, m, u, P, N):
        c = mix(flat("35322c", P), flat("4a463b", P), np.clip(.5 + .5 * waves(m, (5,) * 3, 3), 0, 1)); z = u[..., 2]; bars = ease(np.sin(z * 34), .3, .7) * ease(.03 - u[..., 1], -.02, .03) * (z > .45); line = np.exp(-((u[..., 1] - .055 + .02 * z) / .016) ** 2) * (z < .42); return mix(c, flat("cdb870", P), np.clip(ease(-u[..., 1], .03, .06) * .9 + .75 * bars + .7 * line, 0, 1))


class Buaya(Reptile):
    name = "buaya"; hl = 6.0; lift = 2.75; cream = "cfc08c"; iris = ("b89a30", "5a5a18"); pupil = (.14, .70); eye = (.128, .118, .30); gaze = (.80, .42, .42); eye_r = .030; nostril = (.030, .062, .955); corner = (.012, .06); mouth = 8.; open0 = 24.; tongue_on = False; cell = .24; relief = 1.8; groove = .42; step = .075; tris = 44000; gloss = .55; wag = 1.2; gape = 26.; toe_l, toe_r = 1.15, .17; claw = .34; lead = 1.; limb_k = .7; soft = .25; above = .8; blend_ = .8; licks = (); chest_yaw = 7.; shade = .16
    trunk_ = [(0, 2.75, 1.15, .95), (1.6, 2.6, 1.30, 1.10), (3.2, 2.5, 1.75, 1.30), (5.4, 2.45, 2.25, 1.50), (8, 2.4, 2.30, 1.50), (10.4, 2.45, 1.85, 1.38), (12, 2.40, 1.45, 1.28), (14, 2.10, 1.10, 1.15), (17, 1.65, .74, .98), (20.5, 1.20, .46, .82), (24, .80, .28, .60), (27.5, .42, .12, .32), (29, .22, .05, .10)]
    spine = (10.6, 8., 4.8, 2.); tail_from = 12.2; front = [(1.55, 2.2, -4.2), (2.75, 1.95, -4.9), (2.65, .55, -4.0)]; hind = [(1.45, 2.2, -10.6), (3.0, 1.95, -9.6), (2.85, .55, -10.8)]; front_r = (.66, .46, .32); hind_r = (.90, .60, .38); walk = (.6, 1.3, .68); run = (2.0, .6, .52); step_up = .7
    lip = staticmethod(lambda z: .012 + .012 * np.sin(z * 15 - .8) * (z > .12))
    upper = [("b", (0, .02, .06), (.235, .115, .24), 0), ("b", (.13, .0, .12), (.12, .085, .20), .05), ("r", [(0, .055, .16), (0, .042, .50), (0, .030, .86)], (.120, .072, .056), .07), ("r", [(.115, .016, .28), (.100, .006, .50), (.102, .004, .72), (.062, .010, .90)], (.080, .060, .060, .054), .05), ("b", (0, .040, .925), (.080, .050, .060), .05), ("r", [(.085, .118, .20), (.118, .142, .30), (.095, .105, .40)], (.034, .036, .02), .04)]
    lower = [("r", [(.175, -.045, .0), (.150, -.040, .25), (.108, -.034, .60), (.072, -.030, .88)], (.075, .056, .048, .042), 0), ("r", [(0, -.050, .0), (0, -.045, .5), (0, -.032, .88)], (.12, .085, .050), .07)]
    def ridges(self, p):
        """Rows of keeled plates on the back, two combs on the tail that become one."""
        s = np.clip(-p[..., 2], 0, self.L); x = np.abs(p[..., 0]); w, h = self.w_(s), self.h_(s); up = ease((p[..., 1] - self.y_(s)) / h, .15, .5); k = s / .80; saw = np.clip(1 - ((k % 1) - .62) / .38, 0, 1) * np.where(k % 1 < .62, (k % 1) / .62, 1); body = 0
        for f in (.14, .40, .66, .88): body = np.maximum(body, np.exp(-((x / w - f) / .055) ** 2))
        tail = ease(s, 11, 13); join_ = ease(s, 19.5, 21.5); c = np.exp(-((x - .62 * w * (1 - join_)) / .10) ** 2); return up * (.20 * body * saw * ease(s, 1.2, 2.2) * (1 - tail) + tail * c * (.12 + .36 * saw) * ease(self.L - s, .3, 6))
    def skin_field(self, p): return self.core(p) - self.ridges(p)
    def pattern(self, P, mid, s, y, leg):
        n = waves(P, (.3,) * 3, 5); c = mix(flat("5b5936", P), flat("3f3e28", P), np.clip(.5 + .5 * n, 0, 1)); b = ease(np.sin(s * 2.1 + 1.0 * n) + .35 * waves(mid, (1.1,) * 3, 8), .25, .7) * ease(y, -.9, -.1) * (1 - leg); c = mix(c, flat("23231a", P), .75 * b); return mix(c, flat("a89c62", P), .55 * ease(-y, .1, .8) * (1 - leg))
    def head_pattern(self, m, u, P, N): c = mix(flat("5f5c3b", P), flat("3c3b28", P), np.clip(.45 + .6 * waves(m, (4,) * 3, 3), 0, 1)); return mix(c, flat("cabd86", P), ease(.03 - u[..., 1], .02, .06))
    def bite(self):
        a, b = [], []
        for i, z in enumerate(np.linspace(.22, .90, 15)): l = (.30, .42, .34)[i % 3] * (1.35 if i in (9, 10) else 1); a += self.fang((np.interp(z, [.2, .28, .5, .72, .93], [.165, .160, .138, .142, .078]), .018, z), l, .085, lean=(.10, -1, -.05)); b += self.fang((np.interp(z, [.2, .28, .5, .72, .93], [.165, .160, .130, .112, .078]), -.012, z - .022), l * .95, .080, True, (.05, 1, -.05))
        return a, b


class Bunglon(Reptile):
    name = "bunglon-hijau"; scale = .22; hl = 3.3; lift = 6.3; cream = "b9d98a"; iris = ("b8641e", "4a200c"); eye = (.165, .085, .44); eye_r = .058; gaze = (.93, .10, .34); nostril = (.060, .045, .82); corner = (-.055, .16); cell = .17; relief = 1.4; groove = .30; toe_l, toe_r = 1.25, .085; claw = .20; tongue_on = False; licks = (); step = .055; soft = .14; above = .6; pale = .5; look = 1.3; walk = (.30, .62, .62); run = (1.1, .3, .5); step_up = .8
    trunk_ = [(0, 6.25, .62, .70), (1.0, 5.85, .62, .80), (2.2, 5.15, .78, 1.05), (3.8, 4.35, .98, 1.35), (5.6, 3.55, 1.00, 1.32), (7.4, 2.85, .80, 1.05), (8.6, 2.45, .60, .82), (10.5, 1.80, .38, .50), (14, .95, .24, .28), (20, .32, .15, .16), (28, .12, .05, .05)]
    spine = (7.8, 5.9, 3.9, 1.6); tail_from = 9.2; front = [(.70, 4.35, -3.3), (1.85, 3.30, -4.3), (1.95, .42, -3.2)]; hind = [(.55, 2.70, -7.7), (2.20, 3.10, -6.4), (2.10, .42, -7.8)]; front_r = (.34, .23, .15); hind_r = (.46, .30, .17)
    lip = staticmethod(lambda z: -.050 + .010 * np.sin(np.clip((z - .2) / .7, 0, 1) * np.pi * 1.6))
    upper = [("b", (0, .035, .16), (.205, .190, .27), 0), ("b", (.13, -.02, .14), (.10, .11, .16), .06), ("r", [(0, .075, .35), (0, .040, .60), (0, .0, .80)], (.150, .110, .072), .08), ("r", [(.07, .0, .42), (.055, -.010, .66), (.030, -.012, .80)], (.090, .072, .058), .05), ("r", [(.12, .130, .30), (.155, .145, .44), (.095, .095, .58)], (.032, .034, .02), .05)]
    lower = [("r", [(.14, -.090, .04), (.120, -.095, .32), (.062, -.085, .66), (.0, -.080, .78)], (.075, .054, .042, .040), 0), ("r", [(0, -.12, .05), (0, -.095, .45), (0, -.080, .76)], (.130, .080, .045), .07)]
    def pattern(self, P, mid, s, y, leg):
        n = waves(P, (.35,) * 3, 5); c = mix(flat("4c9f22", P), flat("6fc436", P), np.clip(.5 + .5 * n + .3 * waves(mid, (3,) * 3, 6), 0, 1)); c = mix(c, flat("2f7a1a", P), .55 * ease(np.sin(s * 2.1 + .5 * n), .45, .9) * ease(y, -.6, .3) * (1 - leg)); return mix(c, flat("7a6a3a", P), ease(s, 11, 20) * (.45 + .3 * np.sin(s * 3.4)))
    def head_pattern(self, m, u, P, N): c = self.pattern(P, P, 0 * P[..., 0], 0 * P[..., 0], 0 * P[..., 0]); e = np.exp(-(np.linalg.norm((u - A([.18, .0, .10])) / A([.09, .06, .06]), axis=-1)) ** 4); return mix(c, flat("8a5a34", P), .75 * e)
    def extras(self):
        k = np.r_[np.linspace(-.35, 2.2, 13), np.linspace(2.45, 7.5, 20)]; items = [((0, (self.y_(max(s, 0)) + self.h_(max(s, 0)) - .10) if s > .2 else self.lift + .185 * self.hl, -s), (0, 1, -.75), (.95 - .10 * abs(s - .7)) if s < 2.3 else .34 * (1 - (s - 2.3) / 7), .10 if s < 2.3 else .06, .15) for s in k]; self.cones("Jambul", items, tuple(hexa("79c23c") ** 2.2), self.along, .6)
    def act(self):
        def nod(t): k = ease(t, 0, .3) * (1 - ease(t, 2.6, 2.9)); a = tau * t * 1.5; return self.pose((0, -.5 * k * (.5 - .5 * np.cos(a)), 0), {"Chest": (0, -10 * k, 0), "Neck": (0, (-10 + 12 * np.sin(a)) * k, 0), "Head": (0, 8 * np.sin(a) * k, 0), **self.tail(0, 0)}, jaw=10 * k)
        self.once("Wave", 2.9, nod, label="Angguk")


class Tokek(Reptile):
    name = "tokek"; scale = .17; hl = 4.3; lift = 1.75; cream = "c9c3b4"; iris = ("d8952a", "8a4a10"); pupil = (.13, .80); eye = (.205, .100, .47); eye_r = .068; gaze = (.86, .38, .34); nostril = (.062, .035, .90); corner = (-.040, .12); mouth = 2.; cell = .19; relief = 1.8; groove = .24; toe_l, toe_r = 1.15, .15; pad = .25; claw = 0; tongue_on = False; licks = (); step = .06; low = .28; gape = 34.; fan = (-75, -36, -4, 28, 62); look = .8; walk = (.22, .5, .62); run = (.9, .24, .5); step_up = .5; chest_yaw = 13.; spots = ("c05a2c", .52); base = ("7f95ab", "a3b4c0"); blend_ = .6
    trunk_ = [(0, 1.70, 1.00, .80), (1.2, 1.55, .95, .85), (2.6, 1.45, 1.30, 1.00), (4.6, 1.40, 1.62, 1.10), (6.8, 1.35, 1.55, 1.05), (8.6, 1.25, 1.10, .90), (9.6, 1.10, .82, .74), (11.5, .85, .72, .62), (14, .62, .56, .48), (17, .40, .34, .32), (20, .16, .07, .08)]
    spine = (8.6, 6.4, 3.8, 1.6); tail_from = 9.5; front = [(1.05, 1.25, -2.9), (2.45, 1.20, -3.3), (2.75, .38, -2.2)]; hind = [(.95, 1.15, -8.4), (2.55, 1.15, -7.6), (2.75, .38, -8.7)]; front_r = (.48, .36, .26); hind_r = (.58, .42, .28)
    lip = staticmethod(lambda z: -.040 + .008 * np.sin(np.clip((z - .2) / .7, 0, 1) * np.pi * 1.6))
    upper = [("b", (0, .02, .16), (.275, .150, .30), 0), ("b", (.16, -.01, .18), (.13, .10, .22), .06), ("r", [(0, .045, .35), (0, .025, .62), (0, .0, .84)], (.170, .125, .085), .09), ("r", [(.12, -.005, .45), (.095, -.012, .68), (.045, -.012, .86)], (.110, .085, .062), .06), ("r", [(.13, .115, .34), (.175, .125, .47), (.12, .085, .60)], (.040, .040, .025), .05)]
    lower = [("r", [(.20, -.070, .04), (.180, -.080, .35), (.100, -.075, .70), (.0, -.070, .84)], (.085, .056, .046, .042), 0), ("r", [(0, -.080, .05), (0, -.080, .45), (0, -.070, .82)], (.150, .095, .045), .07)]
    def pattern(self, P, mid, s, y, leg):
        c = mix(flat(self.base[0], P), flat(self.base[1], P), np.clip(.5 + .5 * waves(P, (.35,) * 3, 5), 0, 1))
        if not hasattr(self, "dots_"): m = trimesh.Trimesh(self.v0, self.f0, process=False); q, _ = trimesh.sample.sample_surface_even(m, int(m.area / 1.05), seed=9); self.dots_ = cKDTree(q)
        d, i = self.dots_.query(P.reshape(-1, 3), 1, workers=-1); r = .24 + .10 * np.random.default_rng(2).random(len(self.dots_.data))[i]; k = (1 - ease(d, r - .05, r + .05)).reshape(P.shape[:-1]); return mix(c, flat(self.spots[0], P), .9 * k)
    def head_pattern(self, m, u, P, N): return mix(self.pattern(P, P, 0 * P[..., 0], 0, 0), flat("d6d0c0", P), .7 * ease(-u[..., 1], .05, .09))
    def act(self):
        def call(t): k = ease(t, 0, .3) * (1 - ease(t, 3.0, 3.4)); b = sum(bump(t, .6 + .55 * i, .09) + .8 * bump(t, .80 + .55 * i, .07) for i in range(5)); return self.pose((0, 0, 0), {"Chest": (0, -6 * k, 0), "Neck": (0, -10 * k, 0), "Head": (0, -6 * b, 0), **self.tail(0, 0)}, jaw=20 * b)
        self.once("Wave", 3.4, call, label="Bunyi to-kek")


class Cicak(Tokek):
    name = "cicak"; scale = .085; cream = "ecd8c4"; base = ("c9a184", "dcbda2"); iris = ("6a4a2c", "2c1a0e"); gloss = .5; cell = .13; relief = .5; groove = .10; hl = 3.6; eye_r = .078; tris = 26000; walk = (.15, .4, .62); run = (.7, .2, .5)
    trunk_ = [(0, 1.60, .72, .62), (1.2, 1.45, .66, .66), (2.6, 1.35, .92, .80), (4.6, 1.28, 1.14, .88), (6.8, 1.25, 1.08, .85), (8.6, 1.15, .76, .70), (9.6, 1.0, .55, .56), (11.5, .78, .50, .46), (14, .55, .40, .36), (17, .34, .24, .23), (20, .13, .05, .06)]
    lift = 1.6; front_r = (.34, .24, .17); hind_r = (.42, .28, .18); toe_r = .105; pad = .19; toe_l = .95
    front = [(.75, 1.15, -2.9), (2.00, 1.10, -3.3), (2.30, .32, -2.3)]; hind = [(.65, 1.05, -8.4), (2.10, 1.10, -7.6), (2.30, .32, -8.6)]
    def pattern(self, P, mid, s, y, leg):
        n = waves(P, (.5,) * 3, 5); c = mix(flat(self.base[0], P), flat(self.base[1], P), np.clip(.5 + .5 * n, 0, 1)); k = ease(n + .5 * np.sin(s * 1.7), .55, 1.) * ease(y + 0 * s, -.2, .4); return mix(c, flat("9a7356", P), .45 * k)
    def head_pattern(self, m, u, P, N): c = self.pattern(P, P, -P[..., 2], 0, 0); line = np.exp(-((u[..., 1] - .045) / .028) ** 2) * (np.abs(u[..., 0]) > .10) * (u[..., 2] > .55); return mix(c, flat("8a6248", P), .5 * line)
    def act(self):
        def call(t): k = ease(t, 0, .2) * (1 - ease(t, 1.9, 2.2)); b = sum(bump(t, .4 + .2 * i, .045) for i in range(7)); return self.pose((0, 0, 0), {"Neck": (0, -8 * k, 0), "Head": (0, -4 * b, 0), **self.tail(20 * np.sin(t * 9) * k, 3 * k, t)}, jaw=14 * b)
        self.once("Wave", 2.2, call, label="Bunyi ck-ck-ck")


class Terbang(Bunglon):
    name = "cicak-terbang"; scale = .12; hl = 3.0; lift = 3.1; cream = "c9b88a"; cell = .15; relief = .9; groove = .22; iris = ("8a5a28", "2a160a"); toe_l = .95; claw = .14; walk = (.17, .45, .62); run = (.8, .22, .5); flying = True; step_up = .55; above = .3; low = .9; tris = 28000; look = 1.
    trunk_ = [(0, 3.05, .50, .52), (1.2, 2.75, .52, .60), (2.6, 2.35, .78, .72), (4.6, 2.05, .98, .78), (6.8, 1.90, .92, .74), (8.4, 1.75, .62, .62), (9.6, 1.45, .40, .42), (12, .95, .24, .25), (16, .48, .16, .16), (21, .22, .09, .09), (25, .08, .03, .03)]
    spine = (8.0, 6., 3.6, 1.6); tail_from = 9.; front = [(.62, 2.15, -2.9), (1.70, 1.70, -3.4), (1.95, .34, -2.4)]; hind = [(.50, 1.65, -8.0), (1.80, 1.75, -7.0), (2.0, .34, -8.2)]; front_r = (.26, .18, .12); hind_r = (.34, .22, .13)
    def more(self): return [(f"Wing{s}{i}", "Spine", A([k * .70, 2.05, -3.5 - .95 * i])) for s, k in (("L", 1), ("R", -1)) for i in range(5)]      # one for every rib
    def pattern(self, P, mid, s, y, leg):
        n = waves(P, (.45,) * 3, 5); c = mix(flat("6f6a3c", P), flat("9a8f58", P), np.clip(.5 + .5 * n + .25 * waves(mid, (3,) * 3, 6), 0, 1)); return mix(c, flat("3d3522", P), .6 * ease(np.sin(s * 2.3 + .7 * n), .35, .85) * ease(y + 0 * s, -.5, .3))
    def head_pattern(self, m, u, P, N): c = self.pattern(P, P, 0 * P[..., 0], 0 * P[..., 0], 0); return mix(c, flat("e0a52c", P), .8 * ease(-u[..., 1], .10, .15))
    def wing(self, s):
        """The skin between the ribs, spread out: six ribs from the flank, like half a fan."""
        m, n = 34, 16; t, r = np.linspace(0, 1, m), np.linspace(0, 1, n); T, R = np.meshgrid(t, r, indexing="ij"); z = -3.4 - 4.4 * T; reach = 3.5 * np.sin(np.pi * np.clip(T * .86 + .10, 0, 1)) ** .55 * (1 + .05 * np.cos(T * tau * 6)); x = .62 + reach * R; y = 2.05 + .28 * np.sin(np.pi * R * .5) + .05 * np.cos(T * tau * 6) * R; v = np.stack([x * s, y, z + .75 * R * (.35 - T)], -1); i = np.arange(m * n).reshape(m, n); a, b, c, d = (k.ravel() for k in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); f = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); self.wx = lambda P: (np.clip((-P[..., 2] - 3.4 + .75 * 0) / 4.4, 0, 1), (np.abs(P[..., 0]) - .62) / 3.5); v = v.reshape(-1, 3); return v, f if s < 0 else f[:, ::-1]
    def extras(self):
        def paint(P, N): t, r = self.wx(P); n = waves(P, (.7,) * 3, 8); c = mix(flat("d9791c", P), flat("e8a63a", P), np.clip(.5 + .5 * n, 0, 1)); band = ease(np.sin(r * 15 + 1.1 * n), .35, .8); c = mix(c, flat("4a2210", P), .8 * band); rib = np.exp(-(((t * 6) % 1 - .5) / .09) ** 2); return mix(c, flat("7a3c14", P), .45 * rib), .03 * rib
        for s, k in (("L", 1), ("R", -1)):
            v, f = self.wing(k); q = np.clip((-v[:, 2] - 3.5 + .75 * np.clip((np.abs(v[:, 0]) - .62) / 3.5, 0, 1) * .1) / .95, 0, 4); w = np.zeros((len(v), len(self.names)))
            for i in range(5): w[:, self.J[f"Wing{s}{i}"]] = np.clip(1 - np.abs(q - i), 0, 1)
            a = ease(np.abs(v[:, 0]), .7, 1.1)[:, None]; w = w * a + self.along(v) * (1 - a); Piece("Sayap", v, f, w, paint, 1024, .6, thick=.03).sew(self.g, self.world)
    def pose(self, *a, spread=.0, **k):
        t = dict(a[1] if len(a) > 1 and a[1] else k.pop("turn", None) or {}); fold = 1 - spread
        for i in range(5): t[f"WingL{i}"], t[f"WingR{i}"] = ((78 - 3 * i) * fold, 0, -34 * fold), (-(78 - 3 * i) * fold, 0, 34 * fold)
        a = (a[0] if a else k.pop("at", (0, 0, 0)), t, *a[2:]); return super().pose(*a, **k)
    def act(self):
        self.once("Wave", 2.6, lambda t: self.pose((0, 0, 0), {"Neck": (0, -6 * ease(t, 0, .4) * (1 - ease(t, 2.1, 2.6)), 0), **self.tail(0, 0)}, spread=ease(t, .2, .6) * (1 - ease(t, 2., 2.5))), label="Buka sayap")
        def glide(t): a = tau * t; u = 3.2 + .25 * np.sin(a); f = {n + s: (.9 * k, u + .7, (1.1 if n == "Hand" else -1.2), 20, 0) for n in ("Hand", "Toe") for s, k in (("L", 1), ("R", -1))}; return self.pose((.0, u, 0), {"Hips": (0, 4 + 2 * np.sin(a), 6 * np.sin(a)), "Neck": (4 * np.sin(a), -6, 0), **{f"Tail{i}": (4 * np.sin(a - i * .6), (3.2 if i < 2 else -1.5), 0) for i in range(8)}}, f, spread=1.)
        self.loop("Float", 2., glide, speed=2.2, label="Melayang")


class Penyu(Reptile):
    """The green sea turtle: flippers, a shell of plates that does not bend."""
    name = "penyu-hijau"; hl = 2.5; lift = 1.75; cream = "ddd0a0"; iris = ("3a2414", "160c06"); eye = (.185, .085, .52); eye_r = .066; gaze = (.86, .16, .46); nostril = (.035, .02, .84); corner = (-.085, .20); open0 = 20.; cell = .34; relief = 1.; groove = .5; tongue_on = False; licks = (); step = .06; claw = 0; soft = .16; tail_from = 9.9; wag = .3; look = .9; walk = (.28, 1.5, .62); run = (.7, .8, .56); step_up = .9; chest_yaw = 0.; lag = .5; gape = 26.; low = .25; blend_ = .3; pale = .7; lead = .5; roll = 178.; back_y = 0.; above = .4
    trunk_ = [(0, 1.75, .62, .58), (1.0, 1.65, .70, .66), (2.2, 1.55, .95, .75), (3.6, 1.5, 1.4, .75), (6, 1.5, 1.7, .7), (8.6, 1.35, .9, .55), (9.8, 1.1, .32, .28), (10.6, .85, .16, .15), (11.6, .6, .04, .04)]
    spine = (8., 6., 3.6, 1.8); front = [(.95, 1.45, -2.4), (2.7, 1.25, -2.0), (5.4, .30, -4.0)]; hind = [(.95, 1.25, -7.6), (2.1, .95, -8.6), (3.0, .28, -9.8)]; front_r = (.55, .52, .30); hind_r = (.45, .42, .30)
    lip = staticmethod(lambda z: -.080 + .015 * (z > .6) * np.sin(np.clip((z - .6) / .25, 0, 1) * np.pi))
    upper = [("b", (0, .02, .22), (.260, .215, .36), 0), ("r", [(0, .035, .45), (0, .0, .66), (0, -.03, .78)], (.190, .140, .085), .10), ("r", [(.10, -.02, .40), (.07, -.035, .62), (.02, -.045, .78)], (.120, .090, .068), .06), ("b", (0, -.075, .83), (.045, .06, .045), .04)]
    lower = [("r", [(.17, -.13, .08), (.130, -.135, .38), (.060, -.125, .66), (.0, -.120, .74)], (.085, .062, .050, .045), 0), ("r", [(0, -.15, .05), (0, -.14, .45), (0, -.120, .72)], (.150, .095, .050), .07)]
    cz, cy, rx, rz, up, down = -5.5, 1.75, 3.75, 4.55, 1.95, .95; seeds_ = [(0, .66), (0, .33), (0, 0), (0, -.33), (0, -.64)] + [(s * a, b) for a, b in ((.46, .46), (.55, .14), (.52, -.20), (.38, -.50)) for s in (1, -1)]; hue = ("5e3a1c", "a86a2c", "d9b26a"); lump = 0.; rim = .80; margin = 24
    def outline(self, z): t = np.clip((z - self.cz) / self.rz, -1.2, 1.2); return self.rx * (1 - .30 * np.clip(-t, 0, 1) ** 1.5 + .02 * t)
    def shell_field(self, p):
        x, y, z = p[..., 0] / self.outline(p[..., 2]), p[..., 1] - self.cy, (p[..., 2] - self.cz) / self.rz; r = np.hypot(x, z); h = np.where(y > 0, self.up, self.down); e = 2.; d = ((r ** e + np.abs(y / h) ** (2.0 if y is None else self.dome) ) ** (1 / 2.) - 1) * min(self.up, self.down) * .9; l = self.lump * (1 - ease(self.plates(p)[0], .0, .42)) * (y > 0) * ease(self.rim - np.hypot(*self.plates(p)[3:]), 0, .06); lipd = np.maximum(np.maximum(r - 1.05 - .010 * np.cos(np.arctan2(x, z) * self.margin), (.80 - r)) * self.rx, np.abs(y + .02 - self.flare * (r - .9)) - self.thick); return smin(d - l, lipd, .22)
    dome = 2.; flare = 0.; thick = .10; limb_k = .3
    def plates(self, p):
        x, z = p[..., 0] / self.outline(p[..., 2]), (p[..., 2] - self.cz) / self.rz; r = np.hypot(x, z); k = np.arctan2(r, (p[..., 1] - self.cy) / self.up) / (np.pi / 2) / np.maximum(r, 1e-3); x, z = x * k, z * k      # spread evenly from the top down to the edge
        if not hasattr(self, "tree_"): self.tree_ = cKDTree(A(self.seeds_, float))
        d, i = self.tree_.query(np.stack([x, z], -1).reshape(-1, 2), 2, workers=-1); sh = p.shape[:-1]; return d[:, 0].reshape(sh), (d[:, 1] - d[:, 0]).reshape(sh), i[:, 0].reshape(sh), x, z
    def shell_paint(self, P, N):
        d, e, i, x, z = self.plates(P); r = np.hypot(x, z); an = np.arctan2(x, z); top = ease(P[..., 1] - self.cy, -.16, .0); edge = ease(e, .0, .05); ring = r > self.rim; se = np.abs((an / tau * self.margin) % 1 - .5) * 2; edge = np.where(ring, np.minimum(1 - ease(se, .90, 1.), ease(r - self.rim, 0, .025)), np.minimum(edge, ease(self.rim - r, 0, .025))); c = self.scute(P, d, i, x, z, r, ring, se); c = c * (.35 + .65 * edge)[..., None]; low = hexa(self.cream) * (1 + .08 * waves(P, (.4,) * 3, 4))[..., None]; xb, zb = P[..., 0] / self.rx, (P[..., 2] - self.cz) / self.rz; g = np.minimum(np.abs(xb), np.abs(((zb * 3.) % 1) - .5) * .33 + (np.abs(zb) > .88)); low = low * (.55 + .45 * ease(g, .004, .014))[..., None]; return mix(low, c, top), .06 * edge * top * self.relief + .02 * ease(g, 0, .02) * (1 - top) + self.rings(d) * top * edge * ~ring
    def rings(self, d): return 0 * d
    def scute(self, P, d, i, x, z, r, ring, se):
        s = A(self.seeds_)[i]; an = np.arctan2(x - s[..., 0], z - s[..., 1] + .10); ray = np.sin(an * 13 + 2.5 * waves(P, (.6,) * 3, 6)) * ease(d, .02, .14); k = np.clip(.5 + .42 * ray + .25 * waves(P, (1.2,) * 3, 7), 0, 1); c = mix(flat(self.hue[0], P), flat(self.hue[1], P), k); c = mix(c, flat(self.hue[2], P), .55 * ease(ray + .4 * waves(P, (2.,) * 3, 8), .75, 1.2)); return mix(c, flat(self.hue[1], P), .5 * ring * ease(se, 0, .5))
    def core(self, p): return super().core(p)
    def flip(self, q, a, b, r0, r1, thick, back):
        """A paddle from a to b, wide towards the back."""
        a, b = A(a), A(b); d = b - a; l = np.linalg.norm(d); d = d / l; t = np.clip((q - a) @ d / l, 0, 1); c = a + t[..., None] * d * l; side = unit(np.cross(d, [0, 1., 0])); nrm = np.cross(side, d); o = q - c; u = o @ side; n = o @ nrm; al = o @ d; w = (r0 + (r1 - r0) * t) * np.sqrt(np.clip(1 - np.clip((t - .45) / .57, 0, 1) ** 2.2, .01, 1)); return (np.sqrt((u / w) ** 2 + (n / np.maximum(thick * (1 - .65 * t), .05)) ** 2 + (al / .3) ** 2) - 1) * np.maximum(thick * (1 - .65 * t), .05)
    def limb(self, q, which):
        if which == 0: j, r = self.front, self.front_r; a = rods(q, [j[0], j[1]], (r[0], r[1])); b = self.flip(q, j[1], (A(j[1]) * .30 + A(j[2]) * .70), .62, .78, .22, 0); f = self.flip(q, A(j[1]) * .62 + A(j[2]) * .38, j[2], .80, .55, .19, 0); return a, b, f
        j, r = self.hind, self.hind_r; a = rods(q, [j[0], j[1]], (r[0], r[1])); return a, self.flip(q, j[1], A(j[1]) * .3 + A(j[2]) * .7, .45, .60, .20, 0), self.flip(q, A(j[1]) * .6 + A(j[2]) * .4, A(j[2]) + (A(j[2]) - j[1]) * .15, .60, .66, .15, 0)
    def pattern(self, P, mid, s, y, leg):
        c = mix(flat("5c4a2c", P), flat("75603a", P), np.clip(.5 + .5 * waves(mid, (2,) * 3, 6), 0, 1)); return mix(flat("cdbc88", P), c, .55 + .45 * leg)
    def head_paint(self, P, N):
        c, h = super().head_paint(P, N); return c, h
    def head_pattern(self, m, u, P, N): return mix(flat("5a4326", P), flat("7a5c34", P), np.clip(.5 + .6 * waves(m, (5,) * 3, 3), 0, 1))
    def extras(self):
        v, f = solid(self.shell_field, [-self.rx * 1.15, self.cy - self.down - .2, self.cz - self.rz * 1.12], [self.rx * 1.15, self.cy + self.up + .3 + self.lump * 1.2, self.cz + self.rz * 1.12], .06, 22000); w = self.only("Hips", v); Piece("Tempurung", v, f, w, self.shell_paint, 2048, self.shine_, thick=0, fine=.2).sew(self.g, self.world)
    shine_ = .38; moved = ("Neck",)
    def pose(self, at=(0, 0, 0), turn=None, *a, **k):
        t = dict(turn or {})                                       # the back is one shell: nothing bends between hips and neck
        for n in ("Spine", "Chest"): t.pop(n, None)
        return super().pose(at, t, *a, **k)
    def act(self):
        def swim(t):
            a = tau * t; f = np.sin(a); u = 4 + .25 * np.sin(a + 2.2); o = {}
            for s, k in (("L", 1), ("R", -1)): o["Hand" + s] = (-.5 * k * abs(f), u + 1.0 + 2.2 * f, .6 - .9 * np.cos(a), 26 * np.cos(a), 0); o["Toe" + s] = (-.2 * k, u + .55 + .35 * np.sin(a * 1 + 1), -.4, 14, 0)
            return self.pose((0, u, 0), {"Hips": (0, 3 * np.sin(a + 1), 0), "Neck": (0, -4 * np.sin(a + 1), 0), "Head": (0, 3 * np.sin(a), 0)}, o)
        self.loop("Float", 2.2, swim, speed=1.2, label="Berenang")


class Kotak(Penyu):
    """The box turtle: a high dark shell, short legs, a striped head that can be pulled in."""
    name = "kura-kura-kotak"; scale = .24; hl = 2.2; lift = 2.35; cream = "d8c07a"; claw = .22; eye_r = .062; iris = ("c9a22c", "4a3008"); hue = ("2c241c", "3d3226", "5a4a34"); up, down, dome = 2.75, 1.0, 2.2; cy = 1.75; rx, rz = 3.2, 4.1; cz = -5.9; margin = 24; lump = .08; toe_l, toe_r = .46, .14; soft = .15; walk = (.10, 1.3, .7); run = (.24, .7, .62); step_up = .5; roll = 178.; tail_from = 9.4; low = .55; fan = (-60, -30, -4, 22, 50); lag = .04; shine_ = .34; flare = -.25; cell = .22; bodyhue = ("3a3126", "4d4232")
    trunk_ = [(0, 2.30, .62, .60), (1.0, 2.15, .68, .66), (2.2, 1.95, .95, .75), (3.6, 1.8, 1.4, .75), (6, 1.8, 1.7, .7), (8.6, 1.5, .9, .55), (9.6, 1.2, .26, .24), (10.3, .9, .14, .13), (11, .6, .04, .04)]
    front = [(1.7, 1.55, -3.1), (2.6, 1.15, -3.3), (2.75, .42, -2.7)]; hind = [(1.6, 1.45, -8.2), (2.5, 1.12, -8.5), (2.65, .42, -8.9)]; front_r = (.58, .48, .40); hind_r = (.62, .52, .42); limb = Reptile.limb
    def pattern(self, P, mid, s, y, leg): return mix(flat(self.bodyhue[0], P), flat(self.bodyhue[1], P), np.clip(.5 + .5 * waves(mid, (2,) * 3, 6), 0, 1))
    def head_pattern(self, m, u, P, N): c = self.pattern(P, m, 0, 0, 0); y, z = u[..., 1], u[..., 2]; a = np.exp(-((y - .105 + .10 * (z - .5)) / .022) ** 2); b = np.exp(-((y + .02 + .05 * (z - .5)) / .020) ** 2); return mix(c, flat("d9bd3a", P), np.clip(np.maximum(a, b) * (np.abs(u[..., 0]) > .06) + ease(-y, .10, .14), 0, 1))
    def act(self):
        def hide(t):
            k = ease(t, .1, .55) * (1 - ease(t, 2.4, 3.3)); f = {n + s: (-.75 * q * k, .35 * k, (-.7 if n == "Hand" else .7) * k, 0, 0) for n in ("Hand", "Toe") for s, q in (("L", 1), ("R", -1))}; return self.pose((0, -self.D * k, 0), {"Neck": (0, 4 * k, 0), **self.tail(0, 0, 0, self.D * k)}, f, move={"Neck": (0, -.25 * k, -self.tuck * k)})
        self.once("Wave", 3.4, hide, label="Masuk tempurung")
    tuck = 3.0


class Baning(Kotak):
    """The forest tortoise: larger, a knobbly brown shell and legs like an elephant's."""
    name = "kura-kura-darat"; scale = .52; cream = "a89468"; hue = ("4a3a26", "6e5836", "93784a"); bodyhue = ("4a4034", "6a5c48"); up, down, dome = 2.85, 1.05, 2.3; lump = .16; margin = 22; toe_l, toe_r = .34, .19; claw = .26; claws = "6a5a44"; front_r = (.70, .62, .56); hind_r = (.72, .66, .60); relief = 1.7; cell = .30; iris = ("4a3018", "1a0e06"); shine_ = .6; walk = (.16, 1.5, .7); run = (.36, .8, .62); lift = 2.4; flare = -.1
    def rings(self, d): return .012 * np.sin(d * 95)
    def scute(self, P, d, i, x, z, r, ring, se): k = np.clip(.5 + .3 * waves(P, (.8,) * 3, 6), 0, 1); c = mix(flat(self.hue[0], P), flat(self.hue[1], P), k); c = mix(c, flat(self.hue[2], P), .7 * (1 - ease(d, .04, .20)) * ~ring); return c * (1 + .10 * np.sin(d * 95) * ~ring)[..., None]
    def head_pattern(self, m, u, P, N): return mix(flat("5a4e3e", P), flat("7c6c54", P), np.clip(.5 + .6 * waves(m, (5,) * 3, 3), 0, 1))


ALL = {k.name: k for k in (Komodo, Biawak, Buaya, Bunglon, Tokek, Cicak, Terbang, Penyu, Kotak, Baning)}
if __name__ == "__main__":
    a = [v for v in sys.argv[2:] if v[0] != "-"]
    for n in a or ALL:
        if "--kasar" in sys.argv: ALL[n].step *= 1.35; ALL[n].size = 1024; ALL[n].tris = ALL[n].tris * 2 // 3       # a quick look
        ALL[n]().build(f"{sys.argv[1]}/{n}.glb", "--no-anim" not in sys.argv)
