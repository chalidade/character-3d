"""Village mosque: a three-tiered tiled roof with a silver dome, a veranda of arches, a brick minaret with loudspeakers, drum and wooden slit gong, washing place.
.035 m to a pixel of the sheet's front view. One can walk in: a prayer hall with rows of carpet, niche and pulpit."""
import sys
from umum import *

H = Public(); FL = H.fl = .54; M, box = H.M, H.box; HW, D, IN, CH, ZV = 5.0, 8.4, .16, 3.82, 1.85; CZ = -3.25; TALL = 6.8
front, left, right, back = ((-HW, 0, 0), R), ((-HW, 0, -D), F), ((HW, 0, 0), B), ((HW, 0, -D), L); fx = lambda x: x + HW
M("Wall", image=stained((232, 224, 204), 2, amount=.45), rough=.93); M("Inner", image=two_tone((244, 240, 226), (206, 222, 204), 1.7, TALL, seed=4), rough=.9); M("Gable", image=stained((240, 234, 218), 8, amount=0), rough=.93); M("Post", image=stained((198, 196, 188), 7, amount=.3), rough=.9)
M("Concrete", image=stained((160, 160, 156), 5, amount=.45), rough=.92); M("Paving", image=tiles((178, 176, 168), seed=12), rough=.9); M("Step", image=tiles((216, 200, 170), seed=9), rough=.55); M("Floor", image=tiles((222, 214, 196), seed=4), rough=.3, coat=.3); M("Ceramic", image=tiles((214, 220, 220), cols=8, rows=8, line=.82, seed=6), rough=.25, coat=.4); M("Brick", image=bricks((170, 88, 62)), rough=.92)
M("Tiles", image=roof_tiles((178, 88, 54)), rough=.85); M("Ridge", image=plaster((160, 78, 48)), rough=.85); M("Fascia", image=wood((120, 72, 44)), rough=.7); M("Frame", image=stained((58, 122, 80), 9, amount=.2), rough=.5, coat=.15); M("Door", image=wood((150, 92, 52), seed=4), rough=.5, coat=.15); M("Wood", image=wood((128, 80, 46)), rough=.6); M("Top", image=wood((176, 118, 68), seed=9), rough=.45, coat=.2); M("Ceiling", image=stained((248, 246, 238), 6, amount=0), rough=.95)
M("Curtain", image=image((86, 140, 104), noise(256, (30, .04), seed=6)), rough=.9, double=True); M("Trim", (.70, .66, .55), .9); M("Silver", (.74, .76, .78), .28, .75); M("Skin", image=image((226, 206, 164), noise(256, (30, .05), (4, .03), seed=3)), rough=.6); M("Water", (.45, .66, .74), .05, alpha=.55); M("Zinc", image=stained((70, 128, 88), 5, amount=.4), rough=.6, double=True); H.office_looks()

def pointed(x0, x1, y0, ys, y1):
    """An opening with a pointed arch: straight up to ys, its tip at y1."""
    m, w = (x0 + x1) / 2, (x1 - x0) / 2; t = np.linspace(0, 1, 9); c = [(x1 - w * (1 - np.cos(k * np.pi / 2)) ** .9 * 1., ys + (y1 - ys) * np.sin(k * np.pi / 2) ** 1.1) for k in t[:-1]] + [(m, y1 + .05)]
    return Polygon([(x0, y0), (x1, y0)] + c + [(2 * m - x, y) for x, y in c[:-1][::-1]])

def reveal(shape, o, a, deep, mat="Wall"):
    """The sides of a hole through a wall."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); q = np.array(shapely.geometry.polygon.orient(shape).exterior.coords)
    for p0, p1 in zip(q[:-1], q[1:]):
        w = [o + a * p[0] + UP * np.array(p[1]) for p in (p0, p1)]
        if not (abs(p0[1] - p1[1]) < 1e-6 and p0[1] < FL + .01):
            H.quad(mat, w[0], w[0] - n * deep, w[1] - n * deep, w[1], 3)

def pierced(o, a, w, holes, y0, y1, deep=IN, inner="Inner"):
    o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); s = rect(0, y0, w, y1).difference(unary_union(holes)) if holes else rect(0, y0, w, y1); H.sheet("Wall", s, o_, a_, UP, TALL, .6); H.sheet(inner, affinity.translate(affinity.scale(s.intersection(rect(.02, 0, w - .02, 9)), -1, 1, origin=(0, 0)), w, 0), o_ + a_ * w - n * deep, -a_, UP, TALL, .6); [reveal(h, o, a, deep) for h in holes]

def arch_window(o, a, x0, x1, y0, ys, y1, shutters=False):
    """A green window under a fan of small coloured panes."""
    o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); s = pointed(x0, x1, y0, ys, y1); H.solid("Frame", s.difference(s.buffer(-.065)), o_ - n * .11, a_, UP, .07, back=True); H.solid("Frame", s.buffer(.07).difference(s.buffer(.002)), o_, a_, UP, .03); m = (x0 + x1) / 2
    for q in ((x0, x1, ys - .03, ys + .03), (m - .035, m + .035, y0, ys)) + tuple((c - .012, c + .012, y0, ys) for c in ((x0 + m) / 2, (x1 + m) / 2)):
        H.bar("Frame", o, a, *q, -.10, -.045)
    H.sheet("Glass", s.intersection(rect(x0, y0, x1, ys)), o_ - n * .075, a_, UP); c = np.array([m, ys]); r = 3
    for i in range(5):                                                                    # the fan
        t = [np.pi * k / 5 for k in (i, i + 1)]; p = Polygon([c] + [c + r * np.array([np.cos(k), np.sin(k)]) for k in t]).intersection(s.buffer(-.05)); p = p.intersection(rect(-99, ys + .03, 99, 99)).buffer(-.012); H.sheet(("Amber", "Sea")[i % 2], p, o_ - n * .07, a_, UP) if not p.is_empty else None; H.sheet(("Amber", "Sea")[i % 2], affinity.scale(p, -1, 1, origin=(0, 0)), o_ - n * .075, -a_, UP) if not p.is_empty else None
    H.solid("Frame", s.intersection(rect(-99, ys, 99, 99)).difference(unary_union([Polygon([c] + [c + r * np.array([np.cos(k), np.sin(k)]) for k in (np.pi * i / 5 + .001, np.pi * (i + 1) / 5 - .001)]).buffer(-.014) for i in range(5)])), o_ - n * .09, a_, UP, .03, back=True); H.bar("Wall", o, a, x0 - .10, x1 + .10, y0 - .08, y0, -.02, .10)
    if shutters:
        for u0, u1 in ((x0 - .62, x0 - .10), (x1 + .10, x1 + .62)):
            H.louvre(o_ + n * .045, a, u0, u1, y0, ys, "Frame", "Dark", .05, .04, .07)
M("Amber", (.72, .42, .10), .2, coat=.4); M("Sea", (.10, .42, .34), .2, coat=.4)

# --- ground, floors, steps --------------------------------------------------------------------------------------------------------------------------------
X0, X1, Z0, Z1 = -8.6, 9.2, -D - 1.6, 5.6; box("Paving", X0, X1, 0, .06, Z0, Z1, 2.4, 1.2, skip="d"); H.floor(X0, X1, Z0, Z1, .06)
box("Concrete", -HW - .10, HW + .10, .0, FL, -D - .10, 0, 3, skip="dt"); H.sheet("Floor", rect(0, 0, 2 * HW, D), (-HW, FL, 0), R, B, 1.8, .9); VX = HW + .10; PX, PZ = 1.95, 3.95
box("Step", -VX, VX, 0, FL, 0, ZV + .2, 1.5, .9, skip="db"); box("Step", -PX, PX, 0, FL, ZV + .2, PZ, 1.5, .9, skip="db"); H.floor(-VX, VX, -D, ZV + .2, FL); H.floor(-PX, PX, ZV + .2, PZ, FL)
for i, h in enumerate((.38, .22)):
    e = .30 * (i + 1); box("Step", -PX - e, PX + e, 0, h, ZV + .2, PZ + e, 1.5, .9, skip="db"); H.floor(-PX - e, PX + e, ZV + .2, PZ + e, h)

# --- walls --------------------------------------------------------------------------------------------------------------------------------------------------
WY = (1.42, 2.75, 3.32); door = pointed(fx(-.95), fx(.95), FL, 2.62, 3.42); fw = [fx(-3.75), fx(2.45)]; sw = [(1.2, 2.45), (3.9, 5.15), (6.4, 7.65)]
pierced(*front, 2 * HW, [door] + [pointed(x, x + 1.3, *WY) for x in fw], .10, CH + .1); [arch_window(*front, x, x + 1.3, *WY) for x in fw]; H.solidwall(*front, 2 * HW, [(fx(-.88), fx(.88))], CH, IN)
pierced(*left, D, [pointed(a, b, *WY) for a, b in ((3.3, 4.55), (5.7, 6.95))], .10, CH + .1); [arch_window(*left, a, b, *WY) for a, b in ((3.3, 4.55), (5.7, 6.95))]; H.solidwall(*left, D, [], CH, IN)
pierced(*right, D, [pointed(a, b, *WY) for a, b in sw[:2]], .10, CH + .1); [arch_window(*right, a, b, *WY, shutters=True) for a, b in sw[:2]]; H.solidwall(*right, D, [], CH, IN)
pierced(*back, 2 * HW, [], .10, CH + .1); H.solidwall(*back, 2 * HW, [], CH, IN)
o = np.array(front[0], float); H.solid("Fascia", door.buffer(.10).difference(door).intersection(rect(-9, FL, 99, 9)), o, R, UP, .05); H.solid("Fascia", door.difference(door.buffer(-.07)), o - [0, 0, .13], R, UP, .11, back=True); H.bar("Fascia", *front, fx(-.95), fx(.95), 2.58, 2.68, -.13, -.02)
lun = door.intersection(rect(0, 2.68, 99, 9)); c = np.array([fx(0), 2.62])                    # lattice in the arch over the door
H.solid("Fascia", unary_union([Point(c).buffer(k).difference(Point(c).buffer(k - .035)) for k in (.28, .52, .76)] + [Polygon([c + v for v in (np.array([-np.sin(t), np.cos(t)]) * .016, np.array([np.sin(t), -np.cos(t)]) * .016)] + [c + 1.2 * np.array([np.cos(t), np.sin(t)]) + v for v in (np.array([np.sin(t), -np.cos(t)]) * .016, np.array([-np.sin(t), np.cos(t)]) * .016)]) for t in np.pi * np.arange(1, 8) / 8]).intersection(lun), o - [0, 0, .10], R, UP, .04, back=True); H.sheet("Amber", lun, o - [0, 0, .09], R, UP); H.sheet("Amber", affinity.scale(lun, -1, 1, origin=(0, 0)), o - [0, 0, .095], L, UP)
for node, a0, a1, hinge, ang in (("DoorL", -.88, -.005, -.88, 1.7), ("DoorR", .005, .88, .88, -1.7)):
    H.pivot(node, (hinge, FL, -.08), openAngle=ang); H.bar("Door", (0, 0, -.08), R, a0, a1, FL + .01, 2.58, -.025, .025, node=node); w = a1 - a0
    for y0, y1 in ((.14, .82), (.92, 1.24), (1.34, 1.94)):
        for s in (1, -1):
            oz = (0, 0, -.08 + s * .025); A_ = R if s > 0 else L; u0, u1 = (a0 + .10, a1 - .10) if s > 0 else (-a1 + .10, -a0 - .10)
            for q in ((u0, u1, y0, y0 + .03), (u0, u1, y1 - .03, y1), (u0, u0 + .03, y0, y1), (u1 - .03, u1, y0, y1)):
                H.bar("Fascia", oz, A_, q[0], q[1], FL + q[2], FL + q[3], 0, .014, node=node)
    k = a1 - .06 if node == "DoorL" else a0 + .06; [H.bent("Gold", [(k, FL + 1.0, -.08 + s * .03), (k, FL + 1.02, -.08 + s * .07), (k, FL + 1.18, -.08 + s * .07), (k, FL + 1.20, -.08 + s * .03)], .012, 7, node, step=.04) for s in (1, -1)]
H.info["shut"] = [[-.88, .88, -.14, -.02, 2.6]]

# --- veranda of arches ----------------------------------------------------------------------------------------------------------------------------------
AY = 2.72; top = CH
def column(x, z):
    box("Post", x - .13, x + .13, FL, AY, z - .13, z + .13, 3, .8, skip="d"); [box("Post", x - e, x + e, FL + a, FL + b, z - e, z + e, 3) for e, a, b in ((.20, 0, .22), (.17, .22, .30), (.17, AY - FL - .16, AY - FL - .08), (.20, AY - FL - .08, AY - FL))]; H.block(x - .17, x + .17, z - .17, z + .17, CH)
def arcade(p, q, t=.24):
    """The wall over an arch between two columns, seen from both sides."""
    p, q = np.array([p[0], 0, p[1]], float), np.array([q[0], 0, q[1]], float); l = np.linalg.norm(q - p); a = (q - p) / l; n = np.cross(a, UP); r = .14; k = np.linspace(0, np.pi, 25); rise = min(.62, (l - 2 * r) * .32)
    c = [(l / 2 + (l / 2 - r) * np.cos(v), AY + rise * np.sin(v) ** .75) for v in k]; s = Polygon([(0, AY), (0, top), (l, top), (l, AY)] + c).buffer(0); o = p + n * t / 2; H.sheet("Gable", s, o, a, UP, 3.4, .5); H.sheet("Gable", affinity.translate(affinity.scale(s, -1, 1, origin=(0, 0)), l, 0), q - n * t / 2, -a, UP, 3.4, .5)
    for u, v in zip(c[:-1], c[1:]):
        w = [o + a * g[0] + UP * np.array(g[1]) for g in (u, v)]; H.quad("Gable", w[1], w[0], w[0] - n * t, w[1] - n * t, 3)
cx, zc = (-4.95, -1.62, 1.62, 4.95), ZV
[column(x, zc) for x in cx]; [column(x, 3.62) for x in (-1.62, 1.62)]; [arcade((a, zc), (b, zc)) for a, b in zip(cx[:-1], cx[1:])]; arcade((-1.62, 3.62), (1.62, 3.62)); arcade((-1.62, zc), (-1.62, 3.62)); arcade((1.62, 3.62), (1.62, zc)); arcade((-4.95, 0), (-4.95, zc)); arcade((4.95, zc), (4.95, 0))

# --- roofs ------------------------------------------------------------------------------------------------------------------------------------------------
def tier(a0, y0, a1, y1, dz=0., fascia=.16):
    """One storey of the pyramid: from half width a0 at y0 up to a1 at y1; dz: how much longer it is in depth."""
    c = lambda a, d, y: [(-a, y, CZ + a + d), (a, y, CZ + a + d), (a, y, CZ - a - d), (-a, y, CZ - a - d)]; p, q = c(a0, dz, y0), c(a1, dz, y1)
    for i in range(4):
        j = (i + 1) % 4; H.slope([p[i], p[j], q[j], q[i]]); H.ridge(np.array(p[i]) + [0, .04, 0], np.array(q[i]) + [0, .04, 0], .10); d = (np.array(p[j]) - p[i]); l = np.linalg.norm(d); H.bar("Fascia", (p[i][0], 0, p[i][2]), d / l, 0, l, y0 - fascia, y0 + .02, -.03, 0)
Y1, A1 = 4.02, 6.08; tier(A1, Y1, 4.3, 5.02); tier(4.78, 4.98, 1.75, 6.52); tier(2.2, 6.92, .22, 8.85); m = 1.52
H.sheet("Ceiling", rect(-A1, -A1, A1, A1).difference(rect(-m, -m, m, m)), (0, Y1 - .03, CZ), R, F, 3.4, 1.2); H.sheet("Ceiling", rect(-2.2, -2.2, 2.2, 2.2), (0, 6.905, CZ), R, F, 3.4)
n, s = 1.62, 6.40                                                                           # the lantern between the second and the third roof, open to the hall
lan = [(-n, CZ + n), (n, CZ + n), (n, CZ - n), (-n, CZ - n)]
for i in range(4):
    p, q = np.array(lan[i]), np.array(lan[(i + 1) % 4]); a = np.array([q[0] - p[0], 0, q[1] - p[1]]); w = np.linalg.norm(a); a /= w; o_ = (p[0], 0, p[1]); hs = [rect(.17 + k * .62, 6.58, .17 + k * .62 + .44, 6.80) for k in range(5)]
    s_ = rect(0, CH, w, 6.92); H.sheet("Gable", rect(0, 6.3, w, 6.92).difference(unary_union(hs)), o_, a, UP, 3.4); nn = np.cross(a, UP); H.sheet("Gable", affinity.translate(affinity.scale(s_.difference(unary_union(hs)), -1, 1, origin=(0, 0)), w, 0), np.array(o_) + a * w - nn * .10, -a, UP, 3.4)
    for h in hs:
        b = h.bounds; H.bar("Frame", o_, a, b[0] - .04, b[2] + .04, b[1] - .04, b[1], -.10, .03); H.bar("Frame", o_, a, b[0] - .04, b[2] + .04, b[3], b[3] + .04, -.10, .03); [H.bar("Frame", o_, a, x - .02, x + .02, b[1], b[3], -.10, .03) for x in (b[0], (b[0] + b[2]) / 2, b[2])]
m = n - .10; H.sheet("Ceiling", rect(0, 0, 2 * HW, D).difference(rect(HW - m, D + CZ - m, HW + m, D + CZ + m)), (-HW, CH, -D), R, F, 3.4); H.sheet("Ceiling", rect(0, 0, 2 * n, 2 * n), (-n, 6.90, CZ - n), R, F, 3.4)
H.lathe("Silver", (0, 8.78, CZ), [(0, .30), (.10, .30), (.14, .20), (.22, .16), (.30, .22), (.42, .37), (.56, .42), (.70, .37), (.84, .23), (.96, .10), (1.06, .05), (1.12, .09), (1.18, .05), (1.24, .02), (1.62, .012), (1.62, 0)], 28)
def crescent(x, y, z, k):
    """Moon and star on a spire."""
    s = Point(0, 0).buffer(k, 24).difference(Point(k * .42, k * .20).buffer(k * .82, 24)); H.solid("Silver", s, (x, y, z - .012), R, UP, .024, back=True); t = np.arange(10) * np.pi / 5 + np.pi / 2; q = np.where(np.arange(10) % 2, .13, .32) * k; H.solid("Silver", Polygon(np.stack([q * np.cos(t) + k * .45, q * np.sin(t) + k * .25], 1)), (x, y, z - .012), R, UP, .024, back=True)
crescent(0, 10.55, CZ, .20); sl1 = (5.02 - Y1) / (A1 - 4.3); zf = CZ + A1
H.cross(0, 2.15, Y1, .64, zf, 3.76, 4.25, lambda y: zf - (y - Y1) / sl1 if y < 5.02 else zf - (5.02 - Y1) / sl1 - (y - 5.02) / .5, "Fascia", wall=CH - .02)
im = Image.new("RGB", (1300, 210), (30, 92, 58)); q = ImageDraw.Draw(im); q.rectangle((8, 8, 1291, 201), outline=(230, 200, 120), width=7); q.text((650, 105), "MASJID AL-IKHLAS", (246, 240, 220), f_(118, BOLD), "mm"); H.bar("Fascia", (0, 0, 3.76), R, -1.06, 1.06, 3.92, 4.28, 0, .04); H.print_("Papan", im, (-1.03, 3.94, 3.802), R, 2.06, .32)
def rosette(o, k, mats=("Fascia", "Gable", "Gold")):
    """An eight-pointed star, the ornament of this mosque."""
    o = np.array(o, float); sq = lambda r: unary_union([affinity.rotate(rect(-r, -r, r, r), g, origin=(0, 0)) for g in (0, 45)]); H.solid(mats[0], sq(k), o, R, UP, .02); H.solid(mats[1], sq(k * .82), o + [0, 0, .02], R, UP, .006); H.solid(mats[2], sq(k * .52).difference(Point(0, 0).buffer(k * .30, 12)), o + [0, 0, .026], R, UP, .006)
rosette((0, 4.68, 3.76), .16)

# --- minaret --------------------------------------------------------------------------------------------------------------------------------------------------
mx, mz, a = -7.1, -7.55, .82
def ring(e, y0, y1, mat="Concrete", tex=3):
    box(mat, mx - e, mx + e, y0, y1, mz - e, mz + e, tex, .8)
ring(a + .16, 0, .42); ring(a + .08, .42, .56); ring(a - .06, .56, 3.75, "Brick", 3.2); ring(a - .12, 3.95, 5.15, "Brick", 3.2); ring(a + .10, 3.75, 3.95); ring(a + .10, 5.15, 5.35); H.block(mx - a - .16, mx + a + .16, mz - a - .16, mz + a + .16, 8)
for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = mx + sx * (a - .10), mz + sz * (a - .10); box("Concrete", x - .11, x + .11, .56, 5.15, z - .11, z + .11, 3, .8); x, z = mx + sx * (a - .20), mz + sz * (a - .20); box("Concrete", x - .09, x + .09, 5.35, 6.75, z - .09, z + .09, 3)
for o_, a_ in (((mx, 0, mz + a - .12), R), ((mx + a - .12, 0, mz), B), ((mx - a + .12, 0, mz), F), ((mx, 0, mz - a + .12), L)):
    s = pointed(-.15, .15, 4.28, 4.62, 4.80); H.sheet("Dark", s, np.array(o_, float) + np.cross(a_, UP) * .006, a_, UP); H.solid("Concrete", s.buffer(.05).difference(s), o_, a_, UP, .04)
    H.bar("Concrete", np.array(o_, float) - np.cross(a_, UP) * .10, a_, -.62, .62, 5.55, 5.62, 0, .06); H.bar("Concrete", np.array(o_, float) - np.cross(a_, UP) * .10, a_, -.62, .62, 5.80, 5.86, 0, .06)
    nn = np.cross(a_, UP); c = np.array([mx, 6.98, mz]) + nn * (a - .15)                      # a loudspeaker on every side
    H.turned("Silver", c, nn, [(0, 0), (0, .10), (.16, .10), (.17, .075), (.34, .10), (.50, .17), (.60, .27), (.63, .29), (.62, .27), (.50, .155), (.36, .085), (.34, .0)], 26); H.turned("Grey", c + nn * .34, nn, [(0, .06), (.10, .06), (.14, .03), (.14, 0)], 14)
ring(a - .02, 6.72, 6.84); ring(a + .14, 7.28, 7.38); ring(a - .25, 6.84, 7.28)
H.lathe("Silver", (mx, 7.38, mz), [(0, .80), (.05, .80), (.10, .72), (.30, .56), (.52, .30), (.62, .16), (.66, .08), (.74, .10), (.80, .05), (.84, .02), (1.40, .010), (1.40, 0)], 24); crescent(mx, 8.88, mz, .12)

# --- drum, slit gong, shoe rack, pots ----------------------------------------------------------------------------------------------------------------------------
def bedug(x, z, y):
    c = np.array([x, y + 1.02, z]); ax = np.array([.94, 0, .34]); ax /= np.linalg.norm(ax); l = 1.10; H.turned("Top", c - ax * l / 2, ax, [(l * t, .40 + .07 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 11)], 32)
    for s in (-1, 1):
        e = c + ax * s * l / 2; H.turned("Skin", e, ax * s, [(-.07, .425), (0, .415), (.012, .38), (.014, 0)], 32); u = np.cross(ax, UP)
        for k in range(18):
            t = k * np.pi / 9; H.turned("Dark", e + (u * np.cos(t) + UP * np.array(np.sin(t))) * .418 - ax * s * .045, u * np.cos(t) + np.array(UP) * np.sin(t), [(0, .014), (.018, .010), (.020, 0)], 6)
        g = c + ax * s * .32; g[1] = y; u = np.cross(ax, UP)
        for k in (-1, 1):
            H.bent("Wood", [g + u * k * .42 + [0, .04, 0], g - u * k * .30 + [0, .86, 0]], .045, 6, step=2)
        H.bent("Wood", [g - u * .5 + [0, .04, 0], g + u * .5 + [0, .04, 0]], .045, 6, step=2)
    H.block(x - .6, x + .6, z - .5, z + .5, y + 1.5); p = c + ax * (l / 2 + .10) + np.array([.02, -.55, .05]); H.rod("Top", p, p + [.05, .55, .03], .016, 8); H.turned("Skin", p + [.05, .55, .03], (.1, 1, .05), [(0, 0), (.0, .03), (.10, .04), (.13, 0)], 12)
bedug(-3.15, .92, FL)
kx = -4.35; H.P(kx - .04, kx + .04, FL, FL + 2.0, .42, .50, along="y"); H.P(kx - .04, kx + .04, FL + 1.92, FL + 2.0, .42, .95, along="z"); H.P(kx - .25, kx + .25, FL, FL + .06, .36, .56); H.rod("Dark", (kx, FL + 1.92, .84), (kx, FL + 1.74, .84), .008, 5); H.turned("Top", (kx, FL + .92, .84), UP, [(0, 0), (0, .075), (.02, .09), (.78, .09), (.82, .06), (.82, 0)], 18); box("Dark", kx - .02, kx + .02, FL + 1.05, FL + 1.60, .925, .934); H.block(kx - .1, kx + .1, .36, .95, FL + 2)
for y in (.10, .40, .70):
    H.P(2.45, 4.05, FL + y, FL + y + .03, .22, .56, mat="Top")
[H.P(x, x + .05, FL, FL + .82, z, z + .05, along="y") for x in (2.45, 4.0) for z in (.22, .51)]; H.block(2.45, 4.05, .22, .56, FL + .8); r = np.random.default_rng(5)
for y in (.13, .43):
    for i in range(6):
        x = 2.62 + i * .245; c = ("Dark", "Fascia", "Blue", "Skin")[int(r.integers(4))]
        if r.random() < .85:
            [H.soft(c, np.array([x + s * .05, FL + y + .02, .40]), np.array([.085, .035, .24]), .015) for s in (-1, 1)]
M("Blue", (.06, .12, .30), .6)
[H.palm(x, z, .06, 1.25, 15, rad=.24, seed=i) for i, (x, z) in enumerate(((-5.6, 2.9), (5.6, 2.9), (-2.75, 4.7), (2.75, 4.7)))]

# --- washing place and toilet -----------------------------------------------------------------------------------------------------------------------------------------
wx0, wx1, wz = 6.0, 8.7, -2.2; box("Ceramic", wx0, wx1, .06, 1.62, wz - .14, wz, 1.6, .8, skip="d"); box("Ceramic", wx1 - .14, wx1, .06, 1.62, wz, wz + 1.55, 1.6, .8, skip="db"); box("Ceramic", wx0, wx1 - .14, .06, .20, wz, wz + 1.25, 1.6, .8, skip="db"); box("Ceramic", wx0, wx1 - .14, .20, .27, wz + 1.17, wz + 1.25, 1.6, skip="d"); H.quad("Water", (wx0, .225, wz + 1.17), (wx1 - .14, .225, wz + 1.17), (wx1 - .14, .225, wz), (wx0, .225, wz))
box("Concrete", wx0 - .02, wx1 + .02, 1.62, 1.67, wz - .16, wz + .02, 3); H.block(wx0, wx1, wz - .14, wz, 1.6); H.block(wx1 - .14, wx1, wz, wz + 1.55, 1.6); H.floor(wx0, wx1 - .14, wz, wz + 1.25, .20)
for i, x in enumerate((6.5, 7.25, 8.0)):
    p = np.array([x, 1.08, wz]); H.bent("Silver", [p, p + [0, 0, .10], p + [0, -.01, .16], p + [0, -.07, .17]], .015, 8, step=.03); H.rod("Silver", p + [0, .0, .08], p + [0, .06, .08], .010, 6); H.rod("Silver", p + [-.035, .06, .08], p + [.035, .06, .08], .009, 6)
    if i < 2:
        H.bent("Water", [p + [0, -.07, .17], p + [0, -.35, .19], p + [0, -.86, .21]], .009, 6, step=.2)
tx0, tx1, tz0, tz1 = HW + .02, 7.7, -8.5, -5.4; th = 3.0
H.wall("Wall", (tx0, 0, tz1), R, tx1 - tx0, th, [(.55, .06, 1.35, 2.16)], .10, TALL); H.wall("Wall", (tx1, 0, tz1), B, tz1 - tz0, 2.75, [(.4, 2.1, 1.0, 2.4), (1.9, 2.1, 2.5, 2.4)], .10, TALL); H.wall("Wall", (tx1, 0, tz0), L, tx1 - tx0, th, [], .10, TALL); H.opening((tx0, 0, tz1), R, .55, 1.35, .06, 2.16, 0, panels=2, inside=.05, mat="Frame"); [H.louvre((tx1, 0, tz1), B, a, a + .6, 2.1, 2.4, "Frame", "Dark") for a in (.4, 1.9)]; H.block(tx0, tx1, tz0, tz1, 3)
run = np.array([-(tx1 + .35 - tx0), .75, 0]); H.zinc((tx1 + .35, 2.62, tz1 + .30), B, unit(run[None])[0], tz1 - tz0 + .6, float(np.linalg.norm(run))); H.bar("Frame", (tx1 + .35, 0, tz1 + .30), B, 0, tz1 - tz0 + .6, 2.50, 2.66, -.03, 0); H.barge((tx1 + .35, 2.62, tz1 + .30), (tx0, 3.37, tz1 + .30), F, .14, "Frame"); H.plate("Wc", "TOILET", (tx0, 0, tz1), R, .95, 2.36, .42, .13); H.sheet("Wall", Polygon([(0, 2.7), (tx1 - tx0, 2.7), (0, 3.35)]), (tx0, 0, tz1), R, UP, TALL)
H.bent("Sheet", [(tx1 + .03, 1.0, -8.0), (tx1 + .03, .30, -8.0), (tx1 + .06, .14, -7.8), (tx1 + .06, .14, -5.2)], .035, 8, step=.1)

# --- the hall ----------------------------------------------------------------------------------------------------------------------------------------------------------
N = 768; g = np.zeros((N, N, 3)); g[:] = (28, 92, 62); im = Image.fromarray(g.astype(np.uint8)); q = ImageDraw.Draw(im)      # one row of the carpet: arches side by side
q.rectangle((0, 0, N, 26), fill=(214, 184, 110)); q.rectangle((0, 34, N, 44), fill=(150, 34, 36)); w = N // 2
for i in range(2):
    x = i * w; p = [(x + 40, N - 30), (x + 40, 330), (x + 60, 250), (x + 120, 180), (x + w / 2, 110), (x + w - 120, 180), (x + w - 60, 250), (x + w - 40, 330), (x + w - 40, N - 30)]; q.polygon(p, fill=(20, 72, 50), outline=(214, 184, 110)); q.line(p + [p[0]], fill=(214, 184, 110), width=8); q.regular_polygon((x + w / 2, 330, 46), 8, fill=(150, 34, 36), outline=(214, 184, 110)); [q.regular_polygon((x + w / 2, 470 + k * 90, 20), 4, rotation=45, fill=(214, 184, 110)) for k in range(3)]
im = Image.fromarray(np.clip(np.asarray(im) * (1 + noise(N, (1, .06), (3, .04), seed=8))[..., None], 0, 255).astype(np.uint8)); M("Carpet", image=im, rough=.98); rw = 1.2; n_ = 6
for i in range(n_):
    z = -D + IN + .30 + rw * (i + 1); a0, a1 = -HW + IN + .1, HW - IN - .1; k = (a1 - a0) / 1.2; y = FL + .012; P_ = turn_in([(a0, y, z), (a1, y, z), (a1, y, z - rw), (a0, y, z - rw)], [(0, 1, 2), (0, 2, 3)], np.tile(UP, (4, 1)), [(0, 0), (k, 0), (k, 1), (0, 1)]); H.put("Carpet", P_)
zb = -D + IN; s = pointed(-.75, .75, FL, 2.45, 3.05); H.solid("Fascia", s.buffer(.14).difference(s.buffer(.02)).intersection(rect(-9, FL, 9, 9)), (0, 0, zb), R, UP, .06); H.solid("Gold", s.buffer(.03).difference(s.buffer(-.02)).intersection(rect(-9, FL, 9, 9)), (0, 0, zb), R, UP, .05); H.sheet("Frame", s, (0, 0, zb + .004), R, UP, 2)
for i, k in enumerate((.62, .46, .30)):                                                         # arches inside the niche, one in the other
    s = pointed(-k, k, FL, 2.45 - .12 * (i + 1), 3.05 - .22 * (i + 1)); H.solid(("Gable", "Gold", "Sea")[i], s, (0, 0, zb + .004), R, UP, .006 + .005 * i)
[rosette((x, 2.95, zb), .24, ("Frame", "Gable", "Gold")) for x in (-2.2, 2.2)]; H.bar("Frame", (-HW + IN, 0, zb), R, 0, 2 * (HW - IN), 3.42, 3.60, 0, .015); [rosette((x, 3.51, zb + .015), .055, ("Gold", "Gable", "Gold")) for x in np.arange(-4.5, 4.6, .5)]
px = 1.75                                                                                     # the pulpit
for i, h in enumerate((.60, .40, .20)):
    z = zb + .75 + i * .28; H.P(px - .40, px + .40, FL + .012, FL + h, (zb + .02) if i == 0 else z - .28, z, mat="Top")
[H.P(px + s * .42 - .035, px + s * .42 + .035, FL + .012, FL + 2.0, z, z + .07, along="y") for s in (-1, 1) for z in (zb + .03, zb + .68)]; H.P(px - .50, px + .50, FL + 2.0, FL + 2.07, zb + .01, zb + .82, mat="Fascia"); H.P(px - .42, px + .42, FL + .60, FL + 1.40, zb + .68, zb + .74, mat="Wood"); [H.P(px + s * .42 - .02, px + s * .42 + .02, FL + .60, FL + 1.1, zb + .10, zb + .68, along="z") for s in (-1, 1)]; H.block(px - .48, px + .48, zb, zb + 1.35, FL + 1.4); H.solid("Fascia", pointed(-.44, .44, FL + 2.07, FL + 2.14, FL + 2.42), (px, 0, zb + .74), R, UP, .05, back=True)
H.rod("Black", (-.55, FL + .02, zb + .95), (-.55, FL + 1.25, zb + .95), .012, 8); H.lathe("Black", (-.55, FL + .012, zb + .95), [(0, 0), (0, .13), (.02, .12), (.03, .02)], 14); H.rod("Black", (-.55, FL + 1.25, zb + .95), (-.48, FL + 1.38, zb + .82), .022, 8)
for x in (-m - .12, m + .12):                                                                   # four posts carry the lantern
    for z in (CZ - m - .12, CZ + m + .12):
        box("Wood", x - .11, x + .11, FL, CH, z - .11, z + .11, .42, .9, skip="dt"); box("Post", x - .17, x + .17, FL, FL + .34, z - .17, z + .17, 3, skip="d"); H.block(x - .16, x + .16, z - .16, z + .16, CH)
H.cabinet(-HW + IN + .02, -HW + IN + .40, -7.9, -6.5, FL, 1.7, (1, 0, 0), glass=True); [H.tube(x, z, CH) for x in (-3.3, 3.3) for z in (-1.6, -5.0)]
im = Image.new("RGB", (900, 420), (14, 18, 18)); q = ImageDraw.Draw(im); q.text((450, 90), "15:12", (255, 86, 60), f_(130), "mm"); names = (("SUBUH", "04:18"), ("ZUHUR", "11:55"), ("ASAR", "15:20"), ("MAGRIB", "18:08"), ("ISYA", "19:22"))
for i, (a_, b_) in enumerate(names):
    x = 90 + i * 180; q.text((x, 230), a_, (120, 230, 150), f_(40, BOLD), "mm"); q.text((x, 310), b_, (255, 210, 90), f_(54), "mm")
H.bar("Black", (0, 0, zb), R, -3.75, -2.75, 1.95, 2.45, 0, .04); H.print_("Jadwal", im, (-3.73, 1.97, zb + .042), R, .96, .46, glow=.8)
for z in (-1.35,):                                                                              # a ceiling fan
    for x in (-2.9, 2.9):
        H.rod("White", (x, CH, z - 1.9), (x, CH - .40, z - 1.9), .014, 8); H.lathe("White", (x, CH - .55, z - 1.9), [(0, 0), (.0, .10), (.05, .15), (.13, .13), (.16, .03)], 18)
        for k in range(3):
            t = k * 2 * np.pi / 3 + .3; d = np.array([np.cos(t), 0, np.sin(t)]); e = np.array([-d[2], 0, d[0]]); c = np.array([x, CH - .48, z - 1.9]); H.quad("White", c + d * .12 - e * .05, c + d * .62 - e * .075, c + d * .62 + e * .065 + [0, .025, 0], c + d * .12 + e * .05 + [0, .015, 0], both=True)
sx = 1.9                                                                                        # a low screen for the women's rows at the back right
for x0, x1 in ((1.95, 3.35), (3.40, 4.80)):
    H.P(x0, x1, FL + 1.30, FL + 1.35, -2.02, -1.98); [H.P(x, x + .05, FL + .012, FL + 1.35, -2.03, -1.97, along="y") for x in (x0, x1 - .05)]; t = np.linspace(0, 1, 40); H.sheetgrid("Curtain", np.array([[(x0 + .05 + (x1 - x0 - .1) * k, y, -2.0 + .018 * np.sin(k * 60)) for k in t] for y in (FL + .12, FL + .7, FL + 1.30)])); H.block(x0, x1, -2.05, -1.95, FL + 1.3)
H.finish(sys.argv[1], "masjid-kampung", (X1 - X0, 10.75, Z1 - Z0), (0, 0, 7.6), use=dict(on="Buka pintu", off="Tutup pintu"), open=True, plain=("Papan", "Tiles", "Ridge", "Ceiling", "Gable", "Carpet", "Water", "Amber", "Sea"))
