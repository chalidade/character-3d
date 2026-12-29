"""Rooms seen into: living rooms, bedrooms and bathrooms, cut open in front and on the right. python3 dalam-rumah.py out-folder [name...]"""
import sys
from kamar import *

ALL = {}


def ruang(name, kiri_=None):
    def deco(fn):
        def make(out, n=name):
            H = Lapak(); H.quiet += ["HijauTua"]; more = fn(H) or {}; more.setdefault("kind", "building"); more.setdefault("reach", 1.); H.done(out, n, **more)
        ALL[name] = make; return fn
    return deco


buka = dict(on="Buka pintu", off="Tutup pintu")


def taruh(H, *things):
    """(x, y, z, yaw, draw)"""
    for x, y, z, yaw, draw in things:
        with H.at(x, y, z, yaw):
            draw(H)


def di_dinding(H, X, Z, *things):
    """Things on a wall: ("k" left or "b" back, along the wall from its front or left end, height, draw)."""
    for w, u, y, draw in things:
        with H.at(*((-X, y, Z - u, 90) if w == "k" else (-X + u, y, -Z, 0)), solid=False):
            draw(H)


def kipas(H, X, Z, x, z, h):
    """A ceiling fan under a beam from the back wall, as the ceiling is cut away."""
    H.box("PutihDinding", x - .05, x + .05, h - .12, h, -Z, z + .10)
    with H.at(x, h - .12, z, solid=False):
        H.kipas_plafon(.26, .55)


def isi_meja(H, y, *w):
    for x, z, a, d in w:
        with H.at(x, y, z, a, solid=False):
            d(H)


def toples2(H):
    for i, m in enumerate(("Cracker", "Nuts")):
        with H.at(-.07 + .14 * i, 0, 0, solid=False):
            H.toples(m, .055, .15, "MerahM" if i else "Tin")


def pintu_lubang(H, X, Z, sisi, x0, x1, draw, t=.12):
    with H.at(*((-X - t / 2, 0, Z - (x0 + x1) / 2, 90) if sisi == "k" else (-X + (x0 + x1) / 2, 0, -Z - t / 2, 0))):
        draw(H)


def tirai_pintu(H, w=.86, h=2.05):
    """A cloth in a doorway, drawn to one side."""
    H.rod("Panel", (-w / 2 - .05, h, .04), (w / 2 + .05, h, .04), .012, 8)
    with H.at(-w / 2, h, .04, solid=False):
        H.gorden(w, h - .08, "Tirai", .07, .028, ikat=-1)


def bingkai_ukir(H, w=.80, h=.44):
    """A green cloth with a gold ornament (lines and stars, no letters) in a carved frame."""
    def draw():
        im = Image.new("RGB", (800, 440), (30, 84, 60)); d = ImageDraw.Draw(im); g = (214, 176, 88); d.rectangle((24, 24, 776, 416), outline=g, width=7); d.rectangle((44, 44, 756, 396), outline=g, width=3)
        for x in (400,):
            d.regular_polygon((x, 220, 120), 8, fill=None, outline=g, width=8); d.regular_polygon((x, 220, 120), 8, 22.5, outline=g, width=8); d.regular_polygon((x, 220, 60), 8, fill=g); d.ellipse((x - 26, 194, x + 26, 246), (30, 84, 60))
        for s in (-1, 1):
            [d.regular_polygon((400 + s * q, 220, 34 - 6 * i), 4, 45, outline=g, width=6) for i, q in enumerate((180, 240, 290))]
        return im
    H.pic("hiasan hijau", draw, (-w / 2, -h / 2, .014), R, w, h, rough=.7); t = .045; [H.P(*q, 0, .030, k, "Jati", .006) for q, k in (((-w / 2 - t, -w / 2, -h / 2 - t, h / 2 + t), "y"), ((w / 2, w / 2 + t, -h / 2 - t, h / 2 + t), "y"), ((-w / 2, w / 2, h / 2, h / 2 + t), "x"), ((-w / 2, w / 2, -h / 2 - t, -h / 2), "x"))]


def dispenser_bangku(H, tinggi=.42):
    """The table top water dispenser on a stool."""
    H.meja_kayu(.40, .40, tinggi, "Panel")
    with H.at(0, tinggi, 0, solid=False):
        H.soft("PutihE", (0, .16, 0), (.27, .32, .27), .02); H.box("Dark", -.09, .09, .12, .24, .135, .139); [H.box(m, x - .012, x + .012, .20, .225, .136, .165) for x, m in ((-.04, "MerahM"), (.04, "BiruM"))]
        with H.at(0, .78, 0, pitch=180, solid=False):
            H.galon(.46, .125)


def tikar_anyam(H, w, d):
    H.box("Mat", -w / 2, w / 2, .006, .014, -d / 2, d / 2, .9); [H.box("Brown2", *q, .0135, .0145, *z) for q, z in (((-w / 2 + .06, w / 2 - .06), (s * (d / 2 - .09) - .012, s * (d / 2 - .09) + .012)) for s in (-1, 1))]; [H.box("Brown2", s * (w / 2 - .09) - .012, s * (w / 2 - .09) + .012, .0135, .0145, -d / 2 + .06, d / 2 - .06) for s in (-1, 1)]


# --- living rooms -----------------------------------------------------------------------------------------------------------------------
@ruang("ruang-tamu-sederhana")
def _(H):
    X, Z, h = 2.1, 1.9, 2.75; H.dinding_ruang(X, Z, h, "KremTua", "UbinPutih", belakang=((2.95, 0, 3.80, 2.05),), tex=1.2); kipas(H, X, Z, -.1, -.2, h)
    taruh(H, (-X + .42, 0, -.1, 90, lambda H: H.sofa_jati(3, kain="Damask")), (-.45, 0, .05, 90, lambda H: H.meja_tamu(1.05, .55)), (-.80, 0, 1.38, 160, lambda H: H.sofa_jati(1, kain="Damask")), (.75, 0, .45, -100, lambda H: H.sofa_jati(1, kain="Damask")), (.70, 0, -.45, -80, lambda H: H.sofa_jati(1, kain="Damask")), (-X + .26, 0, 1.62, 90, dispenser_bangku), (-X + .34, 0, 1.18, 80, lambda H: H.kipas_diri()), (.0, 0, -Z + .24, 0, lambda H: H.lemari_hias(1.15, .42, 1.95)), (-X + .38, 0, -Z + .36, 20, lambda H: H.nakas(.40, .36, .62)), (.74, 0, -Z + .18, 0, lambda H: H.ember("KeramikBiru", .11, .34)), (X - .22, .0, -Z + .10, 0, lambda H: gulungan(H)))
    isi_meja(H, .42, (-.45, .25, 0, toples2), (-.40, -.18, 70, lambda H: H.tisu()), (-.55, .02, 0, lambda H: H.teh_cangkir())); isi_meja(H, .62, (-X + .38, -Z + .36, 0, lambda H: H.termos_kembang(.30, .055)))
    with H.at(0, 1.97, -Z + .22, solid=False):
        [H.lathe(m, (x, 0, 0), [(0, 0), (0, .03), (.06, .055), (.13, .03), (.17, .04)], 18) for x, m in ((-.35, "KeramikBiru"), (-.1, "Gold"), (.25, "Keramik"))]
    di_dinding(H, X, Z, ("k", 1.30, 1.95, lambda H: H.kalender()), ("k", 2.15, 1.95, bingkai_ukir)); pintu_lubang(H, X, Z, "b", 2.95, 3.80, lambda H: (H.kusen(.85, 2.05, .14, .06, "Panel"), tirai_pintu(H)))
    return dict(stand=(.6, 0, Z + 1.4))


def gulungan(H):
    for i, m in enumerate(("Beludru", "HijauTua")):
        H.rod("Panel", (-.10 + i * .16, 0, .10), (-.12 + i * .16, 1.05 - .1 * i, .02), .012, 6); H.turned(m, (-.10 + i * .16, .01, .10), unit(np.array([[-.02, 1., -.08]]))[0], [(0, 0), (0, .07), (.95 - .12 * i, .07), (.95 - .12 * i, .02), (.94 - .12 * i, 0)], 18)


@ruang("ruang-keluarga-dapur")
def _(H):
    X, Z, h = 2.6, 2.0, 2.75; H.dinding_ruang(X, Z, h, "Krem", "Parket", belakang=((.95, .95, 1.85, 2.10),), tex=1.6); H.bukaan(X, Z, .95, 1.85, .95, 2.10, "belakang", "Jati")
    with H.at(-X + 1.4, 2.25, -Z, solid=False):
        H.jendela_gorden(.9, 1.15, "Tirai", panjang=1.35)
    x0 = .55; H.tembok("Krem", (x0, 0, -Z), F, 2.0, h, (), .10); H.tembok("Krem", (x0, 0, .0), F, 1.05, .95, (), .10); H.bar("Grey", (x0, 0, -Z), F, 0, 2.0, h, h + .025, -.11, .01); H.P(x0 - .14, x0 + .04, .95, .99, .0, 1.05, "z", "KayuTerang"); H.solid("UbinPutih", rect(x0, -1.4, X, Z), (0, .004, 0), R, B, .006, tex=1.2, grid=.6); H.solid("UbinTerang", rect(0, .88, X - x0, 1.62), (x0, 0, -Z), R, UP, .006, tex=1.)
    with H.at(1.30, 0, -Z + .006):
        H.dapur_set(1.45, .56, .86, "KayuTerang", None, .25)
    with H.at(x0 + .006, 0, .52, 90):
        H.dapur_set(1.0, .52, .86, "KayuTerang", -.02, None)
    taruh(H, (X - .32, 0, -Z + .36, 0, lambda H: H.kulkas(.56, .56, 1.45, 2)), (.94, .86, -Z + .28, 0, lambda H: H.rice_cooker()), (1.95, .86, -Z + .30, 0, lambda H: H.rak_piring_plastik()), (x0 + .22, .86, .18, 90, lambda H: H.botol_kecap()))
    with H.at(1.35, 1.72, -Z + .006, solid=False):
        H.rak_dapur_dinding(1.2)
    taruh(H, (-X + .25, 0, .35, 90, lambda H: H.bufet(1.45, .40, .50, "Kayu2", "modern")), (-X + .28, .50, .30, 90, lambda H: H.tv_led(1.0)), (-X + .22, .50, 1.0, 90, lambda H: H.set_top_box()), (-X + .20, 0, -.68, 90, lambda H: H.dispenser_air()), (-1.15, 0, -1.10, 0, lambda H: H.meja_makan(1.0, .75)), *[(x, 0, z, a, lambda H: H.kursi_plastik("Teal")) for x, z, a in ((-1.15, -1.62, 0), (-1.15, -.52, 180), (-.42, -1.10, -90), (-1.88, -1.10, 90))], (-1.15, .75, -1.10, 0, lambda H: H.tudung_saji(.24, .19)), (-.75, 0, .95, 0, lambda H: tikar_anyam(H, 2.2, 1.55)))
    taruh(H, *[(x, .014, z, a, lambda H, m=m: H.soft(m, (0, .035, 0), (.42, .07, .42), .03, .4)) for x, z, a, m in ((-1.3, .62, 14, "KainOranye"), (-.30, .75, -20, "KainMerah"), (-.80, 1.38, 40, "KainOranye"))])
    di_dinding(H, X, Z, ("k", 3.0, 1.95, lambda H: H.jam(.14)), *[("k", 2.55 - i * .38, 1.88 + .06 * (i % 2), lambda H, i=i: H.bingkai(2 if i % 2 else 0, .22, .28, key=None)) for i in range(3)], ("k", .72, 1.95, lambda H: hiasan_kain(H, "HijauTua")), ("k", 3.62, 1.95, lambda H: hiasan_kain(H, "Beludru")))
    return dict(stand=(-.4, 0, Z + 1.5))


def hiasan_kain(H, mat):
    """A long cloth hanging on a rod, a star in the middle."""
    H.rod("Jati", (-.24, .36, .02), (.24, .36, .02), .012, 8); H.box(mat, -.20, .20, -.36, .36, .008, .014); [H.box("Emas2", *q, .014, .0155) for q in ((-.18, .18, .30, .31), (-.18, .18, -.32, -.31), (-.18, -.17, -.32, .31), (.17, .18, -.32, .31))]; H.solid("Emas2", Polygon([((.12 if i % 2 else .07) * np.cos(i * np.pi / 8), (.12 if i % 2 else .07) * np.sin(i * np.pi / 8)) for i in range(16)]).difference(Point(0, 0).buffer(.04)), (0, 0, .014), R, UP, .002)


@ruang("ruang-rumah-modern")
def _(H):
    X, Z, h = 3.0, 2.3, 2.9; H.dinding_ruang(X, Z, h, "PutihDinding", "Teraso", plint="AbuDinding", tex=1.6)
    # stair along the back wall, the kitchen behind it, a glazed garden at the right
    with H.at(-1.55, 0, -Z):
        H.tangga_rumah(13, .90, .19, .25)
    gx = 1.75; H.solid("Kerikil", rect(gx + .06, -Z + .9, X, Z), (0, .006, 0), R, B, .03, tex=1.2, grid=.5); [H.box("BajaPagar", *q) for q in ((gx, gx + .06, 0, h - .3, -.95, -.89), (gx, gx + .06, 0, h - .3, .94, 1.0), (gx, gx + .06, h - .36, h - .3, -.95, 1.0), (gx, gx + .06, 2.1, 2.16, -.95, 1.0), (gx + .06, X, h - .36, h - .3, -.95, -.89), (gx + .06, X, 0, .06, -.95, -.89))]; H.quad("Glass", (gx + .03, 2.16, 1.0), (gx + .03, 2.16, -.92), (gx + .03, h - .36, -.92), (gx + .03, h - .36, 1.0)); H.quad("Glass", (gx + .06, .06, -.92), (X, .06, -.92), (X, h - .36, -.92), (gx + .06, h - .36, -.92))
    H.block(gx, gx + .06, -.95, -.5, h); H.block(gx, gx + .06, .5, 1., h)
    with H.at(gx + .03, 0, .03, 90):
        for s, n, g in ((-1, "Kaca kiri", 1.4), (1, "Kaca kanan", -1.4)):
            with daun(H, n, (s * .92, 0, 0), openAngle=g):
                x0, x1 = sorted((s * .004, s * .92)); [H.box("BajaPagar", *q, -.022, .022) for q in ((x0, x0 + .05, .01, 2.09), (x1 - .05, x1, .01, 2.09), (x0, x1, .01, .09), (x0, x1, 2.03, 2.09))]; H.quad("Glass", (x0 + .05, .09, 0), (x1 - .05, .09, 0), (x1 - .05, 2.03, 0), (x0 + .05, 2.03, 0)); H.bent("Chrome", [(s * .03, .85, .022), (s * .03, .85, .06), (s * .03, 1.15, .06), (s * .03, 1.15, .022)], .010, 8, step=.03)
    taruh(H, *[(x, .03, z, i * 50, lambda H, k=k, a=a, s=i: H.pot_tanaman(k, a, ("PutihE", "Clay", "Dark")[s % 3], s, .15)) for i, (x, z, k, a) in enumerate(((2.2, -.55, "semak", 1.1), (2.65, -.3, "monstera", 1.1), (2.3, .15, "lidah", .7), (2.7, .45, "semak", .9), (2.25, .75, "monstera", .8)))], *[(x, 2.25, z, 0, lambda H, s=s: H.pot_tanaman("gantung", .5, "PutihE", s, .10)) for x, z, s in ((2.2, -.6, 3), (2.7, .2, 5))])
    [H.rod("Rope", (x, 2.35, z), (x, h, z), .003, 4) for x, z in ((2.2, -.6), (2.7, .2))]; H.box("BajaPagar", gx + .02, X, h - .02, h + .02, -.63, -.57); H.box("BajaPagar", gx + .02, X, h - .02, h + .02, .17, .23)
    taruh(H, (-X + .24, 0, .75, 90, lambda H: H.bufet(1.9, .40, .42, "KayuTerang", "modern")), (-X + .26, .42, .75, 90, lambda H: H.tv_led(1.25)), *[(-X + .22, .42, z, 90, lambda H: pengeras_(H)) for z in (-.02, 1.52)], (-X + .36, 0, 2.02, 0, lambda H: H.pot_tanaman("monstera", .85, "PutihE", 4)), (-.30, 0, .95, 90, lambda H: H.karpet_lantai("abu", 2.5, 1.9, lambda: karpet(900, 700, (206, 200, 190), (188, 180, 168), (176, 166, 152)))), (-.55, 0, .95, 90, lambda H: H.meja_tamu(1.0, .55, .38, "KayuLemari", False)), (.90, 0, .85, -90, lambda H: H.sofa_modern(2.2, .9, "Bantalan", 1)), (-.55, .38, .95, 20, lambda H: H.pot_tanaman("semak", .25, "PutihE", 6, .06)))
    di_dinding(H, X, Z, *[("k", u, 1.25, lambda H: kotak_rak(H)) for u in (.62, 2.46)])
    taruh(H, (-2.05, 0, -.95, 90, lambda H: H.meja_makan(1.2, .75, .75, "KayuLemari")), *[(x, 0, z, a, lambda H: H.kursi_makan("Dark", jok="KainAbu")) for x, z, a in ((-1.42, -.65, -90), (-1.42, -1.22, -90), (-2.68, -.65, 90), (-2.68, -1.22, 90))]); H.box("KayuLemari", -2.10, -2.0, h - .08, h, -Z, -.4)
    for z in (-1.2, -.7):
        with H.at(-2.05, h - .08, z, solid=False):
            H.lampu_gantung(.75, "Kuning2")
    return dict(stand=(-.6, 0, Z + 1.6), use=buka)


def pengeras_(H):
    H.box("Bodi", -.08, .08, 0, .34, -.08, .08); [H.turned("KotakAbu" if r > .03 else "Reel", (0, y, .08), F, [(0, r), (.004, r), (-.01 + .012, r * .3), (.004, 0)], 20) for y, r in ((.11, .055), (.25, .028))]


def kotak_rak(H, w=.42, h=.95):
    """An open wooden box shelf with a few things in it."""
    [H.P(*q, 0, .20, k, "KayuTerang") for q, k in (((-w / 2, -w / 2 + .02, 0, h), "y"), ((w / 2 - .02, w / 2, 0, h), "y"), *(((-w / 2, w / 2, y, y + .02), "x") for y in (0, h / 3, h * 2 / 3, h - .02)))]; H.box("KayuTerang", -w / 2, w / 2, 0, h, 0, .008)
    r = np.random.default_rng(3)
    for i in range(5):
        x = -w / 2 + .05 + i * .035; H.box(("BiruM", "PutihE", "KainOranye", "Dark", "Hijau2")[i], x, x + .028, .02, .02 + r.uniform(.18, .24), .03, .16)
    H.lathe("Keramik", (.05, h / 3 + .02, .10), [(0, 0), (0, .03), (.07, .055), (.12, .03), (.16, .035)], 18); [H.box(m, -.14, .02, h * 2 / 3 + .02 + i * .03, h * 2 / 3 + .048 + i * .03, .03, .16) for i, m in enumerate(("KainTua", "Kuning2", "PutihE"))]


@ruang("ruang-tamu-klasik")
def _(H):
    X, Z, h = 2.2, 2.0, 2.95; H.dinding_ruang(X, Z, h, "KremTua", "Tegel", belakang=((1.45, .95, 2.35, 2.25), (3.05, 0, 3.95, 2.35)), tex=.8); H.bukaan(X, Z, 1.45, 2.35, .95, 2.25, "belakang", "Jati", 2); kipas(H, X, Z, -.1, -.1, h)
    for s, x in ((-1, 1.45), (1, 2.35)):                               # louvred shutters folded back on the wall
        with H.at(-X + x + s * .27, .95, -Z + .045, s * 8, solid=False):
            H.P(-.22, -.17, 0, 1.3, -.016, .016, "y", "Jati"); H.P(.17, .22, 0, 1.3, -.016, .016, "y", "Jati"); [H.P(-.17, .17, y, y + .06, -.016, .016, "x", "Jati") for y in (0, .62, 1.24)]; [H.P(-.17, .17, y, y + .030, -.010, .008, "x", "Jati", .002) for y in np.arange(.08, 1.22, .042) if not .58 < y < .68]
    taruh(H, (-X + .42, 0, .05, 90, lambda H: H.sofa_jati(3, rotan=True, kain="Rotan")), (-.55, 0, .10, 90, lambda H: H.meja_tamu(1.05, .55)), (-1.05, 0, 1.52, 170, lambda H: H.sofa_jati(1, rotan=True, kain="Rotan")), (.10, 0, 1.45, 195, lambda H: H.sofa_jati(1, rotan=True, kain="Rotan")), (.62, 0, .40, -90, lambda H: H.sofa_jati(1, rotan=True, kain="Rotan")), (.45, 0, -.75, -50, lambda H: H.sofa_jati(1, rotan=True, kain="Rotan")), (-X + .62, 0, -Z + .24, 0, lambda H: H.lemari_hias(1.0, .42, 1.9, doors=2)), (-X + .30, 0, 1.62, 0, lambda H: H.tiang_jas()), (X - .06, 0, -Z + .28, 0, lambda H: H.nakas(.44, .38, .70)))
    isi_meja(H, .42, (-.55, .28, 0, toples2), (-.55, -.02, 0, lambda H: H.teh_cangkir()), (-.55, -.28, 0, lambda H: H.termos_kembang(.28, .05))); isi_meja(H, .70, (X - .06, -Z + .28, 0, telepon_putar))
    di_dinding(H, X, Z, ("k", 1.15, 1.95, lambda H: H.bingkai(2, .26, .34)), ("k", 2.05, 1.98, bingkai_ukir)); pintu_lubang(H, X, Z, "b", 3.05, 3.95, lambda H: H.kusen(.90, 2.35, .16, .07, "Jati"))
    with H.at(-X + 3.5, 2.02, -Z - .06, solid=False):
        H.box("UkirJati", -.45, .45, .06, .33, -.015, .015); H.P(-.45, .45, .02, .06, -.03, .03, "x", "Jati")
    return dict(stand=(.8, 0, Z + 1.4))


def telepon_putar(H):
    """An old dial telephone."""
    H.soft("Bodi", (0, .045, 0), (.20, .09, .20), .025); d = unit(np.array([[0, .5, .85]]))[0]; H.turned("Bodi", (0, .075, .085), d, [(0, 0), (0, .055), (.010, .055), (.012, 0)], 24); H.turned("Reel", (0, .075, .085), d, [(.012, .048), (.014, .047), (.014, .022), (.012, 0)], 24); [H.box("Bodi", s * .05 - .01, s * .05 + .01, .08, .13, -.05, -.01) for s in (-1, 1)]; H.bent("Bodi", [(-.10, .135, -.03), (-.05, .16, -.03), (.05, .16, -.03), (.10, .135, -.03)], .013, 9, step=.02); [H.lump("Bodi", (s * .105, .125, -.03), .055, .026, 0, 0, 1, 1, 0) for s in (-1, 1)]


@ruang("ruang-tamu-kampung")
def _(H):
    X, Z, h = 2.1, 1.9, 2.75; H.dinding_ruang(X, Z, h, "KremTua", "UbinPutih", belakang=((.85, .95, 1.75, 2.10), (3.0, 0, 3.82, 2.50)), tex=1.2); H.bukaan(X, Z, .85, 1.75, .95, 2.10, "belakang", "Panel")
    with H.at(-X + 1.3, 2.25, -Z, solid=False):
        H.jendela_gorden(.9, 1.15, "PutihKain", panjang=1.30)
    with H.at(-X + .42, 0, .15, 90):
        H.sofa_jati(3, "Panel", "Kembang", ukir=False, renda=True)
    taruh(H, (-X + .27, 0, 1.45, 90, dispenser_bangku), (-.50, 0, .15, 90, lambda H: H.meja_tamu(1.10, .55, .42, "Panel", False)), (-.62, 0, -Z + .30, 14, lambda H: H.kipas_diri()), (.20, 0, -Z + .20, 0, lambda H: H.rak_sepatu(.72, .28, 4, .80, "Panel")), (X - .69, .006, -Z + .42, 0, lambda H: H.keset(.62, .42)), (.95, .006, .55, 90, lambda H: H.karpet_lantai("kampung", 1.9, .95, lambda: karpet(), True)))
    [H.turned("KainOranye", (.95 - .55, .035, .55 + s * .98), R, [(0, 0), (0, .045), (1.10, .045), (1.10, 0)], 14) for s in (-1, 1)]; isi_meja(H, .42, (-.50, .42, 0, toples2), (-.50, .10, 80, lambda H: H.tisu()), (-.50, -.20, 0, lambda H: H.teh_cangkir()))
    di_dinding(H, X, Z, ("k", 1.65, 2.0, lambda H: H.jam(.15)), ("k", 1.05, 1.95, lambda H: H.bingkai(3, .22, .30)), ("k", 2.40, 2.1, lambda H: H.kalender())); pintu_lubang(H, X, Z, "b", 3.0, 3.82, lambda H: (H.pintu_kayu(.70, 2.04, name="Pintu depan"), atas_pintu(H, .70)))
    return dict(stand=(1.2, 0, Z + 1.4), use=buka)


def atas_pintu(H, w, y0=2.10, y1=2.44):
    """A glass light above a door."""
    a = w / 2 + .055; [H.P(*q, -.06, .06, k, "Panel") for q, k in (((-a, -a + .055, y0, y1 + .05), "y"), ((a - .055, a, y0, y1 + .05), "y"), ((-a, a, y1, y1 + .055), "x"), ((-.02, .02, y0, y1), "y"))]; H.quad("Glass", (-a, y0, 0), (a, y0, 0), (a, y1, 0), (-a, y1, 0))


@ruang("ruang-tamu-minimalis")
def _(H):
    X, Z, h = 2.4, 2.0, 2.8; H.dinding_ruang(X, Z, h, "AbuDinding", "Teraso", belakang=((.55, .02, 1.75, 2.35),), plint="PutihE", tex=1.6)
    H.jendela((-X, 0, -Z), R, .55, .02, 1.75, 2.35, 2, "PutihE", .05, 1.75)
    with H.at(-X + 1.15, 2.60, -Z, solid=False):
        H.jendela_gorden(1.3, 2.3, "KainAbu", "Dark", 2.52, True)
    taruh(H, (-X + .62, 0, -.05, 90, lambda H: H.sofa_modern(2.4, .92, "Bantalan", -1)), (.05, .006, .10, 90, lambda H: H.karpet_lantai("minimalis", 2.5, 1.9, lambda: karpet(900, 700, (208, 186, 154), (196, 172, 138), (188, 164, 130)))), (.0, .012, .05, 90, lambda H: H.meja_tamu(1.05, .58, .36, "KayuLemari", False)), (-X + .30, 0, 1.70, 0, lambda H: H.pot_tanaman("monstera", 1.05, "PutihE", 3, .17)), (.85, 0, -Z + .24, 0, lambda H: H.bufet(1.65, .40, .46, "KayuTerang", "modern")), (.85, .46, -Z + .26, 0, lambda H: H.tv_led(1.15)), (X - .28, 0, -Z + .32, 0, lambda H: H.lampu_lantai()), (.18, .46, -Z + .24, 0, lambda H: H.pot_tanaman("lidah", .22, "PutihE", 2, .05)))
    isi_meja(H, .372, (.0, .05, 10, lambda H: H.buku(.16, .22, False, False)), (.05, .30, 0, lambda H: H.teh_cangkir()), (-.02, -.26, 0, lambda H: H.pot_tanaman("semak", .16, "KotakAbu", 8, .045)))
    di_dinding(H, X, Z, *[("k", u, 1.75, lambda H, k=k: H.bingkai(0, .40, .56, "KayuTerang", key=f"abstrak {k}")) for u, k in ((1.45, 0), (2.02, 1))], ("k", 3.05, 2.55, lambda H: H.ac()), *[("k", 3.05, y, lambda H, s=s: H.rak_buku(.62, 1, "KayuTerang", s, .75)) for y, s in ((1.30, 4), (1.68, 9))])
    return dict(stand=(.6, 0, Z + 1.5))


# --- bedrooms ---------------------------------------------------------------------------------------------------------------------------
@ruang("kamar-tidur-kampung")
def _(H):
    X, Z, h = 2.0, 1.8, 2.75; H.dinding_ruang(X, Z, h, "KremTua", "UbinPutih", belakang=((.75, .95, 1.55, 2.05),)); H.bukaan(X, Z, .75, 1.55, .95, 2.05, "belakang", "Panel")
    with H.at(-X + 1.15, 2.20, -Z, solid=False):
        H.jendela_gorden(.8, 1.1, "Tirai", panjang=1.25)
    taruh(H, (-X + 1.04, 0, .10, 90, lambda H: H.ranjang(1.45, 1.95, "Panel", "Sprei", "papan")), (-X + .24, 0, 1.22, 90, lambda H: H.nakas(.42, .36, .50, "Panel")), (.62, 0, -Z + .30, 0, lambda H: H.lemari(1.05, .52, 1.95, "Panel", False)), (1.40, 0, -Z + .30, -10, lambda H: H.kipas_diri()), (1.35, .006, .10, 20, lambda H: H.sajadah("merah", .62, 1.0)), (1.35, .014, .22, 30, lambda H: H.soft("KainTua", (0, .035, 0), (.34, .07, .26), .02, .3)), (X - .36, 0, -.92, -14, lambda H: H.keranjang_cuci()))
    isi_meja(H, .50, (-X + .20, 1.16, 0, lambda H: H.botol_minum(.16, "WaterBlue")), (-X + .26, 1.32, 0, lambda H: H.gelas()))
    with H.at(-X + .95, 2.15, .10, 90, solid=False):
        H.kelambu(1.35, 1.9)
    di_dinding(H, X, Z, ("k", 1.0, 2.1, lambda H: H.kalender()), ("b", 3.55, 2.30, lambda H: H.jam(.13)), ("b", 3.52, 1.72, lambda H: H.gantungan_baju_dinding(.70)))
    return dict(stand=(.8, 0, Z + 1.3))


@ruang("kamar-kost")
def _(H):
    X, Z, h = 2.0, 1.8, 2.75; H.dinding_ruang(X, Z, h, "PutihDinding", "UbinPutih", belakang=((3.05, 0, 3.83, 2.10),))
    taruh(H, (-X + 1.0, 0, 1.12, 90, lambda H: H.ranjang(.98, 1.92, "KayuTerang", "SpreiKotak", "papan", False, 1, "SpreiKotak", .10)), (-X + .30, 0, -.35, 90, lambda H: H.meja_kayu(1.15, .55, .74, "KayuLemari", 3)), (-X + .92, 0, -.30, -80, lambda H: H.kursi_plastik("LightGrey")), (-X + .50, 0, -Z + .26, 0, lambda H: H.lemari_plastik()), (.35, 0, -Z + .32, 10, lambda H: H.kipas_diri()), (.86, 0, -Z + .24, 0, dispenser_bangku), (1.44, .006, -Z + .34, 0, lambda H: H.keset(.62, .40)), (.95, .006, .95, 90, lambda H: H.sajadah("hijau", .66, 1.08)))
    isi_meja(H, .74, (-X + .32, -.30, 90, laptop_), (-X + .16, .10, 60, lambda H: H.lampu_belajar2()), (-X + .20, -.78, 0, lambda H: H.pensil()), (-X + .42, -.68, 80, lambda H: H.buku()))
    di_dinding(H, X, Z, ("k", 2.20, 1.62, lambda H: H.rak_buku(1.05, 1, "KayuTerang", 7)), ("k", 1.25, 1.62, lambda H: H.ransel()), ("b", 1.12, 1.95, lambda H: H.ransel("KainOranye")), ("b", 1.86, 1.72, lambda H: H.papan_gabus()), ("b", 2.68, .80, lambda H: H.cermin(.36, 1.15, "KayuTerang"))); pintu_lubang(H, X, Z, "b", 3.05, 3.83, lambda H: H.pintu_kayu(.67, 2.04, name="Pintu kost"))
    return dict(stand=(1.2, 0, Z + 1.3), use=buka)


def laptop_(H):
    H.laptop()


@ruang("kamar-tidur-modern")
def _(H):
    X, Z, h = 2.4, 2.0, 2.8; H.dinding_ruang(X, Z, h, "PutihDinding", "Parket", plint="KayuTerang", tex=1.6)
    for u0, u1 in ((.35, .95), (2.85, 3.45)):                          # slatted timber panels either side of the bed
        H.bar("KayuLemari", (-X, 0, Z), B, u0, u1, .10, h, 0, .012); [H.bar("KayuTerang", (-X, 0, Z), B, u, u + .035, .10, h, .012, .034) for u in np.arange(u0 + .02, u1 - .02, .06)]
    H.bar("Bantalan", (-X, 0, Z), B, .97, 2.83, 1.25, h, 0, .014)
    taruh(H, (-X + 1.12, 0, .10, 90, lambda H: H.ranjang(1.75, 2.05, "KayuLemari", "Sprei2", "empuk", False, 4, "Bantalan", .40)), *[(-X + .24, 0, z, 90, lambda H: H.nakas(.46, .38, .46, "KayuLemari")) for z in (1.28, -1.08)], *[(-X + .24, .46, z, 0, lambda H: H.lampu_meja(.42)) for z in (1.28, -1.08)], (.30, .006, .15, 90, lambda H: H.karpet_lantai("kamar", 2.3, 1.7, lambda: karpet(900, 700, (232, 226, 214), (222, 214, 200), (214, 204, 190)))), (1.10, 0, -Z + .22, 0, lambda H: H.meja_rias(.90, .42, .74, "KayuLemari")), (X - .20, 0, -.55, 0, lambda H: H.pot_tanaman("lidah", .75, "PutihE", 5, .14)))
    x0, x1 = -.95, .50; H.box("KayuLemari", x0, x1, 0, h - .02, -Z, -Z + .60, .5); H.box("KayuTerang", x0 + .02, x1 - .02, .06, 2.12, -Z + .60, -Z + .604); m = (x0 + x1) / 2
    for a, b in ((x0 + .03, m), (m, x1 - .03)):                         # sliding mirror doors, cupboards above
        H.pic("kaca lemari", lambda: kaca_(), (a + .03, .10, -Z + .626), R, b - a - .06, 1.98, rough=.08); [H.box("KayuTerang", *q, -Z + .604, -Z + .632) for q in ((a, a + .03, .06, 2.12), (b - .03, b, .06, 2.12), (a, b, .06, .10), (a, b, 2.08, 2.12))]; H.box("KayuLemari", a + .004, b - .004, 2.16, h - .05, -Z + .60, -Z + .618)
    H.block(x0, x1, -Z, -Z + .63, h); di_dinding(H, X, Z, ("b", 4.15, 2.45, lambda H: H.ac(.80)), ("b", 4.32, 1.45, lambda H: H.tv_led(.80, False)), ("b", 4.32, .72, lambda H: H.box("KayuTerang", -.42, .42, 0, .10, 0, .26)))
    return dict(stand=(.8, 0, Z + 1.5))


def kaca_():
    y, x = np.mgrid[:512, :192] / 512; k = np.clip((y - .35) * 3, 0, 1)[..., None]; a = A((212, 222, 226)) * (1 - k) + A((184, 182, 174)) * k + 14 * (np.abs((x + y) % .5 - .25) < .04)[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# --- bathrooms --------------------------------------------------------------------------------------------------------------------------
@ruang("kamar-mandi-tradisional")
def _(H):
    X, Z, h = 1.5, 1.3, 2.6; H.dinding_ruang(X, Z, h, "KremTua", "UbinKrem", kiri=((.95, 1.95, 1.65, 2.20),), belakang=((2.15, 0, 2.87, 2.0),), keramik="UbinPasir", tinggi=1.35, tex=.9, tex2=.8); lubang_angin(H, X, Z)
    with H.at(-X + .01, 0, .55, 90):
        H.bak_mandi(1.20, .82, .74)
    with H.at(-.58, 0, -Z + .47):
        H.kloset_jongkok()
    taruh(H, (.62, 0, -Z + .26, 0, lambda H: H.ember("Blue", .14, .25, "Water")), (-.42, 0, .98, 40, lambda H: H.sikat(.26, .12)), (-X + .72, .77, .20, -60, lambda H: H.gayung_plastik("Oranye")))
    with H.at(-X, 1.55, -Z, solid=False):
        H.rak_sudut()
    di_dinding(H, X, Z, ("k", .55, 1.02, lambda H: H.keran()), ("b", 1.45, .82, lambda H: H.keran()), ("k", 1.90, 1.62, lambda H: H.handuk(.42, ("Kembang",)))); H.saringan_lantai(.25, -.10); H.saringan_lantai(.95, .75); pintu_lubang(H, X, Z, "b", 2.15, 2.87, lambda H: H.pintu_pvc(.63, 1.95))
    return dict(stand=(.6, 0, Z + 1.1), use=buka)


def lubang_angin(H, X, Z, x0=.95, x1=1.65, y0=1.95, y1=2.20):
    """Louvres in an opening high in the left wall."""
    o, a = (-X, 0, Z), B; [H.bar("Panel", o, a, *q, -.12, .02) for q in ((x0 - .03, x1 + .03, y0 - .03, y0), (x0 - .03, x1 + .03, y1, y1 + .03), (x0 - .03, x0, y0, y1), (x1, x1 + .03, y0, y1), (x0, x1, y0 + .10, y0 + .13))]


@ruang("kamar-mandi-keluarga")
def _(H):
    X, Z, h = 1.7, 1.5, 2.6; H.dinding_ruang(X, Z, h, "Krem", "TegelMandi", keramik="UbinPasir", tinggi=1.45, tex=1.0, tex2=.8)
    with H.at(-X + .006, 0, .92, 90):
        H.kloset_duduk()
    with H.at(-X + .006, 0, .10, 90):
        H.wastafel()
    x0, x1, z1 = -X, .42, -Z + .80; H.box("UbinPasir", x0, x1, 0, .55, z1 - .08, z1, .8); H.box("UbinPasir", x1 - .08, x1, 0, .55, -Z, z1 - .08, .8); [H.box("PutihE", *q) for q in ((x0, x1 + .02, .55, .585, z1 - .14, z1 + .02), (x1 - .14, x1 + .02, .55, .585, -Z, z1 - .14), (x0, x1 - .14, .55, .585, -Z, -Z + .06), (x0, x0 + .06, .55, .585, -Z + .06, z1 - .14))]; H.box("PutihE", x0 + .06, x1 - .14, .18, .20, -Z + .06, z1 - .14); [H.quad("PutihE", *q, 1., both=True) for q in (((x0 + .06, .2, z1 - .14), (x1 - .14, .2, z1 - .14), (x1 - .14, .56, z1 - .14), (x0 + .06, .56, z1 - .14)), ((x1 - .14, .2, -Z + .06), (x1 - .14, .2, z1 - .14), (x1 - .14, .56, z1 - .14), (x1 - .14, .56, -Z + .06)))]; H.box("AirBak", x0 + .06, x1 - .14, .462, .465, -Z + .06, z1 - .14); H.block(x0, x1, -Z, z1, .58)
    H.box("UbinPasir", .46, X, 0, .10, z1 - .06, z1 + .02, .8); H.box("UbinPasir", .44, .50, 0, .10, -Z, z1 - .06, .8); H.solid("Kerikil", rect(.50, -z1 + .06, X, Z), (0, .008, 0), R, B, .012, tex=.8, grid=.4)
    di_dinding(H, X, Z, ("k", 1.40, 1.15, lambda H: H.cermin(.45, .70, "Reel")), ("k", 1.02, .82, lambda H: H.tisu_dinding()), ("k", .28, .72, lambda H: H.semprot()), ("k", 1.78, 1.28, lambda H: H.dispenser_dinding(True)), ("b", 2.85, 0, lambda H: H.pancuran()), ("b", 1.72, 1.62, lambda H: H.handuk(.55, ("PutihE",))), ("b", .95, .74, lambda H: H.keran()))
    with H.at(-X, 1.55, -Z, solid=False):
        H.rak_sudut()
    taruh(H, (X - .28, .01, -Z + .98, 0, lambda H: H.ember("Blue", .13, .22, "Water")), (X - .26, .20, -Z + .98, 40, lambda H: H.gayung_plastik("Oranye")), (-X + .22, 0, 1.36, 0, lambda H: H.lathe("PutihE", (0, 0, 0), [(0, 0), (0, .09), (.24, .11), (.25, .09), (.27, 0)], 22))); H.saringan_lantai(.05, -.10)
    return dict(stand=(.6, 0, Z + 1.1))


@ruang("toilet-umum-dalam")
def _(H):
    X, Z, h = 2.0, 1.5, 2.6; H.dinding_ruang(X, Z, h, "UbinTerang", "UbinAbu", keramik="UbinBiru", tinggi=1.25, tex=.9, tex2=.9)
    with H.at(-X + .006, 0, .72, 90):
        H.kloset_duduk()
    with H.at(-X + .006, 0, .72, 90):
        H.bilik_toilet(1.15, 1.45)
    with H.at(.55, 0, -Z + .006):
        H.meja_wastafel(2.1, 3)
    taruh(H, (X - .30, 0, -.55, -30, lambda H: H.troli_pel()), (-X + .20, 0, 1.12, 0, lambda H: H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .10), (.26, .12), (.27, .10), (.29, 0)], 22)))
    di_dinding(H, X, Z, ("k", 1.18, .80, lambda H: H.tisu_dinding()), ("k", .42, .70, lambda H: H.semprot()), ("b", 1.05, 1.45, lambda H: H.dispenser_dinding()), *[("b", x, 1.22, lambda H: H.dispenser_dinding(True)) for x in (2.20, 2.90)], ("b", 3.78, 1.40, lambda H: H.dispenser_dinding()), ("b", 3.55, 2.10, lambda H: H.papan_tanda("toilet", ("TOILET", "UMUM"), .56, .26, pria=True, wanita=True))); H.saringan_lantai(.4, .3)
    return dict(stand=(.8, 0, Z + 1.2), use=buka)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
