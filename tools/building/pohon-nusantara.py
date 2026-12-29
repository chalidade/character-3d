"""Eleven trees of the archipelago: coconut, mangrove, oil palm, areca, banyan, teak, meranti, a clump of bamboo, durian, jackfruit, papaya.
pohon-nusantara.py out_folder [name ...] [--ringan]"""
import importlib
from tanaman import *
P = importlib.import_module("pohon-peneduh"); Tree = P.Tree
ALL = {}
W3 = lambda v: unit(np.asarray(v, float)[None])[0]


def pohon(name, size, stand=None, bark=(116, 98, 80)):
    def deco(fn):
        def make(out):
            H = Tree(); H.looks(bark); r = np.random.default_rng(sum(map(ord, name))); more = fn(H, r) or {}
            if getattr(H, "cards", None):
                H.grow()
            H.finish(f"{out}/{name}.glb", name, size, stand or (min(2.4, size[0] * .3 + .6), 0, min(3.2, size[2] * .35 + .8)), kind="furniture", reach=1.0, plain=("Buah", "BuahMuda", "BuahTua"), **more); print(name)
        ALL[name] = make; return fn
    return deco


# --- pictures ---------------------------------------------------------------------------------------------------------------------------
def ranting(style, tone, n=512, seed=1, mekar=False):
    """A flat twig on a clear ground, its stalk at the bottom, painted at double size."""
    r = np.random.default_rng(seed); N = n * 2; im = Image.new("RGBA", (N, N), (*tone[0], 0)); d = ImageDraw.Draw(im); kayu = (92, 76, 54, 255); mixc = lambda k: tuple(int(v) for v in A(tone[0]) + (A(tone[1]) - A(tone[0])) * k)
    def daun(p, t, l, w, peak=1., c=None):
        """One leaf: outline, a darker half, midrib and side veins."""
        c = c or mixc(r.random()); u, v = A([np.sin(t), -np.cos(t)]), A([np.cos(t), np.sin(t)]); s = np.linspace(0, 1, 16); b = w * np.sin(np.pi * s ** peak) ** .8; bend = .06 * l * np.sin(np.pi * s) * r.choice([-1, 1]); q = lambda e: [tuple(p + u * l * a + v * (bn + e * x)) for a, x, bn in zip(s, b, bend)]; d.polygon(q(1) + q(-1)[::-1], fill=c + (255,)); d.polygon(q(0) + q(-1)[::-1], fill=tuple(int(x * .84) for x in c) + (255,)); d.line(q(0), fill=tuple(int(min(255, x * 1.18 + 14)) for x in c) + (255,), width=max(3, int(w * .10)))
        if w > N * .022:
            for k in range(3, 14, 2):
                a = s[k]; m = p + u * l * a + v * bend[k]; [d.line([tuple(m), tuple(m + v * e * b[k] * .82 + u * l * .08)], fill=tuple(int(min(255, x * 1.10 + 8)) for x in c) + (255,), width=3) for e in (-1, 1)]
    S = {"beringin": dict(cab=((.88, -1.1, .34), (.84, 1.05, .34), (.70, -.95, .36), (.66, .9, .36), (.52, -.75, .33), (.48, .7, .33), (.34, -.35, .28), (.33, .3, .28)), m=9, l=.082, w=.21, peak=.9),
         "bakau": dict(cab=((.84, -1.0, .34), (.78, .95, .36), (.60, -.65, .38), (.54, .6, .38), (.36, 0, .28)), m=4, l=.155, w=.20, peak=.95), "durian": dict(cab=((.88, -1.0, .36), (.82, .95, .38), (.66, -.8, .38), (.60, .75, .38), (.44, -.45, .33), (.40, .42, .33), (.34, 0, .26)), m=6, l=.150, w=.135, peak=.95),
         "nangka": dict(cab=((.86, -1.0, .33), (.80, .95, .34), (.62, -.7, .36), (.56, .65, .36), (.38, 0, .28)), m=4, l=.160, w=.24, peak=1.35), "meranti": dict(cab=((.88, -1.1, .34), (.82, 1.05, .35), (.68, -.9, .36), (.62, .85, .36), (.46, -.6, .33), (.42, .55, .33), (.32, 0, .24)), m=6, l=.118, w=.21, peak=.95), "jati": None}[style]; base = A([N / 2, N * .99])
    if S:
        d.line([tuple(base), (N / 2, N * .30)], fill=kayu, width=12)
        for y, t, l in S["cab"]:
            p = A([N / 2, N * y]); u = A([np.sin(t), -np.cos(t)]); big = N * S["l"]; d.line([tuple(p), tuple(p + u * N * l)], fill=kayu, width=7)
            for i in range(S["m"]):
                for e in (-1, 1):
                    daun(p + u * N * l * (i + .6 + .12 * e) / S["m"], t + e * r.uniform(.7, 1.1), big * r.uniform(.84, 1.08) * (1 - .22 * i / S["m"]), big * S["w"], S["peak"])
            daun(p + u * N * l, t, big, big * S["w"], S["peak"])
    else:                                                          # teak: a few great leaves in crossed pairs, one stem of pale flowers
        d.line([tuple(base), (N / 2, N * .34)], fill=kayu, width=18)
        for y, a, l in ((.88, 1.35, .40), (.72, 1.05, .43), (.55, .80, .40), (.42, .45, .34)):
            [daun(A([N / 2, N * y]), e * a + r.normal(0, .08), N * l, N * l * .29, 1.02) for e in (-1, 1)]
        daun(A([N / 2, N * .38]), 0, N * .32, N * .09)
        if mekar:
            for _ in range(420):
                q = r.random() ** .7; x = N / 2 + r.normal(0, N * .045 * (.4 + 2.2 * q)); y = N * (.02 + .40 * q); R_ = N * .0065; d.ellipse((x - R_, y - R_, x + R_, y + R_), fill=(236, 230, 206, 255) if r.random() < .8 else (190, 186, 120, 255))
    return im.resize((n, n), Image.LANCZOS)


def rimbun(H, style, tones, seed=1, cut=.38):
    """The picture with four twigs: sunlit, middle, shaded, in flower (teak) or sunlit again."""
    n = 512; im = Image.new("RGBA", (2 * n, 2 * n)); [im.paste(ranting(style, tones[min(k, 2) if k < 3 else 0], n, seed + k, k == 3 and style == "jati"), ((k % 2) * n, (k // 2) * n)) for k in range(4)]; im = im.resize((n, n), Image.LANCZOS) if P.LIGHT else im
    H.M("Leaves", image=im, rough=.6); H.B.g.g["materials"][H.B.mats["Leaves"]].update(alphaMode="MASK", alphaCutoff=cut); H.quiet += ["Leaves"]; H.cards = []


def cincin(H, rgb, gelap, name="Kulit", rings=8, tilt=0., seed=3, jaring=False):
    """The bark of a palm: rings or a lattice of old leaf stubs, once over the picture."""
    n = 512; y, x = np.mgrid[:n, :n] / n; w = noise(n, (40, .2), (10, .08), seed=seed)
    if jaring:
        u, v = (x * 6 + y * 6) % 1, (x * 6 - y * 6) % 1; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); k = np.clip(1.25 - e * 3.0, 0, 1) + .25 * w
    else:
        q = (y * rings + .25 * w) % 1; k = .85 * np.exp(-(np.minimum(q, 1 - q) / .09) ** 2) + .30 * q + .35 * w
    c = A(rgb, float) * (1 - np.clip(k, 0, 1)[..., None]) + A(gelap, float) * np.clip(k, 0, 1)[..., None]; H.M(name, image=Image.fromarray((c * (1 + noise(n, (3, .06), (1, .05), seed=seed + 1))[..., None]).clip(0, 255).astype(np.uint8)), rough=.95)


# --- parts ------------------------------------------------------------------------------------------------------------------------------
def kulitkan(H, rows, mat="Kulit", tex=(3, .8), closed=True):
    """Rings of points to a surface facing outwards."""
    g = A(rows); mid = g[:, :-1].mean(1) if closed else g.mean(1); q = skin(g); m = g.shape[1]; fl = (q[2] * (q[0] - np.repeat(mid, m, 0))).sum(1).mean() < 0; k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]
    H.put(mat, turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], np.stack([np.tile(np.linspace(0, 1, m), len(g)) * tex[0], np.repeat(k, m) * tex[1]], 1)))


def batang(H, h, r, axis, tex=(3, .8), seg=49, ys=None, mat="Kulit"):
    """A trunk whose outline is r(y, angle)."""
    seg = 17 if P.LIGHT else seg; a = np.linspace(0, 2 * np.pi, seg); rows = []
    for v in (ys if ys is not None else np.r_[-.05, .06, .15, .28, .45, .7, 1., 1.4, np.linspace(1.9, h, 8)]):
        k = r(max(v, 0), a); rows.append(axis(v) + np.stack([k * np.sin(a), 0 * a, k * np.cos(a)], 1))
    top = axis(h); rows += [top + A([0, .08, 0]) + (rows[-1] - top) * .7, top + A([0, .10, 0]) + (rows[-1] - top) * .02]; kulitkan(H, rows, mat, tex)


def tajuk(H, r, blobs, mid, knots, per=80, l=(.62, .88), pipih=.62, turun=.25, bunga=0., rb=(.10, .07, .03), anak=5):
    """Lumps of leaves on branches from the nearest knot; blobs: (centre, size)."""
    knots = A(knots)
    for c, s in blobs:
        c = A(c, float); k = knots[np.argmin(np.linalg.norm(knots - c, axis=1) + 9 * (knots[:, 1] > c[1] + .9))]; ce = c - A([0, .30 * s, 0]); H.limb([k, (k + ce) / 2 + A([0, -.05, 0]) + r.normal(0, .08, 3), ce], rb, 8, .25)
        for _ in range(anak):
            d = W3(r.normal(0, 1, 3) * [1, .5, 1] + A([0, .3, 0])); e = ce + d * s * .75; H.limb([ce, (ce + e) / 2 + r.normal(0, .06, 3), e], [.030, .010], 5, .4)
        out_ = W3(c - mid)
        for j in range(int(per * s ** 1.6)):
            d = W3(r.normal(0, 1, 3) + out_ * .30 + A([0, .30, 0])); q = c + d * A([1.0, pipih, 1.0]) * s * r.uniform(.55, .95); under = d[1] < -.25; deep = (d @ out_) < -.35; cell = 2 if deep or under else (3 if d[1] > .1 and r.random() < bunga else 0 if d[1] > .15 or r.random() < .35 else 1); g = W3(d * .9 + r.normal(0, .55, 3) + A([0, -turun, 0])); m = r.uniform(*l); H.card(q - g * m * .4, g, d + r.normal(0, .3, 3), m, m * .95, W3(d + out_ * .4 + A([0, .3, 0])), cell, .16)


def gumpalan(r, mid, rx, ry, rz, n, s, low=-.35):
    """Evenly spread lumps over a dome."""
    out = []
    for i in range(n):
        y = low + (1 - low) * (i + .5) / n; t = i * 2.39996 + r.normal(0, .08); k = np.sqrt(max(0, 1 - y * y)); out.append((A(mid) + A([rx * k * np.cos(t), ry * y, rz * k * np.sin(t)]) * r.uniform(.93, 1.05), s * r.uniform(.9, 1.1)))
    return out


def tanah(H, r, R_=1.1, rumput=170, warna=((104, 82, 58), (92, 116, 48))):
    """A low mound of earth and turf round the foot."""
    im = noise(512, (24, 1), seed=3)[..., None]; k = np.clip(.62 + .35 * im + .15 * noise(512, (2, 1), seed=4)[..., None], 0, 1); H.M("Turf", image=Image.fromarray((A(warna[0], float) * (1 - k) + A(warna[1], float) * k).clip(0, 255).astype(np.uint8)), rough=1); a = np.linspace(0, 2 * np.pi, 49); w = 1 + .06 * np.sin(3 * a) + .04 * np.sin(7 * a + 1)
    g = A([np.stack([R_ * t * w * np.cos(a), .09 * (1 - t ** 2) * (1 + .15 * np.sin(9 * a + 5 * t) * t) + .002, R_ * t * w * np.sin(a)], 1) for t in np.linspace(0, 1, 9)]); q = skin(g); fl = q[2][:, 1].mean() < 0; H.put("Turf", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[0][:, [0, 2]] / 1.2))
    m = 40 if P.LIGHT else int(rumput * R_ ** 1.3); t = r.uniform(0, 6.28, m); d_ = R_ * np.sqrt(r.uniform(.12, 1.0, m)); H.leaves("Grass", np.stack([d_ * np.cos(t), 0 * t + .02, d_ * np.sin(t)], 1), np.stack([r.normal(0, .5, m), 1 + 0 * t, r.normal(0, .5, m)], 1), np.stack([np.cos(t), 0 * t, np.sin(t)], 1), r.uniform(.07, .18, m), .013, .3)


def pelepah(H, mat, o, yaw, l, naik, turun, n=34, lebar=.62, daun_w=.045, r_=.03, rng=None, v_=.35, gulai=.5, tulang="Pelepah", awal=.16):
    """A feather leaf of a palm: a midrib that arches over, narrow leaflets in two rows that hang from it."""
    n = 14 if P.LIGHT else n; d = A([np.sin(yaw), 0, np.cos(yaw)]); s = A([d[2], 0, -d[0]]); t = np.linspace(0, 1, 15); th = naik - turun * t ** 1.25; step = l / 14; pts = np.vstack([[0, 0, 0], np.cumsum((d * np.cos(th)[:-1, None] + A([0, 1., 0]) * np.sin(th)[:-1, None]) * step, 0)]) + A(o); H.bent(tulang, [tuple(p) for p in pts[::2]], [r_, r_ * .62, r_ * .42, r_ * .3, r_ * .2, r_ * .13, r_ * .07, .004], 5, step=l / 9); O, D, U, Ls = [], [], [], []
    for q in np.linspace(awal, .995, n):
        i = min(13, int(q * 14)); f_ = q * 14 - i; p = pts[i] + (pts[i + 1] - pts[i]) * f_; tg = W3(pts[i + 1] - pts[i]); up = np.cross(tg, s); up = up if up[1] > 0 or tg[1] < -.9 else -up; ll = lebar * np.sin(np.pi * (.13 + .80 * (q - awal) / (1 - awal))) ** .65
        for e in (-1, 1):
            w = rng.uniform(.8, 1.12) if rng is not None else 1; O.append(p); D.append(W3(s * e + tg * (.35 + .9 * q) + up * (v_ * w - .15))); U.append(up + s * e * -.25); Ls.append(ll * w)
    Ls = A(Ls); H.leaves(mat, O, D, U, Ls, daun_w * (.6 + .4 * Ls / lebar) * (2.3 if P.LIGHT else 1), gulai, .5, .34); return pts


def telur(H, mat, c, rx, ry, duri=0., m=14, n=16, d=None, seed=0):
    """A fruit: an ellipsoid (hanging along -y), duri: how far its spikes stand out."""
    if P.LIGHT:
        m, n, duri = 6, 8, 0
    a = np.linspace(0, 2 * np.pi, n + 1); g = []
    for i, u in enumerate(np.linspace(0, np.pi, m + 1)):
        k = 1 + duri * (((np.arange(n + 1) + i) % 2) * 2 - 1) * (np.sin(u) > .1); k[-1] = k[0]; g.append(np.stack([rx * np.sin(u) * k * np.cos(a), ry * np.cos(u) * (1 + 0 * a) * (1 + duri * .5 * 0), rx * np.sin(u) * k * np.sin(a)], 1))
    q = skin(A(g)); p = q[0]; nn = q[2]; fl = (nn * p).sum(1).mean() < 0; t_, nn = (q[1][:, ::-1], -nn) if fl else (q[1], nn)
    if d is not None:                                               # tip it: the +y end along d
        d = W3(d); s = W3(np.cross(d, [.3, .1, 1.])); f = np.cross(s, d); M_ = np.stack([s, d, f]); M_ = M_ if np.linalg.det(M_) > 0 else np.stack([-s, d, f]); p, nn = p @ M_, nn @ M_
    H.put(mat, turn_in(p + A(c), t_, nn, q[3]))


def berduri(H, mat, c, rx, ry, n, tinggi, d=(0, 1, 0)):
    """A fruit covered in small pyramids."""
    telur(H, mat, c, rx, ry, 0, 12, 18, d)
    if P.LIGHT:
        return
    z = 1 - 2 * (np.arange(n) + .5) / n; a = np.arange(n) * 2.39996; k = np.sqrt(1 - z * z); q = np.stack([rx * k * np.cos(a), ry * z, rx * k * np.sin(a)], 1); m = unit(q / A([rx, ry, rx]) ** 2 * 1.); s = unit(np.cross(m, [.31, .9, .2])); t = np.cross(s, m); w = np.sqrt(4 * np.pi * rx * (rx + 2 * ry) / 3 / n) * .80; V, N, U = [], [], []
    for i in range(4):
        a0, a1 = np.pi * i / 2, np.pi * (i + 1) / 2; p0, p1 = (q + w * (np.cos(b) * s + np.sin(b) * t) - m * tinggi * .15 for b in (a0, a1)); top = q + m * tinggi; nn = unit(np.cross(p1 - p0, top - p0)); nn = nn * np.sign((nn * m).sum(1))[:, None]; V += [p0, p1, top]; N += [nn] * 3; U += [np.full((n, 2), (.5, .95)), np.full((n, 2), (.5, .95)), np.full((n, 2), (.5, .05))]
    V, N, U = (np.stack(v, 1).reshape(n * 12, -1) for v in (V, N, U)); tr = np.arange(n * 12).reshape(-1, 3); g = np.cross(V[tr[:, 1]] - V[tr[:, 0]], V[tr[:, 2]] - V[tr[:, 0]]); f = (g * N[tr[:, 0]]).sum(1) < 0; tr[f] = tr[f][:, ::-1]; d = W3(d); e = W3(np.cross(d, [.3, .1, 1.])); f = np.cross(e, d); M_ = np.stack([e, d, f]); M_ = M_ if np.linalg.det(M_) > 0 else np.stack([-e, d, f]); H.put(mat, turn_in(V @ M_ + A(c), tr, N @ M_, U))


def rupa_buah(H, name, a, b, dots=None, rough=.45, seed=1):
    n = 128; y = np.mgrid[:n, :n][0] / n; k = np.clip(y + .3 * noise(n, (20, 1), seed=seed), 0, 1)[..., None]; im = Image.fromarray((A(a, float) * (1 - k) + A(b, float) * k + 6 * noise(n, (1, .8), seed=seed)[..., None]).clip(0, 255).astype(np.uint8)); H.M(name, image=im, rough=rough)


# --- palms ------------------------------------------------------------------------------------------------------------------------------
HIJAU_PALEM = lambda H, d=(58, 104, 40), l=(120, 164, 66), rib=(190, 200, 120): (H.M("Palem", image=blade_picture(d, l, rib, 2, seed=2), rough=.5, double=True), H.M("PalemTua", image=blade_picture((150, 120, 66), (188, 160, 92), (206, 184, 120), 2, seed=3), rough=.8, double=True), H.M("Pelepah", (.36, .42, .14), .6), H.quiet.extend(["Palem", "PalemTua"]))


@pohon("pohon-kelapa", (7.4, 9.6, 7.4), (1.9, 0, 2.6))
def _(H, r):
    HIJAU_PALEM(H); cincin(H, (158, 142, 120), (104, 90, 74), rings=7); rupa_buah(H, "Buah", (150, 176, 70), (104, 142, 48)); rupa_buah(H, "BuahTua", (150, 110, 60), (110, 78, 44), seed=3); h = 6.9; axis = lambda v: A([.95 * np.sin(np.clip(v / h, 0, 1.1) * 1.35) ** 1.6 - .1, v, .12 * np.sin(v * .5)]); batang(H, h, lambda v, a: .135 + .17 * np.exp(-v / .35) + .03 * np.exp(-((v - h) / .5) ** 2) + .006 * np.cos(3 * a + v), axis, (3, 1.05), 25, np.r_[-.05, .06, .18, .35, .6, np.linspace(.9, h, 14)]); top = axis(h) + A([0, .05, 0])
    for i in range(24):
        t = i * 2.39996; k = i / 23; pelepah(H, "Palem", top + A([.09 * np.sin(t), .12 * (1 - k), .09 * np.cos(t)]), t, 3.35 * r.uniform(.92, 1.05) * (.72 + .28 * min(1, k * 3 + .25)), 1.35 - 1.25 * k, 1.15 + .55 * k, 40, .66, .050, .036, r)
    for t in (1.1, 4.4):
        pelepah(H, "PalemTua", top - A([0, .12, 0]), t, 2.5, -.75, .7, 26, .5, .04, .03, r, -.3)
    for j in range(4):                                              # bunches
        t = 2 * np.pi * j / 4 + .5; d = A([np.sin(t), 0, np.cos(t)]); e = top + d * .42 - A([0, .30, 0]); H.bent("Pelepah", [top, top + d * .28 + A([0, .06, 0]), e], .022, 6, step=.08)
        for i in range(8):
            q = e + A([r.normal(0, .11), -.05 - .30 * r.random(), r.normal(0, .11)]) + d * .04; telur(H, "Buah" if i % 5 else "BuahTua", q, .105, .135, 0, 8, 12, A([r.normal(0, .3), 1, r.normal(0, .3)])); H.bent("Pelepah", [e, q + A([0, .12, 0])], .008, 4, step=.2)
    for i in range(16):                                             # the woven sheath and old stubs
        t = i * 2.4; H.bent("PalemTua", [top - A([0, .30, 0]) + A([.13 * np.sin(t), 0, .13 * np.cos(t)]), top + A([.17 * np.sin(t), .05, .17 * np.cos(t)])], .035, 5, step=.2)
    for t, s in ((.6, .8), (2.7, .95)):
        telur(H, "BuahTua", (s * np.sin(t), .12, s * np.cos(t)), .11, .14, 0, 8, 12, (1, .3, .2))
    tanah(H, r, 1.15); H.block(-.25, .25, -.25, .25, 8)


@pohon("pohon-sawit", (8.2, 8.4, 8.2), (2.0, 0, 3.0))
def _(H, r):
    HIJAU_PALEM(H, (44, 88, 38), (100, 146, 58)); cincin(H, (128, 96, 66), (70, 52, 38), jaring=True); rupa_buah(H, "Buah", (196, 48, 26), (110, 24, 20), rough=.3); rupa_buah(H, "BuahTua", (60, 30, 26), (30, 20, 20), rough=.3, seed=4); h = 4.0; axis = lambda v: A([0, v, 0]); batang(H, h, lambda v, a: .36 + .20 * np.exp(-v / .35), axis, (2, .55), 33, np.r_[-.05, .1, .3, .6, np.linspace(1, h, 8)])
    for i in range(30 if P.LIGHT else 150):                         # stubs of cut leaves, wound round the trunk
        t = i * 2.39996; y = .30 + (h - .3) * i / 150; rr = .34 + .20 * np.exp(-y / .35); d = A([np.sin(t), 0, np.cos(t)]); s = A([d[2], 0, -d[0]]); a, b = d * rr + A([0, y, 0]), d * (rr + .16) + A([0, y + .22, 0]); g = [[a + s * k * .13 - d * .05 for k in (-1, -.4, .4, 1)], [(a + b) / 2 + s * k * .09 + d * (.06 if abs(k) < .5 else 0) for k in (-1, -.4, .4, 1)], [b + s * k * .065 + d * (.02 if abs(k) < .5 else 0) for k in (-1, -.4, .4, 1)], [b + s * k * .055 - d * .05 for k in (-1, -.4, .4, 1)], [a + s * k * .10 - d * .08 for k in (-1, -.4, .4, 1)]]; q = skin(A(g))[:3]; fl = (q[2] * d).sum(1)[:8].mean() < 0; H.put("Kulit", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[0][:, :2] * 1.3))
    top = A([0, h + .05, 0])
    for i in range(34):
        t = i * 2.39996; k = i / 33; pelepah(H, "Palem", top + A([.22 * np.sin(t), .22 * (1 - k) - .1, .22 * np.cos(t)]), t, 3.9 * r.uniform(.92, 1.05) * (.75 + .25 * min(1, k * 3)), 1.38 - 1.15 * k, 1.05 + .40 * k, 40, .62, .042, .050, r, .55, .7)
    for j in range(6):                                              # heavy red bunches tucked between the stalks
        t = 2 * np.pi * j / 6 + .2; d = A([np.sin(t), 0, np.cos(t)]); c = A([0, h - .22 + .10 * (j % 2), 0]) + d * .52; telur(H, "BuahTua", c, .20, .24, 0, 8, 12)
        for i in range(12 if P.LIGHT else 90):
            z = 1 - 2 * (i + .5) / 90; a = i * 2.39996; q = c + A([np.sqrt(1 - z * z) * np.cos(a) * .22, z * .26, np.sqrt(1 - z * z) * np.sin(a) * .22]); telur(H, "Buah" if r.random() < .8 else "BuahTua", q, .034, .045, 0, 4, 6, q - c)
    tanah(H, r, 1.4); H.block(-.5, .5, -.5, .5, 7)


@pohon("pohon-pinang", (4.4, 9.0, 4.4), (1.4, 0, 1.9))
def _(H, r):
    HIJAU_PALEM(H, (52, 104, 44), (112, 164, 66)); cincin(H, (166, 164, 142), (92, 98, 76), rings=6); H.M("Seludang", image=image((120, 160, 74), noise(256, (40, .10), (6, .05), seed=2)), rough=.5); rupa_buah(H, "Buah", (240, 146, 40), (208, 88, 26)); rupa_buah(H, "BuahMuda", (120, 160, 60), (90, 130, 46), seed=5); h = 6.3; axis = lambda v: A([.10 * np.sin(v * .5), v, .06 * np.sin(v * .4 + 1) - .05]); batang(H, h, lambda v, a: .085 + .07 * np.exp(-v / .18), axis, (2, 1.5), 19, np.r_[-.05, .08, .2, .4, np.linspace(.8, h, 10)]); top = axis(h); H.turned("Seludang", top, UP, [(0, .085), (.10, .115), (.45, .125), (.85, .10), (1.05, .05), (1.08, 0)], 20)
    for i in range(12):
        t = i * 2.39996; k = i / 11; pelepah(H, "Palem", top + A([.04 * np.sin(t), 1.02 - .2 * k, .04 * np.cos(t)]), t, 1.95 * r.uniform(.92, 1.05), 1.30 - .85 * k, 1.25 + .35 * k, 26, .58, .085, .026, r, .45, .45)
    for j in range(4):                                              # branching bunches below the crown shaft
        t = 2 * np.pi * j / 4 + .4; d = A([np.sin(t), 0, np.cos(t)]); m = "Buah" if j % 4 else "BuahMuda"
        for i in range(12):
            e = top + d * r.uniform(.12, .42) + A([r.normal(0, .10), -.10 - .50 * r.random(), r.normal(0, .10)]); H.bent("Seludang", [top + d * .06, (top + e) / 2 + d * .12, e], .007, 4, step=.12)
            for q_ in range(3):
                telur(H, m, e + r.normal(0, .035, 3), .030, .042, 0, 5, 8)
    tanah(H, r, .85); H.block(-.14, .14, -.14, .14, 7)


# --- broad leaves -----------------------------------------------------------------------------------------------------------------------
TONES = lambda a, b: ((a, b), (tuple(int(v * .74) for v in a), tuple(int(v * .78) for v in b)), (tuple(int(v * .58) for v in a), tuple(int(v * .62) for v in b)))


@pohon("pohon-bakau", (6.4, 5.4, 6.4), (2.6, 0, 3.0))
def _(H, r):
    rimbun(H, "bakau", TONES((74, 132, 46), (142, 186, 70)), 4); H.M("Air", (.10, .30, .38), .08, 0, alpha=.55); H.M("Lumpur", image=image((92, 80, 66), noise(512, (40, .16), (8, .10), (2, .05), seed=8)), rough=.7); rupa_buah(H, "Buah", (104, 146, 58), (128, 96, 54)); hub = A([0, 1.75, 0]); axis = lambda v: A([.06 * np.sin(v * 2), v, .05 * np.sin(v * 1.5)])
    H.limb([A([0, 1.15, 0]), hub, A([.05, 2.3, .03]), A([.02, 2.75, 0])], [.10, .17, .17, .13], 12, .12)
    for i in range(26):                                             # stilt roots, arching out, some fork on the way down
        t = i * 2.39996 + r.normal(0, .12); R_ = r.uniform(.7, 1.0) * (1.2 + .95 * (i % 3) / 2); y0 = 1.25 + .85 * r.random(); d = A([np.cos(t), 0, np.sin(t)]); p = [A([0, y0, 0]) + d * .08, d * R_ * .42 + A([0, y0 * .92, 0]), d * R_ * .80 + A([0, y0 * .52, 0]), d * R_ - A([0, .15, 0])]; H.limb(p, [.060, .050, .042, .034], 8, .14)
        if i % 2:
            s = A([-d[2], 0, d[0]]) * r.choice([-1, 1]); a = p[1] * .5 + p[2] * .5; H.limb([a, a + d * .20 + s * .22 - A([0, .15, 0]), a + d * .38 + s * .40 - A([0, a[1] + .15, 0])], [.034, .030, .024], 7, .14)
    knots = []
    for i in range(6):
        t = 2 * np.pi * i / 6 + .3; e = A([1.0 * np.cos(t), 3.15 + .25 * (i % 2), .95 * np.sin(t)]); H.limb([A([0, 2.35, 0]), A([.4 * np.cos(t), 2.75, .4 * np.sin(t)]), e], [.12, .095, .065], 9, .14); knots.append(e)
    tajuk(H, r, gumpalan(r, (0, 3.75, 0), 2.05, 1.05, 2.0, 17, .80, -.30) + [((0, 3.9, 0), 1.0)], A([0, 3.3, 0]), knots, 78, (.50, .72), rb=(.055, .04, .02), anak=4)
    for i in range(16):
        t = i * 2.4; R_ = r.uniform(1.0, 2.4); q = A([R_ * np.cos(t), r.uniform(2.95, 3.2), R_ * np.sin(t)]); H.bent('Bark', [q + A([0, .55, 0]), q], .006, 4, step=.3); H.turned("Buah", q, A([0, -1., 0]), [(0, 0), (.0, .016), (.05, .020), (.26, .014), (.30, 0)], 8)
    a = np.linspace(0, 2 * np.pi, 65); w = 1 + .03 * np.sin(5 * a) + .02 * np.sin(9 * a); g = A([np.stack([2.75 * t * w * np.cos(a), .10 * (1 - t) ** .8 + .03 * np.sin(5 * a + 9 * t) * t * (1 - t) * 2 + .005, 2.75 * t * w * np.sin(a)], 1) for t in np.linspace(0, 1, 11)]); q = skin(g); fl = q[2][:, 1].mean() < 0; H.put("Lumpur", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[0][:, [0, 2]] / 1.4))
    H.solid("Air", Polygon(np.stack([2.72 * w[:-1] * np.cos(a[:-1]), 2.72 * w[:-1] * np.sin(a[:-1])], 1)), (0, .17, 0), R, B, .05, tex=2.); H.quiet += ["Air"]
    for i in range(14):                                             # breathing roots
        t, d = r.uniform(0, 6.28), r.uniform(1.5, 2.5); H.turned("Bark", (d * np.cos(t), 0, d * np.sin(t)), UP, [(0, .018), (r.uniform(.28, .42), .010), (.43, 0)], 7)
    H.block(-.9, .9, -.9, .9, 4)


@pohon("pohon-beringin", (12.4, 9.6, 11.8), (3.0, 0, 5.6))
def _(H, r):
    rimbun(H, "beringin", TONES((66, 116, 44), (122, 168, 68)), 6); H.M("Gantung", image=image((126, 100, 78), noise(256, (3, .16), (20, .08), seed=6)), rough=1)
    for i in range(16):                                             # a trunk of grown-together strands
        t = 2 * np.pi * i / 16 + r.normal(0, .1); tw = r.uniform(-.5, .5); at = lambda y, R_, k=0.: A([R_ * np.cos(t + tw * k), y, R_ * np.sin(t + tw * k)]); H.limb([at(-.10, r.uniform(1.25, 1.75)), at(.16, .98), at(.75, .62, .3), at(1.8, .46, .7), at(3.0, .56, 1.), at(3.7, .85, 1.1)], [.10, .20, .24, .22, .20, .15], 10, .16)
    H.limb([A([0, 0, 0]), A([.05, 1.6, 0]), A([0, 3.4, 0])], [.62, .48, .50], 14, .25)
    for i in range(13):                                             # buttress roots over the ground
        t = 2 * np.pi * i / 13 + r.normal(0, .12); L_ = r.uniform(1.7, 2.7); d = A([np.cos(t), 0, np.sin(t)]); s = A([-d[2], 0, d[0]]) * r.normal(0, .35); H.limb([d * .55 + A([0, .55, 0]), d * 1.0 + A([0, .14, 0]), d * L_ * .7 + s * .5 + A([0, .04, 0]), d * L_ + s - A([0, .08, 0])], [.17, .13, .08, .03], 9, .16)
    knots = []
    for i in range(10):
        t = 2 * np.pi * i / 10 + .2; R_ = 2.5 + .7 * (i % 2); e = A([R_ * np.cos(t), 5.0 + .5 * (i % 3), R_ * .95 * np.sin(t)]); H.limb([A([.35 * np.cos(t), 3.0, .35 * np.sin(t)]), A([1.2 * np.cos(t), 4.0, 1.15 * np.sin(t)]), e], [.28, .21, .13], 11, .2); knots.append(e)
    knots.append(A([0, 5.8, 0])); H.limb([A([0, 3.2, 0]), A([.1, 4.6, .1]), knots[-1]], [.34, .24, .14], 11, .2); bl = gumpalan(r, (0, 5.9, 0), 4.55, 2.55, 4.3, 34, 1.28, -.32) + gumpalan(r, (0, 5.7, 0), 2.6, 1.9, 2.5, 9, 1.3, -.1); tajuk(H, r, bl, A([0, 5.0, 0]), knots, 50, (.72, 1.0), .60)
    for i in range(26 if P.LIGHT else 110):                         # aerial roots: threads from the crown, some down to the ground
        t = r.uniform(0, 6.28); R_ = r.uniform(1.3, 4.9); o = A([R_ * np.cos(t), 4.7 + .35 * r.random(), R_ * .95 * np.sin(t)]); full = i % 9 == 0 and 1.6 < R_ < 4.2; e = o - A([0, o[1] + .05 if full else r.uniform(.7, 2.6), 0]) + A([r.normal(0, .06), 0, r.normal(0, .06)]); w = r.uniform(.035, .055) if full else r.uniform(.008, .016); H.bent("Gantung", [o, (o + e) / 2 + r.normal(0, .05, 3) * [1, 0, 1], e], [w, w * .9, w * (1.1 if full else .35)], 6 if full else 4, step=.6)
        if full:
            H.block(e[0] - .06, e[0] + .06, e[2] - .06, e[2] + .06, 4)
    tanah(H, r, 2.7, 150); H.block(-.9, .9, -.9, .9, 8)


@pohon("pohon-jati", (6.6, 9.8, 6.6), (2.0, 0, 3.0))
def _(H, r):
    rimbun(H, "jati", TONES((112, 152, 62), (164, 196, 96)), 3); axis = lambda v: A([.09 * np.sin(v * .8), v, .07 * np.sin(v * .7 + 1)]); H.trunk(.27, .17, 4.4, axis, .34, 5, 6, (2, .9)); knots = []; H.limb([axis(4.2), axis(5.6), axis(7.0), axis(8.0)], [.175, .13, .08, .04], 11)
    for i in range(12):
        y = 3.9 + 3.6 * i / 11; t = i * 2.39996; R_ = 1.9 * (1 - .55 * (i / 11) ** 1.6); o = axis(y); e = o + A([R_ * np.cos(t), .85, R_ * np.sin(t)]); H.limb([o, o + A([R_ * .5 * np.cos(t), .22, R_ * .5 * np.sin(t)]), e], [.085, .06, .035], 8, .2); knots.append(e)
    bl = [(k + A([0, .15, 0]), .72) for k in knots] + [(k * [.55, 1, .55] + A([0, .30, 0]), .62) for k in knots[1::2]] + [(axis(8.6), .75), (axis(7.9) + A([.6, 0, .4]), .62)]; tajuk(H, r, bl, A([0, 5.8, 0]), knots + [axis(7.6)], 74, (.70, 1.0), .70, .15, .20, (.045, .035, .02), 3); tanah(H, r, 1.25); H.block(-.32, .32, -.32, .32, 8)


@pohon("pohon-meranti", (8.8, 15.8, 8.8), (3.4, 0, 6.0), (150, 130, 106))
def _(H, r):
    rimbun(H, "meranti", TONES((72, 122, 48), (128, 172, 74)), 8); h = 9.8; axis = lambda v: A([.12 * np.sin(v * .30), v, .10 * np.sin(v * .33 + 1)]); batang(H, h, lambda v, a: .50 - .018 * v + (.95 * np.exp(-v / .75) + .35 * np.exp(-v / 2.2)) * np.clip(np.cos(6 * a + .6) * .8 + .28 * np.sin(4 * a), 0, 1) ** 1.4 + .015 * np.sin(9 * a), axis, (5, .5), 97, np.r_[-.05, .08, .2, .38, .6, .9, 1.25, 1.7, 2.2, 2.9, 3.8, np.linspace(5, h, 5)], "Bark"); top = axis(h - .2); knots = []
    for i in range(9):
        t = 2 * np.pi * i / 9 + .3; R_ = 2.0 + .5 * (i % 2); e = top + A([R_ * np.cos(t), 1.5 + .5 * (i % 3), R_ * np.sin(t)]); H.limb([top - A([0, .3 + .5 * (i % 2), 0]), top + A([.8 * np.cos(t), .55, .8 * np.sin(t)]), e], [.22, .16, .09], 10, .2); knots.append(e)
    knots.append(top + A([0, 2.6, 0])); H.limb([top - A([0, .3, 0]), top + A([.1, 1.2, 0]), knots[-1]], [.30, .20, .10], 11, .2); tajuk(H, r, gumpalan(r, top + A([0, 2.55, 0]), 3.15, 2.0, 3.1, 25, 1.15, -.30) + gumpalan(r, top + A([0, 2.4, 0]), 1.5, 1.4, 1.5, 5, 1.2, 0), top + A([0, 1.7, 0]), knots, 56, (.66, .92), .60, rb=(.08, .06, .03)); tanah(H, r, 2.1, 160); H.block(-.8, .8, -.8, .8, 12)


@pohon("pohon-durian", (7.6, 8.8, 7.6), (2.0, 0, 3.4))
def _(H, r):
    rimbun(H, "durian", TONES((92, 118, 48), (146, 164, 78)), 12); rupa_buah(H, "Buah", (156, 156, 62), (116, 124, 48), rough=.7); H.M("Tangkai", (.20, .17, .09), .9); axis = lambda v: A([.08 * np.sin(v * 1.1), v, .06 * np.sin(v * .9 + 1)]); H.trunk(.34, .28, 2.5, axis, .55, 6, 4); top = axis(2.4); H.limb([top - A([0, .3, 0]), axis(3.6), axis(5.2), axis(6.6)], [.28, .22, .15, .07], 12); knots, arah = [], []
    for i in range(10):
        t = i * 2.39996 + .4; y = 2.6 + 3.2 * i / 9; R_ = 2.25 * (1 - .45 * (i / 9) ** 1.5); o = axis(y); m = o + A([R_ * .5 * np.cos(t), .35, R_ * .5 * np.sin(t)]); e = o + A([R_ * np.cos(t), .95, R_ * np.sin(t)]); H.limb([o, m, e], [.15, .10, .055], 9, .18); knots.append(e); arah.append((o, m, e))
    tajuk(H, r, [(k + A([0, .25, 0]), .98) for k in knots] + [(k * [1.18, 1, 1.18] + A([.3, -.15, .3]) * r.choice([-1, 1]), .8) for k in knots[:6]] + gumpalan(r, (0, 6.3, 0), 1.7, 1.2, 1.7, 9, 1.0, -.2), A([0, 5.0, 0]), knots + [axis(6.4)], 62, (.60, .86), .66, .55, rb=(.06, .045, .02), anak=4)
    for j, (o, m, e) in enumerate(arah[:8]):                       # spiny fruit hanging from the thick branches
        for k in ((.45, .8) if j < 6 else (.6,)):
            p = (o * (1 - k) ** 2 + 2 * k * (1 - k) * m + k * k * e) - A([0, .08, 0]); c = p - A([r.normal(0, .04), .40 + .1 * r.random(), r.normal(0, .04)]); H.bent("Tangkai", [p, c + A([0, .18, 0])], .013, 5, step=.1); s = r.uniform(.85, 1.1); berduri(H, "Buah", c, .145 * s, .195 * s, 170, .028)
    berduri(H, "Buah", (.85, .20, .55), .14, .19, 170, .028, (1, .25, .3)); tanah(H, r, 1.5); H.block(-.4, .4, -.4, .4, 7)


@pohon("pohon-nangka", (5.8, 7.8, 5.8), (1.7, 0, 2.8))
def _(H, r):
    rimbun(H, "nangka", TONES((58, 108, 44), (118, 158, 62)), 15); rupa_buah(H, "Buah", (186, 178, 72), (150, 142, 52), rough=.7); rupa_buah(H, "BuahMuda", (140, 164, 76), (108, 136, 54), rough=.7, seed=4); H.M("Tangkai", (.20, .20, .08), .9); axis = lambda v: A([.10 * np.sin(v * .9), v, .07 * np.sin(v * .8 + 1)]); H.trunk(.24, .19, 3.0, axis, .36, 5, 9); H.limb([axis(2.8), axis(4.2), axis(5.6), axis(6.6)], [.19, .15, .09, .04], 11); knots, arah = [], []
    for i in range(11):
        t = i * 2.39996 + 1; y = 2.5 + 3.4 * i / 10; R_ = 1.65 * (1 - .5 * (i / 10) ** 1.5); o = axis(y); m = o + A([R_ * .5 * np.cos(t), .30, R_ * .5 * np.sin(t)]); e = o + A([R_ * np.cos(t), .90, R_ * np.sin(t)]); H.limb([o, m, e], [.095, .07, .04], 8, .18); knots.append(e); arah.append((o, m, e))
    tajuk(H, r, [(k + A([0, .2, 0]), .80) for k in knots] + [(k * [1.15, 1, 1.15] + A([0, -.25, 0]), .60) for k in knots[:6]] + gumpalan(r, (0, 6.2, 0), 1.0, .95, 1.0, 6, .8, -.1), A([0, 4.8, 0]), knots + [axis(6.2)], 72, (.55, .80), .70, .2, rb=(.045, .035, .02), anak=3)
    def buah(p, d, s, m="Buah"):
        c = p + d * .16 * s + A([0, -.30 * s, 0]); H.bent("Tangkai", [p, p + d * .12 + A([0, .02, 0]), c + A([0, .27 * s, 0])], .018, 6, step=.06); berduri(H, m, c, .145 * s, .27 * s, 320, .010, A([.12 * d[0], 1, .12 * d[2]])); [H.leaves("DaunN", c + A([0, .3 * s, 0]), W3(d + A([0, .6, 0]) + r.normal(0, .5, 3)), A([0, 1, 0]), .16, .07, .3) for _ in range(2)]
    H.M("DaunN", image=blade_picture((58, 108, 44), (118, 158, 62), (170, 186, 100)), rough=.45, double=True)
    for y, t, s, m in ((1.15, .7, 1.15, "Buah"), (1.75, 2.9, 1.0, "Buah"), (2.0, 5.2, .9, "BuahMuda"), (2.45, 1.6, 1.05, "Buah"), (1.4, 4.2, .7, "BuahMuda"), (2.9, 3.8, .85, "Buah")):
        d = A([np.sin(t), 0, np.cos(t)]); buah(axis(y) + d * .20, d, s, m)
    for j in (1, 3, 4, 6):
        o, m, e = arah[j]; buah(m - A([0, .06, 0]), W3((m - o) * [1, 0, 1]) * .3, .72, "Buah" if j % 2 else "BuahMuda")
    tanah(H, r, 1.2); H.block(-.3, .3, -.3, .3, 6)


# --- papaya and bamboo ------------------------------------------------------------------------------------------------------------------
def daun_pepaya(tone, n=512, seed=1):
    """A great leaf with seven cut lobes, its stalk joining at the middle."""
    r = np.random.default_rng(seed); N = 2 * n; im = Image.new("RGBA", (N, N), (*tone[0], 0)); d = ImageDraw.Draw(im); c = A([N / 2, N * .60]); mc = lambda k: tuple(int(v) for v in A(tone[0]) + (A(tone[1]) - A(tone[0])) * k) + (255,)
    for t, l in ((0, .56), (.72, .52), (-.72, .52), (1.45, .45), (-1.45, .45), (2.25, .38), (-2.25, .38)):
        u, v = A([np.sin(t), -np.cos(t)]), A([np.cos(t), np.sin(t)]); L_ = N * l; col = mc(r.uniform(.3, .7)); s = np.linspace(0, 1, 40); w = L_ * (.10 + .20 * np.sin(np.pi * np.clip(s * 1.05, 0, 1)) ** .8) * (.55 + .45 * np.abs(np.sin(s * np.pi * 3.2 + .4)) ** .7) * (1 - s ** 5); q = lambda e: [tuple(c + u * L_ * (a + .06 * np.sin(a * 14)) + v * e * b) for a, b in zip(s, w)]
        d.polygon(q(1) + q(-1)[::-1], fill=col); d.polygon(q(0) + q(-1)[::-1], fill=tuple(int(x * .86) for x in col[:3]) + (255,)); d.line([tuple(c), tuple(c + u * L_ * .93)], fill=(186, 204, 116, 255), width=11)
        for k in (.25, .42, .58, .74):
            m = c + u * L_ * k; [d.line([tuple(m), tuple(m + (u * .8 + v * e) * L_ * .16)], fill=(160, 186, 96, 255), width=5) for e in (-1, 1)]
    return im.resize((n, n), Image.LANCZOS)


@pohon("pohon-pepaya", (3.4, 4.9, 3.4), (1.2, 0, 1.7))
def _(H, r):
    n = 512; t3 = TONES((78, 132, 48), (140, 184, 78)); im = Image.new("RGBA", (2 * n, 2 * n)); [im.paste(daun_pepaya(t3[min(k, 2) if k < 3 else 0], n, k), ((k % 2) * n, (k // 2) * n)) for k in range(4)]; H.M("Leaves", image=im.resize((n, n), Image.LANCZOS) if P.LIGHT else im, rough=.6); H.B.g.g["materials"][H.B.mats["Leaves"]].update(alphaMode="MASK", alphaCutoff=.4); H.quiet += ["Leaves"]; H.cards = []
    cincin(H, (170, 162, 134), (120, 116, 92), rings=5); rupa_buah(H, "Buah", (244, 168, 48), (226, 126, 34), rough=.35); rupa_buah(H, "BuahMuda", (120, 158, 60), (168, 176, 66), rough=.35, seed=2); H.M("Tangkai", (.42, .52, .20), .5); h = 3.35; axis = lambda v: A([.07 * np.sin(v * .9), v, .05 * np.sin(v * .8)]); batang(H, h, lambda v, a: .105 - .012 * v + .07 * np.exp(-v / .2) + .004 * np.sin(4 * a), axis, (2, 1.4), 21, np.r_[-.05, .08, .2, .4, np.linspace(.7, h, 9)]); top = axis(h)
    for i in range(24):
        t = i * 2.39996; k = i / 23; d = A([np.sin(t), 0, np.cos(t)]); L_ = .55 + .55 * min(1, k * 1.8); rise = 1.25 - 1.35 * k; o = top + A([0, .10 - .42 * k, 0]) + d * .05; e = o + (d * np.cos(rise) + A([0, np.sin(rise), 0])) * L_; H.bent("Tangkai", [o, (o + e) / 2 + A([0, .06, 0]), e], [.017, .013, .010], 6, step=.2); g = W3(d + A([0, -.30 - .35 * k, 0])); l = r.uniform(.78, 1.0) * (.62 + .38 * min(1, k * 2.4)); up = W3(A([0, 1., 0]) + d * .5); H.card(e - g * l * .40, g, up, l, l, W3(up + d * .2), 0 if k < .5 else 1 if k < .85 else 2, .34)
    for i in range(26):
        t = i * 2.39996; k = i / 25; d = A([np.sin(t), 0, np.cos(t)]); y = -.22 - .75 * k; s = .62 + .38 * k; c = axis(h + y) + d * (.085 + .078 * s); telur(H, "Buah" if k > .72 else "BuahMuda", c, .070 * s, .125 * s, 0, 10, 14, A([.25 * d[0], 1, .25 * d[2]])); H.bent("Tangkai", [axis(h + y + .12 * s) + d * .07, c + A([0, .11 * s, 0])], .010, 5, step=.1)
    tanah(H, r, .9); H.block(-.16, .16, -.16, .16, 4)


@pohon("rumpun-bambu", (6.0, 8.6, 6.0), (2.2, 0, 3.0))
def _(H, r):
    n = 512; y, x = np.mgrid[:n, :n] / n; q = np.minimum(y % .25, .25 - y % .25) / .25; ink = noise(n, (30, .10), (3, .05), seed=5); c = lambda a, b: Image.fromarray(((A(a, float) * (1 + ink)[..., None]) * (1 - np.exp(-(q / .045) ** 2)[..., None]) + A(b, float) * np.exp(-(q / .045) ** 2)[..., None]).clip(0, 255).astype(np.uint8)); H.M("Buluh", image=c((106, 146, 58), (196, 196, 140)), rough=.45); H.M("BuluhTua", image=c((160, 158, 74), (214, 204, 150)), rough=.5); H.M("DaunB", image=blade_picture((74, 122, 44), (144, 184, 78), (190, 206, 120), 2), rough=.55, double=True); H.M("DaunB2", image=blade_picture((52, 94, 36), (104, 146, 56), (150, 170, 90), 2), rough=.6, double=True); H.quiet += ["DaunB", "DaunB2"]; O, D, U, Ls = [], [], [], []
    for i in range(34):
        t = i * 2.39996; rr = .10 + .80 * np.sqrt(i / 33); o = A([rr * np.cos(t), -.05, rr * np.sin(t)]); d = A([np.cos(t + r.normal(0, .3)), 0, np.sin(t + r.normal(0, .3))]); h = r.uniform(5.2, 8.2); lean = r.uniform(.5, 1.5) * (.4 + rr); at = lambda s: o + A([0, h * s * (1 - .10 * lean * s ** 2), 0]) + d * lean * 1.05 * s ** 2.4; w = r.uniform(.032, .052); s = np.linspace(0, 1, 7 if P.LIGHT else 23); a = np.linspace(0, 2 * np.pi, 8); rows = [at(k) + w * (1 - .82 * k ** 1.6) * (1.0 if P.LIGHT or j % 1 else 1) * np.stack([np.cos(a), 0 * a, np.sin(a)], 1) for j, k in enumerate(s)]
        g = A(rows); sk = skin(g); mid = np.repeat(g[:, :-1].mean(1), 8, 0); fl = (sk[2] * (sk[0] - mid)).sum(1).mean() < 0; H.put("Buluh" if i % 4 else "BuluhTua", turn_in(sk[0], sk[1][:, ::-1] if fl else sk[1], -sk[2] if fl else sk[2], np.stack([np.tile(a / 6.283, len(s)), np.repeat(s * h / 1.45, 8)], 1)))
        for k in np.linspace(.30, 1, 17):                             # side shoots with fans of narrow leaves
            for e in range(2 if k > .45 else 1):
                b = r.uniform(0, 6.28); l = r.uniform(.45, 1.05) * (1.1 - .5 * k); p = at(k); z = p + A([np.cos(b), r.uniform(.05, .5), np.sin(b)]) * l; None if P.LIGHT else H.bent("Buluh", [p, (p + z) / 2 + A([0, .08, 0]), z], .006, 3, step=.6)
                for j in range(4 if P.LIGHT else 11):
                    f_ = r.random(); q_ = p + (z - p) * (.35 + .65 * f_); O.append(q_); D.append(W3((z - p) * [1, .2, 1] + r.normal(0, .35, 3) * l + A([0, -.25, 0]))); U.append(A([0, 1, 0]) + r.normal(0, .3, 3)); Ls.append(r.uniform(.20, .36) * (1.8 if P.LIGHT else 1))
    O, D, U, Ls = A(O), A(D), A(U), A(Ls); m = r.random(len(O)) < .62; [H.leaves(k, O[s_], D[s_], U[s_], Ls[s_], Ls[s_] * .15, .55, .3, .32) for k, s_ in (("DaunB", m), ("DaunB2", ~m))]
    for i in range(6):                                              # young shoots
        t = i * 1.1; H.turned("BuluhTua", (1.05 * np.cos(t), 0, 1.05 * np.sin(t)), UP, [(0, .06), (.2, .055), (.45 + .1 * (i % 3), .012), (.5 + .1 * (i % 3), 0)], 10)
    tanah(H, r, 1.6, 150); H.block(-.9, .9, -.9, .9, 7)


if __name__ == "__main__":
    P.LIGHT = "--ringan" in sys.argv
    for n_ in [a for a in sys.argv[2:] if a != "--ringan"] or ALL:
        ALL[n_](sys.argv[1])
