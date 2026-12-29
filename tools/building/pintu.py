"""Doors, gates and their fittings; every leaf turns or slides by itself (extras openAngle, openShift, openScale)."""
from alat_kerja import *
from contextlib import contextmanager
from perabotan import _flat, _grain, _wood

ukir_ = import_module("nusantara").ukiran
LOOK.update(UkirJati=lambda M, n: M(n, image=ukir_((134, 78, 44), (178, 112, 62)), rough=.55), PvcBiru=_flat((172, 200, 214), .4, coat=.2), BajaPagar=_flat((66, 72, 82), .45, .3), BajaPintu=_grain((158, 162, 166), (14, .03), rough=.4, metal=.3), MerahPintu=_flat((188, 42, 38), .4, coat=.3), KawatDiamond=jala((176, 176, 172), dia=True, w=.10), KayuPagar=_wood((168, 116, 72), 31), Kuning3=_flat((214, 176, 78), .3, .6))


@contextmanager
def daun(H, name, at, **extras):
    """What is drawn inside belongs to a leaf that moves about `at`."""
    old = H.into; H.pivot(name, at, None if old == "Building" else old, **extras); H.into = name
    try:
        yield H
    finally:
        H.into = old


def geser(H, v):
    """A slide given in the part's own directions."""
    return [round(float(q), 3) for q in H.T[-1][0] @ np.array(v, float)]


@part
def kusen(H, w=.90, h=2.10, d=.12, t=.055, mat="Panel", ambang=False):
    """A frame round an opening w wide; its foot at y = 0."""
    a = w / 2; [H.P(s * (a + t / 2) - t / 2, s * (a + t / 2) + t / 2, 0, h + t, -d / 2, d / 2, "y", mat) for s in (-1, 1)]; H.P(-a, a, h, h + t, -d / 2, d / 2, "x", mat); H.block(-a - t, -a, -d / 2, d / 2, h); H.block(a, a + t, -d / 2, d / 2, h)
    if ambang:
        H.P(-a, a, 0, .03, -d / 2, d / 2, "x", mat)


@part
def gagang(H, x, y, side=1, mat="Reel", bulat=False, z=.022):
    """A handle on both faces of a leaf."""
    for s in (-1, 1):
        if bulat:
            H.turned("Kuning3", (x, y, s * z), (0, 0, s), [(0, 0), (0, .024), (.006, .022), (.010, .008), (.026, .010), (.034, .024), (.048, .026), (.060, .016), (.063, 0)], 20)
        else:
            H.soft(mat, (x, y - .02, s * (z + .003)), (.040, .19, .007), .010); H.bent(mat, [(x, y + .02, s * z), (x, y + .02, s * (z + .042)), (x - side * .02, y + .02, s * (z + .048)), (x - side * .105, y + .018, s * (z + .044))], .008, 9, step=.012); H.box("Black", x - .003, x + .003, y - .078, y - .058, s * (z + .0065) - .0005, s * (z + .0065) + .0005)


@part
def engsel(H, x, ys, z=0., mat="Reel"):
    [H.rod(mat, (x, y - .045, z), (x, y + .045, z), .007, 8) for y in ys]


@part
def papan_pintu(H, x0, x1, y0, y1, mat="Panel", panels=((.12, .42), (.47, .60), (.65, .95)), cols=1, t=.038, isi=None):
    """A leaf with sunk panels between its rails."""
    w, h = x1 - x0, y1 - y0; m = .09; full = rect(x0, y0, x1, y1); cw = (w - m * (cols + 1)) / cols; holes = [rect(x0 + m + c * (cw + m), y0 + a * h, x0 + m + c * (cw + m) + cw, y0 + b * h) for a, b in panels for c in range(cols)]; s = full
    for q in holes:
        s = s.difference(q)
    H.solid(mat, s, (0, 0, -t / 2), R, UP, t, back=True, tex=.5)
    for q in holes:
        a, b, c, d = q.bounds; H.box(isi or mat, a - .002, c + .002, b - .002, d + .002, -t * .18, t * .18, .4)
        if not isi:
            H.soft(mat, ((a + c) / 2, (b + d) / 2, 0), (c - a - .05, d - b - .05, t * .82), .010, .5)


@part
def pintu_jati(H, w=1.44, h=2.08, top=.34):
    """The carved double front door with its vent above."""
    a = w / 2; H.kusen(w, h + top, .14, .07, "Jati", True); H.P(-a, a, h, h + .05, -.05, .05, "x", "Jati")
    for i in range(13):
        x = -a + (i + .5) * w / 13; H.lathe("Jati", (x, h + .05, 0), [(0, .010), (.06, .017), (.13, .009), (.20, .017), (top - .05, .010)], 8)
    for s, n, g in ((-1, "Daun kiri", 1.45), (1, "Daun kanan", -1.45)):
        with daun(H, n, (s * a, 0, -.01), openAngle=g):
            x0, x1 = sorted((s * .002, s * (a - .004)))
            with H.at(0, 0, -.01, solid=False):
                H.papan_pintu(x0, x1, .034, h - .004, "Jati", ((.05, .26), (.31, .39), (.44, .94)), isi="UkirJati"); xc = (x0 + x1) / 2
                for z in (1, -1):                                       # a raised flame shaped ornament on the tall panel
                    H.solid("Jati", Polygon([(xc - .10, 1.10), (xc, 1.02), (xc + .10, 1.10), (xc + .13, 1.32), (xc + .06, 1.52), (xc, 1.78), (xc - .06, 1.52), (xc - .13, 1.32)]).buffer(-.02).buffer(.02).difference(Polygon([(xc - .06, 1.14), (xc, 1.09), (xc + .06, 1.14), (xc + .08, 1.32), (xc, 1.60), (xc - .08, 1.32)])), (0, 0, .006 if z > 0 else -.020), R, UP, .014, back=True); H.lump("Jati", (xc, 1.30, z * .012), .07, .035, 0, 0, .5, 1, 0); H.bent("Kuning3", [(s * .045, .92, z * .018), (s * .045, .95, z * .055), (s * .038, 1.06, z * .062), (s * .045, 1.17, z * .055), (s * .045, 1.20, z * .018)], .010, 9, step=.02)
                H.engsel(s * (a - .003), (.35, 1.05, 1.75))


@part
def pintu_kayu(H, w=.80, h=2.04, bulat=True, name="Daun kamar", mat="Panel", kawat=False, open_=-1.45, isi=None):
    """A bedroom door of six panels; kawat: the kitchen door with a wire screen above."""
    a = w / 2; H.kusen(w, h, .12, .055, mat)
    with daun(H, name, (a, 0, 0), openAngle=open_):
        if kawat:
            full = rect(-a + .003, .008, a - .003, h - .004); q = (rect(-a + .10, .10, a - .10, .80), rect(-a + .10, .94, a - .10, h - .11)); H.solid(mat, full.difference(q[0]).difference(q[1]), (0, 0, -.019), R, UP, .038, back=True, tex=.5); H.box(mat, -a + .098, a - .098, .098, .802, -.007, .007, .4); H.soft(mat, (0, .45, 0), (w - .27, .62, .031), .010, .5); H.jaring("KawatDiamond", (-a + .10, .94, 0), (a - .10, .94, 0), (a - .10, h - .11, 0), (-a + .10, h - .11, 0), .030, n=3)
        else:
            H.papan_pintu(-a + .003, a - .003, .008, h - .004, mat, ((.05, .30), (.36, .56), (.62, .95)), 2, isi=isi)
        H.gagang(-a + .06, .98, -1, bulat=bulat); H.engsel(a - .002, (.3, 1.0, 1.75), .02)


@part
def pintu_pvc(H, w=.70, h=1.95, name="Daun kamar mandi"):
    a = w / 2; H.kusen(w, h, .09, .045, "PvcBiru")
    with daun(H, name, (a, 0, 0), openAngle=-1.45):
        s = rect(-a + .003, .02, a - .003, h - .004); q = rect(-a + .14, .16, a - .14, .52); H.solid("PvcBiru", s.difference(q), (0, 0, -.015), R, UP, .030, back=True, grid=.18)
        for i in range(8):
            with H.at(0, .182 + i * .045, 0, pitch=38, solid=False):
                H.box("PvcBiru", -a + .14, a - .14, -.022, .022, -.003, .003)
        [H.solid("PvcBiru", Polygon([(-a + .12, .14), (a - .12, .14), (a - .12, .54), (-a + .12, .54)]).difference(q), (0, 0, .015 if z > 0 else -.020), R, UP, .005, back=True) for z in (1, -1)]; H.gagang(-a + .055, .98, -1, bulat=True, z=.016); H.soft("Reel", (-a + .05, 1.24, -.020), (.09, .035, .008), .003); H.rod("Reel", (-a - .01, 1.24, -.028), (-a + .08, 1.24, -.028), .005, 7); H.engsel(a - .002, (.3, 1.65), .016)


@part
def pintu_harmonika(H, w=2.2, h=2.3):
    """The folding scissor gate of an old shop, two halves."""
    a = w / 2; H.box("BajaPintu", -a - .05, a + .05, h, h + .07, -.05, .05); H.box("BajaPintu", -a, a, 0, .015, -.03, .03); [H.box("BajaPintu", s * (a + .025) - .025, s * (a + .025) + .025, 0, h, -.05, .05) for s in (-1, 1)]; [H.block(*sorted((s * a, s * (a + .05))), -.05, .05, h) for s in (-1, 1)]
    for s, name in ((-1, "Lipat kiri"), (1, "Lipat kanan")):
        with daun(H, name, (s * a, 0, 0), openScale=.24):
            n = 8; xs = [s * (a - (a - .008) * i / (n - 1)) for i in range(n)]
            for i, x in enumerate(xs):
                [H.box("BajaPintu", x - .010, x + .010, .02, h - .01, z - .005, z + .005) for z in (-.016, .016)]
            for y in (.30, .86, 1.42, 1.98):
                for i in range(n - 2):
                    for d in (-1, 1):
                        H.beam("BajaPintu", (xs[i], y - d * .20, d * .007), (xs[i + 2], y + d * .20, d * .007), .020, .004, F)
            H.box("BajaPintu", xs[-1] - .018, xs[-1] + .018, .02, h - .01, -.022, .022)
            if s < 0:
                H.soft("BajaPintu", (-.03, 1.02, .03), (.10, .12, .02), .004)
                with H.at(-.0, .92, .045, solid=False):
                    H.gembok(1.6, up=True)


@part
def pintu_gulung(H, w=2.0, h=2.2, buka=.0, name="Gulungan"):
    """A rolling shutter in its rails with the drum above."""
    a = w / 2; [(H.box("BajaPintu", s * (a + .03) - .04, s * (a + .03) + .04, 0, h + .05, -.045, .045), H.block(*sorted((s * a, s * (a + .07))), -.05, .05, h)) for s in (-1, 1)]; H.turned("BajaPintu", (-a - .07, h + .16, -.02), R, [(0, 0), (0, .17), (.012, .175), (.012, .165), (w + .128, .165), (w + .128, .175), (w + .14, .17), (w + .14, 0)], 30)
    with _gulung(H, name, h):
        n = round((h - .06) / .085); H.quiet.append("BajaPintu")
        for i in range(n):
            y = .10 + i * (h - .06) / n; H.put("BajaPintu", *_bilah(-a, a, y, (h - .06) / n))
        H.box("BajaGelap", -a, a, .0, .10, -.02, .02); [H.box("Reel", x - .05, x + .05, .04, .055, .02, .045) for x in (-a * .5, a * .5)]
        with H.at(0, .05, .035, solid=False):
            H.gembok(1.5, up=True)


def _bilah(x0, x1, y, d):
    """One curved slat of a shutter, seen from both sides."""
    q = [(y + d * t, z) for t, z in ((0, -.008), (.10, .004), (.35, .012), (.65, .012), (.90, .004), (1., -.008))]; p, t, n = skin(np.array([[(x0, a, z), (x1, a, z)] for a, z in q]))[:3]; f = 1 if n[:, 2].sum() > 0 else -1; t = t if f > 0 else t[:, ::-1]; return turn_in(p, t, n * f, p[:, :2]), turn_in(p - n * f * .002, t[:, ::-1], -n * f, p[:, :2])


def _gulung(H, name, h):
    """Opened, the curtain shrinks up into its drum."""
    return daun(H, name, (0, h, 0), openStretch=.07)


@part
def pintu_kaca(H, w=1.5, h=2.1, top=.42):
    """An aluminium shop door of two glass leaves."""
    a = w / 2; t = .05; H.kusen(w, h + top, .10, t, "BajaPagar"); H.box("BajaPagar", -a, a, h, h + t, -.05, .05); H.quad("Glass", (-a, h + t, 0), (a, h + t, 0), (a, h + top, 0), (-a, h + top, 0))
    for s, n, g in ((-1, "Kaca kiri", 1.45), (1, "Kaca kanan", -1.45)):
        with daun(H, n, (s * a, 0, 0), openAngle=g):
            x0, x1 = sorted((s * .003, s * (a - .003))); [H.box("BajaPagar", *q, -.022, .022) for q in ((x0, x0 + .055, .01, h - .003), (x1 - .055, x1, .01, h - .003), (x0, x1, .01, .12), (x0, x1, h - .08, h - .003))]; H.quad("Glass", (x0 + .055, .12, 0), (x1 - .055, .12, 0), (x1 - .055, h - .08, 0), (x0 + .055, h - .08, 0)); [H.bent("Chrome", [(s * .032, .80, z * .022), (s * .032, .80, z * .065), (s * .032, 1.25, z * .065), (s * .032, 1.25, z * .022)], .011, 9, step=.03) for z in (-1, 1)]


@part
def pintu_darurat(H, w=.92, h=2.08):
    """The red emergency door with its push bar."""
    a = w / 2; H.kusen(w, h, .12, .05, "MerahPintu")
    with daun(H, "Daun darurat", (a, 0, 0), openAngle=1.45):
        H.soft("MerahPintu", (0, h / 2 + .003, 0), (w - .006, h - .010, .045), .004); H.box("Reel", -a + .02, a - .02, .02, .28, .0226, .0236); H.box("Reel", -a + .02, a - .02, .02, .28, -.0236, -.0226); H.engsel(a - .002, (.3, 1.05, 1.8), .024)
        H.box("BajaGelap", -a + .06, -a + .14, .94, 1.08, .022, .075); H.box("BajaGelap", a - .14, a - .06, .94, 1.08, .022, .075); H.soft("Reel", (0, 1.01, .085), (w - .16, .045, .028), .010); H.box("BajaGelap", a - .34, a - .10, h - .12, h - .05, .022, .07); H.beam("BajaGelap", (a - .28, h - .085, .08), (-.05, h - .035, .06), .02, .008, F)
        H.pic("pintu darurat", lambda: darurat_(), (-.19, 1.34, .0238), R, .38, .34); H.pic("pintu darurat", lambda: darurat_(), (.19, 1.34, -.0238), L, .38, .34)


def darurat_():
    im = Image.new("RGB", (380, 340), (196, 44, 40)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, 370, 330), 18, outline=(255, 255, 255), width=8); d.text((190, 84), "PINTU", (255, 255, 255), pt(74), "mm"); d.text((190, 156), "DARURAT", (255, 255, 255), pt(74), "mm"); d.line((60, 204, 320, 204), (255, 255, 255), 5); d.text((190, 244), "Dorong untuk keluar", (255, 255, 255), pt(33), "mm"); d.polygon([(130, 290), (222, 290), (222, 274), (256, 298), (222, 320), (222, 304), (130, 304)], (255, 255, 255)); return im


@part
def pagar_dorong(H, w=3.4, h=1.7, mat="BajaPagar", buka=None):
    """The sliding iron gate of a driveway, with a small door for people in it."""
    a = w / 2; H.box("BajaGelap", -a - .1, a + w * .75, 0, .02, -.02, .02); [(H.box(mat, a + .02, a + .10, 0, h + .16, z - .04, z + .04), H.block(a + .02, a + .1, z - .04, z + .04, h)) for z in (-.09, .09)]; H.box(mat, a + .02, a + .10, h + .08, h + .16, -.09, .09)
    dw, dx = .80, -a + .28
    def isi(x0, x1, y0=.12):
        n = round((x1 - x0) / .115); [(H.box(mat, x - .008, x + .008, .62, h + .10, -.008, .008), H.lathe(mat, (x, h + .10, 0), [(0, .014), (.02, .012), (.07, 0)], 6)) for x in np.linspace(x0, x1, n + 1)[1:-1]]; H.box(mat, x0, x1, y0, .60, -.004, .004); H.soft(mat, ((x0 + x1) / 2, (y0 + .60) / 2, 0), (x1 - x0 - .16, .34, .026), .008) if x1 - x0 > .3 else None; [H.box(mat, x0, x1, y, y + .04, -.02, .02) for y in (y0, .58, h - .06)]
    with daun(H, "Pagar dorong", (0, 0, 0), openShift=geser(H, (w * .82, 0, 0))):
        [H.box(mat, x - .025, x + .025, .08, h, -.025, .025) for x in (-a + .025, dx - .03, dx + dw + .03, a - .025, (dx + dw + a) / 2)]; H.box(mat, -a, a, .07, .12, -.025, .025); H.box(mat, -a, a, h - .02, h + .03, -.025, .025); isi(-a + .05, dx - .055); isi(dx + dw + .055, (dx + dw + a) / 2 - .025); isi((dx + dw + a) / 2 + .025, a - .05)
        [H.turned("Reel", (x, .055, -.018), F, [(0, 0), (0, .05), (.008, .042), (.028, .042), (.036, .05), (.036, 0)], 18) for x in (-a + .30, a - .30)]; H.bent("Reel", [(-a + .03, .95, .025), (-a + .03, .95, .06), (-a + .03, 1.15, .06), (-a + .03, 1.15, .025)], .009, 8, step=.03)
        with daun(H, "Pintu kecil", (dx, 0, 0), openAngle=1.35):
            [H.box(mat, x - .018, x + .018, .14, h - .04, -.018, .018) for x in (dx + .018, dx + dw - .018)]; isi(dx + .036, dx + dw - .036, .14)
            with H.at(dx + dw - .03, 1.0, .03, solid=False):
                H.soft("Reel", (0, 0, 0), (.08, .06, .014), .004); H.rod("Reel", (-.03, 0, .012), (.07, 0, .012), .006, 8)
                with H.at(.0, -.09, .016, solid=False):
                    H.gembok(1.3, up=True)


@part
def pagar_kampung(H, w=1.1, h=.95):
    """The small wooden gate between two posts."""
    a = w / 2; [(H.P(s * (a + .05) - .05, s * (a + .05) + .05, 0, h + .16, -.05, .05, "y", "KayuPagar"), H.block(*sorted((s * a, s * (a + .1))), -.05, .05, h)) for s in (-1, 1)]
    with daun(H, "Pagar kayu", (-a, 0, 0), openAngle=1.4):
        [H.P(-a + .02, a - .02, y - .035, y + .035, -.020, .005, "x", "KayuPagar") for y in (.25, h - .24)]; H.beam("KayuPagar", (-a + .05, .27, -.010), (a - .06, h - .26, -.010), .06, .022, F); n = 8
        for i in range(n):
            x = -a + .02 + (w - .04) * (i + .5) / n; t = .88 + .12 * np.sin((i + .5) / n * np.pi); y = h * t; H.solid("KayuPagar", Polygon([(x - .042, .06), (x + .042, .06), (x + .042, y - .05), (x, y), (x - .042, y - .05)]), (0, 0, .005), R, UP, .022, back=True, tex=.5); [H.lump("BajaGelap", (x, q, .028), .010, .004, 0, 0, 1, 1, 0) for q in (.25, h - .24)]
        [H.beam("BajaGelap", (-a - .02, y, .030), (-a + .26, y, .030), .03, .005, F) for y in (.25, h - .24)]; H.box("BajaGelap", a - .16, a + .02, h * .55, h * .55 + .03, .027, .037)


@part
def set_kunci_pintu(H):
    """Handle, knob, hinge, padlock and doorstop on a board."""
    H.P(-.36, .36, 0, .030, -.20, .20, "x", "Oak")
    with H.at(-.25, .030, .02, pitch=-90, solid=False):
        _satu_gagang(H)
    H.turned("Kuning3", (-.06, .030, -.06), UP, [(0, 0), (0, .034), (.006, .032), (.010, .012), (.030, .013), (.038, .028), (.056, .031), (.070, .018), (.073, 0)], 24)
    for s in (-1, 1):
        H.box("Reel", *sorted((.12 + s * .004, .12 + s * .046)), .030, .034, -.13, -.01); [H.disc("BajaGelap", .12 + s * .027, .034, z, .005, .001, 10) for z in (-.11, -.07, -.03)]
    H.rod("Reel", (.12, .035, -.132), (.12, .035, -.008), .007, 9)
    with H.at(-.06, .030, .14, 20, solid=False):
        H.gembok(1.7)
    with H.at(.05, .030, .12, 50, solid=False):
        H.kunci("Brass"); 
    q = Polygon([(-.05, 0), (.05, 0), (.05, .035), (.035, .040), (-.05, .008)]); H.solid("KaretGelap2", q, (.26, .030, .10), R, UP, .035, back=True)
    H.block(-.36, .36, -.2, .2, .1)


LOOK["KaretGelap2"] = _flat((52, 54, 58), .6)


def _satu_gagang(H):
    H.soft("Reel", (0, 0, .004), (.046, .20, .008), .010); H.bent("Reel", [(0, .04, .005), (0, .04, .046), (.02, .04, .052), (.11, .038, .048)], .009, 9, step=.012); H.box("Black", -.0035, .0035, -.06, -.034, .008, .0085); H.turned("Black", (0, -.034, .0078), F, [(0, 0), (0, .006), (.0008, .006), (.0009, 0)], 10)

