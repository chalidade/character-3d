"""Becak, the Indonesian cycle rickshaw: the whole passenger cabin turns to steer. Pixels of the left view, enlarged three times."""
import sys
import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon
from paint import batik, wood
from shape import Build, Mesh, box, curve, cut, lathe, line, loft, mapped, panel, plate, solid, tube, turned, unit
from wheels import bolt, rim_ring, rod, spring, tyre

B = Build(.00128, (960, 1425))
M = B.material
M("Wood", rough=.42, coat=.35, image=wood())
M("Batik", rough=.55, coat=.25, image=batik())
M("Edge", (.17, .052, .022), .45, coat=.35)
M("Steel", (.50, .51, .50), .34, .85)
M("Frame", (.105, .105, .080), .45, .35, coat=.4)
M("Canvas", (.115, .078, .062), .88, double=True)
M("Leather", (.075, .040, .030), .50, coat=.15)
M("Rubber", (.018, .018, .020), .92)
M("Brass", (.62, .43, .20), .35, .9)
M("Chain", (.16, .16, .16), .45, .8)
M("Dark", (.02, .02, .02), .7)
M("Reflector", (.62, .02, .02), .2, glow=(.15, 0, 0), coat=1)

FW, RW, CR = (541, 1155), (1502, 1148), (1104, 1165)
B.node("Body")
B.node("Steer", (880, 1175, 0), "Body")
B.node("WheelFrontL", (*FW, 340), "Steer"); B.node("WheelFrontR", (*FW, -340), "Steer")
B.node("WheelRear", (*RW, 0), "Body"); B.node("Crank", (*CR, 0), "Body")
add = B.add
two = lambda m: m.both()

for node, c, r in (("WheelFrontL", (*FW, 340), 269), ("WheelFrontR", (*FW, -340), 269), ("WheelRear", (*RW, 0), 276)):
    c = np.array(c, float)
    add(node, "Rubber", tyre(c, r, 46, r * .885, seg=90)); add(node, "Steel", rim_ring(c, r * .895, 34, 14))
    add(node, "Brass" if c[2] else "Steel", lathe([(-44, 0), (-44, 26), (-38, 40), (-32, 40), (-28, 22), (28, 22), (32, 40), (38, 40), (44, 26), (44, 0)], c, seg=28))
    for i in range(36):
        a = 2 * np.pi * i / 36; s = 1 if i % 2 else -1; b = a + (.9 if (i // 2) % 2 else -.9)
        add(node, "Steel", tube([c + [36 * np.cos(b), 36 * np.sin(b), s * 34], c + [(r * .875) * np.cos(a), (r * .875) * np.sin(a), s * 2]], 1.9, 5, cap=False))

# --- cabin ----------------------------------------------------------------------
W0, W1 = 252, 272
side = curve([(95, 1108), (165, 1040), (250, 905), (340, 790), (440, 738), (570, 735), (720, 780), (884, 812), (845, 1075), (478, 1075), (452, 1172), (424, 1196), (212, 1192)], 8, (0, 7, 8, 9, 11, 12))
m = plate(side, W0, W1); add("Steer", "Wood", two(mapped(m, "side", (90, 730, 890, 1200))))
add("Steer", "Edge", two(tube([(u, v, 262) for u, v in line([(95, 1108), (165, 1040), (250, 905), (340, 790), (440, 738), (570, 735), (720, 780), (884, 812)], 14)], 13, 8, .7)))
board = lambda a, b, w, t: (lambda d, L: box((0, 0, 0), (L, t, 2 * w)).turn((0, 0, 1), np.arctan2(d[1], d[0])).move((*(np.add(a, b) / 2), 0)))(np.subtract(b, a), np.hypot(*np.subtract(b, a)))
planks = lambda m: Mesh(m.p, m.t, m.n, np.stack([(m.p[:, 2] + 300) / 600, 1 - ((m.p[:, 0] + m.p[:, 1]) % 1400) / 1400], 1).clip(.002, .998))
for a, b, t in (((100, 1112), (214, 1188), 16), ((210, 1188), (560, 1188), 14), ((560, 940), (560, 1190), 16), ((560, 938), (860, 938), 14), ((862, 960), (945, 640), 18)):
    add("Steer", "Wood", planks(board(a, b, W0 + 2, t)))
add("Steer", "Edge", box((549, 962, 0), (14, 34, 2 * W0)), box((548, 1012, 0), (10, 10, 386)), box((548, 1108, 0), (10, 10, 386)), *[box((548, 1060, s * 193), (10, 106, 10)) for s in (1, -1)])
add("Steer", "Edge", two(tube([(868, 985, 262), (905, 830, 262), (935, 700, 262), (958, 645, 262), (1010, 607, 262)], [15, 15, 15, 15, 17], 10, 1.2)), board((938, 652), (950, 628), W0, 22))
add("Steer", "Leather", box((700, 898, 0), (300, 70, 492), 26), box((0, 0, 0), (56, 262, 480), 24).turn((0, 0, 1), .26).move((872, 752, 0)))
add("Steer", "Edge", box((905, 1018, -60), (78, 14, 14)))

# rails and scrolls
rails = [([(60, 1095), (128, 935), (225, 785), (318, 692), (400, 655), (480, 642), (552, 655), (572, 678)], 10), ([(92, 1092), (150, 960), (245, 805), (345, 712), (430, 680), (520, 682), (580, 700)], 7),
         ([(118, 1088), (176, 980), (262, 838), (356, 738), (440, 708), (540, 712), (690, 752), (885, 806)], 10), ([(560, 665), (600, 645), (660, 634), (760, 660), (860, 688), (912, 692)], 9), ([(650, 690), (760, 712), (880, 742)], 6), ([(650, 712), (760, 740), (880, 762)], 6)]
for p, r in rails:
    add("Steer", "Steel", two(tube([(u, v, 300) for u, v in p], r, 9, step=16)))
for u, v, r in ((330, 718, 28), (183, 922, 28), (770, 722, 26)):
    a = np.linspace(0, 2 * np.pi, 25); add("Steer", "Steel", two(tube(np.stack([u + r * np.cos(a), v + r * np.sin(a), 0 * a + 300], 1), 7, 8, smooth_=False)))
add("Steer", "Steel", two(lathe([(-10, 0), (-10, 42), (0, 44), (9, 40), (7, 30), (4, 26), (8, 12), (12, 8), (12, 0)], (615, 692, 300), seg=32)))
add("Steer", "Steel", tube([(66, 1094, -300), (62, 1094, 0), (66, 1094, 300)], 13, 10), *[rod((60, 1094, s * 300), (112, 1106, s * 262), 9) for s in (1, -1)], bolt((50, 1094, 0), 12, (-1, 0, 0)))
for u, v in ((400, 700), (700, 770), (880, 800)):
    add("Steer", "Steel", two(rod((u, v, 262), (u, v - 6, 300), 7)))
W = 318
for p, r in (([(422, 790), (404, 655), (440, 402)], 8), ([(400, 372), (440, 402), (545, 468), (630, 506), (735, 445), (965, 262)], 9), ([(630, 506), (600, 580), (566, 662)], 9), ([(782, 672), (735, 445)], 8), ([(660, 345), (757, 420)], 8), ([(990, 610), (945, 400)], 8)):
    add("Steer", "Steel", two(tube([(u, v, W - (18 if v > 600 else 0)) for u, v in p], r, 9, smooth_=False)))
add("Steer", "Steel", two(tube([(u, v, W + 4) for u, v in ((568, 655), (545, 590), (552, 500), (575, 455), (600, 478), (580, 505), (556, 486))], [12, 10, 9, 9, 8, 7, 5], 9)))
for u, v in ((440, 402), (630, 506), (735, 445), (757, 420)):
    add("Steer", "Steel", two(rod((u, v, W - 16), (u, v, W + 18), 14)))

# canopy: an arch swept over three hoops, sagging in between
hoops = np.array([[230, 206, 400, 376], [300, 192, 440, 362], [480, 150, 550, 348], [662, 96, 662, 340], [800, 176, 800, 372], [962, 250, 962, 392]], float)
fi = np.linspace(0, np.pi, 41); e = 2 / 3.6
wid, hei = np.sign(np.cos(fi)) * np.abs(np.cos(fi)) ** e, np.sin(fi) ** e
rows = []
for s in np.linspace(0, 5, 41):
    k = min(int(s), 4); h = hoops[k] + (hoops[k + 1] - hoops[k]) * (s - k)
    sag = 7 * np.sin(np.pi * (s % 1)) if s % 1 else 0
    wave = 3.0 * np.sin(5 * fi + s * 2.1) * np.sin(np.pi * min(s, 5 - s) / 5)
    top, bot = np.array([h[0], h[1] + sag]), h[2:]
    ww = 342 - sag * .8
    rows.append([[*(bot + (top - bot) * b), a * (ww + wave[i])] for i, (a, b) in enumerate(zip(wid, hei))])
add("Steer", "Canvas", loft(rows, 5))
for s, r in ((0, 8), (40, 8), (24, 6)):
    add("Steer", "Canvas", tube(np.array(rows[s]) + ([0, 0, 0] if s != 24 else [0, -2, 0]), r, 8, smooth_=False))
add("Steer", "Canvas", tube([(958, 300 + 62 * abs(w / 330) ** 6, w) for w in np.linspace(-318, 318, 25)], 34, 12, .8), loft([[(963, 252, w), (968, 300, w)] for w in np.linspace(-300, 300, 9)], 4))
add("Steer", "Leather", *[box((960, 300, s * 160), (76, 74, 16), 6) for s in (1, -1)])
# driver's bar
bar = [(938, 745, 268), (955, 660, 268), (972, 572, 262), (978, 545, 236), (978, 542, 0)]
add("Steer", "Steel", tube(bar + [(u, v, -w) for u, v, w in bar[-2::-1]], 12, 12))
for s in (1, -1):
    add("Steer", "Steel", tube([(976, 552, s * 240), (1000, 552, s * 268), (1036, 560, s * 285)], 11, 10)); add("Steer", "Leather", rod((1022, 557, s * 280), (1104, 574, s * 304), 17))
# mudguards
guard = curve([(230, 1048), (240, 990), (300, 890), (400, 810), (530, 780), (660, 800), (780, 890), (850, 985), (878, 1050), (868, 1060), (730, 1058), (650, 1052), (600, 1024), (541, 1014), (490, 1026), (430, 1054), (250, 1060)], 8, (0, 8, 9, 16))
add("Steer", "Batik", two(mapped(panel(guard, 408, 40, 80, 78, p=2.2), "side", (225, 775, 882, 1064))))
for s in (1, -1):                                                # stub axles outside the box, joined under the floor
    add("Steer", "Frame", rod((*FW, s * 270), (*FW, s * 390), 15), box((541, 1140, s * 282), (54, 130, 22), 6), tube([(541, 1212, s * 282), (700, 1212, s * 220), (900, 1212, 0)], 14, 10), tube([(620, 1140, s * 262), (760, 1140, s * 150), (880, 1140, 0)], 14, 10))
add("Steer", "Frame", rod((541, 1212, -290), (541, 1212, 290), 13))
add("Steer", "Frame", rod((880, 1110, 0), (880, 1240, 0), 24))

# --- the cycle behind ---------------------------------------------------------------
add("Body", "Frame", tube([(880, 1140, 0), (960, 1128, 0), (1030, 1060, 0), (1130, 850, 0), (1190, 780, 0), (1250, 765, 0)], 16, 12), rod((880, 1220, 0), (1070, 1218, 0), 15), tube([(1070, 1218, 0), (1104, 1165, 0)], 15, 10), rod((880, 1150, 0), (1104, 1160, 0), 14),
    rod((1104, 1165, 0), (1268, 706, 0), 17), rod((1104, 1165, -44), (1104, 1165, 44), 28), rod((1240, 762, 0), (1264, 690, 0), 21), box((900, 1180, 0), (22, 84, 20), 4))
for s in (1, -1):
    add("Body", "Frame", tube([(1252, 768, s * 14), (1330, 900, s * 34), (1502, 1148, s * 52)], [13, 12, 9], 10), tube([(1110, 1165, s * 20), (1230, 1158, s * 34), (1502, 1148, s * 52)], [14, 12, 9], 10))
    add("Body", "Steel", rod((1502, 1148, s * 50), (1502, 1148, s * 68), 15), tube([(1505, 1115, s * 52), (1640, 1050, s * 44), (1758, 990, s * 26)], 5, 7))
    add("Body", "Dark", box((1372, 900, s * 36), (24, 96, 20), 5).turn((0, 0, 1), -.55, (1372, 900, 0)))
add("Body", "Steel", rod((1502, 1148, -60), (1502, 1148, 60), 8), rod((1264, 720, 0), (1276, 680, 0), 13))
arc = []
for a in np.linspace(np.radians(172), np.radians(372), 48):
    u = np.array([np.cos(a), np.sin(a)])
    arc.append([[*(np.array(RW) + u * (302 - 13 * abs(q) ** 2.5)), q * 33] for q in np.linspace(-1, 1, 9)])
add("Body", "Frame", loft(arc, 4) if (loft(arc).n[:, :2] * (np.array(arc).reshape(-1, 3)[:, :2] - RW)).sum() > 0 else turned(loft(arc)) + loft(np.array(arc)))
add("Body", "Reflector", box((1772, 970, 0), (18, 54, 30), 7).turn((0, 0, 1), -.12, (1772, 970, 0)))
seat = panel(curve([(1148, 0), (1160, 20), (1240, 30), (1310, 66), (1360, 70), (1378, 40), (1380, 0), (1378, -40), (1360, -70), (1310, -66), (1240, -30), (1160, -20)], 6), lambda q: 634 + 9 * np.cos((q[:, 0] - 1150) / 38), 20, 30, 22, plane="top", both=False)
add("Body", "Leather", seat); add("Body", "Steel", *[spring((1340, 652, s * 38), (1344, 708, s * 38), 14, 4, 4) for s in (1, -1)], tube([(1176, 660, 0), (1200, 690, 0), (1276, 690, 0), (1344, 708, 38)], 6, 8), tube([(1276, 690, 0), (1344, 708, -38)], 6, 8))
# drive
ring = lambda n, r, c: affinity.translate(Polygon([((r if k % 2 else r * .93) * np.cos(a), (r if k % 2 else r * .93) * np.sin(a)) for k, a in enumerate(np.linspace(0, 2 * np.pi, n * 2, endpoint=False))]), *c)
holes = [Point(CR[0] + 46 * np.cos(a), CR[1] + 46 * np.sin(a)).buffer(17) for a in np.arange(5) * 2 * np.pi / 5]
big = ring(42, 80, CR)
for q in holes: big = big.difference(q)
add("Crank", "Steel", plate(big, -56, -51)); add("WheelRear", "Steel", plate(ring(18, 34, RW), -56, -51))
for y0, y1 in ((-78, -33), (78, 33)):
    n = 46; p = np.stack([np.linspace(CR[0], RW[0], n), np.linspace(CR[1] + y0, RW[1] + y1, n), np.full(n, -53.5)], 1)
    add("Body", "Chain", tube(p, [7 if k % 2 else 4.5 for k in range(n)], 6, .9, smooth_=False))
for s, d in ((1, (-.52, .86)), (-1, (.52, -.86))):
    e = np.array([CR[0] + d[0] * 146, CR[1] + d[1] * 146]); w = s * 78
    add("Crank", "Steel", tube([(*CR, s * 60), (*(np.array(CR) + np.array(d) * 60), s * 66), (*e, w)], [14, 11, 10], 10, .6, up=(0, 0, 1)), rod((*e, w), (*e, w + s * 100), 7))
    add("Crank", "Dark", *[box((e[0] + q, e[1], w + s * 62), (22, 20, 82), 5) for q in (-26, 26)]); add("Crank", "Steel", box((*e, w + s * 24), (72, 12, 6)), box((*e, w + s * 100), (72, 12, 6)))

at = lambda *q: [round(float(x), 4) for x in B.m(q)[0]]
B.save(sys.argv[1], dict(kind="becak", wheelRadius=[round(269 * B.k, 4), round(276 * B.k, 4)], wheelbase=round((RW[0] - FW[0]) * B.k, 3), seat=at(1290, 630, 0), passengers=[at(690, 862, 120), at(690, 862, -120)],
                         grips=[at(1064, 566, 292), at(1064, 566, -292)], pedal=round(146 * B.k, 4)))
