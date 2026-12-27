"""Pot plants, string lights and cafe furniture, used by places with a terrace."""
from masakan import *


class Terrace(Eatery):
    def __init__(self):
        super().__init__(); M = self.M; M("Leaf", image=image((62, 112, 52), noise(256, (30, .10), (3, .05), seed=31)), rough=.55, coat=.1, double=True); M("Leaf2", image=image((92, 140, 66), noise(256, (30, .10), (3, .05), seed=32)), rough=.55, coat=.1, double=True); M("Soil", (.05, .035, .025), .95); M("Clay", image=image((168, 100, 66), noise(256, (30, .04), (2, .02), seed=33)), rough=.8); M("Grey", image=image((132, 130, 126), noise(256, (30, .03), (1, .03), seed=34)), rough=.85)

    def vase(self, x, z, y, rad=.17, h=.34, mat="Clay"):
        self.lathe(mat, (x, y, z), [(0, 0), (0, rad * .68), (h * .82, rad * .96), (h * .84, rad * 1.08), (h, rad * 1.10), (h, rad * .94), (h * .88, rad * .90)], 22); self.lathe("Soil", (x, y + h * .86, z), [(0, rad * .92), (.012, 0)], 18); return y + h * .88

    def blade(self, mat, o, yaw, l, w, rise, droop, n=8, fold=.18):
        """One long arching leaf from o."""
        t = np.linspace(0, 1, n); d = np.array([np.sin(yaw), 0, np.cos(yaw)]); s = np.array([d[2], 0, -d[0]]); m = np.asarray(o, float) + d * (l * (t - .12 * t ** 2))[:, None] * np.sqrt(max(.05, 1 - rise ** 2)) + np.array(UP) * (l * (rise * t - droop * t ** 2.2))[:, None]; k = w * np.sin(np.pi * (t * .95 + .03)) ** .8
        g = np.stack([m - s * k[:, None] / 2 + np.array(UP) * (k * fold)[:, None], m, m + s * k[:, None] / 2 + np.array(UP) * (k * fold)[:, None]]); self.put(mat, turn_in(*skin(g, False)))

    def palm(self, x, z, y, h=.9, n=13, pot="Clay", rad=.17, seed=0):
        r = np.random.default_rng(seed); top = self.vase(x, z, y, rad, mat=pot)
        for i in range(n):
            u = i / n; self.blade("Leaf2" if i % 3 == 0 else "Leaf", (x + r.normal(0, .015), top, z + r.normal(0, .015)), i * 2.4 + r.normal(0, .2), h * r.uniform(.85, 1.1), h * r.uniform(.11, .15), .55 + .42 * u, .34 * (1 - u) + .06)
        self.block(x - rad, x + rad, z - rad, z + rad, y + .9)

    def monstera(self, x, z, y, h=.9, n=12, pot="Clay", rad=.18, seed=0):
        """Big split leaves on stalks."""
        r = np.random.default_rng(seed); top = self.vase(x, z, y, rad, mat=pot); t = np.linspace(0, 2 * np.pi, 41); s = Polygon(np.stack([np.sin(t) * .5 * (1 - .10 * np.cos(t)), .5 - .5 * np.cos(t) - .16 * np.exp(-(np.minimum(t, 2 * np.pi - t) / .35) ** 2) * -1], 1)).buffer(0)
        for q in (.30, .50, .70):
            for g in (-1, 1):
                s = s.difference(Polygon([(g * .17, q), (g * .6, q + .16), (g * .6, q + .24)]))
        for i in range(n):
            a = i * 2.4 + r.normal(0, .2); f = (i + .5) / n; e = np.array([x + np.sin(a) * h * .42 * (1 - .55 * f), top + h * (.25 + .62 * f), z + np.cos(a) * h * .42 * (1 - .55 * f)]); b = (x + np.sin(a) * .02, top, z + np.cos(a) * .02); self.bent("Leaf", [b, (np.array(b) + e) / 2 + [0, h * .10, 0], e], .006, 5, step=.15)
            d = unit(np.array([[np.sin(a), -.45, np.cos(a)]]))[0]; w = np.array([np.cos(a), 0, -np.sin(a)]); l = h * r.uniform(.30, .38); self.sheet("Leaf2" if i % 3 == 0 else "Leaf", affinity.scale(s, l, l, origin=(0, 0)), e, w if np.cross(w, d)[1] > 0 else -w, d, .5, .2)
        self.block(x - rad, x + rad, z - rad, z + rad, y + .9)

    def lights(self, p, q, n, sag=.16, drop=.05):
        """A wire with little bulbs from p to q."""
        p, q = np.array(p, float), np.array(q, float); t = np.linspace(0, 1, max(9, n * 2 + 1)); w = p + (q - p) * t[:, None] - np.array(UP) * (4 * sag * t * (1 - t))[:, None]; self.bent("Black", w, .0045, 4, step=.12)
        for k in range(n):
            u = (k + .5) / n; c = p + (q - p) * u - np.array(UP) * (4 * sag * u * (1 - u)); self.lathe("Black", c - [0, drop, 0], [(0, .011), (drop, .009)], 7); self.lathe("Lamp", c - [0, drop + .055, 0], [(0, 0), (.012, .020), (.030, .025), (.050, .012), (.056, .008)], 10)

    def table(self, x, z, y, w=.62, d=.62, mat="Top"):
        """A cafe table on one iron foot."""
        self.plank(x - w / 2, x + w / 2, y + .715, y + .75, z - d / 2, z + d / 2, "x", mat, .008); self.lathe("Black", (x, y, z), [(0, 0), (0, .21), (.012, .21), (.03, .05), (.05, .028), (.69, .028), (.70, .13), (.715, .13)], 20); self.block(x - w / 2, x + w / 2, z - d / 2, z + d / 2, y + .75)

    def chair(self, x, z, y, faces, seat="Top"):
        """An iron chair with a wooden seat and back; faces: the way its guest looks."""
        f = unit(np.array([faces], float))[0]; s = np.array([f[2], 0, -f[0]]); at = lambda a, b, h: np.array([x, y + h, z]) + s * a + f * b
        for k in (-1, 1):
            self.bent("Black", [at(k * .17, .17, 0), at(k * .165, .165, S - .03), at(k * .165, .0, S - .02), at(k * .165, -.165, S - .03), at(k * .185, -.23, 0)], .011, 6, step=.1); self.bent("Black", [at(k * .165, -.165, S - .03), at(k * .165, -.19, S + .20), at(k * .160, -.225, S + .40)], .011, 6, step=.1)
        g = np.array([[at(a, b, S - .004 - .012 * np.cos(a * 7) * .5) for a in np.linspace(-.19, .19, 6)] for b in np.linspace(.19, -.18, 5)]); self.put(seat, turn_in(*skin(g, False))); self.put("Dark", turn_in(*skin(g[::-1] - [0, .022, 0], False)))
        for a, b in ((at(-.19, .19, S), at(.19, .19, S)), (at(.19, -.18, S), at(-.19, -.18, S)), (at(.19, .19, S), at(.19, -.18, S)), (at(-.19, -.18, S), at(-.19, .19, S))):
            self.quad(seat, a - [0, .03, 0], b - [0, .03, 0], b - [0, .008, 0], a - [0, .008, 0], .4)
        for h0, h1 in ((S + .16, S + .23), (S + .28, S + .41)):
            t = np.linspace(-1, 1, 7); e = [np.array([at(a * .185, -.185 - .035 * (h - S - .16) / .25 * 1.0 - .030 * (1 - a * a) + o, h) for a in t]) for h, o in ((h0, .012), (h1, .012), (h1, -.012), (h0, -.012), (h0, .012))]; self.put(seat, turn_in(*skin(np.array(e), False))); self.put(seat, turn_in(*skin(np.array(e)[::-1], False)))
        self.info["seats"].append([round(float(x), 3), y, round(float(z), 3), round(float(np.arctan2(f[0], f[2])), 3)]); self.block(x - .17, x + .17, z - .17, z + .17, y + S)

    def picnic(self, x, z, y, l=1.5):
        """A table with a bench on both long sides, along z."""
        for i in range(5):
            self.plank(x - .36 + i * .145, x - .36 + i * .145 + .14, y + .71, y + .75, z - l / 2, z + l / 2, "z", "Top", .006)
        for s in (-1, 1):
            for i in range(2):
                a = x + s * .66 - .13 + i * .13; self.plank(a, a + .125, y + S - .035, y + S, z - l / 2, z + l / 2, "z", "Top", .006)
            for e in (-1, 1):
                self.bent("Wood", [(x + s * .16, y + .71, z + e * l * .34), (x + s * .36, y + .36, z + e * l * .34), (x + s * .56, y, z + e * l * .34)], .036, 4, step=.4)
                self.info["seats"].append([round(x + s * .66, 3), y, round(z + e * .34, 3), round(-s * np.pi / 2, 3)])
            self.block(x + s * .66 - .13, x + s * .66 + .13, z - l / 2, z + l / 2, y + S)
        for e in (-1, 1):
            self.plank(x - .78, x + .78, y + S - .12, y + S - .036, z + e * l * .34 - .02, z + e * l * .34 + .02, "x", "Wood", .006)
        self.block(x - .36, x + .36, z - l / 2, z + l / 2, y + .75)

    def cooler(self, o, a, x, y, w=.80, h=.56, d=.30, fan=.21):
        """The outdoor unit of an air conditioner on a wall or roof."""
        self.bar("White", o, a, x, x + w, y, y + h, .02, .02 + d); o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); c = o + a * (x + w * .36) + UP * np.array(y + h / 2) + n * (d + .021); self.turned("Black", c, n, [(0, fan), (.002, 0)], 26)
        for k in range(1, 6):
            self.turned("White", c, n, [(.002, fan * k / 5 - .004), (.012, fan * k / 5), (.002, fan * k / 5 + .004)], 24)
        for k in range(6):
            e = np.array(a) * np.cos(k * np.pi / 6) + np.array(UP) * np.sin(k * np.pi / 6); self.rod("White", c + n * .008 - e * fan, c + n * .008 + e * fan, .004, 4)
        for k in range(7):
            self.bar("Grey", o, a, x + w * .76, x + w * .95, y + h * (.2 + k * .09), y + h * (.2 + k * .09) + .012, d + .02, d + .026)
        for k in (.14, .82):
            self.bar("Black", o, a, x + w * k, x + w * k + .03, y - .04, y, 0, d)
