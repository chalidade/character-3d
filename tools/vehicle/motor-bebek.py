"""Old underbone motorbike (motor bebek). Measured in pixels of the side view, enlarged four times.

python3 motor-bebek.py OUT.glb standar | pedagang | harian
standar: navy, chrome, mesh basket. pedagang: maroon and rusty, two woven baskets on the rack. harian: green, rack and a shopping bag."""
import sys
from functools import partial
import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon
from paint import plate as number, weave, worn
import shape
from shape import Build, Mesh, box, curve, cut, inset, lathe, loft, mapped, plate, tube, turned, unit
from wheels import bolt, cables, rim_ring, rod, spring, tyre

solid, panel = (partial(f, h=13) for f in (shape.solid, shape.panel))     # a slim bike: finer than the others
KIND = sys.argv[2] if len(sys.argv) > 2 else "standar"
OLD, TRADE, DAILY = KIND != "standar", KIND == "pedagang", KIND == "harian"
B = Build(.00118, (772, 1107))
M = B.material
PAINT = dict(standar=(.014, .018, .050), pedagang=(.060, .016, .022), harian=(.012, .036, .028))[KIND]
CREAM = (.74, .70, .58) if not OLD else (.68, .63, .52)
if OLD:
    M("Paint", rough=.42, coat=.6, image=worn(PAINT, .75 if TRADE else .5, .55 if TRADE else .15, seed=4))
    M("Cream", rough=.5, coat=.4, image=worn(CREAM, .8 if TRADE else .6, .95 if TRADE else .55, seed=7))
    M("Exhaust", rough=.4, metal=.7, image=worn((.42, .41, .40), .6, 1.0 if TRADE else .6, seed=9))
else:
    M("Paint", PAINT, .30, coat=1); M("Cream", CREAM, .36, coat=1); M("Exhaust", (.68, .69, .71), .16, 1)
M("Dark", (.022, .022, .025), .5, coat=.3)
M("Plastic", (.022, .022, .024), .75)
M("Seat", (.022, .022, .025) if not OLD else (.040, .037, .036), .62 if not OLD else .8)
M("Rubber", (.014, .014, .015), .93)
M("Chrome", (.72, .73, .75) if not OLD else (.52, .51, .50), .16 if not OLD else .34, 1)
M("Rim", (.66, .67, .69) if not TRADE else (.24, .15, .09), .22 if not TRADE else .6, 1 if not TRADE else .6)
M("Spoke", (.55, .56, .58) if not TRADE else (.30, .22, .16), .35, .9)
M("Alloy", (.42, .43, .45) if not OLD else (.34, .33, .32), .42, .8)
M("Engine", (.17, .175, .185), .5, .7)
M("Seam", (.004, .004, .005), .9)
M("Orange", (.70, .20, .045) if not OLD else (.50, .17, .06), .45, coat=.6)
M("Gold", (.68, .47, .14) if not OLD else (.50, .38, .16), .45, coat=.6)
M("Red", (.45, .022, .022) if not OLD else (.30, .035, .030), .45, coat=.6)
M("Reflector", (.70, .73, .78), .16, .9)
M("Headlight", (.85, .90, .97), .2, glow=(.30, .33, .38))
M("Glass", (.75, .80, .84), .05, coat=1, alpha=.22, double=True)
M("Taillight", (.60, .012, .015), .15, glow=(.45, .01, .01), coat=1)
M("Amber", (.85, .30, .03), .2, glow=(.18, .05, 0), coat=1)
M("Mirror", (.80, .84, .88), .03, 1)
M("Plate", image=number("B 0073 AD" if not OLD else "B 0098 UK" if TRADE else "B 0045 OJ"), rough=.55)

FW, RW, R = (262, 864, 0), (1282, 864, 0), 243
HEAD = np.array([592., 285., 0]); LOW = np.array([420., 595., 0])      # steering axis
tilt = -np.arctan2(HEAD[0] - LOW[0], LOW[1] - HEAD[1])
B.node("Body")
B.node("Steering", HEAD, "Body", tilt=tilt)
B.node("Steer", HEAD, "Steering", tilt=tilt)
B.node("WheelFront", FW, "Steer", tilt=tilt)
B.node("WheelRear", RW, "Body")
B.node("Stand", (905, 985, 0), "Body")
AREA = dict(Paint=("side", (80, 180, 1640, 960)), Cream=("side", (440, 330, 840, 980)), Exhaust=("side", (650, 760, 1470, 1000)))


def add(node, mat, *ms):
    """Worn paint is a picture, laid on from the side."""
    B.add(node, mat, *[mapped(m, *AREA[mat]) if OLD and mat in AREA and len(m.t) else m for m in ms])


sym = lambda p: np.vstack([p, [q for q in np.array(p, float)[::-1] * [-1, 1] if abs(q[0]) > 1e-6]])
mir = lambda m: m.both()
right = lambda m: m.mirror()


def stripes(node, base, m, *areas):
    """Stickers: areas (material, outline) of the side view, cut out of a part."""
    for mat, o in areas:
        s, m = cut(m, o, "side", None)
        add(node, mat, s.grow(.5))
    add(node, base, m)


def lump(c, size, seed, wrinkle=.16):
    """A crumpled bundle of cloth or a tied bag."""
    r = np.random.default_rng(seed)
    f = [(r.normal(0, 2.6, 3), r.uniform(0, 6)) for _ in range(9)]
    rows = []
    for a in np.linspace(.02, np.pi - .02, 15):
        t = np.linspace(0, 2 * np.pi, 25); d = np.stack([np.sin(a) * np.cos(t), np.full(25, -np.cos(a)), np.sin(a) * np.sin(t)], 1)
        k = 1 + wrinkle * sum(np.sin(d @ q + e) for q, e in f) / 2.2
        rows.append(np.array(c) + d * k[:, None] * np.array(size) / 2)
    m = loft(np.array(rows))
    out = np.sign(((m.p - np.array(c)) * m.n).sum(1).mean())
    return m if out > 0 else turned(m)


# --- wheels: thin street tyres, wire spokes, drum brakes ----------------------------
for node, c, wide, hub in (("WheelFront", FW, 64, 74), ("WheelRear", RW, 72, 82)):
    c = np.array(c, float); ri = R * .80
    add(node, "Rubber", tyre(c, R, wide, ri, seg=88))
    add(node, "Rim", rim_ring(c, ri + 4, wide * .72, 20))
    add(node, "Alloy", lathe([(-44, 0), (-44, 22), (-38, hub - 14), (-30, hub), (26, hub), (32, hub - 6), (36, hub - 8), (38, hub - 24), (38, 30), (46, 24), (46, 0)], c, seg=48, sharp=35))
    add(node, "Alloy", *[bolt(c + [(hub - 17) * np.cos(a), (hub - 17) * np.sin(a), 37], 4, (0, 0, 1)) for a in np.arange(8) * np.pi / 4])
    for i in range(36):                                           # crossed spokes from both sides of the drum
        a = 2 * np.pi * i / 36; s = 1 if i % 2 else -1; b = a + (.42 if (i // 2) % 2 else -.42)
        p = c + [hub * np.cos(a), hub * np.sin(a), s * 27]
        q = c + [(ri - 15) * np.cos((a + b) / 2), (ri - 15) * np.sin((a + b) / 2), s * 4]
        add(node, "Spoke", tube([p, q], 1.9, 5, cap=False))
teeth = [((86 if k % 2 else 79) * np.cos(a), (86 if k % 2 else 79) * np.sin(a)) for k, a in enumerate(np.linspace(0, 2 * np.pi, 76, endpoint=False))]
add("WheelRear", "Spoke", plate(affinity.translate(Polygon(teeth).difference(Point(0, 0).buffer(40)), RW[0], RW[1]), 48, 53))

# --- everything that steers ---------------------------------------------------------
axis = unit(LOW - HEAD); axle = np.array(FW, float)
top = np.array([436., 540., 0]); low = axle + [4, -8, 0]
fork = lambda t: top + (low - top) * t
for s in (1, -1):
    o = np.array([0, 0, s * 66.])
    if DAILY:                                                     # rubber bellows instead of covers
        n = 13
        add("Steer", "Rubber", lathe([(0, 15), (0, 24)] + [q for i in range(n) for q in ((4 + i * 12, 29), (10 + i * 12, 23))] + [(n * 12 + 4, 27), (n * 12 + 12, 26), (n * 12 + 12, 15)], fork(.03) + o, low - top, 24, 60))
    else:
        add("Steer", "Paint", tube([fork(-.04) + o, fork(.0) + o, fork(.42) + o, fork(.46) + o], [25, 30, 29, 25], 20))
        add("Steer", "Amber", box(fork(.26) + o + [0, 0, s * 31], (24, 62, 12), 4).turn((0, 0, 1), -np.arctan2(*(low - top)[:2]), fork(.26)))
    add("Steer", "Dark", lathe([(0, 20), (6, 19), (9, 12), (4, 10), (4, 0)], fork(.05) + o + [0, 0, s * 28], (0, 0, s), 24))
    add("Steer", "Chrome" if not OLD else "Alloy", rod(fork(.40) + o, fork(.62) + o, 17), tube([fork(.55) + o, fork(.92) + o, axle + o], [21, 21, 23], 18))
    add("Steer", "Chrome", rod(axle + o * .7, axle + o * 1.42, 13), bolt(axle + o * 1.42, 15, (0, 0, s)))
add("Steer", "Dark", box((444, 545, 0), (44, 34, 150), 8).turn((0, 0, 1), .5, (444, 545, 0)), rod(LOW - axis * 20, LOW + axis * 40, 24))
fo = curve([(112, 594), (150, 570), (210, 550), (290, 536), (380, 545), (450, 585), (500, 670), (530, 780), (548, 880), (562, 926), (528, 906), (500, 850), (470, 755), (425, 672), (370, 622), (300, 601), (215, 600), (150, 606)], 6, (0, 9))
add("Steer", "Paint", solid(fo, [(120, 595, 30), (220, 560, 42), (330, 560, 44), (450, 640, 46), (520, 800, 48), (560, 920, 40)], 34, p=2.6, folds=[([(130, 590), (230, 555), (330, 545), (430, 580)], 5, 26)]))
if TRADE:
    add("Steer", "Rubber", box((553, 960, 0), (7, 96, 78), 2).turn((0, 0, 1), -.18, (553, 920, 0)))
for s in (1, -1):
    add("Steer", "Dark", tube([(268, 520, s * 60), (330, 548, s * 70), (400, 592, s * 74)], 5, 8), tube([(262, 866, s * 50), (330, 880, s * 72), (400, 850, s * 80), (438, 780, s * 78), (432, 640, s * 74), (470, 480, s * 60)] if s > 0 else [(330, 880, -40), (420, 860, -60), (440, 700, -66), (470, 480, -56)], 4, 8))
# headlight nacelle with the bar inside
nac = solid(curve([(468, 212), (540, 197), (600, 206), (648, 232), (646, 262), (628, 306), (604, 372), (520, 356), (512, 312), (462, 302), (450, 270)], 6, (0, 9)), [(460, 255, 70), (540, 230, 74), (640, 250, 62), (580, 340, 46), (520, 330, 48)], 34, p=2.8)
add("Steer", "Paint", nac)
face = curve(sym(np.array([(0, 206), (44, 207), (60, 222), (62, 262), (50, 296), (0, 299)])), 5)
fd = lambda q: np.interp(q[:, 1], [200, 250, 300], [452, 442, 447]) + 10 * np.abs(q[:, 0] / 60) ** 2.4
add("Steer", "Chrome", panel(face, fd, 34, 7, 7, plane="front", both=False)); add("Steer", "Headlight", panel(Polygon(face).buffer(-7), lambda q: fd(q) - 1.5, 5, 5, 2, plane="front", both=False))
add("Steer", "Reflector", *[tube([(fd(np.array([[x, v]]))[0] - 1.5, v, x) for v in (214, 233, 252, 271, 290)], 1.5, 5) for x in range(-44, 45, 11)])
add("Steer", "Glass", panel(Polygon(face).buffer(-5), lambda q: fd(q) - 7, 2, 10, 4, plane="front", both=False))
add("Steer", "Dark", box((590, 208, 0), (70, 10, 62), 4).turn((0, 0, 1), .22, (590, 208, 0))); add("Steer", "Reflector", box((590, 202, 0), (54, 5, 48), 2).turn((0, 0, 1), .22, (590, 208, 0)))
for s in (1, -1):
    wing = solid(curve([(532, 226), (566, 212), (610, 214), (632, 236), (626, 266), (592, 286), (548, 282), (530, 262)], 5), lambda q: np.full(len(q), 62.), 20, p=3).move((0, 0, s * 124))
    wing.p[:, 0] += .12 * (np.abs(wing.p[:, 2]) - 62)
    add("Steer", "Paint", wing)
    add("Steer", "Amber", box((526, 254, s * 146), (26, 34, 52), 8)); add("Steer", "Reflector", box((527, 254, s * 104), (18, 32, 30), 6))
    g0 = np.array([600., 246, s * 178]); g1 = np.array([660., 254, s * 288]); d = unit(g1 - g0)
    add("Steer", "Chrome", rod(g0 - d * 30, g1, 10)); add("Steer", "Plastic", rod(g0 + d * 4, g0 + d * 34, 25))
    add("Steer", "Rubber", lathe([(0, 11), (0, 22), (6, 23)] + [q for i in range(9) for q in ((11 + i * 8, 18), (15 + i * 8, 18), (16 + i * 8, 16), (18 + i * 8, 16))] + [(86, 19), (92, 22), (96, 20), (97, 8)], g0 + d * 32, d, 20, 20))
    add("Steer", "Chrome", tube([(572, 262, s * 182), (548, 268, s * 206), (556, 274, s * 262), (584, 280, s * 296)], [8, 8, 6, 5], 10, .6, up=(0, 1, 0)), rod((584, 280, s * 296), (586, 280, s * 302), 8))
    add("Steer", "Chrome" if not OLD else "Dark", rod((588, 220, s * 152), (588, 192, s * 152), 11), tube([(588, 196, s * 152), (588, 158, s * 152), (592, 136, s * 162), (604, 92, s * 238), (628, 86, s * 252)], 6.5, 10))
    head = np.array([(196, 58), (212, 44), (298, 46), (312, 62), (304, 112), (286, 124), (214, 122), (200, 106)], float); o = np.array(Polygon(head * [s, 1]).buffer(-14).buffer(14, quad_segs=5).exterior.coords)[:-1]; c = np.array([254. * s, 85])
    add("Steer", "Chrome" if not OLD else "Dark", panel(o, lambda q, c=c: 626 + .0016 * ((q - c) ** 2).sum(1), 18, 16, 10, plane="front", both=False))
    add("Steer", "Mirror", panel(Polygon(o).buffer(-6), lambda q, c=c: 645.5 + .0016 * ((q - c) ** 2).sum(1), 3, 4, 1, plane="front", both=False))
add("Steer", "Plastic", cables([(560, 262, 176), (520, 330, 90), (480, 420, 62), (440, 560, 70)], [(560, 262, -176), (520, 330, -90), (480, 420, -62), (445, 560, -66)], r=5))

# front basket: wire frame on a bracket from the fork
C = [(206, 368, 122), (418, 380, 116), (384, 520, 94), (214, 508, 98)]                      # top front, top rear, bottom rear, bottom front
at_ = lambda a, b: np.array([(1 - b) * ((1 - a) * C[0][k] + a * C[1][k]) + b * ((1 - a) * C[3][k] + a * C[2][k]) for k in range(3)])
ring = lambda b, k=1: [at_(0, b) * [1, 1, k], at_(1, b) * [1, 1, k], at_(1, b) * [1, 1, -k], at_(0, b) * [1, 1, -k], at_(0, b) * [1, 1, k]]
wire = lambda p, r=3.4: tube(p, r, 6, smooth_=False)
bask = [wire(ring(0), 6.5), wire(ring(1), 5)] + ([wire(ring(.5), 4)] if OLD else [])
if OLD:
    for a in np.linspace(0, 1, 7):
        bask += [wire([at_(a, 0) * [1, 1, s], at_(a, 1) * [1, 1, s]], 4) for s in (1, -1)]
    for k in np.linspace(-1, 1, 7)[1:-1]:
        bask += [wire([at_(a, 0) * [1, 1, k], at_(a, 1) * [1, 1, k]], 4) for a in (0, 1)]
else:
    n = 11                                                       # diamonds: slanted wires both ways on each side
    for lean in (1, -1):
        for i in range(-4, n + 5):
            a0, a1 = i / n, (i + lean * 7) / n
            t0, t1 = sorted(np.clip([(0 - a0) / (a1 - a0), (1 - a0) / (a1 - a0)], 0, 1))
            if t1 - t0 < .03: continue
            p, q = (a0 + (a1 - a0) * t for t in (t0, t1))
            bask += [wire([at_(p, t0) * [1, 1, s], at_(q, t1) * [1, 1, s]], 1.9) for s in (1, -1)]
            bask += [wire([at_(a, t0) * [1, 1, 1 - 2 * p], at_(a, t1) * [1, 1, 1 - 2 * q]], 1.9) for a in (0, 1)]
for a in np.linspace(0, 1, 7)[1:-1]:
    bask.append(wire([at_(a, 1), at_(a, 1) * [1, 1, -1]], 3.4))
for k in (-.5, 0, .5):
    bask.append(wire([at_(0, 1) * [1, 1, k], at_(1, 1) * [1, 1, k]], 3.4))
add("Steer", "Dark", *bask)
if TRADE:
    M("Cloth", (.50, .36, .20), .9); M("ClothB", (.26, .42, .46), .9); M("ClothR", (.50, .20, .16), .9); M("ClothG", (.20, .34, .20), .9)
    add("Steer", "Cloth", lump((300, 460, 0), (160, 120, 178), 1, .06), lump((330, 378, 40), (110, 66, 100), 5)); add("Steer", "ClothB", lump((262, 372, 45), (90, 66, 90), 2)); add("Steer", "ClothR", lump((345, 372, -48), (100, 70, 90), 3)); add("Steer", "ClothG", lump((268, 376, -46), (90, 60, 90), 4))
if DAILY:
    M("Cloth", (.52, .40, .28), .92, double=True); M("Bag", (.62, .76, .80), .28, coat=.5, alpha=.62, double=True); M("Fruit", (.62, .16, .05), .5)
    rows = []                                                    # a wiping cloth over the rim
    for j, (v, off) in enumerate(((470, 10), (430, 11), (392, 10), (366, 3), (364, -8), (392, -16), (440, -18))):
        t = np.linspace(0, 1, 17); rows.append(np.stack([232 + 80 * t + (2 + 3 * (v > 400)) * np.sin(t * 9 + j * .4), np.full(17, v + 0.) + 12 * np.sin(t * 5 + 1) * (v > 460), 121 - .03 * 80 * t + off * 1. + 3.5 * np.sin(t * 17 + j * .5) * (v > 380)], 1))
    add("Steer", "Cloth", loft(np.array(rows)))
    add("Steer", "Cloth", lump((330, 490, -20), (90, 40, 120), 6))

# --- leg shield and frame ---------------------------------------------------------------
uc = lambda v: np.interp(v, [335, 360, 450, 530, 650, 780, 900, 965], [508, 498, 466, 455, 482, 535, 596, 640])
wd = lambda q: uc(q[:, 1]) + np.interp(q[:, 1], [340, 480, 700, 880, 950], [70, 92, 82, 40, 26]) * (np.clip(np.abs(q[:, 0]) - 78, 0, 200) / 109) ** 1.35
sh = curve(sym(np.array([(0, 338), (62, 338), (120, 350), (152, 384), (172, 470), (187, 580), (187, 690), (176, 800), (152, 895), (118, 940), (90, 940), (90, 900), (102, 800), (113, 700), (109, 610), (92, 556), (0, 548)])), 6, (9, 10, 16))
shield = panel(sh, wd, 11, 13, 9, plane="front", both=False, folds=[([(176, 470), (178, 700), (150, 880)], 5, 22), ([(-176, 470), (-178, 700), (-150, 880)], 5, 22)])
B.add("Body", "Cream", mapped(shield, "front", (-200, 330, 200, 960)) if OLD else shield)
tun = solid(curve([(548, 470), (596, 505), (640, 560), (720, 620), (800, 668), (832, 688), (832, 772), (764, 786), (728, 812), (720, 884), (682, 914), (652, 944), (618, 892), (590, 800), (566, 700), (548, 600)], 6, (5, 6, 11)),
            [(556, 490, 118), (566, 700, 160), (610, 860, 160), (655, 930, 116), (640, 600, 104), (720, 690, 74), (830, 730, 62), (720, 860, 84), (650, 740, 128)], 40, p=2.6)
for o in (curve([(604, 716), (606, 690), (628, 665), (660, 684), (692, 716), (690, 738), (640, 744), (612, 734)], 5), curve([(612, 792), (650, 792), (676, 824), (660, 856), (628, 858), (612, 836)], 5)):
    hole, seam, tun = inset(tun, o, "side", None, 3, sink=9); add("Body", "Plastic", hole); add("Body", "Seam", seam)
add("Body", "Cream", tun); add("Body", "Dark", mir(lathe([(0, 11), (4, 11), (6, 5), (3, 4), (3, 0)], (694, 868, 96), seg=18)))
col = solid(curve([(506, 332), (556, 340), (530, 470), (490, 575), (452, 572), (416, 548), (428, 470), (462, 385)], 6, (0,)), 57, 24, p=2.8); add("Body", "Paint", col)
cf = lambda v: np.interp(v, [332, 385, 470, 548], [503, 458, 425, 413])
add("Body", "Chrome", panel(curve(sym(np.array([(0, 352), (27, 352), (30, 366), (30, 418), (22, 424), (0, 424)])), 5), lambda q: cf(q[:, 1]) - 10, 12, 5, 4, plane="front", both=False))
add("Body", "Dark", panel(curve(sym(np.array([(0, 366), (18, 366), (18, 376), (0, 376)])), 4), lambda q: cf(q[:, 1]) - 12, 6, 3, 2, plane="front", both=False), box((413, 482, 0), (6, 84, 206), 3).turn((0, 0, 1), .30, (416, 482, 0)))
B.add("Body", "Plate", mapped(box((408.5, 482, 0), (4, 78, 198), 0), "front", (-99, 443, 99, 521)).turn((0, 0, 1), .30, (416, 482, 0)))
spine = np.array([(560, 372, 0), (556, 440, 0), (566, 500, 0), (606, 548, 0), (668, 606, 0), (740, 654, 0), (810, 684, 0), (880, 684, 0)], float)
add("Body", "Paint", tube(spine + [6, -9, 0], [26, 30, 32, 32, 32, 32, 34, 34], 18, .62, up=(.5, -.86, 0)))
add("Body", "Chrome", mir(tube([(842, 676, 60), (842, 700, 68), (842, 768, 70)], [9, 10, 9], 10, 1.4, up=(0, 0, 1))), box((842, 670, 0), (19, 10, 128), 4))

# rear body, side covers
rear = solid(curve([(862, 526), (900, 516), (1100, 512), (1400, 480), (1500, 466), (1556, 474), (1552, 492), (1496, 556), (1440, 580), (1360, 588), (1240, 592), (1160, 612), (1096, 668), (1050, 770), (1000, 792), (930, 796), (852, 782), (838, 742), (838, 696), (884, 664), (904, 622), (896, 574)], 6, (0, 5, 6, 16)),
             [(870, 540, 78), (1000, 560, 108), (1200, 550, 114), (1400, 530, 96), (1540, 490, 60), (850, 740, 64), (960, 720, 92), (1080, 650, 104), (960, 620, 98)], 40, p=2.6, folds=[([(900, 600), (1010, 612), (1160, 598), (1400, 560), (1500, 520)], 9, 40)])
stripes("Body", "Paint", rear, ("Red", [(1082, 566), (1092, 556), (1188, 554), (1186, 568)]), ("Orange", [(1010, 580), (1070, 553), (1194, 548), (1190, 576)]), ("Gold", [(914, 554), (1070, 553), (1010, 580), (954, 582)]),
        ("Orange", [(1262, 562), (1400, 548), (1482, 533), (1462, 550), (1300, 568)]), ("Gold", [(1238, 554), (1400, 546), (1482, 533), (1462, 550), (1300, 570), (1244, 570)]))
cov = panel(curve([(868, 716), (902, 676), (980, 648), (1060, 648), (1104, 672), (1100, 706), (1058, 770), (1000, 790), (930, 772), (876, 768)], 6), [(870, 740, 84), (960, 710, 114), (1080, 680, 120), (1040, 770, 110)], 30, 16, 14)
stripes("Body", "Paint", cov, ("Red", [(916, 760), (928, 732), (1010, 700), (1086, 682), (1042, 728), (980, 746)]), ("Orange", [(900, 764), (912, 726), (1000, 694), (1092, 678), (1048, 734), (986, 752)]), ("Gold", [(878, 766), (900, 722), (1000, 688), (1096, 674), (1050, 738), (986, 756)]))
add("Body", "Chrome", mir(lathe([(0, 13), (5, 12), (6, 6), (3, 5), (3, 0)], (1003, 676, 117), seg=20)))
# mudguard and plate
add("Body", "Paint", solid(curve([(1068, 730), (1120, 660), (1190, 612), (1282, 594), (1380, 596), (1470, 574), (1500, 560), (1520, 610), (1552, 690), (1580, 750), (1608, 786), (1530, 764), (1514, 742), (1494, 690), (1440, 642), (1370, 612), (1282, 604), (1200, 624), (1130, 676), (1084, 740)], 6, (0, 10, 11, 19)), [(1080, 720, 46), (1282, 600, 52), (1450, 600, 56), (1540, 700, 60), (1600, 780, 40)], 18, p=2.8))
if TRADE:
    add("Body", "Rubber", box((1585, 845, 0), (7, 150, 104), 2).turn((0, 0, 1), -.18, (1585, 770, 0)))
lampb = solid(curve([(1494, 552), (1552, 488), (1562, 492), (1560, 552), (1512, 566)], 5, (0, 1, 3, 4)), 50, 10, p=3); add("Body", "Taillight", lampb)
pt = (1546, 640, 0)
add("Body", "Dark", box((1538, 640, 0), (10, 96, 150), 3).turn((0, 0, 1), -.42, pt)); B.add("Body", "Plate", mapped(box((1546, 640, 0), (4, 84, 200), 0), "front", (100, 598, -100, 682)).turn((0, 0, 1), -.42, pt))
for s in (1, -1):
    add("Body", "Dark", rod((1498, 596, s * 40), (1500, 598, s * 92), 9)); add("Body", "Amber", box((1504, 598, s * 112), (26, 34, 46), 8)); add("Body", "Dark", box((1494, 598, s * 112), (12, 38, 50), 4))

# --- seat ---------------------------------------------------------------------------------
seat = solid(curve([(829, 500), (846, 454), (882, 433), (1000, 435), (1100, 428), (1200, 414), (1310, 407), (1402, 398), (1432, 428), (1456, 462), (1424, 504), (1300, 520), (1200, 528), (880, 530), (846, 520)], 6), [(850, 480, 46), (940, 470, 86), (1130, 470, 110), (1300, 460, 106), (1430, 460, 88)], 42, p=2.3, folds=[([(1096, 528), (1130, 480), (1190, 440)], 5, 30)])
whole = seat
if TRADE:
    M("Foam", (.42, .27, .14), .95)
    r = np.random.default_rng(3)
    for c, a, b in (((908, 36), 46, 52), ((1052, -58), 40, 24), ((960, -30), 26, 22), ((1330, 40), 60, 26), ((1240, -50), 34, 20)):
        o = [(c[0] + a * k * np.cos(t), c[1] + b * k * np.sin(t)) for t, k in zip(np.linspace(0, 2 * np.pi, 17)[:-1], r.uniform(.62, 1.2, 16))]
        s_, seam, seat = inset(seat, o, "top", -1, 3, sink=2); add("Body", "Foam", s_); add("Body", "Seam", seam)
elif DAILY:
    M("SeatWorn", (.075, .068, .062), .9)
    r = np.random.default_rng(5)
    for c, a, b in (((960, 0), 74, 46), ((1310, 10), 66, 48)):
        o = [(c[0] + a * k * np.cos(t), c[1] + b * k * np.sin(t)) for t, k in zip(np.linspace(0, 2 * np.pi, 21)[:-1], r.uniform(.8, 1.1, 20))]
        s_, seat = cut(seat, o, "top", -1); add("Body", "SeatWorn", s_)
strap = cut(whole, [(1163, 380), (1190, 380), (1196, 560), (1172, 560)], "side", None, 0)[0]; add("Body", "Dark", strap.grow(3)); add("Body", "Seat", seat)
add("Body", "Dark", solid(curve([(866, 520), (1420, 500), (1410, 516), (880, 536)], 6, (0, 1, 2, 3)), 84, 5))

# --- behind the seat: grab rail or rack ---------------------------------------------------
loop = lambda p: np.array(p + [(u, v, -w) for u, v, w in p[::-1]], float)
if not TRADE:
    add("Body", "Chrome", tube(loop([(1236, 538, 118), (1300, 526, 119), (1410, 511, 116), (1448, 484, 112), (1488, 424, 100), (1508, 407, 74), (1512, 405, 30)]), 9.5, 12))
if DAILY:
    rk = [(1420, 470, 100), (1470, 424, 100), (1560, 414, 98), (1636, 408, 92), (1650, 407, 60), (1652, 407, 20)]
    add("Body", "Chrome", tube(loop(rk), 8.5, 10), *[rod((u, v, -96), (u, v, 96), 6.5) for u, v in ((1476, 423), (1520, 418), (1564, 414), (1608, 410))], *[rod((1470, 420, w), (1648, 407, w), 5.5) for w in (-34, 34)], *[tube([(1440, 520, s * 84), (1500, 480, s * 90), (1590, 412, s * 94)], 7, 8) for s in (1, -1)])
    add("Body", "Chrome", *[tube([(1604, 410, s * 92), (1606, 436, s * 92)], 6, 8) for s in (1, -1)])
if TRADE:
    rk = [(1210, 458, 118), (1400, 456, 118), (1580, 452, 112), (1606, 452, 80), (1610, 452, 20)]
    add("Body", "Chrome", tube(loop(rk), 9, 10), *[rod((u, 455, -116), (u, 455, 116), 6.5) for u in (1462, 1510, 1558)], *[rod((1455, 455, w), (1606, 453, w), 5.5) for w in (-40, 0, 40)], *[tube([(1218, 540, s * 112), (1216, 500, s * 118), (1218, 458, s * 118)], 8, 8) for s in (1, -1)], *[tube([(1440, 540, s * 80), (1470, 490, s * 100), (1500, 455, s * 112)], 7.5, 8) for s in (1, -1)])
    M("Weave", image=weave((1536, 512), cols=78), rough=.85); M("Cane", (.50, .33, .15), .8)
    for s in (1, -1):
        w0, w1 = 128, 292; cu, cw = 1322, (w0 + w1) / 2
        side = []                                                # tapering box with rounded corners, open at the top
        for v, k in ((524, 1.), (590, .985), (660, .965), (730, .945), (790, .92), (800, .88)):
            q = np.array(Polygon([(-160 * k, -78 * k), (160 * k, -78 * k), (160 * k, 78 * k), (-160 * k, 78 * k)]).buffer(-26).buffer(26, quad_segs=4).exterior.coords)
            side.append(np.stack([cu + q[:, 0], np.full(len(q), float(v)), s * (cw + q[:, 1])], 1))
        side = np.array(side)
        a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(side[0], axis=0), axis=1))]; a /= a[-1]
        m = loft(side)
        near = np.array([np.argmin(((side.reshape(-1, 3) - p) ** 2).sum(1)) for p in m.p]) if len(m.p) != side.shape[0] * side.shape[1] else np.arange(len(m.p))
        m.uv = np.stack([a[near % side.shape[1]], 1 - (m.p[:, 1] - 524) / 276], 1)
        mid = np.array([cu, 0, s * cw])
        if (((m.p - mid) * m.n)[:, [0, 2]]).sum(1).mean() < 0: m = turned(m)
        B.add("Body", "Weave", m, turned(m.grow(-7)))
        o = Polygon(side[-1][:, [0, 2]]); bottom = panel(np.array(o.exterior.coords), 0, 1, 1, .5, plane="top", both=False); B.add("Body", "Weave", Mesh(bottom.p + [0, 800 - bottom.p[:, 1].mean(), 0], bottom.t, bottom.n, np.stack([(bottom.p[:, 0] - 1150) / 960, (bottom.p[:, 2] - s * cw) / 160 + .5], 1)))
        lid = panel(Polygon([(x, z) for x, z in side[0][:, [0, 2]]]).buffer(4), 0, 10, 14, 6, plane="top", both=False)       # flat woven lid
        B.add("Body", "Weave", Mesh(lid.p + [0, 520 - lid.p[:, 1].min(), 0], lid.t, lid.n, np.stack([(lid.p[:, 0] - 1150) / 960, (lid.p[:, 2] - s * cw) / 160 + .5], 1)))
        for v, k in ((527, 1.02), (546, 1.02)):
            add("Body", "Cane", tube(np.stack([cu + (side[0][:, 0] - cu) * k, np.full(len(side[0]), float(v)), s * cw + (side[0][:, 2] - s * cw) * k], 1), 8, 8, cap=False))
        for u in (1256, 1392):                                   # rubber straps round basket and rack
            add("Body", "Dark", tube([(u, 446, 0), (u, 446, s * 112), (u, 508, s * 150), (u, 512, s * 296), (u, 540, s * 300), (u, 700, s * 294), (u, 798, s * 280), (u, 806, s * 262), (u, 806, s * 136), (u, 792, s * 128)], 9, 8, .34, up=(0, 0, 1), smooth_=False))
        add("Body", "Dark", tube([(1256, 560, s * 303), (1320, 640, s * 300), (1392, 740, s * 293)], 5, 6), tube([(1392, 560, s * 303), (1320, 640, s * 302), (1256, 740, s * 293)], 5, 6))
if DAILY:
    # shopping bag on the hook behind the leg shield
    add("Body", "Chrome", tube([(585, 500, -96), (606, 498, -130), (616, 512, -138), (606, 522, -138)], 5, 8))
    c = np.array([612., 0, -138]); rows = []
    for v, a, b in ((512, 5, 4), (534, 12, 9), (556, 9, 8), (580, 26, 18), (620, 42, 30), (680, 54, 38), (730, 56, 40), (756, 44, 30), (766, 16, 10), (767, 2, 2)):
        t = np.linspace(0, 2 * np.pi, 33); k = 1 + .10 * np.sin(t * 7 + v * .02) * np.clip((700 - v) / 130, .1, 1)
        rows.append(np.stack([c[0] + (v - 512) * .06 + a * k * np.cos(t), np.full(33, float(v)), c[2] + b * k * np.sin(t)], 1))
    add("Body", "Bag", loft(np.array(rows)))
    add("Body", "Fruit", *[lump((612 + x, y, -138 + z), (40, 38, 40), i, .02) for i, (x, y, z) in enumerate(((-6, 738, 10), (34, 736, -8), (10, 706, -6), (44, 704, 12)))])

# --- engine ---------------------------------------------------------------------------------
add("Body", "Engine", solid(curve([(728, 808), (780, 786), (900, 788), (930, 820), (926, 896), (860, 910), (760, 906), (726, 876)], 6), 84, 20))
for i in range(8):                                               # the cylinder lies flat, pointing forward
    add("Body", "Engine", box((640 + 11 * i, 850, 0), (5, 84, 118), 2))
add("Body", "Alloy", solid(curve([(580, 818), (626, 808), (636, 850), (626, 892), (584, 886)], 5), 52, 12), rod((646, 850, 0), (740, 850, 0), 34))
for s in (1, -1):
    c = panel(curve([(724, 812), (760, 790), (880, 788), (908, 802), (924, 850), (916, 892), (850, 906), (760, 900), (728, 880)], 6), 116, 40, 14, 12, both=False); add("Body", "Alloy", c if s > 0 else right(c))
    m = lathe([(-10, 60), (6, 60), (13, 54), (13, 46), (9, 44), (9, 0)], (797, 855, 114), seg=40, sharp=40); add("Body", "Alloy", m if s > 0 else right(m))
    m = plate(Point(0, 0).buffer(1, 24), 122, 125).move((0, 0, 0)); m.p = m.p * [36, 8, 1] + [797, 855, 0]; add("Body", "Engine", m if s > 0 else right(m))
    add("Body", "Spoke", *[bolt((u, v, s * 117), 6, (0, 0, s)) for u, v in ((742, 806), (890, 808), (906, 878), (742, 884), (830, 796), (850, 898))])
    add("Body", "Rubber", rod((868, 936, s * 150), (868, 936, s * 228), 15)); add("Body", "Dark", rod((868, 936, s * 110), (868, 936, s * 150), 8))
    add("Body", "Rubber", rod((1150, 838, s * 128), (1150, 838, s * 196), 13)); add("Body", "Dark", tube([(1204, 782, s * 112), (1176, 812, s * 118), (1150, 838, s * 128)], [15, 13, 12], 10, .6, up=(0, 0, 1)))
    # swing arm, shock absorber
    add("Body", "Paint", tube([(925, 838, s * 78), (1080, 846, s * 88), (1230, 860, s * 88), (1300, 864, s * 88)], [20, 22, 21, 17], 12, .6, up=(0, 0, 1))); add("Body", "Spoke", bolt((1284, 864, s * 100), 15, (0, 0, s)))
    a, b = np.array([1212., 552, s * 120]), np.array([1268., 834, s * 108]); L = lambda t: a + (b - a) * t
    add("Body", "Chrome", lathe([(-8, 15), (6, 15), (10, 9), (10, 0)], a, (0, 0, s), 20), lathe([(-8, 13), (12, 13), (15, 8), (15, 0)], b, (0, 0, s), 20))
    if OLD:
        add("Body", "Chrome", rod(L(.03), L(.22), 21)); add("Body", "Spoke", rod(L(.2), L(.9), 9), rod(L(.72), L(.98), 14)); add("Body", "Rubber", spring(L(.2), L(.74), 21, 8, 5.5))
    else:
        add("Body", "Chrome", rod(L(.04), L(.14), 16), tube([L(.12), L(.14), L(.48), L(.49)], [20, 25, 25, 22], 24), tube([L(.49), L(.74), L(.76)], [19, 19, 15], 22), rod(L(.74), L(.98), 11))
add("Body", "Spoke", rod(np.array(RW) - [0, 0, 98], np.array(RW) + [0, 0, 98], 9))
add("Body", "Chrome", tube([(760, 890, 70), (758, 930, 110), (786, 968, 128), (850, 974, 130), (930, 968, 128), (950, 940, 110)], 10, 10), right(tube([(760, 890, 70), (758, 930, 110), (786, 972, 128), (850, 978, 130), (930, 972, 128), (950, 940, 110)], 10, 10)), rod((790, 968, -128), (790, 968, 128), 9))
# gear lever left, kick starter and exhaust right
add("Body", "Spoke", tube([(700, 880, 134), (760, 896, 136), (830, 896, 138), (944, 876, 140)], 7, 8), rod((830, 896, 100), (830, 896, 146), 13)); add("Body", "Rubber", rod((700, 880, 128), (700, 880, 176), 11), rod((944, 876, 132), (944, 876, 178), 11))
add("Body", "Chrome", tube([(906, 902, -120), (946, 890, -142), (966, 850, -146), (988, 786, -150), (972, 776, -152), (930, 764, -156)], [13, 11, 9, 9, 9, 9], 10)); add("Body", "Rubber", tube([(966, 774, -152), (924, 762, -157)], 13, 10))
c0, c1 = np.array([1020., 928, -146]), np.array([1448., 902, -150]); ax = unit(c1 - c0)
add("Body", "Exhaust", tube([(606, 896, -10), (630, 930, -40), (690, 944, -86), (800, 942, -112), (940, 938, -138)], 14, 14), tube([(930, 939, -138), (960, 936, -140), c0, c0 + ax * 12], [16, 19, 29, 31], 24), tube([c0 + ax * 10, c0 + ax * 200, c1 - ax * 40, c1 - ax * 12], [31, 35, 38, 38], 28))
add("Body", "Exhaust", lathe([(-14, 41), (-2, 41), (6, 36), (6, 14), (-10, 13), (-10, 0)], c1 - ax * 6, ax, 28), lathe([(-3, 32), (0, 35), (5, 35), (8, 32)], c0 + ax * 14, ax, 28))
add("Body", "Dark", box((1240, 890, -118), (22, 40, 40), 4))
# chain case, left
add("Body", "Paint" if not OLD else "Dark", panel(curve([(940, 806), (1100, 792), (1270, 776), (1340, 800), (1366, 850), (1330, 830), (1270, 818), (1100, 836), (940, 846)], 6, (0, 8)), 66, 26, 7, 6, both=False))
for v0, v1 in ((818, 780), (880, 948)):
    add("Body", "Engine", tube([(930, v0, 51), (1282, v1, 51)], 6, 6, .7, up=(0, 0, 1)))
add("Body", "Spoke", tube([(1290, 940, -58), (1160, 930, -60), (960, 900, -70)], 5, 8))

# side stand (left) and the folded centre stand
add("Stand", "Dark", tube([(905, 985, 96), (1010, 978, 118), (1120, 984, 134)], [11, 9, 9], 10), box((1134, 986, 137), (44, 12, 34), 4))
add("Body", "Dark", *[tube([(930, 950, s * 60), (1040, 976, s * 74), (1140, 988, s * 84)], 10, 10) for s in (1, -1)], rod((1010, 968, -70), (1010, 968, 70), 8), box((905, 975, 88), (40, 44, 26), 6))

at = lambda *q: [round(float(x), 4) for x in B.m(q)[0]]
B.save(sys.argv[1], dict(kind="motorbike", wheelRadius=[round(R * B.k, 4)] * 2, wheelbase=round((RW[0] - FW[0]) * B.k, 3), seat=at(1010, 440, 0), pillion=at(1290, 414, 0),
                         grips=[at(645, 252, 245), at(645, 252, -245)], feet=[at(868, 920, 190), at(868, 920, -190)], standAngle=1.15))
