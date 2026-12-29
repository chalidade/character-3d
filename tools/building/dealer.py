"""Motorbike dealers and bicycle shops one can walk into; the vehicles inside are light copies of the finished ones. python3 dealer.py out-folder [name...]"""
from warung import *
from toilet import *
from toilet import _flat, _grain, _wood
from kamar import _baju
from pajang import pajang
from bangun import papan_alat, rak_ban

ALL = {}
LOOK["AwningKuning"] = lambda M, n: M(n, image=tarp([(238, 184, 40), (246, 240, 222)]), rough=.85, double=True); LOOK["TanahP"] = _grain((146, 112, 80), (30, .10), (4, .06), (1.5, .04), seed=6); LOOK["Arang"] = _grain((48, 52, 58), (40, .05), (3, .02), seed=4); LOOK["ArangTua"] = _flat((26, 28, 32), .55, .1); LOOK["KremToko"] = _grain((232, 224, 204), (50, .03), (3, .015), seed=7); LOOK["HijauLipat"] = _flat((38, 88, 78), .5, .3); LOOK["BetonP"] = _grain((168, 170, 170), (60, .04), (4, .02), seed=9)
LOOK["CyanN"] = lambda M, n: M(n, (.05, .75, .85), .3, glow=(.05, .85, 1.0)); LOOK["HijauN"] = lambda M, n: M(n, (.10, .75, .25), .3, glow=(.06, .6, .15)); LOOK["KacaB"] = _flat((210, 226, 232), .08, 0, alpha=.22, double=True); LOOK["KuningG"] = _flat((236, 188, 30), .6); LOOK["LayarNyala"] = lambda M, n: M(n, (.10, .30, .42), .2, glow=(.12, .42, .60))
LIN = lambda r, g, b: tuple(round(((v / 255 + .055) / 1.055) ** 2.4, 4) for v in (r, g, b))
MERAH, BIRU, PUTIH, PERAK, HITAM, KUNING, HIJAU, TOSKA, PINK, UNGU = LIN(196, 24, 30), LIN(24, 62, 158), LIN(236, 236, 232), LIN(176, 180, 186), LIN(30, 32, 36), LIN(232, 176, 24), LIN(40, 140, 66), LIN(30, 160, 160), LIN(226, 110, 150), LIN(120, 80, 170)


def toko(name):
    def deco(fn):
        def make(out, n=name):
            H = Lapak(); H.quiet += ["HijauTua"]; H.isi = []; more = fn(H) or {}; more.setdefault("kind", "building"); more.setdefault("reach", .7); H.done(out, n, **more); pajang(f"{out}/{n}.glb", H.isi)
        ALL[name] = make; return fn
    return deco


def helm(H, mat="Dark", kaca="Hitam3"):
    """A full face helmet."""
    t = np.linspace(0, 2 * np.pi, 33); rows = [np.stack([k * .125 * np.cos(t), 0 * t + y, k * .150 * np.sin(t) + z], 1) for k, y, z in ((.78, .0, .0), (.90, .01, .005), (.98, .06, .01), (1.0, .12, .0), (.97, .17, -.005), (.84, .215, -.01), (.55, .245, -.01), (.02, .255, -.01))]; p, tr, n = kulit(rows, sharp=60, out=np.array([0, .12, 0]))[:3]; H.put(mat, turn_in(p, tr, n, p[:, [0, 1]]))
    a = np.radians(np.linspace(28, 152, 15)); rows = [np.stack([k * .129 * np.cos(a), 0 * a + y, k * .155 * np.sin(a) + .004], 1) for k, y in ((.97, .085), (1.0, .11), (.985, .165))]; p, tr, n = kulit(rows, sharp=60, out=np.array([0, .12, 0]))[:3]; H.put(kaca, turn_in(p, tr, n, p[:, [0, 1]])); H.disc("Black", 0, .002, 0, .09, .002, 20)


def rak_helm(H, w=1.0, n=4, h=1.75, mat="BajaGelap", warna=("Red", "Dark", "White", "Yellow", "Blue", "Grey")):
    [H.box(mat, x - .012, x + .012, 0, h, z - .012, z + .012) for x in (-w / 2, w / 2) for z in (.02, .34)]; k = 0
    for i in range(n):
        y = .10 + i * (h - .2) / n; H.box(mat, -w / 2, w / 2, y - .015, y, 0, .36)
        for j in range(int(w / .32)):
            with H.at(-w / 2 + (j + .5) * w / int(w / .32), y, .18, 8 * ((k * 3) % 5) - 16, solid=False):
                helm(H, warna[k % len(warna)])
            k += 1
    H.block(-w / 2, w / 2, 0, .36, h)


def lemari_alat(H, mat="Red", w=.68, h=.88, d=.44):
    """A red tool chest on castors."""
    [H.turned("Black", (x, .05, z), R, [(-.015, 0), (-.015, .05), (.015, .05), (.015, 0)], 16) for x in (-w / 2 + .06, w / 2 - .06) for z in (-d / 2 + .06, d / 2 - .06)]; H.box(mat, -w / 2, w / 2, .11, h, -d / 2, d / 2); H.box("Black", -w / 2 + .01, w / 2 - .01, h, h + .012, -d / 2 + .01, d / 2 - .01); ys = np.array([.13, .30, .45, .58, .68, .78, h - .02])
    for a, b in zip(ys, ys[1:]):
        H.box(mat, -w / 2 + .02, w / 2 - .02, a, b - .012, d / 2, d / 2 + .012); H.box("Reel", -w / 2 + .08, w / 2 - .08, b - .038, b - .024, d / 2 + .012, d / 2 + .026)
    H.rod("Reel", (w / 2 + .05, h - .12, -d / 2 + .05), (w / 2 + .05, h - .12, d / 2 - .05), .011, 8); H.block(-w / 2, w / 2, -d / 2, d / 2, h)


def podium(H, w=2.1, d=.95, h=.14, mat="PutihE", garis=None):
    H.box(mat, -w / 2, w / 2, 0, h, -d / 2, d / 2)
    if garis:
        [H.box(garis, *q) for q in ((-w / 2 - .004, w / 2 + .004, h * .35, h * .55, d / 2, d / 2 + .004), (w / 2, w / 2 + .004, h * .35, h * .55, -d / 2, d / 2), (-w / 2 - .004, -w / 2, h * .35, h * .55, -d / 2, d / 2))]
    H.block(-w / 2, w / 2, -d / 2, d / 2, h)


def kursi_tunggu(H, n=3):
    """A row of perforated steel seats."""
    w = n * .56; H.box("BajaGelap", -w / 2, w / 2, .36, .40, -.03, .03); [(H.beam("Chrome", (x, .36, 0), (x, .02, -.24), .035, .03, R), H.beam("Chrome", (x, .36, 0), (x, .02, .24), .035, .03, R)) for x in (-w / 2 + .2, w / 2 - .2)]
    for i in range(n):
        x = -w / 2 + (i + .5) * .56; H.soft("Alloy" if "Alloy" in LOOK else "Steel", (x, .43, .04), (.50, .025, .46), .010); H.solid("Steel", rect(-.25, 0, .25, .46), (x, .46, -.20), R, unit(np.array([[0, 1, -.22]]))[0], .02, back=True); H.info["seats"].append([x, .45, .08, 0])
    H.block(-w / 2, w / 2, -.25, .28, .45)


def botol_oli(H, n=6):
    for i in range(n):
        x = (i - (n - 1) / 2) * .095; m = ("Yellow", "Red", "Blue", "Green", "Dark")[i % 5]; H.soft(m, (x, .11, 0), (.075, .20, .05), .014); H.turned("Black", (x - .015, .21, 0), UP, [(0, .014), (.03, .014), (.031, 0)], 12); H.box("PutihKain", x - .028, x + .028, .06, .14, .0252, .0262)


def rak_barang(H, w=1.5, h=1.9, n=4, mat="BajaGelap", oli=True, seed=1):
    """A metal rack with boxes of parts and oil."""
    g = np.random.default_rng(seed); [H.box(mat, x - .015, x + .015, 0, h, z - .015, z + .015) for x in (-w / 2, w / 2) for z in (.02, .43)]
    for i in range(n):
        y = .12 + i * (h - .15) / n; H.box(mat, -w / 2, w / 2, y - .02, y, 0, .45); x = -w / 2 + .05
        if oli and i == 1:
            with H.at(0, y, .30, solid=False):
                botol_oli(H, int(w / .1))
            continue
        while x < w / 2 - .30:
            b = g.uniform(.26, .42); k = g.uniform(.18, (h - .15) / n - .08)
            with H.at(x + b / 2, y, .22, g.uniform(-4, 4), solid=False):
                H.kardus(b, .34, k)
            x += b + .03
    H.block(-w / 2, w / 2, 0, .45, h)


def lampu_rel(H, x0, x1, y, z, n=4, arah=1):
    H.box("ArangTua", x0, x1, y - .03, y, z - .02, z + .02)
    for x in np.linspace(x0 + .2, x1 - .2, n):
        d = unit(np.array([[.0, -1, .55 * arah]]))[0]; p = np.array([x, y - .10, z]); H.rod("ArangTua", (x, y - .03, z), p, .008, 6); H.turned("ArangTua", p - d * .05, d, [(0, 0), (0, .035), (.13, .042), (.13, .036), (.11, .034)], 16); H.turned("Lamp", p + d * .055, d, [(0, .033), (.004, 0)], 16)


def lemari_baterai(H):
    """A cabinet that swaps batteries."""
    w, h, d = 1.0, 1.95, .62; H.soft("PutihE", (0, h / 2, d / 2), (w, h, d), .03); H.box("LayarNyala", -.16, .16, 1.55, 1.78, d, d + .006)
    for j in range(4):
        for i in range(3):
            x, y = (i - 1) * .30, .18 + j * .33; H.box("ArangTua", x - .13, x + .13, y, y + .28, d, d + .008); H.box("Hijau2", x - .10, x + .10, y + .05, y + .23, d + .008, d + .014); H.box("HijauN" if (i + j) % 3 else "Orange2", x - .03, x + .03, y + .24, y + .255, d + .008, d + .012)
    H.block(-w / 2, w / 2, 0, d, h)


def layar_sentuh(H):
    H.box("ArangTua", -.20, .20, 0, .03, -.18, .18); H.box("ArangTua", -.05, .05, .03, 1.0, -.03, .03)
    with H.at(0, 1.16, .02, pitch=-22, solid=False):
        H.soft("ArangTua", (0, 0, 0), (.42, .56, .04), .012); H.box("LayarNyala", -.18, .18, -.25, .25, .02, .022)
    H.block(-.2, .2, -.18, .18, 1.3)


def meja_resepsi(H, w=2.0, mat="Lapis", top="ArangTua", garis=None):
    H.box(mat, -w / 2, w / 2, 0, 1.0, .0, .06, 1.); [H.box(mat, *sorted((s * w / 2, s * (w / 2 - .06))), 0, 1.0, -.55, 0, 1.) for s in (-1, 1)]; H.box(top, -w / 2 - .03, w / 2 + .03, 1.0, 1.04, -.58, .10); H.box(top, -w / 2 + .06, w / 2 - .06, .72, .75, -.58, 0); H.block(-w / 2, w / 2, -.58, .1, 1.04)
    if garis:
        H.box(garis, -w / 2, w / 2, .06, .085, .06, .066)


def rak_jaket(H, w=1.7, mats=("Dark", "Orange2", "Hitam3", "Brown", "Navy")):
    """Riding jackets on a rail and helmets on a shelf above, against a wall."""
    H.box("Lapis", -w / 2 - .1, w / 2 + .1, .10, 2.35, 0, .03, 1.); H.rod("ArangTua", (-w / 2, 1.55, .22), (w / 2, 1.55, .22), .014, 8); [H.rod("ArangTua", (s * w / 2, 1.55, .02), (s * w / 2, 1.55, .22), .012, 8) for s in (-1, 1)]; H.box("Lapis", -w / 2, w / 2, 1.88, 1.91, .02, .36, 1.)
    for i, m in enumerate(mats):
        with H.at(-w / 2 + (i + .5) * w / len(mats), 1.52, .22, 62, solid=False):
            _baju(H, m, .62)
    for i in range(int(w / .32)):
        with H.at(-w / 2 + (i + .5) * w / int(w / .32), 1.91, .19, solid=False):
            helm(H, ("Red", "White", "Dark", "Orange2", "Grey")[i % 5])
    H.block(-w / 2, w / 2, 0, .4, 2.3)


def lipat(H, x0, x1, f, h, z, name="Gerbang", mat="HijauLipat"):
    """Folding steel gates, pushed aside for the day; pressed, they close."""
    w = (x1 - x0) / 2; H.box("BajaGelap", x0, x1, f + h - .06, f + h, z - .05, z + .05)
    for s, x in ((-1, x0), (1, x1)):
        n = 14; k = .14
        for i in range(n):
            u = x - s * (i + .5) * .052; a = 1 if i % 2 else -1; H.beam(mat, (u - .026, f + h / 2, z - a * .05), (u + .026, f + h / 2, z + a * .05), h - .10, .008, UP)
        [H.box("BajaGelap", *sorted((x, x - s * n * .052)), f + y, f + y + .03, z - .06, z + .06) for y in (.05, h * .5, h - .12)]; H.block(*sorted((x, x - s * n * .054)), z - .06, z + .06, f + h)


def kotak_toko(H, W, D, f, h, dinding, dalam, front, lantai_, tex=1.2, top=.7, belakang=((.8, 0, 1.7, 2.1),), left=(), right=(), kiri_="Inner"):
    """The shell of a shop: walls with paint inside, a flat roof with its parapet, floor tiles and a steel back door."""
    X, Z = kotak(H, W, D, f, h, dinding, front, left, right, belakang, top=top); t = .14; H.solid(lantai_, rect(-X + t, -Z + t, X - t, Z - .02), (0, f, 0), R, B, .006, tex=tex, grid=.6); lub = lambda q, w: [(w - b, y0, w - a, y1) for a, y0, b, y1 in q]
    for o, a, w, q in (((-X + t, f, -Z + t), R, W - 2 * t, [(W - b - t, y0, W - a - t, y1) for a, y0, b, y1 in belakang]), ((-X + t, f, Z - t), B, D - 2 * t, [(D - b - t, y0, D - a - t, y1) for a, y0, b, y1 in left]), ((X - t, f, -Z + t), F, D - 2 * t, [(D - b - t, y0, D - a - t, y1) for a, y0, b, y1 in right])):
        s = rect(0, 0, w, h - f - .02)
        for u in q:
            s = s.difference(rect(*u))
        H.solid(dalam, s, np.array(o, float), a, UP, .012, tex=1.6, grid=.5)
    for a, y0, b, y1 in belakang:
        x0, x1 = X - b, X - a; H.box("Baja", x0, x1, f + .01, f + y1, -Z + .05, -Z + .09); H.rod("Steel", (x0 + .10, f + .95, -Z + .12), (x0 + .10, f + 1.12, -Z + .12), .012, 8); H.block(x0, x1, -Z, -Z + .14, f + y1)
    with H.at(X * .45, h - .75, -Z, 180, 1.15, solid=False):
        H.ac_luar()
    with H.at(-X * .5, 1.5, -Z - .01, 180, solid=False):
        H.kotak_listrik(.26, .38)
    H.bent("Pipe", bend([(X - .3, h + .3, -Z - .05), (X - .3, f + .2, -Z - .05), (X - .05, f + .2, -Z - .05)], .07), .035, 9, step=.06); return X, Z


def fasad_kaca(H, X, Z, f, a, b, h, kaki=.0, pintu=None, frame="Hitam3", n=None):
    """A glass front between x = a and b; pintu: the middle of a double door."""
    o = (-X, f, Z); r = .84; spans = [(a, b)] if pintu is None else [(a, pintu - r), (pintu + r, b)]
    for u, v in spans:
        if v - u > .2:
            H.jendela(o, R, u + X, kaki, v + X, h, n or max(1, round((v - u) / 1.25)), frame, .06, .0); H.block(u, v, Z - .12, Z, f + h)
    if pintu is not None:
        dh = 2.2; [H.bar(frame, o, R, *q, -.10, -.03) for q in ((pintu - r + X, pintu + r + X, h - .06, h), (pintu - r + X, pintu + r + X, dh, dh + .06), (pintu - r + X, pintu - r + X + .05, 0, h), (pintu + r + X - .05, pintu + r + X, 0, h))]; H.sheet("Glass", rect(pintu - r, dh, pintu + r, h), (0, f, Z - .065), R, UP); H.leaves(pintu - r + .053, pintu + r - .053, f, dh - .012, Z - .065, frame, "Steel")


# --- motorbikes -------------------------------------------------------------------------------------------------------------------------
@toko("dealer-motor-bekas")
def _(H):
    W, D, f, h = 8.0, 9.0, .15, 3.75; H.lantai(-W / 2 - .3, W / 2 + .3, -D / 2 - .4, D / 2 + 1.9, f, "Paving"); op = (.35, 0, W - .35, 2.75); X, Z = kotak_toko(H, W, D, f, h, "KremToko", "KremToko", [op], "UbinKrem"); H.tanjakan(-X + .4, X - .4, Z + 1.9, Z + 2.6, f)
    lipat(H, -X + .35, X - .35, f, 2.75, Z - .07); H.box("Slab", -X - .05, X + .05, 2.92, 3.0, Z, Z + 1.0)
    with H.at(0, 3.62, Z + .12, solid=False):
        H.merek("showroom bekas", "SHOWROOM MOTOR BEKAS", 6.6, .86, (250, 248, 240), (24, 28, 36), "MAKMUR MOTOR   JUAL BELI TUKAR TAMBAH", "Hitam2")
    with H.at(-X + .27, 3.25, -.9, 90, solid=False):
        H.spanduk("kredit bekas", ("KREDIT MOTOR BEKAS", "DP RINGAN, PROSES CEPAT"), 3.6, .95, (250, 246, 236), (190, 30, 34), colours=((190, 30, 34), (34, 36, 44)))
    M = H.isi; row = [("motor-matic", MERAH), ("motor-matic-ramping", PUTIH), ("motor-bebek-standar", None), ("motor-matic", BIRU), ("motor-matic-ramping", HITAM), ("motor-matic", PERAK)]
    for i, (n, c) in enumerate(row):
        M.append((f"Motor kiri {i + 1}", n, -X + 1.35, f + .006, Z - 1.1 - i * .92, 90 - 14, {"Paint": c} if c else {}))
    for i, (n, c) in enumerate([("motor-bebek-harian", None), ("motor-matic", KUNING), ("motor-matic-ramping", MERAH), ("motor-bebek-standar", BIRU), ("motor-trail", None)]):
        M.append((f"Motor kanan {i + 1}", n, X - 1.35, f + .006, Z - 1.1 - i * .92, -90 + 14, {"Paint": c} if c else {}))
    for i in range(6):
        H.block(-X + .5, -X + 2.2, Z - 1.4 - i * .92, Z - .8 - i * .92, 1.2)
    for i in range(5):
        H.block(X - 2.2, X - .5, Z - 1.4 - i * .92, Z - .8 - i * .92, 1.2)
    for x, z, y, k in ((-X + 1.05, Z - 1.1, 1.18, 0), (X - 1.05, Z - 1.1, 1.18, 1), (-X + 1.05, Z - 2.94, 1.18, 2)):       # price tags on the seats
        with H.at(x, f + .92, z, 90 if x < 0 else -90, pitch=-60, solid=False):
            H.pic(f"harga {k}", lambda k=k: nama("DIJUAL", ("95 KOIN", "120 KOIN", "80 KOIN")[k], w=300, h=200, back=(255, 240, 120), ink=(180, 20, 26)), (-.13, -.09, .06), R, .26, .18)
    zb = -Z + .15
    pasang(H, (-X + .9, f, zb + .01, 0, lambda H: rak_helm(H, 1.0)), (-X + 2.05, f, zb + .01, 0, lambda H: rak_barang(H, 1.1, 1.8, 4, seed=4)), (1.3, f, zb + 1.35, 0, lambda H: H.meja_kantor(1.4, .7)), (1.3, f, zb + .60, 0, lambda H: H.kursi_kantor()), (.95, f, zb + 2.2, 180, lambda H: H.kursi_plastik("Blue")), (1.7, f, zb + 2.2, 180, lambda H: H.kursi_plastik("Blue")), (-.25, f, zb + .22, 0, lambda H: H.dispenser_air()), (X - .5, f, zb + .55, -40, lambda H: H.kipas_diri()),
           (1.3, f + 2.0, zb + .012, 0, lambda H: H.papan_gabus(1.0, .65)), (.2, f + 2.35, zb + .012, 0, lambda H: H.jam(.18)), (1.55, f + .74, zb + 1.3, 0, lambda H: H.ordner(3)), (1.0, f + .74, zb + 1.45, 170, lambda H: H.map_cokelat()), (1.3, f + .74, zb + 1.55, 180, lambda H: H.kalkulator()))
    [neon(H, x, h - .03, z, 1.4) for x in (-1.8, 1.8) for z in (-2.4, .6, 3.0)]
    pasang(H, (X + .05 - .5, f, Z + .55, 0, lambda H: H.pot_tanaman("monstera", 1.0, seed=2, r=.18)))
    return dict(stand=(0, 0, Z + 4.2))


@toko("dealer-motor-resmi")
def _(H):
    W, D, f, h = 12.0, 9.0, .15, 4.0; H.lantai(-W / 2 - .4, W / 2 + .4, -D / 2 - .4, D / 2 + 1.6, f, "Paving"); H.parkir(-W / 2, 2.0, D / 2 + 1.6, D / 2 + 5.0, (-W / 2 + .3, 1.7, 6)); div = 2.25; op = [(.2, 0, W / 2 + div - .3, 3.0), (W / 2 + div + .35, 0, W - .4, 3.0)]
    X, Z = kotak_toko(H, W, D, f, h, "Tembok", "PutihDinding", op, "UbinTerang", 1.6, .9); H.solid("BetonP", rect(div + .06, -Z + .1, X - .14, Z - .14), (0, f + .006, 0), R, B, .004, tex=2., grid=.7); H.tanjakan(div + .4, X - .45, Z + 1.6, Z + 2.4, f)
    fasad_kaca(H, X, Z, f, -X + .2, div - .3, 3.0, .0, -1.9, "PutihE"); H.box("PutihE", -X - .1, X + .1, 3.18, 4.62, Z + .02, Z + .30); H.box("Red2", -X - .11, X + .11, 3.17, 3.34, Z + .02, Z + .315); H.box("Red2", -X - .11, X + .11, 4.50, 4.64, Z + .01, Z + .315)
    with H.at(-1.8, 3.92, Z + .33, solid=False):
        H.merek("dealer resmi", "NUSA MOTOR", 5.2, .84, (250, 250, 250), (196, 26, 32), "DEALER RESMI, SERVIS DAN SUKU CADANG")
    with H.at(div + 1.8, 3.92, Z + .33, solid=False):
        H.merek("bengkel resmi", "BENGKEL", 2.5, .52, (196, 26, 32), (255, 255, 255))
    a, b = div + .35, X - .4                                      # the shutter of the workshop, up for the day
    H.box("BajaPintu", a, b, f + 2.72, f + 3.0, Z - .13, Z - .02)
    with daun(H, "Rol bengkel", (a, f + 2.75, Z - .07)):
        [H.box("BajaPintu", a + .02, b - .02, f + 2.40 + i * .08, f + 2.47 + i * .08, Z - .08, Z - .06) for i in range(4)]
    # the glazed parts counter between showroom and workshop
    H.box("PutihDinding", div - .05, div + .05, f, h, -Z + .14, -1.2, 1.4); H.box("PutihDinding", div - .05, div + .05, f, 1.05, -1.2, 1.4, 1.4); H.box("KacaB", div - .01, div + .01, 1.05, 2.6, -1.2, 1.4); H.box("PutihE", div - .06, div + .06, 2.6, 2.7, -1.2, 1.4); [H.box("PutihE", div - .04, div + .04, 1.05, 2.6, z - .025, z + .025) for z in (-1.2, .1, 1.4)]; H.block(div - .05, div + .05, -Z + .14, 1.4, 2.7)
    zb = -Z + .152; pz = -1.35                                      # the parts room: counter, glass above it, racks behind
    H.box("PutihDinding", -1.3, div - .05, f, 1.08, pz - .05, pz + .05, 1.4); H.box("KayuTerang", -1.35, div - .05, 1.08, 1.12, pz - .18, pz + .22); [H.box("PutihE", x - .025, x + .025, 1.12, 2.6, pz - .025, pz + .025) for x in (-1.28, .1, 1.1, 2.1)]; H.box("PutihE", -1.3, div - .05, 2.6, 2.68, pz - .04, pz + .04); [H.box("KacaB", u, v, 1.45, 2.6, pz - .008, pz + .008) for u, v in ((-1.25, .07), (1.13, 2.1))]; H.block(-1.3, div, pz - .15, pz + .2, 1.2)
    with H.at(.4, 2.95, pz + .04, solid=False):
        H.papan("suku cadang", "SUKU CADANG", 1.8, .36, None, back=(196, 26, 32), ink=(255, 255, 255), frame="PutihE")
    for i, x in enumerate((-.45, 1.15)):
        with H.at(x, f, zb + .01):
            rak_barang(H, 1.45, 2.4, 5, seed=i + 7)
    pasang(H, (.55, 1.12, pz, 180, lambda H: H.kasir()), (-.7, 1.12, pz + .05, 0, lambda H: botol_oli(H, 5)))
    # showroom
    M = H.isi
    for i, (n, x, z, yaw, c) in enumerate((("motor-matic-ramping", -4.9, 2.9, 40, {"Paint": BIRU}), ("motor-matic", -3.4, 2.9, 40, {"Paint": MERAH}), ("motor-sport", .8, 2.0, -52, {}), ("motor-trail", -5.0, .4, 60, {}), ("motor-bebek-standar", -5.0, -1.2, 60, {"Paint": MERAH}))):
        with H.at(x, f, z, yaw - 90):
            podium(H, 2.05, .95, .13)
        M.append((f"Motor pajangan {i + 1}", n, x, f + .13, z, yaw, c))
    pasang(H, (-3.6, f, -3.0, 0, lambda H: H.meja_kantor(1.4, .7)), (-3.6, f, -3.75, 0, lambda H: H.kursi_kantor()), (-3.3, f + .74, -3.0, 0, lambda H: H.komputer()), (-4.0, f, -2.15, 180, lambda H: H.kursi_kantor("Dark", False)), (-3.2, f, -2.15, 180, lambda H: H.kursi_kantor("Dark", False)), (-5.3, f, zb + .01, 0, lambda H: rak_helm(H, 1.0)), (-1.85, f, zb + .25, 0, lambda H: H.dispenser_air()), (1.4, f, .35, 90, lambda H: kursi_tunggu(H, 3)), (-3.6, f + 2.2, zb + .012, 0, lambda H: H.jam(.2)))
    with H.at(-1.9 + 1.7, f, .15, 20):
        [H.pic("promo dealer", lambda: nama("SERVIS", "GRATIS CEK MESIN", w=400, h=800, back=(196, 26, 32), ink=(255, 255, 255)), (-.32, .06, 0), R, .64, 1.5), H.box("Reel", -.34, .34, 0, .06, -.12, .12), H.quad("PutihE", (.32, .06, -.004), (-.32, .06, -.004), (-.32, 1.56, -.004), (.32, 1.56, -.004)), H.block(-.3, .3, -.1, .1, 1.5)]
    # workshop
    cx = (div + X) / 2 + .1; q = rect(cx - 1.35, .1, cx + 1.35, 2.5); H.solid("KuningG", q.difference(q.buffer(-.09, join_style=2)), (0, f + .0105, 1.0), R, B, .003)
    with H.at(cx, f, -.3, 90):
        lift_motor(H, .52, 1.95, .62)
    M.append(("Motor diservis", "motor-matic", cx, f + .56, -.3, 0, {"Paint": PUTIH}))
    pasang(H, (div + .55, f, -1.9, 90, lambda H: lemari_alat(H)), (X - .45, f, 1.5, -90, lambda H: lemari_alat(H, "Blue")), (cx + .2, f + 1.25, zb + .01, 0, lambda H: papan_alat(H, 1.8, .85)), (cx + .2, f, zb + .40, 0, lambda H: H.meja_kayu(1.8, .6, .88, "KayuTerang")), (cx + .7, f + .88, zb + .35, 0, lambda H: H.ragum()), (cx - .3, f + .88, zb + .35, 0, lambda H: botol_oli(H, 5)), (X - .55, f, -2.6, -90, lambda H: H.kompresor(.8)), (X - .5, f, -1.1, -90, lambda H: H.tumpuk_ban(4, .28)), (X - .55, f, .4, -90, lambda H: rak_ban(H, 1.2, 2, 1.4, 7)), (cx - 1.0, f, .9, 20, lambda H: H.baskom("Dark", .2, .1, "Oil")))
    H.turned("Steel", (cx + .6, h - .42, -Z + .2), F, [(0, 0), (0, .16), (D - 1.2, .16), (D - 1.2, .13), (D - 1.4, .13)], 26); [H.turned("Steel", (cx + .6, h - .42, z), F, [(-.03, .16), (-.03, .18), (.03, .18), (.03, .16)], 26) for z in np.arange(-Z + 1, Z - 1.2, 1.1)]; H.bent("Steel", bend([(cx + .6, h - .42, 1.0), (cx + .6, h - 1.0, 1.0), (cx + .6, 2.3, .4)], .2), .08, 14, step=.08)
    with H.at(cx - 1.05, h - .5, .2, solid=False):
        H.gulung_selang("Yellow", .17, 5)
    [neon(H, x, h - .03, z, 1.4) for x in (-4.0, -.8, cx - .6) for z in (-2.6, 0, 2.6)]
    return dict(stand=(-1.9, 0, Z + 4.0))


@toko("dealer-motor-listrik")
def _(H):
    W, D, f, h = 11.0, 9.0, .15, 4.1; H.lantai(-W / 2 - .4, W / 2 + .4, -D / 2 - .4, D / 2 + 1.6, f, "Slab"); op = [(.25, 0, W - .25, 3.1)]; X, Z = kotak_toko(H, W, D, f, h, "ArangTua", "Arang", op, "BetonP", 2.0, .8); fasad_kaca(H, X, Z, f, -X + .25, X - .25, 3.1, 0, 0., "Hitam3")
    H.box("ArangTua", -X - .08, X + .08, 3.26, 4.55, Z + .02, Z + .34); H.box("CyanN", -X - .085, X + .085, 3.30, 3.33, Z + .34, Z + .346)
    with H.at(0, 3.94, Z + .36, solid=False):
        H.merek("galeri listrik", "VOLTA GALERI", 5.6, .84, (26, 28, 32), (240, 244, 246), "MOTOR LISTRIK DAN SPORT", "Hitam2")
    zb = -Z + .152; xl, xr = -X + .152, X - .152
    for x0, x1 in ((-1.1, -.2), (3.2, 5.2)):                       # wooden slats and light lines on the back wall
        [H.box("Lapis", x, x + .05, f, h - .15, zb, zb + .05, 1.) for x in np.arange(x0, x1, .10)]
    for p in ([(-4.6, 3.3), (-3.4, 3.3), (-2.9, 2.7), (-1.5, 2.7)], [(.3, 3.4), (1.4, 3.4), (1.8, 3.0), (2.9, 3.0)]):
        [H.beam("CyanN", (*a, zb + .012), (*b, zb + .012), .035, .014, F) for a, b in zip(p, p[1:])]
    [H.beam("CyanN", a, b, .035, .014, R) for a, b in (((xl + .012, 3.2, 2.6), (xl + .012, 3.2, .6)), ((xl + .012, 3.2, .6), (xl + .012, 2.6, 0)), ((xl + .012, 2.6, 0), (xl + .012, 2.6, -1.8)))]
    H.solid("Parket", rect(1.7, 1.6, xr, -zb), (0, f + .006, 0), R, B, .03, tex=1.2, grid=.6)
    M = H.isi
    for i, (n, x, z, yaw, c) in enumerate((("motor-matic-ramping", -4.0, 2.6, 45, {"Paint": PUTIH, "Silver": HITAM}), ("motor-matic-ramping", -4.0, .5, 60, {"Paint": TOSKA}), ("motor-sport", 1.7, 1.2, -38, {"Paint": PERAK, "Second": HITAM}), ("motor-sport", 3.6, 2.6, -38, {}))):
        with H.at(x, f, z, yaw - 90):
            podium(H, 2.15, 1.0, .16, "ArangTua", "CyanN")
        M.append((f"Motor pajangan {i + 1}", n, x, f + .16, z, yaw, c))
    pasang(H, (xl + .02, f, -2.0, 90, lambda H: lemari_baterai(H)), (-3.6, f, -3.1, 20, lambda H: layar_sentuh(H)), (-1.6, f, -2.4, 0, lambda H: meja_resepsi(H, 2.4, "ArangTua", "Lapis", "CyanN")), (-1.2, f + 1.04, -2.6, 180, lambda H: H.komputer()), (-1.6, f, -3.3, 0, lambda H: H.kursi_kantor("Dark")), (.7, f, zb + .4, 0, lambda H: H.pot_tanaman("monstera", 1.3, seed=8, r=.22)),
           (xr - .01, f, -2.7, -90, lambda H: rak_jaket(H, 2.0)), (3.0, f + .03, -2.2, 90, lambda H: H.sofa_modern(1.9, .85, "Krem2")), (4.05, f + .03, -2.2, 90, lambda H: H.meja_tamu(1.1, .6, .38, "Lapis", False)), (4.6, f + .03, zb + .25, 0, lambda H: H.dispenser_air()))
    [H.box("CyanN", *q) for q in ((-2.4, 2.0, h - .52, h - .49, -1.62, -1.58), (-2.4, 2.0, h - .52, h - .49, 2.38, 2.42), (-2.42, -2.38, h - .52, h - .49, -1.6, 2.4), (1.98, 2.02, h - .52, h - .49, -1.6, 2.4))]; [H.rod("ArangTua", (x, h - .5, z), (x, h, z), .006, 5) for x in (-2.4, 2.0) for z in (-1.6, 2.4)]
    lampu_rel(H, -4.8, -2.6, h - .05, 1.4, 4, .6); lampu_rel(H, 2.4, 4.9, h - .05, .6, 4, .6); lampu_rel(H, -4.8, 4.8, h - .05, -3.0, 7, -1)
    pasang(H, (-X - .05 + .45, f, Z + .6, 0, lambda H: H.pot_tanaman("monstera", 1.2, seed=3, r=.22)), (X - .4, f, Z + .6, 0, lambda H: H.pot_tanaman("monstera", 1.2, seed=5, r=.22)))
    return dict(stand=(0, 0, Z + 3.4))


# --- bicycles ---------------------------------------------------------------------------------------------------------------------------
def gantung_ban(H, n=5, seg=.42, r=.31, jari=False):
    """Tyres or rims hanging from nails on a wall."""
    for i in range(n):
        x = (i - (n - 1) / 2) * seg; H.rod("Iron", (x, .02, 0), (x, .035, .09), .005, 5)
        if jari and i % 2 == 0:
            H.roda_sepeda(r=r, w=.03, jari=24, mat="Black", x=x, y=-r + .04, z=.05)
        else:
            q = np.linspace(0, 2 * np.pi, 41); [tabung_(H, "Tyre", np.stack([x + dx + r * .94 * np.cos(q), -r + .03 - dx + r * (.97 + .03 * (i % 2)) * np.sin(q), 0 * q + z], 1), np.full(41, .015), 8, atas=(0, 0, 1.)) for z, dx in ((.03, 0), (.066, .012))]


def ember_tambal(H):
    H.ember("Grey", .16, .24, "Water")


@toko("bengkel-sepeda")
def _(H):
    W, D = 5.2, 4.2; X, Z = W / 2, D / 2; H.solid("TanahP", rect(-X - .4, -Z - .6, X + .4, Z + .3), (0, 0, 0), R, B, .06, tex=1.4, grid=.4); H.floor(-X - .4, X + .4, -Z - .3, Z + .6, .06); f = .06; ye, yr = 2.55, 3.35; k = "KayuTua"
    for x in (-X, 0, X):
        for z in (-Z, Z):
            if not (x == 0 and z > 0):
                H.box(k, x - .055, x + .055, f, ye, z - .055, z + .055); H.block(x - .055, x + .055, z - .055, z + .055, 2.5)
    [H.beam(k, (-X, ye - .5, z), (-X + .5, ye - .04, z), .05, .05, F) for z in (Z,)]; [H.beam(k, (X, ye - .5, z), (X - .5, ye - .04, z), .05, .05, F) for z in (Z,)]; H.box(k, -X - .1, X + .1, ye - .02, ye + .08, Z - .04, Z + .04); H.box(k, -X - .1, X + .1, ye - .02, ye + .08, -Z - .04, -Z + .04)
    g = np.random.default_rng(3); s = (yr - ye) / Z; ov = .45
    for x in np.linspace(-X - .1, X + .1, 6):
        [H.beam(k, (x, ye + .03 - .3 * s, e * (Z + .3)), (x, yr, 0), .07, .045, R) for e in (-1, 1)]
    for v in (.08, .5, .95):
        [H.box(k, -X - .3, X + .3, ye + .06 + (yr - ye) * v, ye + .10 + (yr - ye) * v, e * Z * (1 - v) - .02, e * Z * (1 - v) + .02) for e in (-1, 1)]
    for e in (1, -1):                                            # sheets of mixed age, a few on top of others
        o = np.array([-(X + .35) * e, ye + .10 - ov * s, (Z + ov) * e]); a = np.array([e, 0, 0.]); b = unit(np.array([[0, yr + .02 - (ye - ov * s), -(Z + ov) * e]]))[0]; l = np.hypot(Z + ov, yr - ye + ov * s); m = 7
        for i in range(m):
            for j in range(2):
                H.zinc(o + a * (W + .7) * i / m + b * l * j / 2 - b * .06 * j + np.array([0, .010 * j + g.uniform(0, .012), 0]), a, unit((b + a * g.uniform(-.02, .02))[None])[0], (W + .7) / m + .05, l / 2 + .08, ("Zinc", "ZincOld", "ZincOld", "ZincBaru")[int(g.integers(4))])
    k_ = np.array([[(-(X + .35) + (W + .7) * u, yr + .16 - abs(v) * .18 * s, v * .18) for u in (0, 1)] for v in (1, .4, 0, -.4, -1)]); H.put("ZincOld", turn_in(*skin(k_, False, True)))
    H.seng_dinding((X, f, -Z - .06), L, W, 2.42, "ZincOld"); H.seng_dinding((-X - .06, f, -Z), F, D * .62, 2.35, "Zinc"); H.seng_dinding((X + .06, f, Z - 1.3), B, D - 1.3, 2.35, "ZincOld"); [H.box(k, -X, X, y, y + .06, -Z - .04, -Z) for y in (.7, 1.6)]; [H.box(k, *q) for y in (.7, 1.6) for q in ((-X - .04, -X, y, y + .06, -Z, .5), (X, X + .04, y, y + .06, -Z, Z - 1.3))]
    zb = -Z + .03
    pasang(H, (-X + .9, f + 2.0, zb, 0, lambda H: gantung_ban(H, 4)), (.55, f + 2.05, zb, 0, lambda H: gantung_ban(H, 3, .62, .33, True)), (-X + .03, f + 2.0, -.55, 90, lambda H: gantung_ban(H, 5, .38)), (X - .03, f + 1.15, -.55, -90, lambda H: papan_alat(H, 1.5, .75)), (X - .40, f, -.55, -90, lambda H: H.meja_kayu(1.8, .62, .82, k)), (X - .42, f + .82, -.1, -90, lambda H: H.ragum()), (X - .45, f + .82, -.9, -60, lambda H: H.kaleng_oli()), (X - .35, f + .82, -1.2, -90, lambda H: H.semprotan("Red")), (X - .55, f + .82, -.5, -70, lambda H: H.kunci_inggris()),
           (X - 1.15, f, -.3, 0, lambda H: H.bangku_kecil(.34, .30, .46, k)), (-.2, f, zb + .45, 0, lambda H: H.meja_kayu(1.0, .5, .55, k)), (-.45, f + .55, zb + .45, 20, lambda H: H.tas_alat()), (.95, f, 1.25, 0, lambda H: H.pompa(.60, False)), (1.45, f, 1.45, 0, ember_tambal), (.1, f, .95, 0, lambda H: H.bangku_kecil(.3, .26, .22, k)), (1.55, f, -1.55, 0, lambda H: H.kompresor(.7, "Orange2")))
    with H.at(-X + 1.15, 2.10, Z + .53, solid=False):
        [H.rod("Rope", (x, .22, 0), (x, .40, -.02), .005, 5) for x in (-.6, .6)]; H.papan("bengkel sepeda", ("BENGKEL SEPEDA", "TAMBAL BAN"), 1.5, .50, None, back=(226, 196, 140), ink=(150, 36, 26), frame="KayuTua")
    M = H.isi; M.append(("Sepeda diservis", "sepeda-onthel", -.75, f, .75, 66, {})); M.append(("Sepeda menunggu", "sepeda-jengki", -X - .15, f, 1.35, -8, {"CatMerahS": BIRU})); H.block(-1.5, 0, .4, 1.1, 1.0)
    H.rod("Black", (0, yr - .05, .3), (0, yr - .7, .3), .004, 5); H.lathe("Lamp", (0, yr - .80, .3), [(0, 0), (0, .018), (.03, .032), (.07, .016), (.09, .012), (.09, 0)], 16)
    return dict(stand=(.6, 0, Z + 2.2), kind="building")


@toko("toko-sepeda-ruko")
def _(H):
    W, D, f, h = 7.0, 8.0, .15, 3.6; H.lantai(-W / 2 - .2, W / 2 + .2, -D / 2 - .4, D / 2 + 1.7, f, "Paving"); X, Z = kotak_toko(H, W, D, f, h, "KremToko", "KremToko", [(.35, 0, W - .35, 2.65)], "UbinPutih"); lipat(H, -X + .35, X - .35, f, 2.65, Z - .07)
    with H.at(0, 3.02, Z + .02, solid=False):
        H.tenda_depan(W - .1, 1.25, .45, "AwningKuning", .60, .18)
    with H.at(0, 3.66, Z + .12, solid=False):
        H.merek("toko sepeda", "TOKO SEPEDA MAJU JAYA", 6.2, .74, (250, 240, 214), (178, 30, 32), None, "KayuTua")
    zb = -Z + .152; xl, xr = -X + .152, X - .152; M = H.isi; warna = (MERAH, BIRU, PINK, HIJAU, KUNING, UNGU)
    for i in range(5):                                           # small bikes on a two-level rack along the left wall
        M.append((f"Sepeda bawah {i + 1}", ("sepeda-bmx", "sepeda-jengki")[i % 2], xl + .95, f + .10, Z - 1.6 - i * .66, 90 - 8, {"CatPerakS": warna[i], "CatMerahS": warna[(i + 2) % 6]}))
    for i in range(4):
        M.append((f"Sepeda atas {i + 1}", "sepeda-bmx", xl + .90, f + 1.42, Z - 1.9 - i * .72, 90 - 8, {"CatPerakS": warna[(i + 3) % 6]}))
    z0, z1 = Z - 4.6, Z - 1.2; [H.box("BajaGelap", x - .02, x + .02, f, f + 1.40, z - .02, z + .02) for x in (xl + .15, xl + 1.62) for z in (z0, (z0 + z1) / 2, z1)]; H.box("BajaGelap", xl + .10, xl + 1.66, f + 1.36, f + 1.42, z0 - .03, z1 + .03); H.box("BajaGelap", xl + .10, xl + 1.66, f + .05, f + .10, z0 - .03, z1 + .03); H.block(xl, xl + 1.7, z0, z1, 1.5)
    with H.at(xl + .01, f + 3.15, Z - 6.0, 90, solid=False):
        gantung_ban(H, 4, .55, .32, True)
    pasang(H, (-X + 1.5, f + 3.2, zb + .01, 0, lambda H: gantung_ban(H, 5, .40, .32)), (1.6, f, zb + .01, 0, lambda H: rak_barang(H, 1.3, 1.9, 4, oli=False, seed=5)), (xr - .01, f + 1.05, -2.2, -90, lambda H: rak_helm_sepeda(H, 1.8)), (xr - .01, f + 3.1, -2.2, -90, lambda H: gantung_ban(H, 4, .46, .28, True)), (xr - .01, f + 1.3, .2, -90, lambda H: papan_alat(H, 1.3, .8, "Panel")), (2.0, f, .55, -90, lambda H: H.etalase(2.0, .50, 1.0, 3, (isi_etalase,) * 3)), (2.0, f + 1.0, 1.25, -90, lambda H: H.kasir()), (2.75, f, .3, -90, lambda H: H.stol_bar(.62)), (xr - .45, f, 2.6, 0, lambda H: H.kardus(.8, .5, .7)), (xr - .55, f, 1.95, 8, lambda H: H.kardus(.7, .45, .55)), (xr - .45, f + .70, 2.6, -6, lambda H: H.kardus(.6, .45, .3)), (-1.0, f, 1.5, 0, lambda H: H.standar_servis()), (.1, f, zb + 1.0, 0, lambda H: H.pompa(.6, False)))
    for i, (x, y, c) in enumerate(((-.15, 2.45, "CatPinkS"), (1.0, 2.75, "CatToska"))):       # bare frames on the back wall
        with H.at(x, f + y, zb + .05, 0, roll=-12, solid=False):
            rangka(H, c)
    [neon(H, 0, h - .03, z, 1.4) for z in (-2.2, .3, 2.6)]
    return dict(stand=(0, 0, Z + 3.6))


def rangka(H, mat):
    """A bicycle frame without anything on it."""
    a, b, c, d, e = (np.array(v, float) for v in ((-.42, 0, 0), (0, -.04, 0), (-.16, .42, 0), (.38, .44, 0), (.42, .32, 0))); [H.rod(mat, p, q, .015, 10) for p, q in ((b, c), (c, d), (b, e), (d + [-.01, .04, 0], e + [.01, -.03, 0]))]; [H.rod(mat, a + [0, 0, z * .05], q + [0, 0, z * .015], .008, 8) for z in (-1, 1) for q in (b, c)]; H.turned("Chrome", b - [0, 0, .035], F, [(0, 0), (0, .02), (.07, .02), (.07, 0)], 14)


def rak_helm_sepeda(H, w=1.6, n=3, mat="Lapis"):
    warna = ("Red2", "BiruM", "KuningM", "PutihE", "Hijau2", "Dark", "Orange2"); k = 0
    for i in range(n):
        y = i * .42; H.box(mat, -w / 2, w / 2, y - .025, y, 0, .32, 1.); [H.beam("BajaGelap", (x, y - .03, .02), (x, y - .03, .26), .02, .02, R) for x in (-w / 2 + .15, w / 2 - .15)]
        for j in range(int(w / .30)):
            with H.at(-w / 2 + (j + .5) * w / int(w / .30), y, .17, 20, .95, solid=False):
                if i == n - 1 and j % 2:
                    H.kardus(.24, .2, .22)
                else:
                    H.helm_sepeda(warna[k % 7])
            k += 1


def isi_etalase(H, w, d, *_):
    """Small parts in a glass case."""
    for i in range(int(w / .16)):
        x = -w / 2 + (i + .5) * w / int(w / .16); k = i % 5
        with H.at(x, 0, 0, 20 * i, solid=False):
            if k == 0:
                gear(H, (0, .055), .05, 0, 24, "Chrome")
            elif k == 1:
                H.soft("Red2", (0, .03, 0), (.10, .06, .07), .01)
            elif k == 2:
                H.bel_sepeda()
            elif k == 3:
                H.lampu_sepeda()
            else:
                H.soft("KuningM", (0, .04, 0), (.08, .08, .06), .01)


@toko("toko-sepeda-modern")
def _(H):
    W, D, f, h = 9.0, 8.0, .15, 3.9; H.lantai(-W / 2 - .4, W / 2 + .4, -D / 2 - .4, D / 2 + 1.6, f, "Slab"); X, Z = kotak_toko(H, W, D, f, h, "Arang", "PutihDinding", [(.3, 0, W - .3, 2.95)], "BetonP", 2.0, .8); fasad_kaca(H, X, Z, f, -X + .3, X - .3, 2.95, 0, .4, "Hitam3"); H.box("ArangTua", -X - .06, X + .06, 3.08, 4.35, Z + .02, Z + .28)
    with H.at(0, 3.74, Z + .30, solid=False):
        H.merek("kota gowes", "KOTA GOWES", 4.4, .80, (30, 33, 38), (246, 246, 242), "TOKO DAN SERVIS SEPEDA", "Hitam2")
    zb = -Z + .152; xl, xr = -X + .152, X - .152; H.solid("BataM", rect(0, 0, D - .30, h - f - .05), (xl, f, Z - .15), B, UP, .02, tex=1.2, grid=.5); H.solid("Parket", rect(1.1, -Z + .2, xr, Z - .152), (0, f + .006, 0), R, B, .012, tex=1.2, grid=.6)
    z0, z1 = -3.3, .6; [H.box("Lapis", xl + .02, xl + .06, f + y, f + y + .20, z0, z1, 1.) for y in np.arange(.55, 2.9, .235)]
    M = H.isi; kol = (("sepeda-gunung", "CatAbuS", MERAH), ("sepeda-balap", "CatPutihS", TOSKA), ("sepeda-gunung", "CatAbuS", BIRU), ("sepeda-balap", "CatPutihS", KUNING))
    for i, (n, m, c) in enumerate(kol):                           # on hooks, two rows of two
        zc, y = (-2.35, -.35)[i % 2], (.62, 1.80)[i // 2]; M.append((f"Sepeda gantung {i + 1}", n, xl + .42, f + y, zc, 0 if i % 2 else 180, {m: c})); [H.rod("ArangTua", (xl + .06, f + y + .74, zc + e), (xl + .40, f + y + .74, zc + e), .012, 7) for e in (-.18, .18)]
    M.append(("Sepeda servis", "sepeda-balap", -1.35, f + .34, .2, 60, {"CatPutihS": BIRU})); M.append(("Sepeda lantai 1", "sepeda-lipat", -2.6, f, 2.7, 60, {})); M.append(("Sepeda lantai 2", "sepeda-gunung", 3.2, f + .012, 2.6, -120, {"CatAbuS": HIJAU}))
    pasang(H, (-1.35, f, -.15, -30, lambda H: H.standar_servis(1.15)), (-1.2, f, zb + .36, 0, lambda H: H.meja_kayu(2.4, .65, .90, "Lapis")), (-1.2, f + 1.25, zb + .01, 0, lambda H: papan_alat(H, 2.0, .95, "Lapis")), (-1.9, f + .90, zb + .35, 0, lambda H: H.ragum()), (-.6, f + .9, zb + .35, 0, lambda H: H.tas_alat()), (2.6, f, -1.9, 0, lambda H: meja_resepsi(H, 2.1, "Lapis", "PutihE")), (2.9, f + 1.04, -2.1, 180, lambda H: H.komputer()), (2.6, f, -2.9, 0, lambda H: H.kursi_kantor("Dark")), (4.0, f, zb + .35, 0, lambda H: H.meja_kayu(.8, .55, .9, "ArangTua")), (4.0, f + .9, zb + .33, 0, lambda H: H.mesin_kopi(.4)), (1.9, f, 1.4, -35, lambda H: H.etalase(1.7, .55, 1.0, 3, (isi_helm,) * 3)), (-X + .6, f, Z - .55, 0, lambda H: H.pot_tanaman("monstera", 1.3, seed=8, r=.22)), (xr - .02, f + 1.0, .8, -90, lambda H: rak_helm_sepeda(H, 1.8)))
    with H.at(2.3, f + 2.45, zb + .015, solid=False):
        H.papan("servis gowes", ("KOTA GOWES", "STUDIO SERVIS"), 2.2, .72, None, back=(242, 242, 238), ink=(36, 40, 46), frame="PutihE")
    lampu_rel(H, -3.6, -1.2, h - .05, .4, 4, .4); lampu_rel(H, -2.4, 3.8, h - .05, -2.4, 6, -.6); lampu_rel(H, .8, 3.8, h - .05, 1.2, 4, .5)
    return dict(stand=(.4, 0, Z + 3.4))


def isi_helm(H, w, d, *_):
    for i in range(int(w / .32)):
        with H.at(-w / 2 + (i + .5) * w / int(w / .32), 0, 0, 25, .85, solid=False):
            H.helm_sepeda(("Red2", "BiruM", "PutihE", "ToskaTua", "Dark", "Orange2")[i % 6])


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
