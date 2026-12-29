"""Fish and seafood: every fish is one skin over rings along x, its head at -x, its belly on y = 0, painted from a description of its kind."""
from barang_rumah import *
from perabotan import _flat, _grain


def sisik(n=(512, 256), step=(15, 13)):
    """Overlapping scales, -1 to 1."""
    w, h = n; y, x = np.mgrid[:h, :w].astype(float); a, b = step; out = np.zeros((h, w))
    r = np.floor(x / a); v = y / b + .5 * (r % 2); d = np.hypot((x / a) % 1 - 0., (v % 1 - .5) * 1.25); return np.clip(np.abs(d - .72) < .13, 0, 1) * -1. + .5 * ((x / a) % 1)


# back, side, belly; fins; how strong the scales show; an extra painter over (u from head to tail, v from belly to back)
def _bars(us, w, c, k=.5, lo=.25):
    return lambda a, u, v: _mix(a, c, k * np.clip(sum(np.exp(-((u + .05 * np.sin(v * 5) - q) / w) ** 2) for q in us), 0, 1) * np.clip((v - lo) * 5, 0, 1))


def _mix(a, c, m):
    return a * (1 - m[..., None]) + np.array(c, float) * m[..., None]


def _spots(n, r, c, k=.8, seed=1, lo=.3):
    def f(a, u, v):
        g = np.random.default_rng(seed); m = np.zeros(u.shape)
        for _ in range(n):
            x, y, q = g.uniform(.12, .95), g.uniform(lo, 1.0), g.uniform(.6, 1.3) * r; m = np.maximum(m, np.clip(1.6 - np.hypot((u - x) * 2.2, (v - y) * 1.) / q, 0, 1))
        return _mix(a, c, k * m)
    return f


def _lines(vs, c, k=.7, w=.012, u0=.3):
    return lambda a, u, v: _mix(a, c, k * np.clip(sum(np.exp(-((v - q - .02 * np.sin(u * 9)) / w) ** 2) for q in vs), 0, 1) * np.clip((u - u0) * 8, 0, 1))


def _squiggle(a, u, v):
    return _mix(a, (28, 48, 58), .75 * (np.sin(u * 95 + 5 * np.sin(v * 22)) > .35) * np.clip((v - .66) * 9, 0, 1) * (u > .24))


KINDS = dict(
    # l: length, t: thickness of its deepest height; up, lo: outline above and below the middle line, by u
    kakap=dict(l=.38, t=.40, up=[(0, .005), (.05, .035), (.18, .082), (.34, .098), (.60, .070), (.84, .026), (1, .022)], lo=[(0, .012), (.08, .030), (.30, .052), (.60, .046), (.84, .022), (1, .022)], c=((196, 62, 62), (226, 112, 104), (244, 206, 196)), fin=(206, 74, 70), scale=.10, tail=("fork", .085, .075), dorsal=[(.26, .0), (.31, .045), (.45, .042), (.60, .030), (.72, .036), (.80, .010)], anal=[(.62, 0), (.67, .040), (.78, .008)], pec=.075, extra=None),
    cakalang=dict(l=.42, t=.62, up=[(0, .004), (.06, .028), (.22, .056), (.42, .062), (.70, .034), (.90, .009), (1, .008)], lo=[(0, .006), (.10, .036), (.34, .058), (.60, .046), (.88, .009), (1, .008)], c=((38, 58, 92), (110, 134, 156), (226, 230, 230)), fin=(56, 74, 102), scale=0, tail=("moon", .100, .055), dorsal=[(.34, 0), (.36, .050), (.42, .020), (.52, .008), (.56, 0)], dorsal2=[(.62, 0), (.66, .036), (.70, .0)], anal=[(.66, 0), (.70, .034), (.74, 0)], pec=.050, finlets=True, extra=_lines((.18, .25, .32, .39), (70, 88, 110), .7, .010, .34)),
    bandeng=dict(l=.40, t=.50, up=[(0, .006), (.06, .026), (.25, .052), (.48, .056), (.75, .030), (.92, .012), (1, .011)], lo=[(0, .008), (.10, .030), (.35, .048), (.65, .038), (.92, .012), (1, .011)], c=((96, 124, 136), (190, 202, 206), (238, 240, 236)), fin=(150, 164, 160), scale=.07, tail=("fork", .105, .085), dorsal=[(.46, 0), (.49, .046), (.55, .022), (.60, .004)], anal=[(.80, 0), (.82, .020), (.87, 0)], pec=.050, extra=None),
    kerapu=dict(l=.38, t=.52, up=[(0, .012), (.08, .040), (.24, .068), (.45, .074), (.70, .054), (.88, .030), (1, .028)], lo=[(0, .020), (.12, .044), (.35, .058), (.65, .048), (.88, .028), (1, .027)], c=((94, 78, 52), (142, 122, 84), (196, 178, 140)), fin=(106, 90, 58), scale=.05, tail=("round", .070, .050), dorsal=[(.28, 0), (.32, .034), (.50, .030), (.64, .042), (.78, .040), (.84, .006)], anal=[(.66, 0), (.72, .036), (.80, .026), (.83, 0)], pec=.062, extra=_spots(38, .10, (70, 56, 36), .75, 3, .15)),
    kembung=dict(l=.30, t=.50, up=[(0, .004), (.08, .022), (.28, .040), (.48, .040), (.75, .020), (.92, .006), (1, .006)], lo=[(0, .006), (.10, .026), (.34, .040), (.62, .032), (.92, .006), (1, .006)], c=((46, 104, 106), (164, 188, 172), (238, 236, 218)), fin=(172, 172, 96), scale=0, tail=("fork", .066, .052), dorsal=[(.32, 0), (.35, .030), (.44, .006), (.46, 0)], dorsal2=[(.58, 0), (.61, .018), (.70, .003)], anal=[(.60, 0), (.63, .016), (.72, .002)], pec=.030, finlets=True, extra=_squiggle),
    bawal=dict(l=.27, t=.24, up=[(0, .004), (.08, .040), (.28, .084), (.50, .088), (.74, .048), (.92, .012), (1, .011)], lo=[(0, .008), (.10, .046), (.30, .084), (.52, .084), (.76, .044), (.92, .012), (1, .011)], c=((130, 142, 156), (190, 198, 206), (222, 226, 228)), fin=(150, 160, 172), scale=0, tail=("fork", .085, .062), dorsal=[(.44, 0), (.50, .062), (.58, .030), (.82, .010), (.86, 0)], anal=[(.44, 0), (.52, .075), (.60, .032), (.82, .010), (.86, 0)], pec=.070, extra=None),
    lele=dict(l=.38, t=.92, up=[(0, .010), (.05, .020), (.16, .034), (.32, .040), (.60, .034), (.88, .020), (1, .013)], lo=[(0, .010), (.06, .018), (.18, .030), (.36, .036), (.62, .028), (.88, .018), (1, .013)], c=((58, 56, 52), (96, 92, 82), (186, 180, 164)), fin=(66, 62, 58), scale=0, tail=("round", .042, .034), dorsal=[(.30, 0), (.34, .022), (.80, .022), (.94, .012), (.96, 0)], anal=[(.50, 0), (.54, .018), (.88, .016), (.94, 0)], pec=.045, barbels=True, flat=.62, extra=_spots(24, .035, (170, 166, 150), .3, 5)),
    nila=dict(l=.30, t=.40, up=[(0, .006), (.06, .034), (.24, .072), (.46, .076), (.72, .044), (.88, .024), (1, .023)], lo=[(0, .012), (.10, .034), (.32, .054), (.62, .044), (.88, .022), (1, .022)], c=((82, 92, 94), (132, 144, 140), (200, 204, 190)), fin=(120, 96, 92), scale=.13, tail=("round", .060, .048), dorsal=[(.24, 0), (.28, .026), (.55, .034), (.74, .048), (.84, .030), (.86, 0)], anal=[(.62, 0), (.68, .034), (.80, .024), (.84, 0)], pec=.062, extra=_bars((.32, .43, .54, .65, .76, .87), .026, (58, 66, 68), .6)),
    gurame=dict(l=.32, t=.32, up=[(0, .006), (.05, .036), (.24, .080), (.48, .088), (.74, .054), (.90, .024), (1, .022)], lo=[(0, .012), (.10, .042), (.34, .068), (.62, .056), (.90, .024), (1, .022)], c=((104, 80, 56), (160, 130, 92), (214, 190, 146)), fin=(126, 98, 64), scale=.15, tail=("round", .058, .052), dorsal=[(.34, 0), (.40, .022), (.62, .036), (.80, .046), (.90, .016), (.91, 0)], anal=[(.36, 0), (.42, .018), (.65, .030), (.82, .044), (.92, .016), (.93, 0)], pec=.060, streamer=True, extra=_bars((.36, .50, .64, .78), .020, (92, 72, 50), .35)),
    mas=dict(l=.34, t=.48, up=[(0, .008), (.06, .030), (.24, .064), (.44, .070), (.72, .040), (.90, .021), (1, .020)], lo=[(0, .012), (.10, .032), (.34, .052), (.64, .042), (.90, .020), (1, .019)], c=((206, 112, 36), (234, 156, 62), (248, 214, 150)), fin=(222, 126, 48), scale=.17, tail=("fork", .080, .060), dorsal=[(.36, 0), (.40, .038), (.60, .026), (.74, .012), (.76, 0)], anal=[(.74, 0), (.78, .032), (.84, 0)], pec=.050, extra=None, barbels=.3),
    gabus=dict(l=.42, t=.80, up=[(0, .010), (.06, .022), (.20, .036), (.42, .042), (.72, .034), (.90, .021), (1, .019)], lo=[(0, .012), (.08, .022), (.24, .034), (.48, .038), (.76, .030), (.90, .020), (1, .018)], c=((66, 58, 44), (122, 106, 76), (206, 194, 164)), fin=(78, 68, 50), scale=.08, tail=("round", .050, .036), dorsal=[(.28, 0), (.32, .024), (.70, .026), (.92, .016), (.94, 0)], anal=[(.50, 0), (.54, .020), (.88, .016), (.92, 0)], pec=.045, extra=_bars((.28, .38, .48, .58, .68, .78, .88), .020, (44, 38, 28), .7, .10)),
    kuwe=dict(l=.36, t=.34, up=[(0, .006), (.05, .038), (.20, .078), (.42, .080), (.72, .036), (.90, .010), (1, .009)], lo=[(0, .012), (.10, .036), (.34, .060), (.60, .048), (.90, .010), (1, .009)], c=((64, 122, 140), (138, 178, 176), (214, 218, 196)), fin=(52, 108, 158), scale=.03, tail=("fork", .100, .072), dorsal=[(.44, 0), (.48, .046), (.56, .018), (.84, .006), (.86, 0)], anal=[(.50, 0), (.54, .044), (.62, .016), (.86, .004), (.88, 0)], pec=.080, extra=_spots(90, .014, (36, 70, 110), .8, 7, .35)),
    barakuda=dict(l=.52, t=.80, up=[(0, .003), (.10, .014), (.26, .026), (.50, .030), (.78, .020), (.94, .011), (1, .010)], lo=[(0, .009), (.10, .016), (.28, .026), (.52, .029), (.78, .020), (.94, .011), (1, .010)], c=((72, 104, 122), (166, 186, 192), (236, 238, 234)), fin=(84, 108, 118), scale=.05, tail=("fork", .085, .060), dorsal=[(.40, 0), (.42, .026), (.48, .004)], dorsal2=[(.70, 0), (.73, .030), (.79, .004)], anal=[(.71, 0), (.74, .028), (.80, .003)], pec=.036, extra=_bars(tuple(np.arange(.26, .95, .062)), .011, (44, 74, 94), .65, .45)))


def kulit_ikan(k, n=(512, 256)):
    s = KINDS[k]; w, h = n; v, u = np.mgrid[:h, :w] / [[[h - 1]], [[w - 1]]]; v = 1 - v; b, m, l = (np.array(q, float) for q in s["c"]); t = np.clip(v * 1.0, 0, 1)[..., None]
    a = np.where(t > .55, m + (b - m) * np.clip((t - .55) / .33, 0, 1), l + (m - l) * np.clip((t - .10) / .45, 0, 1))
    if s["extra"]:
        a = s["extra"](a, u, v)
    a = a * (1 + s["scale"] * sisik(n) * np.clip((u - .22) * 14, 0, 1) * np.clip((.985 - u) * 30, 0, 1))[..., None]
    gill = np.exp(-(((u - .215 + .16 * (v - .45) ** 2)) / .0055) ** 2) * (v > .16) * (v < .82); a = a * (1 - .42 * gill[..., None]) + 0; a = a * (1 + .05 * np.clip((.2 - u) * 5, 0, 1) * np.sin(v * 9))[..., None]
    a = a * (1 - .20 * np.exp(-((v - .60 + .05 * (u - .5)) / .010) ** 2) * (u > .24))[..., None]; g = np.random.default_rng(4); a = a * (1 + .5 * noise(512, (22, .05), (2, .04), seed=6)[:h, :w])[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def sirip_(rgb, n=128):
    y, x = np.mgrid[:n, :n] / n; return image(rgb, .16 * np.sin(x * 2 * np.pi * 11) - .10 * y + .10)


def curve_(q, u):
    from scipy.interpolate import PchipInterpolator
    q = np.array(q, float); return PchipInterpolator(q[:, 0], q[:, 1])(u)


@part
def ikan(H, k="kakap", s=1., bend=0.):
    """A fish standing on its belly. bend: how far it curls sideways."""
    d = KINDS[k]; L_ = d["l"] * s; skin_, fin = f"Kulit {k}", f"Sirip {k}"
    if skin_ not in H.B.mats:
        H.M(skin_, image=kulit_ikan(k), rough=.32, coat=.45, metal=.08); H.M(fin, image=sirip_(d["fin"]), rough=.45, coat=.2, double=True); H.quiet.append(fin)
    u = np.r_[0, .012, .035, np.linspace(.07, 1, 30)]; up, lo = curve_(d["up"], u) * s, curve_(d["lo"], u) * s; deep = lo.max(); x = (u - .5) * L_; off = lambda q: bend * L_ * ((np.asarray(q) / L_) ** 2 - .08); a = np.linspace(0, 2 * np.pi, 33); flat = d.get("flat", 0); rows, uv = [], []
    wid = (up + lo) / 2 * d["t"] * (1 + flat * np.clip(1 - u / .32, 0, 1)); wid[0] *= .5
    for i in range(len(u)):
        c, e = np.cos(a), np.sin(a); y = np.where(e > 0, up[i] * e, lo[i] * e) + deep; z = wid[i] * np.sign(c) * np.abs(c) ** .92; rows.append(np.stack([0 * a + x[i], y, z + off(x[i])], 1)); uv.append(np.stack([0 * a + u[i], .5 + .5 * np.sign(e) * np.abs(e) ** .85], 1))
    g = np.array(rows); p, t, n = skin(g)[:3]
    if ((p - np.repeat(g.mean(1), 33, 0)) * n).sum() < 0:
        t, n = t[:, ::-1], -n
    H.put(skin_, turn_in(p, t, n, np.array(uv).reshape(-1, 2)))
    top, bot = lambda q: float(curve_(d["up"], q)) * s + deep, lambda q: deep - float(curve_(d["lo"], q)) * s

    def web(pts, base, out, z=0.):
        """A fin: a sheet from the line `base` to the line `out`, with rays."""
        base, out = np.array(base, float), np.array(out, float); n_ = len(base); g = np.stack([base * (1 - q) + out * q for q in (0, .5, 1)]); g[:, :, 2] += off(g[:, :, 0]); p, t, m = skin(g)[:3]; H.put(fin, turn_in(p, t, m, np.stack([np.tile(np.linspace(0, 1, n_) * pts, 3), np.repeat([0, .5, 1], n_)], 1)))

    for key, sign in (("dorsal", 1), ("dorsal2", 1), ("anal", -1)):
        if key in d:
            q = np.array(d[key]); us = np.linspace(q[0, 0], q[-1, 0], 14); hs = np.interp(us, q[:, 0], q[:, 1]) * s; X = (us - .5) * L_; f0 = [(top if sign > 0 else bot)(v) - sign * .004 * s for v in us]; web(1 + 2 * (us[-1] - us[0]), np.stack([X, f0, 0 * X], 1), np.stack([X + hs * .55, np.array(f0) + sign * (hs + .004 * s), 0 * X], 1))
    if d.get("finlets"):
        for v in np.arange(.75, .95, .04):
            for f_, e in ((top, 1), (bot, -1)):
                y = f_(v); X = (v - .5) * L_; web(.2, [(X, y - e * .002, 0), (X + .014 * s, y - e * .002, 0)], [(X + .010 * s, y + e * .009 * s, 0), (X + .018 * s, y + e * .003 * s, 0)])
    kind, hgt, ln = d["tail"]; hgt, ln = hgt * s, ln * s; v = np.linspace(-1, 1, 21); y0 = deep + (up[-1] if 1 else 0) * .9 * v; X0 = L_ / 2 - .006 * s
    X1 = {"fork": X0 + ln * (.36 + .64 * np.abs(v) ** 1.3), "moon": X0 + ln * (.20 + .80 * np.abs(v) ** 2.2), "round": X0 + ln * (1 - .22 * v ** 2)}[kind]; Y1 = deep + hgt * v * (1 if kind != "round" else .52); web(1.4, np.stack([0 * v + X0, y0, 0 * v], 1), np.stack([X1, Y1, 0 * v], 1))
    pl = d["pec"] * s
    for e in (-1, 1):                                                 # fins at its sides, eyes, whiskers
        zz = float(np.interp(.25, u, wid)); y = deep - .10 * lo.max(); X = (.245 - .5) * L_; w = np.linspace(-1, 1, 9); web(.7, np.stack([0 * w + X, y + .010 * s * w, 0 * w + e * zz * .97], 1), np.stack([X + pl * (1 - .25 * w ** 2), y - .012 * s + pl * .30 * w, 0 * w + e * (zz + pl * .30)], 1))
        X = (.34 - .5) * L_; y = bot(.34); web(.5, np.stack([X + .010 * s * w, 0 * w + y + .004 * s, 0 * w + e * .010 * s], 1), np.stack([X + pl * .5 + .018 * s * w, 0 * w + max(y - pl * .30, .001 - deep * 0), 0 * w + e * (.012 * s + pl * .10)], 1))
        ue = .105 if not flat else .07; r = (.0095 if k not in ("lele", "gabus") else .0052) * s; ye = deep + float(np.interp(ue, u, up)) * .42; ze = float(np.interp(ue, u, wid)) * .88; X = (ue - .5) * L_; b = (X, ye, e * ze + off(X)); H.turned("Mata1", b, (-.25, .1, e), [(-r * .3, r * 1.0), (r * .10, r * .95), (r * .28, r * .55), (r * .32, 0)], 16); H.turned("Mata2", b, (-.25, .1, e), [(r * .18, r * .60), (r * .36, r * .45), (r * .42, 0)], 14)
        if d.get("barbels"):
            q = 1 if d["barbels"] is True else d["barbels"]
            for j, (dy, l) in enumerate(((.004, .11), (-.004, .09), (-.010, .07), (.010, .06))[:4 if q == 1 else 2]):
                X = -.49 * L_; y = deep + dy * s; H.bent("Mata2" if q == 1 else skin_, [(X, y, e * wid[2] * .8), (X - l * .4 * s * q, y - .012 * s, e * (wid[2] + l * .45 * s * q)), (X - l * .3 * s * q, y - .024 * s * (1 + .3 * j), e * (wid[2] + l * .95 * s * q))], .0013 * s, 5, step=.012)
        if d.get("streamer"):
            X = (.34 - .5) * L_; H.bent(fin, [(X, bot(.34) + .004, e * .012), (X + .08 * s, .004, e * .03), (X + .19 * s, .003, e * .045)], .0011 * s, 4, step=.03)
    X = -.5 * L_; H.bent("Mata2", [(X + .055 * L_, deep - lo[3] * .42, e * wid[3] * 1.01) for e in (1,)] + [(X + .02 * L_, deep - .001, wid[2] * 1.02), (X - .0005, deep - .0005, 0), (X + .02 * L_, deep - .001, -wid[2] * 1.02), (X + .055 * L_, deep - lo[3] * .42, -wid[3] * 1.01)], .0009 * s, 4, step=.006)


LOOK.update(Mata1=_flat((214, 196, 140), .12, .1, coat=.8), Mata2=_flat((22, 22, 24), .10, 0, coat=.8), Belut=_grain((126, 98, 56), (10, .07), (2, .04), rough=.28, coat=.6), Udang=lambda M, n: M(n, image=udang_(), rough=.28, coat=.5), Udang2=_flat((214, 128, 92), .3, coat=.4), Cumi=lambda M, n: M(n, image=cumi_(), rough=.25, coat=.6), Kepiting=_grain((88, 96, 66), (18, .10), (2, .06), rough=.35, coat=.4), Kepiting2=_grain((190, 112, 66), (12, .10), (2, .05), rough=.35, coat=.4), Kerang=lambda M, n: M(n, image=kerang_(), rough=.5), EsBatu=_flat((226, 240, 246), .08, 0, alpha=.62, coat=.5), Salju=_grain((236, 243, 246), (3, .06), rough=.25, coat=.3))


def udang_(n=256):
    y, x = np.mgrid[:n, :n] / n; return image((226, 150, 112), -.30 * (np.abs(x * 7 % 1 - .5) > .36) + .14 * np.sin(y * np.pi) + noise(n, (4, .04), seed=2))


def cumi_(n=256):
    r = np.random.default_rng(6); im = image((238, 206, 202), noise(n, (24, .03), seed=2)); d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, s = *r.uniform(0, n, 2), r.uniform(.6, 2.6); d.ellipse((x - s, y - s, x + s, y + s), fill=(196, 120, 122))
    return im


def kerang_(n=256):
    y, x = np.mgrid[:n, :n] / n; return image((206, 178, 140), .20 * np.abs(np.sin(x * np.pi * 14)) - .16 + .10 * np.sin(y * 26) + noise(n, (8, .06), seed=3))


@part
def belut(H, l=.50):
    t = np.linspace(0, 1, 40); r = .013 * np.interp(t, (0, .03, .1, .6, 1), (.35, .8, 1, .9, .12)); p = np.stack([-.22 + .44 * t, .014 + .05 * np.sin(np.clip(t - .75, 0, 1) * 6) * 0 + 0 * t, .075 * np.sin(t * 7.2)], 1); tabung_(H, "Belut", p, r)
    [H.lump("Mata2", (p[2, 0], .021, p[2, 2] + e * .008), .005, .0024, 0, 0, 1, 1, 0) for e in (-1, 1)]


def tabung_(H, mat, p, r, seg=12, flat=1., atas=(0, 1., 0)):
    """A round body of changing thickness along a path."""
    p, r = np.asarray(p, float), np.asarray(r, float); g = np.gradient(p, axis=0)
    if np.linalg.norm(p[0] - p[-1]) < 1e-6:
        g[0] = g[-1] = p[1] - p[-2]                               # a closed ring
    d = unit(g); up = np.array(atas, float); s = unit(np.cross(d, up) + 1e-9); u = np.cross(s, d); a = np.linspace(0, 2 * np.pi, seg + 1); g = np.array([p[i] + r[i] * (np.cos(a)[:, None] * s[i] + flat * np.sin(a)[:, None] * u[i]) for i in range(len(p))]); q, t, n, uv = skin(g)
    if ((q - np.repeat(p, seg + 1, 0)) * n).sum() < 0:
        t, n = t[:, ::-1], -n
    H.put(mat, turn_in(q, t, n, uv * [1, 3]))


@part
def udang(H, s=1.):
    """A tiger prawn lying on its side is a prawn too, but this one crouches; its head at -x."""
    a = np.linspace(0, 2.1, 8); c = np.array([.0, .012]); body_ = [(-.055, .040), (-.030, .046), (-.008, .047), (.016, .045), (.038, .038), (.055, .026), (.064, .012), (.060, .000)]; r = (.010, .0145, .0150, .0145, .0125, .0105, .0085, .0055)
    p = np.array([(x * s, (y + .012) * s, 0) for x, y in body_]); q = np.linspace(0, 1, 26); k = np.linspace(0, 1, 8); tabung_(H, "Udang", np.stack([np.interp(q, k, p[:, 0]), np.interp(q, k, p[:, 1]), 0 * q], 1), np.interp(q, k, r) * s * (1 + .06 * np.sin(q * 40)), 14)
    H.beam("Udang2", (-.054 * s, .058 * s, 0), (-.098 * s, .068 * s, 0), .003 * s, .006 * s, F)
    for e in (-1, 1):
        H.lump("Mata2", (-.060 * s, .056 * s, e * .009 * s), .007 * s, .0034 * s, 0, 0, 1, 1, 0); H.bent("Udang2", [(-.058 * s, .050 * s, e * .005 * s), (-.10 * s, .085 * s, e * .03 * s), (-.02 * s, .11 * s, e * .06 * s), (.08 * s, .07 * s, e * .07 * s)], .0009 * s, 4, step=.02)
        for i in range(5):
            x = (-.048 + i * .011) * s; H.bent("Udang2", [(x, .044 * s, e * .008 * s), (x - .012 * s, .022 * s, e * .022 * s), (x - .006 * s, .002 * s, e * .026 * s)], .0017 * s, 5, step=.01)
        for i in range(4):
            x = (.006 + i * .013) * s; H.beam("Udang2", (x, .046 * s, e * .006 * s), (x + .003 * s, (.024 - .003 * i) * s, e * .010 * s), .006 * s, .0018 * s, R)
        H.beam("Udang2", (.060 * s, .013 * s, e * .002 * s), (.040 * s, .004 * s, e * .014 * s), .010 * s, .002 * s, (.3, 0, 1))


@part
def cumi(H, l=.17):
    """A squid lying down, its arms at -x."""
    t = np.linspace(0, 1, 22); r = l * .165 * np.interp(t, (0, .05, .3, .7, 1), (.85, 1, 1, .62, .03)); tabung_(H, "Cumi", np.stack([t * l, 0 * t + l * .13, 0 * t], 1), r, 18, .8); y = l * .13
    H.solid("Cumi", Polygon([(l * .52, 0), (l * .70, l * .26), (l * .84, l * .24), (l * 1.02, 0), (l * .84, -l * .24), (l * .70, -l * .26)]).buffer(-.004).buffer(.004), (0, y, 0), R, B, .003, back=True); tabung_(H, "Cumi", np.stack([np.linspace(-l * .20, l * .02, 8), np.full(8, y), np.zeros(8)], 1), l * .115 * np.array([.7, .95, 1.05, 1.05, .95, .85, .8, .8]), 16, .85)
    for e in (-1, 1):
        H.lump("Mata1", (-l * .12, y + .002, e * l * .105), l * .075, l * .035, 0, 0, 1, 1, 0); H.lump("Mata2", (-l * .12, y + .003, e * l * .130), l * .035, l * .017, 0, 0, 1, 1, 0)
        for i in range(5):
            k = l * (.42 if i < 4 else .75); z = e * (i + .5) * l * .020; tabung_(H, "Cumi", np.stack([-l * .19 - k * np.linspace(0, 1, 9), y - (y - .004) * np.linspace(0, 1, 9) ** .5, z + e * k * .22 * np.sin(np.linspace(0, 3.4, 9)) * (i / 4) + z * 2 * np.linspace(0, 1, 9)], 1), l * .022 * np.linspace(1, .25, 9), 7)


@part
def kepiting(H, s=1.):
    """A mud crab, facing +z."""
    t = np.linspace(0, 2 * np.pi, 41); w = lambda a: .072 * np.cos(a) * (1 + .06 * np.cos(2 * a)); d = lambda a: .046 * np.sin(a) * (1 - .10 * np.sin(a)); rows = [np.stack([w(t) * k * s, 0 * t + (.030 + y) * s, d(t) * k * s], 1) for k, y in ((.01, -.014), (.80, -.013), (.97, -.004), (1.02, .003), (.95, .012), (.75, .020), (.40, .025), (.01, .026))]; p, tr, n = skin(np.array(rows))[:3]
    if (n[:, 0] * p[:, 0]).sum() < 0:
        tr, n = tr[:, ::-1], -n
    H.put("Kepiting", turn_in(p, tr, n, p[:, [0, 2]] * 4))
    for e in (-1, 1):
        H.rod("Kepiting", (e * .014 * s, .034 * s, .044 * s), (e * .017 * s, .046 * s, .052 * s), .0026 * s, 6); H.lump("Mata2", (e * .017 * s, .049 * s, .053 * s), .007 * s, .0036 * s, 0, 0, 1, 1, 0); [H.lump("Kepiting", (e * (.030 + .010 * i) * s, .033 * s, (.044 - .006 * i) * s), .009 * s, .0028 * s, -np.pi / 2, .1, 1, 1, 0) for i in range(4)]
        q = [(e * .055 * s, .028 * s, .028 * s), (e * .090 * s, .034 * s, .050 * s), (e * .098 * s, .034 * s, .078 * s)]; [tabung_(H, "Kepiting", np.linspace(q[i], q[i + 1], 6), np.array([.008, .010, .011, .011, .010, .009]) * s, 10) for i in (0, 1)]
        c = np.array(q[2]); h = np.linspace(0, 1, 10)[:, None]; e1 = np.array([-e * .034, .004, .040]) * s; tabung_(H, "Kepiting", c + e1 * h, np.interp(h[:, 0], (0, .2, .6, 1), (.008, .016, .017, .012)) * s, 12, .75)
        tip = c + e1; tabung_(H, "Kepiting2", tip + np.array([-e * .030, 0, .012]) * s * h + np.array([0, 0, .008]) * s * np.sin(np.pi * h), np.linspace(.0085, .0015, 10) * s, 9); tabung_(H, "Kepiting2", tip + np.array([-e * .026, 0, -.012]) * s * h + np.array([0, 0, -.004]) * s * np.sin(np.pi * h), np.linspace(.0075, .0015, 10) * s, 9)
        for i in range(4):
            a = np.radians((8, -14, -36, -58)[i]); u = np.array([e * np.cos(a), 0, np.sin(a)]); b = np.array([e * .062 * s, .026 * s, (.018 - i * .016) * s]); k1, k2 = b + u * .042 * s + [0, .020 * s, 0], b + u * .078 * s; k2[1] = .002; tabung_(H, "Kepiting", np.linspace(b, k1, 5), np.array([.005, .0065, .007, .006, .0055]) * s, 8); tabung_(H, "Kepiting" if i < 3 else "Kepiting2", np.linspace(k1, k2, 6), np.linspace(.0052, .0016, 6) * s * (1 if i < 3 else 1.5), 8)


@part
def kerang(H, r=.020):
    """A cockle."""
    for e in (1, -1):
        g = []
        for v in np.linspace(0, np.pi / 2, 6):
            a = np.linspace(0, 2 * np.pi, 25); k = r * np.cos(v) * (1 + .035 * np.cos(14 * a)); g.append(np.stack([k * np.cos(a), r * .78 + e * r * .72 * np.sin(v) ** .9 * (1 + .2 * np.sin(a)), k * .88 * np.sin(a) - r * .15 * np.sin(v)], 1))
        p, t, n, uv = skin(np.array(g))
        if n[:, 1].sum() * e < 0:
            t, n = t[:, ::-1], -n
        H.put("Kerang", turn_in(p, t, n, np.stack([np.arctan2(p[:, 2], p[:, 0]) / 6.283 + .5, uv[:, 1]], 1)))


@part
def tumpuk_kerang(H, r=.11, n=30):
    H.keranjang(None, r, .065)
    for i in range(n):
        a = i * 2.4; u = r * .80 * np.sqrt((i % 15 + .5) / 15); y = .022 + (i // 15) * .026 + .02 * (1 - (u / r) ** 2)
        with H.at(u * np.cos(a), y, u * np.sin(a), i * 77, pitch=H.r.uniform(-50, 50), roll=H.r.uniform(-40, 40), solid=False):
            H.kerang(.021)


@part
def alas_kayu(H, w=.36, d=.17, h=.045):
    H.P(-w / 2, w / 2, h - .014, h, -d / 2, d / 2, "x", "Oak"); [H.P(s * w * .34 - .012, s * w * .34 + .012, 0, h - .014, -d / 2 + .008, d / 2 - .008, "z", "Panel") for s in (-1, 1)]


@part
def daun_pisang(H, w=.36, d=.20, y=0.):
    """A cut piece of banana leaf."""
    a, b = w / 2, d / 2; top_ = [(x, b * (1 + .06 * np.sin(x * 60)) - .008 * (int((x + a) / w * 14) % 5 == 0)) for x in np.linspace(-a, a, 40)]; H.solid("Banana", Polygon(top_ + [(x, -v) for x, v in top_[::-1]]).buffer(0), (0, y, 0), R, B, .003, back=True, tex=.3); H.beam("Lime", (-a, y + .004, 0), (a, y + .004, 0), .006, .003, F)


@part
def es_serpih(H, w, d, n=60, y=0., h=.02, seed=3):
    """Crushed ice: a white bed with lumps on it."""
    r = np.random.default_rng(seed); H.mound("Salju", 0, 0, y - .004, w, d, h, .25, seed)
    for i in range(n):
        x, z = r.uniform(-.47, .47) * w, r.uniform(-.47, .47) * d; s = r.uniform(.010, .022)
        with H.at(x, y + h * .9, z, r.uniform(0, 90), pitch=r.uniform(-40, 40), roll=r.uniform(-40, 40), solid=False):
            H.box("EsBatu", -s / 2, s / 2, -s / 2, s / 2, -s / 2, s / 2)


@part
def ikan_rebah(H, k, s=1., yaw=0., y=0.):
    """The same fish lying on its side."""
    d = KINDS[k]; t = max(a + b for (_, a), (_, b) in zip(d["up"], d["lo"])) / 2 * d["t"] * s
    with H.at(0, y + t, 0, yaw, pitch=-88, solid=False):
        with H.at(0, -.05 * s, 0, solid=False):
            H.ikan(k, s, .05)
