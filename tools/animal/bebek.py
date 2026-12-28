"""Ducks: the brown village duck, the white one and a duckling. Built by unggas.py."""
import numpy as np
from unggas import A, Bird, ease, hexa, mix, waves, wide


class Jawa(Bird):
    name = "bebek-jawa"; scale = 1.02; box = ([-1.5, .4, -2.6], [1.5, 5.0, 2.9]); nose = (0, 3.86, 2.98); eye = (.315, 4.32, 1.96); iris = ("3a2414", "160c06"); eye_r = .10; gaze = (.93, .12, .34); belly = .80; sit_y = .12; half = 1.; flies = False; leap = .4; bob = 7; bow = (30, 58, 34, -34); preen = (66, 66, 44, 26); waddle = 8; web = 1; walk, run = (.35, .62), (1.3, .36); lid = "8a6a50"; ring_eye = None
    joints = dict(Hips=(0, 1.75, -.35), Chest=(0, 1.95, .4), Neck=(0, 2.5, 1.15), Neck2=(0, 3.3, 1.45), Head=(0, 4.0, 1.62), Tail=(0, 1.55, -1.5), Thigh=(.50, 1.45, .35), Shin=(.55, .76, -.22), Toe=(.58, .12, .05)); thick = dict(Hips=1.05, Chest=1.05, Neck=.75, Neck2=.5, Head=.45, Tail=.5, Thigh=.42)
    line = [(0, 4.35, 2.3), (0, 4.3, 1.8), (0, 3.3, 1.45), (0, 2.3, .9), (0, 1.9, -.4), (0, 1.35, -2.1)]; smooth = 1.6
    trunk = [("b", (0, 2.0, .45), (1.02, 1.08, 1.50), 0), ("b", (0, 1.75, -.7), (.92, .88, 1.25), .5), ("r", [(0, 1.7, -1.0), (0, 1.42, -2.05)], (.62, .20), .4), ("r", [(0, 2.35, 1.15), (0, 3.2, 1.45), (0, 4.1, 1.62)], (.78, .44, .33), .45), ("b", (0, 4.22, 1.80), (.36, .37, .48), .12), ("r", [(.52, 1.35, .22), (.55, .95, -.08), (.55, .76, -.2)], (.40, .24, .13), .25)]
    bill = [(4.10, 2.14, .19, .19, .10), (4.02, 2.40, .175, .11, .07), (3.94, 2.72, .20, .065, .05), (3.88, 2.92, .18, .045, .035), (3.86, 3.0, .08, .02, .02)]; nostril = (.30, 4.13); beak_colour = ("6e7038", "4a4c2c"); leg_colour = ("d8742c", "a8501c"); shank = .115; toe = .92; toe_r = .075; claw = "5a4030"
    wing = [(.9, 2.55, .85), (.9, 2.65, -.5), (.9, 1.45, -.5), (.4, 1.72, -2.15)]; quill = [(0, .75), (.4, .95), (.7, 1.), (1, .93)]; wing_wide = .34; rows, across = 3.2, 4.6; pal = ("9a7250", "6a4830", "4a3224", "c0a080")

    def paint(self, c):
        P, t, s, r, a, th, y, z = (c[k] for k in ("P", "t", "s", "r", "a", "th", "y", "z")); base, edge, dark, pale = (wide(P, v) for v in self.pal); col = mix(base, pale, .5 * ease(th, 1.4, 2.8)); body = ease(a, 1.9, 2.6); col = mix(col, dark, .75 * body * np.exp(-((s / .45) ** 2 + ((t - .66) / .22) ** 2))); col = mix(col, pale, .5 * body * ease(t + .3 * np.abs(s), .92, 1.1)); up = ease(3.2 - .0 * z - y, -.2, .3)
        col = mix(col, mix(wide(P, "8a6548"), wide(P, "745238"), np.clip(.5 + .8 * c["fine"], 0, 1)), 1 - up); col = mix(col, wide(P, "4a3224"), .65 * ease(y - 4.32 + .1 * c["fine"], 0, .1)); col = mix(col, wide(P, "4a3224"), .6 * np.exp(-((y - 4.32) / .05) ** 2) * (np.abs(P[..., 0]) > .15)); return mix(col, wide(P, "e6d8c4"), .8 * np.exp(-((y - 3.12 + .25 * (z - 1.4)) / .07) ** 2) * (z > 1.15) * (z < 2.1))
    def coverts(self, r, u, t, q, h, P): base, edge, dark, pale = (wide(P, v) for v in self.pal); col = mix(base, edge, .5 + .3 * (h - .5)); col = mix(col, dark, .5 * np.exp(-((q / .5) ** 2 + ((t - .65) / .22) ** 2))); return mix(col, pale, .75 * ease(np.abs(q) + .5 * t, .98, 1.25))
    def quills(self, t, q, k, P): col = mix(wide(P, "6a4a34"), wide(P, "3e2a20"), ease(t, .4, 1.)); col = mix(col, wide(P, "1f3a48"), .8 * (k >= 3) * (k <= 6) * (t < .75)); return mix(col, wide(P, "c8ac8c"), .55 * ease(np.abs(q), .72, .95))
    def tails(self): self.blades("Tail", self.stack(9, (0, 1.52, -1.6), (0, 1.32, -2.72), .55, .20, tent=.35), lambda t, q, k, P: mix(mix(wide(P, "7a5840"), wide(P, "4a3226"), ease(t, .2, .8)), wide(P, "c8ac8c"), .6 * ease(np.abs(q), .7, .95)), lambda v, who: self.only("Tail", v), 512)


class Putih(Jawa):
    name = "bebek-putih"; scale = 1.08; box = ([-1.7, .4, -2.8], [1.7, 5.0, 2.7]); nose = (0, 3.72, 2.60); eye = (.355, 4.26, 1.52); belly = .78; half = 1.2; lid = "e8e2d4"; waddle = 10; relief = .45
    joints = dict(Hips=(0, 1.9, -.35), Chest=(0, 2.1, .4), Neck=(0, 2.7, .95), Neck2=(0, 3.4, 1.15), Head=(0, 3.95, 1.22), Tail=(0, 2.05, -1.7), Thigh=(.56, 1.5, .35), Shin=(.62, .76, -.22), Toe=(.64, .12, .05)); thick = dict(Hips=1.2, Chest=1.2, Neck=.8, Neck2=.6, Head=.5, Tail=.5, Thigh=.45)
    line = [(0, 4.35, 1.9), (0, 4.3, 1.4), (0, 3.4, 1.12), (0, 2.5, .7), (0, 2.2, -.5), (0, 2.25, -2.2)]
    trunk = [("b", (0, 2.05, .25), (1.22, 1.24, 1.62), 0), ("b", (0, 1.95, -.85), (1.08, 1.0, 1.25), .5), ("r", [(0, 2.0, -1.2), (0, 2.18, -2.2)], (.72, .22), .4), ("r", [(0, 2.6, .85), (0, 3.4, 1.15), (0, 4.05, 1.24)], (.88, .55, .42), .45), ("b", (0, 4.17, 1.38), (.41, .42, .52), .12), ("r", [(.58, 1.4, .22), (.62, .98, -.06), (.62, .76, -.2)], (.46, .27, .14), .25)]
    bill = [(4.05, 1.74, .22, .22, .12), (3.95, 2.0, .20, .13, .08), (3.84, 2.32, .23, .075, .055), (3.76, 2.54, .20, .05, .04), (3.73, 2.62, .09, .02, .02)]; nostril = (.30, 4.07); beak_colour = ("eb9a34", "d07a24"); leg_colour = ("ec8a2c", "c4641c")
    wing = [(1.1, 2.75, .75), (1.1, 2.95, -.55), (1.1, 1.65, -.55), (.4, 2.25, -2.15)]
    def paint(self, c): P, t, s = c["P"], c["t"], c["s"]; return mix(wide(P, "f3efe6"), wide(P, "ddd5c6"), np.clip(.25 + .4 * c["broad"], 0, 1) + .25 * ease(np.abs(s) + .4 * t, .9, 1.2) * ease(c["a"], 1.9, 2.6))
    def coverts(self, r, u, t, q, h, P): return mix(wide(P, "f5f1e9"), wide(P, "d8d0c2"), .5 * ease(np.abs(q) + .5 * t, 1., 1.3))
    def quills(self, t, q, k, P): return mix(wide(P, "f3eee5"), wide(P, "d4ccbe"), .5 * ease(np.abs(q), .6, 1.))
    def tails(self):
        out = self.stack(9, (0, 2.18, -1.7), (0, 2.42, -2.85), .60, .22, tent=.3) + [([[x, 2.35, -1.95], [x * 1.4, 2.62, -2.35], [x * 1.6, 2.95, -2.55], [x * 1.2, 3.05, -2.30]], .10, (0, .4, -.9), [(0, .6), (.5, 1.), (1, .3)]) for x in (-.09, .09)]; self.blades("Tail", out, lambda t, q, k, P: mix(wide(P, "f3eee5"), wide(P, "d6cec0"), .5 * ease(np.abs(q), .6, 1.)), lambda v, who: self.only("Tail", v), 512)


class Meri(Bird):
    name = "anak-bebek"; scale = .36; fuzz = True; relief = .3; tris = 9000; step = .042; box = ([-1.4, .4, -2.2], [1.4, 3.9, 2.2]); nose = (0, 2.68, 1.95); eye = (.485, 2.98, 1.02); gaze = (.88, .10, .46); eye_r = .12; iris = ("22150e", "0a0605"); pupil = (.8, .8); lid = "d8b850"; belly = .62; sit_y = .10; half = .95; flies = False; leap = .5; bob = 7; bow = (40, 34, 24, -12); preen = (48, 46, 36, 22); walk, run = (.18, .40), (.70, .26); gloss = .95; web = 1; waddle = 9
    joints = dict(Hips=(0, 1.45, -.5), Chest=(0, 1.6, .1), Neck=(0, 1.95, .5), Neck2=(0, 2.35, .64), Head=(0, 2.62, .70), Tail=(0, 1.55, -1.35), Thigh=(.42, 1.15, .22), Shin=(.46, .62, -.20), Toe=(.48, .10, .02)); thick = dict(Hips=.95, Chest=.95, Neck=.75, Neck2=.6, Head=.65, Tail=.4, Thigh=.38)
    line = [(0, 2.9, 1.3), (0, 2.9, .8), (0, 2.3, .5), (0, 1.75, -.2), (0, 1.6, -.9), (0, 1.75, -1.8)]
    trunk = [("b", (0, 1.50, -.15), (.90, .86, 1.20), 0), ("b", (0, 1.50, -1.0), (.66, .60, .85), .5), ("r", [(0, 1.5, -1.3), (0, 1.68, -1.85)], (.36, .14), .3), ("r", [(0, 1.9, .35), (0, 2.8, .74)], (.66, .46), .4), ("b", (0, 2.88, .82), (.55, .52, .62), .2), ("r", [(.44, 1.05, .1), (.46, .64, -.16)], (.34, .13), .25)]
    bill = [(2.80, 1.34, .22, .19, .10), (2.75, 1.54, .19, .11, .07), (2.70, 1.76, .20, .065, .05), (2.68, 1.92, .16, .04, .035), (2.67, 1.97, .07, .02, .02)]; nostril = (.32, 2.84); beak_colour = ("e09048", "b8682c"); leg_colour = ("e08a40", "b8642c"); shank = .09; toe = .72; toe_r = .062; claw = "8a6040"
    wing = [(.8, 1.80, .30), (.8, 1.95, -.30), (.8, 1.25, -.30), (.6, 1.5, -1.1)]; tips = 5; wing_wide = .20; quill = [(0, .75), (1, .85)]; covert = .80; wing_x = .35
    def paint(self, c):
        P, y, z, q, th = c["P"], c["y"], c["z"], c["q"], c["th"]; w = .06 * c["fine"]; yel, dark = wide(P, "ecd070"), mix(wide(P, "6a5a30"), wide(P, "4a3e22"), .5 + .5 * c["fur"]); col = mix(yel, wide(P, "d8b850"), np.clip(.4 + .6 * c["broad"], 0, 1)); body = ease(.6 * c["N"][..., 1] + .9 * (y - 1.6) + 2 * w, -.05, .30) * ease(.45 - z + .5 * (1.9 - y) + w, 0, .4); spot = np.maximum(*(np.exp(-(((q - .42) / .24) ** 2 + ((z - z0) / .24) ** 2)) for z0 in (-.45, -1.35))); col = mix(col, dark, .85 * body * (1 - .95 * spot)); crown = ease(.42 - q - .30 * ease(z, .9, 1.4) + w, 0, .12) * ease(y - 1.9, 0, .4) * ease(.55 * c["N"][..., 1] - c["N"][..., 2] * .6 + .25, 0, .25); col = mix(col, dark, .8 * crown)
        return mix(col, dark, .85 * np.exp(-((y - 2.96 - .02 * z + w) / .055) ** 2) * (q > .22) * (z > .3))
    def coverts(self, r, u, t, q, h, P): return mix(wide(P, "6e5e34"), wide(P, "e0c464"), np.maximum(ease(r, .75, .95), .6 * ease(.18 - u, 0, .2)))
    def quills(self, t, q, k, P): return mix(wide(P, "d8bc5c"), wide(P, "8a7440"), .3)


ALL = {k.name: k for k in (Jawa, Putih, Meri)}
