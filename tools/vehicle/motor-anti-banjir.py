"""Tall trail underbone for floods and potholes: snorkels, high exhaust, knobbly tyres, crash bars and a top box. Measured in pixels of the side view, enlarged four times."""
import sys
from functools import partial
import numpy as np
from shapely.geometry import Point, Polygon
import shape
from paint import plate as number
from shape import Build, box, curve, cut, inset, lathe, mapped, plate, tube, unit
from wheels import bolt, cables, disc_brake, grip, lever, rim_ring, rod, spokes, spring, tyre

solid, panel = (partial(f, h=15) for f in (shape.solid, shape.panel))
B = Build(.00132, (790, 1080))
M = B.material
M("Paint", (.78, .22, .025), .34, coat=1)
M("Tan", (.50, .41, .25), .5, coat=.4)
M("Dark", (.032, .034, .038), .48, coat=.3)
M("Plastic", (.022, .022, .024), .78)
M("Seat", (.030, .028, .026), .75)
M("Pad", (.16, .075, .035), .7)
M("Rubber", (.013, .013, .014), .93)
M("Rim", (.030, .031, .034), .42, .5)
M("Steel", (.52, .53, .55), .32, .95)
M("Alloy", (.46, .47, .48), .42, .85)
M("Engine", (.20, .205, .215), .5, .7)
M("Seam", (.004, .004, .005), .9)
M("Spring", (.55, .07, .02), .4, coat=.5)
M("Gold", (.60, .44, .20), .4, .6)
M("Reflector", (.70, .73, .78), .16, .9)
M("Headlight", (.85, .90, .97), .2, glow=(.55, .60, .68))
M("Glass", (.75, .80, .84), .05, coat=1, alpha=.22, double=True)
M("Taillight", (.60, .012, .015), .15, glow=(.45, .01, .01), coat=1)
M("Amber", (.85, .30, .03), .2, glow=(.18, .05, 0), coat=1)
M("Mirror", (.80, .84, .88), .03, 1)
M("Screen", (.10, .16, .15), .1, glow=(.14, .26, .22))
M("Plate", image=number("B 0066 BJR"), rough=.55)

FW, RW, R = (287, 846, 0), (1290, 846, 0), 234
HEAD = np.array([572., 330., 0]); LOW = np.array([470., 530., 0])
tilt = -np.arctan2(HEAD[0] - LOW[0], LOW[1] - HEAD[1])
B.node("Body")
B.node("Steering", HEAD, "Body", tilt=tilt)
B.node("Steer", HEAD, "Steering", tilt=tilt)
B.node("WheelFront", FW, "Steer", tilt=tilt)
B.node("WheelRear", RW, "Body")
B.node("Stand", (900, 890, 0), "Body")
add = B.add
sym = lambda *p: np.array(list(p) + [(-x, y) for x, y in p[::-1] if abs(x) > 1e-6], float)
right = lambda m: m.mirror()


def stripes(base, m, *areas):
    for mat, o in areas:
        s, m = cut(m, o, "side", None); add("Body", mat, s.grow(.6))
    add("Body", base, m)


for node, c, wide in (("WheelFront", FW, 80), ("WheelRear", RW, 96)):
    ri = R * .76
    add(node, "Rubber", tyre(c, R, wide, ri, "knobbly", seg=112)); add(node, "Rim", rim_ring(c, ri + 3, wide * .68, 22))
    add(node, "Dark", lathe([(-44, 0), (-44, 22), (-36, 40), (-28, 40), (-24, 24), (24, 24), (28, 40), (36, 40), (44, 22), (44, 0)], c, seg=28)); add(node, "Steel", spokes(c, 37, ri - 17, 32, 31))
for node, c, r, w in (("WheelFront", FW, 88, -52), ("WheelRear", RW, 80, -56)):
    disc, hub = disc_brake(c, r, w); add(node, "Steel", disc); add(node, "Dark", hub)
add("WheelRear", "Steel", lathe([(48, 40), (48, 74), (53, 74), (53, 40)], RW, seg=48, sharp=30))

# --- front end ----------------------------------------------------------------------------
top = np.array([558., 366., 0]); low = np.array([298., 884., 0]); axle = np.array(FW, float)
fork = lambda t: top + (low - top) * t
for s in (1, -1):
    o = np.array([0, 0, s * 76.]); add("Steer", "Steel", rod(fork(0) + o, fork(.36) + o, 15))
    n = 14; L = np.linalg.norm(low - top) * .27; g = [(0, 14), (0, 23)] + [q for i in range(n) for q in ((L * (i + .25) / n, 28), (L * (i + .75) / n, 22))] + [(L, 26), (L + 8, 25), (L + 8, 14)]; add("Steer", "Rubber", lathe(g, fork(.31) + o, low - top, 24, 60))
    add("Steer", "Alloy", tube([fork(.58) + o, fork(.62) + o, fork(.96) + o, fork(1.) + o], [22, 23, 23, 17], 18)); add("Steer", "Steel", bolt(axle + o * 1.3 + [4, 0, 0], 12, (0, 0, s)))
    for t in (.03, .30):
        add("Steer", "Dark", rod(fork(t) + o + (top - low) * .03, fork(t) + o - (top - low) * .03, 23))
    # lamp bracket and indicators
    add("Steer", "Paint", panel(curve([(414, 372), (426, 362), (512, 364), (516, 378), (476, 450), (462, 450)], 5), 98, 10, 8, 6, both=False) if s > 0 else right(panel(curve([(414, 372), (426, 362), (512, 364), (516, 378), (476, 450), (462, 450)], 5), 98, 10, 8, 6, both=False)))
    add("Steer", "Dark", tube([(462, 392, s * 90), (462, 392, s * 130)], 9, 8), lathe([(-4, 0), (-4, 18), (4, 18), (8, 10), (8, 0)], (464, 390, s * 100), (0, 0, s), 20)); add("Steer", "Amber", tube([(462, 392, s * 128), (462, 392, s * 140), (464, 392, s * 176), (466, 392, s * 186)], [9, 19, 16, 4], 14, .8, up=(0, 1, 0)))
    add("Steer", "Dark", lathe([(-6, 26), (3, 26), (6, 22), (6, 0)], (464, 500, s * 102), (0, 0, s), 28)); add("Steer", "Amber", lathe([(5, 20), (10, 17), (12, 0)], (464, 500, s * 102), (0, 0, s), 28))
for t in (.03, .30):
    c = fork(t) + [8, 0, 0]; add("Steer", "Dark", box(c, (58, 30, 168), 7).turn((0, 0, 1), .46, c))
add("Steer", "Steel", rod(HEAD - unit(LOW - HEAD) * 10, LOW, 20), rod(axle - [0, 0, 96], axle + [0, 0, 96], 9))
add("Steer", "Engine", solid(curve([(336, 806), (374, 796), (398, 832), (386, 872), (350, 874)], 5), 17, 11).move((0, 0, -62)))
beak = solid(curve([(126, 540), (176, 502), (262, 478), (350, 479), (436, 494), (446, 520), (430, 546), (340, 518), (280, 510), (212, 530)], 6, (0,)), [(135, 538, 26), (200, 505, 62), (300, 490, 66), (430, 510, 52)], 16, p=2.4); add("Steer", "Paint", beak)
add("Steer", "Paint", solid(curve([(478, 530), (512, 548), (552, 606), (582, 700), (578, 710), (556, 694), (516, 618), (474, 568)], 6, (4,)), 50, 14)); add("Steer", "Dark", box((446, 520, 0), (60, 26, 120), 8))
# lamp: a shell with two round lamps behind one glass
fc = curve(sym((0, 336), (56, 338), (84, 366), (84, 424), (56, 456), (0, 458)), 5); add("Steer", "Dark", panel(fc, 380, 66, 14, 14, plane="front", both=False), solid(curve([(410, 330), (446, 336), (474, 372), (470, 430), (440, 462), (406, 462)], 5), 78, 20))
add("Steer", "Engine", panel(Polygon(fc).buffer(-9), 378, 6, 5, 3, plane="front", both=False))
for x in (36, -36):
    add("Steer", "Alloy", lathe([(-6, 34), (8, 34), (10, 31), (6, 29), (-6, 24)], (378, 392, x), (-1, 0, 0), 32)); add("Steer", "Headlight", lathe([(4, 29), (9, 20), (11, 0)], (378, 392, x), (-1, 0, 0), 32))
add("Steer", "Glass", panel(Polygon(fc).buffer(-7), 366, 2, 14, 5, plane="front", both=False)); add("Steer", "Reflector", box((373, 443, 0), (5, 10, 60), 2))
# clocks, handlebar with its padded brace
c = (470, 292, 0); add("Steer", "Plastic", box(c, (54, 62, 76), 12).turn((0, 0, 1), -.6, c)); add("Steer", "Plastic", box((540, 306, 0), (50, 34, 84), 8))
c = (590, 236, 0); add("Steer", "Plastic", box(c, (62, 42, 92), 9).turn((0, 0, 1), .5, c)); add("Steer", "Screen", box((598, 218, 0), (48, 3, 74), 1).turn((0, 0, 1), .5, c))
bar = [(652, 250, 330), (640, 247, 200), (622, 262, 140), (590, 306, 70), (586, 312, 0)]; add("Steer", "Dark", tube(np.array(bar + [(u, v, -w) for u, v, w in bar[-2::-1]], float), 11, 12))
add("Steer", "Steel", rod((618, 262, -136), (618, 262, 136), 8)); add("Steer", "Pad", rod((614, 254, -74), (614, 254, 74), 21, 16)); add("Steer", "Dark", *[box((578, 326, s * 40), (36, 46, 28), 6) for s in (1, -1)])
for s in (1, -1):
    add("Steer", "Rubber", grip((644, 249, s * 222), (653, 251, s * 338), 18)); add("Steer", "Plastic", box((638, 248, s * 196), (46, 44, 42), 8)); add("Steer", "Steel", lever((610, 252, s * 200), (622, 258, s * 318), 6.5))
    o = curve(np.array([(152, 238), (196, 224), (262, 197), (302, 198), (324, 240), (300, 280), (236, 268), (158, 262)], float) * [s, 1], 5)
    add("Steer", "Paint", panel(o, lambda q, s=s: 572 + .0014 * (q[:, 0] * s - 240) ** 2, 9, 12, 9, plane="front", both=False)); add("Steer", "Dark", tube([(584, 240, s * 316), (620, 246, s * 345), (654, 251, s * 340)], 8, 8))
    add("Steer", "Dark", rod((634, 230, s * 176), (634, 196, s * 176), 11), tube([(634, 200, s * 176), (636, 164, s * 184), (648, 130, s * 234), (658, 108, s * 262)], 7, 10))
    m = lathe([(-12, 0), (-10, 18), (-2, 38), (6, 45), (12, 45), (14, 41), (12, 40)], (662, 98, s * 272), (1, 0, 0), 36); add("Steer", "Dark", m); add("Steer", "Mirror", lathe([(12, 41), (13, 0)], (662, 98, s * 272), (1, 0, 0), 36))
add("Steer", "Plastic", cables([(610, 256, -180), (560, 310, -120), (480, 460, -110), (470, 620, -112), (404, 740, -104), (380, 800, -84)], [(610, 256, 180), (560, 330, 100), (560, 420, 40)], r=5))
# snorkels: clean air from high up, in front and behind the seat
for node, p, w, d in (("Steer", [(492, 352), (508, 270), (540, 168)], -100, 1), ("Body", [(1184, 520), (1186, 430), (1192, 336)], -82, 0)):
    q = np.array([(*x, w) for x in p], float); add(node, "Dark", tube(q, [19, 20, 22], 16), *[rod(q[0] * (1 - t) + q[1] * t - [0, 7, 0], q[0] * (1 - t) + q[1] * t + [0, 7, 0], 25) for t in (.35, .9)])
    if d: h = [(502, 138), (556, 137), (570, 150), (568, 172), (554, 184), (510, 182), (502, 172)]; e = (500, 160, w)
    else: h = [(1146, 316), (1156, 308), (1196, 310), (1212, 330), (1210, 372), (1176, 372), (1166, 352), (1148, 346)]; e = (1144, 331, w)
    add(node, "Dark", solid(curve(h, 5), 28, 9).move((0, 0, w))); add(node, "Seam", box((e[0] + 2, e[1], w), (6, 22 if not d else 28, 40), 2))
    add(node, "Plastic", *[box((e[0], e[1] - 9 + 6 * i, w), (4, 2, 42)) for i in range(4)])

# --- frame, side panels, seat -----------------------------------------------------------------
frame = solid(curve([(528, 498), (566, 404), (590, 402), (612, 440), (634, 484), (702, 532), (770, 578), (802, 584), (868, 568), (874, 508), (1000, 500), (1160, 482), (1142, 528), (1088, 572), (930, 592), (892, 612), (782, 648), (722, 670), (650, 604), (578, 540)], 6, (0, 1, 9)), [(560, 470, 56), (640, 540, 62), (740, 620, 64), (880, 590, 78), (900, 530, 92), (1050, 530, 102), (1130, 500, 92)], 30, p=2.7, folds=[([(600, 450), (700, 550), (790, 600), (900, 590)], 8, 30)])
stripes("Paint", frame, ("Tan", [(558, 482), (610, 486), (696, 548), (782, 606), (896, 588), (890, 614), (782, 648), (722, 670), (650, 604), (578, 540), (536, 500)]))
for s in (1, -1):
    add("Body", "Gold", lathe([(-20, 32), (4, 32), (9, 27), (4, 23), (4, 0)], (603, 456, s * 58), (0, 0, s), 32)); add("Body", "Steel", bolt((603, 456, s * 62), 14, (0, 0, s)))
deck = solid(curve([(1150, 530), (1166, 484), (1232, 452), (1330, 446), (1420, 440), (1402, 472), (1310, 504), (1200, 532)], 6, (0, 4)), [(1170, 510, 86), (1300, 470, 78), (1400, 450, 52)], 22, p=2.7); add("Body", "Paint", deck)
flank = panel(curve([(754, 690), (892, 656), (1080, 618), (1154, 618), (1130, 664), (1084, 738), (1058, 754), (932, 752), (904, 708), (780, 710)], 6, (0, 3, 5, 7)), [(770, 700, 78), (900, 690, 102), (1000, 640, 112), (1000, 740, 106), (1130, 630, 98)], 40, 14, 12)
hole, seam, flank = inset(flank, curve([(912, 682), (1052, 656), (1072, 674), (1036, 736), (948, 738)], 5, (0, 1, 2, 3, 4)), "side", None, 5, sink=1); add("Body", "Dark", hole); add("Body", "Gold", seam); add("Body", "Paint", flank)
add("Body", "Plastic", solid(curve([(900, 600), (1140, 560), (1120, 640), (1040, 735), (940, 740), (900, 690)], 6), 74, 20))
seat = solid(curve([(833, 474), (852, 436), (880, 419), (1000, 424), (1080, 413), (1140, 405), (1156, 424), (1164, 452), (1140, 484), (1000, 505), (868, 501)], 6), [(850, 470, 58), (940, 460, 100), (1060, 450, 112), (1150, 440, 98)], 36, p=2.5, folds=[([(1010, 500), (1060, 450), (1120, 412)], 6, 26)]); add("Body", "Seat", seat)
add("Body", "Dark", *[tube([(562, 520, s * 30), (590, 640, s * 44), (612, 760, s * 48), (628, 836, s * 46)], 17, 12) for s in (1, -1)], tube([(900, 600, 0), (960, 700, 0), (950, 800, 0), (930, 880, 0)], 30, 12))
for s in (1, -1):                                                # crash bars
    add("Body", "Steel", tube([(588, 640, s * 46), (590, 568, s * 100), (600, 562, s * 160), (612, 580, s * 192), (636, 640, s * 188), (660, 710, s * 160), (662, 734, s * 120), (640, 740, s * 48)], 12, 12))
# --- engine, skid plate, high exhaust -----------------------------------------------------------
add("Body", "Engine", solid(curve([(724, 760), (780, 726), (880, 734), (924, 780), (926, 850), (880, 880), (760, 872), (722, 830)], 6), 84, 20)); d = unit([-.62, -.78, 0])
for i in range(9):                                               # the cylinder leans forward
    q = np.array([742., 738, 0]) + d * (6 + 12 * i); add("Body", "Engine", box(q, (108 - 2 * i, 5, 128 - 2 * i), 2).turn((0, 0, 1), -.67, q))
q = np.array([742., 738, 0]) + d * 122; add("Body", "Alloy", box(q, (96, 34, 112), 10).turn((0, 0, 1), -.67, q), rod((742, 738, 0), q, 36))
for s in (1, -1):
    m = panel(curve([(726, 772), (780, 734), (872, 736), (916, 780), (916, 840), (868, 872), (770, 866), (728, 834)], 6), 114, 36, 14, 12, both=False); add("Body", "Alloy", m if s > 0 else right(m))
    m = lathe([(-10, 60), (6, 60), (13, 54), (13, 46), (8, 44), (8, 26), (13, 22), (13, 0)], (793, 800, 112), seg=40, sharp=40); add("Body", "Alloy", m if s > 0 else right(m)); add("Body", "Steel", *[bolt((u, v, s * 115), 6, (0, 0, s)) for u, v in ((742, 772), (872, 752), (900, 834), (752, 846), (850, 862))])
    add("Body", "Steel", tube([(930, 868, s * 70), (926, 872, s * 124), (924, 872, s * 140)], 12, 8), box((924, 866, s * 172), (46, 14, 78), 3), *[box((910 + 9 * i, 858, s * 172), (4, 8, 76)) for i in range(4)]); add("Body", "Dark", box((952, 796, s * 88), (44, 60, 22), 8))
    add("Body", "Dark", tube([(950, 790, s * 78), (1100, 812, s * 86), (1240, 838, s * 86), (1318, 854, s * 86)], [24, 23, 20, 18], 12, .6, up=(0, 0, 1))); add("Body", "Steel", box((1292, 848, s * 96), (52, 32, 10), 4), bolt((1290, 846, s * 100), 13, (0, 0, s)))
    a, b = np.array([1184., 588, s * 104]), np.array([1256., 822, s * 98]); L = lambda t: a + (b - a) * t
    add("Body", "Steel", rod(a, b, 9), rod(L(.76), L(.98), 14)); add("Body", "Spring", spring(L(.08), L(.80), 22, 9, 6)); add("Body", "Dark", rod(L(-.02), L(.09), 19)); add("Body", "Steel", lathe([(-8, 14), (8, 14), (11, 8), (11, 0)], a, (0, 0, s), 18))
add("Body", "Steel", rod(axle * 0 + np.array(RW) - [0, 0, 104], np.array(RW) + [0, 0, 104], 9))
skid = solid(curve([(618, 826), (664, 830), (700, 846), (736, 886), (852, 890), (940, 886), (936, 902), (850, 914), (706, 912), (654, 880)], 6, (0, 5, 6)), [(630, 835, 66), (740, 900, 76), (930, 895, 64)], 14, p=3); add("Body", "Alloy", skid)
pipe = [(676, 690, -40), (688, 760, -84), (690, 740, -108), (712, 688, -122), (770, 648, -130), (900, 618, -134)]
add("Body", "Alloy", tube(pipe, 21, 16)); add("Body", "Engine", box((694, 742, -128), (44, 96, 10), 5).turn((0, 0, 1), .12, (694, 742, 0)))
c0, c1 = np.array([896., 622, -138]), np.array([1376., 534, -140]); ax = unit(c1 - c0); up = np.array([ax[1], -ax[0], 0])
add("Body", "Alloy", tube([c0 - ax * 16, c0, c0 + ax * 150, c1 - ax * 100, c1 - ax * 90, c1 - ax * 10], [23, 33, 37, 39, 44, 40], 28), lathe([(-12, 42), (4, 40), (12, 32), (12, 20), (-12, 17), (-12, 0)], c1, ax, 28))
for i in range(4):                                               # slots of the guard
    q = c0 + ax * (46 + 36 * i); add("Body", "Seam", lathe([(0, 9), (2, 9), (3, 7), (1, 0)], q + [0, 0, -36], (0, 0, -1), 16))
g = lambda u, v: (c0 + ax * u + up * v)[:2]
add("Body", "Dark", right(panel(curve([g(180, -30), g(196, 20), g(340, 26), g(362, 6), g(346, -30), g(220, -38)], 6), lambda q: 184 - .010 * np.abs((q - c0[:2]) @ up[:2]) ** 2, 9, 9, 7, both=False)))
add("Body", "Seam", *[box(c0 + ax * (214 + 30 * i) + [0, 0, -46.5], (16, 6, 3), 1).turn((0, 0, 1), .18, c0 + ax * (214 + 30 * i)) for i in range(5)])
# --- tail: rack, top box, lamp, mudguard ----------------------------------------------------------
add("Body", "Dark", solid(curve([(1240, 500), (1400, 474), (1470, 512), (1524, 590), (1596, 716), (1574, 712), (1506, 606), (1440, 540), (1360, 516), (1290, 520)], 6, (4,)), [(1260, 505, 64), (1420, 500, 56), (1530, 620, 44), (1590, 710, 28)], 16))
add("Body", "Dark", solid(curve([(1440, 494), (1482, 472), (1510, 470), (1510, 528), (1484, 528)], 5, (2, 3)), 50, 12)); add("Body", "Taillight", box((1520, 499, 0), (28, 50, 104), 7))
pt = (1545, 600, 0); add("Body", "Plastic", box((1540, 600, 0), (8, 84, 140), 3).turn((0, 0, 1), -.48, pt)); B.add("Body", "Plate", mapped(box((1546.5, 600, 0), (4, 72, 178), 0), "front", (89, 564, -89, 636)).turn((0, 0, 1), -.48, pt))
for s in (1, -1):
    add("Body", "Dark", rod((1488, 512, s * 46), (1490, 512, s * 86), 8)); add("Body", "Amber", tube([(1490, 512, s * 84), (1490, 512, s * 96), (1494, 512, s * 134), (1496, 512, s * 144)], [8, 18, 15, 4], 14, .8, up=(0, 1, 0)))
    add("Body", "Dark", tube([(1216, 504, s * 84), (1216, 458, s * 96), (1236, 450, s * 98), (1360, 444, s * 98), (1482, 438, s * 94), (1488, 438, s * 60)], 10, 10), tube([(1400, 470, s * 50), (1440, 442, s * 94)], 8, 8))
add("Body", "Dark", *[rod((u, 446 - .05 * (u - 1300), -98), (u, 446 - .05 * (u - 1300), 98), 8) for u in (1240, 1310, 1400, 1486)])
case = solid(curve([(1250, 302), (1518, 300), (1516, 388), (1482, 424), (1292, 432), (1258, 402)], 6, (0, 1, 2, 3, 4, 5)), 162, 18, p=3.4); lid = solid(curve([(1240, 300), (1240, 274), (1282, 231), (1480, 222), (1524, 268), (1522, 300)], 6, (0, 1, 2, 3, 4, 5)), 170, 26, p=3)
add("Body", "Plastic", case, lid); add("Body", "Seam", box((1382, 301, 0), (262, 4, 316)))
for s in (1, -1):
    add("Body", "Dark", box((1382, 290, s * 170), (62, 36, 14), 5)); add("Body", "Plastic", *[box((u, 360, s * 160), (10, 100, 12), 3) for u in (1300, 1468)])
add("Body", "Dark", box((1238, 292, 0), (12, 40, 80), 4), box((1526, 292, 0), (12, 36, 70), 4)); add("Body", "Taillight", *[box((1518, 345, s * 104), (6, 18, 74), 2) for s in (1, -1)])
add("Stand", "Dark", tube([(900, 890, 84), (990, 902, 110), (1080, 914, 126)], [11, 9, 9], 10), box((1094, 916, 128), (42, 10, 32), 4)); add("Body", "Dark", box((900, 884, 72), (36, 32, 28), 5))
add("Body", "Dark", panel(curve([(960, 758), (1100, 750), (1280, 768), (1340, 806), (1300, 800), (1230, 790), (1100, 786), (960, 790)], 6, (0, 7)), 66, 24, 6, 5, both=False)); add("Body", "Engine", tube([(950, 850, 54), (1290, 922, 54)], 6, 6, .7, up=(0, 0, 1)))
add("Body", "Steel", tube([(720, 846, 130), (780, 862, 134), (850, 858, 134)], 7, 8)); add("Body", "Rubber", rod((720, 846, 126), (720, 846, 172), 10))

at = lambda *q: [round(float(x), 4) for x in B.m(q)[0]]
B.save(sys.argv[1], dict(kind="motorbike", wheelRadius=[round(R * B.k, 4)] * 2, wheelbase=round((RW[0] - FW[0]) * B.k, 3), seat=at(960, 424, 0), pillion=at(1090, 414, 0),
                         grips=[at(649, 250, 280), at(649, 250, -280)], feet=[at(924, 852, 172), at(924, 852, -172)], standAngle=1.15))
