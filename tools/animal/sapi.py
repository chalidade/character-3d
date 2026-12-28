"""Cattle: sapi Bali, sapi PO with its hump, and a limousin cross. Built by kaki4.py; decimetres."""
import numpy as np
from kaki4 import A, Beast, ease, hexa, join, mix, unit, tube, ball

wide = lambda P, c: np.broadcast_to(hexa(c), P.shape)


class Cow(Beast):
    kind = "hoof"; hs = 1.20; toes = "hoof"; back = 12.5; width = 4.0; join = .7; foot_r = .60; foot_out = (.22, .22); foot_k = .2; tail_k = .3; rim = 1.25; relief = .4; streak = .04; gloss = .82; arm_top = (8., 10.4); leg_top = (9.4, 12.); head_from = (.70, 1.05); step = .15; fur_len, fur_fine = .7, .045; lid = "4a2614"
    nose = (0, 10.2, 13.1); crown = (0, 16.2, 9.); eye = (.86, 12.12, 10.35); gaze = (.80, .06, .58); eye_r = .235; pupil = (.62, .46); iris = ("3a2114", "1c0f08"); mouth = ((.62, 10.15, 11.5), (0, 9.86, 13.)); tail_r = (.30, .24, .18, .16, .22, .36, .10); hoof_colour = "2a2320"
    joints = dict(Hips=(0, 11, -5.2), Spine=(0, 11, -1.5), Chest=(0, 11, 2.5), Neck=(0, 10.8, 5.3), Head=(0, 12.1, 9.0), Arm=(1.6, 7.6, 4.2), Fore=(1.6, 4.4, 4.6), Hand=(1.5, 1.35, 4.45), Thigh=(1.75, 10.2, -5.5), Shin=(2.0, 7.2, -4.5), Hock=(1.7, 5.1, -7.0), Toe=(1.6, 1.35, -6.7))
    thick = dict(Hips=3.1, Spine=3.6, Chest=3.7, Neck=2.4, Head=2., Arm=1.45, Fore=.9, Hand=.7, Thigh=2., Shin=1.25, Hock=.8, Toe=.6)
    tail_path = [(0, 11.9, -7.25), (0, 11.2, -7.95), (0, 9.9, -8.25), (0, 8.5, -8.35), (0, 7.1, -8.4), (0, 5.7, -8.45), (0, 4.4, -8.5)]
    trunk = [("b", (0, 8.50, 2.2), (2.45, 3.30, 3.9), 0), ("b", (0, 8.35, -1.3), (2.80, 3.25, 4.1), 1.), ("b", (0, 9.55, -5.2), (2.40, 2.60, 2.45), 1.), ("r", [(0, 11.3, 3.4), (0, 11.0, .4), (0, 11.15, -3.4), (0, 11.0, -6.3)], (1.05, 1.10, 1.25, 1.05), 1.), ("b", (1.35, 8.9, 3.8), (1.30, 2.9, 1.7), .7),
             ("r", [(0, 9.3, 3.8), (0, 10.2, 6.2), (0, 11.5, 8.4)], (2.55, 2.05, 1.40), 1.), ("b", (0, 7.0, 4.9), (1.45, 1.8, 1.5), .8), ("b", (0, 8.7, 6.2), (.45, 2.2, 2.1), .7), ("b", (1.55, 11.35, -4.2), (.55, .40, .7), .5)]
    skull = [("r", [(0, 12.55, 9.4), (0, 11.7, 10.8), (0, 10.6, 12.2)], (.92, .74, .58), 0), ("b", (0, 12.6, 9.7), (.98, .72, .80), .4), ("b", (.38, 11.6, 9.7), (.52, .90, .95), .4), ("r", [(.32, 11.15, 9.9), (.16, 10.25, 12.0)], (.46, .40), .4), ("b", (0, 10.30, 12.45), (.76, .58, .60), .3), ("r", [(.35, 12.78, 10.25), (.92, 12.52, 10.2)], (.26, .24), .3)]
    legs = [("b", (1.35, 7.9, 3.9), (1.05, 2.4, 1.5), .8), ("r", [(1.6, 6.9, 4.1), (1.62, 5.6, 4.40), (1.58, 4.4, 4.6), (1.52, 2.9, 4.5), (1.5, 1.6, 4.45), (1.5, .9, 4.6)], (1.25, .92, .74, .50, .56, .54), .6), ("b", (1.45, 8.5, -5.5), (1.25, 3.2, 2.2), .8), ("r", [(1.75, 7.8, -5.1), (1.85, 6.6, -5.8), (1.7, 5.2, -6.9), (1.65, 3.5, -6.8), (1.6, 1.6, -6.7), (1.6, .9, -6.55)], (1.60, 1.12, .72, .52, .58, .54), .6)]
    ear = [((.85, 12.72, 9.2), (.3, -.1, .95)), ((1.55, 12.85, 9.0), (.3, -.25, .92)), ((2.35, 12.62, 9.05), (.2, -.3, .93))]; ear_shape = [(0, .45), (.25, .85), (.55, 1.), (.85, .55), (1, .10)]; ear_wide = .52; ear_cup = .22; ear_tip = .3; ear_colour = ("8a4524", "e8d2c0")
    horns = [(.55, 13.0, 9.35), (1.05, 13.35, 9.3), (1.42, 14.1, 9.4), (1.30, 14.95, 9.75)]; horn_r = .27; ring = .04; rings = 7; horn_colour = ("6b6259", "2a2624"); muzzle = "2b2422"; rope_colour = (.52, .33, .10); lead = 4.2
    lip = staticmethod(lambda z: np.interp(z, [11.4, 12., 12.6, 13.1], [10.20, 9.98, 9.88, 9.90])); graze = (17, 46, -26)

    def motion(self):
        return dict(kind="hoof", size=self.back / 5 * 2.05, scale=self.scale, leg=self.joints["Thigh"][1] - self.joints["Toe"][1], knees=True, walk=(1.15, 1.2), run=(4.6, .56), swish=.1, graze=self.graze, tail=dict(rest=self.rest, bend=self.lie_tail))
    rest = (1.10, .02, -.15, .55); lie_tail = dict(Tail0=8, Tail1=10, Tail2=22, Tail3=14)

    def face(self, a, c):
        Q, hd = c["Q"], c["head"]; q, y, z = np.moveaxis(Q, -1, 0); n = ease(-ball(Q, (0, 10.42, 12.98), (.60, .40, .42)), -.03, .06) * hd; line = np.exp(-((y - self.lip(z)) / .045) ** 2) * (z > 11.45) * hd
        a = mix(a, hexa(self.muzzle) * (1 + .12 * c["fine"])[..., None], n); hole = np.exp(-(((q - .30) / .13) ** 2 + ((y - 10.47 - .3 * (q - .3)) / .10) ** 2)) * (z > 12.6) * hd; return a * (1 - .75 * line)[..., None] * (1 - .85 * hole)[..., None], np.maximum(n, line)

    def extras(self):
        J = lambda v: self.only("Head", v); r = .075; col = self.rope_colour; ax = unit(A([0, -1.35, 1.5])); H = self.h
        c, d, k, _ = self.round((0, 10.95, 11.45), ax, 2.5); band = c + d * (k + r * .8)[:, None]; self.rope("Rope", band, r, col, J, closed=True)
        c, d, k, _ = self.round((0, 12.05, 9.05), unit(A([0, .10, 1.])), 3.5, 72); loop = c + d * (k + r * .8)[:, None]; self.rope("Rope", loop, r, col, J, closed=True)
        for s in (1, -1):
            a, b = band[np.argmax(band[:, 0] * s)], loop[np.argmax(loop[:, 0] * s)]; b = loop[np.argmin(np.abs(loop[:, 1] - 11.6) + 9 * (loop[:, 0] * s < 0))]; self.rope("Rope", self.onto(np.linspace(a, b, 14), r * .8), r, col, J)
        p = band[band[:, 1].argmin()]; t = np.linspace(0, 1, 16)[:, None]; g = p + [0, -.1, 0] + t * [0, -self.lead, 0] + np.stack([.25 * np.sin(3 * t[:, 0]), 0 * t[:, 0], -.9 * t[:, 0] ** 1.5], -1); self.rope("Rope", g, r * 1.1, col, J)
        for i, k in ((4, 1.), (5, 1.25), (6, .95)): m = np.linspace(0, 2 * np.pi, 12, endpoint=False); self.rope("Rope", g[i] + np.stack([np.cos(m), .35 * np.sin(m + i), np.sin(m)], -1) * r * 1.5 * k, r, col, J, closed=True)


class Bali(Cow):
    name = "sapi-bali"
    def paint(self, c):
        P, N, y, z, q = c["P"], c["N"], c["y"], c["z"], c["q"]; Q, hd = c["Q"], c["head"]; s, on = c["tail"]; w = .10 * c["fine"]; a = mix(wide(P, "91502e"), wide(P, "713a20"), np.clip(.35 + .5 * c["broad"], 0, 1)); a = mix(a, wide(P, "b56a3c"), .5 * ease(7.6 - y, 0, 1.6) * (1 - hd))
        a = mix(a, wide(P, "2a1a14"), .85 * ease(.16 - q + .3 * w, -.05, .08) * (y > 11.) * (z < 5.) * (N[..., 1] > .3)); k = np.maximum(ease(4.75 - y + w, 0, .25) * (1 - on), ease(-N[..., 2] - .30 + w, 0, .25) * ease(y - 6.6 + w, 0, .5) * ease(11.4 - y, 0, .5) * ease(1.45 - q + w, 0, .25) * (z < -6.) * (1 - on))
        k = np.maximum(k, .8 * hd * ease(-ball(Q, (0, 10.2, 12.75), (.80, .62, .62)) + .4 * w, 0, .12)); a = mix(a, wide(P, "eee6da"), k); return mix(a, wide(P, "1d1512"), on * ease(s, .60, .70))


class PO(Cow):
    name = "sapi-po"; scale = 1.08; lid = "8a857d"; ear_colour = ("d8d3ca", "e0b0a0"); rope_colour = (.36, .20, .07)
    width = 4.2; trunk = Cow.trunk + [("b", (0, 12.0, 3.5), (1.05, 1.75, 1.75), .7), ("b", (0, 8.4, -1.2), (3.05, 3.05, 3.8), .8), ("b", (0, 7.6, 6.2), (.42, 2.3, 1.9), .7), ("b", (0, 6.3, 3.8), (.45, 1.2, 2.1), .7)]
    ear = [((.85, 12.65, 9.2), (.3, .1, .95)), ((1.55, 12.35, 9.1), (.25, .3, .92)), ((2.15, 11.55, 9.35), (.0, .1, .99))]; ear_wide = .55
    def paint(self, c):
        P, y, z = c["P"], c["y"], c["z"]; s, on = c["tail"]; w = .12 * c["fine"]; a = mix(wide(P, "e9e5dd"), wide(P, "c9c4bb"), np.clip(.3 + .6 * c["broad"], 0, 1)); g = .55 * ease(z - 3. + .8 * c["broad"], 0, 3.) * (1 - c["head"]) + .35 * ease(y - 12., 0, 1.); a = mix(a, wide(P, "8f8a83"), np.clip(g, 0, .65))
        a = mix(a, wide(P, "55504b"), .75 * np.exp(-((y - 4.5 + w) / .5) ** 2) * ease(c["N"][..., 2], .1, .7) * (z > 0)); a = mix(a, wide(P, "77716a"), .6 * ease(1.7 - y + w, 0, .5) * (1 - on)); return mix(a, wide(P, "1d1815"), on * ease(s, .60, .70))


class Limosin(Cow):
    name = "sapi-limosin"; scale = 1.06; width = 4.5; hs = 1.26; muzzle = "c98f80"; lid = "8a4a28"; ear_colour = ("8a4524", "d8a890"); rope_colour = (.05, .14, .26); horn_colour = ("d8c8a8", "6a5c48"); horn_r = .25; horns = [(.6, 13.0, 9.35), (1.1, 13.2, 9.3), (1.6, 13.35, 9.5), (1.95, 13.6, 9.95)]; hoof_colour = "5a4636"
    trunk = [("b", (0, 8.35, 2.2), (2.95, 3.55, 4.0), 0), ("b", (0, 8.15, -1.3), (3.25, 3.50, 4.2), 1.), ("b", (0, 9.35, -5.2), (2.90, 2.90, 2.6), 1.), ("r", [(0, 11.3, 3.4), (0, 11.1, .4), (0, 11.15, -6.2)], (1.30, 1.35, 1.35), 1.), ("b", (1.6, 8.7, 3.8), (1.5, 3.1, 1.9), .8), ("r", [(0, 9.2, 3.8), (0, 10.1, 6.2), (0, 11.3, 8.3)], (3.0, 2.55, 1.65), 1.), ("b", (0, 6.7, 5.0), (1.8, 1.9, 1.7), .8), ("b", (0, 8.4, 6.3), (.75, 2.2, 2.0), .7)]
    def paint(self, c):
        P, y, z, q = c["P"], c["y"], c["z"], c["q"]; Q, hd = c["Q"], c["head"]; s, on = c["tail"]; w = .12 * c["fine"]; a = mix(wide(P, "8f5232"), wide(P, "6c3a22"), np.clip(.35 + .6 * c["broad"], 0, 1)); a = mix(a, wide(P, "bd8152"), .6 * ease(6.4 - y, 0, 2.) * (1 - hd))
        e = np.linalg.norm((Q - A(self.eye)) / [1., .75, .62], axis=-1); k = hd * ease(Q[..., 2] + .35 * (Q[..., 1] - 12.) - 9.5 + 2. * w, 0, .4) * ease(e - .62 + w, 0, .16); k = np.maximum(k, ease(3.6 - y + 2 * w, 0, .4) * (1 - on)); k = np.maximum(k, .9 * ease(.75 - q + 2 * w, 0, .3) * ease(c["N"][..., 2], .3, .6) * (y < 9.) * (z > 4.5)); a = mix(a, wide(P, "efe4d2"), k); return mix(a, wide(P, "5a3018"), .7 * on * ease(s, .60, .70))


ALL = {k.name: k for k in (Bali, PO, Limosin)}
