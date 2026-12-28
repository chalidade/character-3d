"""Everything round a street stall that is not for cooking: the till and money, signs, light and sound, seats, sacks and boxes, cleaning things.
Money is play money of our own design, and the square code on the payment stand is a drawing that no phone can read."""
from perkakas import *

NOTE = dict(merah=((206, 96, 104), "100"), biru=((96, 132, 176), "50"), hijau=((98, 152, 112), "20"), ungu=((140, 116, 176), "10"), cokelat=((190, 134, 88), "5"), abu=((138, 146, 150), "2"))


def bend(pts, rad=.05, n=6):
    """A path with straight runs and round corners, for bent tube."""
    p = np.asarray(pts, float); out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = a - b, c - b; k = min(rad, .45 * np.linalg.norm(u), .45 * np.linalg.norm(v)); s, e = b + unit(u[None])[0] * k, b + unit(v[None])[0] * k; out += [(1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, n)]
    out.append(p[-1]); q = [out[0]]
    for a, b in zip(out, out[1:]):
        m = max(1, int(np.linalg.norm(b - a) / .12)); q += [a + (b - a) * i / m for i in range(1, m + 1)]
    return np.array(q)


at_ = lambda c, a, r: (c[0] + r * np.cos(a), c[1] + r * np.sin(a))


# --- money and the till ------------------------------------------------------------------------------------------------------------------
def note(kind, w=420, h=190):
    """A note of play money: a sun over rice fields, no portrait, no real currency."""
    c, n = NOTE[kind]; r = np.random.default_rng(len(kind)); im = Image.new("RGB", (w, h), tuple(int(v * .62 + 84) for v in c)); d = ImageDraw.Draw(im); dark = tuple(int(v * .55) for v in c); mid = tuple(int(v * .8 + 40) for v in c)
    for i in range(18):
        d.arc((w * .3 - i * 16, -40 - i * 9, w * .7 + i * 16, h + 40 + i * 9), 0, 360, fill=mid, width=2)
    d.rectangle((6, 6, w - 7, h - 7), outline=dark, width=4); x, y = w * .5, h * .5; d.ellipse((x - 40, y - 52, x + 40, y + 28), fill=mid, outline=dark, width=3)
    for i in range(4):
        d.arc((x - 90 - i * 8, y + 10 + i * 12, x + 90 + i * 8, y + 90 + i * 12), 200, 340, fill=dark, width=4)
    d.text((58, 44), n, dark, pt(56), "mm"); d.text((w - 58, h - 42), n, dark, pt(56), "mm"); d.text((x, h - 26), "UANG MAINAN", dark, pt(20), "mm"); return im


@part
def uang(H, kind="merah", n=1, w=.150, d=.066, h=.012, band=True, loose=False):
    """Bundles of notes one on the other; a paper band holds each."""
    name = f"Uang {kind}"
    if name not in H.B.mats:
        H.M(name, image=note(kind), rough=.75); a = np.full((64, 64, 3), NOTE[kind][0], float); a = a * (.75 + .35 * (np.arange(64) % 3 == 0))[:, None, None] * .7 + 62; H.M(f"Sisi {kind}", image=Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), rough=.85)
    for i in range(n):
        with H.at(H.r.uniform(-.003, .003), i * h, H.r.uniform(-.002, .002), H.r.uniform(-2, 2), solid=False):
            o = np.array([-w / 2, h - .0008, d / 2]); H.put(name, turn_in([o, o + [w, 0, 0], o + [w, 0, -d], o + [0, 0, -d]], [(0, 1, 2), (0, 2, 3)], np.tile(UP, (4, 1)), [(0, 0), (1, 0), (1, 1), (0, 1)])); H.box(f"Sisi {kind}", -w / 2, w / 2, 0, h - .0008, -d / 2, d / 2, .012, skip="ud"); H.box("Paper", -.014, .014, -.0002, h + .0002, -d / 2 - .0008, d / 2 + .0008) if band else None


@part
def laci_uang(H, open_=.17, w=.38, d=.32, h=.12):
    """The wooden cash drawer, pulled out: coins in front, notes behind."""
    H.P(-w / 2, w / 2, .008, h, -d / 2, d / 2 - .012, mat="Panel"); H.box("Dark", -w / 2 + .015, w / 2 - .015, 0, .008, -d / 2 + .02, d / 2 - .02); z = d / 2 - .012 + open_
    H.P(-w / 2 + .012, w / 2 - .012, .018, h - .016, z, z + .014, mat="Wood"); H.turned("Steel", (0, h * .5, z + .014), F, [(0, .014), (.004, .014), (.005, .006), (.006, 0)], 16)
    if open_:
        a, b, z0 = -w / 2 + .024, w / 2 - .024, d / 2 - .012; H.box("Top", a, b, .018, .026, z0, z); [H.box("Top", x, x + .008, .018, h - .030, z0, z) for x in (a, b - .008)]
        cols = 4; p = (b - a) / cols; [H.box("Top", a + p * i - .003, a + p * i + .003, .026, h - .036, z0, z) for i in range(1, cols)]; H.box("Top", a, b, .026, h - .036, z - .062, z - .056)
        for i, k in enumerate(("merah", "biru", "hijau", "ungu")):
            with H.at(a + p * (i + .5), .026, z0 + (z - z0 - .06) / 2 - .008, 90):
                H.uang(k, 3, .118, .062, .010, False)
        for i in range(34):
            H.turned("Brass" if i % 3 else "Steel", (a + p * ((i % 4) + .5) + H.r.uniform(-.028, .028), .029 + .002 * (i // 8), z - .028 + H.r.uniform(-.018, .018)), (H.r.uniform(-.2, .2), 1, H.r.uniform(-.2, .2)), [(0, 0), (0, .0125), (.0018, .0125), (.0018, 0)], 12)


@part
def kotak_uang(H, w=.24, d=.17, h=.09, open_=0, mat="Ash", money=True):
    """A steel cash box with a handle on its lid."""
    H.tub(mat, 0, 0, 0, w, d, h, 1, .003); H.box("Dark", -.016, .016, h * .45, h * .78, d / 2, d / 2 + .004); H.turned("Steel", (0, h * .60, d / 2 + .004), F, [(0, .009), (.003, .009), (.004, 0)], 14)
    if open_ and money:
        H.box("Dark", -w / 2 + .003, w / 2 - .003, h * .5, h * .52, -d / 2 + .003, d / 2 - .003)
        for i, k in enumerate(("cokelat", "ungu", "hijau")):
            with H.at(-w * .30 + i * w * .23, h * .52, -.01, 90):
                H.uang(k, 2, .12, .052, .009, False)
        for i in range(12):
            H.turned("Brass" if i % 3 else "Steel", (w * .38 + H.r.uniform(-.016, .016), h * .53 + .002 * (i // 4), H.r.uniform(-.05, .05)), (.1, 1, .1), [(0, 0), (0, .012), (.0018, .012), (.0018, 0)], 12)
    with H.at(0, h, -d / 2, pitch=-open_):
        H.box(mat, -w / 2 - .002, w / 2 + .002, .0, .004, .0, d + .002) if not open_ else None; H.box(mat, -w / 2 - .002, w / 2 + .002, .020, .024, 0, d + .002); [H.box(mat, a, b, .0, .021, c, e) for a, b, c, e in ((-w / 2 - .002, -w / 2 + .001, 0, d + .002), (w / 2 - .001, w / 2 + .002, 0, d + .002), (-w / 2, w / 2, 0, .003), (-w / 2, w / 2, d - .001, d + .002))]
        H.bent("Steel", [(-.045, .022, d / 2), (-.043, .046, d / 2), (.043, .046, d / 2), (.045, .022, d / 2)], .0045, 6, step=.015)


def code(n=300, seed=4):
    """Looks like a payment code from afar; its corners and grid are deliberately wrong, so nothing can read it."""
    im = Image.new("RGB", (n, n), (255, 255, 255)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed); k = 17; s = n / k
    for i in range(k):
        for j in range(k):
            if r.random() < .47 and abs(i - 8) + abs(j - 8) > 3:
                d.rectangle((i * s, j * s, (i + 1) * s, (j + 1) * s), fill=(36, 36, 38))
    for x, y in ((0, 0), (k - 6, 0), (0, k - 6), (k - 6, k - 6)):
        d.rectangle((x * s, y * s, (x + 6) * s, (y + 6) * s), fill=(255, 255, 255)); d.rounded_rectangle((x * s + 4, y * s + 4, (x + 5.4) * s, (y + 5.4) * s), 12, outline=(36, 36, 38), width=int(s * .9)); d.rectangle(((x + 1.9) * s, (y + 1.9) * s, (x + 3.6) * s, (y + 3.6) * s), fill=(36, 36, 38))
    d.ellipse((n * .38, n * .38, n * .62, n * .62), fill=(200, 44, 40)); d.text((n / 2, n / 2), "Rp", (255, 255, 255), pt(int(n * .13), BLACK), "mm"); return im


def pay():
    im = Image.new("RGB", (420, 560), (252, 252, 250)); d = ImageDraw.Draw(im); d.polygon([(0, 560), (0, 380), (180, 560)], fill=(200, 44, 40)); d.polygon([(420, 0), (300, 0), (420, 120)], fill=(200, 44, 40)); d.text((32, 58), "SCAN BAYAR", (40, 40, 44), pt(44, BLACK), "lm"); im.paste(code(), (60, 120)); d.text((236, 478), "Tunai juga boleh", (60, 60, 64), pt(30), "mm"); return im


@part
def bayar(H, h=.17, base=True):
    """The upright card for paying by phone."""
    w = h * .75
    with H.at(0, .014 if base else 0, 0, pitch=-12):
        H.pic("bayar", pay, (-w / 2, 0, .003), R, w, h, rough=.25); H.box("White", -w / 2, w / 2, 0, h, -.002, .0025)
    if base:
        H.P(-w * .55, w * .55, 0, .016, -.035, .035, mat="Panel")


def dial(big=6):
    im = Image.new("RGB", (400, 400), (246, 246, 240)); d = ImageDraw.Draw(im)
    for i in range(big * 10):
        a = -np.pi / 2 + i * 2 * np.pi / (big * 10); u = 160 if i % 10 == 0 else 172 if i % 5 == 0 else 180; d.line([at_((200, 200), a, u), at_((200, 200), a, 190)], fill=(40, 40, 44), width=5 if i % 10 == 0 else 2)
        if i % 10 == 0:
            d.text(at_((200, 200), a, 134), str(i // 10), (40, 40, 44), pt(38), "mm")
    d.text((200, 262), "kg", (40, 40, 44), pt(30), "mm"); d.line([(200, 200), at_((200, 200), -1.25, 150)], fill=(200, 40, 36), width=8); d.line([(200, 200), at_((200, 200), 1.9, 60)], fill=(200, 40, 36), width=8); d.ellipse((186, 186, 214, 214), fill=(200, 40, 36)); return im


@part
def timbangan(H, r=.085):
    """A hanging scale; it hangs from the origin, its hook ends .36 below."""
    H.bent("Steel", [(0, 0, 0), (.016, -.012, 0), (.010, -.030, 0), (0, -.036, 0)], .003, 5, step=.01); H.bent("Steel", [(0, 0, 0), (-.016, -.012, 0), (-.010, -.030, 0), (0, -.036, 0)], .003, 5, step=.01); H.rod("Steel", (0, -.03, 0), (0, -.06, 0), .006, 8); y = -.05 - r
    H.turned("Ash", (0, y, -.022), F, [(0, 0), (0, r - .006), (.006, r), (.040, r), (.046, r - .004), (.046, r - .010), (.043, r - .010)], 34); t = np.linspace(0, 2 * np.pi, 33)[:-1]
    m = "Gambar jarum"
    if m not in H.B.mats:
        H.M(m, image=dial(), rough=.3)
    k = r - .009; H.put(m, turn_in([(0, y, .0215), *[(k * np.cos(a), y + k * np.sin(a), .0215) for a in t]], [(0, i + 1, (i + 1) % 32 + 1) for i in range(32)], np.tile(F, (33, 1)), [(.5, .5), *[(.5 + .5 * np.cos(a), .5 + .5 * np.sin(a)) for a in t]]))
    b = y - r; H.rod("Steel", (0, b, 0), (0, b - .03, 0), .005, 8); H.lathe("Steel", (0, b - .042, 0), [(0, 0), (0, .009), (.014, .009), (.014, 0)], 12); H.bent("Steel", [(0, b - .04, 0), (0, b - .058, 0), (.022, b - .075, 0), (.014, b - .10, 0), (-.012, b - .102, 0), (-.020, b - .086, 0)], .0045, 6, step=.01)


@part
def timbangan_meja(H):
    """A table scale: a flat plate on a housing with a dial."""
    H.box("Ash", -.075, .075, 0, .17, -.06, .06); H.box("Ash", -.012, .012, .17, .20, -.012, .012); H.box("Steel", -.12, .12, .20, .208, -.10, .10); H.pic("jarum meja", dial, (-.058, .035, .0605), R, .116, .116)


def menu(title="MENU", rows=("Nasi sambal|3", "Sate usus|2", "Gorengan|1", "Es teh|3", "Wedang jahe|4"), back=(226, 206, 160), ink=(92, 60, 36), w=340, h=440):
    im = image(back, noise(512, (40, .04), (3, .02), seed=8)).resize((w, h)); d = ImageDraw.Draw(im); d.text((w / 2, h * .12), title, ink, pt(int(w * .16), BLACK), "mm"); d.line((w * .12, h * .21, w * .88, h * .21), fill=ink, width=3); s = min(int(w * .075), int(h * .62 / len(rows)))
    for i, t in enumerate(rows):
        a, *b = t.split("|"); y = h * (.29 + .66 * i / len(rows)); d.text((w * .10, y), a, ink, pt(s), "lm"); b and d.text((w * .90, y), b[0] + ".000", ink, pt(s), "rm")
    return im


@part
def menu_gantung(H, key="menu", w=.20, h=.26, chalk=False, size=(340, 440), **k):
    """A menu board hanging on string from a nail at the origin."""
    y = -.07 - h; H.pic(key, lambda: menu(**(dict(dict(back=(52, 56, 54), ink=(238, 238, 230)), **k) if chalk else k), w=size[0], h=size[1]), (-w / 2, y, .009), R, w, h); H.box("Pale" if not chalk else "Panel", -w / 2, w / 2, y, y + h, -.004, .008)
    if chalk:
        for a in ((-w / 2 - .012, w / 2 + .012, y - .012, y + .004), (-w / 2 - .012, w / 2 + .012, y + h - .004, y + h + .012), (-w / 2 - .012, -w / 2 + .004, y, y + h), (w / 2 - .004, w / 2 + .012, y, y + h)):
            H.box("Panel", *a, -.006, .014)
    for s in (-1, 1):
        H.rod("Rope", (s * w * .36, -.075, .004), (0, 0, 0), .002, 4)
    H.turned("Iron", (0, 0, -.004), F, [(0, .003), (.012, .003), (.012, .006), (.014, .006), (.0145, 0)], 8)


@part
def bel(H, mat="Steel"):
    """A counter bell."""
    H.lathe("Dark" if mat == "Steel" else "Wood", (0, 0, 0), [(0, 0), (0, .048), (.010, .048), (.014, .040), (.014, 0)], 26); H.lathe(mat, (0, .016, 0), [(0, .043), (.006, .042), (.022, .034), (.034, .018), (.038, 0)], 28); H.lathe(mat, (0, .052, 0), [(0, .004), (.010, .004), (.011, .008), (.016, .008), (.018, 0)], 12)


@part
def benang(H, r=.052):
    """A ball of twine."""
    for i in range(10):
        a, b = H.r.uniform(0, np.pi, 2); n = np.array([np.cos(a) * np.sin(b), np.cos(b), np.sin(a) * np.sin(b)]); u = unit(np.cross(n, UP + np.array([.1, 0, 0]))[None])[0]; v = np.cross(n, u); t = np.linspace(0, 2 * np.pi, 19)
        for k in np.linspace(-.6, .6, 5):
            q = np.sqrt(1 - k * k) * r; H.bent("String", np.array([0, r, 0]) + n * k * r + np.outer(np.cos(t), u) * q + np.outer(np.sin(t), v) * q, .0032, 4, step=.03)
    H.bent("String", [(r * .7, .02, .02), (r + .02, .004, .03), (r + .05, .003, .0), (r + .09, .003, .02)], .002, 4)


@part
def sedotan(H):
    """A clear tub with straws and napkins."""
    H.tub("Clear", 0, 0, 0, .085, .085, .13, .92, .0025); H.sheaf(("Red", "White", "Orange", "Red"), -.012, .01, 0, 14, .21, .020, .020, .0028); H.solid("Sheet", rect(-.022, 0, .022, .15), (.018, .012, -.010), R, UP, .020, back=True); H.solid("Sheet", rect(-.020, 0, .020, .13), (.012, .012, .015), R, UP, .012, back=True)


@part
def tisu(H):
    """A box of tissues with one sticking out."""
    H.soft("Pink", (0, .035, 0), (.22, .07, .11), .006, .3); H.box("White", -.055, .055, .0695, .0708, -.016, .016)
    H.quad("Sheet", (-.045, .068, 0), (.045, .068, .004), (.030, .125, -.012), (-.022, .118, .014), both=True); H.quad("Sheet", (-.03, .068, .004), (.04, .068, -.004), (.018, .112, .018), (-.034, .105, -.01), both=True)


@part
def papan_catat(H, w=.17, d=.24):
    """A clipboard with a pen."""
    H.solid("Panel", rect(-w / 2, -d / 2, w / 2, d / 2).buffer(-.008).buffer(.008), (0, 0, 0), R, B, .004, back=True); H.quad("Sheet", (-w / 2 + .012, .0052, d / 2 - .014), (w / 2 - .012, .0052, d / 2 - .014), (w / 2 - .012, .0052, -d / 2 + .02), (-w / 2 + .012, .0052, -d / 2 + .02)); [H.box("Grey", -w * .32, w * .32, .0053, .0056, z, z + .0012) for z in np.arange(-d * .24, d * .36, .018)]; H.box("Steel", -.036, .036, .004, .014, -d / 2 - .004, -d / 2 + .024)
    with H.at(.01, .006, .02, 28):
        H.pena()


@part
def pena(H, l=.135, mat="Black"):
    H.turned(mat, (-l / 2, .005, 0), R, [(0, 0), (0, .0042), (l * .86, .0046), (l * .96, .002), (l, 0)], 10); H.box("Steel", -l / 2 + .004, -l / 2 + .045, .0095, .011, -.0015, .0015)


@part
def kalkulator(H, w=.105, d=.145):
    """A desk calculator."""
    if "Tombol" not in H.B.mats:
        im = Image.new("RGB", (210, 290), (70, 74, 80)); q = ImageDraw.Draw(im); q.rounded_rectangle((16, 16, 194, 74), 6, fill=(168, 186, 164)); q.text((186, 46), "35.000", (40, 50, 44), pt(38), "rm")
        for i in range(20):
            x, y = 16 + i % 4 * 46, 92 + i // 4 * 38; q.rounded_rectangle((x, y, x + 40, y + 30), 6, fill=(224, 128, 60) if i % 4 == 3 else (150, 156, 162)); q.text((x + 20, y + 15), "789/456x123-0.=+C()%"[i], (30, 32, 36), pt(22), "mm")
        H.M("Tombol", image=im, rough=.5)
    H.soft("Dark", (0, .009, 0), (w, .018, d), .005, .3); a, b = w / 2 - .004, d / 2 - .004; H.put("Tombol", turn_in([(-a, .0185, b), (a, .0185, b), (a, .0185, -b), (-a, .0185, -b)], [(0, 1, 2), (0, 2, 3)], np.tile(UP, (4, 1)), [(0, 0), (1, 0), (1, 1), (0, 1)]))


@part
def buku(H, w=.12, d=.17, rings=True, pen=True):
    """A notebook with a spiral at the top."""
    H.box("Card", -w / 2, w / 2, 0, .003, -d / 2, d / 2); H.box("Sheet", -w / 2 + .002, w / 2 - .002, .003, .012, -d / 2 + .003, d / 2 - .002); [H.box("Sky", -w * .40, w * .40, .012, .0123, z, z + .001) for z in np.arange(-d * .32, d * .42, .014)]; [H.box("Dark", -w * .40, -w * .40 + u * w, .0122, .0125, z, z + .0022) for z, u in ((-d * .22, .5), (-d * .14, .62), (-d * .06, .42), (d * .02, .55))]
    if rings:
        for x in np.linspace(-w * .42, w * .42, 11):
            t = np.linspace(0, 2 * np.pi, 9); H.bent("Iron", np.stack([0 * t + x, .006 + .010 * np.sin(t), -d / 2 + .010 * np.cos(t)], 1), .001, 3, step=.02)
    if pen:
        with H.at(w * .62, 0, .01, 74):
            H.pena()


@part
def senter_kepala(H):
    """A headlamp on its band."""
    t = np.linspace(0, 2 * np.pi, 29); H.ribbon("Dark", np.stack([.062 * np.cos(t), .012 + 0 * t, .078 * np.sin(t)], 1), UP, .022, .003); H.soft("Dark", (0, .020, .082), (.052, .036, .022), .006, .3); H.turned("Black", (0, .022, .090), F, [(0, .018), (.018, .024), (.024, .024)], 22); H.turned("Lamp", (0, .022, .110), F, [(0, .021), (.002, 0)], 20)


@part
def pengeras(H, w=.17, d=.055, h=.075, mat="Dark"):
    """A small wireless speaker."""
    H.soft(mat, (0, h / 2, 0), (w, h, d), .018, .3); H.solid("Black", rect(-w * .42, h * .16, w * .42, h * .84).buffer(-.012).buffer(.012), (0, 0, d / 2 - .001), R, UP, .003); [H.turned("Grey", (x, h - .001, 0), UP, [(0, .006), (.003, .006), (.0035, 0)], 12) for x in (-.03, 0, .03)]


@part
def radio(H, w=.25, h=.15, d=.07):
    """An old transistor radio with an aerial."""
    H.soft("Teak", (0, h / 2 + .004, 0), (w, h, d), .010, .3); H.box("Black", -w * .47, -w * .02, h * .14, h * .90, d / 2 - .001, d / 2 + .003); [H.box("Grey", -w * .45, -w * .04, y, y + .003, d / 2 + .003, d / 2 + .0045) for y in np.arange(h * .2, h * .86, .010)]; H.box("Cream", w * .02, w * .45, h * .55, h * .86, d / 2 - .001, d / 2 + .003); [H.box("Dark", w * .05 + i * w * .045, w * .05 + i * w * .045 + .0015, h * .62, h * (.76 if i % 2 else .80), d / 2 + .003, d / 2 + .0036) for i in range(9)]; H.box("Red", w * .22, w * .222 + .001, h * .57, h * .84, d / 2 + .0036, d / 2 + .0044)
    for x in (.10, .24, .38):
        H.turned("Black", (w * x, h * .32, d / 2), F, [(0, .016), (.012, .015), (.013, 0)], 18)
    H.bent("Black", [(-w * .40, h, 0), (-w * .40, h + .035, 0), (w * .40, h + .035, 0), (w * .40, h, 0)], .006, 6, step=.02); H.rod("Chrome", (w * .45, h, -.02), (w * .45 + .10, h + .22, -.02), .0022, 5); H.lump("Chrome", (w * .45 + .10, h + .22, -.02), .008, .004, 0, 0, 1, 1, 0)


@part
def rol_kabel(H, r=.115, mat="Orange"):
    """A cable reel on a steel stand, sockets on its face."""
    y = r + .02
    for z in (-.055, .035):
        H.turned(mat, (0, y, z), F, [(0, .03), (0, r), (.012, r), (.012, .03)], 34)
    H.turned("Black", (0, y, -.043), F, [(0, r * .84), (.078, r * .84)], 28); [H.turned("Black", (0, y, -.036 + i * .0135), F, [(-.0055, r * .84), (0, r * .90), (.0055, r * .84)], 28) for i in range(6)]
    H.turned("Dark", (0, y, .047), F, [(0, 0), (0, r * .56), (.010, r * .54), (.011, 0)], 28)
    for a in (.8, 2.3, 3.9, 5.5):
        H.turned("Black", (r * .33 * np.cos(a), y + r * .33 * np.sin(a), .058), F, [(0, .017), (.004, .017), (.004, .013), (.001, .012), (.001, 0)], 18)
    for z in (-.072, .066):
        H.bent("Black", [(-r * .95, .008, z), (-r * .15, y + .01, z), (-r * .2, y + r + .04, z), (r * .2, y + r + .04, z), (r * .15, y + .01, z), (r * .95, .008, z)], .007, 6, step=.04)
    for x in (-r * .95, r * .95):
        H.rod("Black", (x, .008, -.072), (x, .008, .066), .007, 6)
    H.rod("Black", (0, y + r + .04, -.072), (0, y + r + .04, .066), .010, 8); H.hose("Black", [(r * .9, y, 0), (r * 1.2, .05, .03), (r * 1.5, .008, .08), (r * 1.9, .008, .02)], .005); H.box("Black", r * 1.9, r * 1.9 + .05, 0, .024, .002, .036)


# --- light -----------------------------------------------------------------------------------------------------------------------------------
@part
def bohlam(H, drop=.45, s=1.):
    """A bulb on a black cord that hangs from the origin."""
    H.rod("Black", (0, 0, 0), (0, -drop, 0), .003, 5); H.lathe("Dark", (0, -drop - .05 * s, 0), [(0, 0), (0, .017 * s), (.044 * s, .015 * s), (.056 * s, .006 * s), (.057 * s, 0)], 14); H.lathe("Lamp", (0, -drop - .125 * s, 0), [(p * s, q * s) for p, q in ((0, 0), (.004, .012), (.020, .029), (.038, .032), (.058, .024), (.078, .014))], 18)


@part
def lampu_senar(H, p, q, n=6, sag=.12, s=.8):
    """Bulbs on a cord slung between two points."""
    p, q = np.array(p, float), np.array(q, float); u = np.linspace(0, 1, 15); g = p + np.outer(u, q - p); g[:, 1] -= 4 * sag * u * (1 - u); H.bent("Black", g, .004, 5, step=.05)
    for i in range(n):
        k = (i + .5) / n; c = p + (q - p) * k; c[1] -= 4 * sag * k * (1 - k)
        with H.at(*c, solid=False):
            H.bohlam(.02, s)


@part
def lentera(H, h=.24):
    """A storm lantern that burns oil."""
    s = h / .24; H.lathe("Teal", (0, 0, 0), [(p * s, q * s) for p, q in ((0, 0), (0, .050), (.006, .054), (.036, .052), (.046, .030), (.052, .022))], 26); H.lathe("Brass", (0, .050 * s, 0), [(0, .020 * s), (.014 * s, .018 * s), (.015 * s, 0)], 18); H.lathe("Clear", (0, .064 * s, 0), [(p * s, q * s) for p, q in ((0, .022), (.03, .036), (.055, .034), (.085, .020))], 22); H.lathe("Neon", (0, .066 * s, 0), [(p * s, q * s) for p, q in ((0, .003), (.012, .009), (.030, .004), (.040, 0))], 10)
    H.lathe("Teal", (0, .148 * s, 0), [(p * s, q * s) for p, q in ((0, .024), (.004, .034), (.014, .030), (.022, .018), (.040, .018), (.046, .026), (.052, .012), (.054, 0))], 24)
    for e in (-1, 1):
        H.bent("Teal", [(e * .048 * s, .035 * s, 0), (e * .066 * s, .07 * s, 0), (e * .064 * s, .15 * s, 0), (e * .026 * s, .172 * s, 0)], .005 * s, 6, step=.02)
    t = np.linspace(.0, np.pi, 13); H.bent("Iron", np.stack([.066 * s * np.cos(t), .12 * s + .135 * s * np.sin(t), .0 * t], 1), .0022, 5, step=.02)


@part
def lentera_led(H):
    """A camping lantern that runs on a battery."""
    H.lathe("Orange", (0, 0, 0), [(0, 0), (0, .062), (.012, .064), (.045, .060), (.055, .050), (.056, 0)], 26); H.lathe("Lamp", (0, .056, 0), [(0, .024), (.085, .024)], 18); H.lathe("Clear", (0, .056, 0), [(0, .044), (.088, .044)], 24); H.lathe("Dark", (0, .144, 0), [(0, 0), (0, .052), (.012, .054), (.026, .046), (.040, .030), (.052, .028), (.056, 0)], 26); [H.rod("Dark", (.050 * np.cos(a), .05, .050 * np.sin(a)), (.050 * np.cos(a), .148, .050 * np.sin(a)), .004, 6) for a in np.arange(4) * np.pi / 2 + .6]
    t = np.linspace(0, np.pi, 13); H.bent("Iron", np.stack([.058 * np.cos(t), .16 + .085 * np.sin(t), 0 * t], 1), .003, 5, step=.02); H.turned("Black", (0, .028, .062), F, [(0, .008), (.004, .008), (.005, 0)], 12)


@part
def tiang_lampu(H, h=.62):
    """A post on crossed feet with an arm that carries a bulb."""
    H.box("Oak", -.018, .018, .02, h, -.018, .018); H.box("Oak", -.13, .13, 0, .032, -.016, .016); H.box("Oak", -.016, .016, .0, .034, -.13, .13); H.box("Oak", -.20, .10, h * .90, h * .90 + .030, .018, .046); [H.lathe("Iron", (x, h * .90 + .030, .032), [(0, .005), (.003, 0)], 8) for x in (-.012, .012)]; H.bent("Black", [(-.17, h * .90, .032), (-.10, h * .84, .03), (.0, h * .78, .024), (.022, h * .5, .02), (.022, .06, .02), (.10, .008, .06)], .004, 5)
    with H.at(-.17, h * .90, .032):
        H.bohlam(.10, .9)


@part
def obat_nyamuk(H, r=.052):
    """A mosquito coil on its tin foot, the tip glowing."""
    H.lathe("Tin", (0, 0, 0), [(0, 0), (0, .036), (.004, .030), (.004, 0)], 20); H.box("Tin", -.004, .004, .004, .052, -.001, .001); t = np.linspace(0, 2 * np.pi * 3.3, 90); q = .008 + (r - .008) * t / t[-1]; H.bent("Leaf", np.stack([q * np.cos(t), 0 * t + .054, q * np.sin(t)], 1), .0036, 5, step=.012); H.lump("Ember", (q[-1] * np.cos(t[-1]), .054, q[-1] * np.sin(t[-1])), .012, .005, 0, 0, 1, 1, 0)


# --- seats and tables ----------------------------------------------------------------------------------------------------------------------------
@part
def bakso(H, mat="Red", n=1, face=None, h=.45):
    """The plastic stool of every meatball stall; n: how many in one another; face: which way one sits (radians, as in the game)."""
    for i in range(n):
        y = i * .055; w, a = .145, .19; m = mat if isinstance(mat, str) else mat[i % len(mat)]; H.soft(m, (0, y + h - .018, 0), (w * 2, .036, w * 2), .016, .3); H.box(m, -w - .004, w + .004, y + h - .062, y + h - .030, -w - .004, w + .004) if i == n - 1 or n == 1 else None
        for sx in (-1, 1):
            for sz in (-1, 1):
                for u, v in ((1, 0), (0, 1)):
                    p = lambda k, d_: np.array([sx * (w + (a - w) * (1 - k) - d_ * u * .045), y + (h - .04) * k, sz * (w + (a - w) * (1 - k) - d_ * v * .045)])
                    H.quad(m, p(0, 0), p(0, 1), p(1, 1), p(1, 0), .3, both=True)
        for s in (-1, 1):
            k = .42; q = w + (a - w) * (1 - k); H.box(m, -q, q, y + (h - .04) * k - .016, y + (h - .04) * k + .016, s * q - .004, s * q + .004); H.box(m, s * q - .004, s * q + .004, y + (h - .04) * k - .016, y + (h - .04) * k + .016, -q, q)
        if i == n - 1:
            H.turned("Dark", (0, y + h + .0005, 0), UP, [(0, .018), (.0004, 0)], 14)
    H.block(-.17, .17, -.17, .17, h)
    if face is not None:
        H.info["seats"].append([0., h, 0., face])


@part
def bangku_panjang(H, l=1.1, w=.24, h=.45, mat="Wood", faces=(0,), n=2, seats=True):
    """A plank bench along x."""
    H.P(-l / 2, l / 2, h - .034, h, -w / 2, w / 2, mat=mat, bevel=.006)
    for s in (-1, 1):
        x = s * (l / 2 - .13)
        for z in (-1, 1):
            H.bent(mat, [(x, h - .03, z * w * .28), (x + s * .03, h * .5, z * w * .40), (x + s * .055, 0, z * w * .50)], .019, 4, step=.6)
        H.box(mat, x - .012 + s * .018, x + .012 + s * .018, h * .60, h * .60 + .042, -w * .42, w * .42); H.box(mat, x - .015, x + .015, h - .075, h - .034, -w * .42, w * .42)
    H.box(mat, -l / 2 + .15, l / 2 - .15, h * .62, h * .62 + .034, -.012, .012); H.block(-l / 2, l / 2, -w / 2, w / 2, h)
    if seats:
        for f in faces:
            for i in range(n):
                H.info["seats"].append([(i - (n - 1) / 2) * l / n, h, 0., f])


@part
def meja_lipat(H, w=.60, d=.60, h=.70, mat="Top", metal=False):
    """A folding table on crossed legs."""
    k = 7; p = d / k; [H.P(-w / 2, w / 2, h - .022, h, -d / 2 + p * i + .002, -d / 2 + p * (i + 1) - .002, mat=mat, bevel=.004) for i in range(k)]
    for s in (-1, 1):
        x = s * (w / 2 - .07)
        for e in (-1, 1):
            a, b = (x + e * .012, .0, -e * d * .42), (x + e * .012, h - .03, e * d * .36); H.rod("Iron", a, b, .009, 8) if metal else H.beam(mat, a, b, .022, .040)
        H.turned("Steel", (x - .03, h * .48, 0), R, [(0, 0), (0, .008), (.06, .008), (.06, 0)], 10)
    for z in (-1, 1):
        H.rod("Iron" if metal else mat, (-w / 2 + .05, .06, z * d * .365), (w / 2 - .05, .06, z * d * .365), .010, 8)
    H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def bangku_lipat(H, w=.30, d=.26, h=.30, face=None):
    """A low folding stool of slats."""
    k = 5; p = d / k; [H.P(-w / 2, w / 2, h - .016, h, -d / 2 + p * i + .003, -d / 2 + p * (i + 1) - .003, mat="Oak", bevel=.003) for i in range(k)]
    for s in (-1, 1):
        x = s * (w / 2 - .035)
        for e in (-1, 1):
            H.beam("Oak", (x + e * .010, 0, -e * d * .44), (x + e * .010, h - .016, e * d * .40), .016, .026)
    [H.rod("Oak", (-w / 2 + .03, .05, z * d * .34), (w / 2 - .03, .05, z * d * .34), .008, 8) for z in (-1, 1)]; H.block(-w / 2, w / 2, -d / 2, d / 2, h)
    if face is not None:
        H.info["seats"].append([0., h, 0., face])


@part
def tikar(H, w=1.4, d=.9, rolled=0., hem="Green"):
    """A plaited mat on the ground; rolled: the radius of the roll at its left end."""
    H.box("Mat", -w / 2, w / 2, 0, .006, -d / 2, d / 2, .9, skip="d"); [H.box(hem, a, b, .0, .0072, c, e) for a, b, c, e in ((-w / 2, w / 2, d / 2 - .02, d / 2), (-w / 2, w / 2, -d / 2, -d / 2 + .02), (w / 2 - .02, w / 2, -d / 2, d / 2))]
    if rolled:
        t = np.linspace(0, 2 * np.pi * 3, 60); q = rolled * (1 - .20 * t / t[-1] * 2); g = np.array([np.stack([-w / 2 + q * np.sin(-t) * 1., rolled - q * np.cos(t), 0 * t + z], 1) for z in (-d / 2, d / 2)]); H.put("Mat", turn_in(*skin(g, False, True))); [H.turned(hem, (-w / 2, rolled, s * (d / 2 - .02) - .01), F, [(0, rolled + .001), (.02, rolled + .001)], 30) for s in (-1, 1)]


@part
def terpal_lipat(H, mat="TarpBlue", w=.50, d=.36, layers=5, t=.018):
    """A tarpaulin folded into a flat parcel."""
    for i in range(layers):
        e = H.r.uniform(-.008, .008, 2); H.soft(mat, (e[0], (i + .5) * t, e[1]), (w - .01 * (i % 2), t * 1.04, d - .012 * (i % 2)), t * .48, .8)
        if i % 2 == 0 and i < layers - 1:
            H.turned(mat, (-w / 2 + .01, (i + 1) * t, d / 2 - t * .3), R, [(0, 0), (0, t * .95), (w - .02, t * .95), (w - .02, 0)], 14)
    [H.turned("Steel", (s * w * .44, layers * t + .001, d * .40), UP, [(0, .010), (.001, .010), (.001, .005)], 12) for s in (-1, 1)]


@part
def bambu(H, l=1.2, n=11, r=.024, tied=True):
    """Bamboo poles in a bundle along x."""
    spots = [(i * 2 - 2, 0) for i in range(3)] + [(i * 2 - 3, 1) for i in range(4)] + [(i * 2 - 2, 2) for i in range(3)] + [(0, 3)]
    for i, (a, b) in enumerate(spots[:n]):
        z, y = a * r, r + b * r * 1.74; j = H.r.uniform(-.05, .05); m = np.arange(-l / 2 + j, l / 2 + j - .02, .24); prof = [(0, 0), (0, r * .62), (0, r)]; [prof.extend([(x + l / 2 - j - .008, r), (x + l / 2 - j, r * 1.10), (x + l / 2 - j + .008, r)]) for x in m[1:]]; prof += [(l, r), (l, r * .62), (l, 0)]; H.turned("Bamboo", (-l / 2 + j, y, z), R, prof, 12)
        for e in (-1, 1):
            H.turned("Brown", (e * l / 2 + j + e * .0006, y, z), (e, 0, 0), [(0, r * .62), (.0004, 0)], 10)
    if tied:
        for x in (-l * .28, l * .28):
            t = np.linspace(0, 2 * np.pi, 21); [H.bent("Brown", np.stack([0 * t + x + d_, r * 2.6 + r * 3.0 * np.sin(t) * (.95 - .1 * np.sin(t)), r * 3.6 * np.cos(t) * (1 - .18 * np.sin(t))], 1), .006, 5, step=.04) for d_ in (-.006, .006)]


@part
def pemberat(H, s=.26, rope=True):
    """A lump of concrete that holds down a corner of the tent."""
    a, b = s / 2, s * .30; k = [np.array([i, 0, j]) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; [H.quad("Concrete", k[i] * a, k[(i + 1) % 4] * a, k[(i + 1) % 4] * b + [0, s * .85, 0], k[i] * b + [0, s * .85, 0], .5) for i in range(4)]; H.quad("Concrete", *(q * b + [0, s * .85, 0] for q in k), .5); H.bent("Iron", [(-.03, s * .84, 0), (-.03, s * .97, 0), (.03, s * .97, 0), (.03, s * .84, 0)], .006, 6, step=.02); H.block(-a, a, -a, a, s * .85)
    if rope:
        H.bent("Rope", [(0, s * .93, .0), (.02, s * 1.0, .012), (.008, s * 1.3, 0), (0, s * 1.75, 0)], .008, 6); H.lump("Rope", (.004, s * 1.1, 0), .04, .02, 0, 1.3, 1, 2, .1)


# --- sacks, boxes, stores --------------------------------------------------------------------------------------------------------------------------
@part
def karung(H, words=None, fill="Coal", w=.34, h=.46, d=.24, mat="Burlap"):
    """A sack: closed and full, or open with charcoal, rice or potatoes in its mouth."""
    t = np.linspace(0, 2 * np.pi, 29); ring = lambda k, y, a, e: np.stack([w / 2 * k * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .62 * (1 + e * np.sin(5 * t + a)), 0 * t + y, d / 2 * k * np.sign(np.sin(-t)) * np.abs(np.sin(t)) ** .72 * (1 + e * np.cos(4 * t + a))], 1)
    rows = [(.02, 0, 0, 0), (.84, 0, 0, .02), (.98, h * .10, 1, .03), (1.03, h * .35, 2, .03), (1.0, h * .62, 2.6, .035), (.93, h * .84, 3.4, .04)]; rows += [(.86, h * .95, 4, .05), (.88, h, 4, .05), (.94, h * .985, 4, .05), (.95, h * .93, 4, .05)] if fill else [(.80, h * .93, 4, .05)]
    g = np.array([ring(*q) for q in rows])
    if not fill:
        top = ring(1, h, 0, 0); top[:, 0] *= .92; top[:, 2] *= .07; g = np.concatenate([g, top[None], top[None] * [1, 1, .01]])
    q = skin(g); H.put(mat, turn_in(*q[:3], np.asarray(q[3]) * 3.5))
    if fill:
        for i in range(30):
            a = i * 2.4; u = np.sqrt((i + .5) / 30); H.lump(fill, (w * .39 * u * np.cos(a), h * .93 + .05 * (1 - u * u), d * .38 * u * np.sin(a)), .078, .032, H.r.uniform(0, 3), H.r.uniform(-.4, .4), .8, i, .16)
    if words:
        [H.solid("Brown", word(s_, .085 if len(s_) < 6 else .062, BLACK, (0, 0), .5), (0, h * (.62 - .20 * i), d / 2 * 1.02), R, UP, .003) for i, s_ in enumerate(words)]


@part
def karung_uang(H):
    """A small money sack tied at the neck."""
    H.lathe("Burlap", (0, 0, 0), [(0, 0), (0, .055), (.02, .075), (.06, .080), (.10, .060), (.128, .024), (.135, .020), (.142, .026), (.17, .042), (.168, .034), (.145, .015)], 22); t = np.linspace(0, 2 * np.pi, 15); H.bent("Rope", np.stack([.023 * np.cos(t), 0 * t + .135, .023 * np.sin(t)], 1), .005, 5, step=.02)


@part
def jeriken(H, h=.30, w=.20, d=.12, mat="Sky", cap="Blue"):
    """A square plastic can with a handle."""
    s = h / .30; H.soft(mat, (0, .115 * s, 0), (w, .23 * s, d), .022, .5); H.put(mat, turn_in(*skin(np.array([[(-w / 2 * k + o, y, d / 2 * k2), (w / 2 * k + o, y, d / 2 * k2), (w / 2 * k + o, y, -d / 2 * k2), (-w / 2 * k + o, y, -d / 2 * k2), (-w / 2 * k + o, y, d / 2 * k2)] for k, k2, y, o in ((.94, .92, .215 * s, 0), (.62, .72, .262 * s, .02), (.02, .02, .264 * s, .02))]))))
    for z in (d / 2 + .0008, -d / 2 - .0008):
        for e in (-1, 1):
            H.rod(mat, (-w * .34, .03 * s, z), (w * .34, .18 * s, z), .005, 5) if e > 0 else H.rod(mat, (w * .34, .03 * s, z), (-w * .34, .18 * s, z), .005, 5)
    H.bent(mat, [(-w * .34, .225 * s, 0), (-w * .32, .290 * s, 0), (w * .06, .300 * s, 0), (w * .12, .255 * s, 0)], .012, 8, step=.02); H.lathe(cap, (w * .30, .245 * s, 0), [(0, .024), (.03 * s, .024), (.032 * s, .02), (.0325 * s, 0)], 18)


@part
def kaleng_minyak(H, w=.20, h=.32, rust=False):
    """The square tin of cooking oil."""
    H.soft("ZincOld" if rust else "Tin", (0, h / 2, 0), (w, h, w), .012, .5); [H.box("Tin", -w / 2 - .002, w / 2 + .002, y, y + .006, -w / 2 - .002, w / 2 + .002) for y in (.0, h - .008)]; H.bent("Steel", [(-.05, h, 0), (-.045, h + .035, 0), (.045, h + .035, 0), (.05, h, 0)], .004, 5, step=.02); H.lathe("Red", (w * .32, h, w * .30), [(0, .020), (.012, .019), (.013, 0)], 16)


@part
def boks_styrofoam(H, w=.44, d=.32, h=.30, mat="White"):
    """An ice box with its lid on."""
    H.soft(mat, (0, h * .42, 0), (w, h * .84, d), .022, .5); H.box("LightGrey", -w / 2 + .006, w / 2 - .006, h * .82, h * .855, -d / 2 + .006, d / 2 - .006); H.soft(mat, (0, h * .925, 0), (w + .014, h * .15, d + .014), .018, .5); H.box("LightGrey", -.035, .035, h * .70, h * .90, d / 2 + .002, d / 2 + .012); [H.bent("LightGrey", [(s * w / 2, h * .62, -.06), (s * (w / 2 + .022), h * .60, -.06), (s * (w / 2 + .022), h * .60, .06), (s * w / 2, h * .62, .06)], .007, 6, step=.04) for s in (-1, 1)]


@part
def krat_sayur(H, kinds=("kol",), mat="Green", w=.42, d=.30, h=.21):
    """An open-work plastic crate with vegetables in it."""
    if mat not in H.B.mats:
        LOOK[mat](H.M, mat)
    if mat + "Rim" not in H.B.mats:
        LOOK[mat](H.M, mat + "Rim")
    H.crate(mat, 0, 0, 0, w, d, h); y = h * .72; n = len(kinds)
    if "Kol" not in H.B.mats:
        H.vegs = True; H.M("Kol", image=image((156, 184, 104), noise(256, (24, .10), (4, .05), seed=11)), rough=.6)
    for i, k in enumerate(kinds):
        x0 = -w / 2 + .03 + (w - .06) * (i + .5) / n; ww = (w - .06) / n
        for j in range(int(9 / n) + 2):
            p = (x0 + H.r.uniform(-.34, .34) * ww, y + H.r.uniform(0, .05), H.r.uniform(-.34, .34) * (d - .06))
            if k == "tomat":
                H.lump("Tomato", p, .062, .031, 0, 0, .9, j, .02)
            elif k == "kol":
                H.lump("Kol", p, .14, .066, H.r.uniform(0, 3), 0, .85, j, .06)
            elif k == "bawang":
                H.lump("Cream", p, .085, .040, 0, H.r.uniform(-.5, .5), .9, j, .04)
            else:
                [H.quad("Leaf2" if q % 2 else "Leaf", (p[0], y - .02, p[2]), (p[0] + .02, y - .02, p[2]), (p[0] + .09 * np.cos(q) + .03, y + .13 + .02 * np.sin(q * 3), p[2] + .09 * np.sin(q)), (p[0] + .09 * np.cos(q) - .03, y + .12, p[2] + .09 * np.sin(q)), .1) for q in range(3)]


@part
def kayu_bakar(H, n=17, l=.42):
    """Firewood tied in a bundle along x."""
    for i in range(n):
        a = i * 2.4; u = .088 * np.sqrt(i / n); q = H.r.uniform(.017, .024); H.turned("Board" if i % 3 else "Oak", (-l / 2 + H.r.uniform(-.03, .03), .105 + u * np.sin(a), u * np.cos(a)), (1, H.r.uniform(-.03, .03), H.r.uniform(-.03, .03)), [(0, 0), (.001, q * .96), (.0, q), (l, q * .95), (l, 0)], 7)
    t = np.linspace(0, 2 * np.pi, 21); [H.bent("Rope", np.stack([0 * t + d_, .105 + .113 * np.sin(t), .113 * np.cos(t)], 1), .006, 5, step=.04) for d_ in (-.01, .004)]


# --- cleaning and water --------------------------------------------------------------------------------------------------------------------------------
@part
def drum_air(H, h=.62, r=.24, mat="Blue", tap=True):
    """A big barrel with a lid and a tap."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, r * .88), (.03, r * .92), (h * .30, r), (h * .31, r * 1.02), (h * .33, r), (h * .60, r), (h * .61, r * 1.02), (h * .63, r), (h * .92, r * .92), (h * .95, r * .92)], 36); H.lathe("Dark", (0, h * .94, 0), [(0, r * .95), (.028, r * .96), (.036, r * .92), (.030, r * .84), (.036, r * .5), (.036, 0)], 36); H.block(-r, r, -r, r, h)
    if tap:
        H.turned("Chrome", (0, .10, r * .93), F, [(0, .018), (.012, .018), (.014, .011), (.07, .011), (.071, 0)], 12); H.rod("Chrome", (0, .10, r * .93 + .058), (0, .06, r * .93 + .064), .010, 8); H.rod("Chrome", (-.026, .128, r * .93 + .045), (.026, .128, r * .93 + .045), .006, 6); H.rod("Chrome", (0, .10, r * .93 + .045), (0, .128, r * .93 + .045), .006, 6)


@part
def ember(H, mat="Red", r=.14, h=.24, fill=None, handle="down", s=1.):
    """A pail; handle: up or down."""
    r, h = r * s, h * s; H.lathe(mat, (0, 0, 0), [(0, 0), (0, r * .72), (h - .02, r * .97), (h - .018, r + .006), (h, r + .008), (h + .001, r - .002), (.005, r * .70), (.005, 0)], 30)
    if fill:
        H.lathe(fill, (0, h * .80, 0), [(-.001, r * .93), (0, r * .93), (.0006, 0)], 28)
        if fill == "Foam":
            for i in range(26):
                a = i * 2.4; u = r * .88 * np.sqrt((i + .5) / 26); H.lump("Foam", (u * np.cos(a), h * .82 + .055 * (1 - (u / r) ** 2), u * np.sin(a)), r * .5, r * .22, a, 0, .85, i, .08)
    t = np.linspace(0, np.pi, 15); q = r + .010; H.bent("Steel" if mat != "Dark" else "Iron", np.stack([q * np.cos(t), h - .02 + q * np.sin(t) * (1 if handle == "up" else -.12), q * np.sin(t) * (0 if handle == "up" else 1)], 1), .003, 5, step=.03)


@part
def baskom(H, mat="Blue", r=.21, h=.13, fill="Water"):
    """A washing-up basin."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, r * .70), (.010, r * .72), (h - .012, r * .95), (h - .010, r + .006), (h, r + .008), (h + .001, r * .94), (.006, r * .68), (.006, 0)], 36)
    if fill:
        H.lathe(fill, (0, h * .72, 0), [(-.001, r * .89), (0, r * .89), (.0006, 0)], 32)


@part
def rak_piring(H, w=.46, d=.24, h=.46):
    """A wire rack: plates and cups above, glasses and bowls below."""
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            H.rod("LightGrey", (x, 0, z), (x, h * .78, z), .006, 6)
        for y in (.10, h * .52, h * .78):
            H.rod("LightGrey", (x, y, -d / 2), (x, y, d / 2), .005, 6)
    for y in (.06, h * .48):
        for z in (-d / 2, d / 2):
            H.rod("LightGrey", (-w / 2, y, z), (w / 2, y, z), .005, 6); H.rod("LightGrey", (-w / 2, y + .055, z), (w / 2, y + .055, z), .004, 5); [H.rod("LightGrey", (x, y, z), (x, y + .055, z), .0022, 4) for x in np.linspace(-w / 2, w / 2, 17)[1:-1]]
        [H.rod("LightGrey", (x, y, -d / 2), (x, y, d / 2), .0024, 4) for x in np.linspace(-w / 2, w / 2, 15)[1:-1]]
    y = h * .48
    for i in range(7):
        with H.at(-w / 2 + .05 + i * .026, y + .112, 0, 0, roll=-80):
            H.lathe("White", (0, 0, 0), [(0, 0), (0, .055), (.005, .070), (.014, .108), (.016, .107), (.008, .068), (.004, 0)], 26)
    for i in range(3):
        H.lathe("White", (.055 + i * .07, y + .004, .045 - (i % 2) * .07), [(0, .046), (.03, .042), (.058, .024), (.060, 0)], 20)
    for i in range(5):
        with H.at(-w / 2 + .06 + (i % 3) * .068, .066, .045 - (i // 3) * .08):
            H.gelas(None, .030, .095)
    for i in range(3):
        H.lathe("White", (.12, .064 + i * .014, 0), [(0, .082), (.022, .076), (.046, .040), (.048, 0)], 26)
    H.block(-w / 2, w / 2, -d / 2, d / 2, h * .8)


@part
def sabun(H):
    """Washing-up liquid, a sponge and a scrubber on a little tray."""
    H.tub("LightGrey", 0, 0, 0, .20, .14, .022, .92, .003); H.lathe("Lime", (-.045, .006, -.01), [(0, 0), (0, .026), (.01, .030), (.07, .028), (.10, .024), (.118, .011)], 18); H.lathe("Yellow", (-.045, .124, -.01), [(0, .013), (.018, .012), (.020, .006), (.034, .005), (.035, 0)], 14); H.lathe("White", (-.045, .03, -.01), [(0, .0305), (.045, .0293)], 18); H.box("Yellow", .008, .080, .006, .030, -.030, .022); H.box("Green", .008, .080, .030, .040, -.030, .022)


@part
def sapu(H, h=1.2, mat="Oak", flat=False):
    """A palm-fibre broom standing on its bristles."""
    H.rod(mat, (0, .24, 0), (0, h, 0), .012, 9); H.lathe("Rope", (0, .22, 0), [(0, .040), (.05, .026), (.10, .016), (.11, .013)], 14); n = 46
    for i in range(n):
        a = i * 2.4; u = np.sqrt((i + .5) / n); H.bent("Rope", [(.030 * u * np.cos(a), .24, .022 * u * np.sin(a)), (.075 * u * np.cos(a), .12, .040 * u * np.sin(a)), (.115 * u * np.cos(a), H.r.uniform(0, .015), .050 * u * np.sin(a))], .0042, 4, step=.1)
    [H.lathe("Brown", (0, y, 0), [(0, .034), (.004, .036), (.008, .034)], 14) for y in (.235, .255)]


@part
def pengki(H, w=.27, handle=.62, mat="Beige", dirt=False):
    """A dustpan with a long handle."""
    p = lambda x, y, z: np.array([x, y, z]); a, b = w / 2, w * .38; H.quad(mat, p(-a, .002, .14), p(a, .002, .14), p(b, .012, -.09), p(-b, .012, -.09), both=True)
    for s in (-1, 1):
        H.quad(mat, p(s * a, .002, .14), p(s * b, .012, -.09), p(s * b, .10, -.10), p(s * a, .02, .14), both=True)
    H.quad(mat, p(-b, .012, -.09), p(b, .012, -.09), p(b, .10, -.10), p(-b, .10, -.10), both=True); H.quad(mat, p(-b, .10, -.10), p(b, .10, -.10), p(b * .98, .085, -.04), p(-b * .98, .085, -.04), both=True)
    if handle:
        H.rod("Grey", (0, .08, -.095), (0, handle, -.12), .009, 8); H.rod(mat, (0, handle, -.12), (0, handle + .10, -.124), .013, 9)
    else:
        H.beam(mat, (0, .055, -.095), (0, .07, -.25), .022, .034)
    if dirt:
        [H.lump("Hair", (H.r.uniform(-.09, .09), .018, H.r.uniform(-.05, .10)), .05, .012, H.r.uniform(0, 3), 0, .5, i, .3) for i in range(14)]


@part
def panci_bulat(H, r=.20, batter=True):
    """The thick round iron pan for sweet martabak, ears at its sides."""
    H.lathe("CastIron", (0, 0, 0), [(0, 0), (0, r * .92), (.010, r), (.040, r), (.052, r + .006), (.056, r + .002), (.050, r - .012), (.018, r - .020), (.018, 0)], 44); [H.bent("CastIron", [(s * r, .040, -.045), (s * (r + .045), .046, -.035), (s * (r + .045), .046, .035), (s * r, .040, .045)], .010, 7, step=.02) for s in (-1, 1)]
    if batter:
        t = np.linspace(0, 2 * np.pi, 41)[:-1]; k = r - .020; H.put("Pancake", turn_in([(0, .026, 0), *[(k * np.cos(a), .026, k * np.sin(a)) for a in t]], [(0, (i + 1) % 40 + 1, i + 1) for i in range(40)], np.tile(UP, (41, 1)), [(.5, .5), *[(.5 + .48 * np.cos(a), .5 + .48 * np.sin(a)) for a in t]])); H.lathe("Bread", (0, .018, 0), [(.007, k - .008), (.016, k), (.008, k + .002)], 40)


@part
def panci_kotak(H, w=.40, d=.34, oil=True):
    """The flat square pan for savoury martabak."""
    H.tub("Iron", 0, 0, 0, w, d, .035, .92, .003); [H.bent("Steel", [(s * w / 2, .030, -.05), (s * (w / 2 + .03), .062, -.045), (s * (w / 2 + .03), .062, .045), (s * w / 2, .030, .05)], .006, 7, step=.02) for s in (-1, 1)]
    if oil:
        H.solid("Oil", Polygon(smooth([(-.12, -.05), (-.03, -.09), (.07, -.06), (.12, .02), (.04, .08), (-.08, .06)], n=6)), (0, .0035, 0), R, B, .0015, back=True)


@part
def martabak_telur(H, n=1):
    """Folded savoury pancakes, cut."""
    for i in range(n):
        with H.at(i * .02, i * .022, 0, i * 9):
            H.soft("Bread", (0, .011, 0), (.17, .022, .12), .008, .3); [H.box("Tofu", x - .001, x + .001, .0215, .0228, -.058, .058) for x in (-.045, 0, .045)]


@part
def penggiling(H, l=.26):
    """A rolling pin."""
    H.turned("Oak", (-l / 2, .026, 0), R, [(0, 0), (0, .024), (.004, .026), (l - .004, .026), (l, .024), (l, 0)], 20); [H.turned("Oak", (s * l / 2, .026, 0), (s, 0, 0), [(0, .009), (.02, .012), (.05, .014), (.062, .010), (.066, 0)], 14) for s in (-1, 1)]


@part
def pengikis(H):
    """A dough scraper."""
    H.solid("Steel", rect(-.055, -.045, .055, .035).buffer(-.006).buffer(.006), (0, .001, 0), R, B, .0014, back=True); H.beam("Dark", (-.052, .008, .040), (.052, .008, .040), .014, .016)


@part
def parutan(H, h=.20):
    """A cheese grater standing up."""
    a, b = .038, .022; q = lambda k, y: [np.array([i * a * k, y, j * b * k]) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; o, u = q(1.2, 0), q(.8, h * .78); [H.quad("Steel", o[i], o[(i + 1) % 4], u[(i + 1) % 4], u[i], both=True) for i in range(4)]
    for r in range(8):
        for c in range(5):
            y = .02 + r * .015; k = 1.2 - .4 * y / (h * .78); H.lump("Dark", ((c - 2) * .012, y, b * k + .001), .006, .0026, 0, 0, .5, 1, 0)
    H.bent("Black", [(-.026, h * .78, 0), (-.022, h, 0), (.022, h, 0), (.026, h * .78, 0)], .007, 7, step=.02)


@part
def keju(H):
    """A wedge of cheese with holes and some of it grated."""
    H.solid("Cheese", Polygon([(-.065, 0), (.065, 0), (.065, .065), (-.065, .045)]), (0, 0, .035), R, UP, .070, back=True); [H.lump("Mustard", (x, y, .0355), .018, .008, 0, 0, .3, 1, 0) for x, y in ((-.03, .02), (.02, .03), (.045, .015), (-.005, .042))]; [H.lump("Cheese", (-.03 + H.r.uniform(-.06, .06), .003, .075 + H.r.uniform(-.025, .025)), .016, .003, H.r.uniform(0, 3), 0, .8, i, 0) for i in range(26)]


@part
def mentega(H):
    """Butter on a dish, a slice cut off."""
    H.tray(0, 0, 0, .17, .10, .012); H.soft("Butter", (-.012, .032, 0), (.10, .044, .055), .004, .3); H.soft("Butter", (.050, .030, .004), (.010, .040, .055), .003, .3); H.quad("Butter", (.057, .010, .03), (.072, .008, .03), (.072, .008, -.025), (.057, .010, -.025), both=True)


@part
def botol_minyak(H, s=1.):
    H.botol_sirup("Oil", s)


@part
def selai(H, mat="Choc", lid="White", words="COKLAT", h=.10):
    """A jar of spread with our own label."""
    H.kaleng("selai " + words, (words,), (246, 238, 218), dict(COKLAT=(110, 62, 34), PANDAN=(70, 130, 60)).get(words, (170, 60, 40)), .034, h, mat); H.lathe(lid, (0, h - .002, 0), [(0, .033), (.018, .033), (.019, 0)], 22)


@part
def daun_bawang(H, n=16, l=.30):
    """Spring onions leaning in a steel tub."""
    H.tub("Steel", 0, 0, 0, .19, .12, .09, .85, .002)
    for i in range(n):
        x, z = H.r.uniform(-.06, .06), H.r.uniform(-.035, .035); e = np.array([-.10 + H.r.uniform(-.05, .05), l * .8, H.r.uniform(-.04, .04)]); p = np.array([x, .01, z]); H.rod("Sheet", p, p + e * .3, .0045, 6); H.bent("Scallion" if i % 3 else "Leaf", [p + e * .3, p + e * .7, p + e + [0, -.01, 0]], .004, 5, step=.1)


@part
def kotak_martabak(H, n=1, w=.23, d=.17, h=.052, words=("MARTABAK", "LUMAYAN"), mat="Card"):
    """Take-away boxes one on the other."""
    def draw():
        im = image((196, 152, 100), noise(256, (20, .03), (1.5, .03), seed=2)).resize((460, 340)); q = ImageDraw.Draw(im); q.ellipse((95, 70, 365, 270), outline=(176, 50, 36), width=7); q.ellipse((110, 82, 350, 258), outline=(176, 50, 36), width=3); [q.text((230, 150 + i * 46), t, (176, 50, 36), f_(min(46, int(330 / len(t)))), "mm") for i, t in enumerate(words)]; return im
    for i in range(n):
        with H.at(H.r.uniform(-.004, .004), i * (h + .002), H.r.uniform(-.004, .004), H.r.uniform(-3, 3), solid=False):
            H.box(mat, -w / 2, w / 2, 0, h, -d / 2, d / 2); H.box(mat, -w / 2 - .003, w / 2 + .003, h - .024, h, d / 2, d / 2 + .003); H.box("Brown", -.014, .014, h - .026, h - .010, d / 2 + .003, d / 2 + .0036)
            if i == n - 1:
                H.pic("dus " + words[0], draw, (-w / 2, h + .0008, d / 2), R, w, d, B)


@part
def kertas(H, n=7, w=.26, d=.22, mat="Paper"):
    """Loose wrapping sheets in a pile."""
    for i in range(n):
        with H.at(H.r.uniform(-.008, .008), i * .003, H.r.uniform(-.008, .008), H.r.uniform(-14, 14), solid=False):
            H.box(mat, -w / 2, w / 2, 0, .0022, -d / 2, d / 2)


@part
def bungkus_kertas(H, w=.24, d=.18, n=3):
    """Brown paper wrappers, folded and stacked."""
    for i in range(n):
        with H.at(0, i * .016, 0, H.r.uniform(-4, 4), solid=False):
            H.soft("Paper", (0, .008, 0), (w, .015, d), .005, .4)
    y = n * .016 + .0006; [H.quad("Paper", (a, y, b), (0, y + .006, .02), (c, y, e), (c, y, e), both=True) for a, b, c, e in ((-w / 2, d / 2, w / 2, d / 2), (w / 2, -d / 2, -w / 2, -d / 2))]


@part
def kuas(H, l=.20, mat="Steel"):
    """A flat brush for butter."""
    H.beam("Oak", (.05, .009, 0), (l, .009, 0), .014, .022); H.box("Steel", .02, .055, .001, .017, -.019, .019); H.box("Cream", -.03, .02, .003, .014, -.018, .018)


@part
def peti_tusuk(H):
    """A small wooden box of skewers."""
    for a in ((-.09, .09, 0, .006, -.05, .05), (-.09, .09, 0, .05, .044, .05), (-.09, .09, 0, .05, -.05, -.044), (-.09, -.084, 0, .05, -.05, .05), (.084, .09, 0, .05, -.05, .05)):
        H.box("Pale", *a)
    for i in range(46):
        x, z = H.r.uniform(-.078, .02), H.r.uniform(-.038, .038); H.rod("Panel" if i % 4 else "Pale", (x, .012 + (i % 5) * .007, z), (x + .15 + H.r.uniform(-.01, .01), .034 + (i % 5) * .009 + .02, z + H.r.uniform(-.006, .006)), .0014, 4)


@part
def ikat_bilah(H, n=16, l=.22):
    """Split bamboo clamps tied together."""
    for i in range(n):
        x = (i % 6 - 2.5) * .013; H.beam("Pale", (-l / 2 + H.r.uniform(-.006, .006), .005 + (i // 6) * .009, x), (l / 2 + H.r.uniform(-.006, .006), .005 + (i // 6) * .009, x + H.r.uniform(-.004, .004)), .008, .011)
    H.box("Rope", -.008, .008, -.0005, .031, -.043, .043)


@part
def sepeda(H, mat="Black", load=False, basket=False, stand=True):
    """An old gentleman's bicycle along x, its front wheel to +x; the wheels are on nodes of their own."""
    H.wheel("RodaBelakang", -.52, 0, .33, 1, 28); H.wheel("RodaDepan", .54, 0, .33, 1, 28); b, s, h = np.array([-.08, .29, 0]), np.array([-.24, .78, 0]), np.array([.36, .86, 0])
    for p, q, r in ((b, s, .014), (b, h - [.0, .10, 0], .015), (s - [-.02, .06, 0], h, .014), (h - [.012, -.10, 0], h + [.028, -.14, 0], .017)):
        H.rod(mat, p, q, r, 10)
    for z in (-.05, .05):
        H.rod(mat, (-.52, .33, z), (*b[:2], z * .5), .009, 7); H.rod(mat, (-.52, .33, z), (*(s - [-.02, .06, 0])[:2], z * .4), .008, 7); H.bent(mat, [(.385, .74, z * .7), (.43, .60, z), (.54, .33, z)], .010, 7); H.rod("Steel", (-.52, .33, z * 1.4), (-.62, .70, z * 1.6), .006, 6)
    for x in (-.52, .54):
        t = np.linspace(.15, np.pi * .92, 15); H.bent(mat, np.stack([x + .365 * np.cos(t), .33 + .365 * np.sin(t), 0 * t], 1), .020, 7, flat=.35, up=F, step=.06)
    H.rod("Chrome", s, s + [-.02, .10, 0], .011, 8); H.soft("Brown", (-.27, .905, 0), (.25, .050, .15), .022, .3); 
    H.bent("Chrome", [(.19, 1.02, -.27), (.30, 1.05, -.24), (.37, 1.02, -.10), (.35, .98, 0), (.37, 1.02, .10), (.30, 1.05, .24), (.19, 1.02, .27)], .011, 8); [H.rod("Black", (.19, 1.02, z * .27), (.28, 1.045, z * .25), .017, 9) for z in (-1, 1)]
    H.turned("Steel", (*b[:2], -.04), F, [(0, .02), (.08, .02)], 12); H.turned("Steel", (*b[:2], .042), F, [(0, .070), (.004, .070), (.004, 0)], 26)
    for e in (-1, 1):
        p = b + [e * .10, e * -.12, e * .075]; H.rod("Steel", b + [0, 0, e * .055], p, .008, 7); H.box("Black", p[0] - .045, p[0] + .045, p[1] - .01, p[1] + .01, p[2] - .02 + e * .03, p[2] + .02 + e * .03)
    H.box("Steel", -.72, -.34, .705, .715, -.075, -.060); H.box("Steel", -.72, -.34, .705, .715, .060, .075); [H.box("Steel", x, x + .015, .705, .714, -.07, .07) for x in (-.72, -.60, -.48, -.36)]; H.turned("Lamp", (.42, .80, 0), R, [(0, .035), (.02, .036), (.022, 0)], 18); H.turned("Steel", (.38, .80, 0), R, [(0, 0), (.01, .025), (.04, .037)], 18)
    if stand:
        H.rod("Steel", (-.10, .27, .04), (-.02, .0, .20), .009, 7)
    if load:
        H.soft("Burlap", (-.53, .80, 0), (.32, .16, .30), .035, .5); H.soft("Card", (-.53, .935, 0), (.26, .11, .22), .015, .5); t = np.linspace(0, 2 * np.pi, 4); [H.bent("Rope", [(-.53 + d_, .71, -.155), (-.53 + d_, .99, -.115), (-.53 + d_, .995, .115), (-.53 + d_, .71, .155)], .006, 5, step=.05) for d_ in (-.05, .06)]
    H.block(-.85, .88, -.12, .12, 1.0)
