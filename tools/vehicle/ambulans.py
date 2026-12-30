"""An emergency ambulance: a high-roofed van with a full patient cabin. ambulans.py out.glb
The left side door slides, the two rear doors swing, the wheeled stretcher is a node of its own (Brankar)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Point, Polygon
from car import Car, Skin, number_plate, sym
from darurat import F_, GROUND, K, MID, P, Rescue, S, chevron, font, frect, fv, phone, sides, srect, star, sv
from livery import bands, fit, paint, soft, steel_wheels, stick, words
from shape import box, curve, cut, plate, poly, rim

A = np.array; F = lambda p: p[:, [2, 1]]
RED, WHITE = (196, 34, 28), (246, 246, 244)
hull = [(2.28, .27), (2.80, .30), (2.86, .45), (2.87, .72), (2.84, .98), (2.76, 1.13), (2.50, 1.235), (1.92, 1.40), (1.84, 1.45), (1.18, 2.11), (.94, 2.29), (.62, 2.41), (.30, 2.465), (-.60, 2.49), (-2.55, 2.48), (-2.80, 2.44), (-2.88, 2.33), (-2.93, 1.50), (-2.97, .95), (-2.99, .72), (-3.00, .42), (-2.96, .32), (-1.0, .30)]
wide = [(.28, .94), (.45, .975), (.75, .985), (1.1, .985), (1.35, .965), (1.6, .94), (1.9, .905), (2.2, .865), (2.38, .825), (2.5, .79)]
ZF, ZR, RAD = 1.845, -1.845, .36; FW, RW = S(ZF, RAD), S(ZR, RAD); arch = .435
half = lambda y: np.interp(y, *zip(*wide))
sk = Skin(curve(sv(hull), 8, (0, 20, 21)), [(*S(z, y), (w - d) / K) for z, d in ((2.8, .05), (2.2, .005), (1.0, 0), (-3, 0)) for y, w in wide], (105, 9, .985 / K, 3.0), (15, 380), 30, cell=22,
          folds=[(line_, 6, 34) for line_ in ([S(z, 1.235) for z in np.linspace(2.2, -2.85, 60)],)])
C = Car(K, MID, GROUND, (.80, .81, .80), sk, (FW, RW), RAD / K, seat=(.06, .10, .17), light=(.60, .62, .63)); B, add, M = C.B, C.B.add, C.B.material
T = Rescue(C); bx, bar, disc, pic, pair, wall, pipe = T.bx, T.bar, T.disc, T.pic, T.pair, T.wall, T.pipe
M("Bumper", (.040, .043, .050), .6); M("Stripe", (.60, .028, .018), .35, coat=.8); M("Floor", (.30, .33, .36), .7); M("Cabinet", (.74, .76, .76), .45); M("Pad", (.045, .085, .16), .65); M("Green", (.02, .26, .09), .35, coat=.5); M("Cylinder", (.72, .74, .74), .35, coat=.4); M("Orange", (.80, .17, .03), .55); M("GlassKabin", (.30, .42, .46), .05, coat=1, alpha=.35, double=True); M("RedLeg", (.55, .03, .02), .4); M("Bag", (.80, .85, .86), .2, alpha=.6); M("Lampu", (.95, .96, 1), .3, glow=(.55, .56, .56)); M("Tread", (.36, .37, .385), .5, .5)

rest = C.rest; Ar = Point(FW).buffer(arch / K, 32).union(Polygon([(FW[0] - arch / K, FW[1]), (FW[0] + arch / K, FW[1]), (FW[0] + arch / K, FW[1] + 400), (FW[0] - arch / K, FW[1] + 400)]))

import shapely.affinity as af; Ab = af.translate(Ar, RW[0] - FW[0])
fdoor = soft(sv([(1.56, 1.24), (1.56, 1.36), (1.42, 1.54), (1.09, 1.97), (1.00, 2.04), (.55, 2.07), (.50, 1.3), (.53, .44), (1.50, .44)]), .03 / K).difference(Ar.buffer(.045 / K))
fdoor = max(getattr(fdoor, "geoms", [fdoor]), key=lambda g: g.area)
sdoor = srect(-1.06, .42, .41, 2.27, .05)
zf, gf = [(1.49, 1.36), (1.49, 1.395), (1.07, 1.945), (.98, 1.995), (.60, 1.995), (.575, 1.36)], [(1.185, 1.42), (1.185, 1.735), (1.045, 1.915), (.655, 1.95), (.635, 1.42)]
tri = [(1.43, 1.41), (1.245, 1.65), (1.245, 1.41)]
zs = srect(-1.02, .30, 1.31, 2.03, .05); gs = [srect(-.30, .22, 1.39, 1.95, .05), srect(-.95, -.36, 1.39, 1.95, .05)]


def grip(n, d, s, z, y):
    a, d = cut(d, srect(z - .11, z + .11, y - .045, y + .045, .03), "side", s); add(n, "Black", C.bowl(a, S(z, y), .085 / K, 12)); b = S(z, y); w = sk.side(A([b]))[0]; add(n, "Plastic", box((*b, s * (w + 2)), (78, 12, 9), 4)); return d


bar_ = Polygon(sv([(1.32, 1.155), (2.36, 1.155), (2.10, 1.0), (-1.30, 1.0), (-1.18, 1.155)]))     # the red band along the waist, from the front wing on
top_ = Polygon(sv([(.90, 2.275), (.62, 2.135), (-2.80, 2.135), (-2.80, 2.275)]))
for s, e in sides:
    n = "DoorF" + e; h = S(1.52, 1.1); B.node(n, (*h, s * (sk.side(A([h]))[0] - 14)), "Body", extras=dict(openAngle=round(-s * 1.1, 2)))
    whole, rest = cut(rest, fdoor, "side", s); d, joint = cut(whole, fdoor.buffer(-2.4), "side", s); add("Body", "Dark", joint.grow(-4))
    t, d = cut(d, soft(sv(tri), 4), "side", s); add(n, "Glass", t.grow(-3)); d = C.window(n, d, soft(sv(zf), .03 / K).difference(soft(sv(tri), 4)), soft(sv(gf), .03 / K), s); d = grip(n, d, s, .72, 1.215); C.sheet(n, d, lining="Trim", deep=18)
    if s > 0:                                                         # the sliding door
        n = "DoorRL"; B.node(n, P(half(1.1), 1.1, -.3), "Body", extras=dict(openSlide=[.075, 0, -1.40])); whole, rest = cut(rest, sdoor, "side", s); d, joint = cut(whole, sdoor.buffer(-2.4), "side", s); add("Body", "Dark", joint.grow(-4))
    else:
        n = "Body"; rest = C.seams(rest, n, "side", s, LineString(sdoor.exterior.coords).coords); d = rest
    for g in gs: d = C.pane(n, d, g, "side", s, 0)
    b, d = cut(d, zs, "side", s); add(n, "Black", b, rim(b, 8)); add(n, "Dark", b.grow(-9).__class__(b.p - b.n * 9, b.t[:, ::-1], -b.n, b.uv)); d = grip(n, d, s, .24 if s > 0 else -.94, 1.215)
    if s > 0: C.sheet(n, d, lining="Light", deep=22)
    else: rest = d
    w = half(1.29) + .004; bx("Body", "Trim", *sorted((s * w, s * (w + .012))), 1.285, 1.325, -2.62, -1.08, .004)       # rail of the sliding door
    for a in (Ar, Ab):
        q, rest = cut(rest, a.buffer(.035 / K).difference(a), "side", s); add("Body", "Black", q.grow(7), rim(q.grow(7), 14)); _, rest = cut(rest, a, "side", s); x0, _, x1, _ = a.bounds
        _, rest = cut(rest, Polygon([(x0, s * 150), (x1, s * 150), (x1, s * 520), (x0, s * 520)]), "top", 1, .8)

# --- rear doors --------------------------------------------------------------------------------------------------------------------
gate = soft(sym(fv([(0, 2.30), (.62, 2.29), (.70, 2.22), (.765, 1.90), (.815, 1.35), (.825, .60), (.80, .565), (0, .565)])), .03 / K); aft = lambda p: p[:, 0] > S(-2.3, 0)[0]
for s, e in sides:
    o = gate.intersection(Polygon(fv([(0, 0), (s * 1.2, 0), (s * 1.2, 3), (0, 3)]))); n = "DoorB" + e; whole, rest = cut(rest, o, F, aft); d, joint = cut(whole, o.buffer(-2.4), F, aft)
    B.node(n, (sk.back(A([F_(s * .80, 1.0)]))[0] - 6, S(0, 1.0)[1], s * .825 / K), "Body", extras=dict(openAngle=round(-s * 2.0, 2))); add(n, "Dark", joint.grow(-4))
    g = soft([(s * x, y) for x, y in fv([(.045, 1.90), (.60, 1.89), (.685, 1.83), (.735, 1.42), (.70, 1.375), (.14, 1.375), (.10, 1.42), (.045, 1.43)])], .03 / K); d = C.pane(n, d, g, F, aft, 10); C.sheet(n, d, lining="Cabinet", deep=22)
    x = s * .43; zb = -2.93 + .065; bx(n, "Trim", *sorted((s * .20, s * .66)), .72, 1.22, zb, zb + .012, .01); bx(n, "Black", x - .15, x + .15, .86, 1.04, zb + .01, zb + .03, .01)
    for y in (.85, 1.55): bx("Body", "Plastic", *sorted((s * .835, s * .875)), y - .045, y + .045, -2.93, -2.86, .01)
    # upright tail lamps
    q = Polygon([(s * a, b) for a, b in fv([(.86, 1.27), (1.02, 1.27), (1.03, .72), (.875, .72)])]); m, rest = cut(rest, q, F, aft); m, k_ = cut(m, srect(-3.1, -2.74, .5, 1.5, .001), "side", least=-1); rest = rest + k_
    for y0, y1, c in ((.72, .84, "Red"), (.845, .93, "Lens"), (.935, 1.03, "Amber"), (1.035, 1.27, "Red")):
        a, m = cut(m, Polygon(fv([(-2, y0), (2, y0), (2, y1), (-2, y1)])), F); add("Body", c, a.grow(5), rim(a.grow(5), 14)); c == "Lens" and add("Body", "Chrome", a.grow(-6))
    add("Body", "Black", m)
C.rest = rest

# --- front ------------------------------------------------------------------------------------------------------------------------------
fore = lambda p: p[:, 0] < S(2.0, 0)[0]
def patch(o, mat, lift=2, deep=8, toward=fore):
    m, _ = cut(sk.mesh, o, F, toward); add("Body", mat, m.grow(lift), rim(m.grow(lift), deep)); return m
rest = C.pane("Body", rest, soft(sym(fv([(0, 2.03), (.60, 2.015), (.70, 1.97), (.86, 1.50), (.84, 1.455), (0, 1.425)])), .03 / K), F, lambda p: p[:, 0] < S(.9, 0)[0], 11)
grille = soft(sym(fv([(0, 1.045), (.50, 1.03), (.565, .96), (.50, .80), (0, .775)])), .03 / K); a, rest = cut(rest, grille, F, fore); add("Body", "Dark", a.grow(-16)); add("Body", "Black", rim(a, 18)); C.strip("Body", "Chrome", "front", [*grille.exterior.coords], 5, -1, .8)
for y, r in ((.855, 7), (.915, 9), (.975, 7)): C.strip("Body", "Steel", "front", fv([(-.50, y), (0, y - .01), (.50, y)]), r, -5, .7)
u = sk.front(A([F_(0, .912)]))[0]; add("Body", "Chrome", plate(Point(F_(0, .912)).buffer(.072 / K, 32), u - 12, u - 3, "front")); add("Body", "Stripe", plate(Polygon(fv([(-.045, .930), (-.014, .930), (-.014, .960), (.014, .960), (.014, .930), (.045, .930)])).union(Polygon(fv([(-.050, .912), (0, .865), (.050, .912)]))), u - 15, u - 10, "front"))
for s in (1, -1):
    k = lambda q: soft([(s * a, b) for a, b in fv(q)], 4); o = k([(.60, .97), (.66, 1.07), (.84, 1.12), (1.03, 1.17), (1.03, .82), (.66, .80)]); a, rest = cut(rest, o, F, fore); a, k_ = cut(a, Polygon(sv([(3.2, .6), (2.52, .6), (2.38, 1.3), (3.2, 1.3)])), "side", least=-1); rest = rest + k_; add("Body", "Housing", a.grow(-12)); add("Body", "Black", rim(a, 14)); add("Body", "Lens", a.grow(2))
    for x, r in ((.735, .066), (.872, .058)):
        m, _ = cut(sk.mesh, Point(s * F_(x, 0)[0], F_(0, .925)[1]).buffer(r / K), F, fore); add("Body", "Chrome", m.grow(-9)); m, _ = cut(sk.mesh, Point(s * F_(x, 0)[0], F_(0, .925)[1]).buffer(r * .7 / K), F, fore); add("Body", "Lamp", m.grow(-4))
    m, _ = cut(sk.mesh, k([(.70, 1.03), (.84, 1.075), (.99, 1.12), (.99, 1.05), (.84, 1.02)]), F, lambda p: p[:, 0] < S(2.44, 0)[0]); add("Body", "Amber", m.grow(-5))
    patch(k([(.70, .60), (.96, .63), (.96, .46), (.72, .46)]), "Black", 5); u = sk.front(A([F_(s * .82, .54)]))[0]; disc("Body", "Chrome", (s * .82, .54, (MID - u) * K - .012), [(0, .055), (.018, .055), (.018, .044), (.006, .040)], (0, 0, 1), 24); disc("Body", "Lamp", (s * .82, .54, (MID - u) * K - .010), [(0, .042), (.012, .03), (.016, 0)], (0, 0, 1), 20)
    m, _ = cut(sk.mesh, Polygon([(a, s * b) for a, b in ((S(2.12, 0)[0], .30 / K), (S(2.05, 0)[0], .72 / K), (S(1.93, 0)[0], .74 / K), (S(2.0, 0)[0], .30 / K))]), "top", -1); add("Body", "Black", m.grow(3), rim(m.grow(3), 6))          # air intakes on the bonnet
m, _ = cut(rest, frect(-.46, .46, .47, .60, .03), F, fore); add("Body", "Dark", m.grow(3), rim(m.grow(3), 10))
for y in (.505, .535, .565): C.strip("Body", "Plastic", "front", fv([(-.45, y), (.45, y)]), 3.5, 7)
u = (MID - sk.front(A([F_(0, .39)]))[0]) * K; M("PlatA", image=number_plate("00 119 AM"), rough=.5); bx("Body", "Plastic", -.26, .26, .325, .455, u - .03, u + .012, .008); pic("Body", "PlatA", -.245, .245, .335, .445, u + .0135)
for a, b, c in ((.66, .08, -.36), (-.06, -.52, -.78)): C.strip("Body", "Black", "front", fv([(a, 1.44), (b, 1.55)]), [6, 5], 8); C.strip("Body", "Black", "front", fv([(b + .30, 1.52), (c + .1, 1.60)]), 4, 12)
for w in np.linspace(-.60, .60, 7): C.strip("Body", "Paint", "top", [(S(z, 0)[0], w / K) for z in (.1, -1.4, -2.6)], 7, 0, .7)
C.sheet("Body", rest, lining="Light", deep=18)

# --- bands and lettering ----------------------------------------------------------------------------------------------------------------------
def low(p):                                                          # bumpers and the dark band between the wheels
    y, z = (GROUND - p[:, 1]) * K, np.abs(MID - p[:, 0]) * K
    return np.minimum(.75 - y, np.maximum(z - 2.31, y - .54))


bands(B, "Paint", ("Bumper", low)); paint(B, "Paint", "Stripe", bar_); paint(B, "Paint", "Stripe", top_)
for k in range(8): z = -1.36 - k * .155; paint(B, "Paint", "Stripe", Polygon(sv([(z, 1.0), (z - .075, 1.0), (z - .205, 1.265), (z - .13, 1.265)])))
paint(B, "Paint", "Amber", Polygon(sv([(-2.62, 1.0), (-2.86, 1.0), (-2.86, 1.265), (-2.75, 1.265)])))


def crest(n=384):
    """Our own badge: a heart with a pulse line on a blue shield."""
    im = Image.new("RGBA", (n, n), (40, 60, 90, 0)); d = ImageDraw.Draw(im); c = n / 2
    o = lambda k: [(c + x * k, c - 6 + y * k) for x, y in curve([(-140, -160), (0, -182), (140, -160), (146, 10), (96, 120), (0, 182), (-96, 120), (-146, 10)], 5, (0, 2, 5))]
    d.polygon(o(1.0), fill=(214, 178, 82, 255)); d.polygon(o(.93), fill=(28, 74, 122, 255)); q = [(c + x * 1.0, c + y * 1.0) for x, y in curve([(0, 96), (-86, 14), (-92, -40), (-48, -80), (0, -44), (48, -80), (92, -40), (86, 14)], 5, (0, 4))]
    d.polygon(q, fill=(236, 238, 238, 255)); d.line([(c - 84, c), (c - 34, c), (c - 14, c - 42), (c + 14, c + 40), (c + 32, c), (c + 84, c)], fill=(200, 36, 30, 255), width=11, joint="curve"); return im


t1, t2, t3, t4 = (words(a, RED, b) for a, b in (("AMBULANS", 120), ("GAWAT DARURAT", 100), ("LAYANAN KESEHATAN", 90), ("SIAGA 24 JAM", 80))); ph = phone("119", WHITE); st = star(RED); sb = star((34, 84, 160), ring=WHITE)
sh = Image.new("RGBA", (256, 256), (*RED, 0)); d = ImageDraw.Draw(sh); o = lambda k: [(128 + x * k, 124 + y * k) for x, y in curve([(-104, -96), (0, -120), (104, -96), (96, 30), (0, 122), (-96, 30)], 5, (0, 1, 2, 4))]; d.polygon(o(1), fill=(*WHITE, 255)); d.polygon(o(.91), fill=(*RED, 255)); q = [(128 + x * .74, 126 + y * .74) for x, y in curve([(0, 96), (-86, 14), (-92, -40), (-48, -80), (0, -44), (48, -80), (92, -40), (86, 14)], 5, (0, 4))]; d.polygon(q, fill=(*WHITE, 255)); d.line([(66, 126), (102, 126), (118, 94), (138, 156), (152, 126), (190, 126)], fill=(*RED, 255), width=9, joint="curve")
for n, im in (("Ambulans", t1), ("Darurat", t2), ("Layanan", t3), ("Siaga", t4), ("Telepon", ph), ("Bintang", st), ("BintangB", sb), ("Perisai", sh), ("Lencana", crest())): M(n, image=im, rough=.4)
for s, e in sides:
    f = s < 0; side = lambda n, m, im, z, y, h, l=1.8: stick(C, n, m, fit(im, S(z, y), h / K, f), "side", s, l)
    side("Body", "Ambulans", t1, -1.93, 1.80, .20); side("Body", "Darurat", t2, -1.93, 1.575, .125); side("DoorRL" if s > 0 else "Body", "Layanan", t3, -.33, .885, .085); side("DoorF" + e, "Lencana", crest(64), 1.02, 1.085, .29, 2.6); side("DoorF" + e, "Siaga", t4, 1.0, .885, .055); side("DoorRL" if s > 0 else "Body", "Telepon", ph, -.655, 1.67, .20, 1)
q, _ = cut(sk.mesh, frect(-.52, .52, 1.155, 1.325, .001), F, fore); from shape import mapped; add("Body", "Ambulans", mapped(q.grow(2.6), "front", (*F_(.52, 1.325), *F_(-.52, 1.155))))          # reads right in a mirror
stick(C, "Body", "Bintang", fit(st, F_(0, 2.19), .20 / K), "front", -1, 2.4)
for s, e in sides:
    x = s * .40; stick(C, "DoorB" + e, "Perisai" if s > 0 else "BintangB", fit(sh, F_(x, 1.64), .30 / K, True), "front", 1, 1)
# "AMBULANS" over both doors, chevrons under the windows
w = (t1.width / t1.height) * .15 / 2; ar = (*F_(w, 2.19), *F_(-w, 2.04)); M("Kuning", image=chevron(1024, 96, 60, (238, 190, 24), (190, 30, 24)), rough=.4)
for mat, area, zones in (("Ambulans", ar, (F_(-w, 2.19)[0], F_(w, 2.04)[0], 2.04, 2.19)), ("Kuning", (*F_(.82, 1.26), *F_(-.82, 1.12)), (0, 0, 1.12, 1.26)), ("Kuning", (*F_(.82, .74), *F_(-.82, .60)), (0, 0, .60, .74))):
    X = .79 if mat == "Kuning" else w
    for s, e in sides: q, _ = cut(sk.mesh, Polygon([(s * a, b) for a, b in fv([(.008, zones[2]), (X, zones[2]), (X, zones[3]), (.008, zones[3])])]), F, aft); add("DoorB" + e, mat, mapped(q.grow(2), "front", area))
zt = lambda y: (MID - sk.back(A([F_(0, y)]))[0]) * K; z = zt(.90); bx("DoorBL", "Plastic", .10, .62, .795, .985, z - .012, z + .01, .008); pic("DoorBL", "PlatA", .125, .595, .82, .935, z - .0135, back=True); z = zt(1.02); bx("DoorBR", "Black", -.27, -.05, .985, 1.04, z - .025, z + .01, .01); z = zt(1.40); bx("DoorBL", "Plastic", .01, .10, 1.38, 1.52, z - .035, z + .01, .02)

# mirrors, lamps, step, roof
for s, e in sides:
    n = "DoorF" + e; bar(n, "Plastic", (s * .93, 1.40, 1.44), (s * 1.10, 1.44, 1.50), .026, 10); bx(n, "Plastic", *sorted((s * 1.04, s * 1.23)), 1.36, 1.68, 1.42, 1.53, .045); bx(n, "Mirror", *sorted((s * 1.06, s * 1.21)), 1.45, 1.66, 1.412, 1.424, .006); bx(n, "Mirror", *sorted((s * 1.06, s * 1.21)), 1.375, 1.435, 1.412, 1.424, .006)
    lamp = lambda z, y, l, h, m: (bx("Body", "Plastic", *sorted((s * (half(y) - .02), s * (half(y) + .016))), y - h / 2 - .01, y + h / 2 + .01, z - l / 2 - .01, z + l / 2 + .01, .01), bx("Body", m, *sorted((s * (half(y) + .005), s * (half(y) + .036))), y - h / 2, y + h / 2, z - l / 2, z + l / 2, .014))
    lamp(.67, 2.20, .20, .10, "StrobeMerah"); lamp(-2.32, 2.205, .17, .085, "Amber"); lamp(-2.58, 2.205, .19, .10, "StrobeBiru" if s < 0 else "StrobeMerah")
    for z in (.55, -1.18, -2.45): m, _ = cut(sk.mesh, srect(z - .04, z + .04, .63, .665, .008), "side", s); add("Body", "Amber", m.grow(6), rim(m.grow(6), 6))
    bx("Body", "Rubber", s * .82 - .13, s * .82 + .13, .14, .50, ZF - .50, ZF - .488, .003); bx("Body", "Rubber", s * .82 - .13, s * .82 + .13, .14, .50, ZR - .50, ZR - .488, .003)
    bx("Body", "Red", *sorted((s * .66, s * .84)), .46, .52, -3.012, -2.98, .008)
bx("Body", "Tread", .74, 1.12, .255, .29, -.92, .26, .010); [bx("Body", "Black", .80, 1.10, .288, .294, z, z + .02, .001) for z in np.linspace(-.86, .18, 14)]; [bar("Body", "Plastic", (.50, .30, z), (.80, .275, z), .018) for z in (-.7, .05)]
bx("Body", "Tread", -.78, .78, .33, .37, -3.20, -2.98, .012); [bx("Body", "Black", x, x + .03, .368, .374, -3.18, -3.01, .001) for x in np.linspace(-.74, .71, 25)]; [bx("Body", "Plastic", x - .03, x + .03, .30, .34, -3.12, -2.7, .008) for x in (-.5, .5)]
T.lightbar("Body", 2.52, .33, .70); T.beacon("Body", "StrobeMerah", (.60, 2.44, -2.55)); T.beacon("Body", "StrobeBiru", (-.60, 2.44, -2.55))
bx("Body", "Paint", -.28, .28, 2.47, 2.55, -1.02, -.42, .035); [disc("Body", "Plastic", (0, 2.548, z), [(0, .105), (.012, .105), (.014, .09), (.004, .088), (.004, 0)], (0, 1, 0), 24) for z in (-.58, -.86)]; [bar("Body", "Plastic", (0, 2.556, z), (.09 * np.cos(q), 2.556, z + .09 * np.sin(q)), .008, 6) for z in (-.58, -.86) for q in np.arange(5) * 1.257]
bar("Body", "Plastic", (.30, 2.28, .95), (.30, 2.62, .74), .004, 6); disc("Body", "Plastic", (.30, 2.27, .95), [(0, .022), (.02, .014), (.02, 0)], (0, 1, 0), 12); bx("Body", "Red", -.13, .13, 2.385, 2.42, -2.90, -2.84, .008)

# --- inside: cab ---------------------------------------------------------------------------------------------------------------------------------
bx("Body", "Trim", -.92, .92, .50, .56, .42, 2.30, .01); bx("Body", "Trim", -.88, .88, .50, .92, 1.55, 1.62, .01); seat = (*S(.98, 1.0), -.42 / K); grips = C.cockpit(seat[0] - 959, seat[1] - 600, "Trim", .77 / K, .46, .42 / K)
for x in (.42, -.42): C.seat(seat[0], seat[1] + 4, x / K, 98, .16, 240, both=False); bx("Body", "Trim", x - .20, x + .20, .56, .92, .62, 1.10, .02)
bx("Body", "Trim", -.80, .80, 1.22, 1.33, 1.30, 1.66, .03)
# patient cabin
Y = .60; bx("Body", "Floor", -.90, .90, Y - .04, Y, -2.86, .43, .005); [bx("Body", "Alu", x - .012, x + .012, Y, Y + .006, -2.8, -.2, .002) for x in (-.33, .13)]
q = [(.93, Y), (.95, 1.1), (.86, 1.9), (.77, 2.33), (.62, 2.40)]; o = Polygon(fv([(x, y) for x, y in q] + [(-x, y) for x, y in q[::-1]])).buffer(-4); hole = frect(-.34, .34, 1.52, 1.92, .05); m = plate(o.difference(hole), S(.43, 0)[0], S(.455, 0)[0], "front", both=True); add("Body", "Cabinet", m); add("Body", "GlassKabin", plate(hole, S(.44, 0)[0], S(.445, 0)[0], "front", both=True))
for s in (1, -1): bx("Body", "Cabinet", *sorted((s * .62, s * .90)), Y, Y + .22, ZR - .43, ZR + .43, .04)
# counter, drawers and cupboards on the right
bx("Body", "Cabinet", -.90, -.52, Y, 1.10, -1.38, .38, .01); bx("Body", "Alu", -.92, -.50, 1.10, 1.125, -2.05, .40, .006)
for z in np.linspace(-1.16, .16, 4):
    for y0, y1 in ((.66, .84), (.86, .97), (.985, 1.085)): bx("Body", "Cabinet", -.525, -.512, y0, y1, z - .20, z + .20, .006); bar("Body", "Steel", (-.500, y1 - .03, z - .06), (-.500, y1 - .03, z + .06), .006, 6)
bx("Body", "Cabinet", -.86, -.50, 1.78, 1.80, -2.35, .38, .004); bx("Body", "Cabinet", -.79, -.50, 2.13, 2.155, -2.35, .38, .004)
for z in np.linspace(-2.35, .38, 6): bx("Body", "Cabinet", -.80, -.50, 1.78, 2.15, z - .010, z + .010, .003)
for i, z in enumerate(np.linspace(-2.35, .38, 6)[:-1]):
    bx("Body", "GlassKabin", -.505, -.499, 1.81, 2.12, z + .02, z + .526, .002); bar("Body", "Steel", (-.492, 1.90, z + .47), (-.492, 2.02, z + .47), .006, 6)
    for j in range(3): c = ("Orange", "Cylinder", "Pad", "Green", "White")[(i * 2 + j) % 5]; bx("Body", c, -.70, -.56, 1.80, 1.90 + .05 * ((i + j) % 3), z + .06 + j * .15, z + .17 + j * .15, .01)
# oxygen in its rack, meters above the counter
for z, c in ((-2.32, "Cylinder"), (-2.56, "Green")):
    disc("Body", c, (-.74, Y + .02, z), [(0, 0), (0, .085), (.02, .105), (.92, .105), (1.0, .085), (1.05, .045), (1.05, 0)], (0, 1, 0), 24); disc("Body", "Steel", (-.74, Y + 1.07, z), [(0, .03), (.05, .03), (.055, .018), (.10, .018), (.10, 0)], (0, 1, 0), 12); disc("Body", "Chrome", (-.65, Y + 1.13, z), [(0, .038), (.02, .038), (.022, 0)], (1, 0, 0), 18); bar("Body", "Steel", (-.74, Y + 1.13, z), (-.65, Y + 1.13, z), .010); disc("Body", "Red", (-.74, Y + 1.17, z), [(0, .035), (.02, .035), (.02, 0)], (0, 1, 0), 12)
for y in (.86, 1.40): bx("Body", "Steel", -.865, -.625, y, y + .035, -2.69, -2.19, .004)
for z in (-1.75, -1.45): bx("Body", "Steel", -.86, -.80, 1.38, 1.46, z - .03, z + .03, .008); disc("Body", "GlassKabin", (-.78, 1.18, z), [(0, 0), (0, .04), (.15, .04), (.17, .02), (.17, 0)], (0, 1, 0), 16); pipe("Body", "Green", [(-.78, 1.36, z), (-.72, 1.30, z + .06), (-.70, 1.16, z + .10), (-.62, 1.14, z + .16)], .006, 6, True)
# defibrillator and the first-aid bag
im = Image.new("RGB", (256, 160), (14, 26, 30)); d = ImageDraw.Draw(im)
for y, c in ((46, (70, 230, 110)), (92, (90, 200, 240))): d.line([(x, y - (26 if x % 64 == 28 else -9 if x % 64 == 36 else 0)) for x in range(6, 180, 4)], fill=c, width=3)
d.text((216, 46), "78", (70, 230, 110), font(48), anchor="mm"); d.text((216, 96), "98", (90, 200, 240), font(48), anchor="mm"); d.text((90, 136), "DETAK JANTUNG", (200, 210, 210), font(18), anchor="mm"); M("Monitor", image=im, rough=.2, glow=(.0, .0, .0))
bx("Body", "Orange", -.84, -.60, 1.125, 1.36, -1.02, -.68, .03); bx("Body", "Black", -.605, -.592, 1.15, 1.34, -1.00, -.70, .006); T.quad("Body", "Monitor", (-.5905, 1.20, -.98), (-.5905, 1.20, -.76), (-.5905, 1.33, -.76), (-.5905, 1.33, -.98), ((0, 0), (1, 0), (1, 1), (0, 1))); pipe("Body", "Plastic", [(-.72, 1.35, -.98), (-.72, 1.41, -.96), (-.72, 1.41, -.74), (-.72, 1.35, -.72)], .012, 8)
bx("Body", "Orange", -.84, -.56, 1.125, 1.35, -.42, .02, .05); bx("Body", "Plastic", -.845, -.555, 1.28, 1.295, -.425, .025, .004); M("BintangP", image=star(WHITE), rough=.5); T.quad("Body", "BintangP", (-.558, 1.14, -.27), (-.558, 1.14, -.13), (-.558, 1.27, -.13), (-.558, 1.27, -.27)); pipe("Body", "Plastic", [(-.70, 1.34, -.32), (-.70, 1.41, -.28), (-.70, 1.41, -.12), (-.70, 1.34, -.08)], .012, 8)
# ceiling: lamps, rail with drip bags
for x in (.30, -.18): [bx("Body", "Lampu", x - .09, x + .09, 2.392, 2.405, z - .22, z + .22, .004) for z in (-.35, -1.3, -2.2)]
bar("Body", "Steel", (.06, 2.33, -2.3), (.06, 2.33, -.3), .012); [bar("Body", "Steel", (.06, 2.33, z), (.06, 2.42, z), .008) for z in (-2.2, -1.3, -.4)]
for z in (-1.55, -1.05): bar("Body", "Steel", (.06, 2.33, z), (.06, 2.18, z), .005, 6); bx("Body", "Bag", .045, .075, 1.94, 2.17, z - .06, z + .06, .012); pipe("Body", "Bag", [(.06, 1.94, z), (.05, 1.6, z + .03), (-.05, 1.25, z + .08)], .004, 5, True)
# attendants' seats on the left and against the front wall
def jump(x, z, turn):
    """A folding seat; turn: 0 faces back, 1 faces the stretcher."""
    r = (lambda a, b, y0, y1, c, d: (x + a, x + b, y0, y1, z + c, z + d)) if not turn else (lambda a, b, y0, y1, c, d: (x + c, x + d, y0, y1, z + a, z + b))
    bx("Body", "Cabinet", *r(-.17, .17, Y, Y + .30, -.36, 0), .02); bx("Body", "Pad", *r(-.22, .22, Y + .30, Y + .42, -.44, .02), .04); bx("Body", "Pad", *r(-.21, .21, Y + .44, Y + 1.00, 0, .10), .04); bx("Body", "Pad", *r(-.12, .12, Y + 1.02, Y + 1.20, .01, .09), .03)
jump(.36, .30, 0); jump(.76, -1.36, 1); jump(.76, -1.95, 1)
# the stretcher
N = "Brankar"; X, Zb, D = -.10, -1.62, Y + .46; B.node(N, P(X, Y, Zb), "Body")
g = [(X - .27, D, Zb - .92), (X + .27, D, Zb - .92), (X + .29, D, Zb - .80), (X + .29, D, Zb + .92), (X + .20, D, Zb + 1.02), (X - .20, D, Zb + 1.02), (X - .29, D, Zb + .92), (X - .29, D, Zb - .80), (X - .27, D, Zb - .92)]; pipe(N, "Alu", g, .018, 10); pipe(N, "Alu", [(a, b - .09, c) for a, b, c in g], .013, 8)
for z in np.linspace(-.8, .85, 6): bar(N, "Alu", (X - .28, D, Zb + z), (X + .28, D, Zb + z), .010, 6); [bar(N, "Alu", (X + s * .29, D, Zb + z), (X + s * .29, D - .09, Zb + z), .009, 6) for s in (1, -1)]
bx(N, "Pad", X - .26, X + .26, D + .02, D + .11, Zb - .90, Zb - .10, .03); bx(N, "Pad", X - .26, X + .26, D + .02, D + .11, Zb - .09, Zb + .30, .03); bx(N, "Pad", X - .26, X + .26, D + .13, D + .22, Zb + .30, Zb + .97, .03, ((1, 0, 0), -.36)); bx(N, "Pad", X - .20, X + .20, D + .30, D + .37, Zb + .66, Zb + .92, .03, ((1, 0, 0), -.36)); [bar(N, "Alu", (X + s * .2, D, Zb + .55), (X + s * .2, D + .22, Zb + .80), .010, 6) for s in (1, -1)]
for z in (-.55, .10): bx(N, "Black", X - .268, X + .268, D + .108, D + .116, Zb + z - .025, Zb + z + .025, .002); bx(N, "RedLeg", X - .05, X + .05, D + .114, D + .130, Zb + z - .03, Zb + z + .03, .006); [bx(N, "Black", X + s * .264 - .004, X + s * .264 + .004, D, D + .112, Zb + z - .025, Zb + z + .025, .001) for s in (1, -1)]
for s in (1, -1):
    x = X + s * .30; pipe(N, "Chrome", [(x, D, Zb - .52), (x, D + .24, Zb - .48), (x, D + .24, Zb + .18), (x, D, Zb + .22)], .012, 8)
    for z, k in ((-.62, -1), (.62, 1)):
        bar(N, "RedLeg", (X + s * .25, D - .09, Zb + z), (X + s * .25, Y + .13, Zb + z), .017, 10); bar(N, "Alu", (X + s * .25, Y + .16, Zb + z), (X + s * .25, D - .09, Zb + z * .35), .009, 6); bx(N, "Iron", X + s * .25 - .025, X + s * .25 + .025, Y + .07, Y + .15, Zb + z - .02, Zb + z + .02, .006); disc(N, "Rubber", (X + s * .25 - .018, Y + .065, Zb + z), [(0, .035), (.004, .062), (.032, .062), (.036, .035)], (1, 0, 0), 20); disc(N, "Alu", (X + s * .25 - .020, Y + .065, Zb + z), [(0, 0), (0, .036), (.040, .036), (.040, 0)], (1, 0, 0), 16)
for z in (-.62, .62): bar(N, "Alu", (X - .25, Y + .20, Zb + z), (X + .25, Y + .20, Zb + z), .010, 8)
pipe(N, "Chrome", [(X - .22, D, Zb - .92), (X - .22, D + .16, Zb - .95), (X + .22, D + .16, Zb - .95), (X + .22, D, Zb - .92)], .012, 8); [bar(N, "RedLeg", (X + s * .16, D - .05, Zb - .93), (X + s * .16, D - .12, Zb - 1.0), .010, 8) for s in (1, -1)]
# frame below
steel_wheels(C, .83 / K, .235 / K, arch / K); pair("Body", "Plastic", .40, .48, .36, .50, -2.8, 2.5, .01); [bar("Body", "Plastic", (-.75, RAD, z), (.75, RAD, z), .045) for z in (ZF, ZR)]; disc("Body", "Plastic", (0, RAD, ZR), [(-.13, 0), (-.12, .09), (-.05, .15), (.05, .15), (.12, .09), (.13, 0)], (0, 0, 1), 18); bx("Body", "Plastic", -.75, .75, .34, .50, .62, 1.38, .02); bx("Body", "Plastic", -.75, .75, .34, .50, -1.35, .55, .02)
p2 = (*S(.98, 1.0), .42 / K); C.save(sys.argv[1], dict(kind="car", seat=seat, passengers=[p2, tuple(P(.70, Y + .42, -1.36)), tuple(P(.70, Y + .42, -1.95))], grips=grips, lights=[(*S(2.80, .925), s * .78 / K) for s in (1, -1)], use=dict(on="Nyalakan sirene", off="Matikan sirene")))
