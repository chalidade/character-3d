"""Night tents, modern kiosks, coffee stalls and angkringan. python3 tenda.py out-folder [name...]"""
import sys
from importlib import import_module
from struktur import *

G, S = import_module("gerobak-umkm"), import_module("stand-umkm"); bowls_of, satay, BOXES, tins, sayuran, pole, lash = G.bowls_of, G.satay, G.BOXES, G.tins, G.sayuran, S.pole, S.lash
ALL = {}
stall = lambda name: (lambda fn: ALL.setdefault(name, fn))


# --- shared ----------------------------------------------------------------------------------------------------------------------------------------
@part
def rangka(H, W, D, ye, yr, mat="bamboo", r=.034, mid=False):
    """Poles and purlins of a gable tent, the ridge along x."""
    X, Z = W / 2, D / 2; tube = (lambda p, q, k=1.: pole(H, p, q, r * k)) if mat == "bamboo" else (lambda p, q, k=1.: H.rod(mat, p, q, r * k * .8, 12))
    for x in (-X, X):
        for z in (-Z, Z):
            tube((x, 0, z), (x, ye, z)); H.block(x - .05, x + .05, z - .05, z + .05, ye); lash(H, (x, ye - .05, z), r * 1.12) if mat == "bamboo" else H.box(mat, x - .06, x + .06, 0, .008, z - .06, z + .06)
        tube((x, ye, -Z), (x, ye, Z), .8); tube((x, ye, 0), (x, yr, 0), .8); [tube((x, ye, s * Z), (x, yr, 0), .75) for s in (-1, 1)]
    for z, y in ((-Z, ye), (Z, ye), (0, yr)):
        tube((-X - .05, y, z), (X + .05, y, z), .8)


@part
def tali(H, p, q):
    """A guy rope from p down to a peg at q."""
    H.rod("String", p, (q[0], .06, q[2]), .005, 5); H.rod("Iron", (q[0] + .01, .13, q[2]), (q[0] - .02, -.0, q[2]), .010, 6)


@part
def bohlam_deret(H, p, q, n):
    """Bulbs on a cord from p to q."""
    p, q = np.array(p, float), np.array(q, float); H.lampu_senar(p, q, n, .05, 1.3)


@part
def meja_baja(H, w, d=.56, h=.82, back="rak"):
    H.badan(w, d, .06, h - .095, "Tin", "Ash", False, back, bar=.032, inner="Tin"); H.meja(w + .04, d + .04, h, mat="Ash"); [H.box("Dark", x - .02, x + .02, 0, .06, z - .02, z + .02) for x in (-w / 2 + .04, w / 2 - .04) for z in (-d / 2 + .04, d / 2 - .04)]


@part
def meja_rendah(H, w=.84, d=.52, h=.30, mat="Wood"):
    """A low table for sitting on the floor."""
    H.meja(w, d, h, .03, mat); [H.box(mat, x * (w / 2 - .05) - .022, x * (w / 2 - .05) + .022, 0, h - .03, z * (d / 2 - .05) - .022, z * (d / 2 - .05) + .022) for x in (-1, 1) for z in (-1, 1)]; [H.box(mat, -w / 2 + .06, w / 2 - .06, h - .075, h - .03, z * (d / 2 - .05) - .010, z * (d / 2 - .05) + .010) for z in (-1, 1)]; H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def ac_luar(H):
    """The outdoor unit of an air conditioner, its back at z = 0, on two brackets."""
    H.soft("White", (0, .27, .16), (.74, .50, .26), .012, .5); H.turned("Dark", (-.12, .27, .289), F, [(0, 0), (0, .20), (.004, .20), (.005, 0)], 34)
    for r in (.05, .09, .13, .17, .20):
        t = np.linspace(0, 2 * np.pi, 33); H.bent("LightGrey", np.stack([-.12 + r * np.cos(t), .27 + r * np.sin(t), 0 * t + .300], 1), .004, 5, step=.05)
    [H.rod("LightGrey", (-.12, .27, .300), (-.12 + .2 * np.cos(a), .27 + .2 * np.sin(a), .300), .004, 5) for a in np.arange(6) * np.pi / 3]; [H.box("Tin", x - .015, x + .015, -.01, .02, 0, .30) for x in (-.26, .26)]; [H.box("Grey", .18, .33, y, y + .006, .29, .293) for y in np.arange(.10, .45, .03)]


@part
def pot_tanaman(H, h=.95, pot="Grey", s=0):
    H.palm(0, 0, 0, h, 12, pot, .16, s); H.block(-.17, .17, -.17, .17, .5)


# --- the blue night tent of martabak and fried rice ------------------------------------------------------------------------------------------------
def tenda(H, back, left, middle, right, board, seats):
    W, D, ye, yr = 3.30, 2.30, 2.10, 2.66; X, Z = W / 2, D / 2; T = .82
    H.rangka(W, D, ye, yr); H.atap_terpal(W, D, ye + .13, yr + .11, "TarpBlue", .16, .22, .20, .04, bays=4)
    with H.at(0, .02, -Z - .03):
        H.dinding_terpal(W, ye - .02, "TarpOrange")
    H.block(-X, X, -Z - .06, -Z, 2.)
    a, b, c = (-X - .04, ye + .02), (-X - .55, ye - .05), (-X - 1.05, ye - .20); H.terpal([[(x, y - .03 * (i % 2), z) for i, z in enumerate(np.linspace(-Z, Z, 4))] for x, y in (a, b, c, (c[0] - .02, c[1] - .12))], "TarpOrange", 1., .04, 5)
    for z in (-Z, Z):
        pole(H, (-X - .04, .95 if z > 0 else .8, z), (c[0], c[1] - .01, z), .024); H.tali((c[0], c[1], z), (c[0] - .32, 0, z * 1.12))
    pole(H, (c[0], c[1], -Z - .06), (c[0], c[1], Z + .06), .022); H.tali((X, ye, Z), (X + .40, 0, Z + .30)); H.tali((X, ye, -Z), (X + .40, 0, -Z - .2)); H.bohlam_deret((-X, ye - .06, Z - .02), (X, ye - .06, Z - .02), 6); H.bohlam_deret((-X + .02, ye - .06, -Z), (-X + .02, ye - .06, Z), 4)
    for x, w, what in ((-.36, 1.25, middle), (.92, 1.28, right)):
        with H.at(x, 0, Z - .34):
            H.meja_baja(w)
            with H.at(0, T, 0, solid=False):
                what(H)
    with H.at(-X + .12, 0, -.10, -90):
        H.meja_baja(1.55, .60)
        with H.at(0, T, 0, solid=False):
            left(H)
    with H.at(.25, 0, -Z + .36):
        H.meja_baja(1.9, .46, .84); H.box("Tin", -.9, .1, 1.20, 1.215, -.20, .12); [H.rod("Tin", (x, .84, z), (x, 1.2, z), .010, 7) for x in (-.88, .08) for z in (-.18, .10)]
        with H.at(0, .84, 0, solid=False):
            back(H)
    with H.at(X + .42, 0, Z - .10, 14):
        H.aframe(*board, w=.48, h=.90, chalk=True)
    for x, z in ((-X + .02, Z + .10), (-X + .32, Z + .20)):
        with H.at(x, 0, z):
            H.tabung(mat="GasGrey", h=.52)
    seats(H)


def ember_adonan(H, x, z=0., m="Batter", s=1.):
    with H.at(x, 0, z, solid=False):
        H.ember("White", .11 * s, .20 * s); H.disc(m, 0, .165 * s, 0, .098 * s)


@stall("tenda-martabak")
def tenda_martabak(H):
    def left(H):
        for x, k in ((-.52, "b"), (-.10, "b"), (.38, "k")):
            with H.at(x, 0, .02, 0 if k == "k" else 40):
                H.burner(0, 0, 0, .13)
                with H.at(0, .045, 0):
                    H.panci_bulat(.18) if k == "b" else H.panci_kotak(.40, .34)

    def middle(H):
        for x, m in ((-.48, "Tomato"), (-.30, "Scallion"), (-.12, "Meat")):
            with H.at(x, 0, .12):
                H.mangkuk_baja(.08, .06, m)
        with H.at(-.33, 0, -.10):
            H.martabak_telur(2)
        with H.at(.18, 0, .06):
            H.talenan(.42, .28, food="Butter")
        with H.at(.05, 0, -.18):
            H.selai("Choc")
        with H.at(.17, 0, -.18):
            H.selai("Nuts", "Yellow", "KACANG")
        with H.at(.45, 0, -.06):
            H.keju()

    def right(H):
        with H.at(-.30, 0, .0):
            H.etalase(.56, .42, .34, 1, (jejer(3, lambda H: H.lathe("Pancake", (0, 0, 0), [(0, 0), (0, .075), (.025, .08), (.04, .07), (.045, 0)], 22), 2),))
        with H.at(.32, 0, .0):
            H.etalase(.46, .40, .58, 2, (BOXES, nampan("Bread", 2)))
            with H.at(0, .59, 0):
                H.kotak_martabak(3)

    def back(H):
        ember_adonan(H, -.70); ember_adonan(H, -.40, 0, "Milk")
        with H.at(.45, 0, 0, 10):
            H.kotak_martabak(7)
        with H.at(.76, 0, .02):
            H.kresek(1.)
        [ember_adonan_shelf(H, x) for x in (-.7, -.42, -.14)]

    def seats(H):
        for i, x in enumerate((.05, .72, 1.36)):
            with H.at(x, 0, 1.15 + .42, 180 + (i - 1) * 7):
                H.kursi_plastik("Grey", 0.)
    tenda(H, back, left, middle, right, ("menu martabak tenda", (("MENU", .19), ("Manis cokelat|20", .085), ("Manis keju|25", .085), ("Telur biasa|22", .085), ("Telur spesial|30", .085))), seats)


def ember_adonan_shelf(H, x):
    with H.at(x, .376, -.05, solid=False):
        H.toples("Milk" if x < -.5 else "Choc", .07, .17, "White")


@stall("tenda-nasgor")
def tenda_nasgor(H):
    def left(H):
        with H.at(-.42, 0, .02):
            H.burner(0, 0, 0, .15)
            with H.at(0, .045, 0):
                H.wajan(.25, food="Noodle")
        with H.at(.18, 0, .02):
            H.burner(0, 0, 0, .15)
            with H.at(0, .045, 0):
                H.wajan(.25, food="Rice")
        with H.at(.62, 0, .0):
            H.telur(2, 4)

    def middle(H):
        with H.at(-.36, 0, .02):
            H.piring("White", 11)
        with H.at(-.08, 0, .12):
            H.saus_meja()
        with H.at(-.06, 0, -.12):
            H.tempat_sendok("Red")
        with H.at(.34, 0, .0):
            H.talenan(.40, .26, food="Tomato")

    def right(H):
        with H.at(-.26, 0, .0):
            H.etalase(.62, .44, .52, 2, (sayuran, bowls_of("Bakso", "Noodle", "Tofu")))
        with H.at(.34, 0, .02):
            H.toples("Cracker", .10, .26, "Red")
        with H.at(.54, 0, .02):
            H.toples("Cracker", .08, .22, "Red")

    def back(H):
        with H.at(-.62, 0, 0):
            H.dandang(.17, .26, 1)
        with H.at(-.22, 0, 0):
            H.piring("White", 9)
        with H.at(.55, 0, 0):
            H.krat_sayur(("kol",), "Green")
        [ember_adonan_shelf(H, x) for x in (-.7, -.42)]

    def seats(H):
        for x in (-.36, .92):
            with H.at(x, 0, 1.15 + .36):
                H.bangku_panjang(1.12, .26, .45, "Panel", (np.pi,), 2)
    tenda(H, back, left, middle, right, ("menu nasgor tenda", (("MENU", .19), ("Nasi goreng|14", .085), ("Mie goreng|13", .085), ("Bihun|13", .085), ("Capcay|15", .085))), seats)


# --- the dark kiosk with lit signs --------------------------------------------------------------------------------------------------------------------
def kios(H, sign, words, rows, front, left, back, extra):
    W, D, h = 3.00, 2.60, 2.36; X, Z = W / 2, D / 2; T = .98; b = .09
    H.floor(-X, X, -Z, Z, .06); H.box("Hitam2", -X, X, 0, .06, -Z, Z)
    for x in (-X, X - b):
        for z in (-Z, Z - b):
            H.box("Hitam2", x, x + b, .06, h, z, z + b); H.block(x, x + b, z, z + b, h)
    for z in (-Z, Z - b):
        H.box("Hitam2", -X + b, X - b, h - .08, h, z, z + b); H.box("Hitam2", -X + b, X - b, .06, .14, z, z + b)
    for x in (-X, X - b):
        H.box("Hitam2", x, x + b, h - .08, h, -Z + b, Z - b); H.box("Hitam2", x, x + b, .06, .14, -Z + b, Z - b)
    # the parapet, a flat roof within it and the chimney
    p = .46; q = .06
    for a in ((-X - q, X + q, h, h + p, Z + q - .05, Z + q), (-X - q, X + q, h, h + p, -Z - q, -Z - q + .05), (-X - q, -X - q + .05, h, h + p, -Z - q + .05, Z + q - .05), (X + q - .05, X + q, h, h + p, -Z - q + .05, Z + q - .05)):
        H.box("Hitam2", *a)
    H.zinc(np.array([-X, h + .30, Z]), np.array(R, float), np.array(B, float), W, D, "ZincDark"); H.box("Inner", -X, X, h - .02, h, -Z, Z)
    with H.at(-X + .55, h + .28, -Z + .80, solid=False):
        H.box("Tin", -.13, .13, 0, .40, -.13, .13); H.box("Tin", -.20, .20, .46, .49, -.20, .20); [H.box("Tin", x, x + .02, .40, .46, z, z + .02) for x in (-.13, .11) for z in (-.13, .11)]
    with H.at(0, h + .05, Z + q + .002, solid=False):
        H.papan(sign, words[0], W - .50, .36, words[1], back=(34, 34, 38), ink=(255, 214, 128), frame="Neon", glow=.9)
    with H.at(-X - q - .002, h + .07, 0, -90, solid=False):
        H.papan(sign + " samping", words[2], 1.70, .32, words[3], back=(34, 34, 38), ink=(255, 214, 128), frame="Neon", glow=.9)
    # walls: timber below the counters in front and to the left, steel behind and to the right
    H.panel("Kayu2", (-X + b, .14, Z - .02), R, W - 2 * b, T - .19, True, pitch=.10); H.panel("Kayu2", (-X + .02, .14, -Z + 1.0), F, D - 1.0 - b, T - .19, True, pitch=.10); H.panel("Hitam2", (-X + .02, .06, -Z + b), F, 1.0 - b, h - .1, False); H.box("Hitam2", -X, -X + b, .06, h, -Z + 1.0 - .04, -Z + 1.04)
    H.panel("Hitam2", (X - .02, .06, Z - b), B, D - 2 * b, h - .1, True, pitch=.40); H.panel("Hitam2", (X - b, .06, -Z + .02), L, W - 2 * b, h - .1, True, pitch=.40)
    H.block(-X, X, -Z, -Z + .1, h); H.block(X - .1, X, -Z, Z, h); H.block(-X, -X + .1, -Z, -Z + 1., h); H.block(-X, X, Z - .5, Z + .14, T); H.block(-X - .14, -X + .5, -Z + 1., Z, T)
    for a in ((-X - .14, X + .02, T - .045, T, Z - .50, Z + .16), (-X - .14, -X + .46, T - .045, T, -Z + 1.0, Z - .50)):
        H.box("Kayu2", *a)
    # zinc hoods over both counters
    for o, a, w in (((-X - .02, h - .06, Z + .02), R, W + .04), ((-X - .02, h - .06, -Z + .9), F, D - .9)):
        o, a = np.array(o, float), np.array(a, float); n = np.cross(a, HIGH); d = n * .74 - HIGH * .24; l = np.linalg.norm(d); H.zinc(o + d, a, -d / l, w, l, "ZincBaru")
        for s in np.linspace(.08, w - .08, 3 if w > 2 else 2):
            H.beam("Hitam2", o + a * s - HIGH * .52 - n * .02, o + a * s + d * .92 - HIGH * .03, .028, .028, a)
        H.beam("Hitam2", o + d - HIGH * .02 + a * .02, o + d - HIGH * .02 + a * (w - .02), .025, .035, HIGH)
    for x in (-.75, .75):
        with H.at(x, h - .02, .15, solid=False):
            H.bohlam(.18, 1.5)
    with H.at(0, T, Z - .20, solid=False):
        front(H)
    with H.at(-X + .17, T, .25, -90, solid=False):
        left(H)
    # the kitchen at the back: a steel bench, a hood, menu boards on the wall
    with H.at(.05, .06, -Z + .42):
        H.meja_baja(2.3, .56, .88)
        with H.at(0, .88, 0, solid=False):
            back(H)
    for i, x in enumerate((-.55, .10)):
        with H.at(x, 1.72, -Z + .06, solid=False):
            H.menu_gantung(f"{sign} menu {i}", .46, .36, True, rows=rows[i], size=(460, 360))
    H.solid("Ash", Polygon([(0, 0), (.62, 0), (.44, .26), (.18, .26)]), (-1.32, 1.62, -Z + .06), R, UP, .40, back=True)
    # behind: a door, the cool box of the air conditioner
    H.pintu_besi((.62, .06, -Z + .015), .84, 2.0, "Hitam3"); 
    with H.at(-.95, .16, -Z + .01, 180, solid=False):
        H.ac_luar()
    H.block(-1.35, -.55, -Z - .32, -Z, .7); extra(H, X, Z)


LOOK["ZincBaru"] = lambda M, n: M(n, image=rusted((176, 182, 186), amount=.03, seed=21), rough=.45, metal=.35, double=True)
LOOK["Bag2"] = lambda M, n: M(n, image=paint((158, 124, 80), 4, .25), rough=.9)
LOOK["Hitam2"], LOOK["Hitam3"], LOOK["Kayu2"] = (lambda M, n: M(n, image=paint((62, 66, 72), 3, .18), rough=.5)), (lambda M, n: M(n, lin((74, 78, 84)), .5)), (lambda M, n: M(n, image=wood((162, 108, 68), seed=5), rough=.65))


def kasir_boks(H):
    with H.at(.02, 0, 0):
        H.kasir()
    with H.at(.42, 0, -.02, 8):
        H.kotak_martabak(7)
    with H.at(.70, 0, -.02, -6):
        H.kotak_martabak(6)
    with H.at(1.05, 0, 0):
        H.kresek(.9)


def kios_luar(bench=True):
    def extra(H, X, Z):
        with H.at(-X - .35, 0, -.25, 0):
            H.pot_tanaman(1.0, "LightGrey", 2)
        with H.at(X + .30, 0, Z - .05):
            H.pot_tanaman(.95, "LightGrey", 5)
        with H.at(.72, 0, Z + .46):
            H.bangku_panjang(1.25, .30, .45, "Kayu2", (0.,), 2)
    return extra


@stall("kios-martabak")
def kios_martabak(H):
    def front(H):
        with H.at(-.95, 0, .02):
            H.panci_bulat(.17)
        with H.at(-.50, 0, .02):
            H.panci_kotak(.36, .32)
        kasir_boks(H)

    def left(H):
        with H.at(0, 0, .02):
            H.etalase(1.25, .44, .36, 1, (bowls_of("Choc", "Nuts", "Cheese", "Tomato", "Scallion", "Meat"),), lean=.14)

    def back(H):
        for x in (-.95, -.55):
            with H.at(x, 0, 0):
                H.burner(0, 0, 0, .13)
                with H.at(0, .045, 0):
                    H.panci_bulat(.17)
        ember_adonan(H, .15); ember_adonan(H, .45, 0, "Milk")
        with H.at(.88, 0, 0):
            H.kotak_martabak(8)
    kios(H, "martabak kekinian", ("MARTABAK KEKINIAN", "Manis & telur", "MARTABAK", "Dibuat saat dipesan"), (("Cokelat|20", "Keju|25", "Kacang|20", "Campur|28"), ("Telur 2|20", "Telur 3|26", "Spesial|32")), front, left, back, kios_luar())


@stall("kios-nasgor")
def kios_nasgor(H):
    def front(H):
        with H.at(-.95, 0, .02):
            H.piring("White", 9)
        with H.at(-.62, 0, .10):
            H.saus_meja()
        with H.at(-.42, 0, -.06):
            H.tempat_sendok("Red")
        with H.at(-.10, 0, 0):
            H.toples("Cracker", .09, .24, "Red")
        with H.at(.32, 0, 0):
            H.kasir()
        with H.at(.80, 0, 0):
            H.kresek(.9)

    def left(H):
        with H.at(0, 0, .02):
            H.etalase(1.25, .44, .42, 1, (sayuran,), lean=.12)

    def back(H):
        for x, f in ((-.90, "Rice"), (-.38, "Noodle")):
            with H.at(x, 0, 0):
                H.burner(0, 0, 0, .14)
                with H.at(0, .045, 0):
                    H.wajan(.23, food=f)
        with H.at(.25, 0, 0):
            H.dandang(.15, .24, 1)
        with H.at(.78, 0, 0):
            H.telur(3, 5)
    kios(H, "nasgor kekinian", ("NASI GORENG KEKINIAN", "Mie goreng - bihun - capcay", "NASI GORENG", "Buka sampai malam"), (("Nasi goreng|14", "Nasi gila|18", "Nasi pete|16", "Magelangan|16"), ("Mie goreng|13", "Bihun|13", "Capcay|15")), front, left, back, kios_luar())


# --- satay --------------------------------------------------------------------------------------------------------------------------------------------
LOOK["Kuning2"] = lambda M, n: M(n, image=tarp([(226, 168, 58)]), rough=.55, double=True)
LOOK["Merah2"] = lambda M, n: M(n, image=tarp([(172, 66, 58)]), rough=.65, double=True)


@stall("tenda-sate-padang")
def padang(H):
    W, D, ye, yr = 3.10, 2.30, 2.10, 2.72; X, Z = W / 2, D / 2; T = .82
    H.rangka(W, D, ye, yr, "Tin", .034); H.atap_terpal(W, D, ye + .11, yr + .09, "Kuning2", .14, .20, .22, .04, bays=4)
    with H.at(0, .02, -Z - .03):
        H.dinding_terpal(W, ye - .02, "Merah2")
    with H.at(-X - .03, .02, -Z * .5, -90):
        H.dinding_terpal(Z, ye - .02, "Merah2", 4)
    H.block(-X, X, -Z - .06, -Z, 2.); H.block(-X - .06, -X, -Z, 0, 2.)
    for x in (-X, X):
        for z in (-Z, Z):
            H.tali((x, ye, z), (x + np.sign(x) * .42, 0, z + np.sign(z) * .25))
    with H.at(.02, ye - .40, Z + .24, solid=False):
        H.papan("sate padang", "SATE PADANG - KHAS MINANG", 2.3, .30, back=(240, 190, 80), ink=(150, 40, 34), frame="Merah2")
        [H.rod("Rope", (x, .29, .01), (x, .45, -.06), .004, 5) for x in (-1.1, 1.1)]
    with H.at(-.45, 0, Z - .34):
        H.meja_baja(1.10)
        with H.at(-.30, T, 0, solid=False):
            H.burner(0, 0, 0, .16)
            with H.at(0, .045, 0):
                H.dandang(.20, .30, None, "Pancake")
        with H.at(.16, T, .06, solid=False):
            H.talenan(.34, .24, food="Satay")
        with H.at(.44, T, -.05, solid=False):
            H.toples("Chilisauce", .05, .13, "Red")
    with H.at(.78, 0, Z - .34):
        H.meja_lipat(1.35, .60, T, "Wood")
        for x, r in ((-.45, .085), (-.12, .085)):
            with H.at(x, T, -.10, solid=False):
                H.toples("Cracker", r, .27, "Red")
        with H.at(-.30, T, .16, solid=False):
            H.talenan(.32, .20, food="Satay")
        with H.at(.20, T, .02, solid=False):
            H.ketupat(4)
        with H.at(.48, T, .0, solid=False):
            H.kertas(9)
    with H.at(-X + .06, 0, .22, -90):
        H.meja_baja(1.0, .50, .72)
        with H.at(0, .72, 0, solid=False):
            H.pembakar(.86, .30, .14, 14)
    with H.at(-X + .08, 1.45, Z - .10, -90, solid=False):
        H.kipas_bambu(.26)
    with H.at(X - .10, ye - .12, Z + .05, solid=False):
        for i in range(4):
            with H.at((i % 2) * .08 - .04, -.24 - i * .055, 0, i * 40, solid=False):
                H.ketupat(1)
        H.rod("String", (0, -.2, 0), (0, .10, 0), .003, 4)
    with H.at(.10, 0, -Z + .38):
        H.meja_lipat(1.7, .52, .78, "Wood")
        for x, k in ((-.62, "Grey"), (-.34, "Green"), (-.06, "Green")):
            with H.at(x, .78, 0, solid=False):
                H.piring(k, 9)
        with H.at(.32, .78, 0, solid=False):
            H.ulekan_daun(6, .36)
        with H.at(-.4, 0, -.02):
            H.ember("Blue", .16, .28, "Water")
        with H.at(.25, 0, 0):
            H.boks_styrofoam()
    with H.at(-X + .20, 0, Z + .12):
        H.tabung()
    with H.at(.25, ye - .02, 0, solid=False):
        H.bohlam(.35, 1.5)
    for x in (-.35, .92):
        with H.at(x, 0, Z + .40):
            H.bangku_panjang(1.12, .26, .45, "Wood", (np.pi,), 2)


@part
def lemari_pikul(H, h=.72, open_=False):
    """One of the two chests that hang from the shoulder pole, with its slings of bamboo."""
    w = .23
    for x in (-1, 1):
        for z in (-1, 1):
            H.box("Panel", x * w - .020, x * w + .020, 0, h, z * w - .020, z * w + .020)
    H.box("Panel", -w - .03, w + .03, h, h + .025, -w - .03, w + .03); H.box("Panel", -w, w, .12, .14, -w, w); H.block(-w, w, -w, w, h)
    for a, o in ((R, (-w, .12, w)), (B, (w, .12, w)), (L, (w, .12, -w)), (F, (-w, .12, -w))):
        if not (open_ and a is R):
            H.panel("Panel", o, a, 2 * w, h - .12, True, .014, .09)
    if open_:
        H.box("Panel", -w, w, .40, .415, -w, w)
        for y in (.14, .415):
            with H.at(0, y, .04, solid=False):
                H.ulekan_daun(4, .30) if y < .3 else H.piring("Green", 6)
    else:
        H.box("Dark", -.004, .004, .14, h - .03, w + .001, w + .003); [H.turned("Steel", (x, .44, w), F, [(0, .010), (.02, .010), (.021, 0)], 8) for x in (-.04, .04)]


@stall("pikulan-sate")
def pikulan(H):
    ya, yb = 1.60, 1.60; xs = .82; t = np.linspace(-1.18, 1.18, 21); f = lambda x: 1.60 + .10 * (1 - (x / 1.2) ** 2)
    H.bent("Bamboo", np.stack([t, f(t), 0 * t], 1), .030, 12, step=.05)
    for x in np.arange(-1.05, 1.1, .30):
        H.turned("Bamboo", (x - .012, f(x), 0), R, [(0, .031), (.012, .035), (.024, .031)], 12)
    for e, op in ((-1, False), (1, True)):
        with H.at(e * xs, 0, 0, 0):
            H.lemari_pikul(.72, op)
            for z in (-1, 1):
                y = f(xs); H.bent("Bamboo", [(-.24, .10, z * .245), (-.235, .80, z * .24), (-.13, y - .42, z * .11), (-.012, y - .02, z * .045), (.012, y - .02, z * .045), (.13, y - .42, z * .11), (.235, .80, z * .24), (.24, .10, z * .245)], .013, 8, step=.05)
            H.bent("Rope", [(-.02, f(xs) - .05, .06), (0, f(xs) + .04, 0), (.02, f(xs) - .05, -.06)], .012, 7, step=.02)
    with H.at(-xs, .745, 0, solid=False):
        H.pembakar(.62, .30, .10, 9, legs=False)
    with H.at(xs, .745, 0, solid=False):
        H.etalase(.44, .42, .34, 2, (satay(), satay()), "Panel")
    with H.at(-.08, 0, .38):
        H.lathe("Rattan", (0, 0, 0), [(0, 0), (0, .15), (.15, .19), (.30, .205), (.30, .19), (.05, .14), (.05, 0)], 30); H.block(-.2, .2, -.2, .2, .3); [H.lump("Banana", (H.r.uniform(-.08, .08), .27 + i * .018, H.r.uniform(-.06, .06)), .26, .05, i * 1.1, .4, .35, i, .1) for i in range(4)]
    with H.at(1.12, 1.33, 0, solid=False):
        H.lentera(.22); H.rod("Iron", (0, .20, 0), (0, .31, 0), .004, 5)
    with H.at(-.08, 0, -.34):
        H.bangku_kecil(.30, .24, .28, "Panel", face=0.)
    with H.at(-xs, .52, .262, solid=False):
        H.kipas_bambu(.16)


# --- coffee -------------------------------------------------------------------------------------------------------------------------------------------
@stall("warkop-kayu")
def warkop(H):
    W, D, h = 2.70, 1.90, .88; X, Z = W / 2, D / 2; T = h
    H.tiang4(W, D, 0, 2.16, "Panel", .08); H.pelana(W, D, 2.14, 2.66, "ZincOld", .26, .26, "Panel", "Panel")
    for o, a, w in (((-X + .02, .04, Z - .02), R, W - .04), ((-X + .02, .04, -Z + .02), F, D - .04), ((X - .02, .04, Z - .02), B, D - .04), ((X - .02, .04, -Z + .02), L, 1.7)):
        H.panel("Panel", o, a, w, T - .08, True, .02, .13)
    for a in ((-X - .22, X + .22, T - .04, T, Z - .34, Z + .22), (-X - .22, -X + .30, T - .04, T, -Z - .04, Z - .34), (X - .30, X + .22, T - .04, T, -Z - .04, Z - .34)):
        H.box("Wood", *a)
    H.block(-X, X, Z - .34, Z + .1, T); H.block(-X, -X + .3, -Z, Z, T); H.block(X - .3, X, -Z, Z, T); H.block(-.75, X, -Z, -Z + .1, T)
    H.panel("Panel", (X - .06, 1.45, -Z + .03), L, W - .12, .70, True, .02, .13)
    for z, r in ((Z + .235, 0),):
        with H.at(0, 1.73, z, r, solid=False):
            H.papan("warkop kopi seduh", "WARKOP - KOPI SEDUH & MIE INSTAN", 2.35, .24, back=(230, 210, 170), ink=(84, 50, 34), frame="Wood")
    with H.at(-X - .03, 2.10, .0, -90, solid=False):
        H.tenda_depan(D + .10, .72, .30, "TarpBlue", 3., .13, arm="Panel")
    with H.at(-X + .16, T, .10, -90, solid=False):
        H.kompor(3, .92)
        for i, x in enumerate((-.30, .0, .30)):
            with H.at(x, .165, -.02, -35 + i * 12):
                H.ceret(.085)
    for i, (x, m) in enumerate(((-.98, "Cracker"), (-.76, "Bread"), (-.54, "Nuts"))):
        with H.at(x, T, Z - .06, solid=False):
            H.toples(m, .078, .21, "Steel")
    with H.at(-.16, T, Z - .08, solid=False):
        H.mi_instan(4, 2, 3)
    for i in range(3):
        with H.at(.22 + i * .10, T, Z - .02, solid=False):
            H.kaleng("susu", ("SUSU", "KENTAL"), h=.095, r=.043)
    with H.at(.88, T, Z - .10, solid=False):
        H.etalase(.62, .38, .46, 2, (nampan("Tofu", 2), nampan("Bread", 2)), "Wood")
        for x in (-.18, .0, .18):
            with H.at(x, .47, 0, solid=False):
                H.toples("Ginger" if x else "Sugar", .05, .11)
    for i in range(3):
        with H.at(X + .02, T, .30 - i * .16, solid=False):
            H.gelas("Tea" if i else "Milk")
    with H.at(-X + .34, 1.98, Z - .10, solid=False):
        H.renteng(6, 4, .10)
    with H.at(X - .30, 1.98, Z - .10, solid=False):
        H.renteng(6, 3, .10, 3)
    with H.at(-X + .06, 1.98, -.45, 90, solid=False):
        H.renteng(6, 4, .10, 2)
    with H.at(.30, 0, -Z + .32):
        H.badan(1.5, .42, 0, .80, "Wood", "Panel", True, "tutup"); H.meja(1.54, .46, .835, mat="Wood")
        with H.at(-.45, .835, 0, solid=False):
            H.termos()
        with H.at(-.25, .835, 0, solid=False):
            H.termos(mat="Red")
        with H.at(.30, .835, 0, solid=False):
            H.dispenser("Tea")
    with H.at(.35, 1.45, -Z + .05, solid=False):
        H.rak_dinding(1.3, .45, .18, 2, "Wood", lambda H, i, w: [H.at_jar(x, i) for x in np.linspace(-w / 2 + .08, w / 2 - .08, 5)])
    with H.at(-X + .30, .0, -Z - .22):
        H.tabung(mat="Sky")
    with H.at(0, 2.10, .1, solid=False):
        H.bohlam(.30, 1.5)
    with H.at(.05, 0, Z + .62):
        H.bangku_panjang(1.75, .30, .45, "Wood", (np.pi,), 3)
    with H.at(-X - .66, 0, .0, 90):
        H.bangku_panjang(1.45, .30, .45, "Wood", (np.pi / 2,), 2)
    with H.at(X + .66, 0, .0, 90):
        H.bangku_panjang(1.45, .30, .45, "Wood", (-np.pi / 2,), 2)


@stall("sepeda-kopi")
def sepeda_kopi(H):
    H.sepeda("Black", stand=False)
    for z in (-.14, .14):
        H.rod("Iron", (-.52, .30, z), (-.60, 0, z * 1.4), .010, 8)
    H.rod("Iron", (-.60, .012, -.21), (-.60, .012, .21), .010, 8)
    # a crate on the carrier with flasks, cups and a rack of sachets
    x0, x1, zz, y = -.98, -.44, .23, .725; H.box("Wood", x0, x1, y, y + .014, -zz, zz)
    for a in ((x0, x1, zz - .014, zz), (x0, x1, -zz, -zz + .014), (x0, x0 + .014, -zz, zz), (x1 - .014, x1, -zz, zz)):
        H.box("Wood", a[0], a[1], y + .014, y + .085, a[2], a[3]); H.box("Wood", a[0], a[1], y + .093, y + .165, a[2], a[3])
    [H.box("Iron", x - .014, x + .014, y, y + .168, s * (zz + .002) - .003, s * (zz + .002) + .003) for x in (-.88, -.54) for s in (-1, 1)]
    for x, z in ((-.90, .10), (-.90, -.10), (-.76, .13)):
        with H.at(x, y + .014, z, solid=False):
            H.termos(.40, r=.062)
    with H.at(-.60, y + .014, .12, solid=False):
        H.boks_es(.24, .17, .16, "Sky", 0, False)
    for x in (-.56, -.66):
        with H.at(x, y + .014, -.12, solid=False):
            H.gelas_kopi(14)
    gx, y0, y1 = -.70, y + .10, 1.62
    for z in (-.21, .21):
        H.rod("Steel", (gx, y0 - .08, z), (gx, y1, z), .007, 8)
    H.rod("Steel", (gx, y1, -.21), (gx, y1, .21), .007, 8)
    for v in np.linspace(y0 + .14, y1, 9):
        H.rod("Steel", (gx, v, -.21), (gx, v, .21), .0028, 5)
    for v in np.linspace(-.21, .21, 8)[1:-1]:
        H.rod("Steel", (gx, y0, v), (gx, y1, v), .0028, 5)
    for s in (1, -1):
        with H.at(gx + s * .012, y1 - .02, 0, 90 * s, solid=False):
            H.renteng(5, 4, .096, 2 * s)
    # canvas panniers and a cloth bag
    for s in (-1, 1):
        H.soft("Bag2", (-.60, .52, s * .20), (.34, .32, .12), .035, .4); H.soft("Bag2", (-.60, .64, s * .215), (.35, .12, .125), .030, .4); [H.box("Brown", x - .012, x + .012, .50, .69, s * .283 - .004, s * .283 + .004) for x in (-.69, -.51)]
    with H.at(-1.02, .50, .10, 0, solid=False):
        H.soft("Canvas", (0, 0, 0), (.09, .30, .28), .035, .4); [H.bent("Canvas", [(.03, .12, z - .05), (.05, .24, z - .03), (.05, .24, z + .03), (.03, .12, z + .05)], .008, 6, step=.03) for z in (0,)]
    # the wicker basket on the handlebar
    with H.at(.62, .84, 0, solid=False):
        H.tub("Rattan", 0, 0, 0, .27, .36, .22, .80, .010); H.rod("Rattan", (-.135, .22, -.18), (-.135, .22, .18), .010, 7); H.rod("Rattan", (.135, .22, -.18), (.135, .22, .18), .010, 7); [H.rod("Rattan", (-.135, .22, z), (.135, .22, z), .010, 7) for z in (-.18, .18)]; [H.lump(m, (x, .19, z), .10, .07, a, .2, .9, i, .1) for i, (m, x, z, a) in enumerate((("Bread", -.05, -.09, 0), ("Orange2", .05, -.04, 1), ("Bread", -.02, .05, 2), ("Pancake", .05, .10, 1)))]
        with H.at(-.06, .10, .12, solid=False):
            H.botol_air(.8)
    H.beam("Iron", (.40, .80, 0), (.56, .84, 0), .02, .02)


# --- angkringan ---------------------------------------------------------------------------------------------------------------------------------------
@part
def dagangan(H, T, w):
    """What stands on an angkringan's counter: the clay stove with three kettles, trays of rice parcels and skewers."""
    with H.at(-w * .26, T, -.06, solid=False):
        H.anglo(3)
    for x, k in ((-.36, 0), (-.02, 1), (.30, 2)):
        with H.at(x * w / 1.7, T, .22, k * 40, solid=False):
            H.nasi_kucing(8, .11) if k == 0 else H.tampah((lambda H: H.nampan("Tofu", .16, .13)) if k == 1 else (lambda H: H.nampan("Bread", .16, .13)), .14)
    with H.at(w * .22, T, .02, 80, solid=False):
        H.tusuk("Satay", 8, .24, .05)
    with H.at(w * .46, T, .20, solid=False):
        H.tempat_sendok("Orange")


@part
def gerobak_angkring(H, roof=False):
    """The low wooden cart of an angkringan."""
    W, D, y0, h = 1.70, .74, .30, .52; T = y0 + h + .035
    H.badan(W, D, y0, h, "Panel", "Panel", True, "rak", inner="Panel"); H.meja(W + .34, D + .30, T, mat="Wood"); H.dagangan(T, W)
    with H.at(W * .36, T, -.12, solid=False):
        H.etalase(.40, .34, .40, 2, (nampan("Bread", 1), nampan("Tofu", 1)), "Panel")
        for x in (-.10, .08):
            with H.at(x, .41, 0, solid=False):
                H.toples("Sugar" if x < 0 else "Ginger", .05, .10)
    with H.at(-.25, y0 + .06, -.10, solid=False):
        H.kotak_isi(.60, .32, .17, 3)
    H.roda(.38, D / 2 + .06, .27); H.dorongan(-W / 2 - .05, T - .10, D / 2 - .10, .34, "Panel")
    for z in (-D / 2 + .04, D / 2 - .04):
        H.box("Panel", -W / 2, -W / 2 + .07, 0, y0, z - .035, z + .035)
    if roof:
        H.tiang4(W - .06, D - .06, T, 1.80, "Panel", .05); H.pelana(W - .06, D - .06, 1.78, 2.00, "ZincOld", .18, .18, "Panel", "Panel")
    return W, D, T


@stall("angkringan-jogja")
def jogja(H):
    W, D, T = H.gerobak_angkring(); X, Z = W / 2, D / 2; ye, yr = 2.02, 2.40
    H.tiang4(W - .06, D - .06, T, ye, "Panel", .06); H.box("Panel", -X, X, ye - .30, ye - .04, Z - .045, Z - .02); H.box("Panel", -X, X, ye - .30, ye - .04, -Z + .02, -Z + .045); w, d = W + .30, D + .80
    for x in (-w / 2, w / 2):
        pole(H, (x, ye, -d / 2 - .1), (x, ye, d / 2 + .1), .026); [pole(H, (x, ye, s * d / 2), (x, yr, 0), .024) for s in (-1, 1)]
    for z, y in ((-d / 2, ye), (d / 2, ye), (0, yr)):
        pole(H, (-w / 2 - .16, y, z), (w / 2 + .16, y, z), .026)
    [pole(H, (x, 1.50, s * (Z - .03)), (x, ye, s * d / 2), .020) for x in (-X + .03, X - .03) for s in (-1, 1)]; [H.box("Panel", x - .03, x + .03, ye, yr, -.03, .03) for x in (-X + .04, X - .04)]
    H.atap_terpal(w, d, ye + .11, yr + .10, "TarpBlue", .12, .10, .14, .04, bays=3)
    with H.at(0, ye - .36, d / 2 + .03, solid=False):
        H.papan("angkringan jogja", "ANGKRINGAN JOGJA", 1.10, .24, "Nasi kucing - sate - wedang", back=(222, 190, 138), ink=(110, 48, 32), frame="Wood")
    for x, z in ((-w / 2 - .06, d / 2), (w / 2 + .06, d / 2), (0, d / 2), (-w / 2 - .06, -d / 2)):
        with H.at(x, ye - .02, z, solid=False):
            H.bohlam(.12, 1.4)
    for x, z, a, f, n, l in ((.05, Z + .62, 0, np.pi, 3, 1.65), (-X - .74, .10, 90, np.pi / 2, 2, 1.20), (.05, -Z - .72, 0, 0., 3, 1.65)):
        with H.at(x, 0, z, a):
            H.bangku_panjang(l, .28, .45, "Wood", (f,), n)


@stall("angkringan-lesehan")
def lesehan(H):
    W, D, ye, yr = 4.60, 3.20, 2.15, 2.85; X, Z = W / 2, D / 2
    H.rangka(W, D, ye, yr, r=.040); H.atap_terpal(W, D, ye + .15, yr + .13, "TarpBazar3", .18, .26, .14, .05, bays=5)
    with H.at(0, .02, -Z - .04):
        H.dinding_terpal(W, ye - .02, "TarpBazar3")
    H.block(-X, X, -Z - .07, -Z, 2.)
    for x in (-X, X):
        for z in (-Z, Z):
            H.tali((x, ye, z), (x + np.sign(x) * .55, 0, z + np.sign(z) * .35))
    with H.at(.75, ye - .62, Z + .28, solid=False):
        H.spanduk("angkringan lesehan", "ANGKRINGAN LESEHAN", 2.4, .52, back=(236, 224, 198), ink=(140, 60, 34), sub="Nasi kucing & wedang", wave=.02)
        [H.rod("Rope", (x, .50, 0), (x, .72, -.10), .004, 5) for x in (-1.15, 1.15)]
    with H.at(-1.25, 0, .15):
        H.gerobak_angkring(True)
    def lesehan_(x, z, a, w=1.5, d=1.25, tray=True):
        with H.at(x, 0, z, a):
            H.tikar(w, d)
            with H.at(0, .008, 0):
                H.meja_rendah()
                with H.at(-.20, .30, -.05, solid=False):
                    H.lentera(.20) if tray else H.dispenser("Tea", .05, .17)
                with H.at(.05, .30, .05, solid=False):
                    H.gelas("Tea")
                with H.at(.24, .30, -.05, solid=False):
                    H.kotak_saus("Red") if tray else H.tisu()
    lesehan_(.55, -.75, 0); lesehan_(1.75, .35, 90, tray=False); lesehan_(.30, Z + .50, 6);
    lesehan_(X + .55, Z + .35, 4, 1.35, 1.15, False)
    for x, z, m, k in ((-.30, 1.25, "Red", 1), (.08, 1.05, "Blue", 1), (X - .30, -Z + .30, "Red", 2), (-X + .28, -Z + .32, "Green", 2)):
        with H.at(x, 0, z, 10):
            H.krat_botol(m, "Cola" if m != "Blue" else "Teh", k)
    for z in (.95, 1.25):
        with H.at(-X + .20, 0, z):
            H.tabung(mat="GasGrey", h=.50)
    for x in (-1.25, .6, 1.7):
        with H.at(x, ye + .30, 0, solid=False):
            H.bohlam(.45, 1.5)


LOOK["TarpBazar3"] = lambda M, n: M(n, image=tarp([(66, 108, 168), (216, 116, 62), (66, 108, 168)]), rough=.55, double=True)


@stall("angkringan-modern")
def modern(H):
    W, D, y0, h = 2.00, .84, .16, .74; T = y0 + h + .04; X, Z = W / 2, D / 2; ye = 2.12
    H.badan(W, D, y0, h, "Hitam2", "Hitam3", True, "rak", inner="Hitam2", pitch=.2); H.meja(W + .50, D + .46, T, .04, "Kayu2"); H.tiang4(W, D, T, ye, "Hitam2", .05); [H.kastor(x, y0, z, .06) for x in (-X + .08, X - .08) for z in (-Z + .08, Z - .08)]
    w, d, p = W + .10, D + .30, .26; a, b = w / 2, d / 2
    H.box("Hitam2", -a, a, ye, ye + .04, -b, b)
    for q in ((-a, a, b - .03, b), (-a, a, -b, -b + .03), (-a, -a + .03, -b, b), (a - .03, a, -b, b)):
        H.box("Hitam2", q[0], q[1], ye, ye + p, q[2], q[3])
    H.zinc(np.array([-a + .03, ye + p - .05, b - .03]), np.array(R, float), np.array(B, float), w - .06, d - .06, "ZincDark")
    with H.at(0, ye + .025, b + .001, solid=False):
        H.papan("angkringan kekinian", "ANGKRINGAN KEKINIAN - WEDANG & SATE", w - .16, .21, back=(224, 190, 134), ink=(60, 42, 34), frame="Kayu2", glow=.25)
    for o, c, l in (((-a, ye, b), R, w), ((a, ye, -b), L, w), ((-a, ye, -b), F, d), ((a, ye, b), B, d)):
        o, c = np.array(o, float), np.array(c, float); n = np.cross(c, HIGH); e = n * .62 - HIGH * .20; k = np.linalg.norm(e); H.zinc(o + e, c, -e / k, l, k, "ZincBaru"); [H.beam("Hitam2", o + c * s - HIGH * .42 - n * .12, o + c * s + e * .9 - HIGH * .03, .022, .022, c) for s in (.10, l - .10)]
    for s in (-1, 1):
        H.bohlam_deret((-X - .5, ye - .22, s * (b + .55)), (X + .5, ye - .22, s * (b + .55)), 6)
    with H.at(-X + .32, T, .02, solid=False):
        H.etalase(.58, .56, .56, 2, (nampan("Tofu", 2), nampan("Bread", 2)), "Black")
    with H.at(.02, T, .16, solid=False):
        H.pembakar(.54, .22, .10, 9, legs=False)
    with H.at(.58, T, -.04, solid=False):
        H.kompor(3, .80)
        for i, x in enumerate((-.26, .0, .26)):
            with H.at(x, .165, -.02, -35 + i * 12):
                H.ceret(.080)
    with H.at(.02, T, -.22, solid=False):
        H.nasi_kucing(7, .12)
    with H.at(1.10, T, .30, solid=False):
        H.tempat_sendok("Orange")
    with H.at(.4, y0 + .06, -.1, solid=False):
        H.kotak_isi(.60, .32, .17, 3)
    for x in (-.80, -.25, .30, .85):
        with H.at(x, 0, Z + .56):
            H.stol_bar(.66, .16, "Kayu2", True, np.pi)
    for z in (-.05,):
        with H.at(-X - .62, 0, z):
            H.stol_bar(.66, .16, "Kayu2", True, np.pi / 2)
    with H.at(X + .70, 0, .30, 24):
        H.aframe("menu angkringan", (("MENU", .19), ("Nasi kucing|3", .09), ("Sate usus|2", .09), ("Wedang jahe|4", .09), ("Teh|3", .09)), .46, .86, True)
    with H.at(-X - .55, 0, -.62):
        H.pot_tanaman(1.05, "LightGrey", 3)
    with H.at(-X - .62, 0, .72):
        H.pot_tanaman(.62, "Clay", 8)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        H = Lapak(); ALL[n](H); H.done(sys.argv[1], n, kind="furniture")
