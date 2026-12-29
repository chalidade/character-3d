"""What rooms are made of: walls with skirtings, floors, curtains, kitchen and bathroom fittings, hooks, shelves, books."""
from pintu import *
from perabotan import _flat, _grain, _wood

from bagian import tiles
from lapak import wood

A = np.array


def tegel_(n=512):
    """Old cement tiles, two by two: quarter rings in the corners and a flower in the middle."""
    s = n * 2; h = s // 2; im = Image.new("RGB", (s, s), (246, 240, 220)); d = ImageDraw.Draw(im); teal, ochre, pale = (96, 140, 132), (206, 158, 72), (240, 234, 214)
    for i in range(2):
        for j in range(2):
            o = A([i * h, j * h]); c = o + h / 2; e = lambda p, r, f: d.ellipse((*(p - r), *(p + r)), fill=f)
            t = Image.new("RGB", (h, h), (246, 240, 220)); q = ImageDraw.Draw(t); f = lambda p, r, k: q.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=k); m = h / 2
            for p in ((0, 0), (h, 0), (0, h), (h, h)):
                f(p, h * .36, teal); f(p, h * .30, pale); f(p, h * .23, ochre); f(p, h * .13, pale); f(p, h * .07, teal)
            for a in range(8):
                w = a * np.pi / 4; u = A([np.cos(w), np.sin(w)]); v = A([-u[1], u[0]]); l = h * (.30 if a % 2 == 0 else .24); q.polygon([tuple(m + x) for x in (u * h * .05, u * l * .6 + v * h * .055, u * l, u * l * .6 - v * h * .055)], fill=ochre if a % 2 == 0 else teal)
            f((m, m), h * .055, pale); f((m, m), h * .03, teal); q.rectangle((0, 0, h - 1, h - 1), outline=(176, 166, 142), width=5); im.paste(t, tuple(int(v) for v in o))
    a = np.asarray(im.resize((n, n), Image.LANCZOS), float) * (1 + noise(n, (40, .05), (3, .03), seed=9))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def tegel_kembang(n=512):
    """A bathroom floor of small ornamented tiles."""
    s = 2 * n; im = Image.new("RGB", (s, s), (214, 198, 172)); d = ImageDraw.Draw(im); c = s // 4
    for i in range(4):
        for j in range(4):
            x, y = i * c, j * c; m = (x + c / 2, y + c / 2); d.regular_polygon((*m, c * .40), 8, fill=(196, 172, 138)); d.regular_polygon((*m, c * .30), 8, 22, fill=(228, 216, 194)); d.regular_polygon((*m, c * .14), 4, 45, fill=(176, 146, 110)); [d.regular_polygon((x + u * c, y + v * c, c * .14), 4, fill=(176, 146, 110)) for u in (0, 1) for v in (0, 1)]; d.rectangle((x, y, x + c - 1, y + c - 1), outline=(182, 166, 140), width=4)
    return im.resize((n, n), Image.LANCZOS)


def teraso(n=512):
    r = np.random.default_rng(5); im = Image.new("RGB", (n * 2, n * 2), (226, 224, 218)); d = ImageDraw.Draw(im)
    for _ in range(1500):
        x, y = r.uniform(0, 2 * n, 2); q = r.uniform(3, 11); k = r.integers(5, 8); c = [(170, 166, 158), (200, 184, 160), (146, 148, 150), (238, 238, 234)][r.integers(4)]; d.polygon([(x + q * r.uniform(.5, 1) * np.cos(a), y + q * r.uniform(.5, 1) * np.sin(a)) for a in np.linspace(0, 2 * np.pi, k, endpoint=False)], c)
    d.line((0, 0, 2 * n, 0), (190, 188, 182), 6); d.line((0, 0, 0, 2 * n), (190, 188, 182), 6); return im.resize((n, n), Image.LANCZOS)


def _ubin(rgb, **k):
    return lambda M, n: M(n, image=tiles(rgb, **k), rough=.3, coat=.3)


LOOK.update(Krem=_grain((232, 220, 196), (3, .010), (60, .012), rough=.93), KremTua=_grain((224, 209, 178), (3, .022), (40, .016), rough=.93), AbuDinding=_grain((224, 224, 222), (3, .008), (60, .015), rough=.93), PutihDinding=_grain((240, 238, 232), (3, .008), (60, .015), rough=.93), Tegel=lambda M, n: M(n, image=tegel_(), rough=.4, coat=.3), TegelMandi=lambda M, n: M(n, image=tegel_kembang(), rough=.4, coat=.2), Teraso=lambda M, n: M(n, image=teraso(), rough=.3, coat=.3), UbinPutih=_ubin((232, 232, 228), cols=2, rows=2), UbinKrem=_ubin((214, 194, 166), cols=3, rows=3, line=.80, joint=.008), UbinPasir=_ubin((226, 212, 188), cols=4, rows=4, line=.80, joint=.008), UbinBiru=_ubin((186, 206, 218), cols=4, rows=4, line=.80, joint=.008), UbinAbu=_ubin((150, 164, 176), cols=3, rows=3, line=.80, joint=.008), UbinTerang=_ubin((236, 240, 240), cols=4, rows=4, line=.80, joint=.008), UbinBata=_ubin((190, 122, 84), cols=3, rows=3, line=.7), Parket=lambda M, n: M(n, image=wood((178, 126, 82), seed=21), rough=.5, coat=.2), Tirai=_grain((222, 206, 170), (80, .05), rough=.9), TiraiTipis=lambda M, n: M(n, lin((248, 246, 240)), .9, 0, alpha=.55, double=True), Kelambu=lambda M, n: M(n, lin((250, 250, 246)), .9, 0, alpha=.35, double=True), BuluKarpet=_grain((232, 224, 210), (60, .10), (8, .05), rough=.98), KayuTerang=_wood((192, 146, 100), 41), KayuLemari=_wood((166, 116, 76), 43), BatuMeja=_grain((92, 98, 104), (50, .14), (8, .06), rough=.3, coat=.4), KeramikBiru=_flat((150, 176, 190), .35, coat=.3), AirBak=lambda M, n: M(n, lin((120, 190, 206)), .08, 0, alpha=.72, coat=.6), Sprei2=_grain((240, 238, 232), (60, .03), rough=.9), Bantalan=_grain((206, 192, 172), (70, .05), rough=.92), PanelBilik=_flat((166, 176, 186), .45), KertasWarna=_flat((248, 240, 220), .8), Gabus3=_grain((196, 156, 108), (60, .14), rough=.95), RanselK=_grain((168, 132, 86), (70, .08), rough=.85))


@part
def dinding_ruang(H, X, Z, h=2.7, mat="Krem", lantai_="UbinPutih", kiri=(), belakang=(), t=.12, plint="Panel", keramik=None, tinggi=1.5, tex=1.2, tex2=1.2):
    """Floor, left wall and back wall of a cut open room; its middle at the origin. kiri: holes in the left wall measured from its front end, belakang: in the back wall from its left end. keramik: tiles up to `tinggi`."""
    H.box("AbuDinding", -X - t, X, -.10, 0, -Z - t, Z, 1.); H.solid(lantai_, rect(-X, -Z, X, Z), (0, 0, 0), R, B, .006, tex=tex, grid=.6); H.floor(-X, X, -Z, Z, .006)
    for o, a, w, holes in (((-X, 0, Z), B, 2 * Z + t, kiri), ((-X, 0, -Z), R, 2 * X, belakang)):
        H.tembok(mat, o, a, w, h, holes, t); o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); w0 = w - (t if a[2] else 0)
        if keramik:
            s = rect(0, 0, w0, tinggi)
            for q in holes:
                s = s.difference(rect(*q))
            H.solid(keramik, s, o + n * .0, a, UP, .006, tex=tex2, grid=.5); x = 0
            for q in sorted(v for v in holes if v[1] < tinggi < v[3]) + [(w0, 0, w0, 0)]:
                H.solid("PutihE", rect(x, tinggi, q[0], tinggi + .02), o, a, UP, .010); x = q[2]
        elif plint:
            x = 0
            for q in sorted(holes) + [(w0, 0, w0, 0)]:
                if q[1] > .05:
                    continue
                if q[0] - x > .05:
                    H.bar(plint, o, a, x, q[0], 0, .10, 0, .014)
                x = q[2]
        H.bar("Grey", o, a, -.0, w, h, h + .025, -t - .01, .01)


@part
def gorden(H, w, h, mat="Tirai", lipat=.05, r=.030, ikat=0, both=True):
    """A curtain hanging from y = 0, its left edge at x = 0. ikat: 1 or -1 tied to that side at half its height."""
    n = max(9, int(w / .018)); u = np.linspace(0, 1, n); v = np.linspace(0, 1, 13); rows = []
    for k in v:
        q = 1 if not ikat else np.interp(k, (0, .55, .62, 1), (1, .34, .32, .5)); x = u * w * q + (w * (1 - q) if ikat > 0 else 0); rows.append(np.stack([x, 0 * u - h * k, r * np.sin(u * w / lipat * 2 * np.pi / 2) * (.7 + .3 * np.sin(u * 9 + k))], 1))
    p, t, m = skin(np.array(rows))[:3]; uv = np.stack([np.tile(u * w * 2, 13), p[:, 1] * 2], 1); H.put(mat, turn_in(p, t, m, uv))
    if both and mat not in ("TiraiTipis", "Kelambu"):
        H.put(mat, turn_in(p - m * .0015, t[:, ::-1], -m, uv))
    if ikat:
        x = w * (1 - .16) if ikat > 0 else w * .16; H.lump("Emas2", (x, -h * .59, r), .05, .022, 0, 0, 1, 1, 0)


@part
def jendela_gorden(H, w=1.0, h=1.2, mat="Tirai", rel="Panel", panjang=1.3, tipis=False):
    """Curtains tied to both sides of a window; the rail's middle at the origin, the wall at z = 0."""
    a = w / 2 + .12; H.rod(rel, (-a - .06, 0, .06), (a + .06, 0, .06), .013, 10); [H.lump(rel, (s * (a + .07), 0, .06), .05, .022, 0, 0, 1, 1, 0) for s in (-1, 1)]; [H.box(rel, s * a - .012, s * a + .012, -.015, .015, 0, .06) for s in (-1, 1)]
    for s in (-1, 1):
        with H.at(-a if s < 0 else a - w * .52, -.01, .06, solid=False):
            H.gorden(w * .52, panjang, mat, ikat=s if not tipis else 0)
    if tipis:
        with H.at(-a, -.01, .045, solid=False):
            H.gorden(2 * a, panjang, "TiraiTipis", r=.015)


@part
def bukaan(H, X, Z, x0, x1, y0, y1, sisi="belakang", frame="Jati", panes=2, bilah=False):
    """A window in a hole of dinding_ruang: same numbers as the hole."""
    o, a = ((-X, 0, -Z), R) if sisi == "belakang" else ((-X, 0, Z), B); H.jendela(o, a, x0, y0, x1, y1, panes, frame, .05, block=False); o, a = np.array(o, float), np.array(a, float); H.bar(frame, o, a, x0 - .05, x1 + .05, y0 - .04, y0, -.02, .05)
    [H.bar(frame, o, a, *q, 0, .018) for q in ((x0 - .05, x0, y0, y1 + .05), (x1, x1 + .05, y0, y1 + .05), (x0, x1, y1, y1 + .05))]


@part
def kelambu(H, w=1.5, l=1.9):
    """A mosquito net drawn up between two cords above a bed."""
    u, v = np.linspace(-1, 1, 25), np.linspace(-1, 1, 13); g = np.array([[(x * w / 2 * (1 + .0 * z), -.22 * (1 - x * x) * (1 - .4 * z * z) - .10 * (1 - abs(x)) * np.cos(z * 9) * .3, z * l * .28) for x in u] for z in v]); p, t, n = skin(g)[:3]; H.put("Kelambu", turn_in(p, t, n, p[:, [0, 2]] * 2)); [H.bent("PutihKain", g[j], .004, 5, step=.05) for j in (0, -1)]
    for s in (-1, 1):
        [H.rod("PutihKain", (s * w / 2, 0, z * l * .28), (s * (w / 2 + .10), .22, z * l * .28), .0025, 5) for z in (-1, 1)]


@part
def gantungan_baju_dinding(H, w=.62, isi=("KainAbu", "KainBiru", "Beige")):
    """A board of hooks with clothes on it; its back at z = 0, the board's middle at the origin."""
    H.P(-w / 2, w / 2, -.04, .04, 0, .018, "x", "Panel")
    for i in range(4):
        x = -w / 2 + w * (i + .5) / 4; H.bent("Panel", [(x, .01, .018), (x, 0, .05), (x, .02, .065)], .008, 7, step=.01)
        if i < len(isi):
            with H.at(x, .0, .055, solid=False):
                _baju(H, isi[i], .56 - .07 * i)


def _baju(H, mat, l):
    """Something of cloth on a hook: narrow at the top, folds below."""
    a = np.linspace(0, 2 * np.pi, 33); g = np.array([np.stack([k * np.cos(a) * (1 + f * np.cos(5 * a)), 0 * a - y * l, .45 * k * np.sin(a) * (1 + f * np.sin(4 * a)) + .01], 1) for y, k, f in ((-.03, .004, 0), (.0, .02, .1), (.10, .055, .14), (.35, .075, .16), (.8, .085, .18), (1, .088, .20), (.98, .01, 0))]); p, t, n = skin(g)[:3]
    if (n * (p - [0, -l / 2, .01]))[:, [0, 2]].sum() < 0:
        t, n = t[:, ::-1], -n
    H.put(mat, turn_in(p, t, n, p[:, :2] * 3))


@part
def tiang_jas(H, h=1.75, isi=True):
    H.turned("Jati", (0, 0, 0), UP, [(0, .030), (h * .25, .022), (h * .28, .034), (h * .31, .022), (h * .8, .018), (h * .97, .022), (h, .030), (h + .04, .012), (h + .05, 0)], 14)
    for i in range(4):
        q = i * np.pi / 2 + .4; d = np.array([np.cos(q), 0, np.sin(q)]); H.bent("Jati", [d * .02 + [0, .22, 0], d * .14 + [0, .10, 0], d * .25 + [0, .012, 0]], .014, 9, step=.03); H.bent("Jati", [d * .02 + [0, h * .88, 0], d * .11 + [0, h * .90, 0], d * .17 + [0, h * .98, 0]], .009, 8, step=.02)
    if isi:
        with H.at(.12, h * .94, .055, 20, solid=False):
            _baju(H, "KainTua", .80)
        with H.at(-.10, h * .98, .05, solid=False, pitch=0):
            H.lathe("Rotan", (0, .0, 0), [(0, .16), (.006, .15), (.012, .09), (.07, .085), (.10, .06), (.105, 0)], 24)
    H.block(-.2, .2, -.2, .2, h)


@part
def rak_buku(H, w=1.0, n=1, mat="KayuTerang", seed=1, padat=1.):
    """Floating shelves with books; back at z = 0, the lowest board's top at y = 0."""
    r = np.random.default_rng(seed); cols = ("MerahM", "BiruM", "Hijau2", "Kuning2", "KainBiru", "Brown2", "PutihE", "KainTua", "Oranye")
    for j in range(n):
        y = j * .32; H.P(-w / 2, w / 2, y - .022, y, 0, .20, "x", mat); x = -w / 2 + .03
        while x < w / 2 - .06:
            t, h = r.uniform(.016, .036), r.uniform(.17, .25)
            if r.random() < .10 + (1 - padat):
                x += .10; continue
            H.box(cols[r.integers(len(cols))], x, x + t, y, y + h, .02, .02 + r.uniform(.12, .16)); x += t + .0015


@part
def papan_gabus(H, w=.70, h=.50):
    H.quiet.append("Gabus3")
    H.box("Gabus3", -w / 2, w / 2, -h / 2, h / 2, 0, .010); [H.P(*q, 0, .020, k, "KayuTerang", .003) for q, k in (((-w / 2 - .025, -w / 2, -h / 2 - .025, h / 2 + .025), "y"), ((w / 2, w / 2 + .025, -h / 2 - .025, h / 2 + .025), "y"), ((-w / 2, w / 2, h / 2, h / 2 + .025), "x"), ((-w / 2, w / 2, -h / 2 - .025, -h / 2), "x"))]
    for x, y, a, m, s in ((-.22, .08, 4, "KertasWarna", .15), (.02, .10, -5, "Kuning2", .10), (.20, .06, 3, "KertasWarna", .16), (-.12, -.13, -4, "Pink", .10), (.10, -.12, 6, "KertasWarna", .14)):
        with H.at(x * w / .7, y * h / .5, .011, roll=a, solid=False):
            H.box(m, -s * .4, s * .4, -s * .5, s * .5, 0, .001); H.lump("MerahM", (0, s * .4, .004), .010, .005, 0, 0, 1, 1, 0); [H.box("Dark", -s * .28, s * .28, y0 * s, y0 * s + .003, .001, .0014) for y0 in (.15, 0, -.15)] if m == "KertasWarna" else None


@part
def laptop(H):
    H.soft("Reel", (0, .009, 0), (.33, .016, .23), .005, .4); H.box("Dark", -.145, .145, .0171, .018, -.085, .03); H.box("KotakAbu", -.05, .05, .0171, .0178, .045, .10)
    with H.at(0, .016, -.112, pitch=-18, solid=False):
        H.soft("Reel", (0, .11, 0), (.33, .22, .010), .004, .4); H.box("BiruE", -.152, .152, .015, .205, .0052, .0058)


@part
def lampu_belajar2(H, mat="Dark"):
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, .07), (.016, .068), (.022, .012), (.022, 0)], 22); H.rod(mat, (0, .02, 0), (-.08, .22, 0), .007, 8); H.rod(mat, (-.08, .22, 0), (.08, .38, 0), .007, 8); H.lump(mat, (-.08, .22, 0), .03, .014, 0, 0, 1, 1, 0); d = np.array([.55, -.83, 0]); H.turned(mat, (.06, .40, 0), d, [(0, 0), (0, .022), (.03, .030), (.11, .065), (.108, .062), (.03, .026)], 22); H.turned("Lampu5", np.array([.06, .40, 0]) + d * .05, d, [(0, 0), (.02, .026), (.035, .020), (.04, 0)], 14)


@part
def ransel(H, mat="RanselK"):
    """A backpack hanging against a wall: its loop at the origin."""
    H.bent("Dark", [(-.03, -.05, .03), (0, .0, .03), (.03, -.05, .03)], .006, 7, step=.01); H.soft(mat, (0, -.27, .085), (.29, .42, .14), .055, .4); H.soft(mat, (0, -.35, .165), (.22, .20, .06), .025, .4); H.bent("Dark", [(-.11, -.10, .15), (0, -.055, .16), (.11, -.10, .15)], .003, 5, step=.02); H.box("Dark", -.08, .08, -.27, -.264, .194, .196)


@part
def pensil(H):
    H.lathe("KotakAbu", (0, 0, 0), [(0, 0), (0, .036), (.10, .036), (.10, .033), (.01, .033)], 18); [H.rod(m, (.012 * np.cos(i * 1.7), .01, .012 * np.sin(i * 1.7)), (.026 * np.cos(i * 1.7), .16 + .01 * (i % 2), .026 * np.sin(i * 1.7)), .0036, 6) for i, m in enumerate(("Kuning2", "MerahM", "BiruM", "Hijau2", "Dark"))]


@part
def pot_tanaman(H, jenis="monstera", h=.8, pot="PutihE", seed=1, r=.14):
    """An indoor plant in its pot. jenis: monstera, lidah (upright blades), semak, gantung."""
    H.lathe(pot, (0, 0, 0), [(0, 0), (0, r * .72), (r * 1.6, r), (r * 1.7, r), (r * 1.7, r * .9), (r * 1.5, r * .88), (r * 1.5, 0)], 26); y = r * 1.5; H.disc("Soil", 0, y - .004, 0, r * .88, .006, 20); g = np.random.default_rng(seed)
    if jenis == "lidah":
        [H.blade("Leaf" if i % 2 else "Leaf2", (.045 * np.cos(i * 2.4) * (i % 3), y, .045 * np.sin(i * 2.4) * (i % 3)), i * 2.4, h * g.uniform(.6, 1), .055, 1.45, .02, 7, .10) for i in range(11)]
    elif jenis == "monstera":
        for i in range(12):
            a = i * 2.4; l = h * g.uniform(.6, 1.); d = np.array([np.cos(a), 0, np.sin(a)]); q = np.array([0, y, 0]) + d * l * .42 + [0, l * .82, 0]; H.bent("Leaf", [(0, y, 0), d * l * .15 + [0, y + l * .5, 0], q], .005, 5, step=.05); s = np.cross(UP, d); w = l * .30; H.blade("Leaf" if i % 3 else "Leaf2", q - d * w * .3, np.arctan2(d[2], d[0]), w * 1.7, w * 1.35, -.25, .5, 7, .2)
    elif jenis == "gantung":
        for i in range(14):
            a = i * 2.4; d = np.array([np.cos(a), 0, np.sin(a)]); l = h * g.uniform(.5, 1); pts = [(d * r * .5 + [0, y, 0]), d * r * 1.2 + [0, y + .05, 0], d * r * 1.35 + [0, y - l * .5, 0], d * r * 1.25 + [0, y - l, 0]]; H.bent("Leaf", pts, .003, 5, step=.05); [H.blade("Leaf" if k % 2 else "Leaf2", d * r * 1.32 + [0, y - l * k / 6, 0], a + k * 2.2, .10, .05, -.2, .3, 5, .2) for k in range(1, 7)]
    else:
        [H.blade("Leaf" if i % 3 else "Leaf2", (0, y, 0), i * 2.4, h * g.uniform(.6, 1.), h * .16, .5 + .8 * (i % 4) / 3, .5, 8, .15) for i in range(18)]


# --- the kitchen ------------------------------------------------------------------------------------------------------------------------
@part
def dapur_set(H, w=2.2, d=.58, h=.86, mat="KayuTerang", kompor_=-.55, cuci=.35, top="BatuMeja"):
    """Kitchen cupboards along a wall, their back at z = 0, with a hob and a sink let in."""
    a = w / 2; H.box("Dark", -a + .02, a - .02, 0, .08, .02, d - .06); H.box(mat, -a, a, .08, h - .035, 0, d - .02, .5); H.box(top, -a - .01, a + .01, h - .035, h, 0, d + .01, .6); n = max(2, round(w / .45))
    for i in range(n):
        x0, x1 = -a + w * i / n + .006, -a + w * (i + 1) / n - .006
        if i % 4 == 2:
            [(H.soft(mat, ((x0 + x1) / 2, y, d - .012), (x1 - x0, .225, .018), .004, .5), H.rod("Reel", ((x0 + x1) / 2 - .06, y + .05, d + .012), ((x0 + x1) / 2 + .06, y + .05, d + .012), .005, 7)) for y in (.20, .435, .67)]
        else:
            H.soft(mat, ((x0 + x1) / 2, .45, d - .012), (x1 - x0, .70, .018), .004, .5); xh = x1 - .05 if i % 2 == 0 else x0 + .05; H.rod("Reel", (xh, .60, d + .012), (xh, .74, d + .012), .005, 7)
    if kompor_ is not None:
        x = kompor_; H.soft("Bodi", (x, h + .012, d / 2 + .02), (.62, .024, .38), .008)
        for s in (-1, 1):
            H.lathe("Dark", (x + s * .155, h + .024, d / 2 - .01), [(0, .055), (.012, .05), (.014, .03), (.018, .03), (.018, 0)], 20); [H.beam("CastIron", (x + s * .155 + .045 * np.cos(q), h + .046, d / 2 - .01 + .045 * np.sin(q)), (x + s * .155 + .11 * np.cos(q), h + .046, d / 2 - .01 + .11 * np.sin(q)), .008, .012, UP) for q in (.78, 2.36, 3.93, 5.5)]; H.turned("Reel", (x + s * .20, h + .012, d / 2 + .208), F, [(0, 0), (0, .016), (.014, .014), (.014, 0)], 14)
    if cuci is not None:
        x = cuci; H.solid("Reel", rect(x - .30, -d / 2 - .20, x + .30, -d / 2 + .16).buffer(.02).difference(rect(x - .25, -d / 2 - .15, x + .10, -d / 2 + .11).buffer(.02)), (0, h, 0), R, B, .004); H.box("Dark", x - .27, x + .12, h - .001, h + .0008, d / 2 - .13, d / 2 + .17); [H.box("Reel", x + .15 + i * .035, x + .163 + i * .035, h + .004, h + .008, d / 2 - .10, d / 2 + .14) for i in range(4)]; H.disc("Reel", x - .08, h + .001, d / 2 + .02, .03, .001, 16); H.bent("Chrome", [(x - .07, h, .07), (x - .07, h + .22, .07), (x - .07, h + .27, .13), (x - .07, h + .22, .19)], .010, 9, step=.02); H.beam("Chrome", (x - .07, h + .06, .07), (x - .01, h + .08, .07), .010, .008, UP)
    H.block(-a, a, 0, d, h)


@part
def rak_dapur_dinding(H, w=.9, n=2, mat="KayuTerang"):
    """Two shelves with plates, cups and jars."""
    for j in range(n):
        y = j * .34; H.P(-w / 2, w / 2, y - .022, y, 0, .22, "x", mat); [H.beam(mat, (s * w * .38, y - .02, .18), (s * w * .38, y - .14, .01), .02, .018, R) for s in (-1, 1)]
        if j == 0:
            [H.turned("Keramik", (-w * .40 + i * .034, y + .105, .11), (1, .18, 0), [(0, 0), (0, .05), (.010, .10), (.014, .10), (.006, .05), (.005, 0)], 22) for i in range(8)]
            for i in range(4):
                with H.at(.06 + i * .09, y, .11, solid=False):
                    H.toples(("Cracker", "Sugar", "Nuts", "Choc")[i], .036, .11)
        else:
            [(H.lathe(("Keramik", "KeramikBiru")[i % 2], (-w * .36 + i * .10, y, .11), [(0, 0), (0, .022), (.004, .026), (.045, .042), (.045, .039), (.006, .022)], 20)) for i in range(8) if -w * .36 + i * .10 < w * .45]


# --- the bathroom ----------------------------------------------------------------------------------------------------------------------
@part
def kloset_jongkok(H, alas=True, mat="Keramik", h=.18):
    """The squat toilet let into its step, its hood towards -z."""
    y = h if alas else .0
    if alas:
        H.box("UbinKrem", -.45, .45, 0, h, -.45, .45, 1.2, .4); H.floor(-.45, .45, -.45, .45, h)
    t = np.linspace(0, 2 * np.pi, 41); egg = lambda k, a=.115, b=.225: np.stack([k * a * np.cos(t) * (1 + .22 * np.sin(t)), 0 * t, k * b * np.sin(t)], 1); rows = [egg(k) + [0, y + v, .02] for k, v in ((1.30, .004), (1.30, .020), (1.16, .024), (1.02, .018), (.96, .0), (.84, -.012 + .014), (.50, -.006 + .010), (.02, .003))]; p, tr, n = skin(np.array(rows))[:3]
    if n[:, 1].sum() < 0:
        tr, n = tr[:, ::-1], -n
    H.put(mat, turn_in(p, tr, n, p[:, [0, 2]])); H.disc("Dark", 0, y + .005, .15, .04, .003, 18); [(H.soft(mat, (s * .185, y + .016, .03), (.10, .030, .30), .012), [H.box("LightGrey", s * .185 - .038, s * .185 + .038, y + .031, y + .0335, -.08 + i * .035, -.066 + i * .035) for i in range(7)]) for s in (-1, 1)]
    a = np.linspace(0, np.pi, 15); g = np.array([np.stack([k * .13 * np.cos(a), y + .02 + 0 * a + k2 * .07 * np.sin(a), -.18 - q + 0 * a], 1) for k, k2, q in ((1, 1, -.07), (1, 1.1, 0), (.85, .9, .06), (.02, .02, .09))]); p, tr, n = skin(g)[:3]; f = 1 if n[:, 1].sum() > 0 else -1; H.put(mat, turn_in(p, tr if f > 0 else tr[:, ::-1], n * f, p[:, :2])); H.put(mat, turn_in(p - n * f * .006, tr[:, ::-1] if f > 0 else tr, -n * f, p[:, :2]))


@part
def kloset_duduk(H, mat="Keramik", tutup=True):
    """A flush toilet, its tank's back at z = 0."""
    t = np.linspace(0, 2 * np.pi, 37); ring = lambda a, b, y, z, n=1.: np.stack([a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** n, 0 * t + y, z + b * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** n], 1); g = np.array([ring(.11, .20, 0, .36), ring(.115, .205, .03, .36), ring(.095, .17, .12, .36), ring(.12, .19, .24, .38), ring(.175, .235, .36, .42), ring(.185, .245, .395, .42), ring(.175, .235, .40, .42), ring(.13, .18, .40, .43), ring(.10, .13, .28, .43), ring(.02, .03, .22, .43)]); p, tr, n = skin(g)[:3]
    if n[37 * 4:37 * 5, 0] @ p[37 * 4:37 * 5, 0] < 0:
        tr, n = tr[:, ::-1], -n
    H.put(mat, turn_in(p, tr, n, p[:, [0, 2]])); H.soft(mat, (0, .20, .14), (.22, .40, .20), .04); H.soft(mat, (0, .58, .10), (.40, .36, .17), .030); H.soft(mat, (0, .775, .10), (.43, .035, .195), .012); H.lathe("Chrome", (0, .792, .10), [(0, .026), (.006, .024), (.008, 0)], 20)
    H.solid("PutihE", Polygon(ring(.185, .245, 0, -.42)[:, [0, 2]]).difference(Polygon(ring(.115, .165, 0, -.43)[:, [0, 2]])), (0, .402, 0), R, B, .022, back=True); H.disc("AirBak", 0, .26, .43, .09, .002, 20)
    if tutup:
        with H.at(0, .43, .195, pitch=-82, solid=False):
            H.solid("PutihE", Polygon(ring(.18, .235, 0, .235)[:, [0, 2]]), (0, 0, -.018), R, UP, .018, back=True)
    H.block(-.2, .2, 0, .66, .42); H.info["seats"].append([0, .42, .42, 0])


@part
def bak_mandi(H, w=.95, d=.75, h=.72, mat="Semen", air=.86, keramik=False):
    """The water tub, tiled inside, its back at z = 0."""
    a = w / 2; t = .09; top_ = "UbinTerang" if keramik else mat; [H.box(mat, *q, 1.2, .3) for q in ((-a, a, 0, h, 0, t), (-a, a, 0, h, d - t, d), (-a, -a + t, 0, h, t, d - t), (a - t, a, 0, h, t, d - t))]; [H.box(top_ if keramik else mat, *q, 1.2) for q in ((-a - .01, a + .01, h, h + .02, 0, t), (-a - .01, a + .01, h, h + .02, d - t, d + .01), (-a - .01, -a + t, h, h + .02, t, d - t), (a - t, a + .01, h, h + .02, t, d - t))]; o = "UbinBiru"
    H.quad(o, (-a + t, .1, d - t - .002), (a - t, .1, d - t - .002), (a - t, h, d - t - .002), (-a + t, h, d - t - .002), 1.2, both=True); [H.quad(o, (s * (a - t - .002), .1, t), (s * (a - t - .002), .1, d - t), (s * (a - t - .002), h, d - t), (s * (a - t - .002), h, t), 1.2, both=True) for s in (-1, 1)]; H.quad(o, (-a + t, .1, t + .002), (a - t, .1, t + .002), (a - t, h, t + .002), (-a + t, h, t + .002), 1.2, both=True); H.box(o, -a + t, a - t, .08, .10, t, d - t); H.box("AirBak", -a + t, a - t, h * air - .004, h * air, t, d - t); H.block(-a, a, 0, d, h)


@part
def keran(H, l=.11, mat="Chrome"):
    """A tap out of a wall at z = 0."""
    H.turned(mat, (0, 0, 0), F, [(0, 0), (0, .022), (.006, .022), (.008, .010), (l * .7, .010), (l * .7, 0)], 16); H.bent(mat, [(0, 0, l * .5), (0, .004, l * .9), (0, -.012, l * 1.15), (0, -.045, l * 1.18)], .009, 9, step=.01); H.rod(mat, (0, 0, l * .45), (0, .035, l * .45), .007, 8); H.beam(mat, (-.03, .038, l * .45), (.03, .038, l * .45), .010, .008, UP)


@part
def wastafel(H, kaki=False):
    """A wall basin; the wall at z = 0, its rim at y = .80."""
    t = np.linspace(0, 2 * np.pi, 41); sq = lambda a, b, y, z: np.stack([a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .75, 0 * t + y, z + b * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .85], 1); g = np.array([sq(.06, .06, .62, .13), sq(.16, .13, .66, .18), sq(.235, .195, .76, .20), sq(.245, .205, .80, .205), sq(.235, .195, .805, .205), sq(.17, .13, .800, .225), sq(.15, .11, .74, .225), sq(.08, .06, .70, .22), sq(.01, .01, .695, .22)]); p, tr, n = skin(g)[:3]
    if n[41 * 2:41 * 3, 0] @ p[41 * 2:41 * 3, 0] < 0:
        tr, n = tr[:, ::-1], -n
    H.put("Keramik", turn_in(p, tr, n, p[:, [0, 2]])); H.disc("Chrome", 0, .697, .22, .018, .003, 14); H.bent("Chrome", [(0, .80, .055), (0, .90, .055), (0, .93, .09), (0, .915, .14)], .010, 9, step=.015); H.beam("Chrome", (0, .93, .055), (0, .965, .10), .014, .008, R); H.rod("Chrome", (0, .62, .13), (0, .52, .13), .014, 10); H.bent("Chrome", [(0, .55, .13), (0, .49, .11), (0, .53, .06), (0, .53, 0)], .013, 9, step=.02)
    if kaki:
        H.lathe("Keramik", (0, 0, .13), [(0, .10), (.03, .095), (.10, .07), (.5, .065), (.64, .09)], 22)
    H.block(-.24, .24, 0, .40, .8)


@part
def pancuran(H):
    """A hand shower on its rail; the wall at z = 0, y from the floor."""
    H.soft("Chrome", (0, 1.0, .03), (.16, .04, .05), .012); [H.turned("Chrome", (s * .085, 1.0, .03), (s, 0, 0), [(0, .018), (.03, .018), (.032, 0)], 14) for s in (-1, 1)]; H.rod("Chrome", (0, 1.05, .05), (0, 1.95, .05), .009, 10); [H.rod("Chrome", (0, y, 0), (0, y, .05), .008, 8) for y in (1.1, 1.93)]; H.bent("Chrome", [(0, 1.88, .05), (0, 1.93, .11), (0, 1.95, .17)], .010, 9, step=.02); d = unit(np.array([[0, -.8, .5]]))[0]; H.turned("Chrome", (0, 1.96, .17), d, [(0, 0), (0, .014), (.02, .02), (.035, .065), (.045, .065), (.046, 0)], 24); H.hose("Reel", [(0, 1.90, .10), (.07, 1.6, .10), (.10, 1.15, .09), (.05, .86, .06), (.0, .97, .05)], .006)


@part
def semprot(H):
    """The hand spray beside a toilet."""
    H.box("Chrome", -.012, .012, -.02, .02, 0, .03); H.rod("PutihE", (0, -.05, .04), (0, .06, .04), .010, 10); H.turned("PutihE", (0, .06, .04), (0, .3, .95), [(0, 0), (0, .014), (.03, .018), (.034, 0)], 14); H.hose("Reel", [(0, -.05, .04), (.01, -.25, .05), (.05, -.42, .04), (.08, -.30, .015), (.08, -.22, .0)], .005); H.turned("Chrome", (.08, -.22, 0), F, [(0, 0), (0, .016), (.02, .014), (.02, 0)], 12)


@part
def tisu_dinding(H):
    H.turned("PutihE", (-.055, 0, .06), R, [(0, .022), (0, .055), (.11, .055), (.11, .022)], 24); H.bent("Chrome", [(-.07, .05, 0), (-.07, .05, .02), (-.07, 0, .06), (.07, 0, .06)], .004, 6, step=.02); H.box("PutihE", -.055, .055, -.15, -.0, .113, .1145)


@part
def dispenser_dinding(H, sabun=False):
    if sabun:
        H.soft("PutihE", (0, 0, .045), (.09, .18, .09), .018); H.soft("LightGrey", (0, -.075, .075), (.05, .04, .05), .010); H.box("KacaBiru", -.012, .012, .0, .06, .0901, .0906)
    else:
        H.soft("PutihE", (0, 0, .055), (.26, .24, .11), .022); H.box("Dark", -.09, .09, -.121, -.117, .03, .09); H.box("PutihKain", -.07, .07, -.18, -.115, .058, .060)


@part
def rak_sudut(H, n=2, isi=True):
    """Corner shelves of plastic: the corner at the origin, the walls along +x and +z."""
    for j in range(n):
        y = j * .30; t = np.linspace(0, np.pi / 2, 13); s = Polygon([(0, 0), *np.stack([.26 * np.cos(t), -.26 * np.sin(t)], 1)]); H.solid("KeramikBiru", s, (0, y, 0), R, B, .012, back=True); H.bent("KeramikBiru", np.stack([.25 * np.cos(t), 0 * t + y + .035, .25 * np.sin(t)], 1), .006, 7, step=.03)
        if isi:
            for i, (x, z, m, h) in enumerate(((.06, .17, "Pink", .16), (.10, .09, "Hijau2", .19), (.18, .06, "PutihE", .14))):
                with H.at(x, y + .012, z, solid=False):
                    H.lathe((m, "BiruM", "Kuning2")[(i + j) % 3], (0, 0, 0), [(0, 0), (0, .026), (h * .7, .027), (h * .8, .014), (h * .8, 0)], 16); H.lathe("PutihE", (0, h * .8, 0), [(0, .015), (h * .2, .015), (h * .2, 0)], 14)


@part
def handuk(H, w=.60, mats=("PutihE",), corak=None):
    H.rod("Chrome", (-w / 2, 0, .06), (w / 2, 0, .06), .009, 10); [H.rod("Chrome", (s * w / 2, 0, 0), (s * w / 2, 0, .06), .011, 10) for s in (-1, 1)]
    for i, m in enumerate(mats):
        x = (i - (len(mats) - 1) / 2) * .24; g = np.array([[(x + u * .16, y, .06 + z + .004 * np.sin(u * 11)) for u in np.linspace(-1, 1, 9)] for y, z in ((-.40, -.018), (-.10, -.014), (.006, -.010), (.012, 0), (.006, .010), (-.10, .016), (-.55, .024))]); p, t, n = skin(g)[:3]; H.put(m, turn_in(p, t, n, p[:, :2] * 3)); H.put(m, turn_in(p - n * .003, t[:, ::-1], -n, p[:, :2] * 3))


@part
def saringan_lantai(H, x, z, y=.006):
    H.box("Reel", x - .06, x + .06, y, y + .004, z - .06, z + .06); [H.box("Dark", x - .045, x + .045, y + .004, y + .0046, z - .045 + i * .018, z - .037 + i * .018) for i in range(6)]


@part
def bilik_toilet(H, w=1.05, d=1.45, h=1.95, mat="PanelBilik", kiri=True, kanan=True, name="Pintu bilik", buka=1.3, kaki=.15):
    """A cubicle of panels in front of the back wall at z = 0, its door in front."""
    a = w / 2; t = .03
    for s, on in ((-1, kiri), (1, kanan)):
        if on:
            H.box(mat, s * a - t / 2, s * a + t / 2, kaki, h, 0, d); H.box("Reel", s * a - .02, s * a + .02, 0, kaki, d - .05, d - .01); H.block(s * a - .03, s * a + .03, 0, d, h)
    p = .16; [H.box(mat, *sorted((s * a, s * (a - p))), kaki, h, d - t, d) for s in (-1, 1)]; H.box("Reel", -a - t / 2, a + t / 2, h, h + .04, d - .035, d + .005)
    with daun(H, name, (-a + p, 0, d - t / 2), openAngle=buka):
        H.box(mat, -a + p + .004, a - p - .004, kaki, h - .02, d - t, d); H.box("Reel", a - p - .07, a - p - .03, .98, 1.08, d, d + .012); H.rod("Reel", (a - p - .11, 1.03, d + .03), (a - p - .05, 1.03, d + .03), .007, 8); H.turned("Hijau2", (a - p - .05, 1.12, d), F, [(0, 0), (0, .012), (.002, .012), (.002, 0)], 14)


@part
def urinoir(H):
    """A wall urinal, the wall at z = 0."""
    a = np.linspace(-np.pi / 2, np.pi / 2, 21); f = lambda k, y, e: np.stack([k * np.sin(a), 0 * a + y, e * np.cos(a)], 1); g = np.array([f(.02, .45, .05), f(.12, .47, .20), f(.165, .55, .30), f(.175, .64, .32), f(.17, .72, .24), f(.165, .95, .16), f(.15, 1.10, .13), f(.02, 1.14, .02)]); p, t, n = skin(g)[:3]; s = 1 if n[:, 2].sum() > 0 else -1; H.put("Keramik", turn_in(p, t if s > 0 else t[:, ::-1], n * s, p[:, :2])); H.solid("Abu2", Polygon([(-.09, 0), (.09, 0), (.12, .12), (.10, .34), (0, .40), (-.10, .34), (-.12, .12)]), (0, .66, .235), R, unit(np.array([[0, 1, -.28]]))[0], .004); H.bent("Chrome", [(0, 1.12, .03), (0, 1.26, .03), (0, 1.30, 0)], .010, 9, step=.02); H.lathe("Chrome", (0, 1.20, .03), [(0, .02), (.03, .02), (.032, 0)], 14); H.block(-.18, .18, 0, .32, 1.1)


@part
def meja_wastafel(H, w=2.0, n=3, d=.50, mat="BatuMeja", cermin_=True):
    """A counter with n basins, mirrors and taps above, the wall at z = 0."""
    a = w / 2; H.box(mat, -a, a, .76, .82, 0, d, .6); H.box(mat, -a, a, .62, .76, d - .03, d, .6); H.box(mat, -a, a, .82, .92, 0, .02, .6)
    for i in range(n):
        x = -a + w * (i + .5) / n; H.lathe("Keramik", (x, .82, d * .55), [(0, 0), (0, .075), (.02, .11), (.07, .165), (.115, .185), (.12, .180), (.115, .172), (.07, .150), (.03, .10), (.016, .03), (.016, 0)], 34); H.disc("Chrome", x, .8365, d * .55, .018, .001, 14); H.bent("Chrome", [(x, .82, .05), (x, 1.02, .05), (x, 1.05, .09), (x, 1.03, .16)], .010, 9, step=.015); H.rod("Chrome", (x, .70, d * .55), (x, .52, d * .55), .015, 10); H.bent("Chrome", [(x, .54, d * .55), (x, .49, d * .45), (x, .54, .08), (x, .54, 0)], .013, 9, step=.02)
        if cermin_:
            with H.at(x, 1.12, 0, solid=False):
                H.cermin(.44, .62, "Reel")
    H.block(-a, a, 0, d, .82)


@part
def troli_pel(H, mat="Kuning"):
    """A cleaner's trolley: a yellow bucket with its wringer and mops."""
    H.tub(mat, 0, .07, 0, .40, .28, .28, .90, .008); H.box("BajaGelap", -.19, .19, .055, .075, -.12, .12); [H.turned("Dark", (x, .028, z - .01), F, [(0, 0), (0, .028), (.02, .028), (.02, 0)], 14) for x in (-.16, .16) for z in (-.11, .11)]; H.tub("BiruM", -.08, .34, 0, .20, .24, .16, .85, .006); H.bent("BiruM", [(-.16, .48, -.10), (-.26, .62, -.10), (-.26, .62, .10), (-.16, .48, .10)], .010, 8, step=.04)
    for x, z, q, m in ((.10, -.05, 4, "PutihKain"), (.14, .06, -5, "BiruM")):
        with H.at(x, .10, z, roll=q, solid=False):
            H.rod("Oak", (0, .0, 0), (0, 1.15, 0), .011, 8); [H.bent(m, [(0, .12, 0), (.05 * np.cos(k), .08, .05 * np.sin(k)), (.06 * np.cos(k), .0, .06 * np.sin(k))], .010, 6, step=.03) for k in np.linspace(0, 6.28, 9)[:-1]]
    H.block(-.2, .2, -.14, .14, .4)


@part
def papan_tanda(H, key, tulis, w=.46, h=.24, back=(40, 78, 140), pria=False, wanita=False, tebal=.02):
    """A sign on a wall with the plain figures for men and women."""
    def draw():
        im = Image.new("RGB", (int(1000 * w), int(1000 * h)), back); d = ImageDraw.Draw(im); W_, H_ = im.size; x = H_ * .12
        for on, rok in ((pria, 0), (wanita, 1)):
            if on:
                c = x + H_ * .22; u = H_ / 100; d.ellipse((c - 9 * u, 12 * u, c + 9 * u, 30 * u), (255, 255, 255))
                if rok:
                    d.polygon([(c - 9 * u, 33 * u), (c + 9 * u, 33 * u), (c + 20 * u, 68 * u), (c - 20 * u, 68 * u)], (255, 255, 255)); [d.rectangle((c + s * 6 * u - 3 * u, 66 * u, c + s * 6 * u + 3 * u, 90 * u), (255, 255, 255)) for s in (-1, 1)]
                else:
                    d.rounded_rectangle((c - 13 * u, 33 * u, c + 13 * u, 62 * u), 5 * u, (255, 255, 255)); [d.rectangle((c + s * 5 * u - 4 * u, 60 * u, c + s * 5 * u + 4 * u, 90 * u), (255, 255, 255)) for s in (-1, 1)]
                x += H_ * .48
        if tulis:
            m = (x + W_) / 2 if x > H_ * .2 else W_ / 2; n = len(tulis); s = min((W_ - x) * (1.75 if n < 2 else 1.6) / max(map(len, tulis)), H_ * .62 / n); [d.text((m, H_ * (i + .5) / n * .9 + H_ * .05), t, (255, 255, 255), pt(s), "mm") for i, t in enumerate(tulis)]
        return im
    H.box("PutihE", -w / 2 - .012, w / 2 + .012, -h / 2 - .012, h / 2 + .012, 0, tebal); H.pic(key, draw, (-w / 2, -h / 2, tebal + .001), R, w, h)


@part
def tangga_rumah(H, n=14, w=.95, rise=.19, run=.25):
    """A stair climbing along +x from the origin, closed below, with a wooden rail on its +z side."""
    for i in range(n):
        H.box("PutihDinding", i * run, (i + 1) * run, 0, (i + 1) * rise - .03, 0, w, 1.); H.P(i * run - .02, (i + 1) * run, (i + 1) * rise - .03, (i + 1) * rise, 0, w, "z", "KayuLemari", .004); H.floor(i * run, (i + 1) * run, 0, w, (i + 1) * rise); H.rod("Dark", ((i + .5) * run, (i + 1) * rise, w - .04), ((i + .5) * run, (i + 1) * rise + .86, w - .04), .008, 7)
    H.beam("KayuLemari", (.0, rise + .84, w - .04), (n * run, n * rise + .93, w - .04), .05, .04, F); H.box("KayuLemari", -.06, .0, 0, 1.08, w - .07, w - .01)
