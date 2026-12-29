"""Fish and seafood, and the fishmonger's stall, as sets. python3 perintilan-ikan.py out-folder [name...]"""
import sys
from ikan import *
from perabotan import _flat, _grain

sets = import_module("perintilan").sets
ALL = {}


def di(kind, on="kayu", w=.36, s=1.):
    def draw(H):
        y = .045 if on == "kayu" else .010 if on == "daun" else .055 if on == "daun kayu" else 0
        if "kayu" in on:
            H.alas_kayu(w)
        if "daun" in on:
            with H.at(0, .046 if "kayu" in on else 0, 0, solid=False):
                H.daun_pisang(w * 1.02, .17)
        with H.at(0, y, 0, solid=False):
            kind(H) if callable(kind) else H.ikan(kind, s)
    return draw


ALL["ikan-laut"] = sets(("Kakap merah", -.44, -.16, 20, di("kakap")), ("Cakalang", .04, -.24, 20, di("cakalang", "kayu", .40)), ("Bandeng", .50, -.14, 20, di("bandeng", "kayu", .38)), ("Kerapu", -.36, .18, 20, di("kerapu")), ("Kembung", .08, .16, 20, di("kembung", "daun kayu", .32)), ("Bawal", .50, .20, 20, di("bawal", "")))
ALL["ikan-tawar"] = sets(("Lele", -.44, -.18, 20, di("lele", "")), ("Nila", .04, -.22, 20, di("nila", "daun kayu", .32)), ("Gurame", .48, -.12, 20, di("gurame", "kayu", .34)), ("Ikan mas", -.38, .16, 20, di("mas", "")), ("Gabus", .06, .18, 20, di("gabus", "daun", .44)), ("Belut", .54, .22, 16, di(lambda H: H.belut(), "")))
ALL["ikan-karang"] = sets(("Ikan kuwe", -.44, -.18, 20, di("kuwe", "")), ("Barakuda", .10, -.24, 20, di("barakuda", "")), ("Udang windu", .56, -.02, 20, lambda H: tikar_udang(H)), ("Cumi-cumi", -.40, .20, 20, di(lambda H: miringkan(H), "kayu", .34)), ("Kepiting bakau", .06, .16, 14, lambda H: H.kepiting(1.35)), ("Kerang dara", .46, .28, 0, lambda H: H.tumpuk_kerang()))


def tikar_udang(H):
    [H.rod("Bamboo", (-.15, .008, z), (.15, .008, z), .007, 6) for z in np.linspace(-.085, .085, 13)]; [H.rod("Bamboo", (x, .018, -.10), (x, .018, .10), .006, 6) for x in (-.11, .11)]
    with H.at(0, .016, 0, solid=False):
        H.udang(1.5)


def miringkan(H):
    with H.at(-.02, 0, 0, solid=False):
        H.cumi(.19)


def tulis_harga(key, a, b):
    def draw(H):
        H.pic(f"harga {key}", lambda: label3(a, b), (-.040, .05, .0045), R, .080, .050, rough=.8); H.box("Card", -.041, .041, .049, .101, 0, .004); H.rod("Pale", (0, 0, .001), (0, .06, .001), .0018, 5)
    return draw


def label3(a, b):
    im = Image.new("RGB", (240, 150), (226, 194, 140)); d = ImageDraw.Draw(im); d.text((120, 48), a, (70, 44, 26), pt(44), "mm"); d.text((120, 104), b, (150, 40, 30), pt(36), "mm"); return im


def baki_cumi(H):
    H.tub("White", 0, 0, 0, .34, .24, .045, .94, .004); H.es_serpih(.29, .19, 26, .012, .012, 5)
    for i in range(3):
        with H.at(.02, .018 + .006 * i, -.055 + .055 * i, 4 * (i - 1), solid=False):
            H.cumi(.15)


def tampah_udang(H):
    def isi(H):
        for i in range(13):
            a = i * 2.4; u = .115 * np.sqrt((i + .5) / 13)
            with H.at(u * np.cos(a), .012 + .010 * (1 - u / .13), u * np.sin(a), i * 67, pitch=-70, solid=False):
                H.udang(.80)
    H.tampah(isi, .17)


def hampar(H):
    """Ice on banana leaves with the catch on it."""
    for x, z, a in ((-.40, -.02, 24), (-.14, -.20, 24), (.16, -.18, 24), (-.10, .14, 24), (.24, .10, 24)):
        with H.at(x, 0, z, a, solid=False):
            H.daun_pisang(.42, .24)
    with H.at(-.04, .006, -.03, 24, solid=False):
        H.es_serpih(.90, .42, 150, 0, .022, 8)


ALL["ikan-segar"] = sets(("Alas es dan daun", 0, 0, 0, hampar), ("Kakap", -.12, -.21, 24, lambda H: H.ikan_rebah("kakap", .86), .028), ("Bandeng", .18, -.10, 24, lambda H: H.ikan_rebah("bandeng", .86), .028), ("Tongkol", .32, .06, 24, lambda H: H.ikan_rebah("cakalang", .86), .024), ("Lele satu", -.40, -.06, 24, lambda H: H.ikan("lele", .86), .024), ("Lele dua", -.26, .06, 24, lambda H: H.ikan("lele", .86), .024), ("Nila", -.05, .14, 24, lambda H: H.ikan_rebah("nila", .90), .024), ("Baki cumi", .58, .18, 24, baki_cumi), ("Tampah udang", .22, .36, 0, tampah_udang), ("Harga lele", -.50, .02, 20, tulis_harga("lele", "LELE", "28 RIBU"), .02), ("Harga nila", .06, .20, 20, tulis_harga("nila", "NILA", "35 RIBU"), .02), ("Harga udang", .24, .28, 14, tulis_harga("udang", "UDANG", "80 RIBU"), .03))


@part
def meja_ikan(H, w=1.20, d=.78, h=.72):
    """The fishmonger's sloping table: a steel tray full of ice and fish on a wooden stand, with a drain."""
    a, b = w / 2, d / 2; lean = 9
    for sx in (-1, 1):
        for sz in (-1, 1):
            H.P(sx * (a - .05) - .03, sx * (a - .05) + .03, 0, h - .05 - sz * .05, sz * (b - .06) - .03, sz * (b - .06) + .03, "y", "Panel")
        H.P(sx * (a - .05) - .015, sx * (a - .05) + .015, .18, .24, -b + .06, b - .06, "z", "Panel")
    H.P(-a + .05, a - .05, .18, .24, -.02, .02, "x", "Panel"); [H.P(-a + .02, a - .02, h - .13 - s * .05, h - .06 - s * .05, s * (b - .05) - .015, s * (b - .05) + .015, "x", "Panel") for s in (-1, 1)]
    with H.at(0, h - .02, 0, pitch=7.5, solid=False):
        H.box("Ash", -a, a, -.02, -.012, -b, b); [H.box("Ash", *q) for q in ((-a, a, -.02, .09, b - .012, b), (-a, a, -.02, .09, -b, -b + .012), (-a, -a + .012, -.02, .09, -b, b), (a - .012, a, -.02, .09, -b, b))]; H.es_serpih(w - .06, d - .06, 190, .0, .05, 4)
        for k, x, z, s, yaw in (("kakap", -.36, .16, .86, 12), ("kakap", .06, -.02, .86, 14), ("kembung", -.30, -.10, .95, 10), ("bandeng", .02, -.24, .80, 12), ("cakalang", .38, -.16, .78, 16), ("nila", -.06, .24, .95, 12), ("nila", .30, .22, .95, 10), ("bawal", .42, .06, .8, 14), ("kembung", -.38, -.27, .95, 8)):
            with H.at(x, .048, z, yaw, solid=False):
                H.ikan_rebah(k, s)
    H.turned("Ash", (a * .4, h - .14, b - .02), F, [(0, .022), (.05, .022), (.05, .017), (0, .017)], 14); H.block(-a, a, -b, b, h)


@part
def boks_besar(H, w=.62, d=.40, h=.42, mat="Blue", ikan_=("bandeng", "cakalang", "bandeng", "kakap")):
    """A cool box with its lid up, ice and fish in it."""
    H.tub(mat, 0, 0, 0, w, d, h, .94, .03); H.tub("White", 0, .03, 0, w - .05, d - .05, h - .025, .94, .008)
    with H.at(0, h - .11, 0, solid=False):
        H.es_serpih(w - .10, d - .10, 40, 0, .035, 6)
    for i, k in enumerate(ikan_):
        with H.at(-.10 + i * .07, h - .065, -.02 + .02 * (i % 2), 60 + i * 14, pitch=12, solid=False):
            H.ikan_rebah(k, .70)
    with H.at(0, h, -d / 2, pitch=-16, solid=False):
        H.soft(mat, (0, d / 2 + .01, -.02), (w + .02, d + .02, .05), .015, .5); H.box("White", -w / 2 + .04, w / 2 - .04, .05, d - .03, .004, .009)
    [H.bent("White", [(s * (w / 2 + .002), h * .62, -.07), (s * (w / 2 + .04), h * .56, -.06), (s * (w / 2 + .04), h * .56, .06), (s * (w / 2 + .002), h * .62, .07)], .009, 7, step=.03) for s in (-1, 1)]; H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def boks_gabus(H, w=.52, d=.36, h=.27):
    H.tub("White", 0, 0, 0, w, d, h, .96, .028)
    with H.at(0, h - .09, 0, solid=False):
        H.es_serpih(w - .08, d - .08, 34, 0, .035, 9)
    for i in range(4):
        with H.at(-.10 + i * .055, h - .048, .02 * (i % 2), 58 + i * 9, solid=False):
            H.ikan_rebah(("bandeng", "kembung")[i % 2], .72 + .1 * (i % 2))
    H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def baskom_lele(H, r=.31, h=.19):
    """Live catfish in a basin, with an air hose."""
    H.baskom("Blue", r, h, None)
    for x, z, a, s in ((-.01, .05, 20, .58), (.03, -.06, 200, .58), (.02, .12, 170, .5)):
        with H.at(x, .06, z, a, solid=False):
            H.ikan("lele", s, .12)
    H.lathe("WaterBlue", (0, h * .72, 0), [(0, r * .90), (.001, 0)], 36); H.hose("White", [(.05, h * .5, .02), (.20, h * .8, .0), (r + .03, h + .10, -.05), (r + .10, h * .5, -.08), (r + .12, .01, .05)], .007)


ALL["lapak-ikan"] = sets(("Meja ikan", -.42, -.20, 14, lambda H: H.meja_ikan()), ("Ember", -.16, .42, 0, lambda H: H.ember("Cream", .13, .24, "Water")), ("Boks es", .58, -.40, -16, lambda H: H.boks_besar()), ("Boks gabus", 1.02, .10, -16, lambda H: H.boks_gabus()), ("Baskom lele", .42, .48, 0, lambda H: H.baskom_lele()), reach=1.)


@part
def sikat_sisik(H, l=.24):
    """A fish scaler lying down."""
    H.turned("Jati", (-l / 2, .013, 0), R, [(0, 0), (0, .011), (l * .2, .014), (l * .42, .011), (l * .44, .008), (l * .44, 0)], 14); H.solid("Steel", rect(0, -.020, l * .50, .020).buffer(-.005).buffer(.005), (-l * .06, .010, 0), R, B, .005, back=True); [H.rod("Steel", (-l * .02 + i * .012, .015, z), (-l * .02 + i * .012, .024, z), .0012, 4) for i in range(9) for z in (-.013, 0, .013)]


@part
def celemek(H, h=.72, w=.42):
    """A rubber apron hanging from the origin."""
    q = [(-.10, 0), (.10, 0), (.12, -.16), (w / 2, -.30), (w / 2 + .01, -h), (-w / 2 - .01, -h), (-w / 2, -.30), (-.12, -.16)]; x = lambda u, y: .012 * np.sin(u * 34) * np.clip(-y * 2, 0, 1); H.solid("KaretGelap", Polygon(q).buffer(-.01).buffer(.01), (0, -.08, 0), R, UP, .006, back=True); H.solid("KaretGelap", rect(-.10, -.56, .10, -.38), (0, -.08, .006), R, UP, .004); H.bent("KaretGelap", [(-.09, -.08, .003), (-.06, .0, .0), (.06, .0, .0), (.09, -.08, .003)], .005, 6, step=.02); [H.bent("KaretGelap", [(s * w / 2, -.40, .003), (s * (w / 2 + .05), -.50, .01), (s * (w / 2 + .04), -.62, .01)], .004, 6, step=.03) for s in (-1, 1)]


LOOK["KaretGelap"] = _grain((62, 66, 72), (30, .06), rough=.55)


def tiang_gantung(H, h=1.18, w=.80):
    """A wooden rail with plastic bags and the apron."""
    a = w / 2; H.P(a - .03, a + .03, 0, h, -.025, .025, "y", "Panel"); H.P(a - .05, a + .05, 0, .05, -.24, .24, "z", "Panel"); H.P(a - .30, a, .0, .05, -.03, .03, "x", "Panel"); H.P(-a, a + .06, h - .06, h, -.022, .022, "x", "Panel"); H.beam("Panel", (a, h - .30, 0), (a - .22, h - .05, 0), .035, .03)
    for i in range(5):
        with H.at(-a + .16 + i * .012, h - .06, .035 + i * .010, 4 * (i - 2), solid=False):
            H.solid("RedBag" if i > 1 else "BagHitam", Polygon([(-.05, -.02), (-.04, -.09), (-.10, -.12), (-.11, -.36), (.11, -.36), (.10, -.12), (.04, -.09), (.05, -.02), (.03, -.02), (.02, -.10), (-.02, -.10), (-.03, -.02)]), (0, 0, 0), R, UP, .003, back=True)
    H.bent("Steel", [(-a + .18, h - .06, .02), (-a + .18, h - .09, .05), (-a + .18, h - .07, .09)], .003, 5, step=.01)
    with H.at(.10, h - .07, .035, solid=False):
        H.celemek()
    H.block(-a, a + .06, -.1, .1, h)


LOOK.update(RedBag=_flat((196, 52, 48), .35), BagHitam=_flat((44, 44, 48), .35))


def timbangan_tiang(H):
    H.rod("Es2", (0, 0, -.16), (0, .72, -.16), .011, 8); H.box("Panel", -.14, .14, 0, .03, -.26, .10); H.rod("Es2", (0, .715, -.16), (0, .715, .01), .009, 8)
    with H.at(0, .71, 0, solid=False, s=1.35):
        H.timbangan()


def talenan_golok(H):
    H.lathe("Panel", (0, 0, 0), [(0, 0), (0, .235), (.09, .24), (.092, .232), (.094, 0)], 40); H.lathe("Pale", (0, .0945, 0), [(0, .226), (.0008, .226), (.0012, 0)], 40); [H.lathe("Oak", (0, .0958, 0), [(0, r), (.0004, r), (.0004, r - .004)], 36) for r in (.19, .15, .11, .07, .03)]
    with H.at(.02, .100, .0, 24, solid=False):
        H.golok(.24, .10)


ALL["perintilan-penjual-ikan"] = sets(("Talenan dan golok", -.52, .04, 0, talenan_golok), ("Sikat sisik", -.20, .34, 40, lambda H: H.sikat_sisik()), ("Timbangan gantung", -.10, -.22, 0, timbangan_tiang), ("Ember dan gayung", .12, .20, 0, lambda H: ember_gayung(H)), ("Gantungan", .50, -.26, -10, tiang_gantung), ("Sepatu bot", .46, .22, 10, lambda H: H.sepatu_bot()))


def ember_gayung(H):
    H.ember("Cream", .13, .22, "Water")
    with H.at(.05, .15, 0, 30, roll=24, solid=False):
        H.centong(.24, .042, "Pale")


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
