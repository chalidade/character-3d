"""Footbridge over a road, with stairs at both ends that can be climbed and a double-sided hoarding on its roof. .05 m to a pixel of the front view."""
import sys
from bagian import *

H = Shop(); M, box = H.M, H.box; S = .05; X = lambda u: (u - 438) * S; Y = lambda v: (474 - v) * S
M("Red", (.155, .034, .038), .55, .2); M("Rail", (.27, .115, .065), .55, .1); M("Post", (.52, .33, .19), .6); M("Girder", image=stained((186, 188, 190), 5, 512, amount=.5), rough=.65, metal=.15); M("Deck", image=image((132, 134, 136), noise(256, (30, .05), (1, .05))), rough=.85); M("Tread", (.36, .37, .38), .6, .4); M("Nose", (.70, .52, .10), .7); M("Foot", image=stained((158, 157, 152), 9, amount=.6), rough=.95); M("Steel", (.25, .27, .30), .5, .6); M("Dark", (.05, .055, .06), .5); M("Panel", (.55, .56, .57), .6, .2); M("Board", (.80, .81, .81), .5)
n = 256; g = np.mgrid[:n, :n][1] / n; M("Zinc", image=image((150, 156, 162), .16 * np.sin(2 * np.pi * 6 * g) + noise(n, (30, .02), (1, .015))), rough=.5, metal=.35, double=True); H.lamp("Lamp", (.92, .92, .86), (1, .84, .56), 2.2)
DK, BB, EV, HW = Y(360), Y(372), Y(314), 1.50; X0, X1 = X(84), X(793); ZL, LAND = -5.05, Y(410)                       # deck, underside, eaves, half the width; ends; where the stairs turn, and how high
UX, LX, TX = (X(93), X(136)), (X(145), X(180)), (X(91), X(141)); ZE = -6.75                                     # upper flight, lower flight, tower


def beam(p, q, w=.09, mat="Red"):
    """A flat bar between two points."""
    p, q = np.array(p, float), np.array(q, float); H.rod(mat, p, q, w / 2, 4)


def column(x, z, h, w=.40):
    """A steel column with flanges on a concrete foot."""
    box("Foot", x - .36, x + .36, 0, .34, z - .36, z + .36, 3., skip="d"); box("Red", x - w / 2, x + w / 2, .34, h, z - w / 2, z - w / 2 + .045); box("Red", x - w / 2, x + w / 2, .34, h, z + w / 2 - .045, z + w / 2); box("Red", x - .03, x + .03, .34, h, z - w / 2 + .045, z + w / 2 - .045, skip="fbtd"); box("Red", x - .27, x + .27, .34, .40, z - .27, z + .27, skip="d"); H.block(x - .30, x + .30, z - .30, z + .30, h)


def cross(p, q, y0, y1):
    """Two crossing bars between two columns, with a plate in the middle."""
    p, q = np.array(p, float), np.array(q, float); u = UP * np.array(1.); beam(p + u * y0, q + u * y1); beam(p + u * y1, q + u * y0); m = (p + q) / 2 + u * (y0 + y1) / 2; H.lathe("Red", m - u * .02, [(-.10, 0), (-.10, .14), (.12, .14), (.12, 0)], 8)


def tower(xs, tiers):
    for x in xs:
        for z in (-HW + .1, HW - .1):
            column(x, z, BB)
    lines = [((x, 0, -HW + .1), (x, 0, HW - .1)) for x in xs] + ([((xs[0], 0, z), (xs[1], 0, z)) for z in (-HW + .1, HW - .1)] if len(xs) > 1 else [])
    for p, q in lines:
        for y0, y1 in zip(tiers[:-1], tiers[1:]):
            cross(p, q, y0 + .08, y1 - .08)
        for y in tiers[1:]:
            a, b = np.array(p, float), np.array(q, float); a[1] = b[1] = y; box("Red", min(a[0], b[0]) - .05, max(a[0], b[0]) + .05, y - .09, y + .09, min(a[2], b[2]) - .05, max(a[2], b[2]) + .05)


def rail(p, q, posts=2.0, h=1.05, step=.145):
    """A railing along the foot points p and q, sloping if they do."""
    p, q = np.array(p, float), np.array(q, float); l = float(np.hypot(q[0] - p[0], q[2] - p[2])); u = lambda t, y: p + (q - p) * t + UP * np.array(y)
    for y, r_ in ((h, .035), (h - .13, .020), (.12, .022)):
        H.rod("Rail", u(0, y), u(1, y), r_, 6)
    for t in np.linspace(0, 1, max(2, round(l / step) + 1))[1:-1]:
        H.rod("Rail", u(t, .12), u(t, h - .13), .011, 4)
    k = max(1, round(l / posts))
    for i in range(k + 1):
        H.rod("Rail", u(i / k, -.02), u(i / k, h + .04), .040, 6)


def flight(x0, x1, z0, z1, y0, y1):
    """Steps from (z0, y0) up to (z1, y1), with stringers and railings."""
    k = round((y1 - y0) / .178); d = (z1 - z0) / k; r_ = (y1 - y0) / k; s = np.sign(d)
    for i in range(k):
        za, zb, y = z0 + d * i, z0 + d * (i + 1), y0 + r_ * (i + 1); a, b = min(za, zb), max(za, zb); box("Tread", x0, x1, y - .045, y, a, b, skip="lr"); H.quad("Deck", *((x0, y - r_, za), (x1, y - r_, za), (x1, y - .04, za), (x0, y - .04, za))[:: 1 if s < 0 else -1], both=True); box("Nose", x0, x1, y, y + .004, *sorted((za, za + s * .035)), skip="lrd")
    for x in (x0 - .05, x1):                                        # stringers
        q = Polygon([(-z0, y0 - .25), (-z1, y1 - .28), (-z1, y1 + .06), (-z0, y0 + .10)]).buffer(0); H.solid("Girder", q, (x + .05, 0, 0), B, UP, .05, back=True)
    for x, e in ((x0, -1), (x1, 1)):
        rail((x + e * .02, y0 + .08, z0), (x + e * .02, y1 + .08, z1), 1.8); m = int(np.ceil(abs(z1 - z0) / .5))
        for i in range(m):                                          # nobody falls off, nobody walks through from below
            t0, t1 = i / m, (i + 1) / m; h = lambda t: y0 + (y1 - y0) * t; H.block(x - .04, x + .04, z0 + (z1 - z0) * t0, z0 + (z1 - z0) * t1, h(t1) + 1.0, h(t0) - .3)
    a, b = (z0, z1) if z0 < z1 else (z1, z0); ya, yb = (y0, y1) if z0 < z1 else (y1, y0); H.floor(x0, x1, a, b, ya, yb, "z")


# --- towers, girders and deck ------------------------------------------------------------------------------------------------------------
for s in (-1, 1):
    tower(sorted(s * -x for x in TX) if s > 0 else TX, (.45, 2.75, BB - .1))
tower((0.,), (.45, 2.75, BB - .1)); box("Foot", -.9, .9, 0, .16, -2.6, 2.6, 3., skip="d"); H.floor(-.9, .9, -2.6, 2.6, .16)
for x in (*TX, *(-x for x in TX), 0):                               # brackets and beams across
    box("Red", x - .10, x + .10, BB - .22, BB, -HW, HW)
    for z in (-HW + .1, HW - .1):
        for e in (-1, 1):
            if abs(x) < 1 or (abs(x) < 16 and e * x < 0):
                H.solid("Red", Polygon([(.20, 0), (.95, 0), (.20, -.75)]) if e > 0 else Polygon([(-.95, 0), (-.20, 0), (-.20, -.75)]), (x, BB, z - .02), R, UP, .04, back=True)
W = X1 - X0; holes = unary_union([Point(x, (DK - BB) * .5 - .02).buffer(.135, 4) for x in np.arange(3.6, W - 3.4, .56)]); gd = rect(0, 0, W, DK - BB).difference(holes)
for z in (HW - .04, -HW):
    H.solid("Girder", gd, (X0, BB, z), R, UP, .04, back=True, tex=3.)
for y in (BB, DK - .05):
    for z0, z1 in ((HW - .16, HW + .05), (-HW - .05, -HW + .16)):
        box("Girder", X0, X1, y, y + .05, z0, z1, 3.)
for x in (X0, X1 - .04):
    box("Girder", x, x + .04, BB, DK, -HW, HW, 3.)
for x in np.arange(X0 + 1.45, X1 - 1, 2.9):
    box("Steel", x - .04, x + .04, BB + .08, DK - .06, -HW + .05, HW - .05, skip="t")
box("Deck", X0, X1, DK - .06, DK, -HW, HW, 1.6, 1.4); H.floor(X0, X1, -HW, HW, DK)
rail((X0 + .05, DK, HW - .06), (X1 - .05, DK, HW - .06), 2.9); rail((UX[1] + .02, DK, -HW + .06), (-UX[1] - .02, DK, -HW + .06), 2.9); H.block(X0, X1, HW - .10, HW, DK + 1.05, BB); H.block(UX[1], -UX[1], -HW, -HW + .10, DK + 1.05, BB)
for s in (-1, 1):
    rail((s * (-X0 - .05), DK, -HW + .06), (s * (-X0 - .05), DK, HW - .06), 1.5); H.block(s * -X0, s * (-X0 - .1), -HW, HW, DK + 1.05, BB); H.block(*sorted((s * -X0, s * -UX[0])), -HW, -HW + .1, DK + 1.05, BB)

# --- roof --------------------------------------------------------------------------------------------------------------------------------------
xs = np.linspace(X0 + .12, X1 - .12, 13); RW = 1.95; arch = lambda z: EV + .42 * (1 - (z / RW) ** 2)
for x in xs:
    for z in (HW - .06, -HW + .06):
        box("Post", x - .055, x + .055, DK, arch(z) - .06, z - .055, z + .055, skip="td")
    q = np.linspace(-RW + .05, RW - .05, 9); H.bent("Post", [(x, arch(z) - .06, z) for z in q], .045, 6, step=.4); H.rod("Post", (x, EV + .02, -HW), (x, EV + .02, HW), .035, 6)
for z in (HW - .06, -HW + .06):
    box("Post", X0, X1, EV - .02, EV + .10, z - .04, z + .04)
zz = np.linspace(RW, -RW, 13); hang = .28
for z0, z1 in zip(zz[:-1], zz[1:]):
    m = 12
    for i in range(m):
        a, b = X0 - hang + (W + 2 * hang) * i / m, X0 - hang + (W + 2 * hang) * (i + 1) / m; p = turn_in([(a, arch(z0), z0), (b, arch(z0), z0), (b, arch(z1), z1), (a, arch(z1), z1)], [(0, 1, 2), (0, 2, 3)], [(0, 1, .43 * z / RW) / np.hypot(1, .43 * z / RW) for z in (z0, z0, z1, z1)], [(a / 1.2, -z0 / 1.2), (b / 1.2, -z0 / 1.2), (b / 1.2, -z1 / 1.2), (a / 1.2, -z1 / 1.2)]); H.put("Zinc", p)
for s in (-1, 1):
    x = X0 - hang if s < 0 else X1 + hang; H.bent("Steel", [(x, arch(z), z) for z in zz], .035, 6, step=.4); H.rod("Steel", (X0 - hang, arch(RW), s * RW), (X1 + hang, arch(RW), s * RW), .035, 6)
for x in (xs[:-1] + xs[1:]) / 2:                                    # lamps over the deck
    box("Steel", x - .03, x + .03, EV + .30, arch(0) - .01, -.03, .03, skip="t"); H.turned("Steel", (x, EV + .30, 0), (0, -1, 0), [(0, .04), (.02, .13), (.10, .15), (.10, .13)], 16); H.turned("Lamp", (x, EV + .30, 0), (0, -1, 0), [(.085, .13), (.095, 0)], 16)

# --- stairs --------------------------------------------------------------------------------------------------------------------------------------
for s in (-1, 1):
    u = UX if s < 0 else (-UX[1], -UX[0]); l = LX if s < 0 else (-LX[1], -LX[0]); a, b = min(u[0], l[0]), max(u[1], l[1]); zs = .30
    flight(*l, zs, ZL, 0, LAND); flight(*u, ZL, -HW, LAND, DK); box("Foot", l[0] - .12, l[1] + .12, 0, .06, zs - .1, zs + .55, 3., skip="d")
    box("Deck", a - .05, b + .05, LAND - .06, LAND, ZE, ZL, 1.6, skip="d"); box("Girder", a - .05, b + .05, LAND - .30, LAND - .06, ZE, ZL, 3., skip="t"); H.floor(a, b, ZE, ZL, LAND)
    gap = sorted((u[1] if s < 0 else u[0], l[0] if s < 0 else l[1]))  # between the two flights
    for p, q in (((a, ZE + .05), (b, ZE + .05)), ((a, ZE + .05), (a, ZL)), ((b, ZE + .05), (b, ZL)), ((gap[0], ZL - .03), (gap[1], ZL - .03))):
        if abs(p[0] - q[0]) + abs(p[1] - q[1]) > .3:
            rail((p[0], LAND, p[1]), (q[0], LAND, q[1]), 1.7)
        H.block(*sorted((p[0] - .04, q[0] + .04)), *sorted((p[1] - .04, q[1] + .04)), LAND + 1.05, LAND - .3)
    for x in (a + .5, b - .5):
        box("Red", x - .08, x + .08, LAND - .48, LAND - .30, ZE + .05, ZL - .05); column(x, (ZE + ZL) / 2, LAND - .48, .32)
    m = 12
    for i in range(m):                                              # the low space under the first flight
        t0, t1 = i / m, (i + 1) / m
        if LAND * t1 < 2.3:
            H.block(*l, zs + (ZL - zs) * t0, zs + (ZL - zs) * t1, LAND * t0 - .30)

# --- the hoarding -------------------------------------------------------------------------------------------------------------------------------
b0, b1, y0, y1, zb = X(265), X(612), Y(290), Y(198), 1.22; w, h = b1 - b0, y1 - y0; pw, ph = 2048, round(2048 * h / w); gy, gx = np.mgrid[:ph, :pw]; day = image((236, 237, 236), .5 * noise(pw, (90, .012))[:ph]); d_ = ImageDraw.Draw(day)
for i in range(1, 5):
    d_.line((pw * i / 5, 0, pw * i / 5, ph), fill=(168, 170, 172), width=3)
d_.line((0, ph / 2, pw, ph / 2), fill=(168, 170, 172), width=3)
for i in range(6):
    for v in (.04, .47, .53, .96):
        for e in (-12, 12):
            d_.ellipse((pw * i / 5 + e - 3, ph * v - 3, pw * i / 5 + e + 3, ph * v + 3), fill=(130, 132, 134))
lit = sum(np.exp(-((gx - pw * (i + .5) / 5) / (60 + .42 * gy)) ** 2) * np.exp(-gy / ph * 1.5) for i in range(5)); lit = np.clip(.10 + 1.0 * lit, 0, 1)[..., None]; H.lit("Iklan", day, Image.fromarray((np.asarray(day, float) * lit * np.array([1, .93, .78])).astype(np.uint8)), .5)
for o, a in (((b0, y0, zb + .15), R), ((b1, y0, -zb - .15), L)):
    H.put("Iklan", turn_in([np.array(o, float) + np.array(a, float) * p * w + UP * np.array(q * h) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))], [(0, 1, 2), (0, 2, 3)], np.tile(np.cross(a, UP), (4, 1)), [(.001, .001), (.999, .001), (.999, .999), (.001, .999)]))
for s in (-1, 1):
    z = s * zb; o, a = ((b0, y0, z + .148), R) if s > 0 else ((b1, y0, z - .148), L); H.bar("Board", o, a, -.04, 0, -.04, h + .04, -.07, .01); H.bar("Board", o, a, w, w + .04, -.04, h + .04, -.07, .01); H.bar("Board", o, a, 0, w, h, h + .04, -.07, .01); H.bar("Board", o, a, 0, w, -.04, 0, -.07, .01); H.sheet("Panel", rect(0, 0, w, h), np.array(o) + np.array(a) * w - np.cross(a, UP) * .01, -np.array(a), UP, 3., 3.)
ns = 8; bx = np.linspace(b0 + .15, b1 - .15, ns)
for i, x in enumerate(bx):
    for z in (-zb, zb):
        box("Steel", x - .05, x + .05, EV + .1, y1 - .05, z - .05, z + .05, skip="d")
    for y in (y0 + .05, (y0 + y1) / 2, y1 - .1):
        H.rod("Steel", (x, y, -zb), (x, y, zb), .035, 5)
    for p, q in ((y0 + .05, (y0 + y1) / 2), ((y0 + y1) / 2, y1 - .1)):
        if i % 2 == 0 or i == ns - 1:
            H.rod("Steel", (x, p, -zb), (x, q, zb), .028, 5); H.rod("Steel", (x, q, -zb), (x, p, zb), .028, 5)
    if i < ns - 1:
        for y in (y0 + .02, y1 - .1):
            H.rod("Steel", (x, y, -zb), (bx[i + 1], y, zb), .026, 5); H.rod("Steel", (x, y, zb), (bx[i + 1], y, -zb), .026, 5)
for z in (-zb, zb):
    for y in (y0 - .22, y0 - .06, y1 - .1):
        box("Steel", b0, b1, y - .045, y + .045, z - .045, z + .045)
for i in range(5):
    x = b0 + w * (i + .5) / 5
    for s in (-1, 1):
        p, q = np.array([x, y1 - .1, s * zb]), np.array([x, y1 + .72, s * (zb + 1.75)]); H.rod("Steel", p, q, .035, 6); H.rod("Steel", (x, y1 + .02, s * (zb + .02)), (x, y1 + .55, s * (zb + .55)), .022, 5); H.solid("Dark", rect(-.26, -.17, .26, .17), q + UP * np.array(.02), R, unit(np.array([[0, -.45, s * 1.]]))[0], .12, back=True); nn = np.cross(R, unit(np.array([[0, -.45, s * 1.]]))[0]); v = -1 if nn[1] > 0 else 1; aa = np.array(R, float); bb = unit(np.array([[0, -.45, s * 1.]]))[0]
        o = q + UP * np.array(.02) + (nn * -.004 if v < 0 else nn * .124); H.sheet("Lamp", rect(-.21, -.13, .21, .13), o, aa * (1 if v > 0 else -1), bb)
# a height sign under the girder
sx = X(174); H.solid("Panel", rect(-.72, -.30, .72, .30), (sx, BB - .42, HW - .02), R, UP, .04, back=True); H.solid("Dark", word("TINGGI MAKS 5 M", .13, BOLD, (0, -.065), .5), (sx, BB - .42, HW + .02), R, UP, .006)
for x in (sx - .5, sx + .5):
    H.rod("Steel", (x, BB, HW), (x, BB - .12, HW), .012, 5)
H.finish(sys.argv[1], "jpo", (X1 - X0 + .6, y1 + .8, HW + RW - ZE), (0, 0, 7), plain=("Iklan", "Zinc"))
