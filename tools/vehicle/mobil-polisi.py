"""A police patrol sedan with a lamp bar, a push bar, radios on the dashboard and gear in the boot. mobil-polisi.py out.glb"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Point, Polygon
from car import Car, Skin, number_plate, sym
from darurat import F_, GROUND, K, MID, P, Rescue, S, chevron, font, frect, fv, phone, sides, srect, sv
from livery import bands, fit, paint, soft, steel_wheels, stick, words
from shape import box, curve, cut, mapped, plate, poly, rim

A = np.array; F = lambda p: p[:, [2, 1]]; WHITE = (246, 246, 244)
hull = [(2.20, .20), (2.27, .30), (2.285, .46), (2.25, .62), (2.14, .735), (1.98, .80), (1.65, .875), (1.12, .965), (1.04, .99), (.62, 1.175), (.30, 1.315), (.02, 1.405), (-.28, 1.44), (-.60, 1.435), (-.95, 1.385), (-1.30, 1.285), (-1.72, 1.12), (-1.84, 1.09), (-2.18, 1.085), (-2.26, 1.06), (-2.265, .92), (-2.32, .62), (-2.33, .42), (-2.28, .27), (-1.7, .235), (0, .20)]
wide = [(.18, .83), (.35, .875), (.55, .89), (.75, .885), (.90, .865), (.99, .83), (1.10, .765), (1.25, .675), (1.36, .605), (1.45, .54)]
ZF, ZR, RAD = 1.374, -1.374, .322; FW, RW = S(ZF, RAD), S(ZR, RAD); arch = .372
ring = lambda c, r: LineString([(c[0] + r / K * np.cos(a), c[1] + r / K * np.sin(a)) for a in np.linspace(np.pi, 2 * np.pi, 30)])
sk = Skin(curve(sv(hull), 8, (0, 24, 25)), [(*S(z, y), (w - d) / K) for z, d in ((2.2, .035), (1.4, .005), (0, 0), (-1.5, .005), (-2.3, .045)) for y, w in wide], (175, 62, .89 / K, 2.7), (13, 250), lambda p: np.interp((GROUND - p[:, 1]) * K, [.25, .5, .9, 1.1, 1.45], [26, 34, 38, 34, 32]), cell=19,
          folds=[(LineString(sv([(z, .845 + .028 * (1.9 - z) / 4) for z in np.linspace(1.75, -2.15, 40)])), 7, 40), (LineString(sv([(z, .40) for z in np.linspace(.85, -.85, 20)])), -7, 34), (ring(FW, arch + .03), 7, 30), (ring(RW, arch + .03), 7, 30)])
C = Car(K, MID, GROUND, (.018, .055, .215), sk, (FW, RW), RAD / K, seat=(.045, .047, .052), light=(.17, .175, .18), trim=(.06, .062, .068)); B, add, M = C.B, C.B.add, C.B.material
T = Rescue(C); bx, bar, disc, pic, pair, wall, pipe = T.bx, T.bar, T.disc, T.pic, T.pair, T.wall, T.pipe
M("Putih", (.80, .81, .81), .30, .05, coat=1); M("Stripe", (.58, .022, .018), .32, coat=.9); M("Orange", (.86, .20, .03), .5); M("Kotak", (.55, .03, .02), .45); M("Kuning", (.88, .66, .04), .5); M("Carpet", (.05, .052, .056), .95)

rest = C.rest; Ar = lambda c, r=arch: Point(c).buffer(r / K, 32).union(Polygon([(c[0] - r / K, c[1]), (c[0] + r / K, c[1]), (c[0] + r / K, c[1] + 400), (c[0] - r / K, c[1] + 400)]))
big = lambda g: max(getattr(g, "geoms", [g]), key=lambda x: x.area)
fdoor = big(soft(sv([(.93, .98), (.76, 1.02), (.27, 1.235), (-.02, 1.330), (-.235, 1.35), (-.235, .26), (.90, .26), (.94, .5)]), .025 / K).difference(Ar(FW, arch + .03)))
rdoor = big(soft(sv([(-.245, 1.35), (-.62, 1.34), (-.92, 1.28), (-1.16, 1.15), (-1.19, .98), (-1.12, .78), (-.97, .58), (-.95, .26), (-.245, .26)]), .025 / K).difference(Ar(RW, arch + .03)))
zf, gf = [(.78, .965), (.75, .99), (.27, 1.207), (-.02, 1.302), (-.215, 1.322), (-.215, .965)], [(.66, .995), (.26, 1.175), (-.02, 1.276), (-.165, 1.288), (-.165, .995)]
zr, gr = [(-.265, 1.322), (-.62, 1.313), (-.90, 1.255), (-1.12, 1.135), (-1.13, .97), (-.265, .965)], [(-.30, 1.288), (-.61, 1.280), (-.88, 1.225), (-1.075, 1.12), (-1.075, 1.0), (-.30, .995)]


def grip(n, d, s, z, y):
    a, d = cut(d, srect(z - .085, z + .085, y - .034, y + .034, .03), "side", s); add(n, "Black", C.bowl(a, S(z, y), .07 / K, 10)); b = S(z, y); w = sk.side(A([b]))[0]; add(n, "Paint", box((*b, s * (w + 3)), (62, 10, 9), 4)); return d


for s, e in sides:
    for n, o, z, g, hinge, h in (("DoorF" + e, fdoor, zf, gf, (.90, .62), (-.12, .875)), ("DoorR" + e, rdoor, zr, gr, (-.25, .62), (-.98, .885))):
        h_ = S(*hinge); B.node(n, (*h_, s * (sk.side(A([h_]))[0] - 14)), "Body", extras=dict(openAngle=round(-s * 1.1, 2)))
        whole, rest = cut(rest, o, "side", s); d, joint = cut(whole, o.buffer(-2.2), "side", s); add("Body", "Dark", joint.grow(-4)); d = C.window(n, d, soft(sv(z), .02 / K), soft(sv(g), .02 / K), s); d = grip(n, d, s, *h); C.sheet(n, d, lining="Trim", deep=18)
        x = s * .80; bx(n, "Plastic", *sorted((s * .765, s * .83)), .60, .66, hinge[0] - .70, hinge[0] - .14, .02); bx(n, "Steel", *sorted((s * .795, s * .815)), .74, .765, hinge[0] - .24, hinge[0] - .14, .006)
    rest = C.window("Body", rest, soft(sv([(-1.22, 1.13), (-1.27, 1.13), (-1.50, 1.03), (-1.50, 1.00), (-1.22, .98)]), .012 / K), soft(sv([(-1.25, 1.10), (-1.28, 1.10), (-1.44, 1.025), (-1.25, 1.005)]), .01 / K), s)
    for c in (FW, RW):
        a = Ar(c); _, rest = cut(rest, a, "side", s); x0, _, x1, _ = a.bounds; _, rest = cut(rest, Polygon([(x0, s * 150), (x1, s * 150), (x1, s * 520), (x0, s * 520)]), "top", 1, .8)
C.rest = rest

# --- lamps ------------------------------------------------------------------------------------------------------------------------------
n_ = lambda q: [(a / K, GROUND - b / K) for a, b in q]; fore = lambda p: p[:, 0] < S(1.55, 0)[0]; aft = lambda p: (p[:, 0] > S(-1.70, 0)[0]) & (p[:, 1] < S(0, .48)[1])
o = curve(n_([(.52, .625), (.60, .675), (.85, .715), (1.10, .765), (1.36, .815), (1.31, .73), (1.12, .645), (.85, .60)]), 6, (0, 4)); a = C.lamp(o, C.nose, fore); add("Body", "Lens", a); add("Body", "Housing", a.grow(-20))
for x, r, m_ in ((.74, .034, "Lamp"), (.92, .044, "Lamp"), (1.12, .034, "Amber")):
    c = Point(x / K, GROUND - (.655 if x < .8 else .672 if x < 1 else .72) / K); q, _ = cut(a, c.buffer(r * 1.25 / K), C.nose, fore); add("Body", "Chrome", q.grow(-14)); q, _ = cut(a, c.buffer(r / K), C.nose, fore); add("Body", m_, q.grow(-10))
lid = lambda p: np.stack([p[:, 2], (p[:, 0] - S(-1.80, 0)[0]) + (p[:, 1] - S(0, 1.10)[1])], 1); gate = soft([(a / K, b / K) for a, b in ((-.60, .012), (.60, .012), (.62, .30), (.585, .93), (-.585, .93), (-.62, .30))], .04 / K)
o = curve(n_([(.27, .845), (.55, .895), (.90, .915), (1.24, .935), (1.20, .83), (1.0, .765), (.60, .755), (.30, .765)]), 6, (0, 3)); a = C.lamp(o, C.tail, aft)
for k in B.parts[("Body", "Black")][-2:]: x, y = cut(k, gate, lid); B.parts[("Body", "Black")].remove(k); add("Tailgate", "Black", x); add("Body", "Black", y)
for m, n in zip(cut(a, gate, lid, aft), ("Tailgate", "Body")):
    w, m = cut(m, Polygon(n_([(.30, .80), (1.02, .80), (1.02, .84), (.30, .84)])), C.tail); add(n, "Red", m.grow(4), rim(m.grow(4), 16)); add(n, "Putih", w.grow(3))
rest = C.rest

# --- front --------------------------------------------------------------------------------------------------------------------------------
grille = soft(sym(fv([(0, .715), (.33, .705), (.42, .665), (.36, .565), (0, .55)])), .02 / K); a, rest = cut(rest, grille, F, fore); add("Body", "Dark", a.grow(-24)); add("Body", "Black", rim(a, 26)); C.strip("Body", "Chrome", "front", [*grille.exterior.coords], 4.5, 0, .8)
for y in (.59, .625, .66, .69): C.strip("Body", "Black", "front", fv([(-.37, y), (0, y - .006), (.37, y)]), 5, -8, .8)
u = sk.front(A([F_(0, .64)]))[0]; add("Body", "Chrome", plate(Point(F_(0, .64)).buffer(.045 / K, 24).difference(Point(F_(0, .64)).buffer(.034 / K, 24)), u - 12, u - 2, "front")); add("Body", "Chrome", plate(Polygon(fv([(0, .672), (.012, .642), (0, .608), (-.012, .642)])), u - 11, u - 4, "front"))
low = soft(sym(fv([(0, .44), (.44, .44), (.50, .36), (.42, .30), (0, .285)])), .02 / K); a, rest = cut(rest, low, F, fore); add("Body", "Black", a.grow(-18), rim(a, 20))
for y in (.32, .36, .40): C.strip("Body", "Plastic", "front", fv([(-.44, y), (.44, y)]), 4, -8)
for s in (1, -1):
    o = soft([(s * a, b) for a, b in fv([(.56, .42), (.79, .455), (.80, .35), (.60, .32)])], .015 / K); a, rest = cut(rest, o, F, fore); add("Body", "Black", a.grow(-12), rim(a, 14)); u = (MID - sk.front(A([F_(s * .68, .385)]))[0]) * K; disc("Body", "Lamp", (s * .68, .385, u - .02), [(0, .036), (.012, .032), (.018, 0)], (0, 0, 1), 20); disc("Body", "Chrome", (s * .68, .385, u - .025), [(0, .044), (.014, .044), (.014, .037)], (0, 0, 1), 20)
rest = C.pane("Body", rest, soft(sym(fv([(0, 1.375), (.41, 1.365), (.49, 1.33), (.655, 1.055), (.62, 1.02), (0, 1.005)])), .02 / K), F, lambda p: (p[:, 0] > S(1.12, 0)[0]) & (p[:, 0] < S(-.2, 0)[0]), 11)
rest = C.pane("Body", rest, soft(sym(fv([(0, 1.355), (.42, 1.345), (.51, 1.31), (.655, 1.16), (.62, 1.135), (0, 1.13)])), .02 / K), F, lambda p: (p[:, 0] > S(-.75, 0)[0]) & (p[:, 0] < S(-1.78, 0)[0]), 11)
for a, b, c in ((.56, .04, -.34), (-.05, -.42, -.62)): C.strip("Body", "Black", "front", fv([(a, 1.02), (b, 1.075), (c, 1.085)]), [6, 5, 3], 7)
rest = C.seams(rest, "Body", lambda p: p[:, [0, 2]], lambda p: (p[:, 1] < S(0, .74)[1]) & (p[:, 0] < S(1.0, 0)[0]), *[[S(z, 0)[:1] + (s * x / K,) for z, x in ((1.10, .74), (1.6, .73), (1.95, .60), (2.08, .40), (2.10, .02))] for s in (1, -1)])
rest = C.seams(rest, "Body", "side", 1, sv([(1.90, .585), (1.75, .60)]), sv([(-1.75, .60), (-1.95, .62)])); rest = C.seams(rest, "Body", "side", -1, sv([(1.90, .585), (1.75, .60)]), sv([(-1.75, .60), (-1.95, .62)]))

# --- boot lid ------------------------------------------------------------------------------------------------------------------------------
B.node("Tailgate", (*S(-1.80, 1.10), 0), "Body", extras=dict(openAngle=1.15)); whole, rest = cut(rest, gate, lid, aft); g, joint = cut(whole, gate.buffer(-2.4), lid, aft); add("Body", "Dark", joint.grow(-5)); C.sheet("Tailgate", g, lining="Trim", deep=16); C.sheet("Body", rest, lining="Light", deep=16)
z = lambda y: (MID - sk.back(A([F_(0, y)]))[0]) * K; bx("Tailgate", "Black", -.27, .27, .72, .845, z(.78) - .010, z(.78) + .02, .006); M("PlatB", image=number_plate("00 110 POL"), rough=.5); pic("Tailgate", "PlatB", -.25, .25, .73, .835, z(.78) - .0115, back=True); bx("Tailgate", "Chrome", -.24, .24, .865, .885, z(.875) - .014, z(.875) + .01, .005)
bx("Tailgate", "Red", -.12, .12, 1.092, 1.108, -2.20, -2.165, .004); bx("Body", "Black", -.46, .46, .265, .35, -2.312, -2.18, .03)
for s in (1, -1): disc("Body", "Steel", (s * .55, .245, -2.10), [(0, .034), (-.16, .034), (-.16, .028), (-.02, .028), (-.02, 0)], (0, 0, 1), 18); bx("Body", "Red", s * .72 - .06, s * .72 + .06, .40, .435, -2.262, -2.20, .008)

# --- colours -------------------------------------------------------------------------------------------------------------------------------
def white(p):
    """Roof and pillars, both bumpers."""
    y, z = (GROUND - p[:, 1]) * K, (MID - p[:, 0]) * K; roof = np.minimum.reduce([y - .972 - (1.1 - z) * .040, 1.13 - z, z + 1.79]); front = np.minimum(z - 1.40, .60 - y + np.clip(z - 1.75, 0, .5) * .2); back = np.minimum(-1.40 - z, .60 - y + np.clip(-1.62 - z, 0, .4) * .30)
    return np.maximum.reduce([roof, front, back])


bands(B, "Paint", ("Putih", white))
paint(B, "Paint", "Stripe", Polygon(sv([(.58, .975), (.455, .975), (.70, .60), (.49, .20), (.625, .20), (.83, .60)]))); paint(B, "Paint", "Putih", Polygon(sv([(.76, .975), (.58, .975), (.83, .60), (.625, .20), (.78, .20), (1.0, .60)])))
paint(B, "Paint", "Stripe", Polygon(sv([(-1.04, .975), (-.905, .975), (-.67, .60), (-.88, .20), (-1.02, .20), (-.81, .60)]))); paint(B, "Paint", "Putih", Polygon(sv([(-1.04, .975), (-1.36, .985), (-1.19, .84), (-1.09, .70), (-1.02, .45), (-1.03, .20), (-.81, .60)])))


def badge(n=420):
    """Our own badge: a gold shield with a star over a road."""
    im = Image.new("RGBA", (n, n), (200, 160, 60, 0)); d = ImageDraw.Draw(im); c = n / 2; G, D = (222, 180, 74, 255), (24, 40, 84, 255)
    o = lambda k: [(c + x * k, c + y * k) for x, y in curve([(-120, -150), (-60, -160), (0, -190), (60, -160), (120, -150), (128, 0), (86, 108), (0, 176), (-86, 108), (-128, 0)], 5, (0, 2, 4, 7))]
    d.polygon(o(1.0), fill=G); d.polygon(o(.90), fill=D); d.polygon(o(.84), outline=G, width=5); d.polygon([(c - 62, c + 104), (c - 16, c - 6), (c + 16, c - 6), (c + 62, c + 104), (c, c + 140)], fill=G); [d.polygon([(c - w, y), (c + w, y), (c + w * 1.3, y + h), (c - w * 1.3, y + h)], fill=D) for y, h, w in ((c + 8, 16, 3), (c + 36, 24, 4.5), (c + 76, 32, 6.5))]
    a = np.radians(np.arange(10) * 36 - 90); r = np.where(np.arange(10) % 2, 26, 66); d.polygon([(c + q * np.cos(t), c - 78 + q * np.sin(t)) for q, t in zip(r, a)], fill=G); return im


t1, t2, t3 = (words(a, WHITE, b, stretch=k) for a, b, k in (("POLISI", 130, 1.08), ("PATROLI JALAN RAYA", 80, 1), ("PATROLI", 100, 1.05))); ph = phone("110", WHITE)
for n, im in (("Polisi", t1), ("Patroli", t2), ("PatroliB", t3), ("Telepon", ph), ("Lencana", badge())): M(n, image=im, rough=.4)
for s, e in sides:
    f = s < 0; side = lambda n, m, im, z, y, h, l=1.8: stick(C, n, m, fit(im, S(z, y), h / K, f), "side", s, l)
    w, h = t1.width / t1.height * .20, .20; zc = -.255                 # the word runs over both doors
    for n, a, b in (("DoorF" + e, -.229, 1), ("DoorR" + e, -1.2, -.251)):
        q, _ = cut(sk.mesh, srect(max(a, zc - w / 2), min(b, zc + w / 2), .58, .78, .001), "side", s); add(n, "Polisi", mapped(q.grow(1.8), "side", (*S(zc + s * w / 2, .78), *S(zc - s * w / 2, .58))))
        w2 = t2.width / t2.height * .068; q, _ = cut(sk.mesh, srect(max(a, zc - w2 / 2), min(b, zc + w2 / 2), .47, .538, .001), "side", s); add(n, "Patroli", mapped(q.grow(1.8), "side", (*S(zc + s * w2 / 2, .538), *S(zc - s * w2 / 2, .47))))
    side("DoorF" + e, "Lencana", badge(64), .33, .645, .30, 2.2); side("Body", "PatroliB", t3, -1.62, .945, .072); side("Body", "Telepon", ph, -1.80, .845, .10)
top = lambda n, m, im, z0, z1, x: stick(C, n, m, (S(z1, 0)[0], -x / K, S(z0, 0)[0], x / K), "top", -1, 2.2)
M("PolisiT", image=t1.transpose(Image.Transpose.ROTATE_270), rough=.4); top("Body", "PolisiT", None, 1.20, 1.52, .44)
im = Image.new("RGBA", (900, 300), (178, 22, 18, 0)); d = ImageDraw.Draw(im); [d.polygon([(450 + s * (60 + k * 95), 0), (450 + s * (112 + k * 95), 0), (450 + s * (172 + k * 95), 300), (450 + s * (120 + k * 95), 300)], fill=(178, 22, 18, 255)) for s in (1, -1) for k in range(4)]
M("Garis", image=im.transpose(Image.Transpose.ROTATE_270), rough=.4); top("Body", "Garis", None, 1.60, 1.90, .60)
im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM); M("GarisB", image=im, rough=.4)
for n, y0, y1, x in (("Tailgate", .93, 1.045, .50), ("Body", .44, .54, .62)): q, _ = cut(sk.mesh, frect(-x, x, y0, y1, .001), F, lambda p: p[:, 0] > S(-1.70, 0)[0]); add(n, "GarisB", mapped(q.grow(2), "front", (*F_(x, y1), *F_(-x, y0))))

# --- outside gear ------------------------------------------------------------------------------------------------------------------------------
T.lightbar("Body", 1.475, -.22, .60, "StrobeBiru", "StrobeBiru", .12, .05); pipe("Body", "Plastic", [(0, 1.42, -.92), (0, 1.80, -1.12)], .0035, 6); disc("Body", "Plastic", (0, 1.385, -.92), [(0, .024), (.03, .014), (.03, 0)], (0, 1, 0), 12)
for s in (1, -1):                                                    # push bar and spot lamps
    pipe("Body", "Plastic", [(s * .34, .24, 2.24), (s * .34, .30, 2.40), (s * .35, .66, 2.40), (s * .35, .76, 2.34), (s * .35, .80, 2.18)], .036, 12, True); bx("Body", "Plastic", *sorted((s * .30, s * .39)), .34, .60, 2.385, 2.445, .02)
    a = A([s * .71, 1.05, .93]); bar("Body", "Chrome", a, a + [s * .05, .055, .04], .010); q = a + [s * .055, .10, .03]; disc("Body", "Chrome", q, [(-.05, 0), (-.045, .03), (0, .055), (.03, .058), (.03, .050)], (0, 0, 1), 24); disc("Body", "Lamp", q, [(.022, .050), (.032, .03), (.036, 0)], (0, 0, 1), 24)
for y, r in ((.70, .024), (.53, .024), (.36, .024)): bar("Body", "Plastic", (-.35, y, 2.40), (.35, y, 2.40), r, 12)
bx("Body", "Plastic", -.27, .27, .395, .505, 2.40, 2.42, .006); pic("Body", "PlatB", -.25, .25, .40, .50, 2.4215)
for x in (.29, -.29): bx("Body", "Plastic", x - .055, x + .055, .56, .64, 2.40, 2.425, .008); bx("Body", "StrobeBiru", x - .045, x + .045, .57, .63, 2.42, 2.436, .008)
C.mirrors(fv([(.925, .985), (.92, 1.045), (.97, 1.10), (1.06, 1.105), (1.10, 1.06), (1.085, .995), (1.02, .97)]), S(.74, 0)[0], [(*S(.70, .985), .84 / K), (*S(.69, 1.0), .90 / K), (*S(.69, 1.02), .97 / K)], mat="Putih")
steel_wheels(C, .775 / K, .215 / K, arch / K); bx("Body", "Dark", -.70, .70, .20, .28, -.95, .95, .01); bx("Body", "Dark", -.40, .40, .26, .60, 1.05, 1.95, .02); [bar("Body", "Dark", (-.7, RAD, z), (.7, RAD, z), .035) for z in (ZF, ZR)]

# --- inside --------------------------------------------------------------------------------------------------------------------------------------
sy = .50; seat = (*S(-.02, sy), -.375 / K); bx("Body", "Carpet", -.74, .74, .27, .30, -1.05, 1.0, .005); bx("Body", "Trim", -.72, .72, .28, .80, .98, 1.0, .005); grips = C.cockpit(seat[0] - 959, seat[1] - 594, "Trim", .72 / K, .62, .375 / K)
for x in (.375, -.375): C.seat(seat[0], seat[1], x / K, 100, .30, 215, both=False)
C.seat(S(-.92, 0)[0], S(0, sy)[1], 0, .66 / K, .34, 205, both=False, head=False); bx("Body", "Trim", -.70, .70, .92, .95, -1.62, -1.10, .01); bx("Body", "Trim", -.68, .68, .34, .93, -1.20, -1.165, .005)
bx("Body", "Trim", -.095, .095, .28, .52, -.30, .62, .03); bx("Body", "Plastic", -.09, .09, .50, .62, -.30, .02, .03); bar("Body", "Plastic", (0, .50, .32), (0, .64, .30), .010); disc("Body", "Black", (0, .63, .30), [(0, .015), (.02, .026), (.05, .024), (.06, 0)], (0, 1, 0), 14)
bar("Body", "Iron", (-.07, .50, .16), (-.07, .72, .14), .016, 10); disc("Body", "Iron", (-.07, .69, .143), [(0, .017), (.02, .026), (.06, .027), (.06, 0)], (0, 1, 0), 14)      # torch in its holder
im = Image.new("RGB", (384, 200), (22, 24, 27)); d = ImageDraw.Draw(im); d.rounded_rectangle((70, 26, 300, 104), 8, fill=(222, 178, 60)); d.text((185, 66), "KANAL 1", (40, 30, 10), font(40), anchor="mm"); [d.ellipse((x - 18, 134, x + 18, 170), fill=(70, 74, 80)) for x in (60, 120, 180, 240)]; d.ellipse((312, 110, 366, 164), fill=(90, 94, 100)); M("RadioP", image=im, rough=.35)
im = Image.new("RGB", (384, 160), (24, 26, 30)); d = ImageDraw.Draw(im); d.rounded_rectangle((20, 18, 250, 70), 6, fill=(30, 90, 130)); d.text((135, 44), "SIRENE SIAP", (190, 230, 250), font(28), anchor="mm"); [d.rounded_rectangle((20 + k * 58, 92, 66 + k * 58, 134), 6, fill=c) for k, c in enumerate(((190, 40, 30), (40, 80, 180), (200, 150, 40), (80, 84, 90), (80, 84, 90), (80, 84, 90)))]; M("SireneP", image=im, rough=.35)
im = Image.new("RGB", (480, 320), (20, 50, 96)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 480, 52), fill=(12, 30, 62)); d.text((240, 27), "DATA PATROLI", (235, 240, 246), font(30), anchor="mm"); [d.line(q, fill=(120, 160, 205), width=9) for q in (((0, 210), (480, 120)), ((150, 52), (210, 320)), ((330, 52), (380, 320)))]; d.ellipse((186, 150, 222, 186), fill=(240, 70, 50)); M("Peta", image=im, rough=.25, glow=(.0, .0, .0))
zd = .55; yd = .945
for x0, x1, y0, y1, m in ((.18, .40, yd, yd + .085, "RadioP"), (.17, .41, yd - .125, yd - .035, "SireneP")): bx("Body", "Plastic", x0, x1, y0, y1, zd - .02, zd + .16, .008); pic("Body", m, x0 + .008, x1 - .008, y0 + .006, y1 - .006, zd - .0215, back=True)
bx("Body", "Plastic", .44, .48, yd - .13, yd - .02, zd - .06, zd - .01, .014); pipe("Body", "Plastic", [(.46, yd - .13, zd - .03), (.44, yd - .24, zd - .06), (.34, yd - .22, zd - .03), (.30, yd - .13, zd)], .005, 6, True)
bar("Body", "Plastic", (-.02, yd - .03, zd), (-.04, yd + .05, zd - .04), .012); bx("Body", "Plastic", -.165, .085, yd + .02, yd + .19, zd - .065, zd - .04, .008); pic("Body", "Peta", -.155, .075, yd + .03, yd + .18, zd - .0665, back=True)
bx("Body", "Plastic", -.03, .03, 1.255, 1.30, .36, .41, .006); disc("Body", "Black", (0, 1.278, .41), [(0, .017), (.018, .017), (.018, 0)], (0, 0, 1), 14); bar("Body", "Plastic", (0, 1.30, .385), (0, 1.335, .33), .007); bx("Body", "Mirror", -.10, .10, 1.225, 1.275, .285, .292, .004); bx("Body", "Black", -.105, .105, 1.22, 1.28, .292, .31, .008)

# --- the boot and what is in it ----------------------------------------------------------------------------------------------------------------------
Y = .47; bx("Body", "Carpet", -.62, .62, Y - .02, Y, -2.20, -1.20, .004); [bx("Body", "Trim", *sorted((s * .60, s * .62)), Y, .94, -2.16, -1.20, .003) for s in (1, -1)]; bx("Body", "Trim", -.60, .60, Y, .60, -2.22, -2.18, .004)
def cone(x, z, h=.36):
    bx("Body", "Orange", x - .12, x + .12, Y, Y + .022, z - .12, z + .12, .012); disc("Body", "Orange", (x, Y + .02, z), [(0, .088), (h * .32, .062)], (0, 1, 0), 22); disc("Body", "Putih", (x, Y + .02, z), [(h * .32, .063), (h * .52, .046)], (0, 1, 0), 22); disc("Body", "Orange", (x, Y + .02, z), [(h * .52, .045), (h * .66, .034)], (0, 1, 0), 22); disc("Body", "Putih", (x, Y + .02, z), [(h * .66, .035), (h * .80, .024)], (0, 1, 0), 22); disc("Body", "Orange", (x, Y + .02, z), [(h * .80, .023), (h, .014), (h, 0)], (0, 1, 0), 22)
cone(.45, -1.80); cone(.33, -2.02)
bx("Body", "Kotak", .02, .28, Y, Y + .13, -1.80, -1.48, .015); bx("Body", "Plastic", .015, .285, Y + .085, Y + .095, -1.805, -1.475, .003); bar("Body", "Plastic", (.10, Y + .145, -1.64), (.20, Y + .145, -1.64), .009)
bx("Body", "Kotak", -.34, -.06, Y, Y + .12, -1.96, -1.74, .015); [bx("Body", "Putih", *q, .001) for q in ((-.26, -.14, Y + .1195, Y + .122, -1.87, -1.83), (-.22, -.18, Y + .1195, Y + .122, -1.91, -1.79))]
disc("Body", "Kuning", (-.18, Y, -1.52), [(0, .045), (0, .10), (.055, .10), (.055, .045), (0, .045)], (0, 1, 0), 28); disc("Body", "Iron", (-.18, Y + .010, -1.52), [(0, .1005), (.012, .1008), (.012, .1005)], (0, 1, 0), 28)
q = A([-.44, Y + .03, -1.86]); bx("Body", "Plastic", q[0] - .035, q[0] + .035, Y, Y + .055, q[2] - .11, q[2] + .11, .014); bx("Body", "Steel", q[0] - .025, q[0] + .025, Y + .054, Y + .058, q[2], q[2] + .07, .002); disc("Body", "Putih", (q[0], Y + .03, q[2] + .11), [(0, .012), (.04, .010), (.04, 0)], (0, 0, 1), 10)      # breath tester
bar("Body", "Plastic", (-.42, Y + .025, -2.08), (-.24, Y + .025, -2.08), .018, 12); bar("Body", "Red", (-.24, Y + .025, -2.08), (.10, Y + .025, -2.08), .020, 12)      # traffic baton
for s in (1, -1): pipe("Body", "Steel", [(s * .57, .95, -1.75), (s * .57, .70, -1.70)], .008, 6)

C.save(sys.argv[1], dict(kind="car", seat=seat, passengers=[(*S(-.02, sy), .375 / K), (*S(-.90, sy), .36 / K), (*S(-.90, sy), -.36 / K)], grips=grips, lights=[(*S(2.12, .67), s * .66 / K) for s in (1, -1)], use=dict(on="Nyalakan sirene", off="Matikan sirene")))
