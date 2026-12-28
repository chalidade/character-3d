"""Three tuyul, the bald little money thieves. python3 tuyul.py out-folder [name...] [--no-anim]"""
from makhluk import *
from raksasa import Buto, worn


class Tuyul(Buto):
    """A big bald head on a small round body; always decently wrapped. No fighting: he steals and runs."""
    size = dict(leg=.27, foot=.52, torso=.40, wide=.46, hip=.50, arm=.40, hand=.42, neck=.45); hs = 1.86; step = .045; head_step = .032; tris = 26000; head_tris = 24000; skin_px = 1024; toes = 5; claws = None; slow = None; grip = None; pace = 1.15; follow = -.15; gloss = .62; clips = ("Idle", "Walk", "Run", "Jump", "Dance", "Wave")
    r = dict(rib=(.86, .85, .66), belly=(.92, .82, .80), belly_z=.12, hip=(.86, .60, .72), neck=.40, trap=.30, pec=.75, delt=.34, arm=(.27, .27, .22, .25, .17), leg=(.47, .33, .33, .21), foot=.26, foot_wide=1.2, palm=.155, finger=.085)
    stance = dict(hunch=16, head=4, arms=6, knees=20, spread=5); jaw_open = 1.5; roar = 9.
    skins = ("93a086", "74826a", "b3bea4"); lids = "7c8a70"; mark = 0.
    skull = [("b", (0, .64, -.06), (.72, .66, .76), 0), ("b", (0, .20, .20), (.54, .46, .50), .25), ("b", (.30, .08, .44), (.22, .17, .20), .12), ("b", (0, -.18, .42), (.26, .16, .22), .14), ("b", (0, .185, .735), (.075, .065, .085), .06), ("b", (.055, .165, .70), (.05, .045, .06), .03), ("r", [(.08, .50, .66), (.26, .56, .60), (.44, .50, .44)], (.05, .06, .04), .10)]
    hollows = [("r", [(0, -.045, .74), (.14, -.030, .69), (.265, .045, .56)], (.062, .055, .022), .02), ("b", (.032, .140, .80), (.018, .015, .03), .012)]; mouth = (0, -.04, .66, .27); hinge = (.08, .12); jaw_deep = .30; box = (1.35, 1.40, 1.0, 1.0)
    lip = staticmethod(lambda x: -.040 + .085 * np.clip(x / .265, 0, 1.2) ** 2); eye = ((.250, .345, .545), .152, (.22, -.02, 1.), .62); iris = ("3a2f20", "14100a"); pupil = .60; white = "b9bba6"; lid_at = .72; lid_tilt = 4; ear = ((.62, .28, .0), (.88, .46, -.22), (.32, .05, .95), .60, .20)

    def paint(self, c):
        a, d, l = (hexa(s) for s in self.skins); y, z, N = c["y"], c["z"], c["N"]; o = np.broadcast_to(a, c["P"].shape); a = mix(o, np.broadcast_to(d, o.shape), .38 * np.clip(.4 + .5 * c["broad"] + .3 * c["mid"], 0, 1)); front = ease(N[..., 2], .1, .8) * ease(y, self["Hips"][1], self["Spine"][1]) * (1 - ease(y, self["Neck"][1] - .2, self["Neck"][1])) * (1 - ease(c["x"], .6, .9)); a = mix(a, l, .35 * front)
        nv = np.exp(-((c["x"] / .07) ** 2 + ((y - self["Spine"][1] - .02) / .06) ** 2)) * (z > 0) * (self["Neck"][1] > y); far = np.minimum(np.linalg.norm(c["q"] - self["HandMiddle2"], axis=-1), np.linalg.norm(c["q"] - self["ToeBase"], axis=-1)); a = mix(a, d * A([1.05, .85, .82]), .45 * (1 - ease(far, .3, .9))); return a * (1 - .45 * nv)[..., None], .0006 * c["fine"] - .010 * nv
    def features(self, a, c):
        u = c["u"]; x, y, z = np.moveaxis(u, -1, 0); d = hexa(self.skins[1]); e = np.linalg.norm((u - A(self.eye[0])) / [1.25, 1., 1.], axis=-1); a = mix(a, d * .72, .55 * (1 - ease(e, .13, .27)) * (z > .2)); rim = ease(-np.min([rods(u, [(0, -.045, .74), (.14, -.030, .69), (.265, .045, .56)], (.095, .088, .055))], 0), -.02, .02); a = mix(a, d * A([.85, .62, .60]), .55 * rim)
        w = (bump(x - .33 - .05 * np.sin((y + .1) * 9), 0, .016) * (y < .12) * (y > -.12) * (z > .3) + .6 * bump(np.linalg.norm(u - A([.25, .30, .55]), axis=-1), .215, .014) * (y < .28)) ; a = a * (1 - .16 * np.clip(w, 0, 1))[..., None]
        ear = ease(x, .66, .80) * ease(c["N"][..., 2], .1, .6); a = mix(a, d * A([1.05, .82, .80]), .45 * ear)
        if self.mark:                                               # pale lines on the forehead, like roots
            ang = np.arctan2(x, np.maximum(y - .46, .01)); rr = np.hypot(x, y - .46); lines = np.max([bump(ang - k - .16 * np.sin(rr * 11 + k * 7), 0, .035 / np.maximum(rr, .12)) * ease(rr, .05, .12) * (1 - ease(rr, m - .1, m)) for k, m in ((0, .62), (.36, .50), (.80, .42), (1.25, .30))], 0) * (z > .1); a = mix(a, hexa("6f8494"), .75 * lines); w = w + lines * .5
        return a, -.012 * w

    def grin(self, sharp=0.):
        up, lo = [], []; c = (.66, .60, .42)
        for x in np.linspace(-.215, .215, 9):
            q = abs(x) / .265; z = .665 - .62 * x * x * 1.6; y = self.lip(abs(x)); up.append(cone(self.on((x, y + .050, z)), (0, -1, .03), (.066 - .016 * q) * self.hs, .026 * self.hs, blunt=.75 - sharp, segs=7, n=6)); lo.append(cone(self.on((x * .94, y - .058, z - .02)), (0, 1, .03), (.058 - .014 * q) * self.hs, .024 * self.hs, blunt=.75 - sharp, segs=7, n=6))
        self.add("Teeth", up, c, "Head", .35, size=64); self.add("Teeth", lo, c, "Jaw", .35, size=64)

    def nappy(self, y1, low, colour, rise=.62, thick=.075):
        """A cloth folded between the legs, thick at the waist."""
        f = lambda p: np.maximum.reduce([self.trunk(p) - thick - .022 * np.sin(p[..., 0] * 9 + p[..., 1] * 5) * ease(y1 - p[..., 1], 0, .5) - .05 * bump(p[..., 1], y1 - .08, .07), p[..., 1] - y1 - .04 * p[..., 2], (low + rise * np.abs(p[..., 0]) + .10 * np.clip(-p[..., 2], 0, 1) * -1 - p[..., 1]) * .85]); w = self.r["hip"][0] * 1.7; v, t = carve(f, [-w, low - .3, -w], [w, y1 + .3, w], .045, 9000)
        def paint(P, N): k = waves(P, (3., 3., 3.), 5); e = low + rise * np.abs(P[..., 0]) - P[..., 1]; hem = bump(e, -.10, .018) + bump(P[..., 1], y1 - .16, .014); return hexa(colour) * (1 + .05 * k - .12 * hem - .10 * ease(P[..., 1], low + .5, low))[..., None], .010 * k - .012 * hem
        self.add("Popok", (v, t), None, self.near, .92, paint=paint, size=768)
        for s in (1, -1) if thick > .05 else (): p = self.push(A([[s * .72 * self.r["hip"][0], y1 - .16, self.r["hip"][2] * .9]]), thick + .035, self.trunk)[0]; self.add("Peniti", [tube(p + A([[-.09, 0, 0], [.09, .03, 0], [.12, 0, .01], [.09, -.03, 0], [-.09, 0, 0]]), .014, 5)], (.75, .75, .78), self.near, .3, .8, size=64)

    def palm(self, s):
        k = A([1 if s == "Left" else -1, 1, 1]); w, m = self.at["LeftHand"] * k, self.at["LeftHandMiddle1"] * k; pn = self.palm_way(s); return w + (m - w) * .95 + pn * self.r["palm"] * .85, pn, unit(m - w)
    def coins(self, s, n=17, seed=1):
        g = np.random.default_rng(seed); c, pn, fw = self.palm(s); sd = np.cross(pn, fw); L = []
        for i in range(n): lay = i // 6; o = (fw * g.normal(.10, .13) + sd * g.normal(0, .12)) * (1 - .22 * lay); L.append(lathe([(-.013, 0), (-.016, .125), (.016, .125), (.016, .104), (.009, .098), (.008, 0)], c + o + pn * (.10 + .045 * lay + g.uniform(0, .02)), onto(Y, pn + g.normal(0, .22, 3)), 16))
        self.add("Koin", L, (.72, .52, .20), s + "Hand", .32, .85, size=64)

    def ragline(self, y): return y


class TuyulKlasik(Tuyul):
    name = "tuyul-klasik"; hold = {"Left": ((.10, -.85, .42), (-.52, .10, .85), (0, 1, .15)), "Right": ((.10, -.85, .42), (-.52, .10, .85), (0, 1, .15))}
    def extras(self): self.grin(); self.nappy(self["Hips"][1] + .52, self["UpLeg"][1] - .42, "e4dccb"); self.coins("Left", seed=1); self.coins("Right", seed=2)


class TuyulGaib(Tuyul):
    name = "tuyul-gaib"; skins = ("8fa3b0", "6b8091", "b2c4ce"); lids = "73889a"; mark = 1.; iris = ("cfe86a", "a8d04a"); white = "c2dc62"; pupil = 0; glow = (.75, .85, .35); grip = .07; hold = {"Right": ((.35, -.80, .30), (.02, .12, .95), (-1, 0, .1))}; stance = dict(hunch=18, head=5, arms=9, knees=24, spread=7)
    def extras(self):
        y = self["Leg"][1]; self.grin(.55); y1 = self.cloth(self.ragged(y - .10, y + .50, 4, (y - .22, .36), 1.1), worn("4a4a4c", "26262a"), y1=self["Hips"][1] + .40, gap=.09, flare=.20, folds=.05); self.nappy(self["Hips"][1] + .36, self["UpLeg"][1] - .38, "3c3c40", thick=.04) ; self.belt(y1 - .03, .050, (.20, .13, .07), 2, tail=.55, gap=.03); self.beads(); self.pouch()
    def beads(self):
        N = self["Neck"]; t = np.linspace(0, tau, 56, endpoint=False); c = self.push(N + np.stack([np.sin(t) * .70, -.05 - .42 * (1 + np.cos(t)), np.cos(t) * .75], 1), .10, self.body, 30); m = trimesh.creation.icosphere(2, 1.); g = np.random.default_rng(2); big = lambda i: .062 if i % 7 else .085; self.add("Manik", [(m.vertices * big(i) * g.uniform(.85, 1.1) + p, m.faces) for i, p in enumerate(c)], (.24, .14, .07), self.near, .55, size=64); p = c[0]; self.add("Tali", [tube(c, .028, 6, closed=True)], (.16, .10, .05), self.near, .8, size=64); self.add("Liontin", [lathe([(-.28, 0), (-.26, .05), (-.14, .11), (0, .08), (.06, .03), (.07, 0)], p + [0, -.08, .05], None, 14)], (.36, .23, .11), self.near, .5, size=64)
    def pouch(self):
        """A money bag held by its neck."""
        c, ax, pn, fw = self.fist(); d = -ax if ax[1] > 0 else ax; d = unit(-pn * 0 - ax); prof = [(-.34, .17), (-.26, .21), (-.16, .12), (-.06, .07), (.08, .09), (.26, .30), (.50, .43), (.74, .42), (.92, .28), (1.0, 0)]; self.add("Bawaan_Kantong", [lathe([(y, r) for y, r in prof], c, onto(Y, d), 28)], None, "RightHand", .9, paint=lambda P, N: (hexa("8a7a62") * (1 + .10 * waves(P, (3, 3, 3), 7) + .10 * np.sin(np.arctan2(*(np.stack([(P - c) @ unit(np.cross(d, X)), (P - c) @ np.cross(d, unit(np.cross(d, X)))])) ) * 9) * (1 - ease(((P - c) @ d), .1, .5)))[..., None], .02 * waves(P, (3, 3, 3), 7)), size=512)


class TuyulMaling(Tuyul):
    name = "tuyul-maling"; skins = ("cba898", "ab8475", "dfc3b5"); lids = "b08a7a"; lid_at = .38; lid_tilt = 24; iris = ("5a3018", "1c0e06"); pupil = .5; white = "e6ddd0"; grip = .05; stance = dict(hunch=26, head=6, arms=6, knees=26, spread=6); hold = {"Right": ((.25, -.80, .45), (-.15, .25, .92), (-1, .1, 0)), "Left": ((.25, -.72, .45), (-.12, .82, -.15), (-.2, .1, -1))}
    def extras(self):
        y = self["Leg"][1]; self.grin(); y1 = self.cloth(self.ragged(y + .18, y + .42, 6, (y - .16, .30), .6), worn("dccfb8", "a08c6c"), y1=self["Hips"][1] + .45, gap=.09, flare=.22, folds=.05); self.nappy(self["Hips"][1] + .40, self["UpLeg"][1] - .38, "cdbfa6", thick=.04); self.belt(y1 - .02, .075, (.62, .54, .42), 2, tail=.0, gap=.02, knot=False, mat="Lilitan kain"); self.money(); self.sack()
    def money(self):
        c, ax, pn, fw = self.fist(); L = []; a = ax; m = np.cross(fw, a)
        for i in range(7): an = np.radians(-22 + 7.5 * i); u = a * np.cos(an) + fw * np.sin(an); w = np.cross(u, m); h = np.stack([u * .46, w * .20, m * .006]); b = trimesh.creation.box((2, 2, 2)); L.append((b.vertices @ h + c + u * .34 + m * (.018 * (i - 3)), b.faces if np.linalg.det(h) > 0 else b.faces[:, ::-1]))
        def paint(P, N): d = P - c; r = np.hypot(d @ a, d @ fw); k = np.sin((d @ a) * 40) * np.sin((d @ fw) * 55); return mix(np.broadcast_to(hexa("b9c79a"), P.shape), np.broadcast_to(hexa("5f7a4c"), P.shape), np.clip(.35 + .4 * k + .5 * (1 - ease(np.abs(r - .34), .06, .09)), 0, 1)), .0 * k
        self.add("Bawaan_Uang", L, None, "RightHand", .85, paint=paint, size=256)
    def sack(self):
        """A full bag on the back, its neck drawn over the left shoulder."""
        S = self["LeftArm"]; B = self["Spine2"]; o = A([.35, B[1] + .10, -1.45]); mouth_ = A([.62, S[1] + .42, .30]); f = lambda p: smin(smin(ball(p, o, (.98, .92, .82)), ball(p, o + [.10, -.30, -.05], (.92, .80, .78)), .3), rods(p, [o + [.05, .55, .3], (o + mouth_) / 2 + [.02, .42, .1], mouth_], (.55, .26, .12)), .45) - .03 * np.sin(p[..., 0] * 7 + 2 * p[..., 1]) * np.sin(p[..., 1] * 5); v, t = carve(f, [-1.2, o[1] - 1.5, -2.7], [1.8, S[1] + 1.2, .8], .06, 9000)
        self.add("Bawaan_Karung", (v, t), None, "Spine2", .95, paint=lambda P, N: (hexa("85755c") * (1 + .04 * np.sin(P[..., 0] * 60) * np.sin(P[..., 1] * 60) + .12 * waves(P, (1.6,) * 3, 9))[..., None], .004 * np.sin(P[..., 0] * 60) * np.sin(P[..., 1] * 60) + .03 * waves(P, (1.6,) * 3, 9)), size=768); self.add("Bawaan_Tali", [tube(mouth_ + [0, .02, -.14] + .17 * np.stack([np.cos(q := np.linspace(0, tau, 20, endpoint=False)), np.sin(q), 0 * q], 1), .035, 6, closed=True)], (.32, .22, .12), "Spine2", .9, size=64)


ALL = {k.name: k for k in (TuyulKlasik, TuyulGaib, TuyulMaling)}
if __name__ == "__main__": main(ALL)
