"""Umbrellas, bags and raincoats as sets. python3 perintilan-hujan.py out-folder [name...]"""
import sys
from hujan import *

sets = import_module("perintilan").sets
ALL = {}
ALL["perintilan-payung"] = sets(("Payung geulis", -1.05, -.45, 20, lambda H: H.payung_geulis()), ("Payung hitam", .05, -.75, 20, lambda H: H.payung_hitam()), ("Payung golf", 1.15, -.35, 20, lambda H: H.payung_golf()), ("Payung lipat", -.72, .55, 20, lambda H: H.payung_lipat()), ("Payung bening", .52, .55, 20, lambda H: H.payung_bening()),
    ("Payung lipat terbungkus", -.12, .62, 0, lambda H: H.payung_saku()), ("Payung hitam kuncup", .05, 1.02, 4, lambda H: H.payung_kuncup()))
ALL["perintilan-tas"] = sets(("Ransel sekolah", -.62, -.30, 22, lambda H: H.ransel_sekolah()), ("Ransel kurir", .0, -.36, 22, lambda H: H.ransel_kurir()), ("Tas selempang", .58, -.26, 16, lambda H: H.tas_selempang()), ("Tas anyaman pasar", -.36, .34, 18, lambda H: H.tas_anyam()), ("Tas kanvas", .32, .26, 16, lambda H: H.tas_kanvas()), ("Tas pinggang", .82, .30, 14, lambda H: H.tas_pinggang()))
ALL["perintilan-jas-hujan"] = sets(("Jas hujan setelan", -1.55, 0, 14, lambda H: H.jas_setelan()), ("Jas hujan ponco", -.80, .10, 14, lambda H: H.jas_ponco()), ("Jas hujan dua kepala", .72, -.30, 10, lambda H: H.jas_dua_kepala()), ("Jas hujan plastik", 1.98, .05, 10, lambda H: H.jas_plastik()), ("Jas hujan gulung", .62, .62, 20, lambda H: H.jas_gulung()))

if __name__ == "__main__":
    [ALL[n](sys.argv[1], n) for n in sys.argv[2:] or ALL]
