"""Public toilets one can walk into: in a park, at a rest stop and in a market. python3 toilet.py out-folder [name...]"""
import contextlib
import sys
from kayuh import *
from perabotan import _flat, _grain, _wood

ALL = {}
buka = dict(on="Buka pintu", off="Tutup pintu")


def gedung(name):
    def deco(fn):
        def make(out, n=name):
            H = Lapak(); H.quiet += ["HijauTua"]; more = fn(H) or {}; more.setdefault("kind", "building"); more.setdefault("reach", .7); H.done(out, n, **more)
        ALL[name] = make; return fn
    return deco


for k, v in dict(TembokKusam=(204, 192, 166), TembokLusuh=(150, 146, 136)).items():
    LOOK[k] = _grain(v, *((60, .035), (14, .025), (2, .02)), seed=31)
LOOK["Noda"] = _flat((96, 82, 62), .95, 0, alpha=.30)


def ubin(H, o, a, w, h, mat="UbinBiru", holes=(), tex=.9):
    """Tiles on a wall seen from its inside: o its lower corner at the left, along a."""
    s = rect(0, 0, w, h)
    for q in holes:
        s = s.difference(rect(*q))
    H.solid(mat, s, np.array(o, float), a, UP, .010, tex=tex, grid=.5); H.solid("PutihE", rect(0, h, w, h + .02).difference(unary_union([rect(*q) for q in holes]) if holes else Polygon()), np.array(o, float), a, UP, .014)


def sisi(H, X, Z, f, hf, hb, mat, t=.14, kiri=(), kanan=(), inner="Inner"):
    """Side walls under a roof that slopes to the back; holes along each wall as seen from outside."""
    D = 2 * Z
    for o, a, poly, holes in (((X, f, Z), B, [(t, 0), (D - t, 0), (D - t, hb - f + (hf - hb) * t / D), (t, hf - f - (hf - hb) * t / D)], kanan), ((-X, f, -Z), F, [(t, 0), (D - t, 0), (D - t, hf - f - (hf - hb) * t / D), (t, hb - f + (hf - hb) * t / D)], kiri)):
        s = Polygon(poly)
        for q in holes:
            s = s.difference(rect(*q))
        o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); H.solid(mat, s, o - n * t, a, UP, t, back=True, tex=1.6, grid=.36)
    H.block(X - t, X, -Z, Z, hf); H.block(-X, -X + t, -Z, Z, hf)


def angin(H, o, a, x0, x1, y0, y1, n=3, mat="Krem"):
    """Concrete louvres in a hole of a wall; o and a as for the wall."""
    o = np.array(o, float); H.bar(mat, o, a, x0 - .03, x1 + .03, y0 - .04, y0, -.15, .02); H.bar(mat, o, a, x0 - .03, x1 + .03, y1, y1 + .04, -.15, .02); [H.bar(mat, o, a, x0, x1, y0 + (y1 - y0) * (i + .3) / n, y0 + (y1 - y0) * (i + .3) / n + .025, -.12, .01) for i in range(n)]


@contextlib.contextmanager
def di(H, x, y, z, yaw=0, solid=None):
    with H.at(x, y, z, yaw, solid=solid):
        yield


def pasang(H, *things):
    for x, y, z, yaw, draw in things:
        with H.at(x, y, z, yaw, solid=False if y > .5 else None):
            draw(H)


def pegangan(H, l=.7):
    """A grab bar on a wall."""
    H.bent("Reel", [(-l / 2, 0, 0), (-l / 2, 0, .07), (l / 2, 0, .07), (l / 2, 0, 0)], .016, 10, step=.03); [H.turned("Reel", (x, 0, 0), F, [(0, .035), (.006, .035), (.006, 0)], 16) for x in (-l / 2, l / 2)]


def cermin_dinding(H, w=.5, h=.65):
    H.box("Reel", -w / 2 - .015, w / 2 + .015, -h / 2 - .015, h / 2 + .015, 0, .012); H.sheet("Cermin", rect(-w / 2, -h / 2, w / 2, h / 2), (0, 0, .0135), R, UP)


def neon(H, x, y, z, l=1.1, yaw=0):
    with H.at(x, y, z, yaw, solid=False):
        H.box("PutihE", -l / 2, l / 2, -.03, 0, -.05, .05); H.box("Lamp", -l / 2 + .03, l / 2 - .03, -.055, -.03, -.018, .018)


def batu_injak(H, pts, y=.0):
    [H.lump("Batu", (x, y + .005, z), .46, .34, 20 * i, 0, .16, i + 3, .06) for i, (x, z) in enumerate(pts)]


@gedung("toilet-umum-taman")
def _(H):
    W, D, f, hf, hb, t = 5.8, 3.0, .15, 3.05, 2.55, .14; X, Z = W / 2, D / 2; g = Z + 1.45
    H.solid("Rumput", rect(-X - 1.9, -g - .9, X + 1.0, Z + .7), (0, 0, 0), R, B, .03, tex=1.2, grid=.5); H.floor(-X - 1.9, X + 1.0, -Z - .7, g + .9, .03); H.lantai(-X - 1.35, X + .15, -Z - .15, g, f, "Slab"); batu_injak(H, [(-1.4, g + .45), (.1, g + .5), (1.6, g + .42)], .02)
    # walls: the front with two ways in, the back and sides with louvres high up
    lub = [(.30, 0, 1.25, 2.20), (W - 1.25, 0, W - .30, 2.20)]; o = (-X, f, Z); H.tembok("TembokKusam", o, R, W, hf - f, lub + [(2.05, 2.30, 2.75, 2.62), (W - 2.75, 2.30, W - 2.05, 2.62)], t, "Inner"); [angin(H, o, R, a, a + .70, 2.30, 2.62, 2) for a in (2.05, W - 2.75)]
    bl = [(a, 1.92, a + .85, 2.18) for a in (.45, 1.65, W - 2.5, W - 1.3)]; H.tembok("TembokKusam", (X, f, -Z), L, W, hb - f, bl, t, "Inner"); [angin(H, (X, f, -Z), L, *q[::2], q[1], q[3], 2) for q in bl]
    sl = [(1.05, 2.02, 1.95, 2.30)]; sisi(H, X, Z, f, hf, hb, "TembokKusam", t, sl, sl); angin(H, (X, f, Z), B, 1.05, 1.95, 2.02, 2.30, 2); angin(H, (-X, f, -Z), F, 1.05, 1.95, 2.02, 2.30, 2)
    H.miring(W, D, hb + .06, hf + .06, "ZincDark", ox=.28, ob=.25, of=.50); [H.bar("KremTua", (-X, 0, Z), R, 0, W, f, f + .22, 0, .015), H.bar("KremTua", (X, 0, -Z), L, 0, W, f, f + .22, 0, .015), H.bar("KremTua", (X, 0, Z), B, 0, D, f, f + .22, 0, .015), H.bar("KremTua", (-X, 0, -Z), F, 0, D, f, f + .22, 0, .015)]
    # inside: men at the left, women at the right
    H.solid("KremTua", Polygon([(0, 0), (D - 2 * t, 0), (D - 2 * t, hb - f), (0, hf - f)]), (-.05, f, Z - t), B, UP, .10, back=True, grid=.4); H.block(-.05, .05, -Z + t, Z - t, hf)
    for s in (-1, 1):
        x0, x1 = (-X + t, -.05) if s < 0 else (.05, X - t); w = x1 - x0; zb, zf = -Z + t, Z - t; H.solid("UbinAbu", rect(x0, -zf, x1, -zb), (0, f, 0), R, B, .006, tex=.9, grid=.5)
        ubin(H, (x0, f, zb), R, w, 1.55); ubin(H, (x0, f, zf), B, zf - zb, 1.55); ubin(H, (x1, f, zb), F, zf - zb, 1.55); m = [(q[0] - X, q[2] - X) for q in lub][0 if s < 0 else 1]; ubin(H, (x1, f, zf), L, w, 1.55, holes=((x1 - m[1] - .001, -.01, x1 - m[0] + .001, 2.2),))
        c = [x0 + w * .27, x0 + w * .77] if s < 0 else [x1 - w * .27, x1 - w * .77]; n = "pria" if s < 0 else "wanita"
        with H.at(c[0], f, zb + .010):
            H.bilik_toilet(w * .54, 1.42, kiri=s > 0, kanan=s < 0, name=f"Pintu bilik {n} 1")
        with H.at(c[1], f, zb + .010):
            H.bilik_toilet(w * .46, 1.42, kiri=False, kanan=False, name=f"Pintu bilik {n} 2", buka=1.3)
        wall = x0 if s < 0 else x1
        pasang(H, (wall - s * .34, f, zb + .36, 0, lambda H: H.bak_mandi(.62, .62, .66, "UbinBiru", keramik=True)), (wall - s * 1.0, f, zb + .62, 0, lambda H: H.kloset_jongkok()), (wall - s * .30, f + .68, zb + .40, 30, lambda H: H.gayung_plastik("Oranye")),
               (c[1], f, zb + .012, 0, lambda H: H.kloset_duduk()), (c[1] + .36, f + .62, zb + .012, 0, lambda H: H.semprot()), (c[1] - .36, f + .82, zb + .012, 0, lambda H: H.tisu_dinding()),
               (s * .062, f, .55, 90 * s, lambda H: H.wastafel()), (s * .062, f + 1.55, .55, 90 * s, lambda H: cermin_dinding(H, .45, .60)), (s * .062, f + 1.22, .98, 90 * s, lambda H: H.dispenser_dinding(True)))
        with H.at(wall - s * .22, f, zf - .16 if s > 0 else zf - .16, 20, pitch=-8):
            H.pel(1.15)
        H.saringan_lantai(c[1], .55, f + .008); neon(H, (x0 + x1) / 2, 2.52, .45, .9)
        # the wall that hides the doorway
        a, b = (-X, -X + 1.45) if s < 0 else (X - 1.45, X); H.box("TembokKusam", a, b, f, f + 1.62, Z + 1.0, Z + 1.12, 1.6); H.box("KremTua", a - .02, b + .02, f + 1.62, f + 1.67, Z + .98, Z + 1.14); H.block(a, b, Z + 1.0, Z + 1.12, f + 1.65); e = -X if s < 0 else X - .12; H.box("TembokKusam", e, e + .12, f, f + 1.62, Z, Z + 1.0, 1.6); H.box("KremTua", e - .02, e + .14, f + 1.62, f + 1.67, Z, Z + .98); H.block(e, e + .12, Z, Z + 1.0, f + 1.65)
        with H.at((a + b) / 2, f + 1.12, Z + 1.12, solid=False):
            H.papan_tanda(f"tanda {n}", [n.upper()], .72, .26, (40, 78, 140) if s < 0 else (186, 44, 52), s < 0, s > 0)
    # outside: the name, a basin between the doors
    with H.at(0, f + 2.02, Z + .02, solid=False):
        H.papan("toilet taman", ("TOILET UMUM", "JAGA KEBERSIHAN"), 1.35, .52, None, back=(246, 242, 228), ink=(30, 34, 40), frame="KayuTua")
    pasang(H, (0, f, Z + .01, 0, lambda H: H.wastafel()), (.42, f + 1.20, Z + .01, 0, lambda H: H.dispenser_dinding(True)), (0, f + 1.42, Z + .01, 0, lambda H: cermin_dinding(H, .40, .30)))
    # the tank on its pier with a tap under it
    cx = -X - .72; H.box("TembokKusam", cx - .50, cx + .50, f, f + 1.30, -.95, .05, 1.6); H.box("Slab", cx - .55, cx + .55, f + 1.30, f + 1.38, -1.0, .10); H.block(cx - .5, cx + .5, -.95, .05, 2.)
    with H.at(cx, f + .83, -.45, solid=False):
        tangki_biru(H, .44, 1.0)
    H.bent("Pipe", bend([(cx + .46, f + 1.5, -.45), (cx + .60, f + 1.5, -.45), (cx + .60, f + 2.2, -.45), (-X - .0, f + 2.2, -.45)], .07), .018, 8, step=.05)
    with H.at(cx, f + .72, .05, solid=False):
        H.keran(.11)
    H.box("Semen", cx - .36, cx + .36, f, f + .10, .06, .72); H.box("Genangan", cx - .30, cx + .30, f + .10, f + .102, .10, .66); [H.box("Semen", *q) for q in ((cx - .36, cx + .36, f + .10, f + .18, .66, .72), (cx - .36, cx - .30, f + .10, f + .18, .06, .66), (cx + .30, cx + .36, f + .10, f + .18, .06, .66))]
    pasang(H, (cx + .14, f + .10, .36, 0, lambda H: H.ember("Blue", .13, .22, "Water")), (X + .50, .03, .4, 0, lambda H: H.bak_semak(1.4, .4, .35, "Batu", 5)))
    H.bent("Pipe", bend([(1.2, f + .9, -Z - .05), (1.2, f + .12, -Z - .05), (-1.9, f + .12, -Z - .05), (-1.9, .02, -Z - .05)], .07), .045, 9, step=.05)
    return dict(stand=(0, 0, g + 1.6), use=buka)


@gedung("toilet-umum-rest-area")
def _(H):
    W, D, f, h, t = 9.0, 5.4, .15, 3.05, .14; X, Z = W / 2, D / 2; g = Z + 2.1; H.lantai(-X - .5, X + .5, -Z - .3, g, f, "Paving"); H.tanjakan(-.75, .75, g, g + 1.35, f, "Slab")
    fr = [(.75, 0, 1.85, 2.25), (W - 1.85, 0, W - .75, 2.25), (3.35, 1.05, 4.15, 2.05), (W - 4.15, 1.05, W - 3.35, 2.05)]; bk = [(a, 2.18, a + .9, 2.55) for a in (.8, 2.6, W - 3.5, W - 1.7)]; sd = [(1.3, 2.18, 2.2, 2.55), (3.2, 2.18, 4.1, 2.55)]
    kotak(H, W, D, f, h, "Tembok", fr, sd, sd, bk, top=.55); [H.jendela((-X, f, Z), R, *q, 2, "Kosen", .06, .0) for q in fr[2:]]; [angin(H, (X, f, -Z), L, q[0], q[2], q[1], q[3], 3, "PutihDinding") for q in bk]
    for o, a in (((-X, f, -Z), F), ((X, f, Z), B)):
        [angin(H, o, a, q[0], q[2], q[1], q[3], 3, "PutihDinding") for q in sd]
    # brown tiles round the foot, a frame round each doorway
    def lis(o, a, w, hol=()):
        x = 0
        for u, v in [*hol, (w, w)]:
            H.bar("UbinBata", o, a, x, u, f, f + .95, 0, .02); H.bar("KremTua", o, a, x, u, f + .95, f + 1.0, 0, .035); x = v
    lis((-X, 0, Z), R, W, [(.75, 1.85), (W - 1.85, W - .75)]); lis((X, 0, -Z), L, W); lis((X, 0, Z), B, D); lis((-X, 0, -Z), F, D)
    for a, b in ((.75, 1.85), (W - 1.85, W - .75)):
        [H.bar("Kosen", (-X, 0, Z), R, *q, -.15, .03) for q in ((a - .05, a + .02, f, f + 2.25), (b - .02, b + .05, f, f + 2.25), (a - .05, b + .05, f + 2.25, f + 2.32))]
    # a tiled roof behind the front edge, and the porch on posts
    b = unit(np.array([[0, .30, -1.]]))[0]; H.solid("Genteng", rect(0, 0, W - .4, 2.4), (-X + .2, h + .16, Z - .22), R, b, .05, back=True, tex=1.4, grid=.5); [H.solid("Tembok", Polygon([(0, 0), (2.3, 0), (2.3, .69)]), (x, h + .10, Z - .22), B, UP, .08, back=True) for x in (-X + .24, X - .20)]; H.box("Tembok", -X + .2, X - .2, h + .10, h + .82, Z - 2.62, Z - 2.52)
    ty = 2.78; H.zinc(np.array([-X - .1, 2.44, Z + 1.95]), np.array(R, float), unit(np.array([[0, .36, -1.95]]))[0], W + .2, 1.98, "ZincDark"); [H.beam("Kosen", (x, 2.72, Z + .02), (x, 2.38, Z + 1.90), .05, .07, R) for x in np.linspace(-X + .1, X - .1, 7)]; H.box("Kosen", -X - .08, X + .08, 2.32, 2.40, Z + 1.76, Z + 1.84); H.box("Kosen", -X - .1, X + .1, 2.38, 2.46, Z + 1.94, Z + 1.98)
    for x in (-X + .2, -1.55, 1.55, X - .2):
        H.box("Tembok2", x - .09, x + .09, f, 2.32, Z + 1.71, Z + 1.89); H.box("UbinBata", x - .15, x + .15, f, f + .62, Z + 1.65, Z + 1.95); H.block(x - .15, x + .15, Z + 1.65, Z + 1.95, 2.3)
    with H.at(0, h + .42, Z + .12, solid=False):
        H.merek("toilet rest area", "TOILET UMUM", 3.3, .62, (250, 249, 244), (34, 40, 52), None, "Hitam2")
    pasang(H, (-1.95, f + 1.95, Z + .01, 0, lambda H: H.papan_tanda("arah pria", ["PRIA"], .80, .30, (40, 78, 140), True)), (1.95, f + 1.95, Z + .01, 0, lambda H: H.papan_tanda("arah wanita", ["WANITA"], .80, .30, (186, 44, 52), False, True)),
           (X + .01, f + 1.75, 1.3, 90, lambda H: H.papan_tanda("samping wanita", ["WANITA"], .80, .30, (186, 44, 52), False, True)), (-X - .01, f + 1.75, 1.3, -90, lambda H: H.papan_tanda("samping pria", ["PRIA"], .80, .30, (40, 78, 140), True)))
    # the desk of the attendant, with the box for coins
    H.box("KayuTerang", -.75, .75, f, f + .74, Z + .28, Z + .72); H.box("KayuTua", -.80, .80, f + .74, f + .78, Z + .24, Z + .76); H.block(-.8, .8, Z + .24, Z + .76, .95)
    pasang(H, (.35, f + .78, Z + .50, 0, lambda H: H.kotak_uang()), (-.30, f + .78, Z + .46, 10, lambda H: H.tisu()), (-.58, f + .78, Z + .55, 0, lambda H: H.buku()), (0, f, Z + .05 + .02, 0, lambda H: None))
    with H.at(0, f + 1.62, Z + .012, solid=False):
        H.papan("tarif", ("BUANG AIR 2 KOIN", "MANDI 4 KOIN"), .80, .42, None, back=(252, 250, 240), ink=(30, 40, 70), frame="KayuTua")
    pasang(H, (-2.6, f, Z + .40, 0, lambda H: H.bangku_panjang(1.3)), (2.6, f, Z + .40, 0, lambda H: H.bangku_panjang(1.3)), (-3.95, f, Z + .30, 0, lambda H: H.pot_tanaman("monstera", .9, seed=2, r=.17)), (3.95, f, Z + .30, 0, lambda H: H.pot_tanaman("monstera", .9, seed=6, r=.17)))
    # inside
    H.box("Tembok2", -.06, .06, f, h, -Z + t, Z - t); H.block(-.06, .06, -Z + t, Z - t, h); zb, zf = -Z + t, Z - t
    for s in (-1, 1):
        n = "pria" if s < 0 else "wanita"; x0, x1 = (-X + t, -.06) if s < 0 else (.06, X - t); w = x1 - x0; H.solid("UbinAbu", rect(x0, -zf, x1, -zb), (0, f, 0), R, B, .006, tex=1.1, grid=.5); d = (.75 - X, 1.85 - X) if s < 0 else (X - 1.85, X - .75)
        ubin(H, (x0, f, zb), R, w, 1.95, "UbinTerang"); ubin(H, (x0, f, zf), B, zf - zb, 1.95, "UbinTerang"); ubin(H, (x1, f, zb), F, zf - zb, 1.95, "UbinTerang"); win = ((3.35 - X, 4.15 - X) if s < 0 else (X - 4.15, X - 3.35)); ubin(H, (x1, f, zf), L, w, 1.95, "UbinTerang", ((x1 - d[1], -.01, x1 - d[0], 2.3), (x1 - win[1], 1.05, x1 - win[0], 2.05)))
        with H.at(s * .072, f, .35, 90 * s):
            H.meja_wastafel(2.2, 3)
        for z in (-.95 + .02, 1.62):
            with H.at(s * .072, f + 1.28, z, 90 * s, solid=False):
                H.dispenser_dinding()
        kol = [.98, .98, .98, 1.27] if s < 0 else [1.45, .92, .92, .92]; x = x1 if s > 0 else x0; x = x0
        kol = kol if s > 0 else [1.05] * 4; u = x0 + (w - sum(kol)) / 2
        for i, c in enumerate(kol):
            m = u + c / 2; lebar = s > 0 and i == 0
            with H.at(m, f, zb + .012):
                H.bilik_toilet(c, 1.70 if lebar else 1.45, 2.0, kiri=i > 0 and False, kanan=i < len(kol) - 1, name=f"Pintu bilik {n} {i + 1}")
            jongkok = i == len(kol) - 1
            with H.at(m, f, zb + (.62 if jongkok else .012)):
                H.kloset_jongkok() if jongkok else H.kloset_duduk()
            pasang(H, (m + .34, f + .62, zb + .012, 0, lambda H: H.semprot()), (m - .34, f + .82, zb + .012, 0, lambda H: H.tisu_dinding()))
            if lebar:
                pasang(H, (u + .02, f + .78, zb + .55, 90, lambda H: pegangan(H, .75)), (m, f + 1.05, zb + .02, 0, lambda H: pegangan(H, .6)), (m + .02, f + 1.45, zb + 1.72, 0, lambda H: H.papan_tanda("bilik luas", ["DISABILITAS"], .44, .13, (40, 78, 140))))
            u += c
        if s < 0:
            for z in (-.10, .75, 1.6):
                with H.at(x0 + .012, f, z, 90):
                    H.urinoir()
            [H.box("PanelBilik", x0, x0 + .42, f + .55, f + 1.45, z - .015, z + .015) for z in (.325, 1.175)]
        else:
            pasang(H, (x1 - .012, f, .9, -90, lambda H: H.bangku_panjang(1.2)))
        pasang(H, (x1 - .30 if s < 0 else x0 + .30, f, zf - .28, 0, lambda H: H.bak_sampah("Dark", .85)), ((x0 + .32) if s < 0 else x1 - .35, f, zf - .35, 40 * s, lambda H: H.troli_pel()))
        H.saringan_lantai((x0 + x1) / 2, .4, f + .008); [neon(H, (x0 + x1) / 2, h - .02, z, 1.2) for z in (-1.0, 1.0)]
    H.bent("Pipe", bend([(2.6, f + 1.9, -Z - .06), (2.6, f + .14, -Z - .06), (4.0, f + .14, -Z - .06), (4.0, .02, -Z - .06)], .07), .05, 9, step=.05); H.bent("Pipe", bend([(-2.6, f + 1.9, -Z - .06), (-2.6, f + .14, -Z - .06), (-4.0, f + .14, -Z - .06), (-4.0, .02, -Z - .06)], .07), .05, 9, step=.05)
    pasang(H, (-.5, f + 1.4, -Z - .01, 180, lambda H: H.kotak_listrik(.26, .38)))
    with H.at(X - 1.0, h + .10, -Z + 1.2, solid=False):
        tangki_biru(H, .50, 1.1)
    return dict(stand=(0, 0, g + 2.4), use=buka)


def bilik_tembok(H, xs, zb, d, f, h, mat="TembokKusam", pintu="PvcBiru", nama_="bilik", wc=True, ember=("Red", "Blue", "Green")):
    """A row of brick cubicles against the back wall, each with a plastic door: xs, the middles of the walls between them."""
    z1 = zb + d
    for i, x in enumerate(xs):
        if 0 < i < len(xs) - 1:
            H.box(mat, x - .045, x + .045, f, h, zb, z1, 1.4); H.block(x - .045, x + .045, zb, z1, h)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        a, b = a + (.045 if i else 0), b - (.045 if i < len(xs) - 2 else 0); m = (a + b) / 2; q = .33
        for u, v in ((a, m - q), (m + q, b)):
            H.box(mat, u, v, f, h, z1 - .09, z1, 1.4); H.block(u, v, z1 - .09, z1, h)
        [H.box("Panel", x - .025, x + .025, f, f + 1.86, z1 - .10, z1 + .012) for x in (m - q + .02, m + q - .02)]; H.box("Panel", m - q, m + q, f + 1.82, f + 1.87, z1 - .10, z1 + .012); H.box(mat, m - q, m + q, f + 1.87, h, z1 - .09, z1, 1.4)
        with H.at(m, f, z1 - .035):
            with daun(H, f"Pintu {nama_} {i + 1}", (-q + .05, 0, 0), openAngle=-1.35 if i % 2 else 1.35):
                H.box(pintu, -q + .052, q - .052, .05, 1.81, -.015, .015); [H.box("Reel", -q + .06, q - .06, y, y + .008, .015, .018) for y in (.45, .9, 1.35)]; H.rod("Reel", (q - .10, .92, .015), (q - .10, .92, .05), .006, 8); H.soft("Reel", (q - .10, .92, .055), (.035, .035, .018), .007)
        if wc:
            pasang(H, (m, f, zb + .55, 0, lambda H: H.kloset_jongkok()), (a + .16, f, z1 - .30, 0, lambda H: H.ember(ember[i % len(ember)], .13, .23, "Water")), (b - .16, f + .35, zb + .02, 0, lambda H: H.keran(.10)))


@gedung("toilet-umum-pasar")
def _(H):
    W, D, f, hf, hb, t = 7.0, 4.4, .15, 3.30, 2.70, .14; X, Z = W / 2, D / 2; g = Z + 1.3; H.lantai(-X - .5, X + 1.1, -Z - .3, g, f, "Beton"); m = "TembokKusam"
    lok = (.45, 1.0, 1.85, 2.05); pt_ = [(2.75, 0, 3.60, 2.12), (5.55, 0, 6.40, 2.12)]; H.tembok(m, (-X, f, Z), R, W, hf - f, [lok, *pt_, (4.2, 2.45, 5.0, 2.75)], t, "Inner"); angin(H, (-X, f, Z), R, 4.2, 5.0, 2.45, 2.75, 2)
    bl = [(a, 2.08, a + .8, 2.36) for a in (.5, 1.9, 3.3, 4.7, 5.8)]; H.tembok(m, (X, f, -Z), L, W, hb - f, bl, t, "Inner"); [angin(H, (X, f, -Z), L, q[0], q[2], q[1], q[3], 2) for q in bl]; sisi(H, X, Z, f, hf, hb, m, t, [(2.0, 2.15, 2.9, 2.45)], [(1.5, 2.15, 2.4, 2.45)]); angin(H, (-X, f, -Z), F, 2.0, 2.9, 2.15, 2.45, 2); angin(H, (X, f, Z), B, 1.5, 2.4, 2.15, 2.45, 2)
    H.miring(W, D, hb + .06, hf + .06, "ZincOld", ox=.26, ob=.25, of=.45); r = np.random.default_rng(5)
    for o, a, w in (((-X, f, Z), R, W), ((X, f, -Z), L, W), ((X, f, Z), B, D), ((-X, f, -Z), F, D)):                                # damp along the foot, plaster gone in places
        x = np.linspace(0, w, 40); y = .22 + .12 * np.sin(x * 2.3) + .06 * r.random(40); s = Polygon([(0, 0), *zip(x, y), (w, 0)])
        for q in ([lok, *pt_] if w == W and a is R else ()):
            s = s.difference(rect(q[0], q[1] - .1, q[2], q[3]))
        H.solid("TembokLusuh", s, o, a, UP, .004)
    for o, a, x, y, k in (((-X, f, Z), R, 2.2, .55, .28), ((-X, f, Z), R, 5.1, 1.1, .22), ((X, f, Z), B, 1.0, .7, .34), ((X, f, -Z), L, 3.0, .8, .4), ((X, f, -Z), L, 5.4, 1.3, .25)):
        q = np.linspace(0, 2 * np.pi, 15)[:-1]; rr = k * (.7 + .5 * r.random(14)); s = Polygon(np.stack([x + rr * np.cos(q) * 1.3, y + rr * np.sin(q) * .8], 1)).buffer(.02); H.solid("TembokLusuh", s.buffer(.03), o, a, UP, .005); H.solid("BataM", s, o, a, UP, .008, tex=1.0)
    # the window where one pays
    H.jendela((-X, f, Z), R, *lok, 2, "KayuTua", .06, .0) if False else None; [H.bar("KayuTua", (-X, f, Z), R, *q, -.15, .03) for q in ((lok[0] - .05, lok[0], .95, 2.10), (lok[2], lok[2] + .05, .95, 2.10), (lok[0], lok[2], 2.05, 2.10))]; H.box("KayuTua", -X + .35, -X + 1.95, f + .94, f + 1.0, Z - .55, Z + .34, 1.); H.block(-X + .35, -X + 1.95, Z, Z + .34, 1.1); [H.beam("KayuTua", (x, f + .55, Z), (x, f + .94, Z + .28), .04, .04, R) for x in (-X + .5, -X + 1.8)]
    H.zinc(np.array([-X - .02, 2.42, Z + .95]), np.array(R, float), unit(np.array([[0, .30, -.95]]))[0], 2.35, .99, "ZincOld"); [H.beam("KayuTua", (x, 2.05, Z), (x, 2.44, Z + .85), .04, .05, R) for x in (-X + .15, -X + 2.2)]; H.box("KayuTua", -X, -X + 2.3, 2.39, 2.43, Z + .82, Z + .87)
    pasang(H, (-X + .85, f + 1.0, Z - .15, 0, lambda H: H.kotak_uang()), (-X + 1.40, f + 1.0, Z + .05, 12, lambda H: H.tisu()), (-X + 1.68, f + 1.0, Z - .1, 0, lambda H: H.sabun()))
    with H.at(-X + 2.33, f + 1.50, Z + .02, solid=False):
        H.papan("loket pasar", ("KENCING", "1 KOIN", "MANDI", "3 KOIN"), .46, .62, None, back=(250, 246, 230), ink=(170, 30, 34), frame="KayuTua")
    with H.at(-X + 4.58, f + 2.32 - .22, Z + .02, solid=False):
        H.papan("toilet pasar", ("TOILET UMUM", "PASAR"), 1.55, .56, None, back=(240, 236, 220), ink=(28, 34, 46), frame="KayuTua")
    for (a, _, b, top), n, j in zip(pt_, ("PRIA", "WANITA"), (0, 1)):
        [H.bar("KayuTua", (-X, f, Z), R, *q, -.15, .03) for q in ((a - .05, a, 0, top), (b, b + .05, 0, top), (a - .05, b + .05, top, top + .05))]
        with H.at(-X + a, f, Z - .06):
            with daun(H, f"Pintu {n.lower()}", (.0, 0, 0), openAngle=1.45):
                H.box("PvcBiru", .006, b - a - .006, .02, top - .01, -.02, .02); [H.box("PvcBiru", x0, x1, y0, y1, .02, .03) for x0, x1, y0, y1 in ((.10, b - a - .10, .12, .85), (.10, b - a - .10, 1.0, 1.95))]; H.rod("Reel", (b - a - .09, .95, .02), (b - a - .09, .95, .07), .007, 8); H.soft("Reel", (b - a - .09, .95, .075), (.04, .04, .02), .008)
        with H.at(-X + (b + .36 if j == 0 else a - .36), f + 1.55, Z + .01, solid=False):
            H.papan_tanda(f"pasar {n}", [n], .52, .22, (40, 78, 140) if j == 0 else (186, 44, 52), j == 0, j == 1)
    # the room of the attendant
    kx, kz = -X + 2.30, .55; zb, zf = -Z + t, Z - t; H.box("KremTua", kx - .05, kx + .05, f, 3.0, kz, zf, 1.4); H.box("KremTua", -X + t, kx + .05, f, 2.9, kz - .10, kz, 1.4); H.block(kx - .05, kx + .05, kz, zf, 3); H.block(-X + t, kx, kz - .1, kz, 3)
    pasang(H, (-X + 1.1, f, 1.35, 180, lambda H: H.bangku_kecil(.34, .30, .46)), (-X + .45, f + 1.9, kz + .01, 0, lambda H: H.kalender()), (-X + 1.5, f + 2.0, kz + .01, 0, lambda H: H.jam()))
    # behind the doors: men, women, five cubicles, a long basin of water in each
    v = .95 - .20; H.solid("UbinBata", rect(-X + t, -zf, X - t, -zb), (0, f, 0), R, B, .006, tex=1.1, grid=.5); H.box("KremTua", v - .05, v + .05, f, 2.85, zb, zf, 1.4); H.block(v - .05, v + .05, zb, zf, 3)
    xs = np.linspace(-X + t, v, 4); bilik_tembok(H, list(xs), zb, 1.35, f, 2.30, "KremTua", nama_="bilik pria"); xs = np.linspace(v, X - t, 3); bilik_tembok(H, list(xs), zb, 1.35, f, 2.30, "KremTua", nama_="bilik wanita")
    pasang(H, (v - .05 - .34, f, .95, -90, lambda H: H.bak_mandi(1.7, .60, .72, "UbinBiru", keramik=True)), (v + .05 + .34, f, .95, 90, lambda H: H.bak_mandi(1.7, .60, .72, "UbinBiru", keramik=True)), (v - .40, f + .74, .60, 30, lambda H: H.gayung_plastik("Red")), (v + .40, f + .74, 1.30, -30, lambda H: H.gayung_plastik("Green")), (v - .058, f + .98, 1.5, -90, lambda H: H.keran(.12)), (v + .058, f + .98, .4, 90, lambda H: H.keran(.12)),
           (X - t - .005, f, .35, -90, lambda H: H.wastafel()), (X - t - .005, f + 1.5, .35, -90, lambda H: H.cermin(.36, .46, "MerahAlat")), (kx + .055, f, 1.35, 90, lambda H: H.wastafel()), (kx + .055, f + 1.5, 1.35, 90, lambda H: H.cermin(.36, .46, "Green")), (v - 1.5, f, zf - .30, 0, lambda H: H.ember("Red", .15, .25)))
    for x in ((kx + v) / 2, (v + X) / 2):
        with H.at(x, 2.92, .75, solid=False):
            H.kipas_plafon(.18, .50)
        neon(H, x, 2.72, -.15, 1.0)
    # outside at the right: the tank, buckets and brooms
    with H.at(X + .60, f, .20):
        tangki_biru(H, .46, 1.05)
    pasang(H, (X + .45, f, 1.35, 0, lambda H: H.ember("Red", .15, .26, "Water")), (X + .82, f, 1.55, 0, lambda H: H.ember("Blue", .15, .26)), (-X + .35, f, Z + .75, 0, lambda H: H.ember("Red", .16, .27, "Water")), (-X + .72, f, Z + .92, 0, lambda H: H.ember("Blue", .16, .27)), (-X + 2.45, f, Z + .30, 0, lambda H: H.ember("Red", .15, .26)))
    for i, (z, k) in enumerate(((1.75, 0), (1.95, 1))):
        with H.at(X + .22, f, z, 90, pitch=-9):
            H.sapu(1.25) if k else H.pel(1.2)
    H.bent("Pipe", bend([(X + .60, f + .9, -.22), (X + .60, f + 1.9, -.28), (X, f + 1.9, -.28)], .07), .02, 8, step=.05); H.genangan(-1.0, Z + .8, f + .004, .32, 4)
    return dict(stand=(0, 0, g + 2.0), use=buka)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
