"""Houses that stand in rows along a street, seen from outside only: what the shophouses, village houses and dense houses share.

Made to be repeated. The wall paint is one material, `Cat`: a pale picture of stains times a plain colour, so another colour is
one line in a game. Shop signs are `Papan` (and `Papan gantung`), a picture that lies once over the sign. `Kaca` glows at night.
With --ringan the pavement in front stays out and curved things get fewer sides; tools/ringan-bangunan.py makes the rest light."""
import sys
from umum import *

LIGHT = "--ringan" in sys.argv
RIPPLE = [(k, .016 * np.sin(2 * np.pi * k)) for k in (0, .25, .5, .75, 1)]
lin = lambda c: tuple((np.array(c) / 255.) ** 2.2)


def rusted(rgb, rust=(138, 84, 56), amount=.12, seed=3, n=512):
    """Zinc sheets side by side, some of them rusty along the edges."""
    y, x = np.mgrid[:n, :n] / n; r = np.random.default_rng(seed); s = np.floor(x * 4).astype(int); tone = r.normal(0, .05, 4)[s]
    k = np.clip(noise(n, (34, 1), (7, .5), seed=seed) - 1.45 + r.uniform(-.5, .9, 4)[s] + amount * 4 * np.exp(-((y % .5) / .05) ** 2), 0, 1)[..., None] * .75
    a = np.array(rgb, float) * (1 + tone + noise(n, (40, .03), (2, .03), seed=seed + 1))[..., None] * (1 - k) + np.array(rust, float) * (1 + noise(n, (4, .12), seed=seed + 2))[..., None] * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def pane(night, n=256, seed=1):
    """A window by day: the sky in dark glass and curtains drawn aside; by night: a lit room behind the same curtains."""
    y, x = np.mgrid[:n, :n] / n; e = np.minimum(x, 1 - x); cloth = 1 / (1 + np.exp((e - .20 - .05 * y) * 60)); fold = .82 + .18 * np.sin(e * 150)
    if night:
        a = np.array([255, 196, 118.]) * (.62 + .25 * (1 - y))[..., None] * (1 - cloth[..., None]) + np.array([255, 170, 92.]) * (fold * .55)[..., None] * cloth[..., None]
    else:
        sky = np.array([132, 152, 166.]) * (1 - y)[..., None] + np.array([84, 96, 104.]) * y[..., None]; band = np.exp(-(((x + y * .6) % .9 - .5) / .09) ** 2)[..., None] * 26
        a = (sky + band) * (1 - cloth[..., None]) + np.array([206, 204, 192.]) * (fold * (.86 - .15 * y))[..., None] * cloth[..., None]
    return Image.fromarray(np.clip(a * (1 + noise(n, (20, .03), seed=seed))[..., None], 0, 255).astype(np.uint8))


class Row(Public):
    def __init__(self, paint, seed=2, dirt=.55, look=None):
        super().__init__(); M = self.M; self.r = np.random.default_rng(seed)
        M("Cat", lin(paint), .93, image=look or stained((250, 248, 244), seed, amount=dirt)); M("Semen", image=stained((164, 162, 156), 5, amount=.5), rough=.94); M("Zinc", image=rusted((178, 186, 190), seed=seed), rough=.5, metal=.15, double=True)
        M("Frame", (.055, .060, .066), .5, .3); M("Rail", (.05, .052, .056), .5, .4); M("Grey", (.36, .37, .38), .6); M("Black", (.02, .02, .022), .6); M("White", (.80, .79, .76), .6); M("Pipe", (.52, .52, .50), .6); M("Clay", (.42, .16, .08), .85)
        self.lit("Kaca", pane(False), pane(True), .10)
        for i, c in enumerate(((96, 128, 160), (214, 160, 92), (226, 226, 222), (178, 96, 84), (120, 128, 134), (62, 74, 98), (150, 186, 178))):
            M(f"Kain{i}", lin(c), .9, double=True)

    def zinc(self, o, a, b, w, l, mat="Zinc"):
        self.ribbed(mat, o, a, b, w, l, RIPPLE, .20 if LIGHT else .11, 3.2, step=9 if LIGHT else 1.2, both=True, smooth_=True)

    def facade(self, o, a, w, h, holes, tex=7., low=None, top=None):
        """A painted wall with openings (x0, x1, y0, y1). low: (material, height) of a second colour below; top: a shapely shape added on top."""
        cut = [(x0, y0, x1, y1) for x0, x1, y0, y1 in holes]; self.wall("Cat", o, a, w, h, cut, .12, tex, inner="Cat") if not (low or top) else None
        if low or top:
            o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); area = unary_union([rect(0, 0, w, h)] + ([top] if top else [])).difference(unary_union([rect(*q) for q in cut]) if cut else Polygon())
            for m, y0, y1 in ((low[0], 0, low[1]), ("Cat", low[1], 99)) if low else (("Cat", 0, 99),):
                self.sheet(m, area.intersection(rect(0, y0, w, y1)), o, a, UP, tex) if area.intersection(rect(0, y0, w, y1)).area > 1e-6 else None
            for x0, y0, x1, y1 in cut:
                for p, d, e, l in (((x0, y0), a, -n, x1 - x0), ((x1, y0), np.array(UP, float), -n, y1 - y0), ((x1, y1), -a, -n, x1 - x0), ((x0, y1), -np.array(UP, float), -n, y1 - y0)):
                    self.sheet("Cat", rect(0, 0, l, .12), o + a * p[0] + UP * np.array(p[1]), d, e, tex)

    def glass(self, o, a, x0, x1, y0, y1, z, mat="Kaca"):
        o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); p = [o + a * x + UP * np.array(y) + n * z for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        self.put(mat, turn_in(p, [(0, 1, 2), (0, 2, 3)], np.tile(n, (4, 1)), [(0, 0), (1, 0), (1, 1), (0, 1)]))

    def windows(self, o, a, x0, x1, y0, y1, cols=2, top=.0, mat="Frame", t=.05, sill=True, deep=.09):
        """Glass in a frame with `cols` panes and a lower row of small ones, `top` high, above them."""
        self.glass(o, a, x0, x1, y0, y1, -deep); g = lambda *q: self.bar(mat, o, a, *q, -deep, -deep + .05)
        g(x0, x1, y0, y0 + t); g(x0, x1, y1 - t, y1); g(x0, x0 + t, y0 + t, y1 - t); g(x1 - t, x1, y0 + t, y1 - t)
        for i in range(1, cols):
            x = x0 + (x1 - x0) * i / cols; g(x - t * .6, x + t * .6, y0 + t, y1 - t)
        if top:
            g(x0 + t, x1 - t, y1 - top - t / 2, y1 - top + t / 2)
        if sill:
            self.bar("Cat", o, a, x0 - .08, x1 + .08, y0 - .07, y0, 0, .07)

    def doorway(self, o, a, x0, x1, y0, y1, mat="Pintu", frame="Frame", panels=3, glass=False, vent=0., deep=.09, grip=1):
        """A closed door with sunken panels; vent: the height of the light above it."""
        t = .06; g = lambda m, *q: self.bar(m, o, a, *q); top = y1 - vent
        for q in ((x0, x0 + t, y0, y1), (x1 - t, x1, y0, y1), (x0 + t, x1 - t, top - t, top)):
            g(frame, *q, -deep, -deep + .06)
        if vent:
            self.glass(o, a, x0 + t, x1 - t, top, y1, -deep + .01); g(frame, x0 + t, x1 - t, y1 - t, y1, -deep, -deep + .06)
        a0, a1, b0, b1 = x0 + t, x1 - t, y0, top - t; self.bar(mat, o, a, a0, a1, b0, b1, -deep - .01, -deep); s = .11; h = (b1 - b0 - s * (panels + 1)) / panels
        for q in ((a0, a0 + s, b0, b1), (a1 - s, a1, b0, b1)):
            g(mat, *q, -deep, -deep + .025)
        for i in range(panels + 1):
            g(mat, a0 + s, a1 - s, b0 + i * (h + s), b0 + i * (h + s) + s, -deep, -deep + .025)
        if glass:
            self.glass(o, a, a0 + s, a1 - s, b0 + s, b1 - s, -deep + .012)
        x = a1 - .06 if grip > 0 else a0 + .06; g("Metal", x - .015, x + .015, b0 + .92, b0 + 1.10, -deep + .025, -deep + .05); g("Metal", *((x - .12, x) if grip > 0 else (x, x + .12)), b0 + 1.02, b0 + 1.045, -deep + .05, -deep + .075)

    def bars(self, mat, o, a, x0, x1, y0, y1, pitch=.11, z=.0, t=.022, rails=(0., 1.), mid=()):
        """A fence or railing of upright bars between two rails."""
        for k in (*rails, *mid):
            y = y0 + (y1 - y0) * k; self.bar(mat, o, a, x0, x1, y - .02, y + .02, z - .02, z + .02)
        n = max(1, round((x1 - x0) / (pitch * (1.35 if LIGHT else 1))))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; self.bar(mat, o, a, x - t / 2, x + t / 2, y0, y1, z - t / 2, z + t / 2, 9)

    def shutter(self, o, a, x0, x1, y0, y1, mat="Rolling", deep=.10):
        """A rolling door that is down, with its lock and guides."""
        o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); q = o_ + a_ * x1 + UP * np.array(y0) - n * deep
        self.ribbed(mat, q, UP, -a_, y1 - y0, x1 - x0, [(0, 0), (.14, -.018), (.5, -.022), (.86, -.018), (1, 0)], .19 if LIGHT else .095, 3., step=9)
        for x in (x0, x1 - .06):
            self.bar("Grey", o, a, x, x + .06, y0, y1, -deep - .02, -deep + .05)
        c = (x0 + x1) / 2; self.bar("Grey", o, a, x0, x1, y0, y0 + .07, -deep - .02, -deep + .03); self.bar("Metal", o, a, c - .16, c + .16, y0 + .80, y0 + .83, -deep, -deep + .035); self.bar("Black", o, a, c - .04, c + .04, y0 + .74, y0 + .88, -deep, -deep + .03)

    def pipe(self, path, r=.035, mat="Pipe"):
        [self.rod(mat, p, q, r, 5 if LIGHT else 9) for p, q in zip(path[:-1], path[1:])]
        [self.lathe(mat, (p[0], p[1] - r, p[2]), [(0, r * .5), (r * .4, r * 1.05), (r * 1.6, r * 1.05), (r * 2, r * .5)], 9) for p in path[1:-1] if not LIGHT]

    def cooler(self, o, a, x, y, w=.80, h=.56, d=.30, fan=.21):
        if not LIGHT:
            return super().cooler(o, a, x, y, w, h, d, fan)
        self.bar("White", o, a, x, x + w, y, y + h, .02, .02 + d); o, a = np.array(o, float), np.array(a, float); self.turned("Black", o + a * (x + w * .36) + UP * np.array(y + h / 2) + np.cross(a, UP) * (d + .022), np.cross(a, UP), [(0, fan), (.004, 0)], 10)

    def meter(self, o, a, x, y):
        """The electricity meter in its box, with the cable from above."""
        self.bar("Grey", o, a, x, x + .22, y, y + .34, 0, .12); self.bar("White", o, a, x + .03, x + .19, y + .14, y + .30, .12, .125); self.bar("Black", o, a, x + .05, x + .17, y + .20, y + .27, .125, .13); self.bar("Black", o, a, x + .10, x + .12, y + .34, y + 1.0, 0, .02)

    def potted(self, x, z, y, h=.7, seed=0, kind="palm"):
        """A plant in a clay pot; fewer leaves in the light copy."""
        if not LIGHT:
            return self.palm(x, z, y, h, 13, seed=seed) if kind == "palm" else self.spear(x, z, y, h, 11, seed)
        self.lathe("Clay", (x, y, z), [(0, 0), (0, .11), (.27, .17), (.30, .18), (.28, 0)], 8)
        for i in range(7):
            u = i / 7; self.blade("Leaf" if i % 2 else "Leaf2", (x, y + .27, z), i * 2.4 + seed, h, h * (.16 if kind == "palm" else .10), (.55 + .42 * u) if kind == "palm" else .93, .3 * (1 - u) if kind == "palm" else 0, n=4)

    def spear(self, x, z, y, h, n, seed):
        """Upright stiff leaves, as of a snake plant."""
        r = np.random.default_rng(seed); top = self.vase(x, z, y)
        for i in range(n):
            self.blade("Leaf" if i % 3 else "Leaf2", (x + r.normal(0, .04), top, z + r.normal(0, .04)), i * 2.4, h * r.uniform(.7, 1.05), h * .11, r.uniform(.90, .99), 0)

    def cloth(self, c, a, kind="shirt", colour=0, s=1.):
        """Something on the clothes line; c: the middle of its upper edge, on the line. a: the direction of the line."""
        m = f"Kain{colour}"; c, a = np.array(c, float), np.array(a, float); a = a * np.cos(.12) + np.cross(a, UP) * np.sin(self.r.uniform(-.25, .25))
        shape = dict(shirt=[(-.10, 0), (-.05, -.03), (.05, -.03), (.10, 0), (.20, -.04), (.31, -.22), (.22, -.28), (.17, -.20), (.18, -.60), (-.18, -.60), (-.17, -.20), (-.22, -.28), (-.31, -.22), (-.20, -.04)],
                     trousers=[(-.17, 0), (.17, 0), (.19, -.78), (.05, -.78), (0, -.26), (-.05, -.78), (-.19, -.78)], towel=[(-.24, 0), (.24, 0), (.24, -.62), (-.24, -.62)])[kind]
        self.sheet(m, Polygon(np.array(shape) * s), c, a, UP, 1, 9)

    def line(self, p, q, wear, sag=.06, r=.005):
        """A clothes line from p to q with clothes: (0..1 along it, kind, colour)."""
        p, q = np.array(p, float), np.array(q, float); at = lambda t: p + (q - p) * t - UP * np.array(sag * 4 * t * (1 - t)); k = 3 if LIGHT else 8; a = unit((q - p)[None])[0]
        for i in range(k):
            self.rod("Black", at(i / k), at((i + 1) / k), r, 3 if LIGHT else 4)
        for t, kind, colour in wear:
            self.cloth(at(t), a, kind, colour)

    def ridged(self, x0, x1, xr, zf, zb, ye, yr, mat="Tiles", edge="Semen", h=.18):
        """A roof whose ridge runs from the street backwards: eaves at x0 and x1, the ridge above xr."""
        for x, s in ((x0, -1), (x1, 1)):
            e, k = [(x, ye, zf), (x, ye, zb)], [(xr, yr, zb), (xr, yr, zf)]
            if s < 0: e, k = e[::-1], k[::-1]
            if mat == "Tiles":
                self.slope(e + k)
            else:
                v = np.array(k[1], float) - e[0]; l = float(np.linalg.norm(v)); self.zinc(e[0], B if s > 0 else F, v / l, abs(zf - zb), l)
            c = [np.array(q, float) - [0, .03, 0] for q in e + k]; self.quad(edge, *c[::-1], 2.4)
            for z, n in ((zf, 1), (zb, -1)):
                self.barge((x, ye, z), (xr, yr, z), (0, 0, n), h, edge)
            self.bar(edge, (x, 0, zf if s > 0 else zb), B if s > 0 else F, 0, abs(zf - zb), ye - h * .8, ye + .01, -.03, .015)
        self.ridge((xr, yr + .04, zf + .02), (xr, yr + .04, zb - .02), .11 if mat == "Tiles" else .07, "Ridge" if mat == "Tiles" else "Grey")

    def ridge(self, p, q, r=.11, mat="Ridge"):
        self.rod(mat, p, q, r, 6) if LIGHT else super().ridge(p, q, r, mat)

    def toren(self, x, z, y, stand=1.0, r=.52, h=1.35):
        """An orange water tank on a steel stand."""
        self.M("Toren", (.78, .20, .045), .45) if "Toren" not in self.B.mats else None; k = r * .95; q = [(x + sx * k, z + sz * k) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i, (a, b) in enumerate(q):
            c, d = q[(i + 1) % 4]; self.box("Frame", a - .03, a + .03, y, y + stand, b - .03, b + .03, skip="d")
            self.rod("Frame", (a, y + .06, b), (c, y + stand - .06, d), .018, 4); self.rod("Frame", (c, y + .06, d), (a, y + stand - .06, b), .018, 4); self.rod("Frame", (a, y + .10, b), (c, y + .10, d), .018, 4)
        self.box("Frame", x - k - .06, x + k + .06, y + stand, y + stand + .06, z - k - .06, z + k + .06); b = y + stand + .06
        ribs = [] if LIGHT else [p for i in range(1, 6) for p in ((h * i / 6 - .03, r), (h * i / 6, r * 1.025), (h * i / 6 + .03, r))]
        self.turned("Toren", (x, b, z), UP, [(0, r * .97), (.03, r), *ribs, (h, r), (h + .10, r * .86), (h + .20, r * .40), (h + .21, 0)], 14 if LIGHT else 36); self.lathe("Black", (x, b + h + .18, z), [(0, r * .42), (.10, r * .42), (.12, r * .36), (.13, 0)], 12 if LIGHT else 24)

    def pavement(self, x0, x1, depth=1.6, h=.12, kerb=True, drop=()):
        """A strip of pavement with a yellow and black kerb; not in the light copies, a town has its own. drop: driveways (x0, x1)."""
        if LIGHT:
            return
        self.M("Trotoar", image=tiles((168, 166, 160), n=768, cols=6, rows=6, seed=9), rough=.92); self.M("Kuning", (.72, .46, .08), .7); self.M("Hitam", (.05, .05, .05), .7)
        self.box("Trotoar", x0, x1, 0, h, 0, depth, 2.4, skip="db"); self.floor(x0, x1, 0, depth, h); self.kerb([(x0, depth), (x1, depth)], ("Kuning", "Hitam"), .16, h + .02, .5)

    def ends(self, name, size, stand, **more):
        self.finish(sys.argv[1], name, size, stand, kind="building", plain=("Papan", "Papan gantung", "Kaca", "Leaf", "Leaf2", "Tiles", "Kawat", *(f"Kain{i}" for i in range(7))), **more)


def signboard(words, sub=None, back=(244, 240, 228), ink=(178, 44, 34), n=(1024, 160), edge=(120, 74, 44)):
    im = Image.new("RGB", n, back); q = ImageDraw.Draw(im); w, h = n; q.rectangle((0, 0, w - 1, h - 1), outline=edge, width=max(4, h // 22)); s = int(h * (.62 if not sub else .48))
    while f_(s).getlength(words) > w * .90: s -= 2
    q.text((w / 2, h * (.5 if not sub else .37)), words, ink, f_(s), "mm")
    if sub:
        s = int(h * .22)
        while f_(s, BOLD).getlength(sub) > w * .88: s -= 1
        q.text((w / 2, h * .78), sub, tuple(int(c * .6) for c in ink), f_(s, BOLD), "mm")
    return Image.fromarray(np.clip(np.asarray(im, float) * (1 + (noise(max(n), (40, .02), (5, .02), seed=4)[:h, :w])[..., None]), 0, 255).astype(np.uint8))
