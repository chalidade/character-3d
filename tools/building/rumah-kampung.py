"""Three single-storey village houses on their plots, .025 m to a pixel of the sheet's front views: wood with a tiled roof, bare brick with zinc, and a
painted modern one. python3 rumah-kampung.py OUT.glb tradisional|semi-permanen|modern [--ringan]"""
from deret import *

KIND = sys.argv[2]; N = {"tradisional": 0, "semi-permanen": 1, "modern": 2}[KIND]


def boards(rgb, n=1024, cols=10, seed=4):
    """Upright planks with dark joints, a little uneven in colour."""
    y, x = np.mgrid[:n, :n] / n; r = np.random.default_rng(seed); i = np.floor(x * cols).astype(int); f = (x * cols) % 1; g = noise(n, (2, 1), seed=seed); g = gaussian_filter(g, (26, .6), mode="wrap"); g /= g.std()
    return image(rgb, r.normal(0, .09, cols)[i] + .07 * g + noise(n, (60, .05), seed=2) - .55 * np.exp(-(np.minimum(f, 1 - f) / .035) ** 2) - .12 * (y > .88) * (y - .88) / .12)


from scipy.ndimage import gaussian_filter
H = Row([(150, 104, 66), (232, 230, 224), (240, 228, 190)][N], [3, 12, 5][N], [.5, .95, .4][N], look=boards((250, 246, 240)) if N == 0 else None); M, box, bar = H.M, H.box, H.bar
M("Tiles", image=roof_tiles((186, 92, 58)), rough=.85); M("Ridge", image=plaster((166, 80, 52)), rough=.85); M("Wood", image=wood((122, 80, 48)), rough=.75); M("Pintu", [(.27, .125, .055), (.29, .15, .07), (.78, .78, .76)][N], .6); M("Daun jendela", (.085, .20, .09), .7)
im = image((158, 134, 98), noise(512, (40, .10), (6, .06), (1, .05), seed=6)); g_ = np.clip(noise(512, (46, 1), (10, .5), seed=9) * .9 + .15, 0, 1)[..., None]; M("Tanah", image=Image.fromarray((np.asarray(im, float) * (1 - g_) + np.asarray(image((98, 118, 62), noise(512, (8, .12), (1, .14), seed=8)), float) * g_).astype(np.uint8)), rough=1)
X, D, FL = 3.1, 4.8, [.55, .30, .30][N]; W = 2 * X; PX, PZ, PB = 4.2, 3.0, -7.0; front, left, right, back = ((-X, 0, 0), R), ((-X, 0, -D), F), ((X, 0, 0), B), ((X, 0, -D), L); fx = lambda x: x + X
H.sheet("Tanah", rect(0, 0, 2 * PX, PZ - PB), (-PX, .02, PZ), R, B, 4.); H.floor(-PX, PX, PB, PZ, .02)
post = lambda x, z, y0, y1, r=.06, m="Wood": box(m, x - r, x + r, y0, y1, z - r, z + r, 2, skip="d")


def annex(ye, mat, y1=2.9):
    """The lower kitchen behind the house, its roof falling backwards."""
    x0, x1, z = -X + .5, X - .2, -D - 1.6; lo = ye + (y1 + .12 - ye) * .3 / 1.9 - .06; hi = y1 + .06; H.facade((x0, 0, z), F, 1.6, lo, [], top=Polygon([(0, lo - .1), (1.6, lo - .1), (1.6, hi), (0, lo)])); H.facade((x1, 0, -D), B, 1.6, lo, [(.5, 1.2, 1.7, 2.05)], top=Polygon([(0, lo - .1), (1.6, lo - .1), (1.6, lo), (0, hi)])); H.windows((x1, 0, -D), B, .5, 1.2, 1.7, 2.05, 2, sill=False); H.facade((x1, 0, z), L, x1 - x0, lo, [(.5, 1.35, FL, 2.25)]); H.doorway((x1, 0, z), L, .5, 1.35, FL, 2.25)
    v = np.array([0, y1 + .12 - ye, 1.9]); l = float(np.linalg.norm(v)); a, b = x0 - .25, x1 + .25
    H.slope([(b, ye, z - .3), (a, ye, z - .3), (a, y1 + .12, -D), (b, y1 + .12, -D)]) if mat == "Tiles" else H.zinc((b, ye, z - .3), L, v / l, b - a, l)
    H.quad("Wood", (a, ye - .04, z - .3), (b, ye - .04, z - .3), (b, y1 + .08, -D), (a, y1 + .08, -D), 1.); bar("Wood", (b, 0, z - .3), L, 0, b - a, ye - .13, ye, -.03, .01); box("Semen", x0 - .04, x1 + .04, 0, FL * .8, z - .04, -D, 2.4, skip="db")


def pillar(x, z, h=1.3, w=.26, m="Cat"):
    box(m, x - w / 2, x + w / 2, 0, h, z - w / 2, z + w / 2, 7, skip="d"); box("Semen", x - w / 2 - .03, x + w / 2 + .03, h, h + .07, z - w / 2 - .03, z + w / 2 + .03, 2)


def yard(h=1.15, m="Cat"):
    """Plastered walls round the plot, the street side left open."""
    for x0, x1, z0, z1 in ((-PX, -PX + .12, PB, PZ - .1), (PX - .12, PX, PB, PZ - .1), (-PX + .12, PX - .12, PB, PB + .12)):
        box(m, x0, x1, 0, h, z0, z1, 7, skip="d"); box("Semen", x0 - .02, x1 + .02, h, h + .05, z0 - .02, z1 + .02, 2.4); H.block(x0, x1, z0, z1, h)


H.block(-X, X, -D - 1.6, 0, 5)
if N == 0:
    EY, RY, ZR = 3.62, 5.85, -2.4; box("Semen", -X - .03, X + .03, 0, FL - .12, -D - .03, .02, 2.4, skip="d")
    holes = [(fx(-2.35), fx(-1.40), 1.45, 2.85), (fx(1.40), fx(2.35), 1.45, 2.85), (fx(-.52), fx(.52), FL, 2.95)]; tri = Polygon([(0, 3.7), (D, 3.7), (-ZR, 5.62)])
    H.facade(*front, W, 3.75, holes, 2.6); H.facade(*back, W, 3.75, [(1.2, 2.0, 1.6, 2.6)], 2.6); H.windows(*back, 1.2, 2.0, 1.6, 2.6, mat="Wood")
    H.facade(*left, D, 3.75, [(1.0, 1.9, 1.45, 2.75), (3.0, 3.9, 1.45, 2.75)], 2.6, top=Polygon([(0, 3.7), (D, 3.7), (D + ZR, 5.62)])); H.facade(*right, D, 3.75, [(1.0, 1.9, 1.45, 2.75)], 2.6, top=tri)
    for o, a, x0, x1, y0, y1 in ((*front, *holes[0]), (*front, *holes[1]), (*left, 1.0, 1.9, 1.45, 2.75), (*left, 3.0, 3.9, 1.45, 2.75), (*right, 1.0, 1.9, 1.45, 2.75)):
        H.windows(o, a, x0, x1, y0, y1, 2, .32, "Wood", .055, sill=False); [bar("Wood", o, a, *q, 0, .035) for q in ((x0 - .07, x0, y0 - .07, y1 + .07), (x1, x1 + .07, y0 - .07, y1 + .07), (x0, x1, y1, y1 + .07), (x0, x1, y0 - .07, y0))]
        for a0, a1 in ((x0 - .50, x0 - .08), (x1 + .08, x1 + .50)):                              # shutters folded back against the wall
            [bar("Daun jendela", o, a, *q, .0, .05) for q in ((a0, a0 + .06, y0, y1 - .3), (a1 - .06, a1, y0, y1 - .3), (a0 + .06, a1 - .06, y0, y0 + .07), (a0 + .06, a1 - .06, y1 - .37, y1 - .3))]
            k = 6 if LIGHT else 13; H.quad("Daun jendela", *(np.array(o, float) + np.array(a) * u + np.array([0, y, 0]) + np.cross(a, UP) * .012 for u, y in ((a0, y0), (a1, y0), (a1, y1 - .3), (a0, y1 - .3))))
            for i in range(k):
                y = y0 + .08 + i * (y1 - y0 - .46) / k; bar("Daun jendela", o, a, a0 + .06, a1 - .06, y, y + .035, .012, .038)
    for a, b, s in ((-.52, 0, 1), (0, .52, -1)):
        H.doorway(*front, fx(a), fx(b), FL, 2.55, "Pintu", "Wood", 3, grip=s)
    H.windows(*front, fx(-.52), fx(.52), 2.55, 2.95, 2, mat="Wood", sill=False); [bar("Wood", *front, fx(a), fx(b), c, d, 0, .035) for a, b, c, d in ((-.60, -.52, FL, 3.03), (.52, .60, FL, 3.03), (-.52, .52, 2.95, 3.03))]
    # the roof: steep over the house, flatter over the porch
    p = lambda x, y, z: (x, y, z); e = 3.72; H.slope([(-e, EY, .12), (e, EY, .12), (e - .38, RY, ZR), (-e + .38, RY, ZR)]); H.slope([(-e - .06, 2.86, 1.78), (e + .06, 2.86, 1.78), (e, EY + .02, .10), (-e, EY + .02, .10)]); H.slope([(e, 3.35, -D - .5), (-e, 3.35, -D - .5), (-e + .38, RY, ZR), (e - .38, RY, ZR)])
    H.quad("Wood", (-e, EY - .05, .12), (-e + .38, RY - .05, ZR), (e - .38, RY - .05, ZR), (e, EY - .05, .12), 1.); H.quad("Wood", (-e, 2.82, 1.78), (-e, EY - .04, .10), (e, EY - .04, .10), (e, 2.82, 1.78), 1.); H.quad("Wood", (e, 3.31, -D - .5), (e - .38, RY - .05, ZR), (-e + .38, RY - .05, ZR), (-e, 3.31, -D - .5), 1.)
    H.ridge((-e + .36, RY + .05, ZR), (e - .36, RY + .05, ZR), .12); bar("Wood", (-e, 0, 1.78), R, 0, 2 * e, 2.72, 2.87, -.03, .012); bar("Wood", (e, 0, -D - .5), L, 0, 2 * e, 3.22, 3.36, -.03, .012)
    for s in (-1, 1):
        for a, b in (((s * e, EY, .12), (s * (e - .38), RY, ZR)), ((s * e, 2.86, 1.78), (s * e, EY, .12)), ((s * e, 3.35, -D - .5), (s * (e - .38), RY, ZR))):
            a, b = np.array(a), np.array(b); H.quad("Wood", *((a - [0, .16, 0], b - [0, .16, 0], b + [0, .03, 0], a + [0, .03, 0])), 1., both=True)
    # the porch
    box("Wood", -X, X, FL - .10, FL, 0, 1.55, 1.2); H.floor(-X, X, 0, 1.55, FL); [box("Semen", x - .16, x + .16, 0, FL - .10, 1.20, 1.50, 2.4, skip="d") for x in (-2.9, -.85, .85, 2.9)]
    for x in (-2.98, -.85, .85, 2.98):
        post(x, 1.46, FL, 2.98); [H.rod("Wood", (x, 2.38, 1.46), (x + s * .42, 2.84, 1.46), .032, 4) for s in (-1, 1) if abs(x + s * .42) < 3.1]
    box("Wood", -3.3, 3.3, 2.76, 2.88, 1.41, 1.51, 1.)
    for o, a, u0, u1 in (((-2.92, 0, 1.46), R, 0, 2.01), ((.91, 0, 1.46), R, 0, 2.01), ((-2.98, 0, 0), F, 0, 1.4), ((2.98, 0, 1.40), B, 0, 1.4)):
        H.bars("Wood", o, a, u0, u1, FL + .10, FL + .80, .13, 0, .045, mid=(.86,))
    for i in range(3):
        box("Semen", -.80, .80, 0, FL - .14 - i * .15, 1.55 + i * .28, 1.83 + i * .28, 2.4, skip="db")
    bx, bz = 1.95, .42; box("Wood", bx - .85, bx + .85, FL + .40, FL + .45, bz - .28, bz + .28, 1.); [box("Wood", bx + sx - .03, bx + sx + .03, FL, FL + (.90 if z < 0 else .66), bz + z - .03, bz + z + .03, 1.) for sx in (-.80, .80) for z in (-.26, .26)]; [box("Wood", bx - .8, bx + .8, FL + y, FL + y + .07, bz - .28, bz - .25, 1.) for y in (.62, .80)]; [box("Wood", bx + s * .80 - .03, bx + s * .80 + .03, FL + .64, FL + .68, bz - .26, bz + .30, 1.) for s in (-1, 1)]
    annex(2.45, "Tiles", 3.05); H.potted(-3.55, 1.75, .02, .95, 1); H.potted(3.55, 1.75, .02, 1.0, 5)
    # picket fence with the gate ajar
    def pickets(p, q):
        p, q = np.array(p, float), np.array(q, float); l = float(np.linalg.norm(q - p)); a = (q - p) / l; n = np.cross(a, UP)
        for y in (.32, .78): bar("Wood", p, a, 0, l, y, y + .07, -.045, -.01)
        k = max(2, round(l / (.24 if LIGHT else .165)))
        for i in range(k):
            u = (i + .5) * l / k; w = .042; bar("Wood", p, a, u - w, u + w, .06, .98, -.01, .015)
        lo, hi = np.minimum(p, q), np.maximum(p, q); H.block(lo[0] - .05, hi[0] + .05, lo[2] - .05, hi[2] + .05, 1.05)
    pickets((-PX, 0, PZ), (-.80, 0, PZ)); pickets((.80, 0, PZ), (PX, 0, PZ)); pickets((-PX, 0, PB), (-PX, 0, PZ)); pickets((PX, 0, PZ), (PX, 0, PB)); pickets((.80, 0, PZ), (1.45, 0, PZ - 1.2)); [post(x, z, 0, 1.12, .06) for x, z in ((-PX, PZ), (-.80, PZ), (.80, PZ), (PX, PZ))]
elif N == 1:
    M("Bata", image=bricks(), rough=.95); YR = 5.75; y_ = lambda x: 3.72 + (YR - 3.72) * (1 - abs(x) / X); gable = lambda f: Polygon([(0, 3.7), (W, 3.7), (X, YR)])
    fr = [(fx(-2.40), fx(-1.40), 1.45, 2.80), (fx(1.25), fx(2.25), 1.45, 2.80), (fx(-.60), fx(.25), FL, 2.75)]; H.facade(*front, W, 3.75, fr, top=gable(0)); H.facade(*back, W, 3.75, [], top=gable(1))
    H.facade(*left, D, 3.75, [(1.1, 2.0, 1.45, 2.6), (3.3, 4.1, 2.2, 2.6)]); H.facade(*right, D, 3.75, [(2.4, 3.3, 1.45, 2.6)]); H.windows(*left, 1.1, 2.0, 1.45, 2.6, 2, .35); H.windows(*left, 3.3, 4.1, 2.2, 2.6, 2, sill=False); H.windows(*right, 2.4, 3.3, 1.45, 2.6, 2, .35)
    H.windows(*front, *fr[0], 2, .36); H.windows(*front, *fr[1], 2, .36); H.doorway(*front, *fr[2], "Pintu", "Wood", 1); box("Semen", -X - .03, X + .03, 0, FL, -D - .03, .02, 2.4, skip="d"); rr = np.random.default_rng(7)
    def bare(o, a, w, spots, holes):                                                               # where the plaster has come off
        cut = unary_union([rect(x0 - .02, y0 - .02, x1 + .02, y1 + .02) for x0, x1, y0, y1 in holes]) if holes else Polygon(); o, a = np.array(o, float), np.array(a, float)
        for u, v, rx, ry in spots:
            k = 26; t = np.arange(k) * 2 * np.pi / k; q = 1 + sum(rr.normal(0, .16 / h) * np.sin(h * t + rr.uniform(0, 6)) for h in (2, 3, 4)) + rr.normal(0, .05, k); s = Polygon(np.stack([u + rx * q * np.sign(np.cos(t)) * abs(np.cos(t)) ** .7, v + ry * q * np.sign(np.sin(t)) * abs(np.sin(t)) ** .7], 1)).buffer(0).intersection(rect(.01, FL + .02, w - .01, 5.4)).difference(cut)
            for g in getattr(s, "geoms", [s]):
                if g.area > .02 and g.geom_type == "Polygon": H.sheet("Bata", g, o + np.cross(a, UP) * .012, a, UP, 3.2, 1.2)
    bare(*front, W, ((.35, 1.1, .5, .55), (2.0, 1.2, .55, .7), (4.0, 1.6, .28, .9), (5.6, .9, .55, .45), (3.25, 4.6, .30, .40), (1.5, 3.1, .35, .22)), fr); bare(*left, D, ((4.4, 1.0, .5, .6), (.6, 2.9, .5, .4), (2.6, .8, .7, .35)), [(1.1, 2.0, 1.45, 2.6)]); bare(*right, D, ((.5, 1.0, .5, .5), (4.0, 2.4, .5, .5), (1.6, 3.1, .4, .3)), [(2.4, 3.3, 1.45, 2.6)])
    H.ridged(-3.65, 3.65, 0, .55, -D - .35, 3.52, 5.90, "Zinc", "Wood", .16); [box("Wood", x - .05, x + .05, y_(x) - .10, y_(x) + .0, 0, .52, 1.) for x in (-2.3, -1.2, 0, 1.2, 2.3)]
    box("Semen", -X, X, 0, FL, 0, 1.65, 2.4, skip="d"); H.floor(-X, X, 0, 1.65, FL); v = np.array([0, -.62, 1.85]); l = float(np.linalg.norm(v)); H.zinc((-X - .20, 2.93, 1.87), R, -v / l, W + .4, l)
    for x in (-2.90, -.72, .62, 2.90):
        post(x, 1.60, FL, 2.96, .05); [H.rod("Wood", (x, 2.45, 1.60), (x + s * .38, 2.86, 1.60), .028, 4) for s in (-1, 1) if abs(x + s * .38) < 3.0]; H.rod("Wood", (x, 2.98, 1.6), (x, 3.48, .02), .035, 4)
    box("Wood", -X - .1, X + .1, 2.86, 2.95, 1.56, 1.64, 1.); H.quad("Wood", (-X - .1, 3.42, .02), (X + .1, 3.42, .02), (X + .1, 3.56, .02), (-X - .1, 3.56, .02), 1.)
    bx, bz = -1.95, .55; [box("Wood", bx - .75, bx + .75, FL + y, FL + y + .05, bz + z0, bz + z1, 1.) for y, z0, z1 in ((.40, -.25, .25), (.60, -.30, -.27), (.78, -.30, -.27))]; [box("Wood", bx + s * .72 - .03, bx + s * .72 + .03, FL, FL + h, bz + z - .03, bz + z + .03, 1.) for s in (-1, 1) for z, h in ((-.28, .86), (.24, .62))]; [box("Wood", bx + s * .72 - .03, bx + s * .72 + .03, FL + .60, FL + .64, bz - .28, bz + .27, 1.) for s in (-1, 1)]
    H.lathe("Clay", (2.45, FL, .75), [(0, 0), (0, .19), (.12, .28), (.32, .34), (.50, .32), (.64, .22), (.70, .20), (.76, .25), (.80, .25), (.78, .20), (.60, .18)], 12 if LIGHT else 28); annex(2.35, "Zinc"); H.meter(*right, .7, 1.5)
    n = 256; yy, xx = np.mgrid[:n, :n] / n; wire = np.minimum(abs(((xx + yy) * 4) % 1 - .5), abs(((xx - yy) * 4) % 1 - .5)) < .055; a_ = np.zeros((n, n, 4), np.uint8); a_[..., :3] = (120, 124, 122); a_[..., 3] = wire * 255; M("Kawat", image=Image.fromarray(a_), rough=.5, metal=.5, double=True); yard()
    for x0, x1 in ((-PX + .13, -.95), (.95, PX - .13)):
        box("Cat", x0, x1, 0, .42, PZ - .16, PZ - .04, 7, skip="d"); H.quad("Kawat", (x0, .42, PZ - .10), (x1, .42, PZ - .10), (x1, 1.12, PZ - .10), (x0, 1.12, PZ - .10), .42); H.rod("Pipe", (x0, 1.13, PZ - .10), (x1, 1.13, PZ - .10), .022, 5); H.block(x0, x1, PZ - .16, PZ - .04, 1.15)
    [pillar(x, PZ - .10) for x in (-PX + .13, -.95, .95, PX - .13)]
else:
    M("Cat bawah", lin((118, 190, 182)), .93, image=stained((250, 248, 244), 11, amount=.35)); M("Keramik", image=tiles((206, 206, 200), n=768, cols=6, rows=6, seed=5), rough=.45); LO = ("Cat bawah", 1.95); YR = 5.70
    fr = [(fx(-2.35), fx(-1.30), 1.15, 2.85), (fx(1.05), fx(2.10), 1.15, 2.85), (fx(-.35), fx(.55), FL, 2.85)]; top = Polygon([(0, 3.7), (W, 3.7), (X, YR)])
    H.facade(*front, W, 3.75, fr, low=LO, top=top); H.facade(*back, W, 3.75, [], low=LO, top=top); H.facade(*left, D, 3.75, [(2.6, 3.6, 1.15, 2.65)], low=LO); H.facade(*right, D, 3.75, [(1.4, 2.4, 1.15, 2.65)], low=LO); H.windows(*left, 2.6, 3.6, 1.15, 2.65, 2, .38); H.windows(*right, 1.4, 2.4, 1.15, 2.65, 2, .38)
    H.windows(*front, *fr[0], 2, .40); H.windows(*front, *fr[1], 2, .40); H.doorway(*front, *fr[2], "Pintu", "Frame", 3, vent=.38); bar("Cat", *front, fx(-2.55), fx(-1.10), 2.95, 3.03, 0, .42); box("Semen", -X - .03, X + .03, 0, FL * .8, -D - .03, .02, 2.4, skip="d")
    H.ridged(-3.65, 3.65, 0, .45, -D - .45, 3.52, 5.90); q0, q1, qm, zf = -.95, 3.55, 1.30, 1.95; H.ridged(q0, q1, qm, zf, -1.1, 3.42, 4.90)
    b0, b1 = -.45, 3.05; H.solid("Cat", Polygon([(b0, 3.0), (b0 + .5, 3.12), (b1 - .5, 3.12), (b1, 3.0), (b1, 3.60), (qm + .1, 4.72), (qm - .1, 4.72), (b0, 3.60)]), (0, 0, 1.52), R, UP, .16, tex=7, back=True); H.quad("White", (b0, 3.36, 1.52), (b0, 3.36, 0), (b1, 3.36, 0), (b1, 3.36, 1.52)); [bar("Cat", o, a, 0, 1.52, 3.02, 3.42, -.14, 0) for o, a in (((b1, 0, 1.52), B), ((b0, 0, 0), F))]
    for x in (b0 + .16, b1 - .16):
        box("Bata muda", x - .20, x + .20, FL, 1.35, 1.40, 1.80, 2.) ; box("Cat", x - .24, x + .24, 1.35, 1.43, 1.36, 1.84, 7); box("Cat", x - .13, x + .13, 1.43, 2.90, 1.47, 1.73, 7); box("Cat", x - .20, x + .20, 2.88, 3.02, 1.40, 1.80, 7)
    M("Bata muda", image=stone((196, 168, 138)), rough=.9); box("Keramik", b0 - .1, b1 + .1, 0, FL, 0, 1.92, 2.4, skip="db"); H.floor(b0 - .1, b1 + .1, 0, 1.92, FL); box("Keramik", -.50, .70, 0, .15, 1.92, 2.22, 2.4, skip="db"); H.sheet("Keramik", rect(0, 0, 1.4, PZ - 2.2), (-.6, .035, PZ), R, B, 2.4)
    annex(2.45, "Tiles", 3.05); H.potted(-2.75, 1.0, .02, .95, 3, "spear"); H.potted(b1 - .55, 1.62, FL, .7, 6, "spear"); H.vase(3.55, 2.15, .02, .22, .36) if not LIGHT else H.lathe("Clay", (3.55, .02, 2.15), [(0, 0), (0, .15), (.30, .23), (.34, .23), (.30, 0)], 8)
    M("Bunga", lin((214, 74, 138)), .7, double=True); rr = np.random.default_rng(4); H.rod("Wood", (3.55, .3, 2.15), (3.52, .95, 2.15), .025, 5)
    for i in range(14 if LIGHT else 46):                                                           # a bougainvillea in a pot
        t = i * 2.4; u = rr.uniform(.2, 1); c = np.array([3.52 + np.cos(t) * .42 * u, 1.18 + rr.normal(0, .17), 2.15 + np.sin(t) * .42 * u]); s = .17 if LIGHT else .10
        for k in range(3):
            a = rr.normal(0, 1, 3); a /= np.linalg.norm(a); b = np.cross(a, rr.normal(0, 1, 3)); b /= np.linalg.norm(b); H.quad("Bunga" if (i + k) % 4 else "Leaf2", c - a * s - b * s * .7, c + a * s - b * s * .7, c + a * s + b * s * .7, c - a * s + b * s * .7)
        H.rod("Wood", (3.52, .9, 2.15), c, .006, 3) if i % 3 == 0 else None
    yard(); H.meter(*right, 3.6, 1.5)
    for x0, x1 in ((-PX + .13, -.85), (.95, PX - .13)):
        box("Cat bawah", x0, x1, 0, .40, PZ - .16, PZ - .04, 7, skip="d") if x0 < 0 else None; H.bars("Rail", (0, 0, PZ - .10), R, x0, x1, .46 if x0 < 0 else .10, 1.12, .12, mid=(.82,) if x0 < 0 else (.45, .82)); H.block(x0, x1, PZ - .16, PZ - .04, 1.15)
        H.quad("Rail", (x0, .10, PZ - .10), (x1, .10, PZ - .10), (x1, .54, PZ - .10), (x0, .54, PZ - .10), both=True) if x0 > 0 else None
    [pillar(x, PZ - .10) for x in (-PX + .13, -.85, .95, PX - .13)]
H.ends(f"rumah-kampung-{KIND}", (2 * PX, 5.95, PZ - PB), (0, 0, 8.5))
