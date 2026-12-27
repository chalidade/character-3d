"""Two coaches built the same way from their own outlines: bus.py out.glb kuning|putih.
Drawn in centimetres: u from the front bumper, v down from the roof line (ground at H), w from the middle."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Point, Polygon
from shape import Mesh, box, curve, cut, lathe, line, mapped, panel, plate, poly, rim, solid, tube, turned
from car import Car, Skin, sym
from livery import BOLD, bands, fit, paint, soft, split, steel_wheels, stick, words
from wheels import rod

# side drawings: pixels of the enlarged left view; k turns them into build units
Y = dict(k=.86, x0=82, middle=1010, ground=661, half=233, r=86, wheels=((512, 576), (1486, 576)), arch=100, axle=182, floor=425,
    hull=[(84, 590), (82, 470), (90, 440), (100, 400), (128, 270), (152, 208), (212, 112), (240, 96), (330, 74), (460, 60), (620, 57), (1300, 57), (1870, 58), (2004, 62), (2010, 100), (2012, 240), (2022, 350), (2024, 520), (2018, 574), (1870, 600), (160, 600)],
    wide=[(640, 212), (600, 230), (520, 234), (400, 235), (270, 232), (190, 224), (120, 214), (60, 196)],
    glass=[(222, 116), (300, 104), (1860, 104), (1916, 104), (1962, 130), (1918, 256), (1780, 280), (1630, 270), (316, 270), (212, 226), (196, 214)],
    posts=(310, 640, 880, 1120, 1376, 1624, 1790), door=(182, 242, 310, 598), rear=(1634, 104, 1764, 606), hatches=((638, 876), (876, 1122), (1122, 1366)), hatch=(404, 598), grille=(1808, 424, 1926, 572), vents=17,
    screens=[[(0, 98), (190, 102), (200, 112), (214, 206), (0, 214)], [(0, 252), (110, 250), (190, 238), (218, 232), (224, 424), (0, 456)]], ac=(770, 1330), roofs=((556, 684), (1510, 1638)), seats=(440, 1880),
    back=[(0, 90), (160, 92), (186, 104), (174, 186), (150, 214), (90, 230), (0, 238)])
W = dict(k=.86, x0=60, middle=800, ground=580, half=185, r=73, wheels=((370, 504), (1168, 504)), arch=92, axle=142, floor=372,
    hull=[(62, 500), (58, 440), (60, 380), (62, 350), (84, 230), (112, 130), (128, 96), (150, 80), (220, 65), (330, 58), (500, 57), (1200, 57), (1515, 57), (1580, 66), (1583, 110), (1590, 260), (1592, 400), (1598, 440), (1594, 494), (1410, 518), (270, 520), (120, 518)],
    wide=[(560, 172), (520, 184), (450, 186), (330, 186), (240, 182), (150, 174), (100, 166), (50, 150)],
    glass=[(152, 100), (262, 86), (1520, 86), (1540, 100), (1540, 160), (1466, 250), (1400, 244), (490, 244), (420, 312), (264, 340), (124, 360), (140, 220)],
    posts=(264, 520, 778, 1030, 1282, 1404), door=(124, 158, 262, 516), rear=(1286, 122, 1398, 524), hatches=((518, 690), (690, 862), (862, 1032)), hatch=(352, 518), grille=(1426, 374, 1522, 482), vents=12,
    screens=[[(0, 60), (160, 62), (174, 72), (184, 318), (170, 326), (0, 329)]], ac=(588, 1164), roofs=((366, 480), (1328, 1442)), seats=(330, 1480),
    back=[(0, 54), (140, 57), (159, 66), (148, 172), (110, 178), (60, 198), (0, 201)])

name = sys.argv[2]; D = dict(kuning=Y, putih=W)[name]; K = D["k"]; yellow = name == "kuning"
q = lambda p: (np.asarray(p, float) - [D["x0"], 0]) * K             # side view: drawing to build
f = lambda p: np.asarray(p, float) * K                              # front and rear views, and lengths
V1 = lambda y: f(y if yellow else 27.4 + .985 * y)                  # heights in the front and rear views (the white one is drawn larger)
V = lambda p: np.stack([f(np.asarray(p, float)[:, 0]), V1(np.asarray(p, float)[:, 1])], 1)
rect = lambda x0, y0, x1, y1, r=8: Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]).buffer(-r).buffer(r)
FW, RW = (tuple(q(w)) for w in D["wheels"]); R = f(D["r"])
sk = Skin(curve(q(D["hull"]), 8, (0, len(D["hull"]) - 3, len(D["hull"]) - 1)), [(u, *f((v, w + d))) for u, d in ((20, -4), (160, 0), (1200, 0), (f(D["hull"][-4][0] - D["x0"]) - 20, -3)) for v, w in D["wide"]], (34, 16, f(D["half"] - 24), 3.4), (5, f(D["half"])), 20, cell=13, soft=4)
L = sk.x[2]
C = Car((.00505 if yellow else .00500) / K * 1.18, q((D["middle"], 0))[0], f(D["ground"]), (.80, .44, .022) if yellow else (.80, .80, .78), sk, (FW, RW), R, seat=(.12, .125, .14) if yellow else (.10, .11, .13), light=(.18, .185, .19))
B, add, M = C.B, C.B.add, C.B.material
S = C.B.k * 1000                                                   # millimetres in one unit
mm = lambda x: x / S
M("Steel", (.52, .54, .56), .42, .6); M("White", (.80, .80, .79), .32, .1, coat=1); M("Band", (.022, .024, .028), .16, coat=1); M("Rim", (.74, .42, .03) if yellow else (.52, .54, .56), .4, .2 if yellow else .6)
M("Curtain", (.22, .10, .03), .9, double=True); M("LampY", (.85, .33, .03), .2, coat=1)
pl = Image.new("RGB", (512, 176), (236, 190, 40)); d = ImageDraw.Draw(pl); from PIL import ImageFont
d.rounded_rectangle((7, 7, 505, 169), 14, outline=(25, 25, 25), width=5); d.text((256, 76), "B 7207 KTA" if yellow else "B 7084 WRG", (20, 20, 20), ImageFont.truetype(BOLD, 76), anchor="mm"); d.text((256, 143), "12·31", (20, 20, 20), ImageFont.truetype(BOLD, 34), anchor="mm")
M("PlateY", image=pl, rough=.5)
F = lambda p: p[:, [2, 1]]
edge_ = q([(u, v) for u, v in D["hull"][:9]])                       # the front as seen from the side
nose = lambda p: np.interp(p[:, 1], edge_[::-1, 1], edge_[::-1, 0]) + 50 * K - p[:, 0]      # above 0 near the front
aft = lambda p: p[:, 0] - L + 160 * K


def ends(m, o, where):
    """Cut an outline of the front or rear view out of that end of the bus only."""
    near, far = split(m, where); a, b = cut(near, o, F, lambda p: p[:, 0] < 1e9, .005)
    return a, b + far

rest = C.rest

# --- sides: a dark band of glass, doors, hatches ------------------------------------------------------------
zone = soft(q(D["glass"]), 5)
posts = [q((x, 0))[0] for x in D["posts"]]
x0, y0, x1, y1 = zone.bounds
bays = [x0 + 6, *posts, x1 - 6]
rx0, ry0 = q(D["rear"][:2]); rx1, ry1 = q(D["rear"][2:]); dx0, dy0 = q(D["door"][:2]); dx1, dy1 = q(D["door"][2:])
sill = f(262 if yellow else 234)
for s, e in ((1, "L"), (-1, "R")):
    if s > 0:                                                    # doors are on the kerb side
        for n, (a, b, c, d_), turn in (("DoorFL", (dx0, dy0, dx1, dy1), -1.35), ("DoorRL", (rx0, ry0, rx1, ry1), -1.35)):
            o = rect(a, b, c, d_, 5); piv = (a + 3, (b + d_) / 2)
            B.node(n, (*piv, sk.side(np.array([piv]))[0] - 5), "Body", extras=dict(openAngle=turn))
            whole, rest = cut(rest, o, "side", s); leaf, joint = cut(whole, o.buffer(-2.2), "side", s); add("Body", "Dark", joint.grow(-3), rim(leaf.grow(-1), 26))
            split_ = (c - a) / 2
            hi = [rect(a + 9, b + 9, c - 9, f(400 if yellow else 228), 7)] if yellow and n == "DoorRL" else [rect(a + 9, b + 9, c - 9, f(226 if not yellow else 312), 6)]
            if n == "DoorFL":
                y2 = f(396 if yellow else 312); hi = [rect(a + 9, b + 9, c - 9, f(308 if yellow else 230), 6), rect(a + 9, f(316 if yellow else 240), a + split_ - 2, y2, 5), rect(a + split_ + 2, f(316 if yellow else 240), c - 9, y2, 5)]
            elif yellow:
                hi = [rect(a + 8, b + 14, c - 8, f(262), 6)]
            for g in hi:
                leaf = C.pane(n, leaf, g, "side", s, 3)
            hc = ((c + 0) - 16, f(470 if n == "DoorFL" and yellow else 400 if yellow else 384 if n == "DoorFL" else 344)) if n == "DoorFL" else (a + 22 if yellow else c - 24, f(400 if yellow else 344))
            Wd = sk.side(np.array([hc]))[0]; add(n, "Black", box((*hc, Wd + 1), (24, 10, 8), 3))
            C.sheet(n, leaf, lining="Light", deep=7)
    else:                                                        # the driver has a door of his own
        o = rect(dx0 + 4, f(290 if yellow else 250), dx1, f(500 if yellow else 440), 6)
        if not yellow:
            rest = C.seams(rest, "Body", "side", s, np.array(o.exterior.coords), width=2)
    # windows behind one long dark band
    band, rest = cut(rest, zone, "side", s)
    for i in range(len(bays) - 1):
        a, b = bays[i] + 5, bays[i + 1] - 5
        g = zone.buffer(-6).intersection(Polygon([(a, 0), (b, 0), (b, sill), (a, sill)]))
        if s > 0 and (a < rx1 - 10 and b > rx0 + 10):
            continue
        if g.area > 300:
            g = soft(np.array(poly(g).exterior.coords), 2); band = C.pane("Body", band, g, "side", s)
            if i and i < len(bays) - 2 and yellow and not (s > 0 and a < rx1 and b > rx0):
                for u, t in ((a + 9, 1), (b - 9, -1)):              # curtains tied at half height
                    w = lambda v: s * (sk.side(np.array([[u, v]]))[0] - 13)
                    cur = np.array([[(u + t * (np.linspace(-9, 14, 7)[j] * (1 - .6 * np.sin(np.pi * h) ** 2)), y0 + 8 + (sill - y0 - 14) * h, w(y0 + 8 + (sill - y0 - 14) * h) + 2.2 * (-1) ** j) for j in range(7)] for h in np.linspace(0, 1, 9)])
                    from shape import loft; add("Body", "Curtain", loft(cur))
    C.sheet("Body", band, "Band", "Trim", 7)
    # luggage hatches, wheel arches, engine grille
    ha, hb = f(D["hatch"])
    for a, b in D["hatches"]:
        a, b = q((a, 0))[0], q((b, 0))[0]
        paths = [np.array([(a, hb - 3), (a, ha), (b, ha), (b, hb - 3)])]
        rest = C.seams(rest, "Body", "side", s, *paths, width=1.6)
        c = ((a + b) / 2, f(504 if yellow else 428)); w = sk.side(np.array([c]))[0]
        add("Body", "Chrome" if yellow else "Black", box((*c, s * w), (26, 13, 5), 4)); add("Body", "Dark", box((*c, s * (w + 2)), (15, 6, 3), 1))
    g = rect(*q(D["grille"][:2]), *q(D["grille"][2:]), 4); z, rest = cut(rest, g, "side", s); add("Body", "Dark", z.grow(-5)); add("Body", "Black", rim(z, 7))
    ga, gb, gc, gd = g.bounds
    for v in np.linspace(gb + 4, gd - 4, D["vents"]):
        w = sk.side(np.array([[(ga + gc) / 2, v]]))[0]; add("Body", "Paint", box(((ga + gc) / 2, v, s * (w - 2)), (gc - ga - 2, (gd - gb) / D["vents"] * .55, 5), 1).turn((1, 0, 0), s * .35, (0, v, s * (w - 2))))
    for c in (FW, RW):
        A = f(D["arch"]); arch = Point(c).buffer(A, 32).union(Polygon([(c[0] - A, c[1]), (c[0] + A, c[1]), (c[0] + A, c[1] + 200), (c[0] - A, c[1] + 200)]))
        lip, rest = cut(rest, arch.buffer(4).difference(arch), "side", s); add("Body", "Paint", lip.grow(2.5), rim(lip.grow(2.5), 8))
        _, rest = cut(rest, arch, "side", s)
        _, rest = cut(rest, Polygon([(c[0] - A, s * 60), (c[0] + A, s * 60), (c[0] + A, s * 400), (c[0] - A, s * 400)]), "top", 1, .8)
        add("Body", "Rubber", box((c[0] + A + 4, c[1] + 26, s * (sk.w.max() - 26)), (4, 52, 44), 2))
    for u in (q((372, 0))[0], q((1160 if not yellow else 1930, 0))[0]):   # side markers
        v = f(382 if not yellow else 536); m, _ = cut(sk.mesh, rect(u - 8, v - 4, u + 8, v + 4, 3), "side", s); add("Body", "Amber" if u < L / 2 or not yellow else "Red", m.grow(2), rim(m.grow(2), 3))

# --- front ------------------------------------------------------------------------------------------------------
def patch(o, mat, lift=1, hold="Body", where=nose, edge=3):
    """A piece of the skin in another material, as a thin layer."""
    near = (lambda p: np.maximum(60 * K - p[:, 0], np.minimum(f(230) - p[:, 1], 330 * K - p[:, 0]))) if where is nose else (lambda p: p[:, 0] - L + 32 * K)
    m, _ = ends(sk.mesh, o, near); add(hold, mat, m.grow(lift), rim(m.grow(lift), edge)); return m

both = lambda p: (Polygon(p), Polygon(np.asarray(p) * [-1, 1]))
def across(v, w, z=0): return sk.front(np.array([[w, v]], float))[0] + z

if yellow:
    a, rest = ends(rest, soft(sym(V([(0, 70), (188, 72), (226, 98), (222, 208), (190, 214), (0, 216)])), 6), nose)
    a = C.pane("Body", a, soft(sym(V(D["screens"][0])), 6), F, lambda p: p[:, 0] < 1e9); C.sheet("Body", a, "Band", "Trim", 7)
    a, rest = ends(rest, soft(sym(V([(0, 254), (110, 252), (190, 238), (232, 230), (234, 428), (190, 446), (0, 460)])), 5), nose)
    a = C.pane("Body", a, soft(sym(V([(0, 262), (112, 258), (190, 246), (222, 240), (222, 404), (170, 420), (0, 428)])), 5), F, lambda p: p[:, 0] < 1e9); C.sheet("Body", a, "Band", "Trim", 7)
    for o in both(V([(236, 474), (222, 476), (120, 500), (108, 508), (150, 516), (232, 496)])):
        patch(o, "Lens", 4); patch(o.buffer(-1.5), "Lamp", 1.5)
    C.strip("Body", "Chrome", "front", V([(-125, 505), (-60, 513), (0, 515), (60, 513), (125, 505)]), 2.4, 1, .7)
    for o in both(V([(232, 510), (184, 550), (160, 582), (226, 578)])):
        patch(o, "Black", 1.5); patch(o.buffer(-7), "Housing", 3); patch(Point(o.centroid.x * 1.02, o.centroid.y + 5).buffer(f(11)), "Lamp", 5)
    C.strip("Body", "Dark", "front", V([(-170, 556), (0, 560), (170, 556)]), 1.6, -1)
    pv, lv = 588, 104
else:
    a, rest = ends(rest, soft(sym(V([(0, 54), (166, 57), (182, 68), (187, 340), (186, 370), (130, 398), (96, 416), (0, 420)])), 5), nose)
    a = C.pane("Body", a, soft(sym(V(D["screens"][0])), 6), F, lambda p: p[:, 0] < 1e9); C.sheet("Body", a, "Band", "Trim", 7)
    C.strip("Body", "Paint", "front", V([(-96, 420), (0, 426), (96, 420)]), 3.5, 0, .7)
    for o in both(V([(186, 372), (172, 374), (100, 404), (92, 420), (130, 416), (184, 398)])):
        patch(o, "Lens", 4); patch(o.buffer(-1.5), "Housing", 1); patch(Point(f(128) * np.sign(o.centroid.x), V1(403)).buffer(f(8)), "Lamp", 3.5)
        patch(o.intersection(rect(*(sorted((np.sign(o.centroid.x) * f(150), np.sign(o.centroid.x) * f(180)))[0], V1(384), sorted((np.sign(o.centroid.x) * f(150), np.sign(o.centroid.x) * f(180)))[1], V1(406)), 1)).buffer(-1), "Amber", 3)
    for o in both(V([(180, 420), (164, 424), (164, 462), (178, 458)])):
        patch(o, "Black", 1.5); patch(o.buffer(-3), "Lamp", 3)
    z = soft(sym(V([(0, 436), (98, 436), (128, 468), (90, 462), (74, 470), (0, 470)])), 2); a, rest = ends(rest, z, nose); add("Body", "Dark", a.grow(-6)); add("Body", "Black", rim(a, 9))
    hx = [Point(x + (j % 2) * 7, y).buffer(6.4, 2).difference(Point(x + (j % 2) * 7, y).buffer(4.4, 2)) for j, y in enumerate(np.arange(V1(436), V1(472), 6)) for x in np.arange(-f(130), f(130), 14)]
    for h in hx:
        if z.buffer(-1).contains(h.centroid):
            u = across(h.centroid.y, h.centroid.x); add("Body", "Black", plate(h, u + 8, u + 4, "front"))
    pv, lv = 476, 52
for s in (1, -1):
    w = f(158 if yellow else 132); o = rect(s * w - 10, V1(80 if yellow else lv) - 3, s * w + 10, V1(80 if yellow else lv) + 3, 2) if yellow else rect(s * w - 9, V1(49), s * w + 9, V1(54), 2); patch(o, "Amber" if yellow else "Red", 1.5)
h = mm(150) / 2; w = h * 2.9; u = across(V1(pv), 0) - 3
add("Body", "PlateY", mapped(plate(rect(-w, V1(pv) - h, w, V1(pv) + h, 1), u, u - 3, "front"), "front", (-w, V1(pv) - h, w, V1(pv) + h)))
v = V1(D["screens"][-1][-1][1])                                    # wipers
for a, b, c in ((f(168), f(60), -f(40)), (-f(168), -f(60), f(30))) if yellow else ((f(140), f(50), -f(46)), (-f(136), -f(66), f(40))):
    C.strip("Body", "Black", "front", [(a, v + 8), (b, v - 22)], [3, 2.4], 5); C.strip("Body", "Black", "front", [(b + (b - c) * .3, v - 22), (c, v - 26)], 1.7, 4)

# --- rear -----------------------------------------------------------------------------------------------------------
a, rest = ends(rest, soft(sym(V(D["back"])), 5), aft)
a = C.pane("Body", a, soft(sym(V([(0, D["back"][0][1] + 6), (D["back"][1][0], D["back"][1][1] + 6), (D["back"][2][0] - 8, D["back"][2][1] + 5), (D["back"][3][0] - 7, D["back"][3][1] - 5)] + ([(140, 194), (0, 194)] if yellow else [(112, 170), (84, 152), (0, 152)]))), 4), F, lambda p: p[:, 0] < 1e9); C.sheet("Body", a, "Band", "Trim", 7)
tail = lambda o, mat, lift=1.5, edge=4: patch(o, mat, lift, where=aft, edge=edge)
tail(soft(sym(V([(0, 198), (70, 199), (96, 210), (60, 222), (0, 226)] if yellow else [(0, 162), (82, 163), (95, 174), (68, 186), (0, 189)])), 2), "White", 2)
B.node("Tailgate", (sk.back(np.array([[0, V1(340 if yellow else 280)]]))[0] - 4, V1(340 if yellow else 280), 0), "Body", extras=dict(openAngle=1.25))
o = soft(sym(V([(0, 338), (190, 338), (196, 350), (150, 494), (0, 502)] if yellow else [(0, 276), (140, 277), (154, 290), (138, 398), (80, 412), (0, 416)])), 4)
whole, rest = ends(rest, o, aft); g, j = ends(whole, o.buffer(-1.6), aft); add("Body", "Dark", j.grow(-3))
C.sheet("Tailgate", g, lining="Trim", deep=6)
slots = [((254, 266), 174), ((270, 282), 174), ((288, 300), 174), ((386, 396), 148), ((404, 413), 148), ((422, 430), 136)] if yellow else [((222, 231), 126), ((240, 250), 120)]
for i, ((a, b), w) in enumerate(slots):
    patch(Polygon(sym(V([(0, b), (w - 30, b), (w, a), (0, a)]))), "Dark", 1.2, "Tailgate" if yellow and i > 2 else "Body", aft, 2)
if yellow:
    for o in both(V([(232, 338), (222, 344), (196, 410), (188, 470), (160, 496), (0, 516), (0, 526), (170, 512), (234, 484)])):
        tail(o, "Red", 3)
    for o in both(V([(210, 402), (200, 420), (196, 468), (212, 462)])):
        tail(o, "White", 5)
    for o in both(V([(210, 564), (160, 564), (150, 588), (200, 588)])):
        tail(o, "Black", 2)
    for w in (-172, 0, 172):
        o = rect(f(w) - f(56 if w == 0 else 16), f(58 if w == 0 else 72), f(w) + f(56 if w == 0 else 16), f(68 if w == 0 else 82), 3); tail(o, "Red", 2)
    pv = 554
else:
    for o in both(V([(186, 286), (166, 292), (156, 300), (134, 410), (140, 422), (180, 412), (188, 390)])):
        tail(o, "Red", 3); tail(soft(np.array(o.buffer(-f(8)).exterior.coords), 1), "Amber", 4.5)
    for o in both(V([(168, 322), (160, 326), (152, 368), (164, 372)])):
        tail(o, "Red", 6.5)
    for o in both(V([(176, 384), (148, 376), (144, 398), (166, 402)])):
        tail(o, "White", 6.5)
    tail(Polygon(sym(V([(0, 418), (76, 418), (88, 410), (132, 404), (128, 424), (0, 434)]))), "Red", 3)
    for o in both(V([(162, 446), (130, 444), (136, 456), (166, 460)])):
        tail(o, "Red", 2)
    for w in (-140, 140):
        tail(rect(f(w) - 11, V1(44), f(w) + 11, V1(53), 2), "Red", 2)
    pv = 466
u = sk.back(np.array([[0, V1(pv)]]))[0] + 3; h = mm(150) / 2; w = h * 2.9
add("Body", "PlateY", mapped(plate(rect(-w, V1(pv) - h, w, V1(pv) + h, 1), u + 3, u, "front"), "front", (w, V1(pv) - h, -w, V1(pv) + h)))
C.strip("Body", "Black", "back", V([(-D["half"] + 40, 590 if yellow else 494), (0, 594 if yellow else 498), (D["half"] - 40, 590 if yellow else 494)]), 4, -1)
C.sheet("Body", rest, lining="Light", deep=8)

# --- roof -----------------------------------------------------------------------------------------------------------------
roof = f(57); wide = f(148 if yellow else 126)
def dome(u0, u1, half, tall, mat="White", node="Body"):
    top = curve([(u0, roof + 4), (u0 + tall * .9, roof - tall * .75), (u0 + tall * 1.8, roof - tall), (u1 - tall * 1.4, roof - tall), (u1 - tall * .4, roof - tall * .6), (u1, roof + 4), ((u0 + u1) / 2, roof + 6)], 5, (0, 5))
    add(node, mat, solid(top, half, tall * .55, 9))
a, b = q((D["ac"][0], 0))[0], q((D["ac"][1], 0))[0]; dome(a, b, wide, f(44))
for z in np.linspace(-wide * .8, wide * .8, 19):                 # louvres facing forward
    add("Body", "Dark", box((a + f(34), roof - f(17), z), (f(34), f(15), 6), 1))
for x in D["roofs"]:
    dome(q((x[0], 0))[0], q((x[1], 0))[0], f(70), f(17))

# --- mirrors -----------------------------------------------------------------------------------------------------------------
if yellow:
    for s in (1, -1):
        p = np.array([(q((350, 0))[0], f(206), s * f(232)), (q((240, 0))[0], f(208), s * f(246)), (q((130, 0))[0], f(214), s * f(262)), (q((62, 0))[0], f(222), s * f(268)), (q((38, 0))[0], f(250), s * f(270)), (q((32, 0))[0], f(290), s * f(270)), (q((40, 0))[0], f(336), s * f(268))])
        add("Body", "Paint", tube(p, f(np.array([3, 9, 11, 14, 19, 21, 12])), 14, .75, up=(0, 0, 1))); add("Body", "Black", tube(p[:4] + [0, f(9), 0], f(np.array([2, 5, 7, 6])), 10))
        add("Body", "Mirror", plate(rect(s * f(268) - f(15), f(250), s * f(268) + f(15), f(326), 6), q((52, 0))[0] + 2, q((52, 0))[0] - 2, "front"))
else:
    for s in (1, -1):
        p = np.array([(q((198, 0))[0], f(132), s * f(182)), (q((130, 0))[0], f(130), s * f(196)), (q((64, 0))[0], f(144), s * f(208)), (q((40, 0))[0], f(164), s * f(212))])
        add("Body", "Black", tube(p, f(np.array([4, 7, 9, 8])), 12))
        o = rect(s * f(212) - f(18), f(150), s * f(212) + f(18), f(250), 9); add("Body", "Black", panel(o, lambda t: q((26, 0))[0] + 0 * t[:, 0], 18, 9, 8, 8, plane="front", both=False)); add("Body", "Paint", panel(o.buffer(-4), lambda t: q((26, 0))[0] - 5 + 0 * t[:, 0], 10, 8, 6, 8, plane="front", both=False)); add("Body", "Mirror", plate(o.buffer(-4), q((26, 0))[0] + 21, q((26, 0))[0] + 18, "front"))

# --- inside ------------------------------------------------------------------------------------------------------------------------
fl = f(D["floor"]); end = L - 45; half = f(D["half"]) - 14; k = 1 / S                       # k: build units in one millimetre
low = fl + mm(330)                                               # the driver sits lower, next to the entry
su, sv = q((330 if yellow else 270, 0))[0], low - mm(440)
step = su + mm(330)
add("Body", "Trim", box(((step + end) / 2, fl + 5, 0), (end - step, 10, half * 2)), box((step, (fl + low) / 2, 0), (6, low - fl + 10, half * 2)), box(((40 + step) / 2, low + 5, 0), (step - 40, 10, half * 2)))
dash = across(low - mm(800), 0) + 48                             # dashboard across the whole width
add("Body", "Trim", solid(curve([(dash, low - mm(760)), (dash + mm(330), low - mm(800)), (dash + mm(420), low - mm(700)), (dash + mm(380), low - mm(420)), (dash + mm(300), low), (dash + 4, low)], 6, (4, 5)), half - 16, 8, 12))
tilt = .55; c = np.array([su - mm(500), low - mm(860), -half * .52]); ax = np.array([np.cos(tilt), -np.sin(tilt), 0])
ax = np.array([np.sin(tilt), -np.cos(tilt), 0]); r = mm(225)
B.node("SteeringWheel", c, "Body"); t = np.linspace(0, 2 * np.pi, 14, endpoint=False)
add("Body", "Black", lathe(np.stack([mm(14) * np.sin(t), r + mm(14) * np.cos(t)], 1), c, ax, 40, closed=True), lathe([(-mm(30), 0), (-mm(30), mm(60)), (mm(6), mm(55)), (mm(14), 0)], c, ax, 20), tube([c, c - ax * mm(500)], mm(35), 10))
side = np.array([0, 0, 1.]); fwd = np.cross(ax, side)
for g in (side, -side, fwd):
    add("Body", "Housing", tube([c + g * mm(50), c + g * r], mm(16), 8, .6, smooth_=False))
grips = [tuple(c + side * r * .96), tuple(c - side * r * .96)]
def chair(u, v, w, wide=430, tall=700, mat="Seat"):
    h = mm(wide) / 2; z = mm(1)
    cu = solid(curve([(u - 440 * z, v), (u - 420 * z, v + 110 * z), (u, v + 120 * z), (u + 20 * z, v + 20 * z), (u - 200 * z, v - 8 * z), (u - 400 * z, v - 14 * z)], 6), h, 5, 9)
    ba = solid(curve([(u - 50 * z, v + 60 * z), (u - 20 * z, v - 300 * z), (u + 50 * z, v - tall * z), (u + 130 * z, v - (tall + 20) * z), (u + 150 * z, v - (tall - 90) * z), (u + 90 * z, v - 200 * z), (u + 70 * z, v + 80 * z)], 6), lambda t: h * (1 - .22 * np.clip((v - t[:, 1]) / mm(tall) - .55, 0, 1)), 5, 9)
    add("Body", mat, cu.move((0, 0, w)), ba.move((0, 0, w)))
chair(su, sv, -half * .52); add("Body", "Trim", box((su - mm(200), (sv + low) / 2 + mm(50), -half * .52), (mm(300), low - sv - mm(80), mm(340)), 3))
a, b = q((D["seats"][0], 0))[0] + mm(300), q((D["seats"][1], 0))[0]; rows = np.arange(a, b, mm(900)); people = []
for u in rows:
    for w in (half - mm(270), half - mm(730), -half + mm(270), -half + mm(730)):
        if w > 0 and u > rx0 - mm(150) and u - mm(500) < rx1:
            continue
        chair(u, fl - mm(440), w); add("Body", "Trim", box((u - mm(200), fl - mm(170), w), (mm(60), mm(340), mm(60)), 0)); people.append((u, fl - mm(440), w))
for s in (1, -1):                                                # luggage racks along the ceiling
    add("Body", "Light", box(((step + end) / 2, f(106), s * (half - mm(270))), (end - step - 30, 9, mm(430)), 3))
for c_, u in ((dx0, dx1), (rx0, rx1)):                           # steps in the doors
    for i in range(3 if yellow else 2):
        v = f(596 if yellow else 512) - mm(290) * i; add("Body", "Dark", box(((c_ + u) / 2, v, half - mm(170) - i * mm(200)), (u - c_ - 8, 5, mm(330)), 1))
add("Body", "Dark", box((L / 2, f(600 if yellow else 520) + 4, 0), (L - 120, 9, half * 1.5)), *[rod((x[0], x[1], -half + 30), (x[0], x[1], half - 30), 8) for x in (FW, RW)])
steel_wheels(C, f(D["axle"]) + 10, f(44 if yellow else 38), f(D["arch"]))
for key in [x for x in B.parts if x[1] == "Steel" and x[0].startswith("Wheel")]:
    B.parts.setdefault((key[0], "Rim"), []).extend(B.parts.pop(key))
    if key[0].startswith("WheelRear"):                          # twin tyres at the back
        from wheels import tyre
        s = 1 if key[0].endswith("L") else -1; add(key[0], "Rubber", tyre(np.array([*RW, s * (f(D["axle"]) + 10 - f(52))]), R, f(44), R * .715, "car", 40, .18))

# --- colours and lettering ---------------------------------------------------------------------------------------------------------------
def sweep(top, low):
    """Area between two curves of the side view, given from left to right."""
    return Polygon(np.vstack([q(line(top, 8)), q(line(low, 8))[::-1]])).buffer(0)


if yellow:
    M("Grey", (.040, .042, .048), .3, .2, coat=1)
    sail = sweep([(300, 262), (740, 268), (1200, 270), (1360, 268), (1960, 268)], [(300, 392), (440, 326), (640, 280), (740, 269), (1200, 271), (1960, 271)])
    wave = sweep([(400, 372), (560, 336), (740, 324), (900, 326), (1080, 350), (1260, 362), (1450, 340), (1660, 268), (1984, 250)], [(400, 374), (560, 340), (740, 330), (900, 338), (1080, 368), (1260, 412), (1450, 430), (1640, 412), (1800, 340), (1984, 252)])
    low = sweep([(168, 596), (300, 484), (420, 404), (560, 356), (760, 342), (900, 350), (1050, 380)], [(168, 640), (282, 598), (340, 520), (440, 436), (580, 380), (760, 354), (900, 358), (1050, 382)])
    tip = sweep([(1092, 412), (1240, 472), (1390, 520), (1410, 524)], [(1092, 414), (1240, 514), (1390, 578), (1410, 584)])
    line2 = sweep([(1300, 420), (1480, 452), (1700, 462), (1880, 436), (2008, 402)], [(1300, 424), (1480, 468), (1700, 478), (1880, 454), (2008, 436)])
    door_, rear_ = Polygon(q([(150, 246), (190, 232), (314, 232), (314, 396), (150, 458)])), Polygon(q([(1626, 100), (1772, 100), (1772, 290), (1626, 290)]))
    lid = lambda p: np.minimum(f(92) - p[:, 1] , q((1880, 0))[0] - p[:, 0])
    bands(B, "Paint", ("Grey", lid), ("White", lambda p: np.minimum(f(105) - p[:, 1], q((1840, 0))[0] - p[:, 0])))
    for g in (sail, wave, low, tip, line2, door_, rear_):
        paint(B, "Paint", "Grey", g)
    for i in range(5):                                             # thin white lines in the wave
        pts = [(1200 + 14 * i, 390 + 7 * i), (1330 + 8 * i, 397 + 7 * i), (1480, 392 + 7 * i), (1620 + 6 * i, 352 + 6 * i), (1730 + 16 * i, 284)]
        for s in (1, -1):
            if s > 0:
                for part in (pts[:3] + [(1614, 354 + 6 * i)],):
                    C.strip("Body", "White", "side", q(line(part, 10)), .9, 1.2, .5, 4)
            else:
                m = line(q(pts), 14); d = sk.side(m) + 1.2; add("Body", "White", tube(np.stack([m[:, 0], m[:, 1], -d], 1), .9, 4, .5, smooth_=False))
    for s in (1, -1):                                              # silver blade under the first window
        C.strip("Body", "Chrome", "side", q([(362, 376), (420, 316), (560, 290), (660, 276)]), [2, 9, 6, 2], 0, .4) if s > 0 else add("Body", "Chrome", (lambda m: tube(np.stack([m[:, 0], m[:, 1], -sk.side(m)], 1), np.interp(np.linspace(0, 1, len(m)), [0, .3, .7, 1], [2, 9, 6, 2]), 8, .4, smooth_=False))(line(q([(362, 376), (420, 316), (560, 290), (660, 276)]), 14)))
    a = words("KELANA", (46, 46, 50), 130); M("Name", image=a, rough=.6); b = words("KELANA", (240, 240, 240)); M("Big", image=b, rough=.6); c = words("PARIWISATA", (240, 240, 240), 110, "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"); M("Tour", image=c, rough=.6)
    for s in (1, -1):
        stick(C, "Body", "Name", fit(a, q((836, 302)), f(24), s < 0), "side", s, 1); stick(C, "Body", "Tour", fit(c, q((1110, 134)), f(26), s < 0), "side", s, 1.4)
    stick(C, "Body", "Big", fit(b, f((0, 124)), f(26)), "front", -1, 1.4); stick(C, "Body", "Tour", fit(c, f((0, 160)), f(20)), "front", -1, 1.4); stick(C, "Body", "Big", fit(b, f((0, 443)), f(17)), "front", -1, 1.4)
    stick(C, "Body", "Big", fit(b, f((0, 122)), f(26), True), "front", 1, 1.4); stick(C, "Body", "Tour", fit(c, f((0, 157)), f(20), True), "front", 1, 1.4); stick(C, "Body", "Name", fit(a, f((0, 212)), f(16), True), "front", 1, 3)
else:
    M("Orange", (.80, .20, .02), .35, .1, coat=1); M("RedP", (.50, .03, .015), .35, .1, coat=1)
    M("Grey", (.022, .024, .028), .2, coat=1)
    for g in ([(110, 100), (264, 100), (264, 341), (110, 362)], [(1280, 90), (1404, 90), (1404, 246), (1280, 246)]):
        paint(B, "Paint", "Grey", Polygon(q(g)))
    a = words("BUS WARGA", (120, 24, 20), 130); M("Name", image=a, rough=.6); b = words("KELANA MUDA", (244, 244, 244)); M("Big", image=b, rough=.6); e = words("KELANA", (232, 232, 232)); M("Mark", image=e, rough=.6); g = words("KELANA", (60, 62, 66)); M("MarkD", image=g, rough=.6)
    t = Image.new("RGBA", (1000, 150), (0, 0, 0, 0)); ImageDraw.Draw(t).polygon([(40, 6), (995, 6), (960, 144), (5, 144)], fill=(238, 150, 44, 255)); w_ = words("PARIWISATA", (36, 36, 40), 92); t.alpha_composite(w_, ((1000 - w_.width) // 2, (150 - w_.height) // 2)); M("Tour", image=t, rough=.6)
    stripe = Image.new("RGBA", (2000, 72), (0, 0, 0, 0)); d = ImageDraw.Draw(stripe); d.rectangle((256, 24, 1744, 48), fill=(230, 120, 30, 255))
    for i, x in enumerate((8, 100, 192)):
        col = (200, 50, 24, 255) if i < 2 else (230, 120, 30, 255)
        d.polygon([(x, 36), (x + 60, 0), (x + 120, 0), (x + 60, 36), (x + 120, 72), (x + 60, 72)], fill=col); d.polygon([(1999 - x, 36), (1939 - x, 0), (1879 - x, 0), (1939 - x, 36), (1879 - x, 72), (1939 - x, 72)], fill=col)
    M("Stripe", image=stripe, rough=.5)
    for s in (1, -1):
        stick(C, "Body", "Name", fit(a, q((784, 325)), f(28), s < 0), "side", s, 1); stick(C, "Body", "Big", fit(b, q((850, 208)), f(36), s < 0), "side", s, 1.4); stick(C, "Body", "Tour", fit(t, q((622, 158)), f(36), s < 0), "side", s, 1.4); stick(C, "Body", "Stripe", fit(stripe, q((752, 363)), f(28), s < 0), "side", s, 1)
    stick(C, "Body", "Mark", fit(e, V([(0, 86)])[0], f(18)), "front", -1, 1.4); stick(C, "Body", "Mark", fit(e, V([(0, 398)])[0], f(15)), "front", -1, 1.4); stick(C, "Body", "MarkD", fit(g, V([(0, 175)])[0], f(15), True), "front", 1, 3)
C.save(sys.argv[1], dict(kind="car", seat=(su, sv, -half * .52), passengers=people, grips=grips, lights=[tuple((8., V1(500 if yellow else 403), s * f(180 if yellow else 128))) for s in (1, -1)]))
