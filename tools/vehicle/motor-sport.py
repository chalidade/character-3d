"""Sport motorbike with a full fairing. python3 motor-sport.py out.glb [merah|perak|biru]. Measured in pixels of the side view."""
import sys
from functools import partial
import numpy as np
from shapely.geometry import Polygon
import shape
from paint import plate as number
from shape import Build, box, curve, cut, inset, lathe, mapped, plate, tube, unit
from wheels import bolt, cables, cast, disc_brake, grip, lever, rod, spring, tyre

solid, panel = (partial(f, h=15) for f in (shape.solid, shape.panel))
B = Build(.00140, (718, 1057)); M = B.material; kind = sys.argv[2] if len(sys.argv) > 2 else "merah"
M("Paint", dict(merah=(.46, .012, .014), perak=(.42, .44, .46), biru=(.012, .045, .30))[kind], .26, .35 if kind != "merah" else .15, coat=1)
M("Second", dict(merah=(.80, .80, .78), perak=(.02, .022, .025), biru=(.78, .80, .82))[kind], .3, .1, coat=1)
M("Dark", (.028, .029, .032), .42, coat=.4); M("Plastic", (.020, .020, .022), .75); M("Seat", (.022, .022, .025), .7); M("Rubber", (.013, .013, .014), .93); M("Wheel", (.030, .031, .034), .35, .5); M("Steel", (.55, .56, .58), .28, .95)
M("Alloy", (.34, .35, .37), .42, .8); M("Engine", (.085, .087, .092), .5, .6); M("Seam", (.004, .004, .005), .9); M("Gold", (.62, .40, .10), .32, .85); M("Reflector", (.55, .58, .62), .18, .9); M("Headlight", (.85, .90, .97), .2, glow=(.55, .60, .68))
M("Taillight", (.60, .012, .015), .15, glow=(.45, .01, .01), coat=1); M("Amber", (.85, .30, .03), .2, glow=(.18, .05, 0), coat=1); M("Mirror", (.80, .84, .88), .03, 1); M("Screen", (.10, .16, .20), .1, glow=(.10, .26, .32)); M("Visor", (.030, .036, .042), .06, .2, coat=1); M("Plate", image=number("B 0077 SPT"), rough=.55)

R = 214; FW, RW = (225, 843, 0), (1208, 843, 0); HEAD, LOW = np.array([474., 330., 0]), np.array([372., 545., 0]); tilt = -np.arctan2(HEAD[0] - LOW[0], LOW[1] - HEAD[1])
B.node("Body"); B.node("Steering", HEAD, "Body", tilt=tilt); B.node("Steer", HEAD, "Steering", tilt=tilt); B.node("WheelFront", FW, "Steer", tilt=tilt); B.node("WheelRear", RW, "Body"); B.node("Stand", (800, 930, 0), "Body"); add = B.add
right = lambda m: m.mirror()

for node, c, wide in (("WheelFront", FW, 84), ("WheelRear", RW, 124)):
    add(node, "Rubber", tyre(c, R, wide, R * .72, seg=96)); add(node, "Wheel", cast(c, R * .73, wide, 5, twin=12))
for c, r, w, n in ((FW, 108, -46, "WheelFront"), (FW, 108, 46, "WheelFront"), (RW, 80, -60, "WheelRear")):
    d, hub = disc_brake(c, r, w); add(n, "Steel", d); add(n, "Engine", hub)

# --- upside down fork, mudguard, clip-on bars
ax = unit(HEAD - np.array(FW, float)); f0 = np.array(FW, float)
for s in (1, -1):
    o = np.array([0, 0, s * 76.]); add("Steer", "Steel", rod(f0 + ax * 40 + o, f0 + ax * 270 + o, 15)); add("Steer", "Gold", rod(f0 + ax * 235 + o, f0 + ax * 560 + o, 21)); add("Steer", "Dark", rod(f0 - ax * 26 + o, f0 + ax * 70 + o, 21), rod(f0 + o * .75, f0 + o * 1.28, 18))
    add("Steer", "Dark", solid(curve([(262, 762), (292, 752), (322, 792), (306, 836), (276, 826)], 5), 15, 8).move((0, 0, s * 62)))
    g0, g1 = np.array([486., 372, s * 98]), np.array([562., 392, s * 238]); d = unit(g1 - g0); add("Steer", "Steel", rod(g0 - d * 14, g1, 10)); add("Steer", "Rubber", grip(g0 + d * 52, g1, 17)); add("Steer", "Plastic", box(g0 + d * 34, (50, 40, 36), 8)); add("Steer", "Steel", lever(g0 + d * 40 + [-34, 0, 0], g1 + [-40, 4, -s * 6], 6.5)); add("Steer", "Alloy", rod(g1, g1 + d * 14, 15))
for t in (.62, .985):
    m = f0 * (1 - t) + HEAD * t; add("Steer", "Dark", box(m, (62, 26, 210), 9).turn((0, 0, 1), -np.arctan2(ax[0], -ax[1]), m))
fender = solid(curve([(60, 690), (110, 632), (190, 598), (270, 606), (340, 640), (398, 706), (420, 772), (398, 768), (352, 700), (290, 660), (212, 646), (130, 668), (88, 706)], 5, (0, 6, 7)), [(70, 690, 30), (200, 610, 56), (300, 620, 62), (400, 740, 50)], 16); add("Steer", "Paint", fender)
for s in (1, -1):
    add("Steer", "Dark", solid(curve([(210, 640), (300, 650), (300, 760), (262, 800), (236, 760)], 5), 8, 6).move((0, 0, s * 58)))

# --- engine, frame, belly
add("Body", "Engine", solid(curve([(520, 640), (700, 620), (860, 640), (900, 760), (860, 890), (640, 905), (540, 860), (500, 740)], 6), [(540, 660, 70), (540, 840, 80), (700, 640, 88), (700, 760, 116), (700, 890, 90), (880, 700, 80), (880, 840, 92)], 26)); [add("Body", "Alloy", lathe([(-34, 66), (0, 66), (12, 58), (12, 46), (4, 44), (4, 0)], (806, 782, s * 118), (0, 0, s), 40, 45)) for s in (1, -1)]
for i in range(6):
    add("Body", "Alloy", solid(curve([(560 + 4 * i, 560 + 17 * i), (690 + 4 * i, 548 + 17 * i), (692 + 4 * i, 556 + 17 * i), (562 + 4 * i, 568 + 17 * i)], 4, (0, 1, 2, 3)), 104, 4))
beam = [(500, 420, 84), (600, 480, 122), (740, 560, 134), (850, 640, 128), (880, 760, 112)]
for s in (1, -1):
    add("Body", "Alloy", tube([(u, v, s * w) for u, v, w in beam], [26, 32, 36, 34, 26], 14, .55, up=(0, 0, 1)))
arm = solid(curve([(850, 748), (960, 744), (1100, 790), (1230, 818), (1246, 868), (1180, 878), (1050, 850), (930, 826), (850, 820)], 6), [(860, 780, 24), (1240, 850, 18)], 12)
for s in (1, -1):
    add("Body", "Alloy", arm.move((0, 0, s * 88)))
add("Body", "Alloy", box((900, 784, 0), (90, 60, 170), 14)); add("Body", "Steel", rod((1208, 843, -118), (1208, 843, 118), 12)); add("Body", "Plastic", spring((905, 740, 0), (850, 560, 0), 34, 7, 9), rod((912, 770, 0), (845, 540, 0), 13))
add("Body", "Dark", solid(curve([(1010, 660), (1090, 618), (1210, 606), (1320, 640), (1300, 652), (1210, 628), (1100, 644), (1030, 690)], 6), 64, 10))
# chain on the left
q = np.linspace(0, 1, 2); add("Body", "Steel", tube([(866, 742, 104), (1206, 788, 104)], 6, 8), tube([(866, 806, 104), (1206, 898, 104)], 6, 8)); add("WheelRear", "Steel", lathe([(-3, 0), (-3, 58), (3, 58), (3, 0)], (1208, 843, 104), (0, 0, 1), 40))
# pipes and silencer at the right
add("Body", "Steel", right(tube([(560, 850, 60), (640, 930, 80), (860, 938, 100), (960, 900, 140), (1010, 850, 158)], 20, 14))); add("Body", "Dark", right(tube([(990, 868, 156), (1060, 812, 168), (1210, 742, 176), (1262, 716, 176)], [30, 46, 46, 38], 20, .8, up=(0, 1, 0)))); add("Body", "Steel", right(lathe([(0, 36), (10, 36), (12, 28), (-20, 26), (-20, 0)], (1262, 716, 176), (1, -.5, 0), 24)))
add("Body", "Dark", solid(curve([(470, 800), (560, 850), (720, 880), (862, 868), (900, 890), (840, 934), (640, 948), (520, 926), (462, 862)], 6, (3, 4)), [(480, 850, 40), (600, 860, 80), (600, 930, 60), (860, 870, 70), (860, 930, 50)], 26))

# --- fairing
F_ = curve([(196, 452), (238, 400), (318, 344), (400, 306), (470, 318), (540, 380), (590, 440), (640, 520), (600, 560), (560, 600), (580, 690), (630, 770), (740, 830), (880, 846), (912, 880), (860, 926), (700, 946), (560, 916), (470, 838), (420, 742), (398, 640), (372, 566), (300, 536), (232, 500)], 6, (0, 12, 13))
fair = solid(F_, [(200, 452, 20), (240, 440, 74), (320, 400, 128), (420, 420, 158), (520, 440, 166), (480, 640, 158), (560, 780, 140), (560, 900, 96), (720, 840, 128), (720, 930, 84), (880, 880, 84)], 44, p=2.6, folds=[([(214, 462), (330, 440), (460, 500), (560, 560)], 9, 40)])
vent, seam, fair = inset(fair, curve([(430, 560), (520, 574), (536, 640), (560, 720), (500, 700), (452, 640)], 5, (0, 1, 3)), "side", None, 3, sink=26); add("Body", "Seam", seam); add("Body", "Plastic", vent)
band, fair = cut(fair, [(196, 470), (330, 448), (470, 520), (650, 600), (650, 540), (560, 470), (420, 410), (300, 410)], "side", None); add("Body", "Second", band.grow(.6)) if kind != "perak" else add("Body", "Second", band.grow(.6))
lamp, seam, fair = inset(fair, curve([(204, 448), (250, 408), (330, 384), (344, 398), (300, 430), (236, 458)], 5, (0, 2, 3, 5)), "side", None, 3, sink=4); add("Body", "Seam", seam); led, lamp = cut(lamp, [(204, 440), (320, 392), (350, 384), (344, 402), (250, 436), (210, 456)], "side", None); add("Body", "Headlight", led.grow(1)); add("Body", "Reflector", lamp)
add("Body", "Paint", fair)
scr = solid(curve([(318, 342), (360, 286), (430, 236), (492, 226), (500, 238), (486, 310), (470, 326), (400, 312)], 5, (0, 4, 6)), [(320, 340, 70), (400, 280, 92), (490, 240, 84), (470, 320, 110)], 40, p=2.2); add("Body", "Visor", scr)
add("Body", "Dark", box((468, 330, 0), (30, 60, 130), 8).turn((0, 0, 1), -.5, (468, 330, 0))); add("Body", "Screen", box((486, 326, 0), (3, 42, 96), 1).turn((0, 0, 1), -.5, (468, 330, 0)))
for s in (1, -1):                                              # mirrors stand on the fairing
    add("Body", "Dark", tube([(396, 316, s * 100), (398, 270, s * 160), (412, 246, s * 206)], [9, 8, 8], 10)); o = curve(np.array([(184, 254), (194, 226), (250, 214), (280, 228), (274, 256), (222, 268)], float) * [s, 1], 5); c = o.mean(0)
    add("Body", "Dark", panel(o, lambda q, c=c: 404 + .0014 * ((q - c) ** 2).sum(1), 24, 20, 14, plane="front", both=False)); add("Body", "Mirror", panel(Polygon(o).buffer(-6), lambda q, c=c: 429.5 + .0014 * ((q - c) ** 2).sum(1), 3, 4, 1, plane="front", both=False)); add("Body", "Amber", tube([(330, 470, s * 128), (344, 472, s * 166), (356, 474, s * 184)], [8, 11, 3], 10, .6, up=(0, 1, 0)))

# --- tank, seat, tail
tank = solid(curve([(500, 372), (560, 330), (640, 304), (724, 310), (790, 352), (832, 420), (846, 478), (780, 500), (680, 520), (600, 500), (540, 450)], 6, (0,)), [(520, 380, 86), (620, 340, 132), (720, 380, 140), (800, 440, 96), (840, 470, 78), (640, 500, 128)], 60, p=2.5, folds=[([(560, 430), (680, 418), (800, 470)], 10, 36)])
add("Body", "Paint", tank); add("Body", "Steel", lathe([(0, 38), (6, 38), (9, 32), (9, 0)], (642, 303, 0), unit([.02, -1, 0]), 32))
add("Body", "Seat", solid(curve([(800, 470), (840, 436), (900, 430), (980, 418), (1010, 398), (1022, 420), (990, 470), (900, 492), (816, 494)], 5), [(820, 440, 66), (820, 490, 78), (900, 430, 92), (900, 490, 100), (1010, 400, 72), (1010, 470, 80)], 24)); tail = solid(curve([(836, 494), (980, 474), (1024, 402), (1120, 360), (1240, 322), (1300, 318), (1286, 346), (1200, 400), (1120, 450), (1010, 520), (920, 560), (860, 548)], 6, (5, 6)), [(860, 520, 96), (1000, 470, 100), (1120, 400, 74), (1290, 326, 34)], 26, p=2.4)
add("Body", "Paint", tail); add("Body", "Seat", solid(curve([(1026, 404), (1080, 366), (1180, 334), (1200, 344), (1120, 384), (1040, 418)], 5), [(1040, 400, 66), (1190, 340, 42)], 14))
add("Body", "Taillight", solid(curve([(1262, 352), (1302, 320), (1310, 324), (1284, 366)], 5, (0, 1, 2, 3)), [(1270, 356, 44), (1305, 322, 30)], 8)); add("Body", "Dark", solid(curve([(920, 556), (1060, 500), (1170, 440), (1180, 460), (1080, 540), (960, 600)], 6), 62, 14))
add("Body", "Plastic", solid(curve([(1180, 420), (1230, 390), (1290, 470), (1372, 596), (1356, 604), (1270, 510)], 6, (0, 1, 3, 4)), [(1200, 420, 44), (1360, 600, 30)], 10)); pt = (1330, 560, 0); add("Body", "Plastic", box((1345, 560, 0), (8, 82, 146), 3).turn((0, 0, 1), -.62, pt)); add("Body", "Plate", mapped(box((1352, 560, 0), (4, 70, 176), 0), "front", (88, 525, -88, 595)).turn((0, 0, 1), -.62, pt))
for s in (1, -1):
    add("Body", "Amber", tube([(1272, 452, s * 40), (1280, 452, s * 78), (1286, 452, s * 92)], [7, 10, 3], 10, .6, up=(0, 1, 0))); add("Body", "Alloy", tube([(868, 700, s * 124), (900, 728, s * 146), (936, 744, s * 160)], [12, 12, 9], 10), rod((930, 742, s * 150), (940, 744, s * 214), 10)); add("Body", "Dark", solid(curve([(840, 640), (900, 620), (926, 700), (930, 760), (880, 740)], 5), 6, 6).move((0, 0, s * 140)))
    add("Body", "Alloy", tube([(1010, 540, s * 70), (1030, 600, s * 104), (1060, 648, s * 124)], [9, 9, 8], 8), rod((1060, 648, s * 118), (1064, 650, s * 170), 8))
add("Body", "Plastic", cables([(500, 380, -110), (440, 420, -80), (380, 560, -84), (300, 760, -90)], [(500, 380, 110), (440, 430, 70), (520, 500, 40)], r=4.5)); add("Stand", "Engine", tube([(800, 930, 96), (890, 942, 118), (996, 956, 134)], [10, 8, 8], 10), box((1008, 958, 136), (38, 10, 30), 4))

at = lambda *q: [round(float(x), 4) for x in B.m(q)[0]]
B.save(sys.argv[1], dict(kind="motorbike", wheelRadius=[round(R * B.k, 4)] * 2, wheelbase=round((RW[0] - FW[0]) * B.k, 3), seat=at(890, 432, 0), pillion=at(1110, 352, 0), lean=.42, grips=[at(552, 389, 196), at(552, 389, -196)], feet=[at(936, 744, 190), at(936, 744, -190)], standAngle=1.15))
