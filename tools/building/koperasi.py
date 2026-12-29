"""The village cooperative: shut with its loading bay, open for business, and left to ruin. python3 koperasi.py out-folder [name...]"""
from warung import *
from toilet import *
from toilet import ALL, _flat, _grain, _wood
from lapak import rusted

ALL.clear()
LOOK["ZincMarun"] = lambda M, n: M(n, image=image((128, 28, 42), noise(512, (60, .05), (6, .02), seed=4)), rough=.48, metal=.15, double=True)
LOOK["ZincMarunTua"] = lambda M, n: M(n, image=rusted((104, 42, 46), amount=.46, seed=9), rough=.7, metal=.05, double=True)
LOOK["MarunCat"] = _flat((122, 30, 42), .5, .2); LOOK["MarunTua2"] = _grain((92, 42, 42), (30, .16), (5, .08), seed=6)
LOOK["DindingK"] = _grain((238, 234, 224), (60, .02), (3, .012), seed=3); LOOK["AbuK"] = _grain((142, 146, 150), (40, .03), (3, .015), seed=5)
LOOK["DindingC"] = _grain((128, 130, 126), (60, .045), (14, .04), (2, .03), seed=8); LOOK["AbuC"] = _grain((92, 96, 98), (60, .05), (14, .04), (2, .03), seed=9)
LOOK["BeratC"] = _grain((86, 84, 78), (40, .12), (6, .06), seed=12); LOOK["KacaDebu"] = _flat((120, 126, 122), .7, 0, alpha=.45, double=True); LOOK["Lumut"] = _grain((74, 88, 52), (20, .2), (3, .1), seed=2)
LOOK["KarungB"] = _grain((226, 214, 186), (14, .04), (2, .04), seed=14); LOOK["KarungC"] = _grain((150, 138, 112), (14, .09), (2, .05), seed=15); LOOK["Ilalang"] = lambda M, n: M(n, (.20, .26, .08), .9, double=True)


def lambang_(kusam=False):
    """Our own sign of the cooperative: a house with a rice ear."""
    im = Image.new("RGB", (900, 1000), (142, 146, 150) if not kusam else (92, 96, 98)); d = ImageDraw.Draw(im); m = (190, 34, 44) if not kusam else (122, 52, 50); p = (250, 248, 242) if not kusam else (150, 150, 144)
    d.polygon([(450, 60), (830, 330), (770, 330), (770, 600), (130, 600), (130, 330), (70, 330)], m); d.polygon([(450, 130), (700, 318), (700, 540), (200, 540), (200, 318)], p)
    for s in (-1, 1):
        d.line([(450 + s * 6, 530), (450 + s * 60, 360), (450 + s * 40, 250)], m, 12)
        for i in range(6):
            x, y = 450 + s * (18 + i * 9), 500 - i * 42; d.polygon([(x, y + 22), (x + s * 58, y - 6), (x + s * 74, y - 52), (x + s * 26, y - 30)], m)
    d.text((450, 690), "KOPERASI", m, pt(150, BLACK), "mm"); d.text((450, 820), "DESA MAKMUR", m, pt(98, BLACK), "mm"); d.rectangle((120, 890, 780, 902), m); d.text((450, 945), "DARI WARGA UNTUK WARGA", m, pt(48, BLACK), "mm")
    if kusam:
        a = np.asarray(im, float); k = noise(1000, (60, .10), (9, .08), seed=6)[:, :900, None]; w = (noise(1000, (12, 1.), seed=7)[:, :900, None] > 1.15); im = Image.fromarray(np.clip(np.where(w, (96, 98, 98), a) * (1 + k), 0, 255).astype(np.uint8))
    return im


def umbul(H, o, a, w, r=.46, rusak=0, seed=1):
    """Half round bunting in red and white along a wall edge."""
    n = max(1, round(w / (2 * r))); r = w / n / 2; o, a = np.array(o, float), np.array(a, float); g = np.random.default_rng(seed); q = np.linspace(0, np.pi, 19)
    for i in range(n):
        if g.random() < rusak:
            continue
        c = o + a * (2 * i + 1) * r; tilt = 0 if not rusak else g.uniform(-.25, .25)
        for k, (s, m) in enumerate(((1, "Red2" if not rusak else "MarunTua2"), (.72, "PutihKain"), (.46, "Red2" if not rusak else "MarunTua2"), (.20, "PutihKain"))):
            f = Polygon(np.stack([s * r * .98 * np.cos(q), -s * r * .92 * np.sin(q) * (1 + .03 * np.cos(12 * q))], 1)); H.solid(m, affinity.rotate(f, np.degrees(tilt), origin=(0, 0)), c, a, UP, .006 + .003 * k)


def palet(H, w=1.1, d=.9, mat="Panel"):
    [H.box(mat, -w / 2, w / 2, .10, .125, -d / 2 + i * d / 6 + .012, -d / 2 + (i + 1) * d / 6 - .012) for i in range(6)]; [H.box(mat, x - .045, x + .045, .02, .10, -d / 2, d / 2) for x in (-w / 2 + .05, 0, w / 2 - .05)]; [H.box(mat, -w / 2, w / 2, 0, .02, z - .05, z + .05) for z in (-d / 2 + .06, 0, d / 2 - .06)]; H.block(-w / 2, w / 2, -d / 2, d / 2, .125)


def karung_beras(H, n=6, mat="KarungB", seed=1, alas=True, susut=1.):
    """Rice sacks piled flat, two by layer, turned over every other one."""
    y = .125 if alas else 0; g = np.random.default_rng(seed)
    if alas:
        palet(H, mat="Panel" if mat == "KarungB" else "KayuTua")
    for i in range(n):
        k, j = divmod(i, 2); turn_ = k % 2; x, z = ((j - .5) * .50, 0) if not turn_ else (0, (j - .5) * .42)
        if n % 2 and i == n - 1:
            x = z = 0
        with H.at(x + g.uniform(-.02, .02), y + .085 + k * .155, z + g.uniform(-.02, .02), (90 if not turn_ else 0) + g.uniform(-6, 6), solid=False):
            t = np.linspace(-1, 1, 15); rows = []
            for u in np.linspace(-1, 1, 11):
                e = (1 - abs(u) ** 5) ** .5 * .96 + .04; q = np.linspace(0, 2 * np.pi, 25)[:-1]; rows.append(np.stack([0 * q + u * .37, .088 * e * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .8 * (1 + .05 * np.sin(3 * u + i)), .215 * (.90 + .10 * e) * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .8], 1))
            p, tr, nn, uv = kulit(rows, wrap=True, sharp=60, out=np.zeros(3)); H.put(mat, turn_in(p, tr, nn, p[:, [0, 2]] * 1.5))
            if mat == "KarungB":
                H.pic("karung beras", lambda: nama("BERAS", "DESA MAKMUR 25 KG", w=420, h=260, back=(226, 214, 186), ink=(178, 40, 40)), (-.17, .0905, .10), R, .34, .20, B)
    H.block(-.55, .55, -.45, .45, y + .155 * ((n + 1) // 2))


def gulma(H, pts, s=1., seed=1):
    """Tufts of weeds."""
    g = np.random.default_rng(seed)
    for x, z, y in pts:
        for i in range(9):
            H.blade("Ilalang", np.array([x + g.uniform(-.06, .06), y, z + g.uniform(-.06, .06)]), g.uniform(0, 2 * np.pi), s * g.uniform(.22, .50), .020, g.uniform(.9, 1.3), g.uniform(.5, 1.2), 5, .2)


def timbangan_duduk(H):
    """A platform scale with a column."""
    H.soft("BajaGelap", (0, .06, 0), (.50, .10, .56), .02); H.box("Steel", -.23, .23, .11, .118, -.20, .27); H.rod("BajaGelap", (0, .1, -.24), (0, .95, -.24), .028, 14); H.turned("PutihE", (0, 1.05, -.29), F, [(0, 0), (0, .15), (.07, .16), (.08, .15), (.08, 0)], 32); H.dial_bulat("muka timbangan", lambda: dial(6) if False else dial(), .135, -.209 + .0) if False else H.pic("muka timbangan", dial, (-.095, .955, -.208), R, .19, .19); H.block(-.25, .25, -.32, .28, 1.)


def koperasi(H, c):
    rusak = c == "rusak"; buka_ = c == "buka"; tua = lambda a, b: b if rusak else a; W, D, f, h, t = 12.0, 7.6, .16, 3.45, .15; X, Z = W / 2, D / 2; por = 1.55; dd, abu = tua("DindingK", "DindingC"), tua("AbuK", "AbuC"); seng = tua("ZincMarun", "ZincMarunTua"); besi = tua("PutihE", "BeratC")
    H.lantai(-X - .35, X + .35, -Z - .35, Z + por, f, tua("Slab", "BeratC") if not buka_ else "Paving"); H.solid(tua("UbinPutih", "BeratC") if c != "tutup" else "Beton", rect(-X + t, -Z + t, X - t, Z - t), (0, f, 0), R, B, .006, tex=1.6, grid=.6); fl = f + .006
    x0 = .30; bw, step = 1.74, 1.92; bay = [(x0 + i * step, x0 + i * step + bw) for i in range(5)]; hh = 2.45; top = h - f
    # the front: five openings, then the grey wall with the sign
    H.tembok(dd, (-X, f, Z), R, W, top, [(a, 0, b, hh) for a, b in bay], t, "Inner" if not rusak else dd); H.bar(abu, (-X, 0, Z), R, bay[-1][1] + .16, W + .002, f, h, 0, .02); [H.box(tua("PutihE", "BeratC"), -X + a - .16, -X + a, f, h, Z, Z + .07) for a, _ in bay + [(bay[-1][1] + .16, 0)]]
    with H.at(X - 1.0, f + 1.62, Z + .024, solid=False):
        H.pic(f"lambang {c}", lambda: lambang_(rusak), (-.72, -.80, 0), R, 1.44, 1.60)
    # sides and back
    lod = (1.0, 0, 3.7, 2.75); kanan = [lod] if c == "tutup" else [(1.6, 1.15, 2.7, 2.15), (4.6, 1.15, 5.7, 2.15)] if buka_ else [(2.6, 0, 3.6, 2.15)]
    H.tembok(dd, (X, f, Z - t), B, D - 2 * t, top, kanan, t, "Inner" if not rusak else dd); H.tembok(dd, (-X, f, -Z + t), F, D - 2 * t, top, [], t, "Inner" if not rusak else dd)
    bl = [(a, 2.45, a + 1.1, 2.75) for a in (1.0, 3.9, 6.9, 9.9)] if not buka_ else [(6.0, 1.35, 7.0, 2.15), (8.2, 1.35, 9.2, 2.15), (10.2, 1.35, 11.2, 2.15), (1.2, 0, 2.15, 2.1)]
    H.tembok(dd, (X, f, -Z), L, W, top, bl, t, "Inner" if not rusak else dd)
    for q in bl:
        if q[1] > 2.2:
            angin(H, (X, f, -Z), L, q[0], q[2], q[1], q[3], 4, tua("Dark", "Dark"))
        elif q[1]:
            H.jendela((X, f, -Z), L, *q, 2, "Kosen", .05, .10)
    for u in (3.0, 6.0, 9.0):
        H.bar(besi if not rusak else dd, (X, 0, -Z), L, u - .10, u + .10, f, h, 0, .06)
    for s in (-1, 1):
        H.bar(dd, *(((X, 0, Z), B) if s > 0 else ((-X, 0, -Z), F)), D / 2 - .10 if not (s > 0 and c == "tutup") else 5.2, D / 2 + .10 if not (s > 0 and c == "tutup") else 5.4, f, h, 0, .06)
    # roof: a ridge along the building, trusses, gables of sheet metal
    hr = h + 1.75; sl = (hr - h) / Z; ov = .55; y0 = h - ov * sl; g = np.random.default_rng(11); lapis = []
    for e in (1, -1):
        o = np.array([-(X + .45) * e, y0 + .07, (Z + ov) * e]); a = np.array([e, 0, 0.]); b = unit(np.array([[0, hr - y0, -(Z + ov) * e]]))[0]; l = np.hypot(Z + ov, hr - y0); w = W + .9
        if not rusak:
            H.zinc(o, a, b, w, l, seng)
        else:
            m = 13
            for i in range(m):
                for j in range(2):
                    if (e, i, j) in ((1, 3, 1), (1, 9, 0), (-1, 5, 1), (-1, 10, 1), (1, 10, 1)):
                        continue
                    H.zinc(o + a * w * i / m + b * l * j / 2 + np.array(UP, float) * (.012 * j + g.uniform(0, .010)) - b * (.10 * j), a, unit((b + a * g.uniform(-.012, .012))[None])[0], w / m + .05, l / 2 + .08, seng)
        H.box(tua("PutihE", "KayuTua"), -X - .42, X + .42, y0 - .03, y0 + .07, *sorted((e * (Z + ov - .03), e * (Z + ov)))); [H.beam(tua("PutihE", "KayuTua"), (x * (X + .43), y0 + .02, e * (Z + ov)), (x * (X + .43), hr + .04, 0), .15, .03, R) for x in (-1, 1)]
    k = np.array([[(-(X + .45) + (W + .9) * u, hr + .13 - abs(v) * .24 * sl + .02, v * .24) for u in (0, 1)] for v in (1, .4, 0, -.4, -1)]); H.put(seng, turn_in(*skin(k, False, True)))
    for s in (-1, 1):
        x = s * (X - t / 2); n = 15; q = Polygon([(-Z, 0), (Z, 0), (0, hr - h - .02)])
        for i in range(2 * n):
            u = -Z + i * D / (2 * n); p = q.intersection(rect(u + .008, 0, u + D / (2 * n) - .008, 4))
            if p.area > .001 and not (rusak and (i, s) in ((8, 1), (9, 1), (21, -1))):
                H.solid(tua("MarunCat", "MarunTua2"), p, (x - .04, h, 0), B, UP, .05, back=True)
        H.solid(tua("MarunCat", "MarunTua2"), q, (x - .06, h, 0), B, UP, .015, back=True) if not rusak else None; H.box(dd, x - .08, x + .08, h - .02, h + .08, -Z, Z)
    kayu = tua("Panel", "KayuTua")
    for x in np.linspace(-X + 2, X - 2, 5):
        H.box(kayu, x - .04, x + .04, h, h + .14, -Z + .05, Z - .05); [H.beam(kayu, (x, h - .10, e * (Z - .06)), (x, hr - .13, 0), .12, .06, R) for e in (-1, 1)]; H.box(kayu, x - .035, x + .035, h + .14, hr - .06, -.05, .05); [H.beam(kayu, (x, h + .16, e * .10), (x, h + (hr - h) * .5, e * Z * .5), .08, .05, R) for e in (-1, 1)]
    for v in (.2, .5, .8):
        [H.box(kayu, -X - .3, X + .3, y0 + (hr - y0) * v - .06, y0 + (hr - y0) * v + .0, e * (Z + ov) * (1 - v) - .03, e * (Z + ov) * (1 - v) + .03) for e in (-1, 1)]
    for x in (-X - .42, X + .42):                              # gutters' pipes at the corners
        H.bent(besi, bend([(x, y0 - .02, Z + ov - .10), (x, y0 - .18, Z + ov - .10), (np.sign(x) * (X + .06), y0 - .5, Z - .2), (np.sign(x) * (X + .06), f + .1, Z - .2)], .08), .035, 9, step=.06)
    # the porch
    pw = -X + bay[-1][1] + .16; ph0, ph1 = 3.02, 2.62
    for i, (a, _) in enumerate(bay + [(bay[-1][1] + .16, 0)]):
        x = -X + a - .08
        if not (rusak and i == 2):
            H.box(besi, x - .06, x + .06, f, ph1 - .03, Z + por - .28, Z + por - .16); H.block(x - .06, x + .06, Z + por - .28, Z + por - .16, 2.5); H.beam(besi, (x, ph0 - .08, Z + .02), (x, ph1 - .05, Z + por - .12), .07, .05, R)
    if buka_:
        H.box("DindingK", -X - .12, pw + .10, 2.80, 3.04, Z + .0, Z + por + .05); H.box("PutihE", -X - .14, pw + .12, 3.04, 3.08, Z, Z + por + .07); umbul(H, (-X - .12, 2.80, Z + por + .055), R, pw + .22 + X); umbul(H, (-X - .125, 2.80, Z + .02), F, por, .39)
    else:
        n = 6 if rusak else 1; o = np.array([-X - .14, ph1, Z + por + .06]); bb = unit(np.array([[0, ph0 - ph1, -por - .04]]))[0]; w = pw + X + .28; [H.zinc(o + np.array([w * i / n, .012 * (i % 2), 0]), np.array(R, float), bb, w / n + .02, np.hypot(por + .04, ph0 - ph1), seng) for i in range(n) if not (rusak and i == 3)]; H.box(besi, -X - .12, pw + .12, ph1 - .07, ph1 - .01, Z + por - .25, Z + por - .19)
        if rusak:
            umbul(H, (-X - .12, ph1 - .02, Z + por + .07), R, pw + .22 + X, rusak=.5, seed=4)
    # what closes the openings
    for i, (a, b) in enumerate(bay):
        xa, xb = -X + a, -X + b
        if c == "tutup" or (rusak and i in (0, 3)):
            z = Z - t / 2; H.box(tua("MarunCat", "MarunTua2"), xa, xb, f + hh - .16, f + hh, z - .09, z + .09)
            yb = 0 if not rusak else (.55 if i == 0 else 1.05)
            with daun(H, f"Rol {i + 1}", (xa, f + hh - .14, z), **({} if rusak else dict(openStretch=.07))):
                n = 10; H.ribbed(tua("ZincMarun", "ZincMarunTua"), np.array([xa + .02, f + yb + .02, z + .015]), np.array(R, float), np.array(UP, float), bw - .04, hh - .16 - yb, ZIG, .14, 1., step=.4); H.box(tua("MarunCat", "MarunTua2"), xa + .02, xb - .02, f + yb, f + yb + .07, z - .02, z + .035); H.box(tua("MarunCat", "MarunTua2"), xa + .02, xb - .02, f + yb + .02, f + hh - .16, z - .004, z + .0)
                if not rusak:
                    H.box("Reel", (xa + xb) / 2 - .08, (xa + xb) / 2 + .08, f + .10, f + .14, z + .035, z + .055)
            H.block(xa, xb, z - .05, z + .05, f + hh)
        elif rusak:
            [H.beam("KayuTua", (xa, f + y, Z + .02), (xb, f + y + s, Z + .02), .14, .025, F) for y, s in (((.7, .25), (1.5, -.18)) if i != 2 else ((1.25, .35),))]
    if buka_:
        o = (-X, f, Z)
        for i, (a, b) in enumerate(bay):
            if i != 2:
                H.jendela(o, R, a, .10, b, hh - .02, 2, "PutihE", .06, .0)
            else:
                [H.bar("PutihE", o, R, *q, -.10, -.03) for q in ((a, a + .05, 0, hh), (b - .05, b, 0, hh), (a, b, hh - .06, hh), (a, b, 2.10, 2.16))]; H.sheet("Glass", rect(a, 2.16, b, hh - .06), (-X, f, Z - .065), R, UP); H.leaves(-X + a + .053, -X + b - .053, f, 2.09, Z - .065, "PutihE", "Steel")
                H.pic("buka koperasi", lambda: nama("BUKA", "SENIN SAMPAI SABTU", w=420, h=240, back=(190, 34, 44), ink=(255, 255, 255)), (-X + bay[1][1] - .62, f + 1.35, Z - .02), R, .44, .25)
        for x in (-X + bay[0][0] + .05, -X + bay[-1][1] - .05):   # tied curtains at both ends
            [H.solid("MarunCat", rect(-.02, 0, .02, 2.2), (x + s * .045, f + .2, Z - t - .03), R, UP, .03, back=True) for s in (-1, 0, 1)]
    # inside
    zb, zf = -Z + t, Z - t; xl, xr = -X + t, X - t
    if c == "tutup":
        z = Z - t; H.solid("Slab", Polygon([(X, 0), (X + 1.9, 0), (X, f)]) if False else rect(X, -(z - lod[0] + .1), X + .36, -(z - lod[2] - .1)), (0, 0, 0), R, B, f); za, zc = z - lod[2] - .1, z - lod[0] + .1
        H.quad("Beton", (X + 2.0, .004, zc), (X + 2.0, .004, za), (X + .35, f, za), (X + .35, f, zc), 2.); [H.floor(X + .35 + i * .41, X + .35 + (i + 1) * .41, za, zc, f * (1 - (i + .5) / 4)) for i in range(4)]
        a, b = z - lod[2], z - lod[0]; H.box("MarunCat", X - t - .03, X - .02, f + lod[3] - .22, f + lod[3], a, b); [H.box("PutihE", X - .02, X + .03, f, f + lod[3], v - .04, v + .04) for v in (a, b)]; H.box("ZincMarun", X - .09, X - .06, f + lod[3] - .55, f + lod[3] - .2, a + .02, b - .02)
        for x in (-4.9, -2.9, -.9):
            with H.at(x, fl, zb + .05):
                H.box("BajaGelap", -.9, .9, 0, .001, 0, .001); [H.box("BiruM", px - .03, px + .03, 0, 2.3, pz - .03, pz + .03) for px in (-.88, .88) for pz in (.05, .75)]; H.block(-.9, .9, 0, .8, 2.3)
                for y in (.12, .85, 1.58):
                    H.box("Oranye4" if "Oranye4" in LOOK else "Orange", -.88, .88, y - .06, y, .02, .08); H.box("Oranye4", -.88, .88, y - .06, y, .72, .78); H.box("Panel", -.88, .88, y, y + .02, .04, .76)
                    for i in range(3):
                        with H.at(-.58 + i * .58, y + .02, .40, 4 * i - 5, solid=False):
                            H.kardus(.48, .46, .30 + .08 * ((i + int(y * 3)) % 3))
        for x, zz, n in ((-4.6, 1.3, 8), (-2.9, 1.5, 6), (-1.0, 1.2, 10), (1.4, -2.6, 8), (3.0, -2.7, 6)):
            with H.at(x, fl, zz, 90 if n == 10 else 4):
                karung_beras(H, n, seed=n)
        with H.at(2.6, fl, 1.6, -30):
            timbangan_duduk(H)
        [pasang(H, (4.9, fl + .13 * i, -2.7, 3 * i, lambda H: palet(H))) for i in range(6)]
    else:
        pr = 0 if not rusak else 1
        for x in (-4.55, -2.75):
            if not rusak:
                H.island(x, -1.9, 1.5, fl); H.block(x - .45, x + .45, -1.9, 1.5, 1.6)
            else:
                with H.at(x, fl, -.2, 86 if x < -4 else 100, roll=0 if x < -4 else 5):
                    [H.box("BeratC", s * w_ - .02, s * w_ + .02, 0, 1.6, z - .02, z + .02) for s in (-1, 0, 1) for w_ in (1.6,) for z in (-.32, .32)]; [H.box("BeratC", -1.62, 1.62, y, y + .025, -.34, .34) for y in (.14, .62, 1.10, 1.56)]; H.block(-1.6, 1.6, -.34, .34, 1.6)
                    for i, (u, y) in enumerate(((-1.2, .165), (.5, .165), (-.4, .645), (1.1, .645), (.2, 1.125))):
                        with H.at(u, y, .03, 14 * i, solid=False):
                            H.kardus(.36, .30, .24) if i % 2 else H.kaleng_minyak(.18, .26, True)
        for i, x in enumerate((-4.9, -3.6, -2.3, -1.0) if not rusak else (-4.6, -2.9)):
            with H.at(x, fl, zb + .02, 0, roll=0 if not rusak or i == 0 else 7):
                H.rak(1.25) if not rusak else [H.box("BeratC", s * .6 - .015, s * .6 + .015, 0, 1.95, 0, .36) for s in (-1, 1)] + [H.box("BeratC", -.6, .6, y, y + .02, 0, .36) for y in (.1, .55, 1.0, 1.45, 1.9)]
        with H.at(1.2, fl, -.6, 0):
            H.meja_kantor(1.6, .7) if not rusak else H.meja_kayu(1.5, .7, .75, "KayuTua")
        if not rusak:
            pasang(H, (1.05, fl + .75, -.62, 180, lambda H: H.komputer()), (1.75, fl + .75, -.6, 180, lambda H: H.timbangan_meja()), (.62, fl + .75, -.5, 160, lambda H: H.kasir()), (1.2, fl, -1.35, 0, lambda H: H.kursi_kantor()), (3.6, fl + 1.75, zb + .01, 0, lambda H: H.papan_gabus(.9, .6)), (4.75, fl + 1.75, zb + .01, 0, lambda H: H.papan_gabus(.7, .5)), (.9, fl + 2.35, zb + .01, 0, lambda H: H.jam(.17)))
            pasang(H, (xr - .02, fl, -2.6, -90, lambda H: H.rak_buku(1.1, 1)), (xr - .03, fl, -1.35, -90, lambda H: H.lemari_arsip()), (4.9, fl, .2, -20, lambda H: timbangan_duduk(H)))
        for x, zz, n, yaw in ((.2, 1.9, 8, 0), (1.7, 2.0, 6, 5), (3.3, 1.6, 10, 90), (5.0, 2.4, 6, 90), (3.0, -2.6, 6, 0)):
            with H.at(x, fl, zz, yaw):
                karung_beras(H, n - 2 * rusak, "KarungB" if not rusak else "KarungC", seed=n + int(x * 3))
        for i, (x, zz, y) in enumerate(((.4, -2.9, 0), (.95, -3.0, 0), (.6, -2.95, .34), (4.4, -.9, 0), (4.95, -1.0, 0))):
            with H.at(x, fl + y, zz, 12 * i - 20):
                H.kardus(.5, .4, .34)
        if rusak:
            pasang(H, (4.8, fl, -.2, -25, lambda H: timbangan_duduk(H)), (5.2, fl, -3.0, 0, lambda H: H.drum_air(.7, .27, "BiruTua" if "BiruTua" in LOOK else "Navy", False)), (4.3, fl, -3.1, 20, lambda H: H.jeriken(.34, .24, .14)), (1.5, fl + .75, -.55, 10, lambda H: H.lentera()))
            for i, (x, k) in enumerate(((2.0, 1), (2.3, 2), (2.65, 3))):
                with H.at(x, fl, zb + .08, 0, pitch=-8, roll=4 * (i - 1)):
                    H.sapu(1.25) if k == 1 else H.rod("KayuTua", (0, 0, 0), (0, 1.5, 0), .018, 8)
            for i in range(26):                                   # rubble and broken sheets on the floor
                x, zz = g.uniform(xl + .4, xr - .4), g.uniform(-2.6, 3.0); H.lump("BeratC", (x, fl, zz), g.uniform(.05, .16), g.uniform(.05, .12), g.uniform(0, 180), 0, .5, i, .08)
            H.zinc(np.array([-2.6, fl + .05, .6]), unit(np.array([[1, .04, .5]]))[0], unit(np.array([[-.5, .10, 1.]]))[0], .9, 1.8, seng)
    for x in (-3.6, 0, 3.6):
        if not rusak:
            [H.rod("Reel", (x + e, h - .02, 0), (x + e, h - .35, 0), .004, 5) for e in (-.5, .5)]; neon(H, x, h - .33, 0, 1.3)
    if rusak:
        for x, zz in ((.8, .4), (-3.2, 1.0)):
            H.rod("Black", (x, h, zz), (x, h - .75, zz), .005, 6); H.turned("BeratC", (x, h - .85, zz), UP, [(0, .17), (.02, .165), (.09, .06), (.12, .025), (.12, 0)], 24); H.lathe("Lamp", (x, h - .91, zz), [(0, 0), (.0, .022), (.03, .032), (.06, .018), (.065, 0)], 16)
        for x, zz, yaw in ((X - 1.0, Z + .03, 0), (X + .01, 1.6, 90)):
            with H.at(x, 2.86, zz, yaw, solid=False):
                H.bent("BeratC", bend([(0, 0, 0), (0, .10, .10), (0, .10, .26), (0, .02, .30)], .05), .014, 8); H.turned("BeratC", (0, -.10, .30), UP, [(0, .13), (.02, .125), (.09, .04), (.12, .02), (.12, 0)], 22); H.lathe("Lamp", (0, -.14, .30), [(0, 0), (0, .02), (.03, .03), (.055, .015), (.06, 0)], 14)
        pts = [(x, Z + por + g.uniform(-.15, .30), 0 if g.random() < .8 else f) for x in np.linspace(-X - .2, X + .2, 26)]; pts = [(x, z, f if z < Z + por else 0) for x, z, _ in pts] + [(X + .35 + g.uniform(0, .25), z, 0) for z in np.linspace(-Z, Z, 13)] + [(-X - .35 - g.uniform(0, .25), z, 0) for z in np.linspace(-Z, Z, 13)] + [(x, -Z - .4 - g.uniform(0, .2), 0) for x in np.linspace(-X, X, 18)] + [(g.uniform(-5, 5), Z + g.uniform(.1, 1.3), f) for _ in range(9)]; gulma(H, pts, 1.1, 5)
        for o, a, w in (((-X, f, Z + .022), R, W), ((X, f, -Z), L, W), ((X, f, Z), B, D), ((-X, f, -Z), F, D)):              # moss that climbs from the ground
            for _ in range(5):
                x = g.uniform(.5, w - .5); q = np.linspace(0, np.pi, 12); rr = g.uniform(.25, .55); s = Polygon(np.stack([x + rr * np.cos(q) * (1 + .2 * g.random(12)), rr * .9 * np.sin(q) * (.6 + .6 * g.random(12))], 1))
                if not (w == W and a is R and any(u - .3 < x < v + .3 for u, v in bay)) and not (a is B and 2.0 < x < 4.2):
                    H.solid("Lumut", s.buffer(0), o, a, UP, .004)
        z = Z - t; a, b = z - kanan[0][2], z - kanan[0][0]; [H.box("KayuTua", X - t, X + .02, f, f + 2.15, v - .04, v + .04) for v in (a, b)]; H.box("KayuTua", X - t, X + .02, f + 2.15, f + 2.22, a - .04, b + .04)
        with H.at(X - .08, f, a + .04, -90):
            with daun(H, "Pintu samping", (0, 0, 0), openAngle=-.9):
                H.box("KayuTua", .02, .90, .02, 2.12, -.02, .02); [H.box("BeratC", .02, .90, y, y + .10, .02, .035) for y in (.3, 1.0, 1.7)]
    if buka_:
        z = Z - t; [H.jendela((X, f, z), B, *q, 2, "PutihE", .06, .12) for q in kanan]; a, b = X - bl[3][2], X - bl[3][0]; H.box("Baja", a, b, f, f + 2.1, -Z + .03, -Z + .07); H.block(a, b, -Z, -Z + .1, 2.2)
        with H.at(X - 4.2, 2.2, -Z, 180, 1.2, solid=False):
            H.ac_luar()
        pasang(H, (-X + .55, f, Z + .45, 0, lambda H: H.bak_sampah("Green", .85)), (-.95, f, Z + .35, 0, lambda H: H.keset(1.2, .6) if False else None), (X - 1.0, f, Z + .42, 0, lambda H: H.bangku_panjang(1.3)), (X + .35 - .2, f, Z + 1.2, 0, lambda H: H.pot_tanaman("monstera", .9, seed=4, r=.18)))
        with H.at(-X + (bay[2][0] + bay[2][1]) / 2, f, Z + .5):
            H.keset(1.3, .6)
    return dict(stand=(-X + 5.0, 0, Z + por + 2.0), use=dict(on="Buka pintu", off="Tutup pintu"))


for _c in ("tutup", "buka", "rusak"):
    gedung(f"koperasi-desa-{_c}")(lambda H, c=_c: koperasi(H, c))

if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
