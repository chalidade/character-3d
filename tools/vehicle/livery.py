"""Painted bands, lettering and other things stuck on a finished body."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shape import Mesh, cut, lathe, mapped, rim, unit

BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def soft(p, r):
    """A polygon with every corner rounded to the radius r."""
    return Polygon(p).buffer(-r).buffer(2 * r).buffer(-r)


def split(m, f):
    """Cut a mesh where the function f of its points changes sign. Returns the part with f > 0 and the rest."""
    s = f(m.p); k = (s[m.t] > 0).sum(1)
    a, b = m.take(k == 3), m.take(k == 0)
    out = ([], [])
    for t in m.t[(k > 0) & (k < 3)]:
        for sign, box in ((1, out[0]), (-1, out[1])):
            d = s[t] * sign; ring = []
            for i in range(3):
                j = (i + 1) % 3
                if d[i] > 0:
                    ring.append(np.eye(3)[i])
                if (d[i] > 0) != (d[j] > 0):
                    q = d[i] / (d[i] - d[j]); ring.append(np.eye(3)[i] * (1 - q) + np.eye(3)[j] * q)
            for i in range(1, len(ring) - 1):
                w = np.array([ring[0], ring[i], ring[i + 1]]); box.append((w @ m.p[t], w @ m.n[t], w @ m.uv[t]))
    for i, part in enumerate(out):
        if part:
            p, n, u = (np.vstack(x) for x in zip(*part)); new = Mesh(p, np.arange(len(p)).reshape(-1, 3), unit(n), u)
            if i == 0: a = a + new
            else: b = b + new
    return a, b


def bands(B, source, *layers):
    """Repaint everything of one material: (material, f) from the first match on; f > 0 is where that colour lies."""
    for (node, mat) in [k for k in B.parts if k[1] == source]:
        left = B.parts.pop((node, mat))
        for name, f in layers:
            rest = []
            for m in left:
                a, b = split(m, f); B.add(node, name, a); rest.append(b)
            left = rest
        B.add(node, mat, *left)


def paint(B, source, name, shape):
    """Repaint what lies inside an outline of the side view, sharp at its edge."""
    for (node, mat) in [k for k in B.parts if k[1] == source]:
        for m in B.parts.pop((node, mat)):
            a, b = cut(m, shape, "side"); B.add(node, name, a); B.add(node, mat, b)


def words(text, colour, size=150, font=BOLD, edge=None, stretch=1.0, pad=10):
    """Lettering on a clear ground."""
    f = ImageFont.truetype(font, size); x0, y0, x1, y1 = f.getbbox(text)
    im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (*colour, 0)); d = ImageDraw.Draw(im)
    d.text((pad - x0, pad - y0), text, (*colour, 255), f, stroke_width=0 if edge is None else 7, stroke_fill=None if edge is None else (*edge, 255))
    return im.resize((round(im.width * stretch), im.height), 3) if stretch != 1 else im


def stick(C, node, name, area, plane, toward, lift=1.6):
    """A picture on the skin of the car. area: (left, top, right, bottom) as the reader sees it."""
    u0, v0, u1, v1 = area; a, b = sorted((u0, u1))
    m, _ = cut(C.skin.mesh, Polygon([(a, v0), (b, v0), (b, v1), (a, v1)]), plane, toward)
    C.B.add(node, name, mapped(m.grow(lift), plane, area))


def fit(im, centre, height, flip=False):
    """The area of a picture of this height around a centre."""
    w = im.width / im.height * height / 2; x, y = centre
    return (x + w, y - height / 2, x - w, y + height / 2) if flip else (x - w, y - height / 2, x + w, y + height / 2)


def yellow_plate(text):
    """Public transport: black on yellow."""
    im = Image.new("RGB", (512, 176), (236, 190, 40)); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype(BOLD, s)
    d.rounded_rectangle((7, 7, 505, 169), 14, outline=(25, 25, 25), width=5)
    d.text((256, 76), text, (20, 20, 20), f(82), anchor="mm"); d.text((256, 143), "12·31", (20, 20, 20), f(34), anchor="mm")
    return im


def steel_wheels(C, w, width, arch, cap="Dark"):
    """Pressed steel wheels: a dished disc with a ring of slots."""
    C.make_wheels(w, width, [], arch); R = C.r * .715; h = width / 2; B = C.B
    for n, (u, v) in zip(("Front", "Rear"), C.wheels):
        d = lathe([(max(z, 7.5), x) for z, x in [(h * .30, R * .90), (h * .42, R * .80), (h * .40, R * .66), (h * .10, R * .55), (h * .02, R * .40), (h * .10, R * .30), (h * .34, R * .27), (h * .34, 0)]], (u, v, w), seg=64)
        holes = unary_union([Point(u + R * .73 * np.cos(a), v + R * .73 * np.sin(a)).buffer(R * .075, 6) for a in np.arange(12) * np.pi / 6])
        o, d = cut(d, holes, "side", 1); d = d + rim(o, 5)
        for s, e in ((1, "L"), (-1, "R")):
            B.add(f"Wheel{n}{e}", "Alloy", d if s > 0 else d.mirror())
    for k in [x for x in B.parts if x[1] == "Alloy"]:
        B.parts.setdefault((k[0], "Steel"), []).extend(B.parts.pop(k))
