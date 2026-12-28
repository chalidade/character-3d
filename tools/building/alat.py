"""Tools of the small street workshops: car wash, key cutter, barber, tyre repair, and the things that stand along a road. Same rules as perkakas.py."""
from benda import *

ring = lambda r, n=25, y=0.: np.stack([r * np.cos(np.linspace(0, 2 * np.pi, n)), np.full(n, y), r * np.sin(np.linspace(0, 2 * np.pi, n))], 1)


@part
def aframe(H, key, rows, w=.50, h=.86, chalk=False, wood="Panel", back=None, ink=None, lean=13):
    """A folding board on two leaning faces; rows: (text, size of the letters as a share of the width) from the top."""
    def draw():
        n, m = 500, int(500 * h / w); b = back or ((50, 54, 52) if chalk else (206, 168, 116)); c = ink or ((240, 240, 232) if chalk else (56, 38, 28)); im = image(b, noise(512, (60, .05), (3, .03), seed=5)).resize((n, m)); d = ImageDraw.Draw(im); y = m * .10
        for t, s in rows:
            a, *z = t.split("|"); q = pt(int(s * n), BLACK if s > .12 else BOLD); y += s * n * .62
            if z:
                d.text((n * .09, y), a, c, q, "lm"); d.text((n * .91, y), z[0], c, q, "rm")
            else:
                d.text((n / 2, y), t, c, q, "mm")
            y += s * n * .62
        return im
    for s in (1, -1):
        with H.at(0, 0, s * (h * np.sin(np.radians(lean)) + .01), 0 if s > 0 else 180, pitch=-lean):
            H.box(wood, -w / 2 + .02, w / 2 - .02, .09, h - .03, -.008, .002) if s > 0 or chalk else H.box(wood, -w / 2 + .02, w / 2 - .02, .30, h - .03, -.008, .002)
            for a in ((-w / 2, -w / 2 + .03, 0, h), (w / 2 - .03, w / 2, 0, h), (-w / 2, w / 2, h - .03, h), (-w / 2, w / 2, .07, .10)):
                H.box(wood, *a, -.012, .010)
            if s > 0:
                H.pic(key, draw, (-w / 2 + .03, .10, .0045), R, w - .06, h - .13)
    H.box("Steel", -w * .3, -w * .3 + .05, h * .955, h * .985, -.02, .02); H.box("Steel", w * .3 - .05, w * .3, h * .955, h * .985, -.02, .02); H.block(-w / 2, w / 2, -.22, .22, h)


@part
def sepatu_bot(H, mat="Yellow", h=.32):
    """A pair of rubber boots."""
    for s in (-1, 1):
        with H.at(s * .075, 0, 0, s * -8):
            t = np.linspace(0, 2 * np.pi, 21); g = np.array([np.stack([a * np.cos(t), 0 * t + y, b * -np.sin(t) + z], 1) for a, b, y, z in ((.044, .115, .004, .035), (.048, .120, .03, .035), (.046, .108, .065, .025), (.044, .070, .10, -.012), (.046, .056, .15, -.028), (.052, .058, h - .01, -.028), (.054, .060, h, -.028), (.048, .054, h, -.028), (.044, .048, .16, -.028))]); H.put(mat, turn_in(*skin(g))); H.solid("Black", Polygon(np.stack([.052 * np.cos(t), .126 * np.sin(t) - .035], 1)), (0, 0, 0), R, B, .018, back=True); H.lathe("Black", (0, h - .022, -.028), [(0, .0545), (.022, .0565)], 20)


@part
def keset(H, w=.62, d=.44):
    """A rubber mat with holes."""
    s = rect(-w / 2, -d / 2, w / 2, d / 2); n, m = 14, 10; s = s.difference(unary_union([Point((i - (n - 1) / 2) * w / (n + .6), (j - (m - 1) / 2) * d / (m + .6)).buffer(.012, 2) for i in range(n) for j in range(m)])); H.solid("Rubber", s, (0, 0, 0), R, B, .014, back=True)


@part
def keran(H, pipe=.0):
    """A tap pointing to +z; pipe: how far its standpipe reaches down."""
    H.turned("Chrome", (0, 0, -.05), F, [(0, .014), (.05, .014), (.05, .020), (.062, .020), (.062, .013), (.085, .013)], 14); H.bent("Chrome", [(0, 0, .035), (0, .004, .06), (0, -.018, .082), (0, -.045, .084)], .011, 9, step=.012); H.rod("Chrome", (0, 0, .015), (0, .04, .015), .008, 8); H.beam("Red", (-.030, .044, .015), (.030, .044, .015), .010, .012)
    if pipe:
        H.rod("Pipe", (0, -pipe, -.045), (0, .02, -.045), .015, 10)


@part
def bangku_kecil(H, w=.30, d=.26, h=.26, mat="Teak", tray=False, face=None, top=None):
    """A low square stool or table of wood."""
    H.P(-w / 2, w / 2, h - .028, h, -d / 2, d / 2, mat=top or mat, bevel=.004)
    for x in (-1, 1):
        for z in (-1, 1):
            H.beam(mat, (x * (w / 2 - .03), h - .028, z * (d / 2 - .03)), (x * (w / 2 - .008), 0, z * (d / 2 - .008)), .032, .032)
        H.box(mat, x * (w / 2 - .025) - .009, x * (w / 2 - .025) + .009, h * .36, h * .36 + .028, -d / 2 + .02, d / 2 - .02)
    H.box(mat, -w / 2 + .02, w / 2 - .02, h - .062, h - .028, -d / 2 + .02, d / 2 - .02); H.block(-w / 2, w / 2, -d / 2, d / 2, h)
    if tray:
        H.lathe("Glass", (0, h, 0), [(0, 0), (0, .055), (.03, .062), (.031, .054), (.010, .046), (.010, 0)], 24); H.lathe("Ash", (0, h + .011, 0), [(0, .045), (.004, .02), (.005, 0)], 14); [H.rod("Sheet", (.04 * np.cos(a), h + .018, .04 * np.sin(a)), (.072 * np.cos(a), h + .034, .072 * np.sin(a)), .0035, 6) for a in (.5, 3.4)]
    if face is not None:
        H.info["seats"].append([0., h, 0., face])


@part
def lap(H, mat="Teal", w=.24, h=.40, drop=None):
    """A towel over a rail that runs along x through the origin."""
    x = np.linspace(-w / 2, w / 2, 9); d = drop or h * .7
    for z, l in ((.014, d), (-.014, h - d + .1)):
        g = np.array([np.stack([x, 0 * x + .014 - l * k, z + .006 * np.sin(x * 60 + k) * k], 1) for k in np.linspace(0, 1, 5)]); H.put(mat, turn_in(*skin(g, False, True)))
    H.box(mat, -w / 2, w / 2, .012, .017, -.015, .015)


@part
def rel_handuk(H, l=.55, towels=("Teal", "Beige")):
    H.rod("Chrome", (-l / 2, 0, 0), (l / 2, 0, 0), .011, 10); [(H.turned("Chrome", (s * l / 2, 0, -.05), F, [(0, 0), (0, .022), (.008, .022), (.009, .010), (.05, .010)], 14)) for s in (-1, 1)]
    for i, m in enumerate(towels):
        with H.at((i - (len(towels) - 1) / 2) * .25, 0, 0):
            H.lap(m, .20, .44, .32)


# --- car wash ---------------------------------------------------------------------------------------------------------------------------
@part
def mesin_steam(H):
    """A petrol engine and pump in a red frame."""
    for z in (-.17, .17):
        H.bent("Red", bend([(-.29, .37, z), (-.29, .014, z), (.29, .014, z), (.29, .37, z)], .05), .014, 8, step=.05)
    for x in (-.29, .29):
        H.bent("Red", bend([(x, .37, -.17), (x, .42, -.17), (x, .42, .17), (x, .37, .17)], .05), .014, 8, step=.03); H.rod("Red", (x * .62, .014, -.17), (x * .62, .014, .17), .011, 8)
    H.soft("Dark", (-.05, .11, 0), (.24, .15, .22), .02, .4); H.turned("Red", (-.05, .13, .10), F, [(0, .10), (.05, .10), (.062, .085), (.062, .06)], 30); H.turned("Black", (-.05, .13, .155), F, [(0, .062), (.006, .062), (.008, 0)], 24); [H.box("Red", -.05 + .035 * np.cos(a) - .004, -.05 + .035 * np.cos(a) + .004, .13 + .035 * np.sin(a) - .012, .13 + .035 * np.sin(a) + .012, .162, .166) for a in np.arange(8) * np.pi / 4]
    for i in range(5):
        H.box("Tin", -.16, .02, .19 + i * .011, .196 + i * .011, -.10, .06)
    H.soft("Cream", (-.03, .30, 0), (.20, .11, .18), .03, .4); H.lathe("Dark", (-.03, .352, 0), [(0, .026), (.014, .026), (.016, 0)], 18); H.soft("Black", (-.20, .28, -.02), (.10, .11, .14), .015, .3); [H.box("Dark", -.252, -.249, y, y + .006, -.07, .04) for y in np.arange(.24, .33, .016)]
    H.soft("Brass", (.16, .12, .0), (.11, .11, .12), .015, .3); [H.turned("Brass", (.16 + dx, .175, dz), UP, [(0, .018), (.022, .018), (.023, 0)], 8) for dx in (-.025, .025) for dz in (-.03, .03)]; H.turned("Brass", (.215, .11, .02), R, [(0, .016), (.05, .016), (.05, .020), (.07, .020), (.071, 0)], 10); H.turned("Black", (.17, .22, 0), UP, [(0, .008), (.05, .008), (.05, .018), (.075, .018), (.077, 0)], 12); H.turned("Dark", (.07, .12, 0), R, [(0, .05), (.04, .05)], 16); H.block(-.31, .31, -.19, .19, .41)


@part
def tabung_salju(H, h=.62):
    """The steel snow-foam tank with its gauge and valve."""
    s = h / .62; H.lathe("Ash", (0, .06 * s, 0), [(p * s, q * s) for p, q in ((0, 0), (.004, .06), (.03, .108), (.06, .118), (.36, .118), (.40, .105), (.43, .06), (.44, .03), (.47, .03), (.47, 0))], 34); [H.rod("Ash", (.10 * s * np.cos(a), .10 * s, .10 * s * np.sin(a)), (.125 * s * np.cos(a), 0, .125 * s * np.sin(a)), .012 * s, 7) for a in (.5, 2.6, 4.7)]
    H.rod("Brass", (0, .52 * s, 0), (0, .58 * s, 0), .012 * s, 8); H.turned("Steel", (0, .61 * s, -.010), F, [(0, 0), (0, .036 * s), (.02, .036 * s), (.02, .032 * s), (.017, 0)], 22); H.turned("Sheet", (0, .61 * s, .008), F, [(0, .032 * s), (.001, 0)], 22); H.box("Red", -.002, .018 * s, .608 * s, .613 * s, .009, .011); H.bent("Brass", [(0, .545 * s, 0), (.08 * s, .545 * s, 0), (.125 * s, .54 * s, 0)], .010 * s, 7); H.box("Red", .05 * s, .09 * s, .553 * s, .563 * s, -.008, .008); H.turned("Black", (.15 * s, .54 * s, 0), UP, [(0, .020 * s), (.05 * s, .020 * s), (.052 * s, 0)], 14); H.lathe("Clear", (.15 * s, .40 * s, 0), [(0, 0), (0, .026 * s), (.14 * s, .026 * s)], 16); H.lathe("Sky", (.15 * s, .402 * s, 0), [(0, 0), (0, .023 * s), (.09 * s, .023 * s), (.0905 * s, 0)], 14); H.block(-.12 * s, .12 * s, -.12 * s, .12 * s, h)


@part
def gulung_selang(H, mat="Yellow", r=.16, turns=5, thick=.010, end=True):
    """A hose laid down in rings."""
    H.coil(mat, 0, 0, 0, r, thick, turns, .035)
    if end:
        H.hose(mat, [(r, thick, .0), (r + .04, thick, .09), (r + .02, thick, .20)], thick); H.turned("Brass", (r + .02, thick, .20), F, [(0, thick * 1.2), (.04, thick * 1.2), (.041, 0)], 10)


@part
def tembak_steam(H, l=.52):
    """A pressure gun lying on its side along x, its lance towards +x."""
    H.solid("Dark", Polygon(smooth([(-.16, .035), (.02, .045), (.03, .005), (-.02, -.005), (-.05, -.05), (-.06, -.13), (-.11, -.14), (-.10, -.06), (-.12, -.01), (-.17, -.005)], n=4)), (0, .012, 0), R, B, .036, back=True); H.bent("Black", [(-.03, .030, .01), (-.02, .030, .05), (-.05, .030, .10)], .006, 6, step=.02); H.turned("Black", (.02, .030, -.022), R, [(0, .018), (.13, .016), (.14, .008)], 12); H.rod("Steel", (.15, .030, -.022), (l, .030, -.022), .007, 9); H.turned("Brass", (l, .030, -.022), R, [(0, .013), (.05, .013), (.06, .006), (.061, 0)], 10); H.hose("Black", [(-.085, .030, .135), (-.10, .015, .19), (-.16, .010, .24), (-.24, .010, .22)], .008); H.turned("Brass", (-.085, .030, .130), F, [(0, .012), (.03, .012)], 8)


@part
def nosel(H):
    H.turned("Brass", (-.05, .016, 0), R, [(0, 0), (0, .009), (.02, .009), (.02, .016), (.035, .016), (.035, .012), (.06, .012), (.06, .016), (.075, .016), (.076, .010), (.10, .008), (.10, 0)], 8)


@part
def jeriken_sabun(H, words=("SAMPO", "MOTOR"), h=.30, mat="Cream", colour=(70, 120, 170)):
    """A jerrycan with a label of our own."""
    H.jeriken(h, .20, .12, mat, "White")
    def draw():
        im = Image.new("RGB", (300, 300), (246, 246, 242)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 300, 90), fill=(214, 110, 60)); d.polygon([(0, 300), (0, 210), (300, 160), (300, 300)], fill=colour); [d.text((150, 45 + i * 95), t, (255, 255, 255) if i == 0 else colour, f_(62), "mm") for i, t in enumerate(words)]; return im
    H.pic("jeriken " + words[0], draw, (-.065, .045, .0665), R, .13, .13)


@part
def spons(H, mat="Yellow", n=1):
    """Sponges with pores."""
    if "Spons" not in H.B.mats:
        H.M("Spons", image=image((228, 186, 92), np.where(noise(256, (3, 1), seed=9) > 1.1, -.28, 0) + noise(256, (30, .03), seed=2)), rough=.95)
    for i in range(n):
        with H.at(H.r.uniform(-.008, .008), i * .052, 0, H.r.uniform(-10, 10), solid=False):
            H.soft("Spons", (0, .026, 0), (.17, .052, .11), .016, .16)


@part
def sikat(H, l=.26, head=.12, mat="Oak", hair="Brown", up=True, w=.045):
    """A brush along x, its bristles upwards (or down)."""
    y = .012 if up else .034; H.soft(mat, (0, y, 0), (head, .020, w), .008, .3); s = 1 if up else -1; n, m = int(head / .013), int(w / .011)
    if l > head:
        H.beam(mat, (head / 2 - .01, y, 0), (l - head / 2, y + .006, 0), .016, .022)
    for i in range(n):
        for j in range(m):
            a, b = (i - (n - 1) / 2) * .0125, (j - (m - 1) / 2) * .0105; H.rod(hair, (a, y + s * .008, b), (a * 1.05 + H.r.uniform(-.002, .002), y + s * .032, b * 1.15), .0046, 4)


@part
def semir(H, h=.20, mat="Dark", words=("SEMIR", "BAN"), colour=(200, 60, 48)):
    """A bottle of tyre polish."""
    H.soft(mat, (0, h * .38, 0), (.075, h * .76, .045), .014, .3); H.lathe(mat, (0, h * .75, 0), [(0, .024), (.02, .014), (.025, .014)], 16); H.lathe("Black", (0, h * .84, 0), [(0, .018), (.03, .018), (.032, 0)], 16)
    def draw():
        im = Image.new("RGB", (200, 260), (236, 236, 232)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 200, 110), fill=colour); [d.text((100, 56 + i * 100), t, (255, 255, 255) if i == 0 else (40, 40, 44), f_(48), "mm") for i, t in enumerate(words)]; return im
    H.pic("botol " + words[0], draw, (-.027, h * .14, .0232), R, .054, .074)


@part
def karet_air(H, w=.26):
    """A window squeegee lying down."""
    H.box("Steel", -w / 2, w / 2, .004, .018, -.010, .006); H.box("Black", -w / 2, w / 2, .008, .012, -.028, -.008); H.rod("Blue", (0, .014, 0), (0, .022, .17), .013, 10); H.lump("Blue", (0, .013, .01), .06, .018, 0, 0, .7, 1, 0)


@part
def kain_lap(H, n=4, mats=("Purple", "Green", "Lime", "Teal"), w=.21, d=.16):
    """Folded cloths."""
    for i in range(n):
        H.soft(mats[i % len(mats)], (H.r.uniform(-.004, .004), .009 + i * .018, H.r.uniform(-.004, .004)), (w, .0185, d), .008, .3)


@part
def kanebo(H):
    """A chamois cloth beside its tube."""
    H.lathe("Yellow", (.06, 0, -.03), [(0, 0), (0, .034), (.15, .034), (.15, .037), (.175, .037), (.177, 0)], 22); H.turned("Mustard", (-.10, .022, .06), R, [(0, 0), (0, .020), (.004, .022), (.14, .022), (.14, 0)], 18); H.box("Mustard", -.10, .04, .0, .004, .055, .15)


@part
def penyedot(H):
    """A wet and dry vacuum cleaner."""
    H.lathe("Ash", (0, .07, 0), [(0, 0), (0, .15), (.02, .155), (.22, .155), (.22, 0)], 32); H.lathe("Dark", (0, .28, 0), [(0, .160), (.04, .165), (.05, .16)], 32); H.lathe("Blue", (0, .33, 0), [(0, .155), (.05, .145), (.09, .11), (.105, .05), (.107, 0)], 32); H.bent("Dark", [(-.08, .40, 0), (-.07, .48, 0), (.07, .48, 0), (.08, .40, 0)], .012, 8, step=.03); H.box("Orange", -.02, .02, .37, .385, .115, .135)
    for a in np.arange(4) * np.pi / 2 + .78:
        c, s = np.cos(a), np.sin(a); H.beam("Dark", (c * .13, .075, s * .13), (c * .20, .055, s * .20), .035, .025); H.turned("Black", (c * .20 - .012, .026, s * .20), R, [(0, 0), (0, .026), (.024, .026), (.024, 0)], 14)
    H.hose("Black", [(.0, .20, .155), (.02, .26, .26), (-.06, .52, .24), (-.12, .66, .05), (.02, .72, -.05), (.18, .62, .02), (.24, .50, .06)], .018); H.rod("Dark", (.24, .50, .06), (.40, .06, .18), .013, 10); H.soft("Dark", (.42, .025, .19), (.09, .045, .20), .012, .3); [H.box("Dark", s * .158 - .008, s * .158 + .008, .24, .32, -.02, .02) for s in (-1, 1)]; H.block(-.2, .2, -.2, .2, .44)


@part
def pistol_angin(H):
    """An air gun with a curled hose, lying down."""
    H.solid("Tin", Polygon(smooth([(-.09, .03), (.05, .032), (.06, .008), (.0, .0), (-.02, -.04), (-.03, -.10), (-.075, -.10), (-.065, -.03), (-.09, .0)], n=4)), (0, .006, 0), R, B, .026, back=True); H.rod("Chrome", (.05, .02, -.02), (.19, .02, -.02), .006, 8); H.bent("Dark", [(-.005, .02, .0), (.012, .02, .03), (-.012, .02, .07)], .005, 6, step=.02); H.coil("Navy", -.06, 0, .20, .07, .006, 4, .02); H.hose("Navy", [(-.052, .018, .10), (-.05, .010, .12), (.0, .008, .16), (.01, .012, .20)], .006)


@part
def poster_potong(H, w=.42, h=.52, name="poster rambut"):
    """A wall chart of haircuts, heads seen from the side (our own drawing)."""
    def draw():
        im = image((238, 234, 222), noise(256, (40, .02), seed=3)).resize((840, 1040)); d = ImageDraw.Draw(im); d.text((420, 70), "PILIHAN POTONG", (60, 58, 56), pt(74, BLACK), "mm")
        for i in range(9):
            x, y = 160 + i % 3 * 260, 270 + i // 3 * 280; s = ("BROS", "RAPI", "CEPAK", "BELAH", "MOHAK", "TIPIS", "OMBAK", "KLIMIS", "BOTAK")[i]; skin_ = ((222, 172, 134), (206, 152, 114), (232, 186, 150))[i % 3]; dark = (52, 42, 38)
            d.ellipse((x - 62, y - 78, x + 58, y + 62), fill=skin_); d.polygon([(x + 48, y - 22), (x + 74, y + 14), (x + 52, y + 20)], fill=skin_); d.rounded_rectangle((x - 40, y + 30, x + 18, y + 104), 14, fill=skin_); d.pieslice((x - 24, y - 24, x + 4, y + 14), 0, 360, fill=tuple(int(v * .86) for v in skin_)); d.line((x + 28, y - 20, x + 46, y - 22), fill=dark, width=5); d.ellipse((x + 34, y - 10, x + 43, y - 1), fill=dark); d.line((x + 38, y + 36, x + 54, y + 34), fill=(150, 92, 78), width=4)
            if i < 8:
                top = (84, 96, 74, 92, 118, 84, 100, 88)[i]; d.pieslice((x - 72, y - top, x + 66, y + 46), 176, 352 - 14 * (i % 3), fill=dark)
                if i == 4:
                    d.polygon([(x - 30, y - 70), (x - 14, y - 126), (x + 12, y - 80), (x + 30, y - 118), (x + 44, y - 58)], fill=dark)
                if i == 6:
                    [d.ellipse((x - 60 + k * 22, y - 96 - (k % 2) * 10, x - 20 + k * 22, y - 52), fill=dark) for k in range(5)]
                d.rectangle((x - 70, y - 16, x - 34, y + (30 if i % 2 else 8)), fill=(96, 80, 70))
            d.text((x, y + 126), s, (90, 84, 80), pt(32), "mm")
        return im
    H.pic(name, draw, (0, 0, .002), R, w, h); H.box("Sheet", 0, w, 0, h, 0, .0012)


@part
def kipas_dinding(H, r=.17, node="Bilah"):
    """A small wall fan looking at +z, its back at z = 0."""
    H.box("White", -.05, .05, -.16, -.02, 0, .035); H.bent("White", [(0, -.04, .03), (0, -.01, .09), (0, .02, .12)], .014, 8, step=.03); H.turned("White", (0, .03, .06), F, [(0, 0), (.0, .045), (.09, .055), (.10, 0)], 20)
    for z, k in ((.17, .6), (.20, 1.), (.235, 1.), (.265, .55)):
        t = np.linspace(0, 2 * np.pi, 33); H.bent("Tin", np.stack([r * k * np.cos(t), .03 + r * k * np.sin(t), 0 * t + z], 1), .0035, 5, step=.04)
    for a in np.arange(28) * 2 * np.pi / 28:
        c, s = np.cos(a), np.sin(a); H.bent("Tin", [(c * .03, .03 + s * .03, .282), (c * r * .62, .03 + s * r * .62, .264), (c * r, .03 + s * r, .235), (c * r, .03 + s * r, .20), (c * r * .5, .03 + s * r * .5, .165)], .0014, 3, step=.2)
    H.turned("Sky", (0, .03, .275), F, [(0, 0), (0, .032), (.010, .028), (.012, 0)], 18)
    for a in np.arange(3) * 2 * np.pi / 3:
        c, s = np.cos(a), np.sin(a); q = lambda u, v, z: (c * u - s * v, .03 + s * u + c * v, z); H.quad("Sky", q(.03, -.02, .205), q(r * .9, -.055, .200), q(r * .92, .055, .235), q(.03, .02, .230), both=True)
    H.turned("Sky", (0, .03, .16), F, [(0, .03), (.10, .03), (.102, 0)], 16)


@part
def stop_kontak(H, n=4, cable=True):
    """A power strip upright on a wall."""
    h = .06 + n * .055; H.box("White", -.03, .03, 0, h, 0, .028)
    for i in range(n):
        y = .045 + i * .055; H.turned("LightGrey", (0, y, .028), F, [(0, .021), (.002, .021), (.002, .017), (-.001, .016), (-.001, 0)], 18); H.turned("Black", (0, y, .028), F, [(0, 0), (0, .015), (.024, .013), (.025, 0)], 14) if i < 2 else None
    H.box("Red", -.008, .008, h - .022, h - .010, .028, .032)


@part
def cermin_tangan(H, r=.075):
    """A hand mirror lying on its back."""
    t = np.linspace(0, 2 * np.pi, 33); g = np.stack([r * .85 * np.cos(t), r * 1.1 * np.sin(t)], 1); H.solid("Blue", Polygon(g * 1.12), (0, 0, 0), R, B, .010, back=True); H.solid("Sky", Polygon(g), (0, .0102, 0), R, B, .0006); H.beam("Blue", (0, .005, r * 1.15), (0, .005, r * 1.15 + .11), .010, .022, UP)


@part
def cermin(H, w=.55, h=.75, frame="Panel"):
    """A wall mirror looking at +z: the sky and a pale room are painted in, a real reflection is up to the game."""
    def draw():
        y, x = np.mgrid[:256, :192] / 256; k = np.clip((y - .35) * 3, 0, 1)[..., None]; a = np.array((212, 226, 232)) * (1 - k) + np.array((176, 184, 182)) * k + 16 * (np.abs((x + y) % .5 - .25) < .05)[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    H.pic("cermin", draw, (-w / 2, 0, .016), R, w, h, rough=.08); [H.box(frame, *a, 0, .030) for a in ((-w / 2 - .03, w / 2 + .03, -.03, .0), (-w / 2 - .03, w / 2 + .03, h, h + .03), (-w / 2 - .03, -w / 2, 0, h), (w / 2, w / 2 + .03, 0, h))]; H.box(frame, -w / 2, w / 2, 0, h, 0, .012)


@part
def bangku_besi(H, h=.44, face=None):
    """A stool with a wooden seat on steel legs."""
    H.P(-.16, .16, h - .028, h, -.16, .16, mat="Panel", bevel=.006); H.legs("Steel", .25, .25, h - .03, .011, .035); [H.rod("Steel", a, b, .007, 6) for y in (.14,) for a, b in (((-.145, y, -.145), (.145, y, -.145)), ((-.145, y, .145), (.145, y, .145)), ((-.145, y + .05, -.145), (-.145, y + .05, .145)), ((.145, y + .05, -.145), (.145, y + .05, .145)))]; H.block(-.16, .16, -.16, .16, h)
    if face is not None:
        H.info["seats"].append([0., h, 0., face])


# --- barber ---------------------------------------------------------------------------------------------------------------------------------
@part
def clipper(H, cord=True, slim=False, mat="Dark"):
    """Hair clippers standing upright."""
    w = .024 if slim else .032; t = np.linspace(0, 2 * np.pi, 17); g = np.array([np.stack([w * k * np.cos(t), 0 * t + y, .7 * w * k * -np.sin(t)], 1) for k, y in ((.02, 0), (.80, 0), (.92, .02), (.86, .08), (1.05, .135), (1.0, .15))]); H.put(mat if not slim else "Tin", turn_in(*skin(g))); H.soft("Steel", (0, .165, .002), (w * 2.05, .032, .024), .004, .2); H.box("Tin", -w * 1.1, w * 1.1, .18, .194, -.010, .012); [H.box("Dark", x - .0012, x + .0012, .188, .200, -.004, .006) for x in np.linspace(-w, w, 13)]; H.soft("Grey" if not slim else "Dark", (0, .085, w * .55), (w * .9, .09, .012), .005, .2); H.box("Red", -.004, .004, .055, .072, w * .55 + .006, w * .55 + .009)
    if slim:
        H.soft("Dark", (0, .016, 0), (.085, .034, .075), .010, .2)
    elif cord:
        H.hose("Black", [(0, .006, -.01), (.02, .006, -.05), (.09, .004, -.03), (.12, .004, .06), (.05, .004, .11)], .0035)


@part
def sepatu_sisir(H, mat="Purple"):
    """A guard comb for the clippers."""
    H.soft(mat, (0, .010, -.012), (.052, .018, .018), .004, .2); [H.quad(mat, (x - .0016, .004, -.004), (x + .0016, .004, -.004), (x + .0010, .012, .034), (x - .0010, .012, .034), both=True) for x in np.linspace(-.024, .024, 10)]; [H.quad(mat, (x, .002, -.004), (x, .018, -.004), (x, .012, .034), (x, .009, .034), both=True) for x in np.linspace(-.024, .024, 10)]


@part
def gunting(H, l=.17, open_=14):
    """Scissors lying on the table along x."""
    for s in (-1, 1):
        with H.at(0, .003 + .002 * s, 0, s * open_, solid=False):
            H.solid("Chrome", Polygon([(-.01, -.006 * s), (l * .55, -.0005 * s), (l * .56, 0), (l * .50, .006 * s), (0, .008 * s)]), (0, 0, 0), R, B, .002, back=True); H.bent("Chrome", [(-.005, .001, 0), (-l * .20, .001, s * .004), (-l * .30, .001, s * .010)], .0035, 6, step=.02); t = np.linspace(0, 2 * np.pi, 17); H.bent("Chrome", np.stack([-l * .40 + .018 * np.cos(t), 0 * t + .002, s * .014 + .014 * np.sin(t)], 1), .003, 5, step=.01)
    H.lathe("Steel", (0, .003, 0), [(0, .005), (.004, .005), (.005, 0)], 10)


@part
def sisir(H, l=.19, tail=False):
    """A comb lying along x."""
    H.box("Black", -l / 2, l / 2, 0, .004, -.018, -.008); n = int(l * .92 / .0045); e = l * .28 if tail else 0; [H.box("Black", -l / 2 + .003 + i * .0045, -l / 2 + .0054 + i * .0045, .0004, .0034, -.009, .014) for i in range(n) if -l / 2 + i * .0045 < l / 2 - e]


@part
def silet(H, open_=True):
    """A cut-throat razor, half open, lying down."""
    with H.at(0, .002, 0, 0, solid=False):
        H.solid("Black", Polygon(smooth([(-.15, -.004), (-.07, -.012), (.0, -.008), (.004, .006), (-.07, .004), (-.148, .010)], n=4)), (0, 0, 0), R, B, .008, back=True)
    with H.at(0, .005, 0, 42, solid=False):
        H.solid("Chrome", Polygon([(0, -.004), (.03, -.004), (.04, -.010), (.13, -.010), (.135, .010), (.04, .010), (.03, .004), (0, .004)]), (0, 0, 0), R, B, .002, back=True)


@part
def mata_silet(H):
    H.solid("Chrome", rect(-.022, -.011, .022, .011).difference(rect(-.013, -.002, .013, .002)), (0, 0, 0), R, B, .0008, back=True)


@part
def minyak_kecil(H, h=.085):
    H.lathe("Cream", (0, 0, 0), [(0, 0), (0, .017), (h * .62, .017), (h * .72, .010)], 16); H.lathe("Black", (0, h * .70, 0), [(0, .012), (.012, .012), (.016, .006), (h * .36, .002), (h * .37, 0)], 14)


@part
def rak_sisir(H):
    """The barber's caddy with combs, scissors and guards."""
    for a in ((-.13, .13, 0, .006, -.055, .055), (-.13, .13, 0, .07, -.055, -.050), (-.13, .13, 0, .045, .050, .055), (-.13, -.125, 0, .06, -.055, .055), (.125, .13, 0, .06, -.055, .055), (-.13, .13, 0, .055, -.004, .0)):
        H.box("Dark", *a)
    [H.box("Dark", x, x + .004, 0, .055, -.05, .05) for x in (-.045, .04)]
    for x, z, r in ((-.09, -.028, -8), (.0, -.028, 6), (.085, -.028, 10)):
        with H.at(x, .10, z, 0, roll=90 + r, solid=False):
            H.sisir(.17)
    with H.at(-.09, .03, .026, 0, pitch=40, solid=False):
        H.sepatu_sisir("Purple")
    with H.at(.0, .03, .026, 0, pitch=40, solid=False):
        H.sepatu_sisir("Mustard")
    with H.at(.045, .105, -.024, 0, roll=80, solid=False):
        H.gunting(.15, 9)


@part
def kain_cukur(H, h=.62, stand=True):
    """The striped cape on a stand."""
    if "Kain cukur" not in H.B.mats:
        H.M("Kain cukur", image=stripes([(244, 240, 232), (196, 92, 84), (244, 240, 232), (96, 124, 172)], k=5), rough=.8, double=True)
    t = np.linspace(0, 2 * np.pi, 57); w = lambda y: .055 + .16 * (1 - (y - .10) / (h - .10)) ** .62; g = np.array([np.stack([w(y) * 1.15 * np.cos(t) * (1 + k * np.sin(9 * t)), 0 * t + y + .012 * (k > .1) * np.sin(4 * t), .72 * w(y) * -np.sin(t) * (1 + k * np.sin(9 * t + 1))], 1) for y, k in ((h, 0), (h - .03, .0), (h * .88, .02), (h * .72, .04), (h * .55, .06), (h * .38, .08), (.12, .10))][::-1]); p, tr, n, uv = skin(g); u = np.tile(t / (2 * np.pi), len(g)); H.put("Kain cukur", turn_in(p, tr, n, np.stack([u, p[:, 1]], 1))) if len(p) == len(u) else H.put("Kain cukur", turn_in(p, tr, n, uv)); H.lathe("Dark", (0, h - .012, 0), [(0, .058), (.022, .056), (.022, .050)], 24)
    if stand:
        H.lathe("Tin", (0, 0, 0), [(0, 0), (0, .11), (.010, .105), (.018, .03), (.022, .011), (h - .02, .011)], 26)


@part
def kuas_leher(H):
    """A neck duster standing on its handle."""
    H.lathe("Teak", (0, 0, 0), [(0, 0), (0, .020), (.01, .023), (.04, .012), (.07, .020), (.085, .023), (.09, .022)], 20); H.lathe("Cream", (0, .088, 0), [(0, .020), (.03, .034), (.07, .045), (.085, .040), (.092, 0)], 22); [H.rod("Beige", (.020 * np.cos(a), .095, .020 * np.sin(a)), (.046 * np.cos(a), .165, .046 * np.sin(a)), .003, 4) for a in np.arange(22) * 2 * np.pi / 22]


@part
def botol(H, mat="Green", cap="Black", h=.14, r=.028, words=None, ink=(60, 70, 60), square=False):
    """A small bottle with a cap; words: a label."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, r), (h * .62, r), (h * .72, r * .5), (h * .80, r * .42)], 4 if square else 20); H.lathe(cap, (0, h * .79, 0), [(0, r * .52), (h * .19, r * .5), (h * .2, 0)], 14)
    if words:
        def draw():
            im = Image.new("RGB", (200, 160), (246, 242, 230)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 200, 14), fill=ink); d.rectangle((0, 146, 200, 160), fill=ink); d.text((100, 80), words, ink, f_(int(200 / max(4, len(words)) * 1.15)), "mm"); return im
        m = "Etiket " + words
        if m not in H.B.mats:
            H.M(m, image=draw(), rough=.6)
        t = np.linspace(-1.1, 1.1, 11); q = r + .0008; g = [(q * np.sin(a), y, q * np.cos(a)) for y in (h * .14, h * .52) for a in t]; H.put(m, turn_in(g, [f_i for i in range(10) for f_i in ((i, i + 1, i + 12), (i, i + 12, i + 11))], [(np.sin(a), 0, np.cos(a)) for _ in (0, 1) for a in t], [(.02 + .96 * i / 10, v) for v in (.0, 1.) for i in range(11)]))


@part
def semprotan(H, mat="WaterBlue"):
    """A spray bottle."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, .036), (.08, .036), (.11, .026), (.13, .013), (.14, .013)], 22); H.lathe("Water", (0, .002, 0), [(0, 0), (0, .034), (.07, .034), (.0705, 0)], 20); H.lathe("Blue", (0, .138, 0), [(0, .015), (.018, .015), (.019, 0)], 14); H.soft("White", (.012, .175, 0), (.085, .028, .024), .008, .2); H.box("Blue", .054, .066, .166, .184, -.009, .009); H.bent("Blue", [(.020, .164, 0), (.036, .150, 0), (.034, .128, 0)], .004, 5, step=.01); H.rod("White", (0, .15, 0), (0, .165, 0), .010, 10)


@part
def pomade(H, mat="Tin"):
    """An open tin of pomade, the lid against it."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, .038), (.024, .038), (.024, .036)], 26); H.lathe("Cream", (0, .017, 0), [(0, .036), (.003, .02), (.004, 0)], 24)
    with H.at(-.052, .022, .006, roll=66, solid=False):
        H.lathe("Brass", (0, 0, 0), [(0, 0), (.0, .038), (.010, .039), (.012, .036), (.012, 0)], 26)


@part
def kapas(H):
    H.lathe("Navy", (0, 0, 0), [(0, 0), (0, .03), (.012, .03), (.012, .028)], 18); H.lump("Foam", (0, .035, 0), .085, .040, 0, 0, .9, 3, .06)


@part
def sterilisator(H, w=.32, h=.21, d=.20):
    """A small UV box for combs and scissors."""
    H.soft("White", (0, h / 2, -.004), (w, h, d - .008), .010, .3); H.box("Dark", -w * .44, w * .30, h * .12, h * .88, d / 2 - .010, d / 2 - .004); H.box("UV", -w * .41, w * .27, h * .16, h * .84, d / 2 - .005, d / 2 - .002); H.box("Glass", -w * .42, w * .28, h * .14, h * .86, d / 2, d / 2 + .004); H.box("Steel", -w * .40, w * .26, h * .46, h * .48, d / 2 - .002, d / 2 + .001); H.box("Tin", w * .24, w * .26, h * .3, h * .7, d / 2 + .004, d / 2 + .014); [H.turned("Grey", (w * .39, h * y, d / 2 - .008), F, [(0, .010), (.012, .010), (.013, 0)], 14) for y in (.3, .55)]; H.box("Red", w * .37, w * .41, h * .76, h * .80, d / 2 - .008, d / 2 - .002); H.legs("Black", w * .8, d * .8, .004, .008)


LOOK["UV"] = lambda M, n: M(n, lin((112, 206, 220)), .3, 0, glow=(.10, .42, .50))


@part
def tisu_gulung(H, r=.045, w=.09):
    """A roll of neck paper on its holder."""
    H.turned("Sheet", (-w / 2, r + .006, 0), R, [(0, .014), (0, r), (w, r), (w, .014)], 26); H.turned("Card", (-w / 2, r + .006, 0), R, [(0, .013), (w, .013)], 14); H.box("White", -w / 2 - .012, w / 2 + .012, 0, .006, -.045, .045); [H.box("White", s * (w / 2 + .008) - .004, s * (w / 2 + .008) + .004, 0, r + .03, -.02, .02) for s in (-1, 1)]; H.quad("Sheet", (-w / 2, .008, r + .055), (w / 2, .008, r + .055), (w / 2, r * .9, r * .98), (-w / 2, r * .9, r * .98), both=True)


@part
def bedak(H):
    """A tall bottle of talcum powder."""
    H.soft("Pink", (0, .075, 0), (.065, .15, .042), .014, .3); H.lathe("White", (0, .148, 0), [(0, .022), (.03, .022), (.034, .018), (.034, 0)], 18)
    H.pic("bedak", lambda: _label("BEDAK", "HARUM", (196, 92, 116)), (-.024, .04, .0216), R, .048, .066)


def _label(a, b, c):
    im = Image.new("RGB", (200, 270), (250, 246, 244)); d = ImageDraw.Draw(im); d.ellipse((20, 60, 180, 220), outline=c, width=8); d.text((100, 112), a, c, f_(44), "mm"); d.text((100, 168), b, c, f_(38), "mm"); return im


# --- keys --------------------------------------------------------------------------------------------------------------------------------------
def key_shape(l=.055, w=.024, teeth=5, seed=1):
    """A key's outline: its round bow at the origin, the blade along -y."""
    r = np.random.default_rng(seed); b = Point(0, 0).buffer(w / 2, 8).difference(Point(0, w * .16).buffer(w * .15, 6)); pts = [(-w * .16, -w * .38), (w * .13, -w * .38)]; x = [(-w * .16, -l), (0, -l - w * .12), (w * .10, -l)]
    for i in range(teeth):
        y = -l + (l - w * .8) * (i + .5) / teeth; x += [(w * r.uniform(.02, .10), y), (w * .19, y + (l - w) / teeth * .4)]
    return b.union(Polygon(pts[:1] + x + pts[1:]).buffer(0))


@part
def kunci(H, mat="Brass", l=.055, w=.024, seed=1, t=.002):
    """A key hanging down from the origin in the x-y plane."""
    H.solid(mat, key_shape(l, w, 5, seed), (0, -w * .30, 0), R, UP, t, back=True)


@part
def gantungan_kunci(H, n=7, r=.032, mats=("Tin", "Brass", "Steel")):
    """A ring of keys hanging from the origin."""
    t = np.linspace(0, 2 * np.pi, 25); H.bent("Steel", np.stack([r * np.sin(t), -r + r * np.cos(t), 0 * t], 1), .0022, 5, step=.01)
    for i in range(n):
        a = (i - (n - 1) / 2) * .26
        with H.at(r * np.sin(a) * .95, -r - r * np.cos(a) * .95, (i % 3 - 1) * .004, (i * 40) % 90 - 45, roll=np.degrees(a) * .8, solid=False):
            H.kunci(mats[i % len(mats)], .052, .022, i)


@part
def kunci_besar(H, l=1.0, mat="Gold", hang=False):
    """The big golden key that serves as a sign, lying along x with its bow at the left, back at z = 0."""
    b = l * .19; s = Point(-l / 2 + b, 0).buffer(b, 16).difference(Point(-l / 2 + b * .62, 0).buffer(b * .30, 12)); w = l * .050; q = [(-l / 2 + b * 1.7, -w), (l / 2 - .02, -w), (l / 2, 0), (l / 2 - .02, w), (-l / 2 + b * 1.7, w)]; s = s.union(Polygon(q)); s = s.union(unary_union([rect(l * x, -w - l * h, l * (x + .055), -w + .001) for x, h in ((.22, .055), (.30, .035), (.375, .06))])).buffer(-l * .006).buffer(l * .006); H.solid(mat, s, (0, 0, 0), R, UP, l * .035, back=True); H.solid("Brass", rect(-l / 2 + b * 2.0, -w * .22, l / 2 - .06 * l, w * .22), (0, 0, l * .035), R, UP, l * .008)
    if hang:
        [H.rod("Black", (x, w * .6 if x > 0 else b * .9, l * .02), (x, hang, l * .02), .004, 5) for x in (-l * .30, l * .30)]


@part
def gembok(H, s=1., mat="Brass", up=False, open_=False):
    """A padlock lying on its back (up: standing)."""
    with H.at(0, .009 * s if not up else 0, 0, pitch=-90 if not up else 0, solid=False):
        H.soft(mat, (0, .022 * s, 0), (.042 * s, .040 * s, .017 * s), .005 * s, .2); r = .013 * s; t = np.linspace(0, np.pi, 11); d = .022 * s if open_ else .012 * s; H.bent("Chrome", np.vstack([[(r, .036 * s, 0)], np.stack([r * np.cos(t), .042 * s + d + r * np.sin(t), 0 * t], 1), [(-r, .042 * s + d - .01 * s * open_, 0)] if open_ else [(-r, .036 * s, 0)]]), .0036 * s, 7, step=.006); H.turned("Dark", (0, .016 * s, .0085 * s), F, [(0, .005 * s), (.0006, .005 * s), (.0008, 0)], 12)


@part
def papan_kunci(H, w=.55, h=.42, rows=3, cols=8, stand=True, double=True):
    """A board full of key blanks on hooks, its back at z = 0."""
    H.P(-w / 2, w / 2, 0, h, -.014, 0, mat="Panel", bevel=.003); [H.P(-w / 2 + .01, w / 2 - .01, y, y + .012, 0, .008, mat="Teak", bevel=.002) for y in (.008, h - .02)]
    for r in range(rows):
        for c in range(cols):
            x, y = (c - (cols - 1) / 2) * w * .92 / cols, h * .93 - (r + .15) * h * .88 / rows; H.rod("Steel", (x, y, 0), (x, y + .003, .020), .0016, 4)
            if rows * cols > 30:                                         # a big board: flat keys, or the file grows too large
                l, g = min(.075, h * .55 / rows), min(.032, w * .6 / cols); H.sheet("Brass" if r < rows - 1 or c % 3 == 0 else "Tin", affinity.rotate(key_shape(l, g, 3, int(H.r.integers(90))), H.r.uniform(-7, 7), origin=(0, 0)), (x, y - g * .3, .009), R, UP); continue
            for k in range(2 if double else 1):
                with H.at(x, y + .002, .007 + k * .007, 0, roll=H.r.uniform(-7, 7), solid=False):
                    H.kunci("Brass" if r < rows - 1 or c % 3 == 0 else "Tin", min(.075, h * .55 / rows), min(.032, w * .6 / cols), int(H.r.integers(90)), .0018)
    if stand:
        [H.solid("Panel", Polygon([(0, 0), (.16, 0), (0, h * .45)]), (s * (w / 2 - .03), 0, -.014), -np.array(F), UP, .014, back=True) for s in (-1, 1)]


@part
def mesin_kunci(H):
    """The key-copying machine: motor, cutting wheel, brush wheel and two small vises."""
    H.soft("LightGrey", (0, .035, 0), (.42, .05, .26), .010, .4); [H.lathe("Black", (x, 0, z), [(0, .02), (.012, .018)], 12) for x in (-.18, .18) for z in (-.1, .1)]; H.turned("Grey", (-.20, .135, -.03), R, [(0, 0), (.004, .06), (.02, .070), (.19, .070), (.205, .058), (.21, 0)], 28); [H.rod("Dark", (-.17, .135 + .071 * np.sin(a), -.03 + .071 * np.cos(a)), (-.02, .135 + .071 * np.sin(a), -.03 + .071 * np.cos(a)), .0035, 4) for a in np.arange(18) * np.pi / 9]; H.box("Dark", -.14, -.06, .198, .222, -.06, .0)
    H.box("LightGrey", .03, .07, .06, .16, -.07, .01); H.turned("Steel", (.0, .135, -.03), R, [(0, .012), (.20, .012)], 12); H.turned("Chrome", (.085, .135, -.03), R, [(0, 0), (0, .052), (.010, .052), (.010, 0)], 30); H.turned("Orange", (.105, .135, -.03), R, [(0, 0), (0, .040), (.016, .040), (.016, 0)], 24); H.turned("Dark", (.135, .135, -.03), R, [(0, 0), (0, .066), (.022, .066), (.022, 0)], 26)
    H.box("Steel", -.10, .13, .06, .078, .055, .085); H.rod("Chrome", (-.12, .085, .10), (.16, .085, .10), .008, 10); [(H.soft("Steel", (x, .10, .075), (.045, .035, .05), .004, .2), H.rod("Chrome", (x, .115, .075), (x, .145, .075), .005, 7), H.rod("Black", (x - .018, .146, .075), (x + .018, .146, .075), .005, 7)) for x in (-.05, .06)]; H.rod("Chrome", (.13, .09, .09), (.20, .11, .13), .006, 8); H.turned("Black", (.20, .11, .13), (.7, .2, .4), [(0, .010), (.05, .012), (.052, 0)], 12); H.box("Red", -.18, -.15, .06, .068, .10, .118)
    with H.at(.075, .118, .072, 90, pitch=0, roll=88, solid=False):
        H.kunci("Brass", .05, .022, 3)


@part
def bor_duduk(H, h=.46):
    """A drill press."""
    s = h / .46; H.soft("LightGrey", (0, .022, 0), (.22, .044, .30), .008, .3); H.soft("LightGrey", (0, .20, -.09), (.11, .34, .10), .014, .3); H.soft("LightGrey", (0, .33, .0), (.12, .14, .26), .020, .3); H.soft("Dark", (0, .415, -.02), (.125, .055, .27), .018, .3); H.box("Red", -.03, .03, .40, .42, .114, .118); H.lathe("Steel", (0, .20, .08), [(0, 0), (.0, .004), (.03, .004), (.03, .014), (.07, .018), (.07, .012), (.10, .012)], 16); H.box("Steel", -.09, .09, .115, .130, .0, .16); H.box("Iron", -.03, .03, .044, .115, .03, .10); H.soft("Iron", (-.03, .145, .08), (.07, .028, .05), .004, .2); H.rod("Chrome", (-.07, .145, .08), (-.13, .145, .08), .005, 7); H.rod("Chrome", (-.13, .125, .08), (-.13, .165, .08), .004, 6)
    H.turned("Steel", (.06, .28, .03), R, [(0, .022), (.03, .022), (.031, 0)], 16)
    for a in (.9, 3.0, 5.1):
        q = np.array([.078, .28 + .10 * np.sin(a), .03 + .10 * np.cos(a)]); H.rod("Chrome", (.075, .28, .03), q, .0045, 6); H.lump("Black", q, .022, .010, 0, 0, 1, 1, 0)
    H.block(-.11, .11, -.15, .15, h)


@part
def ragum(H, s=1., base=True):
    """A bench vise, its jaws open along x."""
    with H.at(0, .02 if base else 0, 0, s=s, solid=False):
        H.lathe("Navy", (0, 0, 0), [(0, 0), (0, .05), (.012, .05), (.02, .035), (.045, .035)], 20); H.soft("Navy", (-.01, .062, 0), (.13, .038, .055), .006, .2); H.soft("Navy", (-.035, .10, 0), (.035, .055, .085), .005, .2); H.soft("Navy", (.052, .095, 0), (.032, .06, .085), .005, .2); H.box("Steel", -.018, -.012, .098, .128, -.040, .040); H.box("Steel", .030, .036, .098, .128, -.040, .040); H.rod("Chrome", (.06, .068, 0), (.125, .068, 0), .010, 10); H.rod("Chrome", (.115, .02, .02), (.115, .118, -.02), .005, 7); [H.lump("Chrome", q, .012, .007, 0, 0, 1, 1, 0) for q in ((.115, .02, .02), (.115, .118, -.02))]
    if base:
        H.P(-.09, .09, 0, .02, -.075, .075, mat="Panel")


@part
def kaleng_oli(H):
    """An oil can with a long spout."""
    H.lathe("Tin", (0, 0, 0), [(0, 0), (0, .038), (.075, .036), (.10, .022), (.105, .015), (.125, .015), (.127, 0)], 24); H.bent("Tin", [(0, .125, 0), (.004, .16, 0), (.04, .20, 0), (.075, .205, 0)], .0032, 6, step=.01); H.bent("Tin", [(-.034, .02, 0), (-.066, .03, 0), (-.062, .09, 0), (-.02, .10, 0)], .004, 6, step=.01); H.beam("Red", (-.014, .13, 0), (-.05, .142, 0), .006, .014)


@part
def set_kikir(H):
    """A leather roll with files."""
    H.soft("Brown", (0, .005, 0), (.24, .010, .17), .004, .3); H.turned("Brown", (-.12, .012, -.085), F, [(0, 0), (0, .013), (.17, .013), (.17, 0)], 14); H.box("Teak", -.115, .118, .010, .013, .005, .075)
    for i in range(7):
        x = -.09 + i * .031; H.rod("Steel", (x, .015, -.07), (x, .015, .01), .0036, 5); H.rod("Panel", (x, .016, .01), (x, .016, .065), .0055, 7)
    H.box("Brown", -.17, -.12, .002, .006, -.012, .012); H.lathe("Brass", (-.158, .006, 0), [(0, .006), (.002, .005), (.003, 0)], 10)


@part
def jangka_sorong(H, l=.21):
    """A vernier caliper."""
    H.box("Brass", 0, l, 0, .004, -.008, .008); H.solid("Brass", Polygon([(0, -.006), (.020, -.006), (.008, -.050), (0, -.050)]), (0, 0, 0), R, B, .004, back=True); H.solid("Brass", Polygon([(0, .006), (.016, .006), (.004, .030), (0, .030)]), (0, 0, 0), R, B, .004, back=True); H.solid("Brass", Polygon([(.055, -.013), (.115, -.013), (.115, .013), (.055, .013)]).union(Polygon([(.040, -.05), (.048, -.05), (.060, -.012), (.040, -.012)])), (0, .0005, 0), R, B, .005, back=True); [H.box("Dark", x, x + .0007, .0041, .0043, .001, .007 if i % 5 else -.002) for i, x in enumerate(np.arange(.12, l - .004, .0045))]


@part
def rumah_kunci(H):
    """A door lock with its plate and lever, standing."""
    H.box("Steel", -.012, .012, 0, .17, -.075, .0); H.box("Steel", -.014, .014, -.0, .20, .0, .004); H.box("Brass", -.008, .008, .105, .130, .004, .022); H.box("Brass", -.006, .006, .05, .075, .004, .016)
    for s, x in ((1, .020), (-1, -.020)):
        H.soft("Tin", (x, .10, -.04), (.006, .20, .045), .0025, .2); H.turned("Tin", (x, .135, -.04), (s, 0, 0), [(0, .010), (.035, .010)], 12); H.beam("Tin", (x + s * .035, .135, -.035), (x + s * .035, .135, -.14), .012, .016, R); H.turned("Dark", (x + s * .003, .055, -.04), (s, 0, 0), [(0, .009), (.0008, .009), (.001, 0)], 12)


@part
def kunci_mobil(H, blade=True):
    """A car key with buttons, lying down."""
    H.soft("Dark", (0, .008, 0), (.036, .015, .060), .007, .2); [H.soft("Grey", (0, .0155, z), (.018, .003, .011), .0014, .2) for z in (-.016, 0, .016)]
    if blade:
        H.solid("Steel", Polygon([(-.005, 0), (.005, 0), (.005, .040), (0, .046), (-.005, .040)]), (0, .006, -.028), R, B, .0025, back=True)
    else:
        t = np.linspace(0, 2 * np.pi, 13); H.bent("Steel", np.stack([.009 * np.cos(t), 0 * t + .006, -.038 + .009 * np.sin(t)], 1), .0016, 5, step=.01)


@part
def kotak_sekat(H, w=.34, d=.24, what="keys", mat="Panel", h=.045, grid=(4, 2)):
    """A sorting box with compartments: keys or small colourful parts."""
    a, b = grid; H.box(mat, -w / 2, w / 2, 0, .006, -d / 2, d / 2); [H.box(mat, *q) for q in ((-w / 2, w / 2, 0, h, d / 2 - .010, d / 2), (-w / 2, w / 2, 0, h, -d / 2, -d / 2 + .010), (-w / 2, -w / 2 + .010, 0, h, -d / 2, d / 2), (w / 2 - .010, w / 2, 0, h, -d / 2, d / 2))]; [H.box(mat, x - .003, x + .003, .006, h - .006, -d / 2, d / 2) for x in (-w / 2 + w * i / a for i in range(1, a))]; [H.box(mat, -w / 2, w / 2, .006, h - .006, z - .003, z + .003) for z in (-d / 2 + d * i / b for i in range(1, b))]
    for i in range(a):
        for j in range(b):
            x, z = -w / 2 + w * (i + .5) / a, -d / 2 + d * (j + .5) / b
            if what == "keys":
                for k in range(3):
                    with H.at(x + H.r.uniform(-.01, .01), .010 + k * .004, z + H.r.uniform(-.015, .005), H.r.uniform(-50, 50), pitch=-86, solid=False):
                        H.kunci("Tin" if (i + j) % 2 else "Brass", .045, .022, i * 7 + j * 3 + k)
            else:
                m = ("Mustard", "Sky", "Red", "Brass", "Grey", "Teal")[(i * b + j) % 6]; [H.turned(m if k % 3 else "Steel", (x + H.r.uniform(-.3, .3) * w / a, .010 + (k // 4) * .007, z + H.r.uniform(-.3, .3) * d / b), (H.r.uniform(-.4, .4), 1, H.r.uniform(-.4, .4)), [(0, .004), (0, .011), (.005, .011), (.005, .004)], 10) for k in range(9)]


@part
def aki(H, clips=True):
    """A car battery with clips and its small inverter."""
    H.soft("Dark", (0, .085, 0), (.24, .17, .16), .008, .3); H.box("Black", -.122, .122, .165, .188, -.082, .082); H.pic("aki", lambda: _aki(), (-.085, .035, .0805), R, .17, .095)
    for x, m in ((-.085, "Black"), (.085, "Red")):
        H.lathe("Tin", (x, .186, -.04), [(0, .012), (.018, .011), (.019, 0)], 12)
        if clips:
            H.beam(m, (x, .205, -.045), (x * 1.05, .245, .0), .016, .020); H.beam("Steel", (x, .196, -.035), (x, .215, -.025), .012, .014); H.hose(m, [(x * 1.05, .245, 0), (x * 1.3, .22, .09), (.20 + x * .1, .08, .15), (.20 + x * .1, .03, .10), (.21 + x * .1, .03, .07)], .0045)
    H.block(-.12, .12, -.08, .08, .19)


def _aki():
    im = Image.new("RGB", (340, 190), (196, 60, 48)); d = ImageDraw.Draw(im); d.polygon([(0, 190), (0, 130), (340, 70), (340, 190)], fill=(238, 234, 226)); d.text((170, 56), "AKI AWET", (255, 255, 255), f_(56), "mm"); d.text((190, 146), "12 VOLT", (40, 40, 44), f_(48), "mm"); return im


@part
def inverter(H):
    H.soft("Tin", (0, .028, 0), (.16, .056, .10), .005, .3); [H.box("Dark", -.07, .07, .057, .059, z, z + .004) for z in np.arange(-.036, .036, .012)]; H.box("Black", .081, .083, .012, .044, -.03, .01); H.box("Red", .081, .084, .02, .03, .02, .035)


@part
def lampu_belajar(H):
    """An arm lamp on a clamp."""
    H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .055), (.012, .052), (.016, .012), (.03, .010)], 22); p, q, e = np.array([0, .03, 0]), np.array([.07, .20, 0]), np.array([-.05, .36, .02])
    for z in (-.008, .008):
        H.rod("Dark", p + [0, 0, z], q + [0, 0, z], .0035, 6); H.rod("Dark", q + [0, 0, z], e + [0, 0, z], .0035, 6)
    [H.lump("Black", c, .024, .010, 0, 0, 1, 1, 0) for c in (p, q, e)]
    with H.at(*e, 0, roll=40, solid=False):
        H.lathe("Dark", (0, -.115, 0), [(.0, .066), (.035, .055), (.075, .030), (.085, .020), (.12, .018), (.125, 0)], 24); H.lathe("Cream", (0, -.115, 0), [(.075, .028), (.036, .053), (.001, .064)], 24); H.lathe("Lamp", (0, -.105, 0), [(0, 0), (.006, .018), (.022, .024), (.05, .012)], 14)


# --- tyre repair, roadside -------------------------------------------------------------------------------------------------------------------------
@part
def ban(H, r=.29, w=.095, rim=.62, mat="Tyre"):
    """A tyre lying flat, with tread blocks."""
    k = r * rim; y = w / 2; t = np.linspace(-.5 * np.pi, .5 * np.pi, 9); prof = [(y - .42 * w, k)] + [(y + .5 * w * np.sin(a), k + (r - k) * (.45 + .55 * np.cos(a) ** .55)) for a in t] + [(y + .42 * w, k), (y + .30 * w, k + .012), (y - .30 * w, k + .012), (y - .42 * w, k)]; H.turned(mat, (0, 0, 0), UP, prof, 40)
    for i in range(36):
        a = 2 * np.pi * i / 36
        with H.at(0, y, 0, np.degrees(a), solid=False):
            for s in (-1, 1):
                H.box("Black", -.014, .012, min(s * .006, s * w * .28), max(s * .006, s * w * .28), r - .010, r + .003)


@part
def ban_berdiri(H, r=.29, w=.095, n=1, rim=False):
    """Tyres standing on their tread, side by side along z."""
    for i in range(n):
        with H.at(0, r, i * (w + .02) - w / 2, 0, pitch=90, solid=False):
            H.ban(r, w)
            if rim:
                H.turned("Steel", (0, w * .5, 0), UP, [(-w * .3, r * .60), (-.01, r * .56), (.01, r * .56), (w * .3, r * .60)], 32); H.turned("Steel", (0, w * .5, 0), UP, [(-.04, 0), (-.04, .03), (.04, .03), (.04, 0)], 14); [H.rod("Steel", (.028 * np.cos(a), w * .5 + .02 * (-1) ** j, .028 * np.sin(a)), (r * .57 * np.cos(a + .3 * (-1) ** (j // 2)), w * .5, r * .57 * np.sin(a + .3 * (-1) ** (j // 2))), .0016, 3) for j, a in enumerate(np.arange(24) * np.pi / 12)]


@part
def kompresor(H, l=.80, mat="Red", engine=True, sign=None):
    """An air compressor: a lying tank on wheels with an engine on top."""
    r = .145; y = .26; H.turned(mat, (-l / 2, y, 0), R, [(0, 0), (.01, r * .5), (.04, r * .85), (.08, r), (l - .08, r), (l - .04, r * .85), (l - .01, r * .5), (l, 0)], 30); [H.turned("Tyre", (-l * .32, .09, z), F, [(-.025, 0), (-.025, .07), (-.018, .09), (.018, .09), (.025, .07), (.025, 0)], 24) for z in (-.17, .17)]; H.rod("Iron", (-l * .32, .09, -.17), (-l * .32, .09, .17), .010, 8); H.rod(mat, (l * .30, .0, 0), (l * .30, y - r + .02, 0), .02, 8); H.box("Black", l * .30 - .04, l * .30 + .04, 0, .014, -.05, .05); H.box(mat, -l * .36, l * .30, y + r - .012, y + r + .012, -.10, .10)
    t = y + r + .012
    if engine:
        H.soft("Dark", (-.18, t + .10, 0), (.20, .20, .17), .015, .3); [H.box("Tin", -.275, -.085, t + .05 + i * .024, t + .058 + i * .024, -.092, .092) for i in range(6)]; H.turned("Cream", (-.18, t + .20, 0), UP, [(0, .06), (.03, .055), (.035, 0)], 20); H.soft("Iron", (.14, t + .07, 0), (.14, .14, .15), .015, .3); [H.box("Iron", .085, .195, t + .14 + i * .018, t + .148 + i * .018, -.06, .06) for i in range(5)]; H.turned("Black", (.14, t + .10, .10), F, [(0, 0), (0, .12), (.03, .12), (.03, .10), (.01, .09), (.01, .03), (.03, .03), (.03, 0)], 30); H.turned("Black", (-.18, t + .10, .10), F, [(0, 0), (0, .05), (.03, .05), (.03, 0)], 20)
        for s in (-1, 1):
            H.rod("Black", (-.18, t + .10 + s * .05, .118), (.14, t + .10 + s * .12, .118), .006, 5)
    H.turned("Steel", (l * .34, t + .02, 0), F, [(0, 0), (0, .035), (.016, .035), (.016, .031)], 20); H.turned("Sheet", (l * .34, t + .02, .014), F, [(0, .031), (.001, 0)], 20); H.rod("Brass", (l * .34, t - .06, 0), (l * .34, t - .012, 0), .008, 7); H.bent("Black", [(-l * .42, y + .05, -.10), (-l * .56, y + .12, -.10), (-l * .58, y + .42, -.10), (-l * .58, y + .42, .10), (-l * .56, y + .12, .10), (-l * .42, y + .05, .10)], .012, 7, step=.05); H.hose("Black", [(l * .46, y + .06, 0), (l * .62, y + .02, .06), (l * .64, .05, .16), (l * .48, .012, .30), (l * .20, .012, .30), (l * .06, .012, .20)], .010); H.block(-l / 2, l / 2, -.17, .17, t + .1)


@part
def papan_kayu(H, key, words, w=.62, h=.36, back=(222, 206, 172), ink=(178, 44, 36), post=0., size=None, frame="Panel", glow=0, two=True):
    """A hand-painted board; words: its lines; post: the height it stands at on a pole (0: it hangs, its lower left corner at the origin's left)."""
    def draw():
        n, m = 640, int(640 * h / w); im = image(back, noise(512, (60, .05), (5, .03), (1.5, .02), seed=len(key))).resize((n, m)); d = ImageDraw.Draw(im); k = len(words)
        for i, t in enumerate(words):
            s = min(int(m / k * .72), int(n * 1.5 / max(3, len(t)))) if size is None else int(size * n); s = min(s, next(q for q in range(400, 8, -2) if d.textlength(t, font=pt(q, BLACK)) < n * .88)); d.text((n / 2, m * (i + .5) / k), t, ink if i % 2 == 0 else tuple(int(v * .5) for v in ink), pt(s, BLACK), "mm")
        return im
    y = post
    H.box(frame, -w / 2, w / 2, y, y + h, -.018, .0); H.pic(key, draw, (-w / 2 + .012, y + .012, .0012), R, w - .024, h - .024, glow=glow)
    if two:
        H.pic(key, draw, (w / 2 - .012, y + .012, -.0192), L, w - .024, h - .024, glow=glow)
    if post:
        H.box(frame, -.022, .022, 0, y + h * .5, -.055, -.018)


@part
def rak_bensin(H, w=.62, rows=2, colours=("Fuel1", "Fuel2"), sign=None):
    """A wooden rack with litre bottles of petrol."""
    for m, c in (("Fuel1", (218, 190, 70)), ("Fuel2", (206, 112, 54)), ("Fuel3", (110, 160, 196))):
        if m not in H.B.mats:
            H.M(m, lin(c), .12, 0, alpha=.82, coat=.6)
    for n, l in (("Cork", "Card"), ("Cloth", "Beige")):
        if n not in H.B.mats:
            LOOK[l](H.M, n)
    n = int(w / .115); h = rows * .44 + .06
    for x in (-w / 2, w / 2):
        [H.P(x - .014, x + .014, 0, h, z - .014, z + .014, along="y", mat="Teak", bevel=.003) for z in (-.09, .09)]
    for r in range(rows):
        y = .06 + r * .44; H.P(-w / 2, w / 2, y, y + .016, -.10, .10, mat="Wood"); [H.P(-w / 2, w / 2, y + .15, y + .175, z - .007, z + .007, mat="Wood") for z in (-.098, .098)]
        for i in range(n):
            H.fuel((i - (n - 1) / 2) * w * .94 / n, 0, y + .016, colours[(r + i // 3) % len(colours)])
    H.block(-w / 2, w / 2, -.10, .10, h)


@part
def kerucut(H, h=.68, bands=2, mat="Orange"):
    """A traffic cone."""
    b = h * .27; H.solid(mat, rect(-b, -b, b, b).buffer(-.03).buffer(.03), (0, 0, 0), R, B, .03, back=True); f = lambda k: b * .78 * (1 - k) + .022 * k; q = [(0, 0)] + ([(.40, 1), (.58, 0), (.68, 1), (.80, 0)] if bands == 2 else [(.45, 1), (.70, 0)] if bands == 1 else []) + [(1, 0)]
    for (a, m), (c, _) in zip(q, q[1:]):
        H.lathe("White" if m else mat, (0, .03, 0), [((h - .03) * a, f(a)), ((h - .03) * c, f(c))] + ([((h - .03) * 1., .014), ((h - .03) * .9, .012)] if c == 1 else []), 26)
    H.block(-b, b, -b, b, h)


@part
def pembatas_plastik(H, l=1.15, h=.80, mat="Orange"):
    """A plastic road barrier filled with water."""
    s = Polygon([(-.24, 0), (.24, 0), (.22, .16), (.13, .28), (.11, .80 * h / .8), (-.11, .80 * h / .8), (-.13, .28), (-.22, .16)]).buffer(-.02).buffer(.02); H.solid(mat, s, (-l / 2, 0, 0), B, UP, l, back=True, tex=.8)
    for i in range(3):
        for s_ in (-1, 1):
            x = (i - 1) * l * .29; o, a = ((x - .055, .36, s_ * .131), R) if s_ > 0 else ((x + .055, .36, s_ * .131), L); H.solid("OrangeDark", rect(0, 0, .11, .30).buffer(-.02).buffer(.02), o, a, UP, .004)
    for x in (-l * .24, l * .24):
        [H.box("Black", x - .10, x + .10, -.0, .075, s_ * .236 - .004, s_ * .236 + .004) for s_ in (-1, 1)]
    H.lathe(mat, (0, h - .004, 0), [(0, .06), (.03, .055), (.034, 0)], 18); [H.box(mat, s_ * (l / 2 + .02) - .03, s_ * (l / 2 + .02) + .03, .30, .62, -.05, .05) for s_ in (-1, 1)]; [H.box("White", -l * .42, l * .42, .64, .70, s_ * .1215 - .003, s_ * .1215 + .003) for s_ in (-1, 1)]; H.block(-l / 2, l / 2, -.22, .22, h)


LOOK["OrangeDark"] = lambda M, n: M(n, lin((176, 78, 36)), .6)


@part
def pembatas_beton(H, l=1.25, h=.78):
    """A concrete barrier with black and yellow arrows."""
    s = Polygon([(-.26, 0), (.26, 0), (.26, .07), (.14, .26), (.09, h), (-.09, h), (-.14, .26), (-.26, .07)]); H.solid("Concrete", s, (-l / 2, 0, 0), B, UP, l, back=True, tex=1.)
    def draw():
        n, m = 900, 420; y, x = np.mgrid[:m, :n]; u = (x + np.abs(y - m / 2) * 1.0) % 220 < 110; a = np.where(u[..., None], (226, 176, 58), (58, 56, 54)).astype(float); k = np.clip((noise(1024, (14, 1), (3, .5), seed=4)[:m, :n] - .95) * 3, 0, 1)[..., None]; return Image.fromarray(np.clip(a * (1 - k) + np.array((158, 154, 146)) * k, 0, 255).astype(np.uint8))
    t = np.array([0, h - .26, -.05]); q = np.linalg.norm(t); w = l * .86
    for s_ in (-1, 1):
        o = np.array([-s_ * w / 2, .275, s_ * .1405]); u = np.array([0, h - .30, -s_ * (.05 * (h - .30) / (h - .26))]); d = np.linalg.norm(u); H.pic("panah beton", draw, o, np.array(R) * s_, w, d, u / d, rough=.9)
    [H.bent("Iron", [(x, h - .01, 0), (x, h + .06, 0), (x + .09, h + .06, 0), (x + .09, h - .01, 0)], .010, 6, step=.03) for x in (-l * .36, l * .28)]; H.block(-l / 2, l / 2, -.26, .26, h)


@part
def rambu_jalan(H, words="JL. MERDEKA", h=2.3):
    """A green street sign on a pole."""
    H.rod("Tin", (0, 0, 0), (0, h, 0), .032, 14); H.lathe("Tin", (0, h, 0), [(0, .033), (.012, .02), (.014, 0)], 14)
    def draw():
        im = image((46, 118, 84), noise(256, (40, .04), seed=3)).resize((800, 300)); d = ImageDraw.Draw(im); d.rounded_rectangle((12, 12, 788, 288), 30, outline=(240, 244, 238), width=9); d.text((400, 118), words, (244, 246, 240), pt(100, BOLD), "mm"); d.line((300, 222, 500, 222), fill=(244, 246, 240), width=14); d.polygon([(290, 222), (330, 196), (330, 248)], fill=(244, 246, 240)); d.polygon([(510, 222), (470, 196), (470, 248)], fill=(244, 246, 240)); return im
    H.box("Tin", -.42, .42, h - .42, h - .105, .030, .038); [H.pic("nama jalan", draw, *q, .84, .315) for q in (((-.42, h - .42, .0395), R), ((.42, h - .42, .0285), L))]; [H.lathe("Tin", (0, y, 0), [(0, .038), (.03, .038)], 14) for y in (h - .36, h - .20)]; H.lathe("Concrete", (0, 0, 0), [(0, .09), (.03, .08), (.034, 0)], 16); H.block(-.05, .05, -.05, .05, h)


@part
def cermin_cembung(H, h=2.25, r=.40):
    """A convex traffic mirror with a hood."""
    H.rod("Tin", (0, 0, 0), (0, h - r * .3, 0), .036, 14); H.lathe("Concrete", (0, 0, 0), [(0, .13), (.05, .11), (.054, 0)], 18)
    def draw():
        n = 512; y, x = np.mgrid[:n, :n] / n * 2 - 1; q = np.sqrt(x * x + y * y); k = np.arcsin(np.clip(q, 0, 1)) / (np.pi / 2); Y = y / (q + 1e-6) * k; X_ = x / (q + 1e-6) * k; sky = np.array((176, 200, 216.)) + (Y[..., None] + .2) * 60; road = np.array((112, 112, 114.)); lawn = np.array((112, 128, 96.)); g = np.where((np.abs(X_) < .10 + .75 * np.clip(Y - .05, 0, 1))[..., None], road, lawn); a = np.where((Y < .05 + .05 * np.sin(X_ * 14))[..., None], sky, g); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    m = "Gambar cembung"
    if m not in H.B.mats:
        H.M(m, image=draw(), rough=.06)
    c = np.array([0, h, .06]); T = np.linspace(0, 2 * np.pi, 41); g, uv = [], []
    for k in (.001, .35, .65, .85, 1.):
        g.append(c + np.stack([r * k * np.cos(T), r * k * np.sin(T), 0 * T + .10 * (1 - k * k)], 1)); uv += [(.5 + .5 * k * np.cos(a), .5 + .5 * k * np.sin(a)) for a in T]
    p, tr, n, _ = skin(np.array(g[::-1])); q = np.vstack([np.array(uv[41 * i:41 * (i + 1)]) for i in range(5)][::-1]); H.put(m, turn_in(p, tr, n * np.sign(n[:, 2:3] + 1e-9), q)) if len(p) == len(q) else None
    H.turned("Orange", c - [0, 0, .02], F, [(0, 0), (0, r * .9), (.01, r + .035), (.035, r + .035), (.035, r - .005)], 44); t = np.linspace(.35, np.pi - .35, 21); g = np.array([[c + [(r + .035) * np.cos(a), (r + .035) * np.sin(a), z] for a in t] for z in (.0, .13)]); H.put("Orange", turn_in(*skin(g, False, True))); H.turned("Tin", c - [0, 0, .09], F, [(0, .05), (.07, .05)], 14); H.block(-.05, .05, -.05, .05, h)


@part
def lampu_jalan(H, h=4.6, arm=1.1):
    """A street lamp, its arm towards +z."""
    H.lathe("Tin", (0, 0, 0), [(0, .13), (.02, .13), (.03, .085), (.5, .075), (.52, .055), (h * .84, .040)], 18); H.bent("Tin", [(0, h * .83, 0), (0, h * .95, .05), (0, h, .30), (0, h + .04, arm)], .032, 10, step=.12); H.soft("Tin", (0, h + .035, arm + .18), (.20, .085, .50), .035, .4); H.box("Neon", -.07, .07, h - .012, h - .004, arm + .02, arm + .36); [H.lathe("Steel", (.10 * np.cos(a), .02, .10 * np.sin(a)), [(0, .012), (.016, .012), (.017, 0)], 6) for a in np.arange(4) * np.pi / 2 + .78]; H.block(-.13, .13, -.13, .13, h)


@part
def bak_sampah(H, mat="Green", h=1.02, open_=0):
    """A bin on two wheels."""
    w, d = .48, .50; H.tub(mat, 0, .05, 0, w, d, h - .14, .80, .010); H.box(mat, -w / 2 - .012, w / 2 + .012, h - .12, h - .085, -d / 2 - .012, d / 2 + .012)
    with H.at(0, h - .085, -d / 2, pitch=-open_):
        H.soft(mat, (0, .030, d / 2 + .01), (w + .035, .058, d + .045), .024, .5); H.box(mat, -.14, .14, .012, .032, d + .02, d + .05)
    H.rod(mat, (-w * .40, h - .10, -d / 2 - .06), (w * .40, h - .10, -d / 2 - .06), .014, 9); [H.box(mat, x - .014, x + .014, h - .118, h - .082, -d / 2 - .07, -d / 2) for x in (-w * .38, w * .38)]
    for x in (-w * .44, w * .44):
        H.turned("Tyre", (x - .025, .095, -d * .38), R, [(0, 0), (0, .07), (.008, .095), (.042, .095), (.05, .07), (.05, 0)], 24)
    H.rod("Iron", (-w * .44, .095, -d * .38), (w * .44, .095, -d * .38), .010, 8)
    def draw():
        im = Image.new("RGB", (240, 240), dict(Green=(78, 138, 92), Yellow=(230, 186, 70)).get(mat, (120, 120, 120))); q = ImageDraw.Draw(im); c = (240, 244, 236) if mat == "Green" else (70, 60, 40); q.ellipse((20, 20, 220, 220), outline=c, width=10); q.polygon([(80, 80), (160, 80), (150, 185), (90, 185)], outline=c, width=9); q.line((68, 74, 172, 74), fill=c, width=9); q.line((106, 60, 134, 60), fill=c, width=9); return im
    k = np.array([0, h - .14, d * .10]); u = k / np.linalg.norm(k); H.pic(f"tempat sampah {mat}", draw, np.array([-.09, .05, d * .40]) + k * .45 + [0, 0, .0025], R, .18, .18, u); H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def pagar_kuning(H, l=.95, h=.72):
    """A bent rail with black and yellow bands."""
    p = bend([(-l / 2, 0, 0), (-l / 2, h, 0), (l / 2, h, 0), (l / 2, 0, 0)], .12); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; m = int(s[-1] / .14)
    for i in range(m):
        t = np.linspace(s[-1] * i / m, s[-1] * (i + 1) / m, 6); H.bent("Kuning" if i % 2 else "Hitam", np.stack([np.interp(t, s, p[:, k]) for k in range(3)], 1), .034, 12, step=.05)
    for i in range(6):
        H.rod("Kuning" if i % 2 else "Hitam", (-l / 2 + l * i / 6, h * .5, 0), (-l / 2 + l * (i + 1) / 6, h * .5, 0), .026, 10)
    [H.lathe("Iron", (x, 0, 0), [(0, .075), (.012, .075), (.013, 0)], 16) for x in (-l / 2, l / 2)]; H.block(-l / 2, l / 2, -.04, .04, h)


@part
def lubang_got(H, r=.31):
    """A round manhole cover, flat on the road."""
    H.lathe("Concrete", (0, 0, 0), [(0, r + .06), (.010, r + .055), (.010, r)], 36); H.lathe("Iron", (0, .0, 0), [(.012, r - .004), (.013, 0)], 36); [H.box("CastIron", x - .024, x + .024, .012, .017, z - .024, z + .024) for x in np.arange(-.24, .25, .08) for z in np.arange(-.24, .25, .08) if np.hypot(x, z) < r - .05]


# --- money changer ----------------------------------------------------------------------------------------------------------------------------------------
@part
def koin_gulung(H, mat="Brass", lying=False, l=.075, r=.0135):
    """A roll of coins in paper."""
    with H.at(0, r if lying else 0, 0, roll=90 if lying else 0, solid=False):
        H.lathe("Card", (0, 0, 0), [(0, r - .003), (0, r), (l, r), (l, r - .003)], 18); H.lathe(mat, (0, -.0015, 0), [(0, 0), (0, r - .001), (l + .003, r - .001), (l + .003, 0)], 18); H.lathe("Paper", (0, l * .42, 0), [(0, r + .0006), (l * .16, r + .0006)], 18)


@part
def baki_koin(H, w=.19, d=.13):
    """A clear tray with loose coins in two halves."""
    H.tub("Clear", 0, 0, 0, w, d, .035, .92, .002); H.box("Clear", -.001, .001, .002, .030, -d * .46, d * .46)
    for i in range(56):
        s = -1 if i % 2 else 1; H.turned("Brass" if s > 0 else "Steel", (s * w * .23 + H.r.uniform(-.034, .034), .006 + (i // 12) * .004, H.r.uniform(-.046, .046)), (H.r.uniform(-.4, .4), 1, H.r.uniform(-.4, .4)), [(0, 0), (0, .0125), (.0018, .0125), (.0018, 0)], 12)


@part
def mesin_hitung(H):
    """A machine that counts notes."""
    g = np.array([(z, y) for z, y in smooth([(-.13, 0), (.13, 0), (.14, .045), (.09, .10), (.06, .19), (-.04, .225), (-.12, .20), (-.135, .08)], n=5)]); H.solid("LightGrey", Polygon(g), (.13, 0, 0), F, UP, .26, back=True)
    H.solid("Black", rect(-.075, -.02, .075, .04).buffer(-.01).buffer(.01), (0, .145, .082), R, unit(np.array([[0, .09, -.03]]))[0], .006); H.pic("layar hitung", lambda: _digits(), (-.045, .128, .0965), R, .055, .034, unit(np.array([[0, .09, -.03]]))[0], glow=.7); [H.turned("Red" if i == 0 else "Grey", (.030 + (i % 3) * .015, .135 + (i // 3) * .018, .094 - (i // 3) * .006), (0, .3, 1), [(0, .0055), (.004, .005), (.005, 0)], 10) for i in range(6)]
    for x in (-.045, 0, .045):
        H.turned("Dark", (x - .006, .062, .105), R, [(0, 0), (0, .034), (.012, .034), (.012, 0)], 20)
    H.box("Dark", -.085, .085, .012, .020, .10, .17); H.box("Dark", -.085, .085, .222, .230, -.09, .0); H.quad("Clear", (-.08, .225, -.05), (.08, .225, -.05), (.08, .285, -.09), (-.08, .285, -.09), both=True)
    with H.at(0, .235, -.045, 0, pitch=-14, solid=False):
        H.uang("merah", 1, .15, .066, .008, False)


def _digits():
    im = Image.new("RGB", (220, 130), (24, 40, 34)); ImageDraw.Draw(im).text((110, 66), "100", (120, 240, 170), pt(92, BLACK), "mm"); return im


@part
def tas_pinggang(H, mat="Bag2"):
    """A waist bag with its strap."""
    if mat not in H.B.mats:
        H.M(mat, image=image((150, 120, 84), noise(256, (2, .06), (20, .05), seed=8)), rough=.9)
    s = Polygon(smooth([(-.13, .10), (0, .115), (.13, .10), (.135, .05), (.09, .005), (0, -.005), (-.09, .005), (-.135, .05)], n=6)); H.solid(mat, s, (0, .005, -.03), R, UP, .06, back=True, tex=.3); H.solid(mat, Polygon(smooth([(-.085, .068), (.085, .068), (.09, .04), (.05, .012), (-.05, .012), (-.09, .04)], n=5)), (0, .005, .03), R, UP, .018, tex=.3); H.rod("Brass", (-.10, .092, .031), (.10, .092, .031), .0028, 5); H.rod("Brass", (-.07, .072, .049), (.07, .072, .049), .0025, 5); t = np.linspace(-.15, np.pi + .15, 17); H.ribbon("Dark", np.stack([.15 * np.cos(t), .070 + .035 * np.sin(t), -.02 - .13 * np.sin(t)], 1), UP, .030, .003)


@part
def megafon(H):
    """A megaphone lying on its grip, its mouth to +x."""
    c = np.array([0, .115, 0]); H.turned("White", c - [.10, 0, 0], R, [(0, 0), (0, .035), (.05, .038), (.09, .040), (.15, .055), (.21, .088), (.225, .100)], 30); H.turned("Red", c + [.120, 0, 0], R, [(0, .099), (.012, .104), (.016, .100), (.0, .086)], 30); H.turned("LightGrey", c + [.124, 0, 0], R, [(0, .098), (-.10, .035), (-.101, 0)], 28); H.turned("Red", c + [.02, 0, 0], R, [(0, 0), (0, .016), (.06, .026), (.062, 0)], 18); H.turned("Red", c - [.105, 0, 0], R, [(-.016, 0), (-.016, .032), (.004, .036), (.005, 0)], 22); H.beam("White", c + [-.03, -.03, 0], c + [-.05, -.115, 0], .032, .026, F); H.box("Red", -.018, -.008, .055, .078, -.008, .008)


@part
def botol_air(H, s=1.):
    H.lathe("WaterBlue", (0, 0, 0), [(p * s, q * s) for p, q in ((0, 0), (0, .028), (.01, .032), (.05, .032), (.055, .029), (.06, .032), (.10, .032), (.105, .029), (.11, .032), (.155, .031), (.185, .014), (.20, .013))], 18); H.lathe("Blue", (0, .198 * s, 0), [(0, .015 * s), (.017 * s, .015 * s), (.018 * s, 0)], 12); H.lathe("White", (0, .065 * s, 0), [(0, .0325 * s), (.032 * s, .0325 * s)], 18)


@part
def payung_lapak(H, cols=("Red", "Green", "Yellow", "Blue"), r=.95, h=2.15, n=8, base=True, drop=.34):
    """A parasol over a stall, its pole in a lump of concrete."""
    top = h; a = np.linspace(0, 2 * np.pi, n + 1) + np.pi / n; rib = lambda k, v: np.array([r * v * np.cos(k), top - drop * v ** 1.6, r * v * np.sin(k)])
    for m in cols:
        if m in LOOK and "Kain " + m not in H.B.mats:
            LOOK[m](lambda n_, *q, **k: H.M(n_, *q[:1], .8, 0, double=True), "Kain " + m)
    for i in range(n):
        g = []
        for v in np.linspace(.02, 1, 7):
            p, q = rib(a[i], v), rib(a[i + 1], v); g.append([p + (q - p) * u - np.array(UP) * .05 * v * 4 * u * (1 - u) * .5 for u in np.linspace(0, 1, 7)])
        g.append([q * [.985, 1, .985] - np.array(UP) * (.12 - .03 * np.cos(u * 2 * np.pi)) for u, q in zip(np.linspace(0, 1, 7), g[-1])]); H.put("Kain " + cols[i % len(cols)], turn_in(*skin(np.array(g), False, True))); H.rod("Steel", rib(a[i], .04) - np.array(UP) * .02, rib(a[i], .99) - np.array(UP) * .015, .005, 5); H.rod("Steel", (0, top - .55, 0), rib(a[i], .5) - np.array(UP) * .02, .004, 5)
    H.rod("Steel", (0, 0, 0), (0, top + .06, 0), .019, 12); H.lathe("Steel", (0, top - .57, 0), [(0, .030), (.06, .030)], 12); H.lathe("Dark", (0, top + .02, 0), [(0, .035), (.03, .012), (.07, .010), (.072, 0)], 14)
    if base:
        k = .16; H.quad("Concrete", (-k, 0, k), (k, 0, k), (k * .7, .22, k * .7), (-k * .7, .22, k * .7)); H.quad("Concrete", (k, 0, -k), (-k, 0, -k), (-k * .7, .22, -k * .7), (k * .7, .22, -k * .7)); H.quad("Concrete", (k, 0, k), (k, 0, -k), (k * .7, .22, -k * .7), (k * .7, .22, k * .7)); H.quad("Concrete", (-k, 0, -k), (-k, 0, k), (-k * .7, .22, k * .7), (-k * .7, .22, -k * .7)); q = k * .7; H.quad("Concrete", (-q, .22, q), (q, .22, q), (q, .22, -q), (-q, .22, -q)); H.block(-k, k, -k, k, .22)


@part
def spanduk(H, key, words, w=1.2, h=.55, back=(238, 230, 208), ink=(60, 52, 46), sag=.05, sub=None, colours=None, wave=.03, glow=0):
    """A cloth banner, its upper edge at y = 0 between two ropes."""
    m = f"Spanduk {key}"
    if m not in H.B.mats:
        def draw():
            n, k = 1024, int(1024 * h / w); im = image(back, noise(1024, (90, .05), (6, .02), (1.5, .02), seed=len(words))).resize((n, k)); d = ImageDraw.Draw(im); L_ = words if isinstance(words, (list, tuple)) else [words]; tot = len(L_) + (.55 if sub else 0)
            for i, t in enumerate(L_):
                s = min(int(k / tot * .80), next(q for q in range(420, 8, -2) if d.textlength(t, font=pt(q, BLACK)) < n * .88)); d.text((n / 2, k * (i + .52) / tot), t, (colours[i % len(colours)] if colours else ink), pt(s, BLACK), "mm")
            if sub:
                s = min(int(k / tot * .42), next(q for q in range(300, 8, -2) if d.textlength(sub, font=pt(q)) < n * .88)); d.text((n / 2, k * (1 - .30 / tot)), sub, ink, pt(s), "mm")
            return im
        H.lamp(m, (1, 1, 1), (1, 1, 1), glow, .85, draw()) if glow else H.M(m, image=draw(), rough=.85, double=True)
    x = np.linspace(0, 1, 13); v = np.linspace(0, 1, 5); g = np.array([np.stack([(x - .5) * w, -sag * 4 * x * (1 - x) - h * k, wave * np.sin(x * 7 + k * 1.4)], 1) for k in v[::-1]]); p, t, n, _ = skin(g, False); uv = np.array([(u, 1 - k) for k in v[::-1] for u in x]); n = n * np.sign(n[:, 2:3] + 1e-9)
    if len(p) == len(uv):
        fl = np.cross(p[t[0][1]] - p[t[0][0]], p[t[0][2]] - p[t[0][0]])[2] < 0; t = t[:, ::-1] if fl else t; H.put(m, turn_in(p, t, n, uv)); H.put(m, turn_in(p - n * .002, t[:, ::-1], -n, uv))

