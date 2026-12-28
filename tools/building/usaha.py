"""Small service trades: tyre repair, motorbike wash, key cutter and barber, three of each. python3 usaha.py out-folder [name...]"""
import sys
from tenda import *
from bangun import *

ALL = {}
shop = lambda name, kind="furniture": (lambda fn: ALL.setdefault(name, (fn, kind)))


# --- tyre repair ----------------------------------------------------------------------------------------------------------------------------------
@shop("tambal-ban-pohon")
def tambal_pohon(H):
    H.terpal_gantung([(-1.9, 1.95, 1.25), (1.45, 1.90, 1.35), (1.75, 2.25, -1.05), (-1.65, 2.30, -1.15)], .30, "Terpal2", (0, 1, 2, 3), .08)
    with H.at(1.25, 0, -1.55):
        H.pohon(4.9, 2.1, .26, 3)
    with H.at(1.45, 1.32, 1.36, 8, solid=False):
        H.papan("tambal ban pohon", ["TAMBAL BAN", "ISI ANGIN"], .70, .42, back=(222, 196, 142), ink=(150, 48, 34), frame="Panel")
    with H.at(-1.35, 0, -.55, 12):
        H.rak_bensin(.80, 1)
    for x, z, n, r in ((-.55, -.85, 5, .29), (.10, -.95, 6, .30)):
        with H.at(x, 0, z):
            H.tumpuk_ban(n, r)
    with H.at(-1.95, 0, .10, 70, pitch=0):
        H.ban_berdiri(.32, .11, 1)
    with H.at(-1.25, 0, .62):
        H.ban(.29, .10)
    with H.at(-.62, 0, 1.08):
        H.ember("Tin", .22, .24, "Water")
    with H.at(-.75, 0, .22):
        H.bangku_kecil(.34, .30, .24, "Panel")
        with H.at(0, .24, 0, solid=False):
            H.pres_ban()
    with H.at(.45, 0, .55, 8, s=.92):
        H.kompresor(.85, "Oranye4")
    with H.at(1.25, 0, .15, -4):
        H.meja_lipat(.80, .52, .66, "Panel")
        with H.at(-.15, .66, .02, solid=False):
            H.kotak_sekat(what="parts")
        with H.at(.20, .66, .0, 30, solid=False):
            H.kaleng_oli()
        with H.at(.12, .67, .15, solid=False):
            H.set_kikir()
    with H.at(1.28, 0, .92):
        H.bangku_kecil(.32, .32, .44, "Panel", face=np.pi)
    for i, a in enumerate((20, 48)):
        with H.at(-.15 + i * .10, .012, 1.30, a, solid=False):
            H.beam("Steel", (-.22, .006, 0), (.18, .006, 0), .012, .030, UP); H.beam("Steel", (.18, .006, 0), (.24, .03, 0), .012, .030, UP)
    with H.at(.95, 0, -.85, 20):
        H.ban_berdiri(.29, .10, 2)


@shop("gerobak-tambal-ban")
def tambal_gerobak(H):
    W, D, y0, h = 1.62, .78, .34, .52; T = y0 + h + .035; X, Z = W / 2, D / 2
    H.badan(W, D, y0, h, "Tin", "Tripleks", True, "rak", inner="Panel", bar=.035); H.meja(W + .14, D + .10, T, mat="Panel"); H.tiang4(W - .04, D - .04, T, 2.06, "Panel", .05); H.pelana(W - .04, D - .04, 2.04, 2.36, "ZincOld", .24, .18, "Panel", "Panel")
    for z, a in ((Z + .01, 0), (-Z - .01, 180)):
        with H.at(-.10, 1.57, z, a, solid=False):
            H.papan("tambal ban gerobak", ["TAMBAL BAN", "ISI ANGIN"], .82, .32, back=(222, 200, 152), ink=(66, 50, 40), frame="Panel")
    with H.at(-.42, T, -.02, solid=False, s=.66):
        H.kompresor(.80)
    with H.at(.26, T, .02, solid=False, s=1.05):
        H.pres_ban()
    for i in range(3):
        H.fuel(.56 + i * .10, -.16, T + .01, "Fuel2")
    for n, c in (("Fuel2", (206, 112, 54)),):
        H.M(n, lin(c), .12, 0, alpha=.82, coat=.6)
    for n, l in (("Cork", "Card"), ("Cloth", "Beige")):
        LOOK[l](H.M, n)
    with H.at(.62, T, .20, solid=False):
        H.kaleng_oli()
    for x, z in ((X + .06, .18), (X + .06, -.20), (-X - .06, .10)):
        with H.at(x, 1.28, z, 90, solid=False):
            H.ban_polos(1, 0, .27, .07); H.rod("Rope", (0, .53, 0), (0, .74, 0), .006, 5)
    with H.at(-X - .02, 1.78, Z - .02, solid=False):
        H.turned("Steel", (0, 0, 0), F, [(0, 0), (0, .09), (.03, .09), (.03, .08)], 24); H.turned("Sheet", (0, 0, .028), F, [(0, .08), (.001, 0)], 24); H.beam("Red", (0, 0, .031), (.05, .04, .031), .006, .002, F)
    for i in range(6):
        spanner(H, -.02 + i * .11, y0 + h - .08, .30 - i * .022, Z - .002)
    with H.at(-X + .14, y0 + .10, Z + .03, solid=False):
        H.rod("Yellow", (0, 0, 0), (0, .28, 0), .030, 12); H.rod("Steel", (0, .28, 0), (0, .36, 0), .006, 6); H.rod("Black", (-.05, .36, 0), (.05, .36, 0), .010, 7)
    H.hose("Black", [(-X - .04, T - .06, .20), (-X - .16, T - .20, .22), (-X - .12, T - .42, .20), (-X - .03, T - .30, .16), (-X - .05, T - .08, .12)], .010)
    H.box("Panel", X, X + .10, T - .20, T - .18, -.24, .24)
    with H.at(X + .26, T - .26, 0, solid=False):
        H.tub("Sky", 0, 0, 0, .34, .46, .20, .90, .006, "WaterBlue")
    [H.beam("Iron", (X, T - .24, z), (X + .42, T - .07, z), .02, .02, F) for z in (-.24, .24)]
    H.roda(-.08, Z + .06, .31)
    for z in (-Z + .05, Z - .05):
        for x in (-X + .05, X - .05):
            H.beam("Panel", (x, y0 + .02, z), (x, 0, z), .05, .05)
    with H.at(.2, y0 + .05, -.1, solid=False):
        H.kotak_isi(.5, .3, .16, 1)


@shop("bengkel-tambal-ban", "building")
def bengkel(H):
    W, D, f = 4.6, 3.6, .12; X, Z = W / 2, D / 2; yb, yf = 2.65, 3.10
    H.lantai(-X - .1, X + .1, -Z - .1, Z + .25, f, "Semen"); H.tembok("Batako", (X, f, -Z), L, W, yb - f, t=.10); H.seng_dinding((X + .01, f, -Z - .01), L, W, yb - f, "ZincOld", False)
    for x, a in ((-X, 1), (X, -1)):
        q = Polygon([(0, 0), (D - .1, 0), (D - .1, yf - .08 - f), (0, yb - f)]); H.solid("Batako", q if a > 0 else affinity.scale(q, -1, 1, origin=(0, 0)), (x + (.10 if a > 0 else -.0), f, -Z) if a > 0 else (x - .10, f, -Z), F if a > 0 else B, UP, .10, back=True, tex=1.6, grid=.7); H.block(min(x, x + a * .1), max(x, x + a * .1), -Z, Z, 2.6)
    for x in (-X, X - .16):
        H.box("Semen", x, x + .16, f, yf, Z - .16, Z); H.block(x, x + .16, Z - .16, Z, 2.6)
    H.box("Panel", -X, X, yf - .06, yf + .02, Z - .12, Z - .02); H.miring(W, D, yb + .06, yf + .06, "ZincOld", .22, .20, .42, "Panel", 5)
    with H.at(.35, yf - .56, Z + .02, solid=False):
        H.papan("bengkel tambal ban", ["BENGKEL TAMBAL BAN", "TUBELES - ISI ANGIN"], 2.5, .56, back=(226, 212, 176), ink=(62, 44, 36), frame="Panel"); [H.rod("Iron", (x, .55, .01), (x, .72, .01), .006, 5) for x in (-1.1, 1.1)]
    with H.at(-1.45, f, .55, 10):
        H.kompresor(1.15, "Oranye4")
    with H.at(-X + .12, 2.05, -.1, 90, solid=False):
        H.turned("Red", (0, 0, .10), F, [(-.06, 0), (-.06, .20), (-.05, .20), (-.05, .12), (.05, .12), (.05, .20), (.06, .20), (.06, 0)], 28); H.box("Iron", -.03, .03, -.05, .05, 0, .05); H.hose("Black", [(.12, 0, .10), (.14, -.4, .12), (.05, -.8, .12), (-.02, -.7, .10)], .010)
    with H.at(-.95, f, -Z + .42):
        H.meja_baja(.70, .46, .62)
        with H.at(0, .62, 0, solid=False, s=1.15):
            H.pres_ban()
    with H.at(-.80, f, Z - .55):
        H.bak_air(1.05, .60, .44)
    with H.at(.12, 1.20, -Z + .11, solid=False):
        H.papan_alat(1.35, .85)
    with H.at(.12, f, -Z + .40):
        H.badan(1.40, .50, 0, .78, "Panel", "Panel", True, None); H.meja(1.46, .56, .815, mat="Panel")
        with H.at(-.40, .815, 0, solid=False):
            H.ragum()
        with H.at(.05, .815, 0, solid=False):
            H.kotak_sekat(what="parts")
        with H.at(.45, .815, 0, solid=False):
            H.kaleng_oli()
    with H.at(1.55, f, -Z + .13):
        H.rak_ban(1.15, 3, 2.0, 9)
    with H.at(.55, f, Z - .45):
        H.paddock()
    with H.at(1.45, f, .35, 20, s=.7):
        H.lift_motor(.22, 1.4, .5)
    with H.at(X + .52, 0, .55):
        H.tumpuk_ban(4)
    with H.at(X + .50, 0, 1.25):
        H.drum_air(.62, .22, "Kuning", False)
    with H.at(-X - .55, 0, .9):
        H.tumpuk_ban(5)
    with H.at(-X - .48, 0, 1.65):
        H.tumpuk_ban(2)
    with H.at(-X - .50, 0, .15, 90):
        H.ban_berdiri(.31, .11, 2)
    with H.at(1.3, 1.35, -Z - .03, 180, solid=False):
        H.kotak_listrik()
    with H.at(0, yb + .1, .2, solid=False):
        H.lampu_neon(1.2)


@part
def lampu_neon(H, l=1.2):
    """A strip light under a ceiling at the origin."""
    H.box("White", -l / 2, l / 2, -.05, 0, -.03, .03); H.rod("Lamp", (-l / 2 + .03, -.065, 0), (l / 2 - .03, -.065, 0), .014, 8)


# --- motorbike wash --------------------------------------------------------------------------------------------------------------------------------
@part
def selang_steam(H, pts):
    H.hose("Black", pts, .009)


@shop("cuci-motor-steam", "building")
def steam(H):
    W, D, f = 4.0, 3.0, .14; X, Z = W / 2, D / 2; yb, yf = 2.35, 2.85
    H.lantai(-X - .15, X + .15, -Z - .1, Z + .1, f, "Semen"); H.tanjakan(-X + .1, X - 1.5, Z + .1, Z + .85, f, "Semen"); H.got(-X + .3, X - .3, Z - .55, Z - .37, f)
    for x in (-X, X):
        for z, y in ((-Z, yb), (Z, yf)):
            H.box("Panel", x - .05, x + .05, f, y, z - .05, z + .05); H.block(x - .06, x + .06, z - .06, z + .06, y); [H.beam("Panel", (x, y - .55, z), (x, y - .02 - .06 * (z > 0), z - np.sign(z) * .5), .05, .05, R)]
        H.box("Panel", x - .025, x + .025, 1.15, 1.23, -Z, Z)
    H.miring(W, D, yb + .02, yf + .02, "ZincOld", .28, .24, .34, "Panel", 5)
    H.seng_dinding((X, f, -Z), L, 2.3, yb - f - .05, "Zinc"); H.seng_dinding((-X + 1.75, f, -Z), L, 1.75, 1.15, "ZincOld")
    with H.at(-X + .88, 1.18, -Z + .02):
        H.dinding_terpal(1.7, 1.1, "Terpal2")
    with H.at(-.35, yf - .62, Z + .08, solid=False):
        H.papan("cuci motor steam", ["CUCI MOTOR STEAM", "BERSIH & CEPAT"], 1.8, .50, back=(230, 208, 156), ink=(70, 50, 36), frame="Panel")
    with H.at(-X + .55, f, .15, -20, s=1.15):
        H.mesin_steam()
    H.selang_steam([(-X + .85, f + .15, .22), (-X + 1.2, f + .02, .5), (-X + 1.0, f + .012, 1.0), (-X + 1.6, f + .012, 1.15), (-.10, f + .02, .85)])
    with H.at(.15, f, .82, -18):
        H.tembak_steam()
    with H.at(-X + .06, 1.55, -.55, 90, solid=False):
        [H.bent("Black", np.stack([(.17 + .006 * k) * np.cos(t), (.24 + .006 * k) * np.sin(t), 0 * t + .02 + .012 * k], 1), .009, 6, step=.05) for k in range(4) for t in [np.linspace(0, 2 * np.pi, 25)]]
    for x, z, s in ((X - .42, -.45, 1.3), (.25, -Z + .42, 1.25)):
        with H.at(x, f, z, s=s):
            H.drum_air()
    with H.at(X - 1.05, f, -.55):
        H.ember("Yellow", .17, .26, "Water")
    with H.at(.75, f, Z - .10 + .0):
        H.ember("Blue", .15, .24, "Foam")
    for x, k in ((1.05, 0), (1.22, 1), (1.38, 2)):
        with H.at(x, f, Z - .08):
            [lambda: H.jeriken_sabun(), lambda: H.semir(), lambda: H.botol("Pink", h=.18, r=.035)][k]()
    with H.at(1.62, f, Z - .06, 20):
        H.spons("Yellow", 2)
    with H.at(X + .52, 0, .25, 90):
        H.bangku_panjang(1.35, .30, .45, "Wood", (np.pi / 2,), 2)
    with H.at(-X - .35, .95, .75, solid=False):
        H.keran(.95)
    H.genangan(-.4, .35, f, .45, 1); H.genangan(.65, -.25, f, .32, 4); H.genangan(-.9, 1.0, f, .25, 7)
    with H.at(0, yb + .15, -.2, solid=False):
        H.bohlam(.25, 1.6)


@shop("cuci-motor-hidrolik", "building")
def hidrolik(H):
    W, D, f = 4.0, 3.3, .16; X, Z = W / 2, D / 2; yb, yf = 2.62, 2.95
    H.lantai(-X - .15, X + .15, -Z - .15, Z + .15, f, "Semen"); H.tanjakan(-X + .2, X - 1.6, Z + .15, Z + 1.0, f, "Semen"); H.got(X - .62, X - .42, -Z + .3, Z - .1, f)
    for x in (-X, X):
        for z, y in ((-Z, yb), (Z, yf)):
            H.box("Baja", x - .05, x + .05, f, y, z - .05, z + .05); H.box("Baja", x - .10, x + .10, f, f + .015, z - .10, z + .10); H.block(x - .06, x + .06, z - .06, z + .06, y); H.beam("Baja", (x, y - .5, z), (x, y - .04, z - np.sign(z) * .5), .04, .04, R); H.beam("Baja", (x, y - .5, z), (x - np.sign(x) * .5, y - .04, z), .04, .04, F)
    for z, y in ((-Z, yb), (Z, yf)):
        H.box("Baja", -X, X, y - .09, y, z - .03, z + .03)
    H.miring(W, D, yb + .03, yf + .03, "Zinc", .24, .22, .34, "Baja", 5); H.tembok("BlueWall", (X, f, -Z + .06), L, W, 1.10, t=.10); H.tembok("Semen", (-X - .02, f, -Z), F, 1.7, 1.1, t=.10)
    o = np.array([X + .05, yb - .22, Z - .25]); d = np.array([.80, -.26, 0]); l = np.linalg.norm(d); H.zinc(o + d, np.array(B, float), -d / l, 2.3, l, "Zinc"); [H.beam("Baja", (X + .05, yb - .78, z), o * [1, 1, 0] + d * .9 + [0, -.03, z], .03, .03, F) for z in (Z - .35, Z - 2.45)]
    with H.at(-.35, yf - .60, Z + .07, solid=False):
        H.papan("cuci motor hidrolik", ["CUCI MOTOR HIDROLIK", "SALJU - SEMIR BAN"], 2.0, .52, back=(230, 212, 160), ink=(60, 46, 36), frame="Baja")
    with H.at(.0, f, .25, 24):
        H.lift_motor(.50)
    with H.at(-X + .42, f, .62, s=1.7):
        H.tabung_salju()
    H.bent("Baja", bend([(-X + .10, f, -.10), (-X + .10, 2.05, -.10), (-X + .95, 2.05, .05)], .12), .022, 9, step=.06); H.hose("Black", [(-X + .95, 2.03, .05), (-X + .98, 1.6, .10), (-X + .85, 1.15, .12), (-X + .60, 1.05, .35), (-X + .46, 1.08, .55)], .010); H.block(-X + .05, -X + .15, -.15, -.05, 2)
    for i, x in enumerate((.15, .75)):
        with H.at(x, f, -Z + .48, s=1.3):
            H.drum_air(mat=("Green", "Blue")[i])
    with H.at(X - .28, f, -.45, -90):
        H.rak_sabun()
    with H.at(X + .55, 0, .85, 90):
        H.bangku_panjang(1.2, .30, .45, "Wood", (np.pi / 2,), 2)
    with H.at(-1.0, f, -Z + .45):
        H.kompresor(.9, "Blue", True)
    H.genangan(.2, 1.15, f, .4, 2); H.genangan(-.9, .1, f, .3, 5)
    with H.at(-.1, yb + .1, -.1, solid=False):
        H.lampu_neon()


@part
def rak_sabun(H, w=.85, h=1.35, d=.34):
    """White steel shelves with soap, cloths and polish; its back at z = -d / 2."""
    for x in (-1, 1):
        for z in (-1, 1):
            H.box("LightGrey", x * w / 2 - .012, x * w / 2 + .012, 0, h, z * d / 2 - .012, z * d / 2 + .012)
    for i, y in enumerate((.12, .50, .88, 1.26)):
        H.box("LightGrey", -w / 2, w / 2, y, y + .018, -d / 2, d / 2)
        for j in range(6):
            with H.at(-w / 2 + .09 + j * (w - .16) / 5, y + .018, 0, solid=False):
                if i == 1:
                    H.kain_lap(5) if j % 2 == 0 else None
                elif i == 0:
                    H.jeriken_sabun(h=.26) if j % 2 == 0 else None
                else:
                    [lambda: H.semir(), lambda: H.botol("Purple", h=.20, r=.036), lambda: H.semprotan(), lambda: H.botol("Yellow", h=.17, r=.038), lambda: H.botol("Teal", h=.20, r=.036)][(i + j) % 5]()
    H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@shop("cuci-motor-24-jam", "building")
def cuci24(H):
    W, D, f = 6.4, 4.2, .16; X, Z = W / 2, D / 2; ye, yr = 2.75, 3.65
    H.lantai(-X - .25, X + .25, -Z - .15, Z + .55, f, "Semen"); H.tanjakan(-X + .4, X - .4, Z + .55, Z + 1.25, f, "Semen")
    for x in (-X, X):
        for z in (-Z, Z):
            H.box("Baja", x - .07, x + .07, f, ye, z - .07, z + .07); H.box("Baja", x - .13, x + .13, f, f + .02, z - .13, z + .13); H.block(x - .08, x + .08, z - .08, z + .08, ye); H.beam("Baja", (x, ye - .6, z), (x - np.sign(x) * .6, ye - .05, z), .05, .05, F); H.beam("Baja", (x, ye - .6, z), (x, ye - .05, z - np.sign(z) * .6), .05, .05, R)
    # trusses with their ridge along x
    for x in (-X, 0, X):
        H.box("Baja", x - .03, x + .03, ye - .09, ye - .02, -Z, Z); H.box("Baja", x - .025, x + .025, ye - .02, yr - .06, -.025, .025); [H.beam("Baja", (x, ye - .05, s * Z * .5), (x, yr - .10, 0), .035, .035, R) for s in (-1, 1)]; [H.box("Baja", x - .02, x + .02, ye - .05, ye + (yr - ye) * .48, s * Z * .5 - .02, s * Z * .5 + .02) for s in (-1, 1)]
    for z in (-Z, Z):
        H.box("Baja", -X, X, ye - .10, ye, z - .035, z + .035)
    H.pelana(W, D, ye, yr, "Zinc", .30, .42, "Baja", None)
    with H.at(.1, ye - .42, Z + .50, solid=False):
        H.papan("cuci steam 24 jam", ["CUCI STEAM MOTOR 24 JAM", "SALJU - SEMIR BAN - VAKUM"], 3.4, .60, back=(236, 200, 96), ink=(52, 44, 40), frame="Baja")
    for x in (-2.0, 0, 2.0):
        H.got(x - .11, x + .11, -.9, Z - .2, f)
    for x in (-2.75, -1.0, 1.0, 2.75):
        H.box("Line", x - .035, x + .035, f + .001, f + .003, -1.0, Z - .1)
    for a, b in ((-2.75, -1.0), (1.0, 2.75)):
        H.box("Line", a, b, f + .001, f + .003, -1.03, -.96)
    H.tembok("BlueWall", (X, f, -Z + .06), L, W, 1.9, t=.10)
    with H.at(-1.3, 1.05, -Z + .08, solid=False):
        H.papan_alat(1.5, .75, "Panel")
    for x in (-2.35, -1.9):
        with H.at(x, f, -Z + .55, s=1.7):
            H.tabung_salju()
    with H.at(-2.75, f, -.75, 60, s=1.2):
        H.penyedot()
    with H.at(-1.15, f, -Z + .55):
        H.kompresor(.95, "Blue")
    with H.at(-.15, f, -Z + .50, s=1.2):
        H.mesin_steam()
    for i in range(4):
        with H.at(.85 + i * .55, f, -Z + .42):
            H.kursi_plastik("Sky", 0.)
    with H.at(X - .40, f, .15, -90):
        H.box("White", -.17, .17, 0, .95, -.16, .16); H.box("Dark", -.11, .11, .62, .80, .16, .165); [H.box(m, x - .012, x + .012, .70, .73, .165, .20) for m, x in (("Red", -.05), ("Blue", .05))]; H.block(-.17, .17, -.16, .16, 1.3)
        with H.at(0, .95, 0, solid=False):
            H.galon()
    with H.at(X - .30, f + .95, 1.35, -90, solid=False):
        H.rel_handuk(1.0, ("Blue", "Yellow", "Teal")); [H.rod("Baja", (x, -.95, 0), (x, 0, 0), .014, 8) for x in (-.5, .5)]
    with H.at(X + .55, 0, Z - .1, 10):
        H.aframe("menu cuci motor", (("CUCI MOTOR", .15), ("Biasa|15.000", .085), ("Salju|20.000", .085), ("Semir|5.000", .085), ("Vakum|10.000", .085)), .52, .95)
    for x, z, m in ((-X + .55, Z + .25, "Red"), (X - .55, Z + .28, "Blue")):
        with H.at(x, f, z):
            H.bakso(m, 1, 0.)
    H.genangan(-1.9, .9, f, .5, 1); H.genangan(1.8, .5, f, .45, 6)
    with H.at(.15, f, .9):
        H.ember("Blue", .16, .25, "Foam")
    for x in (-1.9, 1.9):
        with H.at(x, ye - .05, .2, solid=False):
            H.lampu_neon(1.4)


# --- wooden kiosk shared by the key cutter and the barber -------------------------------------------------------------------------------------------
def kios_papan(H, sign, words, awning, front="counter"):
    """Plywood walls, lean-to zinc roof, a hatch on the left, the front open above a counter or as an entrance."""
    W, D, f = 2.90, 2.10, .12; X, Z = W / 2, D / 2; yb, yf = 2.20, 2.55; m = "Tripleks"; T = .92 + f
    H.lantai(-X - .12, X + .12, -Z - .12, Z + .12, f, "Semen"); H.tembok(m, (X, f, -Z), L, W, yb - f, ((.35, 1.35, .85, 1.72),), .04); H.jendela((X, f, -Z), L, .35, 1.35, .85, 1.72, 1, "Wood", .02, block=False)
    for x, s in ((-X, 1), (X, -1)):
        q = Polygon([(0, 0), (D, 0), (D, yf - f), (0, yb - f)]); q = q.difference(rect(.75, T - f, D - .16, 1.85)) if s > 0 else q; H.solid(m, q if s > 0 else affinity.scale(q, -1, 1, origin=(0, 0)), (x + (.04 if s > 0 else -.04), f, -Z) if s > 0 else (x - .04, f, -Z), F if s > 0 else B, UP, .04, back=True, tex=1.4, grid=.5); H.block(min(x, x + s * .05), max(x, x + s * .05), -Z, Z, 2.4)
    for x in (-X, X):
        for z, y in ((-Z, yb), (Z, yf)):
            H.box("Panel", x - .045, x + .045, f, y, z - .045, z + .045)
    H.box("Panel", -X, X, yf - .09, yf, Z - .03, Z + .03); H.box("Panel", -X, X, f, f + .07, -Z - .02, -Z + .02); H.miring(W, D, yb + .02, yf + .02, "ZincOld", .20, .18, .24, "Panel", 4)
    H.box("Panel", -X - .16, -X + .30, T - .04, T, -Z + .72, Z - .13); [H.box("Panel", -X - .02, -X + .06, T, 1.85 + f, z - .025, z + .025) for z in (-Z + .77, Z - .18)]
    if front == "counter":
        H.tembok(m, (-X, f, Z), R, W, T - f - .04, (), .04); H.box("Panel", -X - .1, X + .1, T - .04, T, Z - .42, Z + .18); H.block(-X, X, Z - .42, Z + .1, T); [H.box("Panel", x - .03, x + .03, f, T - .04, Z, Z + .02) for x in (-.5, .5)]
    with H.at(0, yf - .16, Z + .04, solid=False):
        H.tenda_depan(W + .10, .62, .30, awning, 1.1, .14, arm="Iron")
    with H.at(-X - .06, yb - .15, Z - .30, solid=False):
        H.rod("Iron", (0, .10, 0), (-.95, .10, 0), .014, 8); H.rod("Iron", (0, .32, 0), (-.80, .11, 0), .008, 6)
        with H.at(-.52, -.36, -.012, solid=False):
            H.papan(sign, words, .78, .40, back=(228, 204, 156), ink=(158, 50, 38), frame="Panel", both=True); [H.rod("Iron", (x, .39, .01), (x, .45, .01), .004, 5) for x in (-.3, .3)]
    with H.at(-X - .005, 1.30, -Z + .36, -90, solid=False):
        H.kotak_listrik(.18, .30)
    with H.at(-X - .48, 0, .10, 90):
        H.bangku_panjang(1.3, .30, .45, "Panel", (np.pi / 2,), 2)
    return X, Z, f, T, yf


@shop("kios-duplikat-kunci")
def kios_kunci(H):
    X, Z, f, T, yf = kios_papan(H, "duplikat kunci kios", ["DUPLIKAT KUNCI", "BISA DITUNGGU"], "AwningBlue2")
    for x, w in ((-.70, 1.05), (.55, 1.25)):
        with H.at(x, 1.25, -Z + .06, solid=False):
            H.papan_kunci(w, .72, 4, 11, False, False)
    with H.at(X - .06, 1.25, .0, -90, solid=False):
        H.papan_kunci(1.2, .72, 4, 11, False, False)
    with H.at(.05, T, Z - .16, 0, solid=False):
        H.mesin_kunci()
    with H.at(-X + .10, T, .05, -90, solid=False):
        H.mesin_kunci()
    with H.at(.52, T, Z - .14, solid=False):
        H.ragum(.9)
    with H.at(.88, T, Z - .12, solid=False):
        H.kotak_sekat()
    with H.at(1.20, T, Z - .14, solid=False):
        H.gembok(1., up=True)
    with H.at(-.45, T, Z - .10, solid=False):
        H.set_kikir()
    with H.at(-X + .16, 1.10, Z + .20, 0, roll=-90, solid=False):
        H.kunci_besar(.80)
    with H.at(.40, 0, Z + .72):
        H.bangku_panjang(1.45, .30, .45, "Panel", (np.pi,), 2)
    with H.at(.3, f, -.15):
        H.stol_bar(.62, .16, "Panel", face=0.)
    with H.at(.2, yf - .15, 0, solid=False):
        H.bohlam(.25, 1.5)


LOOK["AwningBlue2"] = lambda M, n: M(n, image=tarp([(78, 122, 172), (232, 226, 212)]), rough=.85, double=True)


@shop("gerobak-duplikat-kunci")
def gerobak_kunci(H):
    W, D, y0, h = 1.62, .74, .36, .52; T = y0 + h + .035; X, Z = W / 2, D / 2
    H.badan(W, D, y0, h, "Panel", "Tripleks", False, "rak", inner="Panel"); H.meja(W + .14, D + .12, T, mat="Panel"); H.tiang4(W - .04, D - .04, T, 2.00, "Panel", .05)
    H.pelana_kain(W - .04, D - .04, 1.98, 2.32)
    with H.at(0, y0 + h - .23, Z + .001, solid=False):
        H.papan("duplikat kunci gerobak", "AHLI DUPLIKAT KUNCI", W - .16, .19, back=(222, 196, 146), ink=(150, 48, 36), frame="Panel", depth=.012)
    with H.at(-.28, 1.18, -Z + .06, solid=False):
        H.papan_kunci(.95, .66, 4, 10, False, False)
    with H.at(-.32, T, .06, solid=False):
        H.mesin_kunci()
    with H.at(.20, T, .12, solid=False):
        H.set_kikir()
    with H.at(.62, T, .02, solid=False):
        H.ragum(.9)
    with H.at(.26, T, -.18, solid=False):
        H.kotak_sekat()
    H.rod("Panel", (.18, 1.86, .12), (X - .02, 1.86, .12), .010, 7)
    for i in range(4):
        x = .26 + i * .14; H.rod("String", (x, 1.86, .12), (x, 1.70 - .04 * (i % 2), .12), .003, 4)
        with H.at(x, 1.70 - .04 * (i % 2), .12, solid=False):
            H.gantungan_kunci() if i % 2 else H.with_gembok()
    with H.at(X + .10, 1.92, .06, 0, roll=-90, solid=False):
        H.kunci_besar(.62)
    H.roda(-.12, Z + .06, .31)
    for s in (-1, 1):
        H.beam("Panel", (X, T - .09, s * (Z - .08)), (X + .34, T - .06, s * (Z - .08)), .04, .04)
    H.rod("Panel", (X + .32, T - .06, -Z + .04), (X + .32, T - .06, Z - .04), .018, 9)
    for z in (-Z + .05, Z - .05):
        H.box("Panel", X - .09, X - .03, 0, y0, z - .03, z + .03)
    with H.at(-X - .12, y0 + .20, 0, -90, solid=False):
        H.box("Tin", -.16, .16, 0, .22, -.10, .10); H.box("Dark", -.10, .10, .12, .18, .10, .104)
    with H.at(.3, y0 + .05, -.08, solid=False):
        H.aki()


@part
def with_gembok(H):
    with H.at(0, -.10, 0, pitch=90, solid=False):
        H.gembok(1.)


@part
def pelana_kain(H, w, d, ye, yr, mat="Canvas", ox=.20, oz=.14, wood="Panel", hem=.12):
    """A canvas roof over wooden rafters."""
    H.atap_terpal(w, d, ye + .06, yr + .05, mat, ox, oz, hem, .02, bays=3); s = (yr - ye) / (d / 2)
    for x in (-w / 2, 0, w / 2):
        [H.beam(wood, (x, ye - oz * s, e * (d / 2 + oz)), (x, yr, 0), .035, .035, R) for e in (-1, 1)]
    for z, y in ((-d / 2, ye), (d / 2, ye), (0, yr)):
        H.box(wood, -w / 2 - ox + .03, w / 2 + ox - .03, y - .035, y, z - .018, z + .018)


@shop("toko-ahli-kunci", "building")
def toko_kunci(H):
    W, D, f = 3.8, 3.2, .14; X, Z = W / 2, D / 2; yb, yf = 2.60, 2.90; m = "Seng2"
    H.lantai(-X - .15, X + .15, -Z - .1, Z + .35, f, "Semen"); H.seng_dinding((X, f, -Z), L, W, yb - f, m); H.seng_dinding((-X, f, -Z), F, 1.5, yb - f, m); H.seng_dinding((X, f, -Z + 1.5), B, 1.5, yb - f, m)
    H.box("Inner", -X + .05, X - .05, f, yb, -Z + .07, -Z + .09); H.box("Inner", -X + .07, -X + .09, f, yb, -Z + .06, -Z + 1.45); H.box("Inner", X - .09, X - .07, f, yb, -Z + .06, -Z + 1.45)
    for x, z, y in ((-X, -Z, yb), (X, -Z, yb), (-X, Z, yf), (X, Z, yf), (-X, -Z + 1.5, yb + .12), (X, -Z + 1.5, yb + .12)):
        H.box("Baja", x - .06, x + .06, f, y, z - .06, z + .06); H.block(x - .07, x + .07, z - .07, z + .07, y)
    H.box("Baja", -X, X, yf - .10, yf, Z - .05, Z + .05); [H.beam("Baja", (x, yb + .10, -Z + 1.5), (x, yf - .05, Z), .05, .09, R) for x in (-X, X)]; H.miring(W, D, yb + .03, yf + .03, m, .14, .16, .16, "Baja", 5)
    with H.at(0, yf - .12, Z + .10, solid=False):
        H.papan("ahli kunci", "AHLI KUNCI", W - .10, .78, "Duplikat - servis brankas - kunci motor & mobil", back=(238, 226, 192), ink=(152, 48, 38), frame="Baja", glow=.25, depth=.06)
    # a steel door in the right wall, seen from outside
    H.box("Baja2", X + .012, X + .035, f + .02, f + 2.0, -Z + .35, -Z + 1.15); H.box("Steel", X + .035, X + .07, f + .95, f + 1.08, -Z + 1.02, -Z + 1.05)
    with H.at(X + .04, 1.5, -Z + .16, 90, solid=False):
        H.kotak_listrik()
    for x in (-1.05, .15, 1.25):
        with H.at(x, 1.30, -Z + .10, solid=False):
            H.papan_kunci(1.05, .85, 4, 9, False, False)
    with H.at(-X + .10, 1.30, -Z + .82, 90, solid=False):
        H.papan_kunci(1.2, .85, 4, 10, False, False)
    with H.at(-.95, f, .55):
        H.badan(1.55, .62, 0, .84, "Wood", "Wood", True, "rak"); H.meja(1.65, .70, .875, mat="Oak")
        with H.at(-.40, .875, 0, solid=False):
            H.mesin_kunci()
        with H.at(.30, .875, 0, solid=False):
            H.soft("Tin", (0, .14, 0), (.40, .28, .30), .02, .4); H.box("Dark", -.12, .12, .12, .22, .15, .155); H.turned("Steel", (.21, .14, 0), R, [(0, .05), (.05, .05), (.06, 0)], 16)
    with H.at(.75, f, -Z + .48):
        H.badan(1.7, .50, 0, .78, "Wood", "Wood", True, None); H.meja(1.76, .56, .815, mat="Oak")
        with H.at(-.55, .815, 0, solid=False):
            H.bor_duduk()
        with H.at(-.12, .815, 0, solid=False):
            H.ragum()
        with H.at(.28, .815, 0, solid=False):
            H.kotak_uang(open_=60)
        with H.at(.62, .815, 0, solid=False):
            H.lampu_belajar()
    with H.at(-.95, f, -.25):
        H.stol_bar(.62, .16, "Wood", True, 0.)
    with H.at(1.05, f, .95, -90):
        H.bangku_panjang(1.1, .30, .45, "Wood", (-np.pi / 2,), 2)
    with H.at(1.45, f, -.05, solid=False):
        H.aki()
    with H.at(.2, yb + .10, .1, solid=False):
        H.lampu_neon(1.3)


LOOK["Seng2"] = lambda M, n: M(n, image=rusted((136, 144, 150), amount=.04, seed=5), rough=.5, metal=.2, double=True)
LOOK["Baja2"] = lambda M, n: M(n, lin((86, 96, 108)), .5)


# --- barber -----------------------------------------------------------------------------------------------------------------------------------------
@shop("kios-pangkas-rambut", "building")
def pangkas(H):
    X, Z, f, T, yf = kios_papan(H, "pangkas rambut kios", ["PANGKAS RAMBUT", "MADURA"], "Awning", "open")
    H.box("Semen", .15, 1.15, 0, .07, Z + .12, Z + .52)
    with H.at(.42, f, .10, 180 + 20):
        H.kursi_cukur("Red2", np.pi + .35)
    with H.at(.42, f, -Z + .05):
        H.meja_cukur(1.5)
        with H.at(0, .95, 0, solid=False):
            H.cermin(1.15, .85)
    with H.at(X - .06, 1.25, .35, -90, solid=False):
        H.poster_potong(.46, .58)
    with H.at(X - .05, f, -.35, -90):
        H.meja_cukur(.70, h=.95)
    for i, x in enumerate((-.35, -.15, .05, .25)):
        with H.at(-X + .06, T, x, 90, solid=False):
            [lambda: H.botol("Green"), lambda: H.semprotan(), lambda: H.bedak(), lambda: H.botol("Orange", h=.16)][i]()
    with H.at(-X + .06, 1.55, -Z + .45, 90, solid=False):
        H.kipas_dinding(.17)
    with H.at(-X + .02, 1.05, Z + .05, solid=False):
        H.tiang_cukur(.85)
    with H.at(1.15, f, .75):
        H.bin(0, 0, 0, "Grey", .34, .13)
    with H.at(-.75, f, -Z + .35):
        H.sapu(1.2)
    with H.at(.1, yf - .18, 0, solid=False):
        H.bohlam(.25, 1.5)


LOOK["Red2"] = lambda M, n: M(n, lin((156, 40, 38)), .45, coat=.3)


@shop("pangkas-rambut-pohon")
def pangkas_pohon(H):
    H.terpal_gantung([(-1.45, 2.05, 1.20), (1.35, 1.95, 1.25), (1.45, 2.25, -1.05), (-1.35, 2.35, -1.10)], .28, "Terpal2", (0, 1, 2), .10)
    with H.at(-1.55, 0, -1.40):
        H.pohon(4.7, 2.0, .26, 5)
    with H.at(-.80, 0, -.35, 28):
        H.meja_lipat(.62, .42, .72, "Panel")
        with H.at(0, .72, -.10, pitch=-8, solid=False):
            H.cermin(.62, .86)
        for i in range(3):
            with H.at(-.2 + i * .2, .72, .10, solid=False):
                [lambda: H.clipper(), lambda: H.semprotan(), lambda: H.botol("Green")][i]()
    with H.at(-.25, 0, .42, 208):
        H.kursi_plastik("Beige", 208 * np.pi / 180)
    with H.at(.75, 0, -.42, -12):
        H.meja_lipat(.95, .50, .74, "Panel")
        with H.at(-.30, .74, 0, solid=False):
            H.rak_sisir()
        for i, x in enumerate((-.08, .04, .16, .30)):
            with H.at(x, .74, .02 * (i % 2), solid=False):
                [lambda: H.bedak(), lambda: H.semprotan(), lambda: H.botol("Orange", h=.15), lambda: H.pomade()][i]()
        with H.at(-.18, 0, 0):
            H.boks_styrofoam(.36, .28, .26, "Card")
        with H.at(.24, 0, 0):
            H.boks_styrofoam(.36, .28, .30, "Card")
    with H.at(.62, 0, .72):
        H.bakso("LightGrey", 1, -2.4)
    with H.at(1.20, 0, .45):
        H.ember("Pink", .16, .26)
    with H.at(1.42, 0, -.05, 20):
        H.pengki(dirt=True)
    with H.at(-1.42, 0, .50):
        H.ember("Teal", .15, .25, "Water")
    with H.at(1.37, 1.38, 1.30, 6, solid=False):
        H.papan("pangkas rambut pohon", ["PANGKAS RAMBUT", "DEWASA & ANAK"], .78, .40, back=(224, 200, 150), ink=(110, 60, 38), frame="Panel")
    with H.at(.55, 1.88, .1, solid=False):
        H.bohlam(.16, 1.4)
    with H.at(-1.38, 1.15, 1.22, 0, solid=False):
        H.box("Dark", -.05, .05, 0, .30, -.04, .04); H.box("Lamp", -.035, .035, .05, .25, .04, .045); H.rod("Black", (0, .30, 0), (0, .60, 0), .005, 5)


@shop("barbershop", "building")
def barbershop(H):
    W, D, f, h = 4.4, 4.6, .16, 3.05; X, Z = W / 2, D / 2; m = "Render"
    H.lantai(-X - .15, X + .15, -Z - .1, Z + .75, f, "Pave"); H.box("Floor2", -X + .1, X - .1, f, f + .004, -Z + .1, Z - .1); y = h - f
    H.tembok(m, (X, f, -Z), L, W, y, ((.35, 0, 1.20, 2.05), (2.2, 2.15, 2.65, 2.45)), .14, "Inner"); H.tembok(m, (-X, f, -Z + .14), F, D - .44, y, (), .14, "Inner"); H.tembok(m, (X, f, Z - .30), B, D - .44, y, ((.6, .85, 2.7, 2.2),), .14, "Inner"); H.jendela((X, f, Z - .30), B, .6, .85, 2.7, 2.2, 3, "Black")
    H.box("Hitam3", X - 1.20, X - .35, f, f + 2.05, -Z + .04, -Z + .08); H.box("Steel", X - 1.12, X - 1.09, f + .95, f + 1.08, -Z - .0, -Z + .04); H.block(X - 1.2, X - .35, -Z, -Z + .1, 2.1); [H.box("Dark", X - 2.65, X - 2.2, f + 2.17 + i * .045, f + 2.19 + i * .045, -Z + .02, -Z + .06) for i in range(6)]
    # brick pillars, glass between, the dark fascia
    for x in (-X, X - .55):
        H.solid("Bata", rect(0, 0, .55, y), (x, f, Z - .30), R, UP, .34, tex=1.1, grid=.6); H.sheet("Bata", rect(0, 0, .34, y), (x, f, Z - .30), F, UP, 1.1); H.sheet("Bata", rect(0, 0, .34, y), (x + .55, f, Z + .04), B, UP, 1.1); H.block(x, x + .55, Z - .3, Z + .04, y)
    H.box("Hitam2", -X + .55, X - .55, f + 2.35, h, Z - .20, Z - .02); g = (-X + .55, f, Z - .06); w = W - 1.10
    H.jendela(g, R, 0, 0, w * .33, 2.35, 1, "Black", .02); H.jendela(g, R, w * .67, 0, w, 2.35, 1, "Black", .02); H.box("Black", -X + .55 + w * .33, -X + .55 + w * .67, f + 2.28, f + 2.35, Z - .13, Z - .07)
    with H.at(-X + .55 + w * .33, f, Z - .10, 62):                      # the door stands open
        H.box("Black", 0, w * .34, 0, .10, -.02, .02); H.box("Black", 0, w * .34, 2.19, 2.27, -.02, .02); [H.box("Black", x - .03, x + .03, .10, 2.19, -.02, .02) for x in (.03, w * .34 - .03)]; H.sheet("Glass", rect(.06, .1, w * .34 - .06, 2.19), (0, 0, 0), R, UP); H.box("Steel", w * .34 - .12, w * .34 - .09, .8, 1.4, -.05, .05)
    with H.at(0, f + 2.40, Z - .015, solid=False):
        H.papan("barbershop", "BARBERSHOP - HAIR & SHAVE", w - .10, .44, back=(36, 36, 38), ink=(250, 226, 176), frame="Brass", glow=.7)
    with H.at(-X + .27, f + 1.35, Z + .04, solid=False):
        H.tiang_cukur(.90)
    # roof
    H.box("Slab", -X, X, h, h + .10, -Z, Z); H.box("Inner", -X + .14, X - .14, h - .012, h, -Z + .14, Z - .30)
    for a in ((-X - .06, X + .06, Z - .10, Z + .08), (-X - .06, X + .06, -Z - .06, -Z + .10), (-X - .06, -X + .10, -Z + .10, Z - .10), (X - .10, X + .06, -Z + .10, Z - .10)):
        H.box("Render", a[0], a[1], h, h + .42, a[2], a[3])
    # inside: two chairs before mirrors along the left wall
    for z in (-1.0, .55):
        with H.at(-X + .15, f, z, 90):
            H.meja_cukur(1.25, "Oak")
            with H.at(0, .95, 0, solid=False):
                H.cermin(.80, 1.05, "Black")
        with H.at(-X + 1.15, f, z, -90 - 0):
            H.kursi_cukur("Dark", -np.pi / 2)
    with H.at(X - .50, f, -.55, -90):
        H.sofa(1.5, "Hitam3")
    with H.at(X - .45, f, -1.75):
        H.pot_tanaman(1.0, "Clay", 4)
    with H.at(.2, 1.35, -Z + .15, solid=False):
        H.rak_dinding(1.0, .80, .18, 3, "Oak", lambda H, i, w: [H.botolan(x, i) for x in np.linspace(-w / 2 + .06, w / 2 - .06, 7)])
    with H.at(-1.35, 1.35, -Z + .15, solid=False):
        H.poster_potong(.55, .70)
    for z in (-1.3, -.2, .9):
        for x in (-1.0, .9):
            with H.at(x, h - .02, z, solid=False):
                H.lampu_gantung(.45)
    with H.at(.15, f, Z + .42):
        H.keset(.9, .5)
    with H.at(-1.35, 2.05, -Z - .01, 180, solid=False):
        H.ac_luar()
    H.rod("LightGrey", (-.95, 2.2, -Z - .04), (-.95, h, -Z - .04), .02, 8)


LOOK["Floor2"] = lambda M, n: M(n, image=tiles((172, 170, 166), cols=4, rows=4), rough=.4, coat=.2)


@part
def botolan(H, x, i):
    with H.at(x, 0, 0, solid=False):
        [lambda: H.pomade(), lambda: H.botol("Green"), lambda: H.botol("Dark", h=.17), lambda: H.bedak(), lambda: H.botol("Brown", h=.12)][int(abs(x) * 10 + i * 2) % 5]()


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        H = Lapak(); fn, kind = ALL[n]; fn(H); H.done(sys.argv[1], n, kind=kind)
