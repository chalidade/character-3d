"""The giants: three buto ijo and three genderuwo. python3 raksasa.py out-folder [name...] [--no-anim]"""
from makhluk import *


def bark(P, along):
    k = hairs(P, np.broadcast_to(along, P.shape), 3.2, .11); return mix(np.broadcast_to(hexa("4a3220"), P.shape), np.broadcast_to(hexa("8a6440"), P.shape), np.clip(.45 + .45 * k, 0, 1)), .03 * k


class Buto(Makhluk):
    size = dict(leg=.93, foot=1.7, torso=1.62, wide=1.95, hip=1.75, arm=1.72, hand=2.05, neck=1.6, slope=.9); hs = 2.55; toes = 5; skins = ("4c6a2b", "304a1b", "72893f"); lids = "41591f"; white = "dccb8c"; claws = True; stance = dict(hunch=22, head=3, arms=13, knees=14, spread=5); slow = 1.18; follow = -.75; grip = .42; step = .085; head_step = .055
    r = dict(abs=.42, rib=(3.55, 3.3, 2.55), belly=(3.15, 2.7, 2.55), belly_z=.10, hip=(2.75, 1.9, 2.15), neck=1.75, trap=1.55, pec=1.08, delt=1.95, arm=(1.45, 1.55, 1.10, 1.42, .98), leg=(1.85, 1.30, 1.55, .98), foot=.98, foot_wide=1.25, palm=.62, finger=.40)
    skull = [("b", (0, .52, -.02), (.66, .66, .74), 0), ("b", (0, .02, .26), (.60, .46, .56), .20), ("b", (.40, .20, .46), (.24, .20, .24), .10), ("r", [(0, .50, .72), (.26, .60, .70), (.54, .56, .44)], (.13, .15, .10), .09), ("r", [(0, .46, .72), (0, .22, .96)], (.10, .17), .08), ("b", (.17, .17, .88), (.12, .10, .13), .06), ("b", (0, -.10, .60), (.44, .24, .34), .12), ("b", (0, -.36, .58), (.28, .16, .24), .12), ("r", [(.52, -.12, .10), (.34, -.32, .48)], (.18, .15), .16)]
    hollows = [("b", (0, -.12, .92), (.36, .115, .30), .03), ("b", (.11, .115, .97), (.040, .035, .06), .025)]; mouth = (0, -.12, .80, .36); eye = ((.235, .40, .735), .108, (.12, -.14, 1.), .60); ear = ((.62, .34, .02), (.86, .48, -.34), (.30, .05, .95), .98, .25); lip = staticmethod(lambda x: -.12 - .02 * np.cos(np.clip(x / .36, 0, 1) * np.pi)); iris = ("e8b01c", "a02a08"); pupil = .36; lid_at = .50; lid_tilt = 20; hinge = (.10, .18); jaw_deep = .55; box = (1.75, 1.5, 1.05, 1.45)

    def paint(self, c):
        a, d, l = (hexa(s) for s in self.skins); y, z, N, q = c["y"], c["z"], c["N"], c["q"]; o = np.broadcast_to(a, c["P"].shape); k = np.clip(.35 + .45 * c["broad"] + .30 * c["mid"], 0, 1); a = mix(o, np.broadcast_to(d, o.shape), .55 * k); front = ease(N[..., 2], .1, .8) * ease(y, self["Hips"][1], self["Spine1"][1]) * (1 - ease(y, self["Neck"][1] - .5, self["Neck"][1] + .5)) * (1 - ease(c["x"], .8 * c["unit"], 1.1 * c["unit"])); a = mix(a, l, .40 * front * (.7 + .3 * c["mid"])); t, h = self.muscle(c); a = a * (1 - .13 * t)[..., None]
        v = np.clip(waves(c["P"] / c["unit"], (1.6,) * 3, 31, sharp=9), 0, 1) * ease(c["x"], .9 * c["unit"], 1.2 * c["unit"]); a = mix(a, d * .85, .35 * v); spots = ease(waves(c["P"] / c["unit"], (14.,) * 3, 33, 20), .55, .95); a = a * (1 - .06 * spots + .03 * c["fine"])[..., None]; return a, .05 * v + h + .004 * c["fine"] - .006 * spots
    def muscle(self, c):
        """Lines between the muscles of the belly and chest, for colour and relief."""
        u = c["unit"]; x, y, f = c["x"] / u, c["y"], ease(c["N"][..., 2], .15, .6); s1, s2, hp = self["Spine1"][1], self["Spine2"][1], self["Hips"][1]; low = s2 - .42 * self.r["rib"][1]; on = f * ease(y, hp + .2, hp + 1.2) * (1 - ease(y, low - .2, low + .2)); t = bump(x, 0, .035) * on + bump(x, .40, .05) * on * .7
        for k in np.linspace(hp + .30 * (low - hp), low - .25, 3): t = t + bump(y + .25 * x * u * .6, k, .11) * on * (x < .42) * .8
        t = t + bump(x, 0, .035) * f * ease(y, low, low + .5) * (1 - ease(y, s2 + 1., s2 + 1.8)); return np.clip(t, 0, 1), -.05 * np.clip(t, 0, 1)
    def features(self, a, c):
        u = c["u"]; x, y, z = np.moveaxis(u, -1, 0); m = ease(-(ball(u, (0, -.12, .86), (.43, .185, .34))), -.02, .05) * (z > .55); a = mix(a, hexa(self.skins[1]) * A([.85, .62, .60]), .75 * m); w = (bump(y, .78 - .10 * x, .025) + bump(y, .88 - .08 * x, .025) + .8 * bump(x, .055, .02) * bump(y, .60, .10)) * ease(z, .4, .6) * (x < .45); f = bump(x - .30 - .35 * (.15 - y), 0, .025) * (y < .14) * (y > -.30) * ease(z, .5, .65); return a * (1 - .35 * np.clip(w + f, 0, 1))[..., None], -.05 * (w + f)

    def teeth(self, tusk=.40):
        up, lo, big = [], [], []
        for x in np.linspace(-.25, .25, 7): q = .92 - .5 * x * x * 2; up.append(cone(self.on((x, -.035, q)), (0, -1, .05), .085 * self.hs, .038 * self.hs, blunt=.35)); lo.append(cone(self.on((x * .95, -.215, q - .03)), (0, 1, .05), .080 * self.hs, .036 * self.hs, blunt=.35))
        for s in (1, -1) if tusk > .05 else (): big.append(cone(self.on((s * .27, -.22, .86)), (s * .32, 1, .22), tusk * self.hs, .075 * self.hs, (s * .12, .0, -.12), 12, 12)); up.append(cone(self.on((s * .19, -.045, .88)), (0, -1, .05), .15 * self.hs, .045 * self.hs))
        c = (.80, .70, .48); self.add("Teeth", up, c, "Head", .4); self.add("Teeth", lo + big, c, "Jaw", .4)

    def mane(self, n=210, l=(4.2, 6.8), r=.23, dark="0d0b0a", light="37302a", top=True, beard=0, brows=True):
        g = np.random.default_rng(5); L = []; u = self.on
        for i in range(n):
            a = g.uniform(-1, 1) * 2.45; el = g.uniform(.12, 1.45); back = abs(a) > .75
            if not back and el < .95 or abs(a) < 1.75 and el < .62: continue
            d = A([np.sin(a) * np.cos(el), np.sin(el), -np.cos(a) * np.cos(el)]) if False else A([np.sin(np.pi - a if False else a) * np.cos(el), np.sin(el), np.cos(a) * np.cos(el)])
            p = self.push(self.H0[None] + (A([0, .50, 0]) + d * A([.62, .66, .74])) * self.hs, .0)[0]; way = A([d[0] * 1.1, .30 + .3 * d[1], d[2] - .75]) if d[2] < .3 or el > 1. else d; L.append(self.lock(p - d * .1, way, g.uniform(*l) * (.75 if d[2] > .2 else 1), r * g.uniform(.7, 1.25), 1.0, .06, seed=i))
        for i in range(beard): x = g.uniform(-.42, .42); p = self.on((x, -.36 + .35 * abs(x), .66 - .5 * abs(x))); L.append(self.lock(p, (x * .6, -.7, .6), g.uniform(1.6, 3.0), r * g.uniform(.6, .95), .8, .05, seed=900 + i))
        if brows:
            for s in (1, -1):
                for k in np.linspace(0, 1, 9): L.append(cone(self.on((s * (.09 + .42 * k), .60 + .05 * np.sin(k * 3), .84 - .28 * k * k)), (s * (.7 + .4 * k), .35 + .25 * k, .25), .17 * self.hs, .030 * self.hs, (0, -.2, 0), 6, 5))
        self.add("Rambut", L, None, self.loose, .62, paint=self.hair_paint(dark, light, L), size=1024)

    def cloth(self, hem, colour, y1=None, gap=.34, flare=.7, folds=.16, seed=1, rough=.92, mat="Kain"):
        y1 = y1 or self["Hips"][1] + .45 * self.r["hip"][1]; v, f, uv = self.wrap(y1, hem, gap, flare, folds, seed); tree = cKDTree(v)
        def paint(P, N): d, i = tree.query(P.reshape(-1, 3), 3); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); t = uv[i]; th = np.arctan2((np.sin(t[..., 0]) * w).sum(1), (np.cos(t[..., 0]) * w).sum(1)); return colour(P, th.reshape(P.shape[:-1]), (t[..., 1] * w).sum(1).reshape(P.shape[:-1]))
        self.add(mat, (v, f), None, self.hang, rough, paint=paint, size=1024); return y1
    def ragged(self, lo, hi, seed=3, front=None, sharp=1.):
        """A torn hem between two heights, with a longer flap in front."""
        g = np.random.default_rng(seed); ph = g.uniform(0, tau, 5)
        def hem(th): s = sum(np.abs(np.sin(th * k / 2 + p)) for k, p in zip((5, 8, 13, 21, 34), ph)) / 5; y = lo + (hi - lo) * np.clip(1.6 * sharp * (s - .25), 0, 1); return y if front is None else np.minimum(y, np.where(np.abs((th + np.pi) % tau - np.pi) < front[1], front[0] + 4. * np.abs((th + np.pi) % tau - np.pi) ** 2, 99))
        return hem
    def belt(self, y, r, colour, turns=1, paint=None, knot=True, gap=.12, mat="Tali", tail=2.6):
        parts = []; g = np.random.default_rng(2)
        for i in range(turns): d, R, _ = self.rays((0, y - i * 1.6 * r, self.r.get("z", 0)), Y, self.trunk, 60); R = np.maximum(R, np.roll(R, 1)); R = np.maximum(R, np.roll(R, -1)); c = A([0, y - i * 1.6 * r, self.r.get("z", 0)]) + d * (R + gap + r)[:, None] + Y * (.10 * np.sin(np.arctan2(d[:, 0], d[:, 2]) * 2 + i))[:, None]; parts.append(tube(c, r * (1 + .10 * np.sin(np.arange(60) * tau / 60 * 30)), 9, closed=True))
        z = max(p[0][:, 2].max() for p in parts); p0 = A([.0, y, z])
        if knot:
            m = trimesh.creation.icosphere(2, 1.); parts.append((m.vertices * [r * 2.1, r * 1.8, r * 1.4] + p0, m.faces))
            for s, l in ((-.35, tail), (.45, tail * .8)): t = np.linspace(0, 1, 9)[:, None]; parts.append(tube(p0 + A([s * 1.2, 0, .15]) * t ** .6 + A([0, -l, 0]) * t, r * (.95 - .2 * t[:, 0]), 8))
        self.add(mat, parts, colour, self.hang, .9, paint=paint, size=256); return z

    def club(self, l=9.6, kind="benjol"):
        """A club in the right fist."""
        c, ax, pn, fw = self.fist(); d = unit(ax * 1. - fw * .0 + pn * .10); R = onto(Y, d); prof = [(-1.5, 0), (-1.5, .30), (-1.35, .58), (-1.05, .60), (-.92, .40), (-.8, .37), (.9, .38), (1.6, .46), (3.2, .72), (5.6, 1.12), (7.4, 1.30), (8.4, 1.18), (8.9, .75), (9.0, 0)]; prof = [(y * l / 9., x * (1.2 if y > 1 else 1)) for y, x in prof]; self.add("Gada", lathe(prof, c, R, 26), None, "RightHand", .85, paint=lambda P, N: bark(P, d), size=512); studs = []; g = np.random.default_rng(1)
        for i in range(26 if kind == "duri" else 15):
            y = g.uniform(3.4, 8.2) if kind != "duri" else 3.4 + 4.9 * (i // 6) / 4 * 1.0; a = i * 2.4 if kind != "duri" else (i % 6) * tau / 6 + (i // 6) * .5; r = np.interp(y * l / 9., *zip(*prof[6:])); o = R.apply([np.sin(a), 0, np.cos(a)]); p = c + R.apply([0, y * l / 9., 0]) + o * r * .92; studs.append(cone(p, o, .95, .30, segs=8) if kind == "duri" else lathe([(0, .34), (.16, .30), (.26, .16), (.30, 0)], p, onto(Y, o), 10))
        self.add("Paku", studs, (.20, .19, .18), "RightHand", .45, .8); self.add("Lilitan", [tube(c + R.apply(A([[(.43) * np.sin(t), -.75 + .27 * t / tau * 1., .43 * np.cos(t)] for t in np.linspace(0, 6 * tau, 110)])), .10, 6)], (.32, .22, .13), "RightHand", .9)


gingham = lambda red, white: lambda P, th, dn: (lambda a, b, n: (mix(np.broadcast_to(hexa(white), P.shape), np.broadcast_to(hexa(red), P.shape), np.clip((a + b) * .5 + .02 * n, 0, 1)) * (.86 + .14 * np.sin(P[..., 1] * 60) * .4 - .30 * ease(dn, .6, 1.) * ease(n, -.4, .8))[..., None], .02 * n))(np.where(np.sin(th * 26) > 0, .98, .08), np.where(np.sin(P[..., 1] * 5.2) > 0, .98, .08), waves(P, (.5,) * 3, 3))
def worn(rgb, dirt="3a2c1c"): return lambda P, th, dn: (mix(np.broadcast_to(hexa(rgb), P.shape), np.broadcast_to(hexa(dirt), P.shape), np.clip(.25 + .45 * waves(P, (.4,) * 3, 3) + .35 * ease(dn, .5, 1.), 0, .85)) * (1 + .10 * np.sin(P[..., 1] * 70) * np.sin(th * 160))[..., None], .02 * waves(P, (1.5,) * 3, 6))
def parang(dark, light, gold="b98a48"):
    """Slanting bands with a wavy edge, as on a batik parang."""
    def f(P, th, dn): s = th * 3.2 + P[..., 1] * .85; k = s * 1.6; w = .30 * np.sin(th * 26 - P[..., 1] * 5.); b = np.sin((k + w) * np.pi); a = mix(np.broadcast_to(hexa(dark), P.shape), np.broadcast_to(hexa(light), P.shape), ease(b, -.05, .08)); dot = ease(np.sin((th * 26 - P[..., 1] * 5.)) * 1., .55, .7) * ease(-np.abs(b + .55), -.25, -.18); a = mix(a, hexa(gold), np.clip(dot + ease(-np.abs(b - .70), -.10, -.05) * .8, 0, 1)); return a * (1 - .20 * ease(dn, .8, 1.) * (1 + waves(P, (.6,) * 3, 4)))[..., None], .006 * b
    return f


class ButoKlasik(Buto):
    name = "buto-ijo-klasik"
    def extras(self):
        y = self["Leg"][1]; self.teeth(); self.mane(); y1 = self.cloth(self.ragged(y + .3, y + 2.4, 3, (y - .6, .42)), gingham("8e1f1c", "e6dccb")); self.belt(y1 - .15, .27, (.22, .13, .06), 2); self.nails(.34, (.10, .09, .07)); self.club()


class ButoJawa(Buto):
    name = "buto-ijo-raksasa"; skins = ("2a6245", "1a4531", "528a62"); lids = "1c4a34"
    def paint(self, c):
        a, h = super().paint(c); q = c["q"]; S = self["Arm"] + A([.95, .1, .9]); d = q - S; r = np.hypot(d[..., 0] * .9 + d[..., 2] * -.5, d[..., 1]); t = np.arctan2(d[..., 1], d[..., 0] * .9 - d[..., 2] * .5); s = np.abs(((r * 1.7 - t / tau) % 1) - .5); m = (1 - ease(s, .07, .13)) * (1 - ease(r, 1.25, 1.35)) * ease(np.linalg.norm(d, axis=-1) * -1, -2.2, -1.7) * ease(c["N"][..., 2] + c["N"][..., 0] * np.sign(c["P"][..., 0]) * .5, .1, .5); return mix(a, hexa("8fc49a"), .55 * m), h
    def extras(self):
        y = self["Leg"][1]; gold = (.62, .38, .09); K = dict(rough=.35, metal=.85); self.teeth(.46); self.mane(150, (3.0, 5.2)); g = np.random.default_rng(9); bun = self.on((0, 1.15, -.42)); L = [lathe([(-.8, .3), (-.5, .95), (0, 1.2), (.55, .95), (.9, .35), (.95, 0)], bun, Rot.from_euler("x", -35, degrees=True), 18)] + [self.lock(bun + [g.normal(0, .3), .5, -.4], (g.normal(0, .6), .8, -1), g.uniform(2.2, 3.6), .24, 1., seed=300 + i) for i in range(12)]; self.add("Rambut", L, None, "Head", .62, paint=self.hair_paint("0d0b0a", "37302a", L), size=512)
        y1 = self.cloth(self.ragged(y - .4, y + .9, 5, (y - 2.0, .36), .7), parang("4a2c1c", "d8c4a0")); self.belt(y1 - .1, .30, (.20, .11, .05), 2, knot=False); H_ = self["Hips"]; b = []; d, R, _ = self.rays((0, y1 - .35, 0), Y, self.trunk, 60); v = [d * (R + e)[:, None] + [0, y1 + yy, 0] for yy, e in ((-1.0, .10), (-1.0, .46), (-.85, .58), (.45, .58), (.6, .46), (.6, .10))]; b.append(self.loft(A(v))); z = max(R[np.abs(d[:, 0]) < .15]) + .55; b.append(lathe([(-.1, 1.25), (.18, 1.25), (.30, 1.05), (.20, .95), (.36, .70), (.52, .35), (.55, 0)], (0, y1 - .2, z), onto(Y, Z), 28)); self.add("Emas", b, gold, self.hang, **K)
        S, E, W, U, Kn, F = (self[n] for n in ("Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot")); parts = []; ws = []
        for s, n in ((1, "Left"), (-1, "Right")):
            k = A([s, 1, 1])
            for a, b_, t0, t1, t in ((S, E, .50, .72, .16), (E, W, .55, .92, .16), (Kn, F, .82, .95, .15)): p = self.cuff(a * k, b_ * k, t0, t1, t); parts.append(p)
            parts.append(lathe([(0, .5), (.12, .42), (.2, .2), (.22, 0)], (S + (E - S) * .61 + unit(A([1., 0, .5])) * (self.r["arm"][1] + .2)) * k, onto(Y, A([s, 0, .5])), 16))
        self.add("Emas", parts, gold, self.near, **K); self.collar(gold, K); n = 48; c = self.on((0, .72, .02)); d, R, _ = self.rays(c, (0, 1, .10), self.head, 60, 3 * self.hs); R = np.where(np.abs(d[:, 0]) > .5, np.minimum(R, .74 * self.hs), R); v = [c + d * (R + e)[:, None] + A([0, 1, .1]) * yy for yy, e in ((-.22, .02), (-.22, .30), (.22, .30), (.22, .02))]; f = d[:, 2].argmax(); band = [self.loft(A(v))]; p = c + d[f] * (R[f] + .30); band += [leaf(p + [x * .9, .1, -.25 * abs(x)], (x * .5, 1, 0), (0, 0, 1), h_, .30, .05) for x, h_ in ((0, 1.35), (-.5, .95), (.5, .95), (-.95, .7), (.95, .7))]; self.add("Emas", band, gold, "Head", **K); m = trimesh.creation.icosphere(2, 1.); self.add("Permata merah", [(m.vertices * [.24, .30, .16] + p + [0, .25, .12], m.faces)], (.5, .02, .02), "Head", .1); self.nails(.34, (.10, .09, .07)); self.club(kind="duri")
    def collar(self, gold, K):
        """A chain round the neck with drops of gold."""
        t = np.linspace(0, tau, 64, endpoint=False); N = self["Neck"]; c = N + np.stack([np.sin(t) * 2.35, -.35 - .85 * (1 + np.cos(t)) + 0 * t, np.cos(t) * 2.3], 1); c = self.push(c + np.stack([0 * t, 0 * t, 0 * t], 1), .16, self.body, 30); b = [tube(c, .13, 8, closed=True)]
        for i in range(64):
            if abs((t[i] + np.pi) % tau - np.pi) < 1.35 and i % 3 == 0: big = 1 + 1.3 * np.exp(-((t[i] + np.pi) % tau - np.pi) ** 2 / .05); o = unit(c[i] - N - [0, -1.5, 0]); b.append(leaf(c[i], (0, -1, .12), o, .75 * big, .24 * big ** .6, .05))
        self.add("Emas", b, gold, self.near, **K)


class ButoHutan(Buto):
    name = "buto-ijo-hutan"; skins = ("6b7f34", "46551f", "8f9c55"); lids = "4a5722"; stance = dict(hunch=26, head=4, arms=15, knees=18, spread=6)
    def paint(self, c): a, h = super().paint(c); m = ease(c["mid"] + .6 * c["fine"] + .6 * c["N"][..., 1], .55, 1.1); return mix(a, hexa("56481f") * (1 + .25 * c["fine"])[..., None], .7 * m), h + .05 * m * c["fine"]
    def extras(self):
        y = self["Leg"][1]; self.teeth(.36); self.mane(250, (4.6, 7.4), .26, "14100b", "46392a", beard=34); y1 = self.cloth(self.ragged(y - .2, y + 2.6, 8, (y - .9, .35), 1.2), worn("5d5638"), folds=.22); self.belt(y1 - .1, .17, (.07, .10, .03), 4, tail=3.2, mat="Sulur"); self.nails(.42, (.09, .08, .06)); self.growth(60); self.trunk_()
    def growth(self, n, seed=4, leafy=1.):
        """Leaves and twigs caught on the shoulders, back and hair."""
        g = np.random.default_rng(seed); m = trimesh.Trimesh(self.v, *(self.bf,), process=False); i = [k for k in g.permutation(len(self.v)) if self.v[k][1] > self["Spine1"][1] and m.vertex_normals[k][1] + .5 * abs(m.vertex_normals[k][0]) - .4 * m.vertex_normals[k][2] > .55][:n]; tw, lv = [], []
        for k in i:
            p, o = self.v[k], m.vertex_normals[k]; d = unit(o + g.normal(0, .45, 3)); l = g.uniform(.5, 1.3); tw.append(cone(p - o * .1, d, l, .05, g.normal(0, .3, 3), 5, 6))
            for _ in range(int(g.integers(1, 4))): q = g.uniform(.5, 1); lv.append(leaf(p + d * l * q, unit(d + g.normal(0, .8, 3)), unit(g.normal(0, 1, 3) + o), g.uniform(.35, .65), .15, .15, 5))
        self.add("Ranting", tw, (.16, .10, .05), self.near, .9); self.add("Daun", lv, (.10, .20, .035), self.near, .8)
    def trunk_(self):
        """A young tree torn out with its roots."""
        c, ax, pn, fw = self.fist(); d = unit(ax + pn * .10); g = np.random.default_rng(6); a = unit(np.cross(d, X)); b = np.cross(d, a); t = np.linspace(-4.2, 8.2, 26); w = np.stack([.12 * np.sin(t * .9), .14 * np.cos(t * .7)], 1); body = c + d * t[:, None] + a * w[:, :1] * ease(np.abs(t), 1, 3)[:, None] + b * w[:, 1:] * ease(np.abs(t), 1, 3)[:, None]; r = np.interp(t, [-4.2, -1.2, 1.2, 4, 8.2], [.42, .44, .46, .68, .95]); L = [tube(body, r * (1 + .06 * np.sin(t * 5)), 14)]
        for end, k, n, sp in ((body[-1], 1, 11, 3.4), (body[0], -1, 7, 2.4)):
            for i in range(n):
                an = i * 2.4; o = a * np.cos(an) + b * np.sin(an); l = sp * g.uniform(.7, 1.15); s = np.linspace(0, 1, 10)[:, None]; q = end - d * k * .4 + d * k * s * l * .75 + o * s ** .8 * l * g.uniform(.45, .85) + g.normal(0, .3, 3) * s ** 2 * l * .5; L.append(tube(q, (.34 if k > 0 else .20) * (1 - s[:, 0] * .9), 7)); m = q[5]; L.append(tube(m + (q[-1] - m + g.normal(0, .9, 3)) * np.linspace(0, .8, 6)[:, None], .13 * (1 - .9 * np.linspace(0, 1, 6)), 5))
        self.add("Batang pohon", L, None, "RightHand", .92, paint=lambda P, N: bark(P, d), size=1024)


class Genderuwo(Buto):
    name = "genderuwo-hutan"; size = dict(leg=.90, foot=1.65, torso=1.62, wide=2.05, hip=1.8, arm=1.95, hand=2.15, neck=1.5, slope=1.0); hs = 2.45; skins = ("5a4a40", "3c302a", "6f5e52"); fur = ("2c221c", "5a483a"); lids = "2e2520"; stance = dict(hunch=30, head=4, arms=14, knees=24, spread=7); grip = None; gloss = .88; iris = ("ff3a1c", "b00c06"); glow = (1., .25, .18); white = "3a0a08"; pupil = .16; claws = True; tris = 44000; cover = .55
    r = {**Buto.r, "rib": (3.75, 3.3, 2.75), "trap": 1.9, "delt": 2.15, "arm": (1.55, 1.62, 1.18, 1.5, 1.02), "neck": 1.7}
    skull = Buto.skull[:3] + [("r", [(0, .50, .70), (.26, .55, .72), (.56, .48, .46)], (.16, .19, .13), .08)] + [("r", [(0, .44, .70), (0, .22, .88)], (.12, .20), .08), ("b", (.20, .16, .82), (.14, .10, .13), .06), ("b", (0, -.10, .62), (.48, .26, .34), .12), ("b", (0, -.36, .58), (.32, .18, .24), .12), ("r", [(.54, -.10, .10), (.36, -.32, .48)], (.20, .16), .16)]
    eye = ((.225, .385, .800), .108, (.12, .06, 1.), .70); lid_at = .55
    def furry(self, c):
        """Where the fur grows thick: not on face, chest, belly, palms and soles."""
        N, y, z, x, u = c["N"], c["y"], c["z"], c["x"], c["unit"]; front = ease(N[..., 2], .10, .75) * (1 - ease(x, .75 * u, 1.05 * u)) * ease(y, self["Hips"][1] + .3, self["Spine"][1] + .8) * (1 - ease(y, self["Neck"][1] - .3, self["Neck"][1] + .8)); hand = ease(np.linalg.norm(c["q"] - self["Hand"], axis=-1) * -1, -4.8, -3.6) * ease(self["Hand"][1] + .2 - y, -.2, .8); foot = 1 - ease(y, 1.1, 1.9); f = 1 - np.clip(front + hand + foot, 0, 1); uu = c["u"]; face = ease(uu[..., 2], .22, .42) * (uu[..., 1] < .95) * ease(uu[..., 1], -.60, -.45) * (1 - ease(uu[..., 0], .50, .66)); return np.clip(f, 0, 1) * (1 - face * (c["y"] > self["Neck"][1]))
    lie = lambda self, P: unit(np.stack([.25 * np.sign(P[..., 0]), -1. + 0 * P[..., 0], -.25 + 0 * P[..., 0]], -1))
    def paint(self, c):
        a, h = super().paint(c); k = self.furry(c); s = strands(c["P"], self.lie(c["P"]), 2.6, .10); s2 = strands(c["P"], self.lie(c["P"]), 1.6, .05); f = mix(np.broadcast_to(hexa(self.fur[0]), a.shape), np.broadcast_to(hexa(self.fur[1]), a.shape), np.clip(.35 + .35 * s + .25 * s2 + .15 * c["broad"], 0, 1)); thin = .30 * ease(s2, .2, .9) * (c["y"] < self["Neck"][1]); return mix(a, f, np.clip(k + thin, 0, 1)), h * (1 - k) + (.025 * s + .02 * s2) * np.clip(k + .3, 0, 1)
    def shag(self, v, f, head):
        n = trimesh.Trimesh(v, f, process=False).vertex_normals; k = self.furry(self.ground(v, n)); s = strands(v, self.lie(v), 3.0, .24); return v + n * (.10 * k * (s + .4))[:, None], f
    def tufts(self, n=950, l=(1.0, 2.2), r=.10, seed=8):
        """Loose locks that break the outline of arms, back and legs."""
        g = np.random.default_rng(seed); m = trimesh.Trimesh(self.v, self.bf, process=False); k = self.furry(self.ground(self.v, m.vertex_normals)); a = np.bincount(self.bf.ravel(), np.repeat(m.area_faces, 3)); p = k ** 2 * a; i = g.choice(len(self.v), n, False, p / p.sum()); L = []
        for j in i: o = m.vertex_normals[j]; d = unit(o * .55 + self.lie(self.v[j][None])[0] + g.normal(0, .18, 3)); L.append(cone(self.v[j] - o * .12, d, g.uniform(*l), r * g.uniform(.7, 1.3), -o * .22 + [0, -.12, 0], 4, 5))
        self.add("Bulu", L, None, self.near, .9, paint=self.hair_paint(*self.fur, L), size=1024)
    def teeth(self, tusk=.62):
        super().teeth(.01); big = [cone(self.on((s * .26, -.20, .84)), (s * .75, .10, .62), tusk * self.hs, .085 * self.hs, (s * .10, .62, .05), 12, 14) for s in (1, -1)]; self.add("Teeth", big, (.80, .72, .54), "Jaw", .35)
    def extras(self):
        y = self["Leg"][1]; self.teeth(); self.mane(230, (3.6, 6.0), .25, *self.fur, beard=60); self.tufts(); y1 = self.cloth(self.ragged(y - .1, y + 2.8, 11, (y - 1.2, .30), 1.2), worn("57504a", "2a2420"), folds=.22); self.belt(y1 - .1, .24, (.16, .13, .11), 1, tail=1.8); self.nails(.75, (.05, .045, .04))


class GenderuwoBeringin(Genderuwo):
    name = "genderuwo-beringin"; skins = ("545c3c", "343c24", "6c7452"); fur = ("2a2e18", "5e6838"); lids = "343c24"; growth = ButoHutan.growth; iris = ("ff5a1c", "b01c06")
    def extras(self):
        y = self["Leg"][1]; self.teeth(); self.mane(230, (3.8, 6.6), .25, "231e12", "57502c", beard=50); self.tufts(700); y1 = self.cloth(self.ragged(y - .2, y + 2.6, 12, (y - 1.0, .32), 1.2), worn("4a4636", "23241a"), folds=.22); self.belt(y1 - .1, .15, (.17, .12, .06), 4, tail=2.6, mat="Sulur"); self.nails(.8, (.06, .055, .04)); self.growth(110); self.vines(); self.charm()
    def vines(self):
        """Roots wound round arms and legs."""
        L = []; P = self; g = np.random.default_rng(3)
        for s in (1, -1):
            k = A([s, 1, 1])
            for a, b, t0, t1, n in ((P["Arm"], P["ForeArm"], .15, 1., 1.6), (P["ForeArm"], P["Hand"], .0, .95, 2.2), (P["UpLeg"], P["Leg"], .45, 1., 1.2), (P["Leg"], P["Foot"], .0, .95, 2.)):
                for q in range(2):
                    t = np.linspace(t0, t1, 26); ax = unit(b - a); e = unit(np.cross(ax, Z)); h = np.cross(ax, e); an = g.uniform(0, 6) + t * n * tau * (1 if q else -1); R0 = np.interp(t, [0, 1], [1.2, 1.]); c = a + (b - a) * t[:, None] + (e * np.cos(an)[:, None] + h * np.sin(an)[:, None]) * .9; c = self.push(c, .05, self.body, 40); L.append(tube(c * k, .10 * (1 + .25 * np.sin(t * 40)), 6))
        self.add("Akar", L, (.20, .14, .07), self.near, .92)
    def charm(self):
        N = self["Neck"]; t = np.linspace(0, tau, 60, endpoint=False); c = self.push(N + np.stack([np.sin(t) * 2.4, -.4 - 1.1 * (1 + np.cos(t)), np.cos(t) * 2.4], 1), .12, self.body, 30); self.add("Tali", [tube(c, .08, 6, closed=True)], (.25, .16, .08), self.near, .9); B = [cone(c[i] + [0, .1, .05], (0, -1, .15), 1.1 if i else 1.6, .20 if i else .3, segs=8) for i in (0, 4, 8, 56, 52)]; self.add("Teeth", B, (.72, .62, .44), self.near, .5)


class GenderuwoPendekar(Genderuwo):
    name = "genderuwo-pendekar"; skins = ("4c4a50", "302e34", "64626a"); fur = ("1c1b20", "45434c"); lids = "26252a"; collar = ButoJawa.collar
    def extras(self):
        y = self["Leg"][1]; gold = (.58, .36, .10); K = dict(rough=.38, metal=.8); self.teeth(); self.mane(230, (3.6, 6.0), .25, "121115", "3a3840", beard=60); self.tufts(900); y1 = self.cloth(self.ragged(y - .3, y + 2.2, 14, (y - 1.8, .34)), parang("5c3818", "b98a4c", "e0bd74"), folds=.2); self.belt(y1 - .05, .42, (.26, .16, .06), 2, tail=3.4); self.nails(.75, (.05, .045, .05)); S, E, W = (self[n] for n in ("Arm", "ForeArm", "Hand")); g_, b_ = [], []
        for s in (1, -1): k = A([s, 1, 1]); g_.append(self.cuff(S * k, E * k, .46, .68, .24)); b_ += [self.cuff(E * k, W * k, t, t + .09, .22) for t in (.62, .74, .86)]
        self.add("Emas", g_, gold, self.near, **K); self.add("Gelang", b_, (.03, .03, .035), self.near, .35, .5); self.chain(gold, K)
    def chain(self, gold, K):
        N = self["Neck"]; t = np.linspace(0, tau, 72, endpoint=False); c = self.push(N + np.stack([np.sin(t) * 2.4, -.4 - 1.35 * (1 + np.cos(t)), np.cos(t) * 2.4], 1), .12, self.body, 30); m = trimesh.creation.icosphere(1, .15); p = c[0] + [0, -.75, .1]; self.add("Emas", [(m.vertices + q, m.faces) for q in c] + [lathe([(-.1, .72), (.12, .72), (.2, .55), (.14, .45), (.28, .2), (.3, 0)], p, onto(Y, (0, .15, 1)), 20)], gold, self.near, **K); m = trimesh.creation.icosphere(2, 1.); self.add("Permata hijau", [(m.vertices * [.28, .34, .16] + p + [0, .05, .25], m.faces)], (.02, .20, .12), self.near, .1)


ALL = {k.name: k for k in (ButoKlasik, ButoJawa, ButoHutan, Genderuwo, GenderuwoBeringin, GenderuwoPendekar)}
if __name__ == "__main__": main(ALL)
