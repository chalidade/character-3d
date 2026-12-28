"""The small pickup that several vehicles share: its cab cut from outlines in pixels, and helpers to build on it in metres."""
import numpy as np
from shapely.geometry import Point, Polygon
from shape import Mesh, box, curve, cut, lathe, line, mapped, plate, poly, rim
from car import Car, Skin, sym
from livery import soft, steel_wheels
from wheels import rod

K = .00236; MID, GROUND = 900, 952                               # metres per pixel, middle of the wheelbase, road
FW, RW, R = (415, 818), (1385, 818), 133
SEAT = (505, 566, -165)
rect = lambda x0, y0, x1, y1, r=16: Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]).buffer(-r).buffer(r)
hull = [(96, 790), (52, 744), (30, 722), (25, 690), (29, 650), (52, 636), (56, 590), (66, 535), (92, 468), (128, 402), (204, 298), (264, 218), (322, 146), (390, 108), (480, 84), (590, 74), (668, 76), (700, 88), (712, 120), (716, 300), (716, 640), (712, 770), (690, 792), (560, 800), (270, 802)]
wide = [(800, 372), (690, 374), (600, 370), (500, 368), (400, 358), (300, 340), (200, 318), (120, 296), (70, 270)]


def pickup(plate_, paint=(.78, .79, .78), face="Black", bumper="Trim"):
    """Cab, wheels and inside. Returns the car and where the hands go."""
    sk = Skin(curve(hull, 8, (0, 19, 20, 21)), [(u, v, w + d) for u, d in ((60, -26), (300, -4), (700, 0)) for v, w in wide], (46, 10, 372, 3.0), (14, 250), 30, cell=16, folds=[(line([(170, 466), (716, 456)], 9), 6, 30)])
    C = Car(K, MID, GROUND, paint, sk, (FW, RW), R, seat=(.10, .105, .115), light=(.17, .18, .19)); B, add, M = C.B, C.B.add, C.B.material
    M("Steel", (.52, .54, .56), .42, .6); M("PlateW", image=plate_, rough=.5); M("Bed", (.70, .71, .70), .45, .1)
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
    a, rest = cut(rest, rect(-352, 536, 352, 634, 8), F, front); add("Body", face, a.grow(-6), rim(a, 10))      # black face with square lamps
    for s in (1, -1):
        z = rect(min(s * 206, s * 316), 545, max(s * 206, s * 316), 624, 8); m, _ = cut(sk.mesh, z, F, front); add("Body", "Housing", m.grow(2)); add("Body", "Lens", m.grow(10), rim(m.grow(10), 9)); m, _ = cut(sk.mesh, z.buffer(-10), F, front); add("Body", "Lamp", m.grow(5))
        m, _ = cut(sk.mesh, rect(min(s * 322, s * 348), 545, max(s * 322, s * 348), 624, 6), F, front); add("Body", "Amber", m.grow(7), rim(m.grow(7), 8))
    for v in (556, 576, 596, 616):
        C.strip("Body", "Housing", "front", [(-190, v), (0, v), (190, v)], 3.5, 3)
    m, _ = cut(sk.mesh, rect(-372, 664, 372, 760, 14), F, front); add("Body", bumper, m.grow(10), rim(m.grow(10), 12))                  # bumper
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
    return C, grips


# --- metres: x to the left, y up, z forward -----------------------------------------------------------------------------
Uz, Vy = lambda z: MID - z / K, lambda y: GROUND - y / K
P = lambda x, y, z: (Uz(z), Vy(y), x / K)


class Metres:
    """Blocks, bars and pictures added to a car, in metres."""
    def __init__(self, C):
        self.B, self.add = C.B, C.B.add

    def bx(self, node, mat, x0, x1, y0, y1, z0, z1, bevel=.012, tilt=None):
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
        self.add(node, mat, m)

    def bar(self, node, mat, p, q, r, seg=8):
        self.add(node, mat, rod(P(*p), P(*q), r / K, seg))

    def disc(self, node, mat, at, profile, axis=(0, 0, 1), seg=24):
        """A turned shape: (distance along the axis, radius)."""
        x, y, z = axis; self.add(node, mat, lathe([(h / K, r / K) for h, r in profile], P(*at), (-z, -y, x), seg))

    def pic(self, node, mat, x0, x1, y0, y1, z, back=False):
        """A flat picture that faces forward (or back), read from that side."""
        q = np.array([P(x, y, z) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]); n = np.tile((1. if back else -1., 0, 0), (4, 1))
        l = (lambda x: (x1 - x) / (x1 - x0)) if back else (lambda x: (x - x0) / (x1 - x0)); uv = [(l(x), (y - y0) / (y1 - y0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        t = np.array([(0, 1, 2), (0, 2, 3)]); g = np.cross(q[1] - q[0], q[2] - q[0]) @ n[0]; self.add(node, mat, Mesh(q, t if g > 0 else t[:, ::-1], n, np.array(uv)))

    def night(self, name, k=1.):
        """This material only glows when the show is on."""
        self.B.g.g["materials"][self.B.mats[name]]["extras"] = dict(night=k)
