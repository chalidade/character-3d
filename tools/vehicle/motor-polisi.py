"""Police touring motorcycle, white and silver with red stripes and flashing lights. One pixel of the left view is a millimetre."""
import os
import sys
import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shape import Build, Mesh, box, curve, cut, inset, lathe, line, panel, solid, tube, unit
from wheels import bolt, cables, disc_brake, rim_ring, rod, spring, tyre
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "building"))
from bagian import BLACK, word

B = Build(.001, (1245, 1500)); M = B.material
M("Paint", (.80, .81, .81), .30, coat=1); M("Silver", (.50, .515, .53), .34, .45, coat=1); M("Red", (.62, .018, .022), .32, coat=1); M("Blue", (.018, .085, .40), .32, coat=1)
M("Dark", (.030, .032, .036), .42, coat=.4); M("Plastic", (.026, .027, .030), .72); M("Seat", (.030, .031, .034), .62); M("Piping", (.075, .077, .082), .6); M("Rubber", (.014, .014, .015), .92)
M("Chrome", (.74, .75, .77), .16, 1); M("Steel", (.42, .43, .45), .36, .9); M("Alloy", (.50, .515, .53), .40, .8); M("Engine", (.34, .35, .365), .46, .75); M("Seam", (.004, .004, .005), .9); M("Mesh", (.012, .012, .014), .7, .3)
M("Screen", (.70, .80, .88), .04, coat=1, alpha=.22, double=True); M("Lens", (.10, .11, .12), .07, .4, coat=1); M("Reflector", (.70, .73, .78), .14, .95); M("Headlight", (.86, .90, .97), .2, glow=(.62, .68, .78)); M("Taillight", (.60, .012, .015), .15, glow=(.45, .01, .01), coat=1); M("Amber", (.85, .30, .03), .2, glow=(.20, .06, 0), coat=1); M("Mirror", (.80, .84, .88), .03, 1); M("Plate", (.82, .82, .80), .6); M("Display", (.10, .16, .17), .1, glow=(.16, .28, .32))
for n, c, e in (("StrobeBiru", (.02, .12, .62), (.10, .42, 1)), ("StrobeMerah", (.62, .015, .02), (1, .05, .04))):
    M(n, c, .12, glow=e, coat=1); B.g.g["materials"][B.mats[n]]["extras"] = dict(night=3.0)

FW, RW = (400, 1180, 0), (2090, 1189, 0); HEAD = np.array([760., 500., 0]); LOW = np.array([560., 880., 0]); tilt = -np.arctan2(HEAD[0] - LOW[0], LOW[1] - HEAD[1])
B.node("Body"); B.node("Steering", HEAD, "Body", tilt=tilt); B.node("Steer", HEAD, "Steering", tilt=tilt); B.node("WheelFront", FW, "Steer", tilt=tilt); B.node("WheelRear", RW, "Body"); B.node("Stand", (1330, 1270, -60), "Body")
add = B.add; mir = lambda m: m.both(); sides = (1, -1)


def split_(m, mat, seam, outline, plane="side", toward=None, gap=3, sink=0):
    """Set a piece with a seam round it into a part of the body; returns the rest."""
    p, s, m = inset(m, outline, plane, toward, gap, sink); add("Body", mat, p); add("Body", seam, s); return m


def on(node, m, mat, shape, plane="side", toward=None, lift=.5):
    """Paint a shape on to a part."""
    for g in getattr(shape, "geoms", [shape]):
        p, m = cut(m, g, plane, toward, .002 if toward is None else .05); add(node, mat, p.grow(lift))
    return m


def letters(s, h, u, v, side):
    """Text in the side view: h high, its middle at (u, v), readable from that side."""
    return affinity.translate(affinity.scale(word(s, h, BLACK, (0, -h / 2), .5), side, -1, origin=(0, 0)), u, v)


# --- wheels ----------------------------------------------------------------------------------------------------------
for node, c, wide, r in (("WheelFront", FW, 130, 320), ("WheelRear", RW, 176, 311)):
    c = np.array(c, float); ri = r * .74; add(node, "Rubber", tyre(c, r, wide, ri)); add(node, "Alloy", rim_ring(c, ri + 3, wide * .80, 34)); add(node, "Alloy", lathe([(-wide * .42, 0), (-wide * .42, 44), (-wide * .2, 58), (wide * .2, 58), (wide * .42, 44), (wide * .42, 0)], c, seg=40))
    for i in range(5):
        for e in sides:                                             # five pairs of curved spokes
            a = i * 2 * np.pi / 5 + e * .16; p = [c + np.array([np.cos(a + e * k), np.sin(a + e * k), 0]) * q for q, k in ((46, .1), (ri * .55, .02), (ri * .93, .10))]; add(node, "Alloy", tube(p, [20, 14, 17], 10, 1.7, up=(0, 0, 1)))
for w in (80, -80):
    d, h = disc_brake(FW, 150, w, 5, .66, 18, 6); add("WheelFront", "Steel", d); add("WheelFront", "Dark", h)
d, h = disc_brake(RW, 150, 98, 6, .66, 18, 6); add("WheelRear", "Steel", d); add("WheelRear", "Dark", h)

# --- what steers: fork, mudguard, bars --------------------------------------------------------------------------------
top, low = np.array([590., 822., 0]), np.array(FW, float); ax = unit(low - top)
for s in sides:
    o = np.array([0, 0, s * 116.]); add("Steer", "Chrome", rod(top - ax * 210 + o, top + ax * 130 + o, 22)); add("Steer", "Silver", tube([top + ax * 40 + o, top + ax * 180 + o, low + o], [34, 32, 27], 18)); add("Steer", "Alloy", rod(low + o * .9, low + o * 1.26, 34)); add("Steer", "Chrome", bolt(low + o * 1.26, 18, (0, 0, s)))
    add("Steer", "Plastic", solid(curve([(470, 1060), (540, 1090), (552, 1170), (500, 1230), (468, 1180)], 6), 24, 12).move((0, 0, s * 112)))
add("Steer", "Steel", rod(low - [0, 0, 112], low + [0, 0, 112], 13), rod(top - [0, 0, 130] - ax * 120, top + [0, 0, 130] - ax * 120, 26), tube([LOW - ax * 80, HEAD], 30))
arc = lambda r, a0, a1, n=9: [(400 + r * np.cos(t), 1180 - r * np.sin(t)) for t in np.radians(np.linspace(a0, a1, n))]
guard = solid(curve(arc(368, 156, 28, 11) + [(700, 1020), (676, 1052), (640, 1030)] + arc(300, 38, 150, 8), 7, (0, 11, 20)), [(100, 1010, 70), (250, 860, 92), (400, 820, 104), (560, 860, 106), (680, 1010, 84)], 34, 18)
nose_ = Polygon([(20, 780), (262, 780), (222, 1100), (20, 1100)]); guard = on("Steer", guard, "Blue", nose_); band = lambda u0, u1, k=-46: Polygon([(u0, 740), (u1, 740), (u1 + k, 1110), (u0 + k, 1110)])
guard = on("Steer", guard, "Red", band(270, 312)); add("Steer", "Paint", guard)
for s in sides:                                                     # the skirt that runs down to the axle
    m = panel(curve([(300, 850), (420, 822), (540, 846), (606, 930), (560, 1040), (498, 1130), (452, 1196), (384, 1190), (376, 1090), (398, 1000), (372, 930)], 7, (0, 6, 7)), [(400, 840, 112), (560, 930, 134), (430, 1180, 146), (400, 1000, 138)], 12, 18, 16, 20, both=False); m = on("Steer", m, "Red", affinity.scale(Polygon([(318, 800), (362, 800), (560, 1080), (520, 1120)]), 1, 1)); add("Steer", "Paint", m if s > 0 else m.mirror()); a = box((560, 1010, 128), (64, 26, 16), 6); add("Steer", "Amber", a if s > 0 else a.mirror())
    add("Steer", "Steel", *[bolt((u, v, s * 144), 8, (0, 0, s)) for u, v in ((520, 900), (452, 1120))])
    g0, g1 = np.array([985., 455, s * 215]), np.array([1108., 444, s * 385]); g = unit(g1 - g0); add("Steer", "Steel", tube([(790, 470, s * 60), (840, 430, s * 120), g0, g1 - g * 4], 13)); q = g0 + g * 62
    add("Steer", "Rubber", lathe([(0, 13), (0, 25), (8, 26)] + [t for i in range(11) for t in ((14 + i * 11, 21), (19 + i * 11, 21), (20 + i * 11, 19.5), (23 + i * 11, 19.5))] + [(138, 21), (143, 26), (150, 26), (152, 12)], q, g, 22, 20)); add("Steer", "Chrome", rod(g1 + g * 6, g1 + g * 24, 20)); add("Steer", "Dark", box((0, 0, 0), (74, 56, 58), 12).turn((0, 1, 0), s * .62).move(g0 + g * 26)); add("Steer", "Chrome", tube([g0 + [-34, 6, 0], g0 + [-52, 12, s * 40], g1 + [-66, 14, -s * 20]], [9, 8, 7], 10, .6, up=(0, 1, 0)))
    add("Steer", "Red" if s < 0 else "Dark", box(g0 + g * 18 + [16, -20, 0], (16, 14, 20), 4))

# --- upper fairing with the lamps -------------------------------------------------------------------------------------
up = solid(curve([(700, 398), (560, 470), (450, 575), (412, 668), (440, 738), (560, 792), (780, 810), (960, 720), (1050, 590), (1010, 450), (880, 392)], 7, (3, 4)), [(430, 660, 150), (520, 560, 250), (560, 740, 292), (700, 440, 250), (760, 600, 330), (780, 790, 320), (950, 620, 290), (1000, 470, 215)], 96, 24, 2.6, folds=[([(420, 668), (600, 610), (800, 600)], 12, 60)])
F = lambda *p, s=1: Polygon([(a * s, b) for a, b in p])             # front view
for s in sides:
    lamp = F((56, 690), (92, 640), (190, 598), (300, 560), (318, 580), (306, 660), (262, 722), (150, 742), (70, 730), s=s); p, seam, up = inset(up, curve(lamp.exterior.coords[:-1], 6), "front", -1, 4, 5); add("Body", "Seam", seam)
    for a, b, r in ((142, 682, 44), (252, 634, 32)):
        q = Point(a * s, b).buffer(r, 10); e, p = cut(p, q, "front", -1); add("Body", "Reflector", e.grow(-1)); add("Body", "Headlight", cut(e, Point(a * s, b).buffer(r * .62, 8), "front", -1)[0].grow(4))
    add("Body", "Lens", p)
    for x0 in (128, 200):                                           # two stripes to each side of the name
        up = on("Body", up, "Red", F((x0 * .55, 380), (x0 * .55 + 34, 380), (x0 * 1.45 + 46, 640), (x0 * 1.45 - 2, 640), s=s), "front", -1)
    up = split_(up, "Dark", "Seam", curve([(16 * s, 640), (74 * s, 612), (92 * s, 618), (28 * s, 664)], 5), "front", -1, 2, 5)
up = on("Body", up, "Blue", affinity.translate(affinity.scale(word("POLISI", 40, BLACK, (0, 0), .5), 1, -1, origin=(0, 0)), 0, 560), "front", -1); inner, up = cut(up, Polygon([(760, 300), (1200, 300), (1200, 640), (940, 560)]), "side", None, .002); add("Body", "Dark", inner); add("Body", "Paint", up)
add("Body", "Plastic", solid(curve([(560, 760), (820, 770), (900, 900), (800, 1050), (720, 1010), (640, 860)], 7), [(600, 780, 200), (820, 800, 280), (780, 1000, 230)], 40)); depth = lambda q: np.interp(q[:, 1], [30, 150, 260, 380, 470], [905, 832, 760, 676, 606]) + 128 * np.abs(q[:, 0] / 250) ** 2.3
X = lambda *p: np.vstack([p, [(-a, b) for a, b in p[::-1] if abs(a) > 1e-6]]).astype(float)
add("Body", "Screen", panel(curve(X((0, 448), (170, 440), (262, 410), (258, 300), (226, 150), (165, 72), (0, 46)), 7, (2, 10)), depth, 8, 9, 4, plane="front", both=False)); add("Body", "Dark", panel(curve(X((0, 470), (190, 470), (276, 430), (262, 392), (120, 366), (0, 362)), 7), lambda q: depth(q) + 5, 14, 10, 8, plane="front", both=False), panel(curve(X((0, 330), (80, 330), (84, 296), (0, 290)), 5), lambda q: depth(q) - 10, 22, 8, 6, plane="front", both=False)); add("Body", "Mesh", panel(X((0, 322), (66, 322), (68, 304), (0, 302)), lambda q: depth(q) - 13, 3, 3, 1, plane="front", both=False))
dash = solid(curve([(780, 452), (850, 400), (930, 430), (985, 540), (960, 640), (820, 620)], 7), [(850, 440, 190), (960, 560, 190)], 40); add("Body", "Plastic", dash)
for w, r, mat in ((-72, 44, "Display"), (72, 44, "Display"), (0, 26, "Display")):
    n = unit(np.array([.82, -.57, 0])); c = np.array([925., 440., w]) + n * 20; add("Body", "Dark", lathe([(-14, r + 10), (12, r + 10), (14, r + 4), (6, r)], c, n, 32)); add("Body", mat, lathe([(6, r), (7, 0)], c, n, 32))
for s in sides:                                                     # mirrors in white shells with the turn signals
    m = solid(curve([(640, 420), (600, 470), (618, 540), (690, 560), (742, 520), (748, 440), (700, 404)], 6), 98, 60, 18, 2.4).move((0, 0, s * 418)); p, seam, m = inset(m, curve([(s * 352, 492), (s * 470, 470), (s * 492, 505), (s * 462, 536), (s * 360, 536)], 6), "front", -1, 3, 2); add("Body", "Amber", p); add("Body", "Seam", seam); g_, m = cut(m, Point(s * 420, 482).buffer(66, 12), "front", 1); add("Body", "Mirror", g_); add("Body", "Paint", m); add("Body", "Dark", tube([(760, 560, s * 270), (720, 545, s * 330), (690, 520, s * 370)], [44, 36, 30], 14, .7))
    a = np.array([735., 402., s * 205]); add("Body", "Dark", lathe([(-4, 0), (-4, 40), (20, 40), (22, 34)], a, (0, -1, 0), 28)); add("Body", "StrobeBiru" if s > 0 else "StrobeMerah", lathe([(20, 33), (62, 28), (72, 20), (74, 0)], a, (0, -1, 0), 28))

# --- side fairings, tank cover, engine ----------------------------------------------------------------------------------
core = solid(curve([(700, 800), (1100, 800), (1320, 800), (1700, 830), (1960, 930), (1880, 1100), (1500, 1220), (900, 1230), (760, 1050)], 8), [(760, 900, 170), (1100, 900, 220), (1500, 1000, 175), (1900, 1000, 110)], 50, 34); add("Body", "Plastic", core)
wf = [(660, 700, 312), (800, 640, 345), (1000, 640, 318), (1150, 780, 288), (1000, 800, 352), (900, 1000, 372), (1130, 990, 330), (720, 860, 340)]
side = panel(curve([(640, 700), (780, 640), (930, 610), (1060, 640), (1150, 742), (1186, 900), (1172, 1010), (1000, 1038), (820, 1010), (768, 900), (700, 800)], 7, (0, 6)), wf, 26, 30, 30, 22, both=False, folds=[([(660, 712), (860, 700), (1080, 742)], 14, 60), ([(860, 868), (1000, 866), (1170, 880)], 16, 40)]); vents = [curve([(900, 760), (1010, 752), (1100, 812), (1108, 850), (912, 850)], 5, (0, 3, 4)), curve([(900, 892), (1120, 892), (1128, 950), (1060, 986), (920, 978)], 5, (0, 1, 2))]
for s in sides:
    m = side
    for v in vents:
        p, seam, m = inset(m, v, "side", 1, 4, 24); add("Body", "Mesh", p if s > 0 else p.mirror()); add("Body", "Dark", seam if s > 0 else seam.mirror())
        for i in range(1, 9):                                       # a grid in the opening
            u = 900 + 26 * i; ln = Polygon(v).buffer(-6).intersection(unary_union([Polygon([(u, 740), (u + 5, 740), (u - 35, 1000), (u - 40, 1000)]), Polygon([(u - 40, 740), (u - 35, 740), (u + 5, 1000), (u, 1000)])])); g_, _ = cut(p, ln, "side", 1); g_ = g_.grow(3); add("Body", "Engine", g_ if s > 0 else g_.mirror())
    t = letters("POLISI", 40, 858, 716, s); g_, m = cut(m, t, "side", 1); add("Body", "Blue", g_.grow(.6) if s > 0 else g_.grow(.6).mirror()); add("Body", "Silver", m if s > 0 else m.mirror())
    c = (822, 790, s * 352); add("Body", "Dark", lathe([(-8, 0), (-8, 30), (4, 30), (6, 25), (3, 23)], c, (0, 0, s), 32)); add("Body", "Chrome", lathe([(3, 23), (5, 0)], c, (0, 0, s), 32)); add("Body", "Dark", box((822, 790, s * 358), (34, 7, 4), 2).turn((0, 0, 1), .6, (822, 790, 0)))
tank = solid(curve([(960, 600), (1080, 590), (1210, 650), (1310, 735), (1330, 800), (1180, 880), (1000, 860), (930, 720)], 7), [(1000, 640, 200), (1000, 820, 280), (1200, 720, 165), (1250, 820, 200)], 70, 24, 2.4); lid, seam, tank = inset(tank, curve([(1010, -86), (1220, -62), (1236, 0), (1220, 62), (1010, 86)], 6), "top", -1, 3); add("Body", "Dark", lid); add("Body", "Seam", seam); add("Body", "Paint", tank)
mid = solid(curve([(1160, 830), (1330, 822), (1560, 850), (1760, 850), (1800, 900), (1640, 960), (1460, 992), (1270, 985), (1180, 930)], 7, (0, 5)), [(1180, 840, 290), (1190, 960, 282), (1400, 840, 262), (1400, 970, 262), (1700, 860, 236), (1700, 950, 230)], 36, 24, 2.8, folds=[([(1200, 930), (1500, 930), (1780, 880)], 10, 40)]); add("Body", "Paint", mid)
for s in sides:                                                     # flat six: a ribbed cover on each side
    m = panel(curve([(800, 1040), (1130, 1048), (1160, 1090), (1150, 1200), (1100, 1236), (830, 1220), (790, 1160)], 7, (0, 1)), [(800, 1050, 330), (800, 1220, 336), (980, 1050, 362), (980, 1220, 366), (980, 1130, 378), (1150, 1050, 330), (1150, 1220, 334)], 60, 20, 24, 22, both=False)
    for i in range(3):
        p, seam, m = inset(m, Polygon([(830, 1066 + i * 52), (1118, 1070 + i * 52), (1118, 1108 + i * 52), (830, 1104 + i * 52)]).buffer(-6).buffer(6), "side", 1, 4, -5); add("Body", "Alloy", p if s > 0 else p.mirror()); add("Body", "Dark", seam if s > 0 else seam.mirror())
    add("Body", "Engine", m if s > 0 else m.mirror()); add("Body", "Steel", *[bolt((u, v, s * 384), 9, (0, 0, s)) for u in (880, 980, 1080) for v in (1086, 1190)]); add("Body", "Engine", box((690, 1130, s * 250), (90, 190, 60), 16), box((700, 1130, s * 300), (60, 130, 50), 12)); add("Body", "Chrome", lathe([(0, 26), (6, 26), (8, 18), (2, 14), (2, 0)], (700, 1130, s * 326), (0, 0, s), 24))
    add("Body", "Chrome", tube([(720, 1010, s * 330), (735, 985, s * 400), (775, 990, s * 424), (782, 1080, s * 428), (782, 1200, s * 424), (820, 1250, s * 400), (930, 1262, s * 330)], 18, 14))
    m = panel(curve([(640, 1060), (742, 1040), (790, 1120), (800, 1230), (930, 1290), (1300, 1312), (1430, 1290), (1300, 1220), (1130, 1246), (1130, 1300), (900, 1330), (740, 1300), (660, 1200)], 7, (0, 7)), [(660, 1100, 260), (760, 1250, 320), (1100, 1290, 290), (1400, 1290, 235)], 40, 20, 22, 22, both=False); p, seam, m = inset(m, curve([(672, 1180), (740, 1190), (750, 1262), (700, 1240)], 6), "side", 1, 3, 8); add("Body", "Mesh", p if s > 0 else p.mirror()); add("Body", "Seam", seam if s > 0 else seam.mirror()); add("Body", "Silver", m if s > 0 else m.mirror())
    m = panel(curve([(1170, 1000), (1330, 990), (1500, 1010), (1560, 1090), (1520, 1180), (1360, 1210), (1200, 1190), (1160, 1100)], 7), [(1200, 1090, 262), (1500, 1090, 214)], 40, 22, 20, 22, both=False); add("Body", "Engine", m if s > 0 else m.mirror()); add("Body", "Dark", lathe([(-6, 74), (6, 74), (12, 66), (12, 50), (6, 46), (8, 0)], (1300, 1100, s * 250), (0, 0, s), 36)); add("Body", "Chrome", lathe([(8, 30), (12, 26), (13, 0)], (1300, 1100, s * 250), (0, 0, s), 28))
    add("Body", "Rubber", box((1450, 1262, s * 236), (150, 18, 92), 6)); add("Body", "Alloy", box((1450, 1276, s * 236), (130, 12, 84), 4), tube([(1450, 1276, s * 200), (1430, 1230, s * 150)], 14)); add("Body", "Rubber", box((1740, 1130, s * 292), (190, 18, 96), 6)); add("Body", "Alloy", solid(curve([(1640, 1100), (1690, 1040), (1800, 1036), (1846, 1070), (1830, 1140), (1660, 1146)], 6), 14, 8).move((0, 0, s * 252)), box((1740, 1146, s * 292), (180, 16, 90), 5))
add("Body", "Silver", solid(curve([(700, 1200), (820, 1300), (1200, 1340), (1480, 1330), (1540, 1270), (1300, 1180), (800, 1150)], 8), [(800, 1250, 220), (1400, 1290, 180)], 36, 26)); add("Body", "Engine", tube([(1290, 1228, 250), (1210, 1258, 262), (1150, 1262, 268)], [14, 11, 12], 10), box((1140, 1262, 274), (56, 18, 40), 7))

# --- seats, back rest, trunk, saddle bags --------------------------------------------------------------------------------
parts = [(solid(curve([(1270, 790), (1310, 742), (1430, 724), (1570, 716), (1660, 740), (1680, 820), (1560, 862), (1360, 850)], 7), [(1300, 790, 110), (1420, 780, 170), (1600, 790, 205)], 56, 22, 2.4), [Polygon([(1250, -400), (1262, -400), (1262, 400), (1250, 400)])]), (solid(curve([(1590, 760), (1598, 670), (1640, 604), (1700, 590), (1742, 640), (1740, 760), (1660, 800)], 7), [(1620, 700, 196), (1660, 610, 150), (1720, 740, 200)], 56, 22, 2.3), []),
         (solid(curve([(1690, 760), (1730, 672), (1850, 650), (1960, 652), (2020, 700), (2010, 820), (1860, 860), (1710, 850)], 7), [(1740, 740, 195), (1960, 740, 200)], 54, 22, 2.4), []), (solid(curve([(1940, 700), (1950, 560), (1984, 430), (2030, 356), (2080, 350), (2112, 420), (2120, 560), (2110, 720), (2030, 760)], 7), [(1970, 660, 196), (1980, 480, 172), (2060, 370, 96), (2100, 640, 190)], 60, 22, 2.4), [])]
for i, (m, _) in enumerate(parts):
    for o in ([X((0, 690), (90, 690), (112, 640), (70, 622), (0, 618))] if i == 1 else [X((0, 660), (120, 660), (128, 520), (84, 440), (0, 424)), X((0, 640), (74, 640), (84, 560), (0, 548))] if i == 3 else []):       # sewn panels on the back rests
        a, seam, m = inset(m, curve(o, 6), "front", -1, 5); add("Body", "Piping", seam); m = m + a
    add("Body", "Seat", m)
for s in sides:
    add("Body", "Seat", solid(curve([(1880, 560), (1910, 530), (2050, 530), (2080, 570), (2060, 612), (1900, 612)], 6), 52, 26, 18).move((0, 0, s * 246))); add("Body", "Plastic", solid(curve([(1930, 600), (2070, 600), (2080, 780), (2040, 830), (1940, 810), (1920, 700)], 6), 44, 18, 18).move((0, 0, s * 236))); add("Body", "Dark", box((2000, 670, s * 282), (90, 60, 8), 6)); add("Body", "Dark", tube([(1650, 860, s * 214), (1690, 800, s * 240), (1800, 822, s * 246), (1830, 900, s * 220)], 15, 12))
box_ = solid(curve([(2070, 600), (2120, 552), (2290, 536), (2440, 560), (2500, 640), (2512, 760), (2470, 816), (2100, 826), (2060, 760)], 7), [(2100, 700, 268), (2300, 600, 262), (2300, 760, 300), (2480, 720, 210)], 64, 24, 2.8, folds=[([(2064, 724), (2300, 730), (2510, 712)], 10, 24)])
for s in sides:
    p, seam, box_ = inset(box_, curve([(2400, 600), (2470, 612), (2520, 690), (2516, 716), (2400, 706)], 6, (0, 4)), "side", s, 3, 1, .3); add("Body", "Taillight", p); add("Body", "Seam", seam)
add("Body", "Taillight", box((2496, 672, 0), (34, 52, 330), 10)); seam, box_ = cut(box_, Polygon([(2000, 722), (2600, 722), (2600, 728), (2000, 728)]), "side"); add("Body", "Seam", seam.grow(-1)); add("Body", "Paint", box_)
rack = [(2130, 534, 150), (2150, 506, 160), (2300, 500, 166), (2420, 508, 130), (2446, 510, 0)]; add("Body", "Chrome", tube(rack + [(a, b, -c) for a, b, c in rack[-2::-1]], 9, 10), *[rod((u, 504, -158), (u, 504, 158), 7) for u in (2200, 2300)], *[rod((u, 504, s * 150), (u, 546, s * 150), 7) for u in (2200, 2340) for s in sides])
for s in sides:
    a = np.array([2370., 504., s * 78]); add("Body", "Dark", lathe([(-6, 0), (-6, 40), (18, 40), (20, 34)], a, (0, -1, 0), 28)); add("Body", "StrobeMerah" if s > 0 else "StrobeBiru", lathe([(18, 33), (58, 28), (68, 20), (70, 0)], a, (0, -1, 0), 28)); add("Body", "Chrome", tube([(2120, 800, s * 290), (2130, 700, s * 306), (2140, 640, s * 306)], [16, 14, 8], 10), rod((2136, 650, s * 306), (2230, 170, s * 306), 5, 8), rod((2230, 170, s * 306), (2300, -190, s * 306), 2.6, 6), lathe([(0, 0), (0, 7), (18, 7), (18, 0)], (2226, 190, s * 306), (.19, -.98, 0), 10))
bag = panel(curve([(1800, 900), (1900, 850), (2120, 838), (2400, 850), (2510, 900), (2540, 990), (2512, 1088), (2400, 1126), (2100, 1128), (1890, 1100), (1810, 1000)], 7, (5,)), [(1840, 960, 330), (2000, 900, 400), (2000, 1060, 412), (2300, 900, 420), (2300, 1060, 420), (2500, 980, 350)], 250, 60, 90, 24, both=False, p=2.4, folds=[([(1810, 1000), (2100, 985), (2538, 990)], 10, 30)])
low_ = Polygon([(1700, 1010), (2020, 1000), (2300, 1040), (2600, 1080), (2600, 1300), (1700, 1300)]); chev = lambda u: Polygon([(u, 800), (u + 44, 800), (u + 2, 985), (u + 60, 1160), (u + 16, 1160), (u - 42, 985)])
shield = unary_union([Polygon([(-44, -46), (0, -58), (44, -46), (42, 14), (0, 56), (-42, 14)])]).buffer(3); star = Polygon([(r_ * np.sin(t), -r_ * np.cos(t) - 4) for t, r_ in zip(np.arange(10) * np.pi / 5, [27, 11] * 5)]); crest = affinity.translate(shield.difference(shield.buffer(-7)).union(star), 2418, 935)
for s in sides:
    m = bag
    for q, mat in ((chev(2170), "Red"), (chev(2270), "Red"), (low_, "Dark"), (crest, "Blue")):
        g_, m = cut(m, q, "side", 1); g_ = g_.grow(.5); add("Body", mat, g_ if s > 0 else g_.mirror())
    g_, m = cut(m, Polygon([(1990, 700), (1995, 700), (1995, 1300), (1990, 1300)]), "side", 1); add("Body", "Seam", g_ if s > 0 else g_.mirror()); add("Body", "Paint", m if s > 0 else m.mirror())
    add("Body", "Chrome", tube([(1330, 1210, s * 190), (1500, 1232, s * 250), (1640, 1226, s * 300)], [34, 38, 44], 18), lathe([(0, 44), (20, 60), (60, 66), (360, 68), (364, 71), (376, 71), (380, 68), (800, 66), (830, 60)], (1640, 1226, s * 306), (1, -.035, 0), 36)); add("Body", "Dark", lathe([(830, 60), (832, 46), (800, 44), (800, 0)], (1640, 1226, s * 306), (1, -.035, 0), 28))
add("Body", "Plastic", solid(curve([(1960, 830), (2420, 830), (2500, 960), (2560, 1130), (2540, 1190), (2470, 1080), (2380, 960), (2100, 900)], 7), [(2100, 860, 170), (2480, 1000, 130), (2550, 1150, 96)], 26, 24)); add("Body", "Plate", box((2548, 1010, 0), (8, 118, 230), 4).turn((0, 0, 1), -.28, (2548, 1010, 0))); add("Body", "Blue", box((2553, 1010, 0), (6, 26, 150), 2).turn((0, 0, 1), -.28, (2548, 1010, 0)))
add("Body", "Alloy", tube([(1560, 1150, -140), (1800, 1170, -150), (2090, 1189, -128)], [50, 44, 40], 14, .5, up=(0, 0, 1)), rod((2090, 1189, -150), (2090, 1189, 120), 18), lathe([(0, 70), (30, 66), (48, 40), (50, 0)], (2090, 1189, -128), (0, 0, -1), 32)); add("Body", "Rubber", spring((1760, 930, -90), (1820, 1130, -100), 34, 8, 7))
add("Stand", "Steel", tube([(1330, 1290, 120), (1440, 1320, 190), (1570, 1342, 235)], [14, 12, 11], 10)); add("Stand", "Dark", box((1576, 1343, 238), (50, 12, 46), 4))

at = lambda *q: [round(float(x), 4) for x in B.m(q)[0]]
B.save(sys.argv[1], dict(kind="motorbike", wheelRadius=[.320, .311], wheelbase=1.69, seat=at(1480, 722, 0), pillion=at(1850, 652, 0), grips=[at(1099, 446, 333), at(1099, 446, -333)], feet=[at(1464, 1252, 236), at(1464, 1252, -236)], standAngle=-1.2, use=dict(on="Nyalakan sirene", off="Matikan sirene")))
