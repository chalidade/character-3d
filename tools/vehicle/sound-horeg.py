"""A white pickup that tows a wall of speakers, lamps and an LED screen: sound-horeg.py out.glb. The cab is cut from
its outlines in pixels, like the other cars; the bed and everything on the trailer are laid out in metres."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point, Polygon
from shape import Mesh, box, curve, cut, lathe, line, mapped, plate, poly, rim, tube, turned
from car import Car, Skin, number_plate, sym
from livery import BOLD, fit, soft, steel_wheels, stick, words
from wheels import rod, tyre

K = .00236; MID, GROUND = 900, 952                               # metres per pixel, middle of the wheelbase, road
FW, RW, R = (415, 818), (1385, 818), 133
rect = lambda x0, y0, x1, y1, r=16: Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]).buffer(-r).buffer(r)

# --- the pickup's cab --------------------------------------------------------------------------------------------
hull = [(96, 790), (52, 744), (30, 722), (25, 690), (29, 650), (52, 636), (56, 590), (66, 535), (92, 468), (128, 402), (204, 298), (264, 218), (322, 146), (390, 108), (480, 84), (590, 74), (668, 76), (700, 88), (712, 120), (716, 300), (716, 640), (712, 770), (690, 792), (560, 800), (270, 802)]
wide = [(800, 372), (690, 374), (600, 370), (500, 368), (400, 358), (300, 340), (200, 318), (120, 296), (70, 270)]
sk = Skin(curve(hull, 8, (0, 19, 20, 21)), [(u, v, w + d) for u, d in ((60, -26), (300, -4), (700, 0)) for v, w in wide], (46, 10, 372, 3.0), (14, 250), 30, cell=16, folds=[(line([(170, 466), (716, 456)], 9), 6, 30)])
C = Car(K, MID, GROUND, (.78, .79, .78), sk, (FW, RW), R, seat=(.10, .105, .115), light=(.17, .18, .19)); B, add, M = C.B, C.B.add, C.B.material
M("Steel", (.52, .54, .56), .42, .6); M("PlateW", image=number_plate("L 1945 HRG"), rough=.5); M("Bed", (.70, .71, .70), .45, .1)
rest = C.rest; F = lambda p: p[:, [2, 1]]; front = lambda p: p[:, 0] < 420
door = curve([(166, 648), (153, 520), (168, 410), (310, 192), (365, 160), (592, 150), (590, 380), (612, 412), (612, 640), (602, 648)], 8, (0, 5, 7, 8, 9))
frame = soft([(178, 408), (336, 196), (386, 168), (584, 158), (582, 402)], 5); glass = soft([(268, 378), (346, 252), (400, 208), (574, 202), (574, 378)], 9); hinge = (167, 520)
for s, e in ((1, "L"), (-1, "R")):
    n = "DoorF" + e; B.node(n, (*hinge, s * (sk.side(np.array([hinge]))[0] - 14)), "Body", extras=dict(openAngle=round(-s * 1.1, 2)))
    whole, rest = cut(rest, poly(door), "side", s); d, _ = cut(whole, poly(door).buffer(-2.4), "side", s); d = C.window(n, d, frame, glass, s)
    a, d = cut(d, rect(500, 439, 564, 465, 9), "side", s); add(n, "Black", C.bowl(a, (532, 452), 34, 7)); C.sheet(n, d, lining="Light", deep=22)
    b, rest = cut(rest, poly(frame), "side", s, .45); add("Body", "Black", b); A = 166
    _, rest = cut(rest, Point(FW).buffer(A, 24).union(Polygon([(FW[0] - A, FW[1]), (FW[0] + A, FW[1]), (FW[0] + A, 1018), (FW[0] - A, 1018)])), "side", s)
    _, rest = cut(rest, Polygon([(FW[0] - A, s * 130), (FW[0] + A, s * 130), (FW[0] + A, s * 500), (FW[0] - A, s * 500)]), "top", 1, .8)
a, rest = cut(rest, rect(-352, 536, 352, 634, 8), F, front); add("Body", "Black", a.grow(-6), rim(a, 10))      # black face with square lamps
for s in (1, -1):
    z = rect(min(s * 206, s * 316), 545, max(s * 206, s * 316), 624, 8); m, _ = cut(sk.mesh, z, F, front); add("Body", "Housing", m.grow(2)); add("Body", "Lens", m.grow(10), rim(m.grow(10), 9)); m, _ = cut(sk.mesh, z.buffer(-10), F, front); add("Body", "Lamp", m.grow(5))
    m, _ = cut(sk.mesh, rect(min(s * 322, s * 348), 545, max(s * 322, s * 348), 624, 6), F, front); add("Body", "Amber", m.grow(7), rim(m.grow(7), 8))
for v in (556, 576, 596, 616):
    C.strip("Body", "Housing", "front", [(-190, v), (0, v), (190, v)], 3.5, 3)
m, _ = cut(sk.mesh, rect(-372, 664, 372, 760, 14), F, front); add("Body", "Trim", m.grow(10), rim(m.grow(10), 12))                  # bumper
u = sk.front(np.array([[0., 712.]]))[0]; add("Body", "PlateW", mapped(plate(Polygon([(-92, 682), (92, 682), (92, 742), (-92, 742)]), u - 12, u - 20, "front"), "front", (-92, 682, 92, 742)))
rest = C.pane("Body", rest, soft(sym([(0, 143), (262, 147), (286, 159), (332, 392), (318, 404), (0, 408)]), 7), F, lambda p: (p[:, 0] < 520) & (p[:, 1] < 470), 12)
rest = C.pane("Body", rest, rect(-230, 160, 230, 372, 20), F, lambda p: p[:, 0] > 600, 12)
for w0, w1, w2 in ((262, 140, -22), (-2, -150, -272)):
    C.strip("Body", "Black", "front", [(w0, 416), (w1, 374), (w1 - 60, 368)], [6, 5, 4], 8); C.strip("Body", "Black", "front", [(w1 + 70, 380), (w1 - 40, 376), (w2, 380)], [3, 4, 3], 12)
C.mirrors([(372, 298), (380, 288), (424, 288), (430, 298), (430, 368), (422, 376), (382, 376), (372, 368)], 222, [(248, 394, 350), (242, 378, 372), (240, 348, 384)], mat="Black")
C.sheet("Body", rest, lining="Light", deep=18)
add("Body", "Trim", box((330, 742, 0), (440, 18, 640)), box((640, 700, 0), (120, 90, 640)))
grips = C.cockpit(505 - 925 - 34, 566 - 600, "Trim", 300, .42)
for w in (165, -165):
    C.seat(505, 564, w, 92, .20, 225, both=False); add("Body", "Trim", box((415, 684, w), (190, 110, 170), 10))
steel_wheels(C, 300, 96, 166)

# --- metres from here on: x to the left, y up, z forward ------------------------------------------------------------------
Uz, Vy = lambda z: MID - z / K, lambda y: GROUND - y / K
P = lambda x, y, z: (Uz(z), Vy(y), x / K)


def bx(node, mat, x0, x1, y0, y1, z0, z1, bevel=.012, tilt=None):
    """A block with cut edges; tilt: (axis in x, y, z; angle) around its middle."""
    h = np.array([z1 - z0, y1 - y0, x1 - x0]) / K / 2; b = min(bevel / K, h.min() * .6); Q, N, T_ = [], [], []

    def face(q, n):
        n = np.array(n, float); n /= np.linalg.norm(n); k = len(Q); Q.extend(q); N.extend([n] * len(q))
        t = [(k, k + 1, k + 2)] + ([(k, k + 2, k + 3)] if len(q) == 4 else []); T_.extend(t if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else [a[::-1] for a in t])
    for a in range(3):
        c, d = (a + 1) % 3, (a + 2) % 3
        for s in (1, -1):
            def at(i, j, l=a, m=c, o=d, r=s):
                v = np.zeros(3); v[l], v[m], v[o] = r * h[l], i * (h[m] - b), j * (h[o] - b); return v
            e = np.eye(3)[a] * s; face([at(-1, -1), at(1, -1), at(1, 1), at(-1, 1)], e)
            if b > 0:
                for r in (1, -1):                               # the edge between this face and the next axis' face
                    f = np.zeros(3); f[a], f[c], f[d] = s * (h[a] - b), r * h[c], h[d] - b; g = f * [1 if k != d else -1 for k in range(3)]; face([at(r, 1), at(r, -1), g, f], e + np.eye(3)[c] * r)
    if b > 0:
        for s in np.stack(np.meshgrid(*[(1, -1)] * 3), -1).reshape(-1, 3):
            face([s * (h - b * (np.arange(3) != k)) for k in range(3)], s)
    m = Mesh(np.array(Q), np.array(T_), np.array(N)).move(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    if tilt:
        (a, b_, c), t = tilt; m = m.turn((-c, -b_, a), -t, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))      # the drawing's axes are left-handed
    add(node, mat, m)


def bar(node, mat, p, q, r, seg=8):
    add(node, mat, rod(P(*p), P(*q), r / K, seg))


def disc(node, mat, at, profile, axis=(0, 0, 1), seg=24):
    """A turned shape: (distance along the axis, radius)."""
    x, y, z = axis; add(node, mat, lathe([(h / K, r / K) for h, r in profile], P(*at), (-z, -y, x), seg))


def pic(node, mat, x0, x1, y0, y1, z, back=False):
    """A flat picture that faces forward (or back), read from that side."""
    q = np.array([P(x, y, z) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]); n = np.tile((1. if back else -1., 0, 0), (4, 1))
    l = (lambda x: (x1 - x) / (x1 - x0)) if back else (lambda x: (x - x0) / (x1 - x0)); uv = [(l(x), (y - y0) / (y1 - y0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    t = np.array([(0, 1, 2), (0, 2, 3)]); g = np.cross(q[1] - q[0], q[2] - q[0]) @ n[0]; add(node, mat, Mesh(q, t if g > 0 else t[:, ::-1], n, np.array(uv)))


def night(name, k=1.):
    """This material only glows when the show is on."""
    B.g.g["materials"][B.mats[name]]["extras"] = dict(night=k)


# --- the pickup's bed -----------------------------------------------------------------------------------------------------------
z1, z0, w, fl = .40, -2.20, .82, .74
bx("Body", "Trim", -.36, -.28, .42, .56, z0 + .02, 1.5); bx("Body", "Trim", .28, .36, .42, .56, z0 + .02, 1.5)
bx("Body", "Bed", -w, w, fl - .07, fl, z0, z1); bar("Body", "Dark", (-.70, .316, -1.145), (.70, .316, -1.145), .035)
for s in (1, -1):
    bx("Body", "Paint", min(s * w, s * (w - .035)), max(s * w, s * (w - .035)), fl, fl + .36, z0, z1, .01)
    for z in np.linspace(z0 + .14, z1 - .14, 7):
        bx("Body", "Bed", min(s * w, s * (w + .022)), max(s * w, s * (w + .022)), fl + .03, fl + .33, z - .02, z + .02, .006)
    bx("Body", "Steel", min(s * w, s * (w + .025)), max(s * w, s * (w + .025)), fl + .335, fl + .365, z0, z1, .006)
    bx("Body", "Rubber", s * .71 - .13, s * .71 + .13, .24, .60, -1.62, -1.605, .004)
    bx("Body", "Red", s * .62 - .10, s * .62 + .10, fl - .20, fl - .10, z0 - .03, z0, .008); bx("Body", "Amber", s * .45 - .06, s * .45 + .06, fl - .20, fl - .10, z0 - .03, z0, .008)
    bar("Body", "Paint", (s * (w - .04), fl, z1 - .04), (s * (w - .04), 1.98, z1 - .04), .025)
bx("Body", "Paint", -w, w, fl, fl + .36, z0, z0 + .035); bx("Body", "Paint", -w, w, fl, fl + .36, z1 - .035, z1); bx("Body", "Dark", -.75, .75, fl - .24, fl - .07, z0 - .005, z0 + .06)
for y in (1.30, 1.64, 1.98):
    bar("Body", "Paint", (-w + .04, y, z1 - .04), (w - .04, y, z1 - .04), .02)
for x in np.linspace(-.55, .55, 5):
    bar("Body", "Paint", (x, fl + .3, z1 - .04), (x, 1.98, z1 - .04), .014)
hx, hy = z0 - .14, .46                                           # tow hook
bx("Body", "Steel", -.05, .05, hy - .06, hy + .02, hx - .02, z0 + .1); disc("Body", "Chrome", (0, hy + .02, hx), [(0, .03), (.05, .03), (.08, .015), (.09, 0)], (0, 1, 0))

# --- the trailer ------------------------------------------------------------------------------------------------------------------
Zt = -5.45                                                       # middle of its axles; the hitch is hx
T = "Trailer"; B.node(T, P(0, hy, hx), "Body", extras=dict(length=round(hx - Zt, 3)))
z = lambda a: Zt + a                                             # along the trailer, forward from its axles
rng = np.random.default_rng(4)


def box_paint(rgb, seed=2):
    a = np.random.default_rng(seed).normal(0, 1, (128, 128, 1)) * 5 + np.array(rgb); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


M("Case", (.030, .031, .034), .72); M("Grey", (.085, .088, .095), .6); M("Cone", (.018, .018, .02), .55); M("Ring", (.13, .13, .14), .4, .5); M("Blue", (.03, .10, .30), .5); M("Truss", (.74, .75, .77), .28, .9); M("Wood", (.42, .26, .10), .6); M("Gold", (.66, .44, .12), .4, .3)
M("Genset", (.80, .47, .06), .45, .1); M("Deck", (.10, .105, .115), .7, .3); M("Strap", (.60, .42, .16), .8); M("Silver", (.80, .82, .84), .22, .9); M("Cable", (.015, .015, .016), .7)
M("Flood", (.86, .88, .9), .2, .2, glow=(1, .97, .9)); night("Flood"); M("LensOn", (.50, .56, .62), .08, .3, glow=(1.0, 1.0, 1.0)); night("LensOn", 2.2); M("Blinder", (.95, .80, .45), .3, glow=(1, .72, .28)); night("Blinder", 1.8); M("Led", (.82, .95, .72), .25, glow=(.75, 1, .45)); night("Led", 1.8)
M("Shine", (1, 1, 1), 1, alpha=.10, double=True, glow=(1, 1, 1)); night("Shine", .5)

# LED screen: dots over a slanted pink to purple sweep that repeats sideways, so it can scroll
n = 512; y_, x_ = np.mgrid[:n, :n] / n; t = (x_ + y_) % 1; k = (.5 - .5 * np.cos(2 * np.pi * t))[..., None]
a = np.array([255, 92, 128]) * (1 - k) + np.array([134, 78, 246]) * k; j = (np.mgrid[:n, :n] % 8 - 3.5) ** 2; dots = (j[0] + j[1] < 9)[..., None]
im = Image.fromarray((a * (.30 + .70 * dots)).astype(np.uint8)); M("Screen", image=im, rough=.35); m = B.g.g["materials"][B.mats["Screen"]]; m["pbrMetallicRoughness"]["baseColorFactor"] = [.35, .35, .38, 1]
m.update(emissiveTexture=dict(index=B.g.texture(im)["index"]), emissiveFactor=[1, 1, 1], extras=dict(night=1.15)); B.g.g["samplers"].append(dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497))
for i in (m["emissiveTexture"]["index"], m["pbrMetallicRoughness"]["baseColorTexture"]["index"]):
    B.g.g["textures"][i]["sampler"] = len(B.g.g["samplers"]) - 1

# chassis: deck, two axles, drawbar, jacks
dk, dw, d0, d1 = .62, 1.06, -1.75, 1.28
bx(T, "Deck", -dw, dw, dk - .10, dk, z(d0), z(d1), .02)
for s in (1, -1):
    bx(T, "Deck", s * .62 - .05, s * .62 + .05, dk - .24, dk - .10, z(d0), z(d1)); bar(T, "Deck", (s * .60, dk - .17, z(d1 - .05)), (0, hy, hx), .045, 10)
    bx(T, "Red", s * .82 - .16, s * .82 + .16, dk - .22, dk - .11, z(d0) - .03, z(d0) + .01); bx(T, "Amber", s * .56 - .07, s * .56 + .07, dk - .22, dk - .11, z(d0) - .03, z(d0) + .01)
    bx(T, "Deck", s * .92 - .20, s * .92 + .20, dk - .10, dk - .04, z(-.78), z(.78), .02)
bx(T, "Deck", -.95, .95, dk - .26, dk - .10, z(d0) - .005, z(d0) + .05); bx(T, "Steel", -.09, .09, hy - .05, hy + .10, hx - .16, hx + .05)
pic(T, "PlateW", -.19, .19, dk - .235, dk - .11, z(d0) - .012, back=True)
rw = .27
for i, a in enumerate((.36, -.36)):
    bar(T, "Dark", (-.95, rw, z(a)), (.95, rw, z(a)), .035)
    for s, e in ((1, "L"), (-1, "R")):
        nn = f"Tow{i}{e}"; c = np.array(P(s * .93, rw, z(a))); B.node(nn, c, T); r = rw / K; h = 40
        add(nn, "Rubber", tyre(c, r, 2 * h, r * .62, "car", 40, .2)); m = lathe([(h * .8, r * .62), (h * .3, r * .56), (h * .25, r * .3), (h * .7, r * .24), (h * .7, 0)], c, seg=32); add(nn, "Silver", m if s > 0 else lathe([(-b, q) for b, q in [(h * .8, r * .62), (h * .3, r * .56), (h * .25, r * .3), (h * .7, r * .24), (h * .7, 0)]][::-1], c, seg=32))
        for g in np.arange(5) * 2 * np.pi / 5:
            q = c + [r * .16 * np.cos(g), r * .16 * np.sin(g), 0]; add(nn, "Dark", rod(q + [0, 0, s * h * .6], q + [0, 0, s * h * .85], r * .035, 6))
for s in (1, -1):                                               # jacks: let down when it stands
    for a in (d0 + .16, d1 - .10):
        bx(T, "Steel", s * 1.02 - .05, s * 1.02 + .05, dk - .34, dk + .02, z(a) - .05, z(a) + .05)
B.node("Jacks", P(0, 0, Zt), T, extras=dict(up=.26))
for s in (1, -1):
    for a in (d0 + .16, d1 - .10):
        bar("Jacks", "Silver", (s * 1.02, .03, z(a)), (s * 1.02, dk - .10, z(a)), .028); bx("Jacks", "Steel", s * 1.02 - .10, s * 1.02 + .10, 0, .03, z(a) - .10, z(a) + .10)

# speakers: cabinets with a cone, or a horn
B.node("Cones", P(0, 0, Zt), T)


def speaker(x0, x1, y0, y1, zf, deep, kind="cone", mat="Case"):
    bx(T, mat, x0, x1, y0 + .004, y1 - .004, zf - deep, zf, .014); cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) * .42
    if kind == "horn":                                          # a square mouth narrowing to a slot
        w_, h_ = (x1 - x0) / 2 - .035, (y1 - y0) / 2 - .035; q = [(cx + a * w_, cy + b * h_, zf + .004) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; i = [(cx + a * w_ * .28, cy + b * h_ * .16, zf + .001) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j in range(4):
            l = (j + 1) % 4; p = np.array([P(*v) for v in (q[j], q[l], i[l], i[j])]); mid = np.array([[.9, .35, 0], [.9, 0, -.35], [.9, -.35, 0], [.9, 0, .35]][j]); nrm = np.tile(-mid * [1, -1, 1] / np.linalg.norm(mid), (4, 1)); t_ = np.array([(0, 1, 2), (0, 2, 3)])
            if np.cross(p[1] - p[0], p[2] - p[0]) @ [-1, 0, 0] < 0: t_ = t_[:, ::-1]
            add(T, "Grey" if j % 2 else "Cone", Mesh(p, t_, nrm))
        bx(T, "Cable", cx - w_ * .28, cx + w_ * .28, cy - h_ * .16, cy + h_ * .16, zf, zf + .006, 0)
    else:
        disc(T, "Ring", (cx, cy, zf), [(0, r), (.016, r), (.02, r * .94), (.004, r * .90)], seg=28)
        disc("Cones", "Cone", (cx, cy, zf), [(.012, r * .92), (.018, r * .84), (.003, r * .78), (.004, r * .30), (.022, r * .24), (.030, r * .12), (.031, 0)], seg=28)


for s in (1, -1):
    side = lambda a, b: tuple(sorted((s * a, s * b)))
    for i, (a, b) in enumerate(((.62, 1.12), (1.12, 1.62), (1.62, 2.15), (2.15, 2.72))):      # the tall inner stack
        speaker(*side(1.06, 1.60), a + .06, b + .06, z(.62), .72, "cone" if i in (1, 3) else "horn")
    speaker(*side(1.04, 1.56), 2.80, 3.30, z(.56), .52, "cone")
    for i in range(4):                                         # flight cases outside it, one of them blue
        bx(T, "Blue" if i == 1 else "Grey", *side(1.62, 1.92), .68 + i * .54, 1.21 + i * .54, z(-.05), z(.50), .02)
        bx(T, "Gold", *side(1.918, 1.932), .70 + i * .54, .73 + i * .54, z(-.05), z(.50), .003)
    speaker(*side(.02, .52), 1.16, 1.68, z(.50), .70, "cone", "Blue"); speaker(*side(.53, 1.05), 1.16, 1.68, z(.50), .70, "horn")
    for i in range(3):
        speaker(*side(.02, 1.05), 1.70 + i * .42, 2.10 + i * .42, z(.42), .60, "horn")
    bx(T, "Case", *side(1.04, 1.93), .62, .68, z(-.15), z(.62), .01)
for r_ in range(4):                                            # four rows of small ones on top, held by wooden posts
    for x in (-.375, -.125, .125, .375):
        speaker(x - .122, x + .122, 3.02 + r_ * .36, 3.36 + r_ * .36, z(.36), .42, "cone", "Grey")
for x in (-.385, -.13, .13, .385):
    bx(T, "Wood", x - .018, x + .018, 2.98, 4.52, z(.385), z(.42), .004)
bx(T, "Case", -1.05, 1.05, 2.90, 3.00, z(-.18), z(.42), .01); bx(T, "Case", -.98, .98, dk, 1.14, z(-.10), z(.48), .01)
for s in (1, -1):                                              # slanted wings
    bx(T, "Grey", s * 1.15 - .56, s * 1.15 + .56, 3.72, 4.06, z(.26), z(.36), .01, ((0, 0, 1), s * .42))

# trusses: four chords and zigzag bars
def truss(p, q, a=.24, r=.018, cells=None):
    p, q = np.array(p, float), np.array(q, float); d = q - p; l = np.linalg.norm(d); d /= l; u = np.cross(d, (0, 0, 1)); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .1 else np.array([1., 0, 0]); v = np.cross(d, u); c = [(i * u + j * v) * a / 2 for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    for o in c:
        bar(T, "Truss", p + o, q + o, r)
    m = cells or max(2, round(l / a / 1.1))
    for i in range(m):
        for j in range(4):
            e = c[j], c[(j + 1) % 4]; f = i % 2; bar(T, "Truss", p + d * l * i / m + e[f], p + d * l * (i + 1) / m + e[1 - f], r * .55, 5)
    for end in (p, q):
        for j in range(4):
            bar(T, "Truss", end + c[j], end + c[(j + 1) % 4], r * .7, 5)


zt = z(.98)
for s in (1, -1):
    truss((s * .74, dk, zt), (s * .74, 4.20, zt)); truss((s * 1.70, .95, z(.80)), (s * 1.70, 3.05, z(.80)), .18, .014)
    bar(T, "Truss", (s * .74, 3.6, z(.40)), (s * .74, 3.6, zt), .02); bar(T, "Truss", (s * .74, 2.2, z(.40)), (s * .74, 2.2, zt), .02)
truss((-1.62, 4.30, zt), (1.62, 4.30, zt)); truss((-1.75, 2.96, zt), (1.75, 2.96, zt))
bar(T, "Truss", (-.74, 1.75, z(-.32)), (.74, 2.85, z(-.32)), .022); bar(T, "Truss", (.74, 1.75, z(-.32)), (-.74, 2.85, z(-.32)), .022)
for s in (1, -1):
    truss((s * .74, dk, z(-.32)), (s * .74, 4.20, z(-.32)), .2, .016)
truss((-.9, 4.28, z(-.32)), (.9, 4.28, z(-.32)), .2, .016)

# screen, banners and flags
sx, s0, s1 = .53, 1.78, 2.76
bx(T, "Case", -sx - .03, sx + .03, s0 - .03, s1 + .03, zt + .13, zt + .20, .008); pic(T, "Screen", -sx, sx, s0, s1, zt + .204)
f = lambda size, font=BOLD: ImageFont.truetype(font, size)
def slab(text, w, h, back, ink, edge, size, extra=None):
    im = Image.new("RGB", (w, h), back); d = ImageDraw.Draw(im)
    if extra: extra(d, w, h)
    d.text((w / 2, h / 2), text, ink, f(size), anchor="mm", stroke_width=max(2, size // 14), stroke_fill=edge)
    return im
def streaks(d, w, h):
    for i in range(14):
        d.polygon([(i * 90 - 60, h), (i * 90 - 20, h), (i * 90 + 60, 0), (i * 90 + 34, 0)], fill=(30, 78, 170))
def beans(d, w, h):
    r = np.random.default_rng(3)
    for x in range(0, w + 20, 17):
        for l in range(2):
            y = h - 8 - l * 13 + r.integers(-4, 5); d.ellipse((x - 11 + l * 8, y - 8, x + 11 + l * 8, y + 8), fill=(96 + int(r.integers(0, 40)), 46, 26)); d.arc((x - 8 + l * 8, y - 6, x + 8 + l * 8, y + 6), 200, 340, fill=(60, 26, 16), width=2)
    for x in (100, w - 100):                                    # a steaming cup, our own mark
        d.ellipse((x - 62, h / 2 - 66, x + 62, h / 2 + 58), fill=(250, 238, 214), outline=(150, 40, 26), width=6); d.chord((x - 32, h / 2 - 34, x + 32, h / 2 + 34), 0, 180, fill=(150, 40, 26)); d.arc((x + 20, h / 2 - 2, x + 46, h / 2 + 22), 270, 90, fill=(150, 40, 26), width=6); [d.arc((x + q - 8, h / 2 - 44, x + q + 8, h / 2 - 14), 90, 270, fill=(150, 40, 26), width=4) for q in (-10, 12)]
M("BannerA", image=slab("GANG SEMPIT AUDIO", 1024, 190, (24, 60, 148), (252, 214, 60), (160, 34, 24), 94, streaks), rough=.7, double=True)
M("BannerB", image=slab("Warkop “EMBUN”", 1600, 280, (222, 178, 132), (255, 250, 236), (150, 40, 26), 142, beans), rough=.7, double=True)
im = Image.new("RGB", (320, 420), (16, 16, 18)); d = ImageDraw.Draw(im); d.ellipse((60, 110, 260, 310), outline=(214, 220, 228), width=12)          # our own mark: a loudspeaker in a ring
d.polygon([(112, 186), (142, 186), (182, 150), (182, 270), (142, 234), (112, 234)], fill=(214, 220, 228)); [d.arc((160 - q, 210 - q, 180 + q, 210 + q), 310, 50, fill=(214, 60, 48), width=9) for q in (30, 48)]; d.text((160, 66), "HOREG", (240, 240, 240), f(62), anchor="mm"); d.text((160, 360), "GANG SEMPIT", (214, 60, 48), f(38), anchor="mm")
M("Flag", image=im, rough=.85, double=True)
zb = z(1.36)
pic(T, "BannerA", -.72, .72, .92, 1.18, zb - .02); bx(T, "Case", -.73, .73, .91, 1.19, zb - .05, zb - .024, .004)
pic(T, "BannerB", -1.38, 1.38, .36, .84, zb); bx(T, "Case", -1.39, 1.39, .35, .85, zb - .03, zb - .004, .004)
for y in (1.24, 1.36):
    bar(T, "Gold", (-1.95, y, z(1.22)), (1.95, y, z(1.22)), .022)
for s in (1, -1):
    pic(T, "Flag", s * 1.62 - .30, s * 1.62 + .30, .48, 1.22, z(1.24)); pic(T, "Flag", s * 1.62 - .30, s * 1.62 + .30, .48, 1.22, z(1.235), back=True)
    bar(T, "Gold", (s * 1.95, .75, z(1.1)), (s * 1.95, 1.36, z(1.22)), .02); bar(T, "Gold", (s * 1.90, 1.24, z(.4)), (s * 1.90, 1.24, z(1.22)), .02)

# lamps ------------------------------------------------------------------------------------------------------------------------
def head(i, x, y, zz, aim, tint=None):
    """A moving head: base hung from the truss, yoke and barrel that turn, lens and a shaft of light."""
    bx(T, "Case", x - .17, x + .17, y - .10, y + .06, zz - .15, zz + .15, .03); bx(T, "Grey", x - .19, x + .19, y - .035, y + .02, zz - .17, zz + .17, .015); bar(T, "Steel", (x, y + .06, zz), (x, y + .20, zz - .10), .022)
    nn = f"Head{i}"; c = (x, y - .34, zz); B.node(nn, P(*c), T, extras=dict(pan=round(aim[0], 2), tilt=round(aim[1], 2)))
    disc(nn, "Case", (x, y - .16, zz), [(0, 0), (0, .11), (.06, .11), (.06, 0)], (0, 1, 0), 18)
    for s in (1, -1):
        bx(nn, "Case", x + s * .165 - .028, x + s * .165 + .028, y - .42, y - .12, zz - .06, zz + .06, .02)
    bx(nn, "Case", x - .17, x + .17, y - .17, y - .12, zz - .06, zz + .06, .015)
    disc(nn, "Grey", (x, y - .34, zz), [(-.20, 0), (-.20, .08), (-.12, .13), (.06, .14), (.17, .125), (.19, .125), (.19, .105)], (0, 0, 1), 22); disc(nn, "LensOn", (x, y - .34, zz), [(.165, .105), (.19, .07), (.20, 0)], (0, 0, 1), 22)
    L_ = 7.; a = np.linspace(0, 2 * np.pi, 25); p = np.array([P(x + r * np.cos(q), y - .34 + r * np.sin(q), zz + l) for r, l in ((.09, .2), (.75, L_)) for q in a]); k_ = np.arange(24)
    add(nn, "Shine", Mesh(p, np.vstack([np.stack([k_, k_ + 1, k_ + 26], 1), np.stack([k_, k_ + 26, k_ + 25], 1)])))


zh = zt + .34; i = 0
for x in (-1.50, -.48, .48, 1.50):
    head(i, x, 4.28, zh, (x * .35, .35)); i += 1
for y, x in ((3.32, .72), (2.12, .80), (1.02, .80)):
    for s in (-1, 1):
        head(i, s * x, y + .22, zh + .04, (s * .35, .05)); i += 1; bar(T, "Truss", (s * .74, y + .40, zt), (s * x, y + .42, zh + .04), .02)


def flood(x, y, zz, turn):
    bx(T, "Silver", x - .17, x + .17, y - .10, y + .10, zz - .05, zz + .02, .015, ((0, 0, 1), turn)); bx(T, "Flood", x - .145, x + .145, y - .075, y + .075, zz + .012, zz + .028, .004, ((0, 0, 1), turn)); bar(T, "Steel", (x, y, zz - .05), (x, y, zt), .015)


for s in (1, -1):
    flood(s * .98, 4.22, zh, s * .35); flood(s * .92, 2.62, zh + .02, s * -1.0); flood(s * .86, 1.44, zh + .10, s * .45)
    disc(T, "Silver", (s * 1.30, 3.32, z(.42)), [(.0, .10), (.05, .15), (.16, .17), (.27, .12), (.32, 0)], (0, 1, 0), 20)
    cx = s * .30; bx(T, "Case", cx - .19, cx + .19, 3.02, 3.38, zt + .13, zt + .22, .01)                              # blinders, four lamps each
    for a in (-1, 1):
        for b in (-1, 1):
            disc(T, "Ring", (cx + a * .09, 3.20 + b * .085, zt + .22), [(0, .078), (.015, .078), (.015, .068)], seg=18); disc(T, "Blinder", (cx + a * .09, 3.20 + b * .085, zt + .22), [(.006, .070), (.022, .04), (.026, 0)], seg=18)
    for y0_, y1_ in ((1.62, 2.40), (.98, 1.70)):                # slanted LED bars
        p, q = np.array([s * 1.98, y0_, zt + .30]), np.array([s * 1.05, y1_, zt + .30]); d = q - p; l = np.linalg.norm(d); g = np.arctan2(d[1], d[0]); m_ = (p + q) / 2
        bx(T, "Grey", m_[0] - l / 2, m_[0] + l / 2, m_[1] - .05, m_[1] + .05, zt + .26, zt + .34, .012, ((0, 0, 1), g)); bar(T, "Steel", m_ - [0, 0, .04], (s * 1.55, m_[1], z(.62)), .016)
        for j in np.linspace(.05, .95, 14):
            o = p + d * j; disc(T, "Led", (o[0], o[1], zt + .34), [(0, .028), (.01, .024), (.014, 0)], seg=10)

# power: amplifier racks and a yellow generator, straps and cables
def rack(x, wide_, y0, y1, zz, units):
    bx(T, "Case", x - wide_ / 2, x + wide_ / 2, y0, y1, zz, zz + .55, .015); bx(T, "Steel", x - wide_ / 2 - .008, x + wide_ / 2 + .008, y1 - .02, y1, zz - .008, zz + .55, .004); k_ = (y1 - y0 - .08) / units
    for i in range(units):
        y = y0 + .04 + i * k_; pic(T, "Amp" if i % 3 else "Amp2", x - wide_ / 2 + .035, x + wide_ / 2 - .035, y + .008, y + k_ - .008, zz - .006, back=True)


for name, blue in (("Amp", True), ("Amp2", False)):
    im = Image.new("RGB", (420, 110), (44, 46, 50)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 419, 109), outline=(90, 92, 96), width=4)
    if blue:
        d.rectangle((150, 26, 270, 80), fill=(40, 90, 170)); [d.rectangle((160 + q * 14, 70 - int(rng.integers(8, 36)), 168 + q * 14, 72), fill=(120, 220, 250)) for q in range(7)]; [d.ellipse((x - 20, 35, x + 20, 75), fill=(20, 20, 22), outline=(130, 132, 136), width=4) for x in (60, 112, 318, 370)]
    else:
        [d.line((20, y, 400, y), fill=(20, 21, 23), width=6) for y in range(18, 100, 13)]
    M(name, image=im, rough=.5)
rack(-.72, .60, dk + .22, dk + .98, z(-.95), 6); rack(.72, .60, dk + .22, dk + .98, z(-.95), 6); rack(0, .56, dk + .30, dk + 1.12, z(-.72), 7)
bx(T, "Deck", -1.04, 1.04, dk, dk + .22, z(-.95), z(-.38), .01)
g0, g1, gw = d0 + .05, -1.0, .56
bx(T, "Genset", -gw, gw, dk + .06, dk + .78, z(g0), z(g1), .03); bx(T, "Dark", -gw + .03, gw - .03, dk, dk + .07, z(g0 + .03), z(g1 - .03)); bx(T, "Dark", -.30, .30, dk + .775, dk + .80, z(g0 + .15), z(g1 - .15), .006); bar(T, "Steel", (.34, dk + .78, z(g0 + .2)), (.34, dk + .98, z(g0 + .2)), .03)
for i in range(7):
    y = dk + .30 + i * .05; bx(T, "Dark", -.40, .02, y, y + .022, z(g0) - .008, z(g0) + .01, .002); [bx(T, "Dark", *sorted((s * gw, s * (gw + .006))), y, y + .022, z(g0 + .15), z(g1 - .2), .002) for s in (1, -1)]
bx(T, "Dark", .14, .44, dk + .34, dk + .62, z(g0) - .01, z(g0) + .01, .006); disc(T, "Amber", (.22, dk + .54, z(g0) - .01), [(0, .02), (.012, .015), (.014, 0)], (0, 0, -1), 12); disc(T, "Red", (.34, dk + .54, z(g0) - .01), [(0, .028), (.02, .022), (.024, 0)], (0, 0, -1), 12)
for s in (1, -1):
    bar(T, "Strap", (s * 1.0, 3.0, z(-.12)), (s * 1.0, dk + .05, z(d0 + .1)), .022, 6); bar(T, "Strap", (s * 1.75, 2.80, z(-.06)), (s * 1.02, dk + .02, z(-1.1)), .018, 6)
    for x, a in ((.45, .9), (.9, 1.2), (.2, 1.5)):               # cables sag from the top to the racks
        t = np.linspace(0, 1, 7); p, q = np.array([s * x * .6, 3.9 - x, z(-.10)]), np.array([s * .72, dk + .98, z(-.7)]); c = p + (q - p) * t[:, None]; c[:, 2] -= .22 * np.sin(np.pi * t); c[:, 0] += s * .12 * np.sin(np.pi * t * a); add(T, "Cable", tube([P(*v) for v in c], .012 / K, 6))

seat = (505, 566, -165)
C.save(sys.argv[1], dict(kind="car", seat=seat, passengers=[(505, 566, 165)], grips=grips, lights=[(70, 584, s * 260) for s in (1, -1)], towWheel=rw, use=dict(on="Nyalakan sound", off="Matikan sound")))
