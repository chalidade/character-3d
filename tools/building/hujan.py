"""Rainy day things: umbrellas open and folded, bags, raincoats on their stands. Same rules as alat_kerja.py."""
from alat_kerja import *
from perabotan import _flat, _grain

A_ = np.array; TAU = 2 * np.pi
P3 = lambda *p: A_(p, float)
LOOK.update(Bambu3=_grain((196, 150, 84), (18, .06), (2, .05), rough=.55, coat=.2), KainPayung=_grain((34, 35, 40), (30, .05), (1, .04), rough=.55), PayungBiru=_grain((38, 84, 160), (30, .04), (1, .04), rough=.5), Jeruji=_flat((176, 180, 186), .28, .9), KepalaP=_flat((30, 31, 34), .45),
            Bening=_flat((222, 236, 244), .08, 0, alpha=.30, double=True, coat=.6), KainNavy=_grain((44, 60, 98), (26, .06), (1, .07), rough=.85), NavyMuda=_grain((56, 74, 116), (26, .06), (1, .07), rough=.85), Terpal=_grain((226, 172, 40), (24, .05), (1, .03), rough=.45, coat=.25), HitamT=_grain((46, 48, 54), (20, .05), (1, .07), rough=.8),
            AbuT=_grain((78, 82, 92), (20, .05), (1, .07), rough=.85), JalaT=lambda M, n: M(n, image=jala_gelap(), rough=.8), Skotlait=_flat((222, 226, 230), .22, .55), Ritsleting=_flat((24, 25, 28), .5), Kanvas=_grain((230, 220, 196), (30, .04), (1, .06), rough=.95), KulitM=_grain((150, 104, 62), (8, .06), rough=.6),
            HujanNavy=_grain((40, 58, 104), (26, .035), (6, .03), rough=.38, coat=.3), HujanHijau=_grain((52, 132, 74), (26, .035), (6, .03), rough=.40, coat=.3), TepiKuning=_flat((236, 196, 60), .5), HujanBiru=_grain((46, 96, 176), (26, .035), (6, .03), rough=.38, coat=.3), HujanMerah=_grain((206, 52, 52), (26, .035), (6, .03), rough=.38, coat=.3), MikaL=_flat((206, 214, 222), .15, .1, coat=.7),
            Pelangi=lambda M, n: M(n, image=pelangi(), rough=.16, coat=.5, double=True), AlasBesi=_flat((150, 156, 164), .45, .5))


def jala_gelap(n=96):
    y, x = np.mgrid[:n, :n]; k = np.minimum(np.abs((x + y) % 12 - 6), np.abs((x - y) % 12 - 6)) / 6; return Image.fromarray(np.stack([26 + 46 * k] * 3, 2).astype(np.uint8))


def pelangi(n=512):
    """Thin plastic with soft bands of colour, see-through."""
    y, x = np.mgrid[:n, :n] / n; t = x * 2 + .5 * np.sin(y * TAU) + .8 * noise(n, (70, .3), seed=4); c = np.stack([.80 + .18 * np.sin(TAU * (t + k)) for k in (0, .33, .66)], 2); a = np.clip(.50 + noise(n, (14, .10), (3, .03), seed=5), .3, .8)
    return Image.fromarray((np.concatenate([np.clip(c, 0, 1), a[..., None]], 2) * 255).astype(np.uint8), "RGBA")


def kain(H, mat, g, uv=None, tebal=.0022, luar=None, dalam=None, bening=False):
    """A cloth from a grid of points with a face on both sides; luar: a point well inside, away from which the outer face looks."""
    g = np.asarray(g, float); p, t, n, q = skin(g, False, False)[:4]; q = q if uv is None else np.asarray(uv, float).reshape(-1, 2)
    close = np.allclose(g[:, 0], g[:, -1], atol=1e-6)
    if close:
        m = n.reshape(*g.shape); e = unit(m[:, 0] + m[:, -1]); m[:, 0] = m[:, -1] = e; n = m.reshape(-1, 3)
    if luar is not None and ((p - A_(luar)) * n).sum() < 0:
        t, n = t[:, ::-1], -n
    H.put(mat, turn_in(p, t, n, q))
    if not bening:
        H.put(dalam or mat, turn_in(p - n * tebal, t[:, ::-1], -n, q))


# --- umbrellas --------------------------------------------------------------------------------------------------------------------------
def lukis(n=1024, r0=.30):
    """Oiled paper seen from above, with garlands of flowers."""
    im = image((226, 190, 128), noise(n, (60, .05), (8, .03), (1.5, .02), seed=8)); d = ImageDraw.Draw(im); c = n / 2; g = np.random.default_rng(3)
    for r in (.47, .44, .16, .13): d.ellipse([c - n * r, c - n * r, c + n * r, c + n * r], outline=(176, 74, 54), width=5)
    for k in range(14):
        a = TAU * k / 14; r = n * (.33 if k % 2 else .28); x, y = c + r * np.cos(a), c + r * np.sin(a)
        for j in range(5):
            b = a + 1.2 + j * .9; u, v = x + 40 * np.cos(b), y + 40 * np.sin(b); d.ellipse([u - 15, v - 9, u + 15, v + 9], fill=[(92, 132, 78), (120, 150, 84)][j % 2])
        m = [(206, 70, 78), (228, 128, 120), (196, 86, 120)][k % 3]
        for j in range(7):
            b = TAU * j / 7; u, v = x + 19 * np.cos(b), y + 19 * np.sin(b); d.ellipse([u - 14, v - 14, u + 14, v + 14], fill=m, outline=tuple(int(q * .8) for q in m))
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(240, 206, 96))
    return im


LOOK["Geulis"] = lambda M, n: M(n, image=lukis(), rough=.5, coat=.35)


def kanopi(H, mats, R_, y, drop, n=8, p=1.9, rib="Jeruji", tuas=.5, turun=.26, inner=None, bening=False, rr=.0022, lekuk=.05):
    """The open cloth with its ribs; its top at height y on the pole."""
    s = 7; m = 13; ribs = [TAU * i / n for i in range(n)]; vs = np.linspace(.015, 1, m); Y = lambda v: y - drop * v ** p
    for i, a in enumerate(ribs):
        w = np.pi / n; f = np.linspace(-w, w, s); k = f / w; g = np.array([[(lambda r: (r * np.cos(a + w + q), Y(v) + .05 * R_ * v * v * (1 - u * u) * .35, r * np.sin(a + w + q)))(R_ * v * (1 - v * (1 - np.cos(w) / np.cos(q))) * (1 - lekuk * v ** 5 * (1 - u * u))) for q, u in zip(f, k)] for v in vs])
        kain(H, mats[i % len(mats)], g, uv=np.stack([.5 + g[..., 0] / R_ * .49, .5 + g[..., 2] / R_ * .49], 2), luar=(0, y - 3 * R_, 0), dalam=inner, bening=bening)
        c = lambda v, dy=.004: (R_ * v * np.cos(a), Y(v) - dy, R_ * v * np.sin(a))
        H.bent(rib, [c(v) for v in np.linspace(.03, 1.005, 8)], rr, 5, step=.05); H.rod(rib, (0, y - turun, 0), c(tuas), rr, 5); H.lathe(rib, c(1.0, .010), [(0, 0), (.003, rr * 2.2), (.012, rr * 2.2), (.014, 0)], 6)


def gagang_j(H, mat="KepalaP", y=0., r=.012, w=.042):
    a = np.linspace(0, np.pi * 1.12, 12); tabung_(H, mat, np.vstack([[(0, y + .16, 0), (0, y + .10, 0), (0, y + .05, 0)], np.stack([w - w * np.cos(a), y + .042 - w * np.sin(a) * 1.05, 0 * a], 1)]), np.r_[np.full(14, r), r * .7], 12, atas=(0, 0, 1.))


def rebah_(H, R_, tinggi, draw):
    """The open umbrella lies on the ground on its handle and its rim; tinggi: how far the rim is above the handle's end."""
    t = np.degrees(np.arctan2(tinggi, R_)); c, s = np.cos(np.radians(t)), np.sin(np.radians(t))
    with H.at(-R_ * .35 * c, .012, 0, roll=-t):
        draw()


@part
def payung_geulis(H, R_=.52):
    def go():
        H.rod("Bambu3", (0, 0, 0), (0, .80, 0), .011, 12); [H.lathe("Bambu3", (0, v, 0), [(0, .011), (.003, .0132), (.007, .0132), (.010, .011)], 12) for v in (.10, .30, .52)]
        kanopi(H, ["Geulis"], R_, .80, .17, 20, 1.12, "Bambu3", .55, .13, rr=.0035, lekuk=.0); H.lathe("Kayu3" if "Kayu3" in LOOK else "Oak", (0, .785, 0), [(0, .030), (.018, .026), (.034, .012), (.055, .009), (.060, 0)], 16); H.lathe("Oak", (0, .645, 0), [(0, .012), (.004, .024), (.032, .024), (.036, .012)], 14)
    rebah_(H, R_, .62, go)


@part
def payung_hitam(H, R_=.54):
    def go():
        H.rod("Jeruji", (0, .12, 0), (0, .90, 0), .0055, 10); gagang_j(H); kanopi(H, ["KainPayung"], R_, .86, .20, 8); H.lathe("Jeruji", (0, .86, 0), [(0, .010), (.012, .006), (.055, .004), (.060, 0)], 10); H.lathe("KepalaP", (0, .585, 0), [(0, .007), (.003, .013), (.030, .013), (.034, .007)], 12)
    rebah_(H, R_, .66, go)


@part
def payung_golf(H, R_=.68):
    def go():
        H.rod("KepalaP", (0, .22, 0), (0, 1.0, 0), .008, 10); H.lathe("KepalaP", (0, 0, 0), [(0, 0), (0, .012), (.01, .018), (.10, .0165), (.21, .019), (.23, .012), (.235, .008)], 16); [H.lathe("HitamT", (0, .03 + i * .022, 0), [(0, .017), (.004, .0195), (.010, .0195), (.014, .017)], 16) for i in range(8)]
        kanopi(H, ["PayungBiru", "KuningP"], R_, .97, .24, 8, rr=.003); H.lathe("KepalaP", (0, .97, 0), [(0, .012), (.014, .007), (.05, .005), (.055, 0)], 10)
    rebah_(H, R_, .73, go)


LOOK["KuningP"] = _grain((244, 200, 44), (30, .04), (1, .04), rough=.5)


@part
def payung_bening(H, R_=.44):
    def go():
        H.rod("BesiPutih", (0, .12, 0), (0, .84, 0), .0055, 10); gagang_j(H, "BesiPutih"); kanopi(H, ["Bening"], R_, .82, .27, 8, 2.1, "BesiPutih", turun=.30, bening=True); H.lathe("BesiPutih", (0, .82, 0), [(0, .010), (.012, .006), (.05, .004), (.054, 0)], 10)
        a = np.linspace(0, TAU, 8 * 5 + 1); w = np.pi / 8; q = (a % (2 * w)) - w; r = R_ * np.cos(w) / np.cos(q) * (1 - .05 * (1 - (q / w) ** 2)) ; H.bent("BesiPutih", np.stack([r * np.cos(a), .55 + .0077 * (1 - (q / w) ** 2), r * np.sin(a)], 1), .0022, 5, step=.02)
    rebah_(H, R_, .55, go)


@part
def payung_lipat(H, R_=.46):
    def go():
        [H.rod("Jeruji", (0, a, 0), (0, b, 0), r, 10) for a, b, r in ((.08, .30, .0065), (.28, .45, .0052), (.43, .57, .0042))]; H.lathe("KepalaP", (0, 0, 0), [(0, 0), (0, .014), (.012, .018), (.075, .016), (.085, .008), (.09, .006)], 16); H.lathe("Red", (0, .048, .0165), [(0, .005), (.006, .005)], 8)
        kanopi(H, ["PayungBiru"], R_, .565, .16, 8); H.lathe("KepalaP", (0, .565, 0), [(0, .012), (.008, .010), (.018, .006), (.020, 0)], 12); H.hose("KepalaP", [(0, .004, .01), (.03, -.0, .05), (0, .0, .085), (-.03, 0, .05), (0, .004, .012)], .0016)
    rebah_(H, R_, .405, go)


def kuncup(H, mat, y0, y1, r, n=8, putar=1.0, pita="KepalaP"):
    """The cloth of a shut umbrella wound round the pole, wide end down at y0."""
    a = np.linspace(0, TAU, n * 6 + 1); v = np.linspace(0, 1, 16); g = np.array([[(lambda q: (q * np.cos(f), y0 + (y1 - y0) * u + .010 * np.cos(n * f) * (1 - u) ** 6, q * np.sin(f)))((r * (1 - .72 * u ** 1.4)) * (1 + .16 * ((n * (f + putar * u) / TAU) % 1 - .5) * 2 * (1 - .3 * u))) for f in a] for u in v]); kain(H, mat, g, luar=(0, (y0 + y1) / 2, 0), uv=np.stack(np.broadcast_arrays(a[None] * .3, v[:, None] * 2), 2))
    b = y0 + (y1 - y0) * .28; H.lathe(pita, (0, b, 0), [(0, r * .98), (.001, r * 1.06), (.016, r * 1.05), (.017, r * .97)], 24); H.box("Skotlait", -.006, .006, b + .003, b + .013, r * 1.03, r * 1.07)


@part
def payung_kuncup(H):
    """The long black one shut, lying down with its handle to the left."""
    with H.at(-.44, .034, 0, yaw=0, roll=-90, solid=False):
        gagang_j(H); H.rod("Jeruji", (0, .14, 0), (0, .92, 0), .0055, 10); kuncup(H, "KainPayung", .20, .84, .034); H.lathe("Jeruji", (0, .86, 0), [(0, .009), (.012, .006), (.055, .004), (.060, 0)], 10)


@part
def payung_saku(H):
    """The compact one in its cover, standing."""
    H.lathe("PayungBiru", (0, 0, 0), [(0, 0), (0, .022), (.006, .027), (.10, .028), (.20, .027), (.206, .024), (.206, 0)], 24); H.lathe("NavyMuda", (0, .190, 0), [(0, .0285), (.010, .0285)], 24); H.lathe("KepalaP", (0, .204, 0), [(0, .020), (.05, .018), (.058, .012), (.058, 0)], 18); H.hose("KepalaP", [(0, .255, .010), (.02, .27, .03), (.035, .21, .045), (.025, .16, .04), (.005, .22, .03), (0, .255, .012)], .002)


@part
def payung_saku_rebah(H):
    with H.at(-.10, .028, 0, roll=-90, solid=False):
        H.payung_saku()


# --- bags -------------------------------------------------------------------------------------------------------------------------------
def rits(H, pts, kepala=None, r=.0032):
    """A zip along a path, with its slider."""
    H.bent("Ritsleting", pts, r, 5, step=.015)
    if kepala is not None:
        H.lump("Jeruji", kepala, .012, .005, 0, 0, .7, 1, 0); H.ribbon("Jeruji", [A_(kepala, float), A_(kepala, float) - [0, .013, -.003], A_(kepala, float) - [0, .024, -.003]], R, .005, .0015)


def tali_bahu(H, mat, x, h, z, turun, w=.062, bantal=.012):
    """Two padded straps on the back (towards -z) from the top down to the bottom corners."""
    for s in (-1, 1):
        H.ribbon(mat, [(s * x * .55, h * .93, z + .01), (s * x * .62, h * 1.00, z - .045), (s * x * .85, h * .84, z - .100), (s * x * 1.0, h * .58, z - .105), (s * x * 1.05, h * .40, z - .075)], R, w, bantal); H.ribbon("Dark", [(s * x * 1.05, h * .42, z - .080), (s * x * 1.12, h * .22, z - .055), (s * x * 1.15, h * .07, z + .012)], R, .024, .003); H.box("Dark", s * x * 1.05 - .018, s * x * 1.05 + .018, h * .385, h * .425, z - .088, z - .070, .3)
        H.ribbon("Dark", [(s * x * .85 - .03, h * .80, z - .112), (s * x * .85 + .03, h * .80, z - .112)], UP, .012, .002)


@part
def ransel_sekolah(H, w=.31, h=.45, d=.15):
    m = "KainNavy"; H.soft(m, (0, h * .48, 0), (w, h * .96, d), .065, .4); H.soft(m, (0, h * .30, d * .60), (w * .88, h * .50, .075), .030, .4); H.soft("NavyMuda", (0, h * .19, d * .60 + .036), (w * .80, h * .26, .014), .010, .4); H.soft("Dark", (0, .022, .012), (w * .96, .040, d * 1.1), .018, .4)
    f = d * .5 + .003; rits(H, [(-w * .47, h * .52, f - .022), (-w * .46, h * .78, f - .020), (-w * .30, h * .925, f - .022), (0, h * .955, f - .024), (w * .30, h * .925, f - .022), (w * .46, h * .78, f - .020), (w * .47, h * .52, f - .022)], (w * .43, h * .845, f - .012)); k = d * .60 + .040; rits(H, [(-w * .36, h * .455, k - .003), (0, h * .475, k), (w * .36, h * .455, k - .003)], (w * .28, h * .458, k + .001)); rits(H, [(-w * .34, h * .295, k + .006), (w * .34, h * .295, k + .006)], (-w * .28, h * .292, k + .010))
    H.box("KulitM", -.036, .036, h * .70, h * .755, d * .5 - .002, d * .5 + .004, .4); H.box("KulitM", w * .18, w * .32, h * .10, h * .135, k + .001, k + .006, .4)
    for s in (-1, 1): H.soft("NavyMuda", (s * w * .50, h * .22, .005), (.040, h * .36, d * .70), .016, .4); H.bent("Dark", [(s * w * .56, h * .395, -d * .30), (s * w * .575, h * .385, .005), (s * w * .56, h * .395, d * .34)], .004, 6, step=.02)
    H.ribbon("Dark", [(-.045, h * .94, -d * .30), (-.040, h * 1.05, -d * .32), (.040, h * 1.05, -d * .32), (.045, h * .94, -d * .30)], F, .022, .006); tali_bahu(H, m, w * .30, h, -d * .5, 0); H.soft("AbuT", (0, h * .50, -d * .5), (w * .62, h * .60, .022), .010, .4); H.block(-w / 2, w / 2, -d * .6, d, h)


@part
def ransel_kurir(H, w=.36, h=.50, d=.20):
    H.soft("Terpal", (0, h * .52, 0), (w, h * .92, d), .030, .4); H.soft("HitamT", (0, h * .13, 0), (w + .008, h * .25, d + .010), .024, .4)
    q = np.linspace(0, TAU * 1.5, 40); r = .050 - .020 * q / q[-1]; g = np.array([np.stack([0 * q + x, h * 1.03 + r * np.sin(q), .015 + r * np.cos(q)], 1) for x in (-w * .56, w * .56)]); kain(H, "Terpal", g, tebal=.004); H.soft("Terpal", (0, h * 1.03, .015), (w * 1.10, .070, .070), .032, .4); [H.lathe_x("HitamT", s * w * .555, h * 1.03, .015, .026) for s in (-1, 1)]
    f = d * .5; H.soft("HitamT", (0, h * .42, f + .018), (w * .80, h * .48, .050), .018, .4); rits(H, [(-w * .33, h * .60, f + .044), (w * .33, h * .60, f + .044)], (-w * .26, h * .598, f + .048), .004); H.box("Skotlait", -w * .395, w * .395, h * .245, h * .290, f + .041, f + .0455, .4); H.box("Skotlait", -w * .505, w * .505, h * .10, h * .125, -f * .5, f * 1.045)
    H.ribbon("Dark", [(0, h * 1.13, -.01), (0, h * 1.125, .04), (0, h * 1.03, .068), (0, h * .92, f + .012), (0, h * .70, f + .046)], R, .038, .003); H.box("Black", -.026, .026, h * .83, h * .90, f + .012, f + .032, .3); H.box("Dark", -.018, .018, h * .85, h * .88, f + .032, f + .036)
    for s in (-1, 1):
        H.soft("JalaT", (s * w * .515, h * .30, 0), (.036, h * .42, d * .74), .014, .5); H.bent("Dark", [(s * w * .555, h * .51, -d * .32), (s * w * .575, h * .50, 0), (s * w * .555, h * .51, d * .32)], .005, 6, step=.02)
        for y in (.62, .78): H.ribbon("Dark", [(s * w * .5, h * y, -d * .42), (s * w * .512, h * y, 0), (s * w * .505, h * y, d * .40), (s * w * .40, h * y, f + .006)], UP, .020, .003); H.box("Black", s * w * .512 - .008, s * w * .512 + .008, h * y - .018, h * y + .018, -.020, .024, .3)
    H.ribbon("Dark", [(-.05, h * .93, -d * .46), (-.045, h * 1.02, -d * .56), (.045, h * 1.02, -d * .56), (.05, h * .93, -d * .46)], F, .026, .006); tali_bahu(H, "HitamT", w * .30, h, -d * .5, 0, .070, .015); [H.soft("AbuT", (x, h * .52, -d * .5), (w * .28, h * .60, .030), .012, .4) for x in (-w * .20, w * .20)]; H.block(-w / 2, w / 2, -d * .6, d * .75, h * 1.12)


@part
def lathe_x(H, mat, x, y, z, r, t=.006):
    """A round end cap facing along x."""
    with H.at(x, y, z, roll=90, solid=False):
        H.lathe(mat, (0, -t / 2, 0), [(0, 0), (0, r), (t, r), (t, 0)], 20)


@part
def tas_selempang(H, w=.32, h=.22, d=.10):
    H.soft("AbuT", (0, h / 2, 0), (w, h, d), .030, .4); H.soft("AbuT", (0, h * .42, d * .5), (w * .90, h * .62, .034), .014, .4); H.soft("HitamT", (0, .020, 0), (w * .98, .036, d * 1.04), .016, .4); k = d * .5 + .019; rits(H, [(-w * .40, h * .64, k - .002), (w * .40, h * .64, k - .002)], (-w * .33, h * .635, k + .003)); rits(H, [(-w * .46, h * .84, d * .40), (0, h * .985, d * .24), (w * .46, h * .84, d * .40)][:1] + [(-w * .36, h * .945, d * .30), (0, h * .965, d * .30), (w * .36, h * .945, d * .30), (w * .46, h * .84, d * .40)], (w * .30, h * .955, d * .33)); H.box("Red", w * .24, w * .34, h * .20, h * .27, k - .003, k + .001)
    H.ribbon("HitamT", [(-w * .50, h * .80, 0), (-w * .62, h * .55, -.05), (-w * .66, .02, -.12), (-w * .30, .006, -.20), (w * .15, .006, -.215), (w * .55, .012, -.16), (w * .66, h * .35, -.06), (w * .50, h * .80, 0)], (0, .4, 1), .036, .003); [H.bent("Jeruji", [(s * w * .47, h * .74, -.020), (s * w * .52, h * .82, -.020), (s * w * .52, h * .82, .020), (s * w * .47, h * .74, .020)], .0025, 6, step=.01) for s in (-1, 1)]; H.block(-w / 2, w / 2, -d / 2, d / 2, h)


def anyam_warna(n=640, k=20):
    """Plastic strips woven over and under, their colours making diamonds."""
    im = np.zeros((n, n, 3)); C = [(226, 84, 128), (246, 206, 70), (76, 176, 160), (148, 98, 178), (240, 236, 224)]; y, x = np.mgrid[:n, :n]; s = n // k; i, j = x // s, y // s; u, v = (x % s) / s - .5, (y % s) / s - .5; over = (i + j) % 2 == 0
    a = A_(C, float)[(np.abs(i % 10 - 5) + np.abs(j % 10 - 5)) % 5]; b = A_(C, float)[(np.abs(i % 10 - 5) + np.abs(j % 10 - 5) + 1) % 5]; q = np.where(over, np.abs(v), np.abs(u)); l = np.where(over, np.abs(u), np.abs(v)); im = np.where(over[..., None], a, b) * (1.06 - .5 * q ** 2 - .55 * l ** 2)[..., None]; im[q > .45] *= .5
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))


LOOK["AnyamW"] = lambda M, n: M(n, image=anyam_warna(), rough=.38, coat=.3)


@part
def tas_anyam(H, w=.38, h=.29, d=.17):
    a = np.linspace(0, TAU, 57); sq = lambda k, y, z=1.: np.stack([k * w / 2 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .42, 0 * a + y, k * z * d / 2 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .42], 1); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sq(1, 0), axis=0), axis=1))]; c = c / c[-1] * 3
    v = np.linspace(0, 1, 8); kain(H, "AnyamW", np.array([sq(.80 + .20 * q ** .8, .004 + q * h, 1 - .10 * q) for q in v]), uv=np.stack(np.broadcast_arrays(c[None], v[:, None]), 2), luar=(0, h / 2, 0), tebal=.004); kain(H, "AnyamW", np.array([sq(k, .004) for k in (.01, .80)]), uv=np.stack(np.broadcast_arrays(c[None], A_([0, .3])[:, None]), 2), luar=(0, 1, 0), tebal=.004)
    tabung_(H, "PinkA", sq(1.0, h + .004, .90), np.full(57, .0065), 8)
    for s in (-1, 1): z = s * d * .45; q = np.linspace(0, np.pi, 17); H.ribbon("PinkA", [(-w * .22, h * .80, z + s * .004), (w * -.22, h, z + s * .002)], R, .022, .004); H.ribbon("PinkA", [(w * .22, h * .80, z + s * .004), (w * .22, h, z + s * .002)], R, .022, .004); tabung_(H, "PinkA", np.stack([-w * .22 * np.cos(q), h * .97 + .165 * np.sin(q) ** .75, z * (1 - .30 * np.sin(q))], 1), np.full(17, .0075), 10, atas=(0, 0, 1.))
    H.block(-w / 2, w / 2, -d / 2, d / 2, h)


LOOK["PinkA"] = _flat((212, 72, 116), .35, 0, coat=.4)


def sablon(n=900):
    im = image((230, 220, 196), noise(n, (40, .04), (1, .05), seed=6)); d = ImageDraw.Draw(im); c = (128, 88, 54); m = n / 2
    d.text((m, n * .27), "PASAR PAGI", c, pt(74, BLACK), "mm"); d.text((m, n * .80), "belanja bawa tas sendiri", c, pt(36), "mm"); d.rectangle([n * .20, n * .20, n * .80, n * .86], outline=c, width=5)
    d.polygon([(m, n * .33), (m + 140, n * .58), (m + 100, n * .70), (m - 100, n * .70), (m - 140, n * .58)], outline=c, width=7); d.polygon([(m, n * .39), (m + 84, n * .57), (m + 60, n * .66), (m - 60, n * .66), (m - 84, n * .57)], fill=c)
    for s in (-1, 1):
        for k in range(6): x, y = m + s * (168 + 9 * k), n * (.68 - .045 * k); d.ellipse([x - 20, y - 11, x + 20, y + 11], outline=c, width=5)
    return im


@part
def tas_kanvas(H, w=.36, h=.38, d=.10):
    """A cotton bag standing half open."""
    a = np.linspace(0, TAU, 49); v = np.linspace(0, 1, 9); g = np.array([np.stack([w / 2 * (.93 + .07 * q) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .5, 0 * a + .004 + q * h - .012 * q * np.sin(a) ** 2 , (d / 2 * (1 - .62 * q ** 1.3)) * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 + .006 * np.sin(5 * a + 3 * q) * q], 1) for q in v]); kain(H, "Kanvas", g, uv=np.stack(np.broadcast_arrays(a[None] * .4, v[:, None]), 2), luar=(0, h / 2, 0), tebal=.003); kain(H, "Kanvas", np.array([g[0] * [.02, 1, .02], g[0]]), luar=(0, 1, 0))
    b = lambda y: d / 2 * (1 - .62 * (y / h) ** 1.3) + .0075; k = np.linspace(-.115, .115, 7); y = np.linspace(.055, .315, 9); kain(H, "Sablon", np.array([[(p, q, b(q) - .006 * (abs(p) / .115) ** 3) for p in k] for q in y]), uv=[[((p + .115) / .23, (q - .055) / .26) for p in k] for q in y], luar=(0, .2, 0))
    for s in (-1, 1): z = s * d * .5 * .40; H.ribbon("Kanvas", [(-w * .20, h * .84, z + s * .010), (-w * .20, h * .99, z + s * .004), (-w * .13, h * 1.42, z * .5), (0, h * 1.55, z * .3), (w * .13, h * 1.42, z * .5), (w * .20, h * .99, z + s * .004), (w * .20, h * .84, z + s * .010)], R, .024, .003)
    H.block(-w / 2, w / 2, -d / 2, d / 2, h)


LOOK["Sablon"] = lambda M, n: M(n, image=sablon(), rough=.95)


@part
def tas_pinggang(H, w=.30, h=.14, d=.08):
    """Standing on its pouch, the belt closed behind it."""
    x = np.linspace(-1, 1, 21); r = np.sqrt(np.clip(1 - np.abs(x) ** 3.2, 0, 1)); tabung_(H, "HitamT", np.stack([x * w / 2, 0 * x + h * .52, -.05 * x ** 2], 1), np.maximum(r * d * .5, .002), 24, h / d); tabung_(H, "AbuT", np.stack([x * w * .38, 0 * x + h * .40, .022 - .03 * x ** 2], 1), np.maximum(r * d * .36, .002), 20, h * .72 / d / .72)
    rits(H, [(q * w * .42, h * (.90 - .20 * q * q), .022 - .05 * q * q) for q in np.linspace(-1, 1, 9)], (w * .20, h * .885, .024)); rits(H, [(q * w * .28, h * (.57 - .03 * q * q), .0485 - .030 * q * q) for q in np.linspace(-1, 1, 7)], (-w * .18, h * .565, .050))
    q = np.linspace(-.20 * np.pi, 1.20 * np.pi, 24); g = np.stack([.155 * np.cos(q), h * .52 + 0 * q, -.150 - .115 * np.sin(q)], 1); H.ribbon("Dark", g, UP, .036, .003); [H.soft("HitamT", (s * w * .47, h * .52, -.055), (.060, h * .50, .016), .006, .4) for s in (-1, 1)]; H.soft("Black", (0, h * .52, -.268), (.062, .044, .016), .006, .4); H.box("Dark", -.022, -.014, h * .52 - .023, h * .52 + .023, -.278, -.260); H.box("Red", w * .10, w * .19, h * .26, h * .34, .043, .0475)


# --- raincoats --------------------------------------------------------------------------------------------------------------------------
def dudukan(H, h=1.35, w=.17):
    H.box("AlasBesi", -w, w, 0, .022, -w, w, .5); H.rod("AlasBesi", (0, .02, 0), (0, h, 0), .013, 12); H.lathe("AlasBesi", (0, .02, 0), [(0, .035), (.02, .020), (.03, .013)], 16)


def tudung(H, mat, c, tepi=None, r=(.122, .160, .135), bening=False, buka=.92):
    """A hood round nobody, open towards +z; c: the middle of the head."""
    f = np.linspace(0, TAU, 37); t = np.linspace(0, 1, 13); T = buka + (np.pi - buka) * t; g = np.array([[(r[0] * np.sin(k) ** .85 * np.cos(q) * (1 + .03 * np.sin(6 * q + 4 * k)), r[1] * np.sin(k) ** .85 * np.sin(q) + (.030 * np.sin(q) if np.sin(q) > 0 else -.02 * (1 - i)), -r[2] * -np.cos(k) * (1.0 if np.cos(k) > 0 else 1.08) + .020 * max(0, np.sin(q)) * (1 - i) ** 2) for q in f] for i, k in zip(t, T)]) + A_(c, float)
    kain(H, mat, g, luar=c, bening=bening, uv=np.stack(np.broadcast_arrays(f[None] / TAU, t[:, None] * .6), 2)); tabung_(H, tepi or mat, g[0], np.full(37, .0055), 8, atas=(0, 0, 1.)); return g


def serut(H, x, y, z, mat="BesiPutih"):
    [(H.bent(mat, [(s * x, y, z), (s * (x + .008), y - .05, z + .016), (s * (x - .006), y - .11, z + .022)], .0024, 6, step=.01), H.lathe(mat, (s * (x - .006), y - .128, z + .022), [(0, .0035), (.018, .0045), (.020, .002)], 8)) for s in (-1, 1)]


def badan(prof, lipat=.0, n=9, seed=0.):
    """A body of cloth: prof rows (y, half width, half depth, z); returns the point at height y and angle f, a little further out by `o`."""
    q = A_(prof, float)[::-1]

    def at(y, f, o=0.):
        a, b, z = (np.interp(y, q[:, 0], q[:, i]) for i in (1, 2, 3)); k = 1 + lipat * np.interp(y, (q[0, 0], q[-1, 0]), (1, 0)) * np.sin(n * f + seed + 2.2 * y); c, s = np.cos(f), np.sin(f)
        return P3((a * k + o) * np.sign(c) * abs(c) ** .86, y, z + (b * k + o) * np.sign(s) * abs(s) ** .86)
    return at


def lilit(H, mat, at, y0, y1, o=0., m=2, f0=0., f1=TAU, n=49, bening=False, uvk=1.):
    f = np.linspace(f0, f1, n); y = np.linspace(y0, y1, m); g = np.array([[at(v, q, o) for q in f] for v in y]); kain(H, mat, g, luar=g.reshape(-1, 3).mean(0) - (0 if f1 - f0 > 6 else np.r_[0, 0, .3] * np.sign(np.sin((f0 + f1) / 2))), uv=np.stack(np.broadcast_arrays(f[None] / TAU * 2 * uvk, y[:, None] * uvk), 2), bening=bening); return g


def lengan(H, mat, pts, r, manset=None, ring=(), bening=False, flat=.9):
    """A sleeve or trouser leg along a path, open at its end; ring: shares of its length with a reflecting band."""
    q = smooth(pts, False, 10); t = np.linspace(0, 1, len(q)); w = np.interp(t, np.linspace(0, 1, len(r)), r) * (1 + .035 * np.sin(t * 34) * np.sin(np.pi * t)); d = unit(np.gradient(q, axis=0)); s = unit(np.cross(d, P3(0, 0, 1))); u = np.cross(s, d); a = np.linspace(0, TAU, 25); tube = lambda i, o=0.: np.array([q[k] + (w[k] + o) * (np.cos(a)[:, None] * s[k] + flat * np.sin(a)[:, None] * u[k]) for k in i])
    for i in (range(len(q)),): kain(H, mat, tube(i), luar=q[len(q) // 2], bening=bening, uv=np.stack(np.broadcast_arrays(a[None] / TAU, t[:, None] * 1.4), 2), tebal=.003)
    for k in ring:
        i = int(k * (len(q) - 1)); j = [max(i - 1, 0), i, min(i + 1, len(q) - 1)]; kain(H, "Skotlait", tube(j, .0035), luar=q[i])
    if manset: tabung_(H, manset, tube([len(q) - 1])[0], np.full(25, .006), 7)


@part
def jas_setelan(H):
    dudukan(H, 1.40); m = "HujanNavy"; at = badan([(1.47, .078, .074, -.005), (1.445, .115, .085, -.004), (1.40, .180, .102, 0), (1.34, .215, .122, .002), (1.15, .222, .134, .004), (.95, .232, .142, .004), (.76, .250, .152, .004)], .03, 8); lilit(H, m, at, .76, 1.47, m=18); tudung(H, m, (0, 1.595, .005)); serut(H, .045, 1.46, .085)
    for y in (1.16,): lilit(H, "Skotlait", at, y - .022, y + .022, .004, 3)
    H.quiet.append("Skotlait"); lilit(H, "NavyH", at, .775, 1.44, .006, 12, np.pi / 2 - .16, np.pi / 2 + .16, 7)
    for y in np.linspace(.86, 1.38, 6): p = at(y, np.pi / 2, .010); H.lathe_z("Jeruji", *p, .0075)
    for s in (-1, 1):
        lilit(H, "NavyH", at, .84, .97, .005, 5, np.pi / 2 - s * .95 - .27, np.pi / 2 - s * .95 + .27, 8); lilit(H, m, at, .95, .995, .011, 3, np.pi / 2 - s * .95 - .30, np.pi / 2 - s * .95 + .30, 8)
        lengan(H, m, [(s * .120, 1.355, 0), (s * .200, 1.310, 0), (s * .270, 1.11, .010), (s * .300, .87, .045)], (.050, .074, .066, .056), m, (.66,)); lengan(H, m, [(s * .105, .90, 0), (s * .118, .60, .004), (s * .125, .30, 0), (s * .128, .055, .004)], (.118, .108, .096, .098), m, (.62,), flat=1.05)
    H.block(-.2, .2, -.17, .17, 1.7)


LOOK["NavyH"] = _grain((32, 46, 84), (26, .035), (6, .03), rough=.4, coat=.3)


@part
def lathe_z(H, mat, x, y, z, r, t=.004):
    with H.at(x, y, z, pitch=90, solid=False):
        H.lathe(mat, (0, 0, 0), [(0, r), (t * .6, r), (t, r * .7), (t, 0)], 12)


def ponco(A0, A1, y0, y1, lipat=.05, n=11, bahu=.30, tepi=None, z0=0.):
    """The cloth of a poncho: from the neck (half sizes A0) over the shoulders to a hem (A1); y1 = hem height at the front and at the sides."""
    def at(f, s, o=0.):
        a, b = (A0[i] + (A1[i] - A0[i]) * ((s ** .52 if i == 0 else s ** .80)) for i in (0, 1)); c, e = np.cos(f), np.sin(f); w = 1 + lipat * s ** 1.1 * np.sin(n * f + .7) + .4 * lipat * s ** 2 * np.sin(2.3 * n * f)
        hem = y1[0] + (y1[1] - y1[0]) * abs(c) ** 2.2; y = y0 - (y0 - hem) * (bahu * s + (1 - bahu) * s ** 1.35); return P3((a * w + o) * np.sign(c) * abs(c) ** .92, y + o * .7, z0 + (b * w + o) * np.sign(e) * abs(e) ** .92)
    return at


def bentang(H, mat, at, s0, s1, f0=0., f1=TAU, n=73, m=12, o=0., bening=False):
    f = np.linspace(f0, f1, n); s = np.linspace(s0, s1, m); g = np.array([[at(q, v, o) for q in f] for v in s]); kain(H, mat, g, luar=(0, 0, 0) if f1 - f0 > 6 else (0, .6, 0), uv=np.stack(np.broadcast_arrays(f[None] / TAU * 4, s[:, None] * 1.5), 2), bening=bening); return g


@part
def jas_ponco(H):
    dudukan(H, 1.42); at = ponco((.085, .080), (.42, .225), 1.455, (.60, .84), .075, 9, .5); g = bentang(H, "HujanHijau", at, 0, 1, m=18, n=97); tabung_(H, "TepiKuning", g[-1], np.full(97, .008), 7); tudung(H, "HujanHijau", (0, 1.580, .005), "TepiKuning"); serut(H, .040, 1.435, .080, "TepiKuning"); bentang(H, "TepiKuning", at, .03, .34, np.pi / 2 - .28, np.pi / 2 + .28, 7, 6, .004); bentang(H, "HujanHijau", at, .05, .31, np.pi / 2 - .17, np.pi / 2 + .17, 7, 6, .008)
    [H.lathe_z("TepiKuning", *at(np.pi / 2, s, .012), .008) for s in (.10, .20, .29)]; H.block(-.3, .3, -.2, .2, 1.7)


@part
def jas_dua_kepala(H):
    """For two on one motorbike: two hoods in one long cloth, seen here from its side, the rider to the left."""
    dudukan(H, 1.10, .24); at = ponco((.34, .085), (.92, .40), 1.385, (.60, .86), .055, 13, .5); bentang(H, "HujanBiru", at, 0, .62, m=13, n=121); g = bentang(H, "HujanMerah", at, .62, 1, m=8, n=121); tabung_(H, "HujanMerah", g[-1], np.full(121, .008), 7)
    top = np.array([at(q, 0) for q in np.linspace(0, TAU, 121)]); kain(H, "HujanBiru", np.array([top * [1, 1, 1], top * [.6, 1, .5] + [0, .004, 0], top * [.02, 1, .02] + [0, .006, 0]]), luar=(0, 0, 0))
    for s in (-1, 1): tudung(H, "HujanBiru", (s * .20, 1.515, .0)); H.lathe("HujanBiru", (s * .20, 1.365, -.01), [(0, .125), (.03, .098), (.055, .090)], 28)
    for c in (.50, np.pi - .50): bentang(H, "MikaL", at, .46, .74, c - .20, c + .20, 9, 6, .006); g = np.array([[at(f, s, .008) for f in np.linspace(c - .21, c + .21, 9)] for s in (.45, .75)]); [H.bent("HujanNavy", q, .004, 5, step=.03) for q in g]
    H.block(-.7, .7, -.3, .3, 1.6)


@part
def jas_plastik(H):
    dudukan(H, 1.40); m = "Pelangi"; at = badan([(1.46, .080, .075, 0), (1.43, .120, .088, 0), (1.385, .180, .102, 0), (1.32, .205, .122, 0), (1.05, .235, .150, 0), (.60, .300, .200, 0)], .07, 9); g = lilit(H, m, at, .60, 1.46, m=16, bening=True, uvk=.6); tudung(H, m, (0, 1.585, .005), "Pelangi2", bening=True); serut(H, .040, 1.44, .082); tabung_(H, "Pelangi2", g[0], np.full(49, .004), 6)
    for s in (-1, 1): lengan(H, m, [(s * .120, 1.34, 0), (s * .200, 1.290, 0), (s * .285, 1.09, .010), (s * .325, .86, .045)], (.050, .080, .080, .048), "Pelangi2", bening=True)
    [H.lathe_z("BesiPutih", *at(y, np.pi / 2, .002), .007) for y in np.linspace(.85, 1.36, 5)]; H.block(-.2, .2, -.17, .17, 1.7)


LOOK["Pelangi2"] = _flat((206, 226, 214), .2, 0, alpha=.75, coat=.4)


@part
def jas_gulung(H, l=.25, r=.055):
    """Rolled up in its own pouch, a loop to carry it by."""
    x = np.r_[-l / 2, -l / 2 + .001, np.linspace(-l / 2 + .012, l / 2 - .02, 9), l / 2 - .001, l / 2]; k = np.r_[0, r * .82, np.full(9, r), r * .70, 0] * (1 + .02 * np.sin(np.arange(13) * 2.4)); tabung_(H, "HujanNavy", np.stack([x, 0 * x + r, 0 * x], 1), k, 30)
    q = np.linspace(.3, TAU * 2.6, 60); H.bent("NavyH", np.stack([0 * q - l / 2 - .001, r + q / q[-1] * r * .78 * np.sin(q), q / q[-1] * r * .78 * np.cos(q)], 1), .0022, 5, step=.01)
    a = np.linspace(0, TAU, 33); [H.ribbon("KulitM", np.stack([0 * a + c, r + (r + .003) * np.sin(a), (r + .003) * np.cos(a)], 1), R, .024, .0025) for c in (-l * .16, l * .22)]; [H.box("Black", c - .016, c + .016, r * 2 - .004, r * 2 + .008, -.012, .012, .3) for c in (-l * .16, l * .22)]
    H.hose("Dark", [(l * .49, r * 1.5, 0), (l * .62, r * 1.7, .03), (l * .74, r * .9, .045), (l * .72, r * .3, .02), (l * .60, r * .7, -.005), (l * .49, r * 1.4, 0)], .004)
