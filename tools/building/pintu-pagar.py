"""Doors for a house, a shop and a fence, as sets that open. python3 pintu-pagar.py out-folder [name...]"""
import sys
from pintu import *

sets = import_module("perintilan").sets
ALL = {}; buka = dict(on="Buka semua pintu", off="Tutup semua pintu")
ALL["pintu-rumah"] = sets(("Pintu utama jati", -1.75, 0, 0, lambda H: H.pintu_jati()), ("Pintu kamar", -.30, 0, 0, lambda H: H.pintu_kayu()), ("Pintu kamar mandi", .85, 0, 0, lambda H: H.pintu_pvc()), ("Pintu dapur", 1.95, 0, 0, lambda H: H.pintu_kayu(.78, 2.02, True, "Daun dapur", kawat=True)), use=buka, stand=(0, 0, 2.2), reach=1.2)
ALL["pintu-toko"] = sets(("Pintu harmonika", -3.0, 0, 0, lambda H: H.pintu_harmonika()), ("Pintu gulung", -.45, 0, 0, lambda H: H.pintu_gulung()), ("Pintu kaca", 1.75, 0, 0, lambda H: H.pintu_kaca()), ("Pintu darurat", 3.35, 0, 0, lambda H: H.pintu_darurat()), use=buka, stand=(0, 0, 2.6), reach=1.2)
ALL["pintu-pagar"] = sets(("Pagar besi", -1.3, -.6, 0, lambda H: H.pagar_dorong()), ("Pagar kampung", -1.2, 1.0, 0, lambda H: H.pagar_kampung()), ("Kusen kayu", .60, 1.0, 0, lambda H: H.kusen(.85, 2.05, .14, .07)), ("Kunci dan engsel", 1.75, 1.1, -10, lambda H: H.set_kunci_pintu()), use=buka, stand=(0, 0, 3.0), reach=1.2)

if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
