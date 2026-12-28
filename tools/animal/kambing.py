"""Goats: kambing kacang, etawa with its long ears, and a kid. Built by kaki4.py; decimetres."""
import numpy as np
from kaki4 import A, Beast, ease, hexa, mix, tube, unit, ball

wide = lambda P, c: np.broadcast_to(hexa(c), P.shape)


class Goat(Beast):
    throat = (0, 5.25, 2.75); kind = "hoof"; toes = "hoof"; back = 5.6; width = 1.7; join = .3; foot_r = .24; foot_out = (.10, .10); foot_k = .09; tail_k = .14; rim = 1.22; relief = .5; streak = .07; gloss = .84; arm_top = (3.7, 4.8); leg_top = (4.2, 5.3); head_from = (.72, 1.05); fur_len, fur_fine = .40, .022; lid = "8a5230"
    nose = (0, 6.05, 5.85); crown = (0, 9.0, 4.2); eye = (.37, 6.80, 4.78); gaze = (.80, .06, .58); eye_r = .145; pupil = (.56, .34); iris = ("8a5a24", "3a220e"); mouth = ((.24, 6.02, 5.05), (0, 5.90, 5.74)); hoof_colour = "3a302a"; tris = 28000
    joints = dict(Hips=(0, 4.9, -2.3), Spine=(0, 4.95, -.6), Chest=(0, 4.9, 1.1), Neck=(0, 5.0, 2.4), Head=(0, 6.55, 3.9), Arm=(.62, 3.6, 1.9), Fore=(.60, 2.25, 2.1), Hand=(.58, .66, 2.03), Thigh=(.62, 4.5, -2.35), Shin=(.76, 3.2, -1.8), Hock=(.62, 2.15, -2.92), Toe=(.60, .66, -2.74))
    thick = dict(Hips=1.15, Spine=1.35, Chest=1.4, Neck=.85, Head=.95, Arm=.5, Fore=.32, Hand=.28, Thigh=.66, Shin=.42, Hock=.28, Toe=.28)
    tail_path = [(0, 5.15, -3.1), (0, 5.42, -3.32), (0, 5.72, -3.42), (0, 5.98, -3.42), (0, 6.2, -3.33), (0, 6.38, -3.18), (0, 6.5, -3.0)]; tail_r = (.18, .19, .20, .19, .16, .11, .04)
    trunk = [("b", (0, 4.05, 1.1), (.84, 1.32, 1.7), 0), ("b", (0, 3.9, -.5), (.97, 1.28, 1.7), .5), ("b", (0, 4.3, -2.2), (.80, 1.08, 1.1), .5), ("r", [(0, 5.12, 1.5), (0, 5.02, 0), (0, 5.08, -2.4)], (.42, .40, .40), .4), ("r", [(0, 4.6, 1.9), (0, 5.5, 2.85), (0, 6.45, 3.75)], (.95, .66, .50), .4), ("b", (0, 3.7, 2.3), (.52, .85, .6), .4)]
    skull = [("r", [(0, 6.95, 4.25), (0, 6.6, 4.85), (0, 6.15, 5.45)], (.45, .35, .25), 0), ("b", (0, 7.0, 4.4), (.45, .39, .48), .2), ("b", (.14, 6.5, 4.45), (.27, .40, .48), .2), ("r", [(.12, 6.3, 4.5), (.05, 5.98, 5.35)], (.21, .16), .16), ("b", (0, 6.05, 5.5), (.27, .23, .26), .14), ("r", [(.15, 7.1, 4.75), (.38, 6.97, 4.72)], (.12, .11), .14)]
    legs = [("b", (.5, 3.9, 1.8), (.38, 1.1, .7), .3), ("r", [(.6, 3.3, 1.9), (.6, 2.3, 2.1), (.58, 1.4, 2.05), (.58, .8, 2.03), (.58, .45, 2.10)], (.42, .27, .17, .19, .19), .2), ("b", (.55, 3.9, -2.3), (.45, 1.2, .9), .3), ("r", [(.68, 3.3, -2.1), (.68, 2.7, -2.55), (.62, 2.1, -2.9), (.6, 1.3, -2.82), (.6, .8, -2.74), (.6, .45, -2.66)], (.55, .36, .23, .175, .195, .19), .2)]
    ear = [((.40, 6.95, 4.12), (.3, -.1, .95)), ((.82, 7.08, 4.0), (.3, -.2, .93)), ((1.34, 7.02, 4.02), (.2, -.2, .95))]; ear_shape = [(0, .5), (.25, .9), (.55, 1.), (.85, .5), (1, .08)]; ear_wide = .25; ear_cup = .11; ear_tip = 0; ear_colour = ("9a5c34", "e4bba4")
    horns = [(.19, 7.28, 4.25), (.30, 7.75, 4.08), (.44, 8.15, 3.72), (.62, 8.36, 3.25)]; horn_r = .14; ring = .10; rings = 11; horn_colour = ("6a5d50", "3a322c"); lip = staticmethod(lambda z: np.interp(z, [5., 5.3, 5.6, 5.8], [6.05, 5.96, 5.91, 5.92])); graze = (22, 72, -16); beard = .75; beard_colour = (.80, .74, .64)
    rest = (1.12, .02, -.10, .50); lie_tail = {}; walk, run = (.95, .72), (3.8, .42); muzzle = "3a2a24"

    def motion(self):
        return dict(kind="hoof", size=self.back / 5 * 2.05, scale=self.scale, leg=self.joints["Thigh"][1] - self.joints["Toe"][1], knees=True, walk=self.walk, run=self.run, swish=.3, graze=self.graze, tail=dict(rest=self.rest, bend=self.lie_tail))

    def face(self, a, c):
        Q, hd = c["Q"], c["head"]; q, y, z = np.moveaxis(Q, -1, 0); line = np.exp(-((y - self.lip(z)) / .016) ** 2) * (z > 5.) * hd; line = np.maximum(line, np.exp(-(q / .012) ** 2) * (y < 6.06) * (y > 5.91) * (z > 5.6) * hd)
        n = ease(-ball(Q, (0, 6.10, 5.78), (.15, .085, .11)), -.01, .015) * hd; a = mix(a, hexa(self.muzzle), .8 * n); hole = np.exp(-(((q - .085) / .035) ** 2 + ((y - 6.12 - .5 * (q - .085)) / .020) ** 2)) * (z > 5.6) * hd; return a * (1 - .75 * line)[..., None] * (1 - .8 * hole)[..., None], np.maximum(n, line)

    def beard_(self):
        if not self.beard: return
        rng = np.random.default_rng(3); parts = []
        for i in range(16):
            x, z = rng.uniform(-.10, .10), rng.uniform(5.10, 5.45); t = np.linspace(0, 1, 9); l = self.beard * rng.uniform(.65, 1.) * (1 - 1.2 * abs(x)); p = np.stack([x * (1 + .3 * t - .9 * t ** 2), 5.95 - l * t, z - .12 * t + .22 * t ** 2 - (z - 5.25) * .6 * t], -1); parts.append(tube(np.array([self.h(q) for q in p]), .058 * self.hs * (1 - t) ** .6 + .004, 6))
        self.add("Beard", parts, self.beard_colour, .9, w=lambda v: self.only("Head", v))

    def necklace(self, colour, r=.055, bell=None, twist=True):
        c, d, k, ax = self.round(self.throat, (0, .78, .62), 3., 90); m = np.arange(90) * 2 * np.pi / 90; line = c + d * (k + r * .8)[:, None]
        for s in (0, np.pi): self.rope("Rope", line + (d * np.cos(m * 30 + s)[:, None] + ax * np.sin(m * 30 + s)[:, None]) * r * .42, r * .72, colour, closed=True, segs=6)
        i = (line[:, 2] - .4 * line[:, 1]).argmax(); p = line[i]
        if bell: self.bell(p + [0, -.12, .16], .27); return
        t = np.linspace(0, 1, 8)[:, None]; s = np.linspace(0, 2 * np.pi, 12, endpoint=False); self.rope("Rope", p + np.stack([np.cos(s), .5 * np.sin(s * 2), np.sin(s)], -1) * r * 1.4, r, colour, closed=True); w = lambda v: np.repeat(self.near(p[None]), len(v), 0)
        for x in (-1, 1): self.rope("Rope", self.onto(p + t * [x * .16, -.55 - .08 * x, .05], r * .9), r * .7, colour, w)


class Kacang(Goat):
    name = "kambing-kacang"
    def paint(self, c):
        P, y, z, q, N = c["P"], c["y"], c["z"], c["q"], c["N"]; Q, hd = c["Q"], c["head"]; s, on = c["tail"]; w = .10 * c["fine"] + .05 * c["fur"]; a = mix(wide(P, "a4663c"), wide(P, "84491f"), np.clip(.4 + .5 * c["broad"], 0, 1)); from tailor import waves; side = np.stack([P[..., 0] * 1.6, y, z], -1)
        blot = waves(side, (.34,) * 3, 41); k = ease(blot + .8 * w - .22, 0, .10) * (z < 1.3) * (z > -2.7) * ease(y - 2.6, 0, .4) * (1 - on); k = np.maximum(k, ease(2.95 - y + w, 0, .3) * (np.abs(z + .3) < 1.6)); k = np.maximum(k, ease(1.35 - y + w, 0, .25) * (1 - on)); k = np.maximum(k, on * ease(-N[..., 2], .1, .5)); k = np.maximum(k, ease(-N[..., 2], .55, .8) * ease(.36 - q + w, 0, .12) * (z < -2.4) * (1 - on))
        g, h = Q[..., 1], Q[..., 2]; k = np.maximum(k, hd * ease(.085 + .10 * ease(5.4 - h, 0, .8) * 0 - Q[..., 0] + .3 * w, 0, .05) * (h > 4.5)); k = np.maximum(k, hd * .95 * ease(h - 5.45 + .5 * w, 0, .12)); return mix(a, wide(P, "efe7da"), np.clip(k, 0, 1))
    def extras(self): self.beard_(); self.necklace((.06, .15, .28))


class Etawa(Goat):
    name = "kambing-etawa"; scale = 1.14; fluff = .020; lock = .9; lid = "2a2320"; iris = ("7a4a1c", "2c180a"); beard = 1.05; beard_colour = (.045, .035, .03); muzzle = "1c1614"; horn_r = .15; horns = [(.20, 7.26, 4.22), (.34, 7.62, 3.95), (.56, 7.74, 3.42), (.84, 7.52, 2.98)]; ear_colour = ("4a3020", "9a6a54"); width = 1.9
    ear = [((.38, 7.0, 4.10), (.4, -.3, .85)), ((.60, 6.92, 4.18), (-.3, -.8, .5)), ((.70, 6.35, 4.34), (-.96, -.1, .2)), ((.70, 5.70, 4.46), (-.96, .0, .25)), ((.62, 5.10, 4.58), (-.96, .1, .25))]; ear_shape = [(0, .5), (.25, .8), (.65, 1.), (.88, .7), (1, .15)]; ear_wide = .27; ear_cup = .06
    fluffy = lambda self, v: ease(v[:, 1], 1.5, 2.6) * (1 - .85 * ease(v[:, 2] + .4 * (v[:, 1] - 6), 3.4, 3.9)) * (1 - np.exp(-((v - [0, 5.25, 2.75]) @ [0, .783, .622] / .22) ** 4) * (v[:, 2] > 1.))
    def paint(self, c):
        P, y, z = c["P"], c["y"], c["z"]; Q, hd = c["Q"], c["head"]; w = .22 * c["fine"] + .20 * c["fur"]; a = mix(wide(P, "eeeae2"), wide(P, "d5cdbf"), np.clip(.35 + .5 * c["broad"] + .4 * c["fur"], 0, 1)); k = np.maximum(ease(z + .55 * (y - 5.) - 2.15 + w, 0, .25) * ease(y - 3.4 - w, 0, .5), hd)
        k = np.maximum(k, np.exp(-((y - 2.2 + .3 * w) / .30) ** 2) * ease(c["N"][..., 2], .0, .5) * (z > 1.)); k = np.maximum(k, .9 * np.exp(-((y - 1.75 + .3 * w) / .35) ** 2) * (z < -2.) * ease(c["N"][..., 2], -.2, .4)); return mix(a, mix(wide(P, "2b2421"), wide(P, "3f322b"), np.clip(.4 + .6 * c["broad"], 0, 1)), np.clip(k, 0, 1))
    def extras(self): self.beard_(); self.necklace((.36, .19, .06), bell=True)


def small(p):
    """A place on the grown goat's head, on the kid's: lower, further back, a short muzzle and a round forehead."""
    x, y, z = p; return (x * (1 + .16 * (z < 4.6)), y - .42, (z if z < 4.5 else 4.5 + .60 * (z - 4.5)) - 1.05)


near = lambda *p: tuple((x, y, .80 * z) for x, y, z in p)            # a kid's trunk is short: four fifths of the grown one's length


class Cempe(Goat):
    name = "anak-kambing"; scale = .56; hs = 1.42; beard = 0; walk, run = (.50, .48), (2.2, .34); eye_r = .122; iris = ("4a2c14", "1c0f07"); lid = "d8b48c"; ear_colour = ("dcb48a", "ecc0ac"); ear_wide = .30; horn_r = .075; ring = 0; horns = [small(p) for p in [(.17, 7.36, 4.42), (.185, 7.48, 4.39), (.20, 7.58, 4.35), (.215, 7.66, 4.30)]]; muzzle = "c08a78"; hoof_colour = "4a3c34"; foot_r = .27; graze = (24, 64, -26); fluff = .012; lock = .6
    fluffy = lambda self, v: ease(v[:, 1], 1., 2.) * (1 - ease(v[:, 2], 2.6, 3.2)); head_from = (.60, 1.0); throat = (0, 5.12, 1.95)
    joints = {n: (x, y, .80 * z) for n, (x, y, z) in Goat.joints.items()}; joints.update(Head=(0, 6.13, 2.85), Neck=(0, 4.9, 1.75)); tail_path = [(x, y, .80 * z) for x, y, z in Goat.tail_path]
    trunk = [("b", (0, 4.05, .85), (.86, 1.30, 1.25), 0), ("b", (0, 3.95, -.35), (.92, 1.22, 1.35), .5), ("b", (0, 4.25, -1.65), (.82, 1.10, .92), .5), ("r", [(0, 5.02, 1.1), (0, 4.95, 0), (0, 4.98, -1.8)], (.44, .42, .42), .4), ("r", [(0, 4.5, 1.25), (0, 5.25, 1.95), (0, 6.0, 2.65)], (.96, .76, .66), .4), ("b", (0, 3.8, 1.6), (.58, .85, .55), .4)]
    legs = [(k, *([list(near(*a[0]))] if k == "r" else [near(a[0])[0]]), *a[1:]) for k, *a in Goat.legs]
    skull = [(k, *([[small(p) for p in a[0]]] if k == "r" else [small(a[0])]), *a[1:]) for k, *a in Goat.skull] + [("b", (0, 6.60, 3.28), (.49, .42, .50), .2), ("b", (.20, 6.30, 3.45), (.32, .36, .42), .2)]
    eye = (.435, 6.42, 3.64); gaze = (.84, .04, .54); nose, crown = small(Goat.nose), (0, 8.6, 3.2); mouth = tuple(small(p) for p in Goat.mouth); ear = [((.40, 6.62, 3.10), (.3, -.1, .95)), ((.80, 6.92, 3.0), (.3, -.35, .90)), ((1.28, 7.10, 3.02), (.2, -.35, .92))]
    grown = staticmethod(lambda z: np.where(z + 1.05 < 4.5, z + 1.05, 4.5 + (z + 1.05 - 4.5) / .66)); lip = staticmethod(lambda z: Goat.lip(Cempe.grown(z)) - .42)
    def old(self, Q): return np.stack([Q[..., 0] / 1.08, Q[..., 1] + .42, self.grown(Q[..., 2])], -1)
    def face(self, a, c): self.lip = Goat.lip; r = Goat.face(self, a, dict(c, Q=self.old(c["Q"]))); del self.lip; return r
    def paint(self, c):
        from tailor import waves
        P, y, z = c["P"], c["y"], c["z"]; hd = c["head"]; w = .10 * c["fine"] + .05 * c["fur"]; a = mix(wide(P, "f0e4d0"), wide(P, "e2cfb2"), np.clip(.35 + .5 * c["broad"], 0, 1)); blot = waves(P * [1.6, 1, 1], (.36,) * 3, 47); k = .85 * ease(blot + .8 * w - .30, 0, .14) * (1 - hd) * ease(y - 2.6, 0, .5); Q = self.old(c["Q"]); k = np.maximum(k, .7 * hd * ease(Q[..., 0] - .16 + w, 0, .12) * ease(Q[..., 1] - 6.75 + w, 0, .2)); k = np.maximum(k, .55 * np.exp(-((y - 2.2) / .3) ** 2)); return mix(a, wide(P, "c4935f"), k)
    def extras(self): self.necklace((.38, .035, .03), .05)


ALL = {k.name: k for k in (Kacang, Etawa, Cempe)}
