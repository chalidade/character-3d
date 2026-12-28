"""Ibu's house in the village, to walk into: a tiled roof that flares over the veranda, a living room, a bedroom and a kitchen in the lean-to.
.0152 m to a pixel of the sheet's front view. python3 rumah-ibu.py OUT.glb"""
from scipy.ndimage import gaussian_filter
from deret import *

A = np.array; XL, XR, D, IN, FL, CH = -3.5, 3.5, 5.6, .14, .32, 3.02; W = XR - XL; TALL = 5.6; AX, AZ = 5.7, -2.4      # the lean-to: from the right wall to AX, from AZ backwards
front, left, right, back = ((XL, 0, 0), R), ((XL, 0, -D), F), ((XR, 0, 0), B), ((XR, 0, -D), L); fx = lambda x: x - XL; zl = lambda z: z + D
FN = lambda f_, s: ImageFont.truetype(f_, s); rr = np.random.default_rng(12)


def aged(n=1536):
    """Cream plaster over a red band that peels off along an uneven edge."""
    a, b = (np.asarray(stained(c, s, n, amount=k), float) for c, s, k in (((236, 226, 202), 3, .62), ((206, 122, 104), 8, .5))); y = (1 - np.mgrid[:n, :n][0] / n) * TALL
    g = noise(n, (30, 1), (9, .5), (2, .2), seed=5); edge = 1.17 + .035 * noise(n, (60, 1), (8, .4), seed=6); bare = (g > 1.45 + .9 * np.clip((y - .75) / .4, -1, 0)) & (y > .2); k = ((y < edge) & ~bare).astype(float); k = gaussian_filter(k, .8)[..., None]
    c = a * (1 - k) + b * k; rim = np.clip(gaussian_filter(k[..., 0], 2.5) * (1 - gaussian_filter(k[..., 0], 2.5)) * 4, 0, 1)[..., None]; damp = np.clip((.55 - y) / .55, 0, 1)[..., None] * .22; return Image.fromarray(np.clip(c * (1 - .10 * rim) * (1 - damp), 0, 255).astype(np.uint8))


def mossy(k=3):
    """Roof tiles, k x k pictures of them, with moss and darker rain marks that do not repeat with every tile."""
    im = roof_tiles((208, 114, 76)); n = 1536; a = np.tile(np.asarray(im.resize((n // k, n // k), Image.LANCZOS), float), (k, k, 1)); g = noise(n, (70, 1), (20, .6), (4, .3), seed=11); m = np.clip((g - 1.35) * 1.6, 0, .72)[..., None]
    t = np.clip(noise(n, (110, 1), (30, .5), seed=4) * .06, -.14, .14)[..., None]; light = a.mean(2, keepdims=True) / 120; return Image.fromarray(np.clip(a * (1 + t) * (1 - m) + A([104, 116, 58.]) * light * m, 0, 255).astype(np.uint8))


def plot(n=1400, size=12.):
    """The whole yard seen from above: trodden earth with grass along the edges."""
    y, x = np.mgrid[:n, :n] / n * size; X = x - 5.3; z = y - 7.6                      # picture row 0 lies at the back
    e = np.minimum(np.minimum(X + 5.0, 6.4 - X), np.minimum(z + 7.2, 3.8 - z)); path = (abs(X - .1) < 1.0) & (z > 1.8); side = (X > 4.0) & (abs(z - .2) < 1.1); g = noise(n, (26, .5), (8, .35), (2, .2), seed=7) * .55 + (1.25 - e) * 1.5 - 3 * gaussian_filter((path | side).astype(float), 25)
    k = np.clip(g * 1.6, 0, 1)[..., None]; a = np.asarray(image((172, 142, 102), noise(n, (60, .06), (12, .05), (2, .05), (.8, .04), seed=2)), float); b = np.asarray(image((112, 134, 66), noise(n, (30, .08), (5, .10), (1, .14), seed=3)), float); return Image.fromarray(np.clip(a * (1 - k) + b * k, 0, 255).astype(np.uint8))


def tegel(n=512):
    """Old cement tiles, two by two: quarter rings in the corners and a flower in the middle."""
    s = n * 2; h = s // 2; im = Image.new("RGB", (s, s), (246, 240, 220)); d = ImageDraw.Draw(im); teal, ochre, pale = (96, 140, 132), (206, 158, 72), (240, 234, 214)
    for i in range(2):
        for j in range(2):
            o = A([i * h, j * h]); c = o + h / 2; e = lambda p, r, f: d.ellipse((*(p - r), *(p + r)), fill=f)
            t = Image.new("RGB", (h, h), (246, 240, 220)); q = ImageDraw.Draw(t); f = lambda p, r, k: q.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=k); m = h / 2
            for p in ((0, 0), (h, 0), (0, h), (h, h)):
                f(p, h * .36, teal); f(p, h * .30, pale); f(p, h * .23, ochre); f(p, h * .13, pale); f(p, h * .07, teal)
            for a in range(8):
                w = a * np.pi / 4; u = A([np.cos(w), np.sin(w)]); v = A([-u[1], u[0]]); l = h * (.30 if a % 2 == 0 else .24); q.polygon([tuple(m + x) for x in (u * h * .05, u * l * .6 + v * h * .055, u * l, u * l * .6 - v * h * .055)], fill=ochre if a % 2 == 0 else teal)
            f((m, m), h * .055, pale); f((m, m), h * .03, teal); q.rectangle((0, 0, h - 1, h - 1), outline=(176, 166, 142), width=5); im.paste(t, tuple(int(v) for v in o))
    a = np.asarray(im.resize((n, n), Image.LANCZOS), float) * (1 + noise(n, (40, .05), (3, .03), seed=9))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def flowers(base, colours, leaf, count=26, size=30, n=512, seed=1):
    """Cloth with scattered flowers; repeats without a seam."""
    g = np.random.default_rng(seed); im = image(base, noise(n, (40, .03), (1, .05), seed=seed)); d = ImageDraw.Draw(im); at = []
    for _ in range(count * 40):
        p = g.uniform(0, n, 2)
        if len(at) < count and all(np.hypot(*((p - q + n / 2) % n - n / 2)) > size * 2.1 for q in at): at.append(p)
    for i, p in enumerate(at):
        s = size * g.uniform(.7, 1.1); w = g.uniform(0, 6); c = colours[i % len(colours)]
        for o in [(a, b) for a in (-n, 0, n) for b in (-n, 0, n)]:
            q = p + o
            for k in (1.0, 2.6, 4.4): u = A([np.cos(w + k), np.sin(w + k)]); v = A([-u[1], u[0]]); d.polygon([tuple(q + x) for x in (u * s * .5, u * s * 1.1 + v * s * .28, u * s * 1.75, u * s * 1.1 - v * s * .28)], fill=leaf)
            for k in range(5): u = A([np.cos(w + k * 1.257), np.sin(w + k * 1.257)]) * s * .48; d.ellipse((*(q + u - s * .40), *(q + u + s * .40)), fill=c)
            d.ellipse((*(q - s * .22), *(q + s * .22)), fill=(236, 206, 120))
    return im


def carved(w=640, h=210):
    """An openwork panel over a door: scrolls round a flower."""
    s = 2; im = Image.new("RGBA", (w * s, h * s), (92, 58, 36, 0)); d = ImageDraw.Draw(im); c = (104, 66, 40, 255); W_, H_ = w * s, h * s; d.rectangle((0, 0, W_ - 1, H_ - 1), outline=c, width=22); m = A([W_ / 2, H_ / 2])
    for k in range(8): u = A([np.cos(k * np.pi / 4), np.sin(k * np.pi / 4)]) * H_ * .22; p = m + u; d.ellipse((*(p - H_ * .11), *(p + H_ * .11)), fill=c)
    d.ellipse((*(m - H_ * .14), *(m + H_ * .14)), fill=(124, 82, 50, 255))
    for sx in (-1, 1):
        for i in range(3):
            for sy in (-1, 1):
                q = m + [sx * (W_ * .17 + i * W_ * .125), sy * H_ * .17 * (1 if i % 2 else -1)]; t = np.linspace(0, 4.4 * np.pi / 1.4, 40); r = H_ * .20 * (1 - t / t[-1] * .82); g = np.stack([q[0] + sx * r * np.cos(t + .4), q[1] + sy * r * np.sin(t + .4)], 1); d.line([tuple(v) for v in g], fill=c, width=17, joint="curve")
            q = m[0] + sx * (W_ * .108 + i * W_ * .125); d.line((q, 10, q + sx * 26, H_ - 10), fill=c, width=13)
    return im.resize((w, h), Image.LANCZOS)


def portrait(kind, seed, w=180, h=230):
    """A studio photograph from long ago; of nobody in particular."""
    g = np.random.default_rng(seed); s = 3; W_, H_ = w * s, h * s; im = Image.new("RGB", (W_, H_), (196, 178, 146)); d = ImageDraw.Draw(im); d.ellipse((-W_ * .2, -H_ * .1, W_ * 1.2, H_ * .9), fill=(212, 196, 164)); skin, dark = (176, 132, 98), (58, 44, 36)
    for x, y, k, f in dict(man=((.5, .42, 1., 0),), woman=((.5, .42, 1., 1),), pair=((.33, .42, .78, 0), (.68, .46, .74, 1)), child=((.5, .52, .85, 2),))[kind]:
        r = W_ * .17 * k; c = A([W_ * x, H_ * y]); body_ = (74, 66, 62) if f == 0 else (150, 104, 92) if f == 1 else (206, 200, 184); d.ellipse((c[0] - r * 2.1, c[1] + r * 1.55, c[0] + r * 2.1, c[1] + r * 6), fill=body_); d.rectangle((c[0] - r * .42, c[1] + r * .7, c[0] + r * .42, c[1] + r * 1.8), fill=skin)
        if f == 1: d.ellipse((c[0] - r * 1.25, c[1] - r * 1.45, c[0] + r * 1.25, c[1] + r * 1.75), fill=(204, 186, 170))
        else: d.ellipse((c[0] - r * 1.02, c[1] - r * 1.45, c[0] + r * 1.02, c[1] + r * .6), fill=dark)
        d.ellipse((c[0] - r * .86, c[1] - r * 1.05, c[0] + r * .86, c[1] + r * 1.2), fill=skin)
        if f == 0: d.polygon([(c[0] - r * .5, c[1] + r * 1.7), (c[0] + r * .5, c[1] + r * 1.7), (c[0], c[1] + r * 3)], fill=(226, 220, 206))
        for e in (-1, 1): d.ellipse((c[0] + e * r * .36 - r * .10, c[1] - r * .02, c[0] + e * r * .36 + r * .10, c[1] + r * .16), fill=dark); d.line((c[0] + e * r * .18, c[1] - r * .20, c[0] + e * r * .56, c[1] - r * .22), fill=dark, width=int(r * .09))
        d.arc((c[0] - r * .32, c[1] + r * .30, c[0] + r * .32, c[1] + r * .78), 20, 160, fill=(116, 66, 54), width=int(r * .10))
    a = np.asarray(im.resize((w, h), Image.LANCZOS), float); grey = a.mean(2, keepdims=True) * A([1.06, .98, .84]); return Image.fromarray(np.clip(1.3 * (a * .35 + grey * .65) * (1 + .03 * g.standard_normal((h, w, 1))), 0, 255).astype(np.uint8))


class Home(Row):
    def frame(self, name, im, o, a, x, y, w, h, mat="Wood"):
        """A framed picture whose middle hangs at x, y of a wall."""
        o_, a_ = A(o, float), A(a, float); n = np.cross(a_, UP); t = .022
        for q in ((-w / 2 - t, w / 2 + t, h / 2, h / 2 + t), (-w / 2 - t, w / 2 + t, -h / 2 - t, -h / 2), (-w / 2 - t, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + t, -h / 2, h / 2)): self.bar(mat, o, a, x + q[0], x + q[1], y + q[2], y + q[3], 0, .022)
        self.print_(name, im, o_ + a_ * (x - w / 2) + UP * A(y - h / 2) + n * .010, a, w, h, rough=.35)

    def leaf(self, node, o, a, x0, x1, y0, y1, hinge, angle, z=-.09, mat="Pintu", knob=True):
        """One leaf of a panelled door; hinge 0: at x0."""
        o, a = A(o, float), A(a, float); n = np.cross(a, UP); self.pivot(node, o + a * (x1 if hinge else x0) + n * z + UP * A(y0), openAngle=angle); b = lambda m, *q: self.bar(m, o, a, *q, node=node); b(mat, x0 + .004, x1 - .004, y0 + .008, y1 - .004, z - .02, z + .02); m = .085; w = x1 - x0; hs = [(.10, .30), (.42, .62), (.72, .90)] if w < .7 else [(.06, .42), (.50, .93)]
        for h0, h1 in hs:
            q = (x0 + m, x1 - m, y0 + (y1 - y0) * h0, y0 + (y1 - y0) * h1)
            for s in (1, -1):
                f = lambda *e, d: b("Kusen", *e, *(sorted((z + s * .02, z + s * (.02 + d))))); [f(*e, d=.012) for e in ((q[0], q[1], q[2], q[2] + .018), (q[0], q[1], q[3] - .018, q[3]), (q[0], q[0] + .018, q[2], q[3]), (q[1] - .018, q[1], q[2], q[3]))]; f(q[0] + .05, q[1] - .05, q[2] + .05, q[3] - .05, d=.008)
        if knob:
            k = x0 + .045 if hinge else x1 - .045
            for s in (1, -1): p = o + a * k + UP * A(y0 + 1.0); b("Brass", k - .016, k + .016, y0 + .92, y0 + 1.08, *sorted((z + s * .02, z + s * .025))); self.turned("Brass", p + n * (z + s * .024), n * s, [(0, .008), (.025, .009), (.032, .022), (.050, .022), (.058, .010), (.058, 0)], 14, node)

    def window(self, o, a, x0, x1, y0, y1, vent=.40, shutters=True, bars=6):
        """An opening with upright wooden bars, a carved panel above, and louvred shutters folded back on the outside."""
        b = lambda m, *q: self.bar(m, o, a, *q); t = .055
        for z0, z1 in ((0, .03), (-IN - .025, -IN)):
            [b("Kusen", *q, z0, z1) for q in ((x0 - t, x0, y0 - t, y1 + t), (x1, x1 + t, y0 - t, y1 + t), (x0, x1, y1, y1 + t), (x0, x1, y0 - t, y0))]
        [b("Kusen", *q, -IN, 0) for q in ((x0, x0 + .02, y0, y1), (x1 - .02, x1, y0, y1), (x0, x1, y0, y0 + .02), (x0, x1, y1 - .02, y1), (x0, x1, y1 - vent - .03, y1 - vent + .02))]
        for i in range(1, bars + 1): x = x0 + (x1 - x0) * i / (bars + 1); b("Kusen", x - .011, x + .011, y0, y1 - vent, -.085, -.063)
        self.vent(o, a, x0 + .02, x1 - .02, y1 - vent + .02, y1 - .02)
        for a0, a1 in ((x0 - .50, x0 - .07), (x1 + .07, x1 + .50)) if shutters else ():
            y2 = y1 - vent; [b("Daun jendela", *q, .0, .045) for q in ((a0, a0 + .055, y0, y2), (a1 - .055, a1, y0, y2), (a0 + .055, a1 - .055, y0, y0 + .06), (a0 + .055, a1 - .055, y2 - .06, y2), (a0 + .055, a1 - .055, (y0 + y2) / 2 - .025, (y0 + y2) / 2 + .025))]
            k = 16; o_, a_ = A(o, float), A(a, float); n = np.cross(a_, UP); self.quad("Daun jendela", *(o_ + a_ * u + UP * A(y) + n * .010 for u, y in ((a0, y0), (a1, y0), (a1, y2), (a0, y2))))
            for i in range(k):
                y = y0 + .065 + i * (y2 - y0 - .13) / k; p = lambda u, h, z: o_ + a_ * u + UP * A(h) + n * z; self.quad("Daun jendela", p(a0 + .055, y, .036), p(a1 - .055, y, .036), p(a1 - .055, y + .055, .012), p(a0 + .055, y + .055, .012))

    def vent(self, o, a, x0, x1, y0, y1, z=-.07):
        o_, a_ = A(o, float), A(a, float); n = np.cross(a_, UP); p = [o_ + a_ * u + UP * A(y) + n * z for u, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; self.put("Ukiran", turn_in(p, [(0, 1, 2), (0, 2, 3)], np.tile(n, (4, 1)), [(0, 0), (1, 0), (1, 1), (0, 1)]))

    def drape(self, o, a, x0, x1, y0, y1, z, tie, mat="Gorden"):
        """A curtain drawn to one side; tie: where along it, 0 or 1, it is held at half height."""
        o_, a_ = A(o, float), A(a, float); n = np.cross(a_, UP); g = []
        for v in np.linspace(0, 1, 15):
            k = 1 - .55 * np.exp(-((v - .62) / .20) ** 2); u = np.linspace(0, 1, 34); c = x0 if tie == 0 else x1; x = c + (x0 + (x1 - x0) * u - c) * k; d = .022 * np.sin(u * 7 * 2 * np.pi) * (.7 + .5 * v) + .02 * np.sin(v * 3); g.append(o_ + np.outer(x, a_) + UP * A(y1 + (y0 - y1) * v) + np.outer(z + d, n))
        self.sheetgrid(mat, A(g)); c = x0 + .10 if tie == 0 else x1 - .10; self.bar("Kain1", o, a, c - .09, c + .09, y1 + (y0 - y1) * .64, y1 + (y0 - y1) * .60, z - .035, z + .04)

    def couch(self, x, z, face, seats, w=.60):
        """A wooden settee with flowered cushions and lace over its back."""
        d = A(face, float); s = A([d[2], 0, -d[0]]); L_ = seats * w; at = lambda u, h, v: A([x, FL + h, z]) + s * u + d * v; k = "x" if abs(s[0]) > .5 else "z"
        def b(m, u0, u1, h0, h1, v0, v1, soft=0):
            p, q = at(u0, h0, v0), at(u1, h1, v1); lo, hi = np.minimum(p, q), np.maximum(p, q)
            self.soft(m, (lo + hi) / 2, hi - lo, soft, .55) if soft else self.plank(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], "xyz"[int(np.argmax(hi - lo))], m, .008)
        for e in (-1, 1):
            u = e * (L_ / 2 + .035); b("Wood", u - .03, u + .03, 0, .60, .29, .35); b("Wood", u - .03, u + .03, 0, .82, -.40, -.34); b("Wood", u - .042, u + .042, .60, .64, -.36, .38); b("Wood", u - .02, u + .02, .24, .30, -.36, .30); [b("Wood", u - .012, u + .012, .30, .60, v, v + .05) for v in (-.18, 0, .16)]
        b("Wood", -L_ / 2, L_ / 2, .24, .30, .27, .31); b("Wood", -L_ / 2, L_ / 2, .24, .30, -.36, -.32); b("Wood", -L_ / 2, L_ / 2, .78, .84, -.40, -.35); b("Wood", -L_ / 2, L_ / 2, .30, .34, -.40, -.36)
        for i in range(seats):
            u = -L_ / 2 + w * (i + .5); b("Sofa", u - w / 2 + .004, u + w / 2 - .004, .29, S - .005, -.31, .34, .045); b("Sofa", u - w / 2 + .004, u + w / 2 - .004, S - .03, .90, -.37, -.22, .06)
            c = at(u, .905, -.295); lace = Polygon([(-.20, 0), (.20, 0), (.20, -.16)] + [(.20 - .40 * j / 16, -.16 - .11 * (1 - abs(j / 8 - 1)) - (.012 if j % 2 else 0)) for j in range(1, 16)] + [(-.20, -.16)]); self.solid("Renda", lace, at(u, .902, -.215), s, UP, .003); b("Renda", u - .20, u + .20, .900, .905, -.34, -.214)
            q = at(u, 0, .02); self.info["seats"].append([round(float(q[0]), 3), FL, round(float(q[2]), 3), round(float(np.arctan2(d[0], d[2])), 3)])
        p, q = at(-L_ / 2 - .08, 0, -.40), at(L_ / 2 + .08, 0, .36); self.block(p[0], q[0], p[2], q[2], FL + S)

    def table(self, x0, x1, z0, z1, h, y=FL, leg=.045, shelf=.0, mat="Wood"):
        self.plank(x0, x1, y + h - .03, y + h, z0, z1, "x" if x1 - x0 > z1 - z0 else "z", mat, .008); i = .03
        for x in (x0 + i, x1 - i - leg):
            for z in (z0 + i, z1 - i - leg): self.plank(x, x + leg, y, y + h - .03, z, z + leg, "y", mat, .005)
        for z in (z0 + i + .01, z1 - i - .035): self.plank(x0 + i, x1 - i, y + h - .10, y + h - .03, z, z + .025, "x", mat, .003)
        for x in (x0 + i + .01, x1 - i - .035): self.plank(x, x + .025, y + h - .10, y + h - .03, z0 + i, z1 - i, "z", mat, .003)
        if shelf: self.plank(x0 + i, x1 - i, y + shelf, y + shelf + .02, z0 + i, z1 - i, "x" if x1 - x0 > z1 - z0 else "z", mat, .004)
        self.block(x0, x1, z0, z1, y + h)

    def glass_of(self, x, z, y, mat="Teh"):
        self.lathe("Bening", (x, y, z), [(0, 0), (0, .026), (.10, .033)], 14); self.lathe(mat, (x, y, z), [(.004, 0), (.004, .024), (.07, .029), (.07, 0)], 12)


H = Home((255, 255, 255), 3, .4); M, box, bar = H.M, H.box, H.bar
# --- looks ---------------------------------------------------------------------------------------------------------------------------------------------
M("Wall", image=aged(), rough=.95); M("Inner", image=stained((238, 228, 204), 6, amount=.38), rough=.94); M("Tiles", image=mossy(), rough=.88); M("Ridge", image=plaster((170, 86, 56)), rough=.88); M("Wood", image=wood((128, 82, 50)), rough=.62); M("Pintu", image=wood((138, 88, 52), seed=6), rough=.55); M("Kusen", image=wood((104, 64, 40), seed=8), rough=.6); M("Daun jendela", image=image((104, 152, 114), noise(256, (30, .06), (2, .05), seed=2)), rough=.75)
M("Tanah", image=plot(), rough=1); M("Lantai teras", image=tiles((196, 192, 180), n=768, cols=6, rows=6, vary=.035, seed=5), rough=.6); M("Tegel", image=tegel(), rough=.38, coat=.15); M("Papan lantai", image=wood((150, 104, 66), seed=11), rough=.6); M("Lantai dapur", image=tiles((176, 172, 162), n=512, cols=4, rows=4, vary=.04, seed=8), rough=.6); M("Ceiling", image=stained((236, 230, 212), 9, amount=.25), rough=.95); M("Ubin putih", image=tiles((236, 234, 226), n=384, cols=5, rows=5, seed=2), rough=.25, coat=.3)
M("Ukiran", image=carved(), rough=.7, double=True); M("Sofa", image=flowers((204, 160, 74), [(176, 108, 48), (226, 196, 120)], (138, 128, 62), 24, 32, seed=2), rough=.95); M("Gorden", image=flowers((236, 226, 196), [(214, 120, 100), (226, 176, 92), (126, 160, 140)], (142, 158, 108), 26, 26, seed=5), rough=.95, double=True); M("Renda", image=image((244, 240, 228), noise(128, (2, .05), seed=1)), rough=.95, double=True); M("Seprai", image=flowers((178, 206, 206), [(236, 236, 228), (220, 150, 140)], (112, 156, 148), 22, 26, seed=9), rough=.95)
M("Brass", (.55, .38, .14), .35, .85); M("Bening", (.86, .92, .92), .06, alpha=.28, double=True, coat=.6); M("Glass", (.75, .84, .86), .06, alpha=.22, coat=.6); M("Teh", (.34, .085, .02), .2); M("Merah", (.52, .045, .035), .4); M("Biru", (.05, .19, .42), .42); M("Steel", (.60, .61, .62), .32, .75, double=True); M("Iron", (.07, .07, .075), .55, .4, double=True); M("Enamel", (.20, .42, .42), .35, coat=.5); M("Krem", (.74, .62, .42), .5); M("Kuali", (.40, .24, .10), .5, .3); M("Batu", image=image((112, 112, 110), noise(128, (1, .14), seed=3)), rough=.95); M("Bambu", image=image((204, 160, 92), noise(256, (1, .05), (20, .05), seed=7)), rough=.6); M("Air", (.42, .62, .78), .1, alpha=.55, coat=.6); M("Layar", (.035, .045, .045), .12, coat=1.); M("Bunga", lin((214, 74, 138)), .7, double=True); M("Kayu bakar", image=image((150, 112, 76), noise(256, (24, .10), (2, .10), seed=4)), rough=.95); M("Potongan", image=image((206, 170, 122), noise(128, (8, .08), (1, .05), seed=5)), rough=.95); M("Sapu", (.62, .46, .24), .9)
H.lamp("Lampu", (1, .93, .80), (1, .80, .50), 2.2); H.lamp("Kap lampu", (.92, .78, .50), (1, .72, .40), 1.2, .8)

# --- yard --------------------------------------------------------------------------------------------------------------------------------------------------
X0, X1, Z0, Z1 = -5.2, 6.6, -7.5, 4.0; H.quad("Tanah", *((x, .02, z) for x, z in ((X0 - .1, Z1 + .1), (X1 + .1, Z1 + .1), (X1 + .1, Z0 - .1), (X0 - .1, Z0 - .1))), 12.); H.floor(X0, X1, Z0, Z1, .02)
def kerb(x0, x1, z0, z1, h=.26):
    box("Semen", x0, x1, 0, h, z0, z1, 2.4, skip="d"); H.block(x0, x1, z0, z1, h)
t = .20; kerb(X0, -1.0, Z1 - t, Z1); kerb(1.25, X1, Z1 - t, Z1); kerb(X0, X0 + t, Z0, Z1 - t); kerb(X0 + t, X1, Z0, Z0 + t); kerb(X1 - t, X1, Z0 + t, -.95); kerb(X1 - t, X1, 1.35, Z1 - t)
def tuft(x, z, h, n=6):
    for i in range(n): H.blade("Leaf" if i % 3 else "Leaf2", (x + rr.normal(0, .03), .02, z + rr.normal(0, .03)), rr.uniform(0, 6.3), h * rr.uniform(.7, 1.2), h * .09, .86, .1, n=3)
for i in range(120):
    e = rr.integers(4); u = rr.uniform(0, 1); d = .30 + abs(rr.normal(0, .28)); x, z = ((X0 + d, Z0 + u * 11), (X1 - d, Z0 + u * 11), (X0 + u * 11.6, Z0 + d), (X0 + u * 11.6, Z1 - d))[e]
    if (abs(x - .1) < 1.3 and z > 1.5) or (x > 3.8 and abs(z - .2) < 1.3): continue
    tuft(x, z, rr.uniform(.10, .22))
def pickets(p, q):
    p, q = A(p, float), A(q, float); l = float(np.linalg.norm(q - p)); a = (q - p) / l
    for y in (.30, .72): bar("Pagar", p, a, 0, l, y, y + .06, -.04, -.008)
    k = max(2, round(l / .15)); n = np.cross(a, UP)
    for i in range(k):
        u = (i + .5) * l / k; w = .036; h = .92 + rr.normal(0, .02); H.solid("Pagar", Polygon([(u - w, .04), (u + w, .04), (u + w, h - .06), (u, h), (u - w, h - .06)]), p + n * -.008, a, UP, .02, tex=.5, back=True)
    lo, hi = np.minimum(p, q), np.maximum(p, q); H.block(lo[0] - .05, hi[0] + .05, lo[2] - .05, hi[2] + .05, .95)
M("Pagar", image=wood((158, 116, 78), seed=14), rough=.85); pickets((1.40, 0, 3.62), (X1 - .35, 0, 3.62)); pickets((X1 - .35, 0, -4.2), (X1 - .35, 0, Z0 + .35)); [H.plank(x - .045, x + .045, 0, 1.05, z - .045, z + .045, "y", "Pagar") for x, z in ((1.36, 3.61), (X1 - .33, 3.61), (X1 - .33, -4.16))]
for z in (-1.1, 1.9):                                             # washing to dry, on the left
    H.rod("Pagar", (-4.62, 0, z), (-4.62, 2.0, z), .032, 7); H.rod("Pagar", (-4.86, 1.86, z), (-4.38, 1.86, z), .02, 6); H.block(-4.68, -4.56, z - .06, z + .06, 2)
H.line((-4.80, 1.88, 1.9), (-4.80, 1.88, -1.1), ((.18, "towel", 6), (.40, "shirt", 1), (.62, "towel", 3), (.84, "trousers", 0))); H.line((-4.44, 1.88, 1.9), (-4.44, 1.88, -1.1), ((.30, "shirt", 2), (.72, "towel", 0)))

# --- walls ---------------------------------------------------------------------------------------------------------------------------------------------------
TW, VT = 2.72, .36; w1, dr, w2 = (fx(-2.55), fx(-1.55), 1.15, TW), (fx(-.60), fx(.60), FL, TW), (fx(1.55), fx(2.55), 1.15, TW); wl = (zl(-3.25), zl(-2.25), 1.15, TW); wr = (.95, 1.90, 1.15, 2.62); gap = (3.85, 5.05, FL, FL + 2.1); wb = (1.0, 1.75, 1.55, 2.45); HT = 3.12
H.shell("Wall", "Inner", *front, W, [w1, dr, w2], 0, HT, IN, TALL); H.shell("Wall", "Inner", *left, D, [wl], 0, HT, IN, TALL); H.shell("Wall", "Inner", *right, D, [wr, gap], 0, HT, IN, TALL); H.shell("Wall", "Inner", *back, W, [wb], 0, HT, IN, TALL)
H.solidwall(*front, W, [dr[:2]], HT); H.solidwall(*left, D, [], HT); H.solidwall(*right, D, [gap[:2]], HT); H.solidwall(*back, W, [], HT)
EY, RY, ZR, e = 3.22, 5.10, -D / 2, 4.05; [H.sheet("Wall", Polygon([(0, HT), (D, HT), (D / 2, RY - .12)]), o, a, UP, TALL) for o, a in (left, right)]
[H.window(*q, *w) for q, w in ((front, w1), (front, w2), (left, wl))]; H.window(*right, *wr, .30); H.window(*back, *wb, .22, False, 4)
[bar("Kusen", *front, *q, -IN - .025, .03) for q in ((dr[0] - .07, dr[0], FL, TW + .07), (dr[1], dr[1] + .07, FL, TW + .07), (dr[0], dr[1], TW, TW + .07), (dr[0], dr[1], TW - VT - .06, TW - VT))]; H.vent(*front, dr[0], dr[1], TW - VT, TW)
top = TW - VT - .06; H.leaf("DoorL", *front, dr[0], fx(0), FL + .01, top, 0, 1.62); H.leaf("DoorR", *front, fx(0), dr[1], FL + .01, top, 1, -1.62); H.shut(*front, *dr[:2], top)
hy = 2.86; H.slope([(XR + .42, hy - .20, -.78), (XR + .42, hy - .20, -2.07), (XR, hy + .10, -2.07), (XR, hy + .10, -.78)], tex=4.08); H.quad("Wood", (XR, hy + .06, -.78), (XR, hy + .06, -2.07), (XR + .42, hy - .24, -2.07), (XR + .42, hy - .24, -.78), 1.); [H.rod("Wood", (XR, hy - .36, z), (XR + .36, hy - .20, z), .018, 6) for z in (-.86, -1.99)]

# --- the roof: steep over the house, flatter over the veranda -------------------------------------------------------------------------------------------------
VY, VZ = 2.60, 2.05; k = .36
H.slope([(-e, EY, .14), (e, EY, .14), (e - k, RY, ZR), (-e + k, RY, ZR)], tex=4.08); H.slope([(-e - .10, VY, VZ), (e + .10, VY, VZ), (e, EY + .02, .12), (-e, EY + .02, .12)], tex=4.08); H.slope([(e, 2.86, -D - .55), (-e, 2.86, -D - .55), (-e + k, RY, ZR), (e - k, RY, ZR)], tex=4.08)
H.quad("Wood", (-e, EY - .05, .14), (-e + k, RY - .05, ZR), (e - k, RY - .05, ZR), (e, EY - .05, .14), 1.); H.quad("Wood", (-e - .1, VY - .04, VZ), (-e, EY - .04, .12), (e, EY - .04, .12), (e + .1, VY - .04, VZ), 1.); H.quad("Wood", (e, 2.82, -D - .55), (e - k, RY - .05, ZR), (-e + k, RY - .05, ZR), (-e, 2.82, -D - .55), 1.)
H.ridge((-e + k - .03, RY + .05, ZR), (e - k + .03, RY + .05, ZR), .13); bar("Wood", (-e - .1, 0, VZ), R, 0, 2 * e + .2, VY - .15, VY + .01, -.03, .012); bar("Wood", (e, 0, -D - .55), L, 0, 2 * e, 2.72, 2.87, -.03, .012)
for s in (-1, 1):
    for a, b in (((s * e, EY, .14), (s * (e - k), RY, ZR)), ((s * (e + .1), VY, VZ), (s * e, EY, .14)), ((s * e, 2.86, -D - .55), (s * (e - k), RY, ZR))):
        a, b = A(a), A(b); H.quad("Wood", a - [0, .16, 0], b - [0, .16, 0], b + [0, .04, 0], a + [0, .04, 0], 1., both=True); H.ridge(a + [0, .05, 0], b + [0, .05, 0], .07)
    for z in (-.35, -1.1, -1.9, ZR, -3.7, -4.5, -5.3): y = EY + (RY - EY) * (.14 - z) / (.14 - ZR) if z > ZR else 2.86 + (RY - 2.86) * (z + D + .55) / (ZR + D + .55); u = sorted((s * XR, s * (e - .08 - k * (y - EY) / (RY - EY)))); box("Wood", *u, y - .19, y - .07, z - .045, z + .045, 1.)
for x in np.linspace(-3.9, 3.9, 14): H.rod("Wood", (x * 1.01, VY - .07, VZ - .05), (x, EY - .08, .05), .024, 4)            # rafters over the veranda

# --- veranda ---------------------------------------------------------------------------------------------------------------------------------------------------------
ZV = 1.82; box("Semen", XL - .12, XR + .12, 0, FL - .004, .0, ZV, 2.4, skip="dub"); box("Semen", XL - .04, XR + .04, 0, FL - .02, -D - .04, 0, 2.4, skip="duf"); H.quad("Lantai teras", (XL - .12, FL, ZV), (XR + .12, FL, ZV), (XR + .12, FL, 0), (XL - .12, FL, 0), 1.8); H.floor(XL - .12, XR + .12, -.02, ZV, FL); H.floor(XL, XR, -D, -.02, FL)
box("Semen", -.95, .95, 0, .17, ZV, ZV + .38, 2.4, skip="db"); H.floor(-.95, .95, ZV, ZV + .38, .17); 
for x in (-3.42, -1.22, 1.22, 3.42):
    z = 1.60; H.plank(x - .055, x + .055, FL + .10, 2.50, z - .055, z + .055, "y", "Wood", .008); H.lathe("Semen", (x, FL, z), [(0, .115), (.03, .115), (.10, .085), (.10, 0)], 4); H.block(x - .08, x + .08, z - .08, z + .08, 2.5)
    for s in (-1, 1):
        if abs(x + s * .45) < 3.6: H.rod("Wood", (x + s * .04, 2.12, z), (x + s * .42, 2.50, z), .030, 4)
    H.rod("Wood", (x, 2.18, z - .04), (x, 2.60, z - .55), .028, 4); H.rod("Wood", (x, 2.60, z), (x, 2.95, .02), .032, 4)
H.plank(-3.95, 3.95, 2.48, 2.60, 1.55, 1.65, "x", "Wood", .01)
def bench(bx, bz, w=.78):
    for z0, z1 in ((-.24, -.11), (-.09, .04), (.06, .19)): H.plank(bx - w, bx + w, FL + S - .035, FL + S, bz + z0, bz + z1, "x", "Wood", .006)
    for y in (.56, .67, .78): H.plank(bx - w, bx + w, FL + y, FL + y + .075, bz - .30, bz - .275, "x", "Wood", .006)
    for s in (-1, 1):
        x = bx + s * (w - .03); H.plank(x - .03, x + .03, FL, FL + .90, bz - .31, bz - .25, "y", "Wood"); H.plank(x - .03, x + .03, FL, FL + .64, bz + .15, bz + .21, "y", "Wood"); H.plank(x - .035, x + .035, FL + .64, FL + .675, bz - .28, bz + .24, "z", "Wood"); H.plank(x - .02, x + .02, FL + S - .11, FL + S - .035, bz - .25, bz + .16, "z", "Wood")
    H.plank(bx - w, bx + w, FL + S - .10, FL + S - .035, bz + .165, bz + .19, "x", "Wood"); H.block(bx - w, bx + w, bz - .31, bz + .21, FL + S); [H.info["seats"].append([round(bx + u, 3), FL, round(bz - .02, 3), 0.]) for u in (-.36, .36)]
bench(-2.05, .40); H.lathe("Biru", (-2.95, FL, .62), [(0, 0), (0, .036), (.085, .040), (.085, .035), (.01, .032), (.01, 0)], 16); H.bent("Biru", [(-2.914, FL + .068, .62), (-2.885, FL + .062, .62), (-2.885, FL + .028, .62), (-2.914, FL + .018, .62)], .005, 6)
H.soft("Sapu", (0, FL + .010, .48), (.95, .020, .50), .008, .4); H.soft("Kayu bakar", (0, FL + .0115, .48), (.83, .020, .38), .006, .3)
c = A([-2.85, 2.30, 1.18]); H.rod("Iron", c, c + [0, .42, 0], .003, 4); H.turned("Bambu", c, UP, [(-.012, 0), (-.012, .075), (.012, .075), (.012, 0)], 18); H.rod("Iron", c, c - [0, .34, 0], .0015, 4); H.turned("Wood", c - A([0, .24, 0]), UP, [(-.01, 0), (-.01, .03), (.01, .03), (.01, 0)], 12); H.turned("Wood", c - A([0, .58, 0]), UP, [(0, 0), (.03, .024), (.07, .010), (.24, .002)], 8)
for i in range(6): w = i * np.pi / 3; q = c + A([np.cos(w) * .058, -.05, np.sin(w) * .058]); H.rod("Iron", q + [0, .05, 0], q, .0012, 3); H.rod("Bambu", q, q - [0, .24 + .035 * (i % 3), 0], .012, 9)
lx = -.98; H.rod("Iron", (lx, 2.24, .30), (lx, 2.92, .30), .004, 5); H.lathe("Iron", (lx, 1.98, .30), [(0, 0), (0, .052), (.022, .052), (.022, 0)], 12); H.lathe("Lampu", (lx, 2.00, .30), [(0, .030), (.07, .046), (.14, .034)], 14); H.lathe("Iron", (lx, 2.14, .30), [(0, .060), (.03, .045), (.06, .020), (.10, .018), (.10, 0)], 14); [H.rod("Iron", (lx + .052 * np.cos(w), 2.0, .30 + .052 * np.sin(w)), (lx + .052 * np.cos(w), 2.15, .30 + .052 * np.sin(w)), .003, 4) for w in np.arange(4) * np.pi / 2 + .8]
for x, z, y, h, s, kd in ((-4.05, 1.35, .02, .95, 2, "spear"), (-3.72, .62, .02, 1.05, 1, "palm"), (-3.45, 2.32, .02, .62, 3, "palm"), (-1.45, 2.28, .02, .60, 4, "palm"), (1.45, 2.28, .02, .60, 5, "palm"), (3.75, 2.25, .02, .72, 6, "palm"), (5.55, 3.0, .02, 1.0, 7, "palm"), (-4.55, 3.1, .02, .9, 9, "spear")): H.potted(x, z, y, h, s, kd); H.block(x - .16, x + .16, z - .16, z + .16, y + .5)
bx, bz = 2.65, 2.28; H.vase(bx, bz, .02, .20, .32); H.block(bx - .2, bx + .2, bz - .2, bz + .2, .8); H.rod("Wood", (bx, .28, bz), (bx - .02, .78, bz), .02, 6)
for i in range(110):                                              # bougainvillea
    w = i * 2.4; u = np.sqrt(rr.uniform(.02, 1)); c = A([bx + np.cos(w) * .40 * u, .92 + rr.normal(0, .13) + .10 * (1 - u), bz + np.sin(w) * .36 * u]); H.rod("Wood", (bx - .02, .74, bz), c, .005, 3) if i % 6 == 0 else None
    for j in range(2): a = rr.normal(0, 1, 3); a /= np.linalg.norm(a); b = np.cross(a, rr.normal(0, 1, 3)); b /= np.linalg.norm(b); s = .042; q = c + rr.normal(0, .02, 3); H.quad("Leaf2" if (i + j) % 3 == 0 else "Bunga", q - a * s, q - b * s * .7, q + a * s, q + b * s * .7, both=False)

# --- the lean-to with the kitchen ----------------------------------------------------------------------------------------------------------------------------------------
LA = AX - XR; LD = D + AZ; aw = (((XR, 0, AZ), R), ((AX, 0, AZ), B), ((AX, 0, -D), L)); Y1, Y0 = 3.02, 2.62; da = (.62, 1.44, FL, FL + 2.02)
H.shell("Wall", "Inner", *aw[0], LA, [da], 0, Y0, IN, TALL); H.shell("Wall", "Inner", *aw[1], LD, [(.55, 1.15, 1.75, 2.10)], 0, Y0, IN, TALL); H.shell("Wall", "Inner", *aw[2], LA, [], 0, Y0, IN, TALL); H.solidwall(*aw[0], LA, [da[:2]], Y0); H.solidwall(*aw[1], LD, [], Y0); H.solidwall(*aw[2], LA, [], Y0); H.vent(*aw[1], .55, 1.15, 1.75, 2.10)
H.sheet("Wall", Polygon([(0, Y0), (LA, Y0), (0, Y1)]), *aw[0], UP, TALL); H.sheet("Wall", Polygon([(0, Y0), (LA, Y0), (LA, Y1)]), *aw[2], UP, TALL)
H.sheet("Inner", rect(0, FL, LD - IN, Y0).difference(rect(gap[0] + AZ, 0, gap[1] + AZ, gap[3])).intersection(rect(IN, 0, 9, 9)), (XR + .004, 0, AZ), B, UP, TALL); [bar("Kusen", *right, *q, -IN - .025, .03) for q in ((gap[0] - .06, gap[0], FL, gap[3] + .06), (gap[1], gap[1] + .06, FL, gap[3] + .06), (gap[0], gap[1], gap[3], gap[3] + .06))]
[bar("Kusen", *aw[0], *q, -IN - .025, .03) for q in ((da[0] - .06, da[0], FL, da[3] + .06), (da[1], da[1] + .06, FL, da[3] + .06), (da[0], da[1], da[3], da[3] + .06))]; H.leaf("DoorDapur", *aw[0], da[0], da[1], FL + .01, da[3], 0, 1.75); H.shut(*aw[0], *da[:2], da[3])
box("Semen", XR + .02, AX + .04, 0, FL - .004, -D - .04, AZ + .04, 2.4, skip="du"); box("Semen", XR + da[0] - .1, XR + da[1] + .1, 0, .17, AZ + .04, AZ + .42, 2.4, skip="db"); H.floor(XR, AX, -D, AZ, FL); H.floor(XR + da[0] - .1, XR + da[1] + .1, AZ - .02, AZ + .42, .17)
ex, ey, zs = AX + .30, Y0 - .02, (AZ + .40, -4.15, -D - .30); rise = A([XR - ex, Y1 + .06 - ey, 0.]); l = float(np.linalg.norm(rise)); H.slope([(ex, ey, zs[0]), (ex, ey, zs[1]), (XR, Y1 + .06, zs[1]), (XR, Y1 + .06, zs[0])], tex=4.08); H.zinc((ex + .05, ey + .01, zs[1] + .10), B, rise / l, zs[1] + .10 - zs[2], l + .05); H.quad("Wood", (XR, Y1 + .02, zs[0]), (XR, Y1 + .02, zs[2]), (ex, ey - .05, zs[2]), (ex, ey - .05, zs[0]), 1.)
bar("Wood", (ex, 0, zs[0]), B, 0, zs[0] - zs[2], ey - .13, ey, -.03, .012); [H.quad("Wood", (XR, Y1 - .10, z), (ex, ey - .14, z), (ex, ey + .03, z), (XR, Y1 + .08, z), 1., both=True) for z in (zs[0], zs[2])]
for o, a, q in ((*right, gap), (*front, dr), (*aw[0], da)):       # boards through the thickness of the wall
    [bar("Kusen", o, a, *v, -IN, 0) for v in ((q[0], q[0] + .008, FL, q[3]), (q[1] - .008, q[1], FL, q[3]), (q[0], q[1], q[3] - .008, q[3]))]
# beside it: firewood, broom, barrel, a trough with a tap, a pan on the wall
for i in range(6):
    for j in range(9 - i):
        z = -.72 - .155 * (j + i * .5) + rr.normal(0, .006); y = .10 + i * .128; r = rr.uniform(.060, .075); l = rr.uniform(.40, .50); x = XR + .05; H.turned("Kayu bakar", (x, y, z), R, [(0, r), (l, r)], 9); H.turned("Potongan", (x + l, y, z), R, [(0, r), (.004, r * .96), (.005, 0)], 9)
H.block(XR, XR + .55, -2.02, -.62, .8); H.rod("Bambu", (XR + .34, .30, -.42), (XR + .05, 1.55, -.48), .013, 7); d_ = A([.29, -1.25, .06]); d_ /= np.linalg.norm(d_)
for i in range(34): w = i * 2.4; u = np.sqrt((i + .5) / 34); q = A([XR + .335, .34, -.42]); H.rod("Sapu", q + A([.02 * np.cos(w) * u, 0, .02 * np.sin(w) * u]), q + d_ * .33 + A([.07 * np.cos(w) * u, 0, .10 * np.sin(w) * u]), .003, 3)
cx, cz = 5.42, AZ + .42; H.lathe("Biru", (cx, .02, cz), [(0, 0), (0, .27), (.02, .285), (.28, .29), (.29, .30), (.31, .30), (.32, .29), (.56, .29), (.57, .30), (.59, .30), (.60, .29), (.86, .285), (.90, .30), (.92, .30), (.92, .27), (.80, .265), (.80, 0)], 30); H.lathe("Air", (cx, .80, cz), [(.022, .264), (.022, 0)], 24); H.block(cx - .3, cx + .3, cz - .3, cz + .3, .94)
tx, tz = 6.02, -3.15
for q in ((tx - .24, tx + .24, tz - .32, tz - .25), (tx - .24, tx + .24, tz + .25, tz + .32), (tx - .24, tx - .17, tz - .25, tz + .25), (tx + .17, tx + .24, tz - .25, tz + .25)): box("Semen", q[0], q[1], 0, .46, q[2], q[3], 2.4, skip="d")
H.quad("Air", (tx - .17, .38, tz + .25), (tx + .17, .38, tz + .25), (tx + .17, .38, tz - .25), (tx - .17, .38, tz - .25)); H.bent("Pipe", [(tx, 0, tz - .37), (tx, .85, tz - .37), (tx, .93, tz - .34), (tx, .93, tz - .22), (tx, .86, tz - .18)], .014, 8); H.block(tx - .24, tx + .24, tz - .36, tz + .32, .46); H.lathe("Batu", (tx - .02, .02, tz + .62), [(0, 0), (0, .12), (.10, .17), (.13, .17), (.05, 0)], 9)
def pan(o, n, r, mat="Iron", down=.30):
    """A frying pan on a nail; o: the nail."""
    o, n = A(o, float), A(n, float); H.rod(mat, o + n * .012, o + n * .012 - UP * A(down * .55), .009, 6); H.turned(mat, o + n * .004 - UP * A(down * .55 + r * .92), n, [(0, 0), (0, r * .82), (.035, r), (.035, r * .95), (.006, r * .78), (.006, 0)], 22)
pan((XR + 1.86, 1.95, AZ), F, .13, "Steel")

# --- rooms -----------------------------------------------------------------------------------------------------------------------------------------------------------------
PX, PZ, T = 1.0, -3.5, .10; po = ((PX, 0, -D + IN), F); pw = D - 2 * IN; up_ = lambda z: z + D - IN; bd, kd = (up_(-2.22), up_(-1.40), FL, FL + 2.02), (up_(-4.95), up_(-4.02), FL, FL + 2.08)
H.shell("Inner", "Inner", *po, pw, [bd, kd], 0, CH, T, TALL); H.solidwall(*po, pw, [bd[:2], kd[:2]], CH, T); H.shell("Inner", "Inner", (PX + T, 0, PZ), R, XR - IN - PX - T, [], 0, CH, T, TALL); H.solidwall((PX + T, 0, PZ), R, XR - IN - PX - T, [], CH, T)
for q in (bd, kd): [bar("Kusen", *po, *v, -T - .02, .02) for v in ((q[0] - .055, q[0], FL, q[3] + .055), (q[1], q[1] + .055, FL, q[3] + .055), (q[0], q[1], q[3], q[3] + .055))]
H.leaf("DoorKamar", *po, bd[0], bd[1], FL + .01, bd[3], 1, -1.68, z=-.05); H.shut(*po, *bd[:2], bd[3], T); y = FL + .003
for m, x0, x1, z0, z1, tx_ in (("Tegel", XL + IN, PX, -D + IN, 0, .9), ("Papan lantai", PX, XR - IN, PZ, -IN, .8), ("Lantai dapur", PX, XR, -D + IN, PZ - T, 1.6), ("Lantai dapur", XR - IN, AX - IN, -D + IN, AZ, 1.6)): H.quad(m, (x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), tx_)
H.sheet("Ceiling", rect(0, 0, W, D), (XL, CH, -D), R, F, 3.4); H.sheet("Ceiling", rect(0, 0, LA, LD), (XR, Y0 - .02, -D), R, F, 3.4)
def skirt(o, a, x0, x1, z=0): bar("Kusen", o, a, x0, x1, FL, FL + .09, z, z + .014)
iw = dict(l=((XL + IN, 0, -D), F), f=((PX, 0, -IN), L), b=((XL, 0, -D + IN), R)); skirt(*iw["l"], IN, D - IN); skirt(*iw["b"], IN, PX - XL); skirt(*iw["f"], 0, .33); skirt(*iw["f"], 1.67, 4.36); [skirt(*po, *q) for q in ((0, kd[0] - .055), (kd[1] + .055, bd[0] - .055), (bd[1] + .055, pw))]; [skirt(o, a, x0, x1) for o, a, x0, x1 in (((PX + T, 0, PZ), R, 0, 2.26), ((XR - IN, 0, -IN), B, 0, 3.36))]
for x, z, yy in ((-1.25, -2.8, CH), (2.2, -1.8, CH), (2.2, -4.5, CH), (4.6, -4.0, Y0 - .02)): H.lathe("White", (x, yy - .05, z), [(0, .02), (.035, .045), (.05, .045)], 14); H.lathe("Lampu", (x, yy - .16, z), [(0, 0), (.012, .026), (.05, .040), (.085, .026), (.11, .017)], 16)
# living room
def curtains(o, a, x0, x1, y0=.92, y1=2.90):
    H.rod("Wood", *(A(o, float) + A(a, float) * u + np.cross(a, UP) * .075 + UP * A(y1 + .03) for u in (x0 - .34, x1 + .34)), .014, 8); H.drape(o, a, x0 - .28, x0 + .16, y0, y1, .075, 0); H.drape(o, a, x1 - .16, x1 + .28, y0, y1, .075, 1); [H.lathe("Wood", (*(A(o, float) + A(a, float) * u + np.cross(a, UP) * .075 + UP * A(y1 + .002)),), [(0, 0), (.02, .024), (.04, .022), (.056, 0)], 10) for u in (x0 - .35, x1 + .35)]
curtains((XL + IN, 0, 0), B, 2.25, 3.25); curtains((XR - IN, 0, -IN), L, XR - IN + 1.55, XR - IN + 2.55); curtains((XR - IN, 0, -IN), L, XR - IN - 2.55, XR - IN - 1.55); curtains((XR - IN, 0, -D), F, D - 1.90, D - .95, .95, 2.78)
H.couch(XL + IN + .46, -2.75, (1, 0, 0), 3); H.couch(-1.75, -D + IN + .46, (0, 0, 1), 1, .66); H.table(-2.20, -1.62, -3.28, -2.22, .42, shelf=.14); H.solid("Renda", Point(0, 0).buffer(.20, 16).union(unary_union([Point(.20 * np.cos(w), .20 * np.sin(w)).buffer(.028, 4) for w in np.arange(20) * np.pi / 10])), (-1.91, FL + .42, -2.75), R, B, .002)
[H.glass_of(-1.91 + a, -2.75 + b, FL + .424) for a, b in ((-.09, .12), (.08, .02), (-.05, -.13))]; H.lathe("Enamel", (-1.80, FL + .42, -3.05), [(0, 0), (0, .05), (.012, .075), (.06, .085), (.06, .078), (.015, .06), (.015, 0)], 20)
H.table(-3.22, -2.72, -5.36, -4.86, .52, shelf=.18); c = A([-3.05, FL + .52, -5.17]); H.lathe("Krem", c, [(0, 0), (0, .06), (.02, .062), (.05, .025), (.11, .05), (.18, .045), (.22, .014), (.26, .012), (.26, 0)], 20); H.lathe("Kap lampu", c + [0, .23, 0], [(0, .135), (.17, .075)], 22)
c = A([-2.86, FL + .52, -5.0]); H.lathe("Enamel", c, [(0, 0), (0, .032), (.05, .052), (.12, .036), (.15, .026), (.165, .034), (.165, 0)], 18)
for i in range(16): w = i * 2.4; q = c + A([.11 * np.cos(w) * (.4 + .6 * (i % 3) / 2), .30 + .07 * np.sin(i * 1.7), .11 * np.sin(w) * (.4 + .6 * (i % 3) / 2)]); H.rod("Leaf", c + [0, .15, 0], q, .0018, 3); H.lathe("White" if i % 3 else "Bunga", q, [(-.012, 0), (0, .014), (.012, .010), (.014, 0)], 6)
bw = ((XL, 0, -D + IN), R); P = [("man", .86, 2.02, .24, .31), ("pair", 1.22, 2.20, .30, .36), ("woman", 1.58, 2.24, .22, .28), ("child", 1.06, 1.62, .22, .27), ("woman", 1.42, 1.68, .24, .31), ("man", 1.82, 1.86, .22, .28)]
for i, (kd_, x, y_, w, h) in enumerate(P): H.frame(f"Foto{i}", portrait(kd_, i, int(w * 720), int(h * 720)), *bw, x + .35, y_ + .12, w, h)
lw = ((XL + IN, 0, 0), B); cu = 1.62; bar("Wood", *lw, cu - .13, cu + .13, 1.95, 2.42, 0, .09); H.solid("Wood", Polygon([(-.16, 0), (.16, 0), (0, .10)]), A(lw[0]) + A(B) * cu + [0, 2.42, 0], B, UP, .10); n_ = A([1., 0, 0]); c = A([XL + IN + .092, 2.27, -cu]); H.turned("White", c, n_, [(0, .098), (.004, .098), (.004, 0)], 28); H.turned("Brass", c, n_, [(0, .098), (.010, .104), (.012, .098), (.006, .096)], 28)
for w, l in ((1.05, .055), (-1.0, .080)): H.rod("Black", c + n_ * .007, c + n_ * .007 + A([0, np.cos(w) * l, np.sin(w) * l]), .003, 4)
[H.rod("Black", c + n_ * .005 + A([0, np.cos(w) * .080, np.sin(w) * .080]), c + n_ * .005 + A([0, np.cos(w) * .092, np.sin(w) * .092]), .002, 3) for w in np.arange(12) * np.pi / 6]; H.rod("Brass", c + [0, -.12, 0], c + [0, -.26, 0], .003, 4); H.turned("Brass", c + A([0, -.26, 0]), n_, [(0, .026), (.006, .024), (.006, 0)], 18)
im = Image.new("RGB", (420, 560), (250, 248, 240)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 420, 270), fill=(96, 156, 196)); d.polygon([(0, 270), (120, 130), (210, 220), (300, 110), (420, 270)], fill=(66, 112, 92)); d.ellipse((310, 24, 370, 84), fill=(250, 214, 110)); d.text((210, 306), "DESEMBER", (178, 44, 40), FN(BLACK, 44), "mm")
for i in range(31): d.text((45 + (i + 2) % 7 * 55, 356 + (i + 2) // 7 * 40), str(i + 1), (178, 44, 40) if (i + 2) % 7 == 0 else (50, 50, 54), FN(BOLD, 26), "mm")
H.print_("Kalender", im, A(lw[0]) + A(B) * .72 + A([.006, 1.62, 0]), B, .36, .48, rough=.8); H.bar("Wood", *lw, .71, 1.09, 2.10, 2.115, 0, .012)
def dresser(z0, z1, h=.62, d=.44):
    x0, x1 = PX - d, PX; H.plank(x0 - .02, x1, FL + h - .03, FL + h, z0 - .02, z1 + .02, "z", "Wood", .008); H.plank(x0, x1, FL + .09, FL + h - .03, z0, z1, "z", "Pintu", .004); [H.plank(x - .025, x + .025, FL, FL + .09, z - .025, z + .025, "y", "Wood") for x in (x0 + .04, x1 - .05) for z in (z0 + .05, z1 - .05)]
    o, a = (x0, 0, z0), F; w = z1 - z0
    for i in range(3): q = (w * i / 3 + .015, w * (i + 1) / 3 - .015, FL + .13, FL + h - .06); [bar("Kusen", o, a, *v, 0, .012) for v in ((q[0], q[1], q[2], q[2] + .02), (q[0], q[1], q[3] - .02, q[3]), (q[0], q[0] + .02, q[2], q[3]), (q[1] - .02, q[1], q[2], q[3]))]; H.turned("Brass", A([x0, FL + h * .55, z0 + (q[0] + q[1]) / 2]), L, [(0, .006), (.015, .014), (.025, .012), (.028, 0)], 10)
    H.block(x0, x1, z0, z1, FL + h)
dresser(-3.72, -2.55); yt = FL + .62; xs = PX - .46; H.solid("Renda", Polygon([(0, 0), (.62, 0)] + [(.62 - .62 * j / 14, -.13 - (.02 if j % 2 else 0)) for j in range(0, 15)]), (xs - .003, yt + .002, -3.45), F, UP, .003); box("Renda", xs, PX - .02, yt, yt + .004, -3.45, -2.83, skip="db")
tv = -3.14; H.soft("Black", (PX - .22, yt + .205, tv), (.34, .38, .48), .03); H.soft("Black", (PX - .10, yt + .20, tv), (.18, .28, .34), .05); H.soft("Layar", (PX - .388, yt + .225, tv - .035), (.022, .28, .35), .010); [H.turned("Steel", A([PX - .39, yt + .30 - i * .05, tv + .20]), L, [(0, .013), (.012, .011), (.012, 0)], 10) for i in range(2)]; [H.rod("Steel", (PX - .22, yt + .39, tv), (PX - .20 , yt + .72, tv + s * .26), .003, 4) for s in (-1, 1)]
H.lathe("Krem", (PX - .24, yt, -2.68), [(0, 0), (0, .045), (.10, .062), (.16, .040), (.19, .048), (.19, 0)], 18)
for i, (kd_, z) in enumerate((("child", -3.52), ("pair", -3.14), ("child", -2.76))): H.frame(f"Foto kecil{i}", portrait(kd_, 20 + i, 170, 210), *po, up_(z), 1.95 + (.08 if i == 1 else 0), .20, .25)
dresser(-1.10, -.22, .60, .42); q = A([PX - .20, FL + .60, -.66]); box("Black", q[0] - .02, q[0] + .02, q[1] + .10, q[1] + .44, q[2] - .28, q[2] + .28), box("Layar", q[0] - .024, q[0] - .02, q[1] + .12, q[1] + .42, q[2] - .265, q[2] + .265), box("Black", q[0] - .03, q[0] + .03, q[1] + .01, q[1] + .12, q[2] - .03, q[2] + .03), box("Black", q[0] - .09, q[0] + .09, q[1], q[1] + .014, q[2] - .13, q[2] + .13); box("Biru", q[0] - .16, q[0] - .04, q[1], q[1] + .035, q[2] + .28, q[2] + .40)
im = flowers((142, 58, 62), [(204, 120, 110), (222, 178, 130)], (96, 44, 52), 14, 34, seed=4).resize((640, 384)); d = ImageDraw.Draw(im); [d.rectangle((a, a, 639 - a, 383 - a), outline=c, width=9) for a, c in ((0, (92, 34, 42)), (24, (216, 176, 130)), (48, (92, 34, 42)))]; M("Karpet", image=im, rough=1); g = [(-2.95, -.50), (-1.55, -.50), (-1.55, -1.34), (-2.95, -1.34)]; H.put("Karpet", turn_in([(x, FL + .012, z) for x, z in g], [(0, 1, 2), (0, 2, 3)], np.tile(A(UP, float), (4, 1)), [(0, 0), (1, 0), (1, 1), (0, 1)])); box("Merah", -2.95, -1.55, FL, FL + .011, -1.34, -.50, skip="d")
H.turned("Enamel", (-1.36, FL + .062, -1.28), F, [(0, 0), (0, .060), (.82, .060), (.82, 0)], 18); [H.turned("White", (-1.36, FL + .062, -1.28 + v), F, [(0, .0615), (.03, .0615)], 18) for v in (.16, .62)]; H.potted(-3.02, -.52, FL, .95, 11); H.block(-3.18, -2.86, -.68, -.36, FL + .5)
# bedroom
bx0, bx1, bz0, bz1 = 2.06, 3.30, -3.44, -1.50; H.plank(bx0, bx1, FL + .24, FL + .34, bz0, bz1, "z", "Wood", .01); [H.plank(x - .035, x + .035, FL, FL + h, z - .035, z + .035, "y", "Wood") for x in (bx0 + .03, bx1 - .03) for z, h in ((bz0 + .035, .95), (bz1 - .035, .55))]; H.plank(bx0, bx1, FL + .45, FL + .90, bz0 + .02, bz0 + .05, "x", "Pintu", .008); H.plank(bx0, bx1, FL + .34, FL + .50, bz1 - .05, bz1 - .02, "x", "Pintu", .008)
H.soft("Seprai", ((bx0 + bx1) / 2, FL + .41, (bz0 + bz1) / 2), (bx1 - bx0 - .04, .18, bz1 - bz0 - .12), .05, .6); [H.soft("White", (x, FL + .545, bz0 + .30), (.50, .13, .34), .06) for x in (bx0 + .32, bx1 - .32)]; H.soft("Kain0", (bx0 + .62, FL + .525, bz1 - .36), (1.0, .07, .42), .03); H.block(bx0, bx1, bz0, bz1, FL + .5)
H.cabinet(PX + T + .02, PX + T + .56, -3.44, -2.52, FL, 1.90, (1, 0, 0), "Pintu"); H.table(1.62, 2.38, -.60, -.20, .72); H.lathe("Krem", (1.80, FL + .72, -.38), [(0, 0), (0, .04), (.06, .05), (.10, .03), (.12, .035), (.12, 0)], 14); H.soft("Kain4", (2.12, FL + .755, -.40), (.28, .07, .22), .02); H.soft("Kain6", (2.12, FL + .81, -.40), (.26, .05, .21), .02)
# kitchen
H.table(2.32, 3.22, -5.38, -4.82, .36); c = A([2.76, FL + .36, -5.10]); H.lathe("Bambu", c, [(0, .26), (.012, .265), (.02, .255), (.08, .23), (.14, .16), (.175, .06), (.18, .02), (.21, .02), (.215, 0)], 26); [H.lathe("Sapu", c, [(h, r), (h + .008, r + .003), (h + .012, r)], 26) for h, r in ((.02, .256), (.08, .231), (.14, .161))]
c = A([1.62, FL, -5.14]); H.lathe("Batu", c, [(0, 0), (0, .09), (.05, .11), (.12, .20), (.14, .20), (.14, .175), (.08, .10), (.07, 0)], 22); H.rod("Batu", c + [.02, .11, 0], c + [.20, .24, .05], .022, 8); H.block(1.42, 1.82, -5.34, -4.94, FL + .2)
ck = AX - IN; a0, a1, z0, z1 = 3.66, 4.66, -5.45, -5.04; H.block(a0, a1, z0, z1, FL + 1.78); wd = lambda *q, k="x": H.plank(*q, k, "Pintu", .004)
[wd(x, x + .03, FL + .08, FL + 1.76, z0, z1, k="y") for x in (a0, a1 - .03)]; wd(a0 - .02, a1 + .02, FL + 1.74, FL + 1.78, z0, z1 + .02); wd(a0, a1, FL + .08, FL + .12, z0, z1); wd(a0, a1, FL + .08, FL + 1.76, z0, z0 + .015, k="y"); [wd(a0 + .03, a1 - .03, FL + y_, FL + y_ + .02, z0, z1 - .03) for y_ in (.66, .98, 1.30)]; [wd(x - .03, x + .03, FL, FL + .08, z - .03, z + .03, k="y") for x in (a0 + .05, a1 - .05) for z in (z0 + .05, z1 - .05)]
for i in range(2):
    u0, u1 = a0 + .5 * i + .008, a0 + .5 * (i + 1) - .008; [wd(*q, z1 - .02, z1 + .005, k=k_) for *q, k_ in ((u0, u0 + .05, FL + .12, FL + 1.74, "y"), (u1 - .05, u1, FL + .12, FL + 1.74, "y"), (u0 + .05, u1 - .05, FL + .12, FL + .18, "x"), (u0 + .05, u1 - .05, FL + .60, FL + .68, "x"), (u0 + .05, u1 - .05, FL + 1.68, FL + 1.74, "x"))]; wd(u0 + .05, u1 - .05, FL + .18, FL + .60, z1 - .016, z1 - .004, k="y"); H.quad("Glass", (u0 + .05, FL + .68, z1 - .006), (u1 - .05, FL + .68, z1 - .006), (u1 - .05, FL + 1.68, z1 - .006), (u0 + .05, FL + 1.68, z1 - .006)); H.turned("Brass", (u1 - .025 if i == 0 else u0 + .025, FL + .92, z1 + .005), F, [(0, .006), (.014, .012), (.02, 0)], 10)
for y_, row in ((.68, "pbpb"), (1.00, "bgbp"), (1.32, "ggbp")):    # crockery behind the panes
    for i, c_ in enumerate(row):
        x = a0 + .15 + i * .235; c = A([x, FL + y_, -5.24]); m = ("White", "Enamel", "Krem", "White")[(i + int(y_ * 10)) % 4]
        if c_ == "p": [H.lathe(m, c + [0, k_ * .012, 0], [(0, 0), (0, .055), (.014, .092), (.016, .092), (.006, .05), (.006, 0)], 18) for k_ in range(7)]
        elif c_ == "b": [H.lathe(m, c + [0, k_ * .030, 0], [(0, 0), (0, .035), (.05, .070), (.052, .066), (.008, .03), (.008, 0)], 16) for k_ in range(4)]
        else: [H.lathe("Bening", c + [u, 0, v], [(0, 0), (0, .028), (.11, .034)], 12) for u in (-.045, .045) for v in (-.05, .05)]
for x, r, h, m in ((3.90, .13, .11, "Kuali"), (4.22, .12, .10, "Kuali"), (4.47, .10, .09, "Enamel")): H.pot(x, -5.24, FL + 1.78, r, h, m)
box("Semen", ck - .56, ck, FL + .76, FL + .82, -5.46, -3.45, 2.4); [box("Semen", ck - .56, ck, FL, FL + .76, z0, z1, 2.4, skip="d") for z0, z1 in ((-5.46, -5.38), (-4.50, -4.42), (-3.53, -3.45))]; H.block(ck - .56, ck, -5.46, -3.45, FL + .82); H.quad("Ubin putih", (ck - .004, FL + .82, -5.46), (ck - .004, FL + .82, -3.45), (ck - .004, FL + 1.40, -3.45), (ck - .004, FL + 1.40, -5.46), .9); H.quad("Ubin putih", (3.64 + 1.06, FL + .82, -5.456), (ck, FL + .82, -5.456), (ck, FL + 1.40, -5.456), (3.64 + 1.06, FL + 1.40, -5.456), .9)
y_ = FL + .82; sx, sz = ck - .28, -4.05; H.soft("Steel", (sx, y_ + .055, sz), (.38, .075, .70), .012); box("Black", sx - .196, sx - .19, y_ + .03, y_ + .07, sz - .30, sz + .30)
for s in (-1, 1):
    H.lathe("Iron", (sx, y_ + .092, sz + s * .18), [(0, .055), (.016, .055), (.02, .035), (.02, 0)], 18); [H.rod("Iron", (sx + .04 * np.cos(w), y_ + .115, sz + s * .18 + .04 * np.sin(w)), (sx + .11 * np.cos(w), y_ + .115, sz + s * .18 + .11 * np.sin(w)), .005, 4) for w in np.arange(4) * np.pi / 2 + .78]; H.turned("Black", A([sx - .19, y_ + .05, sz + s * .18]), L, [(0, .022), (.022, .018), (.022, 0)], 12)
H.pot(sx, sz + .18, y_ + .12, .10, .12, "Steel"); H.lathe("White", (sx, y_, -4.72), [(0, 0), (0, .12), (.04, .145), (.16, .145), (.17, .13), (.23, .08), (.245, .03), (.245, 0)], 26); H.lathe("Merah", (sx, y_ + .135, -4.72), [(0, .147), (.02, .147)], 26); c = A([sx, y_, -5.14]); H.lathe("Enamel", c, [(0, 0), (0, .085), (.03, .10), (.10, .085), (.14, .045), (.15, .045), (.165, .014), (.18, .014), (.182, 0)], 22); H.bent("Enamel", [c + [-.08, .05, 0], c + [-.13, .08, 0], c + [-.165, .14, 0]], .012, 8); t = np.linspace(0, np.pi, 11); H.bent("Iron", np.stack([c[0] + .075 * np.cos(t), c[1] + .13 + .10 * np.sin(t), c[2] + 0 * t], 1), .005, 6)
box("Wood", ck - .03, ck, FL + 1.66, FL + 1.71, -5.10, -3.72); [pan((ck - .03, FL + 1.685, z), L, r, m, .32) for z, r, m in ((-3.92, .10, "Steel"), (-4.30, .13, "Iron"), (-4.72, .11, "Iron"))]
for z, r, h, m in ((-5.12, .14, .18, "Kuali"), (-4.78, .13, .20, "Krem"), (-4.20, .14, .20, "Enamel"), (-3.80, .13, .17, "Steel")): H.pot(ck - .30, z, FL, r, h, m)
c = A([ck - .20, FL, -3.18]); H.lathe("Merah", c, [(0, .10), (.03, .10), (.03, .135), (.08, .150), (.36, .150), (.42, .12), (.45, .04), (.46, .035), (.46, 0)], 26); H.lathe("Merah", c, [(.44, .085), (.56, .085), (.57, .08), (.56, .075), (.45, .075)], 20); H.lathe("Brass", c, [(.46, .02), (.52, .018), (.525, 0)], 12); H.bent("Black", [c + [-.02, .50, 0], c + [-.12, .56, -.05], c + [-.24, .64, -.18], c + [-.33, .84, -.35], c + [-.22, .87, -.50]], .008, 7); H.block(c[0] - .15, c[0] + .15, c[2] - .15, c[2] + .15, FL + .55)
c = A([3.72 + .14, FL, -2.92]); H.soft("White", c + [0, .47, 0], (.30, .94, .30), .02); box("Biru", c[0] + .150, c[0] + .154, FL + .62, FL + .86, c[2] - .11, c[2] + .11); [box("Merah" if s > 0 else "Biru", c[0] + .15, c[0] + .19, FL + .72, FL + .755, c[2] + s * .06 - .015, c[2] + s * .06 + .015) for s in (-1, 1)]; H.lathe("Air", c, [(.94, .05), (.97, .06), (1.0, .12), (1.04, .135), (1.16, .13), (1.17, .135), (1.29, .135), (1.31, .11), (1.31, 0)], 24); H.block(c[0] - .15, c[0] + .16, c[2] - .15, c[2] + .15, FL + 1.2)
H.meter(*right, .30, 1.55)
H.quiet += ["Gorden", "Renda", "Kalender", "Ceiling", *(m for m in H.B.mats if m.startswith("Foto"))]
H.ends("rumah-ibu", (X1 - X0, RY + .15, Z1 - Z0), (.1, 0, 5.6), use=dict(on="Buka pintu", off="Tutup pintu"), open=True)
