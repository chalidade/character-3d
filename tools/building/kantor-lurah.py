"""Subdistrict office: tiled roof with small gables, cream walls in green timber, a gabled entrance, waiting terrace under corrugated sheet, parking.
.0345 m to a pixel of the sheet's front view, x = 0 in the middle of the entrance. One can walk in: service hall with three counters, the lurah's room, the archive."""
import sys
from umum import *

H = Public(); H.fl = .48; M, box = H.M, H.box
FL, XL, XR, D, IN, CH = .48, -7.55, 7.7, 7.4, .14, 3.55
YE, SL, OV = 4.15, .75, .75; TALL = 6.8; front, left, right, back = ((XL, 0, 0), R), ((XL, 0, -D), F), ((XR, 0, 0), B), ((XR, 0, -D), L); W = XR - XL; CREAM = (232, 220, 186)
M("Wall", image=stained(CREAM, 2, amount=.35), rough=.93); M("Inner", image=two_tone((240, 236, 220), (200, 212, 188), 1.5, TALL, seed=4), rough=.9); M("Gable", image=stained((238, 228, 198), 8, amount=0), rough=.93); M("Timber", image=stained((62, 108, 78), 7, amount=.2), rough=.6, coat=.1)
M("Concrete", image=stained((160, 160, 156), 5, amount=.45), rough=.92); M("Plinth", image=stained((116, 116, 114), 6, amount=.4), rough=.9); M("Paving", image=stained((168, 166, 160), 12, amount=.8), rough=.95); M("Step", image=tiles((186, 186, 180), seed=9), rough=.6); M("Floor", image=tiles((218, 214, 202), seed=4), rough=.35, coat=.25); M("Grass", image=image((92, 128, 58), noise(512, (40, .10), (6, .10), (1, .10), seed=14)), rough=.95)
M("Tiles", image=roof_tiles((180, 90, 56)), rough=.85); M("Ridge", image=plaster((164, 80, 50)), rough=.85); M("Frame", image=stained((58, 104, 74), 9, amount=.15), rough=.5, coat=.15); M("Door", image=wood((148, 100, 62), seed=4), rough=.55, coat=.1); M("Wood", image=wood((132, 88, 54)), rough=.6); M("Top", image=wood((186, 134, 84), seed=9), rough=.45, coat=.2); M("Ceiling", image=stained((248, 246, 238), 6, amount=0), rough=.95)
M("Alu", (.72, .74, .75), .35, .6); M("Zinc", (.52, .55, .57), .45, .5, double=True); H.office_looks()

# --- yard, floors, steps, ramp ---------------------------------------------------------------------------------------------------------------------------
X0, X1, Z0, Z1 = -8.6, 8.8, -D - 2.2, 7.4
box("Paving", X0, X1, -.05, .012, Z0, Z1, 6.8, 2, skip="d"); H.floor(X0, X1, Z0, Z1, .012)
box("Plinth", XL - .06, XR + .06, 0, FL, -D - .06, 0, 3, .9, skip="dt"); H.sheet("Floor", rect(0, 0, W, D), (XL, FL, 0), R, B, 1.8, .9); H.floor(XL, XR, -D, 0, FL)
PX, PZ, VZ = 2.35, 2.6, 1.9
box("Step", -PX, PX, 0, FL, 0, PZ, 1.6, .9, skip="db"); H.floor(-PX, PX, 0, PZ, FL); box("Step", PX, XR, 0, FL, 0, VZ, 1.6, .9, skip="db"); H.floor(PX, XR, 0, VZ, FL)
for i, h in enumerate((.36, .24, .12)):
    z = PZ + .30 * i; box("Step", -PX, PX, 0, h, z, z + .30, 1.6, .9, skip="db"); H.floor(-PX, PX, z, z + .30, h)
H.ramp(-5.75, -PX, .30, 1.60, "x", .012, FL)
for z in (.36, 1.54):
    H.rail([(-6.1 if z > 1 else -5.7, .012, z), (-5.75 + .06, .012, z), (-PX - .05, FL, z)], .9, 1.2)
H.rail([(-PX + .06, FL, 1.6), (-PX + .06, FL, 2.2)], .9); [H.rail([(s * (PX - .08), FL, PZ), (s * (PX - .08), .012, PZ + 1.0)], .9) for s in (-1, 1)]
for i, h in enumerate((.32, .16)):                                                       # steps to the lurah's own door
    box("Concrete", -7.2, -5.85, 0, h, .35 * i, .35 * (i + 1), 3, skip="db"); H.floor(-7.2, -5.85, .35 * i, .35 * (i + 1), h)

# --- walls ------------------------------------------------------------------------------------------------------------------------------------------------
fx = lambda x: x - XL; DT, WT, WB = FL + 2.62, 3.05, 1.50; LD = (-7.0, -6.0); wins = [(-4.3, -2.62), (5.35, 7.05)]
H.shell("Wall", "Inner", *front, W, [(fx(-1.6), fx(1.6), FL, DT), (fx(LD[0]), fx(LD[1]), FL, FL + 2.15)] + [(fx(a), fx(b), WB, WT) for a, b in wins], .10, CH + .6, IN, TALL); H.solidwall(*front, W, [(fx(-.8), fx(.8)), (fx(LD[0]), fx(LD[1]))], CH)
H.leaves(-.80, .80, FL, 2.15, mat="Alu", grip="Rail"); g = lambda *q: H.bar("Alu", *front, *q, -.10, -.02)
for a, b in ((-1.6, -.80), (.80, 1.6)):
    H.panes(*front, fx(a), fx(b), FL, DT, 1, .47, .06, False, "Alu")
g(fx(-.80), fx(.80), FL + 2.15, FL + 2.21); g(fx(-.80), fx(.80), DT - .06, DT); H.quad("Glass", (-.8, FL + 2.2, -.07), (.8, FL + 2.2, -.07), (.8, DT, -.07), (-.8, DT, -.07))
def window(o, a, x0, x1, y0=WB, y1=WT, canopy=True):
    H.triple(o, a, x0, x1, y0, y1)
    for q in ((x0 - .09, x0, y0 - .09, y1 + .09), (x1, x1 + .09, y0 - .09, y1 + .09), (x0, x1, y1, y1 + .09)):
        H.bar("Timber", o, a, *q, 0, .04)
    H.slab(o, a, x0 - .25, x1 + .25, y1 + .16, .5, "Gable") if canopy else None
window(*front, fx(wins[0][0]), fx(wins[0][1])); window(*front, fx(wins[1][0]), fx(wins[1][1]), canopy=False)
H.opening(*front, fx(LD[0]), fx(LD[1]), FL, FL + 2.15, 0, node="DoorA", angle=1.6, hinge=0, panels=2); H.shut(*front, fx(LD[0]), fx(LD[1]), FL + 2.15); H.slab(*front, fx(-7.25), fx(-5.0), 3.02, .55, "Gable")
H.plate("Lurah", "LURAH", *front, fx(-6.5), 2.82, .74, .20, (246, 246, 242), (30, 34, 36)); H.cooler(*front, fx(-5.8), 2.42, .82, .54)
lz = lambda z: z + D; lw = [(lz(-6.3), lz(-4.7)), (lz(-2.6), lz(-1.0))]; rw = [(.9, 2.5)]; bw = [(1.0, 2.6), (12.4, 14.0)]
H.shell("Wall", "Inner", *left, D, [(a, b, WB, WT) for a, b in lw], .10, CH + .6, IN, TALL); [window(*left, a, b) for a, b in lw]; H.solidwall(*left, D, [], CH); H.cooler(*left, 3.35, 2.55, .82, .54); H.cooler(*left, 3.35, .75, .82, .54)
H.shell("Wall", "Inner", *right, D, [(a, b, WB, WT) for a, b in rw], .10, CH + .6, IN, TALL); [window(*right, a, b) for a, b in rw]; H.solidwall(*right, D, [], CH); H.cooler(*right, 3.05, 2.55, .82, .54); [H.louvre((XR + .05, 0, 0), B, u, u + .7, 2.55, 2.95, "Frame", "Dark") for u in (4.1, 4.9)]
H.opening((XR + .03, 0, 0), B, 5.95, 6.85, FL, FL + 2.1, 0, inside=.02)
for x, h in ((XR, .32), (XR + .35, .16)):
    box("Concrete", x, x + .35, 0, h, -6.95, -5.85, 3, skip="dl"); H.floor(x, x + .35, -6.95, -5.85, h)
H.shell("Wall", "Inner", *back, W, [(a, b, WB + .3, WT) for a, b in bw], .10, CH + .6, IN, TALL); [window(*back, a, b, WB + .3) for a, b in bw]; H.solidwall(*back, W, [], CH)
RX, RZ_ = 2.0, -D - 1.5
H.shell("Wall", "Wall", (RX, 0, RZ_), L, 2 * RX, [(1.2, 2.8, 1.9, WT)], 0, YE, IN, TALL); window((RX, 0, RZ_), L, 1.2, 2.8, 1.9, canopy=False); H.sheet("Wall", rect(0, 0, 1.5, YE), (RX, 0, -D), B, UP, TALL); H.sheet("Wall", rect(0, 0, 1.5, YE), (-RX, 0, RZ_), F, UP, TALL); H.block(-RX, RX, RZ_, -D, YE)
def timber(o, a, w, posts, skip):
    """The green posts and rails of a wall; the rail at the sill stops at the openings in `skip`."""
    [H.bar("Timber", o, a, x - .10, x + .10, FL, YE - .1, 0, .06) for x in posts]; H.bar("Timber", o, a, 0, w, 3.72, 3.88, 0, .05); e = [0] + [v for s in skip for v in s] + [w]
    [H.bar("Timber", o, a, p, q, 1.28, 1.41, 0, .045) for p, q in zip(e[::2], e[1::2])]
timber(*front, W, [.10, fx(-5.0), fx(-2.35), fx(2.2), fx(5.0), W - .10], [(fx(LD[0]) - .06, fx(LD[1]) + .06), (fx(-1.6), fx(1.6))]); timber(*left, D, [.10, D / 2, D - .10], []); timber(*right, D, [.10, D / 2, D - .10], [(5.89, 6.91)]); timber(*back, W, [.10, 5.5, 9.9, W - .10], []); timber((RX, 0, RZ_), L, 2 * RX, [.1, 2 * RX - .1], [])
H.sheet("Ceiling", rect(0, 0, W, D), (XL, CH, -D), R, F, 3.4)

# --- roofs --------------------------------------------------------------------------------------------------------------------------------------------------
YR = H.hip(XL - OV, XR + OV, -D - OV, OV, YE, SL, .95, "Timber", vent="Gable"); f_main = lambda y: OV - (y - YE) / SL; b_main = lambda y: -D - OV + (y - YE) / SL
H.cross(0, 3.0, YE, .72, OV, 2.62, 3.05, f_main, "Timber", wall=3.7); H.cross(0, 2.5, YE, .72, -D - OV, RZ_ + .02, RZ_ - .5, b_main, "Timber", wall=YE - .2, out=-1)
box("Gable", -2.75, 2.75, 3.46, 3.72, .06, 2.85, 3)
for x in (-PX + .28, PX - .28):
    box("Gable", x - .16, x + .16, 1.35, 3.48, 2.2, 2.52, 3, skip="dt"); box("Timber", x - .20, x + .20, FL, 1.30, 2.16, 2.56, 3, skip="d"); box("Gable", x - .23, x + .23, 1.30, 1.37, 2.13, 2.59, 3); H.block(x - .2, x + .2, 2.16, 2.56, 3.4)
im = Image.new("RGB", (1480, 370), (250, 250, 248)); q = ImageDraw.Draw(im); q.rectangle((8, 8, 1471, 361), outline=(24, 26, 26), width=8); q.text((740, 145), "KANTOR LURAH MERDEKA", (22, 24, 26), f_(98), "mm"); q.text((740, 275), "KECAMATAN SUKAMAJU  •  KOTA NUSANTARA", (30, 32, 34), f_(58, BOLD), "mm")
H.bar("Black", (0, 0, 2.62), R, -1.72, 1.72, 3.78, 4.62, 0, .04); H.print_("Papan", im, (-1.69, 3.80, 2.665), R, 3.38, .80); H.emblem((0, 5.18, 2.63), .33, "desa")
H.plate("Layanan", "PELAYANAN WARGA", (0, 0, 2.46), R, 0, 3.20, 2.3, .44, (248, 248, 244), (24, 28, 28), z=.03, sub="ADMINISTRASI KEPENDUDUKAN"); [H.rod("Rail", (x, 3.40, 2.46), (x, 3.48, 2.46), .01, 6) for x in (-.9, .9)]; H.block(-1.2, 1.2, 2.44, 2.50, 3.45, 2.95)
v0, v1, vz = 3.52, 3.12, 2.25; run = np.array([0, v0 - v1, .02 - vz]); H.zinc((PX + .30, v1, vz), R, unit(run[None])[0], XR + .25 - PX, float(np.linalg.norm(run)))
for x in (PX + .45, 5.05, XR - .15):
    H.rod("Rail", (x, FL, 1.78), (x, 3.18, 1.78), .035, 10); H.rod("Rail", (x, 3.10, 2.2), (x, 3.46, .06), .022, 8); H.block(x - .05, x + .05, 1.73, 1.83, 3)
[H.rod("Rail", (PX + .35, y - .03, z), (XR + .1, y - .03, z), .025, 8) for z, y in ((2.15, 3.13), (1.1, 3.31), (.08, 3.50))]

# --- terrace and yard ------------------------------------------------------------------------------------------------------------------------------------------
H.seats(3.45, .40, FL, F, 3); H.seats(5.85, .40, FL, F, 4); H.basin(7.32, .75, FL, F); im = H.papers(1.4, .86, 5, (222, 222, 216)); H.bar("Alu", *front, fx(2.62) - .05, fx(4.02) + .05, 1.62, 2.58, 0, .04); H.print_("Umum", im, (2.62, 1.67, .045), R, 1.4, .86); box("Alu", 3.30, 3.34, 1.62, 2.58, .04, .07)
box("Top", 4.38, 4.70, 1.62, 2.06, .06, .22, .5); box("Wood", 4.35, 4.73, 2.06, 2.10, .05, .26, .5); box("Black", 4.44, 4.64, 1.95, 1.97, .22, .224); H.plate("Saran", "KOTAK SARAN", (4.54, 0, .22), R, 0, 1.80, .24, .09, (250, 248, 240), (60, 40, 24), z=.004)
H.plate("Loket", "PELAYANAN", *front, fx(6.2), 3.02 + .22, .95, .20, (248, 248, 244), (24, 28, 28)); H.poster("Pos1", *front, fx(-2.12), 1.62, .42, .62, "SYARAT KTP", (196, 60, 40), 6, False); H.poster("Pos2", *front, fx(1.72), 1.62, .42, .62, "JAM LAYANAN", (196, 60, 40), 6, False)
K = ("Black", "Yellow")
def verge(x0, x1, z0, z1):
    """A strip of grass in a black and yellow kerb."""
    H.sheet("Grass", rect(0, 0, x1 - x0, z1 - z0), (x0, .10, z1), R, B, 1.6, .9); H.kerb([(x0, z0), (x0, z1), (x1, z1), (x1, z0), (x0, z0)], K, .14, .14, .45); H.block(x0, x1, z0, z1, .14)
verge(-8.4, -2.9, 2.35, 2.95); verge(-2.95, -2.45, 3.05, 6.6); verge(2.45, 2.95, 3.05, 6.6); verge(2.7, 8.5, 2.35, 2.95)
H.flagpole(3.80, 3.72, 6.8, 1.3, .012); H.parking([4.55, 6.5, 8.45], 3.2, 6.6, stop="Black"); H.parking([-8.4, -6.6, -4.8, -3.0], 3.2, 6.6, stop="Black"); [H.bush(x, 2.65, .10, .20, i, 40) for i, x in enumerate((-8.0, -6.6, -5.2, -3.6, 6.4, 7.4, 8.1))]

# --- inside ---------------------------------------------------------------------------------------------------------------------------------------------------------
A, C = -4.72, 4.95
H.partition((A + .05, 0, 0), B, D, [("DoorB", 4.6, 5.55, 1.6, 0)], FL, CH, TALL); H.partition((C + .05, 0, 0), B, D, [("DoorC", 5.3, 6.25, 1.6, 0)], FL, CH, TALL)
H.plate("RLurah", "RUANG LURAH", (A + .05, 0, 0), B, 5.08, 2.86, .85, .18); H.plate("RArsip", "ARSIP & PELAYANAN", (C - .05, 0, -D), F, D - 5.78, 2.86, 1.0, .18)
H.counter(-3.0, 3.4, -4.5, FL, ["KTP & KK", "SURAT PENGANTAR", "PENGADUAN"]); [H.computer(x, -4.86, FL + 1.095) for x in (-2.2, 0., 2.1)]; [H.chair(x, -5.75, FL, F) for x in (-2.0, .2, 2.3)]
for i, (x, t) in enumerate(((-1.93, "LOKET 1"), (.2, "LOKET 2"), (2.33, "LOKET 3"))):
    box("Black", x - .5, x + .5, 2.58, 2.86, -4.86, -4.80); H.plate("L%d" % i, t, (0, 0, -4.80), R, x, 2.72, .92, .22, (12, 16, 20), (255, 110, 70), glow=.8, z=.004); [H.rod("Black", (x + s * .4, 2.86, -4.83), (x + s * .4, CH, -4.83), .010, 6) for s in (-1, 1)]
[H.cabinet(x, x + .98, -D + IN + .01, -D + IN + .42, FL, 1.9, F, "Wood", glass=i % 2 == 0) for i, x in enumerate((-2.6, -1.6, .6, 1.6))]; H.emblem((0, 2.72, -D + IN + .01), .30, "desa")
[H.seats(x, z, FL, B, 3) for x in (-2.6, 2.9) for z in (-1.35, -2.6)]; [H.tube(x, z, CH) for x in (-2.2, 2.4) for z in (-1.8, -5.4)]
ox = -6.35; H.bureau(ox, -5.9, FL, F, 1.7, .8); H.chair(ox, -6.6, FL, F); H.chair(ox - .4, -5.05, FL, B); H.chair(ox + .4, -5.05, FL, B); H.computer(ox + .5, -5.9, FL + .75, B); H.plate("Nama", "LURAH MERDEKA", (0, 0, -5.60), R, ox - .25, FL + .83, .42, .10, (60, 36, 20), (244, 214, 130), z=.02); H.emblem((ox, 2.55, -D + IN + .01), .30, "desa"); [H.tube(ox, z, CH) for z in (-1.8, -5.4)]
x = ox - .95                                                                              # a flag on a stand behind the desk
H.rod("Top", (x, FL, -7.0), (x, FL + 2.0, -7.0), .016, 8); H.lathe("Gold", (x, FL + 2.0, -7.0), [(0, 0), (0, .02), (.06, .012), (.10, 0)], 10); H.lathe("Black", (x, FL, -7.0), [(0, 0), (0, .15), (.05, .13), (.07, .02)], 16); M("Bendera", image=FLAG, rough=.85, double=True)
t = np.linspace(0, 1, 14); g = np.array([[(x + .03 + .16 * k + .02 * np.sin(k * 20), FL + 1.92 - .62 * v - .25 * k, -7.0 + .035 * np.sin(k * 17 + v)) for k in t] for v in np.linspace(1, 0, 6)]); H.sheetgrid("Bendera", g, .5)
H.soft("Seat2", np.array([-7.05, FL + .28, -2.2]), np.array([.72, .34, 1.7]), .07); H.soft("Seat2", np.array([-7.30, FL + .60, -2.2]), np.array([.22, .56, 1.7]), .07); M("Seat2", image=image((96, 66, 46), noise(256, (30, .05), (4, .03), seed=5)), rough=.5, coat=.2); [H.info["seats"].append([-6.95, FL, z, 1.571]) for z in (-2.6, -1.8)]; H.block(-7.4, -6.7, -3.05, -1.35, FL + .45); H.P(-6.2, -5.65, FL + .38, FL + .42, -2.75, -1.65, along="z", mat="Top"); [H.P(x, x + .05, FL, FL + .38, z, z + .05, along="y", mat="Wood") for x in (-6.15, -5.75) for z in (-2.7, -1.75)]; H.block(-6.2, -5.65, -2.75, -1.65, FL + .42)
[H.cabinet(XR - .60, XR - IN - .02, z, z + .95, FL, 1.9, (-1, 0, 0), "Grey") for z in (-5.4, -4.4)]; H.bureau(6.25, -1.5, FL, F, 1.4, .65); H.chair(6.25, -2.1, FL, F); H.computer(6.55, -1.5, FL + .75, B); H.chair(5.9, -.72, FL, B); [H.tube(6.3, z, CH) for z in (-1.8, -5.2)]
r = np.random.default_rng(4)
for z in (-5.3, -4.9, -4.2):                                                                # bundles of files
    for i in range(3):
        h = FL + 1.9 + .07 * i; H.P(7.15, 7.48, h, h + .065, z, z + .26, along="z", mat=("Top", "White", "Line")[int(r.integers(3))])
H.finish(sys.argv[1], "kantor-lurah", (X1 - X0, YR + .15, Z1 - Z0), (0, 0, 8.5), use=dict(on="Buka pintu", off="Tutup pintu"), open=True, plain=("Papan", "Tiles", "Ridge", "Ceiling", "Gable", "Umum", "Pos1", "Pos2", "Layanan"))
