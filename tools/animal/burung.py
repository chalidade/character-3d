"""Wild birds that can fly: tree sparrow, zebra dove and yellow-vented bulbul. Built by unggas.py."""
import numpy as np
from unggas import A, Bird, ease, hexa, mix, tiles, waves, wide


class Gereja(Bird):
    name = "burung-gereja"; scale = .19; box = ([-1.5, .5, -3.0], [1.5, 4.8, 2.4]); nose = (0, 3.32, 2.36); eye = (.62, 3.60, 1.32); gaze = (.90, .10, .42); eye_r = .125; iris = ("2a1a10", "0c0705"); pupil = (.8, .8); lid = "6a3a26"; belly = .85; sit_y = .14; half = 1.05; leap = 1.6; bob = 6; bow = (52, 26, 18, -8); preen = (46, 50, 40, 24); hop = True; walk, run = (.30, .24), (.9, .18); flies = True; high = 40.; beat_time = .11; level = 34; flight = 4.
    joints = dict(Hips=(0, 1.85, -.45), Chest=(0, 2.1, .2), Neck=(0, 2.7, .65), Neck2=(0, 2.98, .80), Head=(0, 3.2, .90), Tail=(0, 1.35, -1.75), Thigh=(.42, 1.45, .30), Shin=(.46, .82, -.32), Toe=(.48, .09, .05)); thick = dict(Hips=1.05, Chest=1.05, Neck=.85, Neck2=.75, Head=.8, Tail=.5, Thigh=.42)
    line = [(0, 3.55, 1.6), (0, 3.55, 1.0), (0, 2.8, .55), (0, 2.1, -.2), (0, 1.75, -1.0), (0, 1.15, -2.3)]
    trunk = [("b", (0, 2.02, .05), (.98, 1.12, 1.22), 0), ("b", (0, 1.72, -.80), (.80, .82, 1.1), .5), ("r", [(0, 1.6, -1.2), (0, 1.22, -2.2)], (.55, .22), .4), ("r", [(0, 2.5, .45), (0, 3.4, .95)], (.92, .68), .45), ("b", (0, 3.50, 1.02), (.74, .68, .78), .2), ("r", [(.44, 1.35, .15), (.46, .84, -.26)], (.36, .12), .25)]
    bill = [(3.42, 1.68, .24, .22, .17), (3.40, 1.92, .18, .17, .12), (3.36, 2.18, .09, .09, .06), (3.31, 2.38, .012, .012, .01)]; nostril = (.18, 3.52); beak_colour = ("3a322e", "221c1a"); leg_colour = ("b87a70", "94584e"); shank = .065; toe = .62; toe_r = .055; claw = "4a3630"
    wing = [(.9, 2.65, .60), (.9, 2.60, -.55), (.9, 1.50, -.55), (.4, 1.42, -2.35)]; quill = [(0, .72), (.4, .90), (.75, 1.), (1, .96)]; wing_wide = .33; rows, across = 3.4, 4.5; cover_rows = 3.4; cover_across = 4.; covert = .60; wing_x = .28; smooth = 1.7; tail = dict(n=8, base=(0, 1.32, -1.85), tip=(0, .52, -4.55), spread=.55, hw=.24)

    def paint(self, c):
        P, t, s, r, a, th, y, z, q = (c[k] for k in ("P", "t", "s", "r", "a", "th", "y", "z", "q")); w = .05 * c["fine"] + .03 * c["fur"]; col = mix(wide(P, "a07c56"), wide(P, "d8c8ac"), ease(th, 1.35, 1.9)); col = mix(col, wide(P, "ece2d0"), .6 * ease(th, 2.2, 2.9)); back = (1 - ease(th, 1.1, 1.4)) * ease(a, 1.8, 2.3); col = mix(col, wide(P, "3a281c"), .8 * back * ease(np.sin(th * 14 + 2 * w), .1, .6))
        hd = ease(y + .35 * z - 3.05 + w, 0, .12); crown = ease(y - 3.62 + .12 * (z - 1.) + w, 0, .08) * hd; nape = hd * (z < .75) * ease(.62 - z - .0 * y + w, -.1, .1); col = mix(col, wide(P, "f0e9dc"), hd); col = mix(col, wide(P, "8a4426"), np.maximum(crown, nape)); lore = np.exp(-((y - 3.52) / .11) ** 2) * ease(z + w, 1.25, 1.4) * hd; col = mix(col, wide(P, "1e1714"), .92 * lore)
        ear = 1 - ease(np.hypot((z - .88) / .17, (y - 3.22) / .19) + w, .8, 1.05); col = mix(col, wide(P, "1e1714"), .92 * ear); bib = ease(.32 - q + .3 * (y - 3.0) + w, 0, .08) * ease(y + .5 * w, 2.55, 2.7) * ease(3.36 - y, 0, .08) * (z > .9); return mix(col, wide(P, "1e1714"), .93 * bib)
    def coverts(self, r, u, t, q, h, P):
        col = mix(wide(P, "8e4e2a"), wide(P, "3a271c"), np.maximum(ease(r, .30, .42) * np.exp(-(q / .5) ** 2) * .95, .15)); col = mix(col, wide(P, "b88656"), .8 * ease(r, .35, .45) * ease(np.abs(q) + .35 * t, .85, 1.1)); return mix(col, wide(P, "efe6d6"), .9 * np.maximum(np.exp(-((r - .36) / .035) ** 2), np.exp(-((r - .66) / .03) ** 2)))
    def quills(self, t, q, k, P): return mix(mix(wide(P, "3e2c22"), wide(P, "2c201a"), t), wide(P, "b88a5c"), .85 * ease(np.abs(q), .55, .85))
    tail_c = ("5a4434", "a88460")
    def tails(self): T = self.tail; self.blades("Tail", self.stack(T["n"], T["base"], T["tip"], T["spread"], T["hw"], tent=.18), lambda t, q, k, P: self.tail_paint(t, q, k, P), lambda v, who: self.only("Tail", v), 512)
    def tail_paint(self, t, q, k, P): return mix(wide(P, self.tail_c[0]), wide(P, self.tail_c[1]), .7 * ease(np.abs(q), .6, .92))


class Perkutut(Gereja):
    name = "burung-perkutut"; scale = .27; nose = (0, 3.42, 2.05); eye = (.475, 3.62, 1.12); eye_r = .11; iris = ("a8c4d0", "6a94a8"); pupil = (.60, .60); lid = "8ab0c0"; ring_eye = "8ec0d4"; hop = False; bob = 14; walk, run = (.28, .40), (.9, .24); beat_time = .15; high = 30.; flight = 5.; bow = (46, 40, 24, -20)
    joints = dict(Gereja.joints, Neck=(0, 2.65, .60), Neck2=(0, 3.0, .74), Head=(0, 3.32, .84)); thick = dict(Gereja.thick, Neck=.75, Neck2=.55, Head=.58)
    line = [(0, 3.6, 1.5), (0, 3.6, .9), (0, 2.85, .55), (0, 2.1, -.2), (0, 1.7, -1.1), (0, 1.0, -2.6)]
    trunk = [("b", (0, 2.02, .10), (.98, 1.08, 1.22), 0), ("b", (0, 1.70, -.90), (.80, .80, 1.2), .5), ("r", [(0, 1.55, -1.3), (0, 1.05, -2.6)], (.55, .20), .4), ("r", [(0, 2.45, .45), (0, 3.0, .72), (0, 3.45, .88)], (.86, .55, .44), .45), ("b", (0, 3.56, .95), (.50, .48, .58), .15), ("r", [(.44, 1.35, .15), (.46, .84, -.26)], (.36, .12), .25)]
    bill = [(3.52, 1.46, .11, .10, .08), (3.50, 1.66, .075, .07, .05), (3.47, 1.88, .055, .055, .04), (3.41, 2.06, .012, .012, .01)]; nostril = (.25, 3.55); beak_colour = ("8aa8b4", "5a7a88"); leg_colour = ("b86a70", "8c464e")
    wing = [(.9, 2.6, .65), (.9, 2.60, -.60), (.9, 1.45, -.60), (.4, 1.25, -2.75)]; tail = dict(n=8, base=(0, 1.2, -2.0), tip=(0, .35, -5.1), spread=.50, hw=.24); tail_c = ("6a6058", "3e3632")
    def paint(self, c):
        P, t, s, r, a, th, y, z, q = (c[k] for k in ("P", "t", "s", "r", "a", "th", "y", "z", "q")); w = .06 * c["fine"]; col = mix(wide(P, "9a8c80"), wide(P, "c8a8a0"), ease(th, 1.3, 2.0)); col = mix(col, wide(P, "ddc4bc"), .7 * ease(th, 2.1, 2.9)); body = ease(a, 1.3, 1.7); bars = ease(np.sin(a * 24 + 1.2 * np.cos(th * 9)), .1, .6); side = 1 - ease(np.abs(th - 1.55), .75, 1.05); front = ease(2.35 - a, 0, .8); col = mix(col, mix(wide(P, "3a3430"), wide(P, "3a3430"), 0), .75 * body * bars * np.maximum(side * ease(4.2 - a, 0, .8), front * (1 - ease(th, 2.2, 2.7)) * .9)); hd = ease(y - 3.05 + .1 * z + w, 0, .35)
        col = mix(col, wide(P, "a8bcc8"), hd); col = mix(col, wide(P, "8a7a72"), .75 * ease(y - 3.72 + w, 0, .2) * (z < 1.2)); return mix(col, wide(P, "e0b8b4"), .55 * ease(np.pi - th, 0, .8) * 0)
    def coverts(self, r, u, t, q, h, P): col = mix(wide(P, "a0948a"), wide(P, "8c8078"), h); return mix(col, wide(P, "2e2826"), .85 * np.exp(-((t - .93 + .10 * (1 - np.abs(q))) / .09) ** 2))
    def quills(self, t, q, k, P): return mix(mix(wide(P, "8a7e76"), wide(P, "4a423e"), ease(k * 1. + 3 * t, 4, 8)), wide(P, "2e2826"), .6 * ease(np.abs(q), .75, .95))


class Kutilang(Gereja):
    name = "burung-kutilang"; scale = .24; nose = (0, 3.40, 2.32); eye = (.545, 3.60, 1.26); eye_r = .115; lid = "4a3e34"; beat_time = .13; walk, run = (.32, .28), (.95, .20); high = 33.
    joints = dict(Gereja.joints, Head=(0, 3.25, .86)); thick = dict(Gereja.thick, Head=.68)
    line = [(0, 3.6, 1.6), (0, 3.6, .95), (0, 2.85, .5), (0, 2.1, -.2), (0, 1.65, -1.1), (0, .95, -2.6)]
    trunk = [("b", (0, 2.02, .05), (.90, 1.08, 1.16), 0), ("b", (0, 1.70, -.85), (.75, .80, 1.15), .5), ("r", [(0, 1.55, -1.3), (0, 1.0, -2.5)], (.52, .22), .4), ("r", [(0, 2.45, .42), (0, 3.4, .88)], (.82, .56), .45), ("b", (0, 3.52, .98), (.60, .55, .72), .2), ("r", [(0, 3.85, 1.15), (0, 4.10, .78), (0, 4.28, .42)], (.26, .20, .04), .22), ("r", [(.44, 1.35, .15), (.46, .84, -.26)], (.36, .12), .25)]
    bill = [(3.48, 1.60, .14, .13, .10), (3.47, 1.86, .10, .10, .07), (3.44, 2.12, .06, .06, .04), (3.39, 2.34, .012, .012, .01)]; nostril = (.2, 3.53); beak_colour = ("2a2422", "181412"); leg_colour = ("4a423e", "2e2826"); claw = "1e1a18"
    wing = [(.9, 2.60, .60), (.9, 2.55, -.60), (.9, 1.45, -.60), (.4, 1.20, -2.45)]; tail = dict(n=8, base=(0, 1.15, -2.0), tip=(0, .25, -5.0), spread=.60, hw=.26); tail_c = ("6e5e42", "57482f")
    def paint(self, c):
        P, t, s, a, th, y, z, q = (c[k] for k in ("P", "t", "s", "a", "th", "y", "z", "q")); w = .06 * c["fine"] + .03 * c["fur"]; col = mix(wide(P, "80704e"), wide(P, "b4a68c"), ease(th, 1.25, 1.75)); col = mix(col, wide(P, "ece6d8"), .85 * ease(th, 1.8, 2.5)); col = mix(col, wide(P, "e8b818"), .95 * ease(-z - .55 + .5 * (1.5 - y) + w, 0, .3) * ease(th, 1.5, 1.9)); hd = ease(y + .25 * z - 3.1 + w, 0, .25); col = mix(col, wide(P, "efe9dc"), hd)
        crown = ease(y - 3.86 + .10 * (z - 1.) + w - .25 * ease(1.0 - z, 0, .5), 0, .08); col = mix(col, wide(P, "3a3028"), .92 * np.maximum(crown, .75 * hd * ease(.55 - z, 0, .25))); lore = np.exp(-((y - 3.51 + .05 * (z - 1.3)) / .075) ** 2) * ease(z + w, 1.02, 1.15) * hd; return mix(col, wide(P, "1e1815"), .92 * lore)
    def coverts(self, r, u, t, q, h, P): return mix(mix(wide(P, "7a6a48"), wide(P, "685838"), h), wide(P, "4a3e28"), .5 * ease(np.abs(q) + .5 * t, 1., 1.3))
    def quills(self, t, q, k, P): return mix(wide(P, "5e5036"), wide(P, "8a7a56"), .7 * ease(q, .5, .85))


ALL = {k.name: k for k in (Gereja, Perkutut, Kutilang)}
