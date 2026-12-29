"""What is in an Indonesian house, as sets: furniture, television, electric things, small things of the living room, kitchen and bathroom.
python3 perintilan-rumah.py out-folder [name...]"""
import sys
from importlib import import_module
from barang_rumah import *

sets = import_module("perintilan").sets
ALL = {}

ALL["perabot-ruang-tamu"] = sets(("Sofa jati", -1.05, -.95, 20, lambda H: H.sofa_jati(3)), ("Kursi jati", .65, -1.05, -14, lambda H: H.sofa_jati(1)), ("Meja tamu", -.75, .12, 20, lambda H: tamu(H)), ("Lemari hias", 1.75, -1.0, -20, lambda H: H.lemari_hias()), ("Meja makan", .95, .78, 20, lambda H: H.meja_makan()),
    *((f"Kursi makan {i + 1}", x, z, a, lambda H: H.kursi_makan()) for i, (x, z, a) in enumerate(((.62, 1.36, 200), (1.12, 1.22, 200), (.78, .24, 20), (1.34, .10 + .0, 20)))), reach=1.)


def tamu(H):
    H.meja_tamu()
    for x, a in ((-.18, 20), (.16, -30)):
        with H.at(x, .418, 0, a, solid=False):
            H.toples("Cracker", .05, .13)


ALL["perabot-kamar"] = sets(("Ranjang", -1.0, .10, 14, lambda H: H.ranjang()), ("Lemari pakaian", .40, -1.0, 0, lambda H: H.lemari()), ("Laci plastik", 1.25, -1.0, -8, lambda H: H.laci_plastik()), ("Meja rias", 1.05, .45, 16, lambda H: H.meja_rias()), reach=1.)
ALL["perabot-dapur"] = sets(("Lemari makan", -1.35, -.45, 12, lambda H: H.lemari_makan()), ("Rak kompor", -.40, -.50, 6, lambda H: H.rak_kompor()), ("Bufet televisi", -.35, .65, 10, lambda H: H.bufet(1.2, .42, .52, "Jati", "jati")), ("Rak sepatu", .55, -.45, -8, lambda H: H.rak_sepatu()), ("Kursi goyang", 1.15, .30, -30, lambda H: H.kursi_goyang()), reach=1.)

# --- television -----------------------------------------------------------------------------------------------------------------------
def dinding_tv(H, draw, h=1.0, w=.16):
    """A post that carries something meant for a wall."""
    H.box("Oak", -w, w, 0, .03, -.16, .10); H.box("Oak", -.045, .045, 0, h + .10, -.055, -.012)
    with H.at(0, h, -.012, solid=False):
        draw(H)


ALL["televisi"] = sets(("Televisi kayu", -.85, .10, 22, lambda H: H.tv_kayu()), ("Televisi tabung", .0, -.40, -6, lambda H: H.tv_tabung()), ("Televisi datar", -.10, .62, 16, lambda H: H.tv_led()), ("Televisi dinding", .98, -.25, -22, lambda H: dinding_tv(H, lambda H: H.tv_led(.85, False), .75)))
ALL["meja-televisi"] = sets(("Bufet ukir", -.75, -.35, 18, lambda H: H.bufet(1.5, .46, .80, "Jati", "ukir")), ("Rak kaca", .05, .55, 20, lambda H: H.rak_tv()), ("Bufet modern", .85, .10, -16, lambda H: H.bufet(1.35, .40, .52)), ("Braket dinding", .75, -.75, -10, lambda H: dinding_tv(H, lambda H: H.braket(), .85)))
ALL["perintilan-televisi"] = sets(("Antena meja", -.62, -.10, 10, lambda H: H.antena_meja()), ("Antena atap", -.12, -.42, 25, lambda H: H.antena_atap()), ("Dekoder", .02, .04, 22, lambda H: H.set_top_box()), ("Remot dekoder", .24, -.02, 30, lambda H: H.remot()), ("Remot berplastik", -.22, .26, 60, lambda H: H.remot(.19, .05, "LightGrey", True, True)), ("Pemutar VCD", .52, -.22, -14, lambda H: H.pemutar_vcd()), ("Taplak renda", .24, .30, 24, lambda H: H.taplak_renda()))

# --- electric things ------------------------------------------------------------------------------------------------------------------
ALL["elektronik-ruang-tamu"] = sets(("Televisi kayu", -.80, .05, 20, lambda H: H.tv_kayu()), ("Kipas berdiri", -.28, -.35, 14, lambda H: H.kipas_diri()), ("Kipas dinding", .12, -.62, 6, lambda H: dinding_tv(H, lambda H: H.kipas_dinding(), 1.05)), ("Pendingin ruangan", .92, -.55, -16, lambda H: dinding_tv(H, lambda H: H.ac(), 1.05)), ("Remot", 1.10, .10, 20, lambda H: H.remot(.15, .05, "White")), ("Radio kaset", .34, .0, -14, lambda H: H.tape()), ("Televisi datar", -.30, .62, 18, lambda H: H.tv_led(.72)), ("Dekoder", .62, .36, 14, lambda H: H.set_top_box(.26, .18, .05)))
ALL["elektronik-dapur"] = sets(("Kulkas satu pintu", -.75, .0, 18, lambda H: H.kulkas()), ("Kulkas dua pintu", -.12, -.35, 14, lambda H: H.kulkas(.62, .62, 1.55, 2, False)), ("Dispenser air", .48, -.22, 0, lambda H: H.dispenser_air()), ("Penanak nasi", .06, .42, 10, lambda H: H.rice_cooker()), ("Blender", .50, .32, 0, lambda H: H.blender()), ("Pemanggang roti", .84, .28, -14, lambda H: H.panggang_roti()), reach=.8)
ALL["elektronik-cuci"] = sets(("Mesin cuci", -.42, -.16, 14, lambda H: H.mesin_cuci()), ("Setrika", .20, .34, 26, lambda H: H.setrika()), ("Pengering rambut", .44, .02, -20, lambda H: H.pengering_rambut()), ("Lampu darurat", .70, -.12, -10, lambda H: H.lampu_darurat()), ("Colokan", .84, .30, -8, lambda H: H.colokan_baris()))

# --- small things ------------------------------------------------------------------------------------------------------------------------
def gantung(H, draw, h=.5):
    """A thin stand for something that hangs from a nail."""
    H.box("Oak", -.10, .10, 0, .022, -.10, .06); H.box("Oak", -.016, .016, 0, h + .02, -.030, -.008)
    with H.at(0, h, -.006, solid=False):
        draw(H)


ALL["perintilan-rumah-tamu"] = sets(("Obat nyamuk bakar", -.52, .20, 0, lambda H: H.obat_nyamuk()), ("Pemukul kasur", -.46, -.16, 0, lambda H: H.pemukul_kasur()), ("Galon dan pompa", -.14, -.24, 0, lambda H: H.pompa_galon()), ("Kaleng biskuit", -.24, .10, 24, lambda H: H.kaleng_biskuit()), ("Toples biskuit merah", .02, .10, 0, lambda H: H.toples("Bread", .06, .17, "Red")), ("Toples biskuit biru", .16, .16, 0, lambda H: H.toples("Bread", .052, .13, "Blue")), ("Kalender", .16, -.28, 10, lambda H: gantung(H, lambda H: H.kalender())), ("Jam dinding", .52, -.26, -14, lambda H: gantung(H, lambda H: H.jam(), .42)), ("Kursi plastik", .46, .12, -20, lambda H: H.bakso()), ("Tisu", .06, .38, 30, lambda H: H.tisu_kayu()), ("Obat nyamuk elektrik", -.30, .34, 20, lambda H: H.anti_nyamuk_cair()), ("Kotak obat nyamuk", -.14, .42, 26, lambda H: H.kotak_obat_nyamuk()))
ALL["perintilan-rumah-dapur"] = sets(("Tudung saji", -.48, .02, 0, lambda H: H.tudung_saji()), ("Termos", -.24, -.22, -20, lambda H: H.termos_kembang()), ("Tabung gas", .02, -.24, 0, lambda H: H.tabung(None, .36)), ("Rak piring", .36, -.18, -12, lambda H: H.rak_piring_plastik()), ("Teko", -.18, .22, -160, lambda H: H.teko_blirik()), ("Piring", .06, .06, 0, lambda H: H.piring_kembang()), ("Cobek", .22, .26, 0, lambda H: H.cobek()), ("Kecap dan saus", .54, .16, 0, lambda H: H.botol_kecap()))
ALL["perintilan-rumah-bersih"] = sets(("Sapu ijuk", -.60, -.12, 14, lambda H: H.sapu(1.1)), ("Sapu lidi", -.34, -.16, 0, lambda H: H.sapu_lidi()), ("Pengki", -.10, -.10, 14, lambda H: H.pengki(mat="Teal")), ("Pel", .16, -.24, 0, lambda H: H.pel()), ("Ember pel", .40, -.18, 30, lambda H: H.ember_pel()), ("Gayung", .12, .16, 10, lambda H: H.gayung_plastik()), ("Keranjang cucian", .74, .10, -18, lambda H: H.keranjang_cuci()), ("Sandal jepit", -.16, .30, 30, lambda H: H.sandal()), ("Colokan", .36, .36, 20, lambda H: H.colokan_baris(3, .24)))

# --- prayer -------------------------------------------------------------------------------------------------------------------------------
ALL["perintilan-sajadah"] = sets(("Sajadah", -.42, -.28, 60, lambda H: H.sajadah()), ("Sajadah sandaran", .62, -.30, -30, lambda H: H.sajadah_sandar()), ("Sajadah bepergian", -.52, .46, 35, lambda H: lipat_jalan(H)), ("Dompet sajadah", -.90, .42, 30, lambda H: rebah_dompet(H)), ("Alas empuk", .02, .50, 35, lambda H: H.soft("QuiltMerah", (0, .035, 0), (.52, .07, .40), .030, .6)), ("Sajadah gulung", .62, .52, 30, lambda H: H.sajadah_gulung()))
ALL["perintilan-simpan-sajadah"] = sets(("Rak sajadah", -.50, -.25, 24, lambda H: H.rak_sajadah()), ("Tumpukan sajadah", .08, -.12, 20, lambda H: tumpuk_sajadah(H)), ("Keranjang sajadah", .46, -.22, 0, lambda H: H.keranjang_sajadah()), ("Rak dinding", .92, -.30, -20, lambda H: gantung(H, lambda H: H.rak_dinding_ibadah(), .46)), ("Kompas besar", -.18, .30, 20, lambda H: H.kompas(.085)), ("Kompas saku", .14, .32, 24, lambda H: H.kompas(.045, "Emas2", True)), ("Kantong merah", .62, .14, 0, lambda H: H.kantong_serut("Marun", .085, .23)), ("Kantong krem", .86, .16, 0, lambda H: H.kantong_serut("Krem2", .060, .17)))
ALL["perintilan-ibadah"] = sets(("Tasbih panjang", -.42, -.12, 0, lambda H: H.tasbih(.085, 45)), ("Tasbih pendek", -.20, .06, 30, lambda H: H.tasbih(.050, 22, .007)), ("Tasbih digital", -.20, -.20, 10, lambda H: H.tasbih_digital()), ("Peci hitam", .0, -.26, 60, lambda H: H.peci()), ("Peci putih", .25, -.22, 0, lambda H: H.kupluk()), ("Rehal", .06, .02, 30, lambda H: H.rehal()), ("Sorban", -.40, .20, 34, lambda H: H.sorban_lipat()), ("Kotak terbuka", .48, -.10, -26, lambda H: H.kotak_kayu_ukir(buka=True)), ("Kotak ukir", -.10, .34, 26, lambda H: H.kotak_kayu_ukir()), ("Minyak wangi", .16, .32, 0, lambda H: H.botol_minyak_wangi()), ("Kain ihram", .44, .20, 24, lambda H: H.sorban_lipat("PutihKain", .28, .22, 3, False, True)))
ALL["perintilan-mukena"] = sets(("Mukena putih", -.16, -.30, 28, lambda H: H.mukena_lipat()), ("Mukena bunga", .26, -.10, 28, lambda H: H.mukena_lipat("MukenaKembang")), ("Mukena polos", -.48, -.02, 28, lambda H: H.mukena_lipat("PutihKain", "PutihKain")), ("Mukena krem", -.12, .22, 28, lambda H: H.mukena_lipat("Krem2", "Krem2")), ("Dompet mukena", .18, .38, 24, lambda H: rebah_dompet(H, "Krem2")), ("Mukena anak", .52, .26, 24, lambda H: H.mukena_anak()), ("Mukena berdiri", -.72, -.52, 14, lambda H: H.mukena_gantung()), ("Mukena bunga berdiri", .62, -.56, -10, lambda H: H.mukena_gantung("MukenaKembang")))
ALL["perintilan-tas-mukena"] = sets(("Dompet bordir", -.44, .0, 24, lambda H: H.dompet("Emas4")), ("Tas kecil", -.20, -.22, 24, lambda H: H.dompet("Quilt", .24, .17, .09)), ("Kantong serut", -.24, .20, 0, lambda H: H.kantong_serut("Krem2", .075, .20)), ("Kotak hadiah", .10, -.04, 26, lambda H: H.kotak_hadiah()), ("Tas kain", .44, -.24, -10, lambda H: H.tas_kain()), ("Gulungan", .30, .24, 24, lambda H: H.gulungan()), ("Plastik kado", .60, .10, 0, lambda H: H.plastik_kado()))
ALL["perintilan-ibadah-wanita"] = sets(("Ciput putih", -.44, -.08, 0, lambda H: H.kupluk("PutihKain", .092, .10)), ("Ciput krem", -.22, -.26, 0, lambda H: H.kupluk("Krem2", .088, .10)), ("Tasbih", .03, -.26, 10, lambda H: H.tasbih(.070, 33, .0068)), ("Tasbih digital", .10, -.08, 14, lambda H: H.tasbih_digital()), ("Minyak wangi", .22, -.24, 0, lambda H: H.botol_minyak_wangi(.13, .021)), ("Siwak", .22, -.02, 60, lambda H: H.siwak()), ("Siwak dua", .34, -.20, 90, lambda H: H.siwak()), ("Bros", .46, -.14, 0, lambda H: H.piring_bros()), ("Sajadah kecil", -.22, .16, 60, lambda H: H.sajadah("krem", .32, .46)), ("Kompas", .20, .12, 30, lambda H: H.kompas(.034, "Bodi")), ("Jarum pentul", .06, .26, 0, lambda H: H.jarum_pentul()), ("Kitab", .24, .32, 30, lambda H: H.kitab()), ("Gantungan baju", .52, .16, -24, lambda H: H.gantungan_baju()))


def lipat_jalan(H):
    """A thin travelling mat in six fields with a loop."""
    for i in range(3):
        for j in range(2):
            H.soft("Marun", ((j - .5) * .165, .008, (i - 1) * .15), (.160, .016, .145), .007, .3)
    H.bent("Marun", [(-.03, .008, -.225), (-.028, .008, -.265), (.028, .008, -.265), (.03, .008, -.225)], .004, 6, step=.02)


def rebah_dompet(H, mat="QuiltMerah"):
    with H.at(0, .028, .06, pitch=-90, solid=False):
        H.dompet(mat, .20, .12, .05)


def tumpuk_sajadah(H):
    for i in range(5):
        with H.at(0, i * .055, 0, (-1) ** i * 2, solid=False):
            H.sajadah_lipat("merah", .36, .28, .054)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
