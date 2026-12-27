"""Two-storey police station with a gabled middle and an entrance canopy. Traced from the elevations (5 pixels each)."""
import sys
import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point, Polygon, box as rect
from build import House, plaster, roof_tiles, stone, turn_in

H = House(); M, box = H.M, H.box
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
M("Wall", image=plaster((236, 214, 160)), rough=.92); M("Orange", image=plaster((205, 122, 74), 2), rough=.85); M("Trim", (.62, .56, .43), .85); M("Soffit", (.55, .54, .50), .9)
M("Tiles", image=roof_tiles((158, 78, 58)), rough=.8); M("Ridge", (.24, .075, .045), .8); M("Beam", (.15, .085, .055), .8); M("Dark", image=stone((66, 68, 72)), rough=.45); M("Plinth", image=stone((92, 92, 92), rows=3, seed=8), rough=.8)
M("Frame", (.075, .055, .045), .5); M("Glass", (.045, .065, .085), .06, .1, coat=1); M("Metal", (.62, .63, .64), .3, .9); M("Tread", image=stone((186, 182, 174), cols=1, rows=1, joint=.008, seed=9), rough=.7); M("Red", (.42, .10, .06), .8); M("Pot", (.40, .16, .08), .8); M("Leaf", (.055, .19, .045), .7, double=True); M("Soil", (.05, .03, .02), 1)
M("White", (.8, .8, .8), .5)
S = .018; X = lambda u: (u - 925) * S; Y = lambda v: (778 - v) * S
W, D, P = 14.9, 10.6, 2.3                                        # half width, depth, how far the middle stands out
C = 4.45; E0, E1 = Y(388), Y(345)                                # half width of the middle; the orange band under the roof
R, L, F_, B_ = (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)      # directions along the walls

# --- walls ------------------------------------------------------------------------------------------------
BIG, ONE, VENT = (3, .28), (1, .28), (1, 0)
low = [(150, 274, 612, 712, BIG), (334, 384, 612, 644, VENT), (434, 562, 612, 712, BIG), (613, 663, 612, 712, ONE)]
wing = low + [(a, b, c - 200, d - 200, k) for a, b, c, d, k in low]
def fill(o, a, w, h, items, x_of, hood=True, y0=0):
    holes = []
    for u0, u1, v0, v1, (n, top) in items:
        x = sorted((x_of(u0), x_of(u1))); holes.append((x[0], Y(v1) - y0, x[1], Y(v0) - y0))
    H.wall("Wall", o, a, w, h, holes)
    for q, i in zip(holes, items):
        H.window(o, a, *q, i[4][0], i[4][1], hood=hood and i[4] != VENT)
fill((-W, 0, 0), R, W - C, E1, wing, lambda u: X(u) + W)
fill((C, 0, 0), R, W - C, E1, [(1850 - b, 1850 - a, c, d, k) for a, b, c, d, k in wing], lambda u: X(u) - C)
# back: seen from behind, so x runs the other way
K = .02655; rx = lambda d: (d - 1381) * K
def back(items):
    return [(925 + rx(a) / S, 925 + rx(b) / S, c, d, k) for a, b, c, d, k in items]
up, dn = (412, 512), (612, 712); vu, vd = (412, 444), (612, 644)
rear = back([(850, 885, *vu, VENT), (905, 938, *vu, VENT), (987, 1077, *up, BIG), (1125, 1211, *up, BIG), (1272, 1310, *up, ONE), (1450, 1486, *up, ONE), (1548, 1638, *up, BIG), (1685, 1774, *up, BIG), (1821, 1910, *up, BIG),
             (850, 885, *vd, VENT), (905, 938, *vd, VENT), (987, 1021, *vd, VENT), (1042, 1077, *vd, VENT), (1125, 1211, *dn, BIG), (1272, 1310, *dn, ONE), (1450, 1486, *dn, ONE), (1548, 1638, *dn, BIG), (1821, 1910, *dn, BIG)])
doors = back([(1680, 1715, 640, 760, VENT), (1742, 1775, 640, 760, VENT)])
fill((W, 0, -D), L, 2 * W, E1, rear, lambda u: X(u) + W)
for a, b, c, d, _ in doors:
    H.bar("Beam", (W, 0, -D), L, X(a) + W, X(b) + W, Y(d), Y(c), 0, .05); H.bar("Metal", (W, 0, -D), L, X(b) + W - .12, X(b) + W - .08, 1.2, 1.4, .05, .1)
for o, a, s in (((-W, 0, -D), F_, -1), ((W, 0, 0), B_, 1)):       # the two ends, with a side door each
    m = D / 2; holes = [(m - .5, Y(495), m + .5, Y(400)), (m - .6, .34, m + .6, 2.55)]
    H.wall("Wall", o, a, D, E1, holes); H.window(o, a, *holes[0], 1, .28, hood=True); H.window(o, a, *holes[1], 2, .22, doors=True)
    for x in (.21, m - 1.15, m + 1.15, D - .21):
        H.bar("Orange", o, a, x - .21, x + .21, .32, E0, 0, .10)
    H.bar("Orange", o, a, .4, D - .4, Y(575), Y(552), 0, .07)
    e = np.array(o) + np.array(a) * m; n = np.cross(a, (0, 1, 0)); a_ = np.array(a, float); q = lambda x, y, z: e + a_ * x + n * z + np.array([0, y, 0])
    H.slope([q(-1.5, 2.95, 1.1), q(1.5, 2.95, 1.1), q(1.3, 3.5, .06), q(-1.3, 3.5, .06)]); H.bar("Beam", o, a, m - 1.5, m + 1.5, 2.86, 2.95, 0, 1.1)
    for x in (-1.2, 1.2):
        H.rod("Beam", q(x, 2.3, .08), q(x, 2.88, .8), .035)
    for i, z in enumerate((.95, .65)):
        H.bar("Tread", o, a, m - 1.2, m + 1.2, 0, .13 * (i + 1), 0, z)
for o, a, xs in (((-W, 0, 0), R, [X(111), X(589), X(1265), X(1742)]), ((W, 0, -D), L, [rx(d) for d in (829, 963, 1098, 1238, 1524, 1661, 1798, 1933)])):
    for x in xs:
        H.bar("Orange", o, a, x + W - .22, x + W + .22, .32, E0, 0, .12)
    spans = [(0, W - C), (W + C, 2 * W)] if a == R else [(0, 2 * W)]
    for x0, x1 in spans:
        H.bar("Orange", o, a, x0, x1, Y(575), Y(552), 0, .08, 1.2)
for u in (300, 415, 1441, 1550):                                  # flat strips between the bays
    H.bar("Trim", (-W, 0, 0), R, X(u) + W - .06, X(u) + W + .06, .32, E0, 0, .035)

# --- plinth, awnings and the band under the roof ------------------------------------------------------------
box("Plinth", -W - .45, W + .45, 0, .32, -D - .45, .45, 1.2, skip="d")
def awning(o, a, w, ends=True):
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, (0, 1, 0)); q = lambda x, y, z: o + a * x + n * z + np.array([0, y, 0])
    H.slope([q(-.0, 3.28, .95), q(w, 3.28, .95), q(w, 3.66, .06), q(0, 3.66, .06)], .30, .03); H.bar("Beam", o, a, 0, w, 3.17, 3.29, .86, .96); H.bar("Soffit", o, a, 0, w, 3.23, 3.27, .0, .9)
    for x in np.arange(.4, w, 2.1):
        H.rod("Beam", q(x, 2.75, .05), q(x, 3.2, .75), .03, 6)
awning((-W - .1, 0, 0), R, W - C); awning((C + .1, 0, 0), R, W - C); g = rx(1234) + W; awning((W + .1, 0, -D), L, g); awning((W - (rx(1530) + W), 0, -D), L, W - rx(1530) + .1)
o_ = .85
for x0, x1 in ((-W - o_, -C), (C, W + o_)):
    box("Orange", x0, x1, E0, E1, -.05, o_, 1, skip="d")
box("Orange", -W - o_, W + o_, E0, E1, -D - o_, -D + .05, skip="d")
for s in (1, -1):
    a, b = sorted((s * (W - .05), s * (W + o_))); box("Orange", a, b, E0, E1, -D, 0, skip="d")
box("Soffit", -W - o_ + .03, W + o_ - .03, E0 - .02, E0 + .02, -D - o_ + .03, o_ - .03, skip="t")
box("Trim", -W, W, E1, E1 + .42, -D, 0, skip="d")
box("Soffit", -W - o_, W + o_, E1 - .02, E1 + .01, -D - o_, o_, skip="d")

# --- roofs ----------------------------------------------------------------------------------------------------
y0, y1 = E1 + .36, Y(205); ex, ez0, ez1, hx, zc = W + .22, .28, -D - .28, 11.3, -D / 2
H.slope([(-ex, y0, ez0), (ex, y0, ez0), (hx, y1, zc), (-hx, y1, zc)]); H.slope([(ex, y0, ez1), (-ex, y0, ez1), (-hx, y1, zc), (hx, y1, zc)])
H.slope([(ex, y0, ez0), (ex, y0, ez1), (hx, y1, zc)]); H.slope([(-ex, y0, ez1), (-ex, y0, ez0), (-hx, y1, zc)])
box("Beam", -ex, ex, y0 - .1, y0 + .015, ez1, ez0, skip="t")
H.ridge((-hx, y1 + .05, zc), (hx, y1 + .05, zc))
for s in (1, -1):
    for z in (ez0, ez1):
        H.ridge((s * ex, y0 + .06, z), (s * hx, y1 + .05, zc))
    H.rod("Metal", (s * hx, y1, zc), (s * hx, y1 + .75, zc), .018, 6)
gx, gy, gp, gf, gb = X(1212), Y(312), Y(140), P + .95, ez1 - .5  # the gable of the middle: half width, eaves, peak, front, back
for s in (1, -1):
    q = [(s * gx, gy, gf), (s * gx, gy, gb), (0, gp, zc - 2.5), (0, gp, gf)]
    H.slope(q if s > 0 else [q[1], q[0], q[3], q[2]])
    k = (gp - gy) / gx; n = np.hypot(1, k); d = np.array([-s, k, 0]) / n                 # barge board and soffit along the slope
    a = np.array([s * gx, gy, gf]); up = np.array([s * k, 1, 0]) / n
    face = Polygon([(0, -.30), (gx * n, -.30), (gx * n, 0), (0, 0)])
    if s > 0:
        H.sheet("Beam", Polygon([(-x, y) for x, y in face.exterior.coords]), a, -d, up); H.sheet("Soffit", rect(0, 0, 1.05, gx * n), a - up * .06, (0, 0, -1), d)
    else:
        H.sheet("Beam", face, a, d, up); H.sheet("Soffit", rect(-1.05, 0, 0, gx * n), a - up * .06, (0, 0, 1), d)
    for i in range(6):                                              # rafter ends
        c = a + d * (gx * n * (i + .7) / 6.4) - up * .22; H.box("Red", c[0] - .13, c[0] + .13, c[1] - .16, c[1] + .10, P - .02, gf - .12)
    H.ridge((s * gx, gy + .08, gb), (0, gp + .06, zc - 2.5))
H.slope([(gx, gy, gb), (-gx, gy, gb), (0, gp, zc - 2.5)]); H.ridge((0, gp + .06, gf + .03), (0, gp + .06, zc - 2.5)); H.rod("Beam", (0, gp, gf), (0, gp + .6, gf), .03, 6)
box("Wall", -gx + .3, gx - .3, E1, gy, ez1 - .1, ez1 + .3)
t = lambda y: (gp - .12 - y) / ((gp - gy) / gx)                    # pediment
H.sheet("Orange", Polygon([(-C, E1 - .2), (C, E1 - .2), (C, min(gy, 99)), (t(gy + .1), gy + .1), (0, gp - .12), (-t(gy + .1), gy + .1), (-C, gy)]), (0, 0, P), R, (0, 1, 0))
H.sheet("Wall", Polygon([(-3.0, E1 + .35), (3.0, E1 + .35), (3.0, 8.75), (0, 10.45), (-3.0, 8.75)]), (0, 0, P + .05), R, (0, 1, 0))
for s in (1, -1):
    a, b = np.array([s * 3.0, 8.75]), np.array([0, 10.45]); H.rod("Orange", (*a, P + .04), (*b, P + .04), .07, 6)
z0, z1, ya, yb = P + 1.0, P + .04, Y(352), Y(303)                   # small roof across the middle
H.slope([(-4.85, ya, z0), (4.85, ya, z0), (3.0, yb, z1), (-3.0, yb, z1)])
for s in (1, -1):
    q = [(4.85, ya, z0), (4.85, ya, -.1), (4.0, yb, -.1), (3.0, yb, z1)]
    H.slope(q if s > 0 else [(-x, y, z) for x, y, z in (q[1], q[0], q[3], q[2])]); H.ridge((s * 4.85, ya + .05, z0), (s * 3.0, yb + .05, z1), .09)
box("Beam", -4.87, 4.87, ya - .16, ya + .01, -.1, z0 + .02, skip="t"); box("Soffit", -4.7, 4.7, ya - .22, ya - .15, 0, z0 - .12, skip="t")

# --- the middle ----------------------------------------------------------------------------------------------------
top = ya - .1; mid = [(X(u), Y(460), X(u + 36), Y(385)) for u in (768, 836, 904, 974, 1043)]; ent = (X(772), .34, X(1080), Y(615))
H.wall("Wall", (-C, 0, P), R, 2 * C, top, [(a + C, b, c + C, d) for a, b, c, d in mid + [ent]], .2)
for a, b, c, d in mid:
    H.window((-C, 0, P), R, a + C, b, c + C, d, 1, 0, t=.05)
H.window((-C, 0, P), R, ent[0] + C, ent[1], ent[2] + C, ent[3], 6, .2, "Frame", .16, .06, doors=True)
for s in (1, -1):
    o, a = ((C, 0, P), B_) if s > 0 else ((-C, 0, 0), F_)
    H.wall("Wall", o, a, P, top)
    x0, x1 = sorted((s * (C - .62), s * (C + .06)))
    box("Dark", x0, x1, 0, Y(552), P - .62, P + .10, 1.2, skip="d")
    y = Y(545)
    while y < top - .1:                                             # corner blocks with light grooves
        h = min(.27, top - y); box("Dark", x0, x1, y, y + h, P - .62, P + .08, 1.2); y += .34
    box("Trim", x0 + .03, x1 - .03, Y(552), top, P - .60, P + .04)
box("Orange", -C + .62, C - .62, Y(546), Y(492), P - .02, P + .06)
# canopy
cz, cw = P + 3.9, X(1160); c0, c1 = Y(601), Y(548)
box("Orange", -cw, cw, c0, c1, P, cz, skip="d"); box("Orange", -cw - .06, cw + .06, c1 - .07, c1 + .03, P, cz + .06); box("Trim", -cw - .03, cw + .03, c0 - .05, c0 + .04, P, cz + .03)
for x in (-2, 0, 2):
    H.lathe("White", (x, c0 - .075, P + 2), [(0, 0), (0, .12), (.03, .13)])
panel = Image.new("RGB", (256, 384), (226, 212, 184)); d = ImageDraw.Draw(panel)      # carved flowers on the posts
d.rectangle((10, 10, 245, 373), outline=(150, 122, 92), width=5)
for cy in (110, 274):
    for r_, n_ in ((70, 8), (40, 6)):
        for i in range(n_):
            t_ = 2 * np.pi * i / n_; x, y = 128 + r_ * .8 * np.cos(t_), cy + r_ * np.sin(t_); d.ellipse((x - 22, y - 22, x + 22, y + 22), outline=(158, 116, 84), width=4)
    d.ellipse((112, cy - 16, 144, cy + 16), fill=(176, 132, 96))
M("Carved", image=panel, rough=.8)
for s in (1, -1):
    x, z = s * X(1118), cz - .55; r = .30; box("Dark", x - r, x + r, 0, c0, z - r, z + r, 1.2, skip="td"); r = .37; y0_, y1_ = Y(716), Y(646)
    box("Trim", x - r, x + r, y0_, y1_, z - r, z + r); box("Trim", x - r - .06, x + r + .06, y1_, y1_ + .08, z - r - .06, z + r + .06); box("Trim", x - r - .04, x + r + .04, y0_ - .06, y0_, z - r - .04, z + r + .04)
    for o, a in (((x - r, y0_, z + r + .004), R), ((x + r, y0_, z - r - .004), L), ((x + r + .004, y0_, z + r), B_), ((x - r - .004, y0_, z - r), F_)):
        a = np.array(a, float); u_ = np.array([0, 1., 0]); p = np.array(o) + (a + u_) * .07; w, h = 2 * r - .14, y1_ - y0_ - .14; q = np.array([p, p + a * w, p + a * w + u_ * h, p + u_ * h])
        H.put("Carved", turn_in(q, [(0, 1, 2), (0, 2, 3)], np.tile(np.cross(a, u_), (4, 1)), [(0, 0), (1, 0), (1, 1), (0, 1)]))
for i, z in enumerate((P + 3.1, P + 2.8, P + 2.5)):                 # steps
    box("Tread", X(752), X(1098), 0, (i + 1) * .11, P - .05, z, 1, skip="db")
box("Plinth", -C - .4, C + .4, 0, .32, .1, P + .35, 1.2, skip="d")

# --- lettering and crest --------------------------------------------------------------------------------------------
def words(text, size, colour, wide=1.0):
    f = ImageFont.truetype(FONT, size); b = f.getbbox(text); im = Image.new("RGBA", (b[2] - b[0] + 16, b[3] - b[1] + 16), (*colour, 0)); ImageDraw.Draw(im).text((8 - b[0], 8 - b[1]), text, (*colour, 255), f); return im
im = words("KANTOR POLISI", 170, (28, 22, 20)); h = .56; w = h * im.width / im.height
H.picture("Sign", im, (-w / 2, (c0 + c1) / 2 - h / 2, cz + .004), R, w, h)
im = words("SEKTOR KOTA", 150, (28, 22, 20)); h = .5; w = h * im.width / im.height
H.picture("Sign2", im, (-w / 2, Y(519) - h / 2, P + .064), R, w, h)
sh = Polygon([(0, 0), (.26, .12), (.46, .38), (.50, .72), (.42, .98), (.46, 1.22), (.24, 1.16), (0, 1.28), (-.24, 1.16), (-.46, 1.22), (-.42, .98), (-.50, .72), (-.46, .38), (-.26, .12)]).buffer(.03)
im = Image.new("RGB", (440, 560), (22, 24, 34)); d = ImageDraw.Draw(im); to = lambda p: [(220 + x * 400, 540 - y * 400) for x, y in p]     # our own crest: a star over a rice field
d.polygon(to(sh.buffer(-.035).exterior.coords), fill=(226, 172, 44)); d.polygon(to(sh.buffer(-.075).exterior.coords), fill=(30, 44, 86)); d.ellipse((108, 190, 332, 414), fill=(226, 172, 44)); d.ellipse((120, 202, 320, 402), fill=(70, 140, 150))
d.polygon([(220 + r_ * np.sin(i * np.pi / 5), 290 - r_ * np.cos(i * np.pi / 5)) for i, r_ in enumerate([74, 30] * 5)], fill=(250, 236, 190)); d.chord((120, 202, 320, 402), 28, 152, fill=(60, 110, 50))
M("Crest", image=im, rough=.4)
c = np.array([0, 8.62, P + .16]); q = np.array(shapely.geometry.polygon.orient(sh).exterior.coords)[:-1]
T = np.vstack([np.array(g.exterior.coords)[:3][:: 1 if g.exterior.is_ccw else -1] for g in shapely.constrained_delaunay_triangles(sh).geoms])
H.put("Crest", turn_in(np.column_stack([T, np.zeros(len(T))]) + c, np.arange(len(T)).reshape(-1, 3), np.tile((0, 0, 1.), (len(T), 1)), np.stack([(T[:, 0] * 400 + 220) / 440, (T[:, 1] * 400 + 20) / 560], 1)))
for i in range(len(q)):
    p, r_ = q[i], q[(i + 1) % len(q)]; e = r_ - p; l = np.hypot(*e); H.sheet("Beam", rect(0, 0, l, .12), (p[0], p[1] + c[1], c[2] - .12), (e[0] / l, e[1] / l, 0), (0, 0, 1))
box("Beam", -.62, .62, 9.98, 10.22, P + .04, P + .12); im = words("POLISI", 120, (244, 200, 70)); H.picture("Name", im, (-.36, 10.03, P + .125), R, .72, .15)

# --- yard: flag, plants --------------------------------------------------------------------------------------------------
fz = 9.6
box("Red", -1.7, 1.7, 0, .10, fz - 1.7, fz + 1.7, skip="d"); box("Tread", -.62, .62, .1, .26, fz - .62, fz + .62, skip="d"); H.lathe("White", (0, .26, fz), [(0, .26), (.95, .17), (.95, 0)], 8)
H.lathe("White", (0, 1.2, fz), [(0, .055), (11.9, .035), (11.9, .07), (12.02, .08), (12.14, .05), (12.18, 0)], 14)
M("Flag", image=Image.fromarray(np.repeat(np.repeat(np.array([[[200, 24, 34]], [[240, 240, 240]]], np.uint8), 32, 0), 64, 1)), rough=.8, double=True)
H.B.node("Flag", (-fz, -12.3, 0), None)
n = 24; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, 9)); x = .06 + 2.1 * u; z = .16 * u ** .6 * np.sin(u * 8 + v * .8); y = 12.95 - 1.4 * (1 - v) - .22 * u ** 1.5; p = np.stack([x, y, fz + z], -1)
du, dv = np.gradient(p, axis=1), np.gradient(p, axis=0); N = np.cross(du, dv).reshape(-1, 3); N /= np.linalg.norm(N, axis=1, keepdims=True)
i, j = (q.ravel() for q in np.meshgrid(np.arange(8), np.arange(n - 1), indexing="ij")); a = i * n + j
H.put("Flag", turn_in(p.reshape(-1, 3), np.vstack([np.stack([a, a + 1, a + n + 1], 1), np.stack([a, a + n + 1, a + n], 1)]), N, np.stack([u.ravel(), v.ravel()], 1)), node="Flag")
from shape import loft
r = np.random.default_rng(3)
for x, z in ((-13.6, .75), (-7.2, .75), (-5.4, .8), (5.4, .8), (7.2, .75), (13.6, .75)):
    H.lathe("Pot", (x, 0, z), [(0, 0), (0, .15), (.32, .21), (.32, .24), (.40, .24), (.40, .19), (.34, .18)], 16); H.lathe("Soil", (x, .34, z), [(0, .19), (.02, 0)], 12)
    for k in range(15):
        t = k * 2.4 + r.uniform(-.2, .2); l, up_ = r.uniform(.32, .52), r.uniform(.35, .75); s = np.linspace(0, 1, 7); wd = .05 * np.sin(np.pi * np.clip(s * .92 + .08, 0, 1)) + .004
        c = np.stack([x + np.cos(t) * l * s, .36 + up_ * s * 1.5 - .75 * s ** 2.2 * (1 - up_ * .5), z + np.sin(t) * l * s], 1); sd = np.array([-np.sin(t), 0, np.cos(t)])
        f = lambda a: np.array([-a[2], -a[1], a[0]]); H.put("Leaf", loft([[f(c[i] - sd * wd[i]), f(c[i] - np.array([0, .012, 0])), f(c[i] + sd * wd[i])] for i in range(7)]))
e = W + .5
H.save(sys.argv[1], dict(name="kantor-polisi", kind="building", size=[2 * W + 1.7, Y(140), D + 1.7],
                         blocks=[[-W - .12, W + .12, -D - .12, .12, E1], [-C - .1, C + .1, 0, P + .1, ya], *[[s * X(1118) - .4, s * X(1118) + .4, cz - .95, cz - .15, c0] for s in (1, -1)], [-.3, .3, fz - .3, fz + .3, 1.2]],
                         floors=[[-W - .45, W + .45, -D - .45, .45, .32], [-C - .4, C + .4, 0, P + .35, .32], *[[X(752), X(1098), P - .05, z, (i + 1) * .11] for i, z in enumerate((P + 3.1, P + 2.8, P + 2.5))], [-1.7, 1.7, fz - 1.7, fz + 1.7, .1], [-.62, .62, fz - .62, fz + .62, .26]], entrance=[0, .33, P + 1.2], stand=[2.4, 0, fz + 2.2]))
