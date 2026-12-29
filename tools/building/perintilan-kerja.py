"""Office, burglar, car and bicycle things as sets. python3 perintilan-kerja.py out-folder [name...]"""
import sys
from alat_kerja import *

sets = import_module("perintilan").sets
ALL = {}


def dinding(H, draw, h=1.5, w=.10):
    """A post to hang a wall thing on."""
    H.box("Oak", -.14, .14, 0, .025, -.12, .10); H.P(-w / 2, w / 2, .02, h, -.03, 0, "y", "Oak")
    with H.at(0, h - .14, 0, solid=False):
        draw(H)


def dinding_kantor(H):
    """A piece of wall with frames, an emblem of our own and a clock."""
    H.box("Plaster", -.85, .85, 0, 2.05, -.06, 0); H.box("Oak", -.85, .85, 0, .10, 0, .012); H.block(-.85, .85, -.06, 0, 2.05)
    for x, k in ((-.42, 0), (.18, 1)):
        with H.at(x, 1.58, 0, solid=False):
            foto(H, k)
    with H.at(-.12, 1.74, .004, pitch=90, solid=False, s=2.6):
        H.lencana(0)
    with H.at(.60, 1.62, 0, solid=False):
        H.jam(.13)


def foto(H, k, w=.26, h=.34):
    def draw():
        im = Image.new("RGB", (260, 340), ((150, 46, 44), (52, 84, 140))[k]); d = ImageDraw.Draw(im); d.pieslice((30, 210, 230, 480), 180, 360, (34, 36, 46)); d.polygon([(112, 214), (148, 214), (130, 290)], (240, 240, 240)); d.polygon([(124, 224), (136, 224), (130, 286)], ((180, 44, 44), (54, 80, 150))[k]); d.ellipse((88, 88, 172, 206), (204, 164, 132)); d.pieslice((84, 72, 176, 190), 180, 360, (34, 30, 30)); return im
    H.pic(f"foto {k}", draw, (-w / 2, -h / 2, .012), R, w, h); [H.P(*q, 0, .024, j, "KayuCap", .004) for q, j in (((-w / 2 - .03, -w / 2, -h / 2 - .03, h / 2 + .03), "y"), ((w / 2, w / 2 + .03, -h / 2 - .03, h / 2 + .03), "y"), ((-w / 2, w / 2, h / 2, h / 2 + .03), "x"), ((-w / 2, w / 2, -h / 2 - .03, -h / 2), "x"))]


def meja_isi(H):
    H.meja_kantor()
    for x, z, a, f in ((.02, -.12, 0, lambda H: H.komputer()), (.46, -.14, -14, lambda H: H.telepon()), (-.52, -.20, 10, lambda H: H.bendera_meja()), (-.46, .14, 8, lambda H: H.surat(4)), (.58, .16, -6, lambda H: H.map_cokelat(2))):
        with H.at(x, .74, z, a, solid=False):
            f(H)


def arsip_pendek(H):
    H.lemari_arsip(2, .80)
    with H.at(-.10, .69, -.04, solid=False):
        H.ordner(8)


def tempat_sampah(H):
    H.tub("KotakAbu", 0, 0, 0, .28, .22, .38, .82, .006); H.soft("KotakAbu", (0, .40, 0), (.30, .06, .24), .02); H.box("Dark", -.10, .10, .395, .43, .118, .122); H.block(-.15, .15, -.12, .12, .43)


ALL["perabot-kantor"] = sets(("Meja kerja", -.95, -.05, 24, meja_isi), ("Kursi kantor", -.35, .70, 200, lambda H: H.kursi_kantor()), ("Rak stempel", .18, -.45, 12, lambda H: H.rak_stempel()), ("Lemari arsip", .82, -.60, 8, lambda H: H.lemari_arsip()), ("Lemari map", 1.42, -.40, -4, arsip_pendek), ("Galon air", 1.10, .25, -14, lambda H: H.dispenser_air()), ("Tempat sampah", 1.55, .42, -14, tempat_sampah), ("Dinding foto dan jam", .15, -1.10, 6, dinding_kantor), stand=(0, 0, 2.4), reach=1.2)
ALL["perintilan-kantor"] = sets(("Kartu pegawai pria", -.52, .06, 30, lambda H: H.tanda_pengenal(0)), ("Kartu pegawai wanita", -.40, .16, 40, lambda H: H.tanda_pengenal(1, "Kuning2")), ("Lencana sayap", -.16, -.24, 0, lambda H: H.lencana(0)), ("Lencana padi", -.05, -.24, 0, lambda H: H.lencana(1)), ("Papan nama", -.10, -.17, 0, lambda H: H.lencana(2)), ("Stempel", .10, -.20, 0, lambda H: H.stempel(tinta=True)), ("Bak tinta", .26, -.18, 0, lambda H: H.bak_tinta()), ("Tumpukan surat", -.04, .04, 24, lambda H: H.surat(6)), ("Map cokelat", .50, -.04, -20, lambda H: H.map_cokelat(2)), ("Sepatu pantofel", -.44, .40, 36, lambda H: H.sepatu("Black", "Black")), ("Tas kerja", -.12, .36, 14, lambda H: H.tas_kerja()), ("Mesin absen", .20, .24, -8, lambda H: H.mesin_absen()), ("Kotak kue", .46, .28, -14, lambda H: H.kotak_kue()), ("Air gelas", .62, .16, 0, lambda H: H.air_gelas()), ("Teh", .66, .34, -30, lambda H: H.teh_cangkir()))
ALL["alat-maling"] = sets(("Linggis", -.40, -.22, 24, lambda H: H.linggis()), ("Pencongkel kunci", -.10, -.02, 24, lambda H: H.set_pencongkel()), ("Gunting beton", .34, -.24, -28, lambda H: H.gunting_beton()), ("Senter", -.46, .12, 24, lambda H: H.senter()), ("Senter kepala", .22, .04, 20, lambda H: H.senter_kepala()), ("Obeng", -.22, .22, 60, lambda H: H.obeng()), ("Kunci inggris", -.12, .24, 60, lambda H: H.kunci_inggris()), ("Tang", .02, .27, 60, lambda H: H.tang(.15, "MerahAlat")), ("Pemotong kaca", .18, .26, 50, lambda H: H.pemotong_kaca()), ("Karung jarahan", .58, -.10, 0, lambda H: H.karung_jarahan()), ("Tas perlengkapan", .60, .22, 24, lambda H: H.tas_duffel(.44, .12, "KainTua", False)))
ALL["keamanan-rumah"] = sets(("Brankas", -.62, -.12, 14, lambda H: H.brankas()), ("Kamera pengawas", -.14, -.42, 10, lambda H: dinding(H, lambda H: H.cctv())), ("Lampu sensor", .24, -.42, 4, lambda H: dinding(H, lambda H: H.lampu_sensor())), ("Lonceng alarm", .60, -.40, -6, lambda H: dinding(H, lambda H: H.lonceng_alarm())), ("Tombol alarm", .92, -.34, -12, lambda H: dinding(H, lambda H: H.tombol_alarm(), 1.2)), ("Rantai", .06, .14, 0, lambda H: H.rantai()), ("Gembok", .06, .25, 0, lambda H: H.gembok(1.5)), ("Kunci", .16, .22, 60, lambda H: H.kunci()), ("Kotak perhiasan", -.18, .34, 14, lambda H: H.kotak_perhiasan()), ("Jam meja", .42, .10, -12, lambda H: H.jam_meja()), ("Uang mainan", .42, .34, -20, lambda H: H.uang(n=4)))
ALL["aksesoris-mobil"] = sets(("Plat hitam", -.66, -.12, 24, lambda H: H.plat()), ("Plat putih", -.62, .16, 24, lambda H: H.plat(True, "B 0034 MJ")), ("Talang air", -.10, .02, 24, lambda H: talang3(H)), ("Boks atap", .30, -.55, 12, lambda H: H.boks_atap()), ("Tirai kaca", 1.00, .02, -20, lambda H: H.tirai_kaca()), ("Tongkat kartu tol", -.24, .34, 10, lambda H: H.tongkat_tol()), ("Dudukan HP", -.04, .36, 0, lambda H: H.dudukan_hp()), ("Tisu", .16, .24, -10, lambda H: H.tisu()), ("Tempat sampah mini", .36, .18, 0, lambda H: sampah_mini(H)), ("Pewangi", .0, .60, -10, lambda H: H.pewangi()), ("Kunci setir", .46, .48, 20, lambda H: H.kunci_setir()), stand=(.2, 0, 1.6), reach=.8)
ALL["alat-mobil"] = sets(("Ban serep", -.86, -.18, 26, lambda H: H.roda_mobil()), ("Dongkrak buaya", -.24, -.26, 20, lambda H: H.dongkrak_buaya()), ("Dongkrak botol", .10, -.12, 0, lambda H: H.dongkrak_botol()), ("Segitiga pengaman", .36, -.36, -6, lambda H: H.segitiga()), ("Kabel jumper", -.52, .38, 10, lambda H: H.kabel_jumper()), ("Aki", -.10, .26, 14, lambda H: H.aki(False)), ("Kunci palang", .24, .16, 0, lambda H: H.kunci_palang()), ("Pemadam api", .58, .02, 0, lambda H: H.apar()), ("Tas alat", .84, -.16, -10, lambda H: H.tas_alat()), ("Jeriken bensin", 1.16, -.02, -20, lambda H: H.jeriken_besi()), ("Kotak obat", .80, .24, -14, lambda H: H.kotak_p3k(.24, .13, .15)), ("Kunci setir", .26, .52, 24, lambda H: H.kunci_setir()), ("Kamera dasbor", 1.08, .36, -10, lambda H: H.kamera_dasbor()), stand=(.1, 0, 1.6), reach=.8)


def talang3(H):
    for i in range(3):
        with H.at(0, 0, -.12 + i * .10, solid=False):
            H.talang(.70 - .06 * i)


def sampah_mini(H):
    H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .042), (.13, .055), (.14, .057), (.15, .052), (.155, .030), (.158, 0)], 24); H.box("Black", -.03, .03, .152, .160, -.008, .008)


ALL["perintilan-sepeda"] = sets(("Helm hitam", -.78, .02, 24, lambda H: H.helm_sepeda()), ("Helm putih", -.52, -.14, 24, lambda H: H.helm_sepeda("PutihE")), ("Pompa lantai", -.30, -.28, 0, lambda H: H.pompa(.60, False)), ("Pompa kecil", -.28, .14, 40, lambda H: H.pompa_tangan(.20)), ("Roda sepeda", .06, -.30, 14, lambda H: roda_berdiri(H)), ("Boncengan", .50, -.38, 10, lambda H: rak_belakang(H)), ("Keranjang", .34, .06, 14, lambda H: H.keranjang_sepeda()), ("Kursi anak", .84, -.16, -16, lambda H: H.kursi_anak()), ("Standar servis", 1.24, -.10, 16, lambda H: H.standar_servis()), ("Gembok kabel", -.56, .36, 0, lambda H: H.gembok_kabel()), ("Kunci lipat", -.24, .38, 24, lambda H: H.kunci_lipat()), ("Kunci pas", -.04, .42, 30, lambda H: H.kunci_inggris(.16)), ("Lampu depan", .16, .40, 24, lambda H: H.lampu_sepeda()), ("Lampu belakang", .28, .42, 14, lambda H: H.lampu_sepeda(merah=True)), ("Botol minum", .46, .34, 0, lambda H: H.botol_minum()), ("Bel", .60, .40, 0, lambda H: H.bel_sepeda()), stand=(.2, 0, 1.6), reach=.8)


def roda_berdiri(H):
    H.roda_sepeda(); H.block(-.33, .33, -.05, .05, .66)


def rak_belakang(H):
    with H.at(0, .34, 0, solid=False):
        H.boncengan()
    for s in (-1, 1):
        H.rod("KarbonAbu", (.10, .34, s * .065), (.02, .0, s * .08), .005, 7); H.rod("KarbonAbu", (-.10, .34, s * .065), (.02, .0, s * .08), .005, 7)
    H.soft("MerahM", (.185, .335, 0), (.012, .035, .08), .004)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
