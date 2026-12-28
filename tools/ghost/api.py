"""Banaspati, the fire demon: a floating head, a lava beast on four legs, a giant. python3 api.py out-folder [name...] [--no-anim]"""
from raksasa import *
from kaki4 import Beast, Dog
import gerak
from tailor import normals
from PIL import Image

GOLD, EMBER, RED = (hexa(c) for c in ("ffd75a", "ff7a14", "c81e06"))


def cracks(P, size, wide, seed=5):
    """Molten lines between plates of rock: 1 in the crack, 0 on the plate."""
    lo, hi = P.reshape(-1, 3).min(0) - size, P.reshape(-1, 3).max(0) + size; n = np.ceil((hi - lo) / size).astype(int); g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1).reshape(-1, 3); c = lo + (g + np.random.default_rng(seed).uniform(0, 1, g.shape)) * size
    q = P + .16 * size * np.stack([waves(P / size, (.8,) * 3, seed + i) for i in range(3)], -1); d, _ = cKDTree(c).query(q.reshape(-1, 3), 2, workers=-1); return (1 - ease(d[:, 1] - d[:, 0], .2 * wide * size, wide * size)).reshape(P.shape[:-1])


def flame(root, way, l, r, drift=(0, 1, 0), seed=0, n=11, segs=6, flat=.42, pull=.30, wave=.30):
    """A tongue of fire: leaves along `way`, bends off along `drift` and flickers. Returns points, faces and how far along each point is."""
    g = np.random.default_rng(seed); d, w = unit(A(way, float)), A(drift, float); a = unit(g.normal(0, 1, 3)); ph = g.uniform(0, 6); p = [A(root, float)]
    for i in range(1, n): d = unit(d + pull * w + wave * a * np.sin(ph + i * 1.25)); p.append(p[-1] + d * l / (n - 1))
    c = A(p); o = np.tile(unit(np.cross(unit(c[-1] - c[0]), a) + 1e-6), (n, 1)); t = np.linspace(0, 1, n); v, f = tube(c, r * np.interp(t, [0, .12, .35, .65, 1], [.55, .95, 1., .52, .015]), segs, flat=flat, out=o); return v, f, np.r_[np.repeat(t, segs), [0, 1][: len(v) - n * segs]]


def burn(g, world, flames, weigh, name="Api"):
    """All tongues as one part, from white-hot at the root to dark red at the tip."""
    v, f = join(*[(a, b) for a, b, _ in flames]); t = np.concatenate([c for *_, c in flames]); x = np.linspace(0, 1, 64)[:, None]; ramp = np.stack([np.interp(x[:, 0], [0, .16, .42, .72, 1.], [k[i] for k in (hexa("ffe98a"), hexa("ffc02c"), hexa("ff7a10"), hexa("e03206"), hexa("8c1204"))]) for i in range(3)], -1); im = Image.fromarray((np.broadcast_to(ramp[None], (8, 64, 3)) * 255).astype(np.uint8)); tex = g.texture(im, quality=95)
    m = g.material(name, tex, rough=1., double=True); g.g["materials"][m].update(emissiveTexture=tex, emissiveFactor=[.95, .95, .95]); g.mesh(name, world(v), np.stack([.01 + .98 * t, 0 * t + .5], 1), [(tuple(q), tuple(q)) for q in f.tolist()], weigh(v), m, normals(v, f))


class Setan(Buto):
    """The face they share: horns, tusks, a lolling tongue and eyes like coals."""
    skins = ("b8330f", "5e1206", "ee7a22"); lids = "7a1c08"; white = "ffd24a"; iris = ("ffe780", "ffb41e"); pupil = 0; glow = (1., .86, .42); lid_at = .58; lid_tilt = 22; grip = None; gloss = .8; box = (1.75, 1.6, 1.15, 1.5)
    skull = [("b", (0, .52, -.02), (.68, .66, .74), 0), ("b", (0, .02, .26), (.62, .50, .56), .2), ("b", (.42, .16, .48), (.25, .19, .25), .1), ("r", [(0, .52, .78), (.24, .64, .80), (.54, .74, .50)], (.12, .16, .11), .09), ("r", [(0, .50, .74), (0, .24, .98)], (.12, .19), .08), ("b", (.20, .18, .90), (.14, .11, .14), .06), ("b", (0, -.12, .60), (.52, .34, .36), .12), ("b", (0, -.50, .58), (.34, .16, .26), .12), ("r", [(.54, -.12, .1), (.38, -.46, .46)], (.19, .16), .16)]
    hollows = [("b", (0, -.21, .92), (.43, .205, .42), .03), ("b", (.12, .115, 1.0), (.045, .04, .06), .025)]; mouth = (0, -.21, .72, .43); lip = staticmethod(lambda x: -.21 + .05 * np.clip(x / .43, 0, 1) ** 2); eye = ((.255, .405, .775), .135, (.14, -.06, 1.), .7); ear = ((.62, .34, .02), (.80, .62, -.30), (.30, .05, .95), .92, .24)
    def heat(self, P): return .30
    def paint(self, c):
        a, d, l = (hexa(s) for s in self.skins); P = c["P"]; o = np.broadcast_to(a, P.shape); k = np.clip(.35 + .45 * c["broad"] + .3 * c["mid"], 0, 1); a = mix(o, np.broadcast_to(d, o.shape), .60 * k); a = mix(a, l, np.clip(.30 * c["N"][..., 1] + .25 * c["fine"] - .05, 0, .5)); return a * (1 + .06 * c["fine"])[..., None], .015 * c["mid"]
    def features(self, a, c):
        u = c["u"]; x, y, z = np.moveaxis(u, -1, 0); d = hexa(self.skins[1]); m = ease(-ball(u, (0, -.21, .86), (.52, .29, .46)), -.02, .05) * (z > .5); a = mix(a, d * .8, .55 * m); w = (bump(y, .80 - .10 * x, .025) + bump(y, .90 - .08 * x, .025) + .9 * bump(x, .06, .02) * bump(y, .62, .10)) * ease(z, .4, .6) * (x < .45); f = bump(x - .34 - .35 * (.15 - y), 0, .025) * (y < .16) * (y > -.40) * ease(z, .5, .65)
        a = mix(a, hexa("ffb52e"), .75 * bump(y, .60 + .30 * x + .05 * np.sin(x * 30), .05) * ease(z, .45, .6) * ease(x, .05, .12)); return a * (1 - .45 * np.clip(w + f, 0, 1))[..., None], -.05 * (w + f)
    def light(self, P, N, a): return a * self.heat(P)
    def coat(self, P, N): a, h = super().coat(P, N); return a, h, self.light(P, N, a)
    def face_coat(self, P, N): a, h = super().face_coat(P, N); return a, h, self.light(P, N, a)
    def fierce(self, w="Head", jaw="Jaw", horn=.95, tongue=((0, -.36, .55), (0, -.32, 1.02), (.03, -.52, 1.24), (.07, -.86, 1.20)), lick=None):
        up, lo, hs = [], [], self.hs
        for x in np.linspace(-.31, .31, 9): z = .98 - 1.15 * x * x; up.append(cone(self.on((x, -.055 + .25 * x * x, z - .03)), (0, -1, .04), .10 * hs, .040 * hs, blunt=.2, segs=7, n=6)); lo.append(cone(self.on((x * .96, -.375 + .25 * x * x, z - .10)), (0, 1, .05), .085 * hs, .036 * hs, blunt=.2, segs=7, n=6))
        for s in (1, -1): up += [cone(self.on((s * .27, -.045, .92)), (s * .10, -1, .12), .30 * hs, .062 * hs, (0, 0, -.1)), cone(self.on((s * .36, -.03, .80)), (s * .35, -1, .1), .22 * hs, .05 * hs)]; lo.append(cone(self.on((s * .33, -.36, .82)), (s * .42, 1, .42), .46 * hs, .078 * hs, (s * .10, .10, -.22), 11, 11))
        c = (.86, .76, .50); self.add("Teeth", up, c, w, .4); self.add("Teeth", lo, c, jaw, .4)
        if horn: H = [cone(self.on((s * .36, .90, .42)), (s * .75, .62, .35), horn * hs, .165 * hs, (-s * .30, .62, .10), 12, 16) for s in (1, -1)]; b = self.on((0, .9, .42)); self.add("Tanduk", H, None, w, .5, paint=lambda P, N: (lambda t: (mix(np.broadcast_to(hexa("7a3410"), P.shape), np.broadcast_to(hexa("f0c25a"), P.shape), ease(t, .05, .55)) * (1 - .22 * (np.sin(t * 46) > .55))[..., None], -.03 * (np.sin(t * 46) > .55)))(np.linalg.norm(mirror(P) - self.on((.36, .90, .42)), axis=-1) / (horn * hs * 1.15)), size=256)
        t = np.linspace(0, 1, 16); c = A([self.on(q) for q in CubicSpline(np.r_[0, np.linspace(.4, 1, len(tongue) - 1)], A(tongue))(t)]); self.add("Lidah", [tube(c, .15 * hs * np.interp(t, [0, .6, .9, 1], [1, .95, .55, .04]), 10, flat=.34, out=np.cross(np.gradient(c, axis=0), X))], None, jaw, .35, paint=lick or (lambda P, N: (np.broadcast_to(hexa("c42414"), P.shape) * (1 - .4 * bump(P[..., 0], .0, .025 * hs))[..., None], 0 * P[..., 0])), size=256)

    def mane_of_fire(self, n, l, r, drift, seed=5, beard=16, back=.6, cheeks=True):
        """Tongues of fire all round the face, over the crown and down the nape."""
        g = np.random.default_rng(seed); L = []; hs = self.hs; dr = A(drift, float)
        for i in range(n):
            a = g.uniform(-1, 1) * np.pi; el = np.arcsin(g.uniform(-.55, 1.)); d = A([np.sin(a) * np.cos(el), np.sin(el), np.cos(a) * np.cos(el)])
            if d[2] > .30 and el < 1.0 or abs(d[0]) > .5 and d[2] > .12 and el < .55: continue
            p = self.on(A([0, .42, 0]) + d * A([.60, .72, .70])); L.append(flame(p, d + .35 * unit(dr), g.uniform(*l) * hs * (.75 + .5 * max(d[1], 0)), r * hs * g.uniform(.7, 1.25), dr, i))
        for s in (1, -1) if cheeks else ():
            for k in range(9): q = k / 8; L.append(flame(self.on((s * (.66 - .20 * q), .55 - 1.0 * q, .22 + .20 * q)), (s, -.1 - .5 * q, .15), g.uniform(*l) * hs * .55, r * hs * .75, dr, 300 + k + 20 * s))
        for i in range(beard): x = g.uniform(-.40, .40); L.append(flame(self.on((x, -.58 + .25 * abs(x), .66 - .3 * abs(x))), (x * .8, -1.2, .35), g.uniform(.35, .75) * hs * (1.1 - abs(x)), r * hs * .7, dr * .35 + A([0, -.5, .1]), 600 + i))
        for i in range(12): x = g.uniform(-.42, .42); L.append(flame(self.on((x, 1.0 - .4 * x * x, .50)), (x * .6, 1, .1), g.uniform(*l) * hs * .75, r * hs * .8, dr, 800 + i))
        return L


class KepalaApi(Setan):
    """The head alone, flying, with its fire streaming behind."""
    name = "banaspati-kepala"; hs = 4.6; head_step = .09; gloss = .75; r = {**Buto.r, "rib": (2.4, 2., 2.)}; skin_px = 1536
    def heat(self, P): return .42
    def prepare(self):
        H = A([0, 11.6, 0.]); self.names = ["Hips", "Neck", "Head", "Jaw", "Mane0", "Mane1", "Mane2"]; self.parent = [-1, 0, 1, 2, 2, 4, 5]; self.J = {n: i for i, n in enumerate(self.names)}; self.H0 = H; u = lambda *p: H + A(p, float) * self.hs
        self.heads = A([H, H, H, u(0, *self.hinge), u(0, .5, -.55), u(0, .85, -1.25), u(0, 1.2, -1.95)]); self.at = dict(zip(self.names, self.heads)); self.tips, self.toe_tips = [], []
    def __getitem__(self, n): return self.at[n]
    def head(self, p): return self.face_field((mirror(p) - self.H0) / self.hs) * self.hs
    def skin(self, v, f=None, rounds=8): return self.only("Head", v)
    def streaming(self, v):
        u = (v - self.H0) / self.hs; s = np.clip((-.45 - u[:, 2]) / .70 + .25 * np.clip(u[:, 1] - 1., 0, 2), 0, 3); w = np.zeros((len(v), len(self.names))); i = np.minimum(s.astype(int), 2); k = s - i
        for j, n in enumerate(("Head", "Mane0", "Mane1", "Mane2")): w[:, self.J[n]] = np.clip(1 - np.abs(s - j), 0, 1)
        return w / w.sum(1, keepdims=True)
    def build(self, path, anim=True):
        self.prepare(); g = self.g = GLB(); world = self.world = lambda p: p * .1; g.skeleton(self.names, self.parent, world(self.heads)); self.face(); self.fierce(horn=.85); L = self.mane_of_fire(230, (.55, 1.5), .17, (0, .40, -.85), beard=26); burn(g, world, L, self.streaming)
        if anim: self.fly()
        self.finish(path)
    def fly(self):
        J, H = self.J, self.heads[0] * .1; FPS = 30; e = lambda *a: Rot.from_euler("xyz", a, degrees=True).as_quat()
        def clip(name, T, f, **x):
            t = np.arange(round(T * FPS) + 1) / FPS; q = np.tile([0., 0, 0, 1], (len(t), len(self.names), 1)); r = np.zeros((len(t), 3))
            for i, s in enumerate(t):
                p, lean, yaw, roll, jaw, wave = f(s, s / T * tau); r[i] = H + p; q[i, J["Head"]] = e(lean, yaw, roll); q[i, J["Jaw"]] = e(jaw, 0, 0)
                for k in range(3): q[i, J[f"Mane{k}"]] = e(wave * np.sin(3 * s / T * tau - 1.1 * k), .8 * wave * np.sin(2 * s / T * tau - .9 * k), 0)
            self.g.animation(name, t, q, r, x)
        up = lambda a, b=2: A([0, a * np.sin(b), 0]); hump = lambda s: .5 - .5 * np.cos(s)
        clip("Idle", 4., lambda t, a: (up(.05, a) + [.02 * np.sin(a), 0, 0], 2 * np.sin(a + 1), 7 * np.sin(a), 2.5 * np.sin(a + .7), 5 + 4 * np.sin(2 * a), 9), loop=True)
        clip("Walk", 2., lambda t, a: (up(.05, 2 * a), 9 + 2 * np.sin(2 * a), 3 * np.sin(a), 4 * np.sin(a), 6 + 4 * np.sin(2 * a), 11), loop=True, speed=1.4, own=True); clip("Run", 1.2, lambda t, a: (up(.06, 2 * a), 20 + 2 * np.sin(2 * a), 2 * np.sin(a), 6 * np.sin(a), 14 + 4 * np.sin(2 * a), 14), loop=True, speed=4.2, own=True)
        clip("Punch", .9, lambda t, a: (A([0, .06 * np.sin(a), .55 * hump(a) ** 1.5 - .10 * np.sin(a)]), -10 * np.sin(a), 0, 0, 24 * np.sin(np.clip(t / .5, 0, 1) * np.pi) ** 1.5, 12), hit=.42); clip("HitReact", .6, lambda t, a: (A([0, .04, -.24]) * hump(a), -24 * hump(a), 14 * np.sin(a), 8 * np.sin(a), 16 * hump(a), 14))


class RaksasaApi(Setan):
    """The giant on two legs."""
    name = "banaspati-raksasa"; stance = dict(hunch=26, head=4, arms=17, knees=20, spread=7); slow = 1.1
    def light(self, P, N, a):
        u = self.r["rib"][0]; far = np.minimum(np.linalg.norm(mirror(P) - self["Hand"], axis=-1), np.linalg.norm(mirror(P) - self["Foot"], axis=-1)); k = cracks(P, .42 * u, .10) * ease(waves(P / u, (.8,) * 3, 61), -.35, .5) * ease(np.linalg.norm((mirror(P) - self.H0) / self.hs - [0, .2, .3], axis=-1), 1.0, 1.4); return a * (.26 + .30 * (1 - ease(far, .4 * u, 1.5 * u)))[..., None] + EMBER * (.95 * k)[..., None]
    def paint(self, c):
        a, h = super().paint(c); k, h2 = self.muscle(c); return a * (1 - .45 * k)[..., None], h + h2
    def extras(self):
        y = self["Leg"][1]; self.fierce(); y1 = self.cloth(self.ragged(y - .2, y + 2.4, 21, (y - 1.6, .34), 1.2), worn("6a5138", "2c1c10"), folds=.24); self.belt(y1 - .1, .26, (.12, .075, .04), 2, tail=2.2); self.nails(.62, (.10, .035, .015)); g = np.random.default_rng(7); L = self.mane_of_fire(170, (.75, 1.55), .16, (0, 1., -.22), beard=30); W = [self.loose(np.vstack([q[0] for q in L]))]
        m = trimesh.Trimesh(self.v, self.bf, process=False); q = mirror(self.v); S, E, H, Kn, F = (self[n] for n in ("Arm", "ForeArm", "Hand", "Leg", "Foot")); o = m.vertex_normals
        def seg(a, b): t = np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(q - a - t[:, None] * (b - a), axis=1), t
        d1, t1 = seg(E, H); d2, t2 = seg(Kn, F); arm = (d1 < 2.4) * ease(t1, .05, .4) * (t1 < .98) * (.35 + ease(np.abs(o[:, 0]) - .5 * o[:, 2], 0, .7)); leg = .55 * (d2 < 2.6) * ease(t2, .2, .5) * (t2 < .95) * (o[:, 2] < .4); sh = 1.1 * (np.linalg.norm(q - S - [0, .6, 0], axis=1) < 2.2) * ease(o[:, 1], .3, .8); back = .8 * ease(-o[:, 2], .3, .8) * (np.abs(self.v[:, 0]) < 2.2) * ease(self.v[:, 1], self["Spine1"][1], self["Neck"][1]); p = arm + leg + sh + back; area = np.bincount(self.bf.ravel(), np.repeat(m.area_faces, 3)); p = p * area; pick = g.choice(len(p), 300, False, p / p.sum()); B = [flame(self.v[i] - o[i] * .12, o[i] * .8 + [0, .9, -.2], g.uniform(1.3, 3.0), g.uniform(.26, .46), (0, 1., -.18), 2000 + int(i)) for i in pick]
        W += [np.repeat(self.w[i][None], len(b[0]), 0) for i, b in zip(pick, B)]; burn(self.g, self.world, L + B, lambda v: np.vstack(W))


class SetanKaki(Setan):
    """The same face on the beast, whose skin is made in coarser steps: thin ears would come out in crumbs."""
    def ears(self, u): return super().ears(u) - .05
    def red(self, u): return ease(-np.minimum(self.melt(u, self.skull), self.ears(u) + .05), -.30, -.06)


class MakhlukApi(Dog):
    """On four legs: cooled rock over molten rock, with the demon's head."""
    name = "banaspati-merangkak"; scale = 1.9; back = 5.; width = 2.1; tris = 40000; step = .062; foot_r = .46; foot_out = (.18, .20); foot_k = .14; join = .3; tail_k = .2; gloss = .85; iris = ("ffe780", "ffb41e"); lid = "5a1406"; rim = 1.2; streak = .0; relief = .3; arm_top = (3.3, 4.5); leg_top = (3.6, 4.8); head_from = (.50, .95); kindred = dict(speed=(.95, .74), run=(3.4, .46)); graze = (24, 40, -14); at = A([0, 4.95, 3.15]); big = 1.28
    demon = SetanKaki(); hs = 1.; ear = [((0, 5.3, 3.0), (0, 0, 1.)), ((.01, 5.35, 3.0), (0, 0, 1.)), ((.02, 5.4, 3.0), (0, 0, 1.))]; ear_wide = .02; ear_cup = .005; ear_colour = ("5e1206", "5e1206"); eye_r = .135 * 1.28; eye = tuple(at + A([.255, .405, .775]) * 1.28); gaze = (.14, -.06, 1.); nose = (0, 5.2, 4.4); crown = (0, 6.5, 3.2); mouth = ((.45, 4.70, 3.75), (0, 4.66, 4.25)); lip = staticmethod(lambda z: 4.68 + 0 * z)
    joints = dict(Hips=(0, 3.95, -2.2), Spine=(0, 4.35, -.6), Chest=(0, 4.45, 1.0), Neck=(0, 4.6, 2.0), Head=(0, 4.95, 2.85), Arm=(1.02, 3.75, 1.75), Fore=(1.18, 2.35, 1.35), Hand=(1.10, .58, 1.80), Thigh=(.85, 3.7, -2.3), Shin=(1.02, 2.45, -1.65), Hock=(.92, 1.35, -2.9), Toe=(.90, .42, -2.70))
    thick = dict(Hips=1.35, Spine=1.6, Chest=1.8, Neck=1.2, Head=1.3, Arm=.85, Fore=.58, Hand=.5, Thigh=.9, Shin=.6, Hock=.42, Toe=.46)
    trunk = [("b", (0, 3.70, 1.35), (1.42, 1.42, 1.45), 0), ("b", (0, 3.85, .0), (1.15, 1.08, 1.7), .5), ("b", (0, 3.85, -1.5), (.98, .92, 1.4), .5), ("b", (0, 3.75, -2.35), (1.05, 1.0, .95), .4), ("r", [(0, 4.75, 1.7), (0, 4.65, 0), (0, 4.30, -2.2)], (.62, .52, .50), .4), ("r", [(0, 4.3, 1.8), (0, 4.8, 2.4), (0, 5.1, 3.0)], (1.25, 1.05, .85), .4), ("b", (.75, 4.35, 1.45), (.75, .75, .85), .3)]
    legs = [("b", (.98, 3.45, 1.70), (.60, 1.10, .82), .3), ("r", [(1.08, 3.0, 1.55), (1.18, 2.35, 1.40), (1.14, 1.5, 1.62), (1.10, .85, 1.80), (1.10, .48, 1.88)], (.66, .52, .42, .36, .40), .2), ("b", (.86, 3.25, -2.15), (.60, 1.05, .92), .3), ("r", [(1.0, 2.8, -1.85), (1.02, 2.2, -2.05), (.94, 1.45, -2.75), (.90, .9, -2.72), (.90, .48, -2.60)], (.62, .48, .32, .30, .36), .2)]
    tail_path = [(0, 4.25, -3.05), (0, 4.10, -3.75), (0, 4.20, -4.45), (0, 4.75, -5.0), (0, 5.45, -5.15), (0, 6.05, -4.95), (0, 6.5, -4.6)]; tail_r = (.34, .27, .24, .22, .20, .16, .08); sit_tail = dict(Tail0=22, Tail1=6)
    def head(self, q): return self.demon.face_field((q - self.at) / self.big) * self.big
    def paint(self, c):
        P = c["P"]; u = (mirror(P) - self.at) / self.big; o = np.broadcast_to(hexa("3a1c18"), P.shape); a = mix(o, np.broadcast_to(hexa("170b0c"), P.shape), np.clip(.4 + .5 * c["broad"] + .3 * c["fine"], 0, 1)); s, on = c["tail"]; low = np.maximum(1 - ease(c["y"] + .25 * c["broad"], .9, 2.3), on * ease(s, .3, .8)); self.low = low; a = mix(a, np.broadcast_to(hexa("b83a10"), P.shape), .85 * low)
        hd = self.demon.red(u); f = dict(P=P, N=c["N"], q=mirror(P), broad=c["broad"], mid=c["fine"], fine=c["fine"], u=u); b, _ = self.demon.paint(f); b, _ = self.demon.features(b, f); return mix(a, b, hd)
    def coat(self, P, N):
        a, h = super().coat(P, N); u = (mirror(P) - self.at) / self.big; hd = self.demon.red(u); k = cracks(P, .78, .13) * (1 - hd) * (.45 + .55 * ease(waves(P, (.6,) * 3, 71), -.6, .4)); e = self.demon.inside(u); a = mix(a, mix(np.broadcast_to(hexa("2a0604"), P.shape), np.broadcast_to(hexa("9a2210"), P.shape), ease(u[..., 2], .45, .85)), e); return mix(a, EMBER, k), h - .05 * k, a * (.10 + .34 * np.maximum(self.low, hd))[..., None] + mix(np.broadcast_to(EMBER, P.shape), np.broadcast_to(GOLD, P.shape), k ** 2) * k[..., None]
    def face(self, a, c): return a, 0 * c["x"]
    def eyes(self, P, N): self.demon.hs, self.demon.H0 = self.big, self.at; c, h = self.demon.eyes(P, N); return c, h, c * .8
    def hoof(self, P, c): return hexa("1a0c0a"), 0 * c["y"]
    def extras(self):
        d = self.demon; d.hs, d.H0, d.g, d.world, d.J, d.names = self.big, self.at, self.g, self.world, {**self.J, "Jaw": self.J["Head"]}, self.names; d.fierce(jaw="Head", horn=.80); g = np.random.default_rng(3); r = lambda *a: g.uniform(*a); L, W = [], []; one = lambda n: np.eye(len(self.names))[self.J[n]]
        M = d.mane_of_fire(150, (.8, 1.55), .17, (0, .75, -.62), beard=20); L += M; W.append(np.tile(one("Head"), (sum(len(q[0]) for q in M), 1))); m = trimesh.Trimesh(self.v, process=False)
        def at_(p, way, l, w_, drift=(0, .9, -.4)): p = self.onto(A(p, float)[None], -.05)[0]; q = flame(p, way, l, w_, drift, len(L)); L.append(q); W.append(np.repeat(self.near(p[None]), len(q[0]), 0))
        for i in range(70): z = r(-2.6, 2.3); x = r(-.42, .42) * (1 if z < 1 else 1.7); at_((x, 5.6, z), (x, 1, -.35), r(.7, 1.4) * (1.35 if z > .8 else .9), r(.15, .25))
        for s in (1, -1):
            for n, (jx, jz), hi, m_ in (("Hand", (1.12, 1.75), 2.0, 26), ("Toe", (.92, -2.75), 1.7, 20)):
                for i in range(m_): a = r(0, tau); y = r(.5, hi); at_((s * jx + .7 * np.sin(a), y, jz + .7 * np.cos(a)), (np.sin(a), .8, np.cos(a) - .3), r(.45, 1.0), r(.12, .20))
        for i in range(46): k = int(np.clip(r(14, 31), 0, 30)); a = r(0, tau); p = self.tail[k]; q = flame(p, (np.sin(a) * .8, .7, np.cos(a) * .8), r(.6, 1.5) * (.7 + .5 * k / 30), r(.13, .24), (0, 1., -.1), 900 + i); L.append(q); W.append(np.repeat(self.near(p[None]), len(q[0]), 0))
        burn(self.g, self.world, L, lambda v: np.vstack(W)); K, KW = [], []
        for s, t in ((1, "L"), (-1, "R")):
            for n in ("Hand", "Toe"):
                j = A(self.joints[n], float); z = j[2] + self.foot_out[n == "Toe"]
                for k in (-.68, -.24, .24, .68): q = cone((s * (j[0] + k * self.foot_r), .40 * self.foot_r, z + (1.35 - .22 * (abs(k) > .5)) * self.foot_r), (s * k * .3, -.05, 1), .46, .115, (0, -.45, 0), 8, 7); K.append(q); KW.append(np.tile(one(n + t), (len(q[0]), 1)))
        v, f = join(*K); self.add("Kuku", (v, f), (.72, .42, .12), .4, w=lambda _: np.vstack(KW))


ALL = {k.name: k for k in (KepalaApi, MakhlukApi, RaksasaApi)}
if __name__ == "__main__": main(ALL)
