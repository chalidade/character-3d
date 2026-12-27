"""What eating places share: cooked food on trays, glass cases, crockery, pots, benches, stools, snacks on strings. Used by the stalls, the warteg and the carts."""
from sayur import *

S = .45                                                                              # height of a seat: what `character.sit()` expects

WAVE = [(k, .012 * np.sin(2 * np.pi * k)) for k in np.linspace(0, 1, 7)]          # one ripple of a zinc sheet
f_ = lambda s, b=BLACK: ImageFont.truetype(b, s)


def dish_look(rgb, bits, seed, n=192):
    """Chopped food from above: many small bits in a few colours, lit from one side."""
    r = np.random.default_rng(seed); im = Image.new("RGB", (n * 2, n * 2), tuple(int(c * .62) for c in rgb)); d = ImageDraw.Draw(im)
    for _ in range(520):
        c = np.array(bits[int(r.integers(len(bits)))]) * r.uniform(.78, 1.12); x, y = r.uniform(0, 2 * n, 2); a, b, t = r.uniform(9, 26), r.uniform(6, 13), r.uniform(0, 3.14); q = np.array([[-a, -b * .6], [-a * .5, -b], [a * .6, -b * .8], [a, .1 * b], [a * .5, b], [-a * .7, b * .8]]) @ [[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]] + [x, y]
        d.polygon([tuple(p + [2, 3]) for p in q], fill=tuple(int(k) for k in np.clip(c * .55, 0, 255))); d.polygon([tuple(p) for p in q], fill=tuple(int(k) for k in np.clip(c, 0, 255))); d.line([tuple(q[1]), tuple(q[2])], fill=tuple(int(k) for k in np.clip(c * 1.25 + 14, 0, 255)), width=2)
    return im.resize((n, n), Image.LANCZOS)


def strands(rgb, seed, n=192):
    """Noodles: long curling threads over each other."""
    r = np.random.default_rng(seed); im = Image.new("RGB", (n * 2, n * 2), tuple(int(c * .55) for c in rgb)); d = ImageDraw.Draw(im)
    for _ in range(230):
        x, y, a = r.uniform(-40, 2 * n + 40), r.uniform(-40, 2 * n + 40), r.uniform(0, 6.3); p = []; w = r.normal(0, .10)
        for _ in range(26):
            a += w + r.normal(0, .12); x += 9 * np.cos(a); y += 9 * np.sin(a); p.append((x, y))
        k = r.uniform(.82, 1.08); d.line([(x + 2, y + 3) for x, y in p], fill=tuple(int(c * .5) for c in rgb), width=8, joint="curve"); d.line(p, fill=tuple(min(255, int(c * k)) for c in rgb), width=7, joint="curve"); d.line([(x - 1, y - 1) for x, y in p], fill=tuple(min(255, int(c * k * 1.12 + 8)) for c in rgb), width=2)
    return im.resize((n, n), Image.LANCZOS)


DISH = dict(Orek=((120, 66, 26), [(166, 96, 40), (140, 74, 28), (188, 122, 60), (170, 40, 24)]), Kangkung=((40, 78, 26), [(58, 110, 40), (82, 138, 56), (44, 88, 32), (190, 50, 30)]), Balado=((150, 34, 18), [(196, 52, 26), (170, 34, 18), (222, 96, 44), (120, 20, 12)]), Mie=((180, 130, 60), [(214, 164, 84), (196, 142, 66), (112, 142, 60), (226, 180, 104)]),
            Capcay=((120, 130, 74), [(206, 212, 170), (98, 146, 70), (222, 124, 44), (232, 226, 200)]), Rendang=((58, 30, 16), [(92, 50, 26), (72, 38, 20), (118, 70, 38), (52, 26, 14)]), Kentang=((186, 120, 40), [(222, 162, 70), (204, 138, 54), (188, 60, 30), (236, 186, 100)]), Terong=((84, 40, 66), [(112, 52, 88), (150, 90, 60), (186, 60, 40), (90, 36, 70)]))

FOOD = dict(Cabbage=lambda M, k: M(k, image=image((172, 200, 122), noise(256, (22, .10), (5, .06), seed=22)), rough=.55), RawEgg=lambda M, k: M(k, (.72, .44, .28), .45), Bakso=lambda M, k: M(k, image=image((168, 146, 128), noise(256, (6, .05), (1, .04), seed=23)), rough=.4, coat=.25), Noodle=lambda M, k: M(k, image=strands((226, 186, 88), 24), rough=.45, coat=.2), Bihun=lambda M, k: M(k, image=strands((236, 234, 226), 25), rough=.45, coat=.2), Broth=lambda M, k: M(k, (.42, .27, .12), .06, coat=.7), Chili=lambda M, k: M(k, (.55, .05, .02), .25, coat=.5), Fried=lambda M, k: M(k, image=image((206, 136, 56), noise(256, (14, .10), (4, .10), (1, .05), seed=12)), rough=.6), Chicken=lambda M, k: M(k, image=image((166, 88, 34), noise(256, (12, .12), (3, .10), seed=13)), rough=.45, coat=.2), Egg=lambda M, k: M(k, image=image((206, 66, 30), noise(256, (16, .10), (3, .05), seed=14)), rough=.3, coat=.5), Leafy=lambda M, k: M(k, (.10, .28, .05), .6), Rice=lambda M, k: M(k, image=image((236, 234, 224), noise(256, (3, .05), (1, .07), seed=15)), rough=.7))


class Eatery(Shop):
    def __init__(self):
        super().__init__(); self.r = np.random.default_rng(6); self.fl = 0; self.info["seats"] = []; M = self.M
        M("Steel", (.58, .60, .62), .3, .85); M("Iron", (.10, .10, .11), .5, .5); M("Glass", (.70, .80, .84), .04, .1, alpha=.20, double=True); M("White", (.84, .84, .81), .35, coat=.2); M("Pink", (.72, .23, .22), .35, coat=.3); M("Black", (.02, .02, .022), .5); M("Enamel", (.10, .30, .24), .3, coat=.3); M("Gas", (.12, .42, .16), .45); M("Paper", (.78, .66, .45), .8); M("Bag", (.86, .80, .66), .4, alpha=.72, double=True)
        self.lamp("Lamp", (.95, .92, .84), (1, .88, .66), 2.2)

    def food(self, mat):
        """Make the look of a food the first time it is served."""
        if mat not in self.B.mats:
            self.M(mat, image=dish_look(*DISH[mat], 30 + [*DISH].index(mat)), rough=.45, coat=.35) if mat in DISH else FOOD[mat](self.M, mat) if mat in FOOD else None
        return mat

    def P(self, *q, along="x", mat="Wood", bevel=.005):
        self.plank(*q, along, mat, bevel)

    def sachets(self):
        im = Image.new("RGB", (512, 512), (255, 255, 255)); q = ImageDraw.Draw(im)
        for k, (c, e, w) in enumerate((((206, 40, 34), (250, 206, 60), "KOPI"), ((40, 122, 62), (240, 236, 200), "SABUN"), ((236, 160, 34), (150, 40, 24), "JAHE"), ((60, 44, 34), (232, 190, 110), "SUSU"))):
            x, y = (k % 2) * 256, (k // 2) * 256; q.rectangle((x, y, x + 256, y + 256), fill=c); q.ellipse((x + 40, y + 66, x + 216, y + 214), fill=e); q.text((x + 128, y + 140), w, c, f_(58), "mm"); q.rectangle((x, y, x + 256, y + 20), fill=tuple(int(v * .8) for v in c)); q.rectangle((x, y + 236, x + 256, y + 256), fill=tuple(int(v * .8) for v in c))
        self.M("Sachet", image=im, rough=.3, coat=.3)

    def tray(self, x, z, y, w, d, h=.028, tilt=0):
        a, b = w / 2, d / 2; g = [(0, a - .015, b - .015), (h, a, b), (h + .003, a + .008, b + .008), (h, a + .010, b + .010), (h - .006, a + .008, b + .008), (.0, a - .010, b - .010)]
        q = lambda y_, a_, b_: np.array([[x - a_, y + y_, z + b_], [x + a_, y + y_, z + b_], [x + a_, y + y_, z - b_], [x - a_, y + y_, z - b_]])
        for i in range(len(g) - 1):
            u, v = q(*g[i]), q(*g[i + 1])
            for k in range(4):
                self.quad("Steel", *((u[(k + 1) % 4], u[k], v[k], v[(k + 1) % 4]) if i < 2 else (u[k], u[(k + 1) % 4], v[(k + 1) % 4], v[k])))

    def mound(self, mat, x, z, y, w, d, h, rough=.12, seed=0):
        n, m = 13, 10; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m)); s = np.random.default_rng(seed); k = (1 - np.abs(u) ** 3.5) * (1 - np.abs(v) ** 3.5); Y = y + h * (.25 + .75 * k) * (1 + rough * s.normal(0, 1, u.shape)) * (np.maximum(np.abs(u), np.abs(v)) < .99); p, t, n_, uv = skin(np.stack([x + u * w / 2, Y, z - v * d / 2], 2), False); self.put(self.food(mat), turn_in(p, t, n_, uv * [w / .22, d / .22]))

    def lump(self, mat, at, l, w, yaw, pitch=0., flat=.8, seed=0, bump=.07):
        t = np.linspace(0, np.pi, 6); p, tr, n, uv = body(l, np.stack([.5 - .5 * np.cos(t), w * np.sin(t) ** .7], 1), 8, 0, flat, bump, seed); q = turn(yaw, pitch); self.put(self.food(mat), turn_in(p @ q.T + np.array(at, float), tr, n @ q.T, uv))

    def drumstick(self, at, yaw, s=1.):
        q = turn(yaw, -.1); p, t, n, uv = body(.13 * s, [(0, 0), (.06, .018 * s), (.3, .034 * s), (.55, .026 * s), (.8, .011 * s), (.95, .010 * s), (1, 0)], 9, 0, .85, .06, int(self.r.integers(1e6))); self.put(self.food("Chicken"), turn_in(p @ q.T + at, t, n @ q.T, uv)); p, t, n, uv = body(.05 * s, [(0, .007 * s), (.7, .006 * s), (.9, .010 * s), (1, 0)], 7); self.put("White", turn_in((p + [0, 0, .075 * s]) @ q.T + at, t, n @ q.T, uv))

    def dish(self, kind, x, z, y, w, d):
        self.tray(x, z, y, w, d); y += .006
        if kind == "ayam":
            for i in range(6):
                self.drumstick(np.array([x + (i % 3 - 1) * w * .28, y + .035 + .03 * (i // 3), z + (.02 if i < 3 else -.03)]), self.r.uniform(-.5, .5) + np.pi * (i % 2), .92)
        elif kind == "telur":
            self.mound("Balado", x, z, y, w - .03, d - .03, .024, seed=5)
            for i in range(8):
                self.lump("Egg", (x + (i % 4 - 1.5) * w * .22, y + .036, z + (i // 4 - .5) * d * .42), .056, .021, self.r.uniform(0, 3), flat=1, bump=.0)
        elif kind in ("tahu", "perkedel"):
            for i in range(12):
                u, v = (i % 4 - 1.5) * w * .22, (i // 4 - 1) * d * .28
                if kind == "tahu":
                    q = self.r.uniform(-.25, .25); self.soft(self.food("Fried"), (x + u, y + .024 + (i % 3) * .004, z + v), (.050, .036, .044), .008, .2)
                else:
                    self.lathe(self.food("Fried"), (x + u, y + .004, z + v), [(0, 0), (.0, .020), (.012, .026), (.022, .022), (.027, 0)], 12)
        else:
            self.mound(kind, x, z, y, w - .02, d - .02, .050, seed=int(self.r.integers(1e6)))

    def case(self, x0, x1, z0, z1, y0, h, lean, shelves, rows, frame="Steel", mullions=1):
        """A glass show case on feet whose front leans back by `lean`; rows: what lies on each shelf, from below."""
        fz = lambda y: z1 - lean * (y - y0) / h; b = .011
        for x in (x0, x1):
            self.bent(frame, [(x, y0, z1), (x, y0 + h / 2, fz(y0 + h / 2)), (x, y0 + h, fz(y0 + h))], b, 4, step=.4); self.rod(frame, (x, y0, z0), (x, y0 + h, z0), b, 4)
            for y in (y0 + .012, y0 + h):
                self.rod(frame, (x, y, z0), (x, y, fz(y)), b, 4)
            s = Polygon([(-z1, y0), (-z0, y0), (-z0, y0 + h), (-fz(y0 + h), y0 + h)]); self.sheet("Glass", s, (x, 0, 0), B, UP)
        for y in (y0 + .012, y0 + h):
            self.rod(frame, (x0, y, z0), (x1, y, z0), b, 4); self.rod(frame, (x0, y, fz(y)), (x1, y, fz(y)), b, 4)
        for k in range(1, mullions + 1):
            x = x0 + (x1 - x0) * k / (mullions + 1); self.bent(frame, [(x, y0, z1), (x, y0 + h / 2, fz(y0 + h / 2)), (x, y0 + h, fz(y0 + h))], b * .7, 4, step=.4)
        self.quad("Glass", (x0, y0, z1), (x1, y0, z1), (x1, y0 + h, fz(y0 + h)), (x0, y0 + h, fz(y0 + h))); self.quad("Glass", (x0, y0 + h, fz(y0 + h)), (x1, y0 + h, fz(y0 + h)), (x1, y0 + h, z0), (x0, y0 + h, z0)); self.box(frame, x0, x1, y0, y0 + .010, z0, z1)
        for k, row in enumerate(rows):
            y = y0 + .012 + k * h / shelves; a, c = z0 + .02, fz(y) - .035
            if k:
                self.box("Glass", x0 + .012, x1 - .012, y - .006, y, a, c + .01); self.rod(frame, (x0, y - .003, c + .012), (x1, y - .003, c + .012), .006, 4)
            w = (x1 - x0 - .04) / len(row)
            for i, kind in enumerate(row):
                self.dish(kind, x0 + .02 + w * (i + .5), (a + c) / 2, y + .001, w - .035, c - a - .03)

    def stack(self, mat, x, z, y, n, rad, step=.013):
        for i in range(n):
            self.lathe(mat, (x, y + i * step, z), [(0, 0), (0, rad * .55), (.010, rad * .72), (.018, rad), (.021, rad), (.015, rad * .74), (.010, rad * .5), (.010, 0)], 22)

    def bowls(self, mat, x, z, y, n, rad):
        for i in range(n):
            self.lathe(mat, (x, y + i * .022, z), [(0, 0), (0, rad * .45), (.02, rad * .62), (.055, rad), (.058, rad), (.052, rad * .92), (.02, rad * .5), (.012, 0)], 22)

    def jar(self, x, z, y, h=.17, rad=.055, lid="Pink", fill="Fried"):
        self.lathe(self.food(fill), (x, y + .004, z), [(0, 0), (0, rad * .86), (h * .7, rad * .86), (h * .74, 0)], 14); self.lathe("Glass", (x, y, z), [(0, 0), (0, rad), (h * .86, rad), (h * .92, rad * .8)], 18); self.lathe(lid, (x, y + h * .90, z), [(0, 0), (0, rad * .92), (h * .14, rad * .92), (h * .16, 0)], 18)

    def bottle(self, x, z, y, mat):
        self.lathe(mat, (x, y, z), [(0, 0), (0, .030), (.11, .031), (.14, .022), (.155, .012), (.185, .007), (.188, 0)], 14)

    def pot(self, x, z, y, rad, h, mat="Steel", lid=True):
        self.lathe(mat, (x, y, z), [(0, 0), (0, rad * .94), (.01, rad), (h, rad), (h + .006, rad + .006), (h + .006, rad - .004), (h - .03, rad - .006)] + ([] if lid else [(h - .04, 0)]), 28)
        if lid:
            self.lathe(mat, (x, y + h + .004, z), [(0, rad + .004), (.012, rad * .9), (.03, rad * .4), (.034, .014), (.06, .016), (.066, 0)], 28)
        for k in (-1, 1):
            t = np.linspace(0, np.pi, 8); self.bent("Iron", np.stack([x + k * (rad + .030 * np.sin(t)), y + h * .72 + 0 * t, z + .045 * np.cos(t)], 1), .006, 5)

    def bench(self, c, a, l, faces, n):
        """A plank on two spread trestles with a brace; a: its direction, faces: which way people sit."""
        c, a = np.array(c, float), np.array(a, float); b = np.cross(a, UP); y = c[1]; at = lambda s, u, h: c + a * s + b * u + np.array(UP) * h; k = "x" if abs(a[0]) else "z"
        for u in (-.075, .075):
            p = at(0, u, 0); w = np.abs(a) * l / 2 + np.abs(b) * .072; self.plank(p[0] - w[0], p[0] + w[0], y + S - .042, y + S, p[2] - w[2], p[2] + w[2], k, "Top", .006)
        for s in (-l / 2 + .20, l / 2 - .20):
            o = np.sign(s) * .07
            for u in (-1, 1):
                self.bent("Wood", [at(s, u * .085, S - .04), at(s + o * .5, u * .115, S * .5), at(s + o, u * .145, 0)], .034, 4, step=.4)
            self.bent("Wood", [at(s + o * .55, -.12, .17), at(s + o * .55, 0, .17), at(s + o * .55, .12, .17)], .022, 4, step=.4)
        m = l / 2 - .22; self.bent("Wood", [at(-m, 0, .17), at(0, 0, .17), at(m, 0, .17)], .022, 4, step=.6)
        for g in (-1, 1):
            self.bent("Wood", [at(g * m, 0, .19), at(g * m * .55, 0, .31), at(g * m * .12, 0, S - .05)], .022, 4, step=.4)
        e = np.abs(a) * l / 2 + np.abs(b) * .15; self.block(c[0] - e[0], c[0] + e[0], c[2] - e[2], c[2] + e[2], y + S); yaw = float(np.arctan2(faces[0], faces[2]))
        for s in np.linspace(-l / 2 + .35, l / 2 - .35, n):
            q = at(s, 0, 0); self.info["seats"].append([round(float(q[0]), 3), y, round(float(q[2]), 3), round(yaw, 3)])

    def stool(self, x, z, faces):
        for sx in (-1, 1):
            for sz in (-1, 1):
                self.bent("Wood", [(x + sx * .11, self.fl + S - .03, z + sz * .11), (x + sx * .13, self.fl + S * .5, z + sz * .13), (x + sx * .15, self.fl, z + sz * .15)], .021, 4, step=.4)
            self.bent("Wood", [(x + sx * .137, self.fl + .15, z - .13), (x + sx * .137, self.fl + .15, z), (x + sx * .137, self.fl + .15, z + .13)], .014, 4, step=.4)
        for i in range(3):
            self.P(x - .16, x + .16, self.fl + S - .035, self.fl + S, z - .16 + i * .107, z - .16 + i * .107 + .105, mat="Top")
        self.block(x - .16, x + .16, z - .16, z + .16, self.fl + S); self.info["seats"].append([round(x, 3), self.fl, round(z, 3), round(float(np.arctan2(faces[0], faces[2])), 3)])

    def strip(self, x, z, top, k, n=5, w=.085, h=.095, a=R):
        a = np.array(a, float); b = np.cross(a, UP)
        for i in range(n):
            y1 = top - i * h; s = np.linspace(0, 1, 5); u, v = (k % 2) / 2, 1 - (k // 2) / 2
            for side in (1, -1):
                g = np.array([[np.array([x, y1 - h * (.02 + .96 * t), z]) + a * w * (c - .5) * side + b * side * (.002 + .010 * np.sin(np.pi * t) * np.sin(np.pi * c)) for c in s] for t in s[::-1]]); p, t_, n_, uv = skin(g, False); self.put("Sachet", turn_in(p, t_, n_, uv * .5 + [u, v - .5]))

    def crackers(self, x, y, z, s=1.):
        a = np.linspace(0, 2 * np.pi, 15); k = self.r.uniform(0, 6); g = np.array([np.stack([x + s * v * np.cos(a) * (1 + .08 * np.sin(a * 5 + k)), y + s * u + 0 * a, z - s * .8 * v * np.sin(a) * (1 + .08 * np.cos(a * 4 + k))], 1) for u, v in [(-.26, 0), (-.255, .045), (-.21, .075), (-.13, .078), (-.07, .050), (-.045, .014), (-.02, .012), (0, .034)]]); self.put("Bag", turn_in(*skin(g)))
        for i in range(6):
            self.lump("Paper", (x + self.r.normal(0, .02) * s, y - s * self.r.uniform(.12, .21), z + self.r.normal(0, .016) * s), .075 * s, .034 * s, self.r.uniform(0, 3), self.r.uniform(-1, 1), .35, int(self.r.integers(1e6)), .12)

    # --- walls and roofs of small eating places ---------------------------------------------------------------------------------
    def tall(self, o, a, x0, x1, y0, top0, top1, inside=True, mat="Plaster", inner="Inner", thick=.12):
        """A piece of wall from y0 up to a sloping top, plaster on both sides."""
        o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); self.sheet(mat, Polygon([(x0, y0), (x1, y0), (x1, top1), (x0, top0)]), o, a, UP, 3.2, .6)
        if inside:
            l = x1 - x0; self.sheet(inner, Polygon([(0, y0), (l, y0), (l, top0), (0, top1)]), o + a * x1 - n * thick, -a, UP, 3.2, .6)

    def zinc(self, o, a, b, w, l, mat="Zinc"):
        """A corrugated roof sheet from o along a (w) and down or up b (l)."""
        self.ribbed(mat, o, a, b, w, l, WAVE, .085, 1.6, step=.6, both=True, smooth_=True)

    def rafters(self, xs, roof, zb, sl, l, mat="Wood"):
        """Beams under a roof that slopes along sl from its back edge zb; roof(z): height of the underside."""
        for x in xs:
            a = np.array([x, roof(zb) + .035, zb + .06]); q = l - .1; n = np.cross(R, sl) * -1; n = n if n[1] > 0 else -n
            for u0, u1, v0, v1 in ((-.03, .03, -.05, .04),):
                c = lambda u, s, v: a + np.array([u, 0, 0]) + sl * s + n * v
                for face in (((u0, 0, v0), (u1, 0, v0), (u1, q, v0), (u0, q, v0)), ((u1, 0, v0), (u1, 0, v1), (u1, q, v1), (u1, q, v0)), ((u0, q, v0), (u0, q, v1), (u0, 0, v1), (u0, 0, v0)), ((u0, q, v0), (u1, q, v0), (u1, q, v1), (u0, q, v1)), ((u1, 0, v0), (u0, 0, v0), (u0, 0, v1), (u1, 0, v1))):
                    self.quad(mat, *(c(*k) for k in face), .42)

    def canopy(self, o, a, w, l, y0, y1, arms, cut=0, mat="Wood"):
        """A lower roof along a wall: from height y1 at the wall down to y0, on slanting brackets."""
        o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); d = n * l + np.array(UP) * (y0 - y1); L_ = np.linalg.norm(d); d = d / L_; self.zinc(o + UP * np.array(y1) + a * w, -a, d, w, L_) if np.cross(-a, d)[1] > 0 else self.zinc(o + UP * np.array(y1), a, d, w, L_)
        self.bar(mat, o + n * (l - .07), a, .01, w - .01, y0 - .075, y0 - .01, -.02, .02); self.bar(mat, o, a, .01, w - .01, y1 - .10, y1 - .02, .0, .05)
        for s in arms:
            p = lambda u, y: o + a * s + n * u + UP * np.array(y)
            self.bent(mat, [p(.02, y1 - .10), p(l * .5, (y0 + y1) / 2 - .06), p(l - .06, y0 - .045)], .034, 4, step=.3); self.bent(mat, [p(.01, y0 - .42), p(l * .33, y0 - .20), p(l * .66, y0 + .02)], .032, 4, step=.3)

    # --- for the carts ---------------------------------------------------------------------------------------------------------
    def wheel(self, node, x, z, r, out, spokes=32):
        """A bicycle wheel on its own node, so that a pushed cart can roll. out: the side of the cart it is on, 1 for the front."""
        c = np.array([x, r, z]); self.pivot(node, c); t = r * .085; k = np.linspace(0, 2 * np.pi, 13); self.turned("Tyre", c, F, [(t * np.cos(a), r - t + t * np.sin(a)) for a in k[::-1]], 56, node)
        self.turned("Steel", c, F, [(-.012, r - 2 * t - .010), (-.014, r - 2 * t + .006), (.014, r - 2 * t + .006), (.012, r - 2 * t - .010), (-.012, r - 2 * t - .010)], 56, node); self.turned("Steel", c, F, [(-.045, 0), (-.045, .012), (-.034, .012), (-.034, .026), (-.028, .026), (-.026, .015), (.026, .015), (.028, .026), (.034, .026), (.034, .012), (.045, .012), (.045, 0)], 18, node)
        for i in range(spokes):
            a = 2 * np.pi * i / spokes; b = a + (.42 if i % 4 < 2 else -.42); s = .031 if i % 2 else -.031
            self.rod("Steel", c + [.022 * np.cos(b), .022 * np.sin(b), s], c + [(r - 2 * t) * np.cos(a), (r - 2 * t) * np.sin(a), 0], .0016, 4, node)
        self.turned("Iron", c, F, [(-.06 if out > 0 else -.02, 0), (-.06 if out > 0 else -.02, .009), (.02 if out > 0 else .06, .009), (.02 if out > 0 else .06, 0)], 10)

    def gas(self, x, z, y, h=.44):
        """The small green cooking-gas cylinder."""
        s = h / .44; self.lathe("GasGreen", (x, y, z), [(p * s, q * s) for p, q in ((0, 0), (0, .095), (.018, .100), (.030, .112), (.055, .127), (.20, .128), (.245, .112), (.275, .070), (.285, .035), (.30, .030), (.30, 0))], 28); self.lathe("Steel", (x, y + .30 * s, z), [(0, 0), (0, .018 * s), (.05 * s, .018 * s), (.055 * s, 0)], 12); self.turned("Iron", (x, y + .335 * s, z), R, [(.015 * s, 0), (.015 * s, .02 * s), (.055 * s, .02 * s), (.055 * s, 0)], 12)
        a = np.linspace(.35, 2 * np.pi - .35, 26) + np.pi / 2; self.bent("GasGreen", np.stack([x + .072 * s * np.cos(a), 0 * a + y + .42 * s, z + .072 * s * np.sin(a)], 1), .010 * s, 6)
        for b in (1.2, 2.5, 3.8, 5.1):
            self.rod("GasGreen", (x + .072 * s * np.cos(b), y + .27 * s, z + .072 * s * np.sin(b)), (x + .072 * s * np.cos(b), y + .42 * s, z + .072 * s * np.sin(b)), .009 * s, 6)

    def sauce(self, x, z, y, mat, label=None, cap="Yellow", s=1.):
        """A sauce bottle with a label round it."""
        self.lathe(mat, (x, y, z), [(p * s, q * s) for p, q in ((0, 0), (0, .029), (.004, .032), (.12, .032), (.15, .026), (.185, .013), (.225, .012), (.225, 0))], 18); self.lathe(cap, (x, y + .220 * s, z), [(0, 0), (0, .0145 * s), (.026 * s, .0145 * s), (.028 * s, 0)], 12)
        if label:
            self.lathe(label, (x, y + .035 * s, z), [(0, .0318 * s), (.0005, .0328 * s), (.068 * s, .0328 * s), (.0685 * s, .0318 * s)], 18)

    def cabbage(self, at, s=1.):
        self.lump("Cabbage", at, .15 * s, .075 * s, self.r.uniform(0, 3), .3, .92, int(self.r.integers(1e6)), .05)

    def balls(self, mat, x, z, y, w, d, rad, layers=3):
        """Round things piled up: eggs, meatballs."""
        for l in range(layers):
            nx, nz = max(1, int((w - l * rad * 1.6) / (2 * rad))), max(1, int((d - l * rad * 1.6) / (2 * rad)))
            for i in range(nx):
                for j in range(nz):
                    self.lump(mat, (x + (i - (nx - 1) / 2) * 2 * rad, y + rad * (.9 + 1.5 * l), z + (j - (nz - 1) / 2) * 2 * rad), 2.15 * rad, rad * .98, self.r.uniform(0, 3), 0, .95, int(self.r.integers(1e6)), .015)
