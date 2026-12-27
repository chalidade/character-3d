"""Motorcycle workshop without a sign: patched rusty roof, plaster fallen off the bricks, a sliding door of rusty sheet, junk on both sides, bikes in pieces inside.
.021 m to a pixel of the sheet's front view. One can walk in; `use()` slides the door open and shut."""
import sys
from scipy.ndimage import gaussian_filter
from umum import *

H = Public(); FL = H.fl = .20; M, box, P = H.M, H.box, H.P; HW, D, IN = 3.95, 6.0, .16; TALL = 8.2
YF, YB = 5.05, 3.75; front, left, right, back = ((-HW, 0, 0), R), ((-HW, 0, -D), F), ((HW, 0, 0), B), ((HW, 0, -D), L); fx = lambda x: x + HW; r = np.random.default_rng(11)

def worn(rgb, spots, seed, n=1024, dirt=.8):
    """Old plaster that has come off in places; spots: (metres from the left, height, size) of the bricks that show."""
    k = int(n * 3.2 / TALL); b = np.asarray(bricks((166, 92, 70)).resize((k, k), Image.LANCZOS)); m = n // k + 1; b = np.tile(b, (m, m, 1))[-n:, :n].astype(float); a = np.asarray(stained(rgb, seed, n, amount=dirt)).astype(float)
    y, x = np.mgrid[:n, :n] / n * TALL; y = TALL - y; w = noise(n, (22, 1), (7, .5), seed=seed + 7) * .10; d = np.full((n, n), 9.)
    for u, v, s in spots:
        d = np.minimum(d, np.hypot(x - u, (y - v) * .8) - s)
    d = d + w * 1.6; e = np.clip(d / .012, 0, 1)[..., None]; rim = np.exp(-(np.clip(d, 0, 1) / .025) ** 2)[..., None] * e; under = np.exp(-(np.clip(-d, 0, 1) / .03) ** 2)[..., None] * (1 - e)
    low = np.clip(1 - y / 1.1, 0, 1)[..., None] ** 1.5 * .35 * (1 + .6 * np.clip(noise(n, (30, 1), seed=seed + 3), -1, 1)[..., None])
    c = (b * (1 - .45 * under)) * (1 - e) + a * (1 + .10 * rim) * e; c = c * (1 - low) + np.array((74, 66, 54)) * low; return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))

WAVES = [(k, .012 * np.sin(2 * np.pi * k)) for k in (0, .25, .5, .75, 1)]
H.zinc = lambda o, a, b, w, l, mat="Zinc": H.ribbed(mat, o, a, b, w, l, WAVES, .1, 1.6, step=.8, both=True, smooth_=True)

def rusty(rgb, rust, amount, seed, n=512):
    """Sheet metal with rust running down it."""
    tall = lambda q, k: np.asarray(Image.fromarray(noise(n, *q, seed=seed + k).astype(np.float32)[:n // 4]).resize((n, n), Image.BICUBIC)); m = tall(((34, 1), (9, .7), (3, .3)), 0) * .55 + noise(n, (5, .3), (2, .2), seed=seed + 1) + amount * 1.6 - .25; m = np.clip(m, 0, 1)[..., None] ** 1.3 * .9
    a = np.array(rgb) * (1 + noise(n, (30, .05), (2, .04), seed=seed + 2))[..., None]; b = np.array(rust) * (1 + noise(n, (12, .16), (3, .12), seed=seed + 3))[..., None]; return Image.fromarray(np.clip(a * (1 - m) + b * m, 0, 255).astype(np.uint8))

PL = (206, 198, 180)
M("Wall", image=worn(PL, [(.15, 2.0, .42), (7.75, 2.5, .40), (7.7, .5, .55), (.3, 4.55, .2)], 2), rough=.95); M("Side", image=worn(PL, [(.35, 1.75, .62), (.1, .8, .4), (5.75, 1.6, .60), (5.9, 2.4, .35), (4.2, 4.75, .42), (1.7, 3.9, .16)], 5), rough=.95); M("Rear", image=worn(PL, [(1.2, .5, .6), (6.6, 2.9, .5)], 8), rough=.95); M("Inner", image=worn((176, 172, 160), [(1.1, .5, .5), (6.9, 1.2, .5)], 11), rough=.95)
M("Concrete", image=stained((156, 152, 144), 5, amount=.9), rough=.95); M("Floor", image=stained((138, 134, 126), 14, amount=1.), rough=.9); M("Zinc", image=rusty((150, 160, 166), (124, 80, 56), .10, 21), rough=.55, metal=.3, double=True); M("Zinc2", image=rusty((132, 142, 148), (118, 72, 50), .34, 25), rough=.65, metal=.2, double=True); M("Rusty", image=rusty((150, 116, 92), (120, 68, 44), .60, 31), rough=.8, double=True)
M("Wood", image=wood((104, 74, 50)), rough=.85); M("Plank", image=wood((134, 98, 66), seed=6), rough=.85); M("Top", image=wood((160, 112, 66), seed=9), rough=.7); M("Tyre", (.022, .022, .024), .85); M("Iron", (.10, .10, .11), .5, .5); M("Steel", (.52, .54, .56), .35, .8); M("Frame", (.17, .18, .19), .5, .3); M("Drum", image=rusty((160, 92, 66), (112, 56, 34), .35, 41), rough=.7); M("Cream", image=rusty((206, 192, 160), (130, 72, 44), .2, 44), rough=.7); M("Doorgrey", image=rusty((104, 112, 118), (120, 74, 50), -.1, 47), rough=.65)
M("Red", (.46, .05, .04), .5); M("Blue", (.06, .16, .34), .5); M("Yellow", (.72, .46, .08), .5); M("Peg", image=wood((190, 150, 96), seed=3), rough=.8); M("Oil", (.03, .028, .025), .25, alpha=.5); H.lamp("Bulb", (1, .93, .75), (1, .82, .5), 3.); H.office_looks()
sl = (YF - YB) / D; top = lambda z: YB + sl * (z + D)

# --- slab and walls -------------------------------------------------------------------------------------------------------------------------------------
X, ZS = 4.75, 2.35; box("Concrete", -X, X, 0, FL, 0, ZS, 4, .9, skip="db"); H.floor(-X, X, 0, ZS, FL); box("Concrete", -HW - .1, HW + .1, 0, FL, -D - .1, 0, 4, .9, skip="dt"); H.sheet("Floor", rect(0, 0, 2 * HW, D), (-HW, FL, 0), R, B, 5, .8); H.floor(-HW, HW, -D, 0, FL)
OX, OY = 3.1, 3.42; H.shell("Wall", "Inner", *front, 2 * HW, [(fx(-OX), fx(OX), FL, OY)], .1, YF - .06, IN, TALL); H.solidwall(*front, 2 * HW, [(fx(-OX), fx(OX))], 5, IN)
def slanted(mat, o, a, holes, z0, z1):
    """A side wall under the sloping roof; z0, z1: where it begins and ends."""
    o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); s = Polygon([(0, .1), (D, .1), (D, top(z1) - .06), (0, top(z0) - .06)]).difference(unary_union([rect(q[0], q[2], q[1], q[3]) for q in holes]) if holes else Polygon()); H.sheet(mat, s, o_, a_, UP, TALL, .6); H.sheet("Inner", affinity.translate(affinity.scale(s.intersection(rect(.02, 0, D - .02, 9)), -1, 1, origin=(0, 0)), D, 0), o_ + a_ * D - n * IN, -a_, UP, TALL, .6)
    for a0, a1, h0, h1 in holes:
        p = lambda u, y, d: o_ + a_ * u + UP * np.array(y) - n * d
        for q in ((p(a0, h0, 0), p(a0, h0, IN), p(a0, h1, IN), p(a0, h1, 0)), (p(a1, h0, IN), p(a1, h0, 0), p(a1, h1, 0), p(a1, h1, IN)), (p(a0, h1, 0), p(a0, h1, IN), p(a1, h1, IN), p(a1, h1, 0)), (p(a0, h0, IN), p(a0, h0, 0), p(a1, h0, 0), p(a1, h0, IN))):
            H.quad(mat, *q, 3)
def lattice(o, a, x0, x1, y0, y1):
    o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); s = rect(x0, y0, x1, y1); k = .11; bars = [Polygon([(u - .010, y0), (u + .010, y0), (u + g * (y1 - y0) + .010, y1), (u + g * (y1 - y0) - .010, y1)]) for g in (-1, 1) for u in np.arange(x0 - 1, x1 + 1, k)]
    H.solid("Iron", unary_union(bars).intersection(s), o_ - n * .08, a_, UP, .012, back=True); [H.bar("Iron", o, a, *q, -.10, -.04) for q in ((x0, x1, y0, y0 + .03), (x0, x1, y1 - .03, y1), (x0, x0 + .03, y0, y1), (x1 - .03, x1, y0, y1))]
vents = [(.95, 2.45, 2.75, 3.15), (3.45, 4.95, 2.85, 3.25)]; slanted("Side", *left, vents, -D, 0); [lattice(*left, *v) for v in vents]; H.solidwall(*left, D, [], 5, IN)
H.opening((-HW - .07, 0, -D), F, 4.35, 5.25, .02, 2.08, 0, mat="Doorgrey", panels=1, inside=.02)
H.shell("Rear", "Inner", *back, 2 * HW, [(1.2, 2.3, 2.35, 2.95), (5.0, 6.1, 2.35, 2.95)], .1, YB - .06, IN, TALL); H.solidwall(*back, 2 * HW, [], 5, IN)
for a in (1.2, 5.0):                                                                       # glass slats
    [H.bar("White", *back, a, a + 1.1, 2.37 + i * .10, 2.44 + i * .10, -.10 + .0, -.085) for i in range(6)]

# the right side: timber and odd sheets instead of a wall
xr = HW - .10
for z in (-.10, -2.05, -4.0, -D + .10):
    P(xr - .06, xr + .06, .1, top(z) - .08, z - .06, z + .06, along="y")
for y in (.55, 2.25, 3.35):
    P(xr - .04, xr + .04, y, y + .10, -D + .1, -.1, along="z")
H.solidwall(*right, D, [], 5, IN); H.bent("Wood", [(xr + .02, 2.30, -2.1), (xr + .02, top(-3.9) - .3, -3.95)], .05, 4, step=9); q = [(-.02, 1.75, .1, 2.45, "Zinc2"), (-1.55, 1.05, .1, 2.15, "Zinc"), (-2.5, 1.55, .12, 2.60, "Rusty"), (-3.95, 1.05, .1, 3.0, "Zinc"), (-4.9, 1.12, .14, 2.9, "Zinc2"), (-.02, 1.55, 2.3, None, "Zinc"), (-3.3, 1.35, 2.42, None, "Zinc2"), (-4.55, 1.45, 2.75, None, "Zinc"), (-1.5, .75, 3.7, None, "Rusty")]
for i, (z, w, y0, y1, m) in enumerate(q):
    y1 = y1 or top(z - w) - .10; H.zinc((HW + .015 + .022 * (i % 3), y0, z), B, UP, w, y1 - y0, m)
P(HW + .06, HW + .10, 1.62, 1.76, -5.3, -2.6, along="z", mat="Plank")
x = HW + .30; H.bent("Grey", [(HW - .1, 2.9, -D - .28), (x - .1, 2.9, -D - .28), (x, 3.0, -D - .28), (x, 4.9, -D - .28)], .10, 14, step=.1); H.turned("Grey", (x, 4.95, -D - .28), UP, [(0, .10), (.0, .20), (.16, .02), (.17, 0)], 16)

# --- roof ------------------------------------------------------------------------------------------------------------------------------------------------------
def patches(z0, y0, z1, y1, rows, seed):
    """Sheets of many ages from the eaves at z0 up to z1."""
    g = np.random.default_rng(seed); v = np.array([0, y1 - y0, z1 - z0]); l = np.linalg.norm(v); b = v / l; a = R if z0 > z1 else L; n = np.cross(a, b); x_ = 4.62
    for j in range(rows):
        u = -x_
        while u < x_ - .1:
            w = min(g.uniform(.75, 1.05), x_ - u); o = np.array([u if a[0] > 0 else -u, y0, z0]) + b * (l * j / rows - (.12 if j else 0)) + n * (.02 + .018 * j + g.uniform(0, .014)); H.zinc(o, a, b, w + .06, l / rows + .12 + g.uniform(0, .05), ("Zinc", "Zinc", "Zinc2", "Rusty")[int(g.integers(4))]); u += w
    for u, k, m in ((-2.3, .55, "Rusty"), (2.35, .62, "Zinc")):
        H.zinc(np.array([u * a[0], y0, z0]) + b * l * k + n * .075, a, unit((b + np.array(a) * .06)[None])[0], .9, .75, m)
ZE, YE = 1.95, 3.92; ZR, YR = .22, 5.22; patches(ZE, YE, ZR, YR, 2, 3); patches(-D - .55, top(-D - .55) + .1, ZR, YR, 4, 5); H.bent("Rusty", [(-4.62, YR + .05, ZR), (4.65, YR + .05, ZR)], .07, 8, step=5)
fs = (YR - YE) / (ZE - ZR)
for x in (-4.45, -2.2, 0, 2.2, 4.45):
    H.bent("Wood", [(x, YE - .06, ZE - .05), (x, YR - .06, ZR)], .05, 4, step=9); H.bent("Wood", [(x, top(-D - .5) + .02, -D - .5), (x, YR - .06, ZR)], .05, 4, step=9)
for z in (1.75, 1.0):
    P(-4.6, 4.6, YR - (z - ZR) * fs - .15, YR - (z - ZR) * fs - .07, z - .04, z + .04)
for x in (-3.55, 3.55):                                                                      # brackets that carry the awning
    P(x - .05, x + .05, 2.95, 4.25, .0, .10, along="y"); H.bent("Wood", [(x, 3.02, .08), (x, 3.92, 1.45)], .05, 4, step=9); P(x - .05, x + .05, 3.92, 4.02, .0, 1.8, along="z"); H.bent("Wood", [(x, 3.45, .08), (x, 3.92, .75)], .04, 4, step=9)

# --- the sliding door ---------------------------------------------------------------------------------------------------------------------------------------------
P(-OX - .1, OX + .1, OY - .02, OY + .10, -.10, .06, mat="Wood"); w = 2 * OX / 3; yb = 2.72
for i, node in enumerate(("DoorA", "DoorB", "DoorC")):
    x0, z = -OX + w * i, -.24 + .075 * i; x1 = x0 + w + .05 * (i < 2); N = node
    if i < 2:
        H.pivot(node, (x0, FL, z), openShift=[(w - .02) * (2 - i), 0, 0])
    else:
        N = "Building"
    H.ribbed(("Zinc2", "Rusty", "Zinc2")[i], (x0 + .04, FL + .06, z), R, UP, x1 - x0 - .08, yb - FL - .06, WAVE, .085, 1.6, step=.6, both=True, smooth_=True, node=N); bar_ = lambda *q: H.plank(*q[:4], z - .02, z + .024, q[4], "Rust", .003, node=N)
    [bar_(*q) for q in ((x0, x0 + .06, FL + .03, OY - .03, "y"), (x1 - .06, x1, FL + .03, OY - .03, "y"), (x0 + .06, x1 - .06, FL + .03, FL + .10, "x"), (x0 + .06, x1 - .06, yb - .03, yb + .04, "x"), (x0 + .06, x1 - .06, OY - .10, OY - .03, "x"))]
    [H.rod("Iron", (x, yb, z), (x, OY - .06, z), .011, 6, N) for x in np.arange(x0 + .14, x1 - .08, .115)]
    k = x0 + .16; H.bar("Iron", (0, 0, z + .03), R, k - .10, k + .06, 1.42, 1.50, 0, .02, node=N); H.bar("Steel", (0, 0, z + .04), R, k - .06, k + .02, 1.24, 1.36, 0, .035, node=N) if i else None
M("Rust", image=rusty((130, 84, 58), (110, 56, 34), .5, 51), rough=.8)
H.info["shut"] = [[-OX, -OX + 2 * w, -.30, -.06, OY]]; H.block(-OX + 2 * w, OX, -.30, -.04, OY)

# --- things that lie about -------------------------------------------------------------------------------------------------------------------------------------------
def tyre(c, axis, rad=.30, w=.10):
    """A tyre; c is its middle, axis the way its axle points."""
    c, k = np.array(c, float), np.linspace(0, 2 * np.pi, 11)[::-1]; ax = unit(np.array([axis], float))[0]; H.turned("Tyre", c, ax, [(w * .62 * np.cos(a), rad - w * .62 + w * .62 * np.sin(a)) for a in k], 26)
    [H.turned("Iron", c, ax, [(s * w * .30 - .006, rad + .001), (s * w * .30 - .006, rad - .012), (s * w * .30 + .006, rad - .012), (s * w * .30 + .006, rad + .001)], 26) for s in (-1, 1)]
def pile(x, z, y, n, rad=.30):
    [tyre((x + r.uniform(-.03, .03), y + .075 + i * .135, z + r.uniform(-.03, .03)), UP, rad, .115) for i in range(n)]; H.block(x - rad, x + rad, z - rad, z + rad, y + n * .135)
def drum(x, z, y, a="Drum", b="Cream"):
    h = .88; q = lambda y0, y1, m: H.turned(m, (x, y + y0, z), UP, [(0, .29), (y1 - y0, .29)], 26); q(0, .28, a); q(.28, .58, b); q(.58, h, a); [H.turned(a, (x, y + v, z), UP, [(-.012, .29), (0, .302), (.012, .29)], 26) for v in (.02, .28, .58, h - .02)]; H.turned("Iron", (x, y + h - .03, z), UP, [(0, .285), (.0, 0)][::-1], 26); H.block(x - .29, x + .29, z - .29, z + .29, y + h)
def leaning(x, z, w, h, d, mat, lean=.25, yaw=0.):
    """A sheet or board that leans against something behind it."""
    c, s = np.cos(yaw), np.sin(yaw); a = np.array([c, 0, -s]); n = np.array([s, 0, c]); b = unit((np.array([0, h, 0]) - n * lean)[None])[0]; o = np.array([x, d, z]) - a * w / 2
    H.zinc(o, a, b, w, h, mat) if mat.startswith(("Zinc", "Rusty")) else H.solid(mat, rect(0, 0, w, h), o, a, b, .03, back=True, tex=.6)
drum(-3.55, .75, FL); drum(-2.72, -.75, FL, "Drum", "Drum"); pile(-2.75, 1.0, FL, 2); pile(3.95, .95, FL, 3); tyre((3.35, FL + .30, 1.15), (.9, .25, .45)); pile(-4.5, -4.6, 0, 4); pile(4.6, -3.6, 0, 5, .33); tyre((4.55, .32, -2.75), (.95, .30, .1), .33); drum(4.45, -D + .2, 0, "Grey", "Grey")
yl = np.pi / 2
for z, w_, h_, m, l_ in ((-3.75, .55, 1.25, "Zinc", .35), (-3.35, .50, 1.05, "Zinc2", .42), (-2.95, .45, .85, "Doorgrey", .4), (-2.4, .60, .75, "Zinc", .5), (-1.95, .38, .62, "Grey", .35)):
    leaning(-HW - .06 - l_, z, w_, h_, .02, m, l_, -yl)
for z, h_ in ((-5.35, 2.1), (-5.55, 1.9), (-5.75, 2.25)):
    H.bent("Plank", [(-4.55, .02, z + .2), (-HW - .05, h_, z)], .045, 4, step=9)
for z, h_, m in ((-.35, 1.9, "Plank"), (-.55, 2.1, "Wood"), (-.75, 1.7, "Plank")):
    H.bent(m, [(4.45, .02, z), (HW + .12, h_, z - .05)], .05, 4, step=9)
[leaning(HW + .12 + l_, z, w_, h_, .02, m, l_, yl) for z, w_, h_, m, l_ in ((-1.25, .55, 1.15, "Doorgrey", .3), (-1.85, .6, .95, "Zinc2", .4))]
def scraps(x, z, y, n, s, seed):
    """A heap of offcuts, pipes and broken parts."""
    g = np.random.default_rng(seed)
    for i in range(n):
        t = g.uniform(0, 2 * np.pi); d = np.sqrt(g.uniform(0, 1)) * s; c = np.array([x + d * np.cos(t), y + .04 + (s - d) * .5 * g.uniform(.2, 1), z + d * np.sin(t)]); v = np.array([np.cos(t * 3), g.uniform(-.25, .5), np.sin(t * 3)]) * g.uniform(.12, .32); c[1] = max(c[1], y + abs(v[1]) + .03); H.bent(("Plank", "Wood", "Rust", "Iron", "Grey", "Red")[int(g.integers(6))], [c - v, c + v], g.uniform(.018, .045), int(g.integers(4, 7)), step=9)
    H.block(x - s * .7, x + s * .7, z - s * .7, z + s * .7, y + .3)
scraps(-4.45, -2.8, 0, 34, .5, 1); scraps(4.2, 1.7, FL, 20, .36, 2); scraps(-4.6, -1.7, 0, 16, .3, 3); scraps(4.55, -1.9, 0, 14, .25, 4)

# --- motorcycles in pieces -----------------------------------------------------------------------------------------------------------------------------------------------
def bike(x, z, yaw, y, wheels=(1, 1), tank="Red", seat=True, engine=True):
    """A stripped motorcycle; yaw: the way it points (0 is the street)."""
    c, s = np.cos(yaw), np.sin(yaw); T = lambda u, v, w: np.array([x + s * u + c * w, y + v, z + c * u - s * w]); ax = T(0, 0, 1) - T(0, 0, 0); r0 = .30; hub = lambda k: (T(.66, r0, 0), T(-.62, r0, 0))[k]; t = lambda m, pts, q=.016: H.bent(m, [T(*p) for p in pts], q, 7, step=.06)
    for k in (0, 1):
        if wheels[k]:
            p = hub(k); tyre(p, ax, r0, .085 if k == 0 else .11); H.turned("Steel", p, ax, [(-.018, .215), (-.022, .235), (.022, .235), (.018, .215), (-.018, .215)], 26); H.turned("Steel", p, ax, [(-.06, 0), (-.06, .035), (.06, .035), (.06, 0)], 12); H.turned("Steel", p + ax * .045, ax, [(0, .05), (0, .11), (.006, .11), (.006, .05)], 22)
            for i in range(14):
                a = i * np.pi / 7; e = lambda R_, w: p + (T(np.cos(a), 0, 0) - T(0, 0, 0)) * R_ + np.array(UP) * np.sin(a) * R_ + ax * w; H.rod("Steel", e(.035, .04 if i % 2 else -.04), e(.218, 0), .003, 4)
    for w in (-.085, .085):
        t("Steel", [(.66, .30, w), (.52, .62, w)], .019); t("Frame", [(.53, .60, w), (.42, .88, w)], .024); t("Frame", [(-.62, .30, w), (-.12, .36, w)], .018); t("Frame", [(-.12, .36, w), (-.14, .66, w), (-.42, .74, w * .9), (-.74, .80, w * .7)]); t("Steel", [(-.55, .33, w), (-.44, .70, w)], .022)
        [H.turned("Steel", T(-.55 + .11 * k * .28, .33 + .37 * (.2 + k * .1), w), T(.11, .37, 0) - T(0, 0, 0), [(0, .034), (.012, .038), (.024, .034)], 12) for k in range(7)]
    t("Frame", [(.40, .84, 0), (.10, .80, 0), (-.14, .68, 0)], .024); t("Frame", [(.42, .74, 0), (.30, .42, 0), (.18, .24, 0), (-.10, .24, 0), (-.13, .38, 0)], .022); t("Steel", [(.40, .97, -.36), (.36, .97, -.20), (.42, .93, -.08), (.42, .93, .08), (.36, .97, .20), (.40, .97, .36)], .012); [t("Black", [(.40, .97, w * .36), (.365, .97, w * .25)], .019) for w in (-1, 1)]; H.turned("Steel", T(.50, .82, 0), T(1, 0, 0) - T(0, 0, 0), [(-.10, 0), (-.08, .05), (0, .085), (.03, .088), (.03, 0)], 18)
    if engine:
        q = T(.10, .42, 0); H.soft("Steel", q + [0, -.05, 0], np.array([.24, .20, .24]), .05); H.turned("Steel", T(.10, .37, -.15), ax, [(0, 0), (0, .08), (.30, .08), (.30, 0)], 18); d = T(.10, .28, 0) - T(0, 0, 0); [H.turned("Steel" if k % 2 else "Iron", T(.14 + .015 * k, .50 + .022 * k, 0), d, [(0, .078 if k % 2 else .062), (.014, .078 if k % 2 else .062)], 16) for k in range(9)]; t("Iron", [(.20, .58, .02), (.36, .52, .06), (.30, .26, .10), (-.05, .22, .13), (-.55, .28, .15)], .019)
    if tank:
        H.soft(tank, T(.17, .87, 0), np.array([.24 + .18 * abs(s), .17, .24 + .18 * abs(c)]), .075)
    if seat:
        H.soft("Black", T(-.30, .82, 0), np.array([.22 + .32 * abs(s), .07, .22 + .32 * abs(c)]), .03)
    H.block(min(T(.9, 0, 0)[0], T(-.9, 0, 0)[0]) - .15, max(T(.9, 0, 0)[0], T(-.9, 0, 0)[0]) + .15, min(T(.9, 0, 0)[2], T(-.9, 0, 0)[2]) - .15, max(T(.9, 0, 0)[2], T(-.9, 0, 0)[2]) + .15, y + .9)
bike(-1.35, -1.9, np.pi / 2 - .35, FL, tank="Iron"); P(1.0 - .16, 1.0 + .16, FL, FL + .18, -3.6, -2.6, along="z", mat="Plank"); bike(1.0, -3.05, .12, FL + .02, wheels=(0, 1), tank=None, seat=False); bike(2.55, -2.35, -.5, FL, wheels=(1, 0), tank=None, seat=True, engine=False); P(2.65, 2.95, FL, FL + .26, -3.05, -2.75, mat="Plank")
for i, (x, z, t) in enumerate(((-.35, -1.0, "B 4021 XYZ"), (-.05, -1.18, "D 1180 QQ"), (.25, -.95, "B 0 NGKAR"))):    # number plates on the floor
    im = Image.new("RGB", (430, 150), (24, 24, 26)); q = ImageDraw.Draw(im); q.rectangle((5, 5, 424, 144), outline=(230, 230, 230), width=5); q.text((215, 75), t, (236, 236, 236), f_(66), "mm"); a = r.uniform(-.7, .7); a_ = np.array([np.cos(a), 0, np.sin(a)]); H.print_("Plat%d" % i, im, (x, FL + .012 + .006 * i, z), a_, .34, .12, (np.sin(a), 0, -np.cos(a)))
H.soft("Red", np.array([.62, FL + .13, -1.55]), np.array([.42, .20, .24]), .06); box("Blue", -.35, .10, FL, FL + .20, -1.85, -1.62); H.bent("Iron", [(-.28, FL + .20, -1.73), (-.28, FL + .27, -1.73), (.03, FL + .27, -1.73), (.03, FL + .20, -1.73)], .010, 6, step=.03); [H.rod("Steel", (-.3 + .1 * i, FL + .19, -1.8 + .04 * i), (-.18 + .1 * i, FL + .235, -1.7), .009, 5) for i in range(3)]
for x, z, s in ((-1.7, -1.4, .5), (.9, -2.2, .4), (-2.0, 1.55, .32), (1.6, 1.2, .24)):                  # oil on the floor
    t = np.linspace(0, 2 * np.pi, 22)[:-1]; H.sheet("Oil", Polygon(np.stack([s * np.cos(t) * (1 + .18 * np.sin(3 * t + x)), s * .7 * np.sin(t) * (1 + .2 * np.cos(2 * t))], 1)), (x, FL + .006, z), R, B, 1, 9)

# --- bench, tools, shelf ---------------------------------------------------------------------------------------------------------------------------------------------------
zb = -D + IN; bx0, bx1 = -1.1, 1.9; y = FL + .86; P(bx0, bx1, y, y + .06, zb + .02, zb + .72, mat="Top"); [P(x, x + .08, FL, y, z, z + .08, along="y", mat="Wood") for x in (bx0 + .03, bx1 - .11) for z in (zb + .04, zb + .62)]; P(bx0 + .05, bx1 - .05, FL + .22, FL + .25, zb + .06, zb + .66, mat="Plank"); H.block(bx0, bx1, zb, zb + .72, y + .06); y += .06
for i, (x, m) in enumerate(((-.8, "Plank"), (-.25, "Iron"), (.35, "Plank"), (.95, "Blue"), (1.45, "Iron"))):
    box(m, x, x + .42, FL + .25, FL + .46, zb + .14, zb + .56, .5)
H.bar("Peg", (0, 0, zb), R, -.75, 1.55, y + .28, y + 1.10, 0, .025); g = np.random.default_rng(8)
for i in range(13):                                                                             # spanners on the board, the long ones first
    x = -.62 + i * .165; h = .42 - .018 * i; yt = y + .98; H.bar("Steel", (0, 0, zb + .03), R, x - .011, x + .011, yt - h, yt, 0, .010)
    for e, yy in ((1, yt), (-1, yt - h)):
        s = Point(0, 0).buffer(.030, 8).difference(rect(-.012, 0 if e > 0 else -.05, .012, .05 if e > 0 else 0)); H.solid("Steel", s, (x, yy, zb + .03), R, UP, .010)
H.soft("Blue", np.array([-.72, y + .10, zb + .58]), np.array([.13, .18, .14]), .02); box("Blue", -.79, -.65, y + .14, y + .20, zb + .60, zb + .82); box("Steel", -.79, -.65, y + .12, y + .22, zb + .82, zb + .85); H.rod("Steel", (-.84, y + .05, zb + .9), (-.60, y + .05, zb + .9), .008, 6)
q = np.array([.55, y, zb + .38]); H.soft("Steel", q + [0, .11, 0], np.array([.30, .20, .24]), .05); [H.turned("Steel" if k % 2 else "Iron", q + [.02, .20 + .02 * k, 0], UP, [(0, .085 if k % 2 else .068), (.013, .085 if k % 2 else .068)], 18) for k in range(8)]; H.turned("Steel", q + [-.10, .11, .12], (0, 0, 1), [(0, .08), (.03, .08), (.05, .03), (.05, 0)], 18)
H.lathe("Red", (-.40, y, zb + .22), [(0, 0), (0, .05), (.12, .05), (.12, .042)], 14); [H.rod("Steel", (-.40 + e, y + .02, zb + .22), (-.40 + e * 2.2, y + .24, zb + .22 + e), .007, 5) for e in (-.03, 0, .03)]; [H.lathe(m, (x, y, zb + .20), [(0, 0), (0, .035), (h * .7, .035), (h * .85, .012), (h, .012), (h, 0)], 12) for x, h, m in ((.05, .22, "Yellow"), (.16, .18, "Blue"), (1.15, .24, "Red"), (1.30, .2, "Iron"))]; [H.rod("Steel", (x, y + .008, zb + .55), (x + .16, y + .008, zb + .48 + e), .009, 5) for x, e in ((.0, .1), (.95, -.03), (1.2, .12))]
sx0, sx1 = -HW + IN + .03, -HW + IN + .48; [P(x, x + .04, FL, FL + 2.2, z, z + .04, along="y", mat="Iron") for x in (sx0, sx1 - .04) for z in (-4.9, -3.24)]; H.block(sx0, sx1, -4.9, -3.2, FL + 2.2)
for j, h in enumerate((.18, .70, 1.22, 1.74, 2.18)):
    P(sx0, sx1, FL + h, FL + h + .025, -4.9, -3.2, along="z", mat="Iron")
    if j < 4:
        for i in range(4):
            z = -4.82 + i * .41; m = ("Red", "Yellow", "Blue", "Plank", "Iron")[int(g.integers(5))]; hh = g.uniform(.16, .30); box(m, sx0 + .05, sx1 - .04, FL + h + .025, FL + h + hh, z, z + .34, .5)
P(sx0, sx1, FL + 2.21, FL + 2.45, -4.7, -4.2, along="z", mat="Plank")
for i, (z, h) in enumerate(((-2.6, 2.6), (-1.75, 2.6))):
    tyre((-HW + IN + .09, FL + h, z), R, .33, .12); H.rod("Iron", (-HW + IN, FL + h + .2, z), (-HW + IN + .2, FL + h + .2, z), .012, 6)
box("Red", 2.75, 3.55, FL, FL + .85, zb + .05, zb + .50); [H.bar("Black", (0, 0, zb + .50), R, 2.78, 3.52, FL + .06 + i * .16, FL + .19 + i * .16, 0, .012) for i in range(5)]; [H.bar("Steel", (0, 0, zb + .512), R, 3.0, 3.3, FL + .14 + i * .16, FL + .16 + i * .16, 0, .012) for i in range(5)]; H.block(2.75, 3.55, zb, zb + .52, FL + .9); drum(-3.35, -5.45, FL); drum(-2.7, -5.5, FL, "Blue", "Blue"); pile(2.2, -5.35, FL, 3)
P(3.0, 3.7, FL + .60, FL + .64, -4.4, -3.6, along="z", mat="Top"); [P(x, x + .06, FL, FL + .6, z, z + .06, along="y") for x in (3.02, 3.6) for z in (-4.38, -3.68)]; H.block(3., 3.7, -4.4, -3.6, FL + .64)
for x, z in ((-1.2, -2.2), (1.2, -3.2)):                                                            # lamps on a wire
    H.rod("Black", (x, top(z) - .1, z), (x, FL + 2.75, z), .006, 5); H.turned("Doorgrey", (x, FL + 2.55, z), UP, [(0, .26), (.06, .22), (.13, .08), (.20, .035), (.22, 0)], 24); H.turned("Bulb", (x, FL + 2.50, z), UP, [(0, 0), (.01, .03), (.05, .04), (.09, .02)], 12); H.turned("Bulb", (x, FL + 2.56, z), UP, [(0, 0), (.0, .24)], 20)
H.finish(sys.argv[1], "bengkel-tanpa-papan", (9.6, YR + .1, D + ZS + .9), (-1.2, 0, 5.2), use=dict(on="Buka pintu", off="Tutup pintu"), open=True, plain=("Zinc", "Zinc2", "Rusty", "Oil", "Plat0", "Plat1", "Plat2"))
