"""Sets of small things for street sellers, every thing on a node of its own (its name is the node's), so a game can also use them one by one.
python3 perintilan.py out-folder [name...]"""
import sys
from alat import *

ALL = {}


def sets(*things, **more):
    """things: (node, x, z, yaw, draw) or with y after x, z: (node, x, z, yaw, draw, y)."""
    def make(out, name):
        H = Lapak()
        for n, x, z, yaw, draw, *y in things:
            with H.at(x, y[0] if y else 0, z, yaw, node=n):
                draw(H)
        H.done(out, name, **more)
    return make


# --- 1: selling anything ----------------------------------------------------------------------------------------------------------------
def rebah(H, draw):
    with H.at(0, .008, 0, pitch=-90):
        draw(H)


def wajan_isi(H):
    H.wajan(.21, oil=True)
    with H.at(.02, .088, .01, 35, solid=False):
        H.serokan()


ALL["perintilan-masak"] = sets(
    ("Tabung gas", -.62, -.10, 0, lambda H: H.tabung([(.10, .16, .20), (.05, .012, .30), (.18, .012, .36), (.27, .04, .20), (.24, .075, .12)])),
    ("Kompor", -.24, .16, 0, lambda H: H.kompor(1, .34)), ("Dandang", -.20, -.32, 0, lambda H: H.dandang(.19, .33, .62, "Broth", True)), ("Wajan", .26, -.10, 0, wajan_isi),
    ("Tusuk sate", .10, .28, 20, lambda H: H.peti_tusuk()), ("Capit", -.10, .48, 32, lambda H: H.capit()), ("Bilah bambu", .20, .46, 25, lambda H: H.ikat_bilah()),
    ("Panggangan", .60, .18, 0, lambda H: H.pembakar(.34, .22, .10, 0)), ("Kipas", .60, .10, -40, lambda H: tilted(H)))


def tilted(H):
    with H.at(0, .215, .02, pitch=-88):
        H.kipas_bambu(.20)


def isi_kresek(H):
    with H.at(0, .02, 0):
        H.kresek(1.15, True, 3)


ALL["perintilan-saji"] = sets(
    ("Mangkuk ayam jago", -.50, -.06, 0, lambda H: H.mangkuk(5)), ("Piring biru", -.28, -.10, 0, lambda H: H.piring("Blue", 8)), ("Piring merah", -.34, .16, 0, lambda H: H.piring("Red", 8)), ("Gelas plastik", -.13, .02, 0, lambda H: H.gelas_plastik(16)),
    ("Tempat sendok", -.12, -.20, 0, lambda H: H.tempat_sendok("Teal")), ("Segel gelas", .10, -.14, -18, lambda H: H.penyegel()), ("Kerupuk", -.08, .24, 0, lambda H: H.keranjang("Cracker", .12, .085)), ("Kantong kresek", .34, -.12, -12, isi_kresek), ("Bungkus kertas", .16, .26, 12, lambda H: H.bungkus_kertas(.24, .19, 5)), ("Tempat saus", .50, .10, -14, lambda H: H.kotak_saus()))


def saus_tangan(H):
    with H.at(0, .40, 0):
        H.timbangan()
    H.rod("Oak", (-.06, 0, -.07), (-.06, .44, -.07), .012, 8); H.rod("Oak", (-.06, .43, -.07), (0, .43, .0), .010, 8); H.box("Oak", -.14, .06, 0, .02, -.13, .03); H.rod("Steel", (0, .43, 0), (0, .40, 0), .003, 5)


def tiang_menu(H):
    H.rod("Oak", (0, 0, -.05), (0, .46, -.05), .010, 8); H.box("Oak", -.09, .09, 0, .02, -.12, .04); H.turned("Oak", (0, .45, -.055), F, [(0, .008), (.055, .006), (.056, 0)], 8)
    with H.at(0, .44, .0):
        H.menu_gantung()


ALL["perintilan-kasir"] = sets(
    ("Laci uang", -.42, -.10, 26, lambda H: H.laci_uang(.17)), ("Scan bayar", -.37, -.14, 26, lambda H: H.bayar(.17), .12), ("Timbangan", -.02, -.16, 0, saus_tangan), ("Papan menu", .34, -.22, -12, tiang_menu), ("Bel", -.10, .12, 0, lambda H: H.bel()), ("Benang", .06, .10, 20, lambda H: H.benang()), ("Sedotan", .18, -.02, 10, lambda H: H.sedotan()), ("Ember es", .38, .04, 0, lambda H: H.ember_es()),
    ("Papan catat", -.24, .30, 24, lambda H: H.papan_catat()), ("Kalkulator", -.05, .32, 18, lambda H: H.kalkulator()), ("Lampu kepala", .12, .30, 30, lambda H: H.senter_kepala()), ("Pengeras suara", .34, .28, -14, lambda H: H.pengeras()))


# --- 2: martabak ------------------------------------------------------------------------------------------------------------------------
def tungku_bulat(H):
    H.tungku(.17)
    with H.at(0, .165, 0, 90):
        H.panci_bulat(.19, True)


def kompor_kotak(H):
    H.kompor(1, .34, "Iron")
    with H.at(0, .165, -.02):
        H.panci_kotak(.40, .33)
    with H.at(.02, .175, 0, -8, solid=False, roll=18):
        H.sutil(.34, .08)


def centong_berdiri(H):
    with H.at(0, .0, 0, 0):
        H.centong(.10, .042, "Brass", .16)


ALL["perintilan-martabak-masak"] = sets(("Tungku dan wajan martabak manis", -.44, .04, 0, tungku_bulat), ("Kompor dan loyang martabak telur", .06, -.18, 0, kompor_kotak), ("Centong", -.20, .06, -60, centong_berdiri), ("Mangkuk adonan", .44, .04, 0, lambda H: H.mangkuk_baja(.13, .10, "Batter", True)), ("Pengikis", -.08, .36, 24, lambda H: H.pengikis()), ("Penggiling", .16, .30, -28, lambda H: H.penggiling()), ("Sutil", .24, .16, -36, lambda H: H.sutil(.34)))


def kaleng3(H):
    for x, y in ((-.04, 0), (.04, 0), (0, .081)):
        with H.at(x, y, 0, -20 + x * 200):
            H.kaleng("susu", ("SUSU", "KENTAL"))


ALL["perintilan-martabak-isi"] = sets(("Telur", -.42, .04, 28, lambda H: H.telur(3, 5)), ("Daun bawang", -.22, -.18, 20, lambda H: H.daun_bawang()), ("Susu kental manis", .0, -.22, 0, kaleng3), ("Keju", .10, -.06, -24, lambda H: H.keju()), ("Parutan", .22, -.12, -10, lambda H: H.parutan()), ("Wijen kaleng", .33, -.08, -20, lambda H: H.kaleng("cokelat bubuk", ("COKLAT", "BUBUK"), (232, 226, 210), (112, 66, 40), .042, .125)), ("Minyak", .45, -.06, 0, lambda H: H.botol_pencet("Oil", 1.15)), ("Daging cincang", -.14, .06, 0, lambda H: H.mangkuk_baja(.085, .06, "Meat")), ("Daun bawang iris", -.24, .26, 20, lambda H: H.wadah("Scallion", mat="Steel")), ("Cokelat butir", -.05, .30, 20, lambda H: H.wadah("Choc")), ("Kacang", .07, .17, 20, lambda H: H.wadah("Nuts")), ("Wijen", .20, .07, 20, lambda H: H.wadah("Sesame")), ("Mentega", .24, .26, 24, lambda H: H.mentega()), ("Selai cokelat", .37, .13, -10, lambda H: H.selai("Choc", "White", "COKLAT")), ("Selai pandan", .48, .08, -20, lambda H: H.selai("Lime", "Green", "PANDAN")))

ALL["perintilan-martabak-kemas"] = sets(("Talenan dan pisau", -.34, .0, 24, lambda H: H.talenan(.40, .26)), ("Kotak martabak", .0, -.20, -18, lambda H: H.kotak_martabak(5)), ("Acar", .13, .02, 0, lambda H: H.wadah("Scallion", .10, .08, .07, lid="Clear")), ("Saus", .24, .08, 10, lambda H: H.wadah("Tomato", .09, .07, .055, lid="Clear")), ("Kantong kresek", .26, -.12, -10, lambda H: H.kresek(.95, False, 2)), ("Kertas", .0, .14, 14, lambda H: H.kertas(9, .24, .19, "Sheet")), ("Kotak uang", .47, .08, -22, lambda H: H.kotak_uang()), ("Bolpoin dan catatan", -.18, .28, 28, lambda H: H.buku(.10, .14, False)), ("Buku pesanan", -.06, .34, 24, lambda H: H.buku(.10, .14, True, False)), ("Kuas", .10, .32, -52, lambda H: H.kuas()), ("Kalkulator", .24, .30, 20, lambda H: H.kalkulator()), ("Bel", .38, .32, 0, lambda H: H.bel("Brass")))


# --- 3: angkringan ------------------------------------------------------------------------------------------------------------------------
def arang(H):
    H.karung(None, "Coal", .24, .20, .20)


ALL["perintilan-angkringan-tungku"] = sets(("Tungku dan tiga ceret", -.30, -.10, 0, lambda H: H.anglo(3)), ("Panggangan arang", .20, .12, 0, lambda H: H.pembakar(.40, .24, .14, 0)), ("Kipas bambu", .36, -.20, 0, lambda H: leaning_fan(H)), ("Karung arang", .52, -.10, 0, arang), ("Gayung", -.52, .22, -30, lambda H: H.gayung("Brass")), ("Gayung baja", .44, .32, 145, lambda H: H.gayung("Steel")), ("Capit", -.20, .34, 28, lambda H: H.capit(.26)))


def leaning_fan(H):
    with H.at(0, .115, 0, pitch=-14, roll=-28):
        H.kipas_bambu(.22)


def sate(H, *kinds):
    for i, k in enumerate(kinds):
        with H.at(-.01, 0, (i - (len(kinds) - 1) / 2) * .115, 0):
            H.tusuk(k, 4, .25)


ALL["perintilan-angkringan-makanan"] = sets(("Nasi kucing", -.46, .0, 0, lambda H: H.keranjang(None, .17, .09) or nk(H)), ("Sate usus dan telur puyuh", -.14, -.20, 24, lambda H: H.tampah(lambda H: sate(H, "Satay", "Quail", "Sausage"), .19)), ("Sate kerang dan bakso", -.16, .20, 24, lambda H: H.tampah(lambda H: sate(H, "Satay", "Tofu", "Quail"), .19)), ("Tempe mendoan", .12, -.28, 20, lambda H: H.nampan("Cracker", .24, .17)), ("Gorengan", .13, -.03, 20, lambda H: H.nampan("Bread", .27, .19)), ("Sambal", .30, -.20, 0, lambda H: H.wadah("Tomato", .12, .10, .06)), ("Kerupuk", .46, -.08, 0, lambda H: H.keranjang("Cracker", .125, .10, True)), ("Cabai", .34, .08, 20, lambda H: H.nampan("Chilli", .17, .12)), ("Tahu bacem", .22, .22, 20, lambda H: H.nampan("Tofu", .20, .14)))


def nk(H):
    with H.at(0, .045, 0):
        H.nasi_kucing()


def saringan(H):
    """A cloth strainer resting in a mug."""
    t = np.linspace(0, 2 * np.pi, 21); H.bent("Steel", np.stack([.05 * np.cos(t), 0 * t + .155, .05 * np.sin(t)], 1), .003, 5, step=.02); H.lathe("Beige", (0, .03, 0), [(0, 0), (.006, .016), (.06, .036), (.125, .049)], 22); H.lathe("Beige", (0, .03, 0), [(.125, .048), (.06, .034), (.008, .014), (.002, 0)], 22); H.rod("Panel", (-.05, .155, 0), (-.20, .175, 0), .008, 8); H.gelas(None, .046, .11)


ALL["perintilan-angkringan-minum"] = sets(("Gelas satu", -.44, -.04, 0, lambda H: H.gelas(None)), ("Gelas dua", -.38, -.14, 0, lambda H: H.gelas(None)), ("Cangkir satu", -.33, .02, 40, lambda H: H.cangkir_blirik()), ("Cangkir dua", -.26, -.08, 30, lambda H: H.cangkir_blirik()), ("Saringan teh", -.18, -.22, 0, saringan), ("Toples gula", -.02, -.26, 0, lambda H: H.toples("Sugar", .06, .19)), ("Toples teh", .12, -.22, 0, lambda H: H.toples("Choc", .056, .17)), ("Toples jahe", .24, -.16, 0, lambda H: H.toples("Ginger", .052, .15, "Brass")), ("Tikar", -.10, .20, 0, lambda H: H.tikar(.46, .30, .045)), ("Lampu minyak", .42, -.14, 0, lambda H: H.lentera(.27)), ("Kotak uang", .32, .06, -16, lambda H: H.kotak_uang(.13, .10, .08)), ("Kecap dan saus", .54, -.02, 0, lambda H: two(H)), ("Tempat tusuk gigi", .24, .24, -20, lambda H: H.tusuk_gigi()), ("Papan menu", .46, .20, -20, lambda H: rebah(H, lambda H: H.menu_gantung(w=.15, h=.17))), ("Jahe", .14, -.02, 0, lambda H: jahe(H)))


def jahe(H):
    [H.lump("Ginger", (x, .016, z), .06, .017, a, 0, .8, i, .18) for i, (x, z, a) in enumerate(((0, 0, .3), (.045, .012, 1.4), (-.02, .035, 2.2), (.03, .045, .1)))]


def two(H):
    for x, m, c in ((-.032, "Soy", "Orange"), (.032, "Chilisauce", "Red")):
        with H.at(x, 0, x):
            H.botol_pencet(m)


@part
def gayung(H, mat="Steel"):
    """A deep ladle for water, its handle along +x."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, .042), (.075, .048), (.076, .046), (.004, .040), (.004, 0)], 24); H.bent(mat, [(.046, .066, 0), (.09, .072, 0), (.24, .035, 0), (.30, .012, 0)], .0065, 7)


@part
def tusuk_gigi(H):
    """A little wooden caddy with toothpicks and napkins."""
    for a in ((-.07, .07, 0, .006, -.045, .045), (-.07, .07, 0, .045, .039, .045), (-.07, .07, 0, .045, -.045, -.039), (-.07, -.064, 0, .045, -.045, .045), (.064, .07, 0, .045, -.045, .045), (-.003, .003, 0, .045, -.045, .045)):
        H.box("Panel", *a)
    H.sheaf(("Oak", "Pale"), .034, .008, 0, 26, .085, .022, .016, .0016); H.box("Sheet", -.055, -.012, .006, .075, -.026, .026)


# --- 4: the rest of the stall -----------------------------------------------------------------------------------------------------------------
def sirup(H):
    for i, m in enumerate(("Water", "Orange2", "Chilisauce")):
        with H.at((i - 1) * .072, 0, -(i - 1) * .02):
            H.botol_sirup(m, .95)


ALL["perintilan-es"] = sets(("Boks es", -.44, .0, 12, lambda H: H.boks_es()), ("Es buah", -.08, -.20, 0, lambda H: H.es_buah()), ("Serut es", .20, -.14, -10, lambda H: H.serut_es()), ("Termos", .42, -.10, 0, lambda H: H.termos()), ("Gelas takar", .54, .04, 0, lambda H: H.gelas_takar(.055, .15)), ("Sirup", -.06, .14, 0, sirup), ("Sendok es", .08, .30, -34, lambda H: H.centong(.16, .036)), ("Sekop es", .30, .22, -30, lambda H: H.sekop_es()))


def ember2(H):
    H.ember("Green")
    with H.at(0, .075, 0, 20):
        H.ember("Red")


ALL["perintilan-cuci"] = sets(("Drum air", -.62, -.10, -20, lambda H: H.drum_air()), ("Ember", -.22, -.16, 0, ember2), ("Baskom", -.20, .26, 0, lambda H: H.baskom("Blue", .20, .13)), ("Rak piring", .20, -.14, 0, lambda H: H.rak_piring()), ("Sabun cuci", .16, .24, 16, lambda H: H.sabun()), ("Sapu", .58, -.02, 10, lambda H: H.sapu(1.15)), ("Pengki", .80, .06, -20, lambda H: H.pengki()))


def potong(H):
    H.talenan(knife=False, round_=.16, t=.11)
    with H.at(.02, .13, .0, 26, pitch=0, roll=-6):
        H.golok(.19, .085)


def hasil(H):
    for i in range(9):
        H.lump("Butter" if i % 3 else "Cracker", (-.08 + (i % 5) * .022, .018 + (i // 5) * .02, -.04 + (i % 3) * .022), .12, .017, .5, 0, .8, i, .06)
    [H.lump("Tomato", (.06 + (i % 3) * .034, .02, .06 + (i // 3) * .034), .034, .017, 0, 0, 1, i, .02) for i in range(5)]; [H.lump("Leaf", (.07 + i * .015, .02 + i * .004, -.06 + i * .02), .11, .018, -.6, 0, .5, i, .2) for i in range(4)]


ALL["perintilan-pajang"] = sets(("Toples kerupuk", -.50, -.02, 0, lambda H: H.toples_besar()), ("Tampah gorengan", -.24, .24, 0, lambda H: H.tampah(hasil, .20)), ("Tiang lampu", -.02, -.10, 0, lambda H: H.tiang_lampu(.72)), ("Rol kabel", .28, -.04, -20, lambda H: H.rol_kabel()), ("Papan tulisan", .52, -.26, -10, lambda H: gantungan(H)), ("Talenan bulat", .22, .30, 0, potong), ("Bangku lipat", .62, .08, -18, lambda H: H.bangku_lipat(.32, .27, .32)))


def gantungan(H):
    H.rod("Oak", (0, 0, -.03), (0, .62, -.03), .012, 8); H.box("Oak", -.10, .10, 0, .022, -.11, .05); H.turned("Oak", (0, .60, -.035), F, [(0, .009), (.04, .007), (.041, 0)], 8)
    with H.at(0, .59, .008):
        H.menu_gantung("buka", .22, .16, size=(440, 320), title="BUKA", rows=("Setiap hari", "Jam 4 sore"))


@part
def toples_besar(H, fill="Cracker", w=.17, h=.24):
    """The square glass jar for crackers with a round tin lid."""
    H.soft("Glass", (0, h * .42, 0), (w, h * .84, w), .03, 1.); H.lathe("Glass", (0, h * .82, 0), [(0, w * .46), (h * .10, w * .36), (h * .14, w * .36)], 26); H.lathe("Tin", (0, h * .94, 0), [(0, 0), (0, w * .40), (.024, w * .40), (.034, w * .30), (.034, .012), (.044, .010), (.050, .014), (.054, 0)], 28)
    for i in range(44):
        a = i * 2.4; l = i // 9; u = w * .33 * (1 if i % 9 else .1); H.lump(fill, (u * np.cos(a), .03 + l * .035, u * np.sin(a)), .07, .028, H.r.uniform(0, 3), H.r.uniform(-.8, .8), .4, i, .15)


# --- 5: angkringan, the second set --------------------------------------------------------------------------------------------------------------------
def terpal2(H):
    H.terpal_lipat("TarpOrange", .52, .38, 3)
    with H.at(0, .056, 0):
        H.terpal_lipat("TarpBlue", .50, .36, 6)


ALL["perintilan-tenda"] = sets(("Terpal", -1.25, -.10, 14, terpal2), ("Ikat bambu", -.55, -.62, 18, lambda H: H.bambu(1.2)), ("Meja lipat", .42, -.50, 14, lambda H: H.meja_lipat(.66, .62, .70)), ("Bangku panjang", -.92, .52, 20, lambda H: H.bangku_panjang(.95, .22, .44, "Panel", (0,), 2)), ("Bangku pendek", -.22, .98, 20, lambda H: H.bangku_panjang(.62, .20, .28, "Panel", (0,), 1)), ("Kursi bakso", -.18, .20, 10, lambda H: H.bakso(("Teal", "Red"), 3, 0.)), ("Pemberat", .52, .52, 14, lambda H: H.pemberat()), ("Sepeda", 1.45, .10, 28, lambda H: H.sepeda(load=True)), reach=1.)


ALL["perintilan-gudang"] = sets(("Krat botol", -.95, -.10, 14, lambda H: H.krat_botol(("Red", "Yellow"), "Cola", 2)), ("Karung arang", -.48, -.24, 0, lambda H: H.karung(None, "Coal", .36, .46, .28)), ("Karung beras", -.04, -.44, 0, lambda H: H.karung(("BERAS", "25 kg"), None, .40, .58, .24)), ("Kaleng minyak", .36, -.42, 16, lambda H: H.kaleng_minyak(.22, .34)), ("Boks es", .74, -.22, -16, lambda H: H.boks_styrofoam()), ("Krat sayur", -.44, .36, 16, lambda H: H.krat_sayur(("kol", "bawang"))), ("Krat sawi", .08, .08, 16, lambda H: H.krat_sayur(("tomat", "sawi"))), ("Kayu bakar", .42, .42, -12, lambda H: H.kayu_bakar()), ("Jeriken air", .98, .22, -16, lambda H: H.jeriken(.34, .24, .14)))


def lampu(H):
    [(H.rod("Oak", (x, 0, 0), (x, .62, 0), .012, 8), H.box("Oak", x - .07, x + .07, 0, .02, -.07, .07)) for x in (-.62, .62)]; H.lampu_senar((-.62, .60, 0), (.62, .60, 0), 7, .07, .75)


def tulis(H):
    H.rod("Oak", (0, 0, -.03), (0, .50, -.03), .012, 8); H.box("Oak", -.10, .10, 0, .022, -.11, .05); H.turned("Oak", (0, .48, -.035), F, [(0, .009), (.04, .007), (.041, 0)], 8)
    with H.at(0, .47, .008):
        H.menu_gantung("menu kapur", .22, .29, True)


def peti_sate(H):
    H.tub("Clear", 0, 0, 0, .24, .16, .09, .9, .003); [H.rod("Pale", (H.r.uniform(-.08, .02), .01 + H.r.uniform(0, .05), H.r.uniform(-.06, .06)), (H.r.uniform(.06, .13), .13 + H.r.uniform(0, .04), H.r.uniform(-.05, .05)), .0015, 4) for i in range(60)]


ALL["perintilan-malam"] = sets(("Lampu gantung", 0, -.40, 0, lampu), ("Lentera", -.56, .0, 0, lambda H: H.lentera_led()), ("Radio", -.30, -.10, 14, lambda H: H.radio()), ("Rol kabel", .04, -.12, -14, lambda H: H.rol_kabel()), ("Tusuk sate", .30, .0, 16, peti_sate), ("Papan kapur", .56, -.16, -16, tulis), ("Pengeras suara", -.36, .16, 12, lambda H: H.pengeras()), ("Talenan bulat", -.04, .24, 0, lambda H: (H.talenan(knife=False, round_=.15, t=.035), pisau_atas(H))), ("Obat nyamuk", .28, .24, 0, lambda H: H.obat_nyamuk()), ("Kotak uang", .52, .14, -14, lambda H: H.kaleng_uang()))


def pisau_atas(H):
    with H.at(-.02, .038, .0, 28):
        H.pisau()


@part
def kaleng_uang(H, r=.055, h=.10):
    """A tin with a padlock, for the takings."""
    H.lathe("Tin", (0, 0, 0), [(0, 0), (0, r), (h, r), (h, r + .004), (h + .014, r + .004), (h + .016, 0)], 26); H.box("Dark", -.018, .018, h + .016, h + .0165, -.002, .002); H.box("Brass", -.014, .014, h * .52, h * .78, r, r + .014); H.bent("Steel", [(-.009, h * .78, r + .007), (-.008, h * .98, r + .007), (.008, h * .98, r + .007), (.009, h * .78, r + .007)], .0022, 5, step=.01)


# --- 6: car wash ----------------------------------------------------------------------------------------------------------------------------
def spons_kecil(H):
    with H.at(s=.6):
        H.spons()


def slang(*pts, mat="Mustard", r=.009):
    return lambda H: H.hose(mat, pts, r)


def kait(H, h, draw, w=.10):
    """Something that hangs, shown on a little stand of its own."""
    H.rod("Oak", (0, 0, -.05), (0, h, -.05), .011, 8); H.box("Oak", -w, w, 0, .022, -.12, .04); H.turned("Oak", (0, h - .015, -.055), F, [(0, .009), (.055, .007), (.056, 0)], 8)
    with H.at(0, h - .015, 0, solid=False):
        draw(H)


ALL["perintilan-cuci-steam"] = sets(("Mesin steam", -.48, .0, 18, lambda H: H.mesin_steam()), ("Tabung salju", .06, -.20, 0, lambda H: H.tabung_salju(.66)), ("Selang penghubung", 0, 0, 0, slang((-.22, .10, -.05), (-.14, .06, -.12), (-.12, .30, -.22), (-.06, .57, -.22), (.05, .58, -.20))), ("Selang", .22, .16, 0, lambda H: H.gulung_selang()), ("Jeriken sampo", .56, -.10, -16, lambda H: H.jeriken_sabun()), ("Tembakan air", .0, .52, 18, lambda H: H.tembak_steam()), ("Nosel", .56, .26, 34, lambda H: H.nosel()))
ALL["perintilan-cuci-sabun"] = sets(("Ember busa", -.12, -.20, 0, lambda H: H.ember("Blue", .15, .25, "Foam")), ("Spons", -.42, -.02, 12, lambda H: H.spons(n=2)), ("Sikat kecil", .16, -.10, -30, lambda H: H.sikat(.10, .13, up=False, w=.06)), ("Semir ban", .34, -.18, 0, lambda H: H.semir(.22)), ("Spons semir", .44, -.10, 80, spons_kecil), ("Sikat panjang", -.24, .22, 28, lambda H: H.sikat(.32, .14)), ("Sikat velg", -.10, .34, 28, lambda H: H.sikat(.30, .11, hair="Rope")), ("Karet kaca", .20, .10, 30, lambda H: H.karet_air()), ("Kain lap", .16, .32, 18, lambda H: H.kain_lap()), ("Kanebo", .46, .12, 0, lambda H: H.kanebo()))


def pistol(H):
    H.pistol_angin()


ALL["perintilan-cuci-tunggu"] = sets(("Penyedot debu", -.66, -.10, 10, lambda H: H.penyedot()), ("Pistol angin", -.10, .02, 12, pistol), ("Keran", .10, -.42, 0, lambda H: kait(H, .55, lambda H: H.keran())), ("Sepatu bot", -.16, -.32, 10, lambda H: H.sepatu_bot()), ("Papan lipat", .44, -.30, 14, lambda H: H.aframe("cuci steam", (("CUCI", .24), ("STEAM", .24), ("Motor", .13), ("Salju", .13), ("Semir", .13)), .46, .80)), ("Handuk", 1.02, -.42, 0, lambda H: jemuran(H)), ("Karpet karet", -.10, .52, 16, lambda H: H.keset()), ("Kursi plastik", .98, .10, 10, lambda H: H.bakso("Beige", 1, 0.)), ("Meja asbak", .50, .42, 16, lambda H: H.bangku_kecil(.34, .30, .24, "Panel", True)), reach=1.)


def jemuran(H):
    [(H.rod("Oak", (x, 0, -.05), (x, .62, -.05), .012, 8), H.box("Oak", x - .06, x + .06, 0, .02, -.14, .06)) for x in (-.275, .275)]
    with H.at(0, .60, 0, solid=False):
        H.rel_handuk()


# --- 7: the key cutter ------------------------------------------------------------------------------------------------------------------------
ALL["perintilan-kunci-mesin"] = sets(("Mesin kunci", -.34, .0, 14, lambda H: H.mesin_kunci()), ("Bor duduk", .06, -.16, 10, lambda H: H.bor_duduk()), ("Kaleng oli", .28, -.16, 0, lambda H: H.kaleng_oli()), ("Ragum", .42, .0, -10, lambda H: H.ragum()), ("Kikir", -.10, .28, 16, lambda H: H.set_kikir()), ("Sikat kawat", .16, .12, 24, lambda H: H.sikat(.19, .07, hair="Iron", w=.03)), ("Jangka sorong", .10, .30, 24, lambda H: H.jangka_sorong()))
ALL["perintilan-kunci-gembok"] = sets(("Papan kunci", -.30, -.14, 16, lambda H: H.papan_kunci()), ("Kotak kunci", -.16, .16, 14, lambda H: H.kotak_sekat()), ("Gantungan kunci", .12, -.18, 0, lambda H: kait(H, .24, lambda H: H.gantungan_kunci(), .06)), ("Gembok besar", .26, -.12, -12, lambda H: H.gembok(1.7, up=True)), ("Gembok kuning satu", .10, .02, 10, lambda H: H.gembok(1.35, up=True)), ("Gembok kuning dua", .18, .0, 0, lambda H: H.gembok(1.2, up=True)), ("Gembok besi", .28, .04, 20, lambda H: H.gembok(1.3, "Tin")), ("Gembok terbuka", .20, .10, -20, lambda H: H.gembok(1.2, open_=True)), ("Rumah kunci", .42, -.10, -24, lambda H: H.rumah_kunci()), ("Kunci lepas", .13, .14, 0, lambda H: lepas(H)), ("Kunci mobil satu", .12, .26, 60, lambda H: H.kunci_mobil()), ("Kunci mobil dua", .24, .23, 50, lambda H: H.kunci_mobil()), ("Remot", .34, .16, 40, lambda H: H.kunci_mobil(False)))


def lepas(H):
    for i, a in enumerate((20, -35)):
        with H.at(i * .02, .004 + i * .003, 0, a, pitch=-88, solid=False):
            H.kunci("Brass", .05, .022, i)


def kunci_papan(H):
    H.box("Oak", -.30, .30, 0, .02, -.06, .08); [H.rod("Oak", (x, .02, 0), (x, .13, 0), .012, 8) for x in (-.20, .18)]
    with H.at(0, .20, -.005, solid=False):
        H.kunci_besar(.62)


def aki_inverter(H):
    H.aki()
    with H.at(.23, 0, .06, -20):
        H.inverter()


ALL["perintilan-kunci-lapak"] = sets(("Kunci raksasa", -.36, -.24, 12, kunci_papan), ("Papan nama", -.38, .10, 14, lambda H: miring(H, "duplikat kunci", ("DUPLIKAT KUNCI", "AHLI KUNCI"), .46, .22)), ("Aki dan inverter", .06, -.12, -8, aki_inverter), ("Lampu meja", .50, -.24, 200, lambda H: H.lampu_belajar()), ("Kotak sortir", .02, .24, 12, lambda H: H.kotak_sekat(.32, .22, "parts", "Oak", .045, (3, 2))), ("Kotak uang", .30, .16, -14, lambda H: H.kotak_uang(.16, .12, .06, 104)), ("Buku catatan", .24, .34, 20, lambda H: H.buku(.09, .12)), ("Bangku kayu", .66, .10, -14, lambda H: H.bangku_kecil(.30, .28, .30, "Panel", face=0.)))


def miring(H, key, words, w, h):
    with H.at(0, 0, 0, 0, pitch=-14, solid=False):
        H.papan_kayu(key, words, w, h, ink=(60, 44, 34), two=False)
    [H.beam("Panel", (s * w * .42, h * .85, -h * .22), (s * w * .42, 0, -h * .62), .016, .024) for s in (-1, 1)]


# --- 8: the barber -------------------------------------------------------------------------------------------------------------------------------
def pasang(H):
    for i, (m, x, z) in enumerate((("Purple", -.06, .02), ("Blue", .0, -.01), ("Mustard", .06, -.04), ("Red", -.02, .06), ("Mustard", .04, .04))):
        with H.at(x, 0, z, 30, solid=False):
            H.sepatu_sisir(m)


def rebah_sisir(H, l=.19):
    H.sisir(l)


ALL["perintilan-cukur-alat"] = sets(("Mesin cukur", -.32, .0, 14, lambda H: H.clipper()), ("Mesin rapi", -.20, -.07, 10, lambda H: H.clipper(slim=True)), ("Sepatu sisir", -.05, -.01, 0, pasang), ("Minyak mesin", .05, -.13, 0, lambda H: H.minyak_kecil()), ("Rak sisir", .20, -.10, -14, lambda H: H.rak_sisir()), ("Gunting satu", -.17, .11, 35, lambda H: H.gunting()), ("Gunting dua", -.06, .17, 35, lambda H: H.gunting()), ("Sisir", .07, .10, -34, lambda H: H.sisir()), ("Sisir ekor", .16, .06, -36, lambda H: H.sisir(.20, True)), ("Pisau cukur", .10, .21, 20, lambda H: H.silet()), ("Silet", .20, .17, 20, lambda H: H.mata_silet()))
ALL["perintilan-cukur-rawat"] = sets(("Kain cukur", -.42, -.08, 12, lambda H: H.kain_cukur(.56)), ("Kuas leher", -.16, -.06, 0, lambda H: H.kuas_leher()), ("Bedak", -.03, -.12, 0, lambda H: H.bedak()), ("Semprotan", .11, -.10, 14, lambda H: H.semprotan()), ("Minyak rambut", -.07, .06, 0, lambda H: H.botol("Orange2", "Brass", .13, .028, "TONIK", (120, 70, 30))), ("Losion", .03, .05, 0, lambda H: H.botol("Green", "Black", .16, .027, "SEGAR", (52, 104, 66))), ("Alkohol", .12, .08, 0, lambda H: H.botol("WaterBlue", "White", .12, .024, "BERSIH", (60, 96, 150))), ("Pomade", -.10, .19, 0, lambda H: H.pomade()), ("Kapas", .06, .19, 0, lambda H: H.kapas()), ("Sterilisator", .36, -.06, -14, lambda H: H.sterilisator()), ("Kertas leher", .20, .20, -14, lambda H: H.tisu_gulung()))


def poster(H):
    H.box("Oak", -.24, .24, 0, .022, -.10, .08); [H.rod("Oak", (x, 0, -.02), (x, .66, -.02), .010, 8) for x in (-.20, .20)]; H.box("Card", -.225, .225, .10, .66, -.012, 0)
    with H.at(-.21, .12, .001, solid=False):
        H.poster_potong()


def kipas_tiang(H):
    H.box("Oak", -.12, .12, 0, .022, -.12, .10); H.box("Oak", -.05, .05, 0, .80, -.05, -.02)
    with H.at(0, .60, -.02, solid=False):
        H.kipas_dinding()
    with H.at(-.0, .12, -.02, solid=False):
        H.stop_kontak()


def tong(H):
    H.ember("Grey", .15, .30, None); H.lathe("Hair", (0, .20, 0), [(0, .13), (.02, .08), (.026, 0)], 18); [H.lump("Hair", (H.r.uniform(-.08, .08), .215, H.r.uniform(-.08, .08)), .07, .014, H.r.uniform(0, 3), 0, .5, i, .3) for i in range(16)]


ALL["perintilan-cukur-ruang"] = sets(("Poster rambut", -.66, -.26, 14, poster), ("Kipas dan stop kontak", -.20, -.38, 0, kipas_tiang), ("Tong rambut", .10, -.16, 0, tong), ("Sapu", .36, -.24, 0, lambda H: H.sapu(1.05)), ("Pengki", .56, -.12, -14, lambda H: H.pengki(dirt=True)), ("Cermin tangan", .62, .24, 20, lambda H: H.cermin_tangan()), ("Bangku besi", .88, -.08, -12, lambda H: H.bangku_besi(face=0.)), ("Kotak uang", -.30, .12, 16, lambda H: H.kotak_uang()), ("Scan bayar", -.08, .10, 10, lambda H: H.bayar()), ("Buku catatan", .20, .24, 20, lambda H: H.buku(.14, .19)), reach=1.)


# --- 9: money changer --------------------------------------------------------------------------------------------------------------------------------
def tumpuk(H):
    for i, k in enumerate(("abu", "cokelat", "merah")):
        for j in (0, 1):
            with H.at((i - 1) * .165, 0, j * .078 - .04):
                H.uang(k, 5 + (j == 0), .155, .068, .016)


def kotak_kaca(H):
    H.P(-.20, .20, 0, .016, -.14, .14, mat="Pale")
    for i, k in enumerate(("abu", "cokelat", "hijau")):
        with H.at(-.12 + i * .115, .016, -.02 + i * .01, 90):
            H.uang(k, 4 - i % 2, .15, .066, .015)
    H.box("Clear", -.19, .19, .016, .21, -.13, .13); [H.rod("Steel", a, b, .0022, 4) for x in (-.19, .19) for a, b in (((x, .21, -.13), (x, .21, .13)), ((x, .016, .13), (x, .21, .13)), ((x, .016, -.13), (x, .21, -.13)))]; [H.rod("Steel", (-.19, .21, z), (.19, .21, z), .0022, 4) for z in (-.13, .13)]


def papan_contoh(H):
    def draw():
        im = image((190, 140, 88), noise(512, (40, .04), (2, .03), seed=4)).resize((560, 880))
        for i in range(8):
            for k in range(2):
                q = note(("biru", "abu", "merah", "hijau", "ungu", "merah", "cokelat", "merah")[i]).resize((112, 160 // 2)); im.paste(q, (40 + (i % 2) * 260 + k * 118, 90 + (i // 2) * 200)); ImageDraw.Draw(im).rectangle((34 + (i % 2) * 260, 82 + (i // 2) * 200, 276 + (i % 2) * 260, 182 + (i // 2) * 200), outline=(240, 244, 246), width=5)
        return im
    for s in (1, -1):
        with H.at(0, 0, s * .11, 0 if s > 0 else 180, pitch=-13, solid=False):
            H.box("Panel", -.15, .15, 0, .46, -.006, .0); s > 0 and H.pic("contoh uang", draw, (-.148, .003, .0012), R, .296, .454)
    [H.bent("Steel", [(x, .44, .02), (x, .475, .012), (x, .475, -.012), (x, .44, -.02)], .003, 5, step=.01) for x in (-.08, .08)]; H.block(-.15, .15, -.12, .12, .46)


def ikat(kind, n=1, w=.15):
    return lambda H: H.uang(kind, n, w, .066, .018)


def bak_uang(H):
    H.tub("Clear", 0, 0, 0, .18, .13, .075, .88, .0025)
    for i, k in enumerate(("biru", "merah", "hijau")):
        with H.at(-.045 + i * .045, .012, 0, 90, roll=0, pitch=0, solid=False):
            H.uang(k, 2, .10, .040, .016)


ALL["perintilan-tukar-uang"] = sets(("Tumpukan uang", -.42, .02, 24, tumpuk), ("Kotak kaca", -.06, -.20, 24, kotak_kaca), ("Papan contoh", .36, -.12, -18, papan_contoh), ("Ikat hijau", -.16, .22, 26, ikat("hijau", 2, .19)), ("Ikat ungu", .06, .08, 26, ikat("ungu", 2)), ("Ikat hijau kecil", .16, .14, 26, ikat("hijau", 1, .12)), ("Ikat cokelat", .04, .28, 26, ikat("cokelat", 1)), ("Kotak plastik", .34, .24, -14, bak_uang))


def rol(H):
    for i in range(9):
        with H.at((i % 3 - 1) * .032, 0, (i // 3 - 1) * .032):
            H.koin_gulung("Brass" if i < 5 else "Steel", l=.075 + .03 * (i // 3 == 0))


ALL["perintilan-uang-koin"] = sets(("Gulungan koin", -.42, .0, 10, rol), ("Koin gulung rebah", -.34, .16, 26, lambda H: H.koin_gulung(lying=True)), ("Toples koin perak", -.26, -.14, 0, lambda H: H.toples("Coin", .045, .13)), ("Toples koin merah", -.15, -.20, 0, lambda H: H.toples("Coin", .050, .15, "Red")), ("Baki koin", -.17, .04, 20, lambda H: H.baki_koin()), ("Mesin hitung uang", .08, -.18, 14, lambda H: H.mesin_hitung()), ("Kotak uang", .40, -.08, -14, lambda H: H.kotak_uang(.28, .20, .10, 104)), ("Kalkulator", .02, .10, 20, lambda H: H.kalkulator()), ("Kaleng koin", .20, .10, 0, lambda H: (H.cup("Tin", 0, 0, 0, .045, .045, .05, .003, 24), [H.turned("Brass", (H.r.uniform(-.026, .026), .012 + i * .0012, H.r.uniform(-.026, .026)), (H.r.uniform(-.2, .2), 1, H.r.uniform(-.2, .2)), [(0, 0), (0, .0125), (.0018, .0125), (.0018, 0)], 12) for i in range(22)])), ("Tas pinggang", -.20, .24, 14, lambda H: H.tas_pinggang()), ("Bantalan cap", .08, .25, 0, lambda H: (H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .034), (.014, .034), (.016, .030), (.014, 0)], 22), H.lathe("LightGrey", (.055, 0, -.035), [(0, 0), (0, .032), (.010, .032), (.012, 0)], 22))), ("Buku catatan", .30, .22, 24, lambda H: H.buku(.13, .16)))


def spanduk_tiang(H):
    [(H.rod("Oak", (x, 0, 0), (x, 1.75, 0), .018, 8), H.box("Oak", x - .14, x + .14, 0, .03, -.14, .14)) for x in (-.62, .62)]
    with H.at(0, 1.72, .02, solid=False):
        H.spanduk("tukar uang", ["JASA", "TUKAR UANG"], 1.16, .52)
    [H.rod("Rope", (s * .58, 1.72 - y, .02), (s * .62, 1.74 - y, .0), .003, 4) for s in (-1, 1) for y in (0, .50)]


def meja_uang(H):
    H.meja_lipat(.60, .50, .62, "Top", True)
    with H.at(.02, .62, 0, solid=False):
        H.karung_uang()


ALL["perintilan-uang-lapak"] = sets(("Papan tukar uang", -1.05, .22, 16, lambda H: H.aframe("tukar uang baru", (("TUKAR", .20), ("UANG", .20), ("BARU", .20), ("Pecahan siap", .10)), .48, .86)), ("Papan biaya", -.56, -.14, 16, lambda H: H.aframe("biaya", (("BIAYA", .20), ("100.000|5.000", .082), ("200.000|10.000", .082), ("500.000|25.000", .082), ("1.000.000|50.000", .082)), .44, .84, True)), ("Payung", .02, -.30, 0, lambda H: H.payung_lapak()), ("Meja lipat", .52, .02, -10, meja_uang), ("Spanduk", .95, -.70, -14, spanduk_tiang), ("Megafon", -.42, .56, -14, lambda H: H.megafon()), ("Radio", -.04, .54, 12, lambda H: H.radio(.20, .13, .06)), ("Kursi plastik", 1.05, .40, 10, lambda H: H.bakso("Blue", 1, 0.)), ("Botol air", 1.32, .20, 0, lambda H: H.botol_air(1.2)), reach=1.1)


# --- 10: along the road ------------------------------------------------------------------------------------------------------------------------------------
ALL["perintilan-rambu"] = sets(("Pembatas oranye", -1.15, .20, 20, lambda H: H.pembatas_plastik()), ("Rambu nama jalan", -.30, -.70, 12, lambda H: H.rambu_jalan()), ("Pembatas beton", .20, .35, 20, lambda H: H.pembatas_beton()), ("Cermin tikungan", 1.05, -.45, -8, lambda H: H.cermin_cembung()), ("Kerucut polos", -.55, 1.05, 0, lambda H: H.kerucut(.66, 0)), ("Kerucut satu garis", 1.10, .95, 0, lambda H: H.kerucut(.68, 2)), ("Kerucut dua garis", 1.55, .30, 0, lambda H: H.kerucut(.68, 1)), reach=1.2)


def tepi_jalan(H):
    """A piece of pavement with a striped kerb, a drain and the road in front."""
    H.box("Pave", -1.5, 1.5, 0, .16, -.80, .50, 1.4); H.box("Asphalt", -1.5, 1.5, -.02, .012, .50, 1.35, 1.2); H.floor(-1.5, 1.5, -.80, .50, .16)
    for i in range(6):
        if i != 3:
            H.box("Kuning" if i % 2 else "Hitam", -1.5 + i * .5, -1.0 + i * .5, 0, .17, .50, .64)
    H.box("Concrete", 0, .5, .11, .17, .50, .64); H.box("Black", .02, .48, .012, .11, .52, .60); H.box("CastIron", .0, .5, .010, .016, .66, 1.02); [H.box("Iron", x, x + .018, .014, .030, .68, 1.0) for x in np.arange(.03, .47, .045)]; [H.box("Iron", .0, .5, .014, .030, z, z + .022) for z in (.66, 1.0)]
    with H.at(-.85, .006, 1.0, solid=False):
        H.lubang_got(.27)


def tiang(H):
    """A power pole with two arms, wires, a bundle of cable and a meter box."""
    h = 6.0; H.lathe("Concrete", (0, .16, 0), [(0, .13), (h, .085), (h + .01, 0)], 18)
    for y, w in ((5.75, .80), (5.35, .95)):
        H.box("Tin", -w, w, y, y + .09, .085, .150); [H.beam("Tin", (s * w * .7, y, .118), (s * .06, y - .42, .10), .03, .03) for s in (-1, 1)]
        for x in (-w * .92, -w * .5, w * .5, w * .92):
            H.lathe("Brown", (x, y + .09, .118), [(0, .018), (.03, .020), (.04, .045), (.06, .042), (.07, .030), (.08, .042), (.10, .036), (.125, .014), (.13, 0)], 14); [H.bent("Black", [(x, y + .165, .118), (x + s * .02, y + .10 - .10 * abs(1), .118 + s * .9), (x + s * .04, y + .02, .118 + s * 1.7)], .009, 5, step=.2) for s in (-1, 1)]
    with H.at(.02, 4.75, .15, 0, pitch=80, solid=False):
        H.coil("Black", 0, 0, 0, .20, .011, 6, .05)
    H.lathe("Dark", (.0, 4.05, .24), [(0, 0), (0, .10), (.30, .10), (.34, .05), (.35, 0)], 18); H.box("Tin", -.02, .02, 4.10, 4.35, .08, .18); H.box("LightGrey", -.17, .17, 1.75, 2.35, .115, .30); H.box("Tin", -.19, .19, 2.35, 2.38, .10, .33); H.box("Dark", -.13, .13, 2.08, 2.26, .30, .304); H.box("Yellow", -.05, .05, 1.88, 1.98, .30, .304); H.rod("Pipe", (.10, 2.38, .16), (.10, 4.0, .13), .016, 8); H.bent("Black", [(.10, 4.0, .13), (.14, 4.3, .20), (.05, 4.7, .15), (-.10, 5.2, .10)], .010, 5, step=.1); H.block(-.13, .13, -.13, .13, h)


ALL["perintilan-tiang"] = sets(("Tepi jalan", 0, 0, 0, tepi_jalan), ("Tiang listrik", -.62, -.20, 0, tiang), ("Lampu jalan", .85, .05, 0, lambda H: H.lampu_jalan(), .16), stand=(0, 0, 2.6), reach=1.)


def pelataran(H):
    H.box("Slab", -1.6, 1.6, 0, .10, -1.05, 1.05, 1.6); H.floor(-1.6, 1.6, -1.05, 1.05, .10)


def tambal(H):
    H.kompresor(.72)
    H.box("Panel", -.03, .0, .40, .95, -.155, -.135)
    with H.at(-.02, .86, -.13, solid=False):
        H.papan_kayu("tambal ban", ("TAMBAL", "BAN"), .52, .36, two=True)


ALL["perintilan-trotoar"] = sets(("Lantai", 0, 0, 0, pelataran), ("Tempat sampah hijau", -1.18, -.35, 14, lambda H: H.bak_sampah("Green"), .10), ("Tempat sampah kuning", -.60, -.60, 14, lambda H: H.bak_sampah("Yellow"), .10), ("Kompresor tambal ban", .14, -.45, 10, tambal, .10), ("Rak bensin", .98, -.70, -8, lambda H: H.rak_bensin(.72, 2, ("Fuel1", "Fuel3")), .10), ("Ban bekas", -.45, .42, 0, lambda H: H.ban(.29, .11), .10), ("Pagar", .55, .66, -30, lambda H: H.pagar_kuning(), .10), ("Tanaman kecil", 1.14, .10, 0, lambda H: H.palm(0, 0, 0, .45, 10, "Clay", .15), .10), ("Tanaman besar", 1.36, -.22, 0, lambda H: H.palm(0, 0, 0, .75, 13, "White", .18, 3), .10), stand=(0, 0, 2.1), reach=1.)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
