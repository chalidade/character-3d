"""A small five-door hatchback. Pixels of the left view, enlarged three times."""
import sys
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shape import box, curve, cut, lathe, line, mapped, panel, plate, poly, rim, solid, tube, turned
from car import Car, Skin, sym
from wheels import rod

FW, RW, R = (400, 742), (1553, 742), 143
X = 462                                                         # middle of the front view, 1380 of the rear one
side = line([(1610, 168), (1690, 262), (1762, 356), (1786, 410), (1796, 500), (1815, 552), (1816, 650), (1806, 735), (1780, 772)], 8)
hull = np.vstack([line([(62, 745), (52, 690), (52, 628), (74, 590), (80, 530), (90, 492), (140, 448), (220, 412), (320, 390), (400, 380), (474, 376)], 8)[:-1],
                  line([(474, 376), (600, 291), (720, 226), (815, 180), (900, 153), (1000, 138), (1130, 131), (1300, 137), (1450, 148), (1610, 168)], 8)[:-1], side, [(1700, 792), (580, 797), (200, 792), (84, 782)]])
wide = [(u, v, w) for u, d in ((60, -40), (300, -4), (560, 0), (1000, 2), (1400, 0), (1600, -4), (1810, -26)) for v, w in ((800, 372), (740, 388), (640, 393), (540, 392), (470, 384), (415, 364)) for w in (w + d,)]
wide += [(u, v, w + d) for u, d in ((450, 0), (700, 0), (1100, 2), (1450, -10), (1700, -30)) for v, w in ((380, 345), (300, 306), (190, 249), (130, 212))]
sk = Skin(hull, wide, (225, 105, 372, 3.0), (15, 250), lambda p: np.interp(p[:, 1], [150, 380, 520, 700, 760], [34, 40, 44, 34, 24]),
          folds=[(line([(430, 560), (760, 505), (1200, 445), (1560, 400), (1650, 392)]), 11, 48), (line([(640, 736), (1000, 700), (1300, 660), (1380, 610)]), 10, 45),
                 *[(LineString([(c[0] + 178 * np.cos(a), c[1] + 178 * np.sin(a)) for a in np.linspace(np.pi, 2 * np.pi, 30)]), 7, 34) for c in (FW, RW)]])
C = Car(.00213, 976, 885, (.80, .455, .005), sk, (FW, RW), R)
B, add = C.B, C.B.add

# --- doors ---------------------------------------------------------------------
fd = np.vstack([line([(600, 432), (690, 305), (770, 250), (880, 200), (1000, 180), (1122, 173)], 9)[:-1], line([(1122, 173), (1098, 380), (1088, 560), (1090, 744)], 9)[:-1], line([(1090, 744), (660, 748), (622, 738), (600, 680), (586, 560), (588, 470), (600, 432)], 9)[:-1]])
rd = np.vstack([line([(1127, 173), (1290, 174), (1400, 194), (1490, 238), (1554, 288), (1552, 380), (1528, 480), (1488, 545), (1420, 604), (1385, 680), (1352, 728), (1306, 743)], 9)[:-1], line([(1306, 743), (1094, 744)], 9)[:-1], line([(1094, 744), (1092, 560), (1103, 380), (1127, 173)], 9)[:-1]])
sail = [(512, 441), (600, 379), (688, 307), (703, 419), (600, 432)]
fg = curve([(696, 320), (770, 268), (880, 214), (1000, 192), (1094, 185), (1063, 380), (900, 398), (708, 417)], 8, (0, 4, 5, 7))
rg = curve([(1151, 185), (1300, 188), (1395, 206), (1468, 240), (1464, 326), (1390, 347), (1139, 370)], 8, (0, 3, 4, 6))
rq = [(1476, 243), (1545, 279), (1474, 322)]
rest = C.rest
for s, e in ((1, "L"), (-1, "R")):
    for n, o, hinge in (("DoorF" + e, fd, (600, 520)), ("DoorR" + e, rd, (1100, 520))):
        B.node(n, (*hinge, s * (sk.side(np.array([hinge]))[0] - 14)), "Body", extras=dict(openAngle=round(-s * 1.1, 2)))
        whole, rest = cut(rest, poly(o), "side", s)
        door, gap = cut(whole, poly(o).buffer(-2.2), "side", s)
        if n[4] == "F":
            door = C.pane(n, door, fg, "side", s); b, door = cut(door, poly(sail), "side", s); add(n, "Black", b.grow(1)); C.sheet(n, b, "Black")
        else:
            door = C.pane(n, door, rg, "side", s); b, door = cut(door, poly(rq), "side", s); add(n, "Black", b)
        door = C.handle(n, door, (1007, 486) if n[4] == "F" else (1445, 439), s)
        C.sheet(n, door, deep=22)
    b, rest = cut(rest, poly(sail), "side", s, .45); add("Body", "Black", b.grow(1))
    for c in (FW, RW):
        _, rest = cut(rest, Point(c).buffer(171, 24).union(Polygon([(c[0] - 171, c[1]), (c[0] + 171, c[1]), (c[0] + 160, 900), (c[0] - 160, 900)])), "side", s)
        _, rest = cut(rest, Polygon([(c[0] - 168, s * 150), (c[0] + 168, s * 150), (c[0] + 168, s * 500), (c[0] - 168, s * 500)]), "top", 1, .8)

# --- lamps ----------------------------------------------------------------------
C.rest = rest
a = C.lamp(curve([(268, 512), (330, 486), (430, 460), (520, 450), (590, 456), (606, 466), (560, 504), (500, 534), (400, 560), (300, 574), (282, 560)], 6, (0, 5, 10)), C.nose, lambda p: p[:, 0] < 500)
add("Body", "Lens", a); add("Body", "Housing", a.grow(-20))
a = C.lamp(curve([(252, 398), (330, 392), (420, 385), (480, 392), (508, 404), (480, 430), (420, 474), (350, 508), (262, 516)], 6, (0, 4, 8)), C.tail, lambda p: p[:, 0] > 1600)
clear, a = cut(a, Polygon([(272, 420), (345, 420), (352, 470), (280, 468)]), C.tail)
add("Body", "Red", a.grow(3), rim(a.grow(3), 14)); add("Body", "Lamp", clear.grow(2)); rest = C.rest
for w, v, r in ((300, 520, 27), (248, 536, 24)):
    u = sk.front(np.array([[w, v]]))[0]
    for s in (1, -1):
        add("Body", "Chrome", lathe([(2, r), (-3, r), (10, r * .72)], (u + 6, v, s * w), (-1, 0, 0), 24)); add("Body", "Lamp", lathe([(-2, r * .8), (4, r * .55), (6, 0)], (u + 6, v, s * w), (-1, 0, 0), 24))

# --- front ------------------------------------------------------------------------
fv = lambda pts: sym([(x - X, y) for x, y in pts])
grille = poly(fv([(462, 512), (560, 512), (640, 506), (672, 512), (690, 575), (660, 602), (600, 612), (462, 614)]))
low = poly(fv([(462, 702), (590, 702), (644, 700), (672, 768), (462, 772)]))
fogs = [(648, 712), (672, 682), (770, 672), (792, 680), (798, 738), (786, 750), (712, 752)]
for o, deep in ((grille, 30), (low, 30)):
    a, rest = cut(rest, o, "front", -1); add("Body", "Dark", a.grow(-deep)); add("Body", "Black", rim(a, deep))
    for v in range(int(o.bounds[1]) + 14, int(o.bounds[3]), 17):
        g = LineString([(-500, v), (500, v)]).intersection(o.buffer(-4))
        if g.length > 40:
            x = g.bounds; C.strip("Body", "Black", "front", [(x[0], v), (0, v), (x[2], v)], 4.5, -12, .6)
    for w in np.arange(-240, 241, 24):
        g = LineString([(w, 0), (w, 900)]).intersection(o.buffer(-4))
        if g.length > 10:
            x = g.bounds; C.strip("Body", "Black", "front", [(w, x[1]), (w, x[3])], 3, -14)
bar = fv([(462, 533), (520, 533), (600, 527), (652, 519), (688, 513), (694, 520), (668, 537), (636, 545), (580, 553), (462, 556)])
add("Body", "Chrome", panel(curve(bar, 7), C.on("front", 5), 14, 6, 4, 12, plane="front", both=False))
for s in (1, -1):
    o = curve([((x - X) * s, y) for x, y in fogs], 6)
    a, rest = cut(rest, poly(o), "front", -1); add("Body", "Black", a.grow(-16), rim(a, 16))
    w, v = s * 292, 714; u = sk.front(np.array([[w, v]]))[0] + 14
    add("Body", "Chrome", lathe([(0, 27), (6, 27), (6, 21)], (u, v, w), (-1, 0, 0), 28)); add("Body", "Lamp", lathe([(2, 21), (5, 12), (6, 0)], (u, v, w), (-1, 0, 0), 28))
pl = Polygon([(-120, 645), (120, 645), (120, 718), (-120, 718)])
u = sk.front(np.array([[0., 680.]]))[0]
m = plate(pl, u + 6, u - 7, "front"); m = mapped(m, "front", (-120, 645, 120, 718)); add("Body", "Plate", m); add("Body", "Black", box((u + 4, 681, 0), (14, 82, 250), 4))
add("Body", "Dark", solid(curve([(96, 778), (215, 778), (212, 818), (140, 816)], 8, (0, 1, 2, 3)), 270, 20))

# --- windscreen, tailgate -------------------------------------------------------------
rest = C.pane("Body", rest, curve(sym([(0, 172), (120, 174), (226, 184), (262, 250), (310, 366), (306, 376), (160, 374), (0, 372)]), 8), lambda p: p[:, [2, 1]], lambda p: (p[:, 0] > 450) & (p[:, 0] < 900), 13)
gate = poly(curve(sym([(0, 196), (150, 200), (250, 212), (292, 300), (270, 352), (258, 400), (232, 520), (196, 560), (0, 563)]), 8))
B.node("Tailgate", (1612, 176, 0), "Body", extras=dict(openAngle=1.25))
whole, rest = cut(rest, gate, lambda p: p[:, [2, 1]], lambda p: p[:, 0] > 1400)
g, _ = cut(whole, gate.buffer(-2.4), "front", 1)
g = C.pane("Tailgate", g, curve(sym([(0, 206), (140, 208), (238, 220), (278, 306), (268, 346), (150, 366), (0, 370)]), 8), "front", 1, 12)
rear = lambda x: x - 1380
C.sheet("Tailgate", g, deep=18)
o = [(rear(1262), 616), (rear(1498), 616), (rear(1498), 692), (rear(1262), 692)]
u = sk.back(np.array([[0., 654.]]))[0]
hold = poly(curve(sym([(0, 606), (130, 606), (182, 682), (0, 700)]), 8, (1, 2, 4, 5))); a, rest = cut(rest, hold, "front", 1); add("Body", "Paint", a.grow(-9), rim(a, 9))
add("Body", "Plate", mapped(plate(Polygon(o), u - 6, u + 8, "front"), "front", (118, 616, -118, 692)).move((0, 0, 0)))
add("Tailgate", "Black", panel(curve(sym([(0, 566), (40, 566), (30, 578), (0, 578)]), 5), lambda q: sk.back(q) + 2, 6, 2, 2, plane="front", both=False))
rest = C.seams(rest, "Body", lambda p: p[:, [0, 2]], lambda p: p[:, 1] < 455, *[line([(175, s * 258), (300, s * 300), (420, s * 308), (505, s * 300)], 8) for s in (1, -1)], *[line([(830, s * 246), (1000, s * 236), (1300, s * 218), (1585, s * 196)], 10) for s in (1, -1)])
for s in (1, -1):
    rest = C.seams(rest, "Body", "side", s, line([(236, 506), (290, 552), (322, 580)], 8), line([(1724, 484), (1690, 530), (1646, 582)], 8), [(650, 752), (650, 794)], np.vstack([curve([(1572, 455), (1610, 417), (1648, 455), (1610, 493)], 6), [(1572, 455)]]), width=2.6)
C.sheet("Body", rest, deep=18)
sp = curve([(1585, 0), (1588, 120), (1600, 208), (1634, 224), (1656, 190), (1668, 100), (1670, 0), (1668, -100), (1656, -190), (1634, -224), (1600, -208), (1588, -120)], 8)
add("Tailgate", "Paint", panel(sp, lambda q: 163 + (q[:, 0] - 1590) * .13 + 20 * (q[:, 1] / 250) ** 2, 26, 12, 9, plane="top", both=False))
add("Tailgate", "Red", box((1665, 186, 0), (10, 15, 190), 4))
C.strip("Tailgate", "Black", "back", [(20, 392), (0, 356), (-60, 344), (-155, 342)], [9, 9, 6, 4], 12, .8)
C.strip("Body", "Black", "front", [(-30, 372), (60, 364), (165, 352)], [6, 5, 3], 7); C.strip("Body", "Black", "front", [(150, 372), (230, 372), (296, 366)], [6, 5, 3], 7)
add("Body", "Black", rod((1488, 146, 0), (1534, 74, 0), 3.5, 8), solid(curve([(1462, 154), (1480, 134), (1505, 136), (1508, 156)], 5), 12, 8, 8))

# --- mirrors ---------------------------------------------------------------------------------
C.mirrors([(352, 385), (356, 345), (380, 333), (415, 336), (437, 355), (436, 380), (415, 397), (370, 399)], 640, [(664, 392, 372), (668, 410, 345), (668, 414, 320)])
add("Body", "Amber", panel(LineString([(538, 564), (556, 563)]).buffer(8), lambda q: sk.side(q) + 4, 6, 4, 3))

# --- underneath and inside -------------------------------------------------------------------
add("Body", "Dark", box((980, 782, 0), (840, 16, 700)), box((360, 700, 0), (420, 180, 370)), box((1600, 730, 0), (330, 90, 330)), rod((RW[0], 742, -330), (RW[0], 742, 330), 13), rod((FW[0], 742, -330), (FW[0], 742, 330), 13))
add("Body", "Trim", box((980, 762, 0), (900, 20, 690)), box((560, 600, 0), (20, 330, 660)), box((1530, 610, 0), (300, 20, 560)), box((980, 742, 0), (560, 50, 80), 14))
grips = C.cockpit()
C.seat(985, 610, 172, 98); C.seat(1420, 600, 0, 285, .30, 225, both=False, long=195, head=False)
for w in (170, -170):
    add("Body", "Seat", solid(curve([(1478, 350), (1486, 290), (1508, 284), (1524, 300), (1516, 356)], 6), 52, 14, 16).move((0, 0, w)))
add("Body", "Black", box((790, 214, 0), (12, 34, 104), 6), rod((788, 200, 0), (800, 168, 0), 5))


C.make_wheels(322, 104, [([(k * 40 - 90 + d * .55, .24), (k * 40 - 90 + d, .92)], .062, .075) for k in range(9) for d in (6.5, -6.5)], 168)
C.save(sys.argv[1], dict(kind="car", seat=(985, 600, -172), passengers=[(985, 600, 172), (1420, 592, 172), (1420, 592, -172)], grips=grips, lights=[(110, 530, 270), (110, 530, -270)]))
