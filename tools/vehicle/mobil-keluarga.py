"""A seven-seat family car. Pixels of the left view, enlarged three times."""
import sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shape import box, curve, cut, lathe, line, mapped, panel, plate, poly, rim, solid
from car import Car, Skin, sym
from wheels import rod

FW, RW, R = (332, 752), (1470, 752), 133
hull = np.vstack([line([(60, 768), (52, 730), (54, 690), (50, 620), (53, 572), (68, 530), (78, 492), (110, 458), (200, 418), (300, 391), (410, 372), (462, 355)], 8)[:-1],
                  line([(462, 355), (590, 276), (720, 203), (800, 168), (900, 143), (1030, 127), (1180, 121), (1400, 122), (1560, 128), (1655, 140)], 8)[:-1],
                  line([(1655, 140), (1702, 220), (1745, 300), (1782, 365), (1800, 430), (1801, 500), (1811, 580), (1812, 690), (1802, 745)], 8), [(1700, 768), (1500, 782), (530, 786), (200, 782), (84, 780)]])
wide = [(u, v, w + d) for u, d in ((60, -36), (300, -2), (560, 0), (1000, 2), (1400, 2), (1600, 0), (1810, -14)) for v, w in ((780, 362), (720, 378), (600, 381), (500, 376), (430, 362), (385, 345))]
wide += [(u, v, w + d) for u, d in ((450, 0), (700, 0), (1100, 3), (1450, 0), (1720, -10)) for v, w in ((350, 333), (270, 303), (180, 262), (125, 232))]
ring = lambda c, r: LineString([(c[0] + r * np.cos(a), c[1] + r * np.sin(a)) for a in np.linspace(np.pi, 2 * np.pi, 30)])
sk = Skin(hull, wide, (215, 62, 372, 3.0), (13, 250), lambda p: np.interp(p[:, 1], [150, 380, 520, 700, 760], [36, 38, 42, 34, 24]),
          folds=[(line([(540, 668), (760, 658), (960, 650), (1120, 632), (1222, 602)]), 9, 62), (line([(420, 470), (900, 428), (1400, 405), (1700, 398)]), 7, 60), (ring(FW, 172), 9, 40), (ring(RW, 172), 9, 40)])
PUTIH = len(sys.argv) > 2 and sys.argv[2] == "putih"             # the same car in white
C = Car(.00236, 900, 885, (.80, .80, .78) if PUTIH else (.26, .018, .021), sk, (FW, RW), R, seat=(.17, .15, .125), light=(.21, .18, .145))
B, add = C.B, C.B.add
if PUTIH:
    from car import number_plate
    B.material("Plate", image=number_plate("B 0707 KLG"), rough=.5)

# --- doors and side windows --------------------------------------------------------------------
fd = np.vstack([line([(517, 420), (600, 318), (720, 234), (850, 182), (988, 162)], 9)[:-1], line([(988, 162), (971, 380), (958, 560), (965, 719)], 9)[:-1], line([(965, 719), (560, 722), (536, 710), (522, 670), (512, 560), (517, 420)], 9)[:-1]])
rd = np.vstack([line([(993, 162), (1325, 162)], 9)[:-1], line([(1325, 162), (1393, 360), (1417, 440), (1412, 540)], 9)[:-1], line([(1412, 540), (1345, 606), (1312, 655), (1290, 706), (1268, 717)], 9)[:-1], line([(1268, 717), (969, 719)], 9)[:-1], line([(969, 719), (962, 560), (975, 380), (993, 162)], 9)[:-1]])
fz = np.vstack([line([(468, 417), (600, 324), (720, 240), (850, 188), (983, 168)], 9)[:-1], line([(983, 168), (967, 383)], 9)[:-1], line([(967, 383), (720, 398), (468, 417)], 9)[:-1]])
fg = curve([(626, 338), (720, 282), (840, 224), (968, 206), (944, 379), (628, 396)], 8, (0, 3, 4, 5))
rz = [(997, 168), (1320, 168), (1386, 360), (979, 383)]; rg = curve([(1020, 206), (1322, 200), (1346, 352), (1008, 371)], 8, (0, 1, 2, 3))
qz = curve([(1338, 166), (1530, 168), (1585, 192), (1668, 288), (1672, 316), (1632, 346), (1398, 359)], 8, (0, 5, 6)); qg = curve([(1384, 192), (1520, 189), (1592, 240), (1606, 296), (1575, 331), (1432, 333)], 8)
rest = C.rest
for s, e in ((1, "L"), (-1, "R")):
    for n, o, z, g, hinge, grip in (("DoorF" + e, fd, fz, fg, (530, 520), (888, 442)), ("DoorR" + e, rd, rz, rg, (982, 520), (1322, 421))):
        B.node(n, (*hinge, s * (sk.side(np.array([hinge]))[0] - 14)), "Body", extras=dict(openAngle=round(-s * 1.1, 2)))
        whole, rest = cut(rest, poly(o), "side", s)
        door, _ = cut(whole, poly(o).buffer(-2.2), "side", s)
        door = C.handle(n, C.window(n, door, z, g, s), grip, s)
        C.sheet(n, door, lining="Light", deep=22)
    rest = C.window("Body", rest, qz, qg, s)
    b, rest = cut(rest, poly(fz), "side", s, .45); add("Body", "Black", b)
    for c in (FW, RW):
        _, rest = cut(rest, Point(c).buffer(165, 24).union(Polygon([(c[0] - 165, c[1]), (c[0] + 165, c[1]), (c[0] + 156, 900), (c[0] - 156, 900)])), "side", s)
        _, rest = cut(rest, Polygon([(c[0] - 162, s * 150), (c[0] + 162, s * 150), (c[0] + 162, s * 500), (c[0] - 162, s * 500)]), "top", 1, .8)

# --- lamps --------------------------------------------------------------------------------------
C.rest = rest
fore = lambda p: p[:, 0] < 420
for o in ([(246, 496), (262, 460), (400, 444), (575, 440), (590, 446), (530, 484), (380, 497)], [(250, 542), (268, 516), (400, 505), (522, 506), (530, 520), (420, 534)]):
    a = C.lamp(curve(o, 6, (0, 1, 3, 4) if len(o) == 7 else (0, 1, 3, 4)), C.nose, fore); add("Body", "Lens", a); add("Body", "Housing", a.grow(-18))
    glow, _ = cut(a, poly(curve(o, 6, (0, 1, 3, 4))).buffer(-9), C.nose, fore)
    for x in (300, 345, 390, 435):
        cell, _ = cut(glow, Polygon([(x, 380), (x + 34, 380), (x + 22, 600), (x - 12, 600)]), C.nose, fore); add("Body", "Lamp" if x < 400 else "Chrome", cell.grow(-9))
aft = lambda p: p[:, 0] > 1600
hatch = Polygon([(-277, 0), (277, 0), (277, 900), (-277, 900)])
a = C.lamp(curve([(292, 424), (302, 370), (340, 334), (392, 318), (396, 380), (404, 424)], 6, (0, 3, 5)), C.tail, aft); add("Body", "Lens", a); add("Body", "Chrome", a.grow(-8))
a = C.lamp(curve([(168, 478), (215, 442), (300, 433), (405, 427), (468, 494), (300, 503), (212, 498)], 6, (0, 3, 4)), C.tail, aft)
low, a = cut(a, LineString([(100, 474), (600, 466)]).buffer(2.5), C.tail)
for m, node in zip(cut(a, hatch, "front", 1), ("Tailgate", "Body")):
    amber, m = cut(m, Polygon([(300, 480), (420, 480), (430, 492), (300, 494)]), C.tail)
    add(node, "Red", m.grow(3), rim(m.grow(3), 14)); add(node, "Amber", amber.grow(3))
for m, node in zip(cut(low, hatch, "front", 1), ("Tailgate", "Body")):
    add(node, "Black", m)
rest = C.rest

# --- front ----------------------------------------------------------------------------------------
fv = lambda pts: sym([(x - 462, y) for x, y in pts])
grille = poly(fv([(462, 520), (520, 512), (600, 506), (692, 526), (690, 545), (636, 642), (462, 642)]))
a, rest = cut(rest, grille, "front", -1); add("Body", "Dark", a.grow(-30)); add("Body", "Black", rim(a, 30))
for v in (538, 558, 578, 598, 618, 636):
    x = LineString([(-500, v), (500, v)]).intersection(grille.buffer(-3)).bounds
    C.strip("Body", "Black", "front", [(x[0], v - 8), (x[0] * .5, v), (0, v + 3), (x[2] * .5, v), (x[2], v - 8)], 5.5, -8, .8)
add("Body", "Chrome", panel(curve(fv([(462, 468), (560, 466), (666, 456), (658, 494), (560, 500), (515, 512), (462, 526)]), 7), C.on("front", 4), 14, 8, 6, 14, plane="front", both=False))
for s in (1, -1):
    C.strip("Body", "Chrome", "front", [(s * 230, 530), (s * 232, 548), (s * 200, 602), (s * 172, 654)], 5, 1, .8)
slot = poly(fv([(462, 688), (640, 688), (726, 684), (768, 640), (806, 596), (812, 640), (814, 734), (740, 722), (640, 712), (462, 722)]))
a, rest = cut(rest, slot, "front", -1); add("Body", "Black", a.grow(-16), rim(a, 16))
C.strip("Body", "Black", "front", [(-250, 703), (0, 705), (250, 703)], 5, -8)
for w in (300, -300):
    u = sk.front(np.array([[w, 686]]))[0] + 12
    add("Body", "Chrome", lathe([(0, 23), (7, 23), (7, 18)], (u, 686, w), (-1, 0, 0), 28)); add("Body", "Lamp", lathe([(2, 18), (6, 10), (7, 0)], (u, 686, w), (-1, 0, 0), 28))
u = sk.front(np.array([[0., 690.]]))[0]
add("Body", "Plate", mapped(plate(Polygon([(-104, 654), (104, 654), (104, 724), (-104, 724)]), u + 4, u - 9, "front"), "front", (-104, 654, 104, 724))); add("Body", "Black", box((u + 3, 689, 0), (14, 80, 218), 4))
add("Body", "Dark", solid(curve([(110, 770), (190, 772), (188, 800), (140, 798)], 8, (0, 1, 2, 3)), 230, 14))

# --- windscreen and tailgate --------------------------------------------------------------------------
rest = C.pane("Body", rest, curve(sym([(0, 168), (150, 169), (238, 174), (266, 240), (292, 330), (284, 350), (160, 352), (0, 352)]), 8), lambda p: p[:, [2, 1]], lambda p: (p[:, 0] > 478 + 215 * (np.abs(p[:, 2]) / 372) ** 3) & (p[:, 0] < 900), 11)
gate = poly(curve(sym([(0, 172), (150, 173), (252, 186), (284, 270), (296, 345), (280, 372), (277, 500), (276, 630), (258, 666), (0, 672)]), 8, (4, 5, 13, 14)))
B.node("Tailgate", (1652, 152, 0), "Body", extras=dict(openAngle=1.3))
whole, rest = cut(rest, gate, lambda p: p[:, [2, 1]], lambda p: p[:, 0] > 1400)
g, _ = cut(whole, gate.buffer(-2.4), "front", 1)
g = C.pane("Tailgate", g, curve(sym([(0, 180), (150, 181), (244, 194), (278, 290), (280, 346), (266, 360), (0, 362)]), 8), "front", 1, 14)
C.sheet("Tailgate", g, lining="Light", deep=18)
add("Tailgate", "Chrome", panel(curve(sym([(0, 448), (110, 448), (228, 468), (110, 478), (0, 479)]), 7, (2, 6)), lambda q: sk.back(q) + 9, 14, 10, 9, 14, plane="front", both=False).move((0, 0, 0)))
add("Tailgate", "Plate", mapped(plate(Polygon([(-102, 494), (102, 494), (102, 560), (-102, 560)]), sk.back(np.array([[0., 527.]]))[0] - 4, sk.back(np.array([[0., 527.]]))[0] + 9, "front"), "front", (102, 494, -102, 560)))
rest = C.seams(rest, "Body", lambda p: p[:, [0, 2]], lambda p: p[:, 1] < 440, *[line([(150, s * 270), (300, s * 300), (420, s * 306), (480, s * 296)], 8) for s in (1, -1)], *[line([(760, s * 246), (1000, s * 238), (1300, s * 236), (1640, s * 230)], 10) for s in (1, -1)])
for s in (1, -1):
    rest = C.seams(rest, "Body", "side", s, line([(206, 484), (232, 540), (268, 586)], 8), line([(1700, 498), (1652, 556), (1594, 620)], 8), [(560, 726), (560, 784)], width=2.6)
    a, rest = cut(rest, Polygon([(s * 252, 712), (s * 336, 706), (s * 326, 722), (s * 250, 727)]), "front", 1); add("Body", "Red", a.grow(1))
C.sheet("Body", rest, lining="Light", deep=18)
sp = curve([(1600, 0), (1604, 150), (1614, 238), (1660, 246), (1692, 210), (1702, 110), (1704, 0), (1702, -110), (1692, -210), (1660, -246), (1614, -238), (1604, -150)], 8)
add("Tailgate", "Paint", panel(sp, lambda q: 126 + (q[:, 0] - 1604) * .10 + 14 * (q[:, 1] / 250) ** 2, 26, 12, 9, plane="top", both=False)); add("Tailgate", "Red", box((1700, 148, 0), (10, 13, 130), 4))
C.strip("Tailgate", "Black", "back", [(56, 384), (36, 350), (-20, 340), (-165, 338)], [9, 9, 6, 4], 12, .8)
C.strip("Body", "Black", "front", [(-30, 350), (60, 342), (190, 334)], [6, 5, 3], 7); C.strip("Body", "Black", "front", [(-90, 350), (-160, 346), (-250, 340)], [6, 5, 3], 7)
for w in (-150, -50, 50, 150):
    C.strip("Body", "Paint", "top", [(1010, w), (1300, w), (1570, w)], [2, 9, 9, 9, 9, 2], -4, .8)
add("Body", "Paint", solid(curve([(1488, 130), (1525, 108), (1566, 98), (1562, 132)], 6, (0, 2, 3)), 11, 10, 8))
C.mirrors([(337, 356), (342, 312), (362, 298), (400, 302), (430, 330), (426, 354), (400, 366), (360, 369)], 566, [(590, 362, 356), (594, 378, 332), (594, 384, 305)])
add("Body", "Amber", panel(LineString([(450, 498), (470, 497)]).buffer(6), lambda q: sk.side(q) + 4, 6, 4, 3))
add("Body", "Dark", *[box((u, v, s * 330), (8, 90, 92), 3).turn((0, 0, 1), -.12, (u, v, 0)) for u, v in ((506, 760), (1645, 742)) for s in (1, -1)])

# --- underneath and inside ------------------------------------------------------------------------------
add("Body", "Dark", box((900, 776, 0), (840, 16, 680)), box((300, 700, 0), (420, 170, 360)), box((1600, 740, 0), (380, 60, 330)), rod((RW[0], 752, -320), (RW[0], 752, 320), 15), rod((FW[0], 752, -320), (FW[0], 752, 320), 13))
add("Body", "Trim", box((900, 760, 0), (800, 20, 680)), box((530, 580, 0), (20, 340, 640)), box((1540, 640, 0), (500, 20, 400)), box((1300, 700, 0), (16, 130, 420)), box((900, 738, 0), (500, 40, 80), 14))
grips = C.cockpit(-34, -10, "Light", 306)
C.seat(925, 600, 165, 96, tall=235); C.seat(1265, 588, 0, 280, .24, 215, both=False, head=False); C.seat(1590, 566, 0, 190, .20, 195, both=False, long=180, head=False)
for u, v, w in ((1322, 316, 170), (1322, 316, -170), (1640, 318, 100), (1640, 318, -100)):
    add("Body", "Seat", solid(curve([(u - 18, v + 26), (u - 14, v - 32), (u + 4, v - 40), (u + 20, v - 26), (u + 16, v + 30)], 6), 50, 20, 11).move((0, 0, w)))
add("Body", "Black", box((720, 206, 0), (12, 32, 100), 6), rod((718, 194, 0), (732, 176, 0), 5))
C.make_wheels(312, 100, [([(k * 45 - 90, .22), (k * 45 - 84, .55), (k * 45 - 68, .93)], .085, .10) for k in range(8)], 162)
C.save(sys.argv[1], dict(kind="car", seat=(925, 590, -165), passengers=[(925, 590, 165), (1265, 580, 165), (1265, 580, -165), (1590, 558, 95), (1590, 558, -95)], grips=grips, lights=[(100, 475, 270), (100, 475, -270)]))
