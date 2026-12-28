"""Two dense two-storey town houses with a water tank on the roof, .025 m to a pixel of the sheet's front views: an old one with zinc roofs and
washing, and a modern one in white and grey. python3 rumah-padat.py OUT.glb kampung|moderen [--ringan]"""
from deret import *

OLD = sys.argv[2] == "kampung"; X, D, FL, Y2, RF, TOP, ZF = 3.4, 6.6, .15, 3.25, 6.10, 6.85, 2.35; W = 2 * X; fx = lambda x: x + X
H = Row((236, 226, 202) if OLD else (238, 238, 236), 7 if OLD else 14, .6 if OLD else .3); M, box, bar = H.M, H.box, H.bar
front, left, right, back = ((-X, 0, 0), R), ((-X, 0, -D), F), ((X, 0, 0), B), ((X, 0, -D), L)
M("Pintu", (.27, .125, .055) if OLD else (.14, .145, .15), .6); M("Keramik", image=tiles((186, 124, 92) if OLD else (196, 194, 188), n=768, cols=8, rows=8, seed=5), rough=.6); M("Atap", image=stained((172, 170, 164), 8, amount=.7), rough=.95); M("Cat bawah", lin((176, 182, 190)), .93, image=stained((250, 248, 244), 11, amount=.35)); M("Biru", (.05, .17, .36), .45); M("Wood", (.24, .12, .06), .7)
post = lambda x, z, y0, y1, r=.035, m="Frame": box(m, x - r, x + r, y0, y1, z - r, z + r, 2, skip="d")

# --- roof, back and sides, much the same for both -------------------------------------------------------------------------------------------------------------
T = .14; H.facade(*left, D, TOP if OLD else RF + .15, [(2.4, 3.3, 5.0, 5.35), (1.3, 2.2, 2.0, 2.35)], low=None if OLD else ("Cat bawah", 99)); H.facade(*right, D, TOP if OLD else RF + .15, [(3.3, 4.2, 5.0, 5.35), (4.4, 5.3, 2.0, 2.35)], low=None if OLD else ("Cat bawah", 99))
H.facade(*back, W, TOP if OLD else RF + .15, [(.7, 1.6, 4.1, 5.3), (4.0, 4.9, 4.1, 5.3), (1.0, 1.9, FL, 2.3)], low=None if OLD else ("Cat bawah", 99)); H.windows(*back, .7, 1.6, 4.1, 5.3); H.windows(*back, 4.0, 4.9, 4.1, 5.3); H.doorway(*back, 1.0, 1.9, FL, 2.3)
[H.windows(o, a, x0, x1, y0, y1, 1, sill=False) for (o, a), x0, x1, y0, y1 in ((left, 2.4, 3.3, 5.0, 5.35), (left, 1.3, 2.2, 2.0, 2.35), (right, 3.3, 4.2, 5.0, 5.35), (right, 4.4, 5.3, 2.0, 2.35))]
H.sheet("Atap", rect(0, 0, W, D), (-X, RF, 0), R, B, 6.); PM = "Cat" if OLD else "Cat bawah"
if OLD:
    for x0, x1, z0, z1 in ((-X, -X + T, -D, 0), (X - T, X, -D, 0), (-X + T, X - T, -D, -D + T), (-X + T, X - T, -T, 0)):
        box("Semen", x0 - .02, x1 + .02, TOP, TOP + .06, z0 - .02, z1 + .02, 2.4)
    for o, a, l in (((-X + T, 0, 0), B, D), ((X - T, 0, -D), F, D), ((-X, 0, -D + T), R, W), ((X, 0, -T), L, W)):
        H.sheet("Cat", rect(0, RF - .02, l, TOP), o, a, UP, 7)
box("Semen", -1.0, -.4, RF, RF + .35, -4.6, -4.0, 2.4); box("Kaca", -2.6, -2.0, RF, RF + .06, -2.0, -1.4)                     # a hatch and a skylight
H.toren(-2.2, -4.3 if OLD else -3.4, RF, 1.15 if OLD else 1.0, .55, 1.35); tz = -4.3 if OLD else -3.4; H.pipe([(-1.75, RF + 1.5, tz), (-1.45, RF + 1.5, tz), (-1.45, RF + .06, tz), (-1.45, RF + .06, -D + .3)], .025); H.pipe([(-2.75, RF + 2.2, tz), (-2.98, RF + 2.2, tz), (-2.98, RF + .1, tz)], .022)
box("Semen", -X - .03, X + .03, 0, FL * .9, -D - .03, .0, 2.4, skip="d"); box("Keramik", -X, X, 0, FL, 0, ZF, 2.4, skip="db"); H.floor(-X, X, 0, ZF, FL); H.block(-X, X, -D, 0, 7)
for s in (-1, 1):                                                                              # walls beside the front yard
    x0, x1 = sorted((s * X, s * (X - .13))); box(PM if not OLD else "Cat", x0, x1, 0, 1.75, 0, ZF, 7, skip="db"); box("Semen", x0 - .02, x1 + .02, 1.75, 1.80, 0, ZF + .02, 2.4); H.block(x0, x1, 0, ZF, 1.8)
H.pipe([(X + .05, TOP - .9, -.35), (X + .05, .2, -.35)], .04); H.pipe([(-X - .05, 5.9, -.35), (-X - .05, 3.0, -.35), (-X - .05, 3.0, -.8), (-X - .05, 1.75, -.8)], .03); H.meter(*left, D - .95, 1.35)



if OLD:
    lo = [(fx(-3.0), fx(-.95), FL, 2.45), (fx(.12), fx(.98), FL, 2.50), (fx(1.25), fx(2.25), 1.05, 2.50)]; up = [(fx(-2.45), fx(-1.35), 4.15, 5.40), (fx(-1.10), fx(-.22), 3.40, 5.40), (fx(1.0), fx(2.15), 4.10, 5.25)]
    H.facade(*front, W, TOP, lo + up); H.windows(*front, *up[0], 2); H.doorway(*front, *up[1], panels=2); H.windows(*front, *up[2], 2, .36); H.slab(*front, fx(.85), fx(2.30), 5.36, .38, "Cat"); H.doorway(*front, *lo[1], panels=2, vent=.34); H.windows(*front, *lo[2], 2, .40)
    for i in range(4):                                                                         # folding doors of the garage: glass above, boards below
        a, b = lo[0][0] + i * .5125, lo[0][0] + (i + 1) * .5125; H.windows(*front, a, b, 1.35, 2.45, 2, .36, sill=False, t=.04); H.doorway(*front, a, b, FL, 1.35, panels=1, grip=1 if i % 2 else -1)
    # lower zinc roof on posts
    v = np.array([0, -.55, ZF + .15]); l = float(np.linalg.norm(v)); H.zinc((-X - .12, 2.62, ZF + .15), R, -v / l, W + .24, l); box("Frame", -X, X, 2.52, 2.60, ZF - .10, ZF - .03); [post(x, ZF - .065, 1.75 if abs(x) > 3 else FL, 2.55) for x in (-X + .065, -.02, X - .065)]; [H.rod("Frame", (x, 2.56, ZF - .1), (x, 3.08, .02), .025, 4) for x in (-X + .1, -1.7, 0, 1.7, X - .1)]
    # balcony with its own roof
    BX = .02; box("Cat", -X, BX, 3.17, 3.40, 0, 1.0, 7); [H.bars("Rail", o, a, 0, l_, 3.46, 4.22, .12, mid=(.12,)) for o, a, l_ in (((-X + .04, 0, .95), R, BX + X - .08), ((-X + .04, 0, 0), F, .95), ((BX - .04, 0, .95), B, .95))]
    v = np.array([0, -.42, 1.25]); l = float(np.linalg.norm(v)); H.zinc((-X - .12, 5.52, 1.25), R, -v / l, BX + X + .24, l); box("Frame", -X, BX, 5.42, 5.49, .92, .98); [post(x, .95, 3.40, 5.46, .03) for x in (-X + .04, BX - .04)]
    H.line((-X + .05, 5.10, .80), (BX - .05, 5.10, .80), ((.22, "shirt", 0), (.46, "shirt", 1), (.74, "shirt", 4)), .03)
    H.cooler(*front, fx(2.30), 3.45); H.pipe([(3.15, 3.9, .07), (3.15, 5.3, .07)], .022); H.meter(*front, fx(2.55), 1.60); H.meter(*front, fx(-.65), 1.75)
    # sliding gate on the left, open yard on the right
    H.bars("Rail", (0, 0, ZF - .06), R, -X + .14, -.12, .10, 1.62, .115, mid=(.42, .92)); [H.quad("Rail", (a, .12, ZF - .055), (b, .12, ZF - .055), (b, .72, ZF - .055), (a, .72, ZF - .055), both=True) for a, b in ((-X + .2, -1.75), (-1.68, -.16))]; box("Cat", -.12, .10, 0, 1.75, ZF - .20, ZF, 7, skip="d"); box("Semen", -.14, .12, 1.75, 1.80, ZF - .22, ZF + .02, 2.4); H.block(-X, .10, ZF - .15, ZF, 1.7)
    if not LIGHT:
        H.turned("Biru", (2.95, FL, .45), UP, [(0, .17), (.03, .19), (.34, .19), (.40, .12), (.46, .06), (.50, .06), (.50, 0)], 22); H.pail(1.55, FL, .55, "Biru"); box("White", 2.05, 2.55, FL, FL + .42, .25, .60)
    else:
        H.lathe("Biru", (2.95, FL, .45), [(0, 0), (0, .19), (.36, .19), (.46, .06), (.50, 0)], 8); box("White", 2.05, 2.55, FL, FL + .42, .25, .60)
    # washing on the roof
    q = [(.25, -.45), (X - .3, -.45), (X - .3, -2.7), (.25, -2.7)]; [post(x, z, RF, 8.05, .025) for x, z in q]; [H.rod("Frame", (x, 8.0, -.45), (x, 8.0, -2.7), .02, 4) for x in (.25, X - .3)]; rr = np.random.default_rng(3)
    for z in ((-.45, -1.95) if LIGHT else (-.45, -1.2, -1.95, -2.7)):
        H.line((.25, 7.98, z), (X - .3, 7.98, z), [(t, ("shirt", "trousers", "shirt", "towel")[(i + int(-z * 3)) % 4], int(rr.integers(7))) for i, t in enumerate(np.linspace(.12, .88, 4 if LIGHT else 5))], .05)
    [box("Biru" if i else "Wood", x, x + .5, RF, RF + .26, z, z + .36) for i, (x, z) in enumerate(((.6, -3.5), (1.6, -3.4)))]
else:
    G = "Cat bawah"; lo = [(fx(-2.65), fx(-.65), .75, 2.40), (fx(.25), fx(1.05), FL, 2.35), (fx(1.20), fx(2.20), .95, 2.35)]; up = [(fx(.35), fx(2.15), 3.45, 5.70)]
    H.facade(*front, W, RF + .15, lo + up, low=(G, 99)); H.windows(*front, *lo[0], 3, .40); H.doorway(*front, *lo[1], panels=2); H.windows(*front, *lo[2], 2); H.windows(*front, *up[0], 3, .40, sill=False)
    # the white box that sticks out upstairs, a slab along the roof and the balcony
    zb = .62; wh = [(1.05, 2.45, 4.0, 5.35)]; H.facade((-X, 0, zb), R, 3.45, 0, [], top=rect(0, Y2 - .15, 3.45, RF + .15).difference(rect(1.05, 4.0, 2.45, 5.35)))
    for p, d, e, l_ in (((1.05, 4.0), R, B, 1.4), ((2.45, 4.0), UP, B, 1.35), ((2.45, 5.35), L, B, 1.4), ((1.05, 5.35), (0, -1, 0), B, 1.35)):
        H.sheet("Cat", rect(0, 0, l_, .12), (-X + p[0], p[1], zb), d, e, 7)
    H.windows((-X, 0, zb), R, 1.05, 2.45, 4.0, 5.35, 2, sill=False); H.slab((-X, 0, zb), R, .85, 2.65, 5.45, .32, "Cat"); H.quad(G, (-X + 1.05, Y2 + .1, zb + .012), (-X + 2.45, Y2 + .1, zb + .012), (-X + 2.45, 3.93, zb + .012), (-X + 1.05, 3.93, zb + .012), 7)
    H.sheet("Cat", rect(0, Y2 - .15, zb, RF + .15), (-X, 0, 0), F, UP, 7); H.sheet("Cat", rect(0, Y2 - .15, zb, RF + .15), (-X + 3.45, 0, zb), B, UP, 7); H.quad("Cat", (-X, Y2 - .15, 0), (-X + 3.45, Y2 - .15, 0), (-X + 3.45, Y2 - .15, zb), (-X, Y2 - .15, zb), 7); H.quad("Atap", (-X, RF + .15, zb), (-X + 3.45, RF + .15, zb), (-X + 3.45, RF + .15, 0), (-X, RF + .15, 0), 6)
    b0 = -X + 3.45; box("Cat", b0, X, Y2 - .15, Y2 + .15, 0, zb + .10, 7); box("Cat", b0, X, RF - .10, RF + .15, 0, zb, 7); H.bars("Rail", (0, 0, zb + .02), R, b0 + .05, 2.28, Y2 + .22, 4.25, .12, mid=(.9,)); H.bars("Rail", (2.28, 0, zb + .02), B, 0, zb, Y2 + .22, 4.25, .12)
    for i in range(7):                                                                         # slats of wood before the balcony window
        x = b0 + .35 + i * .22; box("Wood", x - .025, x + .025, 4.30, RF - .10, .42, .50)
    [H.cooler(*front, fx(2.40), y) for y in (5.10, 3.55, 2.42)]; H.pipe([(3.30, 2.9, .07), (3.30, 6.0, .07)], .022)
    # railing round the roof, a hut over the stairs, a dish
    for o, a, l_ in (((-X + .06, 0, zb - .06), R, 3.35), ((b0, 0, zb - .06), R, X - b0 - .06), ((-X + .06, 0, -D + .06), F, D + zb - .12), ((X - .06, 0, zb - .06), B, D + zb - 2.9), ((X - .06, 0, -D + .06), L, W - .12)):
        H.bars("Rail", o, a, 0, l_, RF + .20, 6.98, .15)
    hx, hz0, hz1 = 1.35, -D, -D + 2.8; [H.facade(o, a, w, 0, [], top=rect(0, RF, w, 8.15), low=(G, 99)) for o, a, w in (((hx, 0, hz1), R, X - hx), ((X, 0, hz1), B, hz1 - hz0), ((X, 0, hz0), L, X - hx), ((hx, 0, hz0), F, hz1 - hz0))]; box("Cat", hx - .15, X + .10, 8.15, 8.30, hz0 - .10, hz1 + .25, 7); H.doorway((hx, 0, hz1 + .10), R, .75, 1.6, RF, 8.0, panels=1)
    dx, dy, dz = 1.7, 8.75, hz1 - .5; H.rod("Frame", (dx, 8.3, dz), (dx, 8.78, dz), .03, 6); d_ = unit(np.array([[-.75, .55, .45]]))[0]; H.turned("White", (dx, dy, dz), d_, [(.0, 0), (.02, .16), (.07, .32), (.12, .42), (.135, .42), (.085, .32), (.035, .16), (.015, 0)], 14 if LIGHT else 30); H.rod("Frame", np.array([dx, dy, dz]) - UP * np.array(.4), np.array([dx, dy, dz]) + d_ * .48, .012, 4); H.rod("Grey", np.array([dx, dy, dz]) + d_ * .44, np.array([dx, dy, dz]) + d_ * .56, .035, 6)
    # gates, the wall with the meters and the planter
    H.bars("Rail", (0, 0, ZF - .06), R, -X + .14, .02, .10, 1.72, .10, mid=(.10, .92)); box("Cat", .04, .26, 0, 1.80, ZF - .18, ZF, 7, skip="d"); H.bars("Rail", (0, 0, ZF - .06), R, .28, 1.22, .10, 1.68, .10, mid=(.10, .92)); box("Cat", 1.24, X, 0, 1.75, ZF - .14, ZF, 7, skip="d"); box("Semen", 1.22, X + .02, 1.75, 1.80, ZF - .16, ZF + .02, 2.4); box("Grey", .09, .21, 1.25, 1.42, ZF, ZF + .04)
    [bar("Grey", (0, 0, ZF), R, x, x + .22, 1.22, 1.52, 0, .09) for x in (1.45, 1.78)]; [bar("Black", (0, 0, ZF), R, x + .05, x + .17, 1.36, 1.46, .09, .095) for x in (1.45, 1.78)]; H.block(-X, X, ZF - .15, ZF, 1.75)
    box("Semen", 1.50, X - .08, 0, .42, ZF, ZF + .42, 2.4, skip="db"); H.quad("Soil", (1.54, .425, ZF + .38), (X - .12, .425, ZF + .38), (X - .12, .425, ZF + .04), (1.54, .425, ZF + .04))
    if LIGHT:
        [H.lathe("Hijau", (x, .40, ZF + .21), [(0, .22), (.14, .25), (.26, .14), (.30, 0)], 7) for x in np.linspace(1.75, X - .33, 4)]; M("Hijau", (.10, .22, .06), .9)
    else:
        [H.bush(x, ZF + .21, .40, .19, i, 60) for i, x in enumerate(np.linspace(1.75, X - .33, 5))]
if not LIGHT:
    H.M("Trotoar", image=tiles((168, 166, 160), n=768, cols=6, rows=6, seed=9), rough=.92); M("Kuning", (.72, .46, .08), .7); M("Hitam", (.05, .05, .05), .7); Z1 = ZF + 1.1; box("Trotoar", -X - .1, X + .1, 0, .10, ZF, Z1, 2.4, skip="db"); H.floor(-X - .1, X + .1, ZF, Z1, .10); H.kerb([(-X - .1, Z1), (X + .1, Z1)], ("Kuning", "Hitam"), .16, .12, .5)
H.ends(f"rumah-padat-{sys.argv[2]}", (W + .3, 9.0, D + ZF + 1.1), (0, 0, 9.5))
