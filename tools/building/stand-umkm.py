"""Small stands, bazaar stalls and kiosks for one or two sellers. python3 stand-umkm.py out-folder [name...]"""
import sys
from importlib import import_module
from struktur import *

G = import_module("gerobak-umkm"); bowls_of, satay, BOXES, tins, sayuran = G.bowls_of, G.satay, G.BOXES, G.tins, G.sayuran
ALL = {}
stand = lambda name: (lambda fn: ALL.setdefault(name, fn))


@part
def martabak_dingin(H):
    """A flat griddle with two knobs."""
    H.soft("Tin", (0, .06, 0), (.44, .10, .36), .008, .4); H.tub("CastIron", 0, .11, 0, .42, .33, .035, .94, .004); H.solid("Oil", Polygon(smooth([(-.10, -.04), (.02, -.07), (.10, 0), (.02, .07), (-.09, .05)], n=5)), (0, .115, 0), R, B, .001, back=True); [H.turned("Black", (x, .055, .18), F, [(0, .018), (.018, .015), (.019, 0)], 14) for x in (-.12, .12)]


# --- small stands on casters -------------------------------------------------------------------------------------------------------------------
@stand("stand-martabak-mini")
def martabak(H):
    W, D, y0, h = 1.15, .62, .16, .68; T = y0 + h + .035
    H.badan(W, D, y0, h, "Red", "Cream", True, "rak", inner="Oak"); H.meja(W + .08, D + .10, T, mat="Oak"); H.tiang4(W - .04, D - .04, T, 1.92, "Oak", .045, 1.80); H.miring(W - .04, D - .04, 1.80, 1.93, "Oak", .10, .16, .06, "Oak")
    with H.at(0, 1.985, D / 2 + .03, solid=False):
        [H.box("Oak", x - .02, x + .02, -.08, .24, -.03, 0) for x in (-.30, .30)]
        H.papan("martabak mini", ["MARTABAK MINI", "& ROTI BAKAR"], .86, .28, back=(238, 224, 190), ink=(96, 54, 34), frame="Oak")
    with H.at(0, 1.86, D / 2 + .01, solid=False):
        H.tenda_depan(W + .10, .30, .20, "Awning", .30, .10)
    with H.at(-.28, T, .02, solid=False):
        H.martabak_dingin()
    with H.at(.26, T, .06, solid=False):
        H.etalase(.46, .40, .34, 2, (nampan("Bread", 2), nampan("Butter", 2)), lean=.05)
        for i, (m, l) in enumerate((("Choc", "Red"), ("Mustard", "White"), ("Milk", "Blue"))):
            with H.at(-.12 + i * .11, .35, -.06, solid=False):
                H.toples(m, .038, .10, l)
    with H.at(-.30, 1.62, D / 2 - .06, solid=False):
        H.rod("Steel", (-.20, 0, 0), (.20, 0, 0), .005, 6); H.gantung_alat(.24, ("sutil", "sutil"))
    with H.at(W / 2 - .03, 1.40, 0, 90, solid=False):
        H.kantong_kertas(); H.rod("Rope", (0, .24, 0), (0, .30, 0), .003, 4)
    H.box("Oak", W / 2 + .02, W / 2 + .30, T - .035, T - .008, -.24, .28); [H.beam("Red", (W / 2, T - .28, z), (W / 2 + .26, T - .05, z), .022, .022, F) for z in (-.18, .22)]
    with H.at(W / 2 + .14, T - .008, .0, 10, solid=False):
        H.nampan("Butter", .20, .15)
    H.box("Oak", -W / 2 - .24, -W / 2 - .02, T - .035, T - .008, -.24, .28); [H.beam("Red", (-W / 2, T - .28, z), (-W / 2 - .20, T - .05, z), .022, .022, F) for z in (-.18, .22)]
    with H.at(-W / 2 - .20, 0, .0):
        H.tabung([(.10, .62, .10), (.18, .80, .0)])
    with H.at(-.28, y0 + .05, -.06, solid=False):
        H.kotak_isi(.42, .30, .20, 1)
    with H.at(.26, y0 + .05, -.06, solid=False):
        H.ember("White", .11, .18)
    [H.kastor(x, y0, z, .06) for x in (-W / 2 + .07, W / 2 - .07) for z in (-D / 2 + .07, D / 2 - .07)]


@stand("stand-kopi-susu")
def kopi(H):
    W, D, y0, h = 1.35, .66, .16, .72; T = y0 + h + .035
    H.badan(W, D, y0, h, "Mint", "Oak", True, "pintu", inner="Oak"); H.meja(W + .14, D + .12, T, mat="Oak"); H.tiang4(W - .04, D - .04, T, 1.96, "Oak", .05, 2.14); H.miring(W - .04, D - .04, 2.14, 1.98, "Zinc", .10, .14, .30, "Oak")
    with H.at(0, 1.96, D / 2 + .04, solid=False, pitch=0):
        H.papan("kopi susu", "KOPI SUSU & ES SEGAR", 1.20, .27, back=(238, 224, 190), ink=(92, 54, 36), frame="Oak")
    with H.at(-W / 2 - .02, 1.62, D / 2 + .02, solid=False):
        H.menu_gantung("menu kopi", .22, .30, True, rows=("Kopi susu|10", "Es kopi|12", "Cokelat|10", "Teh susu|8"))
    with H.at(-.20, T, -.10, solid=False):
        H.mesin_kopi(.36)
    with H.at(.12, T, -.10, solid=False):
        H.blender()
    with H.at(.36, T, -.10, -8, solid=False):
        H.penyegel()
    for i in range(4):
        with H.at(.34 + (i % 2) * .09, T, .13 + (i // 2) * .10, solid=False):
            H.gelas_plastik(9 + i * 2)
    for i, m in enumerate(("Orange2", "Tea")):
        with H.at(.56, T, -.02 + i * .10, solid=False):
            H.botol_pompa(m)
    with H.at(.18, T, .20, solid=False):
        H.tempat_sendok("Teal")
    with H.at(-.46, T, .12, solid=False):
        H.gelas_kopi(7)
    H.box("Steel", -.52, -.18, T - .16, T + .012, D / 2 - .02, D / 2 + .17); H.box("Tin", -.50, -.20, T + .012, T + .013, D / 2 + .0, D / 2 + .15); H.box("Water", -.50, -.20, T + .013, T + .0135, D / 2, D / 2 + .15)
    with H.at(-.35, T + .16, D / 2 - .01, solid=False):
        H.keran(.14)
    with H.at(W / 2 + .24, 0, .02, 90):
        H.bin(0, 0, 0, "Grey", .56, .17)
    with H.at(-.45, T, -.18, solid=False):
        H.galon(.38, .11)
    [H.kastor(x, y0, z, .06) for x in (-W / 2 + .07, W / 2 - .07) for z in (-D / 2 + .07, D / 2 - .07)]


@stand("stand-sate-bakar")
def sate(H):
    W, D, y0, h = 1.40, .68, .24, .60; T = y0 + h + .035
    H.badan(W, D, y0, h, "Tin", "ZincPanel", False, "rak", inner="Panel", bar=.035); H.meja(W + .12, D + .10, T, mat="Panel"); H.tiang4(W - .04, D - .04, T, 2.02, "Panel", .05, 1.92); H.miring(W - .04, D - .04, 1.92, 2.04, "ZincOld", .20, .14, .16, "Panel"); H.solid("Banana", rect(-.62, -.24, .16, .30), (0, T + .001, 0), R, B, .003, back=True)
    with H.at(-.05, 1.66, D / 2 - .01, solid=False):
        H.papan("sate bakaran", ["SATE & BAKARAN", "KAMPUNG"], .86, .30, back=(232, 214, 172), ink=(74, 48, 34), frame="Panel")
    with H.at(-.44, T, -.16, solid=False):
        H.cup("Oak", 0, 0, 0, .05, .06, .10, .006, 18); H.sheaf("Pale", 0, .02, 0, 34, .24, .05, .035, .0018)
    with H.at(-.50, T, .14, solid=False):
        H.mangkuk_baja(.08, .06, "Tomato")
    with H.at(-.14, T, .10, 14, solid=False):
        H.talenan(.30, .20, food="Satay")
    with H.at(-.20, T, -.18, solid=False):
        H.toples("Chilisauce", .05, .13, "Red")
    with H.at(.34, T, .02, solid=False):
        H.etalase(.42, .38, .36, 2, (satay(), satay()))
        with H.at(0, .37, 0, solid=False):
            H.keranjang("Cracker", .13, .05)
    with H.at(.46, 1.94, D / 2 + .04, solid=False):
        H.bohlam(.12, 1.3)
    with H.at(W / 2 - .03, 1.55, .04, 90, solid=False):
        H.kantong_kertas(.13, .18)
    with H.at(W / 2 + .02, 1.52, -.16, 90, solid=False):
        H.rak_bumbu()
    with H.at(W / 2 - .02, T, .22, solid=False):
        H.saus_meja(("Chilisauce", "Mustard"))
    with H.at(-W / 2 - .36, 0, .0):
        H.legs("Tin", .48, .24, .74, .014); H.box("Tin", -.24, .24, .20, .215, -.12, .12); H.block(-.27, .27, -.15, .15, .8)
        with H.at(0, .74, 0, solid=False):
            H.pembakar(.54, .26, .12, 9, legs=False)
        with H.at(.06, 0, .06):
            H.tabung()
    with H.at(-W / 2 + .03, 1.62, D / 2 - .10, -90, solid=False):
        H.kipas_dinding(.15)
    with H.at(-W / 2 + .14, 1.98, -D / 2 + .14, solid=False):
        H.cerobong(.24)
    with H.at(W / 2 + .36, 0, .10, 90):
        H.meja_lipat(.48, .42, .72, "Oak", True)
        with H.at(0, .72, 0, -90, solid=False):
            H.kotak_isi(.34, .20, .07, 2); H.saus_meja(("Chilisauce", "Soy"))
    with H.at(-.3, y0 + .04, -.06, solid=False):
        H.karung(None, "Coal", .30, .24, .24)
    with H.at(.32, y0 + .04, -.06, solid=False):
        H.kotak_isi(.50, .30, .16, 2)
    H.roda(-.42, D / 2 + .05, .22, 20); [H.kastor(W / 2 - .08, y0, z, .085) for z in (-D / 2 + .08, D / 2 - .08)]


@part
def rak_bumbu(H, w=.18):
    """A wire rack of two shelves with sauces, its back at z = 0."""
    for y in (0, .20):
        for s in (-1, 1):
            H.rod("Dark", (s * w / 2, y, 0), (s * w / 2, y, .10), .003, 4); H.rod("Dark", (s * w / 2, 0, 0), (s * w / 2, .34, 0), .004, 5)
        for z in (0, .10):
            H.rod("Dark", (-w / 2, y, z), (w / 2, y, z), .003, 4); H.rod("Dark", (-w / 2, y + .06, z), (w / 2, y + .06, z), .003, 4)
        with H.at(-.04, y, .05, solid=False):
            H.botol_saus("Soy" if y else "Chilisauce", s=.75)
        with H.at(.04, y, .05, solid=False):
            H.botol_saus("Mustard" if y else "Soy", s=.75)


LOOK["Mint"] = lambda M, n: M(n, lin((122, 178, 154)), .5)
LOOK["ZincPanel"] = lambda M, n: M(n, image=rusted((168, 172, 174), amount=.10, seed=12), rough=.5, metal=.3)


# --- the bazaar ----------------------------------------------------------------------------------------------------------------------------------
def pole(H, p, q, r=.035):
    """A bamboo pole with its knots."""
    p, q = np.array(p, float), np.array(q, float); u = q - p; l = np.linalg.norm(u); prof = [(0, 0), (0, r * .65), (0, r)]; [prof.extend([(x - .010, r), (x, r * 1.10), (x + .010, r)]) for x in np.arange(.22, l - .05, .30)]; prof += [(l, r), (l, r * .65), (l, 0)]; H.turned("Bamboo", p, u / l, prof, 12)


def lash(H, p, r=.045):
    for k in (-1, 0, 1):
        H.lathe("Rope", (p[0], p[1] + k * .014 - .007, p[2]), [(0, r), (.007, r + .005), (.014, r)], 12)


@stand("stand-bazar-bambu")
def bazar(H):
    W, D, ye, yr = 2.60, 2.00, 2.05, 2.62; X, Z = W / 2, D / 2
    for x in (-X, X):
        for z in (-Z, Z):
            pole(H, (x, 0, z), (x, ye + .10, z), .042); lash(H, (x, ye, z), .048); H.block(x - .05, x + .05, z - .05, z + .05, ye)
        pole(H, (x, ye, -Z - .12), (x, ye, Z + .12), .034); [pole(H, (x, ye - .19, s * (Z + .36)), (x, yr, 0), .030) for s in (-1, 1)]; pole(H, (x, ye, 0), (x, yr, 0), .032); [pole(H, (x, ye - .55, s * Z), (x, ye, s * (Z - .5)), .024) for s in (-1, 1)]
    for z, y in ((-Z, ye), (Z, ye), (0, yr)):
        pole(H, (-X - .30, y, z), (X + .30, y, z), .034)
    for s in (-1, 1):
        pole(H, (-X - .30, ye - .19, s * (Z + .34)), (X + .30, ye - .19, s * (Z + .34)), .028); [pole(H, (s2 * X, ye - .5, Z), (s2 * (X - .45), ye, Z), .024) for s2 in (-1, 1)] if s > 0 else None
    H.atap_terpal(W, D, ye + .13, yr + .10, "TarpBazar", .24, .36, .10, .05, bays=4)
    with H.at(-.05, ye - .56, Z + .40, solid=False):
        H.papan("kuliner", "KULINER NUSANTARA", 1.50, .26, back=(222, 190, 138), ink=(116, 48, 30), frame="Bamboo")
    H.anyam((-X, .10, -Z), R, W, 1.90)
    # the counter in front, the kitchen behind
    with H.at(-.10, 0, Z - .22):
        H.badan(2.10, .52, 0, .82, "Panel", "Anyam", False, None, front=True, pitch=.5); H.meja(2.24, .64, .855, mat="Panel")
    T = .855; z = Z - .22
    for i, (x, f) in enumerate(((-.90, "Cracker"), (-.70, "Bread"))):
        with H.at(x, T, z + .02, solid=False):
            H.toples(f, .085, .27, "Red" if i else "Orange")
    with H.at(-.42, T, z + .04, solid=False):
        H.tampah(lambda H: H.nampan("Bread", .22, .16), .19)
    with H.at(-1.05, T, z + .14, solid=False):
        H.tampah(lambda H: H.nampan("Tofu", .16, .12), .13)
    with H.at(.02, T, z + .05, solid=False):
        H.ulekan_daun(3, .40); [H.lump("Leaf2" if i % 2 else "Tomato", (-.12 + i * .045, .03, (i % 3 - 1) * .05), .08, .028, i, 0, .8, i, .1) for i in range(7)]
    with H.at(.42, T, z + .04, solid=False):
        H.tampah(lambda H: [H.drumstick((-.06 + i * .05, .03, -.04 + (i % 2) * .06), i * .7, .8) for i in range(4)], .17)
    with H.at(.70, T, z + .02, solid=False):
        H.saus_meja()
    with H.at(-X + .34, ye - .12, Z + .02, solid=False):
        H.kerupuk_gantung(5)
    with H.at(-.10, ye - .10, -.2, solid=False):
        H.bohlam(.35, 1.4)
    with H.at(-X - .22, ye - .22, Z + .32, solid=False):
        H.bohlam(.14, 1.2)
    with H.at(.35, 1.72, -Z + .06, solid=False):
        H.menu_gantung("menu kuliner", .40, .52, True, rows=("Nasi rames|12", "Ayam bakar|15", "Pecel|10", "Gorengan|1", "Es teh|3"))
    with H.at(.72, 0, -Z + .45):
        H.talang_kompor(.95, .46, 2, .74, ("wajan", "panci"))
    with H.at(-.45, 0, -Z + .42):
        H.meja_lipat(.90, .46, .74, "Panel")
        with H.at(-.15, .74, 0, solid=False):
            H.talenan(.34, .22, food="Tomato")
    with H.at(X + .28, 0, -.40, 70):
        H.bin(0, 0, 0, "Dark", .62, .18)
    with H.at(.62, 0, Z + .32, -6):
        H.peti_kayu()
    for x, zz in ((-1.45, Z + .30), (-1.05, Z + .56), (1.42, Z + .34)):
        with H.at(x, 0, zz, 8):
            H.bakso("LightGrey", 1, np.pi)


LOOK["TarpBazar"] = lambda M, n: M(n, image=tarp([(222, 122, 62), (66, 108, 168), (66, 108, 168), (222, 122, 62)]), rough=.55, double=True)
LOOK["Anyam"] = lambda M, n: M(n, image=weave((200, 160, 102), cells=18, dark=.5), rough=.85, double=True)


@part
def anyam(H, o, a, w, h):
    """A wall of plaited bamboo between bamboo laths."""
    o, a = np.array(o, float), np.array(a, float); H.sheet("Anyam", rect(0, 0, w, h), o, a, UP, .9, .5); H.sheet("Anyam", rect(0, 0, w, h), o + a * w - np.cross(a, HIGH) * .012, -a, UP, .9, .5)
    for y in (0, h * .5, h):
        H.rod("Bamboo", o + HIGH * y, o + a * w + HIGH * y, .020, 9)


@part
def peti_kayu(H, w=.46, d=.30, h=.36):
    """A slatted wooden crate standing on its side."""
    for i in range(4):
        y = i * h / 4; [H.box("Crate", -w / 2, w / 2, y + .006, y + h / 4 - .008, s * d / 2 - .007, s * d / 2 + .007) for s in (-1, 1)]; [H.box("Crate", s * w / 2 - .007, s * w / 2 + .007, y + .006, y + h / 4 - .008, -d / 2, d / 2) for s in (-1, 1)]
    [H.box("Crate", x * w / 2 - .02, x * w / 2 + .02, 0, h, z * d / 2 - .016, z * d / 2 + .016) for x in (-.96, .96) for z in (-1, 1)]; H.box("Crate", -w / 2, w / 2, h - .012, h, -d / 2, d / 2); H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@stand("stand-geprek")
def geprek(H):
    """A wooden kiosk one can walk into from the side."""
    W, D = 2.70, 2.00; X, Z = W / 2, D / 2; T = .98
    H.box("Dark", -X, X, 0, .06, -Z, Z); H.floor(-X, X, -Z, Z, .06); H.tiang4(W, D, .06, 2.46, "Brown3", .09, 2.24); H.miring(W, D, 2.22, 2.48, "Zinc", .14, .16, .14, "Brown3")
    for y in (.06, T - .10):
        H.box("Mint2", -X + .09, X - .09, y, y + .09, Z - .07, Z + .01); H.box("Mint2", X - .07, X + .01, y, y + .09, -.30, Z - .09)
    H.panel("Yellow2", (-X + .09, .15, Z - .02), R, W - .18, T - .25, True, pitch=.09); H.panel("Yellow2", (X - .02, .15, Z - .09), B, Z + .30 - .09, T - .25, True, pitch=.09); H.box("Brown3", X - .09, X, .06, 2.30, -.36, -.27)
    H.panel("Brown3", (-X + .02, .06, -Z + .09), F, D - .18, 2.24, True); H.panel("Brown3", (X - .09, 1.30, -Z + .02), L, W - .18, .95, True); H.box("Brown3", -X + .09, X - .09, .06, .80, -Z, -Z + .03) ; H.block(-X, -X + .08, -Z, Z, 2.4); H.block(-X, X, -Z, -Z + .08, 2.4); H.block(-X, X, Z - .5, Z + .2, T); H.block(X - .45, X + .2, -.3, Z, T)
    for a in ((-X - .04, X + .26, T - .045, T, Z - .42, Z + .24), (X - .42, X + .26, T - .045, T, -.30, Z - .42)):
        H.box("Ash", *a)
    # the door at the back of the right side stands open
    with H.at(X + .02, .06, -.36, 62):
        H.panel("Brown3", (-.62, .02, .02), R, .62, 1.98, True, .03); [H.box("Brown3", -.62, 0, y, y + .08, .02, .035) for y in (.12, 1.80)]
        with H.at(-.31, 1.70, .04, solid=False):
            H.menu_gantung("menu geprek", .34, .46, True, rows=("Ayam geprek|13", "Nasi goreng|14", "Telur geprek|9", "Es jeruk|4"))
    with H.at(-.10, 2.20, Z + .02, solid=False):
        H.papan("geprek", "NASI GORENG & AYAM GEPREK", 2.10, .30, back=(238, 222, 184), ink=(110, 48, 32), frame="Brown3")
    with H.at(-.05, 2.14, Z + .03, solid=False):
        H.tenda_depan(W - .10, .72, .30, "Cream2", 1.5, .11, arm="Brown3")
    with H.at(X + .02, 2.10, .34, 90, solid=False):
        H.miring_kecil(1.30, .60)
    with H.at(-X + .55, T, Z - .10, solid=False):
        H.etalase(.70, .46, .46, 2, (nampan("Drum", 2), nampan("Bread", 2)), lean=.12)
    with H.at(.10, T, Z - .12, solid=False):
        H.kompor(2, .66, "Tin")
        with H.at(.165, .165, -.02):
            H.wajan(.19, food="Noodle")
        with H.at(-.165, .165, -.02):
            H.wajan(.19, True)
    with H.at(.72, T, Z + .02, solid=False):
        H.saus_meja()
    with H.at(X - .02, T, .30, 90, solid=False):
        H.nampan("Tofu", .24, .18)
    with H.at(X - .05, T, -.05, solid=False):
        H.tempat_sendok("Red")
    # behind: a kitchen bench with pots and a rail of tools
    with H.at(-.10, .06, -Z + .36):
        H.badan(1.9, .55, 0, .82, "Brown3", "Brown3", True, "tutup"); H.meja(1.96, .60, .855, mat="Ash")
        with H.at(-.5, .855, 0, solid=False):
            H.kompor(2, .66)
            with H.at(-.165, .165, -.02):
                H.dandang(.14, .20, 1)
            with H.at(.165, .165, -.02):
                H.dandang(.13, .16, 1)
        with H.at(.45, .855, 0, solid=False):
            H.rak_piring(.44, .22, .40)
    with H.at(.30, 1.78, -Z + .10, solid=False):
        H.gantung_alat(.70, ("serokan", "centong", "sutil", "serokan"))
    with H.at(X + .24, 0, -Z + .10):
        H.tabung()
    with H.at(-X - .16, 0, Z + .46, 16):
        H.aframe("menu geprek depan", (("AYAM", .17), ("GEPREK", .17), ("Mulai|13.000", .09), ("Nasi goreng|14.000", .075), ("Es teh|3.000", .09)), .46, .84, True)
    for x, z in ((-.62, Z + .58), (-.05, Z + .60), (.85, Z + .58)):
        with H.at(x, 0, z):
            H.stol_bar(.66, .15, "Brown3", face=np.pi)
    with H.at(X + .58, 0, .35):
        H.stol_bar(.66, .15, "Brown3", face=-np.pi / 2)


@part
def miring_kecil(H, w, l, rise=.26):
    """A small zinc roof over a hatch, hinged at the origin."""
    d = np.array([0, -rise, l]); n = np.linalg.norm(d); d = d / n; H.zinc(np.array([-w / 2, -rise, l]), np.array(R, float), -d, w, n, "Zinc"); H.box("Brown3", -w / 2 + .02, w / 2 - .02, -rise - .05, -rise - .012, l - .05, l - .01); [H.beam("Brown3", (s * (w / 2 - .06), -.62, .0), (s * (w / 2 - .06), -rise - .02, l - .04), .032, .032, R) for s in (-1, 1)]


LOOK["Brown3"], LOOK["Yellow2"], LOOK["Mint2"], LOOK["Cream2"] = (lambda M, n: M(n, image=wood((146, 92, 62), seed=8), rough=.7)), (lambda M, n: M(n, image=paint((222, 172, 76), 4, .25), rough=.7)), (lambda M, n: M(n, lin((96, 162, 150)), .6)), (lambda M, n: M(n, image=tarp([(236, 220, 184)]), rough=.85, double=True))


@stand("stand-kontainer")
def kontainer(H):
    W, D, h = 3.00, 2.10, 2.45; X, Z = W / 2, D / 2; T = 1.02; b = .10; m = "Kontainer"
    H.box(m, -X, X, 0, .12, -Z, Z); H.floor(-X, X, -Z, Z, .12); H.box("Dark", -X + .05, X - .05, .12, .125, -Z + .05, Z - .05)
    for x in (-X, X - b):
        for z in (-Z, Z - b):
            H.box(m, x, x + b, .12, h, z, z + b)
            for y in (0, h - .10):
                H.box("Biru3", x - .008, x + b + .008, y, y + .11, z - .008, z + b + .008)
    for z in (-Z, Z - b):
        H.box(m, -X + b, X - b, h - .13, h, z, z + b)
    for x in (-X, X - b):
        H.box(m, x, x + b, h - .13, h, -Z + b, Z - b)
    zig = [(0, 0), (.08, 0), (.16, .035), (.42, .035), (.50, 0), (1, 0)]; wall = lambda o, a, w, y0, y1: H.ribbed(m, np.array(o, float) + [0, y0, 0], np.array(a, float), UP, w, y1 - y0, zig, .22, 1.2, step=.4, both=True)
    wall((X - b, 0, -Z + .03), L, W - 2 * b, .12, h - .13); wall((-X + .03, 0, -Z + b), F, D - 2 * b, .12, h - .13); wall((X - .03, 0, -.10), B, D / 2 - .10 - b, .12, h - .13); H.box(m, X - b, X - .02, .12, h - .13, -.14, -.06)
    top = np.array([-X + .02, h - .03, Z - .02]); H.ribbed(m, top, R, B, W - .04, D - .04, zig, .22, 1.2, step=.4, both=True)
    H.panel("Oranye3", (-X + b, .14, Z - .03), R, W - 2 * b, T - .20, True, .025, .10); H.panel("Oranye3", (X - .03, .14, Z - b), B, Z - b + .06, T - .20, True, .025, .10)
    for a in ((-X - .02, X + .22, T - .05, T, Z - .45, Z + .22), (X - .42, X + .22, T - .05, T, -.06, Z - .45)):
        H.box("Oak", *a)
    H.block(-X, X, -Z, -Z + .1, h); H.block(-X, -X + .1, -Z, Z, h); H.block(X - .1, X, -Z, -.06, h); H.block(-X, X, Z - .45, Z + .2, T); H.block(X - .42, X + .2, -.06, Z, T)
    n, l = 2.62, .78
    for o, a, w in (((-n / 2, 2.12, Z + .01), R, n), ((X + .01, 2.12, Z - .16), B, 1.00)):
        o, a = np.array(o), np.array(a, float); nn = np.cross(a, HIGH); d = nn * l - HIGH * .20; ln = np.linalg.norm(d); H.ribbed("Oranye3", o + d, a, -d / ln, w, ln, zig, .11, 1.2, step=.5, both=True); [H.rod("Dark", o + a * s - HIGH * .55, o + a * s + d * .85 - HIGH * .01, .012, 7) for s in (.06, w - .06)]
        q = [o + a * w * k + d + [0, -.03, 0] for k in (0, 1)]; H.lampu_senar(q[0], q[1], 9 if w > 2 else 4, .05, .55)
    with H.at(-.35, h - .06, Z + .02, solid=False):
        H.papan("kopi kekinian", "KOPI & MINUMAN KEKINIAN", 2.0, .34, back=(232, 220, 190), ink=(40, 48, 62), frame="Biru3")
    with H.at(-.95, T, Z - .22, solid=False):
        H.mesin_kopi(.40)
    with H.at(-.58, T, Z - .22, solid=False):
        H.blender()
    with H.at(-.36, T, Z - .14, solid=False):
        H.gelas_kopi(8)
    for i in range(3):
        with H.at(.10 + i * .10, T, Z - .18, solid=False):
            H.gelas_plastik(9 + 3 * i)
    with H.at(.75, T, Z - .12, solid=False):
        H.boks_es(.46, .28, .24, "Sky", 0)
    for x in (-1.25, -1.05):
        with H.at(x, T, Z + .10, solid=False, s=.42):
            H.palm(0, 0, 0, .42, 10, "Clay", .16)
    with H.at(-X - .12, 2.05, Z + .30, solid=False):
        H.rod("Dark", (0, 0, 0), (.12, .08, -.30), .006, 5); H.pot_gantung(.24)
    # the bench inside
    with H.at(-.15, .12, -Z + .38):
        H.badan(2.2, .52, 0, .84, "Biru3", "Oak", True, "tutup"); H.meja(2.26, .56, .875, mat="Ash")
        for x in (-.7, -.4):
            with H.at(x, .875, 0, solid=False):
                H.dispenser("Tea" if x < -.5 else "Orange2")
        with H.at(.05, .875, 0, solid=False):
            H.penyegel()
        with H.at(.55, .875, 0, solid=False):
            H.kasir()
    with H.at(-.2, 1.55, -Z + .08, solid=False):
        H.rak_dinding(1.6, .55, .20, 2, "Oak", lambda H, i, w: [H.at_jar(x, i) for x in np.linspace(-.65, .65, 7)])
    H.box("Tin", X - .002, X + .13, 1.15, 1.62, -.72, -.44); H.box("Dark", X + .13, X + .134, 1.40, 1.54, -.66, -.50); H.rod("Pipe", (X + .06, 1.62, -.58), (X + .06, h - .1, -.58), .014, 7)
    H.pintu_besi((-.45, .12, -Z - .005), .80, 1.95); H.box("Tin", .75, 1.10, 1.75, 2.05, -Z - .06, -Z + .02); [H.box("Dark", .77, 1.08, y, y + .012, -Z - .066, -Z - .055) for y in np.arange(1.78, 2.03, .035)]
    with H.at(-X - .42, 0, Z + .42, 18):
        H.aframe("menu kekinian", (("MENU", .20), ("Kopi susu|15", .09), ("Matcha|17", .09), ("Cokelat|15", .09), ("Lemon|12", .09)), .50, .92, True)


@part
def at_jar(H, x, i):
    with H.at(x, 0, 0, solid=False):
        H.toples(("Choc", "Milk", "Nuts", "Ginger", "Tea")[int(abs(x) * 7 + i) % 5], .045, .13) if (int(x * 10) + i) % 3 else H.gelas_kopi(5)


@part
def pintu_besi(H, o, w, h, mat="Kontainer"):
    """A flat steel door on the back wall, o: its lower corner on the +x side, seen from behind."""
    x, y, z = o; H.box("Biru3", x - w - .04, x + .04, y, y + h + .04, z - .012, z + .02); H.box(mat, x - w, x, y + .02, y + h, z - .030, z - .012); H.box("Steel", x - w + .06, x - w + .09, y + .92, y + 1.06, z - .065, z - .03)


LOOK["Kontainer"], LOOK["Biru3"], LOOK["Oranye3"] = (lambda M, n: M(n, image=paint((58, 88, 132), 5, .25), rough=.55)), (lambda M, n: M(n, lin((44, 66, 104)), .55)), (lambda M, n: M(n, image=paint((216, 104, 56), 6, .25), rough=.6))


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        H = Lapak(); ALL[n](H); H.done(sys.argv[1], n, kind="furniture")
