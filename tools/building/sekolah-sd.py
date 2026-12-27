"""Village primary school: one long tiled gable roof over a veranda, cream and red walls, green doors, a gabled entrance with steps, flagpole, notice board, planters.
.033 m to a pixel of the sheet's front view. One can walk in: two classrooms, the teachers' room and the sick bay; `use()` opens and shuts the doors, `seats` are the benches."""
import sys
from umum import *

H = Public(); H.fl = .48; M, box, r = H.M, H.box, H.r
FL, HW, D, IN, CH, ZF = .48, 8.1, 6.0, .14, 3.5, 1.6                                      # floor, half width, depth, thickness of walls, ceiling, edge of the veranda
YE, YR, RZ, ZE = 3.66, 6.6, -3.0, 1.95                                                    # eaves, ridge and where they are; ZE: how far the roof reaches in front
RED = (150, 58, 50); TALL = 6.8; sl = (YR - YE) / (ZE - RZ); ZB = 2 * RZ - ZE; roof = lambda z: YR - abs(z - RZ) * sl
M("Wall", image=two_tone((222, 208, 176), RED, 1.68, TALL), rough=.93); M("Inner", image=two_tone((232, 226, 206), (150, 176, 150), 1.55, TALL, seed=4), rough=.93); M("Red", image=stained(RED, 7, amount=.4), rough=.9)
M("Concrete", image=stained((158, 156, 150), 5, amount=.5), rough=.92); M("Floor", image=tiles((206, 202, 190), seed=4), rough=.4, coat=.2); M("Tiles", image=roof_tiles((172, 82, 54)), rough=.85); M("Ridge", image=plaster((156, 72, 48)), rough=.85)
M("Frame", image=stained((46, 112, 72), 9, amount=.25), rough=.55, coat=.15); M("Door", image=stained((58, 128, 82), 11, amount=.25), rough=.55, coat=.15); M("Wood", image=wood((132, 88, 54)), rough=.7); M("Top", image=wood((186, 134, 84), seed=9), rough=.5, coat=.15); M("Ceiling", image=stained((246, 245, 238), 6, amount=0, dirt=0), rough=.95)
M("Cream", image=stained((222, 208, 176), 3, amount=.25), rough=.9); M("Gable", image=stained((226, 213, 182), 8, amount=0, dirt=0), rough=.93); M("Badge", (.05, .22, .50), .5); M("Gold", (.80, .58, .16), .45); M("Blue", (.10, .14, .22), .5); M("Yellow", (.80, .56, .10), .5); M("Metal", (.62, .62, .62), .35, .7); M("Grey", (.50, .50, .50), .5)

# --- ground, veranda, steps ------------------------------------------------------------------------------------------------------------------------
X0, X1, KZ = -HW - .55, HW + .55, 3.05                                                    # the paved yard strip in front
box("Concrete", X0, X1, 0, .10, -D - .55, 0, 2.6, .9, skip="d"); box("Concrete", X0, X1, 0, .10, 0, KZ, 2.6, .9, skip="db"); H.floor(X0, X1, -D - .55, KZ, .10)
box("Concrete", -HW - .06, HW + .06, .10, FL, .0, ZF, 2.6, .9, skip="dtb"); H.sheet("Floor", rect(0, 0, 2 * HW + .12, ZF), (-HW - .06, FL, ZF), R, B, 1.6, .9); H.floor(-HW - .06, HW + .06, -D, ZF, FL); H.sheet("Floor", rect(0, 0, 2 * HW, D), (-HW, FL + .002, 0), R, B, 1.6, .9)
SX = 2.0
for i, h in enumerate((.36, .23)):
    z1 = ZF + .30 * (i + 1); box("Concrete", -SX, SX, .10, h, ZF, z1, 2.6, .9, skip="db"); H.floor(-SX, SX, ZF, z1, h)
H.kerb([(X0, -D - .55), (X0, KZ), (-SX - .15, KZ)]); H.kerb([(SX + 1.7, KZ), (X1, KZ), (X1, -D - .55)])

# --- walls with doors and windows ------------------------------------------------------------------------------------------------------------------
W = 2 * HW; front, right = ((-HW, 0, 0), R), ((HW, 0, 0), B); at = lambda x: x + HW; DT, WT = 3.18, 3.18
doors = [("DoorA", -7.36, -6.37, 1.9, 0), ("DoorB", -1.49, -.50, 1.9, 0), ("DoorC", .50, 1.49, -1.9, 1), ("DoorD", 6.28, 7.30, 1.9, 0)]
wins = [(-6.02, -5.20, 1), (-4.35, -2.25, 2), (2.15, 4.25, 2)]
H.shell("Wall", "Inner", *front, W, [(at(a), at(b), FL, DT) for _, a, b, _, _ in doors] + [(at(a), at(b), 1.70, WT) for a, b, _ in wins], .10, CH, IN, TALL)
for n_, a, b, g, h in doors:
    H.opening(*front, at(a), at(b), FL, DT, .48, node=n_, angle=g, hinge=h, mat="White" if n_ == "DoorD" else "Door", panels=2 if n_ != "DoorD" else 1)
for a, b, k in wins:
    H.opening(*front, at(a), at(b), 1.70, WT, .48, cols=k)
bw = [(1.3, 3.0), (4.2, 5.7), (9.0, 10.6), (12.2, 14.0)]                                   # windows at the back, measured from the right
H.shell("Wall", "Inner", (HW, 0, -D), L, W, [(a, b, 1.75, 2.95) for a, b in bw], .10, CH, IN, TALL); [H.opening((HW, 0, -D), L, a, b, 1.75, 2.95, .40, cols=2) for a, b in bw]
H.shell("Wall", "Inner", (-HW, 0, -D), F, D, [], .10, CH, IN, TALL); H.shell("Wall", "Inner", *right, D, [], .10, CH, IN, TALL)
H.opening((HW + .07, 0, 0), B, 4.75, 5.65, .12, 2.75, 0, mat="Wood", panels=2, inside=.02)                         # the store's back door stays shut
for s, o, a in ((-1, (-HW, 0, -D), F), (1, (HW, 0, 0), B)):                               # gable ends, with vents
    o_, a_ = np.array(o, float), np.array(a, float); u = lambda z: (z + D) if s < 0 else -z; pts = [(u(-D), CH), (u(ZE - .06), CH), (u(ZE - .06), roof(ZE - .06) - .05), (u(RZ), YR - .05), (u(-D), roof(-D) - .05)]
    H.sheet("Wall", Polygon(pts), o_, a, UP, TALL); [H.louvre(o_ + np.cross(a_, UP) * .06, a, u(RZ) + e - .33, u(RZ) + e + .33, 4.55, 5.35, "White", "Black", .05, .05, .09) for e in (-.38, .38)]
for x, z0, z1 in ((-1.95, -D, 0), (0, -D, 0), (5.55, -D, 0)):                             # inner walls
    H.shell("Inner", "Inner", (x + .05, 0, z1 - .05), B, z1 - z0 - .10, [], .10, CH, .10, TALL); H.block(x - .05, x + .05, z0, z1, CH)
H.sheet("Ceiling", rect(0, 0, W, D + ZE - .04), (-HW, CH, -D), R, F, 3.4)
e = [-HW] + [v for _, a, b, _, _ in doors for v in (a, b)] + [HW]; [H.block(a, b, -IN, .02, CH) for a, b in zip(e[::2], e[1::2])]
for q in ((-HW, HW, -D, -D + IN), (-HW, -HW + IN, -D, 0), (HW - IN, HW, -D, 0)):
    H.block(*q, CH)
H.info["shut"] = [[a, b, -.12, -.02, DT] for _, a, b, _, _ in doors]

# --- roof and the gabled entrance -------------------------------------------------------------------------------------------------------------------
H.gable(-HW, HW, ZE, ZB, YE, YR, RZ, .55); GX, GP, GF = 2.72, 5.62, 2.75; gs = (GP - YE) / GX; gz = RZ + (YR - GP) / sl
rs = [(GX, YE, GF), (GX, YE, ZE - .02), (0, GP, gz), (0, GP, GF)]; H.slope(rs); H.slope([(-x, y, z) for x, y, z in (rs[1], rs[0], rs[3], rs[2])]); H.ridge((0, GP + .05, GF + .02), (0, GP + .05, gz), .11)
for s in (-1, 1):
    H.barge((s * GX, YE, GF), (0, GP, GF), F, .18); c = [np.array(v, float) - [0, .02, 0] for v in ((s * GX, YE, GF), (s * GX, YE, 1.2), (0, GP, 1.2), (0, GP, GF))]; H.quad("White", *(c[::-1] if s > 0 else c)); H.ridge((s * GX, YE + .06, ZE - .02), (0, GP + .02, gz), .07)
    H.box("White", s * GX - .02, s * GX + .02, YE - .16, YE + .02, ZE, GF)
gf = 2.30; H.sheet("Gable", Polygon([(-GX + .12, 3.36), (GX - .12, 3.36), (GX - .12, YE - .02), (0, GP - .10), (-GX + .12, YE - .02)]), (0, 0, gf), R, UP, TALL); box("Ceiling", -GX + .12, GX - .12, 3.34, 3.36, ZF - .4, gf, 3.4); H.bar("White", (0, 0, gf), R, -GX + .12, GX - .12, 3.33, 3.40, -.02, .03)
im = Image.new("RGB", (1240, 300), (246, 245, 240)); q = ImageDraw.Draw(im); q.rectangle((8, 8, 1231, 291), outline=(30, 30, 32), width=7); q.text((620, 112), "SD NEGERI 01 MERDEKA", (24, 24, 26), f_(98), "mm"); q.text((620, 222), "Kecamatan Sukamaju  •  Kabupaten Nusantara", (40, 40, 44), f_(46, BOLD), "mm")
H.bar("Black", (0, 0, gf), R, -1.40, 1.40, 3.50, 4.17, 0, .035); H.print_("Papan", im, (-1.38, 3.51, gf + .037), R, 2.76, .65); H.crest((0, 4.66, gf + .002), .30)

# --- posts, planters, yard ---------------------------------------------------------------------------------------------------------------------------
for x in (-7.85, -4.85, -1.85, 1.85, 4.85, 7.85):
    z = 1.32; box("Red", x - .16, x + .16, FL, 1.62, z - .16, z + .16, 3.2, .6, skip="d"); box("White", x - .19, x + .19, 1.62, 1.69, z - .19, z + .19); box("Cream", x - .115, x + .115, 1.69, CH, z - .115, z + .115, 1, .6, skip="dt"); H.block(x - .16, x + .16, z - .16, z + .16, CH)
box("White", -HW, HW, CH - .20, CH, 1.24, 1.40, 1, .9, skip="t")
H.planter(-7.55, -2.95, ZF + .04, ZF + .72, .10, .60, 1); H.planter(3.35, 7.55, ZF + .04, ZF + .72, .10, .60, 2); H.palm(-2.45, ZF + .42, .10, 1.05, 15, rad=.24, seed=3)
H.noticeboard("Mading", 5.05, .16, FL, 1.35, .82, .86, 3); H.flagpole(3.15, 3.75, 6.6, 1.35); H.bin(2.40, ZF + .42, .10); H.bin(2.86, ZF + .42, .10, "Yellow")
for x, t in ((-6.86, "KELAS 1"), (-1.0, "RUANG GURU"), (1.0, "KELAS 2")):                 # signs that stick out over the doors
    im = Image.new("RGB", (420, 130), (44, 48, 52)); q = ImageDraw.Draw(im); q.text((210, 65), t, (240, 240, 236), f_(60 if len(t) < 9 else 52), "mm"); H.bar("Black", (x + .68, 0, 0), R, -.03, .03, 2.86, 3.02, 0, .52); k = t.title().replace(" ", ""); H.print_(k, im, (x + .712, 2.865, .50), B, .48, .15); H.print_(k + "b", im, (x + .648, 2.865, .02), F, .48, .15)
im = Image.new("RGB", (300, 360), (250, 250, 248)); q = ImageDraw.Draw(im); q.rectangle((115, 40, 185, 230), fill=(206, 34, 40)); q.rectangle((55, 100, 245, 170), fill=(206, 34, 40)); q.text((150, 300), "UKS", (30, 60, 110), f_(80), "mm")
H.print_("Uks", im, (6.79 - .15, 1.86, .012), R, .30, .36, node="DoorD")
H.bench((-3.3, FL, .30), R, 1.7, F, 3)

# --- inside ------------------------------------------------------------------------------------------------------------------------------------------
def classroom(x0, x1, k, lines, left):
    """Benches look at the board on a side wall; the teacher's desk stands beside it."""
    s = -1 if left else 1; wall = x0 if left else x1; o, a = ((x0 + IN, 0, 0), B) if left else ((x1 - .05, 0, -D), F); H.blackboard("Papantulis" + k, o, a, (D - 2.9) / 2, 1.40, 2.9, 1.15, lines)
    n = 3; xs = [wall - s * (2.15 + i * 1.12) for i in range(n)]
    for x in xs:
        for z in (-1.55, -3.0, -4.45):
            H.desk(x, z, FL, (s, 0, 0))
    H.bureau(wall - s * .95, -5.05, FL, (-s, 0, 0), 1.1, .55); H.chair(wall - s * .42, -5.05, FL, (-s, 0, 0)); c = (x0 + x1) / 2
    for x in (c - 1.1, c + 1.1):
        for z in (-1.7, -4.2):
            H.tube(x, z, CH)
    far = x1 if left else x0; H.cabinet(far - .42 if left else far + .07, far - .07 if left else far + .42, -5.75, -4.75, FL, 1.5, (-1 if left else 1, 0, 0))
classroom(-HW, -1.95, "A", [("Senin, 27 Desember", 70), ("Matematika", 110), ("7 × 8 = 56      9 × 6 = 54", 100), ("PR: halaman 45, nomor 1 sampai 10", 80)], True)
classroom(0, 5.55, "B", [("Bahasa Indonesia", 110), ("Ini ibu Budi.", 130), ("Buat 5 kalimat tentang liburan!", 86), ("Piket: Sari, Joko, Rina", 70)], False)
maps = image((116, 166, 200), noise(480, (14, .04), seed=2)).resize((900, 480)); q = ImageDraw.Draw(maps)                                        # a school map of the islands, drawn by eye
for c in ([(60, 90), (120, 130), (210, 230), (262, 300), (240, 316), (170, 250), (90, 160)], [(276, 326), (350, 336), (440, 352), (436, 368), (340, 356), (272, 340)], [(340, 130), (420, 100), (470, 140), (440, 230), (380, 260), (330, 210)], [(520, 160), (590, 150), (560, 180), (540, 200), (580, 240), (560, 250), (530, 215), (520, 270), (504, 268), (512, 200)], [(700, 200), (760, 210), (850, 240), (860, 330), (800, 310), (760, 260), (710, 240)], [(470, 372), (520, 374), (560, 380), (556, 390), (474, 384)]):
    q.polygon(c, fill=(120, 158, 84), outline=(80, 110, 60))
q.rectangle((0, 0, 899, 479), outline=(240, 236, 220), width=14); q.text((640, 60), "INDONESIA", (30, 50, 70), f_(48), "mm"); H.print_("Peta", maps, (-1.95 + .054, 1.75, -1.3), B, 1.9, 1.02)
gx = -.975; H.bureau(gx - .45, -2.3, FL, (0, 0, 1), 1.0, .55); H.chair(gx - .45, -2.85, FL, F); H.chair(gx - .45, -1.62, FL, B); H.bureau(gx - .45, -4.2, FL, (0, 0, 1), 1.0, .55); H.chair(gx - .45, -4.75, FL, F); H.cabinet(-.49, -.07, -5.75, -4.35, FL, 1.75, (-1, 0, 0), glass=True); [H.tube(gx, z, CH) for z in (-1.7, -4.2)]
for i, h in enumerate((.26, .34, .22)):                                                    # cups the pupils won
    H.lathe("Gold", (-.28, FL + 1.75, -4.6 - i * .42), [(0, 0), (0, .05), (.03, .05), (.05, .015), (h * .45, .015), (h * .55, .05), (h, .075), (h, .068), (h * .6, .04), (h * .6, 0)], 18)
for x, z, w in ((gx - .60, -2.25, .30), (gx - .22, -4.15, .26)):
    box("White", x - .11, x + .11, FL + .75, FL + .80, z - .15, z + .15, 1, 1); box("Blue", x + .16, x + .34, FL + .75, FL + .785, z - .12, z + .12)
ux = 6.85; box("White", 7.10, 7.90, FL + .42, FL + .58, -5.7, -3.75, 1, .9); box("Metal", 7.10, 7.90, FL + .36, FL + .42, -5.7, -3.75, 1, .9); [H.rod("Metal", (x, FL, z), (x, FL + (.95 if z < -5 else .75), z), .018, 8) for x in (7.12, 7.88) for z in (-5.7, -3.75)]; H.soft("White", np.array([7.5, FL + .64, -5.45]), np.array([.58, .12, .36]), .05); H.quad("Frame", (7.09, FL + .585, -3.74), (7.91, FL + .585, -3.74), (7.91, FL + .585, -4.7), (7.09, FL + .585, -4.7)); H.block(7.1, 7.9, -5.75, -3.7, FL + .6)
H.cabinet(5.62, 5.98, -4.9, -3.9, FL, 1.7, (1, 0, 0), "White", glass=True); H.bureau(6.2, -2.2, FL, (0, 0, 1), 1.0, .55); H.chair(6.2, -2.75, FL, F); H.chair(6.2, -1.5, FL, B); [H.tube(ux, z, CH) for z in (-1.7, -4.4)]
H.finish(sys.argv[1], "sekolah-sd", (2 * HW + 1.1, YR + .15, KZ - ZB), (.0, 0, 7.5), use=dict(on="Buka pintu", off="Tutup pintu"), open=True, plain=("Gable", "Papan", "Mading", "Tiles", "Ridge", "Ceiling", "Uks", "Peta"))
