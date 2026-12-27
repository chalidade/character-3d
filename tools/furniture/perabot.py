"""Household things from the prop sheet: fan, mattress, door, rice cooker, bench, chair. python3 perabot.py out-folder [name...]

Metres, x to the right, y up, z towards the viewer. Parts that move are nodes of their own: `Blades` and `Head` of the fan,
`Leaf` of the door, `Lid` of the rice cooker. src/furniture.js moves them.
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from shapely.geometry import box as rect
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "building"))
from build import House, noise, turn_in
from shape import Mesh, lathe, loft, tube, unit

FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
RNG = np.random.default_rng(11)
f = lambda a: np.stack([-np.atleast_2d(a)[:, 2], -np.atleast_2d(a)[:, 1], np.atleast_2d(a)[:, 0]], 1)     # to the axes of the vehicle tools


def wood(rgb, n=512, seed=3):
    """Boards seen flat: the grain runs up the picture."""
    r = np.random.default_rng(seed); y, x = np.mgrid[:n, :n] / n
    warp = gaussian_filter(r.standard_normal((n, n)), (70, 24), mode="wrap"); warp /= warp.std()
    rings = np.sin(2 * np.pi * (x * 7 + .16 * warp)) * .5 + np.sin(2 * np.pi * (x * 17 + .30 * warp)) * .3
    fine = gaussian_filter(r.standard_normal((n, n)), (26, .7), mode="wrap"); fine /= fine.std()
    pore = np.clip(gaussian_filter(r.standard_normal((n, n)), (9, .5), mode="wrap") / .12 - 1.2, 0, 3)
    shade = .075 * rings + .065 * fine - .06 * pore
    c = np.array(rgb, float) * (1 + shade[..., None] * [1, 1.1, 1.25])
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))


def bar(s, r, grid=.12, bend=1):
    """A block of size s with edges rounded by r, as triangles with corners of their own. Returns points, corner normals and which way each corner's side faces."""
    s = np.asarray(s, float) / 2; r = min(r, s.min() * .8); q = s - r; P, N, K = [], [], []
    for k in range(3):
        a, b = (k + 1) % 3, (k + 2) % 3; lines = []
        for i in (a, b):
            e = q[i] + r * np.tan(np.linspace(0, np.pi / 4, bend + 1)[1:]); lines.append(np.r_[-e[::-1], np.linspace(-q[i], q[i], max(2, int(np.ceil(2 * q[i] / grid)) + 1)), e])
        A, B = np.meshgrid(*lines, indexing="ij"); m, n = A.shape; i, j = (v.ravel() for v in np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij")); c = i * n + j
        t = np.vstack([np.stack([c, c + n, c + n + 1], 1), np.stack([c, c + n + 1, c + 1], 1)])
        for side in (1, -1):
            p = np.zeros((m * n, 3)); p[:, a], p[:, b], p[:, k] = A.ravel(), B.ravel(), side * s[k]; inner = np.clip(p, -q, q); d = unit(p - inner)
            v = (t if side > 0 else t[:, ::-1]).ravel(); P.append((inner + d * r)[v]); N.append(d[v]); K.append(np.full(len(v), k))
    return np.vstack(P), np.vstack(N), np.concatenate(K)


class Thing(House):
    def plank(self, x0, x1, y0, y1, z0, z1, along="y", mat="Wood", bevel=.005, tex=.42, node="Building"):
        """A bevelled bar of wood with the grain along one axis."""
        c, s = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]), np.array([x1 - x0, y1 - y0, z1 - z0])
        p, n, side = bar(s, bevel); k = "xyz".index(along); a, b = (i for i in range(3) if i != k)
        u, v = p[np.arange(len(p)), np.where(side == a, b, a)], p[:, k]; o = RNG.uniform(0, 1, 2); end = side == k
        u, v = np.where(end, p[:, a], u), np.where(end, p[:, b] * .3, v)
        self.put(mat, turn_in(p + c, np.arange(len(p)).reshape(-1, 3), n, np.stack([u, v], 1) / tex + o), node=node)

    def turned(self, mat, at, axis, profile, seg=40, node="Building", sharp=35, arc=1, half=0):
        """profile: (along the axis, radius)."""
        self.put(mat, lathe(profile, f(at)[0], f(axis)[0], seg, sharp, arc=arc), node=node)

    def bent(self, mat, path, r, seg=8, node="Building", flat=1, up=None, step=.02):
        self.put(mat, tube(f(np.array(path, float)), r, seg, flat, None if up is None else f(up)[0], step=step), node=node)

    def soft(self, mat, c, s, r, tex=1., node="Building"):
        """A box with round edges and a picture that runs over all its sides, `tex` metres wide."""
        p, n, k = bar(s, r, .1, 3); uv = np.where((k == 1)[:, None], p[:, [0, 2]], np.where((k == 0)[:, None], p[:, [2, 1]], p[:, [0, 1]]))
        self.put(mat, turn_in(p + c, np.arange(len(p)).reshape(-1, 3), n, uv / tex + .5), node=node)

    def label(self, name, im, at, w, h, tilt=0, node="Building", rough=.5):
        """A picture on a small flat plate facing z, its middle at `at`. tilt: leaning back."""
        self.M(name, image=im, rough=rough); up = np.array([0, np.cos(tilt), -np.sin(tilt)]); n = np.array([0, np.sin(tilt), np.cos(tilt)]); x = np.array([1., 0, 0]); at = np.array(at, float)
        p = [at - x * w / 2 - up * h / 2, at + x * w / 2 - up * h / 2, at + x * w / 2 + up * h / 2, at - x * w / 2 + up * h / 2]
        self.put(name, turn_in(np.array(p), [(0, 1, 2), (0, 2, 3)], np.tile(n, (4, 1)), [(.002, .002), (.998, .002), (.998, .998), (.002, .998)]), node=node)

    def save(self, path, extras, reach):                            # a lid is drawn shut, but must not leave what is under it black
        self.B.save(path, extras, shade=lambda n: not n.startswith("Lid"), reach=reach)

    def pivot(self, name, at, parent=None, **extras):
        self.B.node(name, f(np.array(at, float))[0], parent, extras=extras or None)


def text(word, size, colour):
    t = ImageFont.truetype(FONT, size); b = t.getbbox(word); im = Image.new("RGBA", (b[2] - b[0] + 12, b[3] - b[1] + 12), (*colour, 0)); ImageDraw.Draw(im).text((6 - b[0], 6 - b[1]), word, (*colour, 255), t); return im


def kipas(out):
    """Standing fan with a round cage."""
    H = Thing(); M = H.M; Z, Y = (0, 0, 1), (0, 1, 0)
    M("White", (.80, .80, .78), .35, coat=.3); M("Teal", (.055, .20, .28), .35, coat=.3); M("Blade", (.07, .26, .36), .25, alpha=.92, double=True); M("Wire", (.78, .79, .80), .3, .3); M("Dark", (.05, .06, .07), .5)
    cy, R = 1.02, .232
    # foot with four shallow bays
    a = np.linspace(0, 2 * np.pi, 97); rows = []
    for t, y in ((0, .058), (.16, .060), (.30, .052), (.42, .040), (.62, .036), (.80, .034), (.93, .026), (1, .010), (1, 0)):
        bay = .013 * np.exp(-((t - .60) / .17) ** 2) * np.clip(np.cos(a * 4) * 1.6 + .5, 0, 1)
        rows.append(np.stack([.205 * t * np.sin(a), y - bay, .205 * t * np.cos(a)], 1))
    m = loft([f(r) for r in np.array(rows).transpose(1, 0, 2)]); H.put("Teal", m if m.n[:, 1].mean() < 0 else Mesh(m.p, m.t[:, ::-1], -m.n, m.uv))
    H.turned("White", (0, 0, 0), Y, [(.055, .0), (.055, .050), (.075, .044), (.12, .036), (.40, .025), (.42, .024)]); H.turned("Teal", (0, 0, 0), Y, [(.415, .0), (.415, .029), (.425, .032), (.475, .031), (.485, .027), (.485, 0)])
    # the control column, wider in the middle
    y = np.linspace(.485, .86, 24); w = np.interp(y, [.485, .53, .66, .76, .82, .86], [.020, .026, .038, .034, .024, .021]); q = np.linspace(0, 2 * np.pi, 33)
    ring = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .8, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .8
    m = loft([f(np.stack([ring[0] * k, 0 * q + h, ring[1] * k * .82], 1)) for h, k in zip(y, w)]); H.put("White", m if (m.n * (m.p - [0, 0, 0]))[:, [0, 2]].sum() > 0 else Mesh(m.p, m.t[:, ::-1], -m.n, m.uv))
    q = np.linspace(-1, 1, 13); y = np.linspace(.545, .80, 20); hw = .72 * np.interp(y, [.53, .56, .66, .77, .80], [.0, .55, 1, .72, .15])
    face = lambda x, h, up: np.stack([x, 0 * x + h, np.interp(h, [.485, .53, .66, .76, .82, .86], [.020, .026, .038, .034, .024, .021]) * .82 * (1 - np.clip(np.abs(x) / np.interp(h, [.485, .53, .66, .76, .82, .86], [.020, .026, .038, .034, .024, .021]), 0, .98) ** 2.5) ** .4 + up], 1)
    m = loft([f(face(q * np.interp(h, [.485, .53, .66, .76, .82, .86], [.020, .026, .038, .034, .024, .021]) * k, h, .0015)) for h, k in zip(y, hw)]); H.put("Teal", m if m.n[:, 0].mean() < 0 else Mesh(m.p, m.t[:, ::-1], -m.n, m.uv))
    H.turned("White", (0, .742, .024), Z, [(0, .013), (.012, .012), (.014, .0)], 24)
    for h in (.698, .672, .646, .620):
        H.turned("White", (0, h, .030), Z, [(0, .0065), (.006, .006), (.007, 0)], 16)
    # neck, motor, cage and blades turn together from side to side
    H.pivot("Head", (0, .87, 0)); n = "Head"
    H.turned("White", (0, .845, 0), Y, [(0, 0), (0, .021), (.03, .022), (.07, .020), (.10, .02)], 24, n); H.soft("White", (0, .945, -.035), (.040, .10, .060), .012, node=n)
    H.turned("White", (0, cy, -.045), Z, [(-.115, 0), (-.115, .030), (-.105, .046), (-.06, .058), (.0, .062), (.035, .060), (.04, .05), (.04, 0)], 36, n); H.turned("Dark", (0, cy, -.162), Z, [(-.012, 0), (-.012, .010), (.004, .012)], 16, n)
    H.turned("White", (0, cy + .058, -.09), Y, [(0, .007), (.022, .007), (.026, .009), (.034, .009), (.036, 0)], 16, n)
    ringed = lambda r, z, t, s=72: H.put("Wire", lathe([(z + t * np.cos(k), r + t * np.sin(k)) for k in np.linspace(0, 2 * np.pi, 7)[::-1]], f((0, cy, 0))[0], f(Z)[0], s, 80), node=n)
    ringed(R, .028, .0052); ringed(R, .018, .0045); ringed(.062, .100, .003, 40); ringed(.150, .083, .0016, 60); ringed(.150, -.030, .0016, 60)
    r = np.linspace(.060, R, 6)
    for i in range(96):                                              # front wires bow outwards, back wires inwards
        k = 2 * np.pi * i / 96; z = .100 - .072 * ((r - .06) / (R - .06)) ** 2.6; H.bent("Wire", np.stack([r * np.sin(k), cy + r * np.cos(k), z], 1), .0011, 4, n, step=.06)
        if i % 4 != 3:
            z = -.036 + .054 * ((r - .06) / (R - .06)) ** 2.6; H.bent("Wire", np.stack([r * np.sin(k), cy + r * np.cos(k), z], 1), .0011, 4, n, step=.06)
    H.turned("Teal", (0, cy, 0), Z, [(.092, .064), (.104, .063), (.109, .057), (.111, .0)], 40, n)
    im = text("SEJUK", 90, (235, 240, 240)); h = .016; H.label("Brand", im, (0, cy, .1118), h * im.width / im.height, h, node=n)
    H.pivot("Blades", (0, cy, .035), "Head", spin=26); n = "Blades"
    H.turned("Teal", (0, cy, .035), Z, [(-.025, 0), (-.025, .040), (.016, .042), (.028, .034), (.032, 0)], 32, n)
    for i in range(3):
        rows = []
        for t in np.linspace(0, 1, 13):                             # a broad round petal, twisted
            r_ = .034 + .172 * t; half = (.30 + .52 * np.sin(np.pi * min(t * .62 + .16, 1)) ** 1.2) * (1 - max(t - .80, 0) ** 2 * 14); k = np.linspace(-half, half, 11) + .30 * t + i * 2 * np.pi / 3
            tw = np.linspace(-1, 1, 11) * (.026 - .010 * t)
            rows.append(f(np.stack([r_ * np.sin(k), cy + r_ * np.cos(k), .035 + tw - .010 * np.linspace(-1, 1, 11) ** 2], 1)))
        H.put("Blade", loft(rows), node=n)
    H.save(out, dict(name="kipas-angin", kind="furniture", size=[.47, 1.26, .42], blocks=[[-.2, .2, -.2, .2, 1.2]], use=dict(on="Nyalakan", off="Matikan"), swing=.7, stand=[.75, 0, .5]), .3)


def cek(n=512):
    """Black cotton with a grey check: four squares each way."""
    y, x = np.mgrid[:n, :n]; s = n // 4; u, v = x % s, y % s
    line = lambda a: np.exp(-((a - s / 2) / 3.2) ** 4)
    weave = .10 * np.sin(x * np.pi / 2) * np.sin(y * np.pi / 2)
    a = np.array([30, 31, 33.]) * (1 + .5 * noise(n, (30, .05), (1, .08), seed=21) + weave)[..., None]
    k = (np.maximum(line(u), line(v)) * (.86 + .1 * noise(n, (2, 1), seed=22) * .3))[..., None]
    return Image.fromarray(np.clip(a * (1 - k) + np.array([168, 168, 166]) * k, 0, 255).astype(np.uint8))


def kasur(out):
    """Thin foam mattress in a checked cover, with a pillow."""
    H = Thing(); H.M("Cek", image=cek(), rough=.95); H.M("Piping", (.02, .02, .022), .9)
    W, L, T = .90, 1.95, .16; r = .035
    H.soft("Cek", (0, T / 2, 0), (W, T, L), r, .44)
    for y in (r * .55, T - r * .35):
        k = np.linspace(0, 2 * np.pi, 97); c = r - .006; sx, sz = W / 2 - r, L / 2 - r
        cx, cz = np.cos(k), np.sin(k); path = np.stack([np.sign(cx) * sx * (np.abs(cx) > 1e-9) + c * cx, 0 * k + y, np.sign(cz) * sz * (np.abs(cz) > 1e-9) + c * cz], 1)
        H.bent("Piping", path, .0045, 6, step=.04)
    # pillow: two pinched sheets
    n = 25; g = np.linspace(-1, 1, n); X, Z = np.meshgrid(g, g, indexing="ij"); puff = np.clip((1 - X ** 4) * (1 - Z ** 4), 0, 1) ** .42
    w, d = .33, .22
    sx, sz = w * X * (1 - .07 * (1 - Z ** 2)) , d * Z * (1 - .09 * (1 - X ** 2)); fold = .006 * np.sin(6 * X + 3 * Z) * puff + .010 * np.exp(-((np.abs(X) - .85) / .12) ** 2) * np.sin(16 * Z) * puff
    tilt = .16; c = np.array([.05, T + .055, -L / 2 + .30]); turn = .10
    def place(y):
        p = np.stack([sx, y, sz], -1).reshape(-1, 3); a = np.array([[1, 0, 0], [0, np.cos(tilt), -np.sin(tilt)], [0, np.sin(tilt), np.cos(tilt)]]); b = np.array([[np.cos(turn), 0, np.sin(turn)], [0, 1, 0], [-np.sin(turn), 0, np.cos(turn)]])
        q = p @ a.T @ b.T + c; q[:, 1] = np.maximum(q[:, 1], T + .002); return q.reshape(n, n, 3)
    for s, h in ((1, .085), (-1, .050)):
        m = loft([f(r_) for r_ in place(s * h * puff + fold)]); m = m if m.n[:, 1].mean() * s < 0 else Mesh(m.p, m.t[:, ::-1], -m.n, m.uv)
        m.uv = np.stack([sx.ravel(), sz.ravel()], 1) / .44; H.put("Cek", m)
    e = place(0 * X); rim = np.vstack([e[:, 0], e[-1, 1:], e[::-1, -1][1:], e[0, ::-1][1:]]); H.bent("Piping", rim, .004, 6, step=.03)
    H.save(out, dict(name="kasur-busa", kind="furniture", size=[W, .36, L], blocks=[[-W / 2, W / 2, -L / 2, L / 2, T]], stand=[.95, 0, .6]), .3)


def pintu(out):
    """Panelled door in its frame, brass lever handle on both sides."""
    H = Thing(); H.M("Wood", image=wood((168, 103, 54)), rough=.55); H.M("Panel", image=wood((158, 94, 48), seed=5), rough=.5); H.M("Brass", (.62, .46, .17), .28, .9); H.M("Dark", (.03, .025, .02), .6)
    w, h, g, fw, fd = .82, 2.05, .004, .075, .13; x0 = -w / 2
    for s in (-1, 1):
        a, b = sorted((s * (w / 2 + g), s * (w / 2 + g + fw))); H.plank(a, b, 0, h + g + fw, -fd / 2, fd / 2); a, b = sorted((s * (w / 2 - .012), s * (w / 2 + g + .01))); H.plank(a, b, 0, h + .012, -fd / 2 + .01, -.024, bevel=.003)
        for z in (-1, 1):                                          # casing
            a, b = sorted((s * (w / 2 + g + .012), s * (w / 2 + g + .092))); c, d = sorted((z * fd / 2, z * (fd / 2 + .014))); H.plank(a, b, 0, h + g + .092, c, d, bevel=.005)
    H.plank(-w / 2 - g, w / 2 + g, h + g, h + g + fw, -fd / 2, fd / 2, "x"); H.plank(-w / 2, w / 2, h - .012, h + g + .01, -fd / 2 + .01, -.024, "x", bevel=.003)
    for z in (-1, 1):
        c, d = sorted((z * fd / 2, z * (fd / 2 + .014))); H.plank(-w / 2 - g - .012, w / 2 + g + .012, h + g + .012, h + g + .092, c, d, "x")
    zc = .0; t = .020; H.pivot("Leaf", (x0, 0, zc), openAngle=-1.75); n = "Leaf"; st = .115; b = .006
    P = lambda *q, along="y", mat="Wood", bevel=.003: H.plank(*q, along, mat, bevel, node=n)
    P(x0, x0 + st, b, h, -t, t); P(-x0 - st, -x0, b, h, -t, t)
    rails = [(b, .22), (.86, .98), (h - .125, h)]
    for r in rails:
        P(x0 + st, -x0 - st, *r, -t, t, along="x")
    for y0, y1 in ((.22, .86), (.98, h - .125)):
        a, c = x0 + st, -x0 - st; P(a, c, y0, y1, -.007, .007, mat="Panel", bevel=.001)
        for s in (-1, 1):                                          # moulding and the raised field
            z = lambda p, q: sorted((s * p, s * q)); m = .018
            P(a, a + m, y0, y1, *z(.006, .017), bevel=.006); P(c - m, c, y0, y1, *z(.006, .017), bevel=.006); P(a + m, c - m, y0, y0 + m, *z(.006, .017), along="x", bevel=.006); P(a + m, c - m, y1 - m, y1, *z(.006, .017), along="x", bevel=.006)
            P(a + .055, c - .055, y0 + .055, y1 - .055, *z(.005, .0145), mat="Panel", bevel=.007)
    hx, hy = -x0 - .055, 1.0
    for s in (-1, 1):
        k = np.linspace(0, 2 * np.pi, 33); o = np.stack([np.cos(k) * .019, np.sin(k) * .019 + np.where(np.sin(k) >= 0, .085, -.085)], 1)
        H.sheet("Brass", rect(-.0001, -.085, .0001, .085).buffer(.019), (hx, hy - .02, s * (t + .005)), (s, 0, 0), (0, 1, 0), 1, .2, n)
        for i in range(32):                                        # the plate's edge
            (a0, b0), (a1, b1) = o[i], o[i + 1]; p = np.array([[hx + a0, hy - .02 + b0, s * t], [hx + a1, hy - .02 + b1, s * t], [hx + a1, hy - .02 + b1, s * (t + .005)], [hx + a0, hy - .02 + b0, s * (t + .005)]]); nn = np.array([np.cos((k[i] + k[i + 1]) / 2), np.sin((k[i] + k[i + 1]) / 2), 0])
            H.put("Brass", turn_in(p, [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], np.tile(nn, (4, 1)), np.zeros((4, 2))), node=n)
        H.turned("Brass", (hx, hy + .02, s * (t + .004)), (0, 0, s), [(0, .015), (.006, .013), (.012, .009), (.036, .008)], 20, n)
        H.bent("Brass", [(hx, hy + .02, s * (t + .032)), (hx - .004, hy + .02, s * (t + .046)), (hx - .022, hy + .021, s * (t + .052)), (hx - .065, hy + .016, s * (t + .052)), (hx - .095, hy + .021, s * (t + .051)), (hx - .115, hy + .028, s * (t + .049))], [.0085, .009, .009, .0075, .007, .006], 12, n, step=.006)
        H.turned("Dark", (hx, hy - .055, s * (t + .0045)), (0, 0, s), [(0, .0055), (.0012, .0055), (.0012, 0)], 14, n); H.plank(hx - .002, hx + .002, hy - .075, hy - .056, *sorted((s * (t + .004), s * (t + .0062))), mat="Dark", bevel=.0005, node=n)
    for y in (.22, 1.05, 1.82):
        H.turned("Brass", (x0 - .001, y, t + .004), (0, 1, 0), [(0, 0), (0, .006), (.09, .006), (.09, 0)], 12)
    o = w / 2 + g + fw + .02; H.save(out, dict(name="pintu-kayu", kind="furniture", size=[2 * o, h + .1, fd + .03], blocks=[[-o, -w / 2 - g, -.08, .08, 2.1], [w / 2 + g, o, -.08, .08, 2.1]], shut=[-w / 2, w / 2, -.03, .03, 2.05], use=dict(on="Buka pintu", off="Tutup pintu"), stand=[.2, 0, 1.1]), .3)


def bunga(w=2048, h=512):
    """Silver with white flowers and curling stems, as printed on the body."""
    k = 2; im = Image.new("RGB", (w * k // 2, h * k // 2), (182, 182, 190)); W, H_ = im.size; d = ImageDraw.Draw(im); r = np.random.default_rng(8); white = (246, 246, 250)
    def at(fn, x, *a):                                             # drawn again past the seam
        for o in (-W, 0, W): fn(x + o, *a)
    def flower(x, y, s, a):
        for i in range(6):
            t = a + i * np.pi / 3; l = s * (1 if i % 2 else .82); p = [(x + np.cos(t) * l * u - np.sin(t) * v * s, y + np.sin(t) * l * u + np.cos(t) * v * s) for u, v in ((.10, 0), (.40, .17), (.70, .12), (1, 0), (.70, -.12), (.40, -.17))]
            d.polygon(p, fill=white)
        d.ellipse((x - s * .13, y - s * .13, x + s * .13, y + s * .13), fill=(182, 182, 190))
    def curl(x, y, s, a, turn):
        t = np.linspace(0, 1, 40); an = a + turn * 4.6 * t ** 1.4; st = np.stack([np.cos(an), np.sin(an)], 1) * s / 40 * 2.2; p = np.array([x, y]) + np.cumsum(st, 0); d.line([tuple(q) for q in p], fill=white, width=4, joint="curve")
        for i in (10, 18, 26):
            q, n = p[i], np.array([-np.sin(an[i]), np.cos(an[i])]) * turn; e = q - n * s * .20; m = (q + e) / 2 + np.array([np.cos(an[i]), np.sin(an[i])]) * s * .07; d.polygon([tuple(q), tuple(m), tuple(e), tuple((q + e) / 2)], fill=white)
    spots = []
    for _ in range(4000):
        x, y, s = r.uniform(0, W), r.uniform(20, H_ - 20), r.choice([30, 42, 58, 72], p=[.4, .3, .2, .1])
        if all(np.hypot(min(abs(x - a), W - abs(x - a)), y - b) > (s + c) * 1.02 for a, b, c in spots):
            spots.append((x, y, s)); at(flower, x, y, s, r.uniform(0, 6))
            if s > 36: at(curl, x + s * .5, y + s * .5, s * 1.5, r.uniform(0, 6), r.choice([-1, 1]))
    return im


def rice(out):
    """Rice cooker: a flowered body, white lid with a handle, a panel with two lamps and a lever. The lid opens."""
    H = Thing(); M = H.M; Y = (0, 1, 0); M("White", (.80, .78, .73), .3, coat=.4); M("Bunga", image=bunga(), rough=.32); M("Pot", (.50, .51, .53), .3, .9); M("Nasi", (.86, .85, .80), .95); M("Black", (.03, .03, .035), .4); M("Grey", (.45, .46, .50), .4)
    M("Merah", (.55, .02, .02), .3, glow=(.35, .01, .01)); M("Kuning", (.75, .35, .02), .3, glow=(.30, .13, .0)); R = .138
    H.turned("White", (0, 0, 0), Y, [(.016, 0), (.016, .100), (.022, .118), (.040, .134), (.052, .141), (.058, R + .001)], 64); H.turned("Bunga", (0, 0, 0), Y, [(.057, R), (.187, R)], 64)
    for x in (-1, 1):
        for z in (-1, 1):
            H.soft("White", (x * .070, .009, z * .070), (.045, .020, .034), .006)
    H.turned("White", (0, 0, 0), Y, [(.186, R), (.187, .143), (.200, .1435), (.202, .140), (.202, .122)], 64); H.turned("Pot", (0, 0, 0), Y, [(.202, .123), (.205, .124), (.205, .117), (.09, .114), (.075, .10), (.07, 0)], 48)
    H.turned("Nasi", (0, 0, 0), Y, [(.140, .116), (.150, .09), (.154, .05), (.156, 0)], 40)
    g = np.random.default_rng(4)
    for _ in range(260):                                           # grains on top
        r_, a = .108 * np.sqrt(g.uniform()), g.uniform(0, 6.28); d = g.uniform(0, 6.28); o = np.array([r_ * np.sin(a), np.interp(r_, [0, .05, .09, .116], [.157, .155, .151, .142]), r_ * np.cos(a)]); e = np.array([np.sin(d), g.uniform(-.2, .3), np.cos(d)]) * .0045
        H.bent("Nasi", [o - e, o, o + e], [.0008, .0017, .0008], 5, step=.005)
    n = "Lid"; hz = -.140; M("LidWhite", (.80, .78, .73), .3, coat=.4); M("LidPot", (.50, .51, .53), .3, .9); H.pivot(n, (0, .206, hz), openAngle=-1.25)
    H.turned("LidWhite", (0, 0, 0), Y, [(.206, 0), (.206, .143), (.210, .1455), (.226, .1455), (.236, .141), (.254, .118), (.262, .085), (.265, .04), (.266, 0)], 64, n); H.turned("LidPot", (0, 0, 0), Y, [(.200, 0), (.200, .108), (.2055, .110)], 48, n)
    H.turned("Grey", (0, .264, -.055), Y, [(0, .012), (.005, .011), (.006, 0)], 20, n)
    a = np.linspace(-1, 1, 15); H.bent("LidWhite", np.stack([a * .118, .236 + .053 * (1 - np.abs(a) ** 3.2), 0 * a + .005], 1), [.013] * 15, 14, n, .55, Y, step=.012)
    H.soft("White", (0, .222, hz - .006), (.075, .040, .030), .008)
    H.soft("LidWhite", (0, .215, .146), (.050, .030, .016), .006, node=n)                            # button in front
    for s in (-1, 1):                                              # side grips with a clasp
        q = [(s * (R + .002), .214, 0), (s * (R + .022), .208, 0), (s * (R + .028), .185, 0), (s * (R + .024), .150, 0), (s * (R - .001), .130, 0)]; H.bent("White", q, [.017, .018, .018, .016, .012], 12, up=(1, 0, 0), flat=.55, step=.01); H.soft("White", (s * (R + .010), .200, 0), (.026, .034, .056), .008)
    # panel: a plate that follows the round body
    c = lambda a, y, up: np.stack([(R + up) * np.sin(a), 0 * a + y, (R + up) * np.cos(a)], 1)
    def plate(mat, w, y0, y1, up, arch=.012, uv=None):
        ys = np.linspace(y0, y1, 15); rows = [f(c(np.linspace(-1, 1, 15) * w * (1 - np.clip((y - y1 + arch) / arch, 0, 1) ** 2.2 * .55), y, up)) for y in ys]; m = loft(rows); m = m if m.n[:, 0].mean() < 0 else Mesh(m.p, m.t[:, ::-1], -m.n, m.uv)
        m.uv = np.stack(np.meshgrid(np.linspace(.004, .996, 15), np.linspace(.004, .996, 15), indexing="xy"), -1).reshape(-1, 2); H.put(mat, m)
        ring = np.vstack([c(np.array([k * w * (1 - np.clip((y - y1 + arch) / arch, 0, 1) ** 2.2 * .55)]), y, up - .002) for k, seq in ((-1, ys), (1, ys[::-1])) for y in seq]); H.bent("White", np.vstack([ring, ring[:1]]), .003, 6, step=.008)
    im = Image.new("RGB", (512, 640), (214, 214, 220)); d = ImageDraw.Draw(im); b = text("Nasiku", 92, (28, 44, 120)); im.paste(b, (256 - b.width // 2, 70), b)
    for y, t in ((250, "Masak"), (345, "Hangat")):
        b = text(t, 46, (60, 64, 80)); im.paste(b, (205, y - 24), b)
    M("Panel", image=im, rough=.3); plate("Panel", .25, .070, .163, .004)
    for y, m in ((.1265, "Merah"), (.1125, "Kuning")):
        p = c(np.array([-.095]), y, .004)[0]; H.turned(m, p, (np.sin(-.095), 0, np.cos(-.095)), [(0, .0042), (.002, .0036), (.003, 0)], 16)
    H.soft("White", (0, .087, R + .004), (.036, .022, .008), .003); H.soft("Grey", (0, .085, R + .010), (.024, .008, .010), .002)
    H.save(out, dict(name="rice-cooker", kind="furniture", size=[.34, .29, .31], blocks=[[-.15, .15, -.15, .15, .28]], use=dict(on="Buka tutup", off="Tutup"), table=.45, stand=[.55, 0, .45]), .15)


TEAK = (176, 108, 56)


def bangku(out):
    """Garden bench: slatted seat and back, armrests, stretchers below."""
    H = Thing(); H.M("Wood", image=wood(TEAK), rough=.6); H.M("Wood2", image=wood((164, 98, 49), seed=6), rough=.6); L, D, s = 1.8, .52, .45; p = .065; x = L / 2; zf, zb = D / 2, -D / 2
    for k in (-1, 1):
        a, b = sorted((k * x, k * (x - p))); H.plank(a, b, 0, .64, zf - p, zf); H.plank(a, b, 0, .98, zb, zb + p); a, b = sorted((k * (x + .02), k * (x - p - .015))); H.plank(a, b, .64, .675, zb + p - .01, zf + .05, "z")
        a, b = sorted((k * (x - .012), k * (x - .045))); H.plank(a, b, .15, .20, zb + p, zf - p, "z", "Wood2"); H.plank(a, b, s - .10, s - .03, zb + p, zf - p, "z", "Wood2")
    H.plank(-x + p, x - p, s - .115, s - .03, zf - .050, zf - .018, "x"); H.plank(-x + p, x - p, s - .115, s - .03, zb + .018, zb + .050, "x"); H.plank(-x + .045, x - .045, .15, .20, -.022, .022, "x", "Wood2")
    w = (D - .02) / 5
    for i in range(5):
        z = zb + .055 + i * (D - .035) / 5; e = p if (z < zb + p or z + w > zf - p) else 0
        H.plank(-x + (p + .002 if i in (0, 4) else .004), x - (p + .002 if i in (0, 4) else .004), s - .03, s, z, z + (D - .035) / 5 - .008, "x", ("Wood", "Wood2")[i % 2], .004)
    H.plank(-x + p, x - p, .85, .96, zb + .014, zb + .046, "x"); H.plank(-x + p, x - p, .53, .585, zb + .014, zb + .046, "x"); n = 19
    for i in range(n):
        c = (-x + p) + (2 * x - 2 * p) * (i + .5) / n; H.plank(c - .021, c + .021, .58, .855, zb + .021, zb + .039, mat=("Wood", "Wood2")[i % 2], bevel=.003)
    H.save(out, dict(name="bangku-kayu", kind="furniture", size=[L + .04, .98, D + .06], blocks=[[-x - .02, x + .02, zb, zf, .5]], seats=[[c, .0, 0] for c in (-.55, 0, .55)], stand=[.3, 0, 1.0]), .3)


def kursi(out):
    """Plain wooden chair with a board for a back."""
    H = Thing(); H.M("Wood", image=wood(TEAK), rough=.6); H.M("Wood2", image=wood((164, 98, 49), seed=6), rough=.6); H.M("Peg", (.16, .07, .03), .7); s, w, p = .45, .22, .042
    for k in (-1, 1):
        a, b = sorted((k * w, k * (w - p))); H.plank(a, b, 0, s - .028, w - p - .01, w - .01); H.plank(a, b, 0, .87, -w, -w + p); a, b = sorted((k * (w - .010), k * (w - .032)))
        H.plank(a, b, .14, .175, -w + p, w - p - .01, "z", "Wood2"); H.plank(a, b, s - .09, s - .028, -w + p, w - p - .01, "z", "Wood2")
        for y in (.157, s - .06):
            H.turned("Peg", (k * w, y, w - .01 - p / 2), (k, 0, 0), [(-.001, .005), (.0008, .005), (.0008, 0)], 12)
    for z in (w - .032, -w + .012):
        H.plank(-w + p, w - p, s - .09, s - .028, z - .01, z + .012, "x", "Wood2")
    H.plank(-w + p, w - p, .21, .245, w - .042, w - .02, "x", "Wood2"); H.plank(-w + p, w - p, .14, .175, -w + .010, -w + .032, "x", "Wood2")
    for i in range(4):                                              # seat of four boards, cut round the back posts
        z0, z1 = -w - .0 + p + .002, w + .015; z = z0 + (z1 - z0) * i / 4; H.plank(-w - .02, w + .02, s - .028, s, z, z + (z1 - z0) / 4 - .0008, "x", ("Wood", "Wood2")[i % 2], .004 if i == 3 else .0012)
    H.plank(-w + p + .002, w - p - .002, s - .028, s, -w, -w + p + .001, "x", "Wood", .002)
    for q in ((-.09, .06), (.09, .06), (-.09, -.07), (.09, -.07)):
        H.turned("Peg", (q[0], s, q[1]), (0, 1, 0), [(-.001, .0055), (.0008, .0055), (.0008, 0)], 12)
    H.plank(-w - .015, w + .015, .62, .85, -w + p - .002, -w + p + .022, "x")
    H.save(out, dict(name="kursi-kayu", kind="furniture", size=[.48, .87, .47], blocks=[[-w - .02, w + .02, -w, w, .5]], seats=[[0, .02, 0]], stand=[.7, 0, .5]), .3)


ALL = {"kipas-angin": kipas, "kasur-busa": kasur, "pintu-kayu": pintu, "rice-cooker": rice, "bangku-kayu": bangku, "kursi-kayu": kursi}
if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](f"{sys.argv[1]}/{n}.glb")
