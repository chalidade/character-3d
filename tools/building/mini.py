"""Six minimarkets of two made-up chains: by the road, on a corner with a cafe, and in a two-storey shophouse. python3 mini.py out-folder [name...]"""
import sys
from warung import *
from usaha import *
from umum import Public as _Umum

ALL = {}
shop = lambda name, kind="building": (lambda fn: ALL.setdefault(name, (fn, kind)))
Lapak.bush = _Umum.bush
LOOK["Tembok"] = lambda M, n: M(n, image=stained((222, 214, 196), 21, amount=.35), rough=.92)
LOOK["Tembok2"] = lambda M, n: M(n, image=stained((196, 192, 182), 22, amount=.4), rough=.92)
LOOK["Aspal"] = lambda M, n: M(n, image=stained((108, 110, 114), 24, amount=.3), rough=.95)
LOOK["Paving"] = lambda M, n: M(n, image=tiles((182, 180, 174), cols=4, rows=4), rough=.9)
LOOK["Ubin"] = lambda M, n: M(n, image=tiles((226, 226, 222), cols=2, rows=2), rough=.25, coat=.3)
LOOK["SengLangit"] = lambda M, n: M(n, image=paint((146, 188, 208), 7, .2), rough=.45, metal=.15, double=True)
LOOK["MerahM"] = lambda M, n: M(n, lin((206, 44, 46)), .45, coat=.15)
LOOK["KuningM"] = lambda M, n: M(n, lin((244, 190, 50)), .45, coat=.15)
LOOK["BiruM"] = lambda M, n: M(n, lin((40, 96, 176)), .45, coat=.15)
LOOK["PutihM"] = lambda M, n: M(n, lin((244, 243, 238)), .5)
LOOK["Kosen"] = lambda M, n: M(n, lin((112, 118, 126)), .4, .5)
LOOK["Garis"] = lambda M, n: M(n, lin((228, 226, 218)), .85)
LOOK["Dek"] = lambda M, n: M(n, image=wood((178, 134, 92), seed=15), rough=.7)
LOOK["Lapis"] = lambda M, n: M(n, image=wood((168, 116, 72), seed=16), rough=.65)
LOOK["BataM"] = lambda M, n: M(n, image=bricks((150, 82, 60), (168, 152, 138), 1024, 12, 36, 5), rough=.92)
LOOK["Gelombang"] = lambda M, n: M(n, lin((58, 62, 68)), .5, .3, double=True)
LOOK["Pink"] = lambda M, n: M(n, lin((222, 92, 126)), .4, coat=.3)
LOOK["Krem3"] = lambda M, n: M(n, lin((232, 218, 188)), .8, double=True)
LOOK["ToskaTua"] = lambda M, n: M(n, image=paint((92, 128, 112), 8, .3), rough=.7)
CHAIN = dict(
    merah=dict(name="SEBELAH MART", mini="SEBELAH", bands=(("KuningM", .20), ("MerahM", .80)), ink=(206, 44, 46), back=(250, 249, 244), chairs=("Red", "Yellow"), bins=("Dark", "Yellow"), atm="Baja", cafe="SEBELAH EXPRESS - KAFE"),
    biru=dict(name="SEBERANG MART", mini="SEBERANG", bands=(("KuningM", .30), ("MerahM", .35), ("BiruM", .35)), ink=(30, 84, 168), back=(250, 249, 244), chairs=("Red", "Blue"), bins=("Blue", "Yellow"), atm="BiruM", cafe="SEBERANG POINT"))


# --- things that stand at a minimarket ----------------------------------------------------------------------------------------------------------------
def _promo(i):
    a, b, c, d, g = (("PROMO", "AKHIR", "PEKAN", (206, 44, 46), (255, 214, 70)), ("BELI 2", "GRATIS", "1", (240, 180, 40), (206, 44, 46)), ("ES KOPI", "SUSU", "10 RIBU", (120, 78, 50), (250, 232, 200)), ("PULSA", "TOKEN", "TAGIHAN", (36, 92, 176), (255, 255, 255)))[i]
    im = Image.new("RGB", (360, 500), d); q = ImageDraw.Draw(im); q.ellipse((-80, 250, 440, 640), fill=tuple(int(v * .82) for v in d)); s = 74
    for j, t in enumerate((a, b, c)):
        k = s
        while q.textlength(t, pt(k, BLACK)) > 310:
            k -= 4
        q.text((180, 70 + j * 84), t, g, pt(k, BLACK), "mm")
    if i == 2:
        q.polygon([(130, 320), (230, 320), (215, 470), (145, 470)], fill=(236, 206, 166)); q.polygon([(134, 360), (226, 360), (215, 470), (145, 470)], fill=(150, 96, 58)); q.line((200, 320, 220, 280), fill=(206, 44, 46), width=9)
    elif i == 3:
        q.rounded_rectangle((130, 310, 230, 476), 16, fill=(30, 34, 40)); q.rectangle((142, 330, 218, 450), fill=(180, 220, 246)); q.polygon([(186, 340), (160, 396), (180, 396), (172, 440), (202, 380), (182, 380)], fill=(244, 190, 50))
    else:
        for j, c_ in enumerate(((244, 120, 40), (80, 160, 90), (70, 130, 200))):
            x = 76 + j * 74; q.rounded_rectangle((x, 330 + j % 2 * 16, x + 62, 470), 8, fill=c_, outline=(255, 255, 255), width=4); q.rectangle((x + 8, 380, x + 54, 412), fill=(255, 250, 236))
    return im


@part
def krat(H, mat="Red", w=.42, d=.31, h=.27):
    """A plastic crate with slots in its sides, seen empty."""
    t = .014
    for y0, y1 in ((0, .07), (.11, .16), (.20, h)):
        H.box(mat, -w / 2, w / 2, y0, y1, d / 2 - t, d / 2); H.box(mat, -w / 2, w / 2, y0, y1, -d / 2, -d / 2 + t); H.box(mat, -w / 2, -w / 2 + t, y0, y1, -d / 2 + t, d / 2 - t); H.box(mat, w / 2 - t, w / 2, y0, y1, -d / 2 + t, d / 2 - t)
    [H.box(mat, x - .02, x + .02, .0, h, z - .004, z + .004) for x in np.linspace(-w / 2 + .02, w / 2 - .02, 4) for z in (-d / 2 + .003, d / 2 - .003)]; H.box("Dark", -w / 2 + t, w / 2 - t, .02, .03, -d / 2 + t, d / 2 - t); H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def kardus(H, w=.46, d=.36, h=.34):
    """A shut cardboard box with tape."""
    H.box("Card", -w / 2, w / 2, 0, h, -d / 2, d / 2, 1, .4); H.box("Beige", -w / 2 - .001, w / 2 + .001, h - .001, h + .002, -.028, .028); [H.box("Beige", s * w / 2 - .002, s * w / 2 + .002, h - .09, h, -.028, .028) for s in (-1, 1)]; H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def promo(H, i, w=.50):
    """A poster behind glass, its middle at the origin."""
    H.pic(f"promo {i}", lambda: _promo(i), (-w / 2, -w * .69, 0), R, w, w * 1.39)


@part
def mesin_atm(H, mat="Baja"):
    """A cash machine of a bank that does not exist."""
    w = .34; prof = [(0, 0), (.56, 0), (.56, .74), (.46, .84), (.42, .98), (.31, 1.32), (.31, 1.40), (.46, 1.46), (.46, 1.66), (0, 1.66)]; H.solid("Ash", Polygon([(-a, b) for a, b in prof]), (-w, 0, 0), B, UP, 2 * w, mat, back=True)
    H.box(mat, -w - .012, w + .012, 1.46, 1.70, 0, .475); H.box(mat, -w - .012, w + .012, 0, .16, 0, .575); H.pic("nama bank", lambda: nama("BANK CELENGAN", None, w=560, h=150, back=(28, 78, 160), ink=(255, 226, 120), rule=False), (-.31, 1.49, .4775), R, .62, .17, glow=.8)
    def draw():
        im = Image.new("RGB", (480, 420), (20, 66, 140)); q = ImageDraw.Draw(im); [q.text((240, y), t, c, pt(s), "mm") for y, t, c, s in ((70, "SELAMAT DATANG", (255, 220, 120), 44), (170, "Saldo Anda", (230, 240, 250), 42), (240, "Rp 12.500", (255, 255, 255), 66), (340, "Semangat, ya!", (180, 214, 250), 40))]; return im
    s = np.array([0, .34, -.11]); s = s / np.linalg.norm(s); H.pic("layar ATM", draw, np.array([-.20, 1.00, .4185]), R, .40, .30, s, glow=.8); k = np.array([0, .10, -.10]) / np.hypot(.1, .1); n = np.cross(R, k)
    for i in range(4):
        for j in range(3):
            c = np.array([-.10 + j * .055, .745, .558]) + k * (.012 + i * .030) + n * .004; H.quad("PutihM", c, c + np.array(R) * .042, c + np.array(R) * .042 + k * .022, c + k * .022)
    H.box("Black", .12, .26, .60, .64, .56, .568); H.box("Black", -.22, .22, .38, .45, .56, .568); H.block(-w, w, 0, .57, 1.7)


@part
def bilik_atm(H):
    """The glass booth round it."""
    w, d, h = .62, 1.25, 2.45; H.box("Slab", -w, w, 0, .06, 0, d); H.box("BiruM", -w - .03, w + .03, h - .40, h, 0, d + .03); H.box("PutihM", -w - .035, w + .035, h - .46, h - .40, 0, d + .035)
    for o, a, l, k in (((-w + .2, h - .36, d + .035), R, 2 * w - .4, "depan"), ((-w - .035, h - .36, .25), F, .75, "samping"), ((w + .035, h - .36, 1.0), B, .75, "samping")):
        H.pic(f"ATM {k}", lambda: nama("ATM", None, w=600 if k == "depan" else 540, h=230, back=(40, 96, 176), ink=(255, 255, 255), rule=False), o, a, l, .32, glow=.7)
    for x in (-w, w - .05):
        for z in (0, d - .05):
            H.box("BiruM", x, x + .05, .06, h - .4, z, z + .05)
    [H.sheet("Glass", rect(0, 0, d - .1, h - .5), (x, .06, .05), F, UP) for x in (-w + .025, w - .025)]; H.box("Kosen", -w + .05, -w + .30, .06, h - .46, d - .035, d - .015); H.sheet("Glass", rect(0, 0, .85, h - .5), (-w + .32, .06, d - .025), R, UP); H.rod("Steel", (-w + .40, .9, d + .02), (-w + .40, 1.5, d + .02), .012, 8)
    with H.at(0, .06, .06):
        H.mesin_atm("BiruM")
    [H.block(x, x + .05, 0, d, h) for x in (-w, w - .05)]


@part
def kulkas_es(H, w=1.35, h=.86, d=.68):
    """A chest freezer full of ice cream."""
    H.solid("Pink", rect(-w / 2, -d / 2, w / 2, d / 2).buffer(-.05).buffer(.05), (0, .05, 0), R, B, h - .13); H.box("Dark", -w / 2 + .04, w / 2 - .04, 0, .05, -d / 2 + .04, d / 2 - .04); H.solid("PutihM", rect(-w / 2 - .01, -d / 2 - .01, w / 2 + .01, d / 2 + .01).buffer(-.05).buffer(.05).difference(rect(-w / 2 + .06, -d / 2 + .06, w / 2 - .06, d / 2 - .06)), (0, h - .08, 0), R, B, .08, back=True)
    H.box("LightGrey", -w / 2 + .06, w / 2 - .06, h - .078, h - .074, -d / 2 + .06, d / 2 - .06); cols = ("Pink", "KuningM", "BiruM", "MerahM", "PutihM", "Green")
    for i in range(9):
        for j in range(4):
            x, z = -w / 2 + .13 + i * (w - .26) / 8, -d / 2 + .13 + j * (d - .26) / 3; H.box(cols[(i // 2 + j) % 6], x - .055, x + .055, h - .074, h - .045 + .008 * ((i + j) % 3), z - .05, z + .05)
    [H.sheet("Clear", rect(x0, -d / 2 + .05, x1, d / 2 - .05), (0, y, 0), R, B) for x0, x1, y in ((-w / 2 + .05, .04, h - .020), (-.04, w / 2 - .05, h - .008))]; [H.box("Dark", x - .012, x + .012, h - .022, h + .002, -d / 2 + .05, d / 2 - .05) for x in (-.03, .03)]
    def draw():
        im = Image.new("RGB", (1000, 480), (232, 104, 138)); q = ImageDraw.Draw(im); q.ellipse((560, -160, 1240, 640), fill=(246, 168, 188)); q.text((40, 130), "ES KRIM", (255, 255, 255), pt(120, BLACK), "lm"); q.text((44, 250), "GEMBIRA", (255, 236, 120), pt(100, BLACK), "lm"); q.text((44, 350), "mulai 3 ribu", (255, 255, 255), pt(54), "lm")
        for x, c in ((700, (250, 240, 220)), (850, (140, 86, 60))):
            q.polygon([(x - 52, 230), (x + 52, 230), (x, 430)], fill=(226, 160, 84)); q.ellipse((x - 62, 110, x + 62, 240), fill=c); q.ellipse((x - 44, 60, x + 44, 150), fill=c)
        return im
    H.pic("es krim", draw, (-w / 2 + .10, .14, d / 2 + .003), R, w - .20, h - .32); H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def meja_teras(H, mats=("Red", "Yellow"), r=.36, n=2, payung=None, yaw=0., wood=False):
    """A round table on the terrace with chairs round it, and perhaps a parasol through its middle."""
    H.turned("Top" if wood else "PutihM", (0, .70, 0), UP, [(0, r * .98), (.004, r), (.026, r), (.030, r * .985), (.031, 0)], 32); H.lathe("Dark" if wood else "PutihM", (0, 0, 0), [(0, 0), (0, .22), (.015, .22), (.04, .05), (.10, .032), (.66, .032), (.70, .14)], 20); H.block(-.25, .25, -.25, .25, .73)
    for i in range(n):
        a = yaw + 2 * np.pi * i / n; x, z = np.sin(a) * (r + .34), np.cos(a) * (r + .34)
        if wood:
            H.chair(x, z, 0, (-np.sin(a), 0, -np.cos(a)))
        else:
            with H.at(x, 0, z, np.degrees(a) + 180):
                H.kursi_plastik(mats[i % len(mats)], 0.)
    if payung:
        H.payung_lapak(payung, 1.25, 2.45, 8, False, .42)


@part
def parkir(H, x0, x1, z0, z1, bays, stop=True, line=True):
    """Asphalt with bays, and a yellow and black wheel stop in each."""
    H.solid("Aspal", rect(x0, -z1, x1, -z0), (0, 0, 0), R, B, .02, tex=2.4, grid=.5)
    for x in np.linspace(*bays[:2], bays[2] + 1) if line else ():
        H.box("Garis", x - .05, x + .05, .02, .026, z0 + .35, z1 - .05)
    g = (bays[1] - bays[0]) / bays[2]
    for i in range(bays[2] if stop else 0):
        c = bays[0] + g * (i + .5); l = min(1.5, g * .68); m = 6
        for j in range(m):
            H.box("KuningM" if j % 2 else "Black", c - l / 2 + l * j / m, c - l / 2 + l * (j + 1) / m, .02, .13, z0 + .42, z0 + .56)


@part
def patok(H, h=.85):
    """A yellow bollard."""
    H.lathe("KuningM", (0, 0, 0), [(0, .075), (h * .62, .075)], 16); H.lathe("Black", (0, h * .62, 0), [(0, .0755), (h * .14, .0755)], 16); H.lathe("KuningM", (0, h * .76, 0), [(0, .075), (h * .20, .075), (h * .24, .05), (h * .245, 0)], 16); H.block(-.08, .08, -.08, .08, h)


@part
def bak_semak(H, l=1.6, d=.42, h=.42, mat="Lapis", seed=1, tall=.0):
    """A trough of clipped shrubs."""
    H.box(mat, -l / 2, l / 2, 0, h, -d / 2, d / 2); H.box("Dark", -l / 2 - .015, l / 2 + .015, h - .03, h + .005, -d / 2 - .015, d / 2 + .015); H.box("Soil", -l / 2 + .03, l / 2 - .03, h, h + .012, -d / 2 + .03, d / 2 - .03); k = max(1, round(l / .42))
    for i in range(k):
        H.bush(-l / 2 + l * (i + .5) / k, 0, h - .05, .23 + .02 * (i % 2), seed * 40 + i, 30)
    H.block(-l / 2, l / 2, -d / 2, d / 2, h + .2)


@part
def totem(H, c, words, sub="24 JAM", h=4.7):
    """A lit sign on a tall post, read from both sides."""
    H.rod("Kosen", (0, 0, 0), (0, h, 0), .075, 14); H.box("Slab", -.28, .28, 0, .10, -.28, .28); H.block(-.15, .15, -.15, .15, h); w = 1.62
    H.solid("Dark", rect(-w / 2, h - 1.0, w / 2, h).buffer(.06), (0, 0, -.12), R, UP, .24, back=True); H.solid("Dark", rect(-.55, h - 1.55, .55, h - 1.18).buffer(.04), (0, 0, -.09), R, UP, .18, back=True)
    def draw():
        im = Image.new("RGB", (810, 500), CHAIN[c]["back"]); q = ImageDraw.Draw(im); col = dict(KuningM=(244, 190, 50), MerahM=(206, 44, 46), BiruM=(40, 96, 176)); y = 500
        for m, v in CHAIN[c]["bands"]:
            t = int(150 * v); q.rectangle((0, y - t, 810, y), fill=col[m]); y -= t
        for j, t in enumerate(words):
            s = 170
            while q.textlength(t, pt(s, BLACK)) > 740:
                s -= 4
            q.text((405, 100 + j * 150), t, CHAIN[c]["ink"], pt(s, BLACK), "mm")
        return im
    for s, a in ((1, R), (-1, L)):
        H.pic(f"totem {c} {words[-1]}", draw, (-s * w / 2, h - 1.0, s * .123), a, w, 1.0, glow=.9); H.pic(f"24 jam {c}", lambda: nama(sub, None, w=520, h=170, back=(206, 44, 46), ink=(255, 255, 255), rule=False), (-s * .55, h - 1.55, s * .093), a, 1.10, .37, glow=.9)


@part
def pita(H, o, a, x0, x1, y0, y1, bands, z=.10, back="PutihM"):
    """A signboard along a wall in bands of colour with white between them; heights from the ground."""
    H.bar(back, o, a, x0, x1, y0, y1, -.0, z); h = y1 - y0; g = .045; u = h - g * (len(bands) + 1); y = y0 + g
    for m, k in bands:
        H.bar(m, o, a, x0 - .003, x1 + .003, y, y + u * k, .0, z + .006); y += u * k + g


@part
def merek(H, key, words, w, h, back=(250, 249, 244), ink=(206, 44, 46), sub=None, frame="PutihM", glow=.85):
    """The lit name of the shop, its middle at the origin."""
    def draw():
        n = 200; im = Image.new("RGB", (int(n * w / h), n), back); q = ImageDraw.Draw(im); s = int(n * (.52 if sub else .72))
        while q.textlength(words, pt(s, BLACK)) > im.width * .90:
            s -= 3
        q.text((im.width / 2, n * (.38 if sub else .5)), words, ink, pt(s, BLACK), "mm")
        if sub:
            s = 46
            while q.textlength(sub, pt(s)) > im.width * .9:
                s -= 2
            q.text((im.width / 2, n * .80), sub, ink, pt(s), "mm")
        return im
    H.box(frame, -w / 2 - .03, w / 2 + .03, -h / 2 - .03, h / 2 + .03, -.10, 0); H.pic(key, draw, (-w / 2, -h / 2, .003), R, w, h, glow=glow)


@part
def meja_kasir(H, w=1.9, front="PutihM", bands=()):
    """A checkout, its customers at +z."""
    H.box(front, -w / 2, w / 2, 0, .88, -.28, .24); H.box("Top", -w / 2 - .03, w / 2 + .03, .88, .92, -.32, .30); H.block(-w / 2, w / 2, -.3, .3, .92)
    for i, m in enumerate(bands):
        H.box(m, -w / 2 - .003, w / 2 + .003, .30 + i * .12, .40 + i * .12, .22, .246)
    with H.at(-w * .22, .92, 0, 180, solid=False):
        H.kasir()
    H.row((.10, .22), (w / 2 - .06, .22), (0, 0, 1), .92, .20, .14)


@part
def pojok_kopi(H, w=1.5):
    """A counter with a coffee machine, cups and a bread case."""
    H.box("Lapis", -w / 2, w / 2, 0, .86, 0, .58); H.box("Top", -w / 2 - .02, w / 2 + .02, .86, .90, 0, .62); H.block(-w / 2, w / 2, 0, .6, .9)
    with H.at(-w * .22, .90, .30, solid=False):
        H.mesin_kopi(.46)
    for i in range(3):
        with H.at(w * .06 + i * .10, .90, .20, solid=False):
            H.gelas_kopi(8, .040)
    with H.at(w * .33, .90, .32, solid=False):
        H.etalase(.40, .34, .36, 2, (nampan("Bread", 1), nampan("Pancake", 1)))


@part
def isi_toko(H, x0, x1, z0, z1, y, h, c, coffee=False, islands=2):
    """Everything inside: tiles, chillers along the back, shelves, a till by the front at the right, lights."""
    H.solid("Ubin", rect(x0, -z1, x1, -z0), (0, y, 0), R, B, .006, tex=1.2, grid=.8); w = x1 - x0; n = max(2, int((w * .55) / .72)); cx = x0 + .10
    H.chiller(cx, cx + n * .72, z0 + .02, y, 2.05, .60, 4); H.rack(cx + n * .72 + .12, x1 - .06, z0, z0 + .36, y, (0, 0, 1)); H.block(cx + n * .72 + .1, x1, z0, z0 + .36, y + 1.8)
    H.rack(x1 - .36, x1, z0 + .55, z1 - 2.0, y, (-1, 0, 0)); H.block(x1 - .36, x1, z0 + .5, z1 - 2.0, y + 1.8); a, b = z0 + 1.65, z1 - 2.15; xs = np.linspace(x0, x1 - .4, islands + 2)[1:-1] if islands > 1 else (x0 + w * .36,)
    for x in xs:
        H.island(x, a, b, y)
    with H.at(x1 - .95, y, z1 - 1.05, -90):
        H.meja_kasir(1.7, "PutihM", [m for m, _ in CHAIN[c]["bands"]])
    H.rack(x1 - .24, x1, z1 - 1.85, z1 - .25, y, (-1, 0, 0), (.9, 1.2, 1.5), 1.85)
    if coffee:
        with H.at(x0 + .02, y, (z0 + z1) / 2 - .4, 90):
            H.pojok_kopi(1.5)
    for x in np.linspace(x0, x1, 5)[1:-1]:
        H.box("PutihM", x - .10, x + .10, h - .06, h - .012, z0 + 1.0, z1 - .8); H.box("Lamp", x - .07, x + .07, h - .068, h - .06, z0 + 1.02, z1 - .82)


# --- the building -------------------------------------------------------------------------------------------------------------------------------------
def kotak(H, W, D, f, h, mat, front=(), left=(), right=(), back=(), top=.62, t=.14, frontmat=None, cap="Slab", roof=True, z0=0.):
    """Four walls round a room from the floor f to the ceiling h, a flat roof and a parapet `top` high. Holes along each wall as seen from outside."""
    X, Z = W / 2, D / 2; y = h - f; H.tembok(frontmat or mat, (-X, f, Z), R, W, y, front, t, "Inner"); H.tembok(mat, (X, f, -Z), L, W, y, back, t, "Inner"); H.tembok(mat, (-X, f, -Z + t), F, D - 2 * t, y, left, t, "Inner"); H.tembok(mat, (X, f, Z - t), B, D - 2 * t, y, right, t, "Inner")
    if roof:
        H.solid("Slab", rect(-X, -Z, X, Z), (0, h, 0), R, B, .10, tex=2., grid=.7); H.sheet("PutihM", rect(-X + t, -Z + t, X - t, Z - t), (0, h - .002, 0), R, F, 2., .8); q = .15; a, b = h + .10, h + top
        if top > .12:
            s = rect(-X, -Z, X, Z); H.solid(mat, s.difference(s.buffer(-q, join_style=2)), (0, a, 0), R, B, b - a, tex=1.6, grid=.6); s = s.buffer(.04, join_style=2); H.solid(cap, s.difference(s.buffer(-q - .08, join_style=2)), (0, b, 0), R, B, .06, tex=2., grid=.6, back=True)
    return X, Z


def depan_kaca(H, X, Z, f, spans, door, h, frame="Kosen", posters=()):
    """Glass in the front: windows (x0, x1) over a low sill, and a door between fixed panes; x from the middle."""
    o = (-X, f, Z)
    for a, b, y0 in spans:
        H.jendela(o, R, a + X, y0, b + X, h, max(1, round((b - a) / 1.0)), frame, .06, .16)
    a, b = door; m, r = (a + b) / 2, .84; dh = 2.18; g = lambda *q: H.bar(frame, o, R, *(q[0] + X, q[1] + X), *q[2:], -.10, -.03)
    for q in ((a, a + .06, 0, h), (b - .06, b, 0, h), (a, b, h - .06, h), (a, b, dh, dh + .06), (m - r - .06, m - r, 0, dh), (m + r, m + r + .06, 0, dh), (a, m - r, 0, .10), (m + r, b, 0, .10), (m - .03, m + .03, dh, h)):
        g(*q)
    [H.sheet("Glass", rect(*q), (0, f, Z - .065), R, UP) for q in ((a, dh, b, h), (a, 0, m - r, dh), (m + r, 0, b, dh))]; H.leaves(m - r + .003, m + r - .003, f, dh - .012, Z - .065, frame, "Steel"); H.block(a, m - r, Z - .12, Z, f + h); H.block(m + r, b, Z - .12, Z, f + h)
    H.pic("buka", lambda: nama("BUKA", "24 JAM", w=360, h=240, back=(206, 44, 46), ink=(255, 255, 255)), (m - r - .46 if m - r - a > .5 else a + .1, f + 1.3, Z - .055), R, .34, .23)
    for x, i in posters:
        with H.at(x, f + 1.42, Z - .045, solid=False):
            H.promo(i, .52)
    with H.at(m, f, Z + .55):
        H.keset(1.5, .7)


def dinding_belakang(H, X, Z, f, h, door=1.0, ladder=True):
    """The plain back: a steel door, vents, pipes, the meter and a ladder to the roof."""
    a, b = -door - .46, -door + .46; H.box("Baja", a, b, f + .01, f + 2.05, -Z - .03, -Z); H.box("Kosen", a - .05, b + .05, f + 2.05, f + 2.11, -Z - .045, -Z); [H.box("Kosen", x - .025, x + .025, f, f + 2.1, -Z - .045, -Z) for x in (a - .025, b + .025)]; H.rod("Steel", (a + .1, f + .95, -Z - .05), (a + .1, f + 1.12, -Z - .05), .012, 8)
    for x in (X * .30, -X * .66):
        H.box("Dark", x - .35, x + .35, h - .62, h - .36, -Z - .012, -Z); [H.box("Kosen", x - .36, x + .36, h - .61 + i * .055, h - .59 + i * .055, -Z - .035, -Z) for i in range(5)]
    H.bent("LightGrey", [(X * .62, f + .1, -Z - .05), (X * .62, h - .8, -Z - .05), (X * .62, h + .55, -Z - .05)], .035, 10, step=.4)
    with H.at(-X * .86, 1.35, -Z - .01, 180, solid=False):
        H.kotak_listrik(.26, .38)
    if ladder:
        for x in (X - .75, X - .35):
            H.bent("Kosen", [(x, f + .5, -Z - .16), (x, h + .85, -Z - .16), (x, h + 1.15, -Z + .02), (x, h + .85, -Z + .24), (x, h + .1, -Z + .26)], .018, 7, step=.3)
        [H.rod("Kosen", (X - .75, y, -Z - .16), (X - .35, y, -Z - .16), .012, 6) for y in np.arange(f + .6, h + .8, .32)]


def ac_atap(H, x, z, y, yaw=0):
    with H.at(x, y, z, yaw, 1.25, solid=False):
        H.ac_luar(); [H.box("Slab", a - .06, a + .06, -.10, -.01, 0, .34) for a in (-.26, .26)]


# --- by the road ----------------------------------------------------------------------------------------------------------------------------------------
def pinggir(H, c):
    C = CHAIN[c]; W, D, f, h = 9.6, 7.4, .15, 3.45; X, Z = W / 2, D / 2; pave = 1.75; w, sp = 2.62, ((-4.35, -1.62, .32), (1.62, 4.35, .32)); door = (-1.36, 1.36); wh = 2.55
    H.lantai(-X - .55, X + .55, -Z - .75, Z + pave, f, "Paving"); H.parkir(-X - .55, X + .55, Z + pave, Z + pave + 3.9, (-X - .35, X + .35, 5))
    side = (4.35, 0, 6.55, 2.35); kotak(H, W, D, f, h, "Tembok", [(a + X, y, b + X, wh) for a, b, y in sp] + [(door[0] + X, 0, door[1] + X, wh)], (side,), top=.72); depan_kaca(H, X, Z, f, sp, door, wh, "Kosen", ((-3.9, 0), (-3.0, 2), (-2.1, 1), (2.1, 3), (3.0, 1), (3.9, 0)))
    o = (-X, f, -Z + .14); H.jendela(o, F, *side, 3, "Kosen", .06, .18)
    for x0, x1 in ((side[0] + .05, side[2] - .05),):
        [H.bar(m, o, F, x0, x1, .52 + i * .13, .65 + i * .13, -.056, -.052) for i, (m, _) in enumerate(C["bands"])]
    for a, b, _ in sp:
        [H.box(m, a + .05, b - .05, f + .40 + i * .13, f + .53 + i * .13, Z - .052, Z - .048) for i, (m, _) in enumerate(C["bands"])]
    # the striped board turns the corner and ends on both sides
    y0, y1 = 3.12, 4.24; H.pita((-X, 0, Z), R, -.16, W + .16, y0, y1, C["bands"], .16); H.pita((-X, 0, Z - 2.0), F, 0, 2.0, y0, y1, C["bands"], .16); H.pita((X, 0, Z), B, 0, 2.0, y0, y1, C["bands"], .16)
    with H.at(0, (y0 + y1) / 2 + .02, Z + .30, solid=False):
        H.merek(f"merek {c}", C["name"], 3.5, .78, C["back"], C["ink"])
    H.kanopi((-X - .1, 3.06, Z + .02), R, W + .2, 1.45, .42, "SengLangit", "Kosen", 6, .0)
    with H.at(0, 2.58, Z + 1.42, solid=False):
        H.spanduk(f"spanduk {c}", "BELANJA HEMAT TIAP HARI", 2.6, .42, (206, 44, 46), (255, 236, 130), .03)
    H.isi_toko(-X + .14, X - .14, -Z + .14, Z - .14, f, h, c)
    with H.at(-X, 2.55, -2.35, -90, 1.15, solid=False):
        H.ac_luar()
    with H.at(-X, 2.55, -1.15, -90, 1.15, solid=False):
        H.ac_luar()
    [H.bent("LightGrey", [(-X - .05, 2.62, z), (-X - .05, h + .5, z)], .022, 7, step=.4) for z in (-2.85, -.62)]
    ac_atap(H, 1.4, -.8, h + .22); dinding_belakang(H, X, Z, f, h)
    if c == "merah":
        with H.at(-X - .02, f + .02, -1.9, -90, 1.2):
            H.ac_luar()
        with H.at(-X - .30, f, -.75):
            H.galon()
        with H.at(-X - .30, f, -.42):
            H.galon()
        with H.at(-3.2, f, Z + .62):
            H.kulkas_es(1.5)
        with H.at(2.75, f, Z + .95):
            H.meja_teras(C["chairs"], .34, 2, None, 1.3)
        with H.at(4.25, f, Z + .06):
            H.mesin_atm("Baja")
    else:
        with H.at(-3.3, f, Z + .95):
            H.meja_teras(C["chairs"], .34, 2, None, 1.4)
        for x, m in ((2.15, "Blue"), (2.68, "Yellow")):
            with H.at(x, f, Z + .42):
                H.bak_sampah(m, .92)
        with H.at(4.1, f, Z + .03):
            H.bilik_atm()
    with H.at(-X - .28, f, -Z + .45):                             # a low lean-to at the back corner
        H.box("Tembok2", -.26, .24, 0, 1.75, -.55, .55); H.box("Slab", -.30, .27, 1.75, 1.81, -.6, .6); H.block(-.26, .24, -.55, .55, 1.8)
    return (0, 0, Z + 4.0)


# --- on a corner, with a cafe ---------------------------------------------------------------------------------------------------------------------------
def dek(H, x0, x1, z0, z1, y, f=.15):
    """A deck of boards over the floor."""
    n = max(2, round((z1 - z0) / .16)); g = (z1 - z0) / n; [H.box("Dek", x0, x1, f - .02, y, z0 + i * g + .004, z0 + (i + 1) * g - .004) for i in range(n)]; H.floor(x0, x1, z0, z1, y)


def pojok_kafe(H, c):
    C = CHAIN[c]; red = c == "merah"; W, D, f, h = 9.2, 6.4, .15, 3.35; X, Z = W / 2, D / 2; pave = 2.55; side = 3.1 if red else 1.0; wh = 2.85
    x0, x1 = -X - side, X + 1.35; H.lantai(x0, x1, -Z - .7, Z + pave, f, "Paving"); H.parkir(x0, x1, Z + pave, Z + pave + 3.9, ((-X + .2) if red else -X + 1.1, x1 - .2, 4 if red else 4))
    sp = ((-4.45, -1.55, .12), (1.55, 4.45, .12)); door = (-1.42, 1.42); body = "Tembok" if not red else "Tembok2"; hole = (3.55, .12, 6.0, wh) if red else (3.9, .12, 6.0, wh)
    lt = [hole] if red else [hole, (1.95, .95, 3.05, 1.95)]; kotak(H, W, D, f, h, body, [(a + X, y, b + X, wh) for a, b, y in sp] + [(door[0] + X, 0, door[1] + X, wh)], lt, (((.12, .12, 2.2, wh)),), top=.10, frontmat="Hitam2")
    depan_kaca(H, X, Z, f, sp, door, wh, "Hitam3"); o = (-X, f, -Z + .14); H.jendela(o, F, *hole, 2, "Hitam3", .06, .18); H.jendela((X, f, Z - .14), B, .12, .12, 2.2, wh, 2, "Hitam3", .06, .18)
    H.isi_toko(-X + .14, X - .14, -Z + .14, Z - .14, f, h, c, True, 2); dinding_belakang(H, X, Z, f, h, 1.0, False); ac_atap(H, -2.6, -1.6, h + .22); ac_atap(H, 1.6, -.9, h + .22)
    for x in (-X + .02, -1.49, 1.49, X - .02):
        H.box("Hitam2", x - .09, x + .09, f, h, Z, Z + .10)
    if red:
        H.bar("BataM", (-X, 0, -Z), F, .0, 3.62, f, h, 0, .05); y0, y1 = h - .02, h + 1.0; e = .22; s = rect(-X, -Z, X, Z); H.solid("KuningM", s.buffer(e, join_style=2).difference(s.buffer(-.12, join_style=2)), (0, y0, 0), R, B, .20, back=True, grid=.8); H.solid("MerahM", s.buffer(e, join_style=2).difference(s.buffer(-.12, join_style=2)), (0, y0 + .20, 0), R, B, y1 - y0 - .20, back=True, grid=.8); s = s.buffer(e + .03, join_style=2); H.solid("Hitam2", s.difference(s.buffer(-.42, join_style=2)), (0, y1, 0), R, B, .06, back=True, grid=.8)
        with H.at(-.2, (y0 + y1) / 2 + .10, Z + e + .015, solid=False):
            H.merek("merek express", C["cafe"], 5.6, .58, (206, 44, 46), (255, 246, 226), frame="MerahM")
        H.box("Hitam2", -X - .3, X + .9, h - .14, h - .03, Z, Z + 1.15)
        # the deck at the left under a cloth roof
        dek(H, x0 + .1, -X - .06, -Z + .3, Z + pave - .05, f + .09); dek(H, -X - .06, X + .1, Z + .02, Z + 1.75, f + .09); cx = -X - 2.75
        for z in (-Z + .55, 0, Z - .25):
            H.box("Hitam2", cx - .05, cx + .05, f, 2.62, z - .05, z + .05); H.beam("Hitam2", (cx, 2.62, z), (-X, 3.02, z), .07, .09); H.block(cx - .05, cx + .05, z - .05, z + .05, 2.6)
        H.box("Hitam2", cx - .05, cx + .05, 2.56, 2.66, -Z + .4, Z - .1); H.terpal([[(cx - .2 + (2.95) * u, 2.68 + .42 * u, z) for u in np.linspace(0, 1, 6)][::-1] for z in np.linspace(-Z + .35, Z + .0, 7)], "Krem3", 1., .03, 3)
        for x, z, k in ((-X - 1.35, -.9, 1.1), (-X - 1.75, 1.55, .3), (-X - 1.0, Z + 1.35, 2.0)):
            with H.at(x, f + .09, z):
                H.meja_teras(("Red", "Yellow"), .38, 2, ("MerahM", "KuningM") if z > 0 else None, k)
        for z in (-1.7, .1, 1.9):
            with H.at(x0 + .32, f + .09, z, 90):
                H.bak_semak(1.65, .42, .42, "Lapis", int(z * 10) + 30)
        with H.at(-X - 1.75, f + .09, Z + pave - .32):
            H.bak_semak(1.9, .42, .42, "Lapis", 9)
        for x, k in ((-1.95, 1.2), (3.05, 1.7)):
            with H.at(x - 1.0, f + .09, Z + .98):
                H.meja_teras(C["chairs"], .34, 2, None, k)
        for x, m in ((-X + .32, "Dark"), (-X + .86, "Dark")):
            with H.at(x, f + .09, Z + .42):
                H.bak_sampah(m, .86)
        with H.at(X + .55, f, Z + .28):
            H.mesin_atm("Baja")
        for i, m in enumerate(("Red", "Blue")):
            with H.at(X + .32, f + .28 * i, Z - .45):
                H.krat(m)
        z = Z + pave
        box = rect(x0 + .25, -z - 3.6, -X - .05, -z - .55)                 # the hatched corner
        for i in range(14):
            u = x0 - 3.2 + i * .55; s = Polygon([(u, -z - 3.6), (u + .10, -z - 3.6), (u + 3.15, -z - .55), (u + 3.05, -z - .55)]).intersection(box)
            if s.area > .01:
                H.solid("Garis", s, (0, .02, 0), R, B, .006)
        for x, zz in ((x0 + .35, z + .25), (x0 + 1.1, z + .25), (X + 1.1, Z + 1.9)):
            with H.at(x, f if zz < z else .02, zz):
                H.patok()
    else:
        # dark ribbed box over the left half, timber along the right
        y0 = h - .06; a, b = -X - .16, .55; H.box("Gelombang", a, b, y0, h + 1.12, Z - 2.6, Z + .30); H.ribbed("Gelombang", (a, y0, Z + .302), R, UP, b - a, 1.18, ZIG, .14, 1., step=.4); H.ribbed("Gelombang", (a - .002, y0, Z - 2.6), F, UP, 2.9, 1.18, ZIG, .14, 1., step=.4); H.box("Hitam2", a - .04, b + .04, h + 1.12, h + 1.17, Z - 2.64, Z + .34)
        H.box("Tembok2", -X, X, h, h + .62, -Z, -Z + .15); H.box("Tembok2", -X, -X + .15, h, h + .62, -Z + .15, Z - 2.6); H.box("Lapis", b, X + .10, y0, h + .80, Z - .10, Z + .16); H.box("Lapis", X - .10, X + .10, y0, h + .80, -Z, Z - .10); [H.box("Teak", b, X + .102, y, y + .014, Z + .155, Z + .163) for y in np.arange(y0 + .12, h + .8, .115)]; [H.box("Teak", X + .095, X + .103, y, y + .014, -Z, Z + .1) for y in np.arange(y0 + .12, h + .8, .115)]; H.box("Hitam2", b, X + .16, h + .80, h + .85, Z - .16, Z + .22); H.box("Hitam2", X - .16, X + .16, h + .80, h + .85, -Z - .04, Z - .16); H.box("Slab", -X - .04, X, h + .62, h + .67, -Z - .04, -Z + .19)
        with H.at((a + b) / 2, h + .55, Z + .40, solid=False):
            H.merek("merek point", C["cafe"], 4.0, .92, (46, 49, 54), (250, 248, 240), "MINIMARKET & KAFE", "Hitam2")
        H.box("Hitam2", b, X + .75, h - .16, h - .05, Z, Z + 1.05); H.box("Lapis", b, X + .75, h - .165, h - .16, Z + .02, Z + 1.03)
        H.bar("Lapis", (-X, 0, -Z), F, 1.35, 4.02, f, 1.10, 0, .05); H.bar("Lapis", (-X, 0, -Z), F, 1.35, 4.02, 2.10, h - .05, 0, .05); [H.bar("Lapis", (-X, 0, -Z), F, p, q, 1.10, 2.10, 0, .05) for p, q in ((1.35, 2.09), (3.19, 4.02))]                                    # the window where cars are served
        H.jendela(o, F, 1.95, .95, 3.05, 1.95, 2, "Hitam3", .04); H.box("Steel", -X - .32, -X + .02, 1.07, 1.10, -Z + 2.0, -Z + 3.2)
        lx = x0 - 3.1; H.solid("Aspal", rect(lx, -Z - pave, x0, Z + .7), (0, 0, 0), R, B, .02, tex=2.4, grid=.5); z = Z + pave; H.solid("Aspal", rect(lx, -z - 3.9, x0, -z), (0, 0, 0), R, B, .02, tex=2.4, grid=.5)
        H.solid("Garis", Polygon([(-.09, -1.0), (.09, -1.0), (.09, .1), (.30, .1), (0, .75), (-.30, .1), (-.09, .1)]), ((lx + x0) / 2, .02, Z + 1.6), R, B, .006); H.solid("Garis", Polygon([(-.09, -1.0), (.09, -1.0), (.09, .1), (.30, .1), (0, .75), (-.30, .1), (-.09, .1)]), ((lx + x0) / 2, .02, -.6), R, B, .006)
        cz0, cz1 = -Z + 1.0, 1.35                                       # roof over the lane
        for zz in (cz0 + .2, cz1 - .2):
            H.box("Hitam2", lx + .12, lx + .28, .02, 2.95, zz - .08, zz + .08); H.block(lx + .1, lx + .3, zz - .1, zz + .1, 2.9)
        H.box("Hitam2", lx - .1, -X - .02, 2.95, 3.12, cz0, cz1); H.sheet("Lapis", rect(lx - .05, cz0 + .05, -X - .05, cz1 - .05), (0, 2.948, 0), R, F, 1.2); H.zinc(np.array([lx - .05, 3.13, cz1 - .03]), np.array(R, float), np.array(B, float), -X - lx, cz1 - cz0 - .06, "ZincDark"); H.box("Lamp", (lx + x0) / 2 - .5, (lx + x0) / 2 + .5, 2.935, 2.946, -.5, -.42)
        with H.at(lx + .2, 2.3, cz1 - .10, solid=False):
            H.merek("lantatur", "LAYANAN TANPA TURUN", 1.5, .26, (206, 44, 46), (255, 255, 255), frame="Hitam2")
        H.kerb([(x0 + .02, Z + pave), (x0 + .02, -Z - .7)], ("KuningM", "Black"), .10, .17, .6)
        for zz in (-Z + .1, .55 + Z - 1.2):
            with H.at(x0 + .42, f, zz, 90):
                H.bak_semak(1.1, .36, .30, "Tembok2", 4 + int(zz))
        with H.at(x0 + .30, f, .1, 90):                                     # the post where one orders
            H.box("Hitam2", -.24, .24, 0, 1.55, -.09, .09); H.pic("pesan di sini", lambda: nama("PESAN", "DI SINI", w=400, h=300, back=(250, 246, 236), ink=(46, 49, 54)), (-.19, 1.02, .093), R, .38, .29, glow=.5); H.box("Tin", -.15, .15, .78, .92, .09, .10); H.block(-.24, .24, -.09, .09, 1.5)
        dek(H, -X + .1, X + .3, Z + .10, Z + 2.0, f + .07)
        for x, k in ((-2.9, .4), (2.9, .9)):
            with H.at(x, f + .07, Z + 1.10):
                H.meja_teras((), .38, 3, ("Krem3",), k, True)
        for x in (-3.7, -2.0):
            with H.at(x, f, Z + 2.26):
                H.bak_semak(1.5, .40, .36, "Lapis", 6 + int(x))
        with H.at(x0 + .42, f, Z + 1.55, 90):
            H.bak_semak(1.5, .40, .36, "Lapis", 17)
        for x, zz, s in ((lx - .0 + .45, -Z + .15, 3), (X + .75, Z + .35, 5), (X + .75, -Z + .4, 6)):
            with H.at(x, f if x > 0 else .02, zz):
                H.pot_tanaman(1.35, "Grey", s)
        with H.at(X + .70, f, Z + 1.05):
            H.bak_sampah("Blue", .92)
        for x, zz in ((x0 + .16, z + .22), (x0 + .16, z + .95), (X + 1.1, Z + 1.7)):
            with H.at(x, f if zz < z else .02, zz):
                H.patok()
    with H.at(X + .95, f, Z + pave - .55, -12):
        H.totem(c, (C["mini"], "EXPRESS" if red else "POINT"), h=4.9)
    return (0, 0, Z + 4.4)


# --- in a two-storey shophouse ----------------------------------------------------------------------------------------------------------------------------
def tangki_biru(H, r=.50, h=1.05):
    """A blue water tank on a steel stand."""
    k = r * .8
    for x in (-k, k):
        for z in (-k, k):
            H.box("Kosen", x - .03, x + .03, 0, .55, z - .03, z + .03)
    H.box("Kosen", -k - .1, k + .1, .55, .60, -k - .1, k + .1); p = [(0, r * .96), (.03, r)]
    for i in range(1, 6):
        y = h * i / 6; p += [(y - .03, r), (y, r * 1.03), (y + .03, r)]
    H.turned("BiruM", (0, .60, 0), UP, p + [(h, r), (h + .10, r * .84), (h + .17, r * .40), (h + .18, 0)], 32); H.lathe("BiruM", (0, .60 + h + .14, 0), [(0, r * .40), (.07, r * .40), (.09, r * .34), (.095, 0)], 24); H.bent("LightGrey", [(0, .7, r), (0, .7, r + .14), (0, -.05, r + .14)], .025, 8, step=.2)


def ruko(H, c):
    C = CHAIN[c]; W, D, f, h, h2 = 4.9, 7.6, .15, 3.25, 6.30; X, Z = W / 2, D / 2; H.lantai(-X - 1.45, X + .55, -Z - .6, Z + 1.75, f, "Paving"); door = (-1.15, 1.15); sp = ((-2.2, -1.27, .30), (1.27, 2.2, .30)); wh = 2.45
    kotak(H, W, D, f, h, "Tembok", [(a + X, y, b + X, wh) for a, b, y in sp] + [(door[0] + X, 0, door[1] + X, wh)], roof=False); depan_kaca(H, X, Z, f, sp, door, wh, "Kosen", ((-1.72, 0), (1.72, 2)))
    H.solid("Tembok2", rect(-X, -Z, X, Z), (0, h, 0), R, B, .14, back=True, tex=2., grid=.7); y = h + .14; L_ = ((1.5, .85, 2.6, 2.05), (4.6, .85, 5.7, 2.05)); fr = ((.45, .10, 2.15, 2.30), (2.75, .10, 4.45, 2.30)); bk = ((.5, 0, 1.35, 2.05), (2.6, .85, 3.7, 1.95))
    kotak(H, W, D, y, h2, "Tembok", fr, L_, (), bk, top=.60)
    for q in L_:
        H.jendela((-X, y, -Z + .14), F, *q, 2, "Kosen", .06, .0)
    for q in fr:
        H.jendela((-X, y, Z), R, *q, 2, "Kosen", .06, .22, True)
    H.jendela((X, y, -Z), L, *bk[1], 2, "Kosen", .06); H.box("Baja", X - bk[0][2], X - bk[0][0], y + .01, y + 2.05, -Z + .04, -Z + .08)
    for o, a, x0, x1, t in [((-X, 0, -Z + .14), F, q[0], q[2], y + q[3]) for q in L_] + [((X, 0, -Z), L, bk[1][0], bk[1][2], y + bk[1][3])]:       # little hoods and a sill
        H.bar("Kosen", o, a, x0 - .10, x1 + .10, t + .10, t + .14, 0, .36); [H.bar("Kosen", o, a, x, x + .03, t - .08, t + .10, 0, .30) for x in (x0 - .06, x1 + .03)]; H.bar("Tembok2", o, a, x0 - .06, x1 + .06, t - 1.27, t - 1.21, 0, .07)
    H.bar("Tembok2", (-X, 0, -Z), F, -.02, D + .02, h - .02, h + .16, 0, .04); H.bar("Tembok2", (X, 0, Z), B, -.02, D + .02, h - .02, h + .16, 0, .04)
    # balcony with the striped board under it
    def balkon(z0, z1, x0, x1, sg):
        H.box("Tembok2", x0, x1, h, h + .14, z0, z1); e = z1 - .04 if sg > 0 else z0 + .04; b = z0 if sg > 0 else z1; pts = [(x0 + .04, b), (x0 + .04, e), (x1 - .04, e), (x1 - .04, b)]
        for p, q in zip(pts, pts[1:]):
            for yy in (y + .08, y + .95):
                H.rod("Dark", (p[0], yy, p[1]), (q[0], yy, q[1]), .020 if yy > y + .5 else .012, 7)
            n = max(2, round(np.hypot(q[0] - p[0], q[1] - p[1]) / .13)); [H.rod("Dark", (p[0] + (q[0] - p[0]) * i / n, y, p[1] + (q[1] - p[1]) * i / n), (p[0] + (q[0] - p[0]) * i / n, y + .95, p[1] + (q[1] - p[1]) * i / n), .009, 5) for i in range(n + 1)]
    balkon(Z, Z + 1.05, -X - .05, X + .05, 1); balkon(-Z - .85, -Z, X - 1.75, X - .15, -1); y0, y1 = 2.72, 3.52; H.pita((-X, 0, Z + 1.05), R, -.10, W + .10, y0, y1, C["bands"], .12); [H.pita(o, a, 0, 1.17, y0, y1, C["bands"], .05) for o, a in (((-X - .05, 0, Z), F), ((X + .05, 0, Z + 1.17), B))]
    H.box("Tembok2", -X - .05, X + .05, y0, y0 + .03, Z, Z + 1.05)
    with H.at(0, (y0 + y1) / 2 + .02, Z + 1.29, solid=False):
        H.merek(f"merek ruko {c}", C["name"], 2.6, .56, C["back"], C["ink"])
    with H.at(-.75, y + .74, Z + 1.05, solid=False):
        H.spanduk(f"spanduk ruko {c}", "ANTAR SAMPAI RUMAH", 1.8, .42, (246, 226, 170), (206, 44, 46), .03)
    H.isi_toko(-X + .14, X - .14, -Z + .14, Z - .14, f, h, c, False, 1)
    with H.at(-X + .95, h2 + .10, .9, solid=False):
        tangki_biru(H)
    H.bent("LightGrey", [(-X - .05, h2 + .75, 2.1), (-X - .05, h2 + .2, 2.1), (-X - .05, f + .1, 2.1)], .03, 9, step=.5)
    with H.at(-X, 2.45, 1.10, -90, 1.1, solid=False):
        H.ac_luar()
    with H.at(-X - .01, 1.45, 2.55, -90, solid=False):
        H.kotak_listrik(.26, .38)
    with H.at(X, y + 1.5, .4, 90, solid=False):
        H.ac_luar()
    for x, z, s in ((-X - .42, -.5, 1.), (-X - .92, -.42, .9), (-X - .45, .10, .85)):      # boxes and crates that just came in
        with H.at(x, f, z, s * 9):
            H.kardus(.50 * s, .42 * s, .40 * s)
    with H.at(-X - .44, f + .40, -.46, 12, solid=False):
        H.kardus(.42, .36, .30)
    for i, (x, z, m) in enumerate(((-X - .40, 1.05, "Red"), (-X - .40, 1.05, "Blue"), (-X - .92, 1.0, "Blue"), (-X - .92, 1.0, "Red"), (-X - .44, 1.55, "Red"))):
        with H.at(x, f + (.28 if i in (1, 3) else 0), z, 4 * i - 6):
            H.krat(m)
    with H.at(-X - .42, f, Z + .10):
        H.bak_sampah("Dark", .92)
    for x, m in ((X - .28, C["bins"][0]), (X + .24, C["bins"][1])):
        with H.at(x, f, Z + .42):
            H.bak_sampah(m, .88)
    H.box("ToskaTua", -X - 1.2, -X, f + .012, 2.05, -Z + .1, -Z + 1.25, 1, .3); H.box("Tembok2", -X - 1.26, -X, 2.05, 2.11, -Z + .04, -Z + 1.35); H.block(-X - 1.2, -X, -Z + .1, -Z + 1.25, 2.1); [H.box("Dark", x, x + .012, f + .1, 1.95, -Z + 1.25, -Z + 1.256) for x in (-X - 1.0, -X - .6, -X - .2)]
    a, b = -.35, .55; H.box("Baja", a, b, f + .01, f + 2.05, -Z - .03, -Z); H.block(a, b, -Z - .03, -Z, 2.1); H.rod("Steel", (a + .1, f + .95, -Z - .05), (a + .1, f + 1.12, -Z - .05), .012, 8); H.bent("LightGrey", [(-X + .35, f + .1, -Z - .05), (-X + .35, h2 + .3, -Z - .05)], .035, 9, step=.5)
    return (0, 0, Z + 2.6)


for _c, _n in (("merah", "sebelah"), ("biru", "seberang")):
    shop(f"minimarket-{_n}")(lambda H, c=_c: pinggir(H, c)); shop(f"minimarket-{_n}-kafe")(lambda H, c=_c: pojok_kafe(H, c)); shop(f"minimarket-{_n}-ruko")(lambda H, c=_c: ruko(H, c))


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        H = Lapak(); fn, kind = ALL[n]; st = fn(H); H.done(sys.argv[1], n, st, kind, use=dict(on="Buka pintu toko", off="Tutup pintu toko"))
