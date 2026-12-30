"""A municipal fire engine with a crew cab: damkar.py out.glb. The cab is cut from its outlines, everything behind it is laid
out in metres (x to the left, y up, z forward). Roller shutters go up with the boot, the lamps and siren with `use`."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import LineString, Point, Polygon
from cab import GROUND, K, MID, Metres, P
from car import Car, Skin, number_plate, sym
from livery import BOLD, fit, paint, soft, steel_wheels, stick, words
from pikap import Pick
from shape import Mesh, box, curve, cut, line, mapped, panel, plate, poly, rim, solid, tube, turned
from wheels import tyre

A = np.array; font = lambda s: ImageFont.truetype(BOLD, s)
S = lambda z, y: (MID - z / K, GROUND - y / K)                    # side view, from metres
F_ = lambda x, y: (x / K, GROUND - y / K)                         # front view
sv = lambda q: [S(*p) for p in q]; fv = lambda q: [F_(*p) for p in q]
srect = lambda z0, z1, y0, y1, r=.02: Polygon(sv([(z0, y0), (z1, y0), (z1, y1), (z0, y1)])).buffer(-r / K).buffer(r / K)
frect = lambda x0, x1, y0, y1, r=.02: Polygon(fv([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])).buffer(-r / K).buffer(r / K)
ZF, ZR, RAD, HW, TOP, BACK, LOW = 1.95, -1.95, .455, 1.06, 2.35, -3.58, .51      # axles, wheel, half width, deck, rear, underside
FRONT = lambda p: p[:, 0] < S(2.3, 0)[0]; F = lambda p: p[:, [2, 1]]; sides = ((1, "L"), (-1, "R"))

# --- the cab -----------------------------------------------------------------------------------------------------------------------
hull = [(2.95, .60), (3.10, .66), (3.13, .85), (3.13, 1.18), (3.11, 1.45), (3.06, 1.60), (2.76, 2.33), (2.70, 2.42), (2.58, 2.49), (2.35, 2.52), (1.6, 2.54), (.80, 2.53), (.64, 2.48), (.56, 2.36), (.53, 2.10), (.52, 1.0), (.52, .74), (.70, .70), (1.6, .66)]
wide = [(.60, 1.02), (.9, 1.045), (1.2, 1.05), (1.5, 1.045), (1.7, 1.03), (2.1, .985), (2.35, .95), (2.55, .92)]
sk = Skin(curve(sv(hull), 8, (0, 15, 16)), [(*S(z, y), w / K) for z in (3.1, 1.8, .5) for y, w in wide], (62, 8, HW / K * .97, 3.0), (18, 400), 32, cell=25)
side_ = sk.side; sk.side = lambda q: np.where(np.asarray(q)[:, 0] > S(.5, 0)[0], HW / K, side_(q))      # behind the cab the body is flat
FW, RW = S(ZF, RAD), S(ZR, RAD)
C = Car(K, MID, GROUND, (.52, .022, .018), sk, (FW, RW), RAD / K, seat=(.085, .09, .10), light=(.16, .17, .18)); B, add, M = C.B, C.B.add, C.B.material


class Truck(Metres):
    quad, sheet = Pick.quad, Pick.sheet

    def pair(self, node, mat, x0, x1, *a, **k):
        """The same block on both sides; node may hold {} for L and R."""
        for s, e in sides: self.bx(node.format(e), mat, *sorted((s * x0, s * x1)), *a, **k)

    def wall(self, node, mat, s, x, z0, z1, y0, y1, uv=(0, 0, 1, 1)):
        """A flat picture on the left (s = 1) or right side, z0 at the left hand of whoever looks at it from the left side."""
        a, b = (z0, z1) if s > 0 else (z1, z0); u0, v0, u1, v1 = uv
        self.quad(node, mat, (s * x, y0, a), (s * x, y0, b), (s * x, y1, b), (s * x, y1, a), ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))

    def pipe(self, node, mat, pts, r, seg=9, smooth=False):
        self.add(node, mat, tube([P(*q) for q in pts], r / K, seg, smooth_=smooth))


T = Truck(C); bx, bar, disc, pic, pair, wall, pipe = T.bx, T.bar, T.disc, T.pic, T.pair, T.wall, T.pipe
M("White", (.84, .84, .82), .32, coat=.8); M("Steel", (.52, .54, .56), .42, .6); M("Alu", (.62, .64, .66), .34, .75); M("Hatch", (.42, .435, .45), .5, .4); M("Slat", (.66, .68, .70), .38, .55); M("Inside", (.30, .315, .33), .6, .2, double=True)
M("Plastic", (.028, .029, .032), .62); M("Brass", (.66, .46, .15), .28, .85); M("Hose", (.44, .03, .025), .7); M("RedPart", (.55, .02, .016), .34, coat=.8); M("HoseBlack", (.03, .031, .033), .75); M("Yellow", (.86, .60, .05), .4, coat=.5); M("Orange", (.86, .24, .03), .45, coat=.4); M("Wood", (.55, .36, .16), .6); M("Iron", (.20, .21, .22), .4, .8); M("Canvas", (.78, .74, .62), .9)
for n, c, e in (("StrobeBiru", (.02, .12, .62), (.10, .42, 1)), ("StrobeMerah", (.62, .015, .02), (1, .05, .04))):
    M(n, c, .12, glow=e, coat=1); B.g.g["materials"][B.mats[n]]["extras"] = dict(night=3.0)

rest = C.rest; arch = .55
Ar = Point(FW).buffer(arch / K, 32).union(Polygon([(FW[0] - arch / K, FW[1]), (FW[0] + arch / K, FW[1]), (FW[0] + arch / K, FW[1] + 400), (FW[0] - arch / K, FW[1] + 400)]))
lip = Point(FW).buffer((arch + .065) / K, 32).difference(Ar)
fdoor = soft(sv([(2.80, 1.10), (2.80, 1.62), (2.52, 2.34), (1.76, 2.36), (1.76, .74), (2.60, .74)]), .03 / K).difference(Ar.buffer(.075 / K)); fdoor = max(getattr(fdoor, "geoms", [fdoor]), key=lambda g: g.area)
rdoor = soft(sv([(1.56, 1.04), (1.56, 2.36), (.63, 2.36), (.63, .80), (1.36, .80)]), .035 / K).difference(Ar.buffer(.075 / K)); rdoor = max(getattr(rdoor, "geoms", [rdoor]), key=lambda g: g.area)
for s, e in sides:
    for n, o, hinge, frame, glass, grip in (("DoorF", fdoor, (2.72, 1.35), [(2.745, 1.60), (2.49, 2.30), (1.83, 2.30), (1.83, 1.74)], [(2.665, 1.64), (2.46, 2.265), (1.865, 2.265), (1.865, 1.785)], (1.93, 1.335)), ("DoorR", rdoor, (1.53, 1.35), [(1.48, 1.73), (1.48, 2.29), (.80, 2.29), (.80, 1.73)], [(1.445, 1.765), (1.445, 2.255), (.835, 2.255), (.835, 1.765)], (.86, 1.335))):
        n += e; h = S(*hinge); B.node(n, (*h, s * (sk.side(A([h]))[0] - 14)), "Body", extras=dict(openAngle=round(-s * 1.15, 2)))
        whole, rest = cut(rest, o, "side", s); d, joint = cut(whole, o.buffer(-2.4), "side", s); add("Body", "Dark", joint.grow(-4)); d = C.window(n, d, soft(sv(frame), .03 / K), soft(sv(glass), .035 / K), s)
        g = srect(grip[0] - .10, grip[0] + .10, grip[1] - .05, grip[1] + .05, .03); a, d = cut(d, g, "side", s); add(n, "Black", C.bowl(a, S(*grip), .085 / K, 13)); b = S(*grip); w = sk.side(A([b]))[0]; add(n, "Plastic", box((*b, s * (w + 1)), (62, 14, 9), 4)); C.sheet(n, d, lining="Light", deep=18)
    a, rest = cut(rest, lip, "side", s); add("Body", "Plastic", a.grow(9), rim(a.grow(9), 16)); _, rest = cut(rest, Ar, "side", s)
    a = arch / K; _, rest = cut(rest, Polygon([(FW[0] - a, s * 150), (FW[0] + a, s * 150), (FW[0] + a, s * 520), (FW[0] - a, s * 520)]), "top", 1, .8)
    for z, y in ((2.86, .92),):                                      # side repeater
        m, _ = cut(sk.mesh, srect(z - .055, z + .055, y - .03, y + .03, .012), "side", s); add("Body", "Amber", m.grow(6), rim(m.grow(6), 8))

# front: windscreen, lettering, grille and lamps
ws = soft(sym(fv([(0, 2.375), (.80, 2.36), (.865, 2.30), (.93, 1.66), (.90, 1.61), (0, 1.585)])), .03 / K)
rest = C.pane("Body", rest, ws, F, FRONT, 11)
def patch(o, mat, lift=2, deep=8):
    m, _ = cut(sk.mesh, o, F, FRONT); add("Body", mat, m.grow(lift), rim(m.grow(lift), deep)); return m
a, rest = cut(rest, soft(sym(fv([(0, 1.17), (.64, 1.17), (.60, .84), (0, .82)])), .02 / K), F, FRONT); add("Body", "Dark", a.grow(-16)); add("Body", "Black", rim(a, 18))
for y in (.88, .955, 1.03, 1.105): C.strip("Body", "Plastic", "front", fv([(-.61, y), (0, y), (.61, y)]), 9, -5, .7)
u = sk.front(A([F_(0, 1.0)]))[0]; add("Body", "Chrome", plate(Point(F_(0, 1.0)).buffer(.062 / K, 24).difference(Point(F_(0, 1.0)).buffer(.050 / K, 24)), u - 14, u - 4, "front")); add("Body", "RedPart", plate(Polygon(fv([(0, 1.048), (.022, 1.01), (.034, .985), (.020, .958), (0, .952), (-.020, .958), (-.034, .985), (-.012, 1.005)])), u - 13, u - 4, "front"))
for s in (1, -1):
    fl = lambda q: Polygon([(s * a, b) for a, b in fv(q)]).buffer(-3).buffer(3)
    patch(fl([(.68, .84), (.70, 1.06), (.90, 1.13), (1.02, 1.15), (1.02, .84)]), "Chrome", 2); patch(fl([(.68, .84), (.70, 1.06), (.90, 1.13), (1.02, 1.15), (1.02, .84)]), "Lens", 14, 12)
    patch(Point(s * F_(.80, 0)[0], F_(0, .95)[1]).buffer(.068 / K), "Lamp", 9); patch(fl([(.89, .87), (.89, 1.03), (.98, 1.03), (.98, .87)]), "Chrome", 5); patch(fl([(.72, 1.05), (.90, 1.115), (1.01, 1.135), (1.01, 1.075), (.88, 1.05)]), "Amber", 10)
w_ = words("PEMADAM KEBAKARAN", (246, 244, 238), 110); M("TulisanDepan", image=w_, rough=.4); stick(C, "Body", "TulisanDepan", fit(w_, F_(0, 1.385), .125 / K), "front", -1, 2.4)
for a, b, c in ((.72, .10, -.42), (-.10, -.60, -.86)): C.strip("Body", "Black", "front", fv([(a, 1.575), (b, 1.70)]), [6, 5], 8); C.strip("Body", "Black", "front", fv([(b + .32, 1.665), (c + .2, 1.75)]), 4, 12)
C.sheet("Body", rest, lining="Light", deep=16)
for w in np.linspace(-.72, .72, 7): C.strip("Body", "Paint", "top", [(S(z, 0)[0], w / K) for z in (2.05, 1.4, .75)], 7, 0, .7)          # pressed roof
# bands and lettering on the doors
paint(B, "Paint", "White", Polygon(sv([(3.00, 1.245), (2.86, 1.425), (.40, 1.425), (.40, 1.245)]))); paint(B, "Paint", "White", Polygon(sv([(3.02, 1.19), (3.01, 1.218), (.40, 1.218), (.40, 1.19)])))
w_ = words("DAMKAR", (246, 244, 238), 120, stretch=1.05); M("Damkar", image=w_, rough=.4)


def badge(n=512):
    """Our own round badge: a flame over crossed axes."""
    im = Image.new("RGBA", (n, n), (30, 34, 44, 0)); d = ImageDraw.Draw(im); c = n / 2; ring = lambda r, f: d.ellipse((c - r, c - r, c + r, c + r), fill=f)
    ring(250, (226, 226, 222, 255)); ring(236, (30, 36, 52, 255)); ring(158, (226, 176, 60, 255)); ring(148, (110, 18, 16, 255))
    for k, t in enumerate("PEMADAM·KEBAKARAN·"):
        a = np.radians(-170 + 20 * k); g = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); ImageDraw.Draw(g).text((40, 40), t, (240, 236, 224, 255), font(50), anchor="mm"); g = g.rotate(-np.degrees(a) - 90, resample=3); im.alpha_composite(g, (int(c + 197 * np.cos(a) - 40), int(c + 197 * np.sin(a) - 40)))
    for s in (1, -1): d.line([(c - s * 88, c + 92), (c + s * 72, c - 66)], fill=(216, 200, 160, 255), width=15); d.polygon([(c + s * 48, c - 78), (c + s * 84, c - 96), (c + s * 104, c - 40), (c + s * 80, c - 44)], fill=(214, 218, 224, 255))
    f = lambda k, o: [(c + x * k, c + 14 + (y + o) * k) for x, y in curve([(0, -100), (22, -52), (52, -22), (56, 24), (34, 62), (0, 74), (-34, 62), (-56, 24), (-44, -14), (-24, -34), (-14, -62)], 4)]
    d.polygon(f(1.05, 0), fill=(236, 112, 26, 255)); d.polygon(f(.60, 34), fill=(252, 206, 70, 255)); return im


M("Lencana", image=badge(), rough=.35)
for s, e in sides:
    stick(C, "DoorR" + e, "Damkar", fit(w_, S(1.10, 1.555), .125 / K, s < 0), "side", s, 2.4); stick(C, "DoorF" + e, "Lencana", fit(badge(64), S(2.40, 1.335), .34 / K, s < 0), "side", s, 3)

# mirrors on black arms, one large and one small on each side
for s, e in sides:
    n = "Body"; pipe(n, "Plastic", [(s * .93, 2.33, 2.80), (s * 1.12, 2.36, 2.95), (s * 1.27, 2.33, 3.00), (s * 1.29, 2.1, 3.0), (s * 1.27, 1.72, 2.98), (s * 1.08, 1.66, 2.90), (s * 1.02, 1.66, 2.86)], .015, 9, True)
    for y0, y1 in ((1.98, 2.30), (1.74, 1.93)): bx(n, "Plastic", s * 1.28 - .095, s * 1.28 + .095, y0, y1, 2.965, 3.05, .035); bx(n, "Mirror", s * 1.28 - .078, s * 1.28 + .078, y0 + .02, y1 - .02, 2.958, 2.967, .003)
# bumper, bull bar and winch
bx("Body", "Plastic", -1.08, 1.08, .42, .74, 2.98, 3.25, .05); pair("Body", "Plastic", .93, 1.09, .42, .74, 2.52, 3.10, .04); pair("Body", "Amber", .80, .96, .58, .65, 3.24, 3.262, .008); bx("Body", "Steel", -.20, .20, .54, .66, 3.235, 3.262, .01); bar("Body", "Iron", (-.16, .60, 3.27), (.16, .60, 3.27), .032, 12); [disc("Body", "Iron", (x, .60, 3.25), [(0, .035), (.02, .035), (.02, .02), (.005, .018), (.005, 0)], (0, 0, 1), 16) for x in (-.34, .34)]
pipe("Body", "Plastic", [(-1.02, .78, 3.20), (-1.02, .84, 3.30), (-1.04, 1.12, 3.30), (-.98, 1.20, 3.30), (.98, 1.20, 3.30), (1.04, 1.12, 3.30), (1.02, .84, 3.30), (1.02, .78, 3.20)], .026, 12); bar("Body", "Plastic", (-1.03, .86, 3.30), (1.03, .86, 3.30), .022, 12)
for s in (1, -1): pipe("Body", "Plastic", [(s * .50, .38, 3.20), (s * .50, .44, 3.32), (s * .50, 1.18, 3.32), (s * .50, 1.26, 3.24), (s * .50, 1.26, 3.12)], .038, 12)
bx("Body", "Plastic", -.225, .225, .385, .515, 3.245, 3.262, .004); M("PlatH", image=number_plate("00 113 DM"), rough=.5); pic("Body", "PlatH", -.21, .21, .395, .505, 3.268)
# inside: floor, dashboard, two seats and a bench
bx("Body", "Trim", -.94, .94, .80, .86, .60, 2.98, .01); bx("Body", "Trim", -.94, .94, .86, .99, 1.42, 2.30, .02); bx("Body", "Trim", -.97, .97, .86, 1.52, .58, .60, .005)
seat = (*S(2.02, 1.22), -.46 / K); grips = C.cockpit(seat[0] - 959, seat[1] - 600, "Trim", .92 / K, .88, .46 / K)
for x in (.46, -.46): C.seat(seat[0], seat[1] + 4, x / K, 100, .16, 240, both=False)
bx("Body", "Seat", -.88, .88, 1.05, 1.20, .78, 1.22, .05); bx("Body", "Trim", -.86, .86, .86, 1.05, .80, 1.16, .02); [bx("Body", "Seat", x - .28, x + .28, 1.18, 1.95, .66, .80, .05) for x in (-.59, 0, .59)]
steel_wheels(C, .885 / K, .265 / K, arch / K)
for s, e in sides: B.add("WheelRear" + e, "Rubber", tyre((RW[0], RW[1], s * .615 / K), RAD / K, .24 / K, RAD * .7 / K, "car", 40, .18)); disc("WheelFront" + e, "Steel", (s * .97, RAD, ZF), [(0, .10), (.05, .095), (.07, .07), (.08, 0)], (s, 0, 0), 20); disc("WheelRear" + e, "Steel", (s * .90, RAD, ZR), [(0, .13), (.10, .12), (.14, .08), (.145, 0)], (s, 0, 0), 20)

# --- frame below, steps and tanks -------------------------------------------------------------------------------------------------
pair("Body", "Plastic", .36, .46, .48, .66, -3.5, 2.9, .01); bar("Body", "Plastic", (-.8, RAD, ZF), (.8, RAD, ZF), .05); bar("Body", "Plastic", (-.8, RAD, ZR), (.8, RAD, ZR), .06); disc("Body", "Plastic", (0, RAD, ZR), [(-.16, 0), (-.15, .10), (-.08, .19), (.08, .19), (.15, .10), (.16, 0)], (0, 0, 1), 20); bar("Body", "Plastic", (0, RAD + .05, ZR), (0, .62, 1.4), .045)
bx("Body", "Plastic", -.9, .9, .60, .82, .40, 1.30, .02)
for s, e in sides:
    bx("Body", "Alu", *sorted((s * .78, s * 1.03)), .50, .73, .62, 1.27, .02); bx("Body", "Plastic", *sorted((s * .80, s * 1.05)), .725, .745, .58, 1.30, .006); bx("Body", "Plastic", *sorted((s * .78, s * 1.045)), .46, .50, .60, 1.29, .01)
    bx("Body", "Rubber", s * .89 - .15, s * .89 + .15, .22, .62, 1.33, 1.345, .003); bx("Body", "Rubber", s * .80 - .26, s * .80 + .26, .20, .60, -2.60, -2.585, .003)

# --- the body: a frame of red blocks round real lockers -------------------------------------------------------------------------------
Z = dict(pump=(.44, -.48), A=(-.56, -1.31), B=(-1.41, -2.50), C=(-2.61, -3.48)); HI, HD = 2.045, 2.075       # top of the shutters, foot of the header
W0 = HW - .05; DEEP = .56
bx("Body", "Inside", -DEEP, DEEP, .70, 2.30, -3.05, .42, .01)                                                       # water tank and middle wall
bx("Body", "Alu", -HW, HW, TOP - .03, TOP, BACK, .45, .012)
bx("Body", "Paint", -HW + .02, HW - .02, .74, TOP - .02, .43, .455, .008)
def frame(s, z0, z1, y0, y1, mat="Paint", x=HW, t=.05): bx("Body", mat, *sorted((s * x, s * (x - t))), y0, y1, z1, z0, .008)
arc2 = .60
for s, e in sides:
    frame(s, .45, BACK, HD, TOP - .028)
    for z0, z1 in ((.45, .41), (-.48, -.56), (-1.31, -1.41), (-2.50, -2.61), (-3.48, BACK)): frame(s, z0, z1, .92 if z0 not in (.45,) else LOW, HD + .01)
    frame(s, .45, .45 - .93, LOW, LOW + .05, "Alu", HW + .02, .10)
    frame(s, -.48, -1.33, LOW + .03, .93); frame(s, -2.60, BACK, LOW + .03, .93); frame(s, -1.40, -2.52, 1.10, 1.17); frame(s, -.48, -1.36, LOW - .02, LOW + .03, "Alu", HW + .01, .10); frame(s, -2.54, BACK, LOW - .02, LOW + .03, "Alu", HW + .01, .10)
    # quarter panels round the wheel, with a lip
    ws_ = Polygon(sv([(-1.33, LOW), (-2.60, LOW), (-2.60, 1.105), (-1.33, 1.105)])).difference(Point(RW).buffer(arc2 / K, 40)); m = plate(ws_, (HW - .05) / K, HW / K); add("Body", "Paint", m if s > 0 else m.mirror())
    ring = Point(RW).buffer((arc2 + .055) / K, 40).difference(Point(RW).buffer(arc2 / K, 40)).intersection(Polygon(sv([(-1.2, LOW), (-2.7, LOW), (-2.7, 1.108), (-1.2, 1.108)]))); m = plate(ring, (HW - .06) / K, (HW + .018) / K); add("Body", "Alu", m if s > 0 else m.mirror())
    for z in (-1.38, -2.52): wall("Body", "Alu", s, HW + .0015, z + .045, z - .045, .93, 1.09)
    # flaps with a catch and a chevron foot
    for z0, z1 in ((-.53, -1.30), (-2.68, -3.53)):
        for q in ((z0, z1, .915, .92), (z0, z1, .60, .605)): wall("Body", "Dark", s, HW + .001, *q)
        c = (z0 + z1) / 2; bx("Body", "Steel", *sorted((s * HW, s * (HW + .012))), .81, .88, c - .035, c + .035, .008); bx("Body", "Dark", *sorted((s * (HW + .011), s * (HW + .014))), .828, .862, c - .018, c + .018, .003)
    # white bands between the shutters
    for z0, z1 in ((-.48, -.56), (-1.31, -1.41), (-2.50, -2.61), (-3.48, BACK)):
        for y0, y1 in ((1.245, 1.425), (1.19, 1.218)): wall("Body", "White", s, HW + .0015, z0, z1, y0, y1)
    # side lamps: red in front, blue and red behind, white over the panel
    for z, m in ((-.70, "StrobeMerah"), (-3.32, "StrobeBiru"), (-.02, "Lamp")): bx("Body", "Chrome", *sorted((s * HW, s * (HW + .014))), 2.165, 2.265, z - .115, z + .115, .01); bx("Body", m, *sorted((s * (HW + .012), s * (HW + .030))), 2.18, 2.25, z - .095, z + .095, .012)
    bar("Body", "Steel", (s * (HW + .008), 2.062, -.50), (s * (HW + .008), 2.062, -3.54), .010, 6)

# lettering, chevrons
def chevron(w, h, step, both=True):
    """Red and yellow slanted bars; both: mirrored about the middle, pointing up."""
    y, x = np.mgrid[:h, :w].astype(float); x = np.abs(x - w / 2) if both else x; k = ((x + y * (-1 if both else 1)) / step) % 2 < 1; return Image.fromarray(np.where(k[..., None], A([238, 190, 24]), A([176, 26, 22])).astype(np.uint8))
M("Kaki", image=chevron(1024, 96, 50, False), rough=.4); M("Belakang", image=chevron(1024, 900, 74), rough=.4)
a = words("FIRE & RESCUE", (246, 244, 238), 110, stretch=1.06); M("Rescue", image=a, rough=.4); ln = lambda im, h: h * im.width / im.height
im = Image.new("RGBA", (560, 200), (246, 244, 238, 0)); d = ImageDraw.Draw(im); d.text((370, 100), "113", (246, 244, 238, 255), font(180), anchor="mm")
d.ellipse((12, 22, 168, 178), outline=(246, 244, 238, 255), width=13); d.arc((58, 46, 158, 146), 110, 200, fill=(246, 244, 238, 255), width=24); d.rounded_rectangle((52, 54, 88, 92), 10, fill=(246, 244, 238, 255)); d.rounded_rectangle((104, 112, 142, 146), 10, fill=(246, 244, 238, 255)); M("Darurat", image=im, rough=.4)
for s, e in sides:
    l = ln(a, .155); wall("Body", "Rescue", s, HW + .002, -2.02 + l / 2, -2.02 - l / 2, 2.135, 2.29)
    for z0, z1 in ((-.53, -1.30), (-2.68, -3.53)): wall("Body", "Kaki", s, HW + .002, z0, z1, LOW + .045, LOW + .135, (0, 0, .8, 1))

# shutters: slats on a node that rolls up to the top
def shutter(node, width, y0, y1, put):
    """put(node, mat, a0, a1, y0, y1, d0, d1, bevel): a block across the opening, d outwards."""
    n = round((y1 - y0 - .06) / .052); h = (y1 - y0 - .06) / n
    for i in range(n): put(node, "Slat", 0, width, y0 + .06 + i * h + .004, y0 + .06 + (i + 1) * h - .002, .0, .012, .005)
    put(node, "Alu", 0, width, y0, y1, -.006, .001, 0); put(node, "Alu", 0, width, y0, y0 + .06, 0, .020, .006)
    for a in (.08, width / 2, width - .08): put(node, "Plastic", a - .04, a + .04, y0 + .012, y0 + .045, .02, .034, .006)


for s, e in sides:
    for k in "ABC":
        z0, z1 = Z[k]; y0 = 1.175 if k == "B" else .935; n = f"Rolling{k}{e}"; B.node(n, P(s * (HW - .035), HI, (z0 + z1) / 2), "Body", extras=dict(openScale=.06))
        shutter(n, z0 - z1, y0, HI, lambda nd, m, a0, a1, b0, b1, d0, d1, bv: bx(nd, m, *sorted((s * (HW - .040 + d0), s * (HW - .040 + d1))), b0, b1, z0 - a1, z0 - a0, bv))
        x0, x1 = DEEP, HW - .06                                      # the locker: floor, ceiling, cheeks
        bx("Body", "Alu", *sorted((s * x0, s * (HW - .008))), y0 - .03, y0 - .004, z1, z0, .004); bx("Body", "Inside", *sorted((s * x0, s * x1)), HI, HI + .02, z1, z0, .002)
        for z in (z0 + .012, z1 - .012): bx("Body", "Inside", *sorted((s * x0, s * x1)), y0 - .03, HI + .02, z - .010, z + .010, .002)

# --- what is in the lockers ------------------------------------------------------------------------------------------------------------
def axe(s, x, y, z, l=.72, pick=False):
    pipe("Body", "Wood", [(s * x, y, z), (s * x, y + l * .5, z + .012), (s * x, y + l, z)], .017, 8, True); bx("Body", "RedPart" if not pick else "Iron", s * x - .014, s * x + .014, y + l - .09, y + l + .03, z - .05, z + .13, .012); bx("Body", "Steel", s * x - .006, s * x + .006, y + l - .12, y + l + .05, z + .12, z + .165, .005)
    if pick: bx("Body", "Iron", s * x - .010, s * x + .010, y + l - .04, y + l, z - .17, z - .04, .008)
def bottle(s, x, y, z):
    """A breathing set: cylinder, straps, mask hose."""
    disc("Body", "Yellow", (s * x, y, z), [(0, 0), (.0, .07), (.03, .092), (.42, .092), (.50, .055), (.53, .025), (.53, 0)], (0, 1, 0), 22); [disc("Body", "Plastic", (s * x, y + q, z), [(0, .092), (0, .098), (.035, .098), (.035, .092)], (0, 1, 0), 22) for q in (.10, .32)]; disc("Body", "Plastic", (s * x, y + .53, z), [(0, .03), (.05, .03), (.06, 0)], (0, 1, 0), 10); pipe("Body", "HoseBlack", [(s * x, y + .56, z), (s * (x + .05), y + .52, z + .14), (s * (x + .06), y + .30, z + .17), (s * (x + .05), y + .10, z + .13), (s * (x + .03), y + .04, z + .06)], .014, 7, True)
for s, e in sides:
    x = DEEP + .035
    axe(s, x, 1.18, -.68); axe(s, x, 1.18, -.94, .66, True)                 # A: axes, chainsaw, toolbox
    bx("Body", "Orange", *sorted((s * (x + .02), s * (x + .20))), 1.02, 1.22, -1.24, -1.00, .04); bx("Body", "Plastic", *sorted((s * (x + .06), s * (x + .16))), 1.20, 1.27, -1.22, -1.04, .02); bx("Body", "Steel", *sorted((s * (x + .10), s * (x + .108))), 1.05, 1.13, -1.02, -.62, .003)
    bx("Body", "Alu", *sorted((s * DEEP, s * (HW - .10))), 1.36, 1.375, -1.29, -1.02, .003); bx("Body", "RedPart", *sorted((s * (x + .02), s * (x + .30))), 1.38, 1.53, -1.28, -1.04, .02); bar("Body", "Plastic", (s * (x + .16), 1.555, -1.22), (s * (x + .16), 1.555, -1.10), .012)
    for q in range(3): disc("Body", "Hose", (s * .80, .94 + q * .075, -.80), [(0, .03), (0, .17), (.008, .178), (.060, .178), (.068, .17), (.068, .03)], (0, 1, 0), 26); disc("Body", "Brass", (s * .80 + s * .17, .955 + q * .075, -.72), [(0, .03), (.06, .03), (.065, .022), (.065, 0)], (0, 0, 1), 12)
    # B: a generator in its frame, two breathing sets, a shelf with cones
    gx, gy, gz = s * .80, 1.19, -1.70
    bx("Body", "Plastic", gx - .13, gx + .13, gy + .05, gy + .28, gz - .20, gz + .18, .03); bx("Body", "RedPart", gx - .14, gx + .14, gy + .26, gy + .36, gz - .18, gz + .02, .03); disc("Body", "Iron", (gx + s * .13, gy + .17, gz - .06), [(0, .085), (.02, .085), (.02, .05), (.005, .045), (.005, 0)], (s, 0, 0), 18); disc("Body", "RedPart", (gx + s * .13, gy + .17, gz + .10), [(0, .055), (.02, .055), (.03, .03), (.03, 0)], (s, 0, 0), 16)
    for a in (-.17, .17): pipe("Body", "Iron", [(gx + a, gy, gz - .24), (gx + a, gy + .40, gz - .24), (gx + a, gy + .40, gz + .22), (gx + a, gy, gz + .22), (gx + a, gy, gz - .24)], .012, 7)
    for z in (gz - .24, gz + .22): bar("Body", "Iron", (gx - .17, gy + .40, z), (gx + .17, gy + .40, z), .012, 7); bar("Body", "Iron", (gx - .17, gy, z), (gx + .17, gy, z), .012, 7)
    bottle(s, .76, 1.18, -2.10); bottle(s, .76, 1.18, -2.36); bx("Body", "Alu", *sorted((s * DEEP, s * (HW - .08))), 1.80, 1.815, -2.49, -1.42, .003)
    for q in range(4): disc("Body", "Orange", (s * .80, 1.82 + q * .022, -1.62), [(0, .11), (.012, .11), (.014, .075), (.10, .035), (.14, .02), (.14, 0)], (0, 1, 0), 18)
    for q, z in enumerate((-1.95, -2.14, -2.33)): disc("Body", "Yellow" if q % 2 else "RedPart", (s * .80, 1.80, z), [(0, .115), (.03, .12), (.035, .10), (.10, .085), (.145, .05), (.155, 0)], (0, 1, 0), 20)        # helmets
    # C: the hose reel
    cx, cy, cz = s * .785, 1.45, (Z["C"][0] + Z["C"][1]) / 2; n = 9
    for k in range(n): z = cz - .27 + k * .0675; disc("Body", "Hose", (cx, cy, z), [(-.030, .12), (-.030, .175), (-.018, .20), (0, .207), (.018, .20), (.030, .175), (.030, .12)], (0, 0, 1), 28)
    for z in (cz - .33, cz + .31): disc("Body", "Alu", (cx, cy, z), [(0, 0), (0, .235), (.018, .235), (.018, 0)], (0, 0, 1), 32); disc("Body", "Iron", (cx, cy, z), [(-.03, 0), (-.03, .05), (.05, .05), (.05, 0)], (0, 0, 1), 14); [bar("Body", "Iron", (cx, cy, z), (cx + a, .945, z), .016, 7) for a in (-.17, .17)]
    pipe("Body", "Hose", [(cx + s * .15, cy + .02, cz + .27), (cx + s * .165, cy - .20, cz + .20), (cx + s * .13, 1.02, cz + .10), (cx + s * .10, .97, cz - .05)], .026, 9, True); bar("Body", "Brass", (cx + s * .10, .985, cz - .04), (cx + s * .08, .985, cz - .26), .028, 12)

# --- pump panel ---------------------------------------------------------------------------------------------------------------------------
im = Image.new("RGB", (920, 1080), (150, 155, 160)); d = ImageDraw.Draw(im); r_ = np.random.default_rng(3); d.rectangle((6, 6, 913, 1073), outline=(96, 100, 104), width=6); PX = lambda z, y: (int((.42 - z) / .88 * 920), int((1.63 - y) / 1.06 * 1080))
def dial(x, y, r, t, a):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(244, 244, 240), outline=(40, 42, 46), width=9)
    for i in range(21): q = np.radians(135 + 13.5 * i); k = .68 if i % 5 == 0 else .77; d.line([(x + r * j * np.cos(q), y + r * j * np.sin(q)) for j in (k, .86)], fill=(20, 20, 22), width=5 if i % 5 == 0 else 2)
    d.arc((x - r * .8, y - r * .8, x + r * .8, y + r * .8), 351, 405, fill=(200, 30, 24), width=8); q = np.radians(a); d.line([(x, y), (x + r * .64 * np.cos(q), y + r * .64 * np.sin(q))], fill=(200, 30, 24), width=6); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(30, 30, 32)); d.text((x, y + r * .48), t, (40, 40, 44), font(17), anchor="mm")
for i, (t, a) in enumerate((("BAR", 210), ("HISAP", 250), ("TEKAN", 290))): dial(110 + i * 185, 110, 78, t, a)
d.rounded_rectangle((620, 36, 740, 184), 8, fill=(34, 36, 40)); d.rectangle((634, 52, 726, 100), fill=(180, 70, 30)); d.text((680, 76), "0750", (255, 220, 160), font(32), anchor="mm"); d.text((680, 146), "PUTARAN", (226, 226, 226), font(18), anchor="mm")
d.rounded_rectangle((770, 36, 890, 184), 8, fill=(34, 36, 40)); [d.rectangle((786, 164 - 22 * (k + 1), 806, 164 - 22 * k - 5), fill=(60, 200, 90) if k < 4 else (70, 74, 80)) for k in range(5)]; d.text((850, 78), "AIR", (226, 226, 226), font(26), anchor="mm"); d.text((850, 116), "TANGKI", (226, 226, 226), font(17), anchor="mm")
d.rounded_rectangle((30, 226, 560, 440), 10, outline=(90, 94, 98), width=5); d.rounded_rectangle((590, 226, 720, 440), 8, fill=(232, 190, 40), outline=(60, 50, 10), width=5); [d.line((606, y, 704, y), fill=(60, 50, 10), width=5) for y in range(300, 430, 22)]; d.text((655, 262), "CARA PAKAI", (40, 34, 10), font(19), anchor="mm")
[d.rounded_rectangle((760 + (k % 2) * 66, 236 + k // 2 * 70, 814 + (k % 2) * 66, 290 + k // 2 * 70), 6, fill=(44, 46, 50)) for k in range(6)]
for (z, y), t, c in (((.30, 1.165), "KELUAR 1", (178, 34, 30)), ((.02, 1.165), "ISAP", (178, 34, 30)), ((-.24, 1.165), "KELUAR 2", (30, 70, 160)), ((.30, .80), "TANGKI", (30, 70, 160)), ((-.10, .80), "BUANG", (60, 62, 66))): x, y = PX(z, y); d.rounded_rectangle((x - 66, y - 15, x + 66, y + 15), 6, fill=c); d.text((x, y), t, (244, 244, 240), font(20), anchor="mm")
M("Panel", image=im, rough=.45, metal=.2)
for s, e in sides:
    x = HW - .10; wall("Body", "Panel", s, x, .42, -.46, .57, 1.63); bx("Body", "Inside", *sorted((s * DEEP, s * (x - .002))), .56, 1.64, -.48, .43, .004); bx("Body", "Alu", *sorted((s * (x - .02), s * (HW + .004))), 1.62, 1.665, -.48, .43, .006); frame(s, .43, -.48, 1.66, HD + .01)
    for q in ((.40, -.45, 2.040, 2.045), (.40, -.45, 1.690, 1.695), (.40, .395, 1.69, 2.045), (-.445, -.45, 1.69, 2.045)): wall("Body", "Dark", s, HW + .001, *q)
    wall("Body", "Darurat", s, HW + .002, -.015 + .33, -.015 - .33, 1.755, 1.755 + .235)
    out = (s, 0, 0); o = lambda z, y: (s * x, y, z)
    for i in range(3): c = .42 - (110 + i * 185) / 920 * .88; disc("Body", "Chrome", o(c, 1.522), [(0, .080), (.016, .080), (.020, .074), (.006, .071)], out, 28)
    for i in range(3):                                              # levers
        z = .30 - i * .16; bx("Body", "Alu", *sorted((s * x, s * (x + .008))), 1.215, 1.395, z - .05, z + .05, .003); bar("Body", "Steel", (s * x, 1.28, z), (s * (x + .075), 1.34, z), .010, 8); bar("Body", "Plastic", (s * (x + .070), 1.336, z), (s * (x + .105), 1.366, z), .017, 10)
    for z, y, r, brass in ((.30, 1.05, .055, 1), (.02, 1.03, .080, 1), (-.24, 1.05, .060, 1), (-.10, .70, .050, 0)):         # couplings
        disc("Body", "Brass" if brass else "Steel", o(z, y), [(0, r * 1.45), (.018, r * 1.45), (.020, r * 1.05), (.060, r * 1.0), (.062, r * 1.2), (.092, r * 1.2), (.094, r * .9)], out, 28); disc("Body", "Steel", o(z, y), [(.085, r * .95), (.13, r * .95), (.134, r * .9), (.134, r * .70), (.10, r * .66), (.10, 0)], out, 28)
        for k in range(3): q = k * 2 * np.pi / 3 + .4; bar("Body", "Steel", (s * (x + .110), y + r * .92 * np.sin(q), z + r * .92 * np.cos(q)), (s * (x + .110), y + r * 1.35 * np.sin(q), z + r * 1.35 * np.cos(q)), .010, 7)
    c = (s * (x + .07), .72, .16); bar("Body", "Steel", (s * x, .72, .16), c, .014)                                                                        # red hand wheels
    for (z, y, r) in ((.16, .72, .075), (-.36, 1.17, .05), (-.34, .78, .06)):
        t = np.linspace(0, 2 * np.pi, 25); pipe("Body", "RedPart", [(s * (x + .06), y + r * np.sin(a_), z + r * np.cos(a_)) for a_ in t], .010, 8); [bar("Body", "RedPart", (s * (x + .06), y, z), (s * (x + .06), y + r * np.sin(a_), z + r * np.cos(a_)), .006, 6) for a_ in np.arange(4) * np.pi / 2]; bar("Body", "Steel", (s * x, y, z), (s * (x + .065), y, z), .011, 8)

# --- roof deck --------------------------------------------------------------------------------------------------------------------------------
n = 1024; y_, x_ = np.mgrid[:n, :n // 2]; k = 32; a_, b_ = (x_ % k - k / 2), (y_ % k - k / 2); u_, v_ = (a_ + b_) / 1.41, (a_ - b_) / 1.41; alt = ((x_ // k + y_ // k) % 2).astype(bool); p_ = np.where(alt, u_, v_); q_ = np.where(alt, v_, u_); on = (p_ / 12) ** 2 + (q_ / 3.6) ** 2 < 1; g_ = 138 + 96 * on + np.random.default_rng(1).normal(0, 4, (n, n // 2)); M("Bordes", image=Image.fromarray(np.clip(np.stack([g_, g_ * 1.01, g_ * 1.02], -1), 0, 255).astype(np.uint8)), rough=.5, metal=.25)
T.quad("Body", "Bordes", (HW - .03, TOP + .001, .43), (-HW + .03, TOP + .001, .43), (-HW + .03, TOP + .001, BACK + .02), (HW - .03, TOP + .001, BACK + .02))
for s in (1, -1): bx("Body", "Alu", *sorted((s * HW, s * (HW - .035))), TOP, TOP + .05, BACK, .45, .008)
bx("Body", "Hatch", -.28, .28, TOP, TOP + .035, -2.45, -1.55, .012); bx("Body", "Hatch", -.22, .22, TOP, TOP + .035, -3.25, -2.75, .012); bar("Body", "Plastic", (-.10, TOP + .06, -1.66), (.10, TOP + .06, -1.66), .010); bar("Body", "Plastic", (-.10, TOP + .06, -2.86), (.10, TOP + .06, -2.86), .010)
for s in (1, -1):                                                    # work lamps and rails beside the monitor
    x = s * .80; bar("Body", "Steel", (x, TOP, .28), (x, TOP + .10, .28), .014); bx("Body", "Steel", x - .10, x + .10, TOP + .09, TOP + .26, .24, .33, .03); bx("Body", "Lamp", x - .08, x + .08, TOP + .11, TOP + .24, .325, .338, .01)
    pipe("Body", "Steel", [(s * .98, TOP, .36), (s * .98, TOP + .12, .33), (s * .98, TOP + .12, -.36), (s * .98, TOP, -.40)], .014, 8)
# monitor on its turntable
zm = -.06; B.node("Monitor", P(0, TOP + .22, zm), "Body"); N = "Monitor"
disc("Body", "Steel", (0, TOP, zm), [(0, .17), (.02, .17), (.03, .14), (.05, .10), (.05, 0)], (0, 1, 0), 28); [disc("Body", "Iron", (.145 * np.cos(q), TOP + .02, zm + .145 * np.sin(q)), [(0, .013), (.012, .013), (.012, 0)], (0, 1, 0), 6) for q in np.arange(6) * np.pi / 3]
disc("Body", "RedPart", (0, TOP + .04, zm), [(0, .075), (.17, .075), (.17, 0)], (0, 1, 0), 24)
disc(N, "RedPart", (0, TOP + .16, zm), [(0, .06), (.0, .098), (.03, .105), (.07, .105), (.09, .098), (.095, .08), (.16, .078), (.16, 0)], (0, 1, 0), 28)
for s in (1, -1): pipe(N, "RedPart", [(0, TOP + .30, zm), (s * .055, TOP + .37, zm - .05), (s * .105, TOP + .46, zm - .12), (s * .105, TOP + .57, zm - .13), (s * .075, TOP + .655, zm - .06), (s * .02, TOP + .64, zm + .03), (0, TOP + .60, zm + .07)], .052, 14, True)
disc(N, "RedPart", (0, TOP + .59, zm - .01), [(0, 0), (0, .06), (.03, .085), (.10, .085), (.12, .07), (.12, 0)], (0, 0, 1), 24)
disc(N, "Steel", (0, TOP + .59, zm + .10), [(0, .075), (.03, .092), (.07, .092), (.08, .078), (.11, .078), (.12, .090), (.16, .090), (.17, .068), (.48, .062), (.49, .075), (.53, .075), (.535, .06)], (0, 0, 1), 28); disc(N, "Plastic", (0, TOP + .59, zm + .63), [(0, .070), (.03, .080), (.16, .098), (.20, .102), (.22, .102), (.22, .080), (.05, .055), (.05, 0)], (0, 0, 1), 28)
for s in (1, -1): bar(N, "Steel", (s * .06, TOP + .60, zm - .10), (s * .20, TOP + .72, zm - .34), .013, 9); bar(N, "Plastic", (s * .195, TOP + .715, zm - .33), (s * .26, TOP + .77, zm - .44), .022, 12)
# racks with ladders on the left, suction hoses on the right
def ladder(x0, x1, y, z0, z1, r=.024, n=11):
    for x in (x0, x1): bx("Body", "Alu", x - .016, x + .016, y - .035, y + .035, z1, z0, .008)
    for z in np.linspace(z0 - .14, z1 + .14, n): bar("Body", "Alu", (x0, y, z), (x1, y, z), r * .6, 8)
ladder(.46, .90, TOP + .30, -.42, -3.36); ladder(.50, .86, TOP + .385, -.62, -3.20)
for x, y in ((.60, .085), (.77, .085)):
    bar("Body", "HoseBlack", (x, TOP + y + .01, -.66), (x, TOP + y + .01, -3.20), .072, 16); [disc("Body", "Steel", (x, TOP + y + .01, z), [(-.05, 0), (-.05, .078), (.05, .078), (.05, 0)], (0, 0, 1), 18) for z in (-.62, -3.22)]
for x, y in ((-.52, .10), (-.70, .10), (-.61, .25)):
    pipe("Body", "HoseBlack", [(x, TOP + y, -.75), (x, TOP + y, -3.15)], .080, 16); [disc("Body", "HoseBlack", (x, TOP + y, z), [(-.012, .08), (0, .087), (.012, .08)], (0, 0, 1), 16) for z in np.linspace(-.85, -3.05, 24)]
    for z, q in ((-.75, 1), (-3.15, -1)): disc("Body", "Brass", (x, TOP + y, z), [(0, .088), (.05, .088), (.055, .075), (.09, .072), (.09, .05), (.02, .045), (.02, 0)], (0, 0, q), 20)
for z in (-1.05, -2.85):
    for x0, x1, h in ((.42, .94, .44), (-.82, -.42, .36)): pipe("Body", "Steel", [(x0, TOP, z), (x0, TOP + h, z), (x1, TOP + h, z), (x1, TOP, z)], .015, 8)
    bar("Body", "Steel", (.42, TOP + .255, z), (.94, TOP + .255, z), .014, 8)
bar("Body", "Wood", (-.93, TOP + .10, -.70), (-.93, TOP + .10, -3.1), .020, 8); disc("Body", "Iron", (-.93, TOP + .10, -.70), [(0, .024), (.10, .020), (.20, 0)], (0, 0, 1), 8)
# lamp bar on the cab: blue on its right, red on its left, with a horn between
y0, zz = 2.545, 2.22
for s in (1, -1): bx("Body", "Plastic", s * .50 - .04, s * .50 + .04, 2.50, y0 + .03, zz - .07, zz + .07, .01)
bx("Body", "Plastic", -.76, .76, y0 + .02, y0 + .05, zz - .13, zz + .13, .012); bx("Body", "Alu", -.15, .15, y0 + .045, y0 + .155, zz - .12, zz + .12, .03); [bx("Body", "Dark", x - .006, x + .006, y0 + .06, y0 + .135, zz + .118, zz + .124, .001) for x in np.linspace(-.12, .12, 9)]
for s, m in ((1, "StrobeMerah"), (-1, "StrobeBiru")):
    for a0, a1 in ((.155, .45), (.455, .77)): bx("Body", m, *sorted((s * a0, s * a1)), y0 + .045, y0 + .165, zz - .13, zz + .13, .045)
disc("Body", "Steel", (.42, 2.62, 1.55), [(0, .03), (.06, .035), (.16, .07), (.22, .115), (.23, .12), (.23, .105), (.10, .03), (.10, 0)], (0, 0, 1), 24); bar("Body", "Steel", (.42, 2.50, 1.60), (.42, 2.60, 1.60), .016)

# --- rear --------------------------------------------------------------------------------------------------------------------------------------
rx, r0, r1 = .50, .90, 2.08; full = (-HW, HW, LOW + .03, TOP - .03)
def back(x0, x1, y0, y1):
    bx("Body", "Paint", x0, x1, y0, y1, BACK, BACK + .05, .004); f = lambda x, y: ((HW - x) / (2 * HW), (y - full[2]) / (full[3] - full[2])); q = lambda x, y: (x, y, BACK - .0015)
    T.quad("Body", "Belakang", q(x1, y0), q(x0, y0), q(x0, y1), q(x1, y1), tuple((1 - f(x, y)[0], f(x, y)[1]) for x, y in ((x1, y0), (x0, y0), (x0, y1), (x1, y1))))
back(-HW, -rx, full[2], full[3]); back(rx, HW, full[2], full[3]); back(-rx, rx, full[2], r0); back(-rx, rx, r1, full[3])
B.node("Tailgate", P(0, r1 - .02, BACK + .02), "Body", extras=dict(openScale=.06)); shutter("Tailgate", 2 * rx - .04, r0 + .02, r1 - .015, lambda nd, m, a0, a1, b0, b1, d0, d1, bv: bx(nd, m, -rx + .02 + a0, -rx + .02 + a1, b0, b1, BACK + .012 - d1, BACK + .012 - d0, bv))
for q in ((-rx - .015, rx + .015, r1 - .02, r1 + .02), (-rx - .015, rx + .015, r0 - .015, r0 + .02), (-rx - .015, -rx + .02, r0, r1), (rx - .02, rx + .015, r0, r1)): bx("Body", "Alu", *q, BACK - .012, BACK + .06, .006)
bx("Body", "Alu", -rx, rx, r0 - .01, r0 + .005, -3.06, BACK + .05, .003); [bx("Body", "Inside", x - .01, x + .01, r0, r1, -3.06, BACK + .05, .002) for x in (-rx, rx)]; bx("Body", "Inside", -rx, rx, r1, r1 + .02, -3.06, BACK + .05, .002)
for x in (-.535, .535): bx("Body", "Inside", x - .012, x + .012, .90, 2.30, BACK + .05, -3.04, .002)
for y in (1.30, 1.70): bx("Body", "Alu", -rx + .01, rx - .01, y, y + .014, -3.06, -3.50, .003)
for i in range(3):                                                  # rolled hoses on the shelves, nozzles under them
    x = -.32 + i * .32
    for y, m in ((1.46, "Canvas"), (1.86, "Hose")): disc("Body", m, (x, y, -3.40), [(-.045, .03), (-.045, .135), (-.035, .145), (.035, .145), (.045, .135), (.045, .03)], (0, 0, 1), 28); disc("Body", "Iron", (x, y, -3.40), [(-.046, 0), (-.046, .032)], (0, 0, -1), 14); [disc("Body", "Iron", (x, y, -3.4457), [(0, q), (.001, q + .004)], (0, 0, -1), 28) for q in (.06, .09, .118)]; disc("Body", "Brass", (x + .11, y - .13, -3.38), [(-.05, 0), (-.05, .032), (.03, .032), (.03, 0)], (0, 0, 1), 14)
    disc("Body", "RedPart", (x, .92, -3.38), [(0, .075), (0, .08), (.28, .08), (.33, .05), (.34, .02), (.34, 0)], (0, 1, 0), 22); bar("Body", "Plastic", (x, 1.25, -3.38), (x, 1.25, -3.50), .014)       # extinguishers
bx("Body", "Alu", -HW, HW, LOW - .03, LOW + .03, BACK - .22, BACK + .02, .012); T.quad("Body", "Bordes", (HW - .02, LOW + .032, BACK), (-HW + .02, LOW + .032, BACK), (-HW + .02, LOW + .032, BACK - .20), (HW - .02, LOW + .032, BACK - .20), ((0, 0), (1, 0), (1, .1), (0, .1)))
for x in (-.96, -.68):                                               # the ladder up, on the vehicle's left as in the sheet
    x = -x; pipe("Body", "Steel", [(x, .80, BACK), (x, .80, BACK - .09), (x, TOP + .22, BACK - .09), (x, TOP + .28, BACK - .02), (x, TOP + .28, BACK + .24), (x, TOP + .02, BACK + .28)], .017, 9)
for y in np.arange(.92, 2.30, .27): bar("Body", "Steel", (.68, y, BACK - .09), (.96, y, BACK - .09), .014, 9)
for s in (1, -1):
    bx("Body", "Plastic", s * .82 - .19, s * .82 + .19, .66, .79, BACK - .012, BACK, .006)
    for a, m in ((.94, "Amber"), (.82, "Red"), (.70, "Lens")): bx("Body", m, s * a - .055, s * a + .055, .675, .775, BACK - .035, BACK - .01, .010)
    disc("Body", "Red", (s * .99, TOP + .02, BACK + .05), [(0, .035), (.10, .032), (.12, .015), (.12, 0)], (0, 1, 0), 14)
bx("Body", "Chrome", -.92, -.62, 2.10, 2.22, BACK - .010, BACK, .006); bx("Body", "StrobeBiru", -.77, -.63, 2.11, 2.21, BACK - .03, BACK - .008, .010); bx("Body", "Amber", -.91, -.775, 2.11, 2.21, BACK - .03, BACK - .008, .010); bx("Body", "Plastic", -.92, -.68, 1.0, 1.13, BACK - .012, BACK, .006); [disc("Body", "Iron", (x, 1.065, BACK - .012), [(0, .04), (.02, .04), (.02, 0)], (0, 0, -1), 14) for x in (-.86, -.74)]
disc("Body", "StrobeMerah", (0, 2.19, BACK), [(0, .05), (.03, .05), (.05, .03), (.05, 0)], (0, 0, -1), 18); pic("Body", "PlatH", -.21, .21, .64, .78, BACK - .008, back=True); bx("Body", "Plastic", -.225, .225, .63, .79, BACK - .006, BACK, .003)
bx("Body", "Plastic", -.95, .95, .40, .50, -3.45, -3.38, .01)

C.save(sys.argv[1], dict(kind="car", seat=seat, passengers=[(seat[0], seat[1], .46 / K)], grips=grips, lights=[(*S(3.12, .95), s * .80 / K) for s in (1, -1)], use=dict(on="Nyalakan sirene", off="Matikan sirene")))
