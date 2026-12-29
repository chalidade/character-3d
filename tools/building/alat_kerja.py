"""Office things, a burglar's tools and what keeps him out, car things, bicycle parts."""
from olahraga import *
from perabotan import _flat, _grain, _wood

LOOK.update(BiruKantor=_grain((66, 96, 150), (60, .08), rough=.85), Arsip=_flat((168, 164, 146), .45, .1), ArsipTua=_flat((126, 122, 106), .5, .1), Map=_flat((224, 188, 120), .7), Tali=_flat((44, 86, 158), .6), TintaUngu=_flat((74, 62, 128), .55), KertasSurat=_flat((244, 243, 238), .75), KayuCap=_wood((150, 92, 54), 12), KulitCoklat=_grain((104, 66, 44), (26, .10), rough=.5), KulitGelap=_grain((58, 44, 40), (26, .10), rough=.4), BajaBrankas=_grain((112, 118, 126), (20, .05), rough=.35, metal=.5), BajaGelap=_flat((58, 62, 68), .3, .6), MerahAlat=_flat((192, 44, 38), .35, coat=.4), Beludru=_grain((132, 34, 44), (50, .10), rough=.9), Kristal=_flat((250, 246, 224), .15), PlastikBiru=_flat((112, 178, 204), .4), FoilPerak=lambda M, n: M(n, image=foil_(), rough=.3, metal=.55, double=True), Roda=_flat((168, 172, 178), .3, .6))


def foil_(n=256):
    y, x = np.mgrid[:n, :n] / n; return image((206, 210, 214), .10 * np.sin(x * 2 * np.pi * 8) * np.sin(y * 2 * np.pi * 8) + .05 * np.sin((x + y) * 2 * np.pi * 16))


# --- the office -------------------------------------------------------------------------------------------------------------------------
@part
def meja_kantor(H, w=1.45, d=.72, h=.74, laci_=True):
    a, b = w / 2, d / 2; H.P(-a, a, h - .035, h, -b, b, "x", "Oak"); H.box("Steel", -a + .04, a - .04, h - .07, h - .035, -b + .04, -b + .07)
    for s in (-1, 1):
        x = s * (a - .05); [H.box("Steel", x - .02, x + .02, 0, h - .035, z - .02, z + .02) for z in (-b + .06, b - .06)]; H.box("Steel", x - .02, x + .02, .0, .03, -b + .06, b - .06)
    H.box("Oak", -a + .07, a - .07, h * .45, h - .04, -b + .05, -b + .065)
    if laci_:
        x0, x1 = -a + .09, -a + .50; H.box("Oak", x0, x1, .10, h - .04, -b + .08, b - .04); [(H.P(x0 + .004, x1 - .004, y0, y1, b - .04, b - .022, "x", "Oak"), H.rod("Dark", (x0 + .14, (y0 + y1) / 2 + .02, b - .012), (x1 - .14, (y0 + y1) / 2 + .02, b - .012), .006, 7)) for y0, y1 in ((.11, .37), (.38, .53), (.54, h - .045))]
    H.block(-a, a, -b, b, h)


@part
def kursi_kantor(H, mat="BiruKantor", lengan=True):
    """A swivel chair facing +z."""
    for i in range(5):
        a = i * 2 * np.pi / 5 + .3; p = np.array([.27 * np.cos(a), .075, .27 * np.sin(a)]); H.beam("Dark", (0, .10, 0), p, .042, .026, UP); [H.turned("Black", p + [k * .014 * np.sin(a) - .009 * np.sin(a) * 0, -.047, -k * .014 * np.cos(a)], (np.sin(a), 0, -np.cos(a)), [(-.009, 0), (-.009, .026), (.009, .026), (.009, 0)], 14) for k in (-1, 1)]
    H.lathe("Dark", (0, .08, 0), [(0, .035), (.12, .028), (.12, .018), (.30, .018)], 16); H.box("Dark", -.11, .11, .375, .40, -.12, .12); H.soft(mat, (0, .435, .01), (.50, .085, .48), .035, .3); H.beam("Dark", (0, .39, -.14), (0, .47, -.27), .06, .022, R); H.beam("Dark", (0, .46, -.265), (0, .72, -.285), .06, .022, R)
    with H.at(0, .56, -.245, pitch=-6, solid=False):
        H.soft(mat, (0, .22, 0), (.45, .48, .075), .035, .3); H.soft("Dark", (0, .22, -.036), (.42, .45, .03), .014)
    if lengan:
        for s in (-1, 1):
            H.bent("Dark", [(s * .20, .39, .02), (s * .29, .41, .02), (s * .295, .60, .02)], .014, 8, step=.03); H.soft("Black", (s * .295, .62, .02), (.06, .03, .25), .013)
    H.block(-.26, .26, -.28, .25, .48); H.info["seats"].append([0, .478, .02, 0])


@part
def komputer(H, layar="Layar"):
    """A screen, keyboard and mouse; the middle of the screen's foot at the origin."""
    H.soft("Dark", (0, .008, 0), (.24, .016, .17), .007); H.beam("Dark", (0, .01, -.03), (0, .24, -.035), .05, .02, R)
    with H.at(0, .30, 0, pitch=-4, solid=False):
        H.soft("Bodi", (0, 0, 0), (.54, .33, .03), .008, .4); H.box("Layar", -.255, .255, -.145, .150, .0151, .016); H.box("Chrome", -.012, .012, -.158, -.154, .0151, .016)
    H.soft("Bodi", (-.02, .010, .22), (.42, .018, .14), .006, .4); [H.box("Dark", -.215 + i * .0285, -.215 + i * .0285 + .024, .019, .023, .162 + j * .025, .162 + j * .025 + .020) for i in range(14) for j in range(4)]; H.box("Dark", -.12, .06, .019, .023, .262, .280); H.lump("Bodi", (.25, .014, .22), .058, .017, -np.pi / 2, 0, 1, 1, 0); H.hose("Bodi", [(.25, .010, .185), (.27, .006, .10), (.20, .006, -.02), (.05, .006, -.10)], .002)


@part
def telepon(H):
    H.soft("Dark", (0, .022, 0), (.20, .044, .19), .012); H.box("LayarHijau", .0, .08, .044, .0455, -.07, -.035); [H.box("LightGrey", .005 + i * .027, .023 + i * .027, .044, .047, -.018 + j * .024, -.002 + j * .024) for i in range(3) for j in range(4)]; H.bent("Dark", [(-.062, .064, -.095), (-.062, .078, -.04), (-.062, .078, .04), (-.062, .064, .095)], .016, 10, step=.02); [H.soft("Dark", (-.062, .055, z), (.046, .026, .05), .012) for z in (-.085, .085)]; H.bent("Dark", [(-.062, .05, .11), (-.09, .02, .14), (-.13, .006, .09), (-.12, .006, .0), (-.10, .02, -.02)], .004, 6, step=.01)


@part
def bendera_meja(H, h=.30):
    """The red and white flag on a small stand."""
    H.lathe("Panel", (0, 0, 0), [(0, 0), (0, .045), (.014, .042), (.02, .012), (.02, 0)], 20); H.rod("Brass", (0, .02, 0), (0, h, 0), .0035, 7); H.lump("Gold", (0, h + .004, 0), .012, .006, 0, 0, 1, 1, 0)
    for m, y0, y1 in (("MerahM", h - .055, h - .01), ("PutihM", h - .10, h - .055)):
        g = np.array([[(.004 + .15 * u, y - .03 * u ** 1.5, .010 * np.sin(u * 7)) for u in np.linspace(0, 1, 9)] for y in (y1, y0)]); p, t, n = skin(g)[:3]; H.put(m, turn_in(p, t, n, p[:, :2])); H.put(m, turn_in(p - n * .0006, t[:, ::-1], -n, p[:, :2]))


@part
def ordner(H, n=6, mats=("MerahM", "BiruM", "Kuning2", "Hijau2", "BiruM", "MerahM", "Oranye"), h=.31):
    """Lever arch files side by side, their backs to +z."""
    for i in range(n):
        x = (i - (n - 1) / 2) * .056; H.box(mats[i % len(mats)], x - .026, x + .026, 0, h, -.14, .13); H.box("KertasSurat", x - .022, x + .022, .012, h - .012, -.142, -.12); H.box("KertasSurat", x - .018, x + .018, h * .52, h * .86, .13, .1312); H.turned("Chrome", (x, h * .22, .129), F, [(.0, .010), (.003, .010), (.003, .006), (.0005, .006)], 14); [H.box("Dark", x - .013, x + .013, h * y, h * y + .003, .1312, .1316) for y in (.62, .70, .78)]


@part
def lemari_arsip(H, n=4, w=.47, d=.58):
    h = .06 + n * .315; a, b = w / 2, d / 2; H.box("Arsip", -a, a, .02, h, -b, b - .02); H.box("Dark", -a + .02, a - .02, 0, .02, -b + .02, b - .04)
    for i in range(n):
        y = .045 + i * .315; H.soft("Arsip", (0, y + .150, b - .01), (w - .02, .300, .022), .005, .5); H.box("KertasSurat", -.055, .055, y + .205, y + .245, b + .001, b + .0028); [H.box("Chrome", *q, b, b + .004) for q in ((-.06, .06, y + .245, y + .249), (-.06, .06, y + .201, y + .205))]; H.bent("Chrome", [(-.06, y + .15, b), (-.055, y + .148, b + .022), (.055, y + .148, b + .022), (.06, y + .15, b)], .005, 7, step=.02)
    H.turned("Chrome", (a - .05, h - .04, b), F, [(0, .010), (.006, .010), (.006, 0)], 14); H.block(-a, a, -b, b, h)


@part
def stempel(H, h=.095, tinta=False):
    H.box("KayuCap", -.028, .028, .006, .020, -.020, .020); H.box("TintaUngu" if tinta else "Dark", -.026, .026, 0, .006, -.018, .018); H.lathe("KayuCap", (0, .02, 0), [(0, .014), (.008, .010), (h * .32, .008), (h * .48, .015), (h * .66, .018), (h * .78, .012), (h * .80, 0)], 18)


@part
def bak_tinta(H, buka=True):
    H.soft("BiruKantor", (0, .008, 0), (.12, .016, .085), .004); H.box("TintaUngu", -.050, .050, .016, .0175, -.034, .034)
    if buka:
        with H.at(0, .016, -.042, pitch=-14, solid=False):
            H.soft("BiruKantor", (0, .044, -.004), (.12, .085, .012), .004)


@part
def rak_stempel(H, w=.52, d=.34, h=.86):
    a, b = w / 2, d / 2; [H.box("Steel", x - .012, x + .012, 0, h, z - .012, z + .012) for x in (-a, a) for z in (-b, b)]
    for i, y in enumerate((.14, .42, .70)):
        H.box("LightGrey", -a, a, y, y + .018, -b, b); [H.box("LightGrey", -a, a, y, y + .05, z - .004, z + .004) for z in (-b,)]
    for i in range(4):
        with H.at(-.18 + i * .12, .718, -.04 + .03 * (i % 2), solid=False):
            H.stempel(.095 + .02 * (i % 2))
    for x in (-.12, .12):
        with H.at(x, .438, .02, solid=False):
            H.bak_tinta()
    [H.soft("Map" if k % 2 else "KertasSurat", (x, .165 + k * .016, 0), (.21, .016, .28), .003) for x in (-.12, .12) for k in range(4)]; H.block(-a, a, -b, b, h)


def kop(k=0, w=340, h=480):
    """A letter with a letterhead of our own; its text is grey lines."""
    im = Image.new("RGB", (w, h), (248, 247, 242)); d = ImageDraw.Draw(im); d.regular_polygon((52, 52, 24), 8, fill=(196, 152, 60)); d.ellipse((40, 40, 64, 64), fill=(248, 247, 242)); d.text((w / 2 + 24, 38), "KANTOR KELURAHAN", (40, 44, 60), pt(20), "mm"); d.text((w / 2 + 24, 62), "SUKA MAKMUR", (40, 44, 60), pt(18), "mm"); d.line((24, 88, w - 24, 88), (40, 44, 60), 3); d.text((w / 2, 120), ("SURAT KETERANGAN", "SURAT TUGAS")[k % 2], (40, 44, 60), pt(18), "mm"); r = np.random.default_rng(k)
    for i in range(13):
        y = 156 + i * 18; d.line((34, y, 34 + (w - 68) * (1 if i % 5 != 4 else r.uniform(.4, .7)), y), (150, 152, 160), 3)
    d.ellipse((w - 136, h - 92, w - 72, h - 28), outline=(96, 84, 160), width=4); d.line((w - 130, h - 44, w - 96, h - 74, w - 80, h - 40, w - 44, h - 62), (50, 60, 120), 3); return im


@part
def surat(H, n=3, k=0):
    """A pile of letters."""
    for i in range(n):
        with H.at(.006 * (i % 2), i * .006, .004 * (i % 3), (3, -4, 2)[i % 3] * (i < n - 1), solid=False):
            H.box("KertasSurat", -.105, .105, 0, .006, -.148, .148)
    H.pic(f"surat {k % 2}", lambda: kop(k), (-.104, n * .006 + .0006, .147), R, .208, .294, B, rough=.8)


@part
def map_cokelat(H, n=2, tali=True):
    for i in range(n):
        H.soft("Map", (.004 * i, .012 + i * .022, 0), (.25, .022, .33), .004, .5)
    if tali:
        y = n * .022 + .002; H.box("KertasSurat", -.07, .07, y, y + .0008, -.11, -.05); [H.box("Dark", -.055, .055, y + .0008, y + .0012, z, z + .004) for z in (-.095, -.080, -.065)]; H.ribbon("MerahM", [(-.125, y - .01, .04), (-.12, y + .001, .04), (.12, y + .001, .04), (.127, y - .01, .04)], B, .010, .001); H.bent("MerahM", [(0, y + .003, .04), (.02, y + .006, .06), (.04, y + .003, .045), (0, y + .003, .04), (-.02, y + .006, .06), (-.04, y + .003, .045), (0, y + .003, .04)], .0018, 5, step=.01)


def kartu_(k=0):
    im = Image.new("RGB", (260, 390), (246, 247, 250)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 260, 74), (40, 82, 154)); d.text((130, 26), "KARTU PEGAWAI", (255, 255, 255), pt(24), "mm"); d.text((130, 54), "KELURAHAN SUKA MAKMUR", (214, 226, 244), pt(14), "mm"); d.rectangle((74, 96, 186, 236), (196, 208, 224)); d.ellipse((108, 116, 152, 170), (206, 166, 134)); d.pieslice((86, 176, 174, 296), 180, 360, ((166, 142, 96), (52, 84, 150))[k]); d.rectangle((74, 237, 186, 300), (246, 247, 250)); d.text((130, 264), ("BAGUS", "SARI")[k], (30, 40, 70), pt(32), "mm"); d.text((130, 298), "Staf Pelayanan", (90, 96, 112), pt(20), "mm"); [d.line((40, y, 220, y), (190, 194, 204), 4) for y in (330, 348)]; return im


@part
def tanda_pengenal(H, k=0, tali="Tali"):
    """An identity card on its lanyard, lying down."""
    H.soft("Clear", (0, .003, 0), (.062, .005, .092), .002); H.pic(f"kartu {k}", lambda: kartu_(k), (-.027, .0062, .042), R, .054, .081, B, rough=.4); H.box("Chrome", -.007, .007, .003, .006, -.062, -.044); H.ribbon(tali, [(0, .004, -.06), (-.03, .003, -.12), (-.07, .003, -.24), (-.05, .003, -.35), (.02, .003, -.37), (.07, .004, -.28), (.04, .006, -.16), (0, .006, -.06)], UP, .002, .012)


@part
def lencana(H, k=0):
    """Pins of our own design: 0 a sun with wings, 1 a wreath, 2 a name plate."""
    if k == 2:
        H.box("Dark", -.040, .040, 0, .003, -.010, .010); H.pic("papan nama", lambda: nama_(), (-.038, .0035, .009), R, .076, .018, B, rough=.3); return
    if k == 0:
        H.solid("Gold", Polygon([((.013 if i % 2 else .020) * np.cos(a), (.013 if i % 2 else .020) * np.sin(a)) for i, a in enumerate(np.linspace(0, 2 * np.pi, 24, endpoint=False))]), (0, .0, 0), R, B, .003, back=True); H.disc("MerahM", 0, .003, 0, .008, .0015, 18)
        for s in (-1, 1):
            [H.beam("Gold", (s * .014, .0015, -.004 + i * .006), (s * (.040 - .006 * i), .0015, -.016 + i * .010), .005, .002, UP) for i in range(4)]
    else:
        for s in (-1, 1):
            for i in range(9):
                a = -1.3 + i * .32; H.lump("Gold", (s * .022 * np.cos(a), .002, -.022 * np.sin(a)), .012, .0026, (a + 1.2) * s, 0, .8, 1, 0)
        H.disc("Gold", 0, .001, 0, .008, .002, 20)


def nama_():
    im = Image.new("RGB", (380, 90), (44, 40, 36)); d = ImageDraw.Draw(im); d.rectangle((5, 5, 374, 84), outline=(212, 172, 80), width=4); d.text((190, 46), "BAGUS", (232, 196, 104), pt(52), "mm"); return im


@part
def tas_kerja(H, w=.40, h=.28, d=.10):
    H.soft("KulitGelap", (0, h / 2, 0), (w, h, d), .018, .4); H.soft("KulitGelap", (0, h * .70, d * .45), (w * .99, h * .60, .022), .010, .4); H.bent("KulitGelap", [(-.07, h - .004, 0), (-.06, h + .05, 0), (.06, h + .05, 0), (.07, h - .004, 0)], .010, 9, step=.02); [(H.box("KulitGelap", x - .014, x + .014, h * .22, h * .52, d * .55, d * .58), H.box("Brass", x - .016, x + .016, h * .34, h * .46, d * .57, d * .62)) for x in (-.11, .11)]; H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def mesin_absen(H):
    """A fingerprint clock standing on a table."""
    with H.at(0, .0, 0, pitch=-20, solid=False):
        H.soft("Dark", (0, .085, .02), (.20, .15, .045), .014); H.box("Bodi", -.088, .088, .018, .152, .042, .0445); H.box("LayarHijau", -.078, .012, .085, .142, .0445, .046); [H.box("LightGrey", .026 + i * .018, .040 + i * .018, .050 + j * .023, .066 + j * .023, .0445, .0475) for i in range(3) for j in range(4)]; H.soft("Black", (-.035, .046, .046), (.05, .050, .012), .008); H.box("LayarHijau", -.047, -.023, .034, .058, .052, .0532)
    H.box("Dark", -.07, .07, 0, .02, -.06, .02); H.block(-.1, .1, -.07, .06, .16)


@part
def kotak_kue(H, w=.18, d=.14):
    """A box of meeting snacks, its lid open."""
    a, b = w / 2, d / 2; H.tub("Card", 0, 0, 0, w, d, .05, .99, .002)
    with H.at(0, .05, -b, pitch=-24, solid=False):
        H.box("Card", -a, a, 0, d, -.002, 0); H.box("Card", -a, a, d - .002, d, 0, .02)
    for i, (x, z, m) in enumerate(((-.045, -.02, "Lime"), (.0, -.025, "Pink"), (.045, -.02, "Lime"), (-.04, .032, "Pancake"))):
        H.lump(m, (x, .030, z), .042, .019, i, 0, 1, i, .05)
    H.soft("Bread", (.03, .022, .034), (.07, .036, .04), .012)


@part
def teh_cangkir(H):
    H.lathe("Keramik", (0, 0, 0), [(0, 0), (0, .035), (.004, .040), (.014, .068), (.016, .066), (.007, .038), (.006, 0)], 30); H.lathe("Keramik", (0, .006, 0), [(0, 0), (0, .020), (.004, .024), (.030, .036), (.058, .040), (.058, .038), (.030, .033), (.006, .020)], 28); H.lathe("Tea", (0, .054, 0), [(0, .0365), (.001, 0)], 24); H.bent("Keramik", [(.038, .050, 0), (.058, .048, 0), (.058, .026, 0), (.034, .022, 0)], .0035, 7, step=.006); H.rod("Steel", (-.05, .016, .035), (.05, .016, .042), .0022, 6)


@part
def air_gelas(H):
    H.lathe("Clear", (0, 0, 0), [(0, 0), (0, .026), (.075, .034)], 20); H.lathe("WaterBlue", (0, .003, 0), [(0, 0), (0, .025), (.066, .033), (.066, 0)], 20); H.disc("PlastikBiru", 0, .075, 0, .035, .001, 20)


# --- a burglar and what keeps him out ---------------------------------------------------------------------------------------------------
@part
def linggis(H, l=.72):
    H.bent("BajaGelap", [(-l / 2, .010, .0), (-l * .40, .012, 0), (l * .30, .012, 0), (l * .44, .012, -.02), (l * .48, .012, -.07), (l * .43, .012, -.12), (l * .36, .012, -.125)], .011, 6, step=.02); H.beam("BajaGelap", (-l / 2 - .05, .016, 0), (-l / 2 + .01, .010, 0), .030, .008, F); H.beam("BajaGelap", (l * .37, .012, -.125), (l * .28, .012, -.105), .030, .008, UP)


@part
def set_pencongkel(H, w=.24, d=.17):
    """Thin picks in an opened leather roll."""
    H.soft("KulitCoklat", (0, .004, 0), (w, .008, d), .003, .5); H.soft("KulitCoklat", (0, .010, d * .22), (w - .01, .008, d * .46), .003, .5)
    for i in range(7):
        x = -w / 2 + .025 + i * .032; H.rod("Reel", (x, .011, .05), (x, .011, -.05), .0022, 6); H.beam("Reel", (x, .011, -.05), (x + (.010 if i % 2 else -.006), .011, -.066), .003, .002, UP); H.box("Panel", x - .0012, x + .0012, .014, .0145, .005, d * .44)
    H.ribbon("KulitCoklat", [(w / 2, .006, .02), (w / 2 + .05, .004, .03), (w / 2 + .10, .003, .01)], (0, 0, 1), .012, .002)


@part
def gunting_beton(H, l=.62):
    for s in (-1, 1):
        H.bent("MerahAlat", [(-.02, .014, s * .012), (-l * .25, .014, s * .042), (-l * .60, .014, s * .055)], .012, 9, step=.04); H.turned("Black", (-l * .60, .014, s * .055), (-1, 0, s * .06), [(0, .0145), (.02, .016), (l * .20, .015), (l * .21, 0)], 12); H.beam("BajaGelap", (-.06, .014, s * .020), (.045, .014, s * .014), .030, .016, UP); H.solid("BajaGelap", Polygon([(.03, s * .002), (.04, s * .030), (.085, s * .032), (.135, s * .010), (.130, s * .003), (.07, s * .006)]).buffer(0), (0, .006, 0), R, B, .016, back=True)
    [H.turned("Chrome", (x, .002, z), UP, [(0, 0), (0, .008), (.026, .008), (.026, 0)], 12) for x, z in ((.045, .012), (.045, -.012), (-.045, .018), (-.045, -.018))]


@part
def senter(H, l=.19, tali=True):
    H.turned("Dark", (-l / 2, .022, 0), R, [(0, 0), (0, .014), (.004, .016), (l * .62, .016), (l * .72, .022), (l * .96, .023), (l, .021), (l, .018)], 22); [H.turned("Black", (-l / 2 + x, .022, 0), R, [(0, .0168), (.008, .0168)], 20) for x in np.linspace(.02, l * .5, 5)]; H.turned("Lampu5", (l / 2 - .002, .022, 0), R, [(0, .019), (.001, 0)], 20); H.soft("MerahM", (-l * .02, .039, 0), (.018, .006, .010), .003)
    if tali:
        H.bent("Black", [(-l / 2, .022, 0), (-l * .62, .008, .02), (-l * .70, .003, .07), (-l * .50, .003, .09), (-l * .45, .003, .04), (-l * .53, .012, .004)], .0022, 5, step=.01)


@part
def obeng(H, l=.20, mat="MerahAlat"):
    H.turned(mat, (-l * .5, .013, 0), R, [(0, 0), (0, .010), (.01, .013), (l * .30, .011), (l * .40, .013), (l * .42, .007), (l * .42, 0)], 8); H.rod("Chrome", (-l * .10, .013, 0), (l * .46, .013, 0), .0034, 8); H.beam("Chrome", (l * .45, .013, 0), (l * .5, .013, 0), .008, .002, UP)


@part
def kunci_inggris(H, l=.21):
    H.solid("Chrome", Polygon([(-l / 2, -.010), (l * .22, -.012), (l * .30, -.030), (l * .44, -.030), (l * .50, -.014), (l * .36, -.010), (l * .33, .002), (l * .35, .012), (l * .48, .020), (l * .42, .030), (l * .30, .026), (l * .20, .012), (-l / 2, .010)]).buffer(.002), (0, .004, 0), R, B, .010, back=True); H.turned("Dark", (l * .24, .009, -.008), F, [(0, .006), (.014, .006)], 10); H.disc("BajaGelap", -l * .43, .0041, 0, .005, .0101, 12)


@part
def pemotong_kaca(H, l=.16):
    H.turned("KayuCap", (-l / 2, .011, 0), R, [(0, 0), (0, .008), (.01, .011), (l * .5, .009), (l * .62, .010), (l * .64, .005), (l * .64, 0)], 12); H.beam("Brass", (l * .10, .011, 0), (l * .40, .011, 0), .012, .007, UP); H.turned("Steel", (l * .44, .012, -.002), F, [(0, 0), (0, .012), (.004, .012), (.004, 0)], 22)


@part
def karung_jarahan(H, r=.17, h=.42):
    """A full sack tied at the neck."""
    a = np.linspace(0, 2 * np.pi, 33); g = np.array([np.stack([k * r * np.cos(a) * (1 + w * np.cos(5 * a + y * 9)), 0 * a + y * h, k * r * .92 * np.sin(a) * (1 + w * np.cos(5 * a + y * 9))], 1) for y, k, w in ((0, .02, 0), (.0, .80, .02), (.12, 1.02, .03), (.35, 1.04, .03), (.55, .84, .04), (.72, .48, .07), (.78, .30, .08), (.82, .32, .10), (.92, .50, .16), (1.0, .60, .20), (.985, .52, .20), (.86, .05, 0))]); p, t, n = skin(g)[:3]
    if (n[33 * 3:33 * 6, 0] * p[33 * 3:33 * 6, 0]).sum() < 0:
        t, n = t[:, ::-1], -n
    H.put("Burlap", turn_in(p, t, n, np.stack([np.tile(a / (2 * np.pi) * 3, len(g)), p[:, 1] * 3.5], 1))); H.coil("Rope", 0, h * .77, 0, r * .30, .006, 3, .02); [H.bent("Rope", [(s * .01, h * .78, r * .30), (s * .05, h * .72, r * .5), (s * .06, h * .55, r * .92)], .005, 6, step=.02) for s in (-1, 1)]; H.block(-r, r, -r, r, h)


@part
def brankas(H, w=.50, h=.60, d=.50):
    """A steel safe with a dial; its door on a node."""
    a, b = w / 2, d / 2; H.soft("BajaBrankas", (0, .03 + (h - .03) / 2, -.02), (w, h - .03, d - .04), .014, .5); [H.box("Dark", x - .03, x + .03, 0, .03, z - .03, z + .03) for x in (-a + .06, a - .06) for z in (-b + .06, b - .08)]; H.soft("BajaBrankas", (0, .03 + (h - .03) / 2, b - .035), (w - .08, h - .11, .05), .008, .5); H.box("BajaGelap", -a + .032, a - .032, .075, h - .045, b - .0405, b - .0395); y = h * .62
    H.turned("BajaGelap", (.02, y, b - .012), F, [(0, 0), (0, .055), (.008, .055), (.010, .050), (.010, 0)], 32); H.turned("Chrome", (.02, y, b - .002), F, [(0, .046), (.004, .046), (.006, .030), (.022, .026), (.026, .022), (.026, 0)], 30); [H.beam("Black", (.02 + .036 * np.cos(q), y + .036 * np.sin(q), b + .0035), (.02 + .044 * np.cos(q), y + .044 * np.sin(q), b + .0035), .002, .001, F) for q in np.linspace(0, 2 * np.pi, 30, endpoint=False)]
    H.turned("Chrome", (.02, h * .36, b - .012), F, [(0, 0), (0, .022), (.008, .020), (.012, .010), (.030, .010), (.030, 0)], 20); H.beam("Chrome", (.02, h * .36, b + .016), (.02 + .08, h * .36 - .045, b + .016), .018, .010, F); H.disc("BajaGelap", 0, 0, 0, .001, .001, 6); [H.rod("BajaGelap", (-a + .028, y0, b - .012), (-a + .028, y0 + .09, b - .012), .013, 12) for y0 in (.12, h - .20)]; H.turned("Brass", (.12, y, b - .012), F, [(0, 0), (0, .012), (.004, .012), (.004, 0)], 14); H.block(-a, a, -b, b, h)


@part
def cctv(H, tiang=.0):
    """A camera on its wall arm; the wall plate's back at the origin, looking to +z and down."""
    H.soft("PutihE", (0, 0, .010), (.09, .12, .020), .006); H.bent("PutihE", [(0, .0, .02), (0, -.005, .08), (0, .035, .12)], .014, 10, step=.02)
    with H.at(0, .075, .13, pitch=14, solid=False):
        H.turned("PutihE", (0, 0, -.08), F, [(0, 0), (0, .036), (.006, .040), (.18, .040), (.19, .038), (.19, .030), (.175, .030)], 26); H.turned("Bodi", (0, 0, .094), F, [(0, .031), (.001, 0)], 24); H.turned("Black", (0, 0, .095), F, [(0, .014), (.006, .013), (.006, 0)], 18); H.disc("Black", 0, 0, 0, .001, .001, 6); [H.lump("MerahM", (.022 * np.cos(q), .022 * np.sin(q), .096), .004, .002, 0, 0, 1, 1, 0) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)]; H.solid("PutihE", Polygon([(-.050, -.10), (.050, -.10), (.050, .15), (-.050, .15)]), (0, .044, 0), R, F, .004, back=True); [H.box("PutihE", s * .050 - .002, s * .050 + .002, .028, .046, -.10, .15) for s in (-1, 1)]
    H.hose("Bodi", [(0, .06, .05), (.03, -.03, .05), (.04, -.12, .02), (.03, -.24, .012)], .005)


@part
def rantai(H, n=22, r=.11):
    """A closed chain lying in a ring."""
    for i in range(n):
        q = i * 2 * np.pi / n; k = r * (1 + .12 * np.sin(3 * q)); t = np.linspace(0, 2 * np.pi, 13); c = np.array([k * np.cos(q), .010, k * .75 * np.sin(q)]); u = unit(np.array([[-np.sin(q), 0, .75 * np.cos(q)]]))[0]; v = UP if i % 2 else unit(np.cross(u, UP)[None])[0]; H.bent("Reel", c + .020 * np.cos(t)[:, None] * u + .011 * np.sin(t)[:, None] * np.asarray(v) * (.75 if i % 2 else 1), .0032, 6, step=.008)


@part
def lampu_sensor(H):
    """Two lamps and their motion eye; the plate's back at the origin."""
    H.soft("Dark", (0, 0, .015), (.10, .14, .030), .010)
    for s in (-1, 1):
        H.bent("Dark", [(s * .03, .04, .03), (s * .07, .08, .05), (s * .10, .10, .06)], .008, 8, step=.015)
        with H.at(s * .115, .115, .075, s * 16, pitch=12, solid=False):
            H.soft("Dark", (0, 0, 0), (.15, .11, .045), .010); H.box("Lampu5", -.060, .060, -.040, .040, .0226, .024)
    H.soft("PutihE", (0, -.085, .035), (.075, .065, .05), .014); H.lump("PutihE", (0, -.088, .058), .050, .022, 0, 0, 1, 1, 0)


@part
def lonceng_alarm(H, r=.095):
    H.soft("MerahAlat", (0, -.02, .012), (.13, .24, .024), .010); H.turned("MerahAlat", (0, 0, .03), F, [(0, 0), (0, r * .4), (.002, r), (.010, r), (.030, r * .93), (.045, r * .66), (.052, .0)], 36); H.turned("Chrome", (0, 0, .08), F, [(0, .010), (.008, .010), (.010, 0)], 12); H.box("Dark", -.018, .018, -r - .035, -r - .01, .02, .045); H.rod("Chrome", (0, -r - .012, .045), (0, -r + .012, .055), .004, 6)


@part
def tombol_alarm(H):
    H.soft("MerahAlat", (0, 0, .016), (.09, .13, .032), .008); H.box("PutihM", -.034, .034, .028, .048, .0321, .033); H.turned("Black", (0, -.012, .032), F, [(0, 0), (0, .016), (.008, .014), (.008, 0)], 16)


@part
def kotak_perhiasan(H, w=.20, d=.13, h=.075):
    a, b = w / 2, d / 2; H.tub("KayuCap", 0, 0, 0, w, d, h, 1., .008); H.box("Beludru", -a + .009, a - .009, .010, h - .030, -b + .009, b - .009)
    with H.at(0, h, -b, pitch=-28, solid=False):
        H.box("KayuCap", -a, a, 0, d, -.022, 0); H.box("Beludru", -a + .010, a - .010, .010, d - .010, 0, .002)
    r = np.random.default_rng(3); t = np.linspace(0, 2 * np.pi, 26); [H.lump("Bantal", (-.03 + .05 * np.cos(q) * (1 + .3 * np.sin(2 * q)), h - .025, .0 + .032 * np.sin(q)), .009, .0045, 0, 0, 1, 1, 0) for q in t]
    for i in range(4):
        q = np.linspace(0, 2 * np.pi, 15); x, z = .02 + .018 * i, .02 - .014 * (i % 3); H.bent("Gold", np.stack([x + .010 * np.cos(q), h - .028 + .006 * (i % 2) + .003 * np.sin(q), z + .010 * np.sin(q)], 1), .0016, 6, step=.004)
    H.box("Brass", -.012, .012, h * .4, h * .75, b, b + .003); [H.box("Brass", s * (a - .006) - .008, s * (a - .006) + .008, 0, .02, b - .012, b + .002) for s in (-1, 1)]


@part
def jam_meja(H, h=.19):
    """A wooden mantel clock."""
    w = h * .82; t = np.linspace(0, np.pi, 19); H.solid("KayuCap", Polygon([(-w * .42, .015), *np.stack([-w * .42 * np.cos(t), h * .55 + w * .42 * np.sin(t)], 1), (w * .42, .015)]), (0, 0, -.035), R, UP, .07, back=True); H.box("KayuCap", -w / 2, w / 2, 0, .018, -.045, .045)
    with H.at(0, h * .55, .0352, solid=False):
        H.turned("Brass", (0, 0, 0), F, [(0, w * .36), (.005, w * .36), (.004, w * .32)], 32); H.dial_bulat("jam dinding", jam_, w * .325, .003)
    H.lump("Brass", (0, h * .55 + w * .42 + .006, 0), .016, .007, 0, 0, 1, 1, 0)


# --- for the car ------------------------------------------------------------------------------------------------------------------------
@part
def plat(H, putih=False, words="B 0012 KU", w=.43, h=.135):
    """A number plate leaning back a little; numbers starting with 00 belong to nobody."""
    k = "putih" if putih else "hitam"
    def draw():
        im = Image.new("RGB", (860, 270), (244, 244, 242) if putih else (28, 28, 32)); d = ImageDraw.Draw(im); c = (24, 24, 28) if putih else (240, 240, 238); d.rounded_rectangle((10, 10, 850, 260), 22, outline=c, width=7); d.text((430, 112), words, c, pt(150), "mm"); d.text((430, 222), "00 . 31", c, pt(44), "mm")
        if putih:
            d.rectangle((17, 238, 843, 252), (46, 96, 176))
        return im
    with H.at(0, 0, 0, pitch=-24, solid=False):
        H.soft("Reel", (0, h / 2, 0), (w, h, .004), .002); H.pic(f"plat {k} {words}", draw, (-w / 2, 0, .0024), R, w, h, rough=.4); H.box("Dark", -.04, .04, 0, h * .6, -.012, -.003)
    H.beam("Dark", (0, h * .5, -.06), (0, 0, -.12), .03, .004, R)


@part
def talang(H, l=.78, bow=.10, mat="KacaTalang"):
    """A dark window rain guard, lying on its edge."""
    t = np.linspace(0, 1, 21); g = np.array([np.stack([-l / 2 + l * t, .002 + bow * np.sin(np.pi * np.clip(t * .85 + .02, 0, 1)) ** .8 * 0 + y, z - bow * np.sin(np.pi * (t * .8)) ** 1. * 1.], 1) for y, z in ((0, .055), (.014, .040), (.022, .012), (.020, 0))]); p, k, n = skin(g)[:3]; H.put(mat, turn_in(p, k, n, p[:, [0, 2]])); H.put(mat, turn_in(p - n * .002, k[:, ::-1], -n, p[:, [0, 2]]))


LOOK["KacaTalang"] = _flat((40, 42, 48), .15, coat=.6)


@part
def boks_atap(H, l=1.25, w=.56, h=.26):
    """A roof box on its two bars, its nose at -x."""
    t = np.linspace(0, 2 * np.pi, 41); y0 = .13; rows = []
    for k, y in ((.02, y0), (.93, y0), (1., y0 + .03), (1.0, y0 + h * .36), (.985, y0 + h * .38), (.985, y0 + h * .42), (.97, y0 + h * .50), (.88, y0 + h * .80), (.62, y0 + h * .97), (.02, y0 + h)):
        c, e = np.cos(t), np.sin(t); rows.append(np.stack([k * l / 2 * np.sign(c) * np.abs(c) ** .45, y - .07 * k * np.clip(-c, 0, 1) * (y - y0) / h, k * w / 2 * np.sign(e) * np.abs(e) ** .55 * (1 - .12 * np.clip(-c, 0, 1))], 1))
    p, k, n = skin(np.array(rows))[:3]
    if (n[:, 1] * (p[:, 1] - y0 - h * .4)).sum() < 0:
        k, n = k[:, ::-1], -n
    H.put("KarbonAbu", turn_in(p, k, n, p[:, [0, 2]])); H.bent("Black", rows[4][:, :] * [1.002, 1, 1.002], .004, 6, step=.04)
    for x in (-.30, .30):
        H.box("Black", x - .025, x + .025, .10, .128, -w * .62, w * .62)
        for s in (-1, 1):
            H.soft("Black", (x, .06, s * w * .60), (.07, .10, .05), .012); H.box("Rubber", x - .045, x + .045, 0, .014, s * w * .60 - .04, s * w * .60 + .04)
    H.box("Chrome", -.03, .03, y0 + h * .34, y0 + h * .44, w * .497, w * .503); H.block(-l / 2, l / 2, -w / 2, w / 2, y0 + h)


@part
def tirai_kaca(H, w=.95, h=.50):
    """A folded sunshade of silver foil, standing like a fan."""
    n = 8; g = np.array([[(-w / 2 + w * i / n, y, (.035 if i % 2 else -.035)) for i in range(n + 1)] for y in np.linspace(.0, h, 3)]); 
    for i in range(n):
        q = g[:, i:i + 2]; p, t, m = skin(q)[:3]; H.put("FoilPerak", turn_in(p, t, m, p[:, :2] * 4))
    [H.bent("Dark", g[j], .005, 6, step=.2) for j in (0, 2)]; [H.bent("Dark", g[:, i], .005, 6, step=.2) for i in (0, n)]; [H.lump("Clear", (0, y, .05), .04, .018, 0, 0, 1, 1, 0) for y in (h - .03,)]


@part
def tongkat_tol(H, l=.36):
    """A toll card on its stick."""
    H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .035), (.010, .032), (.014, .010), (.014, 0)], 20); H.rod("Chrome", (0, .01, 0), (0, l, 0), .005, 8); H.soft("Dark", (0, l + .02, 0), (.10, .068, .010), .004); H.pic("kartu jalan", lambda: tol_(), (-.043, l - .008, .0055), R, .086, .055)


def tol_():
    im = Image.new("RGB", (344, 220), (44, 104, 180)); d = ImageDraw.Draw(im); d.polygon([(0, 220), (130, 60), (214, 60), (344, 220)], (70, 78, 92)); [d.polygon([(172 - w, y), (172 + w, y), (172 + w * 1.3, y + 26), (172 - w * 1.3, y + 26)], (240, 240, 240)) for w, y in ((4, 80), (6, 124), (9, 174))]; d.text((172, 32), "KARTU JALAN", (255, 255, 255), pt(38), "mm"); return im


@part
def dudukan_hp(H):
    H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .038), (.012, .034), (.018, .016), (.018, 0)], 22); H.bent("Dark", [(0, .015, 0), (0, .06, -.012), (0, .095, 0)], .008, 8, step=.02)
    with H.at(0, .125, .012, pitch=-14, solid=False):
        H.soft("Bodi", (0, 0, 0), (.074, .15, .010), .004, .4); H.box("BiruE", -.033, .033, -.068, .068, .0051, .0056); [H.soft("Dark", (s * .041, -.01, .002), (.010, .05, .020), .004) for s in (-1, 1)]; H.box("Dark", -.03, .03, -.05, .05, -.014, -.005)


@part
def pewangi(H):
    """A bottle shaped air freshener on a string."""
    H.solid("Oranye", Polygon([(-.030, 0), (.030, 0), (.034, .02), (.032, .055), (.012, .070), (.012, .082), (-.012, .082), (-.012, .070), (-.032, .055), (-.034, .02)]).buffer(.003), (0, .003, 0), R, B, .006, back=True); H.box("Cream", -.024, .024, .0091, .0096, -.044, -.018); H.box("KayuCap", -.014, .014, .003, .011, -.100, -.083); H.bent("Rope", [(0, .007, -.10), (-.02, .004, -.14), (0, .004, -.18), (.02, .004, -.14), (0, .007, -.10)], .0014, 5, step=.01)


@part
def kunci_setir(H, l=.50):
    H.turned("MerahAlat", (-l / 2, .020, 0), R, [(0, 0), (0, .014), (.004, .016), (l * .62, .016), (l * .62, 0)], 16); H.turned("Black", (-l / 2, .020, 0), R, [(.005, .0175), (.11, .0175)], 14); H.rod("Chrome", (l * .1, .020, 0), (l * .5, .020, 0), .009, 12); [H.bent("MerahAlat", [(x, .020, 0), (x + .005, .020, s * .035), (x + e * .045, .020, s * .045), (x + e * .060, .020, s * .030)], .009, 8, step=.012) for x, e in ((l * .06, -1), (l * .48, 1)) for s in ((1,) if e < 0 else (1, -1))]; H.soft("Dark", (l * .10, .022, 0), (.07, .042, .045), .010); H.turned("Brass", (l * .10, .022, .022), F, [(0, 0), (0, .009), (.003, .009), (.003, 0)], 12)


@part
def roda_mobil(H, r=.31, w=.20, lay=False):
    """A spare wheel standing up, its face to +z."""
    def isi(H):
        g = [(-w / 2, r * .62), (-w / 2, r * .90), (-w * .42, r * .985), (-w * .20, r), (w * .20, r), (w * .42, r * .985), (w / 2, r * .90), (w / 2, r * .64), (w * .40, r * .60), (-w * .40, r * .60), (-w / 2, r * .62)]; H.turned("Tyre", (0, r, 0), F, g, 44); H.turned("Roda", (0, r, 0), F, [(w * .36, r * .645), (w * .42, r * .63), (w * .40, r * .59), (w * .0, r * .55), (-w * .4, r * .56)], 40); H.turned("BajaGelap", (0, r, 0), F, [(-w * .05, r * .56), (-w * .06, 0)], 30)
        for i in range(5):
            q = i * 2 * np.pi / 5 + np.pi / 2; d = np.array([np.cos(q), np.sin(q), 0]); e = np.array([-np.sin(q), np.cos(q), 0]); [H.beam("Roda", (0, r, w * .34) + d * r * .10 + e * s * r * .05, (0, r, w * .36) + d * r * .60 + e * s * r * .13, .030, .040, F) for s in (-1, 1)]; H.turned("BajaGelap", (0, r, w * .33) + (d * np.cos(.63) + e * np.sin(.63)) * r * .16, F, [(0, 0), (0, .009), (.02, .009), (.02, 0)], 6)
        H.turned("Roda", (0, r, w * .28), F, [(0, r * .24), (.03, r * .22), (.034, 0)], 26)
        [H.beam("Tyre", (r * 1.004 * np.cos(q), r + r * 1.004 * np.sin(q), z), (r * 1.004 * np.cos(q + .05), r + r * 1.004 * np.sin(q + .05), z + s * w * .30), .010, .006, (np.cos(q), np.sin(q), 0)) for s, z in ((1, w * .05), (-1, -w * .05)) for q in np.linspace(0, 2 * np.pi, 44, endpoint=False)]
    isi(H); H.block(-r, r, -w / 2, w / 2, 2 * r)


@part
def kabel_jumper(H):
    for k, (m, o) in enumerate((("MerahAlat", 0), ("Black", .016))):
        t = np.linspace(0, 4 * np.pi, 40); c = np.stack([.13 * np.cos(t) + .0 * t, .008 + .012 * (t > 2 * np.pi) + o * .5, .10 * np.sin(t)], 1); H.bent(m, np.vstack([[(-.24, .012, .13 + o * 4)], [(-.12, .010, .11 + o)], c * [1 - o * 2, 1, 1 - o * 2], [(.20, .012, .09 + o * 2)], [(.27, .012, .10 + o * 5)]]), .0058, 7, step=.02)
        for x, z, a in ((-.24, .13 + o * 4, 200), (.27, .10 + o * 5, -20)):
            with H.at(x, 0, z, a, solid=False):
                [H.beam(m, (0, .014, s * .008), (.055, .014, s * .013), .014, .008, UP) for s in (-1, 1)]; [H.beam("Copper", (.055, .014, s * .013), (.10, .014, s * .002), .012, .004, UP) for s in (-1, 1)]; H.rod("Chrome", (.052, .008, 0), (.052, .020, 0), .007, 10)


@part
def dongkrak_buaya(H, l=.52):
    """A floor jack, its saddle at +x."""
    [H.solid("BajaGelap", Polygon([(-l / 2, .035), (-l * .36, .11), (-l * .1, .12), (l / 2, .06), (l / 2, .025), (-l / 2, .025)]), (0, 0, s * .075 - .004), R, UP, .008, back=True) for s in (-1, 1)]; H.rod("BajaGelap", (l * .46, .038, -.13), (l * .46, .038, .13), .010, 8); H.rod("BajaGelap", (-l * .44, .045, -.12), (-l * .44, .045, .12), .010, 8); [H.turned("Black", (x, r, s * .125 - .014), F, [(0, 0), (0, r), (.028, r), (.028, 0)], 20) for x, r in ((l * .46, .038), (-l * .44, .045)) for s in (-1, 1)]; H.beam("BajaGelap", (-l * .20, .07, 0), (l * .36, .20, 0), .070, .035, UP); H.lathe("Black", (l * .37, .205, 0), [(0, 0), (0, .035), (.010, .042), (.022, .042), (.018, .034), (.016, 0)], 20); H.turned("KarbonAbu", (-l * .42, .075, 0), R, [(0, 0), (0, .038), (.16, .038), (.16, 0)], 18); H.rod("BajaGelap", (-l * .40, .10, 0), (-l * .72, .66, 0), .012, 10); H.rod("Black", (-l * .72 + .023, .62, 0), (-l * .78, .765, 0), .018, 12); H.block(-l / 2, l / 2, -.13, .13, .24)


@part
def dongkrak_botol(H, h=.21):
    H.box("BajaGelap", -.055, .055, 0, .016, -.055, .055); H.lathe("BajaGelap", (0, .016, 0), [(0, .042), (h * .55, .040), (h * .60, .030), (h * .64, .026), (h * .64, 0)], 20); H.lathe("Chrome", (0, h * .68, 0), [(0, .016), (h * .20, .016), (h * .20, .022), (h * .28, .022), (h * .28, 0)], 16); H.turned("BajaGelap", (.045, .05, 0), (.8, .6, 0), [(0, 0), (0, .012), (.05, .012), (.05, 0)], 12); H.block(-.06, .06, -.06, .06, h)


@part
def segitiga(H, s=.42):
    """A warning triangle on its foot."""
    h = s * .87; H.solid("MerahAlat", Polygon([(-s / 2, 0), (s / 2, 0), (0, h)]).buffer(.012).difference(Polygon([(-s / 2 + .10, .052), (s / 2 - .10, .052), (0, h - .115)])), (0, .05, 0), R, UP, .010, back=True, side="MerahAlat"); H.solid("Oranye", Polygon([(-s / 2 + .10, .052), (s / 2 - .10, .052), (0, h - .115)]).difference(Polygon([(-s / 2 + .145, .078), (s / 2 - .145, .078), (0, h - .165)])), (0, .05, .002), R, UP, .006, back=True); H.box("Dark", -.13, .13, .02, .045, -.004, .014); [H.beam("Dark", (x, .03, .005), (x, .004, .005 + z), .022, .005, R) for x in (-.10, .10) for z in (-.11, .11)]


@part
def kunci_palang(H, l=.36):
    for q in (.785, 2.356):
        d = np.array([np.cos(q), 0, np.sin(q)]); H.rod("Chrome", -d * l / 2 + [0, .016 + (.004 if q > 1 else 0), 0], d * l / 2 + [0, .016 + (.004 if q > 1 else 0), 0], .009, 10); [H.turned("Chrome", d * s * (l / 2 - .02) + [0, .018, 0], d * s, [(0, .010), (.005, .016), (.034, .016), (.034, .011), (.02, .011)], 12) for s in (-1, 1)]


@part
def apar(H, h=.36, r=.050):
    """A small fire extinguisher."""
    H.lathe("MerahAlat", (0, 0, 0), [(0, 0), (0, r * .92), (.01, r), (h * .70, r), (h * .80, r * .72), (h * .84, r * .32), (h * .86, r * .32)], 26); H.lathe("Brass", (0, h * .86, 0), [(0, .014), (.03, .014), (.03, 0)], 14); [H.beam("Dark", (-.01, h * y, 0), (.075, h * z, 0), .020, .006, UP) for y, z in ((.95, .93), (.97, 1.03))]; H.turned("White", (0, h * .90, .012), F, [(0, 0), (0, .013), (.008, .013), (.008, 0)], 16); H.hose("Black", [(-.014, h * .9, 0), (-.05, h * .85, 0), (-r - .014, h * .6, 0), (-r - .012, h * .25, 0)], .007); H.turned("Black", (-r - .012, h * .25, 0), (0, -1, 0), [(0, .008), (.05, .014), (.05, .010)], 12); H.pic("apar", lambda: apar_(), (-.034, h * .22, r * 1.005), R, .068, h * .34)


def apar_():
    im = Image.new("RGB", (200, 340), (244, 242, 236)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 200, 60), (190, 40, 36)); d.text((100, 30), "PEMADAM", (255, 255, 255), pt(34), "mm")
    for i, t in enumerate(("Tarik pin", "Arahkan", "Tekan", "Sapukan")):
        d.text((100, 96 + i * 62), f"{i + 1}. {t}", (50, 50, 54), pt(32), "mm")
    return im


@part
def tas_alat(H, w=.36, h=.20, d=.19):
    H.soft("MerahAlat", (0, h * .5, 0), (w, h, d), .03, .4); H.soft("Dark", (0, .035, 0), (w + .006, .07, d + .006), .02, .4); H.soft("Dark", (0, h * .52, d / 2), (w * .6, h * .5, .03), .012); [H.bent("Dark", [(-.07, h * .5, s * d * .5), (-.07, h, s * d * .36), (-.05, h + .08, s * .02), (.05, h + .08, s * .02), (.07, h, s * d * .36), (.07, h * .5, s * d * .5)], .009, 8, step=.03) for s in (-1, 1)]; H.box("Chrome", -w * .42, w * .42, h - .004, h + .003, -.005, .005); H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def jeriken_besi(H, w=.30, h=.40, d=.13):
    """A steel fuel can."""
    H.soft("MerahAlat", (0, h * .46, 0), (w, h * .92, d), .028, .4)
    for s in (-1, 1):
        [H.beam("MerahAlat", (-x * w * .34, h * .16, s * d / 2), (x * w * .34, h * .74, s * d / 2), .018, .008, F) for x in (-1, 1)]
    [H.bent("MerahAlat", [(-.08, h * .90, z), (-.07, h * 1.0, z), (.05, h * 1.0, z), (.06, h * .90, z)], .007, 8, step=.02) for z in (-.032, 0, .032)]
    with H.at(w * .36, h * .90, 0, roll=-26, solid=False):
        H.lathe("MerahAlat", (0, 0, 0), [(0, .026), (.03, .024)], 16); H.lathe("Dark", (0, .03, 0), [(0, .028), (.016, .028), (.018, 0)], 16)
    H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def kamera_dasbor(H):
    H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .030), (.008, .026), (.012, .010), (.012, 0)], 20); H.rod("Dark", (0, .01, 0), (0, .045, 0), .006, 8); H.soft("Dark", (0, .068, 0), (.095, .052, .032), .008); H.turned("Black", (-.018, .068, .015), F, [(0, 0), (0, .019), (.008, .019), (.010, .015), (.008, .012), (.008, 0)], 20); H.turned("KacaBiru", (-.018, .068, .023), F, [(0, .012), (.002, 0)], 16); H.lump("MerahM", (.030, .078, .016), .006, .002, 0, 0, 1, 1, 0)


# --- for the bicycle --------------------------------------------------------------------------------------------------------------------
@part
def helm_sepeda(H, mat="Dark", s=1.):
    """A helmet with slots, its front to +z."""
    a = np.linspace(0, 2 * np.pi, 57); rows = []
    for k in np.linspace(0, 1, 13):
        v = k * np.pi / 2; c, e = np.cos(a), np.sin(a); rows.append(np.stack([.095 * np.sin(v) * c, .155 * np.cos(v) * .92 + .025 - .030 * k * np.clip(-e, 0, 1) + .02 * k ** 3 * np.abs(c), .135 * np.sin(v) * e * (1 + .06 * e)], 1))
    g = np.array(rows) * s; p, t, n = skin(g)[:3]
    if (n[:, 1]).sum() < 0:
        t, n = t[:, ::-1], -n
    x, z, y = p[:, 0] / s, p[:, 2] / s, p[:, 1] / s; ang = np.abs(x); H.put(mat, turn_in(p, t, n, p[:, [0, 2]])); H.put("Black", turn_in(p - n * .012, t[:, ::-1], -n, p[:, [0, 2]]))
    for i, x0 in enumerate((-.058, -.020, .020, .058)):                # vents: dark long pads just over the shell
        for z0, l in ((-.070, .055), (.0, .055), (.072, .050)):
            q = np.array([x0 * (1 - .15 * abs(z0) / .07), z0]); h = lambda u, v: (.155 * .92 * np.sqrt(max(0, 1 - (u / .095) ** 2 - (v / .137) ** 2)) + .025)
            pts = [(u * s, (h(u, v) + .0025) * s, v * s) for u, v in ((q[0], q[1] - l / 2), (q[0], q[1] - l / 4), (q[0], q[1]), (q[0], q[1] + l / 4), (q[0], q[1] + l / 2))]; H.ribbon("Black", pts, R, .013 * s, .002)
    H.bent("Black", [(-.088 * s, .035 * s, 0), (-.06 * s, .005, .03), (0, .004, .05), (.06 * s, .005, .03), (.088 * s, .035 * s, 0)], .004, 6, step=.02)


@part
def roda_sepeda(H, r=.33, w=.022, jari=32, mat="Rubber", knob=False, rim="Roda", node=None, hub=.05, cakram=False, x=0., y=None, z=0., kembang=0):
    """A bicycle wheel in the plane of x and y, on a node when it must turn."""
    y = r if y is None else y
    def isi(H):
        q = np.linspace(0, 2 * np.pi, 49); tabung_(H, mat, np.stack([(r - w * .55) * np.cos(q), (r - w * .55) * np.sin(q), 0 * q], 1), np.full(49, w * .55), 10, atas=(0, 0, 1.)); rr = r - w * 1.5; H.turned(rim, (0, 0, 0), F, [(-w * .42, rr + w * .35), (-w * .42, rr - w * .25), (0, rr - w * .55), (w * .42, rr - w * .25), (w * .42, rr + w * .35), (0, rr + w * .1), (-w * .42, rr + w * .35)], 48); H.turned("BajaGelap", (0, 0, -hub), F, [(0, 0), (0, .009), (hub * .3, .010), (hub * .4, .022), (hub * .55, .022), (hub * .6, .012), (hub * 1.4, .012), (hub * 1.45, .022), (hub * 1.6, .022), (hub * 1.7, .010), (hub * 2, .009), (hub * 2, 0)], 16)
        for i in range(jari):
            q0 = i * 2 * np.pi / jari; e = 1 if i % 2 else -1; q1 = q0 + (.32 if (i // 2) % 2 else -.32); H.rod("Chrome", (.020 * np.cos(q1), .020 * np.sin(q1), e * hub * .5), (rr * np.cos(q0), rr * np.sin(q0), 0), .0011, 4)
        if knob:
            for q0 in np.linspace(0, 2 * np.pi, 52, endpoint=False):
                for v in (-.55, 0, .55) if knob == 2 else (-.5, .5):
                    d = np.array([np.cos(q0 + v * .06), np.sin(q0 + v * .06), 0]); H.beam(mat, d * (r - w * .12 - abs(v) * w * .25) + [0, 0, v * w * .8], d * (r + w * .06 - abs(v) * w * .25) + [0, 0, v * w * .8], .012, w * .32, (0, 0, 1))
        if cakram:
            H.turned("Chrome", (0, 0, hub * .72), F, [(0, .055), (0, .080), (.002, .080), (.002, .055), (0, .055)], 30); [H.rod("Chrome", (.012 * np.cos(v), .012 * np.sin(v), hub * .74), (.058 * np.cos(v + .4), .058 * np.sin(v + .4), hub * .74), .0025, 5) for v in np.linspace(0, 2 * np.pi, 6, endpoint=False)]
    with H.at(x, y, z, node=node, solid=False):
        isi(H)


@part
def boncengan(H, l=.36, w=.13, mat="KarbonAbu"):
    """A rear carrier; its plate's middle at the origin."""
    H.bent(mat, [(-l / 2, 0, -w / 2), (l / 2 - .03, 0, -w / 2), (l / 2, 0, -w / 2 + .03), (l / 2, 0, w / 2 - .03), (l / 2 - .03, 0, w / 2), (-l / 2, 0, w / 2), (-l / 2, 0, -w / 2)], .005, 7, step=.03); [H.rod(mat, (-l / 2, 0, z), (l / 2, 0, z), .0035, 6) for z in (-.022, .022)]; [H.rod(mat, (x, 0, -w / 2), (x, 0, w / 2), .0035, 6) for x in np.linspace(-l * .3, l * .3, 4)]


@part
def keranjang_sepeda(H, w=.34, d=.25, h=.23, mat="KarbonAbu", anyam=False):
    if anyam:
        a = np.linspace(0, 2 * np.pi, 41); sq = lambda k, y: np.stack([k * w / 2 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .5, 0 * a + y, k * d / 2 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .5], 1); g = np.array([sq(*q) for q in ((.02, 0), (.78, 0), (1, h), (.95, h), (.74, .012), (.02, .012))]); p, t, n = skin(g)[:3]
        if n[41 * 2:41 * 3, 0] @ p[41 * 2:41 * 3, 0] < 0:
            t, n = t[:, ::-1], -n
        H.put("Rotan", turn_in(p, t, n, np.stack([np.arctan2(p[:, 2], p[:, 0]) * .25, p[:, 1] * 1.6], 1))); H.bent("Panel", sq(.985, h), .010, 7, step=.03); return
    a, b = w / 2, d / 2; loop = lambda k, y: [(-a * k, y, -b * k), (a * k, y, -b * k), (a * k, y, b * k), (-a * k, y, b * k), (-a * k, y, -b * k)]
    [H.rod(mat, u, v, .0040 if q < 1 else .0065, 7) for q in (0, .33, .66, 1) for o in (loop(.80 + .20 * q, h * q),) for u, v in zip(o, o[1:])]
    for u in np.linspace(-1, 1, 9):
        [H.rod(mat, (u * a * .8, 0, s * b * .8), (u * a, h, s * b), .0022, 5) for s in (-1, 1)]; [H.rod(mat, (s * a * .8, 0, u * b * .8), (s * a, h, u * b), .0022, 5) for s in (-1, 1)]; H.rod(mat, (u * a * .8, 0, -b * .8), (u * a * .8, 0, b * .8), .0022, 5)


@part
def kursi_anak(H):
    """A child seat for the back of a bicycle, facing +z."""
    H.soft("KotakAbu", (0, .20, 0), (.27, .055, .24), .022); H.soft("Dark", (0, .232, .01), (.22, .022, .20), .010)
    with H.at(0, .20, -.11, pitch=-9, solid=False):
        H.soft("KotakAbu", (0, .22, 0), (.29, .46, .045), .020); H.soft("Dark", (0, .20, .026), (.22, .36, .020), .010); [H.soft("KotakAbu", (s * .135, .28, .04), (.035, .28, .10), .014) for s in (-1, 1)]; [H.ribbon("Black", [(s * .05, .33, .040), (s * .045, .20, .050), (0, .06, .10)], R, .024, .003) for s in (-1, 1)]
    for s in (-1, 1):
        H.soft("KotakAbu", (s * .13, .27, .02), (.03, .10, .22), .013); H.soft("KotakAbu", (s * .13, .12, .11), (.05, .20, .04), .015); H.soft("KotakAbu", (s * .13, .02, .15), (.08, .025, .14), .010); H.ribbon("Black", [(s * .165, .045, .16), (s * .13, .06, .16), (s * .095, .045, .16)], F, .020, .003)
    H.box("Dark", -.05, .05, .10, .18, -.10, .06); H.block(-.16, .16, -.16, .2, .62)


@part
def gembok_kabel(H, r=.095):
    t = np.linspace(0, 4 * np.pi, 46); H.bent("Bodi", np.stack([r * (1 + .06 * np.sin(t * .5)) * np.cos(t), .008 + .012 * t / (4 * np.pi) * 1.2, r * (1 + .06 * np.sin(t * .5)) * np.sin(t)], 1), .0065, 8, step=.02); H.turned("Dark", (r - .03, .016, .022), F, [(0, 0), (0, .017), (.06, .017), (.06, 0)], 16)
    with H.at(r + .02, 0, .10, 40, solid=False):
        H.kunci("Chrome")


@part
def kunci_lipat(H, l=.09):
    """A folding multitool, half open."""
    [H.soft("Dark", (0, .013, s * .014), (l, .024, .006), .003) for s in (-1, 1)]
    for i in range(6):
        with H.at((-1) ** i * l * .42, .013, -.010 + i * .004, 90 * 0, solid=False, roll=(-1) ** i * (35 + 18 * i)):
            H.rod("Chrome", (0, 0, 0), (-(-1) ** i * l * .62, 0, 0), .0022, 6)


@part
def lampu_sepeda(H, mat="Dark", merah=False):
    if merah:
        H.soft("Dark", (0, .022, 0), (.036, .044, .022), .006); H.soft("MerahM", (0, .022, .011), (.030, .038, .008), .003)
    else:
        H.turned("Dark", (0, .024, -.045), F, [(0, 0), (0, .014), (.01, .016), (.05, .018), (.062, .024), (.075, .024), (.075, .020)], 20); H.turned("Lampu5", (0, .024, .028), F, [(0, .021), (.001, 0)], 20)
    H.box("Black", -.010, .010, 0, .010, -.018, .018)


@part
def botol_minum(H, h=.20, mat="KotakAbu"):
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, .034), (.004, .036), (h * .52, .036), (h * .58, .031), (h * .64, .036), (h * .78, .036), (h * .80, .033)], 22); H.lathe("Dark", (0, h * .80, 0), [(0, .034), (h * .06, .034), (h * .10, .014), (h * .15, .012), (h * .16, .009), (h * .20, .009), (h * .20, 0)], 20)


@part
def bel_sepeda(H):
    H.lathe("Chrome", (0, .016, 0), [(0, .028), (.006, .029), (.020, .022), (.027, .010), (.029, 0)], 26); H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .012), (.008, .016), (.016, .020), (.016, 0)], 16); H.beam("Dark", (.02, .016, .010), (.046, .024, .018), .008, .004, UP)


@part
def standar_servis(H, h=1.10):
    """A repair stand with its clamp."""
    H.rod("KarbonAbu", (0, .03, 0), (0, h, 0), .020, 14); [H.beam("KarbonAbu", (0, .05, 0), (.36 * np.cos(q), .018, .36 * np.sin(q)), .035, .022, UP) for q in (.6, 2.54, -1.57)]; [H.soft("Black", (.36 * np.cos(q), .016, .36 * np.sin(q)), (.06, .032, .05), .010) for q in (.6, 2.54, -1.57)]; H.soft("MerahAlat", (0, h, 0), (.055, .075, .055), .010); H.rod("KarbonAbu", (0, h, 0), (.22, h + .02, 0), .014, 12); [H.soft("Black", (.27, h + .025 + s * .030, 0), (.09, .026, .06), .008) for s in (-1, 1)]; H.rod("Chrome", (.27, h + .06, 0), (.27, h + .12, 0), .005, 8); H.rod("Black", (.24, h + .12, 0), (.30, h + .12, 0), .007, 8); H.rod("KarbonAbu", (0, h * .62, 0), (.15, h * .62, 0), .008, 8); H.tub("Dark", .20, h * .62, 0, .16, .20, .03, .95, .004); H.block(-.06, .06, -.06, .06, h)
