"""A police sport tourer: white fairing, blue strobes, a lamp on a pole and side cases whose lids fold down. motor-patroli.py out.glb"""
import os
import sys
from functools import partial
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point, Polygon
import shape
from livery import BOLD, words
from paint import plate as number
from shape import Build, box, curve, cut, inset, lathe, mapped, plate, tube, unit
from wheels import bolt, cables, cast, disc_brake, grip, lever, rod, spring, tyre

solid, panel = (partial(f, h=19) for f in (shape.solid, shape.panel)); A = np.array; sides = ((1, "L"), (-1, "R"))
B = Build(.00108, (1154, 1200)); M = B.material; add = B.add
M("Paint", (.80, .81, .81), .28, .05, coat=1); M("Blue", (.018, .055, .30), .3, coat=1); M("Stripe", (.58, .02, .03), .3, coat=1); M("Dark", (.028, .029, .032), .42, coat=.4); M("Plastic", (.022, .022, .024), .75); M("Seat", (.030, .031, .034), .7); M("Rubber", (.013, .013, .014), .93); M("Wheel", (.030, .036, .052), .35, .5)
M("Steel", (.55, .56, .58), .28, .95); M("Alloy", (.42, .43, .45), .40, .8); M("Engine", (.24, .25, .265), .5, .7); M("Seam", (.004, .004, .005), .9); M("Pipe", (.30, .25, .20), .34, .9); M("Reflector", (.70, .73, .78), .14, .95); M("Headlight", (.86, .90, .97), .2, glow=(.50, .54, .62)); M("Lens", (.9, .93, .95), .03, coat=1, alpha=.22, double=True)
M("Taillight", (.60, .012, .015), .15, glow=(.40, .01, .01), coat=1); M("Amber", (.85, .30, .03), .2, coat=1); M("Mirror", (.80, .84, .88), .03, 1); M("Screen", (.62, .74, .82), .04, coat=1, alpha=.26, double=True); M("Lining", (.055, .057, .062), .9); M("Kotak", (.55, .03, .02), .5); M("Kertas", (.70, .60, .42), .9); M("Plate", image=number("00 110 PMR"), rough=.55)
M("StrobeBiru", (.02, .12, .62), .12, glow=(.10, .42, 1), coat=1); B.g.g["materials"][B.mats["StrobeBiru"]]["extras"] = dict(night=3.0)
right = lambda m: m.mirror(); put = lambda n, mat, s, *m: add(n, mat, *[x if s > 0 else x.mirror() for x in m])

R = 300; FW, RW = (400, 900, 0), (1909, 900, 0); HEAD, LOW = A([735., 235., 0]), A([600., 500., 0]); tilt = -np.arctan2(HEAD[0] - LOW[0], LOW[1] - HEAD[1])
B.node("Body"); B.node("Steering", HEAD, "Body", tilt=tilt); B.node("Steer", HEAD, "Steering", tilt=tilt); B.node("WheelFront", FW, "Steer", tilt=tilt); B.node("WheelRear", RW, "Body"); B.node("Stand", (1240, 1010, 0), "Body")
for node, c, wide in (("WheelFront", FW, 116), ("WheelRear", RW, 160)):
    add(node, "Rubber", tyre(c, R, wide, R * .73, seg=84)); add(node, "Wheel", cast(c, R * .74, wide, 5, twin=16))
for c, r, w, n in ((FW, 150, -66, "WheelFront"), (FW, 150, 66, "WheelFront"), (RW, 130, -82, "WheelRear")):
    d, hub = disc_brake(c, r, w); add(n, "Steel", d); add(n, "Engine", hub)

# --- fork, mudguard, bars, clocks -----------------------------------------------------------------------------------------------------
ax = unit(HEAD - A(FW, float)); f0 = A(FW, float); up = np.cross([0, 0, 1], ax)
for s, e in sides:
    o = A([0, 0, s * 104.]); add("Steer", "Alloy", rod(f0 - ax * 30 + o, f0 + ax * 300 + o, 31)); add("Steer", "Steel", rod(f0 + ax * 295 + o, f0 + ax * 730 + o, 23)); add("Steer", "Dark", rod(f0 + ax * 285 + o, f0 + ax * 312 + o, 35), solid(curve([(452, 780), (500, 770), (540, 830), (520, 896), (474, 880)], 6), 20, 10).move((0, 0, s * 92))); add("Steer", "Steel", rod(f0 + o * .7, f0 + o * 1.25, 20))
    g0, g1 = A([905., 212, s * 200]), A([1010., 262, s * 372]); d = unit(g1 - g0); add("Steer", "Steel", tube([(880, 282, s * 30), (892, 250, s * 110), g0, g1 - d * 6], 14)); add("Steer", "Rubber", grip(g0 + d * 78, g1, 21)); add("Steer", "Plastic", box(g0 + d * 46, (62, 52, 50), 10)); add("Steer", "Steel", lever(g0 + d * 54 + [-44, 0, 0], g1 + [-52, 4, -s * 8], 8)); add("Steer", "Dark", rod(g1, g1 + d * 20, 19))
    add("Steer", "Kotak" if s < 0 else "Dark", box(g0 + d * 40 + [18, -20, 0], (18, 14, 18), 4))
    m0 = g0 + d * 40; add("Steer", "Dark", tube([m0, m0 + [-30, -110, s * 16], (904, -48, s * 286)], [10, 8, 8], 10)); o = curve(A([(210, -52), (222, -86), (330, -98), (362, -80), (356, -28), (330, -10), (232, -18)], float) * [s, 1], 5); c = o.mean(0)
    add("Steer", "Dark", panel(o, lambda q, c=c: 882 + .0009 * ((q - c) ** 2).sum(1), 32, 26, 18, plane="front", both=False)); add("Steer", "Mirror", panel(Polygon(o).buffer(-4), lambda q, c=c: 934 + .0009 * ((q - c) ** 2).sum(1), 2, 4, .5, plane="front", both=False))
for t in (.70, 1.0): m = f0 * (1 - t) + (f0 + ax * 742) * t; add("Steer", "Alloy", box(m, (84, 34, 276), 12).turn((0, 0, 1), -np.arctan2(ax[0], -ax[1]), m))
def mudguard(a0, a1, r=336, half=80, n=54, m=15):
    """An arched blade along the wheel, narrowing to round ends."""
    t = np.linspace(-1, 1, m); a = np.radians(np.linspace(a0, a1, n)); e = np.minimum(np.arange(n), n - 1 - np.arange(n)) / 7.; w = half * np.sqrt(np.clip(1 - np.clip(1 - e, 0, 1) ** 2, .0004, 1)); P = []
    for q, h in zip(a, w):
        d = 34 * np.abs(t) ** 2.6 * h / half; o = np.r_[r - d, (r - d - 7)[::-1]]; z = np.r_[t * h, (t * h * .95)[::-1]]; P.append(np.column_stack([400 + o * np.cos(q), 900 - o * np.sin(q), z]))
    k = 2 * m; V = np.vstack(P); i, j = np.meshgrid(np.arange(n - 1), np.arange(k), indexing="ij"); i, j = i.ravel(), j.ravel(); A_, B_, C_, D_ = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j; T = np.vstack([np.column_stack([A_, B_, C_]), np.column_stack([A_, C_, D_])])
    g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, c], g) for c in range(3)]; c = (n // 2) * k + m // 2
    if N[c] @ (V[c] - A([400, 900, 0.])) < 0: T, N = T[:, ::-1], -N
    return shape.Mesh(V, T, unit(N))
add("Steer", "Paint", mudguard(152, 18))
for s, e in sides: add("Steer", "Paint", solid(curve([(352, 584), (500, 590), (512, 690), (470, 776), (420, 770), (380, 690)], 6), 10, 8).move((0, 0, s * 78)))

# --- frame, engine, exhaust, rear arm ---------------------------------------------------------------------------------------------------------
add("Body", "Engine", solid(curve([(980, 830), (1040, 770), (1180, 760), (1330, 740), (1400, 810), (1380, 950), (1260, 1016), (1010, 1010), (950, 930)], 7), [(980, 880, 130), (1100, 800, 146), (1200, 880, 176), (1330, 780, 130), (1330, 960, 138)], 26))
for i in range(9):                                                      # a leaning block of four cylinders with its fins and head
    c = A([985 + 9 * i, 640 + 17 * i, 0.]); add("Body", "Alloy", box(c, (210, 7, 356), 3).turn((0, 0, 1), -.45, c))
c = A([1020., 710, 0]); add("Body", "Dark", box(c, (176, 190, 330), 16).turn((0, 0, 1), -.45, c)); c = A([962., 600, 0]); add("Body", "Engine", box(c, (200, 70, 372), 18).turn((0, 0, 1), -.45, c)); add("Body", "Alloy", *[rod((962 + 60 * k, 600 - 30 * k, 184), (962 + 60 * k, 600 - 30 * k, 196), 24) for k in (-1, 1)], *[rod((962 + 60 * k, 600 - 30 * k, -196), (962 + 60 * k, 600 - 30 * k, -184), 24) for k in (-1, 1)])
add("Body", "Dark", solid(curve([(1210, 700), (1330, 640), (1400, 690), (1380, 780), (1240, 780)], 6), 120, 20))
for s, e in sides:
    c = (1235, 868, s * 176); add("Body", "Alloy", lathe([(-40, 96), (0, 96), (16, 84), (16, 66), (4, 62), (4, 0)], c, (0, 0, s), 40, 45)); add("Body", "Steel", *[bolt((c[0] + 84 * np.cos(q), c[1] + 84 * np.sin(q), s * 188), 8, (0, 0, s)) for q in np.arange(8) * np.pi / 4]); add("Body", "Alloy", lathe([(-30, 62), (0, 62), (10, 52), (4, 44), (4, 0)], (1060, 900, s * 166), (0, 0, s), 32, 45))
    add("Body", "Alloy", tube([(780, 330, s * 100), (980, 500, s * 170), (1240, 600, s * 178), (1390, 720, s * 160), (1430, 880, s * 140)], [30, 32, 34, 34, 30], 14, .42, up=(0, 0, 1)))
    # horn-shaped loudspeaker and a blue strobe at the lower fairing
    c = A([806., 806, s * 262]); add("Body", "Dark", lathe([(-70, 30), (0, 62), (70, 74), (92, 74), (96, 66), (60, 56), (60, 0)], c, unit([-.9, .02, s * .35]), 30)); add("Body", "Steel", lathe([(56, 40), (76, 30), (80, 0)], c, unit([-.9, .02, s * .35]), 24)); add("Body", "Dark", box((880, 800, s * 214), (90, 60, 90), 14))
    c = A([752., 690, s * 268]); ax_ = unit([-.92, 0, s * .30]); add("Body", "Dark", lathe([(-54, 0), (-50, 34), (0, 52), (26, 54), (28, 46)], c, ax_, 28), tube([(800, 700, s * 200), (806, 700, s * 262)], 16, 10)); add("Body", "StrobeBiru", lathe([(20, 47), (40, 40), (50, 24), (54, 0)], c, ax_, 28))
for i in range(4): w = -108 + i * 72; add("Body", "Pipe", tube([(960, 760, w), (850, 790, w * .95), (812, 880, w * .85), (870, 1000, w * .7), (1010, 1052, w * .5)], 21, 12))
add("Body", "Dark", box((880, 620, 0), (30, 230, 300), 10).turn((0, 0, 1), .12, (880, 620, 0))); add("Body", "Plastic", box((1120, 1040, 0), (320, 60, 200), 24))
arm = solid(curve([(1370, 850), (1500, 850), (1760, 880), (1930, 862), (1950, 910), (1900, 940), (1700, 936), (1480, 930), (1370, 920)], 7), [(1380, 880, 34), (1940, 900, 26)], 18)
for s, e in sides:
    add("Body", "Alloy", arm.move((0, 0, s * 124))); add("Body", "Steel", lathe([(0, 34), (300, 40), (330, 64), (700, 68), (740, 60), (742, 44), (700, 42), (700, 0)], (1330, 1010, s * 200), (1, -.26, s * .055), 32)); add("Body", "Dark", lathe([(328, 65), (330, 71), (352, 71), (354, 66)], (1330, 1010, s * 200), (1, -.26, s * .055), 32)); add("Body", "Steel", tube([(1010, 1052, s * 40), (1180, 1070, s * 120), (1340, 1008, s * 200)], [26, 28, 33], 14))
    add("Body", "Alloy", tube([(1360, 800, s * 170), (1400, 880, s * 206), (1440, 910, s * 210)], [15, 15, 12], 10), rod((1420, 920, s * 190), (1424, 920, s * 292), 14)); add("Body", "Rubber", lathe([(0, 18), (4, 20), (82, 20), (86, 14)], (1423, 920, s * 210), (0, 0, s), 16)); add("Body", "Alloy", tube([(1600, 690, s * 130), (1620, 780, s * 172), (1650, 830, s * 186)], 13, 10), rod((1650, 830, s * 180), (1654, 830, s * 268), 13))
add("Body", "Steel", rod((1909, 900, -160), (1909, 900, 160), 17)); add("Body", "Plastic", spring((1480, 850, 0), (1420, 600, 0), 46, 7, 12), rod((1490, 890, 0), (1412, 560, 0), 18)); add("Body", "Steel", tube([(1330, 800, 150), (1905, 836, 146)], 8, 8), tube([(1330, 890, 150), (1905, 968, 146)], 8, 8)); add("WheelRear", "Steel", lathe([(-4, 0), (-4, 74), (4, 74), (4, 0)], (*RW[:2], 146), (0, 0, 1), 40))
hug = solid(curve([(1560, 740), (1700, 628), (1880, 572), (2060, 600), (2160, 680), (2140, 700), (2040, 632), (1880, 604), (1720, 660), (1590, 770)], 7), 92, 16); add("Body", "Dark", hug)

# --- fairing ----------------------------------------------------------------------------------------------------------------------------------------
F_ = curve([(402, 440), (420, 372), (490, 286), (600, 222), (720, 214), (810, 300), (870, 400), (960, 470), (1010, 560), (1000, 640), (900, 660), (880, 740), (920, 860), (1010, 960), (1180, 996), (1420, 1000), (1470, 1040), (1380, 1078), (1120, 1086), (900, 1066), (800, 1000), (740, 880), (700, 740), (600, 620), (480, 540), (420, 490)], 7, (0, 4, 16, 17))
fair = solid(F_, [(410, 440, 40), (440, 420, 128), (520, 420, 190), (640, 420, 232), (760, 400, 236), (900, 520, 236), (720, 640, 238), (840, 760, 222), (840, 960, 170), (1000, 1000, 176), (1000, 1080, 110), (1400, 1020, 140), (1400, 1070, 100)], 96, p=2.2, folds=[([(430, 470), (640, 520), (860, 600)], 13, 60), ([(760, 760), (840, 940), (1040, 1030)], 12, 50)])
S = "side"
v, seam, fair = inset(fair, curve([(720, 566), (880, 590), (950, 640), (900, 662), (880, 720), (800, 690)], 6, (0, 2, 3)), S, None, 4, sink=34); add("Body", "Seam", seam); add("Body", "Plastic", v)
for q, m in (([(436, 372), (480, 312), (640, 250), (700, 250), (560, 330), (470, 440)], "Stripe"), ([(474, 442), (562, 333), (702, 252), (740, 262), (600, 350), (512, 470)], "Blue"), ([(700, 552), (720, 540), (900, 566), (960, 620), (1000, 620), (1004, 600), (920, 530), (730, 510)], "Stripe"), ([(724, 508), (736, 484), (916, 500), (1006, 576), (1004, 598), (922, 528)], "Blue")): a, fair = cut(fair, q, S, None); add("Body", m, a.grow(.6))
F = lambda *p: [(a, b) for a, b in p]; fr = lambda p: p[:, 0] < 640
lamp = curve([(0, 372), (92, 372), (128, 392), (110, 470), (70, 500), (0, 504), (-70, 500), (-110, 470), (-128, 392), (-92, 372)], 6); l, seam, fair = inset(fair, lamp, "front", -1, 5, sink=6); add("Body", "Seam", seam); add("Body", "Lens", l.grow(8)); add("Body", "Reflector", l.grow(-8)); g, _ = cut(l, Point(0, 436).buffer(52, 16), "front", -1); add("Body", "Headlight", g.grow(-2))
add("Body", "Paint", fair)
def text(node, img, name, u, v, h, side, w, mesh=None, lift=2):
    """A word on the side: on the skin of `mesh`, or flat at the depth w."""
    k = h * img.width / img.height / 2; area = (u - side * k, v - h / 2, u + side * k, v + h / 2); a, b = sorted((u - k, u + k)); o = Polygon([(a, v - h / 2), (b, v - h / 2), (b, v + h / 2), (a, v + h / 2)])
    if mesh is not None: m, _ = cut(mesh, o, "side", side); add(node, name, mapped(m.grow(lift), "side", area))
    else: m = mapped(plate(o, *((w, w + .8) if side > 0 else (-w - .8, -w))), "side", area); add(node, name, m)
BL = (24, 52, 140); pol = words("POLISI", BL, 130, stretch=1.05); M("Polisi", image=pol, rough=.4); full = fair
for s, e in sides: text("Body", pol, "Polisi", 640, 468, 54, s, 0, full)
q, _ = cut(full, Polygon([(-92, 300), (92, 300), (92, 344), (-92, 344)]), "front", -1); add("Body", "Polisi", mapped(q.move((-2.5, 0, 0)), "front", (-92, 300, 92, 344)))
depth = lambda q: np.interp(q[:, 1], [-60, 60, 160, 260, 340], [742, 662, 590, 520, 470]) + 118 * np.abs(q[:, 0] / 200) ** 2.2; X = lambda *p: np.vstack([p, [(-a, b) for a, b in p[::-1] if abs(a) > 1e-6]]).astype(float)
add("Body", "Screen", panel(curve(X((0, 300), (130, 296), (196, 262), (194, 150), (166, 20), (110, -50), (0, -66)), 7, (2, 10)), depth, 7, 8, 3, plane="front", both=False)); add("Body", "Dark", panel(curve(X((0, 318), (140, 312), (206, 268), (200, 236), (100, 246), (0, 250)), 7), lambda q: depth(q) + 4, 12, 9, 6, plane="front", both=False))
def crest(n=256):
    im = Image.new("RGBA", (n, n), (214, 172, 66, 0)); d = ImageDraw.Draw(im); c = n / 2; G, D = (214, 172, 66, 255), (24, 40, 84, 255); o = lambda k: [(c + x * k, c + y * k) for x, y in curve([(-78, -96), (0, -120), (78, -96), (82, 0), (54, 70), (0, 114), (-54, 70), (-82, 0)], 5, (0, 1, 2, 5))]
    d.polygon(o(1), fill=G); d.polygon(o(.88), fill=D); d.polygon([(c - 38, c + 66), (c - 10, c + 2), (c + 10, c + 2), (c + 38, c + 66), (c, c + 90)], fill=G); a = np.radians(np.arange(10) * 36 - 90); r = np.where(np.arange(10) % 2, 17, 43); d.polygon([(c + q * np.cos(t), c - 46 + q * np.sin(t)) for q, t in zip(r, a)], fill=G); return im
M("Lencana", image=crest(), rough=.4); o = Polygon([(-62, 60), (62, 60), (62, 184), (-62, 184)]); q = panel(o, lambda q: depth(q) - 3, 1, 1, .5, plane="front", both=False); add("Body", "Lencana", mapped(cut(q, o, "front", -1)[0], "front", (-62, 60, 62, 184)))
dash = solid(curve([(610, 262), (690, 200), (800, 196), (850, 260), (830, 330), (680, 330)], 7), [(640, 260, 110), (800, 260, 150)], 34); add("Body", "Plastic", dash)
im = Image.new("RGB", (512, 256), (14, 14, 16)); d = ImageDraw.Draw(im); f = ImageFont.truetype(BOLD, 22)
for x, n, a, t in ((130, 9, 205, "x20 km/jam"), (382, 7, 165, "x1000 rpm")):
    d.ellipse((x - 112, 16, x + 112, 240), fill=(26, 27, 30), outline=(170, 172, 176), width=6)
    for i in range(n): q = np.radians(140 + 260 * i / (n - 1)); d.line([(x + r * np.cos(q), 128 + r * np.sin(q)) for r in (84, 102)], fill=(236, 236, 236), width=5); d.text((x + 66 * np.cos(q), 128 + 66 * np.sin(q)), str(i), (232, 232, 232), f, anchor="mm")
    d.text((x, 186), t, (150, 200, 230), ImageFont.truetype(BOLD, 15), anchor="mm"); q = np.radians(a); d.line([(x, 128), (x + 76 * np.cos(q), 128 + 76 * np.sin(q))], fill=(230, 60, 40), width=6)
M("Jam", image=im, rough=.25); pt = (838, 226, 0)
for s, x0 in ((1, 0), (-1, 1)):
    n = unit(A([.62, -.78, 0])); c = A([806., 190, s * 74]); add("Body", "Dark", lathe([(-26, 70), (10, 70), (14, 64), (4, 62)], c, n, 36))
    t = np.linspace(0, 2 * np.pi, 33)[:-1]; e1 = A([0, 0, 1.]); e2 = np.cross(n, e1); ring_ = [c + n * 5 + (e1 * np.cos(k) - e2 * np.sin(k)) * 62 for k in t]; P_ = np.vstack([c + n * 5, ring_]); uv = np.vstack([[.254 if s < 0 else .746, .5], [((.254 if s < 0 else .746) - .22 * np.cos(k), .5 - .44 * np.sin(k)) for k in t]]); T_ = A([(0, i + 1, (i + 1) % 32 + 1) for i in range(32)])
    g = np.cross(P_[1] - P_[0], P_[2] - P_[0]) @ n; add("Body", "Jam", shape.Mesh(P_, T_ if g > 0 else T_[:, ::-1], np.tile(n, (33, 1)), uv))
add("Steer", "Plastic", box((900, 178, -118), (70, 44, 84), 10)); add("Steer", "Jam", box((904, 155, -118), (40, 3, 50), 1)); add("Steer", "Steel", tube([(870, 196, -118), (850, 200, -110)], 9, 8))          # radio at the bar
for s, e in sides:                                                      # strobes beside the screen, indicators
    c = A([560., 262, s * 224]); add("Body", "Dark", box(c + [22, 0, 0], (46, 74, 104), 12), rod(c + [30, 20, -s * 60], c + [26, 0, 0], 14)); add("Body", "StrobeBiru", box(c + [-10, 0, 0], (30, 62, 92), 12)); add("Body", "Amber", solid(curve([(610, 560), (650, 540), (690, 556), (684, 590), (640, 600)], 6), 26, 12).move((0, 0, s * 234)))

# --- tank, seat, tail ---------------------------------------------------------------------------------------------------------------------------------------
tank = solid(curve([(800, 400), (870, 320), (980, 278), (1120, 280), (1230, 340), (1310, 430), (1350, 520), (1240, 570), (1060, 600), (920, 560), (830, 480)], 7, (0,)), [(840, 400, 110), (960, 330, 170), (1100, 380, 194), (1240, 430, 136), (1340, 510, 96), (1060, 560, 190)], 74, p=2.5, folds=[([(880, 470), (1080, 450), (1290, 520)], 12, 50)])
for q, m in (([(880, 380), (1000, 330), (1180, 352), (1180, 372), (1000, 352), (900, 400)], "Stripe"), ([(904, 402), (1000, 355), (1180, 375), (1180, 392), (1004, 376), (930, 420)], "Blue")): a, tank = cut(tank, q, S, None); add("Body", m, a.grow(.6))
add("Body", "Paint", tank); add("Body", "Steel", lathe([(0, 52), (8, 52), (12, 44), (12, 0)], (1030, 277, 0), unit([.0, -1, 0]), 32))
cover = solid(curve([(1000, 590), (1240, 560), (1380, 540), (1660, 520), (1800, 500), (1820, 560), (1640, 640), (1440, 690), (1300, 720), (1080, 660)], 7, (0,)), [(1040, 620, 186), (1300, 620, 170), (1600, 580, 156), (1800, 530, 150)], 40, p=2.6, folds=[([(1040, 640), (1400, 610), (1790, 540)], 9, 36)])
a, cover = cut(cover, Polygon([(1420, 604), (1660, 566), (1680, 576), (1440, 622)]), S, None); add("Body", "Plastic", a.grow(-3)); add("Body", "Paint", cover)
seat = solid(curve([(1300, 500), (1350, 462), (1440, 470), (1560, 474), (1640, 440), (1700, 396), (1800, 384), (1820, 420), (1790, 500), (1640, 534), (1440, 556), (1330, 556)], 7), [(1320, 500, 110), (1450, 500, 176), (1600, 490, 184), (1720, 420, 150), (1800, 430, 146)], 48, p=2.4); s1, seat = cut(seat, Polygon([(1628, 300), (1636, 300), (1650, 700), (1642, 700)]), S, None); add("Body", "Seam", s1.grow(-3)); add("Body", "Seat", seat)
tail = solid(curve([(1780, 430), (1800, 372), (1900, 340), (2060, 318), (2220, 300), (2262, 316), (2230, 400), (2170, 470), (2000, 520), (1820, 550)], 7, (5,)), [(1800, 400, 150), (1800, 520, 156), (2000, 400, 150), (2200, 320, 100), (2200, 420, 104)], 40, p=2.6, folds=[([(1810, 440), (2010, 410), (2240, 350)], 9, 36)])
for q, m in (([(1860, 418), (2020, 392), (2020, 412), (1860, 440)], "Stripe"), ([(1860, 442), (2020, 414), (2020, 430), (1860, 460)], "Blue")): a, tail = cut(tail, q, S, None); add("Body", m, a.grow(.6))
for q, h, m in ((0, 0, "Taillight"),): add("Body", m, solid(curve([(2186 + q, 352 + h), (2262, 308 + h), (2270 - q * .2, 316), (2238 - q * .2, 408), (2184 + q, 436 - h)], 6, (0, 1, 2, 3, 4)), [(2190, 356, 120 - q * .1), (2190, 430, 120), (2262, 320, 108), (2238, 400, 110)], 10 + q * .5, p=3))
add("Body", "Paint", tail); add("Body", "Dark", tube([(1840, 330, 130), (1960, 300, 142), (2090, 286, 130), (2130, 290, 0), (2090, 286, -130), (1960, 300, -142), (1840, 330, -130)], 13, 10))
add("Body", "Plastic", solid(curve([(1980, 520), (2160, 470), (2240, 560), (2330, 760), (2310, 776), (2200, 620), (2000, 570)], 7, (0, 3, 4)), [(2000, 540, 90), (2160, 600, 60), (2300, 740, 40)], 14)); pt = (2318, 640, 0); add("Body", "Plastic", box((2312, 640, 0), (10, 104, 214), 4).turn((0, 0, 1), -.42, pt)); add("Body", "Plate", mapped(box((2322, 640, 0), (4, 90, 226), 0), "front", (113, 595, -113, 685)).turn((0, 0, 1), -.42, pt)); [add("Body", "Amber", box((2210, 548, s * 118), (46, 34, 60), 10)) for s in (1, -1)]
# the lamp on its pole, on the vehicle's right
c = A([2110., 300, -70]); add("Body", "Dark", box(c, (70, 24, 60), 8), rod(c, c - [0, 240, 0], 17), lathe([(0, 24), (30, 44), (50, 46), (54, 40)], c - [0, 236, 0], (0, -1, 0), 24)); add("Body", "StrobeBiru", lathe([(284, 40), (296, 44), (380, 40), (396, 30), (398, 0)], c, (0, -1, 0), 28)); add("Body", "Dark", lathe([(396, 32), (408, 30), (412, 0)], c, (0, -1, 0), 24))

# --- side cases -----------------------------------------------------------------------------------------------------------------------------------------------------
co = curve([(1740, 500), (1800, 450), (2140, 418), (2230, 450), (2262, 520), (2250, 700), (2200, 770), (1880, 790), (1780, 760), (1744, 660)], 7); O = Polygon(co); wf = lambda q: 404 + 44 * np.clip(1 - ((q[:, 0] - 2000) / 262) ** 2 - ((q[:, 1] - 610) / 190) ** 2 * .6, 0, 1)
for s, e in sides:
    k = s; put("Body", "Dark", s, plate(O.difference(O.buffer(-15)), 226, 352), plate(O, 222, 232, both=False)); put("Body", "Lining", s, plate(O.buffer(-14), 232, 236)); put("Body", "Steel", s, plate(O.buffer(2).difference(O.buffer(-9)), 350, 356))
    add("Body", "Alloy", tube([(1800, 520, s * 150), (1860, 560, s * 226)], 13, 8), tube([(2100, 480, s * 110), (2120, 540, s * 226)], 13, 8), tube([(1650, 830, s * 170), (1900, 760, s * 224)], 12, 8))
    n = "DoorB" + e; B.node(n, (2000, 782, s * 356), "Body", extras=dict(openAngle=round(-s * 1.75, 2), openAxis="z")); lid = panel(O, wf, 14, 46, 44, both=False, p=2.4, folds=[([(1750, 640), (2000, 620), (2256, 600)], 9, 30)])
    for q, m in (([(1770, 690), (1880, 680), (1880, 712), (1776, 716)], "Stripe"), ([(2140, 668), (2240, 656), (2236, 682), (2140, 700)], "Stripe")): a, lid = cut(lid, q, S, 1); put(n, m, s, a.grow(.6))
    put(n, "Paint", s, lid); put(n, "Lining", s, plate(O.buffer(-10), 357, 361)); text(n, pol, "Polisi", 2000, 580, 92, s, 0, lid if s > 0 else lid.mirror(), 2.5); put(n, "Dark", s, box((2000, 428, 372), (90, 26, 30), 6), box((1840, 446, 366), (40, 30, 20), 5), box((2160, 426, 366), (40, 30, 20), 5))
    # what is packed inside
    put("Body", "Kertas", s, box((1836, 600, 270), (110, 150, 60), 6)); put("Body", "Blue", s, box((1850, 716, 280), (150, 60, 74), 6)); put("Body", "Kotak", s, box((1990, 620, 284), (120, 230, 84), 10)); put("Body", "Paint", s, box((1990, 620, 327), (22, 70, 2), 0), box((1990, 620, 327), (70, 22, 2), 0)); put("Body", "Plastic", s, box((2100, 610, 280), (60, 220, 70), 12), box((2180, 620, 276), (56, 180, 60), 12)); put("Body", "Steel", s, rod((2100, 498, 280), (2100, 450, 280), 5)); put("Body", "Amber", s, box((2180, 570, 307), (34, 30, 2), 0))
    put(n, "Kertas", s, box((1880, 660, 358), (120, 90, 12), 4)); put(n, "Steel", s, rod((2040, 520, 356), (2180, 660, 356), 9), box((2040, 520, 356), (40, 40, 12), 6)); put(n, "Blue", s, box((2100, 720, 356), (120, 40, 12), 4))
add("Body", "Plastic", cables([(860, 210, -190), (760, 330, -130), (620, 560, -122), (470, 830, -110)], [(860, 210, 190), (760, 330, 130), (640, 560, 122), (470, 830, 110)], [(880, 220, 170), (820, 380, 90), (900, 520, 60)], r=6)); add("Stand", "Engine", tube([(1240, 1016, 130), (1330, 1030, 170), (1418, 1046, 214)], [15, 12, 12], 10), box((1428, 1046, 218), (12, 54, 44), 5))

at = lambda *q: [round(float(x), 4) for x in B.m(q)[0]]
B.save(sys.argv[1], dict(kind="motorbike", wheelRadius=[round(R * B.k, 4)] * 2, wheelbase=round((RW[0] - FW[0]) * B.k, 3), seat=at(1470, 474, 0), pillion=at(1730, 400, 0), grips=[at(990, 252, 322), at(990, 252, -322)], feet=[at(1423, 916, 252), at(1423, 916, -252)], standAngle=1.15, use=dict(on="Nyalakan sirene", off="Matikan sirene")))
