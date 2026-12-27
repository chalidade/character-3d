"""Boarding house: two rows of six coloured rooms along a paved alley, with a water tower at its end. The first room on the left can be opened and lived in. .0215 m to a pixel of the row's view."""
import sys
from bagian import *

H = Shop(); M, box = H.M, H.box
U, N, XW, PD, HD = 3.08, 6, 3.05, 1.12, 4.05; ROW = U * N; ZB = -ROW - 4.6                # width of a room, rooms, wall to the middle, porch and house depth, the wall at the end
G, F0 = .03, .32; EAVE, OUT, BACK = 3.22, 1.32, .75; PITCH = .44; XR = XW + HD / 2; ridge = EAVE + .10 + PITCH * (HD / 2 + OUT)


def paving(n=768, c=12):
    """Grey blocks laid in a herringbone."""
    y, x = np.mgrid[:n, :n] * c / n; i, j = np.floor(x).astype(int), np.floor(y).astype(int); m = (i - j) % 4; flat = m < 2
    u = np.where(flat, x - i + m, x - i); v = np.where(flat, y - j, y - j + (m == 2)); w, h = np.where(flat, 2, 1), np.where(flat, 1, 2); bi, bj = np.where(flat, i - m, i) % c, np.where(flat, j, j - (m == 2)) % c
    e = np.minimum(np.minimum(u, w - u), np.minimum(v, h - v)); each = np.random.default_rng(2).normal(0, .06, (c, c))[bj, bi]
    return image((136, 137, 138), each - .42 * np.exp(-(e / .06) ** 2) + noise(n, (30, .05), (1.2, .05), seed=4))


old = stained((250, 250, 250), 8, 768, (120, 108, 92), .3)
for k, c in dict(Pink=(.86, .27, .40), Orange=(.95, .47, .20), Ungu=(.62, .48, .86), Hijau=(.40, .72, .36), Toska=(.17, .64, .66), Biru=(.22, .54, .82), Kuning=(.90, .70, .25)).items():
    M(k, c, .88, image=old)
M("White", image=stained((242, 239, 230), 4, 768, amount=.35), rough=.92); M("Foot", image=stained((146, 147, 148), 6, amount=.8), rough=.95); M("Paving", image=paving(), rough=.93); M("Yard", image=stained((158, 157, 152), 11, amount=.8), rough=.95); M("Grey", image=stained((150, 153, 158), 12, amount=.7), rough=.93)
M("Tile", image=tiles((214, 214, 208), 512, 4, 4, line=.62, joint=.007), rough=.45); M("Board", (.82, .82, .80), .7); M("Soffit", (.74, .74, .72), .85); M("Zinc", image=image((134, 142, 150), noise(256, (30, .018), (1, .03))), rough=.5, metal=.35, double=True)
M("Door", image=wood((132, 78, 42)), rough=.6); M("Frame", (.14, .062, .030), .6); M("Trim", (.14, .062, .030), .6); M("Glass", (.045, .06, .075), .07, .1, coat=1); M("Dark", (.025, .022, .02), .8); M("Metal", (.50, .51, .52), .35, .8); M("Steel", (.27, .29, .31), .55, .5); M("Cable", (.10, .10, .11), .6); M("Meter", (.62, .64, .66), .45)
M("Tank", (.74, .17, .045), .45); M("Pipe", (.58, .60, .62), .5); M("Galon", (.12, .34, .52), .15, coat=.8, alpha=.8); M("Paper", (.86, .86, .82), .9); M("Sprei", image=stained((86, 122, 158), 3, 256, amount=.2), rough=.95); M("Bantal", (.84, .82, .76), .9); M("Plastic", (.18, .42, .52), .4)
H.lamp("Bulb", (.90, .74, .42), (1, .68, .30), 1.6); H.lamp("Lamp", (.93, .93, .88), (1, .93, .80), 1.8); H.lamp("LitGlass", (.045, .06, .075), (1, .68, .36), .3, .08)
wave = [(t, .022 * np.sin(2 * np.pi * t)) for t in np.linspace(0, 1, 7)]
walls = dict(l=("Pink", "Orange", "Hijau", "Ungu", "Toska", "Orange"), r=("Orange", "Ungu", "Pink", "Biru", "Toska", "Kuning")); low = dict(l=("Hijau", "Pink", "Kuning", "Hijau", "Ungu", "Kuning", "Biru"), r=("Ungu", "Kuning", "Ungu", "Pink", "Biru", "Kuning", "Hijau"))
DOOR, WIN = (.30, 0, 1.18, 2.10), (1.85, .72, 2.49, 2.10); VENT = [(x, 2.26, x + .15, 2.56) for x in (.33, .62, .91, 1.78, 2.07, 2.36)]


def row(side):
    s = -1 if side == "l" else 1; a = B if s < 0 else F; n = np.array([-s, 0, 0.]); near = lambda i: i if s < 0 else N - 1 - i
    o = np.array([s * XW, F0, 0 if s < 0 else -ROW]); at = lambda x, y, z=0: o + np.array(a) * x + UP * np.array(y) + n * z; bar = lambda m, *q: H.bar(m, o, a, *q)
    for i in range(N):
        k = near(i); c = walls[side][k]; u = i * U; p = at(u, 0); mine = side == "l" and k == 0; h = EAVE - F0
        H.wall(c, p, a, U, h, [DOOR, WIN, *VENT], .12, 2.6, c); H.window(p, a, *WIN, 1, 0, "Frame", .09, .05)
        if k in (1, 2, 4) and not mine:
            H.sheet("LitGlass", rect(*WIN), at(u, 0, -.078), a, UP)
        t = .07                                                     # dark wooden surrounds
        for q in ((WIN[0] - t, WIN[2] + t, WIN[1] - t, WIN[1]), (WIN[0] - t, WIN[2] + t, WIN[3], WIN[3] + t), (WIN[0] - t, WIN[0], WIN[1], WIN[3]), (WIN[2], WIN[2] + t, WIN[1], WIN[3]), (DOOR[0] - t, DOOR[0], 0, DOOR[3] + t), (DOOR[2], DOOR[2] + t, 0, DOOR[3] + t), (DOOR[0], DOOR[2], DOOR[3], DOOR[3] + t)):
            H.bar("Frame", p, a, *q, 0, .035)
        for q in VENT:
            if not mine:
                H.sheet("Dark", rect(*q), at(u, 0, -.115), a, UP)
        H.door(p, a, *DOOR, node="Door" if mine else None, angle=1.45, panels=3)
        if not mine:
            H.sheet("Dark", rect(*DOOR), at(u, 0, -.125), a, UP)
        e = at(u + 1.50, 1.83, .07); H.turned("Bulb", e - UP * np.array(.10), UP, [(0, 0), (.01, .035), (.06, .062), (.12, .055), (.17, .03)], 14); H.turned("Steel", e + UP * np.array(.07), UP, [(0, .04), (.03, .045), (.05, 0)], 12); H.rod("Steel", e + UP * np.array(.10), at(u + 1.50, 1.93, 0), .012, 6)
        H.bar("Meter", p, a, 2.66, 2.84, 1.70, 1.95, 0, .10); H.bar("Dark", p, a, 2.69, 2.81, 1.84, 1.92, .10, .104); H.bent("Cable", [at(u + 2.75, 1.70, .03), at(u + 2.77, 1.62, .03), at(u + 2.88, 1.64, .03), at(u + 2.88, 1.95, .02), at(u + 2.70, 2.35, .02), at(u + 2.68, h, .02)], .011, 5, step=.12)
        H.turned("Lamp", at(u + 1.50, h - .001, .55), (0, -1, 0), [(0, .075), (.05, .075), (.07, .06), (.07, 0)], 16);
        zc = float(at(u + (DOOR[0] + DOOR[2]) / 2 + .25, 0)[2]); xs = sorted((s * (XW - PD), s * (XW - PD - .36))); box("Foot", *xs, 0, .175, zc - .62, zc + .62, 3., skip="d"); H.floor(*xs, zc - .62, zc + .62, .175)
    for i in range(N + 1):                                          # low walls between the porches
        k = i if s < 0 else N - i; m = low[side][k]; zc = float(np.clip(o[2] + a[2] * i * U, -ROW + .07, -.07)); xs = sorted((s * XW, s * (XW - PD + .02))); box(m, *xs, F0, F0 + .80, zc - .07, zc + .07, 2.6, skip="d"); H.block(*xs, zc - .07, zc + .07, F0 + .80)
    xs = sorted((s * (XW - PD), s * XW)); box("Foot", *xs, 0, F0, -ROW - .12, .12, 3., skip="dt"); H.sheet("Tile", rect(0, 0, PD, ROW + .24), (xs[0], F0, .12), R, B, 1.6); H.floor(*xs, -ROW - .12, .12, F0); xo = sorted((s * XW, s * (XW + HD + .14))); box("Foot", *xo, 0, F0 - .06, -ROW - .14, .14, 3., skip="d")
    # gables, back, roof
    d = HD / 2; prof = Polygon([(0, 0), (HD, 0), (HD, ridge - PITCH * d - F0 - .10), (d, ridge - F0 - .10), (0, ridge - PITCH * d - F0 - .10)]); xl = min(s * XW, s * (XW + HD)); H.sheet("White", prof, (xl, F0 - .06, 0), R, UP, 5.); H.sheet("White", affinity.scale(prof, -1, 1, origin=(0, 0)), (xl + 0, F0 - .06, -ROW), L, UP, 5.)
    xb = s * (XW + HD); H.wall("White", (xb, F0 - .06, -ROW if s < 0 else 0) if s > 0 else (xb, F0 - .06, -ROW), B if s > 0 else F, ROW, ridge - PITCH * d - F0, [(U * i + 1.2, 2.0, U * i + 1.8, 2.45) for i in range(N)], .1, 5., "White")
    for i in range(N):
        H.window((xb, F0 - .06, 0 if s > 0 else -ROW), B if s > 0 else F, U * i + 1.2, 2.0, U * i + 1.8, 2.45, 2, 0, "Frame", .08, .04)
    xm = s * XR; g = .55; za, zb = g, -ROW - g; wd = zb - za
    for w, out in ((-s, OUT), (s, BACK)):                           # towards the alley, and away
        run = d + out; xe = xm + w * run; ye = ridge - PITCH * run; sl = np.array([-w * run, PITCH * run, 0]); l = float(np.linalg.norm(sl)); b_ = sl / l; aa = np.array(B if w > 0 else F, float); st = (xe, ye, za if w > 0 else zb)
        H.ribbed("Zinc", st, aa, b_, za - zb, l, wave, .20, 1.6, 1.3, smooth_=True); nn = np.cross(aa, b_); H.sheet("Soffit", rect(0, 0, za - zb, l), np.array(st) - nn * .10 + aa * (za - zb), -aa, b_, 3.)
        H.bar("Board", (xe, ye, st[2]), aa, 0, za - zb, -.22, -.012, -.03, .012)                                       # gutter board and the boards along the gables
        for z0 in (za - .03, zb):
            q = Polygon([(xe, ye - .21), (xe, ye - .012), (xm, ridge - .012), (xm, ridge - .21)]).buffer(0); H.solid("Board", q, (0, 0, z0), R, UP, .03, back=True)
        if out == OUT:                                              # the flat ceiling over the porch
            q = sorted((xe, s * XW)); H.sheet("Soffit", rect(0, 0, q[1] - q[0], ROW), (q[0], EAVE, -ROW), R, F, 3.)
            t_ = Polygon([(xe, EAVE - .03), (s * XW, EAVE - .03), (s * XW, ye + PITCH * out - .04), (xe, ye - .03)]).buffer(0)
            H.sheet("White", t_, (0, 0, 0), R, UP, 5.); H.sheet("White", affinity.scale(t_, -1, 1, origin=(0, 0)), (0, 0, -ROW), L, UP, 5.)
    H.bent("Zinc", [(xm, ridge + .0, za), (xm, ridge + .0, zb)], .085, 10, step=2.)
    top = ridge
    if s > 0:
        H.block(XW, XW + HD, -ROW, 0, top)
    else:                                                           # a room with a door that opens
        x0, x1 = -XW - HD, -XW; H.block(x0, x1, -ROW, -U + .05, top); H.block(x0, x0 + .12, -U, 0, top); H.block(x0, x1, -.10, 0, top); H.block(x1 - .14, x1, -DOOR[0] - .02, 0, top); H.block(x1 - .14, x1, -U, -DOOR[2] + .02, top); H.floor(x0, x1, -U, 0, F0)


row("l"); row("r"); hx0, hx1 = -XW - HD, -XW
# --- the room: mattress, plastic drawers, a small table, clothes on nails --------------------------------------------------------------
ix0, ix1, iz0, iz1 = hx0 + .12, hx1 - .13, -U + .05, -.10; H.sheet("Tile", rect(0, 0, ix1 - ix0 + .13, iz1 - iz0), (ix0, F0 + .001, iz1), R, B, 1.6); ch = 2.80
for o, a, l in (((ix0, F0, iz0), R, ix1 - ix0), ((ix0, F0, iz1), B, iz1 - iz0), ((ix1, F0, iz1), L, ix1 - ix0)):
    H.sheet("White", rect(0, 0, l, ch), o, a, UP, 5.); H.bar("Board", o, a, 0, l, 0, .08, 0, .012)
W_ = iz1 - iz0; turn = lambda q: (U - q[2] - .05, q[1], U - q[0] - .05, q[3])          # the front wall from inside: holes mirrored
H.sheet("White", rect(0, 0, W_, ch).difference(unary_union([rect(*turn(q)) for q in (DOOR, WIN, *VENT)])), (ix1, F0, iz0), F, UP, 5.); H.sheet("White", rect(0, 0, ix1 - ix0, W_), (ix0, F0 + ch, iz0), R, F, 5.)
H.turned("Lamp", (hx0 + 2.1, F0 + ch, -U / 2), (0, -1, 0), [(0, .14), (.06, .14), (.08, .12), (.08, 0)], 24)
H.soft("Sprei", (ix0 + 1.02, F0 + .11, iz0 + .56), (1.95, .20, 1.0), .05, .9); H.soft("Bantal", (ix0 + .32, F0 + .27, iz0 + .56), (.36, .13, .62), .055, .5); H.block(ix0, ix0 + 2.0, iz0, iz0 + 1.06, F0 + .21)
for j in range(4):                                                  # drawers in the corner by the street
    y = F0 + .03 + j * .24; H.plank(ix0 + .03, ix0 + .48, y, y + .225, iz1 - .62, iz1 - .04, mat="Plastic", bevel=.015); box("Board", ix0 + .48, ix0 + .492, y + .10, y + .13, iz1 - .42, iz1 - .24)
H.block(ix0, ix0 + .52, iz1 - .66, iz1, F0 + 1.0); tx = ix0 + 1.05
H.plank(tx, tx + .80, F0 + .68, F0 + .71, iz1 - .50, iz1 - .02, "x", "Door")
for x in (tx + .04, tx + .76):
    for z in (iz1 - .46, iz1 - .06):
        H.rod("Steel", (x, F0, z), (x, F0 + .68, z), .014, 6)
H.block(tx, tx + .80, iz1 - .50, iz1, F0 + .71); H.soft("Plastic", (tx + .60, F0 + .80, iz1 - .25), (.09, .17, .09), .03); H.plank(tx + .12, tx + .36, F0 + .71, F0 + .76, iz1 - .38, iz1 - .2, "x", "Paper"); H.plank(tx + .14, tx + .35, F0 + .76, F0 + .80, iz1 - .37, iz1 - .19, "x", "Sprei")

# --- alley, yard and the walls round it -------------------------------------------------------------------------------------------------------
xa = XW - PD; xe_ = XW + HD + .75; H.sheet("Paving", rect(-xa, 0, xa, ROW + 1.0), (0, G, .3), R, B, 1.5); H.sheet("Foot", rect(-xa, 0, xa, G), (0, 0, .3), R, UP, 3.); H.sheet("Yard", rect(-xe_, 0, xe_, -ZB - ROW - .70), (0, G, -ROW - .70), R, B, 4.); H.floor(-xa, xa, -ROW - .7, .3, G); H.floor(-xe_, xe_, ZB, -ROW - .12, G)
for x in (-xa, xa):
    H.box("Foot", *sorted((x, x - np.sign(x) * .10)), 0, G + .05, -ROW, .3, 3., skip="d")
for q in ((-xe_, xe_, ZB, ZB + .14), (-xe_, -xe_ + .14, ZB + .14, -ROW - .60), (xe_ - .14, xe_, ZB + .14, -ROW - .60)):
    box("Grey", *q[:2], 0, 2.35, *q[2:], 4., skip="d"); box("Foot", q[0] - .04, q[1] + .04, 2.35, 2.43, q[2] - .04, q[3] + .04, 3., skip="d"); H.block(*q, 2.43)
# lean-to with the bathroom in the right corner
bx0, bx1, bz0, bz1 = xe_ - 1.85, xe_ - .14, ZB + .14, ZB + 2.5; H.wall("White", (bx0, G, bz0), F, bz1 - bz0, 2.35, [], .1, 5.); H.wall("White", (bx0, G, bz1), R, bx1 - bx0, 2.35, [(.35, 0, 1.17, 1.98)], .1, 5., "White"); H.door((bx0, G, bz1), R, .35, 0, 1.17, 1.98, "Steel", "Metal", panels=2); H.sheet("Dark", rect(.35, 0, 1.17, 1.98), (bx0, G, bz1 - .11), R, UP); H.block(bx0, bx1, bz0, bz1, 2.6)
sl = np.array([bx1 - bx0 + .25, .42, 0]); l = float(np.linalg.norm(sl)); H.ribbed("Zinc", (bx1, 2.78, bz1 + .3), B, -sl / l, bz1 - bz0 + .3, l, wave, .2, 1.6, 1.3, smooth_=True); H.sheet("White", Polygon([(0, 0), (bx1 - bx0, 0), (bx1 - bx0, .40), (0, .02)]), (bx0, G + 2.35, bz1), R, UP, 5.)

# --- water tower --------------------------------------------------------------------------------------------------------------------------------------
tw, td, tz, ty = 1.35, .72, ZB + 1.35, 3.70; legs = [(x, z) for x in (-tw, tw) for z in (tz - td, tz + td)]
for x, z in legs:
    box("Steel", x - .05, x + .05, 0, ty, z - .05, z + .05, skip="td"); box("Foot", x - .14, x + .14, G, G + .12, z - .14, z + .14, skip="d"); H.block(x - .08, x + .08, z - .08, z + .08, ty)
for y in (1.25, 2.45, ty - .06):
    for z in (tz - td, tz + td):
        box("Steel", -tw, tw, y - .035, y + .035, z - .03, z + .03)
    for x in (-tw, tw):
        box("Steel", x - .03, x + .03, y - .035, y + .035, tz - td, tz + td)
for y0, y1 in ((.15, 1.22), (1.28, 2.42), (2.48, ty - .1)):
    for z in (tz - td, tz + td):
        for x0, x1 in ((-tw, 0), (0, tw)):
            H.rod("Steel", (x0, y0, z), (x1, y1, z), .018, 5); H.rod("Steel", (x1, y0, z + .02), (x0, y1, z + .02), .018, 5)
    for x in (-tw, tw):
        H.rod("Steel", (x, y0, tz - td), (x, y1, tz + td), .018, 5); H.rod("Steel", (x + .02, y0, tz + td), (x + .02, y1, tz - td), .018, 5)
e = .22; px, pz0, pz1 = tw + e, tz - td - e, tz + td + e; box("Steel", -px, px, ty, ty + .08, pz0, pz1, 2.)
for y in (.35, .68):
    for p, q in (((-px, pz1), (px, pz1)), ((px, pz1), (px, pz0)), ((px, pz0), (-px, pz0)), ((-px, pz0), (-px, pz1))):
        H.rod("Steel", (p[0], ty + .08 + y, p[1]), (q[0], ty + .08 + y, q[1]), .020, 6)
for x in np.linspace(-px, px, 7):
    for z in (pz0, pz1):
        H.rod("Steel", (x, ty + .08, z), (x, ty + .78, z), .020, 6)
for x in (-.66, .66):
    p = [(0, 0), (0, .50), (.04, .53)]
    for i in range(6):
        y = .12 + i * .17; p += [(y - .02, .53), (y, .515), (y + .03, .515), (y + .05, .53)]
    p += [(1.12, .53), (1.17, .50), (1.30, .30), (1.32, .26), (1.32, .27), (1.40, .27), (1.42, .25), (1.43, 0)]; H.lathe("Tank", (x, ty + .08, tz), p, 32)
    H.bent("Pipe", [(x + .30, ty + 1.42, tz + .1), (x + .30, ty + 1.62, tz + .1), (px + .08, ty + 1.62, tz + .1)] if x > 0 else [(x, ty + .3, tz + .52), (x, ty + .3, tz + .75), (x, ty - .25, tz + .80)], .028, 7, step=.25)
H.bent("Pipe", [(px + .08, ty + 1.62, tz + .1), (px + .08, 1.5, tz + .1), (px + .08, 1.45, tz + .16), (px + .50, 1.45, tz + .16), (px + .50, .5, tz + .16)], .028, 7, step=.4)
box("Meter", px + .32, px + .68, G, .55, tz, tz + .32); box("Dark", px + .38, px + .62, .32, .46, tz + .32, tz + .325); H.turned("Steel", (px + .5, .22, tz + .32), F, [(0, .12), (.10, .12), (.12, .09), (.12, 0)], 16); H.block(px + .3, px + .7, tz, tz + .45, .55)
for x in (-.18, .18):                                               # ladder
    H.rod("Steel", (x, G, pz1 + .35), (x, ty + .5, pz1 + .02), .020, 6)
for i in range(12):
    t = i / 12; z = pz1 + .35 - .33 * t; H.rod("Steel", (-.18, G + .25 + t * ty, z), (.18, G + .25 + t * ty, z), .015, 5)

# --- on the porches: a rack with a water bottle, pails, laundry, a cable across --------------------------------------------------------------------------------------
x, z = XW - .28, -.62
for dx in (-.19, .19):
    for dz in (-.24, .24):
        H.rod("Metal", (x + dx, F0, z + dz), (x + dx, F0 + (1.35 if dx > 0 else .55), z + dz), .012, 6)
for y in (.12, .55):
    box("Metal", x - .2, x + .2, F0 + y - .012, F0 + y + .012, z - .25, z + .25)
H.rod("Metal", (x + .19, F0 + 1.35, z - .24), (x + .19, F0 + 1.35, z + .24), .012, 6); box("Paper", x + .17, x + .178, F0 + 1.02, F0 + 1.30, z - .16, z + .16)
H.lathe("Galon", (x, F0 + .56, z), [(0, 0), (0, .12), (.02, .135), (.12, .135), (.14, .125), (.17, .135), (.27, .135), (.29, .125), (.32, .135), (.36, .125), (.42, .05), (.47, .03), (.47, 0)], 20); H.block(x - .22, x + .22, z - .26, z + .26, F0 + 1.05)
H.pail(XW - .22, F0, -U * 3 - .5, "Plastic"); H.pail(-XW + .24, F0, -U * 2 - 2.5, "Tank")
z = -U * 4 - 1.5; H.rod("Cable", (XW - .95, 2.55, z - 1.35), (XW - .95, 2.55, z + 1.35), .006, 5)
for i, m in enumerate(("Dark", "Biru", "Paper", "Pink")):
    zz = z - .95 + i * .58; sh = Polygon([(-.24, 0), (-.24, -.62), (.24, -.62), (.24, 0), (.10, .06), (-.10, .06)]); H.solid(m, sh, (XW - .96, 2.49, zz), B, UP, .02, back=True); H.rod("Metal", (XW - .95, 2.55, zz - .16), (XW - .95, 2.55, zz + .16), .007, 5)
H.bent("Cable", [(XW + .3, 2.3, .03), (XW + .3, 3.0, .03), (XW + .02, 3.05, .03), (XW - .9, 2.95, -.1)], .013, 6, step=.2); H.bar("Meter", (XW + .20, 2.02, 0), R, 0, .22, 0, .28, 0, .11)

w = 2 * (XW + HD + .9); H.info["shut"] = [[-XW - .14, -XW, -DOOR[2] - .02, -DOOR[0] + .02, F0 + 2.1]]
H.finish(sys.argv[1], "kos-kosan", (w, ty + 1.75, -ZB + .55), (0, 0, 3.4), use=dict(on="Buka kamar", off="Tutup kamar"), open=True, plain=("Zinc",))
