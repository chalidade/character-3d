"""Glass office tower of stacked boxes with open terraces between them. Traced from the elevations, about a quarter of a metre per pixel."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import box as rect
from build import House, noise, image, plants, plaster, stone, turn_in

H = House(); M, box = H.M, H.box
S = .25; X = lambda u: (u - 190) * S; Y = lambda v: (620 - v) * S; Z = lambda u: (u - 543) * S     # pixels of the front and the left elevation
R, L, F, B = (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)
PANE, FLOOR = 1.5, 3.5                                              # width of a pane, height of a storey
rng = np.random.default_rng(7)


def facade(cols=8, floors=8, px=32, py=72):
    """Curtain wall that repeats: a tall pane and a darker band per storey, thin bars, every pane a little different. And the lit rooms at night."""
    w, h = cols * px, floors * py; y, x = np.mgrid[:h, :w]; i, j = x // px, y // py; u, v = (x % px) / px, (y % py) / py
    each = rng.normal(0, .055, (floors, cols))[j, i]; slant = .05 * np.sin((u * .8 + v * .6 + i * .37 + j * .61) * 6.3)
    a = np.array([122, 160, 190])[None, None] * (1 + each + slant)[..., None]
    a = np.where((v > .74)[..., None], np.array([92, 126, 156]) * (1 + each[..., None] * .5), a)
    bar = (np.minimum(x % px, px - 1 - x % px) < 1) | (y % py < 2) | (np.abs(y % py - py * .74) < 1.2)
    a = np.where(bar[..., None], [58, 76, 94], a)
    lit = np.repeat(rng.random((floors, cols // 2)) < .42, 2, 1) * rng.uniform(.45, 1, (floors, cols)); g = lit[j, i] * (v < .72) * ~bar * (.75 + .25 * v)
    n = np.clip(g[..., None] * np.array([255, 206, 128]), 0, 255)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), Image.fromarray(n.astype(np.uint8))


def concrete_windows():
    """The service core behind: rows of small windows in pale concrete, one storey by four windows."""
    im = Image.new("RGB", (512, 128), (196, 194, 188)); d = ImageDraw.Draw(im); n = Image.new("RGB", (512, 128)); dn = ImageDraw.Draw(n)
    for k in range(4):
        q = (k * 128 + 18, 36, k * 128 + 110, 92); d.rectangle(q, fill=(58, 84, 108), outline=(120, 124, 126), width=4); d.line((k * 128 + 64, 36, k * 128 + 64, 92), fill=(120, 124, 126), width=4)
        if k in (1, 2):
            dn.rectangle((q[0] + 4, q[1] + 4, q[2] - 4, q[3] - 4), fill=(150, 120, 74))
    d.line((0, 1, 512, 1), fill=(150, 148, 144), width=3)
    return im, n


day, night = facade(); H.lit("Facade", day, night, .14, .45)
day, night = concrete_windows(); H.lit("Core", day, night, .75, 0)
M("Concrete", image=plaster((190, 189, 184)), rough=.85); M("Trim", (.72, .72, .70), .6); M("Soffit", (.55, .54, .50), .8); M("Fin", (.42, .52, .60), .3, .6); M("Bar", (.16, .19, .22), .35, .7)
M("Deck", image=stone((170, 166, 158), cols=4, rows=4, joint=.008, seed=9), rough=.8); M("Roof", image=plaster((150, 150, 148), 5), rough=.95); M("Unit", (.66, .67, .66), .5, .2); M("Dark", (.05, .055, .06), .5)
H.lit("Room", Image.new("RGB", (8, 8), (92, 84, 70)), Image.new("RGB", (8, 8), (255, 196, 112)), .12, .3)      # glass behind the terraces and round the lobby
M("Rail", (.55, .72, .80), .05, .1, alpha=.30); M("Leaf", (.075, .22, .05), .8, double=True); M("Trunk", (.16, .10, .06), .9); M("Soil", (.05, .035, .025), 1); M("Paving", image=stone((176, 172, 164), cols=3, rows=3, joint=.01, seed=12), rough=.8)
M("Beacon", (.9, .1, .06), .4, glow=(1, .05, .03)); M("Lamp", (1, .93, .80), .3, glow=(1, .86, .62))


def glass(u0, u1, v0, v1, z0, z1, mat="Facade", sides="frlb"):
    """A box of curtain wall between pixels of the front (u), heights (v, top first) and depths (z)."""
    x0, x1, y0, y1, a, b = X(u0), X(u1), Y(v1), Y(v0), Z(z0), Z(z1); h = y1 - y0
    for k, o, d, w in (("f", (x0, y0, b), R, x1 - x0), ("r", (x1, y0, b), B, b - a), ("l", (x0, y0, a), F, b - a), ("b", (x1, y0, a), L, x1 - x0)):
        if k in sides:
            n = max(1, round(w / (PANE * 8) * 8)) / 8; m = h / (FLOOR * 8)
            q = np.array([o, np.add(o, np.multiply(d, w)), np.add(o, np.multiply(d, w)) + [0, h, 0], np.add(o, [0, h, 0])]); t = y0 / (FLOOR * 8)
            H.put(mat, turn_in(q, [(0, 1, 2), (0, 2, 3)], np.tile(np.cross(d, (0, 1, 0)), (4, 1)), [(0, t), (n, t), (n, t + m), (0, t + m)]))


def upright(o, d, xs, ys, h, deep=.32, wide=.10, mat="Fin"):
    """Many thin fins at once: each a front and two sides, standing out of a wall."""
    o, d = np.array(o, float), np.array(d, float); n = np.cross(d, (0, 1, 0)); up = np.array([0, 1., 0]); xs, ys = np.ravel(xs), np.ravel(ys); h = np.broadcast_to(h, xs.shape)
    for a, b, za, zb, nn in ((-wide / 2, wide / 2, deep, deep, n), (wide / 2, wide / 2, deep, 0, d), (-wide / 2, -wide / 2, 0, deep, -d)):
        base = o + xs[:, None] * d + ys[:, None] * up; top = h[:, None] * up
        q = np.stack([base + a * d + za * n, base + b * d + zb * n, base + b * d + zb * n + top, base + a * d + za * n + top], 1).reshape(-1, 3); k = 4 * np.arange(len(xs))[:, None]
        H.put(mat, turn_in(q, np.vstack([k + [0, 1, 2], k + [0, 2, 3]]), np.tile(nn, (len(q), 1)), np.zeros((len(q), 2))))


def slanted(u0, u1, v0, v1, z):
    """Fins two storeys high on the front, each column starting a little lower than the one before, so they read as slanting lines."""
    x0, w, y0, y1 = X(u0), X(u1) - X(u0), Y(v1), Y(v0); c = np.arange(.75, w - .3, PANE); X_, Y_, H_ = [], [], []
    for i, x in enumerate(c):
        for y in np.arange(y0 - 7 - (i * 1.75) % 7, y1, 7):
            a, b = max(y, y0), min(y + 4.9, y1)
            if b - a > .4:
                X_.append(x); Y_.append(a); H_.append(b - a)
    upright((x0, 0, Z(z)), R, X_, Y_, np.array(H_))


def straight(o, d, w, y0, y1):
    n = max(2, round(w / PANE / 2)); upright(o, d, np.linspace(0, w, n + 1)[1:-1], np.full(n - 1, y0), y1 - y0, .16, .08)


def tree(x, y, z, h, r):
    H.rod("Trunk", (x, y, z), (x, y + h * .55, z), .035 * h, 6)
    ico = np.array([(np.sin(p) * np.cos(t), np.cos(p), np.sin(p) * np.sin(t)) for p in np.linspace(0, np.pi, 7) for t in np.linspace(0, 2 * np.pi, 11)[:-1]])
    f = [(a * 10 + b, a * 10 + (b + 1) % 10, (a + 1) * 10 + (b + 1) % 10) for a in range(6) for b in range(10)] + [(a * 10 + b, (a + 1) * 10 + (b + 1) % 10, (a + 1) * 10 + b) for a in range(6) for b in range(10)]
    for dx, dy, dz, k in ((0, 0, 0, 1), (.55, -.25, .3, .7), (-.5, -.2, .35, .72), (.05, -.3, -.6, .7), (0, .55, .1, .66)):
        s = r * k * (1 + .13 * np.sin(ico * 5 + rng.uniform(0, 6, 3)).sum(1) * .6)
        p = np.array([x + dx * r, y + h * .78 + dy * r, z + dz * r]) + ico * s[:, None] * [1, .85, 1]; H.put("Leaf", turn_in(p, f, ico, np.zeros((len(p), 2))))


def terrace(u0, u1, v0, v1, z0, z1, below, open_, trees=()):
    """An open storey: a set-back glass wall, columns, the slab above, a glass rail and planting. open_: sides without a wall; below: (u0, u1, z0, z1) of the roof it stands on."""
    y0, y1 = Y(v1), Y(v0); x0, x1, a, b = X(u0), X(u1), Z(z0), Z(z1); back = 4.2
    i = (x0 + back * ("l" in open_), x1 - back * ("r" in open_), a, b - back * ("f" in open_))
    H.box("Room", *i[:2], y0, y1, *i[2:], skip="td"); n = 1.5
    for o, d, w in (((i[0], y0, i[3]), R, i[1] - i[0]), ((i[1], y0, i[3]), B, i[3] - i[2]), ((i[0], y0, i[2]), F, i[3] - i[2])):
        c = np.arange(0, w + .01, w / max(1, round(w / n))); upright(o, d, c, np.zeros(len(c)), y1 - y0, .06, .07, "Bar"); H.bar("Bar", o, d, 0, w, 2.6, 2.68, 0, .06, 99)
    ex = 1.1; q = (x0 - ex * ("l" in open_), x1 + ex * ("r" in open_), a, b + ex * ("f" in open_))
    box("Trim", q[0], q[1], y1 - .55, y1 + .02, q[2], q[3], grid=99); H.sheet("Soffit", rect(0, 0, q[1] - q[0], q[3] - q[2]), (q[0], y1 - .56, q[2]), R, F, 9, 99)
    posts = []
    if "f" in open_:
        posts += [(x, b - .7) for x in np.linspace(x0 + (.7 if "l" in open_ else 4), x1 - (.7 if "r" in open_ else 4), max(3, round((x1 - x0) / 5.2)))]
    for s, x in (("l", x0 + .7), ("r", x1 - .7)):
        if s in open_:
            posts += [(x, z) for z in np.linspace(b - .7, a + .7, max(3, round((b - a) / 5.2)))[1:]]
    for x, z in posts:
        box("Trim", x - .42, x + .42, y0, y1 - .5, z - .42, z + .42, grid=99, skip="td")
    bx0, bx1, bz0, bz1 = X(below[0]), X(below[1]), Z(below[2]), Z(below[3])
    H.sheet("Deck", rect(0, 0, bx1 - bx0, bz1 - bz0), (bx0, y0 + .03, bz1), R, B, 4, 99)
    e = .12
    for o, d, w in (((bx0 + e, y0, bz1 - e), R, bx1 - bx0 - 2 * e), ((bx1 - e, y0, bz1 - e), B, bz1 - bz0 - e), ((bx0 + e, y0, bz0), F, bz1 - bz0 - e)):
        H.bar("Trim", o, d, 0, w, 0, .22, -.2, .12, 99); H.bar("Rail", o, d, 0, w, .22, 1.25, -.03, 0, 99); H.bar("Fin", o, d, 0, w, 1.25, 1.31, -.05, .02, 99)
    for x, z, h, r in trees:
        tree(X(x), y0, Z(z), h, r)
    k = [(x0 + 1.4, x1 - 1.4, b - 1.9, b - 1.4)] if "f" in open_ else []
    for a_, b_, c_, d_ in k:
        box("Trim", a_, b_, y0, y0 + .5, c_, d_, grid=99, skip="d"); box("Soil", a_ + .05, b_ - .05, y0 + .5, y0 + .505, c_ + .05, d_ - .05, grid=99, skip="dfblr"); plants(H, a_ + .1, b_ - .1, c_ + .05, d_ - .05, y0 + .48, int((b_ - a_) * 1.3), 3, (.5, .9))


# --- the stack: base, three setbacks, top ------------------------------------------------------------------------
A, B_, C, D, E = (103, 280, 442, 544), (103, 277, 442, 543), (133, 277, 445, 540), (133, 246, 447, 532), (148, 246, 456, 524)      # u0, u1, z0, z1
glass(*A[:2], 562, 603, *A[2:]); glass(103, 160, 543, 562, 442, 543); terrace(160, 280, 543, 562, 442, 543, (160, 280, 442, 544), "fr", [(272, 539, 2.6, .9)])
glass(*B_[:2], 445, 543, *B_[2:]); glass(236, 277, 427, 445, 445, 540); terrace(133, 236, 427, 445, 445, 540, (103, 236, 442, 543), "fl", [(110, 535, 3.2, 1.2), (121, 538, 2.4, .9), (111, 470, 3, 1.1), (118, 500, 2.4, .9)])
glass(*C[:2], 328, 427, *C[2:]); glass(133, 160, 310, 328, 447, 532); terrace(160, 246, 310, 328, 447, 532, (160, 277, 445, 540), "fr", [(268, 535, 3.2, 1.2), (259, 537, 2.4, .9), (268, 480, 2.8, 1.0)])
H.sheet("Deck", rect(0, 0, X(160) - X(133), Z(540) - Z(532)), (X(133), Y(328) + .03, Z(540)), R, B, 4, 99)
glass(*D[:2], 224, 310, *D[2:]); glass(212, 246, 206, 224, 456, 524); terrace(148, 212, 206, 224, 456, 524, (133, 212, 447, 532), "fl", [(139, 527, 2.4, .8)])
H.sheet("Deck", rect(0, 0, X(246) - X(212), Z(532) - Z(447)), (X(212), Y(224) + .03, Z(532)), R, B, 4, 99)
glass(*E[:2], 182, 206, *E[2:])
for (u0, u1, z0, z1), v0, v1 in ((A, 562, 603), (B_, 445, 543), (C, 328, 427), (D, 224, 310), (E, 182, 206)):
    slanted(u0, u1, v0, v1, z1); w = Z(z1) - Z(z0)
    straight((X(u1), 0, Z(z1)), B, w, Y(v1), Y(v0)); straight((X(u0), 0, Z(z0)), F, w, Y(v1), Y(v0))
box("Dark", X(277) - .05, X(277) + .12, Y(437), Y(429), Z(462), Z(530), grid=99)      # a louvred strip on the right, a short one on the left
box("Dark", X(133) - .12, X(133) + .05, Y(324), Y(320), Z(492), Z(516), grid=99)

# --- the service core behind ---------------------------------------------------------------------------------------------
c0, c1, cz = X(158), X(222), Z(433); y0, y1 = Y(562), Y(224); n = round((y1 - y0) / FLOOR)
q = np.array([(c1, y0, cz), (c0, y0, cz), (c0, y1, cz), (c1, y1, cz)]); H.put("Core", turn_in(q, [(0, 1, 2), (0, 2, 3)], np.tile((0, 0, -1.), (4, 1)), [(0, 0), (1.5, 0), (1.5, n), (0, n)]))
H.sheet("Concrete", rect(0, 0, Z(449) - cz, y1 - y0), (c0, y0, cz), F, (0, 1, 0), 4, 99); H.sheet("Concrete", rect(0, 0, Z(449) - cz, y1 - y0), (c1, y0, Z(449)), B, (0, 1, 0), 4, 99)
box("Trim", c0 - .2, c1 + .2, y1, y1 + .7, cz - .2, Z(458), grid=99)
for x in (c0, c0 + (c1 - c0) / 3, c0 + 2 * (c1 - c0) / 3, c1):
    box("Concrete", x - .35, x + .35, y0, y1 + .3, cz - .45, cz + .1, 4, 99)
for v in (553, 436, 319):                                          # plant floors
    box("Dark", c0 + .4, c1 - .4, Y(v) - 2, Y(v) + 2, cz - .12, cz, grid=99)

# --- low wing behind the base --------------------------------------------------------------------------------------------------
w0, w1, wz, wy = X(102), X(281), Z(391), Y(562)
H.sheet("Concrete", rect(0, 0, w1 - w0, wy), (w1, 0, wz), L, (0, 1, 0), 5, 99); H.sheet("Concrete", rect(0, 0, Z(442) - wz, wy), (w0, 0, wz), F, (0, 1, 0), 5, 99); H.sheet("Concrete", rect(0, 0, Z(442) - wz, wy), (w1, 0, Z(442)), B, (0, 1, 0), 5, 99)
for v in (567, 577, 589):
    H.bar("Room", (w1, 0, Z(442)), B, .8, Z(442) - wz - .8, Y(v) - 1.9, Y(v), 0, .06, 99)
    for i in range(10):
        x = 13 + i * 3; H.bar("Room", (w1, 0, wz), L, x, x + 2.2, Y(v) - 1.7, Y(v), 0, .06, 99)
    H.bar("Room", (w1, 0, wz), L, .6, 9.4, Y(v) - 1.9, Y(v), 0, .06, 99)
for x, w in ((6, 4.5), (30, 3.2), (38, 2.2)):                       # loading doors
    H.bar("Bar", (w1, 0, wz), L, x, x + w, 0, 3.2, 0, .08, 99)
box("Trim", w0 - .15, w1 + .15, wy, wy + .5, wz - .15, Z(442), grid=99); H.sheet("Deck", rect(0, 0, w1 - w0, Z(442) - wz), (w0, wy + .52, Z(442)), R, B, 4, 99)
for u, z, h, r in ((112, 400, 3.4, 1.3), (124, 408, 3, 1.1), (136, 399, 3.4, 1.3), (262, 402, 3, 1.2), (272, 412, 2.6, 1.0)):
    tree(X(u), wy + .5, Z(z), h, r)

# --- lobby --------------------------------------------------------------------------------------------------------------------------
lx0, lx1, lz0, lz1, ly = X(103), X(280), Z(442), Z(544), Y(603); inn = 2.6
box("Trim", lx0 - .25, lx1 + .25, ly - .7, ly + .15, lz0, lz1 + .25, grid=99); H.sheet("Soffit", rect(0, 0, lx1 - lx0, lz1 - lz0), (lx0, ly - .71, lz0), R, F, 9, 99)
box("Room", lx0 + inn, lx1 - inn, .15, ly, lz0, lz1 - inn, grid=99, skip="tdb")
for o, d, w in (((lx0 + inn, .15, lz1 - inn), R, lx1 - lx0 - 2 * inn), ((lx1 - inn, .15, lz1 - inn), B, lz1 - inn - lz0), ((lx0 + inn, .15, lz0), F, lz1 - inn - lz0)):
    k = np.linspace(0, w, max(2, round(w / 1.6)) + 1); upright(o, d, k, 0 * k, ly - .8, .08, .08, "Bar"); H.bar("Bar", o, d, 0, w, 2.7, 2.8, 0, .08, 99); H.bar("Bar", o, d, 0, w, 0, .12, 0, .08, 99)
cols = [(x, lz1 - .6) for x in np.linspace(lx0 + .6, lx1 - .6, 9)] + [(x, z) for x in (lx0 + .6, lx1 - .6) for z in np.linspace(lz1 - .6, lz0 + .6, 5)[1:]]
for x, z in cols:
    box("Trim", x - .45, x + .45, 0, ly - .6, z - .45, z + .45, grid=99, skip="td")
dx = X(192)                                                         # doors under the canopy
for i in range(3):
    x = dx + (i - 1) * 3.2
    for s in (-1, 1):
        for a, b, c, d in ((0, .06, 0, 2.6), (.94, 1.0, 0, 2.6), (0, 1, 0, .12), (0, 1, 2.5, 2.6)):
            H.bar("Trim", (x, .15, lz1 - inn), R, *sorted((s * a, s * b)), c, d, .06, .13, 99)
        H.bar("Trim", (x, .15, lz1 - inn), R, *sorted((s * .12, s * .16)), .8, 1.7, .13, .19, 99)
k0, k1, kz = X(150), X(235), Z(567); ky = 4.6                       # canopy over the drop-off
box("Trim", k0, k1, ky - .45, ky, lz1 - .2, kz, grid=99); H.sheet("Soffit", rect(0, 0, k1 - k0 - .4, kz - lz1), (k0 + .2, ky - .46, lz1), R, F, 9, 99)
for x in (k0 + 1, (k0 + k1) / 2, k1 - 1):
    box("Trim", x - .3, x + .3, 0, ky - .4, kz - 1.1, kz - .5, grid=99, skip="td")
for x in np.linspace(k0 + 2, k1 - 2, 6):
    H.lathe("Lamp", (x, ky - .50, (lz1 + kz) / 2), [(0, 0), (0, .16), (.04, .18)], 10)

# --- ground, planters, trees ---------------------------------------------------------------------------------------------------------
g0, g1, gz0, gz1 = lx0 - 6, lx1 + 6, wz - 3, kz + 5.5
box("Paving", g0, g1, 0, .15, gz0, gz1, 3.6, 99, skip="d")
beds = [(lx0 + .5, k0 - 1.5, lz1 + 2.2, lz1 + 4.2), (k1 + 1.5, lx1 - .5, lz1 + 2.2, lz1 + 4.2), (g0 + .8, g0 + 2.8, wz, lz1), (g1 - 2.8, g1 - .8, wz, lz1)]
for i, (a, b, c, d) in enumerate(beds):
    box("Trim", a, b, .15, .55, c, d, grid=99, skip="d"); box("Soil", a + .15, b - .15, .55, .56, c + .15, d - .15, grid=99, skip="dfblr"); plants(H, a + .3, b - .3, c + .3, d - .3, .52, 46, i, (.35, .7))
    n = max(2, int(max(b - a, d - c) / 5.5))
    for j in range(n):
        t = (j + .5) / n; x, z = (a + (b - a) * t, (c + d) / 2) if b - a > d - c else ((a + b) / 2, c + (d - c) * t); tree(x, .5, z, rng.uniform(4.2, 5.2), rng.uniform(1.25, 1.6))

# --- roof ----------------------------------------------------------------------------------------------------------------------------------
x0, x1, z0, z1, yt = X(E[0]), X(E[1]), Z(E[2]), Z(E[3]), Y(182)
H.sheet("Roof", rect(0, 0, x1 - x0, z1 - z0), (x0, yt - 1.1, z1), R, B, 5, 99)
for o, d, w in (((x0, yt - 1.1, z1), R, x1 - x0), ((x1, yt - 1.1, z1), B, z1 - z0), ((x1, yt - 1.1, z0), L, x1 - x0), ((x0, yt - 1.1, z0), F, z1 - z0)):
    H.bar("Trim", o, d, 0, w, 1.0, 1.25, -.4, .12, 99); H.sheet("Concrete", rect(0, 0, w, 1.1), np.add(o, np.multiply(d, w)) - np.cross(d, (0, 1, 0)) * .4, np.multiply(d, -1), (0, 1, 0), 4, 99)
box("Concrete", x0 + 4, x0 + 10, yt - 1.1, yt + 2.2, z0 + 4.5, z1 - 4.5, 4, 99, skip="d"); box("Trim", x0 + 3.8, x0 + 10.2, yt + 2.2, yt + 2.45, z0 + 4.3, z1 - 4.3, grid=99)
for x in (x0 + 14, x0 + 18.4):
    for z in (z0 + 5, z1 - 5):
        box("Unit", x - 1.9, x + 1.9, yt - .8, yt + .8, z - 1.7, z + 1.7, grid=99); H.lathe("Dark", (x, yt + .81, z), [(0, 0), (0, 1.3), (.16, 1.4), (.16, 1.25), (.02, 1.2), (.02, 0)], 20)
        for i in range(5):
            t = i * 2 * np.pi / 5; H.rod("Unit", (x, yt + .9, z), (x + 1.15 * np.cos(t), yt + .9, z + 1.15 * np.sin(t)), .12, 4)
for x in (x0 + .3, x1 - .3):
    for z in (z0 + .3, z1 - .3):
        H.lathe("Beacon", (x, yt + .15, z), [(0, .12), (.25, .12), (.35, 0)], 8)
H.rod("Fin", (x0 + 7, yt + 2.4, (z0 + z1) / 2), (x0 + 7, yt + 9, (z0 + z1) / 2), .10, 6); H.lathe("Beacon", (x0 + 7, yt + 9, (z0 + z1) / 2), [(0, .12), (.25, .12), (.35, 0)], 8)

H.save(sys.argv[1], dict(name="menara-kaca", kind="building", size=[round(g1 - g0, 2), round(yt + 9, 2), round(gz1 - gz0, 2)],
                         blocks=[[lx0 + inn, lx1 - inn, wz, lz1 - inn + .15, Y(182)], [lx0 - .3, lx1 + .3, wz, Z(442), wy], *[[x - .45, x + .45, z - .45, z + .45, ly] for x, z in cols], *[[x - .3, x + .3, kz - 1.1, kz - .5, ky] for x in (k0 + 1, (k0 + k1) / 2, k1 - 1)], *[[a, b, c, d, .6] for a, b, c, d in beds]],
                         floors=[[g0, g1, gz0, gz1, .15]], entrance=[round(dx, 2), .15, round(lz1 - inn + 1.2, 2)], stand=[round(dx + 4, 2), 0, round(kz + 3, 2)]), reach=6, plain=("Facade", "Core", "Rail", "Fin", "Bar", "Room", "Lamp", "Beacon"))
