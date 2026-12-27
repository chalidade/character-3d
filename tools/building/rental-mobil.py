"""Car rental: a small office with a blue and yellow sign, and a carport on steel trusses for two cars. `slots` says where the cars stand.
.0215 m to a pixel of the sheet's front view. One can walk into the office; `use()` opens and shuts its glass doors."""
import sys
from umum import *

H = Public(); FL = H.fl = .16; M, box = H.M, H.box; XL, XR, D, IN, CH, HT = -5.6, -.4, 5.2, .14, 3.0, 4.45; W = XR - XL; TALL = 6.8
front, left, right, back = ((XL, 0, 0), R), ((XL, 0, -D), F), ((XR, 0, 0), B), ((XR, 0, -D), L); fx = lambda x: x - XL
M("Wall", image=stained((230, 222, 206), 2, amount=.5), rough=.93); M("Inner", image=stained((240, 238, 230), 4, amount=.15), rough=.9); M("Fence", image=stained((178, 170, 158), 8, amount=.7), rough=.95); M("Ceiling", image=stained((248, 246, 240), 6, amount=0), rough=.95)
M("Concrete", image=stained((158, 156, 150), 5, amount=.6), rough=.93); M("Asphalt", image=stained((112, 114, 116), 12, amount=.5), rough=.96); M("Step", image=tiles((196, 192, 182), seed=9), rough=.7); M("Floor", image=tiles((222, 220, 212), seed=4), rough=.3, coat=.3); M("Zinc", image=image((158, 166, 172), noise(512, (40, .04), (6, .03), seed=3)), rough=.42, metal=.55, double=True)
M("Frame", (.55, .57, .59), .35, .7); M("Truss", (.36, .39, .42), .45, .5); M("Bars", (.10, .11, .12), .5, .5); M("Wood", image=wood((132, 88, 54)), rough=.6); M("Top", image=wood((186, 134, 84), seed=9), rough=.45, coat=.2); M("Blue", (.02, .10, .33), .45); H.lamp("Wall lamp", (.95, .90, .78), (1, .86, .60), 2.4); H.office_looks()

# --- ground ------------------------------------------------------------------------------------------------------------------------------------------------
X0, X1, Z0, Z1 = -6.8, 6.2, -5.8, 4.1
box("Asphalt", X0, X1, 0, .03, Z0, Z1, 5, 1.5, skip="d"); H.floor(X0, X1, Z0, Z1, .03); box("Step", XL - .05, XR + .05, 0, FL, -D - .05, 1.15, 1.6, .9, skip="d"); H.floor(XL - .05, XR + .05, -D, 1.15, FL); H.sheet("Floor", rect(0, 0, W, D), (XL, FL + .003, 0), R, B, 1.8, .9)
K = ("Red", "White"); M("Red", (.62, .08, .06), .7); box("Step", X0, 1.0, .03, .13, 3.0, Z1, 1.6, .9, skip="d"); H.floor(X0, 1.0, 3.0, Z1, .13); H.kerb([(X0, 3.0), (X0, Z1), (.98, Z1)], K, .16, .17, .62); H.ramp(1.0, 5.6, 3.0, Z1, "z", .035, .02); H.kerb([(5.62, Z1), (X1, Z1)], K, .16, .17, .62); box("Step", 5.62, X1, .03, .13, 3.0, Z1, 1.6, .9, skip="d")
H.parking([-5.3, -3.35, -1.4], 1.32, 3.0, .035); H.parking([.1, 2.75, 5.4], -5.1, 2.9, .035)

# --- the wall round the plot --------------------------------------------------------------------------------------------------------------------------------------
for x0, x1, z0, z1 in ((X0, X1, Z0, Z0 + .14), (X0, X0 + .14, Z0 + .14, -.5), (X1 - .14, X1, Z0 + .14, -.5)):
    box("Fence", x0, x1, 0, 1.95, z0, z1, 5, .7, skip="d"); box("Concrete", x0 - .03, x1 + .03, 1.95, 2.02, z0 - .03, z1 + .03, 3); H.block(x0, x1, z0, z1, 2)

# --- the office --------------------------------------------------------------------------------------------------------------------------------------------------
DA, DB, WA, WB_, TY, TT = -4.95, -3.35, -3.25, -.95, FL + 2.12, FL + 2.48; lw = (2.55, 3.95)
H.shell("Wall", "Inner", *front, W, [(fx(DA), fx(DB), FL, TT), (fx(WA), fx(WB_), FL + .72, TT)], .1, HT, IN, TALL); H.solidwall(*front, W, [(fx(DA), fx(DB))], HT)
H.leaves(DA + .03, DB - .03, FL, 2.1, grip="Rail"); H.panes(*front, fx(WA), fx(WB_), FL + .72, TT, 1, .36, .06); g = lambda *q: H.bar("Frame", *front, *q, -.10, -.02)
[g(fx(a), fx(b), c, d) for a, b, c, d in ((DA, DB, TY, TY + .06), (DA, DB, TT - .05, TT), (DA, DA + .04, FL, TT), (DB - .04, DB, FL, TT), ((DA + DB) / 2 - .025, (DA + DB) / 2 + .025, TY, TT), (-2.5, -2.45, TT - .36, TT), (-1.75, -1.70, TT - .36, TT))]; H.quad("Glass", (DA, TY, -.07), (DB, TY, -.07), (DB, TT, -.07), (DA, TT, -.07))
H.shell("Wall", "Inner", *left, D, [(*lw, 1.05, 2.45)], .1, HT, IN, TALL); H.triple(*left, *lw, 1.05, 2.45); H.solidwall(*left, D, [], HT); H.slab(*left, lw[0] - .2, lw[1] + .2, 2.58, .45, "Wall"); [H.bar("Bars", *left, u, u + .018, 1.07, 2.43, .02, .04) for u in np.arange(lw[0] + .06, lw[1], .115)]; [H.bar("Bars", *left, *lw, y, y + .03, .015, .035) for y in (1.12, 1.72, 2.36)]
H.shell("Wall", "Inner", *right, D, [], .1, HT, IN, TALL); H.solidwall(*right, D, [], HT); H.shell("Wall", "Inner", *back, W, [], .1, HT, IN, TALL); H.solidwall(*back, W, [], HT)
box("Concrete", XL + IN, XR - IN, HT - .32, HT - .30, -D + IN, -IN, 3, skip="fblrd"); H.sheet("Ceiling", rect(0, 0, W, D), (XL, CH, -D), R, F, 3.4)
for x0, x1, z0, z1 in ((XL - .04, XR + .04, -IN - .04, .04), (XL - .04, XR + .04, -D - .04, -D + IN + .04), (XL - .04, XL + IN + .04, -D + IN + .04, -IN - .04), (XR - IN - .04, XR + .04, -D + IN + .04, -IN - .04)):
    box("Wall", x0, x1, HT, HT + .10, z0, z1, 4, .9)
box("White", -1.7, -1.0, HT - .30, HT + .16, -4.6, -3.9)
im = Image.new("RGB", (2048, 356), (22, 70, 150)); q = ImageDraw.Draw(im); q.rectangle((0, 238, 2048, 356), fill=(250, 200, 48)); q.text((1024, 124), "RENTAL MOBIL", (252, 204, 60), f_(206), "mm"); q.text((1024, 298), "Sewa Mobil Harian  •  Bulanan  •  Dengan / Tanpa Sopir", (24, 28, 36), f_(66, BOLD), "mm")
box("Blue", XL - .02, XR + .02, 3.38, 4.30, .0, .15, skip="b"); H.print_("Papan", im, (XL + .0, 3.40, .154), R, W, .885)
for x in (-4.4, -1.6):                                                                       # floodlights over the sign
    H.bent("Truss", [(x, 4.32, .10), (x, 4.62, .14), (x, 4.72, .40), (x, 4.66, .55)], .016, 7, step=.05); box("Truss", x - .11, x + .11, 4.56, 4.66, .48, .62); box("Wall lamp", x - .09, x + .09, 4.548, 4.56, .49, .61)
run = np.array([0, .40, -1.45]); H.zinc((XL - .05, 2.88, 1.45), R, unit(run[None])[0], W + .10, float(np.linalg.norm(run))); H.bar("Truss", (XL - .05, 0, 1.45), R, 0, W + .10, 2.78, 2.87, -.04, 0)
for x in (XL + .10, -3.0, XR - .10):
    H.rod("Truss", (x, 2.84, 1.40), (x, 3.22, .05), .024, 8); H.rod("Truss", (x, 2.45, .02), (x, 2.92, 1.05), .024, 8); H.bar("Truss", (x, 0, 0), R, -.04, .04, 2.35, 3.25, 0, .03)
for x in (-5.3, -.68):
    box("Bars", x - .05, x + .05, 1.72, 2.02, 0, .05); box("Wall lamp", x - .045, x + .045, 1.76, 1.98, .05, .14); box("Bars", x - .055, x + .055, 1.98, 2.02, .05, .15); box("Bars", x - .055, x + .055, 1.73, 1.76, .05, .15)
H.cooler(*left, 1.15, 2.28, .92, .62); H.bent("Grey", [(XL - .04, 3.3, -4.75), (XL - .04, 1.9, -4.75), (XL - .04, 1.55, -4.55), (XL - .04, .2, -4.55)], .022, 8, step=.1); H.bar("Grey", *left, .46, .84, 1.25, 1.75, 0, .13); H.bar("Grey", *left, 4.45, 4.72, 1.72, 2.15, 0, .12); H.bent("Grey", [(XL - .05, 2.15, -.60), (XL - .05, 3.6, -.60), (XL - .05, 3.7, -.5), (XL - .05, 3.7, -.05)], .02, 8, step=.05); H.bar("White", *left, 4.50, 4.67, 1.92, 2.08, .12, .125)

# --- carport -------------------------------------------------------------------------------------------------------------------------------------------------------
cx0, cx1, cz0, cz1 = -.22, 5.85, -5.35, 1.35; ry = lambda z: 3.28 + .52 * (z - cz0) / (cz1 - cz0); run = np.array([0, ry(cz0) - ry(cz1), cz0 - cz1]); b_ = unit(run[None])[0]
H.zinc((cx0, ry(cz1) + .06, cz1), R, b_, cx1 - cx0, float(np.linalg.norm(run))); px, pz = (.02, 5.62), (-4.95, .75)
for x in px:
    for z in pz:
        box("Truss", x - .05, x + .05, .05, ry(z) - .02, z - .05, z + .05); box("Concrete", x - .17, x + .17, .03, .24, z - .17, z + .17, 3); H.block(x - .12, x + .12, z - .12, z + .12, 3.2)
def truss(p, q, n, h=.30):
    p, q = np.array(p, float), np.array(q, float); u = np.array(UP) * h; H.rod("Truss", p, q, .026, 8); H.rod("Truss", p - u, q - u, .026, 8); e = [p + (q - p) * k / n for k in range(n + 1)]
    for k in range(n):
        a, b = (e[k], e[k + 1] - u) if k % 2 else (e[k] - u, e[k + 1]); H.rod("Truss", a, b, .015, 6); H.rod("Truss", e[k], e[k] - u, .015, 6)
    H.rod("Truss", e[-1], e[-1] - u, .015, 6)
for z in (*pz, (pz[0] + pz[1]) / 2):
    truss((cx0 + .05, ry(z), z), (cx1 - .05, ry(z), z), 12)
for x in px:
    truss((x, ry(cz0 + .1), cz0 + .1), (x, ry(cz1 - .1), cz1 - .1), 12)
for z in np.linspace(cz0 + .15, cz1 - .1, 8):
    H.rod("Truss", (cx0, ry(z) + .035, z), (cx1, ry(z) + .035, z), .018, 6)
[H.tube(x, -2.1, ry(-2.1) - .30, along="z") for x in (1.4, 4.1)]; H.info["slots"] = [[1.42, .03, -1.7, 0], [4.08, .03, -1.7, 0]]

# --- roll-up banner -----------------------------------------------------------------------------------------------------------------------------------------------------
im = Image.new("RGB", (600, 1500), (250, 250, 248)); q = ImageDraw.Draw(im); q.polygon([(0, 0), (600, 0), (600, 420), (0, 520)], fill=(250, 200, 48)); q.polygon([(0, 1240), (600, 1100), (600, 1500), (0, 1500)], fill=(22, 70, 150))
for i, t in enumerate(("RENTAL", "MOBIL")):
    q.text((300, 130 + i * 150), t, (22, 60, 130), f_(136), "mm")
for i, t in enumerate(("Sewa harian,", "bulanan", "Lepas kunci", "Dengan sopir")):
    q.text((90, 590 + i * 92), t, (28, 32, 40), f_(66, BOLD), "lm"); q.ellipse((44, 580 + i * 92, 66, 602 + i * 92), fill=(28, 32, 40)) if i != 1 else None
q.polygon([(60, 1240), (90, 1170), (190, 1150), (270, 1060), (440, 1060), (510, 1150), (545, 1180), (545, 1260), (60, 1260)], fill=(244, 245, 247), outline=(60, 64, 70)); q.polygon([(215, 1148), (280, 1080), (345, 1080), (345, 1148)], fill=(70, 86, 100)); q.polygon([(360, 1080), (430, 1080), (482, 1148), (360, 1148)], fill=(70, 86, 100)); [(q.ellipse((x - 46, 1214, x + 46, 1306), fill=(30, 32, 34)), q.ellipse((x - 24, 1236, x + 24, 1284), fill=(190, 194, 198))) for x in (160, 440)]
bx, bz = -6.05, 2.35; t = .35; a_ = np.array([np.cos(t), 0, -np.sin(t)]); n_ = np.cross(a_, UP); o = np.array([bx, .06, bz]); H.print_("Banner", im, o - a_ * .36 + np.array(UP) * .08, a_, .72, 1.8); H.print_("Banner2", im, o + a_ * .36 - n_ * .006 + np.array(UP) * .08, -a_, .72, 1.8); H.bar("Metal", o - a_ * .40 - [0, o[1], 0], a_, 0, .80, .05, .14, -.07, .07); H.bar("Metal", o - a_ * .37 - [0, o[1], 0], a_, 0, .74, 1.94, 1.97, -.015, .015); [H.bar("Bars", o + a_ * e - [0, o[1], 0], a_, -.02, .02, .031, .05, -.20, .20) for e in (-.25, .25)]; H.block(bx - .4, bx + .4, bz - .2, bz + .2, 1.9)

# --- inside ----------------------------------------------------------------------------------------------------------------------------------------------------------------
dx, dz = -1.75, -2.75; H.bureau(dx, dz, FL, F, 1.7, .75); H.chair(dx, dz - .68, FL, F); H.computer(dx - .45, dz + .02, FL + .75, (.35, 0, -.94)); [H.chair(x, dz + .85, FL, B) for x in (dx - .4, dx + .4)]
box("White", dx + .15, dx + .42, FL + .75, FL + .765, dz - .12, dz + .20); box("Line", dx + .44, dx + .70, FL + .75, FL + .762, dz - .10, dz + .22); H.rod("Blue", (dx + .5, FL + .77, dz), (dx + .62, FL + .77, dz + .10), .005, 5); box("Bars", dx + .60, dx + .76, FL + .75, FL + .80, dz - .30, dz - .10)
# the board with the keys, on the right wall
o, a = (XR - IN, 0, -D), F; u = 3.1; H.bar("Wood", o, a, u, u + 1.15, 1.38, 2.18, 0, .035); [H.bar("Wood", o, a, *q, 0, .08) for q in ((u - .04, u, 1.34, 2.22), (u + 1.15, u + 1.19, 1.34, 2.22), (u, u + 1.15, 1.34, 1.38), (u, u + 1.15, 2.18, 2.22))]; r = np.random.default_rng(3)
for j in range(3):
    for i in range(7):
        x, y = u + .13 + i * .148, 2.08 - j * .25; H.bar("White", o, a, x - .03, x + .03, y, y + .035, .035, .04)
        if r.random() < .8:
            H.bar("Metal", o, a, x - .004, x + .004, y - .05, y, .045, .055); H.bar("Bars", o, a, x - .018, x + .018, y - .10, y - .045, .042, .062); H.bar("Metal", o, a, x - .008, x + .008, y - .16, y - .10, .048, .054)
H.plate("Kunci", "KUNCI UNIT", o, a, u + .575, 2.36, .6, .13, (22, 70, 150)); H.cabinet(XL + IN + .02, XL + IN + .44, -4.95, -3.95, FL, 1.35, (1, 0, 0), "Grey"); H.seats(-4.85 + .4, -4.72, FL, F, 3); H.palm(-3.1, -4.75, FL, .95, 13, rad=.18, seed=4)
H.poster("Tarif", *back, 1.15, 1.45, .8, 1.05, "DAFTAR TARIF", (22, 70, 150), 7, seed=4); H.poster("Syarat", *back, 2.25, 1.55, .6, .85, "SYARAT SEWA", (220, 150, 20), 6, False); [H.tube(x, -2.4, CH) for x in (-4.3, -1.8)]
H.finish(sys.argv[1], "rental-mobil", (X1 - X0, HT + .3, Z1 - Z0), (0, 0, 6.2), use=dict(on="Buka pintu", off="Tutup pintu"), open=True, plain=("Papan", "Ceiling", "Banner", "Banner2", "Zinc", "Tarif", "Syarat"))
