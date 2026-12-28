"""Three narrow houses for an alley, seen from outside: bare plaster with a zinc roof, wood over a concrete garage with an outside stair, and a
corner house with a little shop window. python3 rumah-gang.py OUT.glb bata|kayu|warung [--ringan]"""
from deret import *
from barang import packets
from scipy.ndimage import gaussian_filter

KIND = sys.argv[2]; N = {"bata": 0, "kayu": 1, "warung": 2}[KIND]; A = np.array
UPA = A(UP, float)


class Lane(Row):
    fixed = False

    def pivot(self, name, at, parent=None, **extras):              # seen from outside only: its doors stay shut
        super().pivot(name, at, parent, **({} if self.fixed else extras))

    def bare(self, o, a, spots, area, seed=7):
        """Where the plaster has come off; area: the wall, a shapely shape. A rim of rough render runs round each spot."""
        r = np.random.default_rng(seed); n = np.cross(A(a, float), UPA)
        for u, v, rx, ry in spots:
            k = 34; t = np.arange(k) * 2 * np.pi / k; q = 1 + sum(r.normal(0, .17 / h) * np.sin(h * t + r.uniform(0, 6)) for h in (2, 3, 4, 5)) + r.normal(0, .06, k); s = Polygon(np.stack([u + rx * q * np.cos(t), v + ry * q * np.sin(t)], 1)).buffer(0)
            for m, g_, z in (("Aduk", s.buffer(.05), .006), ("Bata", s, .012)):
                g_ = g_.intersection(area); [self.sheet(m, g, A(o, float) + n * z, a, UP, 1.6 if m == "Bata" else 2.4, 1.2) for g in getattr(g_, "geoms", [g_]) if g.geom_type == "Polygon" and g.area > .01]

    def roof(self, x0, x1, zf, yf, zr, yr, zb, yb, mat="Zinc", edge="Wood"):
        """Ridge along the street; the underside is boarded, a board along every edge."""
        for z, y, d in ((zf, yf, 1), (zb, yb, -1)):
            v = A([0, yr - y, zr - z], float); l = float(np.linalg.norm(v)); e = A([x0 if d > 0 else x1, y, z], float); a = R if d > 0 else L; w = x1 - x0
            self.zinc(e, a, v / l, w, l) if mat == "Zinc" else self.slope([tuple(e), tuple(e + A(a) * w), tuple(e + A(a) * w + v), tuple(e + v)]); u = A([0, .05, 0]); c = [e - u, e + A(a) * w - u, e + A(a) * w + v - u, e + v - u]; self.quad(edge, *c[::-1], 1.2)
            self.bar(edge, (e[0], 0, z), a, 0, w, y - .13, y - .015, -.03, .005)
            for x in (x0, x1):
                p = A([x, y, z], float); q = p + v; self.quad(edge, p - [0, .14, 0], q - [0, .14, 0], q + [0, .02, 0], p + [0, .02, 0], 1.2, both=True)

    def canopy(self, x0, x1, y0, y1, zf, z0=.02, posts=False):
        """A lean-to of zinc over the door, on brackets from the wall."""
        v = A([0, y1 - y0, z0 - zf]); l = float(np.linalg.norm(v)); self.zinc((x0, y0, zf), R, v / l, x1 - x0, l); self.quad("Wood", (x0, y1 - .04, z0), (x1, y1 - .04, z0), (x1, y0 - .04, zf), (x0, y0 - .04, zf), 1.2); self.bar("Wood", (x0, 0, zf), R, 0, x1 - x0, y0 - .11, y0 - .01, -.05, -.01)
        for x in np.linspace(x0 + .14, x1 - .14, 3):
            self.rod("Wood", (x, y1 - .12, z0), (x, y0 - .07, zf - .05), .026, 4); self.rod("Wood", (x, y0 - .55, z0), (x, y0 - .02, zf - .28), .026, 4) if min(x - x0, x1 - x) < .2 else None

    def gutter(self, x0, x1, y, z, down, side=1):
        """A half-round gutter along the eaves with its downpipe. down: the pipe's path from the gutter's end."""
        a = np.linspace(np.pi, 2 * np.pi, 5 if LIGHT else 9); r = .065; p = [(z + r * np.cos(k), y + r * np.sin(k)) for k in a]
        for (z0, y0), (z1, y1) in zip(p[:-1], p[1:]): self.quad("Talang", (x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0), both=True)
        for x in (x0, x1): self.sheet("Talang", Polygon([(q[0] - z, q[1] - y) for q in p]), (x, y, z), F, UP, 1); self.sheet("Talang", Polygon([(z - q[0], q[1] - y) for q in p]), (x, y, z), B, UP, 1)
        self.pipe(down, .036, "Talang")

    def wire(self, p, q, sag=.12, r=.007, n=8):
        p, q = A(p, float), A(q, float); t = np.linspace(0, 1, 4 if LIGHT else n); c = p + (q - p) * t[:, None]; c[:, 1] -= sag * 4 * t * (1 - t); [self.rod("Black", a, b, r, 3 if LIGHT else 5) for a, b in zip(c[:-1], c[1:])]

    def hanging(self, x, y, z, seed):
        """A pot on three cords with leaves falling over its rim."""
        r = np.random.default_rng(seed); self.lathe("Clay", (x, y, z), [(0, 0), (0, .07), (.13, .10), (.15, .11), (.13, .09), (.13, 0)], 8 if LIGHT else 18); [self.rod("Black", (x + .10 * np.cos(a), y + .14, z + .10 * np.sin(a)), (x, y + .46, z), .003, 3) for a in (0, 2.1, 4.2)]
        for i in range(9 if LIGHT else 24): self.blade("Leaf" if i % 3 else "Leaf2", (x + r.normal(0, .03), y + .13, z + r.normal(0, .03)), i * 2.4, r.uniform(.26, .44), .05 if not LIGHT else .09, r.uniform(.35, .8), r.uniform(.6, 1.1), n=4 if LIGHT else 6)

    def grass(self, x, z, y, n=20, seed=1, r=.12):
        g = np.random.default_rng(seed)
        for _ in range(n // 3 if LIGHT else n):
            a, d, h = g.uniform(0, 6.3), g.uniform(0, r), g.uniform(.06, .18); p = A([x + np.sin(a) * d, y, z + np.cos(a) * d]); s = A([np.cos(a), 0, -np.sin(a)]) * .008; e = p + A([np.sin(a) * h * .5, h, np.cos(a) * h * .5]); self.quad("Leaf2", p - s, p + s, e + s * .1, e - s * .1, both=True)


H = Lane([(232, 222, 198), (214, 208, 196), (236, 226, 206)][N], [4, 9, 6][N], [1.0, .95, .9][N]); M, box, bar = H.M, H.box, H.bar
M("Bata", image=bricks(n=768, cols=7, rows=22), rough=.95); M("Aduk", image=stained((172, 164, 150), 9, 512, amount=.6), rough=.97); M("Wood", image=wood((118, 82, 54)), rough=.8); M("Pintu", [(.36, .36, .20), (.27, .14, .06), (.26, .12, .05)][N], .65); M("Kusen", (.12, .24, .20) if N == 0 else (.19, .10, .05), .6); M("Talang", (.40, .44, .46), .45, .2); M("Biru", (.04, .17, .42), .45); M("Zinc", image=rusted((182, 190, 194), (150, 84, 50), .16, seed=6), rough=.5, metal=.15, double=True)
X, D, FL = [1.75, 1.75, 1.85][N], 5.0, .14; W = 2 * X; front, left, right, back = ((-X, 0, 0), R), ((-X, 0, -D), F), ((X, 0, 0), B), ((X, 0, -D), L); fx = lambda x: x + X
bx0, bx1, bz0, bz1 = -X - .35, X + [.45, 1.25, .75][N], -D - .35, [1.55, 1.75, 1.60][N]
box("Semen", bx0, bx1, 0, FL, bz0, bz1, 2.4, skip="d"); H.floor(bx0, bx1, bz0, bz1, FL)
rng = np.random.default_rng(5)





if N == 0:
    YE, YR = 2.95, 3.95; tri = Polygon([(0, YE - .05), (D, YE - .05), (D / 2, YR - .05)]); hole = [(fx(-1.30), fx(-.42), FL + .12, 2.24), (fx(.28), fx(1.18), 1.12, 2.16)]
    H.facade(*front, W, YE, hole); H.facade(*back, W, YE, [(1.2, 2.0, FL, 2.2)]); H.doorway(*back, 1.2, 2.0, FL, 2.2, "Kusen", "Wood"); H.facade(*left, D, YE, [], top=tri); H.facade(*right, D, YE, [], top=tri); wall_ = unary_union([rect(.02, FL + .01, D - .02, YE), tri])
    H.bare(*right, ((4.35, .75, .55, .62), (3.4, .36, .55, .26)), wall_); H.bare(*left, ((.5, .7, .45, .6), (3.4, 1.9, .28, .22)), wall_, 11); H.bare(*front, ((3.32, .55, .20, .40), (.12, 1.9, .14, .24)), rect(.02, FL + .13, W - .02, 2.5).difference(unary_union([rect(a - .06, c - .1, b + .06, d + .06) for a, b, c, d in hole])), 3)
    H.roof(-X - .25, X + .25, .35, YE - .03, -D / 2, YR + .06, -D - .35, YE - .03); H.ridge((-X - .27, YR + .09, -D / 2), (X + .27, YR + .09, -D / 2), .10); M("Ridge", image=plaster((186, 104, 72)), rough=.85)
    # louvred double door, barred window
    x0, x1, y0, y1 = hole[0]; H.bar("Kusen", *front, x0 - .07, x0, y0, y1 + .07, -.02, .03); H.bar("Kusen", *front, x1, x1 + .07, y0, y1 + .07, -.02, .03); H.bar("Kusen", *front, x0, x1, y1, y1 + .07, -.02, .03); mid = (x0 + x1) / 2
    for a, b, s in ((x0, mid - .004, 1), (mid + .004, x1, -1)):
        g = lambda *q: bar("Pintu", *front, *q); H.quad("Pintu", *(A([-X + u, y, -.085]) for u, y in ((a, y0), (b, y0), (b, y1), (a, y1)))); s_ = .07; [g(*q, -.085, -.045) for q in ((a, a + s_, y0, y1), (b - s_, b, y0, y1), (a + s_, b - s_, y0, y0 + .10), (a + s_, b - s_, y1 - .08, y1), (a + s_, b - s_, y0 + .78, y0 + .86))]; g(a + s_ + .03, b - s_ - .03, y0 + .14, y0 + .74, -.085, -.065); k = 8 if LIGHT else 17
        for i in range(k):
            y = y0 + .885 + i * (y1 - y0 - .98) / k; p, q = (A([-X + u, 0, 0]) for u in (a + s_, b - s_)); h = (y1 - y0 - .98) / k; H.quad("Pintu", p + [0, y, -.045], q + [0, y, -.045], q + [0, y + h * .95, -.082], p + [0, y + h * .95, -.082])
    bar("Metal", *front, mid + .02, mid + .05, 1.18, 1.36, -.045, -.02); bar("Metal", *front, mid - .02 + .04, mid + .15, 1.28, 1.30, -.02, .0)
    x0, x1, y0, y1 = hole[1]; H.windows(*front, x0, x1, y0, y1, 2, mat="Kusen"); [H.bar("Kusen", *front, *q, -.02, .025) for q in ((x0 - .06, x0, y0 - .06, y1 + .06), (x1, x1 + .06, y0 - .06, y1 + .06), (x0, x1, y1, y1 + .06), (x0, x1, y0 - .06, y0))]; M("Besi", (.15, .07, .04), .7, .3); H.bars("Besi", *front, x0 + .06, x1 - .06, y0, y1, .10, -.01, .016, rails=(.04, .96), mid=(.5,))
    [bar("Black", *front, fx(x), fx(x) + .22, 2.40, 2.47, -.001, .004) for x in (-1.25, -.90, .35, .75)]                                              # vents under the lean-to
    H.canopy(-X - .12, X + .12, 2.42, 2.80, 1.18)
    n = 256; im = Image.new("RGB", (n, n), (226, 212, 184)); d = ImageDraw.Draw(im); c = [(190, 112, 70), (112, 140, 120), (204, 168, 96)]                 # old patterned floor tiles, four to a picture
    for i in range(2):
        for j in range(2):
            o = A([i * 128, j * 128]); q = c[(i + j) % 2]; [d.pieslice([*(o + A(k) * 128 - 42), *(o + A(k) * 128 + 42)], 0, 360, fill=q) for k in ((0, 0), (1, 0), (0, 1), (1, 1))]; d.polygon([tuple(o + A(k)) for k in ((64, 30), (98, 64), (64, 98), (30, 64))], fill=c[2]); d.ellipse([*(o + 52), *(o + 76)], fill=q); d.rectangle([*o, *(o + 127)], outline=(176, 162, 138), width=2)
    M("Ubin", image=Image.fromarray(np.clip(np.asarray(im, float) * (1 + noise(n, (24, .08), (2, .04), seed=3))[..., None], 0, 255).astype(np.uint8)), rough=.45)
    H.sheet("Ubin", rect(0, 0, W, .95), (-X, FL + .12, .95), R, B, .5); box("Semen", -X, X, FL, FL + .118, 0, .95, 2.4, skip="db"); H.floor(-X, X, 0, .95, FL + .12); box("Semen", -1.40, -.32, FL, FL + .06, .95, 1.22, 2.4, skip="db")
    H.potted(1.42, .30, FL + .12, .62, 2); H.potted(1.05, .42, FL + .12, .42, 5, "spear"); [H.hanging(x, 1.80, .92, s) for x, s in ((-X + .02, 3), (X - .28, 8))]; H.meter(*front, fx(-.13), 1.62)
    H.meter(*right, 1.0, 1.70); bar("Grey", *right, 1.40, 1.58, 1.62, 1.86, 0, .09); H.wire((X + .06, 2.70, -1.11), (X + .24, 3.42, -3.3), .22); H.wire((X + .06, 2.70, -1.11), (X + .24, 3.60, -2.0), .10); H.wire((X + .05, 1.62, -1.5), (X + .05, 1.70, -1.12), .16)
    H.gutter(-X - .27, X + .27, YE - .10, -D - .40, [(X + .20, YE - .16, -D - .40), (X + .20, YE - .40, -D - .40), (X + .06, YE - .60, -D + .16), (X + .06, FL + .02, -D + .16)]); H.block(-X, X, -D, 0, 4); H.grass(X + .10, -.35, FL, 26); H.grass(X + .10, -4.3, FL, 18, 4); size = (4.4, 4.1, 7.0)
elif N == 1:
    G, YF, YR, ZR = 2.62, 4.98, 5.86, -1.95; n = 1536; y, x = np.mgrid[:n, :n] / n; k = 40; i = np.floor(y * k).astype(int); f_y = (y * k) % 1; r = np.random.default_rng(3); g = gaussian_filter(r.standard_normal((n, n)), (.8, 30), mode="wrap"); g /= g.std(); cut = r.uniform(0, 1, k)[i]; j = np.minimum(np.abs((x * 2 + cut) % 1), 1 - np.abs((x * 2 + cut) % 1))
    M("Papan kayu", image=image((156, 112, 74), r.normal(0, .10, (k, 5))[i, np.floor((x * 2 + cut)).astype(int) % 5] + .06 * g + noise(n, (60, .07), seed=2) - .55 * np.exp(-((1 - f_y) / .05) ** 2) + .10 * f_y - .4 * np.exp(-(j / .002) ** 2)), rough=.85)
    gz = [(fx(-1.45), fx(1.45), FL, 2.32)]; H.facade(*front, W, G, gz); H.facade(*back, W, G, [(1.3, 2.1, FL, 2.2)]); H.doorway(*back, 1.3, 2.1, FL, 2.2); H.facade(*left, D, G, [(1.8, 2.5, 1.85, 2.15)]); H.facade(*right, D, G, [(.35, .85, 1.75, 2.0)]); H.windows(*left, 1.8, 2.5, 1.85, 2.15, 2, sill=False); H.louvre(*right, .35, .85, 1.75, 2.0) if not LIGHT else H.glass(*right, .35, .85, 1.75, 2.0, -.08)
    H.bare(*right, ((4.55, .55, .35, .42), (2.9, .30, .42, .20)), rect(.02, FL + .01, D - .02, G), 5); H.bare(*left, ((.45, .5, .40, .45),), rect(.02, FL + .01, D - .02, G), 6); H.bare(*front, ((.14, .7, .12, .42),), rect(.01, FL + .01, .28, G), 8)
    H.fixed = True; M("Gate", (.075, .19, .165), .5, .25, double=True); H.quad("Black", (-1.45, FL, -.55), (1.45, FL, -.55), (1.45, 2.32, -.55), (-1.45, 2.32, -.55)); [H.quad("Black", (s * 1.45, FL, -.55 if s < 0 else 0), (s * 1.45, FL, 0 if s < 0 else -.55), (s * 1.45, 2.32, 0 if s < 0 else -.55), (s * 1.45, 2.32, -.55 if s < 0 else 0), both=True) for s in (-1, 1)]; H.gate("GateL", (-1.45, FL + .02, -.06), R, 1.38, 2.10, "Gate", "Grey", 0, lattice=not LIGHT); H.gate("GateR", (.20, FL + .02, -.06), R, 1.25, 2.10, "Gate", "Grey", 1, lattice=not LIGHT); box("Frame", -1.45, 1.45, 2.26, 2.32, -.12, .0)
    # upstairs: boards all round, gables with the ridge along the street
    ys = lambda z: YR - (YR - 4.45) * (ZR - z) / (ZR + D + .35) if z < ZR else YR - (YR - 4.62) * (z - ZR) / (1.30 - ZR); area = Polygon([(0, G), (D, G), (D, ys(-D) - .05), (-ZR, YR - .05), (0, ys(0) - .05)]); dl, wl = (3.35, 4.15, G + .10, 4.50), (1.05, 1.80, 3.45, 4.35)
    up = [(fx(-1.35), fx(-.45), 3.40, 4.40), (fx(.05), fx(.85), G + .10, 4.55)]; Y0 = ys(0) - .04
    def boards(o, a, w, holes, shape):
        o, a = A(o, float), A(a, float); n_ = np.cross(a, UPA); H.sheet("Papan kayu", shape.difference(unary_union([rect(p, r_, q, s) for p, q, r_, s in holes])) if holes else shape, o, a, UP, 6.6)
        for p, q, r_, s in holes:
            for (u, v), d, l in (((p, r_), a, q - p), ((q, r_), UPA, s - r_), ((q, s), -a, q - p), ((p, s), -UPA, s - r_)): H.sheet("Wood", rect(0, 0, l, .12), o + a * u + UPA * v, d, -n_, 1)
            [bar("Wood", o, a, *e, 0, .03) for e in ((p - .07, p, r_ - .07, s + .07), (q, q + .07, r_ - .07, s + .07), (p, q, s, s + .07), (p, q, r_ - .07, r_))]
    boards(*front, W, up, rect(0, G, W, Y0)); boards(*right, D, [dl, wl], area); boards(*left, D, [(1.6, 2.5, 3.45, 4.35)], affinity.translate(affinity.scale(area, -1, 1, origin=(0, 0)), D, 0)); boards(*back, W, [(1.3, 2.2, 3.4, 4.2)], rect(0, G, W, ys(-D) - .04)); H.windows(*back, 1.3, 2.2, 3.4, 4.2, 2, mat="Wood", sill=False); H.windows(*left, 1.6, 2.5, 3.45, 4.35, 2, mat="Wood", sill=False); H.windows(*right, *wl, 2, mat="Wood", sill=False); H.windows(*front, *up[0], 2, mat="Wood", sill=False); H.doorway(*front, *up[1], "Pintu", "Wood", 3); H.doorway(*right, *dl, "Pintu", "Wood", 3)
    for x, z in ((-X, 0), (X, 0), (-X, -D), (X, -D)): box("Wood", x - .05, x + .05, G - .02, ys(z) - .06, z - .05, z + .05, 1.)
    v = A([.42, -.26, 0]); l = float(np.linalg.norm(v)); H.zinc((X + .44, 4.38, -.92), B, -v / l, .98, l); [H.rod("Wood", (X + .02, 4.25, z), (X + .40, 4.36, z), .016, 4) for z in (-.98, -1.86)]
    H.roof(-X - .30, X + .30, 1.30, 4.62, ZR, YR + .05, -D - .35, 4.45); H.rod("Zinc", (-X - .30, YR + .07, ZR), (X + .30, YR + .07, ZR), .07, 6)
    # balcony
    BZ = 1.0; box("Wood", -X - .05, X + .05, G - .06, G + .02, 0, BZ + .02, 1.); box("Wood", -X - .05, X + .05, G - .20, G - .06, BZ - .06, BZ + .02, 1.); [box("Wood", x - .05, x + .05, G - .18, G - .05, .0, BZ - .05, 1.) for x in np.linspace(-X + .1, X - .1, 5)]; [H.rod("Wood", (x, G - .75, .02), (x, G - .16, .72), .035, 4) for x in (-X + .1, X - .1)]
    [box("Wood", x - .045, x + .045, G, 4.68, BZ - .08, BZ + .01, 1.) for x in (-X, -.02, X)]; box("Wood", -X - .1, X + .1, 4.60, 4.70, BZ - .08, BZ + .01, 1.); H.bars("Wood", (-X, 0, BZ - .035), R, .05, W - .05, G + .12, G + .92, .13, 0, .035); [H.bars("Wood", (s * X, 0, 0), F, .04, BZ - .08, G + .12, G + .92, .13, 0, .035) for s in (-1, 1)]
    H.line((-X + .06, 4.36, .70), (X - .06, 4.36, .70), ((.14, "shirt", 0), (.33, "towel", 3), (.52, "trousers", 1), (.70, "trousers", 5), (.87, "shirt", 6)), .05)
    # outside stair to the side door
    sx0, sx1, z0, z1, top = X + .12, X + .92, .75, -2.95, G + .10; n_ = 13; M("Tangga", (.12, .10, .085), .7, .3)
    for i in range(n_):
        t = (i + .5) / n_; y_, z_ = FL + (top - FL) * (i + 1) / (n_ + 1), z0 + (z1 - z0) * t; box("Tangga", sx0 + .03, sx1 - .03, y_ - .03, y_, z_ - .15, z_ + .13, 1.)
    for x in (sx0, sx1):
        a, b = A([x, FL, z0 + .10]), A([x, top - .06, z1]); H.quad("Tangga", a, a + [0, .22, 0], b + [0, .04, 0], b - [0, .20, 0], both=True); H.quad("Tangga", a + [.03, 0, 0], a + [.03, .22, 0], b + [.03, .04, 0], b + [.03, -.20, 0], both=True); H.quad("Tangga", a + [0, .22, 0], a + [.03, .22, 0], b + [.03, .04, 0], b + [0, .04, 0], both=True)
    H.floor(sx0, sx1, z1, z0, top, FL, "z"); box("Wood", X, sx1 + .02, top - .07, top, -4.40, z1, 1.); H.floor(X, sx1, -4.4, z1, top); [box("Tangga", x - .035, x + .035, FL, top - .06, z - .035, z + .035) for x, z in ((sx1 - .04, -4.36), (sx1 - .04, z1 - .06), (X + .08, -4.36))]; box("Tangga", X, sx1, top - .17, top - .07, -4.40, -4.34); box("Tangga", X, sx1, top - .17, top - .07, z1 - .08, z1 - .02)
    H.bars("Wood", (sx1, 0, z1 - .03), B, 0, 1.40, top + .10, top + .92, .14, 0, .035); H.bars("Wood", (X + .04, 0, -4.38), R, 0, sx1 - X - .06, top + .10, top + .92, .14, 0, .035); a, b = A([sx1, FL + .95, z0 - .02]), A([sx1, top + .92, z1]); H.rod("Tangga", a, b, .024, 6); [H.rod("Tangga", (sx1, FL + (top - FL) * t + .05, z0 + (z1 - z0) * t), a + (b - a) * t, .016, 5) for t in np.linspace(0, 1, 6)]; H.block(sx1 - .03, sx1 + .05, z1, z0, top + .9)
    ax_, az, ay = X - .2, -3.3, ys(-3.3); H.rod("Grey", (ax_, ay - .1, az), (ax_, ay + 1.25, az), .02, 5); e = A([.94, 0, .34]); w_ = A([-.34, 0, .94]); c = A([ax_, ay + 1.18, az]); H.rod("Grey", c - e * .55, c + e * .65, .010, 4); [H.rod("Grey", c + e * t - w_ * q, c + e * t + w_ * q, .006, 3) for t, q in ((-.5, .42), (-.28, .38), (-.05, .32), (.12, .28), (.28, .25), (.44, .22), (.6, .20))]; H.wire(c - UPA * .1, (X + .02, 4.7, -2.2), .1)
    H.pipe([(-X - .06, 1.0, .10), (-X - .06, FL, .10)], .022, "Biru"); H.meter(*front, .05, 1.55); H.block(-X, X, -D, 0, 6); H.grass(-X - .12, -.6, FL, 24); H.grass(X + .10, -4.8, FL, 20, 3); size = (5.0, 6.9, 7.2)
else:
    YE, YR = 2.95, 4.55; tri = Polygon([(0, YE - .05), (D, YE - .05), (D / 2, YR - .06)]); ho = [(fx(-1.50), fx(.10), 1.10, 2.25), (fx(.55), fx(1.42), FL + .04, 2.25)]
    H.facade(*front, W, YE, ho); H.facade(*back, W, YE, [(1.2, 2.1, 1.2, 2.2)]); H.windows(*back, 1.2, 2.1, 1.2, 2.2); H.facade(*left, D, YE, [(2.0, 2.9, 1.2, 2.2)], top=tri); H.windows(*left, 2.0, 2.9, 1.2, 2.2); H.facade(*right, D, YE, [], top=tri); H.doorway(*front, *ho[1], "Pintu", "Kusen", 3); area = unary_union([rect(.02, FL + .01, D - .02, YE), tri]); H.bare(*right, ((.75, .42, .42, .26), (3.0, 3.25, .30, .20)), area, 13); H.bare(*left, ((4.2, .6, .5, .5), (1.0, 2.4, .3, .25)), area.difference(rect(1.9, 1.0, 3.0, 2.3)), 14)
    im = np.asarray(roof_tiles((192, 98, 62)), float); k = np.clip(noise(512, (44, 1), (9, .5), seed=12) - .55, 0, 1)[..., None] * .75; M("Tiles", image=Image.fromarray(np.clip(im * (1 - k) + A((104, 112, 58)) * im.mean(-1, keepdims=True) / 120 * k, 0, 255).astype(np.uint8)), rough=.88); M("Ridge", image=plaster((170, 84, 54)), rough=.85)
    H.roof(-X - .28, X + .28, .42, YE - .03, -D / 2, YR + .05, -D - .42, YE - .03, "Tiles"); H.ridge((-X - .30, YR + .10, -D / 2), (X + .30, YR + .10, -D / 2), .12); H.canopy(-X - .02, .55, 2.36, 2.72, 1.05); [bar("Kusen", *front, *q, -.02, .03) for a, b, c, d in ho for q in ((a - .06, a, c, d + .06), (b, b + .06, c, d + .06), (a, b, d, d + .06))]
    # the shop behind the window
    x0, x1, y0, y1, zb = -1.50, .10, 1.10, 2.25, -.85; M("Dalam", (.46, .40, .30), .9); H.quad("Dalam", (x0 - .1, y0 - .1, zb), (x1 + .1, y0 - .1, zb), (x1 + .1, y1 + .2, zb), (x0 - .1, y1 + .2, zb)); H.quad("Dalam", (x0 - .1, y0 - .02, -.1), (x1 + .1, y0 - .02, -.1), (x1 + .1, y0 - .02, zb), (x0 - .1, y0 - .02, zb)); H.quad("Dalam", (x0 - .1, y0 - .1, -.1), (x0 - .1, y0 - .1, zb), (x0 - .1, y1 + .2, zb), (x0 - .1, y1 + .2, -.1), both=True); H.quad("Dalam", (x1 + .1, y0 - .1, zb), (x1 + .1, y0 - .1, -.1), (x1 + .1, y1 + .2, -.1), (x1 + .1, y1 + .2, zb), both=True); H.quad("Dalam", (x0 - .1, y1 + .02, zb), (x1 + .1, y1 + .02, zb), (x1 + .1, y1 + .02, -.1), (x0 - .1, y1 + .02, -.1))
    box("Wood", x0 - .12, x1 + .12, y0 - .05, y0, -.12, .30, 1.); [H.rod("Wood", (x, y0 - .40, .02), (x, y0 - .06, .24), .022, 4) for x in (x0 + .1, x1 - .1)]
    for h in (y0 + .32, y0 + .64): box("Wood", x0 - .08, x1 + .08, h - .025, h, zb, zb + .28, 1.)
    for h in (y0, y0 + .32, y0 + .64): H.row((x0 - .05, zb + (.26 if h > y0 else .36)), (x1 + .05, zb + (.26 if h > y0 else .36)), F, h, .30, .10) if not LIGHT or h > y0 + .5 else None
    H.stock(); M("Toples", (.75, .86, .90), .08, alpha=.40); M("Permen", (.75, .24, .08), .5); M("Kerupuk", (.86, .68, .36), .6); M("Tutup", (.70, .08, .06), .4)
    for i, x in enumerate((-1.36, -1.16, -.96)): H.lathe("Permen" if i % 2 else "Kerupuk", (x, y0, .12), [(0, 0), (0, .070), (.15, .070), (.16, 0)], 8 if LIGHT else 16); H.lathe("Tutup", (x, y0 + .19, .12), [(0, 0), (0, .068), (.03, .068), (.032, 0)], 8 if LIGHT else 16); H.lathe("Toples", (x, y0, .12), [(0, .076), (.18, .076), (.19, .066)], 8 if LIGHT else 16)
    M("BoxC", (.52, .34, .18), .85); box("BoxC", -.62, -.28, y0, y0 + .20, .0, .24); box("White", -.10, .04, y0, y0 + .16, .04, .22)
    # strings of sachets under the lean-to, like curtains
    im = packets(); n = 128; s_ = Image.new("RGB", (6 * 64, 512)); d = ImageDraw.Draw(s_); cols = [((206, 60, 130), (250, 214, 90)), ((232, 180, 50), (190, 50, 40)), ((70, 150, 90), (240, 236, 220)), ((120, 74, 160), (240, 200, 220)), ((210, 74, 50), (250, 240, 220)), ((52, 120, 180), (250, 220, 90))]
    for i, (c1, c2) in enumerate(cols):
        for j in range(6): x, y = i * 64, j * 85; d.rectangle([x, y, x + 63, y + 84], fill=c1); d.rectangle([x, y, x + 63, y + 5], fill=tuple(int(v * .7) for v in c1)); d.ellipse([x + 12, y + 20, x + 52, y + 56], fill=c2); d.rectangle([x + 10, y + 62, x + 54, y + 72], fill=(250, 250, 246))
    M("Renceng", image=s_, rough=.35, metal=.1, double=True)
    for row, zz in ((0, .42), (1, .16)):
        for i in range(9 if row == 0 else 10):
            c = (i * 5 + row * 2) % 6; x = x0 + .02 + i * .165 + rng.uniform(-.015, .015) + row * .05; w_, l_ = .095, rng.uniform(.42, .62) * (1 if row == 0 else .9); yt = 2.32 - .0 * row; a = rng.uniform(-.25, .25); e = A([np.cos(a), 0, np.sin(a)]) * w_ / 2; k_ = 1 if LIGHT else 6
            for j in range(k_):
                bz = lambda t: A([x, yt - l_ * t, zz + .012 * np.sin(t * 19 + i)]); p, q = bz(j / k_), bz((j + 1) / k_); u0, u1 = c / 6 + .004, (c + 1) / 6 - .004; P_ = [q - e, q + e, p + e, p - e]; nn = np.cross(P_[1] - P_[0], P_[3] - P_[0]); H.put("Renceng", turn_in(P_, [(0, 1, 2), (0, 2, 3)], np.tile(nn / np.linalg.norm(nn), (4, 1)), [(u0, 1 - (j + 1) / k_), (u1, 1 - (j + 1) / k_), (u1, 1 - j / k_), (u0, 1 - j / k_)]))
    H.rod("Black", (x0 - .1, 2.325, .42), (x1 + .12, 2.325, .42), .006, 4); H.rod("Black", (x0 - .1, 2.325, .16), (x1 + .12, 2.325, .16), .006, 4); [H.rod("Black", (x, 2.325, .42), (x, 2.42, .42), .004, 3) for x in (x0, x1)]
    # bench, mat, side wall
    cx, cz = -.75, .88; box("Wood", cx - .72, cx + .72, FL + .42, FL + .46, cz - .15, cz + .15, 1.); [H.rod("Wood", (cx + s * .55, FL + .42, cz + t * .08), (cx + s * .66, FL, cz + t * .15), .025, 4) for s in (-1, 1) for t in (-1, 1)]; [H.rod("Wood", (cx + s * .61, FL + .20, cz - .11), (cx + s * .61, FL + .20, cz + .11), .018, 4) for s in (-1, 1)]; H.rod("Wood", (cx - .61, FL + .20, cz), (cx + .61, FL + .20, cz), .018, 4); H.info["seats"] += [[round(cx + q, 2), FL + .01, cz, 0] for q in (-.35, .35)]; H.block(cx - .7, cx + .7, cz - .15, cz + .15, FL + .46)
    M("Keset", (.40, .27, .14), .98); box("Keset", .60, 1.38, FL, FL + .02, .25, .72)
    H.cooler(*right, 2.0, 2.05); [bar("Grey", *right, 2.0 + x, 2.03 + x, 2.0, 2.05, 0, .36) for x in (.08, .66)]; H.pipe([(X + .04, 2.25, -1.96), (X + .04, 2.25, -1.45), (X + .04, 1.55, -1.45)], .02); H.meter(*right, 1.34, 1.30)
    H.pipe([(X + .16, FL, -.90), (X + .16, FL + .42, -.90), (X + .16, FL + .42, -1.40), (X + .16, FL, -1.40)], .024); H.lathe("Biru", (X + .16, FL + .43, -1.12), [(-.05, .055), (.04, .06), (.05, .05), (.08, .045), (.085, 0)], 8 if LIGHT else 18)
    H.lathe("Biru", (X + .42, FL, -4.35), [(0, 0), (0, .25), (.02, .27), (.28, .275), (.30, .29), (.33, .275), (.60, .275), (.62, .29), (.65, .275), (.86, .265), (.90, .25), (.90, .235), (.87, .23), (.87, 0)], 12 if LIGHT else 36); H.block(X + .14, X + .70, -4.63, -4.07, FL + .9)
    H.gutter(-X - .30, X + .30, YE - .10, .47, [(X + .22, YE - .16, .47), (X + .22, YE - .34, .47), (X + .06, YE - .52, .08), (X + .06, FL + .02, .08)]); H.gutter(-X - .30, X + .30, YE - .10, -D - .47, [(X + .22, YE - .16, -D - .47), (X + .22, YE - .34, -D - .47), (X + .06, YE - .52, -D + .10), (X + .06, FL + .02, -D + .10)])
    H.block(-X, X, -D, 0, 4.5); H.grass(-X - .12, -.5, FL, 22); H.grass(X + .30, -2.4, FL, 26, 5); size = (4.9, 4.75, 7.1)
H.ends(f"rumah-gang-{KIND}", size, (0, 0, 4.6))
