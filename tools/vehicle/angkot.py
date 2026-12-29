"""Two minibuses for the city routes, built the same way from their own outlines: angkot.py out.glb biru|merah|hijau.
Pixels of the left view, enlarged six times."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Point, Polygon
from shape import box, curve, cut, lathe, line, mapped, panel, plate, poly, rim, solid, tube, turned
from car import Car, Skin, sym
from livery import bands, fit, soft, split, steel_wheels, stick, words, yellow_plate
from wheels import rod

BLUE = dict(
    s=1.0, middle=850, ground=952, half=434, r=133, wheels=((415, 818), (1255, 818)), arch=166, axle=300,
    hull=[(96, 790), (56, 740), (32, 722), (26, 690), (30, 658), (58, 646), (59, 590), (66, 535), (90, 470), (125, 402), (200, 300), (262, 222), (322, 145), (390, 106), (500, 74), (612, 51), (900, 43), (1300, 39),
          (1480, 38), (1518, 48), (1548, 90), (1582, 172), (1617, 275), (1640, 380), (1650, 440), (1653, 598), (1672, 612), (1670, 700), (1650, 752), (1628, 776), (1420, 802), (1100, 814), (590, 814), (270, 802)],
    wide=[(800, 376), (690, 376), (600, 369), (500, 368), (400, 358), (300, 343), (200, 319), (120, 292), (50, 262)],
    door=[(166, 648), (153, 520), (168, 410), (310, 192), (365, 160), (592, 150), (586, 380), (607, 412), (607, 640), (598, 648)], door_tight=(0, 5, 7, 8, 9),
    frame=[(178, 408), (336, 196), (386, 168), (584, 158), (578, 402)], glass=[(268, 378), (346, 252), (400, 208), (574, 202), (570, 378)],
    entry=(668, 160, 990, 787), floor=676, panes=[((1018, 158, 1343, 405), 1183), ((672, 158, 990, 405), 835)],
    quarter=[(1378, 124), (1488, 124), (1504, 142), (1535, 362), (1526, 402), (1382, 402), (1366, 386), (1366, 142)],
    screen=[(0, 141), (262, 145), (288, 157), (334, 392), (320, 404), (0, 408)], back=[(0, 96), (220, 100), (246, 122), (288, 372), (276, 389), (0, 392)],
    grille=(538, 642), lamp=(548, 616, 198, 312), amber=(326, 360), bumper=(690, 716, 226, 308), plate=(680, 744), slot=(746, 770, 190), tail=[(296, 452, 356, 582)], handle=(532, 452), tailplate=(503, 562), garnish=(462, 492, 138),
    seat=(505, 566), folding=False)
RED = dict(
    s=.93, middle=968, ground=1014, half=452, r=142, wheels=((455, 875), (1415, 875)), arch=176, axle=300,
    hull=[(150, 851), (78, 838), (62, 800), (30, 772), (26, 735), (30, 700), (60, 686), (58, 630), (80, 575), (110, 492), (150, 430), (205, 366), (282, 278), (350, 192), (420, 146), (560, 104), (750, 83), (1000, 76),
          (1500, 70), (1690, 66), (1738, 74), (1772, 122), (1822, 232), (1868, 360), (1887, 440), (1890, 638), (1911, 680), (1908, 760), (1880, 836), (1600, 872), (1240, 890), (640, 890), (290, 856)],
    wide=[(860, 382), (740, 384), (640, 378), (500, 370), (420, 358), (300, 332), (200, 306), (130, 284), (80, 258)],
    door=[(172, 694), (160, 560), (205, 448), (340, 214), (400, 186), (652, 180), (642, 410), (668, 446), (668, 684), (656, 694)], door_tight=(0, 5, 7, 8, 9),
    frame=[(214, 448), (366, 226), (424, 203), (640, 198), (640, 438)], glass=[(312, 416), (370, 292), (428, 240), (632, 232), (626, 414)],
    entry=(738, 192, 1082, 842), floor=724, panes=[((1124, 186, 1516, 440), 1312), ((738, 186, 1082, 440), 910)],
    quarter=[(1566, 166), (1690, 166), (1716, 186), (1764, 400), (1744, 436), (1512, 436), (1494, 414), (1550, 182)],
    screen=[(0, 180), (294, 186), (318, 204), (344, 430), (328, 446), (0, 448)], back=[(0, 104), (204, 112), (242, 140), (294, 372), (262, 438), (0, 440)],
    grille=(592, 696), lamp=(610, 680, 200, 316), amber=(330, 364), bumper=None, plate=(734, 806), slot=(808, 832, 198), tail=[(282, 440, 372, 640)], handle=(585, 493), tailplate=(536, 606), garnish=(502, 526, 206),
    seat=(545, 605), folding=True)

name = sys.argv[2]; D = dict(biru=BLUE, merah=RED, hijau=BLUE)[name]; s_ = D["s"]
q = lambda p: np.asarray(p, float) * s_                         # drawing to pixels of the build
rect = lambda x0, y0, x1, y1, r=16: Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]).buffer(-r * s_).buffer(r * s_)
FW, RW = (tuple(q(w)) for w in D["wheels"]); R = D["r"] * s_
sk = Skin(curve(q(D["hull"]), 8, (0, len(D["hull"]) - 5)), [(*q((u, v)), (w + d) * s_) for u, d in ((60, -26), (300, -4), (700, 0), (1300, 0), (1650, -8)) for v, w in D["wide"]], (46, 38, 372 * s_, 3.0), (16, 250), 34, cell=16,
          folds=[(line(q([(170, D["handle"][1] + 14), (700, D["handle"][1] + 4), (1640, D["handle"][1] - 8)]), 9), 6, 30)])
paint = dict(biru=(.15, .41, .67), merah=(.56, .030, .026), hijau=(.030, .30, .085))[name]
C = Car(.00236, D["middle"] * s_, D["ground"] * s_, paint, sk, (FW, RW), R, seat=(.10, .105, .115), light=(.17, .18, .19))
B, add = C.B, C.B.add
M = B.material
M("Steel", (.52, .54, .56), .42, .6); M("PlateY", image=yellow_plate(dict(biru="B 1907 UK", merah="B 2107 WR", hijau="B 0014 AKT")[name]), rough=.5)
mid = lambda p: p[:, 0] < 500 * s_
aft = lambda p: p[:, 0] > 1400 * s_

# --- doors, entry and windows -----------------------------------------------------------------
rest = C.rest
door = curve(q(D["door"]), 8, D["door_tight"]); frame = soft(q(D["frame"]), 5); glass = soft(q(D["glass"]), 9)
hinge = q((D["door"][1][0] + 14, D["door"][1][1]))
for s, e in ((1, "L"), (-1, "R")):
    n = "DoorF" + e
    B.node(n, (*hinge, s * (sk.side(np.array([hinge]))[0] - 14)), "Body", extras=dict(openAngle=round(-s * 1.1, 2)))
    whole, rest = cut(rest, poly(door), "side", s); d, _ = cut(whole, poly(door).buffer(-2.4), "side", s)
    d = C.window(n, d, frame, glass, s)
    u, v = q(D["handle"]); a, d = cut(d, rect(u - 32, v - 13, u + 32, v + 13, 9), "side", s); add(n, "Black", C.bowl(a, (u, v), 34, 7))
    C.sheet(n, d, lining="Light", deep=22)
    for i, (z, post) in enumerate(D["panes"]):
        if s > 0 and i:                                        # the entry is on the kerb side
            continue
        z = q(z); g = rect(z[0] + 18, z[1] + 18, z[2] - 18, z[3] - 14, 12)
        rest = C.window("Body", rest, rect(*z, 22), g, s)
        for x, w in ((q(post), 7), (z[0] + 30, 5)):
            W = lambda y: s * (sk.side(np.array([[x, y]]))[0] - 2)
            add("Body", "Black", tube([(x, y, W(y)) for y in np.linspace(z[1] + 14, z[3] - 10, 6)], w, 8, .5, up=(0, 0, 1)))
    k = soft(q(D["quarter"]), 9); rest = C.window("Body", rest, k, k.buffer(-13), s)
    b, rest = cut(rest, poly(frame), "side", s, .45); add("Body", "Black", b)
    if s > 0:
        x0, y0, x1, y1 = q(D["entry"]); hole = rect(x0, y0, x1, y1, 26)
        a, rest = cut(rest, hole, "side", s); edge, a = cut(a, hole.difference(hole.buffer(-14)), "side", s)
        add("Body", "Black", edge.grow(-2), rim(edge, 34))
        fl = q(D["floor"]); inner = hole.buffer(-14)
        if D["folding"]:                                       # two leaves, hinged at the outer posts
            um = (x0 + x1) / 2
            for nn, u0, u1, turn in (("DoorRL", x0 + 14, um - 2, -1.25), ("DoorRR", um + 2, x1 - 14, 1.25)):
                piv = (u0 if turn < 0 else u1, (y0 + fl) / 2)
                B.node(nn, (*piv, sk.side(np.array([piv]))[0] - 22), "Body", extras=dict(openAngle=turn))
                leaf, _ = cut(a, rect(u0, y0 + 14, u1, fl - 6, 5), "side", s); leaf = leaf.grow(-9)
                leaf = C.pane(nn, leaf, rect(u0 + 24, y0 + 38, u1 - 22, y0 + 246 * s_, 18), "side", s, 9)
                ins = rect(u0 + 22, y0 + 330 * s_, u1 - 22, fl - 40, 16); g, leaf = cut(leaf, ins.difference(ins.buffer(-3)), "side", s); add(nn, "Dark", g.grow(-1.5))
                C.sheet(nn, leaf, lining="Light", deep=14)
            y = y0 + 300 * s_; W = sk.side(np.array([[um - 12, y]]))[0]; add("DoorRL", "Chrome", box((um - 14, y, W - 6), (16, 34, 12), 4))
        low, _ = cut(a, rect(x0 + 14, fl + 14, x1 - 14, y1 - 14, 10), "side", s); C.sheet("Body", low.grow(-36), deep=8)
        for v, w in ((fl + 4, 8), (y1 - 10, 7)):
            W = sk.side(np.array([[(x0 + x1) / 2, v]]))[0]; add("Body", "Steel", box(((x0 + x1) / 2, v, W - 4), (x1 - x0 - 30, 2 * w, 44), 3))
    for c in (FW, RW):
        A = D["arch"] * s_; _, rest = cut(rest, Point(c).buffer(A, 24).union(Polygon([(c[0] - A, c[1]), (c[0] + A, c[1]), (c[0] + A, c[1] + 200), (c[0] - A, c[1] + 200)])), "side", s)
        _, rest = cut(rest, Polygon([(c[0] - A, s * 130), (c[0] + A, s * 130), (c[0] + A, s * 500), (c[0] - A, s * 500)]), "top", 1, .8)
C.rest = rest

# --- nose ----------------------------------------------------------------------------------------
F = lambda p: p[:, [2, 1]]
front = lambda p: p[:, 0] < 420 * s_
k = lambda w: np.asarray(w, float) * s_
g0, g1 = q(D["grille"]); a, rest = cut(C.rest, rect(-k(372), g0, k(372), g1, 6), F, front)
a2, a = split(a, lambda p: 170 * s_ - p[:, 0]); add("Body", "Chrome" if D["folding"] else "Steel", a2.grow(3), rim(a2.grow(3), 14))
rest = rest + a
l0, l1, w0, w1 = q(D["lamp"]); a0, a1 = q(D["amber"]); on = lambda lift: (lambda x: sk.front(x) - lift)
for s in (1, -1):
    z = rect(min(s * w0, s * w1), l0, max(s * w0, s * w1), l1, 9)
    m, _ = cut(sk.mesh, z, F, front); add("Body", "Housing", m.grow(4)); add("Body", "Lens", m.grow(12), rim(m.grow(12), 9))
    m, _ = cut(sk.mesh, z.buffer(-10), F, front); add("Body", "Lamp", m.grow(6))
    m, _ = cut(sk.mesh, rect(min(s * a0, s * a1), l0, max(s * a0, s * a1), l1, 7), F, front); m, _ = split(m, lambda p: sk.x[0] + 112 * s_ - p[:, 0]); add("Body", "Amber", m.grow(9), rim(m.grow(9), 8))
    if D["bumper"]:
        b0, b1, x0, x1 = q(D["bumper"]); m, _ = cut(sk.mesh, rect(min(s * x0, s * x1), b0, max(s * x0, s * x1), b1, 6), F, front); add("Body", "Amber", m.grow(4), rim(m.grow(4), 8))
if D["folding"]:
    m, _ = cut(sk.mesh, poly(sym(q([(0, 610), (180, 612), (166, 664), (148, 678), (0, 680)]))), F, front); add("Body", "Black", m.grow(5))
    for v in (626, 645, 664):
        C.strip("Body", "Housing", "front", q([(-165, v), (0, v), (165, v)]), 4, 7)
    add("Body", "Chrome", lathe([(0, 24), (7, 24), (10, 17), (10, 0)], (sk.front(np.array([[0, q(645)]]))[0] - 6, q(645), 0), (-1, 0, 0), 6))
else:
    for v, r in ((568, 3), (606, 3)):
        C.strip("Body", "Housing", "front", q([(-180, v), (0, v), (180, v)]), r, 4)
    add("Body", "Chrome", lathe([(0, 22), (6, 22), (9, 15), (9, 0)], (sk.front(np.array([[0, q(588)]]))[0] - 3, q(588), 0), (-1, 0, 0), 28))
v0, v1 = q(D["plate"]); w = (v1 - v0) * 1.45
u = sk.front(np.array([[0., (v0 + v1) / 2]]))[0]
add("Body", "PlateY", mapped(plate(Polygon([(-w, v0), (w, v0), (w, v1), (-w, v1)]), u - 2, u - 12, "front"), "front", (-w, v0, w, v1)))
y0, y1, w = q(D["slot"]); a, rest = cut(rest, rect(-w, y0, w, y1, 8), F, front); add("Body", "Black", a.grow(-10), rim(a, 12))
rest = C.pane("Body", rest, soft(sym(q(D["screen"])), 7), F, lambda p: (p[:, 0] < 520 * s_) & (p[:, 1] < 470 * s_), 12)
for w0, w1, w2 in ((262, 140, -22), (-2, -150, -272)):          # wipers
    v = D["screen"][-1][1]; C.strip("Body", "Black", "front", q([(w0, v + 8), (w1, v - 34), (w1 - 60, v - 40)]), [6, 5, 4], 8); C.strip("Body", "Black", "front", q([(w1 + 70, v - 28), (w1 - 40, v - 32), (w2, v - 28)]), [3, 4, 3], 12)
if D["folding"]:
    rest = C.seams(rest, "Body", F, front, q([(-318, 452), (-318, 588)]), q([(318, 452), (318, 588)]), width=2.6)
rest = C.seams(rest, "Body", F, front, line(q([(-372, D["grille"][1] + 6), (0, D["grille"][1] + 6), (372, D["grille"][1] + 6)]), 9), width=3)

# --- tail ----------------------------------------------------------------------------------------
gate = soft(sym(q([(0, D["back"][0][1] - 22), (D["back"][1][0] + 6, D["back"][1][1] - 20), (D["back"][2][0] + 14, D["back"][2][1] - 8), (D["back"][3][0] + 9, D["back"][3][1]), (296, D["tail"][0][1]), (286, D["tail"][0][3] + 60), (262, D["tail"][0][3] + 96), (0, D["tail"][0][3] + 98)])), 14)
B.node("Tailgate", (sk.back(np.array([[0, q(D["back"][0][1] - 14)]]))[0] - 10, q(D["back"][0][1] - 14), 0), "Body", extras=dict(openAngle=1.3))
whole, rest = cut(rest, gate, F, aft); g, _ = cut(whole, gate.buffer(-2.4), F, aft)
g = C.pane("Tailgate", g, soft(sym(q(D["back"])), 14), F, aft, 13); C.sheet("Tailgate", g, lining="Light", deep=16)
for s in (1, -1):
    x0, y0, x1, y1 = q(D["tail"][0]); z = rect(min(s * x0, s * (x1 + 60)), y0, max(s * x0, s * (x1 + 60)), y1, 8)
    m, _ = cut(sk.mesh, z, F, aft); m, _ = split(m, lambda p: p[:, 0] - sk.x[2] + 74 * s_)
    for mat, a, b in ((("Red", 0, .27), ("Lens", .27, .56), ("Red", .56, 1)) if D["folding"] else (("Amber", 0, .30), ("Lens", .30, .53), ("Red", .53, 1))):
        t, _ = cut(m, Polygon([(-900, y0 + (y1 - y0) * a + 1), (900, y0 + (y1 - y0) * a + 1), (900, y0 + (y1 - y0) * b - 1), (-900, y0 + (y1 - y0) * b - 1)]), F)
        add("Body", mat, t.grow(7), rim(t.grow(7), 9))
        if mat == "Lens":
            add("Body", "Chrome", t.grow(3))
v0, v1 = q(D["tailplate"]); w = (v1 - v0) * 1.45; u = sk.back(np.array([[0., (v0 + v1) / 2]]))[0]
add("Tailgate", "PlateY", mapped(plate(Polygon([(-w, v0), (w, v0), (w, v1), (-w, v1)]), u + 2, u + 10, "front"), "front", (w, v0, -w, v1)))
y0, y1, w = q(D["garnish"]); C.strip("Tailgate", "Chrome" if D["folding"] else "Black", "back", [(-w, (y0 + y1) / 2), (0, (y0 + y1) / 2 - 2), (w, (y0 + y1) / 2)], [5, 13, 13, 13, 5], 6, .6)
C.strip("Tailgate", "Black", "back", q([(60, D["back"][-1][1] + 8), (10, D["back"][-1][1] - 26), (-150, D["back"][-1][1] - 40)]), [7, 6, 4], 9)
bar = "Black" if not D["folding"] else "Steel"
x = sk.x[2]
if D["folding"]:
    add("Body", "Bar" if False else bar, tube([(x - 60, q(850), 300), (x + 14, q(812), 338), (x + 30, q(806), 300), (x + 32, q(806), 0), (x + 30, q(806), -300), (x + 14, q(812), -338), (x - 60, q(850), -300)], 13, 10))
    for s in (1, -1):
        add("Body", bar, rod((x + 28, q(808), s * 215), (x - 60, q(870), s * 215), 9))
else:
    for v, y in ((688, 0), (792, 0)):
        add("Body", bar, tube([(x - 130, v + 10, 356), (x + 22, v, 344), (x + 34, v, 300), (x + 34, v, -300), (x + 22, v, -344), (x - 130, v + 10, -356)], 13, 10))
    for w in (-300, -165, 165, 300):
        add("Body", bar, rod((x + 34, 690, w), (x + 34, 792, w), 9))

# --- roof, sides and what hangs on them ------------------------------------------------------------------
top0, top1 = q((560, D["hull"][-5][0] * 0 + 1470))
for w in np.array([-200, -120, -40, 40, 120, 200]) * s_:
    C.strip("Body", "Paint", "top", [(top0 - 60, w), (top0 + 60, w), (top1, w)], [2, 7, 7, 7, 7, 2], -2, .8)
gut = D["frame"][2][1] - 24
C.strip("Body", "Black", "side", q([(D["frame"][1][0] + 20, gut + 18), (640, gut - 4), (1000, gut - 8), (D["quarter"][0][0] - 24, gut - 12)]), 4, 0, both=True)
if D["folding"]:
    for s in (1, -1):                                           # roof rails and a small wing
        w = s * 232 * s_; Y = lambda u: sk.top(np.array([[u, w]]))[0]; us = np.linspace(q(770), q(1480), 8)
        add("Body", "Steel", tube([(u, Y(u) - 24, w) for u in us], 9, 10))
        for u in (us[0], us[-1]):
            d = 1 if u == us[-1] else -1
            add("Body", "Trim", tube([(u + d * 38, Y(u + d * 38) - 2, w), (u + d * 8, Y(u) - 24, w), (u - d * 34, Y(u) - 24, w)], [9, 14, 13], 10))
    wing = curve(q([(1640, 0), (1650, 180), (1690, 262), (1770, 258), (1788, 180), (1792, 0), (1788, -180), (1770, -258), (1690, -262), (1650, -180)]), 9)
    add("Tailgate", "Paint", panel(wing, lambda p: q(62) - (p[:, 0] - q(1640)) * .16 + 26 * (np.abs(p[:, 1]) / q(262)) ** 4, 15, 9, 6, plane="top", both=False))
B_ = Image.new
for s in (1, -1):                                               # vents behind the door and mud flaps
    for i in range(3):
        x0, y0 = q((D["door"][-2][0] - 64 + 12 * i, D["door"][0][1] + 20 + 20 * i)); m, _ = cut(sk.mesh, rect(x0, y0 - 4, x0 + 48, y0 + 4, 3), "side", s); add("Body", "Dark", m.grow(1.4))
    for c in (FW, RW):
        add("Body", "Rubber", box((c[0] + D["arch"] * s_ + 4, c[1] + 28, s * 318 * s_), (7, 96, 96), 3).turn((0, 0, 1), -.10, (c[0] + D["arch"] * s_, c[1], 0)))
mv = D["frame"][0][1] - 70                                      # mirrors
C.mirrors(q([(372, mv - 40), (380, mv - 50), (424, mv - 50), (430, mv - 40), (430, mv + 30), (422, mv + 38), (382, mv + 38), (372, mv + 30)]), q(D["frame"][0][0] + 44), [(q(D["frame"][0][0] + 70), q(mv + 56), 350 * s_), (q(D["frame"][0][0] + 64), q(mv + 40), 372 * s_), (q(D["frame"][0][0] + 62), q(mv + 10), 384 * s_)], mat="Black")
C.sheet("Body", rest, lining="Light", deep=18)

# --- inside and below ----------------------------------------------------------------------------------
u0, v0 = q(D["seat"]); fl = q(D["floor"]); end = sk.x[2] - 70
add("Body", "Trim", box(((560 * s_ + end) / 2, fl + 12, 0), (end - 560 * s_, 22, 660 * s_)), box((330 * s_, v0 + 176, 0), (440 * s_, 18, 640 * s_)), box((575 * s_, (v0 + 176 + fl) / 2, 0), (16, abs(v0 + 190 - fl) + 30, 640 * s_)))
add("Body", "Dark", box((sk.x[0] + 560 * s_, D["hull"][-1][1] * s_ - 2, 0), (900 * s_, 20, 560 * s_)), box((1200 * s_, D["hull"][-3][1] * s_ - 6, 0), (800 * s_, 40, 520 * s_)), *[rod((c[0], c[1], -300 * s_), (c[0], c[1], 300 * s_), 14) for c in (FW, RW)])
grips = C.cockpit(u0 - 925 - 34 + 34 - 34, v0 - 590 - 10, "Trim", 300 * s_, .42)
for w in (165, -165):
    C.seat(u0, v0 - 2, w, 92, .26, 235, both=False)
    add("Body", "Trim", box((u0 - 90, v0 + 118, w), (190, 110, 170), 10))
end -= 60; bx = q(D["entry"][2]) + 20
for s in (1, -1):                                               # benches along the sides, facing each other
    a = bx if s > 0 else q(D["entry"][0]) + 60
    add("Body", "Seat", box(((a + end) / 2, fl - 118, s * 235 * s_), (end - a, 52, 170 * s_), 18), box(((a + end) / 2, fl - 235, s * 306 * s_), (end - a, 190, 30), 14)); add("Body", "Trim", box(((a + end) / 2, fl - 50, s * 250 * s_), (end - a - 30, 90, 120 * s_), 4))
    add("Body", "Steel", rod((q(D["entry"][0]) + 40, q(D["panes"][0][0][1]) + 8, s * 150 * s_), (end - 60, q(D["panes"][0][0][1]) + 8, s * 150 * s_), 7))
um = sk.front(np.array([[0, q(D["screen"][0][1] + 40)]]))[0] + 60
add("Body", "Black", box((um, q(D["screen"][0][1] + 52), 0), (12, 32, 104), 6), rod((um, q(D["screen"][0][1] + 40), 0), (um + 14, q(D["screen"][0][1]) + 4, 0), 5))
steel_wheels(C, D["axle"] * s_, 96, D["arch"] * s_)

# --- colours and lettering --------------------------------------------------------------------------------
if name == "biru":
    M("Yellow", (.80, .54, .055), .32, .1, coat=1); M("Green", (.028, .20, .098), .32, .1, coat=1)
    y = lambda p, a, b: p[:, 1] - np.interp(p[:, 0], [60, 1650], [a, b])
    bands(B, "Paint", ("Green", lambda p: y(p, 619, 604)), ("Yellow", lambda p: y(p, 583, 563)))
    a, b = words("ANGKUTAN KOTA", (22, 22, 24)), words("ANGKUTAN KOTA", (238, 214, 60))
    M("Word", image=a, rough=.6); M("Small", image=b, rough=.6)
    c = B_("RGBA", (900, 150), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle((2, 2, 897, 147), 26, fill=(246, 246, 244, 255)); w = words("ANGKUTAN KOTA", (30, 32, 38), 84); c.alpha_composite(w, ((900 - w.width) // 2, (150 - w.height) // 2)); M("Sticker", image=c, rough=.6)
    for s in (1, -1):
        stick(C, "Body", "Word", fit(a, (1290, 508), 66, s < 0), "side", s); stick(C, "DoorF" + "LR"[s < 0], "Small", fit(b, (388, 516), 24, s < 0), "side", s)
    stick(C, "Tailgate", "Sticker", fit(c, (0, 140), 60, True), "front", 1, 3)
elif name == "hijau":
    M("Merah", (.52, .018, .016), .32, .1, coat=1); M("Yellow", (.80, .54, .055), .32, .1, coat=1); y = lambda p, a, b: p[:, 1] - np.interp(p[:, 0], [60, 1650], [a, b]); bands(B, "Paint", ("Merah", lambda p: y(p, 640, 600)), ("Yellow", lambda p: y(p, 622, 582)))
    a = words("TERMINAL - PASAR BARU", (246, 226, 90)); b = words("09", (246, 226, 90), edge=(24, 60, 34)); c = B_("RGBA", (1200, 120), (250, 250, 246, 255)); w = words("TERMINAL - PASAR BARU", (176, 24, 24), 84); c.alpha_composite(w, ((1200 - w.width) // 2, (120 - w.height) // 2)); M("Word", image=a, rough=.6); M("Route", image=b, rough=.6); M("Sticker", image=c, rough=.6)
    for s in (1, -1):
        stick(C, "Body", "Word", fit(a, (1318, 505), 40, s < 0), "side", s); stick(C, "DoorF" + "LR"[s < 0], "Route", fit(b, (380, 560), 84, s < 0), "side", s)
    stick(C, "Tailgate", "Sticker", fit(c, (0, 136), 46, True), "front", 1, 3); stick(C, "Body", "Sticker", fit(c, (0, 164), 46), "front", -1, 3); stick(C, "Tailgate", "Route", fit(b, (-226, 560), 70, True), "front", 1)
else:
    a = words("KOPERASI WARGA KOTA", (250, 206, 66), stretch=.86); b = words("07", (32, 60, 140), edge=(245, 245, 245)); w = words("WARGA KOTA", (245, 245, 245))
    M("Word", image=a, rough=.6); M("Route", image=b, rough=.6); M("Rear", image=w, rough=.6)
    e = B_("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(e); t = np.linspace(0, 2 * np.pi, 180)
    d.polygon([(256 + (232 + 12 * np.cos(16 * x)) * np.cos(x), 256 + (232 + 12 * np.cos(16 * x)) * np.sin(x)) for x in t], fill=(248, 226, 160, 255)); d.ellipse((60, 60, 452, 452), fill=(196, 92, 36, 255)); d.ellipse((104, 104, 408, 408), fill=(250, 240, 214, 255))
    d.rounded_rectangle((160, 206, 352, 306), 22, fill=(186, 44, 34, 255)); d.rectangle((180, 222, 332, 256), fill=(250, 240, 214, 255)); [d.ellipse((x - 20, 288, x + 20, 328), fill=(40, 40, 44, 255)) for x in (206, 306)]
    M("Emblem", image=e, rough=.6)
    f = B_("RGBA", (1000, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
    for x, col in ((40, (40, 60, 150)), (150, (238, 238, 238)), (230, (120, 70, 160)), (360, (240, 200, 60)), (450, (70, 160, 80))):
        d.polygon([(x, 112), (x + 110, 14), (x + 250, 14), (x + 140, 112)], fill=(*col, 255))
    d.polygon([(580, 60), (980, 66), (580, 90)], fill=(238, 238, 238, 255)); M("Flash", image=f, rough=.6)
    for s in (1, -1):
        stick(C, "Body", "Word", fit(a, q((1430, 534)), 46, s < 0), "side", s); stick(C, "DoorF" + "LR"[s < 0], "Emblem", fit(e, q((440, 574)), 100, s < 0), "side", s)
        stick(C, "Body", "Route", fit(b, q((1628, 296)), 56, s < 0), "side", s, 3); stick(C, "Body", "Flash", fit(f, q((1580, 602)), 30, s < 0), "side", s)
    stick(C, "Tailgate", "Rear", fit(w, q((0, 158)), 46, True), "front", 1, 3); stick(C, "Tailgate", "Route", fit(b, q((-226, 616)), 48, True), "front", 1)
C.save(sys.argv[1], dict(kind="car", seat=(u0, v0, -165), passengers=[(u0, v0, 165)] + [(x * s_ + 0., fl - 150, s * 215 * s_) for x in (1080, 1300) for s in (1, -1)], grips=grips, lights=[tuple((*q((90, sum(D["lamp"][:2]) / 2)), s * 255 * s_)) for s in (1, -1)]))
