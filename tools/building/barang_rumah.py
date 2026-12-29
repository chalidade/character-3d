"""Small things round the house, and what belongs to prayer."""
from elektronik import *
from perabotan import _flat, _grain

LOOK.update(Marun=_grain((128, 38, 48), (20, .05), (1, .06), rough=.95), Emas2=_flat((206, 166, 92), .45, .5), Krem2=_grain((222, 204, 172), (20, .03), (1, .05), rough=.9), PinkKain=_grain((236, 164, 176), (20, .03), (1, .05), rough=.9), PutihKain=_grain((244, 243, 238), (20, .02), (1, .035), rough=.92), Kristal=_flat((176, 216, 232), .06, 0, alpha=.6, coat=.6), TudungKain=lambda M, n: M(n, image=bunga_kain((240, 232, 214), ((216, 86, 92), (232, 140, 128)), m=7, r0=34, seed=4), rough=.8), TermosKembang=lambda M, n: M(n, image=bunga_kain((232, 150, 162), ((206, 52, 66), (244, 214, 180)), m=8, r0=40, seed=6), rough=.3, coat=.3), Blirik=lambda M, n: M(n, image=blirik_(), rough=.22, coat=.5), MukenaKembang=lambda M, n: M(n, image=bunga_kain((240, 226, 204), ((226, 120, 120), (238, 176, 130)), m=30, r0=20, seed=8), rough=.92), Quilt=lambda M, n: M(n, image=quilt_(), rough=.9), QuiltMerah=lambda M, n: M(n, image=quilt_((178, 88, 84)), rough=.9), Bordir=lambda M, n: M(n, image=bordir_(), rough=.92), KainGelap=_grain((64, 70, 84), (20, .04), (1, .05), rough=.95), Beludru=_grain((30, 30, 34), (2, .10), rough=.95), Rajut=lambda M, n: M(n, image=weave((238, 234, 222), cells=30, dark=.28), rough=.95))


def blirik_(n=512):
    r = np.random.default_rng(5); im = Image.new("RGB", (n, n), (236, 240, 230)); d = ImageDraw.Draw(im)
    for _ in range(230):
        x, y, s, a = *r.uniform(0, n, 2), r.uniform(8, 24), r.uniform(0, 3); q = [(x + s * (1 + .5 * r.uniform(-1, 1)) * np.cos(t + a) * (1.5 if i % 2 else .8), y + s * np.sin(t + a)) for i, t in enumerate(np.linspace(0, 6.28, 9)[:-1])]; d.polygon(q, fill=(96, 158, 116))
    return im


def quilt_(rgb=(226, 206, 174), n=512, k=6):
    y, x = np.mgrid[:n, :n] * k / n; e = np.minimum(np.abs((x + y) % 1 - .5), np.abs((x - y) % 1 - .5)); return image(rgb, .10 * np.clip(e * 5, 0, 1) - .14 * (e < .035) + noise(n, (1, .03), seed=3))


def bordir_(n=512):
    """White cloth with a hem of holes and leaves."""
    im = Image.new("RGB", (n, n), (246, 245, 240)); d = ImageDraw.Draw(im); g = (206, 204, 196)
    for i in range(8):
        x = (i + .5) * n / 8
        for y in (n * .18, n * .68):
            [d.ellipse((x + 20 * np.cos(a) - 7, y + 20 * np.sin(a) - 7, x + 20 * np.cos(a) + 7, y + 20 * np.sin(a) + 7), outline=g, width=3) for a in np.arange(6) * np.pi / 3]; d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=g)
        d.line((x - 32, n * .30, x, n * .27, x + 32, n * .30), fill=g, width=4); d.line((x - 32, n * .80, x, n * .77, x + 32, n * .80), fill=g, width=4)
    return shade_(im, (30, .012), (1, .012))


# --- living room and bedroom ---------------------------------------------------------------------------------------------------------------
@part
def pemukul_kasur(H, h=.52):
    """A rattan beater standing on its handle, leaning back a little."""
    with H.at(0, 0, 0, pitch=-6, solid=False):
        H.rod("Rattan", (0, 0, 0), (0, h * .62, 0), .010, 8); H.lathe("Brown", (0, h * .20, 0), [(0, .0125), (.02, .0125)], 10); H.solid("Rattan", Polygon(smooth([(-.035, h * .58), (.035, h * .58), (.075, h * .74), (.070, h * .95), (.02, h), (-.02, h), (-.070, h * .95), (-.075, h * .74)], n=5)), (0, 0, -.004), R, UP, .008, tex=.12, back=True)
        t = np.linspace(0, 1, 40); o = smooth([(-.035, h * .58), (.035, h * .58), (.075, h * .74), (.070, h * .95), (.02, h), (-.02, h), (-.070, h * .95), (-.075, h * .74)], n=6); H.bent("Bamboo", np.column_stack([o, 0 * o[:, 0]]), .008, 7, step=.02)


@part
def pompa_galon(H):
    """A big water bottle standing up with a hand pump on its neck."""
    H.galon(.44, .135); H.lathe("PutihE", (0, .42, 0), [(0, .036), (.05, .034), (.055, .030), (.11, .030)], 20); H.lathe("BiruE", (0, .53, 0), [(0, .034), (.05, .036), (.065, .028), (.07, 0)], 20); H.bent("PutihE", [(.025, .50, 0), (.09, .515, 0), (.115, .49, 0), (.118, .455, 0)], .010, 8, step=.02)


@part
def kaleng_biskuit(H, w=.17, h=.19):
    """A square biscuit tin, red, with our own name."""
    def draw():
        im = Image.new("RGB", (420, 460), (186, 44, 40)); d = ImageDraw.Draw(im); d.rounded_rectangle((30, 46, 390, 170), 24, fill=(246, 226, 176)); d.text((210, 106), "KONG GUWAN", (160, 34, 34), pt(48), "mm"); d.text((210, 196), "BISKUIT KELUARGA", (250, 226, 170), pt(26), "mm")
        for x, y in ((120, 300), (215, 270), (300, 310), (165, 370), (255, 372)):
            d.ellipse((x - 52, y - 46, x + 52, y + 46), fill=(214, 150, 78), outline=(166, 104, 50), width=5); [d.ellipse((x + 26 * np.cos(a) - 5, y + 22 * np.sin(a) - 5, x + 26 * np.cos(a) + 5, y + 22 * np.sin(a) + 5), fill=(166, 104, 50)) for a in np.arange(6) * 1.05]
        return im
    H.soft("Red", (0, h / 2, 0), (w, h, w), .008, .4); [H.pic("biskuit", draw, o, a, w * .94, h * .9) for o, a in (((-w * .47, h * .04, w / 2 + .0008), R), ((w / 2 + .0008, h * .04, w * .47), B), ((w * .47, h * .04, -w / 2 - .0008), L), ((-w / 2 - .0008, h * .04, -w * .47), F))]; H.box("Emas2", -w / 2 - .003, w / 2 + .003, h - .012, h + .004, -w / 2 - .003, w / 2 + .003); H.lathe("Emas2", (0, h + .004, 0), [(0, w * .40), (.008, w * .40), (.010, w * .36), (.004, w * .34), (.004, 0)], 28)


@part
def tisu_kayu(H, w=.22, h=.09, d=.12):
    """A wooden tissue box."""
    [H.P(*q, mat="Jati") for q in ((-w / 2, w / 2, 0, h, -d / 2, d / 2),)]; H.solid("Black", Point(0, 0).buffer(.045), (0, h + .0002, 0), R, B, .0006)
    for a, k in ((0, 1), (70, .8), (130, .9)):
        with H.at(0, h, 0, a, solid=False):
            H.quad("Sheet", (-.040, -.01, 0), (.040, -.01, .003), (.030, .072 * k, -.018), (-.024, .064 * k, .016), both=True)


@part
def anti_nyamuk_cair(H):
    """The plug-in mosquito repellent with its little bottle, lying against its plug."""
    H.soft("PutihE", (0, .078, 0), (.052, .058, .040), .014, .2); H.lathe("PutihE", (0, .105, 0), [(0, .020), (.010, .016), (.011, 0)], 16); H.lathe("KacaBiru", (0, 0, 0), [(0, 0), (0, .020), (.036, .021), (.046, .012), (.052, .012)], 18); H.lathe("BiruE", (0, .002, 0), [(0, 0), (0, .017), (.022, .017), (.023, 0)], 16); [H.rod("Chrome", (e * .009, .08, -.018), (e * .009, .08, -.040), .0023, 6) for e in (-1, 1)]; H.box("Red", -.004, .004, .096, .100, .0195, .021)


@part
def kotak_obat_nyamuk(H, w=.13, d=.13, h=.03):
    """A box of mosquito coils."""
    def draw():
        im = Image.new("RGB", (300, 300), (62, 122, 82)); d_ = ImageDraw.Draw(im); t = np.linspace(0, 6.283 * 3.2, 200); q = [(150 + (12 + 88 * v / t[-1]) * np.cos(v), 172 + (12 + 88 * v / t[-1]) * np.sin(v)) for v in t]; d_.line(q, fill=(206, 226, 170), width=9); d_.rectangle((0, 0, 300, 52), fill=(206, 58, 48)); d_.text((150, 27), "NYAMUK KABUR", (255, 244, 220), pt(32), "mm"); return im
    H.box("Hijau2", -w / 2, w / 2, 0, h, -d / 2, d / 2); H.pic("nyamuk kabur", draw, (-w / 2, h + .0006, d / 2), R, w, d, B)


# --- kitchen and table -----------------------------------------------------------------------------------------------------------------------
@part
def tudung_saji(H, r=.21, h=.17):
    """The domed food cover of flowered netting."""
    t = np.linspace(0, np.pi / 2, 9); H.lathe("TudungKain", (0, .008, 0), [(h * np.sin(a), r * np.cos(a) ** .85) for a in t[:-1]] + [(h, 0)], 40); H.lathe("Rattan", (0, 0, 0), [(0, r * .98), (0, r + .008), (.014, r + .008), (.016, r * .98)], 40)
    for i in range(8):
        a = i * np.pi / 4; H.bent("White", [(r * 1.004 * np.cos(q) ** .85 * np.cos(a), .009 + h * 1.004 * np.sin(q), r * 1.004 * np.cos(q) ** .85 * np.sin(a)) for q in t[:-1]], .0016, 4, step=.05)
    H.lathe("PinkKain", (0, h + .006, 0), [(0, .02), (.008, .018), (.012, .007), (.022, .010), (.030, .010), (.034, 0)], 16)


@part
def termos_kembang(H, h=.36, r=.062):
    """The flowered vacuum flask with a tin cup as its lid."""
    H.lathe("PinkKain", (0, 0, 0), [(0, 0), (0, r), (.03, r), (.031, r * .97)], 26); H.lathe("TermosKembang", (0, .03, 0), [(0, r * .97), (h * .64, r * .97)], 30); H.lathe("Es2", (0, .03 + h * .64, 0), [(0, r), (.012, r), (.04, r * .72), (.05, r * .72)], 26); H.lathe("Es2", (0, h - .055, 0), [(0, r * .76), (.05, r * .68), (.058, r * .6), (.06, 0)], 24); H.bent("Es2", [(r * .95, h * .66, 0), (r + .045, h * .62, 0), (r + .045, h * .30, 0), (r * .95, h * .26, 0)], .007, 7, step=.02)


@part
def teko_blirik(H, r=.085):
    """An enamel kettle, white with green flecks."""
    H.ceret(r, "Blirik")


@part
def piring_kembang(H, n=5, r=.115):
    """Soup plates with a flower, one on the other."""
    for i in range(n):
        H.lathe("Keramik", (0, i * .011, 0), [(0, 0), (0, r * .55), (.012, r * .74), (.020, r), (.022, r), (.015, r * .74), (.005, r * .52), (.005, 0)], 30)
    def draw():
        im = Image.new("RGB", (256, 256), (244, 244, 240)); d = ImageDraw.Draw(im); [d.ellipse((128 + 34 * np.cos(a) - 24, 128 + 34 * np.sin(a) - 24, 128 + 34 * np.cos(a) + 24, 128 + 34 * np.sin(a) + 24), fill=(222, 96, 104)) for a in np.arange(5) * 1.257]; d.ellipse((108, 108, 148, 148), fill=(240, 200, 90)); [d.ellipse((128 + 88 * np.cos(a) - 14, 128 + 88 * np.sin(a) - 8, 128 + 88 * np.cos(a) + 14, 128 + 88 * np.sin(a) + 8), fill=(110, 156, 96)) for a in np.arange(4) * 1.57 + .6]; return im
    with H.at(0, (n - 1) * .011 + .0062, 0, pitch=-90, solid=False):
        H.dial_bulat("bunga piring", draw, r * .5, 0)


@part
def rak_piring_plastik(H, w=.40, d=.26, h=.36):
    """The blue plastic dish rack: plates on edge above, cups below, spoons in a cup at its side."""
    a, b = w / 2, d / 2; [H.box("Blue", sx * a - .010, sx * a + .010, 0, h, sz * b - .010, sz * b + .010) for sx in (-1, 1) for sz in (-1, 1)]
    for y in (.045, h * .60):
        [H.box("Blue", -a, a, y, y + .045, s * b - .005, s * b + .005) for s in (-1, 1)]; [H.box("Blue", s * a - .005, s * a + .005, y, y + .045, -b, b) for s in (-1, 1)]; [H.box("Blue", -a, a, y, y + .006, z - .004, z + .004) for z in np.linspace(-b, b, 9)]; [H.box("Blue", x - .003, x + .003, y + .006, y + .075, -b * .2, -b * .2 + .004) for x in np.linspace(-a + .02, a - .02, 14)] if y > .1 else None
    for i in range(7):
        with H.at(-a + .05 + i * .036, h * .60 + .115, 0, 0, roll=-82, solid=False):
            H.lathe("Keramik", (0, 0, 0), [(0, 0), (0, .055), (.005, .070), (.014, .105), (.016, .104), (.008, .068), (.004, 0)], 24)
    [H.cup("Keramik", -a + .06 + i * .085, .051, -.04 + .08 * (i % 2), .026, .036, .075, .003, 18) for i in range(4)]; H.tub("Blue", a + .045, h * .45, 0, .065, .12, .11, .92, .003); H.sheaf("Steel", a + .045, h * .47, 0, 9, .17, .04, .02, .003, tip="spoon")


@part
def botol_kecap(H):
    """Soy sauce and chilli sauce side by side."""
    for x, m, c, w, k in ((-.038, "Soy", "Red", ("KECAP", "MANIS"), (190, 40, 36)), (.038, "Chilisauce", "Yellow", ("SAUS", "SAMBAL"), (210, 120, 30))):
        with H.at(x, 0, x * .4, 0, solid=False):
            H.lathe(m, (0, 0, 0), [(0, 0), (0, .030), (.13, .030), (.17, .013), (.215, .012), (.215, 0)], 22); H.lathe(c, (0, .212, 0), [(0, .014), (.022, .014), (.023, 0)], 16); H.pic("label " + w[0], lambda w=w, k=k: label2(w, k), (-.021, .035, .0304), R, .042, .075, rough=.4)


def label2(words, c, back=(246, 232, 196), w=170, h=300):
    im = Image.new("RGB", (w, h), back); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 40), fill=c); d.rectangle((0, h - 40, w, h), fill=c); d.ellipse((26, 58, w - 26, 176), fill=c); d.text((w / 2, 117), "SEDAP", back, pt(34), "mm"); [d.text((w / 2, 206 + 32 * i), t, c, pt(31), "mm") for i, t in enumerate(words)]; return im


# --- washing and bathroom -----------------------------------------------------------------------------------------------------------------------
@part
def sapu_lidi(H, h=.95):
    """A broom of coconut leaf ribs, standing on its tips."""
    n = 60
    for i in range(n):
        a = i * 2.4; u = np.sqrt((i + .5) / n); H.bent(("Brown", "Jati", "Rope")[i % 3], [(.020 * u * np.cos(a), h * H.r.uniform(.97, 1.01), .020 * u * np.sin(a)), (.022 * u * np.cos(a), h * .55, .022 * u * np.sin(a)), (.085 * u * np.cos(a), H.r.uniform(0, .03), .07 * u * np.sin(a))], .0026, 3, step=.25)
    [H.lathe("Red", (0, h * y, 0), [(0, .023), (.012, .025), (.024, .023)], 14) for y in (.60, .80)]


@part
def pel(H, h=1.15):
    """A string mop, standing."""
    H.rod("BiruE", (0, .16, 0), (0, h, 0), .011, 9); H.lathe("BiruE", (0, h - .01, 0), [(0, .014), (.03, .014), (.034, 0)], 12); H.lathe("BiruE", (0, .15, 0), [(0, .035), (.03, .03), (.07, .013)], 16)
    for i in range(40):
        a = i * 2.4; u = np.sqrt((i + .5) / 40); H.bent("PutihKain", [(.03 * u * np.cos(a), .165, .03 * u * np.sin(a)), (.085 * u * np.cos(a), .09, .085 * u * np.sin(a)), (.125 * u * np.cos(a + .2), H.r.uniform(.005, .02), .125 * u * np.sin(a + .2))], .0052, 5, step=.05)


@part
def ember_pel(H):
    """A bucket with a wringer."""
    H.ember("Blue", .15, .26, "Water", "up"); H.lathe("LightGrey", (0, .265, .0), [(0, .10), (.0, .125), (.03, .13), (.03, .12), (-.06, .07), (-.06, 0)], 26); [H.box("Blue", .095 * np.cos(a) - .008, .095 * np.cos(a) + .008, .24, .262, .095 * np.sin(a) - .008, .095 * np.sin(a) + .008) for a in np.arange(10) * .628]


@part
def gayung_plastik(H, mat="Red"):
    """The dipper of every bathroom."""
    H.cup(mat, 0, 0, 0, .062, .078, .115, .0035, 28); H.beam(mat, (.075, .095, 0), (.21, .085, 0), .030, .012, F); H.beam(mat, (.205, .085, 0), (.225, .062, 0), .030, .012, F)


@part
def keranjang_cuci(H, w=.44, d=.32, h=.27, mat="Emas3", isi=True):
    """A plastic laundry basket full of washing, pegs along its rim."""
    a, b = w / 2, d / 2; k = .86
    for y, t, o in ((0, .02, k), (h - .04, .04, 1.)):
        [H.box(mat, -a * o, a * o, y, y + t, s * b * o - .006, s * b * o + .006) for s in (-1, 1)]; [H.box(mat, s * a * o - .006, s * a * o + .006, y, y + t, -b * o, b * o) for s in (-1, 1)]
    H.box(mat, -a * k, a * k, .0, .008, -b * k, b * k)
    for s in (-1, 1):
        [H.beam(mat, (x * k, .01, s * b * k), (x, h - .02, s * b), .014, .006, R) for x in np.linspace(-a, a, 16)]; [H.beam(mat, (s * a * k, .01, z * k), (s * a, h - .02, z), .006, .014, R) for z in np.linspace(-b, b, 12)]
    if isi:
        for i, m in enumerate(("Sky", "Yellow", "Pink", "White", "Blue", "Cream", "Lime")):
            H.lump(m, (-a * .55 + (i % 4) * a * .37, h - .02 + .02 * (i % 3), -b * .35 + (i % 2) * b * .7), .20, .055, i * 1.3, .1, .6, i, .25)
        [H.box(("Red", "Green", "Blue")[i % 3], x - .006, x + .006, h - .045, h + .03, b - .004, b + .012) for i, x in enumerate((-.15, -.05, .12))]


LOOK["Emas3"] = _flat((222, 188, 108), .5)


# --- prayer -------------------------------------------------------------------------------------------------------------------------------------
SAJADAH = {"merah": ((150, 44, 52), (104, 28, 38), (206, 166, 92)), "hijau": ((66, 112, 86), (40, 78, 62), (206, 176, 104)), "krem": ((214, 186, 140), (176, 140, 92), (122, 84, 56)), "biru": ((84, 118, 146), (50, 78, 108), (214, 190, 130))}


def sajadah_im(k):
    return lambda: karpet(520, 800, *SAJADAH[k], arch=True)


@part
def sajadah(H, k="merah", w=.68, d=1.10, rumbai=True):
    """A prayer mat, its niche towards -z."""
    H.box("Beige", -w / 2, w / 2, 0, .007, -d / 2, d / 2, skip="t"); H.pic(f"sajadah {k}", sajadah_im(k), (-w / 2, .0082, d / 2), R, w, d, B, rough=.95)
    if rumbai:
        [H.rod("Rope", (x, .004, s * d / 2), (x + H.r.uniform(-.005, .005), .002, s * (d / 2 + .045)), .0022, 4) for s in (-1, 1) for x in np.linspace(-w / 2 + .008, w / 2 - .008, 44)]


@part
def sajadah_gulung(H, k="merah", l=.68, r=.055, up=False):
    """A rolled mat along x (up: on its end)."""
    with H.at(0, r if not up else l / 2, 0, 0, roll=90 if up else 0, solid=False):
        key = f"sajadah {k}"
        if key not in H.shots:
            H.shots[key] = f"Gambar {key}"; H.M(H.shots[key], image=sajadah_im(k)(), rough=.95); H.quiet.append(H.shots[key])
        H.turned(H.shots[key], (-l / 2, 0, 0), R, [(0, r), (l, r)], 28); [H.turned("Beige", (s * l / 2, 0, 0), (s, 0, 0), [(0, r), (.0006, 0)], 28) for s in (-1, 1)]; t = np.linspace(0, 6 * np.pi, 60); [H.bent("Marun" if k == "merah" else "Beige", np.stack([0 * t + s * (l / 2 + .001), r * (1 - .85 * t / t[-1]) * np.cos(t), r * (1 - .85 * t / t[-1]) * np.sin(t)], 1), .0022, 4, step=.02) for s in (-1, 1)]
        [H.rod("Rope", (s * l / 2, r * .95 * np.cos(a), r * .95 * np.sin(a)), (s * (l / 2 + .035), r * .95 * np.cos(a), r * .95 * np.sin(a) + .004), .002, 4) for s in (-1, 1) for a in np.linspace(.2, 1.6, 8)] if not up else None


@part
def sajadah_lipat(H, k="merah", w=.34, d=.26, t=.045):
    """A mat folded into a parcel."""
    H.soft("Marun" if k == "merah" else "Beige", (0, t / 2, 0), (w, t, d), t * .42, .3); [H.box("Emas2", -w / 2 + .01, w / 2 - .01, t * u - .001, t * u + .001, d / 2 - .004, d / 2 + .0012) for u in (.35, .65)]; H.pic(f"sajadah {k}", sajadah_im(k), (-w * .44, t + .0012, d * .42), R, w * .88, d * .84, B, rough=.95)


@part
def sajadah_sandar(H, k="merah", w=.52):
    """A prayer seat: a thin mat with a folding back on a steel frame."""
    H.soft("Marun", (0, .02, .22), (w, .04, .56), .015, .3); H.pic(f"sajadah {k}", sajadah_im(k), (-w * .46, .0412, .48), R, w * .92, .50, B, rough=.95)
    with H.at(0, .02, -.06, pitch=-24, solid=False):
        H.soft("Marun", (0, .27, 0), (w, .52, .035), .015, .3); H.pic(f"sajadah {k}", sajadah_im(k), (-w * .46, .02, .0186), R, w * .92, .48, rough=.95); H.bent("Steel", [(-w * .4, .0, -.028), (-w * .4, .48, -.028), (w * .4, .48, -.028), (w * .4, .0, -.028)], .007, 7, step=.05)
    H.bent("Steel", [(-w * .38, .36, -.23), (-w * .38, .01, -.42), (w * .38, .01, -.42), (w * .38, .36, -.23)], .007, 7, step=.05)


@part
def tasbih(H, r=.065, n=33, bead=.0065, mat="Jati"):
    """A ring of beads lying down, with its tassel."""
    [H.lump(mat, (r * np.cos(a), bead, r * np.sin(a) * .8), bead * 2, bead, 0, 0, 1, 1, 0) for a in np.linspace(0, 2 * np.pi, n + 1)[:-1]]; H.turned("Emas2", (r, bead, 0), R, [(0, 0), (0, .006), (.03, .004), (.032, 0)], 10)
    [H.rod(mat, (r + .03, bead, 0), (r + .075, .002, .010 * (i - 4) / 4), .0014, 4) for i in range(9)]


@part
def tasbih_digital(H):
    H.solid("Bodi", Polygon(smooth([(-.022, -.030), (.022, -.030), (.030, .005), (.018, .034), (-.018, .034), (-.030, .005)], n=6)), (0, 0, 0), R, B, .018, back=True); H.box("Cream", -.016, .016, .018, .0195, -.026, -.008); H.box("Black", -.010, .010, .0195, .0198, -.021, -.013); H.disc("LightGrey", 0, .018, .010, .010, .005, 20); H.disc("LightGrey", .017, .018, .001, .004, .003, 12)


@part
def peci(H, h=.105, r=.088):
    """The black velvet cap, open below."""
    t = np.linspace(0, 2 * np.pi, 41); g = np.array([np.stack([r * k * np.cos(t), 0 * t + y + .008 * np.cos(2 * t) * (y > .05), r * 1.18 * k * np.sin(t)], 1) for y, k in ((0, 1), (h * .5, .985), (h, .95), (h - .012, .88), (h - .012, .001))]); p, tr, n = skin(g, 30)[:3]
    if (n[:, 0] * p[:, 0]).sum() < 0:
        tr, n = tr[:, ::-1], -n
    H.put("Beludru", turn_in(p, tr, n, p[:, :2] * 4))


@part
def kupluk(H, mat="Rajut", r=.088, h=.085):
    """A round knitted cap."""
    H.lathe(mat, (0, 0, 0), [(0, r * .95), (0, r), (h * .4, r * .99), (h * .7, r * .82), (h * .92, r * .45), (h, 0)], 36); H.lathe(mat, (0, 0, 0), [(0, r), (.0, r * 1.03), (.018, r * 1.03), (.018, r)], 36)


@part
def rehal(H, w=.30, buku=True):
    """A folding wooden book stand with an open book; its pages carry plain lines."""
    g = Polygon([(-w / 2, 0), (-w / 2 + .03, 0), (-w * .28, .018), (w * .28, .018), (w / 2 - .03, 0), (w / 2, 0), (w / 2 - .015, .26), (w * .2, .285), (0, .27), (-w * .2, .285), (-w / 2 + .015, .26)]); g = g.difference(unary_union([Point(x, .06).buffer(.016) for x in (-.07, 0, .07)]))
    for s in (-1, 1):
        with H.at(0, 0, s * .10, solid=False, pitch=-s * 42):
            H.solid("Jati", g, (0, 0, -.007), R, UP, .014, back=True)
    if buku:
        for s in (-1, 1):
            with H.at(0, .118, 0, solid=False):
                p0, p1 = np.array([0, .0, 0]), np.array([0, .125, s * .115]); H.beam("Hijau3", p0, p1, .25, .006, R); n = np.array([0, .115, -s * .125]) / .17; H.beam("Sheet", p0 + n * .012, p1 * .97 + n * .010, .235, .016, R)
                H.pic("halaman", halaman_, (s * -.110, *(p0 + n * .0205 + p1 * .06)[1:]), (s, 0, 0), .22, .150, p1 / np.linalg.norm(p1), rough=.8)


def halaman_(w=440, h=300):
    im = Image.new("RGB", (w, h), (246, 240, 222)); d = ImageDraw.Draw(im); d.rectangle((14, 14, w - 14, h - 14), outline=(120, 150, 110), width=5); r = np.random.default_rng(3)
    for y in range(42, h - 30, 24):
        x = 34
        while x < w - 50:
            l = r.uniform(8, 30); d.line((x, y, min(w - 34, x + l), y), fill=(96, 92, 84), width=5); x += l + 7
    return im


LOOK["Hijau3"] = _flat((40, 88, 62), .5)


@part
def kitab(H, w=.13, d=.18, t=.032):
    """A closed book with a gilt star on its cover."""
    H.box("Sheet", -w / 2 + .004, w / 2 - .004, .003, t - .003, -d / 2 + .004, d / 2 - .004); [H.box("Hijau3", -w / 2, w / 2, y, y + .003, -d / 2, d / 2) for y in (0, t - .003)]; H.box("Hijau3", -w / 2 - .003, -w / 2 + .002, 0, t, -d / 2, d / 2)
    def draw():
        im = Image.new("RGB", (260, 360), (38, 86, 60)); q = ImageDraw.Draw(im); g = (208, 172, 92); q.rectangle((16, 16, 244, 344), outline=g, width=6); q.rectangle((28, 28, 232, 332), outline=g, width=2)
        for a in (0, .3927, .785, 1.178):
            q.polygon([(130 + 74 * np.cos(a + k * 1.5708), 180 + 74 * np.sin(a + k * 1.5708)) for k in range(4)], outline=g, width=4)
        q.ellipse((104, 154, 156, 206), fill=g); return im
    H.pic("sampul kitab", draw, (-w / 2 + .001, t + .0006, d / 2 - .001), R, w - .002, d - .002, B, rough=.4); H.ribbon("Red", [(.01, t * .5, d / 2 - .01), (.012, t * .4, d / 2 + .02), (.008, .002, d / 2 + .045)], R, .006, .0008)


@part
def kompas(H, r=.055, mat="Emas2", saku=False):
    """A brass compass; saku: a pocket one with its lid open."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, r * .9), (.006, r), (.020, r), (.022, r * .92), (.017, r * .88), (.017, 0)], 34)
    def draw():
        im = Image.new("RGB", (256, 256), (240, 226, 190)); d = ImageDraw.Draw(im); [d.line((128 + 104 * np.cos(a), 128 + 104 * np.sin(a), 128 + (92 if i % 3 else 84) * np.cos(a), 128 + (92 if i % 3 else 84) * np.sin(a)), fill=(70, 50, 34), width=2) for i, a in enumerate(np.arange(36) * np.pi / 18)]
        for k in range(8):
            a = k * np.pi / 4; q = 74 if k % 2 == 0 else 48; d.polygon([(128 + q * np.cos(a), 128 + q * np.sin(a)), (128 + 13 * np.cos(a + .785), 128 + 13 * np.sin(a + .785)), (128, 128)], fill=(170, 62, 48) if k % 2 == 0 else (110, 84, 56)); d.polygon([(128 + q * np.cos(a), 128 + q * np.sin(a)), (128 + 13 * np.cos(a - .785), 128 + 13 * np.sin(a - .785)), (128, 128)], fill=(206, 160, 110))
        [d.text((128 + 88 * np.cos(a), 128 + 88 * np.sin(a)), t, (50, 34, 24), pt(26), "mm") for t, a in (("U", -np.pi / 2), ("T", 0), ("S", np.pi / 2), ("B", np.pi))]; return im
    with H.at(0, .0176, 0, pitch=-90, solid=False):
        H.dial_bulat("mata angin", draw, r * .87, 0); H.solid("Red", Polygon([(0, r * .7), (.004, 0), (-.004, 0)]), (0, 0, .002), R, UP, .001); H.solid("Navy", Polygon([(0, -r * .7), (-.004, 0), (.004, 0)]), (0, 0, .002), R, UP, .001)
    H.disc("Clear", 0, .021, 0, r * .9, .0012, 30); H.turned(mat, (0, .011, -r), B, [(0, .005), (.012, .005), (.013, 0)], 10); t = np.linspace(0, 2 * np.pi, 17); H.bent(mat, np.stack([.012 * np.cos(t), 0 * t + .011, -r - .022 + .012 * np.sin(t)], 1), .002, 5, step=.01)
    if saku:
        with H.at(0, .022, -r * .98, pitch=18, solid=False):
            H.turned(mat, (0, r, 0), B, [(0, 0), (0, r * .95), (.006, r), (.010, r * .9), (.010, 0)], 30)


@part
def kantong_serut(H, mat="Marun", r=.075, h=.20):
    """A cloth bag drawn shut with a cord."""
    t = np.linspace(0, 2 * np.pi, 33); w = lambda k: 1 + k * .10 * np.cos(9 * t); g = np.array([np.stack([r * q * w(k) * np.cos(t), 0 * t + y, r * .72 * q * w(k) * np.sin(t)], 1) for y, q, k in ((0, .02, 0), (0, .7, 0), (.02, .95, 0), (h * .35, 1., 0), (h * .60, .78, .5), (h * .72, .34, 1.4), (h * .76, .32, 1.4), (h * .88, .55, 1.6), (h, .62, 1.8), (h * .9, .3, 1))]); p, tr, n = skin(g)[:3]
    if (n[:, 0] * p[:, 0]).sum() < 0:
        tr, n = tr[:, ::-1], -n
    H.put(mat, turn_in(p, tr, n, p[:, :2] * 4)); H.bent("Emas2", np.stack([r * .36 * np.cos(t), 0 * t + h * .74, r * .28 * np.sin(t)], 1), .003, 6, step=.02); [H.bent("Emas2", [(s * .01, h * .74, r * .27), (s * .025, h * .68, r * .60), (s * .030, h * .45, r * .78)], .0024, 5, step=.02) for s in (-1, 1)]


@part
def rak_sajadah(H, w=.80, h=.95):
    """A wooden rail with prayer mats over it."""
    a = w / 2
    for s in (-1, 1):
        H.P(s * a - .018, s * a + .018, .04, h, -.018, .018, "y", "Jati"); H.P(s * a - .022, s * a + .022, 0, .045, -.19, .19, "z", "Jati"); [H.rod("Jati", (s * a, h - .05 - .22 * i, -.10 * (1 - 2 * i)), (s * a, h - .05 - .22 * i, 0), .011, 8) for i in (0, 1)]
    for i, (y, z) in enumerate(((h - .05, -.10), (h - .27, .10))):
        H.rod("Jati", (-a - .03, y, z), (a + .03, y, z), .013, 10)
        for j, k in enumerate((("krem", "hijau"), ("merah", "hijau"))[i]):
            x = -a + .06 + j * .37; l = .34 + .04 * j; key = f"sajadah {k}"
            for e in (-1, 1):
                o = (x, y - l, z + e * .018) if e > 0 else (x + .31, y - l, z + e * .018); H.pic(key, sajadah_im(k), o, R if e > 0 else L, .31, l + .008, rough=.95)
                [H.rod("Rope", (q, y - l, z + e * .018), (q, y - l - .028, z + e * .018), .0018, 3) for q in np.linspace(x + .01, x + .30, 16)]
            H.box("Marun" if k == "merah" else "Beige", x, x + .31, y + .006, y + .016, z - .018, z + .018)
    H.block(-a, a, -.19, .19, h)


@part
def keranjang_sajadah(H):
    H.keranjang(None, .13, .24)
    for i, (k, x, z, r) in enumerate((("krem", -.045, .02, 6), ("merah", .05, .03, -8), ("krem", .0, -.055, 2), ("merah", .055, -.045, -5))):
        with H.at(x, .015, z, i * 50, roll=r, solid=False):
            H.sajadah_gulung(k, .42 + .03 * (i % 3), .036, True)


@part
def rak_dinding_ibadah(H):
    """A little wall shelf with books and hooks, its back at z = 0."""
    H.P(-.20, .20, .06, .30, 0, .012, "x", "Jati"); H.P(-.20, .20, .06, .075, 0, .10, "x", "Jati"); [H.solid("Jati", Polygon([(0, .06), (.10, .06), (.10, .14), (.03, .28), (0, .28)]), (s * .20 - (.012 if s > 0 else 0), 0, 0), F, UP, .012, back=True) for s in (-1, 1)]; H.rod("Jati", (-.20, .13, .092), (.20, .13, .092), .006, 7)
    for i, m in enumerate(("Jati", "Hijau3", "Marun")):
        H.box(m, -.16 + i * .10, -.08 + i * .10, .076, .24 + .01 * i, .02 + i * .012, .045 + i * .012)
    for x in (-.14, 0, .14):
        H.bent("Steel", [(x, .05, .01), (x, .035, .035), (x, .05, .045)], .003, 5, step=.01)


@part
def sorban_lipat(H, mat="PutihKain", w=.26, d=.20, n=3, renda_=True, tali=False):
    """Cloth folded in a neat pile; tali: tied with a ribbon."""
    for i in range(n):
        H.soft(mat, (0, .018 + i * .032, 0), (w - .006 * i, .034, d - .004 * i), .015, .3)
    if renda_:
        H.solid("Renda", Polygon([(-w / 2, 0), *[(-w / 2 + w * j / 36, -.030 - .010 * abs(np.sin(j * np.pi / 4))) for j in range(37)], (w / 2, 0)]), (0, .045, d / 2 + .001), R, UP, .0016, tex=.16)
    if tali:
        y = n * .032 + .006; H.box("Emas2", -.006, .006, 0, y, -d / 2 - .002, d / 2 + .002); H.box("Emas2", -w / 2 - .002, w / 2 + .002, 0, y, -.006, .006)
        for s in (-1, 1):
            t = np.linspace(0, 2 * np.pi, 13); H.ribbon("Emas2", np.stack([s * (.028 - .028 * np.cos(t)), y + .010 + .010 * np.sin(t), .012 * np.sin(t)], 1), F, .010, .0012)


@part
def botol_minyak_wangi(H, h=.10, r=.017):
    H.soft("Clear", (0, h * .36, 0), (r * 2, h * .72, r * 2), .006, .2); H.soft("Oil", (0, h * .28, 0), (r * 1.7, h * .5, r * 1.7), .005, .2); H.lathe("Emas2", (0, h * .72, 0), [(0, r * .7), (h * .22, r * .7), (h * .24, r * .5), (h * .28, 0)], 16)


@part
def kotak_kayu_ukir(H, w=.17, d=.12, h=.075, buka=False):
    """A small carved box with a clasp."""
    a, b = w / 2, d / 2; H.tub("Jati", 0, 0, 0, w, d, h * .7, 1., .008) if buka else H.P(-a, a, 0, h * .68, -b, b, "x", "Jati")
    if buka:
        [H.soft("Marun", (x, h * .45, 0), (w * .28, .03, d * .7), .012, .2) for x in (-w * .30, 0, w * .30)]
        with H.at(0, h * .7, -b, pitch=-105, solid=False):
            H.P(-a, a, 0, d, -h * .30, 0, "x", "Jati")
    else:
        H.P(-a - .003, a + .003, h * .70, h, -b - .003, b + .003, "x", "Jati", .006); H.ukiran(0, h * .36, b + .002, w * .7, .03, "JatiTua")
    H.box("Emas2", -.010, .010, h * .50, h * .82 if not buka else h * .66, b + .002, b + .007)


# --- mukena -----------------------------------------------------------------------------------------------------------------------------------------
@part
def mukena_lipat(H, mat="Bordir", pinggir="Renda", w=.30, d=.24, tudung=True, pita="Emas2"):
    """A folded prayer dress: skirt below, the hood on top with its face opening looking up."""
    for i in range(2):
        H.soft(mat, (0, .022 + i * .042, 0), (w - .01 * i, .042, d - .008 * i), .018, .3); H.solid(pinggir, Polygon([(-w / 2 + .01, 0), *[(-w / 2 + .01 + (w - .02) * j / 40, -.022 - .008 * abs(np.sin(j * np.pi / 4))) for j in range(41)], (w / 2 - .01, 0)]), (0, .040 + i * .042, d / 2 + .001 - .004 * i), R, UP, .0016, tex=.12)
    if tudung:
        t = np.linspace(0, 2 * np.pi, 37); c = np.array([0, .088, -.03]); rows = []
        for k, y, wob in ((1.55, .0, .10), (1.42, .020, .05), (1.20, .034, .02), (1.02, .036, 0), (.92, .026, 0), (.80, .006, 0), (.02, .002, 0)):
            rows.append(np.stack([c[0] + .066 * k * np.cos(t) * (1 + wob * np.cos(7 * t)), 0 * t + c[1] + y, c[2] - .062 * k * np.sin(t) * (1 + wob * np.cos(6 * t))], 1))
        p, tr, n = skin(np.array(rows))[:3]
        if n[:, 1].sum() < 0:
            tr, n = tr[:, ::-1], -n
        H.put(mat, turn_in(p, tr, n, p[:, [0, 2]] * 3)); H.bent("PutihKain", np.stack([.066 * np.cos(t), 0 * t + c[1] + .036, c[2] + .062 * np.sin(t)], 1), .004, 6, step=.02)
        for s in (-1, 1):
            a = np.linspace(0, 2 * np.pi, 11); H.ribbon(pita, np.stack([s * (.016 - .016 * np.cos(a)), .118 + .004 * np.sin(a) - .02 * (1 - np.cos(a)) / 2, .034 + .008 * np.sin(a)], 1), (0, .8, .6), .007, .001); H.bent(pita, [(0, .118, .034), (s * .012, .098, .052), (s * .020, .090, .080)], .0022, 5, step=.02)


@part
def mukena_anak(H, mat="PinkKain"):
    """A small prayer dress laid out: a flounced skirt and hood."""
    for y, w, d, z in ((0, .30, .14, .10), (.012, .26, .16, .02)):
        k = 7; o = [(-w * .36, -d / 2)] + [(-w / 2 + w * j / (k * 4), d / 2 + .010 * np.sin(j * np.pi / 2)) for j in range(k * 4 + 1)] + [(w * .36, -d / 2)]; H.solid(mat, Polygon([(x, -v) for x, v in o]).buffer(0), (0, y, z), R, B, .012, back=True); [H.beam("PinkTua", (x * .72, y + .0125, z - d * .4), (x, y + .0125, z + d * .48), .003, .0015, R) for x in np.linspace(-w * .42, w * .42, 9)]
    with H.at(0, -.060, -.03, solid=False):
        H.mukena_tudung(mat)


@part
def mukena_tudung(H, mat):
    t = np.linspace(0, 2 * np.pi, 33); rows = [np.stack([.056 * k * np.cos(t), 0 * t + .084 + y, -.03 - .054 * k * np.sin(t)], 1) for k, y in ((1.5, 0), (1.4, .02), (1.15, .034), (1, .034), (.85, .01), (.02, .004))]; p, tr, n = skin(np.array(rows))[:3]
    if n[:, 1].sum() < 0:
        tr, n = tr[:, ::-1], -n
    H.put(mat, turn_in(p, tr, n, p[:, [0, 2]] * 3)); H.bent("PinkTua", np.stack([.056 * np.cos(t), 0 * t + .119, -.03 + .054 * np.sin(t)], 1), .004, 6, step=.02)


LOOK["PinkTua"] = _flat((214, 126, 144), .8)


@part
def mukena_gantung(H, mat="Bordir", h=1.05):
    """A prayer dress on a stand, seen as if worn: hood, face opening and a long skirt."""
    t = np.linspace(0, 2 * np.pi, 49); f = 0; rows = []
    for y, rx, rz, w in ((.02, .30, .17, .05), (.25, .27, .155, .035), (.50, .235, .14, .02), (.70, .195, .125, .01), (.80, .150, .115, .0), (.88, .118, .112, 0), (.97, .108, .115, 0), (1.05, .092, .098, 0), (1.10, .055, .06, 0), (1.115, .002, .002, 0)):
        rows.append(np.stack([rx * np.cos(t) * (1 + w * np.cos(11 * t)), 0 * t + y, rz * np.sin(t) * (1 + w * np.cos(11 * t))], 1))
    p, tr, n = skin(np.array(rows))[:3]
    if (n[:, 0] * p[:, 0]).sum() < 0:
        tr, n = tr[:, ::-1], -n
    H.put(mat, turn_in(p, tr, n, np.stack([np.arctan2(p[:, 0], p[:, 2]) * .5, p[:, 1] * 2.4], 1))); o = np.linspace(0, 2 * np.pi, 33); fx, fy = .060 * np.sin(o), .960 + .074 * np.cos(o); near = lambda x, y, up=.004: np.interp(y, (.80, .88, .97, 1.05, 1.10), (.115, .112, .115, .098, .06)) * np.sqrt(np.clip(1 - (x / .112) ** 2, 0, 1)) + up; face = np.stack([fx, fy, near(fx, fy)], 1)
    H.put("Manekin", turn_in(np.vstack([[0, .965, .121], face]), [q for i in range(32) for q in ((0, i + 1, i + 2), (0, i + 2, i + 1))], np.tile(F, (34, 1)), np.zeros((34, 2)))); H.bent("PutihKain", face + [0, 0, .003], .008, 7, step=.03); H.rod("Jati", (0, 0, 0), (0, .3, 0), .015, 8); H.lathe("Jati", (0, 0, 0), [(0, 0), (0, .13), (.018, .13), (.02, 0)], 24)
    [H.bent("Emas2", [(0, .87, .125), (s * .03, .80, .150), (s * .045, .70, .155)], .0035, 6, step=.03) for s in (-1, 1)]


@part
def dompet(H, mat="Krem2", w=.22, h=.14, d=.045, tali=True):
    """A zipped pouch standing up."""
    H.empuk(mat, (0, h / 2, 0), (w, h, d), .22, .3); H.box("Emas2", -w * .44, w * .44, h - .008, h + .001, -.004, .004)
    if tali:
        H.bent("Emas2", [(-w * .44, h - .004, 0), (-w * .54, h * .85, .01), (-w * .58, h * .45, .012), (-w * .53, h * .25, .012), (-w * .50, h * .5, .010), (-w * .46, h - .01, 0)], .004, 6, step=.02)


@part
def kotak_hadiah(H, w=.24, d=.20, h=.10, buka=True):
    """A gift box with folded white cloth in tissue and a ribbon."""
    H.tub("Emas4", 0, 0, 0, w, d, h, 1., .005)
    with H.at(0, .02, 0, solid=False):
        H.sorban_lipat("PutihKain", w * .84, d * .82, 2, False, True)
    if buka:
        with H.at(0, h, -d / 2, pitch=-14, solid=False):
            H.box("Emas4", -w / 2 - .004, w / 2 + .004, 0, d + .006, -.006, 0); [H.box("Emas4", *q, 0, .030) for q in ((-w / 2 - .004, -w / 2 + .001, 0, d + .006), (w / 2 - .001, w / 2 + .004, 0, d + .006), (-w / 2, w / 2, d + .001, d + .006))]


LOOK["Emas4"] = lambda M, n: M(n, image=damask((222, 196, 146), (200, 166, 106), k=5), rough=.6)


@part
def tas_kain(H, w=.32, h=.36, d=.09):
    """A cloth shoulder bag with a star ornament."""
    def draw():
        im = Image.new("RGB", (300, 340), (226, 208, 176)); q = ImageDraw.Draw(im); g = (190, 146, 84)
        for a in (0, .3927, .785, 1.178):
            q.polygon([(150 + 96 * np.cos(a + k * 1.5708), 170 + 96 * np.sin(a + k * 1.5708)) for k in range(4)], outline=g, width=7)
        q.ellipse((116, 136, 184, 204), outline=g, width=7); q.ellipse((136, 156, 164, 184), fill=g); return shade_im(im)
    H.tub("Krem2", 0, 0, 0, w, d, h, .94, .004); H.pic("bintang", draw, (-w * .35, h * .16, d / 2 + .0006 - .0), R, w * .70, h * .72, (0, 1, .008), rough=.9)
    for s in (-1, 1):
        H.ribbon("Krem2", [(-w * .22, h - .05, s * d * .49), (-w * .20, h + .10, s * d * .40), (0, h + .20, s * d * .30), (w * .20, h + .10, s * d * .40), (w * .22, h - .05, s * d * .49)], F, .004, .022)


def shade_im(im):
    a = np.asarray(im, float); r = np.random.default_rng(1); return Image.fromarray(np.clip(a * (1 + r.normal(0, .025, a.shape[:2]))[..., None], 0, 255).astype(np.uint8))


@part
def gulungan(H, w=.24, r=.050):
    """A roll-up pouch with a strap round its middle."""
    H.turned("Krem2", (-w / 2, r, 0), R, [(0, 0), (.003, r * .92), (.010, r), (w - .010, r), (w - .003, r * .92), (w, 0)], 26); H.turned("Jati", (-.014, r, 0), R, [(0, r + .001), (.0, r + .003), (.028, r + .003), (.028, r + .001)], 26); H.box("Emas2", -.012, .012, r - .012, r + .012, r + .002, r + .006)


@part
def plastik_kado(H, h=.21):
    """A clear bag with a ribbon, a small bottle in it."""
    H.kantong_serut("Bagged", .06, h)
    with H.at(0, .008, 0, solid=False):
        H.botol_minyak_wangi(.10, .020)


@part
def siwak(H, l=.15):
    H.turned("Pale", (-l / 2, .008, 0), R, [(0, 0), (0, .0075), (l * .86, .0075), (l * .88, .0065), (l, .0065), (l, 0)], 12)


@part
def piring_bros(H):
    """A dish of flower brooches."""
    H.lathe("Keramik", (0, 0, 0), [(0, 0), (0, .05), (.010, .075), (.022, .092), (.024, .091), (.012, .072), (.005, .05), (.005, 0)], 32)
    for x, z, m in ((-.032, .012, "Sky"), (.034, -.010, "PinkKain"), (.005, .045, "Sky"), (-.002, -.042, "PinkKain")):
        [H.lump(m, (x + .017 * np.cos(a), .022, z + .017 * np.sin(a)), .024, .009, -a, .3, .5, 1, 0) for a in np.arange(7) * .898]; H.lump("Emas2", (x, .028, z), .014, .007, 0, 0, 1, 1, 0)


@part
def jarum_pentul(H):
    for i, (x, z, a, m) in enumerate(((-.03, 0, 20, "Red"), (0, .02, 50, "Red"), (.03, -.01, 75, "White"), (.02, .035, 10, "White"))):
        with H.at(x, .003, z, a, solid=False):
            H.rod("Chrome", (-.022, 0, 0), (.022, 0, 0), .0008, 4); H.lump(m, (.024, .001, 0), .009, .0045, 0, 0, 1, 1, 0)


@part
def gantungan_baju(H, w=.40, jepit=True):
    """A wooden hanger lying down, with two clips."""
    H.solid("Kayu2", Polygon([(-w / 2, -.03), (-w / 2 + .01, -.052), (-w * .22, .0), (0, .018), (w * .22, .0), (w / 2 - .01, -.052), (w / 2, -.03), (w * .22, .030), (0, .052), (-w * .22, .030)]).buffer(-.004).buffer(.004), (0, .004, 0), R, B, .014, back=True); t = np.linspace(-1.2, 3.6, 17); H.rod("Chrome", (0, .011, -.035), (0, .011, -.077), .0024, 6); a = np.linspace(-np.pi / 2, 3.3, 17); H.bent("Chrome", np.stack([.022 * np.cos(a), 0 * a + .011, -.098 - .022 * np.sin(a)], 1), .0024, 6, step=.01)
    if jepit:
        H.rod("Chrome", (-w * .36, .011, .055), (w * .36, .011, .055), .0024, 6); [H.rod("Chrome", (s * w * .36, .011, .055), (s * w * .36, .011, .03), .0022, 6) for s in (-1, 1)]; [H.box("Bodi", s * w * .22 - .016, s * w * .22 + .016, 0, .020, .045, .090) for s in (-1, 1)]


LOOK["Manekin"] = _flat((186, 160, 132), .8)
