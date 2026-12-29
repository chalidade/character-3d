"""Football and fishing things as sets. python3 perintilan-olahraga.py out-folder [name...]"""
import sys
from olahraga import *

sets = import_module("perintilan").sets
ALL = {}
ALL["gawang-bola"] = sets(("Gawang besi", -1.6, -1.8, 0, lambda H: H.gawang()), ("Gawang bambu", 1.9, .2, 0, lambda H: H.gawang_bambu()), ("Gawang kecil", -1.7, .9, 0, lambda H: H.gawang(1.7, 1.15, .75, .28, .032, net="JaringBiru", cell=.09, pegs=False)), ("Gawang lipat", 0, 1.7, 0, lambda H: H.gawang_lipat()), stand=(0, 0, 3.6), reach=1.2)
ALL["perintilan-bola"] = sets(("Bola hitam putih", -.62, .06, 20, lambda H: H.bola()), ("Bola usang", -.40, -.18, 60, lambda H: H.bola("usang")), ("Bola tanah", -.30, .24, 110, lambda H: H.bola("tanah")), ("Bola warna", -.10, -.02, 0, lambda H: H.bola("warna")), ("Bola merah", -.02, .30, 0, lambda H: H.bola("merah", .095)), ("Bola kecil", -.62, .36, 40, lambda H: H.bola("hitam", .085)), ("Jaring bola", .16, -.42, 0, lambda H: H.tas_bola()), ("Pompa berdiri", .50, -.08, 0, lambda H: H.pompa()), ("Pompa tangan", .36, .34, 24, lambda H: H.pompa_tangan()))
ALL["perintilan-latihan-bola"] = sets(("Kerucut", -.60, -.22, 0, lambda H: tumpuk_kerucut(H)), ("Kerucut kecil", -.22, -.20, 0, lambda H: H.kerucut(.34, 0)), ("Cakram", -.02, -.02, 0, lambda H: H.cakram_latihan(6, "campur")), ("Tangga latihan", .10, .40, 24, lambda H: H.tangga_latihan()), ("Rompi", .42, -.18, -18, lambda H: H.rompi()), ("Stopwatch", -.34, .12, 20, lambda H: arloji(H)), ("Bendera sudut", .80, -.40, 0, lambda H: H.bendera_sudut(1.2, True)))
ALL["perintilan-pinggir-lapangan"] = sets(("Bangku pemain", -.42, -.36, 12, lambda H: H.bangku_pemain()), ("Krat air", .66, -.34, -10, lambda H: H.krat_air()), ("Papan skor", -.02, .18, -8, lambda H: H.papan_skor()), ("Rompi", .36, .06, 20, lambda H: H.rompi()), ("Minuman", .76, .14, 0, lambda H: H.botol_olahraga()), ("Kotak obat", 1.10, -.02, -20, lambda H: H.kotak_p3k()), ("Papan catat", -.52, .42, 24, lambda H: H.papan_catat()), ("Peluit", -.34, .50, 0, lambda H: H.peluit()), ("Kartu wasit", -.02, .56, 0, lambda H: H.kartu_wasit()), ("Tas olahraga", .50, .52, 14, lambda H: H.tas_duffel()), ("Megafon", 1.08, .46, -30, lambda H: H.megafon()), reach=.8)
ALL["perintilan-alat-gawang"] = sets(("Bendera sudut", -.72, -.20, 0, lambda H: H.bendera_sudut(1.3, True)), ("Gerobak garis", .10, -.26, 30, lambda H: H.gerobak_garis()), ("Kartu wasit", -.40, .10, 0, lambda H: H.kartu_wasit()), ("Peluit", -.52, .34, 30, lambda H: H.peluit(False)), ("Gulungan tali", -.32, .38, 0, lambda H: H.gulung_tali()), ("Jarum jaring", -.12, .56, 20, lambda H: H.jarum_jaring()), ("Bal jaring", .14, .36, 14, lambda H: H.bal_jaring()), ("Pasak", .56, .02, 0, lambda H: H.pasak()), ("Sarung tangan kiper", .82, .26, -14, lambda H: sarung(H)), ("Kotak tambal", .52, .50, -12, lambda H: tambal(H)))


def tumpuk_kerucut(H):
    for i in range(5):
        with H.at(0, i * .045, 0, i * 7, solid=False):
            H.kerucut(.42, 0)


def arloji(H):
    H.turned("Dark", (0, 0, 0), UP, [(0, 0), (0, .032), (.004, .035), (.012, .035), (.016, .030), (.016, 0)], 24); H.disc("BiruM", 0, .016, 0, .024, .001); H.disc("White", 0, .017, 0, .018, .001); H.beam("Dark", (0, .0185, 0), (.008, .0185, -.010), .002, .0006, UP); H.rod("Chrome", (0, .008, -.034), (0, .008, -.043), .005, 8); H.bent("Black", [(0, .006, -.04), (.05, .003, -.07), (.09, .003, -.01), (.05, .003, .05), (.01, .003, .036)], .003, 5, step=.02)


def sarung(H):
    H.kardus(.30, .18, .12)
    for i, (x, m) in enumerate(((-.068, "Cream2"), (.068, "Yellow2"))):
        with H.at(x, .118, 0, (12, -12)[i], solid=False, pitch=-8, roll=(6, -6)[i]):
            H.sarung_kiper(m, 1., (-1, 1)[i])


def tambal(H):
    H.tub("Clear", 0, 0, 0, .20, .13, .035, .96, .003); H.box("KotakAbu", -.095, .095, .001, .004, -.060, .060); [H.box("KotakAbu", x - .001, x + .001, .003, .03, -.06, .06) for x in (-.03, .03)]
    for i in range(3):
        with H.at(-.065, .006, -.035 + i * .03, 10, solid=False):
            H.rod("Steel", (-.022, .003, 0), (.022, .003, 0), .0016, 5)
    [H.disc(m, x, .005 + .003 * i, z, .016, .003, 14) for i, (m, x, z) in enumerate((("Red", 0, .02), ("Black", .005, -.02), ("Red", -.004, -.015)))]; H.lathe("Yellow", (.062, .004, 0), [(0, 0), (0, .012), (.02, .012), (.024, .006), (.026, 0)], 12)


def baring(draw, y=.018, roll=3):
    """A rod resting on the ground: its butt and its tip touch."""
    def f(H):
        with H.at(0, y, 0, pitch=90, solid=False):
            draw(H)
    return f


ALL["joran-pancing"] = sets(*[(n, -.95 + .05 * i, -.44 + i * .22, 14, baring(lambda H, a=a: H.joran(*a), .05 if a[2] else .018)) for i, (n, a) in enumerate((("Joran gabus", ("gabus", 2.0, "pancing")), ("Joran casting", ("gabus", 1.8, "ril")), ("Joran tegek bambu", ("tegek", 2.0, None)), ("Joran karbon", ("hitam", 1.7, "pancing")), ("Joran laut", ("laut", 2.0, "laut"))))], reach=.9)
ALL["dudukan-joran"] = sets(("Rak joran", -1.10, -.25, 20, lambda H: H.rak_joran()), ("Joran tancap", -.30, -.10, 0, lambda H: H.joran_tancap()), ("Kaki tiga", .62, -.10, 10, lambda H: kaki_tiga(H)), ("Sandaran bambu", 1.30, -.30, -10, lambda H: H.sandaran_bambu()), ("Tas joran", .55, .62, 14, lambda H: H.tas_joran()), ("Jepitan joran", 1.32, .36, 30, lambda H: H.jepit_joran()), stand=(0, 0, 2.2), reach=1.)
ALL["perintilan-pancing"] = sets(("Kotak pancing", -.40, -.12, 14, lambda H: H.kotak_pancing()), ("Serok ikan", .10, -.52, 6, lambda H: H.serok_ikan()), ("Kepis", .22, .04, -10, lambda H: H.kepis()), ("Bangku lipat", .74, .02, -18, lambda H: H.bangku_pancing()), ("Senar hijau", -.62, .22, 0, lambda H: H.kelos()), ("Senar biru", -.48, .34, 0, lambda H: H.kelos("SenarBiru", .040, .05)), ("Ember umpan", .62, -.62, 0, lambda H: H.ember("Cream", .11, .19)), ("Pisau lipat", -.28, .30, 40, lambda H: H.cutter()), ("Tang", -.06, .40, 50, lambda H: H.tang()), ("Timbangan saku", .22, .42, 60, lambda H: H.timbang_saku()), ("Mata kail", -.14, .22, 0, lambda H: H.mata_kail()), ("Umpan", .06, .26, 10, lambda H: umpan3(H)))


def umpan3(H):
    for i in range(5):
        with H.at((i % 3) * .07 - .07, 0, (i // 3) * .05, 30 + i * 20, solid=False):
            H.umpan(i, 1.1)


def kaki_tiga(H):
    H.tripod()
    for s in (-1, 1):
        r = 52; d = np.array([np.cos(np.radians(r)), np.sin(np.radians(r))]); L0 = .82 / d[1]
        with H.at(s * .13, .825 - d[1] * .85, d[0] * .85, 90, roll=r, solid=False):
            H.joran("hitam", 1.8, "pancing")


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
