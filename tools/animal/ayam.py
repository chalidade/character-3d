"""Chickens: the rooster, the hen and three chicks. Built by unggas.py."""
import numpy as np
from unggas import A, Bird, ease, hexa, mix, waves, wide


class Hen(Bird):
    name = "ayam-betina"; scale = 1.; box = ([-1.5, .7, -2.4], [1.5, 5.2, 2.6]); nose = (0, 4.40, 2.52); eye = (.262, 4.60, 1.98); iris = ("b05a14", "6a2c08"); pupil = (.42, .42); belly = 1.05; half = 1.1; flies = False; leap = .5; bob = 13; bow = (36, 50, 24, -36); preen = (62, 62, 40, 24); waddle = 2; walk, run = (.45, .62), (2.0, .34)
    joints = dict(Hips=(0, 2.3, -.3), Chest=(0, 2.4, .5), Neck=(0, 3.0, 1.2), Neck2=(0, 3.7, 1.52), Head=(0, 4.32, 1.74), Tail=(0, 3.1, -1.25), Thigh=(.50, 1.95, .45), Shin=(.55, 1.12, -.28), Toe=(.55, .13, .05)); thick = dict(Hips=1.1, Chest=1.15, Neck=.75, Neck2=.5, Head=.42, Tail=.5, Thigh=.5)
    line = [(0, 4.5, 2.1), (0, 4.45, 1.8), (0, 3.7, 1.5), (0, 2.75, .8), (0, 2.6, -.4), (0, 3.3, -1.7)]
    trunk = [("b", (0, 2.32, .35), (1.10, 1.25, 1.60), 0), ("b", (0, 2.55, -.75), (.92, .95, 1.1), .5), ("r", [(0, 2.9, -.6), (0, 3.35, -1.6)], (.72, .34), .4), ("r", [(0, 2.8, 1.1), (0, 3.6, 1.5), (0, 4.25, 1.75)], (.92, .56, .34), .4), ("b", (0, 4.50, 1.83), (.30, .32, .40), .12), ("r", [(.52, 1.9, .30), (.55, 1.45, .05), (.55, 1.12, -.25)], (.52, .34, .15), .3)]
    bill = [(4.46, 2.10, .13, .12, .09), (4.44, 2.25, .105, .10, .07), (4.41, 2.40, .065, .06, .035), (4.36, 2.52, .012, .012, .01)]; nostril = (.25, 4.50); lid = "c88a70"; shank = .105; toe = .85; ring_eye = "c23a30"
    wing = [(.9, 3.0, .95), (.9, 3.25, -.3), (.9, 1.85, -.35), (.4, 2.75, -1.95)]; quill = [(0, .72), (.4, .92), (.7, 1.), (1, .93)]; rows, across = 3.0, 4.2; wing_wide = .36
    comb = dict(blade=[([(0, 4.78, 2.12), (0, 4.84, 1.95), (0, 4.80, 1.68)], (.07, .08, .06)), ([(0, 4.82, 2.08), (0, 4.98, 2.10)], (.06, .025)), ([(0, 4.84, 1.96), (0, 5.05, 1.94)], (.065, .025)), ([(0, 4.82, 1.82), (0, 5.00, 1.76)], (.06, .025)), ([(0, 4.80, 1.70), (0, 4.90, 1.60)], (.05, .02))], drops=[((.09, 4.22, 2.10), (.05, .15, .09))])
    pal = ("b07a48", "8a5a30", "4a3020", "dcb888")                       # feather, its edge, dark, pale

    def paint(self, c):
        P, t, s, r, a, th, y, z = (c[k] for k in ("P", "t", "s", "r", "a", "th", "y", "z")); base, edge, dark, pale = (wide(P, v) for v in self.pal); col = mix(base, pale, np.clip(ease(th, 1.5, 2.8) * .8 + .15 * (r - .5), 0, 1)); col = mix(col, edge, .55 * ease(np.abs(s) + .3 * t, .75, 1.1)); spot = np.exp(-((s / .42) ** 2 + ((t - .80) / .16) ** 2)) * (1 - ease(th, 1.6, 2.6)); col = mix(col, dark, .55 * spot)
        nk = ease(a, .55, .9) * (1 - ease(a, 2.0, 2.5)); str_ = np.exp(-(s / .38) ** 2); col = mix(col, mix(wide(P, "a8622c"), wide(P, "3a2418"), .8 * str_ * ease(t, .4, .9)), nk); col = mix(col, wide(P, "3e2c22"), .7 * ease(-z - 1.25, 0, .4) * (th < 1.9)); return self.head(col, c)

    def head(self, col, c):
        P, a, y, z = c["P"], c["a"], c["y"], c["z"]; col = mix(col, wide(P, "a55a2a"), ease(4.35 + .0 * z, 4.2, 4.3) * ease(y, 4.25, 4.5) * .8); face = np.hypot((z - 2.02) / .24, (y - 4.52) / .22); col = mix(col, wide(P, "b8302a"), 1 - ease(face + .08 * c["fine"], .85, 1.05)); return mix(col, wide(P, "e8d8cc"), .9 * (1 - ease(np.hypot((z - 1.76) / .07, (y - 4.42) / .10), .7, 1.)))

    def coverts(self, r, u, t, q, h, P):
        base, edge, dark, pale = (wide(P, v) for v in self.pal); col = mix(base, edge, .35 + .3 * (h - .5)); col = mix(col, dark, .75 * ease(np.abs(q) + .5 * t, .95, 1.25)); return mix(col, pale, .30 * np.exp(-(q / .15) ** 2))
    def quills(self, t, q, k, P): col = mix(wide(P, "8a5c36"), wide(P, "4a3222"), ease(t, .5, 1.) * .7 + .15 * np.sin(k * 2.4)); return mix(col, wide(P, "c49a6a"), .5 * ease(np.abs(q), .7, .95))
    def tails(self):
        out = []
        for i, u in enumerate(np.linspace(-1, 1, 12)): s = np.sign(u); k = abs(u); b = A([.16 * u, 3.32 - .25 * k, -1.35]); e = A([.55 * u, 4.55 - .95 * k ** 1.5, -2.65 + .25 * k]); out.append(([b, (b + e) / 2 + [.16 * u, .06, 0], e], .27, (s, .45, .25), [(0, .5), (.4, .85), (.85, 1.), (.95, .75), (1, .35)]))
        self.blades("Tail", out, lambda t, q, k, P: mix(mix(wide(P, "4a3426"), wide(P, "2c1f18"), ease(t, .3, 1.)), wide(P, "8a6242"), .45 * ease(np.sin(t * 26 + np.abs(q) * 3), .2, .9) * (t < .8)), lambda v, who: self.only("Tail", v), 512)


class Jago(Hen):
    name = "ayam-jago"; scale = 1.05; box = ([-1.6, 1., -2.2], [1.6, 6.2, 2.5]); nose = (0, 5.32, 2.32); eye = (.275, 5.58, 1.70); belly = 1.45; half = 1.15; spur = True; crow = True; leap = .55; bow = (38, 52, 26, -38); walk, run = (.55, .68), (2.4, .36)
    joints = dict(Hips=(0, 2.95, -.3), Chest=(0, 3.1, .5), Neck=(0, 3.75, 1.1), Neck2=(0, 4.55, 1.34), Head=(0, 5.25, 1.44), Tail=(0, 3.95, -1.15), Thigh=(.52, 2.6, .50), Shin=(.58, 1.48, -.32), Toe=(.58, .14, .05)); thick = dict(Hips=1.1, Chest=1.15, Neck=.8, Neck2=.55, Head=.45, Tail=.5, Thigh=.55)
    line = [(0, 5.5, 1.85), (0, 5.45, 1.5), (0, 4.6, 1.3), (0, 3.5, .7), (0, 3.3, -.4), (0, 4.1, -1.6)]
    trunk = [("b", (0, 2.95, .45), (1.10, 1.30, 1.45), 0), ("b", (0, 3.05, -.6), (.90, .98, 1.05), .5), ("r", [(0, 3.5, -.3), (0, 4.05, -1.45)], (.72, .36), .4), ("r", [(0, 3.45, 1.05), (0, 4.45, 1.32), (0, 5.2, 1.42)], (1.0, .62, .36), .4), ("b", (0, 5.48, 1.53), (.32, .34, .42), .12), ("r", [(.55, 2.5, .35), (.58, 1.95, .05), (.58, 1.5, -.28)], (.58, .38, .16), .3)]
    bill = [(5.42, 1.82, .14, .13, .10), (5.40, 2.0, .115, .11, .075), (5.36, 2.18, .07, .065, .04), (5.27, 2.32, .012, .012, .01)]; nostril = (.25, 5.47); toe = .95; shank = .12; toe_r = .095
    wing = [(.9, 3.75, .95), (.9, 4.0, -.35), (.9, 2.35, -.4), (.4, 3.35, -1.95)]
    comb = dict(blade=[([(0, 5.76, 1.92), (0, 5.88, 1.65), (0, 5.84, 1.32), (0, 5.66, 1.10)], (.09, .12, .11, .06)), ([(0, 5.82, 1.88), (0, 6.02, 1.96)], (.08, .03)), ([(0, 5.92, 1.74), (0, 6.24, 1.77)], (.09, .03)), ([(0, 5.95, 1.57), (0, 6.34, 1.53)], (.10, .03)), ([(0, 5.92, 1.40), (0, 6.26, 1.28)], (.09, .03)), ([(0, 5.86, 1.24), (0, 6.04, 1.06)], (.08, .03))], drops=[((.12, 5.02, 1.84), (.065, .30, .17)), ((.10, 5.22, 1.80), (.08, .16, .14))])

    def paint(self, c):
        P, t, s, r, a, th, y, z, q = (c[k] for k in ("P", "t", "s", "r", "a", "th", "y", "z", "q")); w = .16 * c["fine"]; col = mix(wide(P, "1a3231"), wide(P, "27504a"), np.clip(.5 * r + .35 * c["broad"], 0, 1)); col = mix(col, wide(P, "101a1c"), .6 * ease(np.abs(s) + .3 * t, .8, 1.15)); col = mix(col, wide(P, "2a211d"), ease(2.3 - y, 0, .6))
        k = np.maximum(ease(-.35 * z + 1.02 * (y - 3.55) + w - .5 * ease(z, .8, 1.8), -.1, .5), ease(y - 3.55 - .55 * ease(z, 1.2, 2.0) + 1.5 * w, 0, .4) * (z > .2)); strand = hairlike(P); hack = mix(mix(wide(P, "d8872c"), wide(P, "a84a16"), ease(4.7 - y, 0, 1.3)), wide(P, "5a2210"), .55 * strand); col = mix(col, hack, k); return self.head(col, c)
    def head(self, col, c):
        P, y, z = c["P"], c["y"], c["z"]; col = mix(col, wide(P, "d07a28"), .7 * ease(y, 5.1, 5.4)); f = np.hypot((z - 1.74) / .30, (y - 5.44) / .28); col = mix(col, wide(P, "b9282a"), 1 - ease(f + .08 * c["fine"], .85, 1.05)); return mix(col, wide(P, "efe2d8"), .9 * (1 - ease(np.hypot((z - 1.42) / .08, (y - 5.30) / .13), .7, 1.)))
    def coverts(self, r, u, t, q, h, P):
        col = mix(wide(P, "a8401a"), wide(P, "6a2412"), np.clip(.4 + .6 * (h - .3), 0, 1)); g = ease(r + .1 * (h - .5), .58, .66); col = mix(col, mix(wide(P, "1f4a48"), wide(P, "2f6a5c"), h), g); return mix(col, wide(P, "1a1210"), .6 * ease(np.abs(q) + .5 * t, 1.0, 1.3))
    def quills(self, t, q, k, P): return mix(mix(wide(P, "9a4a1e"), wide(P, "5a2a16"), .5 + .3 * np.sin(k * 2.)), wide(P, "1c1a1a"), np.maximum(ease(k * 1., 6, 9), .5 * ease(-q, .1, .6)))
    def tails(self):
        out = []; rng = np.random.default_rng(4); shape = [(0, .5), (.3, .9), (.75, 1.), (.92, .6), (1, .12)]
        for i in range(16):                                         # sickles: up, over and down behind
            s = 1 if i % 2 else -1; k = (i // 2) / 7; j = rng.uniform(-.06, .06); up = 6.15 - 1.75 * k + j; back = -4.15 + 1.35 * k + 2 * j; x = s * (.05 + .38 * k); b = A([s * .10, 4.05 - .25 * k, -1.25]); out.append(([b, [x * .7, (b[1] + up) / 2 + .38, -1.62 + .05 * k], [x, up, -2.35 + .35 * k], [x * 1.3, up - .28 - .1 * k, -3.25 + .75 * k], [x * 1.6, up - 1.75 + .55 * k, back]], .20 - .03 * k, (s * .9, .25, 0), shape))
        self.blades("Tail", out, lambda t, q, k, P: mix(wide(P, "12302e"), wide(P, "2c6a5a"), .75 * np.exp(-((np.abs(q) - .35) / .25) ** 2) * ease(t, .1, .4)), lambda v, who: self.only("Tail", v), 1024, rough=.38)
        fl = []
        for i in range(18):                                         # pointed saddle feathers hang over the root of the tail and the wing tips
            s = 1 if i % 2 else -1; k = (i // 2) / 8; y = 4.18 - .75 * k; x = s * (.12 + .60 * k); z = -1.05 + .25 * k; fl.append(([[x * .8, y, z], [x * 1.12, y - .12 - .1 * k, z - .55], [x * 1.25, y - .62 - .15 * k, z - 1.0]], .13, (s * (.4 + k), .8, -.2), [(0, .6), (.4, 1.), (.8, .55), (1, .05)]))
        self.blades("Saddle", fl, lambda t, q, k, P: mix(mix(wide(P, "d08a34"), wide(P, "a04a18"), .5 + .5 * np.sin(k * 2.7)), wide(P, "e8dcc8"), .5 * (k < 5) * ease(t, .1, .5)), lambda v, who: .6 * self.only("Tail", v) + .4 * self.only("Hips", v), 512)


def hairlike(P): return ease(waves(P * [1, .25, .55], (7., 7., 7.), 31), .1, .7)


class Chick(Bird):
    """Three to choose from: cream, striped brown, yellow."""
    scale = .27; fuzz = True; tris = 9000; step = .042; box = ([-1.4, .4, -1.9], [1.4, 3.7, 1.9]); nose = (0, 2.72, 1.72); eye = (.50, 2.88, 1.02); gaze = (.88, .10, .46); eye_r = .13; iris = ("22150e", "0a0605"); pupil = (.8, .8); lid = "e8cc80"; belly = .72; sit_y = .12; half = .95; flies = False; leap = .7; bob = 9; bow = (46, 28, 16, 0); relief = .3; preen = (40, 40, 35, 22); walk, run = (.16, .36), (.75, .24); gloss = .95
    joints = dict(Hips=(0, 1.55, -.45), Chest=(0, 1.65, .1), Neck=(0, 1.95, .45), Neck2=(0, 2.25, .60), Head=(0, 2.5, .70), Tail=(0, 1.9, -1.1), Thigh=(.42, 1.35, .22), Shin=(.46, .74, -.28), Toe=(.46, .10, -.02)); thick = dict(Hips=.95, Chest=.95, Neck=.8, Neck2=.7, Head=.7, Tail=.4, Thigh=.4)
    line = [(0, 2.8, 1.2), (0, 2.8, .8), (0, 2.2, .4), (0, 1.7, -.4), (0, 2.0, -1.4)]
    trunk = [("b", (0, 1.60, -.15), (.92, .88, 1.05), 0), ("b", (0, 1.72, -.85), (.62, .62, .72), .5), ("r", [(0, 1.95, .2), (0, 2.75, .78)], (.72, .55), .4), ("b", (0, 2.80, .82), (.62, .58, .64), .2), ("r", [(.44, 1.2, .1), (.46, .76, -.22)], (.34, .13), .25)]
    bill = [(2.70, 1.36, .15, .13, .10), (2.69, 1.50, .115, .10, .075), (2.68, 1.62, .06, .055, .035), (2.67, 1.72, .012, .012, .01)]; nostril = (.3, 2.75); beak_colour = ("e09a50", "c87838"); leg_colour = ("e8a050", "c47c34"); shank = .085; toe = .62; toe_r = .065; claw = "b08a60"
    wing = [(.8, 1.95, .30), (.8, 2.12, -.25), (.8, 1.35, -.25), (.6, 1.68, -1.0)]; tips = 5; wing_wide = .20; quill = [(0, .75), (1, .85)]; covert = .80; wing_x = .35; cols = ("efe0a8", "e2cc84", "f6edcc")
    def paint(self, c): a, b, l = (wide(c["P"], v) for v in self.cols); col = mix(a, b, np.clip(.4 + .6 * c["broad"] + .3 * c["fur"] * .5, 0, 1) * (1 - ease(c["th"], 1.4, 2.4))); return mix(col, l, .7 * ease(c["th"], 1.6, 2.8))
    def coverts(self, r, u, t, q, h, P): a, b, l = (wide(P, v) for v in self.cols); return mix(mix(a, b, .5), l, .5 * ease(r, .5, 1.))
    def quills(self, t, q, k, P): a, b, l = (wide(P, v) for v in self.cols); return mix(b, l, .4)


class Krem(Chick): name = "anak-ayam-krem"
class Kuning(Chick): name = "anak-ayam-kuning"; cols = ("eec04a", "dda22e", "f6d880"); lid = "e8b848"
class Belang(Chick):
    name = "anak-ayam-belang"; cols = ("b48c60", "7a5030", "e6d2ae"); lid = "c09868"; beak_colour = ("c08a50", "8a5a34"); scale = .255
    def paint(self, c):
        col = Chick.paint(self, c); P, y, z, q, th = c["P"], c["y"], c["z"], c["q"], c["th"]; w = .05 * c["fine"]; dark = wide(P, "4a2c1a"); up = 1 - ease(th, 1.3, 1.9); st = np.maximum(1 - ease(q + w, .10, .19), np.exp(-((q + w - .42) / .11) ** 2)) * up * ease(c["N"][..., 1] + .5 * (z < 0), .0, .4); col = mix(col, dark, .85 * st); return mix(col, dark, .7 * np.exp(-((y - 2.86 - .1 * (z - 1.)) / .06) ** 2) * (z < .95) * (z > .35) * (q > .35))


ALL = {k.name: k for k in (Jago, Hen, Krem, Belang, Kuning)}
