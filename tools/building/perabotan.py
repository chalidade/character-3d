"""What stands in an Indonesian house: teak sofas, cupboards, beds, a stove stand, shoe racks. Every part stands on y = 0 round its own origin and faces +z."""
from resto import *
from lapak import _flat, _grain, _wood


# --- cloth and pictures ---------------------------------------------------------------------------------------------------------------
def shade_(im, *s, seed=3):
    a = np.asarray(im.convert("RGB"), float); n = a.shape[0]; return Image.fromarray(np.clip(a * (1 + noise(n, *(s or ((40, .03), (2, .035))), seed=seed))[..., None], 0, 255).astype(np.uint8))


def damask(back=(214, 184, 128), ink=(178, 138, 78), n=512, k=2):
    """Curled leaves in a diamond grid, as on a parlour set."""
    im = Image.new("RGB", (n, n), back); d = ImageDraw.Draw(im); s = n / k
    for i in range(-1, k * 2 + 1):
        for j in range(-1, k * 2 + 1):
            if (i + j) % 2:
                continue
            x, y = i * s / 2, j * s / 2
            for a in range(8):
                t = a * np.pi / 4; r = s * (.17 if a % 2 else .24); u, v = x + r * np.cos(t), y + r * np.sin(t); d.ellipse((u - s * .055, v - s * .055, u + s * .055, v + s * .055), fill=ink); d.line((x, y, u, v), fill=ink, width=int(s * .035))
            d.ellipse((x - s * .06, y - s * .06, x + s * .06, y + s * .06), fill=back, outline=ink, width=3)
    return shade_(im)


def bunga_kain(back=(236, 222, 200), cols=((206, 92, 96), (226, 150, 120), (214, 170, 90)), n=512, m=26, seed=5, r0=26):
    """Loose flowers with leaves; the picture closes at its edges."""
    r = np.random.default_rng(seed); im = Image.new("RGB", (n, n), back); d = ImageDraw.Draw(im)
    for i in range(m):
        x, y, s = r.uniform(0, n), r.uniform(0, n), r.uniform(.6, 1.1) * r0; c = cols[i % len(cols)]; t0 = r.uniform(0, 6)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                u, v = x + ox, y + oy
                if -60 < u < n + 60 and -60 < v < n + 60:
                    for a in (t0, t0 + 2.2, t0 + 4):
                        p, q = u + 1.55 * s * np.cos(a), v + 1.55 * s * np.sin(a); d.ellipse((p - s * .42, q - s * .42, p + s * .42, q + s * .42), fill=(112, 146, 92))
                    for a in np.arange(6) * np.pi / 3 + t0:
                        p, q = u + .62 * s * np.cos(a), v + .62 * s * np.sin(a); d.ellipse((p - s * .46, q - s * .46, p + s * .46, q + s * .46), fill=c, outline=tuple(int(e * .82) for e in c), width=2)
                    d.ellipse((u - s * .3, v - s * .3, u + s * .3, v + s * .3), fill=(238, 200, 96))
    return shade_(im)


def kotak_kain(a=(236, 214, 160), b=(214, 176, 104), n=512, k=6):
    y, x = np.mgrid[:n, :n] * k / n; u = ((x % 1) < .5) * .5 + ((y % 1) < .5) * .5; thin = (np.abs(x % 1 - .25) < .03) | (np.abs(y % 1 - .25) < .03); m = np.clip(u - .25 * thin, 0, 1)[..., None]; return shade_(Image.fromarray((np.array(a) * (1 - m) + np.array(b) * m).astype(np.uint8)))


def karpet(w=900, h=600, back=(196, 176, 96), edge=(120, 128, 66), ink=(150, 104, 58), arch=False):
    """A woven rug with a border and a medallion; arch: a prayer mat's niche instead (no script on it)."""
    im = Image.new("RGB", (w, h), edge); d = ImageDraw.Draw(im); lite = tuple(int(min(255, c * 1.18)) for c in back)
    for k, c in ((.03, lite), (.045, ink), (.115, lite), (.13, back)):
        m = int(min(w, h) * k); d.rectangle((m, m, w - m, h - m), fill=c)
    m = int(min(w, h) * .08); s = int(min(w, h) * .055)
    for x in np.linspace(m, w - m, max(3, round((w - 2 * m) / s / 1.5))):
        for y in (m, h - m):
            d.polygon([(x, y - s * .5), (x + s * .5, y), (x, y + s * .5), (x - s * .5, y)], fill=lite)
    for y in np.linspace(m, h - m, max(3, round((h - 2 * m) / s / 1.5))):
        for x in (m, w - m):
            d.polygon([(x, y - s * .5), (x + s * .5, y), (x, y + s * .5), (x - s * .5, y)], fill=lite)
    cx, cy, q = w / 2, h / 2, min(w, h)
    if arch:
        a, b = w * .26, h * .24; pts = [(cx - a, h * .80), (cx - a, b + a * .9)] + [(cx - a * np.cos(t) * (1 - .10 * np.sin(2 * t)), b + a * .9 - a * .9 * np.sin(t)) for t in np.linspace(0, np.pi / 2, 14)]; pts += [(2 * cx - x, y) for x, y in pts[::-1]]
        d.polygon(pts, fill=edge, outline=lite); [d.ellipse((cx - r, h * .36 - r, cx + r, h * .36 + r), fill=c) for r, c in ((q * .11, lite), (q * .085, ink), (q * .05, lite))]; d.line((cx, b, cx, h * .30), fill=lite, width=4)
        for i in range(9):
            for j in range(5):
                x, y = cx + (j - 2) * a * .36, h * .50 + i * h * .033; d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=ink if (i + j) % 2 else lite)
    else:
        for r, c in ((.33, lite), (.30, edge), (.24, ink), (.20, lite), (.13, edge), (.07, lite)):
            d.polygon([(cx + q * r * 1.35 * np.cos(t) * (1 + .13 * np.cos(8 * t)), cy + q * r * np.sin(t) * (1 + .13 * np.cos(8 * t))) for t in np.linspace(0, 2 * np.pi, 97)], fill=c)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = cx + sx * w * .33, cy + sy * h * .28; [d.ellipse((x - r, y - r, x + r, y + r), fill=c) for r, c in ((q * .06, edge), (q * .035, lite))]
    a = np.asarray(im, float); r = np.random.default_rng(2); a = a * (1 + r.normal(0, .045, a.shape[:2]) + .05 * np.sin(np.arange(h) * np.pi)[:, None])[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def anyam_rotan(n=512, cells=10):
    """Six-way cane work, as in the back of a parlour chair."""
    im = Image.new("RGB", (n, n), (118, 84, 48)); d = ImageDraw.Draw(im); s = n / cells
    for i in range(-cells, cells * 2):
        for o in (0, .28):
            u = (i + o) * s; c = (220, 186, 126); d.line((u, 0, u, n), fill=c, width=int(s * .13)); d.line((0, u, n, u), fill=c, width=int(s * .13))
        for k in (1, -1):
            d.line((i * s + s * .64, 0, i * s + s * .64 + k * n, n), fill=(206, 168, 108), width=int(s * .16))
    return shade_(im)


def kalender_():
    im = Image.new("RGB", (340, 480), (246, 243, 236)); d = ImageDraw.Draw(im)
    for y in range(210):
        t = y / 210; d.line((14, 30 + y, 326, 30 + y), fill=tuple(int(a * (1 - t) + b * t) for a, b in zip((150, 192, 222), (240, 214, 176))))
    d.polygon([(14, 200), (110, 96), (170, 168), (230, 112), (326, 200)], fill=(110, 134, 150)); d.polygon([(14, 240), (14, 196), (326, 186), (326, 240)], fill=(122, 156, 86)); [d.line((14, 200 + i * 9, 326, 192 + i * 10), fill=(96, 132, 66), width=2) for i in range(4)]
    d.text((170, 272), "DESEMBER", (170, 44, 36), pt(34), "mm")
    for i in range(35):
        if 1 <= i - 1 <= 31:
            d.text((40 + i % 7 * 43, 312 + i // 7 * 34), str(i - 1), (190, 40, 36) if i % 7 == 0 else (60, 62, 66), pt(21), "mm")
    return im


def jam_(n=256, back=(244, 243, 238)):
    im = Image.new("RGB", (n, n), back); d = ImageDraw.Draw(im); c = n / 2
    for i in range(60):
        a = i * np.pi / 30; r = c * (.80 if i % 5 else .74); d.line((c + r * np.sin(a), c - r * np.cos(a), c + c * .86 * np.sin(a), c - c * .86 * np.cos(a)), fill=(50, 52, 56), width=2 if i % 5 else 5)
    for i in range(1, 13):
        a = i * np.pi / 6; d.text((c + c * .60 * np.sin(a), c - c * .60 * np.cos(a)), str(i), (40, 42, 46), pt(int(n * .10)), "mm")
    for a, r, w in ((np.radians(305), .42, 8), (np.radians(60), .62, 5)):
        d.line((c, c, c + c * r * np.sin(a), c - c * r * np.cos(a)), fill=(34, 36, 40), width=w)
    d.ellipse((c - 7, c - 7, c + 7, c + 7), fill=(186, 50, 44)); return im


def lukisan(kind=0, w=320, h=420):
    """Something for a frame: 0 round shapes, 1 hills, 2 a family (faceless), 3 an ornament of stars."""
    cols = ((236, 228, 214), (214, 150, 110), (150, 164, 150), (120, 92, 76)); im = Image.new("RGB", (w, h), cols[0]); d = ImageDraw.Draw(im)
    if kind == 0:
        d.ellipse((w * .2, h * .16, w * .74, h * .54), fill=cols[1]); d.pieslice((w * .1, h * .42, w * .9, h * 1.1), 180, 360, fill=cols[2]); d.ellipse((w * .5, h * .52, w * .84, h * .78), fill=cols[3])
    elif kind == 1:
        d.rectangle((0, 0, w, h), fill=(200, 216, 218)); d.polygon([(0, h * .6), (w * .4, h * .25), (w, h * .66), (w, h), (0, h)], fill=(126, 146, 140)); d.polygon([(0, h * .75), (w * .6, h * .55), (w, h * .7), (w, h), (0, h)], fill=(156, 172, 110))
    elif kind == 2:
        d.rectangle((0, 0, w, h), fill=(150, 168, 172))
        for x, y, s, c, k in ((.32, .36, 1, (70, 78, 110), 0), (.66, .40, .95, (150, 70, 80), 1), (.49, .60, .62, (222, 178, 80), 0)):
            r = w * .13 * s; X, Y = w * x, h * y; d.pieslice((X - r * 1.9, Y + r * 1.0, X + r * 1.9, Y + r * 6), 180, 360, fill=c); d.rectangle((X - r * .4, Y + r * .5, X + r * .4, Y + r * 1.5), fill=(190, 140, 106)); d.ellipse((X - r * 1.12, Y - r * 1.35, X + r * 1.12, Y + r * (1.5 if k else .6)), fill=c if k else (40, 32, 30)); d.ellipse((X - r * .84, Y - r * .92, X + r * .84, Y + r * 1.05), fill=(206, 156, 120))
    else:
        d.rectangle((0, 0, w, h), fill=(34, 74, 56)); d.rectangle((w * .05, h * .08, w * .95, h * .92), outline=(206, 166, 84), width=6)
        for i in range(5):
            x = w * (.14 + .18 * i); s = min(w, h) * (.16 if i % 2 else .24); y = h / 2
            for a in (0, np.pi / 4):
                d.polygon([(x + s * np.cos(a + k * np.pi / 2), y + s * np.sin(a + k * np.pi / 2)) for k in range(4)], outline=(214, 176, 92), width=5)
            d.ellipse((x - s * .3, y - s * .3, x + s * .3, y + s * .3), fill=(214, 176, 92))
    return im


LOOK.update(Jati=_wood((128, 82, 52), 6, rough=.5, coat=.15), JatiTua=_wood((92, 52, 32), 8, rough=.5, coat=.2), Kayu2=_wood((176, 124, 80), 9, rough=.5), Damask=lambda M, n: M(n, image=damask(), rough=.9), Kembang=lambda M, n: M(n, image=bunga_kain(), rough=.9), Sprei=lambda M, n: M(n, image=damask((232, 206, 150), (206, 168, 100), k=3), rough=.92), SpreiKotak=lambda M, n: M(n, image=kotak_kain(), rough=.92), Rotan=lambda M, n: M(n, image=anyam_rotan(), rough=.6),
            Kasur=_grain((242, 238, 228), (30, .02), (2, .02), rough=.95), Bantal=_grain((248, 246, 240), (24, .03), (2, .02), rough=.95), Selimut=_grain((214, 192, 156), (20, .04), (1, .05), rough=.95), KainAbu=_grain((186, 182, 176), (24, .03), (1, .06), rough=.95), KainTua=_grain((92, 96, 104), (24, .03), (1, .06), rough=.95), KainOranye=_grain((206, 128, 74), (24, .03), (1, .06), rough=.95), KainBiru=_grain((74, 118, 142), (24, .03), (1, .06), rough=.95), KainMerah=_grain((160, 62, 56), (24, .03), (1, .06), rough=.95), Jok=_grain((206, 178, 134), (24, .03), (1, .05), rough=.9),
            Perak=_flat((206, 210, 214), .35, .35), Hijau2=_flat((92, 150, 74), .5), Kawat=_flat((150, 152, 150), .5, .3), Panel2=_flat((234, 232, 226), .55), Keramik=_flat((244, 244, 240), .12, coat=.6))


# --- shapes -----------------------------------------------------------------------------------------------------------------------------
@part
def empuk(H, mat, c, s, e=.55, tex=.45, sag=0.):
    """A cushion: a box blown up, with the centre c and the size s (x, y, z). Thin along its smallest side; e: how square its outline is."""
    s = np.array(s, float) / 2; k = int(np.argmin(s)); i, j = [q for q in range(3) if q != k]; t = np.linspace(0, 2 * np.pi, 33); sg = lambda v, p: np.sign(v) * np.abs(v) ** p; rows = []
    for u in np.linspace(-np.pi / 2, np.pi / 2, 9):
        g = np.zeros((33, 3)); g[:, i] = s[i] * sg(np.cos(u), .28) * sg(np.cos(t), e); g[:, j] = s[j] * sg(np.cos(u), .28) * sg(np.sin(t), e); g[:, k] = s[k] * sg(np.sin(u), .9)
        if sag and k == 1:
            g[:, 1] -= sag * (1 - (g[:, 0] / s[0]) ** 2) * (u > 0)
        rows.append(g + np.array(c, float))
    p, tr, n = skin(np.array(rows))[:3]
    if ((p - np.array(c, float)) * n).sum() < 0:
        tr, n = tr[:, ::-1], -n
    q = p - np.array(c, float); H.put(mat, turn_in(p, tr, n, np.stack([q[:, i], q[:, j]], 1) / tex + .5))


@part
def kaki_bubut(H, x, z, h, r=.026, mat="Jati", y=0.):
    """A turned leg."""
    H.lathe(mat, (x, y, z), [(0, 0), (0, r * .62), (h * .10, r * .85), (h * .16, r * .55), (h * .30, r * 1.05), (h * .52, r * .80), (h * .60, r * .55), (h * .66, r), (h * .72, r * .60), (h * .78, r), (h, r), (h, 0)], 16)


def lengkung(w, h, rise, low=0., n=24, k=1.):
    """The outline of a rail whose upper edge bows up by `rise`."""
    x = np.linspace(-w / 2, w / 2, n); u = 2 * x / w; top = h + rise * (1 - np.abs(u) ** 2) ** k; bot = low * (1 - u ** 2); return Polygon(np.vstack([np.stack([x, bot], 1), np.stack([x, top], 1)[::-1]]))


@part
def ukiran(H, x, y, z, w=.24, h=.07, mat="Jati"):
    """A carved leaf curl on a rail."""
    for s in (-1, 1):
        t = np.linspace(0, 1, 16); a = t * 4.4; r = h * .42 * (1 - .75 * t); H.bent(mat, np.stack([x + s * (w * .30 + r * np.cos(a)) , y + r * np.sin(a), 0 * t + z], 1), .0075, 6, step=.012); H.bent(mat, [(x + s * .012, y, z), (x + s * w * .16, y + h * .34, z), (x + s * w * .30, y + h * .42, z)], .007, 6, step=.015); H.bent(mat, [(x + s * w * .40, y - h * .1, z), (x + s * w * .52, y - h * .28, z)], .006, 6, step=.02)
    H.turned(mat, (x, y + h * .1, z - .008), F, [(0, .022), (.010, .020), (.016, .010), (.018, 0)], 12)


@part
def sofa_jati(H, n=3, mat="Jati", kain="Damask", rotan=False, ukir=True, renda=False, d=.70):
    """The teak parlour seat for n people: turned legs, curled arms, loose cushions (rotan: a back of cane)."""
    s = .54; w = n * s + .16; y = .40; z0, z1 = -d / 2, d / 2; X = w / 2
    for x in (-X + .035, X - .035):
        H.kaki_bubut(x, z1 - .04, .62, .030, mat); H.beam(mat, (x, 0, z0 + .05), (x, .46, z0 + .06), .05, .05); H.beam(mat, (x, .44, z0 + .06), (x, .92, z0 - .02), .05, .045)
        H.bent(mat, [(x, .60, z0 + .04), (x, .635, z0 + .22), (x, .635, z1 - .14), (x, .63, z1 - .02), (x, .60, z1 + .035), (x, .565, z1 + .02), (x, .58, z1 - .01)], .026, 10, step=.03); H.P(x - .012, x + .012, .30, .37, z0 + .06, z1 - .05, "z", mat)
        [H.lathe(mat, (x, .37, z), [(0, .010), (.05, .016), (.12, .009), (.18, .016), (.245, .010)], 10) for z in np.linspace(z0 + .17, z1 - .16, 4)]
    H.P(-X + .05, X - .05, .27, .36, z1 - .06, z1 - .03, "x", mat); H.P(-X + .05, X - .05, .27, .36, z0 + .05, z0 + .08, "x", mat); H.P(-X + .05, X - .05, .34, .36, z0 + .06, z1 - .06, "x", mat); H.solid(mat, lengkung(w - .10, .05, -.0, .030), (0, .235, z1 - .055), R, UP, .02, back=True)
    with H.at(0, .44, z0 + .055, pitch=-9.5, solid=False):
        H.solid(mat, lengkung(w - .06, .07, .10 if ukir else .02), (0, .43, -.02), R, UP, .035, back=True); H.P(-X + .06, X - .06, .02, .07, -.02, .012, "x", mat)
        ukir and H.ukiran(0, .50, .017, min(.42, w * .5), .09, mat); k = n if n > 1 else 1; L_ = (w - .12) / k
        for i in range(k):
            a = -X + .06 + i * L_
            if i:
                H.P(a - .016, a + .016, .05, .44, -.016, .012, "y", mat)
            if rotan:
                H.quad("Rotan", (a + .012, .07, .002), (a + L_ - .012, .07, .002), (a + L_ - .012, .44, .002), (a + .012, .44, .002), .30, both=True)
            else:
                [H.P(a + L_ * u - .012, a + L_ * u + .012, .06, .44, -.010, .006, "y", mat) for u in (.2, .4, .6, .8)]
    for i in range(n):
        x = -X + .08 + s * (i + .5); H.empuk(kain if not rotan else "Rotan", (x, y + .010, .02), (s - .015, .105 if not rotan else .05, d - .14), .30, .42)
        if not rotan:
            with H.at(x, y + .04, z0 + .13, pitch=-10, solid=False):
                H.empuk(kain, (0, .21, 0), (s - .03, .40, .11), .35, .42)
        if renda:
            with H.at(x, y + .04, z0 + .13, pitch=-10, solid=False):
                H.renda(.34, .26, .425, .062)
        H.info["seats"].append([x, y + .055, .04, 0.])
    H.block(-X, X, z0, z1, .62)


@part
def renda(H, w, h, y, z):
    """A lace cloth over the back of a seat, its lower edge scalloped."""
    k = 9; low = [(-w / 2 + w * i / (k * 4), -h - .018 * abs(np.sin(i * np.pi / 4))) for i in range(k * 4 + 1)]; H.solid("Renda", Polygon([(-w / 2, 0), *low, (w / 2, 0)]), (0, y - .02, z), R, UP, .002, tex=.16); H.box("Renda", -w / 2, w / 2, y - .02, y - .016, z - .11, z + .002, .16)


def renda_(n=512):
    y, x = np.mgrid[:n, :n] / n * 4; u, v = x % 1 - .5, y % 1 - .5; r = np.hypot(u, v); a = np.arctan2(v, u); hole = (np.abs(r - .30) < .045 + .02 * np.cos(8 * a)) | ((r < .16) & (np.cos(6 * a) > .4) & (r > .05)) | ((np.abs(u) > .40) & (np.abs(v) > .40)); return shade_(Image.fromarray(np.where(hole[..., None], (206, 196, 176), (248, 244, 234)).astype(np.uint8)))


LOOK["Renda"] = lambda M, n: M(n, image=renda_(), rough=.95, double=True)


@part
def meja_tamu(H, w=.95, d=.52, h=.42, mat="Jati", kaca=True, turned=False):
    """A coffee table with a glass top and a slatted shelf."""
    a, b = w / 2, d / 2
    for q in ((-a, a, b - .06, b), (-a, a, -b, -b + .06)):
        H.P(q[0], q[1], h - .04, h, q[2], q[3], "x", mat)
    for s in (-1, 1):
        H.P(s * (a - .03) - .03, s * (a - .03) + .03, h - .04, h, -b + .06, b - .06, "z", mat)
        for e in (-1, 1):
            H.kaki_bubut(s * (a - .035), e * (b - .035), h - .04, .028, mat) if turned else H.P(s * (a - .035) - .024, s * (a - .035) + .024, 0, h - .04, e * (b - .035) - .024, e * (b - .035) + .024, "y", mat)
    H.box("Clear" if kaca else mat, -a + .06, a - .06, h - .014, h - .004, -b + .06, b - .06); [H.P(-a + .05, a - .05, .12, .134, z - .022, z + .022, "x", mat) for z in np.linspace(-b + .08, b - .08, 6)]
    [H.P(-a + .05, a - .05, h - .075, h - .04, s * (b - .035) - .01, s * (b - .035) + .01, "x", mat) for s in (-1, 1)]; H.block(-a, a, -b, b, h)


@part
def kursi_makan(H, mat="Jati", h=.45, jok=None):
    """A dining chair with a slatted back."""
    for x in (-.19, .19):
        H.P(x - .019, x + .019, 0, h, .16, .198, "y", mat); H.beam(mat, (x, 0, -.21), (x, h, -.18), .038, .036); H.beam(mat, (x, h - .02, -.18), (x, .94, -.25), .038, .034); H.P(x - .012, x + .012, .18, .21, -.18, .17, "z", mat)
    H.P(-.215, .215, h - .012, h + .014, -.20, .215, "z", mat); H.P(-.19, .19, h - .06, h - .012, .165, .19, "x", mat); H.P(-.18, .18, .24, .27, -.01, .012, "x", mat)
    with H.at(0, h, -.18, pitch=-8.6, solid=False):
        H.solid(mat, lengkung(.44, .075, .025), (0, .42, -.016), R, UP, .03, back=True); H.P(-.18, .18, .08, .11, -.012, .010, "x", mat); [H.P(x - .017, x + .017, .10, .43, -.008, .007, "y", mat) for x in (-.115, -.038, .038, .115)]
    if jok:
        H.empuk(jok, (0, h + .032, .01), (.39, .05, .38), .3)
    H.block(-.21, .21, -.22, .21, h); H.info["seats"].append([0., h + (.05 if jok else .014), 0.02, 0.])


@part
def meja_makan(H, w=1.1, d=.8, h=.75, mat="Jati"):
    a, b = w / 2, d / 2; H.P(-a, a, h - .035, h, -b, b, "x", mat, .008); [H.P(-a + .07, a - .07, h - .11, h - .035, s * (b - .08) - .012, s * (b - .08) + .012, "x", mat) for s in (-1, 1)]; [H.P(s * (a - .08) - .012, s * (a - .08) + .012, h - .11, h - .035, -b + .08, b - .08, "z", mat) for s in (-1, 1)]
    [H.P(s * (a - .08) - .032, s * (a - .08) + .032, 0, h - .035, e * (b - .08) - .032, e * (b - .08) + .032, "y", mat) for s in (-1, 1) for e in (-1, 1)]; H.block(-a, a, -b, b, h)


@part
def daun_lemari(H, x0, x1, y0, y1, z, mat="Jati", isi=None, knob=1, grid=0):
    """A cupboard door on the plane z: a frame round a field of the same wood, glass (`isi="Clear"`), wire or a mirror. knob: 1 at its right, -1 left."""
    t = min(.05, (x1 - x0) * .16); g = .002; [H.P(*q, z, z + .020, k, mat, .003) for q, k in (((x0 + g, x0 + t, y0 + g, y1 - g), "y"), ((x1 - t, x1 - g, y0 + g, y1 - g), "y"), ((x0 + t, x1 - t, y0 + g, y0 + t), "x"), ((x0 + t, x1 - t, y1 - t, y1 - g), "x"))]
    if isi == "cermin":
        H.pic("kaca lemari", cermin_gambar, (x0 + t, y0 + t, z + .012), R, x1 - x0 - 2 * t, y1 - y0 - 2 * t, rough=.06)
    elif isi:
        H.box(isi, x0 + t, x1 - t, y0 + t, y1 - t, z + .008, z + .010)
        for i in range(1, grid + 1):
            y = y0 + (y1 - y0) * i / (grid + 1); H.P(x0 + t, x1 - t, y - .010, y + .010, z + .004, z + .018, "x", mat, .002)
    else:
        H.box(mat, x0 + t, x1 - t, y0 + t, y1 - t, z, z + .008, .42); H.P(x0 + t + .02, x1 - t - .02, y0 + t + .02, y1 - t - .02, z + .006, z + .015, "y", mat, .006)
    x = x1 - t / 2 if knob > 0 else x0 + t / 2; H.turned("Brass", (x, (y0 + y1) / 2, z + .02), F, [(0, .004), (.010, .004), (.013, .011), (.022, .009), (.024, 0)], 12)


def cermin_gambar(n=256):
    y, x = np.mgrid[:n, :n] / n; k = np.clip((y - .3) * 2, 0, 1)[..., None]; a = np.array((214, 226, 232)) * (1 - k) + np.array((178, 188, 190)) * k + 14 * (np.abs((x + y * .8) % .7 - .3) < .06)[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


@part
def laci(H, x0, x1, y0, y1, z, mat="Jati", pull="Brass", k=1):
    """A drawer front on the plane z."""
    H.P(x0 + .003, x1 - .003, y0 + .003, y1 - .003, z, z + .018, "x", mat, .004); H.P(x0 + .025, x1 - .025, y0 + .02, y1 - .02, z + .014, z + .022, "x", mat, .004)
    for i in range(k):
        x = x0 + (x1 - x0) * (i + .5) / k; H.bent(pull, [(x - .035, (y0 + y1) / 2 + .006, z + .02), (x - .032, (y0 + y1) / 2 - .008, z + .042), (x + .032, (y0 + y1) / 2 - .008, z + .042), (x + .035, (y0 + y1) / 2 + .006, z + .02)], .004, 6, step=.015)


@part
def badan_lemari(H, w, d, y0, y1, mat="Jati", back=True, shelves=(), open_=True):
    """The box of a cupboard, open at the front."""
    a, b = w / 2, d / 2; [H.box(mat, *q, .42) for q in ((-a, -a + .02, y0, y1, -b, b), (a - .02, a, y0, y1, -b, b), (-a + .02, a - .02, y0, y0 + .02, -b, b), (-a + .02, a - .02, y1 - .02, y1, -b, b), (-a + .02, a - .02, y0 + .02, y1 - .02, -b, -b + .012))]; [H.box(mat, -a + .02, a - .02, y - .008, y + .008, -b + .012, b - .03, .42) for y in shelves]


@part
def mahkota(H, w, d, y, mat="Jati", rise=.0, out=.03):
    """The moulding on top of a cupboard."""
    for i, (h0, h1, o) in enumerate(((0, .022, out * .5), (.022, .05, out), (.05, .062, out * 1.25))):
        H.P(-w / 2 - o, w / 2 + o, y + h0, y + h1, -d / 2, d / 2 + o, "x", mat, .006)
    if rise:
        H.solid(mat, lengkung(w * .92, .02, rise, k=1.6), (0, y + .06, d / 2 - .01), R, UP, .025, back=True); H.ukiran(0, y + .06 + rise * .5, d / 2 + .016, w * .34, rise * .8, mat)


@part
def lemari_hias(H, w=1.05, d=.42, h=1.9, mat="Jati", isi=True, doors=3):
    """The glass cabinet for the good cups: glass doors above, drawers and doors below."""
    lo = .74; H.badan_lemari(w, d, .08, lo, mat); a, b = w / 2, d / 2; H.P(-a - .02, a + .02, lo, lo + .025, -b, b + .02, "x", mat, .006); H.P(-a, a, 0, .08, -b + .02, b - .02, "x", mat); q = w / doors
    for i in range(doors):
        x = -a + i * q; H.laci(x + .01, x + q - .01, lo - .16, lo - .02, b, mat); H.daun_lemari(x + .01, x + q - .01, .10, lo - .17, b, mat, knob=1 if i < doors / 2 else -1)
    with H.at(0, lo + .025, -.04, solid=False):
        k = h - lo - .09; dd = d - .10; H.badan_lemari(w - .04, dd, 0, k, mat, shelves=[k * u for u in (.34, .67)]); q = (w - .04) / doors
        for i in range(doors):
            H.daun_lemari(-a + .02 + i * q + .004, -a + .02 + (i + 1) * q - .004, .015, k - .015, dd / 2, mat, "Clear", 1 if i < doors / 2 else -1, 2)
        H.mahkota(w - .02, dd, k, mat, .0)
        for l, y in enumerate((.02, k * .34 + .008, k * .67 + .008)) if isi else ():
            for i in range(5):
                x = (i - 2) * (w - .2) / 4.6
                with H.at(x, y, .0, i * 37, solid=False):
                    H.barang_hias((i + l * 2) % 5)
    H.block(-a, a, -b, b, h)


@part
def barang_hias(H, k=0):
    """Something for the glass cabinet: a cup, plates on edge, a vase, a jar, a teapot."""
    if k == 0:
        H.cup("Keramik", 0, 0, 0, .025, .042, .06, .003); H.bent("Keramik", [(.040, .045, 0), (.062, .042, 0), (.060, .020, 0), (.036, .015, 0)], .004, 6, step=.01); H.disc("Keramik", 0, 0, 0, .06, .005)
    elif k == 1:
        with H.at(0, .08, -.02, pitch=78, solid=False):
            H.lathe("Keramik", (0, 0, 0), [(0, 0), (0, .05), (.012, .08), (.015, .08), (.006, .05), (.004, 0)], 24); H.lathe("Blue", (0, .0065, 0), [(0, .046), (.001, .046), (.001, .030)], 24)
    elif k == 2:
        H.lathe("Teal", (0, 0, 0), [(0, 0), (0, .028), (.05, .045), (.10, .030), (.13, .016), (.16, .022), (.16, .017), (.13, .011)], 18)
    elif k == 3:
        H.lathe("Keramik", (0, 0, 0), [(0, 0), (0, .035), (.07, .042), (.085, .034), (.10, .030), (.11, .010), (.12, .010), (.125, 0)], 18)
    else:
        H.lathe("Keramik", (0, 0, 0), [(0, 0), (0, .034), (.035, .055), (.075, .040), (.080, .028), (.090, .010), (.100, .009), (.104, 0)], 20); H.bent("Keramik", [(.045, .035, 0), (.075, .05, 0), (.088, .075, 0)], .007, 7, step=.01); H.bent("Keramik", [(-.045, .06, 0), (-.078, .058, 0), (-.075, .025, 0), (-.050, .024, 0)], .005, 6, step=.01)


@part
def lemari(H, w=1.0, d=.52, h=1.95, mat="Jati", cermin=True, laci_=True, doors=2):
    """A wardrobe with a mirror in one door."""
    H.badan_lemari(w, d, .06, h - .06, mat); a, b = w / 2, d / 2; H.P(-a, a, 0, .06, -b + .02, b - .03, "x", mat); lo = .30 if laci_ else .08; q = w / doors; H.mahkota(w, d, h - .062, mat)
    for i in range(doors):
        laci_ and H.laci(-a + i * q + .012, -a + (i + 1) * q - .012, .08, .285, b, mat); H.daun_lemari(-a + i * q + .008, -a + (i + 1) * q - .008, lo, h - .08, b, mat, "cermin" if cermin and i == doors - 1 else None, 1 if i < doors / 2 else -1)
    H.block(-a, a, -b, b, h)


@part
def laci_plastik(H, w=.42, d=.38, n=5, h=.20, cols=("Blue", "Green", "Yellow", "Yellow", "Red")):
    """A tower of plastic drawers in all colours."""
    for i in range(n):
        y = .03 + (n - 1 - i) * h; H.soft("Blue", (0, y + h / 2, -.005), (w, h - .004, d - .01), .012, .4); H.soft(cols[i], (0, y + h / 2, d / 2 - .005), (w - .035, h - .035, .03), .010, .4); H.box("Dark", -.07, .07, y + h * .66, y + h * .80, d / 2 + .008, d / 2 + .0112); H.box(cols[i], -.075, .075, y + h * .78, y + h * .82, d / 2, d / 2 + .024)
    H.soft("Blue", (0, .03 + n * h + .008, 0), (w + .014, .024, d + .014), .008, .4); [H.lathe("Dark", (x, 0, z), [(0, .02), (.03, .024)], 10) for x in (-w / 2 + .04, w / 2 - .04) for z in (-d / 2 + .04, d / 2 - .04)]; H.block(-w / 2, w / 2, -d / 2, d / 2, .04 + n * h)


@part
def lemari_plastik(H, w=.72, d=.46, h=1.75):
    """The modular plastic wardrobe of a boarding room: two doors above, coloured drawers below."""
    a, b = w / 2, d / 2; H.soft("Dark", (0, h / 2, 0), (w, h, d), .02, .4); lo = .62
    for s in (-1, 1):
        H.soft("LightGrey", (s * a * .49, (lo + h) / 2 - .01, b + .002), (a * .94, h - lo - .07, .03), .012, .4); H.box("Dark", s * .035 - .009, s * .035 + .009, (lo + h) / 2 - .09, (lo + h) / 2 + .09, b + .017, b + .028); H.box("Grey", s * a * .49 - a * .30, s * a * .49 + a * .30, lo + .10, h - .14, b + .0165, b + .019)
        for i, m in enumerate(("Blue", "Yellow", "LightGrey")):
            H.soft(m, (s * a * .49, .12 + i * .19, b + .002), (a * .94, .175, .03), .010, .4); H.box("Dark", s * a * .49 - .06, s * a * .49 + .06, .15 + i * .19, .165 + i * .19, b + .016, b + .026)
    H.block(-a, a, -b, b, h)


@part
def meja_rias(H, w=.95, d=.42, h=.74, mat="Jati", stool=True, bottles=True):
    """A dressing table with an arched mirror."""
    a, b = w / 2, d / 2; H.P(-a, a, h - .03, h, -b, b, "x", mat, .008); H.P(-a + .02, a - .02, h - .16, h - .03, -b + .01, -b + .03, "x", mat)
    for s in (-1, 1):
        [H.box(mat, *q, .42) for q in ((s * (a - .13) - .12, s * (a - .13) + .12, .10, h - .03, -b + .01, b - .012),)]; H.laci(s * (a - .13) - .115, s * (a - .13) + .115, h - .17, h - .035, b - .012, mat); H.laci(s * (a - .13) - .115, s * (a - .13) + .115, h - .32, h - .18, b - .012, mat); H.daun_lemari(s * (a - .13) - .115, s * (a - .13) + .115, .11, h - .33, b - .012, mat, knob=-s)
        H.P(s * (a - .13) - .12, s * (a - .13) + .12, 0, .10, -b + .03, b - .03, "x", mat)
    H.laci(-a + .26, a - .26, h - .15, h - .035, b - .03, mat); mw, mh = .52, .80; t = np.linspace(0, np.pi, 25); arch = lambda e: Polygon([(-mw / 2 - e, -e), (mw / 2 + e, -e)] + [((mw / 2 + e) * np.cos(u), mh - mw / 2 + (mw / 2 + e) * np.sin(u)) for u in t]); y = h + .07
    H.solid(mat, arch(.045).difference(arch(0)), (0, y, -b + .03), R, UP, .035, back=True); H.solid(mat, arch(.03), (0, y, -b + .03), R, UP, .010, back=True); H.sheet("Cermin", arch(0), (0, y, -b + .044), R, UP, .9); [H.P(s * .31 - .02, s * .31 + .02, h, h + .40, -b + .03, -b + .06, "y", mat) for s in (-1, 1)]
    if bottles:
        for x, z, m, r, k in ((-.36, .02, "Pink", .018, .10), (-.30, -.05, "Tea", .022, .08), (-.24, .05, "Purple", .015, .07), (.30, .0, "Sky", .020, .12), (.36, -.06, "Pink", .024, .07), (.38, .06, "Cream", .016, .10)):
            H.lathe(m, (x, h, z), [(0, 0), (0, r), (k * .7, r), (k * .8, r * .4), (k * .82, r * .5), (k, r * .5), (k, 0)], 16)

        with H.at(.02, h + .004, .08, 20, solid=False):
            H.sisir(.17)
    H.block(-a, a, -b, b, h)
    if stool:
        with H.at(0, 0, b + .16):
            H.bangku_rias(mat)


LOOK["Cermin"] = lambda M, n: M(n, image=cermin_gambar(), rough=.06)


@part
def bangku_rias(H, mat="Jati", kain="Jok"):
    [H.P(sx * .16 - .018, sx * .16 + .018, 0, .38, sz * .12 - .018, sz * .12 + .018, "y", mat) for sx in (-1, 1) for sz in (-1, 1)]; H.P(-.19, .19, .34, .40, -.15, .15, "x", mat); H.empuk(kain, (0, .42, 0), (.38, .08, .30), .3); H.block(-.19, .19, -.15, .15, .45); H.info["seats"].append([0., .455, 0., np.pi])


@part
def ranjang(H, w=1.6, l=2.0, mat="Jati", kain="Sprei", kepala="jari", guling=True, bantal=2, selimut="Selimut", lipat=.55):
    """A bed along z, its head at -z. kepala: "jari" slats under a bow, "papan" boards, "empuk" upholstered."""
    a, b = w / 2, l / 2; y = .30; hk = {"jari": .98, "papan": .82, "empuk": 1.08}[kepala]
    for s in (-1, 1):
        H.P(s * (a + .02) - .03, s * (a + .02) + .03, 0, hk - .10, -b - .06, -b, "y", mat); H.P(s * (a + .02) - .03, s * (a + .02) + .03, 0, .46 if kepala == "jari" else .36, b, b + .06, "y", mat); H.P(s * (a + .02) - .016, s * (a + .02) + .016, .16, .34, -b, b, "z", mat)
    H.P(-a, a, .16, .42 if kepala == "jari" else .34, b + .012, b + .045, "x", mat); H.box(mat, -a, a, .24, .27, -b, b, .42)
    if kepala == "jari":
        H.solid(mat, lengkung(w + .10, .10, .14, .06), (0, hk - .24, -b - .050), R, UP, .04, back=True); H.P(-a, a, .34, .44, -b - .045, -b - .012, "x", mat); [H.P(x - .02, x + .02, .42, hk - .14 + .05 * (1 - (x / a) ** 2), -b - .038, -b - .018, "y", mat) for x in np.linspace(-a + .10, a - .10, 9)]
    elif kepala == "papan":
        H.P(-a - .05, a + .05, .30, hk, -b - .05, -b - .012, "x", mat, .010); H.P(-a - .07, a + .07, hk, hk + .03, -b - .065, -b + .005, "x", mat, .008)
    else:
        for i in range(4):
            for j in range(3):
                H.empuk("KainAbu", (-a + w * (i + .5) / 4, .42 + j * .22, -b - .02), (w / 4, .22, .10), .22)
        H.P(-a - .05, a + .05, .10, hk - .02, -b - .08, -b - .045, "x", mat)
    H.soft("Kasur", (0, y + .09, 0), (w - .01, .20, l - .01), .05, .6); top = y + .19; H.soft(kain, (0, y + .10, .0), (w + .004, .205, l + .004), .055, .5); z0 = b - l * lipat
    if selimut:
        H.soft(selimut, (0, y + .115, (z0 + b) / 2 + .01), (w + .05, .215, b - z0 + .04), .05, .4); H.soft("Kasur", (0, top + .035, z0 + .06), (w + .055, .02, .22), .009, .4)
    pw = min(.62, (w - .10) / bantal)
    for i in range(bantal):
        x = (i - (bantal - 1) / 2) * (pw + .05)
        with H.at(x, top + .065, -b + .26, pitch=14, solid=False):
            H.empuk("Bantal", (0, 0, 0), (pw, .15, .40), .5)
    if guling:
        with H.at(.02, top + .11, -b + .62, 90 if w < 1 else 8, solid=False):
            H.turned(kain if w > 1.2 else "Kembang", (-.42, 0, 0), R, [(0, 0), (.004, .04), (.03, .085), (.10, .10), (.74, .10), (.81, .085), (.836, .04), (.84, 0)], 24)
    H.block(-a - .05, a + .05, -b - .08, b + .06, .52); H.info["seats"].append([a - .05, .52, .1, np.pi / 2])


@part
def nakas(H, w=.44, d=.36, h=.50, mat="Jati"):
    a, b = w / 2, d / 2; H.box(mat, -a + .01, a - .01, .08, h - .02, -b + .01, b - .012, .42); H.P(-a, a, h - .025, h, -b, b, "x", mat, .006); H.laci(-a + .02, a - .02, h - .19, h - .03, b - .012, mat); H.daun_lemari(-a + .02, a - .02, .09, h - .20, b - .012, mat); [H.P(sx * (a - .03) - .018, sx * (a - .03) + .018, 0, .09, sz * (b - .03) - .018, sz * (b - .03) + .018, "y", mat) for sx in (-1, 1) for sz in (-1, 1)]; H.block(-a, a, -b, b, h)


@part
def lampu_meja(H, h=.46, mat="Brass"):
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, .065), (.012, .065), (.022, .02), (.06, .012), (.11, .030), (.16, .034), (.21, .012), (h - .16, .008)], 20); H.lathe("LampuKap", (0, h - .18, 0), [(0, .11), (.17, .07), (.17, .067), (0, .107)], 26)


@part
def lampu_lantai(H, h=1.55):
    H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .14), (.018, .14), (.026, .02), (h - .2, .012)], 22); H.lathe("LampuKap", (0, h - .26, 0), [(0, .19), (.26, .14), (.26, .137), (0, .187)], 28)


LOOK["LampuKap"] = lambda M, n: M(n, lin((244, 226, 184)), .8, glow=(.34, .24, .10), double=True)


@part
def lemari_makan(H, w=.86, d=.42, h=1.62, mat="Jati"):
    """The food cupboard with wire doors, so that air gets in and flies do not."""
    a, b = w / 2, d / 2; H.badan_lemari(w, d, .14, h - .06, mat, shelves=(.66, .95, 1.24)); H.mahkota(w, d, h - .062, mat); [H.kaki_bubut(sx * (a - .04), sz * (b - .04), .15, .034, mat) for sx in (-1, 1) for sz in (-1, 1)]; [H.lathe("Dark", (sx * (a - .04), 0, sz * (b - .04)), [(0, .05), (.018, .055), (.018, .048)], 14) for sx in (-1, 1) for sz in (-1, 1)]
    for s in (-1, 1):
        x0, x1 = sorted((0, s * (a - .008))); H.daun_lemari(x0, x1, .15, .64, b, mat, knob=-s); H.daun_lemari(x0, x1, .66, h - .07, b, mat, "KawatHalus", -s, 1); H.quad("KawatHalus", *((s * (a + .001), y, z) for y, z in (((.72, s * (b - .06)), (.72, -s * (b - .06)), (h - .14, -s * (b - .06)), (h - .14, s * (b - .06))))), .08)
    for y, k in ((.668, 1), (.958, 0), (1.248, 3)):
        for i in range(3):
            with H.at((i - 1) * .24, y, 0, solid=False):
                H.barang_hias((k + i * 2) % 5) if i != 1 else H.piring("White", 5)
    H.block(-a, a, -b, b, h)


def kawat_(n=256, k=16):
    y, x = np.mgrid[:n, :n] * k / n; w = np.minimum(np.abs(x % 1 - .5), np.abs(y % 1 - .5)) < .14; return Image.fromarray(np.dstack([np.full((n, n, 3), 176, np.uint8), np.where(w, 235, 46).astype(np.uint8)]))


LOOK["KawatHalus"] = lambda M, n: M(n, lin((186, 188, 184)), .5, .2, alpha=.45, double=True)


@part
def rak_kompor(H, w=.80, d=.46, h=.72, gas=True, panci=True):
    """The steel stand with the two-burner stove, the green gas bottle under it."""
    a, b = w / 2, d / 2; [H.box("LightGrey", sx * (a - .02) - .014, sx * (a - .02) + .014, 0, h, sz * (b - .02) - .014, sz * (b - .02) + .014) for sx in (-1, 1) for sz in (-1, 1)]; H.box("LightGrey", -a, a, h - .025, h, -b, b); H.box("LightGrey", -a + .01, a - .01, .15, .17, -b + .01, b - .01)
    with H.at(0, h, 0, solid=False):
        H.kompor(2, .70, "Dark")
    if gas:
        with H.at(.17, .17, 0, solid=False):
            H.tabung([(.10, .16, -.12), (.26, .20, -.24), (.24, .45, -.26), (.10, .60, -.20)], .36)
    if panci:
        with H.at(-.17, .17, 0, solid=False):
            H.dandang(.12, .15, 1)
    H.block(-a, a, -b, b, h)


@part
def bufet(H, w=1.35, d=.42, h=.55, mat="Kayu2", gaya="modern"):
    """A television console. gaya: "modern" splayed legs, "jati" plinth and drawer, "ukir" the carved one with glass doors, "gantung" hung on a wall."""
    a, b = w / 2, d / 2
    if gaya == "ukir":
        H.badan_lemari(w, d, .14, h - .03, mat, shelves=(.42,)); H.P(-a - .03, a + .03, h - .03, h, -b, b + .03, "x", mat, .008); [H.kaki_bubut(sx * (a - .05), sz * (b - .05), .15, .038, mat) for sx in (-1, 1) for sz in (-1, 1)]; q = w / 4; H.solid(mat, lengkung(w - .1, .045, .0, .025), (0, .100, b - .02), R, UP, .02, back=True)
        for i in range(4):
            H.daun_lemari(-a + i * q + .006, -a + (i + 1) * q - .006, .15 if i in (0, 3) else .33, h - .11, b, mat, "Clear" if i in (1, 2) else None, 1 if i < 2 else -1)
        H.laci(-q + .006, q - .006, .155, .32, b, mat, k=2); H.P(-a, a, h - .105, h - .03, b - .01, b + .012, "x", mat); [H.ukiran(x, h - .068, b + .016, .22, .05, mat) for x in (-q * 1.4, 0, q * 1.4)]
        for i in (-1, 1):
            with H.at(i * q * .5, .43, 0, solid=False):
                H.barang_hias(2 if i < 0 else 4)
    else:
        y0 = .15 if gaya == "modern" else .0 if gaya == "gantung" else .06; H.badan_lemari(w, d, y0, h, mat); q = w * .30
        for s in (-1, 1):
            x0, x1 = sorted((s * (a - .012), s * (a - q))); H.daun_lemari(x0, x1, y0 + .015, h - .02, b - .002, mat, knob=-s) if gaya != "gantung" else H.P(x0, x1, y0 + .01, h - .01, b - .01, b + .008, "x", "Panel2"); H.box(mat, s * (a - q) - .009, s * (a - q) + .009, y0 + .02, h - .02, -b + .012, b - .01, .42)
            if gaya == "modern":
                [H.beam(mat, (s * (a - .14), y0, e * (b - .08)), (s * (a - .07), 0, e * (b - .03)), .034, .034) for e in (-1, 1)]
        gaya == "jati" and (H.P(-a, a, 0, .06, -b + .02, b - .02, "x", mat), H.P(-a - .015, a + .015, h, h + .02, -b, b + .012, "x", mat, .006)); m = (y0 + h) / 2; H.box(mat, -a + q, a - q, m - .009, m + .009, -b + .012, b - .02, .42)
        gaya == "jati" and H.laci(-a + q + .01, a - q - .01, y0 + .02, m - .01, b - .01, mat)
    H.block(-a, a, -b, b, h)


@part
def sandal(H, mat="Blue", sol="White", l=.25, pair=True):
    """Rubber flip-flops."""
    u = np.array([(0, .045), (.02, .10), (.32, .10), (.55, .115), (.82, .15), (.95, .11), (1, .03), (1, -.03), (.94, -.10), (.80, -.135), (.55, -.09), (.32, -.085), (.03, -.085), (0, -.04)]) * [l, l * 1.28] - [l / 2, 0]
    for s in (-1, 1) if pair else (1,):
        with H.at(s * .055 if pair else 0, 0, 0, 0, solid=False):
            g = smooth(u, n=4)[:, ::-1] * [s, 1]; g = g if s > 0 else g[::-1]; H.solid(mat, Polygon(g).buffer(0), (0, .0, 0), R, B, .010, back=True); H.solid(sol, Polygon(g).buffer(-.003), (0, .010, 0), R, B, .006); [H.bent(mat, [(-s * .004, .016, -l * .28), (e * .022, .040, -l * .14), (e * .036, .036, .0), (e * .034, .012, l * .10)], .0045, 6, step=.015) for e in (-1, 1)]


@part
def sepatu(H, mat="Dark", sol="Black", l=.27, pair=True, tali=False):
    """A pair of shoes pointing to +z."""
    for s in (-1, 1) if pair else (1,):
        with H.at(s * .055 if pair else 0, 0, 0, solid=False):
            o = np.array([(0, .032), (.10, .036), (.35, .032), (.62, .044), (.82, .040), (.95, .022), (1, 0), (.95, -.022), (.82, -.040), (.62, -.044), (.35, -.032), (.10, -.036), (0, -.032)]); g = smooth(np.stack([o[:, 1], o[:, 0] * l - l / 2], 1), n=3); H.solid(sol, Polygon(np.stack([g[:, 0], -g[:, 1]], 1)).buffer(.003), (0, 0, 0), R, B, .018, back=True); rows = []
            for y, k, cut in ((.016, 1, 1.), (.032, 1.02, .985), (.050, .92, .93), (.062, .74, .74), (.076, .64, .54), (.088, .60, .42)):
                z = np.minimum((g[:, 1] + l / 2), l * cut) - l / 2; rows.append(np.stack([g[:, 0] * k, np.full(len(g), y) , z], 1))
            rows = [np.vstack([q, q[:1]]) for q in rows]; p, t, n = skin(np.array(rows))[:3]
            if (n[:, 0] * p[:, 0]).sum() < 0:
                t, n = t[:, ::-1], -n
            H.put(mat, turn_in(p, t, n, p[:, [0, 2]] * 3)); q = rows[-1]; H.put("Black", turn_in(np.vstack([q[:-1].mean(0)[None] - [0, .012, 0], q[:-1]]), [(0, i + 1, (i + 1) % (len(q) - 1) + 1) for i in range(len(q) - 1)] + [(0, (i + 1) % (len(q) - 1) + 1, i + 1) for i in range(len(q) - 1)], np.tile(UP, (len(q), 1)), np.zeros((len(q), 2))))
            if tali:
                [H.bent("White", [(-.022, .078 - i * .009, .002 + i * .02), (0, .084 - i * .008, .004 + i * .02), (.022, .078 - i * .009, .002 + i * .02)], .0022, 5, step=.01) for i in range(3)]


@part
def rak_sepatu(H, w=.72, d=.28, n=5, h=1.05, mat="Jati", isi=True):
    a, b = w / 2, d / 2; [H.P(sx * (a - .015) - .015, sx * (a - .015) + .015, 0, h, sz * (b - .02) - .015, sz * (b - .02) + .015, "y", mat) for sx in (-1, 1) for sz in (-1, 1)]; k = [("Navy", "White"), ("Pink", "Pink"), None, ("Dark", "Black"), ("Teal", "White"), None, ("Red", "White"), ("Brown", "Dark")]
    for i in range(n):
        y = .10 + i * (h - .16) / (n - 1)
        with H.at(0, y, 0, pitch=10, solid=False):
            [H.P(-a, a, -.012, 0, z - .015, z + .015, "x", mat, .002) for z in np.linspace(-b + .03, b - .03, 5)]
            for j in range(4 if isi else 0):
                c = k[(i * 3 + j) % 8]
                with H.at((j - 1.5) * .16, .002, 0, 180 * (j % 3 == 1), solid=False, s=.92):
                    H.sandal(("Blue", "Red", "Green", "Yellow")[(i + j) % 4]) if c is None else H.sepatu(*c, tali=j % 2 == 0)
    H.block(-a, a, -b, b, h)


@part
def kursi_goyang(H, mat="Jati"):
    """A rocking chair with a spindle back."""
    for s in (-1, 1):
        t = np.linspace(-.62, .56, 15); H.bent(mat, np.stack([0 * t + s * .24, 1.15 - np.sqrt(1.15 ** 2 - t ** 2) + .018, t], 1), .019, 8, step=.05); H.beam(mat, (s * .24, .03, .20), (s * .235, .62, .22), .032, .032); H.beam(mat, (s * .24, .04, -.20), (s * .22, .42, -.19), .032, .032); H.beam(mat, (s * .22, .40, -.19), (s * .20, 1.08, -.42), .032, .030); H.bent(mat, [(s * .215, .70, -.28), (s * .245, .665, -.08), (s * .25, .645, .14), (s * .255, .62, .28)], .021, 9, step=.03); [H.rod(mat, (s * .23, .41, z), (s * .245, .65, z + .01), .009, 7) for z in (-.08, .04, .13)]
    H.P(-.26, .26, .39, .425, -.22, .26, "z", mat, .012); H.rod(mat, (-.24, .22, .20), (.24, .22, .20), .011, 8); H.rod(mat, (-.24, .18, -.20), (.24, .18, -.20), .011, 8)
    with H.at(0, .40, -.19, pitch=-18.7, solid=False):
        H.solid(mat, lengkung(.48, .10, .05), (0, .60, -.016), R, UP, .03, back=True); [H.rod(mat, (x * .82, .02, 0), (x, .62, 0), .008, 7) for x in np.linspace(-.16, .16, 6)]
    H.block(-.27, .27, -.45, .30, .5); H.info["seats"].append([0., .43, 0.02, 0.])


@part
def sofa_modern(H, w=2.1, d=.86, mat="KainAbu", sudut=0, bantal=("KainOranye", "KainTua")):
    """A low cloth sofa; sudut: a chaise at its right (1) or left (-1)."""
    n = 3 if w > 1.7 else 2; s = (w - .36) / n; H.soft(mat, (0, .20, 0), (w, .24, d), .04, .5); H.soft(mat, (0, .50, -d / 2 + .11), (w, .56, .22), .06, .5); [H.soft(mat, (e * (w / 2 - .09), .36, .0), (.18, .48, d), .06, .5) for e in (-1, 1)]; [H.box("Teak", sx * (w / 2 - .10) - .02, sx * (w / 2 - .10) + .02, 0, .085, sz * (d / 2 - .08) - .02, sz * (d / 2 - .08) + .02) for sx in (-1, 1) for sz in (-1, 1)]
    for i in range(n):
        x = -w / 2 + .18 + s * (i + .5); H.empuk(mat, (x, .385, .06), (s - .01, .16, d - .28), .2, .5); H.info["seats"].append([x, .46, .06, 0.])
        with H.at(x, .46, -d / 2 + .27, pitch=-12, solid=False):
            H.empuk(mat, (0, .19, 0), (s - .02, .40, .16), .3, .5)
    if sudut:
        x = sudut * (w / 2 - .18 - s / 2); H.soft(mat, (x, .20, d / 2 + .34), (s + .30, .24, .74), .04, .5); H.empuk(mat, (x, .385, d / 2 + .28), (s + .26, .16, .84), .2, .5); H.block(x - s / 2 - .15, x + s / 2 + .15, d / 2, d / 2 + .7, .46)
    for i, m in enumerate(bantal):
        with H.at((-1) ** i * (w / 2 - .42), .47, -d / 2 + .38, (-1) ** i * 10, pitch=-18, solid=False):
            H.empuk(m, (0, .19, 0), (.40, .40, .13), .6, .4)
    H.block(-w / 2, w / 2, -d / 2, d / 2, .62)


@part
def jam(H, r=.15, mat="Dark"):
    """A wall clock; its middle at the origin, its back at z = 0."""
    H.turned(mat, (0, 0, 0), F, [(0, 0), (0, r), (.030, r), (.038, r * .96), (.034, r * .88), (.026, r * .88)], 40); H.dial_bulat("jam dinding", jam_, r * .885, .027)


@part
def dial_bulat(H, key, im, r, z, seg=36):
    """A round picture facing +z."""
    if key not in H.shots:
        H.shots[key] = f"Gambar {key}"; H.M(H.shots[key], image=im() if callable(im) else im, rough=.35); H.quiet.append(H.shots[key])
    t = np.linspace(0, 2 * np.pi, seg + 1)[:-1]; p = np.vstack([[0, 0, z], np.stack([r * np.cos(t), r * np.sin(t), 0 * t + z], 1)]); H.put(H.shots[key], turn_in(p, [(0, i + 1, (i + 1) % seg + 1) for i in range(seg)], np.tile(F, (seg + 1, 1)), p[:, :2] / r * .497 + .5))


@part
def kalender(H, w=.30, h=.42):
    """A calendar on its nail, hanging from the origin."""
    H.pic("kalender", kalender_, (-w / 2, -h - .02, .010), R, w, h, rough=.6); H.box("Sheet", -w / 2, w / 2, -h - .02, -.02, .002, .0095); H.rod("Steel", (-w / 2, -.02, .008), (w / 2, -.02, .008), .005, 7); H.bent("Steel", [(-.03, -.02, .008), (0, .0, .006), (.03, -.02, .008)], .0016, 4, step=.02)


@part
def bingkai(H, kind=0, w=.36, h=.46, mat="Jati", y=0., key=None):
    """A picture in a frame, its middle at the origin and its back at z = 0."""
    t = .03; H.pic(key or f"lukisan {kind} {w > h}", lambda: lukisan(kind, 420 if w > h else 320, 260 if w > h else 420), (-w / 2, -h / 2, .012), R, w, h, rough=.5); [H.P(*q, 0, .024, k, mat, .004) for q, k in (((-w / 2 - t, -w / 2, -h / 2 - t, h / 2 + t), "y"), ((w / 2, w / 2 + t, -h / 2 - t, h / 2 + t), "y"), ((-w / 2, w / 2, h / 2, h / 2 + t), "x"), ((-w / 2, w / 2, -h / 2 - t, -h / 2), "x"))]


@part
def karpet_lantai(H, key, w, d, im, rumbai=False, tebal=.008):
    """A rug on the floor; rumbai: tassels at its short ends (along x)."""
    H.box("Beige", -w / 2, w / 2, 0, tebal - .001, -d / 2, d / 2, skip="t"); H.pic(key, im, (-w / 2, tebal, d / 2), R, w, d, B, rough=.95)
    if rumbai:
        for s in (-1, 1):
            for z in np.linspace(-d / 2 + .01, d / 2 - .01, int(d / .016)):
                H.rod("Rope", (s * w / 2, .004, z), (s * (w / 2 + .045), .002, z + H.r.uniform(-.006, .006)), .0022, 4)


@part
def meja_kayu(H, w, d, h, mat="Kayu2", laci_=0):
    """A plain table or desk; laci_: drawers at its right side."""
    a, b = w / 2, d / 2; H.P(-a, a, h - .028, h, -b, b, "x", mat, .006); [H.P(s * (a - .03) - .022, s * (a - .03) + .022, 0, h - .028, e * (b - .035) - .022, e * (b - .035) + .022, "y", mat) for s in (-1, 1) for e in (-1, 1)]; H.P(-a + .04, a - .04, h - .20, h - .028, -b + .03, -b + .045, "x", mat)
    if laci_:
        q = .34; H.box(mat, a - q, a - .012, h - .03 - .17 * laci_, h - .028, -b + .03, b - .03, .42); [H.laci(a - q + .005, a - .02, h - .035 - .17 * (i + 1), h - .035 - .17 * i, b - .03, mat, "Dark") for i in range(laci_)]
    H.block(-a, a, -b, b, h)
