"""Village health centre: green hipped roof, gabled entrance, emergency bay with a ramp on the left, waiting veranda on the right.
.036 m to a pixel of the sheet's front view, x = 0 in the middle of the entrance. One can walk in: registration and pharmacy, emergency room, two consulting rooms."""
import sys
from umum import *

H = Public(); H.fl = .48; M, box = H.M, H.box; M("White", (.86, .86, .84), .45, coat=.1)
FL, XL, XR, D, IN, CH = .48, -6.3, 8.9, 7.4, .14, 3.55
YE, SL, OV = 4.05, .66, .6; TALL = 6.8; LIME = (150, 190, 118); front, left, right, back = ((XL, 0, 0), R), ((XL, 0, -D), F), ((XR, 0, 0), B), ((XR, 0, -D), L); W = XR - XL
M("Wall", image=two_tone((236, 236, 230), LIME, 1.72, TALL), rough=.93); M("Inner", image=two_tone((240, 240, 234), (190, 214, 170), 1.55, TALL, seed=4), rough=.9); M("Gable", image=stained((240, 240, 236), 8, amount=0), rough=.93); M("Lime", image=stained(LIME, 7, amount=.3), rough=.9)
M("Concrete", image=stained((160, 160, 156), 5, amount=.45), rough=.92); M("Plinth", image=stained((112, 114, 116), 6, amount=.4), rough=.9); M("Paving", image=stained((172, 168, 158), 12, amount=.8), rough=.95); M("Step", image=tiles((206, 196, 176), seed=9), rough=.6); M("Floor", image=tiles((222, 222, 216), seed=4), rough=.35, coat=.25)
M("Tiles", image=roof_tiles((58, 108, 76)), rough=.8); M("Ridge", image=plaster((52, 96, 68)), rough=.85); M("Frame", (.80, .81, .80), .4, .3); M("Door", image=stained((226, 228, 224), 11, amount=.1), rough=.5); M("Wood", image=wood((150, 108, 70)), rough=.6); M("Top", image=wood((196, 150, 100), seed=9), rough=.45, coat=.2); M("Ceiling", image=stained((248, 248, 244), 6, amount=0), rough=.95)
M("Red", (.62, .03, .03), .5); H.office_looks(); M("Drip", (.80, .88, .92), .2)

# --- yard, floors, steps, ramps ----------------------------------------------------------------------------------------------------------------------
X0, X1, Z0, Z1 = -10.2, 9.7, -D - 2.1, 7.2
box("Paving", X0, X1, -.05, .012, Z0, Z1, 6.8, 2, skip="d"); H.floor(X0, X1, Z0, Z1, .012)
box("Plinth", XL - .05, XR + .05, 0, FL, -D - .05, .0, 3, .9, skip="dt"); H.sheet("Floor", rect(0, 0, W, D), (XL, FL, 0), R, B, 1.8, .9); H.floor(XL, XR, -D, 0, FL)
PX, PZ = 2.35, 2.6
box("Step", -PX, PX, 0, FL, 0, PZ, 1.2, .9, skip="db"); H.floor(-PX, PX, 0, PZ, FL)
for i, h in enumerate((.36, .24, .12)):
    z = PZ + .30 * i; box("Step", -PX, PX, 0, h, z, z + .30, 1.2, .9, skip="db"); H.floor(-PX, PX, z, z + .30, h)
VZ = 1.75; box("Step", PX, XR, 0, FL, 0, VZ, 1.2, .9, skip="db"); H.floor(PX, XR, 0, VZ, FL)
for i, h in enumerate((.32, .16)):
    z = VZ + .30 * i; box("Step", PX, XR - .2, 0, h, z, z + .30, 1.2, .9, skip="db"); H.floor(PX, XR - .2, z, z + .30, h)
def ramp(x0, x1, z0, z1, along, h0, h1):
    """A concrete slope; along x or z it rises from h0 to h1."""
    c = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]; h = [(h0 if x == x0 else h1) if along == "x" else (h0 if z == z0 else h1) for x, z in c]; t = [np.array([x, v, z]) for (x, z), v in zip(c, h)]; n = 4
    H.quad("Concrete", *t, 3); [H.quad("Concrete", np.array([c[i][0], 0, c[i][1]]), np.array([c[(i + 1) % 4][0], 0, c[(i + 1) % 4][1]]), t[(i + 1) % 4], t[i], 3) for i in range(4)]; H.floor(x0, x1, z0, z1, h0, h1, along)
ramp(-6.0, -PX, .25, 1.55, "x", .012, FL); y = lambda x: .012 + (FL - .012) * (x + 6.0) / (6.0 - PX)
for z in (.31, 1.49):
    H.rail([(-6.35, .012, z), (-6.0, .012, z), (-PX - .05, FL, z)], .9, 1.2)
H.rail([(-PX + .06, FL, 1.55), (-PX + .06, FL, 2.25)], .9); [H.rail([(s * (PX - .08), FL, PZ), (s * (PX - .08), .012, PZ + 1.0)], .9) for s in (-1, 1)]
BX, BZ0, BZ1 = -9.6, -4.9, -.7; box("Concrete", BX, XL, 0, FL, BZ0, BZ1, 3, .9, skip="dr"); H.floor(BX, XL, BZ0, BZ1, FL); ramp(BX + .15, XL - .25, BZ1, 1.7, "z", FL, .012)
H.rail([(BX + .10, FL, BZ1 - .35), (BX + .10, FL, BZ0 + .08), (XL - .05, FL, BZ0 + .08)], .95, 1.1)

# --- walls -------------------------------------------------------------------------------------------------------------------------------------------------
fx = lambda x: x - XL; DT, WT, WB = FL + 2.62, 3.02, 1.52
wins = [(-5.2, -3.4), (2.62, 4.4), (6.4, 8.2)]
H.shell("Wall", "Inner", *front, W, [(fx(-1.6), fx(1.6), FL, DT)] + [(fx(a), fx(b), WB, WT) for a, b in wins], .10, CH + .5, IN, TALL); H.solidwall(*front, W, [(fx(-.8), fx(.8))], CH)
for a, b in wins:
    H.triple(*front, fx(a), fx(b), WB, WT)
for a, b in ((-5.35, -3.25),):
    H.slab(*front, fx(a), fx(b), WT + .12, .55)
H.leaves(-.80, .80, FL, 2.15, grip="Rail"); g = lambda *q: H.bar("Frame", *front, *q, -.10, -.02)
for a, b in ((-1.6, -.80), (.80, 1.6)):
    H.panes(*front, fx(a), fx(b), FL, DT, 1, .47, .06, False)
g(fx(-.80), fx(.80), FL + 2.15, FL + 2.21); g(fx(-.80), fx(.80), DT - .06, DT); H.quad("Glass", (-.8, FL + 2.2, -.07), (.8, FL + 2.2, -.07), (.8, DT, -.07), (-.8, DT, -.07))
lz = lambda z: z + D; lw = [(lz(-6.6), lz(-5.4)), (lz(-1.75), lz(-.75))]; UG = (lz(-3.75), lz(-2.15))
H.shell("Wall", "Inner", *left, D, [(*UG, FL, FL + 2.2)] + [(a, b, WB, WT) for a, b in lw], .10, CH + .5, IN, TALL); H.solidwall(*left, D, [UG], CH); [H.triple(*left, a, b, WB, WT) for a, b in lw]; H.pair(("DoorU", "DoorV"), *left, *UG, FL, 2.2)
H.plate("Ugd2", "UNIT GAWAT DARURAT", *left, sum(UG) / 2, FL + 2.38, 1.3, .22, (196, 32, 36), glow=.6)
rw = [(.9, 2.9)]; H.shell("Wall", "Inner", *right, D, [(a, b, WB, WT) for a, b in rw], .10, CH + .5, IN, TALL); H.solidwall(*right, D, [], CH); [H.triple(*right, a, b, WB, WT) for a, b in rw]; H.slab(*right, .75, 3.05, WT + .12, .5); H.cooler(*right, 1.5, 3.22, .85, .56)
for u in (3.7, 4.55):
    H.louvre(np.array(right[0]) + [.05, 0, 0], B, u, u + .7, 2.55, 2.95, "Frame", "Dark")
H.opening(np.array(right[0]) + [.03, 0, 0], B, 5.95, 6.85, FL, FL + 2.1, 0, mat="Door", panels=1, inside=.02); H.slab(*right, 5.8, 7.0, FL + 2.25, .6); box("Concrete", XR, XR + .7, 0, .32, -6.95, -5.85, 3, skip="dl"); box("Concrete", XR + .7, XR + 1.0, 0, .16, -6.95, -5.85, 3, skip="dl"); H.floor(XR, XR + .7, -6.95, -5.85, .32); H.floor(XR + .7, XR + 1., -6.95, -5.85, .16)
bw = [(1.0, 2.6), (12.2, 13.8)]; H.shell("Wall", "Inner", *back, W, [(a, b, WB + .3, WT) for a, b in bw], .10, CH + .5, IN, TALL); H.solidwall(*back, W, [], CH); [H.triple(*back, a, b, WB + .3, WT) for a, b in bw]
RX = 1.9; RZ_ = -D - 1.5                                                                    # the store at the back
H.shell("Wall", "Wall", (RX, 0, RZ_), L, 2 * RX, [(1.1, 2.7, 1.9, WT)], 0, YE, IN, TALL); H.triple((RX, 0, RZ_), L, 1.1, 2.7, 1.9, WT); H.sheet("Wall", rect(0, 0, 1.5, YE), (RX, 0, -D), B, UP, TALL); H.sheet("Wall", rect(0, 0, 1.5, YE), (-RX, 0, RZ_), F, UP, TALL); H.block(-RX, RX, RZ_, -D, YE)
H.sheet("Ceiling", rect(0, 0, W, D), (XL, CH, -D), R, F, 3.4)
H.cooler(*front, fx(-3.05), 3.22, .85, .56); H.cooler(*back, 4.2, 3.0, .85, .56)

# --- roofs ---------------------------------------------------------------------------------------------------------------------------------------------------
YR = H.hip(XL - OV, XR + OV, -D - OV, OV, YE, SL); f_main = lambda y: OV - (y - YE) / SL; b_main = lambda y: -D - OV + (y - YE) / SL
H.cross(0, 3.1, YE, .65, OV, 2.62, 3.0, f_main, wall=3.7); H.cross(0, 2.4, YE, .65, -D - OV, RZ_ + .02, RZ_ - .5, b_main, wall=YE - .2, out=-1)
box("White", -2.75, 2.75, 3.28, 3.72, .0, 2.78, 3); box("Lime", -2.77, 2.77, 3.28, 3.36, .0, 2.80, 3)
for x in (-PX + .25, PX - .25):
    box("Lime", x - .18, x + .18, FL, 3.3, 2.20, 2.56, 3, skip="dt"); H.block(x - .18, x + .18, 2.20, 2.56, 3.3)
im = Image.new("RGB", (1480, 420), (250, 250, 248)); q = ImageDraw.Draw(im); q.rectangle((8, 8, 1471, 411), outline=(24, 92, 56), width=8); q.text((740, 160), "PUSKESMAS", (18, 92, 50), f_(210), "mm"); q.text((740, 330), "PUSAT KESEHATAN MASYARAKAT", (18, 92, 50), f_(76, BOLD), "mm")
box("White", -1.80, 1.80, 3.36, 4.42, 2.74, 2.92); H.print_("Papan", im, (-1.77, 3.39, 2.925), R, 3.54, 1.0); H.emblem((0, 5.02, 2.64), .36, "sehat")
v0, v1, vz = 3.80, 3.10, 2.15; H.slope([(PX + .35, v1, vz), (XR + .35, v1, vz), (XR + .35, v0, .02), (PX + .35, v0, .02)]); H.bar("White", (PX + .35, 0, vz), R, 0, XR - PX, v1 - .13, v1 + .02, -.03, 0); H.quad("White", (PX + .35, v0 - .03, .02), (XR + .35, v0 - .03, .02), (XR + .35, v1 - .03, vz - .02), (PX + .35, v1 - .03, vz - .02)); [H.barge((x, v1, vz), (x, v0, .02), (s, 0, 0), .13) for x, s in ((XR + .35, 1), (PX + .35, -1))]
for x in (5.55, 8.65):
    box("White", x - .12, x + .12, 1.5, 3.13, 1.46, 1.70, 3, skip="dt"); box("Lime", x - .125, x + .125, FL, 1.5, 1.455, 1.705, 3, skip="d"); H.block(x - .12, x + .12, 1.46, 1.70, 3)
box("White", PX, XR, 2.98, 3.14, 1.52, 1.64)
box("White", BX - .1, XL, 3.15, 3.85, BZ0 - .15, BZ1 + .15, 3, skip="r"); box("Concrete", BX + .02, XL, 3.82, 3.86, BZ0 - .03, BZ1 + .03, 3)
for z in (BZ0 + .2, BZ1 - .2):
    box("White", BX + .02, BX + .36, 1.5, 3.2, z - .17, z + .17, 3, skip="dt"); box("Lime", BX + .015, BX + .365, FL, 1.5, z - .175, z + .175, 3, skip="d"); H.block(BX + .02, BX + .36, z - .17, z + .17, 3)
H.plate("Ugd", "UGD / EMERGENCY", (BX, 0, BZ1 + .15), R, 1.75, 3.5, 2.5, .42, (200, 30, 34), glow=.6, z=.03); H.plate("UgdS", "UGD / EMERGENCY", (BX - .1, 0, BZ0 - .15), F, 2.25, 3.5, 2.5, .42, (200, 30, 34), glow=.6, z=.03)

# --- veranda and yard -------------------------------------------------------------------------------------------------------------------------------------------
[H.seats(x, .42, FL, F, 3) for x in (3.55, 7.0)]; H.basin(8.45, .30, FL, F); H.poster("Pos1", *front, fx(4.78), 1.62, 1.25, .86, "JADWAL PELAYANAN", (30, 120, 90), 4, seed=2); H.poster("Pos2", *front, fx(-3.05), 1.75, .62, .86, "CUCI TANGAN", (40, 110, 170), 4, seed=3); H.poster("Pos3", *front, fx(1.78), 2.0, .30, .42, "JAM BUKA", (30, 120, 90), 5, False)
H.flagpole(3.55, 3.6, 6.4, 1.3, .012); H.parking([4.7, 7.1, 9.5], 3.6, 6.6); H.parking([-8.9, -6.4, -3.9], 3.0, 6.3)
[H.planter(a, b, 6.75, 7.1, .012, .38, i + 1, "Concrete", False) for i, (a, b) in enumerate(((-9.9, -7.0), (7.0, 9.5)))]; H.bin(2.72, .3, FL, "Yellow"); H.bin(-6.2 + .0, 2.2, .012, "Dark")

# --- inside ----------------------------------------------------------------------------------------------------------------------------------------------------------
A, C = -2.6, 4.68; zm = -3.75
H.partition((A + .05, 0, 0), B, D, [("DoorA", 2.1, 3.1, 1.6, 0)], FL, CH, TALL); H.partition((C + .05, 0, 0), B, D, [("DoorB", 1.4, 2.35, 1.6, 0), ("DoorC", 5.1, 6.05, 1.6, 0)], FL, CH, TALL); H.partition((C, 0, zm), R, XR - C, [], FL, CH, TALL)
wa, wc = ((A + .05, 0, 0), B), ((C - .05, 0, -D), F); H.plate("RUgd", "RUANG UGD", *wa, 2.6, 2.86, .8, .18, (196, 32, 36)); H.plate("RUmum", "POLI UMUM", *wc, D - 1.88, 2.86, .8, .18); H.plate("RKia", "POLI IBU & ANAK", *wc, D - 5.58, 2.86, .95, .18)
H.counter(-2.1, 2.6, -4.6, FL, ["PENDAFTARAN", "KASIR", "APOTEK"]); [H.computer(x, -4.95, FL + 1.095) for x in (-1.6, .0)]
for x in (-1.9, -.9, .1, 1.1):
    H.rack(x, x + .95, -D + IN + .02, -D + IN + .36, FL, (0, 0, 1), (.10, .48, .86, 1.24, 1.6), 1.95)
im = Image.new("RGB", (900, 300), (12, 16, 20)); q = ImageDraw.Draw(im); q.text((450, 90), "NOMOR ANTREAN", (120, 230, 150), f_(66), "mm"); q.text((450, 205), "A 027   LOKET 1", (255, 90, 70), f_(92), "mm"); box("Black", -.62, 1.12, 2.62, 3.24, -4.92, -4.84); H.print_("Antre", im, (-.58, 2.65, -4.835), R, 1.66, .55, glow=.9); [H.rod("Black", (x, 3.24, -4.88), (x, CH, -4.88), .012, 6) for x in (-.3, .8)]
H.seats(3.15, -1.55, FL, B, 3); H.seats(3.15, -2.75, FL, B, 3); H.seats(-1.75, -1.0, FL, B, 3); [H.tube(x, z, CH) for x in (-1.2, 2.8) for z in (-1.8, -5.6)]
H.bed(-5.95, -5.10, -7.1, -5.15, FL, -1); H.bed(-4.2, -3.35, -7.1, -5.15, FL, -1); H.cabinet(-3.0 - .05, A - .07, -1.55, -.45, FL, 1.8, (-1, 0, 0), "White", glass=True); H.bureau(-4.45, -.95, FL, (0, 0, -1), 1.2, .6); H.chair(-4.45, -.42, FL, B); H.chair(-4.75, -1.65, FL, F); H.computer(-4.2, -.92, FL + .75, (0, 0, 1)); [H.tube(-4.4, z, CH) for z in (-1.8, -5.4)]
for x in (-4.65,):                                                                       # curtain between the beds
    H.rod("Rail", (x, 2.45, -7.2), (x, 2.45, -5.0), .014, 8); t = np.linspace(0, 1, 60); g = np.array([[(x + .035 * np.sin(k * 75), y, -7.2 + 1.1 * k) for k in t] for y in (.75, 1.6, 2.44)]); M("Curtain", image=image((150, 196, 170), noise(256, (30, .04), seed=6)), rough=.9, double=True); H.sheetgrid("Curtain", g)
for x in (-5.0, -3.25):
    H.rod("Rail", (x, FL, -6.9), (x, FL + 1.75, -6.9), .012, 8); H.rod("Rail", (x - .09, FL + 1.72, -6.9), (x + .09, FL + 1.72, -6.9), .008, 6); H.soft("Drip", np.array([x - .08, FL + 1.58, -6.9]), np.array([.09, .20, .035]), .015); H.lathe("Black", (x, FL, -6.9), [(0, 0), (0, .16), (.03, .15), (.04, .02)], 12)
for z0, n_, t in ((-1.0, "a", "MATA & TELINGA"), (-5.0, "b", "TUMBUH KEMBANG")):
    H.bed(XR - 1.05, XR - .25, z0 - 2.35, z0 - .45, FL, -1); H.bureau(6.35, z0 - 1.35 if n_ == "a" else z0 - .7, FL, (-1, 0, 0) if 0 else F, 1.2, .6); zz = z0 - 1.35 if n_ == "a" else z0 - .7; H.chair(6.35, zz - .55, FL, F); H.chair(6.35, zz + .66, FL, B); H.computer(6.65, zz - .02, FL + .75, (0, 0, -1)); H.tube(6.8, z0 - .9, CH); H.poster("Pol" + n_, (C + .05, 0, 0), B, (.35 if n_ == "a" else 4.25), 1.75, .60, .82, t, (30, 120, 90), 4, seed=7 + ord(n_))
H.stock()
H.finish(sys.argv[1], "puskesmas", (X1 - X0, YR + .15, Z1 - Z0), (0, 0, 8.5), use=dict(on="Buka pintu", off="Tutup pintu"), open=True, plain=("Papan", "Tiles", "Ridge", "Ceiling", "Gable", "Ugd", "UgdS", "Pos1", "Pos2"))
