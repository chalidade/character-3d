"""Pushcarts for food and drinks, their wheels on nodes of their own. python3 gerobak-umkm.py out-folder [name...]"""
import sys
from struktur import *

ALL = {}
cart = lambda name: (lambda fn: ALL.setdefault(name, fn))


def bola(m, n=9, r=.028):
    return lambda H, w, d: H.balls(m, 0, 0, .0, w, d, r, 2)


def bowls_of(*kinds):
    """Bowls in a row with something in each."""
    def lay(H, w, d):
        for i, k in enumerate(kinds):
            x = (i - (len(kinds) - 1) / 2) * w / len(kinds); r = min(.085, w / len(kinds) * .46); H.lathe("Motif", (x, 0, 0), [(0, 0), (0, r * .5), (.05, r), (.052, r * .96), (.012, r * .5), (.012, 0)], 24); H.lathe(H.food(k), (x, .036, 0), [(0, r * .84), (.03, r * .55), (.042, 0)], 18)
    return lay


@cart("gerobak-bakso-mie")
def bakso(H):
    W, D, y0, h = 1.45, .72, .30, .55; T = y0 + h + .035
    H.badan(W, D, y0, h, "Blue", "Cream", False, "rak", open_=(-W / 2 + .045, -.18), inner="Panel"); H.meja(W + .12, D + .10, T); H.tiang4(W - .04, D - .04, T, 2.04, "Wood", .05)
    H.pelana(W - .04, D - .04, 2.02, 2.17, "Panel", .17, .13, "Wood", "Blue", boards=False)
    for z, a in ((D / 2 - .02, 0), (-D / 2 + .02, 180)):
        with H.at(0, 1.74, z, a, solid=False):
            H.papan("bakso mie ayam", "BAKSO & MIE AYAM", W - .14, .21, back=(236, 224, 198), ink=(160, 44, 34), frame="Blue")
    [H.box("Blue", s * (W / 2 - .045) - .012, s * (W / 2 - .045) + .012, 1.74, 1.95, -D / 2 + .05, D / 2 - .05) for s in (-1, 1)]
    with H.at(-W / 2 + .33, T, .06, solid=False):
        H.etalase(.56, .50, .58, 2, (bowls_of("Noodle", "Scallion", "Bihun"), bowls_of("Bakso", "Bakso", "Tofu")))
    with H.at(.10, T, .02, solid=False):
        H.dandang(.17, .16, .001, "Broth", True);
        with H.at(-.06, .19, 0, roll=8, solid=False):
            H.lathe("Tin", (0, 0, 0), [(0, 0), (0, .175), (.010, .172), (.030, .12), (.045, .04), (.046, 0)], 34); H.bent("Iron", [(-.03, .042, 0), (-.026, .075, 0), (.026, .075, 0), (.03, .042, 0)], .006, 6, step=.02)
    with H.at(.46, T, .20, solid=False):
        H.saus_meja()
    with H.at(.52, T, -.10, solid=False):
        H.mangkuk(5)
    with H.at(.36, T, -.18, solid=False):
        H.tempat_sendok("Blue")
    with H.at(.38, 1.74, -D / 2 + .08, solid=False):
        H.gantung_alat(.36, ("centong", "serokan", "centong"))
    with H.at(-.44, y0 + .05, .02, solid=False):
        H.tabung(h=.40)
    with H.at(.30, y0 + .05, -.10, solid=False):
        H.kotak_isi(.60, .30, .17, 2)
    H.box("Panel", -W / 2 + .06, W / 2 - .06, 1.60, 1.615, -D / 2 + .03, -D / 2 + .24)
    for x in (-.4, -.15):
        with H.at(x, 1.615, -D / 2 + .13, solid=False):
            H.mangkuk(2)
    H.dorongan(-W / 2, T - .06, D / 2 - .10, .36); H.roda(.28, D / 2 + .055, .29)
    for z in (-D / 2 + .06, D / 2 - .06):
        H.box("Wood", -W / 2 + .04, -W / 2 + .09, .15, y0, z - .025, z + .025); H.kastor(-W / 2 + .065, .15, z, .065)


@cart("gerobak-gorengan")
def gorengan(H):
    W, D, y0, h = 1.50, .70, .28, .56; T = y0 + h + .035
    H.badan(W, D, y0, h, "Ash", "Ash", False, "rak", open_=(-W / 2 + .045, -.18), inner="Tin", bar=.032); H.meja(W + .10, D + .06, T, mat="Ash"); H.tiang4(W - .04, D - .04, T, 2.02, "Tin", .035)
    H.soft("Ash", (0, 2.045, 0), (W + .24, .05, D + .26), .012, .8); H.box("Tin", -W / 2 + .03, W / 2 - .03, 1.985, 2.02, D / 2 - .05, D / 2 - .02)

    def draw():
        n, m = 1100, 260; y, x = np.mgrid[:m, :n]; r = np.random.default_rng(3); k = (x / n - .5); a = np.stack([np.full((m, n), 246.), 196 - 60 * np.abs(k) * 2 - 20 * y / m, 60 - 20 * np.abs(k)], 2); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for s in (0, 1):
            for i in range(9):
                u = r.uniform(0, 200); p = [(u, m), (u + 24, m - r.uniform(50, 150)), (u + 46, m)]; p = [((n - q[0]) if s else q[0], q[1]) for q in p]; d.polygon(p, fill=(214, 66, 40))
        d.text((n / 2, 98), "GORENGAN", (168, 32, 28), pt(150, BLACK), "mm", stroke_width=8, stroke_fill=(252, 236, 190)); d.text((n / 2, 206), "Hangat dan renyah", (120, 40, 24), pt(56, BLACK), "mm"); return im
    for z, a in ((D / 2 - .01, 0), (-D / 2 + .01, 180)):
        with H.at(-.02, 1.70, z, a, solid=False):
            H.box("Tin", -.66, .66, 0, .30, -.012, .0); H.pic("Papan gorengan", draw, (-.655, .004, .0012), R, 1.31, .292)
    with H.at(-W / 2 + .30, T, .02, solid=False):
        H.burner(0, 0, 0, .14)
        with H.at(0, .042, 0):
            H.wajan_isi()
    with H.at(.32, T, .03, solid=False):
        H.etalase(.72, .52, .58, 2, (nampan("Bread", 2), nampan("Fried", 2)))
    with H.at(-.10, T, .20, 80, solid=False):
        H.capit(.26)
    H.box("Dark", -W / 2 + .06, -W / 2 + .54, y0 + h - .12, y0 + h - .02, D / 2 - .03, D / 2 - .018); [H.turned("Black", (-W / 2 + .14 + i * .14, y0 + h - .07, D / 2 - .018), F, [(0, .024), (.02, .018), (.021, 0)], 16) for i in range(3)]
    with H.at(-.46, y0 + .035, .06, solid=False):
        H.tabung([(-.06, .30, .20), (-.10, .46, .12)], h=.40)
    for z in (-.2, .2):                                                                # the side shelf
        H.beam("Tin", (W / 2, T - .26, z), (W / 2 + .30, T - .04, z), .02, .02, F)
    H.soft("Ash", (W / 2 + .21, T - .018, 0), (.38, .030, D - .10), .008, .6)
    with H.at(W / 2 + .16, T, .12, 20, solid=False):
        H.tisu()
    for i, m in enumerate(("Chilisauce", "Mustard")):
        with H.at(W / 2 + .30, T, -.06 - i * .10, solid=False):
            H.toples(m, .034, .10)
    with H.at(W / 2 - .02, 1.42, D / 2 - .10, 90, solid=False):
        H.rod("Steel", (0, .30, 0), (0, .24, 0), .003, 5); H.kantong_kertas()
    H.box("Ash", -W / 2 + .05, W / 2 - .05, 1.62, 1.635, -D / 2 + .03, -D / 2 + .26)
    for x in (-.45, -.15, .2):
        with H.at(x, 1.635, -D / 2 + .15, solid=False):
            H.soft("Dark", (0, .045, 0), (.22, .09, .16), .008, .4)
    H.roda(.16, D / 2 + .055, .29)
    for z in (-D / 2 + .03, D / 2 - .03):
        H.rod("Tin", (-W / 2 + .03, 0, z), (-W / 2 + .03, y0, z), .016, 8); H.rod("Tin", (W / 2 - .03, .04, z), (W / 2 - .03, y0, z), .014, 8)
    H.rod("Tin", (-W / 2 + .03, .13, -D / 2 + .03), (-W / 2 + .03, .13, D / 2 - .03), .010, 8); H.dorongan(-W / 2, T - .04, D / 2 - .08, .22, "Tin")


@part
def wajan_isi(H, r=.21, what="Bread"):
    H.wajan(r, oil=True)
    with H.at(.02, .088, .01, 35, solid=False):
        H.serokan(.36, .065)


@part
def kantong_kertas(H, w=.14, h=.20, d=.07):
    """A brown paper bag, its top folded."""
    H.box("Paper", -w / 2, w / 2, 0, h, -d / 2, d / 2); H.box("Card", -w / 2 - .001, w / 2 + .001, h - .05, h + .005, d / 2, d / 2 + .003); H.bent("Rope", [(-.03, h, 0), (-.025, h + .045, 0), (.025, h + .045, 0), (.03, h, 0)], .003, 5, step=.02)


@cart("gerobak-es-teh")
def es_teh(H):
    W, D, y0, h = 1.70, .74, .20, .64; T = y0 + h + .035
    H.badan(W, D, y0, h, "Teal", "Oak", True, "rak", inner="Panel"); H.meja(W + .12, D + .10, T, mat="Oak"); H.tiang4(W - .04, D - .04, T, 2.04, "Oak", .05); H.pelana(W - .04, D - .04, 2.02, 2.24, "Zinc", .26, .20, "Oak", "Oak")

    def band():                                                                        # the retro stripes on the front
        n = 512; y, x = np.mgrid[:n, :n]; q = np.hypot(x - n * 1.0, y - n * 1.15); im = np.array(wood((196, 148, 96), n, 5)).astype(float)
        for i, c in enumerate(((206, 84, 58), (226, 128, 62), (232, 182, 84), (88, 146, 130))):
            im = np.where((np.abs(q - 250 - i * 62) < 29)[..., None], np.array(c) * (.94 + .08 * (im.mean(2) / 160)[..., None]), im)
        return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    H.pic("pelangi teh", band, (.22, y0 + .05, D / 2 - .0085), R, .57, h - .10)
    with H.at(0, 1.66, D / 2 - .01, solid=False):
        H.papan("es teh", "ES TEH NUSANTARA", W - .24, .20, "Segar, manisnya pas", back=(236, 206, 132), ink=(150, 52, 32), frame="Oak")
    for i in range(2):
        with H.at(-W / 2 + .20 + i * .25, T, -.06 + i * .06, solid=False):
            H.termos_air()
    H.box("Steel", -.30, .12, T - .30, T + .012, D / 2 - .02, D / 2 + .055); H.box("Steel", -.30, .12, T, T + .012, .0, D / 2 + .055); H.box("Tin", -.28, .10, T + .012, T + .014, .02, D / 2 + .035)
    for i in range(40):
        H.lump("Ice", (-.27 + (i % 8) * .051, T + .022 + H.r.uniform(0, .012), .05 + (i // 8) * .068), .044, .021, i, .4, .9, i % 7, .04)
    with H.at(.12, T, -.10, -8, solid=False):
        H.penyegel()
    for i, m in enumerate(("Chilisauce", "Mustard")):
        with H.at(-.10 + i * .08, T, -.14, solid=False):
            H.botol_pencet(m)
    with H.at(-.02, T, -.24, solid=False):
        H.kotak_martabak(1, .20, .14, .05, ("ES", "TEH"))
    for i in range(3):
        with H.at(.36 + (i % 2) * .09, T, -.16 + i * .10, solid=False):
            H.gelas_plastik(12 + 3 * i)
    with H.at(.58, T, .04, solid=False):
        H.tempat_sendok("Teal")
    with H.at(.70, T, .16, solid=False):
        H.sedotan()
    with H.at(W / 2 + .06, 1.40, D / 2 + .10, 20, solid=False):
        H.menu_gantung("menu es", .24, .36, rows=("Es teh|3", "Es teh susu|5", "Es jeruk|5", "Lemon tea|6"))
    H.lampu_senar((-W / 2 - .12, 1.93, D / 2 + .16), (W / 2 + .12, 1.93, D / 2 + .16), 8, .06, .55)
    with H.at(-W / 2 - .10, 1.92, D / 2 + .02, solid=False):
        H.pot_gantung()
    H.roda(.48, D / 2 + .05, .23)
    for z in (-D / 2 + .08, D / 2 - .08):
        H.kastor(-W / 2 + .08, y0, z, .075)
    H.dorongan(-W / 2, T - .07, D / 2 - .08, .20, "Teal")
    with H.at(-.40, y0 + .05, -.08, solid=False):
        H.kotak_isi(.60, .32, .18, 2)
    with H.at(.40, y0 + .05, -.08, solid=False):
        H.ember("Grey", .13, .20)


@part
def pot_gantung(H, drop=.22, r=.09, seed=1):
    """A plant in a hanging pot; it hangs from the origin."""
    g = np.random.default_rng(seed)
    for a in (0, 2.1, 4.2):
        H.rod("Rope", (0, 0, 0), (r * np.cos(a), -drop, r * np.sin(a)), .0025, 4)
    H.lathe("Clay", (0, -drop - .10, 0), [(0, 0), (0, r * .65), (.09, r), (.10, r + .006), (.10, r - .010), (.085, 0)], 20)
    for i in range(46):
        a = i * 2.4; l = g.uniform(.05, .24); p = np.array([r * .8 * np.cos(a), -drop, r * .8 * np.sin(a)]); q = p + [np.cos(a) * g.uniform(.02, .09), -l + g.uniform(.02, .10), np.sin(a) * g.uniform(.02, .09)]; s = .024 + .014 * g.random(); u = np.array([-np.sin(a), g.uniform(-.4, .4), np.cos(a)]) * s; v = np.array([np.cos(a) * .5, -.9, np.sin(a) * .5]) * s * 1.5; H.quad("Leaf" if i % 3 else "Leaf2", q - u * .1, q + u + v * .5, q + v * 1.3, q - u + v * .5, .1)
        if i % 4 == 0:
            H.rod("Leaf", p, q, .0025, 3)


def kayu(H, sign, words, fill, right, stools, bulbs=True, back=None):
    """The wooden cart with a zinc gable that fried rice, martabak and satay sellers share."""
    W, D, y0, h = 1.62, .74, .34, .50; T = y0 + h + .035
    H.badan(W, D, y0, h, "Panel", "Panel", True, "rak", inner="Panel"); H.meja(W + .26, D + .22, T, mat="Panel"); H.tiang4(W - .04, D - .04, T, 2.02, "Panel", .05); H.pelana(W - .04, D - .04, 2.00, 2.22, "Zinc", .22, .18, "Panel", "Panel")
    for z, a in ((D / 2 - .01, 0), (-D / 2 + .01, 180)):
        with H.at(0, 1.66, z, a, solid=False):
            H.papan(sign, words, W - .12, .19, back=(226, 196, 138), ink=(120, 44, 28), frame="Panel")
    with H.at(-W / 2 + .31, T, .02, solid=False):
        H.etalase(.54, .56, .74, 3, fill, "Panel")
    with H.at(.0, T, 0, solid=False):
        right(H)
    if bulbs:
        for x, z in ((-W / 2 - .10, D / 2 + .12), (W / 2 + .10, D / 2 + .12), (-W / 2 - .10, -D / 2 - .12), (W / 2 + .10, -D / 2 - .12)):
            with H.at(x, 1.90, z, solid=False):
                H.bohlam(.10, 1.15)
    H.dorongan(-W / 2 - .05, T - .10, D / 2 - .10, .34, "Panel"); H.roda(.02, D / 2 + .06, .30)
    H.rod("Iron", (-W / 2 + .12, .09, 0), (-W / 2 + .12, y0, 0), .012, 8); [H.beam("Iron", (-W / 2 + .12, .09, z), (-W / 2 + .12, y0, z * 2.5), .02, .012) for z in (-.03, .03)]; H.turned("Tyre", (-W / 2 + .12, .09, -.022), F, [(0, 0), (0, .07), (.006, .09), (.038, .09), (.044, .07), (.044, 0)], 26)
    for z in (-D / 2 + .05, D / 2 - .05):
        H.beam("Panel", (W / 2 - .05, y0 + .02, z), (W / 2 + .03, 0, z), .045, .045)
    with H.at(.35, y0 + .06, -.10, solid=False):
        H.kotak_isi(.62, .32, .17, 2)
    for x, z, m in stools:
        with H.at(x, 0, z):
            H.bakso(m, 1, np.pi if z > 0 else 0.)


BOXES = lambda H, w, d: [H.at_box(x, w) for x in (-.25, .25)]


@part
def at_box(H, x, w):
    with H.at(x * w, 0, 0, solid=False):
        H.kotak_martabak(3, w * .44, .20, .045)


def tins(H, w, d):
    for i in range(4):
        with H.at((i - 1.5) * w / 4, 0, .06, -20, solid=False):
            H.kaleng("susu", ("SUSU", "KENTAL"), h=.085, r=.040)


@cart("gerobak-martabak")
def martabak(H):
    def right(H):
        with H.at(.05, 0, -.02, solid=False):
            H.burner(0, 0, 0, .13)
            with H.at(0, .042, 0):
                H.panci_bulat(.17)
        with H.at(.50, 0, -.04, solid=False):
            H.kompor(1, .34, "Ash")
            with H.at(0, .165, -.02):
                H.panci_kotak(.38, .32)
        with H.at(.02, 0, .32, solid=False):
            H.mangkuk_baja(.075, .055, "Batter")
        with H.at(.28, 0, .33, -20, solid=False):
            H.sutil(.26, .065)
        with H.at(.80, 0, .10, solid=False):
            H.botol_sirup("Oil", 1.2)
        with H.at(-.30, 0, .36, solid=False):
            H.martabak_telur()
    kayu(H, "martabak", "MARTABAK MANIS & TELUR", (BOXES, BOXES, tins), right, ((-1.15, .10, "Grey"), (.45, .85, "Grey"), (.95, .62, "Grey")))


def sayuran(H, w, d):
    for i, (m, l, r) in enumerate((("Cabbage", .14, .065), ("Tomato", .06, .030), ("Leaf2", .16, .035), ("Ginger", .10, .028))):
        x = (i - 1.5) * w / 4; [H.lump(m, (x + H.r.uniform(-.02, .02), r * .9 + (j // 2) * r * 1.1, (j % 2 - .5) * d * .45), l, r, j, 0, .85, j, .06) for j in range(4 if m != "Cabbage" else 2)]


@cart("gerobak-nasgor")
def nasgor(H):
    def right(H):
        with H.at(.50, 0, -.02, solid=False):
            H.kompor(1, .34, "Ash")
            with H.at(0, .165, -.02):
                H.wajan(.23, food="Noodle")
            with H.at(.04, .22, .02, 30, solid=False, roll=22):
                H.sutil(.34, .08)
        with H.at(.08, 0, .10, solid=False):
            H.saus_meja(("Soy", "Chilisauce", "Mustard"))
        with H.at(.10, 0, -.18, solid=False):
            H.piring("White", 9)
        with H.at(.82, 0, .08, solid=False):
            H.botol_sirup("Oil", 1.2)
        with H.at(-.05, 0, .36, solid=False):
            H.lathe("White", (0, 0, 0), [(0, 0), (0, .05), (.012, .10), (.014, .098), (.004, .045), (.003, 0)], 24)
        with H.at(.28, 0, .30, solid=False):
            H.tempat_sendok("Red")
    kayu(H, "nasi goreng", "NASI GORENG - MIE GORENG - BIHUN", (sayuran, bowls_of("Noodle", "Bihun"), lambda H, w, d: H.balls("Egg", 0, 0, 0, w, d, .024, 2)), right, ((-1.15, .10, "Red"), (.45, .85, "Red"), (.95, .62, "Blue")))


@cart("gerobak-warkop")
def warkop(H):
    W, D, y0, h = 1.55, .74, .32, .54; T = y0 + h + .035
    H.badan(W, D, y0, h, "Ash", "Ash", False, "rak", inner="Panel", bar=.035); H.meja(W + .30, D + .24, T, mat="Panel"); H.tiang4(W - .04, D - .04, T, 2.02, "Panel", .05); H.pelana(W - .04, D - .04, 2.00, 2.24, "Zinc", .20, .18, "Panel", "Panel")
    with H.at(.05, 1.58, D / 2 - .01, solid=False):
        H.papan("warkop gerobak", "WARKOP", .72, .26, "Mi rebus, telur, kopi", back=(236, 220, 180), ink=(70, 44, 30), frame="Panel")
    for s in (-1, 1):
        with H.at(s * (W / 2 - .02), 1.84, 0, s * 90, solid=False):
            H.tenda_depan(D + .06, .50, .24, "TarpBlue", 2., arm="Panel")
    for x, k in ((-W / 2 + .16, 0), (-W / 2 + .27, 1)):
        H.strip(x, D / 2 - .06, 1.80, k, 5); H.strip(x, -D / 2 + .06, 1.80, k + 2, 5)
    with H.at(-W / 2 + .22, T, .04, solid=False):
        H.mi_instan(6, 3, 2)
    with H.at(.02, T, .0, solid=False):
        H.kompor(2, .62, "Ash")
        for x, r in ((-.155, .11), (.155, .13)):
            with H.at(x, .165, -.02):
                H.dandang(r, .13, .55 if x > 0 else 1, "Broth")
    with H.at(.56, T, -.06, solid=False):
        H.etalase(.44, .42, .44, 2, (nampan("Fried", 1), nampan("Bread", 1)), "Panel")
        with H.at(-.10, .455, 0, solid=False):
            H.kaleng("kopi", ("KOPI", "TUBRUK"), (232, 214, 180), (92, 56, 34), .042, .09)
        with H.at(.08, .455, 0, solid=False):
            H.toples("Bread", .045, .12)
    for i in range(3):
        with H.at(.36 + i * .11, T, .34, solid=False):
            H.gelas("Tea" if i % 2 else "Cola", .032, .095)
    with H.at(-.32, T, .34, solid=False):
        H.saus_meja(("Soy", "Chilisauce"))
    with H.at(W / 2 + .06, T, .10, solid=False):
        H.termos(.26, "Sky", .055)
    H.crackers(W / 2 - .16, 1.66, D / 2 - .10, .8); H.roda(.22, D / 2 + .06, .28)
    for x in (-W / 2 + .05, W / 2 - .05):
        for z in (-D / 2 + .05, D / 2 - .05):
            H.beam("Panel", (x, y0, z), (x, 0 if x < 0 else .10, z), .045, .045)
    [H.kastor(W / 2 - .05, .10, z, .045) for z in (-D / 2 + .05, D / 2 - .05)]
    with H.at(-.35, y0 + .05, -.08, solid=False):
        H.kotak_isi(.55, .32, .17, 2)
    with H.at(.36, y0 + .04, -.04, solid=False):
        H.tabung(h=.38, mat="Blue")
    for x, z, m in ((-1.20, .18, "Grey"), (1.22, .10, "Grey"), (.35, -.85, "Grey")):
        with H.at(x, 0, z):
            H.bakso(m, 1, np.pi / 2 * (1 if x < 0 else -1) if abs(x) > 1 else 0.)


def satay(raw=False, n=9):
    def lay(H, w, d):
        k = max(3, int(w / .036))
        for i in range(k):
            with H.at((i - (k - 1) / 2) * w / k, 0, 0, 90, solid=False):
                H.tusuk("RawMeat" if raw else "Satay", 1, d * .95)
    return lay


@cart("gerobak-sate-madura")
def sate(H):
    W, D = 1.50, .74; T = .90
    t = np.linspace(-1, 1, 25); X = 1.28                                               # the hull: ribs from bow to stern
    half = lambda u: .44 * (1 - np.abs(u) ** 3.2) ** .75 + .015; rim = lambda u: .86 + .36 * np.abs(u) ** 2.6; keel = lambda u: .36 + .42 * np.abs(u) ** 3.0
    for k in range(5):
        v0, v1 = k / 5, (k + 1) / 5 - .006
        for s in (1, -1):
            p = lambda u, v: np.stack([X * u * (.86 + .14 * v), keel(u) + (rim(u) - keel(u)) * v, s * half(u) * (.62 + .38 * np.sin(v * np.pi / 2))], 1); g = np.array([p(t, v0), p(t, v1)]); q, tr, n, uv = skin(g if s < 0 else g[::-1], False, True); H.put("Panel", turn_in(q, tr, n, uv * .4))
    g = np.array([[(X * .86 * u, keel(u) + .004, s * half(u) * .62) for u in t] for s in (-1, 1)]); H.put("Teak", turn_in(*skin(g, False, True))); u0 = t[4:-4]; g = np.array([[(X * u, .80, s * half(u) * .93) for u in u0] for s in (-1, 1)]); H.put("Panel", turn_in(*skin(g, False, True)))
    for s in (1, -1):
        H.bent("Teak", np.stack([X * t, rim(t) + .010, s * half(t) * 1.0], 1), .020, 7, step=.1)
    for e in (-1, 1):
        H.beam("Teak", (e * X * .82, .74, 0), (e * X * 1.035, 1.30, 0), .055, .075); H.block(min(e * .6, e * 1.28), max(e * .6, e * 1.28), -.3, .3, 1.1)
    H.meja(W + .06, D + .16, T, mat="Panel"); H.tiang4(W - .06, D - .06, T, 2.04, "Panel", .05); H.pelana(W - .06, D - .06, 2.02, 2.26, "Zinc", .20, .18, "Panel", "Panel"); H.block(-W / 2, W / 2, -D / 2, D / 2, T)
    for z, a in ((D / 2 - .02, 0), (-D / 2 + .02, 180)):
        with H.at(0, 1.68, z, a, solid=False):
            H.papan("sate madura", "SATE MADURA - AYAM & KAMBING", W - .12, .18, back=(226, 196, 138), ink=(120, 44, 28), frame="Panel")
    with H.at(-.42, T, .0, solid=False):
        H.etalase(.56, .54, .62, 3, (lambda H, w, d: H.ulekan_daun(3, d), satay(True), satay(True)), "Panel")
    with H.at(-X * .90, 1.00, .0, solid=False):
        H.pembakar(.44, .20, .10, 8, legs=False)
    for x, f in ((.0, "Nuts"), (.12, "Chilisauce")):
        with H.at(x, T, .12, solid=False):
            H.toples(f, .048, .13)
    with H.at(.16, T, -.16, solid=False):
        H.lathe("Clay", (0, 0, 0), [(0, 0), (0, .06), (.05, .10), (.11, .095), (.14, .07), (.15, .075), (.15, .062), (.11, .08), (.10, 0)], 24)
    with H.at(.30, T, .06, solid=False):
        H.saus_meja(("Soy", "Soy"))
    with H.at(.50, T, .10, 10, solid=False):
        H.talenan(.32, .20, food="Satay")
    with H.at(.46, T, -.20, solid=False):
        H.piring("White", 7)
    with H.at(-.02, T, .36, solid=False):
        H.lathe("White", (0, 0, 0), [(0, 0), (0, .05), (.012, .10), (.014, .098), (.004, .045), (.003, 0)], 24)
    with H.at(W / 2 + .02, 1.80, D / 2 - .02, solid=False):
        H.lontong(9)
    with H.at(-W / 2 - .02, 1.62, .0, 90, solid=False):
        H.kipas_bambu(.20)
    for x in (-W / 2 - .10, W / 2 + .10):
        with H.at(x, 1.94, D / 2 + .10, solid=False):
            H.bohlam(.10, 1.15)
    H.roda(.0, .50, .30); H.beam("Teak", (-.72, .50, .18), (-.80, 0, .20), .05, .05); H.beam("Teak", (-.72, .50, -.18), (-.80, 0, -.20), .05, .05)
    for x, z, m in ((.62, .86, "Brown2"), (1.10, .70, "Brown2")):
        with H.at(x, 0, z, 12):
            H.bakso(m, 1, np.pi)


LOOK["Brown2"] = lambda M, n: M(n, lin((176, 112, 88)), .5)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        H = Lapak(); ALL[n](H); H.done(sys.argv[1], n)
