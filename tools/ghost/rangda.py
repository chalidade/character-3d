"""Rangda, the widow queen of Bali: the dancer in white hair, the temple one in chequered cloth, the wrathful one with horns. python3 rangda.py out-folder [name...] [--no-anim]"""
from api import *

WHITE, BLACK, CRIMSON, INKY = (hexa(c) for c in ("e6dfcf", "17140f", "a51f1a", "2a2320"))
GOLD_, SHINE = (.66, .42, .11), dict(rough=.36, metal=.8)


def poleng(a, b):
    """The sacred chequer: white, black and the grey where they cross."""
    k = lambda t: ease(np.sin(t * np.pi), -.10, .10); s = k(a) + k(b); return mix(mix(np.broadcast_to(BLACK, (*s.shape, 3)), np.broadcast_to(hexa("77716a"), (*s.shape, 3)), np.clip(s, 0, 1)), WHITE, np.clip(s - 1, 0, 1))


def bands(s):
    """Red, white, black, white, round a sleeve."""
    t = s % 1; a = np.broadcast_to(WHITE, (*s.shape, 3)); a = mix(a, CRIMSON, ease(t, .0, .02) * (1 - ease(t, .28, .30))); return mix(a, BLACK, ease(t, .50, .52) * (1 - ease(t, .78, .80)))


class Rangda(Setan):
    size = dict(leg=.86, foot=1.30, torso=1.12, wide=1.22, hip=1.20, arm=1.16, hand=1.45, neck=1.05, slope=.95); hs = 1.95; claws = True; grip = .30; gloss = .82; glow = None; step = .065; head_step = .045; slow = 1.08; follow = -.6
    r = dict(rib=(2.02, 2.15, 1.55), belly=(1.80, 1.75, 1.50), belly_z=.10, hip=(1.85, 1.35, 1.45), neck=.98, trap=.85, pec=.75, delt=1.02, arm=(.80, .80, .62, .74, .50), leg=(1.12, .78, .92, .58), foot=.66, foot_wide=1.2, palm=.40, finger=.24)
    stance = dict(hunch=16, head=2, arms=22, knees=16, spread=6); lids = "d8d0c0"; white = "f2ead6"; iris = ("c98a1e", "5a1c08"); pupil = .46; lid_at = .74; lid_tilt = 0; skins = ("a57c60", "6e4c3a", "bd967a"); mask = ("ebe4d4", "b7a98f", "fff8ea"); accent = "b3201a"; ear = ((.64, .30, .0), (.86, .50, -.30), (.30, .05, .95), .74, .24)
    eye = ((.265, .42, .80), .165, (.10, -.04, 1.), .62); locks = dict(dark="8d7c5c", light="ece0c0"); sleeves = legs = staticmethod(bands); hair_to = .10; bare = False; tops = "4a1412"
    coat = Makhluk.coat; face_coat = Makhluk.face_coat; roar = 12.

    # --- skin, sleeves and leggings
    def ring(self, a, b, q):
        """How far along the bone a to b, how far from it, and the angle round it."""
        d = unit(b - a); p = q - a; s = p @ d; o = p - s[..., None] * d; u = unit(np.cross(d, Z)); w = np.cross(d, u); return s, np.linalg.norm(o, axis=-1), np.arctan2(o @ u, o @ w)
    def paint(self, c):
        u, q = c["u"], c["q"]
        a, d, l = (hexa(s) for s in self.skins); k = np.clip(.3 + .4 * c["broad"] + .3 * c["mid"], 0, 1); o = np.broadcast_to(a, c["P"].shape); a = mix(o, np.broadcast_to(d, o.shape), .5 * k) * (1 + .05 * c["fine"])[..., None]; h = .010 * c["mid"]
        S, E, W, U, K, F = (self[n] for n in ("Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot")); L1, L2 = np.linalg.norm(E - S), np.linalg.norm(K - U); s1, r1, t1 = self.ring(S, E, q); s2, r2, t2 = self.ring(E, W, q); low = s2 > 0; s = np.where(low, L1 + s2, s1); t = np.where(low, t2, t1); rr = np.where(low, r2, r1); arm = ease(q[..., 0], S[0] - .75, S[0] - .55) * (rr < 1.9) * (s < L1 + .93 * np.linalg.norm(W - E)) * (q[..., 1] > self["Hips"][1] - 3)
        s3, r3, t3 = self.ring(U, K, q); s4, r4, t4 = self.ring(K, F, q); low = s4 > 0; sl = np.where(low, L2 + s4, s3); tl = np.where(low, t4, t3); leg = ease(-q[..., 1], -self["Hips"][1] + .2, -self["Hips"][1] + .4) * (sl < L2 + .90 * np.linalg.norm(F - K)) * (q[..., 0] < S[0] + 1.) * (np.where(low, r4, r3) < 2.2)
        body = (1 - arm) * (1 - leg) * ease(q[..., 1], self["Hips"][1] - .4, self["Hips"][1] - .2) * (1 - ease(q[..., 1], self["Neck"][1] - .1, self["Neck"][1] + .2)) * (q[..., 0] < S[0] - .5)
        shirt = np.broadcast_to(hexa(self.tops), o.shape) * (1 + .12 * c["fine"])[..., None]; shirt = mix(shirt, hexa("a8791e"), .8 * ease(np.sin(c["x"] * 5.2) * np.sin(c["y"] * 5.2), .55, .75)); a = mix(a, shirt, body)
        if self.bare: return a, h
        for m, f, s_, t_, n in ((arm, self.sleeves, s, t, 8), (leg, self.legs, sl, tl, 10)): b = f(s_ / 1.55) if f is bands else poleng(s_ / .42, t_ * n / tau * 2); a = mix(a, b * (1 + .05 * c["fine"] - .10 * np.clip(c["mid"], 0, 1))[..., None], m); h = h * (1 - m) + .012 * np.sin(s_ * 40) * m
        return a, h
    def features(self, a, c):
        """The painted wood of the mask."""
        u, P = c["u"], c["P"]; x, y, z = np.moveaxis(u, -1, 0); m0, m1, m2 = (np.broadcast_to(hexa(s), P.shape) for s in self.mask); a = mix(m0, m1, np.clip(.22 + .3 * c["broad"] + .15 * c["mid"], 0, .7)); a = mix(a, m2, np.clip(.45 * c["N"][..., 1], 0, .4)); red = np.broadcast_to(hexa(self.accent), P.shape)
        gum = ease(-ball(u, (0, -.21, .86), (.50, .275, .46)), -.02, .04) * (z > .5); a = mix(a, red, .95 * gum); edge = np.exp(-(ball(u, (0, -.21, .86), (.53, .305, .48)) / .022) ** 2) * (z > .5); a = mix(a, hexa("d9a63a"), .9 * edge)
        e = np.linalg.norm(u - A(self.eye[0]), axis=-1); a = mix(a, red, .75 * bump(e, self.eye[1] * 1.32, .035)); brow = bump(y, .66 + .16 * x + .035 * np.sin(x * 26), .055) * ease(z, .4, .6) * ease(x, .05, .11) * (x < .62); a = mix(a, hexa("d9a63a"), .9 * ease(brow, .3, .6)); a = mix(a, BLACK, .7 * bump(brow, .30, .10))
        curl = lambda cx, cy, r: bump((np.hypot(x - cx, y - cy) * 2.6 / r + np.arctan2(y - cy, x - cx) / tau) % 1, .5, .14) * (np.hypot(x - cx, y - cy) < r); s = curl(.46, .06, .16) * ease(z, .25, .45); a = mix(a, red, .75 * s); w = (bump(y, .84 - .10 * x, .02) + bump(y, .93 - .08 * x, .02)) * ease(z, .4, .6) * (x < .40); f = bump(x - .36 - .35 * (.15 - y), 0, .022) * (y < .16) * (y > -.40) * ease(z, .5, .65)
        return a * (1 - .40 * np.clip(w + f, 0, 1))[..., None], .05 * brow + .03 * edge - .04 * (w + f) + .02 * s
    def whole(self, p): return np.minimum(self.trunk(p), self.head(p))              # hair lies on the body and not on the arms

    # --- what she wears
    def crown(self, tiers=((.0, 1., 9), (.34, .72, 7)), horns=0):
        n = 60; hs = self.hs; c = self.on((0, .80, .0)); up = unit(A([0, 1, .06])); d, R, _ = self.rays(c, up, self.head, n, 3 * hs); R = np.where(np.abs(d[:, 0]) > .5, np.minimum(R, .72 * hs), R); at = lambda th: int(round((th % tau) / tau * n)) % n; a = np.arctan2(d[:, 0], d[:, 2]); i0 = np.argsort(a); parts = [self.loft(A([c + d * (R + e)[:, None] + up * yy for yy, e in ((-.20, .03), (-.20, .20), (-.12, .27), (.10, .27), (.20, .20), (.20, .03))]))]; gems = []
        for lift, big, k in tiers:
            for j, th in enumerate(np.linspace(-1.55, 1.55, k)):
                i = np.abs(np.angle(np.exp(1j * (a - th)))).argmin(); o = d[i]; mid = np.cos(th) ** 2; p = c + o * (R[i] + .20 - lift * .55) + up * (.12 + lift * hs * .5); parts.append(leaf(p, up * 1.6 + o * .30, o, big * hs * (.28 + .50 * mid), .17 * hs * (.7 + .3 * mid), .18)); gems.append((p + o * .16 + up * big * hs * .13, .055 * hs * (.7 + .5 * mid)))
        for s in (1, -1):
            if horns: parts.append(cone(self.on((s * .40, .98, .28)), (s * .55, 1, .10), horns * hs, .135 * hs, (-s * .15, .30, .20), 12, 14))
            ear = self.on((s * .70, .12, .16)); parts.append(lathe([(-.05, 0), (-.05, .14 * hs), (.05, .15 * hs), (.07, .10 * hs), (.13, .06 * hs), (.14, 0)], ear, onto(Y, (s * .8, 0, .6)), 18)); parts.append(cone(ear + [0, -.12 * hs, 0], (0, -1, 0), .26 * hs, .05 * hs, blunt=.5))
        self.add("Emas", parts, GOLD_, "Head", **SHINE); m = trimesh.creation.icosphere(2, 1.); self.add("Permata merah", [(m.vertices * r + p, m.faces) for p, r in gems], (.50, .03, .03), "Head", .15)
    def lamak(self, low, wide=.72, discs=6, disc=GOLD_, ground="7a1614"):
        """The long panel down her front, over everything, with its rosettes."""
        y0 = self["Neck"][1] - .55; ys = np.linspace(y0, low, 46); xs = np.linspace(-1, 1, 9); q = np.linspace(0, 4.5, 160); hip = self["Hips"][1]; z = np.zeros((len(ys), len(xs)))
        for i, y in enumerate(ys): F_ = self.trunk(np.stack(np.broadcast_arrays(xs[:, None] * wide, y, q[None]), -1).reshape(-1, 3)).reshape(len(xs), -1); z[i] = np.where((F_ < 0).any(1), q[159 - (F_[:, ::-1] < 0).argmax(1)], 0)
        z = np.maximum.accumulate(z.max(1)); z = z + np.interp(ys, [hip - 1.5, hip + .4, y0 - .3, y0], [.62, .55, .20, .12]); from scipy.ndimage import gaussian_filter1d; z = gaussian_filter1d(z, 1.5, mode="nearest"); w = wide * np.interp(np.linspace(0, 1, 46), [0, .06, .9, 1], [.75, 1, 1.06, 1.1]); p = np.stack([xs[None] * w[:, None], np.broadcast_to(ys[:, None], z[:, None].shape) - .28 * (1 - np.abs(xs))[None] * ease(np.linspace(0, 1, 46), .93, 1.)[:, None], z[:, None] - .10 * xs[None] ** 2], -1)
        n, m = p.shape[:2]; i = np.arange(n * m).reshape(n, m); a, b, c, d = (k.ravel() for k in (i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:])); f = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); v = p.reshape(-1, 3); back = v - [0, 0, .07]; rim = np.r_[i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]; K = len(v); r2 = np.roll(rim, -1); f = np.vstack([f, f[:, ::-1] + K, np.stack([rim, r2, r2 + K], 1), np.stack([rim, r2 + K, rim + K], 1)]); v = np.vstack([v, back])
        if trimesh.Trimesh(v, f, process=False).volume < 0: f = f[:, ::-1]
        def cloth(P, N):
            x, y = np.abs(P[..., 0]) / wide, P[..., 1]; g = np.broadcast_to(hexa("c99a34"), P.shape); a = np.broadcast_to(hexa(ground), P.shape); k = ease(x, .70, .74) + bump((y - low) % 1.15, .0, .07) + bump((y - low) % 1.15, 1.15, .07); swirl = ease(np.sin(P[..., 0] * 17 + 2 * np.sin(y * 9)) * np.sin(y * 13), .25, .45); k = np.clip(k + .85 * swirl * (x < .7), 0, 1); return mix(a, g, k) * (1 - .22 * bump(x, .72, .03) - .15 * np.clip(waves(P, (.5,) * 3, 3), 0, 1))[..., None], .02 * k
        def hang(v): up = ease(v[:, 1], hip - .3, hip + 1.)[:, None]; k = (.40 * ease(hip - v[:, 1], .2, 4.))[:, None]; w = self.only("Hips", v) * (1 - k) + (self.only("LeftUpLeg", v) + self.only("RightUpLeg", v)) * k / 2; return w * (1 - up) + self.spine(v) * up
        self.add("Lamak", (v, f), None, hang, .75, paint=cloth, size=1024); parts = []
        for y in np.linspace(y0 - .7, low + .6, discs): k = np.abs(ys - y).argmin(); t = unit(A([0, ys[min(k + 2, 45)] - ys[max(k - 2, 0)], z[min(k + 2, 45)] - z[max(k - 2, 0)]])); o = unit(np.cross(X, t)); o = o if o[2] > 0 else -o; r = wide * .50; parts.append(lathe([(-.04, 0), (-.04, r), (.05, r), (.08, r * .82), (.05, r * .72), (.12, r * .45), (.17, 0)], A([0, y, z[k]]), onto(Y, o), 20)); parts += [lathe([(0, r * .17), (.06, r * .12), (.08, 0)], A([0, y, z[k]]) + onto(Y, o).apply([r * 1.12 * np.sin(q_), .0, r * 1.12 * np.cos(q_)]), onto(Y, o), 7) for q_ in np.arange(8) * tau / 8]
        self.add("Roset", parts, disc, hang, **SHINE); return z
    def spine(self, v):
        """Weights of what lies on the chest: the body's, without the arms."""
        w = self.near(v); keep = [self.J[n] for n in ("Hips", "Spine", "Spine1", "Spine2", "Neck")]; q = np.zeros_like(w); q[:, keep] = w[:, keep]; q[:, self.J["Spine2"]] += 1 - q.sum(1); return q

    def hair(self, n=330, front=80, rings=((.2, 30), (-1.4, 34), (-2.8, 34), (-4.2, 34)), r=.27, seed=5, wild=.10, gap=.95, fall_=1.7):
        """Long hair to `hair_to` of the way from ankle to hip, over head, back and shoulders, open in front."""
        g = np.random.default_rng(seed); L = []; low = self["Foot"][1] + self.hair_to * (self["Hips"][1] - self["Foot"][1]); N = self["Neck"]; T = self.hs
        def fall(p, way, k, wide=1.): l = max((p[1] - low) * g.uniform(.80, 1.08), 1.2) * k; m = int(np.clip(l / 1.05, 7, 15)); L.append(self.lock(p, way, l * 1.04, r * wide * g.uniform(.6, 1.35), fall_, .06, n=m, wave=wild, seed=len(L) + 40, flat=.36))
        for i in range(n):
            a = g.uniform(-np.pi, np.pi); el = np.arcsin(g.uniform(.05, 1.)); face = abs(a) < 1.05
            if face and el < 1.05 or abs(a) < 1.6 and el < .45: continue
            d = A([np.sin(a) * np.cos(el), np.sin(el), np.cos(a) * np.cos(el)]); p = self.push(self.H0[None] + (A([0, .50, 0]) + d * A([.62, .68, .74])) * T, .0)[0]; side = np.sign(d[0]) or 1; way = A([d[0] * 1.1 + .4 * side * (d[2] > -.2), .12 + .5 * d[1] * (d[1] > .7), min(d[2], .1) - .40]); fall(p - d * .1, way, g.uniform(.55, 1.))
        for i in range(front): s = 1 if i % 2 else -1; q = g.uniform(0, 1); p = self.on((s * (.66 + .05 * q), .70 - .75 * q, .18 - .25 * q)); fall(p, (s * .9, -.1, .55 * g.uniform(.2, 1)), g.uniform(.6, 1.))
        for dy, k in rings:
            y = N[1] + dy
            for th in np.linspace(-np.pi, np.pi, k, endpoint=False) + g.uniform(-.08, .08, k):
                d = A([np.sin(th), 0, np.cos(th)]); q = np.linspace(0, 5, 120); F_ = self.trunk(A([0, y, 0]) + d * q[:, None]); R = q[119 - (F_[::-1] < 0).argmax()]; p = A([0, y, 0]) + d * (R + .02)
                if abs(p[0]) < gap and p[2] > 0: continue
                fall(p, d * .7 + [0, -.4, 0], g.uniform(.75, 1.02), 1.15)
        hip = self["Hips"][1]
        def w(v): top = self.loose(v); k = ease(hip + .5 - v[:, 1], 0, 1.4)[:, None]; dn = (.45 * ease(hip - v[:, 1], .5, 4.5))[:, None]; s = ease(v[:, 0], -.7, .7)[:, None]; low_ = self.only("Hips", v) * (1 - dn) + (self.only("LeftUpLeg", v) * s + self.only("RightUpLeg", v) * (1 - s)) * dn; return top * (1 - k) + low_ * k
        tips = cKDTree(np.vstack([q[0] for q in L])); which = np.concatenate([np.full(len(q[0]), i) for i, q in enumerate(L)]); tone = g.normal(0, 1, len(L)); dark, light = hexa(self.locks["dark"]), hexa(self.locks["light"])
        def strand_paint(P, N): k = strands(P, np.broadcast_to(A([.0, -1., -.08]), P.shape), 2.2, .055); j = which[tips.query(P.reshape(-1, 3))[1]].reshape(P.shape[:-1]); return mix(np.broadcast_to(dark, P.shape), np.broadcast_to(light, P.shape), np.clip(.55 + .30 * k + .16 * tone[j] + .10 * ease(P[..., 1], low, self.H0[1]), 0, 1)), .012 * k
        self.add("Rambut", L, None, w, .78, paint=strand_paint, size=2048)
    def handcloth(self):
        """The white cloth of her power, held in the right fist."""
        c, ax, pn, fw = self.fist(); m, n = 26, 40; t = np.linspace(0, 1, m); a = np.linspace(0, tau, n, endpoint=False); R = np.interp(t, [0, .05, .12, .4, 1], [.55, .30, .24, .55, .95]); fold = 1 + .42 * np.sin(a * 5 + 1)[None] * ease(t, .1, .5)[:, None] + .16 * np.sin(a * 11)[None] * ease(t, .1, .5)[:, None]; l = np.interp(t, [0, 1], [-.75, 4.6]); hem = .55 * np.sin(a * 2 + .5)[None] * ease(t, .6, 1.)[:, None]; v = c + (R[:, None] * fold * np.cos(a))[..., None] * ax + (.42 * R[:, None] * fold * np.sin(a))[..., None] * pn + (l[:, None] + hem)[..., None] * fw
        self.add("Kain putih", self.loft(v), None, "RightHand", .9, paint=lambda P, N: (np.broadcast_to(hexa("ece8dd"), P.shape) * (1 - .10 * np.clip(waves(P, (.35,) * 3, 5), 0, 1))[..., None], .012 * waves(P, (.25,) * 3, 6)), size=512)
    def dress(self): pass
    def extras(self):
        def lick(P, N): x, y = P[..., 0] / self.hs, P[..., 1]; k = bump(np.abs(x), .045 + .02 * np.sin(y * 7), .016); return mix(np.broadcast_to(hexa("b81f16"), P.shape), np.broadcast_to(hexa("e8a93a"), P.shape), .8 * k), .01 * k
        y = lambda d: d; self.fierce(horn=0, tongue=((0, -.36, .55), (0, -.32, 1.04), (.01, -.62, 1.30), (.0, -1.10, 1.36), (.0, -1.62, 1.44)), lick=lick); self.nails(.30, (.36, .28, .18), hand=3.4, rough=.35); self.dress(); self.handcloth()


class RangdaCalonarang(Rangda):
    name = "rangda-calonarang"; stance = dict(hunch=12, head=3, arms=20, knees=10, spread=4)
    def dress(self):
        k = self["Leg"][1]; red = lambda P, th, dn: (mix(mix(np.broadcast_to(hexa("7c1a18"), P.shape), hexa("c08a2c"), .85 * ease(np.sin(th * 24) * np.sin(P[..., 1] * 5.), .5, .7)), hexa("c99a34"), ease(dn, .90, .92)) * (1 - .15 * ease(dn, .5, 1))[..., None], .01 * waves(P, (.6,) * 3, 3)); self.cloth(lambda th: 0 * th + k - .9, red, flare=.35, folds=.10); self.crown(); self.lamak(k - 1.3); self.hair()


class RangdaPura(Rangda):
    name = "rangda-pura"; stance = dict(hunch=22, head=2, arms=26, knees=26, spread=11); mask = ("b02218", "6e0f0c", "d4553a"); accent = "3a0806"; lids = "8e1a14"; locks = dict(dark="4b4238", light="d2c6ae"); sleeves = staticmethod(poleng); hair_to = .30
    def dress(self):
        k = self["Leg"][1]; self.cloth(self.ragged(k + .1, k + 1.2, 6), lambda P, th, dn: (poleng(th * 26 / np.pi, P[..., 1] * 2.1) * (1 - .12 * dn)[..., None], .008 * waves(P, (.6,) * 3, 3)), flare=.40, folds=.12); y1 = self["Hips"][1] + .45 * self.r["hip"][1]; self.belt(y1 - .1, .17, (.32, .02, .02), 3, knot=False, mat="Selendang"); self.crown(); self.lamak(k - 1.6, .80, 6, (.62, .62, .60)); self.hair(rings=((.2, 28), (-1.4, 30), (-2.8, 26)), wild=.16, fall_=1.5, gap=1.25)
        petals, tufts = [], []; g = np.random.default_rng(3)
        for s in (1, -1):
            c = self.on((s * .74, .52, .28)); o = unit(A([s * .75, .1, .66])); u = unit(np.cross(o, Y)); w = np.cross(u, o)
            for ring, (n_, l, up) in enumerate(((8, .24, .35), (6, .16, .9))): petals += [leaf(c, u * np.cos(q) + w * np.sin(q) + o * up, o, l * self.hs, .085 * self.hs, .15, 7) for q in np.arange(n_) * tau / n_ + ring * .3]
            E, W = self["ForeArm"] * [s, 1, 1], self["Hand"] * [s, 1, 1]; ax = unit(W - E); p, q = unit(np.cross(ax, Y)), unit(np.cross(ax, np.cross(ax, Y)))
            for j in range(70): a = g.uniform(0, tau); t = g.uniform(.74, .92); r_ = p * np.cos(a) + q * np.sin(a); b = E + (W - E) * t + r_ * self.r["arm"][4] * .95; tufts.append(tube(b + (r_ * .5 + ax * g.uniform(-.1, .7)) * np.linspace(0, 1, 5)[:, None] * g.uniform(.5, .85), .085 * A([.8, 1, .8, .5, .05]), 5))
        self.add("Bunga", petals, (.55, .03, .04), "Head", .7); self.add("Bulu manset", tufts, (.80, .74, .60), self.near, .9)


class RangdaMurka(Rangda):
    name = "rangda-murka"; stance = dict(hunch=24, head=1, arms=24, knees=18, spread=8); mask = ("7a1710", "42090a", "a53a22"); accent = "1f0505"; lids = "5a100c"; locks = dict(dark="55555a", light="d8d8da"); bare = True; skins = ("7d5f4e", "4a372e", "967764"); tops = "4c1a16"; hair_to = .42; tusk = 1
    def dress(self):
        k = self["Leg"][1]; y1 = self["Hips"][1] + .45 * self.r["hip"][1]; self.cloth(self.ragged(k - 2.0, k + 1.4, 15), worn("35302f", "17130f"), flare=.75, folds=.20); v = self.wrap; self.cloth(self.ragged(k + 1.3, k + 2.3, 4), lambda P, th, dn: (poleng(th * 26 / np.pi, P[..., 1] * 2.1) * (1 - .12 * dn)[..., None], .008 * waves(P, (.6,) * 3, 3)), y1=y1 + .06, gap=.50, flare=.85, folds=.18, mat="Poleng"); self.belt(y1 - .1, .20, (.24, .025, .02), 2, knot=False, mat="Selendang"); self.crown(((.0, 1.25, 9), (.34, 1., 7)), horns=.85); self.lamak(k - .6, .66, 5); self.hair(290, 60, ((.2, 26), (-1.4, 26)), wild=.26, gap=1.4, fall_=1.3)
        S, E, W, K, F = (self[n] for n in ("Arm", "ForeArm", "Hand", "Leg", "Foot")); parts = []
        for s in (1, -1):
            q = A([s, 1, 1])
            for a, b, t0, t1, t in ((S, E, .52, .66, .10), (E, W, .72, .80, .09), (E, W, .84, .92, .09), (K, F, .78, .84, .08), (K, F, .88, .94, .08)): parts.append(self.cuff(a * q, b * q, t0, t1, t))
            o = unit(A([s, .15, .35])); parts += [leaf((S + (E - S) * .58) * q + o * (self.r["arm"][1] + .08) + [0, 0, x], (0, 1, x), o, h, .20, .12) for x, h in ((0, 1.0), (-.28, .7), (.28, .7))]
        self.add("Gelang", parts, GOLD_, self.near, **SHINE)


ALL = {k.name: k for k in (RangdaCalonarang, RangdaPura, RangdaMurka)}
if __name__ == "__main__": main(ALL)
