"""Green underbone motorbike of a delivery rider: insulated box on the rack with a backrest for the passenger. Measured in pixels of the side view, enlarged four times.
With `sate` as second word: the same bike in black, with a satay seller's wooden chest and glass case on the rack."""
import sys
from functools import partial
import numpy as np
from shapely.geometry import Polygon
import shape
from paint import plate as number
from shape import Build, box, curve, cut, inset, lathe, mapped, tube, unit
from wheels import bolt, cables, cast, disc_brake, grip, lever, rod, spring, tyre

SATE = sys.argv[2:] == ["sate"]
solid, panel = (partial(f, h=15) for f in (shape.solid, shape.panel))
B = Build(.0013, (750, 1036))
M = B.material
M("Paint", (.13, .43, .035) if not SATE else (.030, .032, .038), .32, coat=1)
M("Dark", (.032, .034, .040), .45, coat=.4)
M("Plastic", (.020, .020, .022), .75)
M("Seat", (.024, .024, .027), .7)
M("Rubber", (.013, .013, .014), .93)
M("Wheel", (.022, .022, .025), .4, .4)
M("Line", (.16, .55, .04) if not SATE else (.30, .31, .33), .4)
M("Steel", (.52, .53, .55), .32, .95)
M("Tube", (.13, .13, .14), .45, .7)
M("Alloy", (.40, .41, .43), .40, .85)
M("Engine", (.075, .078, .085), .5, .6)
M("Seam", (.004, .004, .005), .9)
M("White", (.72, .78, .70), .4, coat=.5)
M("Gold", (.62, .42, .14), .35, .85)
M("Case", (.15, .46, .045), .72)                               # tarpaulin of the box
M("Strap", (.018, .018, .020), .85)
M("Reflector", (.60, .63, .68), .18, .9)
M("Headlight", (.85, .90, .97), .2, glow=(.55, .60, .68))
M("Taillight", (.60, .012, .015), .15, glow=(.45, .01, .01), coat=1)
M("Amber", (.85, .30, .03), .2, glow=(.18, .05, 0), coat=1)
M("Mirror", (.80, .84, .88), .03, 1)
M("Screen", (.10, .16, .15), .1, glow=(.12, .26, .22))
M("Plate", image=number("B 0077 OJK" if not SATE else "M 0088 STE"), rough=.55)

FW, RW, R = (255, 821, 0), (1248, 821, 0), 215
HEAD = np.array([592., 262., 0]); LOW = np.array([400., 620., 0])
tilt = -np.arctan2(HEAD[0] - LOW[0], LOW[1] - HEAD[1])
B.node("Body")
B.node("Steering", HEAD, "Body", tilt=tilt)
B.node("Steer", HEAD, "Steering", tilt=tilt)
B.node("WheelFront", FW, "Steer", tilt=tilt)
B.node("WheelRear", RW, "Body")
B.node("Stand", (940, 905, 0), "Body")
add = B.add
sym = lambda *p: np.array(list(p) + [(-x, y) for x, y in p[::-1] if abs(x) > 1e-6], float)
right = lambda m: m.mirror()


def stripes(base, m, *areas):
    for mat, o in areas:
        s, m = cut(m, o, "side", None); add("Body", mat, s.grow(.6))
    add("Body", base, m)


for node, c, wide in (("WheelFront", FW, 66), ("WheelRear", RW, 78)):
    add(node, "Rubber", tyre(c, R, wide, R * .76, seg=88)); add(node, "Wheel", cast(c, R * .77, wide))
    add(node, "Line", lathe([(wide * .425, R * .765), (wide * .435, R * .755), (wide * .425, R * .735)], c, seg=72).both())
for node, c, r, w in (("WheelFront", FW, 88, -46), ("WheelRear", RW, 68, -50)):
    disc, hub = disc_brake(c, r, w); add(node, "Steel", disc); add(node, "Engine", hub)

# --- fork, fender, handlebar -------------------------------------------------------------
top = np.array([384., 600., 0]); low = np.array(FW, float)
for s in (1, -1):
    o = np.array([0, 0, s * 62.])
    add("Steer", "Steel", rod(top + o - (low - top) * .2, top + (low - top) * .45 + o, 13)); add("Steer", "Dark", tube([top + (low - top) * .32 + o, top + (low - top) * .6 + o, low + o], [20, 18, 19], 16), rod(low + o * .8, low + o * 1.28, 21)); add("Steer", "Steel", bolt(low + o * 1.28, 12, (0, 0, s)))
add("Steer", "Steel", rod(low - [0, 0, 74], low + [0, 0, 74], 8), tube([LOW - unit(LOW - HEAD) * 20, HEAD], 20)); add("Steer", "Dark", box((394, 596, 0), (42, 34, 150), 8).turn((0, 0, 1), .5, (394, 596, 0)))
add("Steer", "Gold", solid(curve([(314, 812), (348, 804), (366, 830), (346, 856), (318, 850)], 5), 16, 10).move((0, 0, -58)))
add("Steer", "Paint", solid(curve([(106, 613), (150, 570), (230, 530), (300, 514), (366, 518), (402, 556), (426, 592), (398, 656), (326, 678), (320, 622), (300, 594), (220, 596)], 5, (0, 7, 8)), [(112, 610, 22), (200, 565, 42), (320, 550, 50), (360, 650, 58)], 24, p=2.7, folds=[([(120, 605), (230, 555), (330, 545), (400, 590)], 6, 26), ([(380, 545), (340, 670)], 5, 24)]))
add("Steer", "Plastic", solid(curve([(420, 610), (456, 640), (492, 702), (512, 800), (514, 868), (496, 862), (470, 760), (428, 690)], 5, (4,)), 42, 14))
nac = solid(curve([(432, 304), (446, 262), (466, 222), (536, 172), (600, 212), (644, 252), (636, 288), (602, 372), (552, 348), (546, 314), (506, 314)], 6, (0, 7)), [(440, 290, 44), (480, 250, 80), (560, 230, 84), (630, 260, 72), (580, 340, 46)], 32, p=2.7, folds=[([(470, 290), (520, 230), (620, 225)], 8, 34)])
lens, seam, nac = inset(nac, curve(sym((0, 226), (58, 232), (74, 254), (54, 296), (0, 306)), 5), "front", -1, 3); add("Steer", "Seam", seam); led, lens = cut(lens, Polygon(sym((0, 252), (52, 256), (46, 284), (0, 290))), "front", -1); add("Steer", "Headlight", led.grow(1)); add("Steer", "Reflector", lens)
vis, seam, nac = inset(nac, curve(sym((0, 178), (40, 182), (54, 206), (30, 220), (0, 220)), 5), "front", -1, 2); add("Steer", "Dark", vis); add("Steer", "Seam", seam); add("Steer", "Paint", nac)
t_ = (588, 204, 0); add("Steer", "Plastic", box((588, 206, 0), (70, 14, 104), 5).turn((0, 0, 1), .6, t_)); add("Steer", "Screen", box((588, 198, 0), (50, 3, 78), 1).turn((0, 0, 1), .6, t_))
for s in (1, -1):
    m = solid(curve([(510, 262), (546, 232), (596, 232), (612, 254), (588, 282), (528, 288)], 5), 56, 18, p=3).move((0, 0, s * 108)); m.p[:, 0] += .16 * (np.abs(m.p[:, 2]) - 60); add("Steer", "Paint", m)
    add("Steer", "Amber", box((512, 262, s * 104), (18, 20, 46), 6))
    g0, g1 = np.array([588., 256, s * 166]), np.array([642., 262, s * 284]); d = unit(g1 - g0)
    add("Steer", "Steel", rod(g0 - d * 30, g1, 9)); add("Steer", "Plastic", box((582, 254, s * 164), (54, 46, 48), 9)); add("Steer", "Rubber", grip(g0 + d * 22, g1, 17)); add("Steer", "Steel", lever((552, 270, s * 172), (574, 280, s * 280), 6.5))
    add("Steer", "Dark", rod((566, 222, s * 134), (566, 190, s * 134), 11), tube([(566, 196, s * 134), (570, 150, s * 142), (584, 116, s * 196)], 7, 10))
    o = curve(np.array([(170, 122), (184, 78), (236, 58), (288, 66), (300, 96), (264, 138), (200, 146)], float) * [s, 1], 5); c = o.mean(0)
    add("Steer", "Dark", panel(o, lambda q, c=c: 584 + .0016 * ((q - c) ** 2).sum(1), 24, 20, 14, plane="front", both=False)); add("Steer", "Mirror", panel(Polygon(o).buffer(-6), lambda q, c=c: 609.5 + .0016 * ((q - c) ** 2).sum(1), 3, 4, 1, plane="front", both=False))
# phone in its holder, and the charging cable
add("Steer", "Plastic", rod((600, 206, 0), (606, 176, 0), 8)); add("Steer", "Plastic", box((608, 158, 0), (14, 104, 58), 5).turn((0, 0, 1), -.45, (608, 158, 0))); add("Steer", "Screen", box((616, 158, 0), (2, 92, 48), 0).turn((0, 0, 1), -.45, (608, 158, 0)))
add("Steer", "Plastic", cables([(550, 270, -150), (500, 330, -90), (440, 560, -70), (420, 700, -92), (340, 800, -70)], [(550, 270, 150), (510, 340, 90), (430, 520, 50)], [(612, 206, 0), (640, 236, 20), (636, 268, 40)], r=4.5))

# --- front body and leg shield ----------------------------------------------------------------
mask = solid(curve([(312, 494), (344, 440), (400, 386), (460, 342), (506, 321), (552, 342), (530, 384), (470, 440), (416, 478), (350, 494)], 6, (0, 5)), [(316, 490, 34), (360, 460, 82), (420, 430, 112), (510, 350, 84)], 34, p=2.6, folds=[([(325, 485), (420, 410), (530, 350)], 9, 40)])
lens, seam, mask = inset(mask, curve([(334, 484), (398, 430), (464, 394), (440, 428), (396, 474), (350, 490)], 5, (0, 2, 4)), "side", None, 3, sink=2); add("Body", "Seam", seam); led, lens = cut(lens, [(345, 484), (400, 446), (440, 416), (446, 424), (396, 466), (352, 490)], "side", None); add("Body", "Headlight", led.grow(1)); add("Body", "Reflector", lens); add("Body", "Paint", mask)
pf = (386, 366, 0); add("Body", "Plastic", rod((396, 372, 30), (420, 392, 30), 6).both()); add("Body", "Plastic", box((390, 370, 0), (8, 52, 150), 3).turn((0, 0, 1), .7, pf)); add("Body", "Plate", mapped(box((384, 370, 0), (4, 70, 178), 0), "front", (-89, 335, 89, 405)).turn((0, 0, 1), .7, pf))
wing = solid(curve([(344, 496), (416, 478), (470, 440), (548, 346), (602, 372), (564, 460), (590, 520), (560, 560), (566, 650), (598, 722), (566, 830), (526, 904), (520, 800), (500, 692), (432, 592), (384, 522)], 6, (0, 4, 11)), [(350, 496, 60), (420, 500, 122), (470, 470, 124), (560, 400, 66), (500, 600, 148), (540, 720, 152), (530, 880, 142)], 30, p=2.7, folds=[([(410, 490), (490, 560), (560, 720), (540, 870)], 9, 40)])
stripes("Dark", wing, ("White", [(414, 520), (490, 508), (498, 522), (424, 536)]), ("Line", [(424, 538), (498, 524), (504, 544), (448, 556)]))
body = solid(curve([(506, 496), (560, 522), (640, 602), (700, 646), (760, 656), (850, 606), (1000, 540), (1052, 532), (1000, 590), (930, 648), (850, 690), (770, 722), (702, 760), (666, 800), (684, 868), (620, 886), (528, 902), (564, 830), (600, 720), (566, 650), (522, 560)], 6, (0, 14, 16)),
             [(520, 510, 118), (560, 600, 134), (600, 720, 140), (590, 870, 136), (650, 660, 104), (740, 690, 84), (860, 640, 98), (1020, 550, 118), (680, 840, 118)], 28, p=2.7, folds=[([(600, 715), (720, 680), (880, 620), (1030, 545)], 8, 34)])
vent, seam, body = inset(body, curve([(548, 612), (600, 632), (654, 668), (644, 690), (606, 700), (574, 656)], 5, (0,)), "side", None, 3, sink=9); add("Body", "Plastic", vent); add("Body", "Seam", seam); stripes("Paint", body, ("White", [(790, 652), (960, 566), (1016, 548), (960, 580), (800, 660)]))
add("Body", "Steel", bolt((624, 850, 142), 9, (0, 0, 1)).both())
sp = np.array([(604, 340, 0), (584, 400, 0), (566, 462, 0), (590, 524, 0), (640, 584, 0), (700, 624, 0), (760, 630, 0), (850, 596, 0)], float); add("Body", "Dark", tube(sp, [36, 40, 42, 40, 38, 38, 40, 46], 18, .6, up=(.5, -.86, 0)))
add("Body", "Seam", lathe([(0, 16), (6, 16), (8, 11), (3, 10), (3, 0)], (588, 404, -26), unit([1, .3, 0]), 20))

# --- rear body, seat -----------------------------------------------------------------------
rear = solid(curve([(798, 522), (1000, 512), (1150, 474), (1290, 436), (1400, 408), (1472, 402), (1466, 424), (1400, 492), (1250, 552), (1160, 612), (1060, 646), (940, 654), (840, 700), (760, 728), (766, 700), (850, 640), (820, 600), (822, 570)], 6, (0, 5, 6, 13)), [(815, 560, 66), (1000, 560, 114), (1150, 530, 120), (1300, 480, 100), (1450, 420, 48), (800, 705, 74), (950, 640, 104)], 32, p=2.6, folds=[([(860, 650), (1000, 600), (1200, 530), (1440, 430)], 8, 34)])
stripes("Dark", rear, ("White", [(1040, 540), (1280, 474), (1200, 500), (1060, 548)]), ("Paint", [(926, 640), (1000, 590), (1044, 542), (1060, 548), (1200, 500), (1280, 474), (1200, 520), (1080, 584), (964, 640)]))
add("Body", "Dark", panel(curve([(740, 734), (800, 712), (940, 656), (1050, 642), (1080, 656), (1000, 706), (930, 760), (800, 752)], 6, (0,)), [(760, 735, 88), (800, 752, 88), (900, 680, 108), (930, 750, 100), (1000, 700, 106), (1060, 650, 106)], 30, 14, 12, folds=[([(790, 740), (1050, 660)], 7, 26)]))
seat = solid(curve([(781, 508), (800, 464), (840, 433), (1000, 435), (1060, 426), (1112, 409), (1250, 402), (1326, 404), (1290, 438), (1160, 480), (1010, 522), (792, 526)], 6, (7,)), [(800, 490, 48), (900, 470, 92), (1060, 460, 112), (1200, 430, 104), (1310, 410, 84)], 34, p=2.5, folds=[([(1060, 500), (1090, 440), (1120, 412)], 6, 26)]); add("Body", "Seat", seat)
add("Body", "Reflector", solid(curve([(1360, 470), (1424, 436), (1412, 482), (1390, 494)], 5, (0, 1, 2, 3)), [(1370, 470, 88), (1420, 450, 72)], 9)); add("Body", "Taillight", solid(curve([(1412, 474), (1456, 412), (1482, 414), (1438, 488)], 5, (0, 1, 2, 3)), [(1420, 470, 70), (1465, 416, 44)], 10))
add("Body", "Plastic", solid(curve([(1220, 566), (1300, 536), (1392, 498), (1420, 560), (1482, 650), (1546, 726), (1512, 716), (1430, 632), (1370, 562), (1320, 552), (1240, 576)], 6, (0, 5)), [(1250, 560, 80), (1390, 530, 58), (1480, 660, 40), (1540, 720, 26)], 16))
pt = (1470, 600, 0); add("Body", "Plastic", box((1470, 604, 0), (8, 84, 140), 3).turn((0, 0, 1), -.62, pt)); add("Body", "Plate", mapped(box((1476.5, 604, 0), (4, 72, 178), 0), "front", (89, 568, -89, 640)).turn((0, 0, 1), -.62, pt))
for s in (1, -1):
    add("Body", "Plastic", rod((1412, 520, s * 30), (1416, 520, s * 72), 8)); add("Body", "Amber", tube([(1416, 520, s * 68), (1418, 520, s * 80), (1422, 520, s * 122), (1424, 520, s * 130)], [6, 16, 13, 3], 12, .7, up=(0, 1, 0)))

# --- rack, box, backrest ---------------------------------------------------------------------
for s in (1, -1):
    add("Body", "Tube", tube([(1172, 478, s * 112), (1290, 448, s * 104), (1344, 440, s * 98), (1400, 384, s * 98)], 9, 10), tube([(1176, 476, s * 112), (1240, 392, s * 104), (1270, 386, s * 104), (1400, 380, s * 104), (1528, 368, s * 100)], 10, 10), tube([(1236, 392, s * 60), (1222, 350, s * 60), (1220, 270, s * 60)], 10, 10))
add("Body", "Tube", *[rod((u, 390 - .085 * (u - 1240), -106), (u, 390 - .085 * (u - 1240), 106), 8) for u in (1240, 1330, 1430, 1526)])
if not SATE:
    bx = (1380, 245, 0); W = 158; T = lambda m: m.turn((0, 0, 1), -.05, bx)
    add("Body", "Case", T(box((1380, 272, 0), (280, 200, 2 * W), 14)), T(box((1380, 140, 0), (292, 62, 2 * W + 12), 16))); add("Body", "Strap", T(box((1380, 172, 0), (298, 14, 2 * W + 16), 5)))
    for u in (1306, 1452):
        q = [(u, 106, 0), (u, 106, W + 2), (u, 114, W + 11), (u, 178, W + 13), (u, 186, W + 6), (u, 370, W + 5), (u, 378, W - 10), (u, 378, 0)]
        p = np.array(q + [(a, b, -w) for a, b, w in q[-2:0:-1]] + q[:1], float); add("Body", "Strap", T(sum((box(((p[i] + p[i + 1]) / 2), (24, np.ptp(p[i:i + 2, 1]) + 6, np.ptp(p[i:i + 2, 2]) + 6), 2) for i in range(1, len(p) - 1)), box((u, 106, 0), (24, 6, 2 * W), 2))))
    for s in (1, -1):                                                 # flap pocket and reflective strip
        add("Body", "Strap", T(tube([(1318, 208, s * (W + 1)), (1380, 238, s * (W + 1)), (1440, 208, s * (W + 1))], 3, 6))); add("Body", "White", T(box((1380, 330, s * (W + 2)), (116, 14, 4), 0)))
    add("Body", "Strap", T(tube([(1385, 110, -44), (1385, 92, -30), (1385, 92, 30), (1385, 110, 44)], 7, 8))); add("Body", "White", T(box((1522, 300, 0), (4, 16, 240), 1)))
    add("Body", "Seat", box((1218, 280, 0), (38, 130, 214), 16)); add("Body", "Seam", box((1201, 280, 0), (6, 96, 168), 3))
else:
    sys.path.insert(0, __file__.rsplit("/", 1)[0] + "/../building")
    from PIL import Image, ImageDraw, ImageFont
    from bagian import BLACK
    from perabot import wood
    from shape import Mesh
    M("Kayu", image=wood((156, 98, 58), seed=4), rough=.65); M("KayuTua", image=wood((108, 64, 40), seed=6), rough=.7); M("Kaca", (.80, .88, .90), .05, coat=1, alpha=.22, double=True); M("Sate", (.36, .115, .045), .5, coat=.3); M("Tusuk", (.70, .52, .30), .7); M("Ketupat", image=Image.fromarray((np.kron(np.indices((8, 8)).sum(0) % 2, np.ones((32, 32)))[..., None] * [34, 34, 14] + [128, 158, 72]).astype(np.uint8)), rough=.7); M("Daun", (.13, .30, .06), .6); M("Baki", (.55, .57, .58), .35, .8)
    im = Image.new("RGB", (640, 420), (238, 206, 150)); q = ImageDraw.Draw(im); q.rectangle((14, 14, 626, 406), outline=(120, 60, 36), width=10)
    for y, t, n in ((130, "SATE", 170), (270, "KELILING", 112), (356, "10 TUSUK 15 RIBU", 50)):
        q.text((320, y), t, (170, 40, 30) if n > 60 else (80, 50, 36), ImageFont.truetype(BLACK, n), "mm")
    M("Papan", image=im, rough=.6); W, u0, u1, v0, v1, top = 188, 1236, 1524, 374, 172, -24; um, ul = (u0 + u1) / 2, u1 - u0; b = lambda m, a0, a1, c0, c1, d0, d1, r=2: add("Body", m, box(((a0 + a1) / 2, (c0 + c1) / 2, (d0 + d1) / 2), (abs(a1 - a0), abs(c1 - c0), abs(d1 - d0)), r))
    grain = lambda m, k: Mesh(m.p, m.t, m.n, np.stack([(m.p[:, 0] + m.p[:, 2]) / 420 + k, m.p[:, 1] / 420], 1))
    for c, z in (((um, (v0 + v1) / 2, 0), (ul, v0 - v1, 2 * W)),):
        add("Body", "Kayu", grain(box(c, z, 3), 0))
    for u in (u0 + 8, u1 - 8):                                          # posts and rails round the chest
        for s in (1, -1):
            add("Body", "KayuTua", grain(box((u, (v0 + v1) / 2, s * (W - 6)), (24, v0 - v1 + 4, 20), 2), .3))
    for v in (v0 - 8, v1 + 6):
        add("Body", "KayuTua", grain(box((um, v, 0), (ul + 10, 18, 2 * W + 10), 3), .6))
    b("KayuTua", u1 - 4, u1 + 4, 214, 344, -2, 2); [add("Body", "Steel", rod((u1 + 2, 280, s * 14), (u1 + 14, 280, s * 14), 6)) for s in (1, -1)]
    # the glass case with skewers on two trays
    for u in (u0 + 6, u1 - 6):
        for s in (1, -1):
            b("KayuTua", u - 6, u + 6, top, v1, s * W - 6, s * W + 6, 1)
    for s in (1, -1):
        add("Body", "Kaca", box((um, (top + v1) / 2, s * (W - 1)), (ul - 20, v1 - top, 2), 0)); b("KayuTua", u0, u1, top - 6, top + 8, s * W - 7, s * W + 7, 1)
    for u in (u0 + 4, u1 - 4):
        add("Body", "Kaca", box((u, (top + v1) / 2, 0), (2, v1 - top, 2 * W - 14), 0)); b("KayuTua", u - 6, u + 6, top - 6, top + 8, -W, W, 1)
    add("Body", "KayuTua", grain(box((um - 60, top - 4, 0), (ul - 120, 10, 2 * W + 16), 2), .1)); b("Baki", u0 + 14, u1 - 14, 74, 79, -W + 12, W - 12, 0); g = np.random.default_rng(4)
    for v in (166, 72):                                                 # skewers side by side, in two layers
        b("Daun", u0 + 20, u1 - 20, v - 3, v, -W + 16, W - 16, 0)
        for l in range(2):
            for i in range(13 - l):
                w = (-6 + i + l * .5) * 25; o = g.uniform(-10, 10); y = v - 13 - l * 17; add("Body", "Tusuk", rod((u0 + 24 + o, y, w), (u1 - 34 + o, y, w), 2.4)); [add("Body", "Sate", box((u0 + 118 + o + 29 * n, y, w), (24, 14, 18), 0).turn((1, 0, 0), g.uniform(-.3, .3), (0, y, w))) for n in range(4)]
    # its name at both sides, rice cakes in woven leaves hanging at the back corner
    for s in (1, -1):
        p = box((um, 268, s * (W + 9)), (236, 158, 6), 0); add("Body", "Papan", mapped(p, "side", (um - 118, 189, um + 118, 347) if s > 0 else (um + 118, 189, um - 118, 347)))
    p = box((u1 + 9, 268, 100), (6, 100, 150), 0); add("Body", "Papan", mapped(p, "front", (175, 218, 25, 318)))
    for i, (a, v, w) in enumerate(((8, 32, 150), (22, 74, 182), (8, 86, 120), (30, 122, 152), (8, 142, 198), (10, 160, 116))):
        c = np.array([u1 + 22 + a * .6, v, w - 60.]); m = box(c, (26, 42, 42), 0).turn((1, 0, 0), .785, c); add("Body", "Ketupat", Mesh(m.p, m.t, m.n, np.stack([(m.p[:, 2] + m.p[:, 1]) / 60, (m.p[:, 1] - m.p[:, 2]) / 60], 1))); add("Body", "Daun", tube([(u1 + 4, top + 6, 95), (u1 + 24, top + 26, 95 + (w - 155) * .3), c - [0, 30, 0]], 3, 5))

# --- engine, exhaust, rear wheel ---------------------------------------------------------------
add("Body", "Engine", solid(curve([(690, 790), (740, 745), (850, 738), (900, 780), (900, 860), (850, 890), (720, 880), (682, 850)], 6), 82, 20), rod((600, 830, 0), (700, 815, 0), 40))
add("Body", "Engine", *[box((612 + 11 * i, 828, 0), (5, 92, 126), 2) for i in range(7)])
for s in (1, -1):
    m = panel(curve([(690, 792), (736, 750), (850, 744), (892, 786), (892, 856), (850, 884), (724, 878), (686, 846)], 6), 114, 38, 14, 12, both=False); add("Body", "Engine", m if s > 0 else right(m))
    m = lathe([(-10, 62), (6, 62), (13, 55), (13, 46), (8, 44), (8, 24), (12, 20), (12, 0)], (752, 816, 112), seg=40, sharp=40); add("Body", "Engine", m if s > 0 else right(m)); add("Body", "Steel", *[bolt((u, v, s * 115), 6, (0, 0, s)) for u, v in ((704, 780), (858, 762), (880, 846), (712, 862), (820, 874))])
    add("Body", "Tube", tube([(690, 850, s * 96), (706, 872, s * 118), (740, 918, s * 130), (820, 924, s * 132), (900, 918, s * 126), (930, 890, s * 100)], 11, 10)); add("Body", "Rubber", rod((820, 900, s * 134), (820, 900, s * 214), 14)); add("Body", "Tube", rod((820, 912, s * 110), (820, 902, s * 140), 9))
    add("Body", "Dark", tube([(900, 806, s * 74), (1060, 812, s * 82), (1200, 820, s * 82), (1262, 821, s * 82)], [20, 21, 19, 16], 12, .6, up=(0, 0, 1))); add("Body", "Steel", bolt((1248, 821, s * 92), 13, (0, 0, s)))
    a, b = np.array([1174., 596, s * 104]), np.array([1214., 748, s * 98]); b2 = np.array([1226., 800, s * 94]); add("Body", "Plastic", spring(a + (b - a) * .1, a + (b - a) * .92, 20, 8, 5.5), rod(a - [0, 8, 0], a + (b - a) * .1, 18)); add("Body", "Steel", rod(a, b2, 8), rod(b, b2, 14), lathe([(-8, 13), (8, 13), (11, 8), (11, 0)], a, (0, 0, s), 18))
    m = panel(Polygon([(1000, 698), (1044, 654), (1066, 662), (1112, 744), (1092, 772), (1072, 752)]).buffer(-6).buffer(6).difference(Polygon([(1030, 700), (1058, 690), (1086, 740), (1076, 742)])), 116, 14, 5, 4, both=False); add("Body", "Alloy", m if s > 0 else right(m)); add("Body", "Rubber", rod((1050, 684, s * 116), (1050, 684, s * 186), 13))
add("Body", "Steel", rod(np.array(RW) - [0, 0, 92], np.array(RW) + [0, 0, 92], 8))
add("Body", "Tube", tube([(660, 796, 128), (720, 846, 132), (800, 858, 134), (890, 838, 134)], 7, 8)); add("Body", "Rubber", rod((660, 796, 124), (660, 796, 170), 10))
add("Body", "Tube", tube([(870, 860, -118), (910, 846, -140), (930, 800, -146), (950, 756, -150), (898, 736, -154)], [12, 10, 9, 9, 9], 10)); add("Body", "Rubber", tube([(940, 752, -150), (892, 733, -155)], 12, 10))
add("Body", "Tube", right(tube([(600, 868, 10), (616, 900, 40), (720, 906, 92), (880, 900, 118), (980, 868, 132)], [15, 15, 15, 16, 24], 14)))
c0, c1 = np.array([975., 870, 134]), np.array([1376., 738, 146]); ax = unit(c1 - c0)
add("Body", "Engine", right(tube([c0, c0 + ax * 50, c0 + ax * 116], [24, 28, 38], 24)))
can = tube([c0 + ax * 104, c0 + ax * 116, c0 + ax * 230, c0 + ax * 362], [38, 42, 47, 46], 28, .9, up=(0, 0, 1)); add("Body", "Alloy", right(can)); add("Body", "Engine", right(lathe([(-12, 47), (6, 48), (34, 42), (46, 34), (46, 20), (20, 16), (20, 0)], c0 + ax * 362, ax, 28)))
add("Body", "Seam", right(tube([c0 + ax * 170 + [0, 8, 43], c0 + ax * 216 + [0, -10, 45]], [3, 7], 8, .4, up=(0, 0, 1)))); add("Body", "Steel", right(bolt(c0 + ax * 330 + [0, -4, 42], 10, (0, 0, 1))))
add("Body", "Dark", panel(curve([(910, 772), (1080, 762), (1230, 752), (1290, 772), (1320, 814), (1280, 796), (1220, 786), (1080, 798), (910, 806)], 6, (0, 8)), 62, 22, 7, 6, both=False)); add("Body", "Plastic", solid(curve([(1050, 720), (1100, 650), (1180, 604), (1270, 594), (1190, 614), (1120, 664), (1066, 740)], 6), 46, 10))
add("Stand", "Tube", tube([(940, 905, 88), (1010, 912, 108), (1090, 924, 122)], [10, 8, 8], 10), box((1102, 926, 124), (40, 10, 30), 4)); add("Body", "Engine", *[tube([(930, 895, s * 56), (1020, 922, s * 66), (1086, 932, s * 76)], 9, 8) for s in (1, -1)], rod((1010, 916, -64), (1010, 916, 64), 7), box((940, 898, 78), (34, 34, 24), 5))

at = lambda *q: [round(float(x), 4) for x in B.m(q)[0]]
B.save(sys.argv[1], dict(kind="motorbike", wheelRadius=[round(R * B.k, 4)] * 2, wheelbase=round((RW[0] - FW[0]) * B.k, 3), seat=at(950, 438, 0), pillion=at(1140, 408, 0),
                         grips=[at(626, 260, 240), at(626, 260, -240)], feet=[at(820, 886, 176), at(820, 886, -176)], standAngle=1.15), shade=lambda n: n not in ("Strap", "White", "Case", "Kaca", "Papan"))
