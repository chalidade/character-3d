"""Four-storey shophouse with rooms to let above. The left shop is open and can be walked into. .0368 m to a pixel of the front view."""
import sys
from bagian import *

H = Shop(); M, box = H.M, H.box; S = .0368; X = lambda u: (u - 374) * S; Y = lambda v: (720 - v) * S; Z = lambda u: (u - 1150) * S      # pixels of the front and the left view
M("Wall", image=stained((240, 220, 172), 3, amount=.35), rough=.92); M("Trim", (.44, .155, .085), .8); M("Line", (.72, .62, .42), .85); M("Teal", image=plaster((74, 134, 142)), rough=.8); M("Stripe", (.34, .62, .66), .7); M("Foot", image=stained((140, 138, 132), 5, amount=.9), rough=.95); M("Inner", image=plaster((206, 200, 186), 5), rough=.9)
M("Frame", (.33, .35, .36), .4, .5); M("Glass", (.045, .065, .085), .06, .1, coat=1); M("Clear", (.30, .38, .42), .05, .1, alpha=.4); M("Metal", (.55, .56, .57), .3, .85); M("Gate", (.075, .17, .27), .5, .2); M("Dark", (.03, .034, .04), .6); M("Terrace", image=tiles((176, 98, 74), 512, 3, 3, line=.6, joint=.008, vary=.04), rough=.75); M("Floor", image=tiles((196, 192, 184), 512, 3, 3, line=.65, joint=.006), rough=.5)
M("Sheet", image=image((62, 122, 82), noise(256, (40, .05), (1, .02))), rough=.6, metal=.1, double=True); M("Zinc", image=image((128, 132, 136), noise(256, (30, .06), (1, .03))), rough=.55, metal=.3, double=True); M("Beam", (.24, .25, .25), .6, .3); M("Roof", image=stained((158, 156, 150), 21, amount=1.0), rough=.95); M("Pipe", (.42, .43, .44), .5); M("Unit", (.72, .72, .70), .5); H.lamp("Lamp", (.93, .95, .92), (1, .95, .84), 1.8); H.lamp("LitGlass", (.12, .15, .18), (1, .72, .40), .55, .08)
T = 5.; x0, x1, zb, zr = X(199), X(549), Z(761), Z(714); fl = Y(716) + .02; top = Y(313); low = Y(652); L1 = Y(611); W = x1 - x0; D = -zb; r = np.random.default_rng(6)


def window(o, a, q, panes, hood=True, top_=.26, deep=.10):
    """A window in a terracotta surround with its own little canopy."""
    H.window(o, a, *q, panes, top_, "Frame", deep, .05)
    if r.random() < .4:                                                 # somebody is at home
        H.sheet("LitGlass", rect(q[0], q[1], q[2], q[3]), np.array(o, float) - np.cross(a, UP) * (deep - .012), a, UP)
    if not hood:
        return
    b = lambda *v: H.bar("Trim", o, a, *v); x, y, X_, Y_ = q; t = .15
    b(x - t, x, y - .02, Y_ + t, 0, .07); b(X_, X_ + t, y - .02, Y_ + t, 0, .07); b(x, X_, Y_, Y_ + t, 0, .07); b(x - t - .05, X_ + t + .05, y - .16, y, 0, .12); b(x - t - .10, X_ + t + .10, Y_ + t, Y_ + t + .10, 0, .42)
    for s in (x - t, X_ + t - .10):
        n = np.cross(a, UP); p = np.array(o, float) + np.array(a) * s + UP * np.array(Y_ + t); e = np.array(a) * .10; H.solid("Trim", Polygon([(0, 0), (0, -.34), (.10, -.34), (.34, 0)]), p + e if np.cross(n, UP) @ np.array(a) < 0 else p, n, UP, .10, back=True)


# --- front ----------------------------------------------------------------------------------------------------------------------
Q = lambda u0, u1, v0, v1: (X(u0) - x0, Y(v1) - L1, X(u1) - x0, Y(v0) - L1); up = [(*Q(a, b, c, d), 3) for c, d in ((371, 412), (460, 501)) for a, b in ((229, 297), (339, 408), (449, 518))]; two = [(*Q(a, b, 556, 597), 1) for a, b in ((230, 251), (282, 303), (443, 465), (496, 518))]; slit = [(*Q(a, b, 550, 561), 1) for a, b in ((331, 364), (383, 416))]
H.wall("Wall", (x0, L1, 0), R, W, top - L1, [q[:4] for q in up + two + slit], .12, T, "Line")
for q in up + two:
    window((x0, L1, 0), R, q[:4], q[4], True, .26 if q[4] > 1 else .3)
for q in slit:
    H.window((x0, L1, 0), R, *q[:4], 1, 0, "Frame", .10, .04)
t0, t1 = X(318) - x0, X(429) - x0; h = Y(523) - L1; H.wall("Teal", (x0 + t0, L1, .05), R, t1 - t0, h, [(q[0] - t0, q[1], q[2] - t0, q[3]) for q in slit], .05, 2., "Teal")
for v0, v1, m in ((569, 573, "Stripe"), (573, 578, "Teal"), (578, 583, "Stripe"), (583, 588, "Teal"), (588, 599, "Stripe")):
    H.bar(m, (x0 + t0, L1, .05), R, 0, t1 - t0, Y(v1) - L1, Y(v0) - L1, 0, .025)
for x in (0, t1 - t0):
    H.bar("Teal", (x0 + t0, L1, 0), R, x - .02, x + .02, 0, h, 0, .055)
for v in (436, 524):
    H.bar("Line", (x0, 0, 0), R, -.04, W + .04, Y(v) - .06, Y(v) + .06, 0, .06)
H.bar("Trim", (x0, 0, 0), R, -.06, W + .06, Y(347) - .07, Y(347) + .07, 0, .09)
for o, a, l in (((x0, 0, 0), R, W), ((x1, 0, 0), B, D), ((x1, 0, zb), L, W), ((x0, 0, zb), F, D)):
    H.bar("Trim", o, a, -.09, l + .09, top, top + .17, -.24, .09)

# --- sides and back ---------------------------------------------------------------------------------------------------------------
lz = lambda u: Z(u) - zb; rz = lambda u: (u - 1427) * S; smallL = [(lz(935), Y(v + 11), lz(967), Y(v)) for v in (368, 455, 542)]
H.wall("Wall", (x0, 0, zb), F, D, top, smallL, .12, T, "Line"); smallR = [(rz(1762), Y(v + 11), rz(1789), Y(v)) for v in (368, 455, 542)]; winR = [(rz(1631), Y(v + 37), rz(1668), Y(v)) for v in (375, 462, 549)]; H.wall("Wall", (x1, 0, 0), B, D, top, smallR + winR, .12, T, "Line")
for q in smallL:
    H.window((x0, 0, zb), F, *q, 1, 0, "Frame", .1, .05)
for q in smallR:
    H.window((x1, 0, 0), B, *q, 1, 0, "Frame", .1, .05)
for q in winR:
    window((x1, 0, 0), B, q, 2, False); H.bar("Line", (x1, 0, 0), B, q[0] - .18, q[2] + .18, q[3] + .03, q[3] + .15, 0, .28); H.bar("Line", (x1, 0, 0), B, q[0] - .08, q[2] + .08, q[1] - .08, q[1], 0, .08)
rear = [(x, Y(v + 34), x + 1.5, Y(v)) for v in (378, 465, 552) for x in (1.3, 5.2, 9.6)]; H.wall("Wall", (x1, 0, zb), L, W, top, rear, .12, T, "Line")
for q in rear:
    window((x1, 0, zb), L, q, 2, False); H.bar("Line", (x1, 0, zb), L, q[0] - .15, q[2] + .15, q[3] + .05, q[3] + .15, 0, .30)
dz = zr; H.wall("Wall", (x1, 0, dz), L, W, low, [(4.0, fl, 5.0, 2.45)], .12, T, "Line"); H.door((x1, 0, dz), L, 4.0, fl, 5.0, 2.45, "Pipe", "Frame", panels=2); H.sheet("Wall", rect(0, 0, zb - dz, low), (x0, 0, dz), F, UP, T); H.sheet("Wall", rect(0, 0, zb - dz, low), (x1, 0, zb), B, UP, T); H.sheet("Roof", rect(0, 0, W, zb - dz), (x0, low, zb), R, B, 3.6); box("Line", x0 - .04, x1 + .04, low, low + .07, dz - .04, zb, skip="d")
for o, a, l in (((x0, 0, dz), F, -dz), ((x1, 0, 0), B, -dz), ((x1, 0, dz), L, W)):
    H.bar("Foot", o, a, -.05, l + .05, 0, Y(716) + .02, 0, .05)
def pipe(pts, rad):
    """Straight lengths with an elbow at every turn."""
    for p, q in zip(pts[:-1], pts[1:]):
        H.rod("Pipe", p, q, rad, 8)
    for p, m, q in zip(pts[:-2], pts[1:-1], pts[2:]):
        a, b = (unit(np.array([np.subtract(e, m)], float))[0] * .16 for e in (p, q)); H.bent("Pipe", [m + a, m + a * .3 + b * .3 - (a + b) * .12, m + b], rad * 1.3, 8, step=.05)
P = lambda u, v: (x1 + .10, Y(v), -rz(u)); pipe([P(1445, 716), P(1445, 631), P(1597, 626), P(1597, 379), P(1614, 379)], .06)
for v in (466, 553):
    H.rod("Pipe", P(1597, v), P(1614, v), .05, 8)
for v in (379, 466, 553):
    H.rod("Pipe", P(1614, v), (x1 - .02, Y(v), -rz(1614)), .05, 8)
H.rod("Pipe", P(1803, 652), P(1803, 350), .06, 8); H.lathe("Pipe", (x1 + .10, Y(350), -rz(1803)), [(0, 0), (0, .07), (.10, .13), (.22, .13), (.22, 0)], 10)
for v in (400, 480, 560, 640):
    H.bar("Metal", (x1, Y(v), 0), B, rz(1803) - .08, rz(1803) + .08, 0, .03, 0, .17)

# --- ground floor: an open shop, a glass entrance, a shut shop ---------------------------------------------------------------------------
gh, vt = Y(647), Y(632); bays = [(X(210), X(315)), (X(330), X(418)), (X(431), X(537))]; vents = [(X(u) - x0, Y(641), X(u) - x0 + .42, vt) for u in (217, 236, 255, 274, 293, 337, 356, 375, 394, 437, 456, 475, 494, 513)]
H.wall("Wall", (x0, fl, 0), R, W, L1 - fl, [(a - x0, 0, b - x0, gh - fl) for a, b in bays] + [(a, b - fl, c, d - fl) for a, b, c, d in vents], .22, T, "Line")
for a, b, c, d in vents:
    H.sheet("Dark", rect(a, b, c, d), (x0, 0, -.16), R, UP)
a, b = bays[0]; dp = 6.2; ch = gh + .35                                  # the room behind the open gate
H.sheet("Floor", rect(0, 0, b - a + .5, dp), (a - .25, fl + .001, -.0), R, B, 1.5, .8); ra, rb, rz_ = a - .25, b + .25, -dp
for o, e, l in (((ra, fl, rz_), R, rb - ra), ((ra, fl, -.22), B, dp - .22), ((rb, fl, rz_), F, dp - .22)):
    H.sheet("Inner", rect(0, 0, l, ch - fl), o, e, UP, 3., .8); H.bar("Line", o, e, 0, l, 0, .10, 0, .015)
H.sheet("Inner", rect(0, 0, rb - ra, dp - .2), (ra, ch, rz_), R, F, 3., .8)
for u, v in ((ra, a), (b, rb)):
    H.sheet("Inner", rect(0, 0, v - u, ch - fl), (v, fl, -.22), L, UP, 3., .8)
H.sheet("Inner", rect(0, 0, b - a, ch - gh), (b, gh, -.22), L, UP, 3., .8)
for z in (-1.8, -4.2):
    m = (a + b) / 2; box("Unit", m - .62, m + .62, ch - .07, ch, z - .04, z + .04); H.rod("Lamp", (m - .58, ch - .095, z), (m + .58, ch - .095, z), .018, 10)
g = gh - fl - .05; sc = .17
for k, (a, b) in enumerate((bays[0], bays[2])):                          # gates; only the left one moves
    half = (b - a) / 2; names = ("GateL", "GateR") if k == 0 else ("ShutL", "ShutR")
    H.gate(names[0], (a, fl + .01, -.13), R, half, g, hinge=0, scale=sc, pleat=.125); H.gate(names[1], (a + half, fl + .01, -.13), R, half, g, hinge=1, scale=sc, pleat=.125); box("Gate", a, b, gh - .05, gh, -.20, -.06); box("Metal", a, b, fl, fl + .008, -.15, -.11)
for n_ in ("ShutL", "ShutR"):
    H.B.nodes[n_]["extras"] = None
H.sheet("Dark", rect(0, 0, bays[2][1] - bays[2][0], gh - fl), (bays[2][0], fl, -.21), R, UP)
a, b = bays[1]; o = (a, fl, 0); w_ = b - a; H.window(o, R, 0, 0, w_, gh - fl, 1, 0, "Frame", .14, .05); H.sheet("Dark", rect(0, 0, w_, gh - fl), (a, fl, -.21), R, UP)
for x in (.30, w_ * .5, w_ - .30):
    H.bar("Frame", o, R, x - .03, x + .03, 0, 2.05, -.14, -.07)
H.bar("Frame", o, R, 0, w_, 2.03, 2.10, -.14, -.07)
for x in (w_ * .25, w_ * .5, w_ * .75):
    H.bar("Frame", o, R, x - .02, x + .02, 2.10, gh - fl, -.14, -.07)
for s in (-1, 1):
    H.bar("Metal", o, R, w_ / 2 + s * .10 - .015, w_ / 2 + s * .10 + .015, .85, 1.25, -.07, -.02)

# --- the terrace and its green canopy ------------------------------------------------------------------------------------------------------
zt = Z(1204); box("Foot", x0 - .1, x1 + .3, 0, fl - .02, 0, zt, 3., skip="tb"); H.sheet("Terrace", rect(0, 0, W + .4, zt + .02), (x0 - .1, fl - .018, zt), R, B, 1.2); H.floor(x0 - .1, x1 + .3, 0, zt, fl - .018)
cy0, cz1 = L1 - .02, Z(1227); wave = [(t, .030 * np.sin(2 * np.pi * t)) for t in np.linspace(0, 1, 9)]
for a, b, zz in ((x0 - .22, X(300), cz1 - .75), (X(300), x1 + .22, cz1)):
    drop = .56 * zz / cz1; l = float(np.hypot(zz, drop)); H.ribbed("Sheet", (a, cy0 - drop, zz), R, np.array([0, drop, -zz]) / l, b - a, l, wave, .16, 1.5, 1., smooth_=True); box("Beam", a + .02, b - .02, cy0 - drop - .13, cy0 - drop - .045, zz - .16, zz - .09)
    xs = np.linspace(a + .22, b - .22, 3)
    for x in xs:
        s_ = drop / zz; p = lambda z, d=0: (x, cy0 - s_ * z - .06 - d, z); H.rod("Beam", p(.02), p(zz - .08), .032, 6); H.rod("Beam", (x, cy0 - .85, .03), p(zz - .10, .02), .030, 6); H.rod("Beam", (x, cy0 - .06, .03), (x, cy0 - .85, .03), .030, 6)
        for t in (.3, .58):
            q = np.array((x, cy0 - .85, .03)) * (1 - t) + np.array(p(zz - .10, .02)) * t; H.rod("Beam", q, p(q[2]), .018, 5)
    for t in (.25, .5, .75):
        box("Beam", a + .05, b - .05, cy0 - drop * t - .085, cy0 - drop * t - .04, zz * t - .03, zz * t + .03)

# --- roof with the stair house -----------------------------------------------------------------------------------------------------------------
rf = Y(347) + .1; H.sheet("Roof", rect(0, 0, W - .4, D - .4), (x0 + .2, rf, -.2), R, B, 4.)
for o, a, l in (((x0 + .22, rf, -.22), B, D - .44), ((x1 - .22, rf, zb + .22), F, D - .44), ((x0 + .22, rf, zb + .22), R, W - .44), ((x1 - .22, rf, -.22), L, W - .44)):
    H.sheet("Wall", rect(0, 0, l, top - rf), o, a, UP, T)
hx0, hx1, hz0, hz1, hz2 = X(318), X(430), Z(772), Z(869), Z(938); hy = Y(275); d0, d1 = X(331) - hx0, X(354) - hx0
H.wall("Wall", (hx0, rf, hz1), R, hx1 - hx0, hy - rf, [(d0, .02, d1, 2.0)], .12, T, "Line"); H.door((hx0, rf, hz1), R, d0, .02, d1, 2.0, "Pipe", "Frame", panels=1); H.sheet("Wall", rect(0, 0, hz1 - hz0, hy - rf), (hx0, rf, hz0), F, UP, T); H.sheet("Wall", rect(0, 0, hz1 - hz0, hy - rf), (hx1, rf, hz1), B, UP, T); H.sheet("Wall", rect(0, 0, hx1 - hx0, hy - rf + .2), (hx1, rf, hz0), L, UP, T)
for x in (hx0, hx1 - .25):
    box("Wall", x, x + .25, rf, hy - .28, hz2 - .25, hz2, T, skip="d")
box("Wall", hx0, hx1, hy - .28, hy - .02, hz2 - .25, hz2, T); y0_, y1_ = Y(262) + .02, Y(272); z0_, z1_ = hz0 - .2, hz2 + .45; sl = np.array([0, y0_ - y1_, z0_ - z1_]); l = float(np.linalg.norm(sl)); H.ribbed("Zinc", (hx0 - .28, y1_, z1_), R, sl / l, hx1 - hx0 + .56, l, wave, .16, 1.5, 1., smooth_=True)
for x in (hx0 + .1, (hx0 + hx1) / 2, hx1 - .1):
    H.rod("Beam", (x, y1_ - .07, z1_ - .1), (x, y0_ - .07, z0_ + .1), .04, 6)
tri = Polygon([(0, 0), (hz1 - hz0, 0), (hz1 - hz0, y0_ - hy - .16), (0, y0_ - hy - .02)])
H.sheet("Wall", tri, (hx0, hy, hz0), F, UP, T); H.sheet("Wall", affinity.scale(tri, -1, 1, origin=(0, 0)), (hx1, hy, hz0), B, UP, T); H.sheet("Wall", rect(0, 0, hx1 - hx0, y0_ - hy - .16), (hx0, hy, hz1), R, UP, T)
for i in range(2):
    x = X(470) + i * 1.0; box("Unit", x, x + .8, rf + .08, rf + .68, -4.4, -4.05); H.turned("Dark", (x + .32, rf + .38, -4.05), F, [(0, .23), (.004, .23), (.005, 0)], 20)
pipe([(hx1, rf + .3, hz2 - 1), (X(505), rf + .3, hz2 - 1), (X(505), rf + .3, -.9), (X(505), rf, -.9)], .05); H.rod("Pipe", (x1 - 1, rf, -1), (x1 - 1, top + .8, -1), .05, 8)

a, b = bays[0]; half = (b - a) / 2
for q in ((x0, ra, dz, 0), (rb, x1, dz, 0), (ra, rb, dz, rz_), (ra, a, -.25, 0), (b, rb, -.25, 0), (ra, a + half * sc + .03, -.22, -.05), (b - half * sc - .03, rb, -.22, -.05)):
    H.block(*q, top)
H.floor(ra, rb, rz_, 0.01, fl); H.info["shut"] = [[round(a, 3), round(b, 3), -.22, -.05, round(gh, 3)]]
H.finish(sys.argv[1], "ruko-4-lantai", (W + .5, Y(262), cz1 - dz), (-3.2, 0, zt + 2.6), use=dict(on="Buka toko", off="Tutup toko"), open=True, plain=("Sheet", "Zinc", "Gate"))
