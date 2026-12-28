"""The back office of an illegal online lender, to walk into: a long narrow room with thirteen crammed desks, target boards, a rack full of cables.
.0174 m to a pixel of the sheet's front elevation. python3 markas-pinjol.py OUT.glb"""
from deret import *

A = np.array; XL, XR, D, IN, FL, CH, HT = -2.6, 3.15, 12., .14, .12, 3.05, 3.30; W = XR - XL; TALL = 4.4
front, left, right, back = ((XL, 0, 0), R), ((XL, 0, -D), F), ((XR, 0, 0), B), ((XR, 0, -D), L); fx = lambda x: x - XL; FN = lambda f_, s: ImageFont.truetype(f_, s); rr = np.random.default_rng(5)
RED, INK = (198, 40, 36), (38, 40, 46)


def board(title, rows, w, h, seed=1, note=False):
    """A whiteboard with a heading and lines (text, figure in red), wiped more than once."""
    W_, H_ = 1100, int(1100 * h / w); g = np.random.default_rng(seed); im = image((244, 246, 246), noise(256, (40, .012), (10, .008), seed=seed)).resize((W_, H_)); d = ImageDraw.Draw(im)
    for _ in range(9): x, y = g.uniform(0, W_), g.uniform(H_ * .3, H_); d.line((x, y, x + g.uniform(80, 260), y + g.uniform(-20, 20)), fill=(232, 235, 237), width=int(g.integers(14, 40)))
    s = 96
    while FN(BLACK, s).getlength(title) > W_ * .88: s -= 3
    d.text((W_ / 2, 24 + s * .62), title, INK, FN(BLACK, s), "mm"); d.line((W_ / 2 - FN(BLACK, s).getlength(title) / 2, 32 + s * 1.2, W_ / 2 + FN(BLACK, s).getlength(title) / 2, 36 + s * 1.2), fill=INK, width=6); y0 = 56 + s * 1.35; k = (H_ - y0 - 16) / len(rows)
    for i, (t, v) in enumerate(rows):
        z = int(min(k * .66, 84)); 
        while FN(BOLD, z).getlength(t) > W_ * (.60 if v else .88): z -= 2
        d.text((60, y0 + k * (i + .5) + g.uniform(-3, 3)), t, INK, FN(BOLD, z), "lm")
        if v: d.text((W_ - 60, y0 + k * (i + .5) + g.uniform(-3, 3)), v, RED, FN(BLACK, z), "rm")
    if note: d.rectangle((W_ - 200, H_ - 210, W_ - 50, H_ - 60), fill=(250, 222, 96))
    return im


def sheet_of(title, seed, colour=INK, w=300, h=400):
    """A printed notice."""
    g = np.random.default_rng(seed); im = Image.new("RGB", (w, h), (250, 249, 244)); d = ImageDraw.Draw(im); s = 54
    lines = title.split("\n"); s = min(54, *(int(54 * w * .86 / FN(BLACK, 54).getlength(t)) for t in lines))
    for i, t in enumerate(lines): d.text((w / 2, 30 + s * (.6 + i * 1.1)), t, colour, FN(BLACK, s), "mm")
    for y in range(int(52 + s * 1.1 * len(lines)), h - 20, 24): d.line((28, y, w * g.uniform(.6, .92), y), fill=(140, 142, 146), width=6)
    return im


def screen(kind, w=480, h=290):
    """What the desks look at: a list of debtors, a chat, a dialler."""
    g = np.random.default_rng(kind); im = Image.new("RGB", (w, h), (226, 234, 242)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 26), fill=(38, 82, 140)); d.text((10, 13), ("DATA PENUNGGAK", "KIRIM PESAN", "PANGGILAN")[kind], (255, 255, 255), FN(BOLD, 15), "lm")
    if kind == 0:
        for i in range(9): y = 36 + i * 27; d.rectangle((8, y, w - 8, y + 23), fill=(255, 255, 255) if i % 2 else (240, 244, 248)); d.rectangle((14, y + 8, 14 + g.uniform(70, 130), y + 14), fill=(110, 116, 126)); d.rectangle((200, y + 8, 270, y + 14), fill=(150, 156, 164)); d.rounded_rectangle((w - 110, y + 4, w - 20, y + 19), 6, fill=(214, 60, 52) if g.random() < .7 else (238, 170, 60))
    elif kind == 1:
        d.rectangle((0, 26, 140, h), fill=(208, 218, 230)); [d.rectangle((8, 34 + i * 31, 132, 60 + i * 31), fill=(236, 241, 247)) for i in range(8)]
        for i in range(6): r = i % 3 != 2; z = g.uniform(130, 230); x = w - 14 - z if r else 152; d.rounded_rectangle((x, 38 + i * 41, x + z, 70 + i * 41), 8, fill=(190, 226, 190) if r else (255, 255, 255)); d.rectangle((x + 10, 51 + i * 41, x + z - 14, 56 + i * 41), fill=(120, 130, 130))
    else:
        d.rounded_rectangle((20, 44, 250, h - 18), 10, fill=(255, 255, 255)); d.ellipse((95, 62, 175, 142), fill=(170, 180, 192)); [d.rectangle((60, 156 + i * 16, 210 - i * 26, 164 + i * 16), fill=(120, 126, 136)) for i in range(3)]; d.rounded_rectangle((70, 220, 200, 256), 16, fill=(214, 60, 52))
        d.rectangle((268, 44, w - 16, h - 18), fill=(255, 255, 255)); [d.rectangle((280, 58 + i * 22, 280 + g.uniform(80, 170), 64 + i * 22), fill=(150, 156, 166)) for i in range(9)]
    return im


class Office(Row):
    def steel(self, node, o, a, x0, x1, y0, y1, hinge, angle, pane=False, z=-.07):
        """A plain steel door in its frame, opening inwards."""
        [self.bar("Pintu", o, a, *q, -IN - .02, .02) for q in ((x0 - .07, x0, y0, y1 + .07), (x1, x1 + .07, y0, y1 + .07), (x0, x1, y1, y1 + .07))]; [self.bar("Pintu", o, a, *q, -IN, 0) for q in ((x0, x0 + .006, y0, y1), (x1 - .006, x1, y0, y1), (x0, x1, y1 - .006, y1))]
        o_, a_ = A(o, float), A(a, float); n = np.cross(a_, UP); self.pivot(node, o_ + a_ * (x1 if hinge else x0) + n * z + UP * A(y0), openAngle=angle); b = lambda m, *q: self.bar(m, o, a, *q, node=node); b("Daun", x0 + .008, x1 - .008, y0 + .012, y1 - .008, z - .022, z + .022)
        k = x0 + .08 if hinge else x1 - .08; e = 1 if hinge else -1
        for s in (1, -1):
            f = lambda m, u0, u1, h0, h1, d0, d1: b(m, min(u0, u1), max(u0, u1), h0, h1, *sorted((z + s * d0, z + s * d1))); f("Metal", k - .022, k + .022, y0 + .92, y0 + 1.14, .022, .028); f("Metal", k - .01, k + .01, y0 + 1.02, y0 + 1.04, .028, .065); f("Metal", k - e * .01, k + e * .13, y0 + 1.02, y0 + 1.042, .055, .070); f("Pintu", x0 + .06, x1 - .06, y0 + .06, y0 + .26, .022, .026)
            if pane: u = x1 - .34 if hinge else x0 + .62; f("Black", u, u + .17, y0 + 1.25, y0 + 1.80, .022, .025); f("Kaca kecil", u + .02, u + .15, y0 + 1.27, y0 + 1.78, .025, .027)
        self.shut(o, a, x0, x1, y1)

    def grate(self, o, a, x0, x1, y0, y1):
        """A small high window behind bars."""
        self.panes(o, a, x0, x1, y0, y1, 3, 0, .045, True, "Bingkai"); [self.bar("Jeruji", o, a, *q, -.03, .012) for q in ((x0, x1, y0, y0 + .035), (x0, x1, y1 - .035, y1), (x0, x0 + .035, y0, y1), (x1 - .035, x1, y0, y1))]
        k = round((x1 - x0) / .085)
        for i in range(1, k): x = x0 + (x1 - x0) * i / k; self.rod("Jeruji", A(o, float) + A(a, float) * x + UP * A(y0 + .02) - np.cross(a, UP) * .008, A(o, float) + A(a, float) * x + UP * A(y1 - .02) - np.cross(a, UP) * .008, .009, 6)

    def frame_at(self, x, z, d, y=None):
        """Boxes and points seen from somebody at x, z who looks along d: to the right, up, ahead."""
        d = A(d, float); s = np.cross(d, UP); c = A([x, FL if y is None else y, z]); at = lambda u, h, v: c + s * u + UP * A(h) + d * v
        def b(m, u0, u1, h0, h1, v0, v1, **k):
            p, q = at(u0, h0, v0), at(u1, h1, v1); lo, hi = np.minimum(p, q), np.maximum(p, q); self.box(m, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], .42, 3, **k)
        return at, b, s, d

    def plastic(self, x, z, d):
        """A white stacking chair with a slatted back; d: the way its guest looks."""
        at, b, s, d = self.frame_at(x, z, d); top = S - .01
        g = A([[at(u, top - .018 * (1 - (u / .20) ** 2) + (.0 if v > -.12 else .01), v) for u in np.linspace(-.20, .20, 7)] for v in np.linspace(.21, -.18, 6)]); self.sheetgrid("Plastik", g); self.sheetgrid("Plastik", g[::-1] - A([0, .02, 0]))
        self.bent("Plastik", [at(-.20, top, -.18), at(-.20, top - .008, .19), at(-.17, top - .02, .215), at(.17, top - .02, .215), at(.20, top - .008, .19), at(.20, top, -.18)], .013, 6, step=.06)
        for k in (-1, 1):
            self.bent("Plastik", [at(k * .19, top - .01, .19), at(k * .215, .22, .215), at(k * .23, 0, .235)], .015, 6, step=.2); self.bent("Plastik", [at(k * .235, 0, -.27), at(k * .215, top - .05, -.20), at(k * .205, top + .16, -.21), at(k * .185, top + .36, -.255)], .015, 6, step=.12)
        self.bent("Plastik", [at(-.185, top + .36, -.255), at(-.12, top + .425, -.27), at(0, top + .44, -.272), at(.12, top + .425, -.27), at(.185, top + .36, -.255)], .017, 6, step=.06); self.bent("Plastik", [at(-.205, top + .03, -.195), at(0, top + .03, -.205), at(.205, top + .03, -.195)], .013, 6, step=.1)
        for u in (-.10, -.034, .034, .10): self.bent("Plastik", [at(u, top + .03, -.20), at(u, top + .22, -.225), at(u, top + .42, -.27)], .013, 5, step=.12, flat=.5, up=tuple(s))
        self.info["seats"].append([round(float(x), 3), FL, round(float(z), 3), round(float(np.arctan2(d[0], d[2])), 3)]); self.block(x - .2, x + .2, z - .2, z + .2, FL + S)

    def binder(self, at, b, u, v, h, m, n=1):
        for i in range(n):
            q = u + i * .058; k = m[i % len(m)]; b(k, q, q + .052, h, h + .30, v, v + .24); b("Kertas", q + .010, q + .042, h + .17, h + .25, v - .0012, v); self.turned("Black", at(q + .026, h + .06, v - .0005), -self.d, [(0, .011), (.001, .011), (.001, 0)], 10)

    def phone(self, at, b, u, v, h):
        b("Telepon", u - .09, u + .09, h, h + .035, v - .10, v + .10); b("Telepon", u - .085, u + .085, h + .035, h + .055, v + .01, v + .095); b("Layar mati", u + .0, u + .07, h + .055, h + .057, v + .05, v + .085)
        [b("Grey", u + .008 + i * .022, u + .024 + i * .022, h + .035, h + .041, v - .085 + j * .022, v - .071 + j * .022) for i in range(3) for j in range(4)]; self.bent("Telepon", [at(u - .055, h + .058, v - .09), at(u - .055, h + .080, v - .05), at(u - .055, h + .082, v + .04), at(u - .055, h + .062, v + .085)], .019, 7, step=.03)
        t = np.linspace(0, 1, 40); self.bent("Black", [at(u - .10 - .02 * np.sin(x * 3.1) + .006 * np.cos(x * 80), h + .012 + .006 * np.sin(x * 80), v - .09 + .16 * x) for x in t], .003, 4, step=.01)

    def headset(self, at, u, v, h):
        t = np.linspace(-.15, np.pi + .15, 16); self.bent("Black", [at(u + .075 * np.cos(x), h + .085 * np.sin(x), v) for x in t], .007, 6, step=.02)
        for k in (-1, 1): self.turned("Black", at(u + k * .062, h - .012, v), self.s * k, [(0, 0), (0, .032), (.022, .036), (.030, .028), (.030, 0)], 14)
        self.bent("Black", [at(u - .085, h - .015, v), at(u - .08, h - .07, v - .03), at(u - .03, h - .09, v - .05)], .003, 5)

    def notes(self, at, b, u0, u1, h0, h1, v, n, side=0):
        """Sticky notes; side 0: on the partition ahead, else on the one at the side u."""
        for _ in range(n):
            u, h, m = rr.uniform(u0, u1), rr.uniform(h0, h1), ("Tempel", "Tempel", "Tempel2")[int(rr.integers(3))]; e = .036; b(m, u - e, u + e, h - e, h + e, v - .002, v) if not side else b(m, v - .001, v + .001, h - e, h + e, u - e, u + e)

    def station(self, x, z, d, i, w=1.14, ahead=True, aside=1, wall=False):
        """A desk with all it takes; x, z: the middle of its front edge. ahead: a partition behind the screen; aside: one at its right (1), left (-1), both (2)."""
        at, b, self.s, self.d = self.frame_at(x, z, d); dp = .60; h = .735; b("Meja", -w / 2, w / 2, h - .028, h, 0, dp); b("Meja", -w / 2, -w / 2 + .02, 0, h - .028, .03, dp); b("Meja", w / 2 - .02, w / 2, 0, h - .028, .03, dp); b("Meja", -w / 2 + .02, w / 2 - .02, .28, h - .028, dp - .03, dp - .012)
        k = 1 if i % 2 else -1; e = k * (w / 2 - .20); b("Laci", e - .17, e + .17, .04, h - .03, .05, dp - .04); [(b("Meja", e - .16, e + .16, .07 + j * .21, .26 + j * .21, .036, .05), b("Black", e - .045, e + .045, .185 + j * .21, .20 + j * .21, .022, .036)) for j in range(3)]
        q = -k * (w / 2 - .20); b("Telepon", q - .09, q + .09, .02, .42, .12, dp - .06); b("Black", q - .07, q + .07, .30, .33, .117, .12); b("Lampu kecil", q - .012, q + .0, .23, .242, .117, .12); [b("Black", q - .07, q + .07, .06 + j * .03, .07 + j * .03, .117, .12) for j in range(4)]
        # screen, keyboard, mouse
        m = rr.uniform(-.06, .10); b("Telepon", m - .10, m + .10, h, h + .012, .32, .50); b("Telepon", m - .02, m + .02, h + .012, h + .16, .43, .46); b("Telepon", m - .245, m + .245, h + .10, h + .41, .395, .43); o = at(m - .232, h + .122, .394)
        self.print_("Layar" + str(i % 3), SCREENS[i % 3], o, self.s, .464, .276, rough=.2, glow=.9) if i % 5 != 3 else b("Layar mati", m - .232, m + .232, h + .122, h + .398, .392, .395)
        b("Telepon", m - .21, m + .19, h, h + .016, .13, .26); b("Papan ketik", m - .20, m + .18, h + .016, h + .022, .138, .252); self.soft("Telepon", at(m + .26, h + .014, .19), A([.055 + abs(self.d[0]) * .035, .028, .055 + abs(self.d[2]) * .035]), .012)
        self.phone(at, b, -w / 2 + .15, .20, h); self.binder(at, b, -w / 2 + .05, .32, h, [("Merah", "Biru", "Biru"), ("Biru", "Merah", "Telepon")][i % 2], 3 if i % 4 else 2)
        if i % 2 == 0: self.lathe("White", at(w / 2 - .10, h, .30), [(0, 0), (0, .034), (.085, .038), (.085, .033), (.01, .03), (.01, 0)], 14); self.lathe("Kopi", at(w / 2 - .10, h, .30), [(.07, .033), (.07, 0)], 14)
        t = rr.normal(0, .25); [self.quad("Kertas", *(at(w / 2 - .19 + (a * np.cos(t) - c * np.sin(t)), h + .002 + j * .002, .12 + (a * np.sin(t) + c * np.cos(t))) for a, c in ((-.09, -.065), (.09, -.065), (.09, .065), (-.09, .065)))) for j in range(2)]
        if ahead: b("Sekat", -w / 2 - .02, w / 2 + .02, .10, 1.24, dp, dp + .03); b("Rangka", -w / 2 - .02, w / 2 + .02, 1.24, 1.262, dp - .004, dp + .034)
        for k_ in ((1, -1) if aside == 2 else (aside,) if aside else ()):
            u = k_ * (w / 2 + .012); b("Sekat", u - .014, u + .014, .10, 1.24, -.10, dp); b("Rangka", u - .018, u + .018, 1.24, 1.262, -.10, dp); b("Rangka", u - .018, u + .018, 0, 1.24, -.12, -.10)
            self.headset(at, u - k_ * .034, .30, 1.09) if i % 3 == 0 else None; self.notes(at, b, .06, .40, .90, 1.14, u - k_ * .016, 3, 1)
        self.notes(at, b, -.45, .48, *((1.24, 1.55, dp + .038, 5) if wall else (1.16, 1.21, dp - .001, 4))) if wall or ahead else None
        if ahead and i % 2: self.quad("Kertas", *(at(u, y_, dp - .003) for u, y_ in ((.30, .93), (.47, .93), (.47, 1.17), (.30, 1.17))))
        self.plastic(*(at(rr.uniform(-.06, .06), 0, -.27 - abs(rr.normal(0, .06)))[[0, 2]]), tuple(self.d))
        p, q = at(-w / 2, 0, 0), at(w / 2, 0, dp); self.block(*sorted((p[0], q[0])), *sorted((p[2], q[2])), FL + 1.25)
        c = [at(m, h - .1, dp - .05), at(m + .1, .30, dp - .07), at(q_ := .15 * (-1) ** i, .06, dp - .10), at(q_ + .3, .012, .35)]; self.bent("Black", c, .006, 5, step=.05)

    def fan(self, o, n, y):
        """A wall fan: guard, blades and a pull cord."""
        o, n = A(o, float) + UP * A(y), A(n, float); a = np.cross(UP, n); self.turned("White", o, n, [(0, .07), (.03, .07), (.035, 0)], 18); self.rod("White", o + n * .03, o + n * .14 + UP * A(.04), .018, 8); c = o + n * .16 + UP * A(.05); self.turned("White", c, n, [(-.06, 0), (-.06, .05), (.02, .055), (.03, .04), (.03, 0)], 18)
        for k in range(3):
            t = k * 2 * np.pi / 3 + .3; e = a * np.cos(t) + UP * A(np.sin(t)); g = np.cross(n, e); p = c + n * .06; self.quad("Bilah", p + e * .03 - g * .02, p + e * .19 - g * .05 + n * .02, p + e * .19 + g * .06 - n * .01, p + e * .03 + g * .03, both=True)
        for r, z in ((.21, .055), (.215, .03), (.21, .09), (.14, .108), (.07, .115)): self.bent("Metal", [c + n * z + (a * np.cos(t) + UP * A(np.sin(t))) * r for t in np.linspace(0, 2 * np.pi, 25)], .003, 4, step=.05)
        for k in range(20): t = k * np.pi / 10; e = a * np.cos(t) + UP * A(np.sin(t)); self.bent("Metal", [c + e * .05 + n * .117, c + e * .15 + n * .106, c + e * .21 + n * .085, c + e * .215 + n * .03, c + e * .16 - n * .0], .0018, 3, step=.09)
        self.rod("White", o + n * .02 - UP * A(.06), o + n * .02 - UP * A(.46), .002, 3); self.turned("White", c + n * .115, n, [(0, .035), (.008, .03), (.010, 0)], 16)

    def camera_(self, o, n, y, to):
        """A security camera on a bracket; to: where it looks."""
        o, n, to = A(o, float) + UP * A(y), A(n, float), unit(A([to], float))[0]; self.turned("White", o, n, [(0, .05), (.02, .05), (.022, 0)], 14); c = o + n * .16; self.bent("White", [o + n * .02, o + n * .10, c + UP * A(.02)], .014, 7); self.turned("White", c - to * .05, to, [(0, 0), (0, .036), (.20, .040), (.24, .044), (.24, .034), (.215, .030), (.215, 0)], 18); self.turned("Black", c + to * .166, to, [(0, .030), (.004, .012), (.006, 0)], 14)


H = Office((255, 255, 255), 3, .4); M, box, bar = H.M, H.box, H.bar; SCREENS = [screen(i) for i in range(3)]
M("Wall", image=stained((226, 220, 204), 3, amount=.85), rough=.95); M("Inner", image=stained((222, 216, 200), 7, amount=.55), rough=.94); M("Beton", image=stained((140, 140, 138), 6, amount=.6), rough=.95); M("Lantai", image=stained((184, 184, 180), 12, amount=.5), rough=.65); M("Ceiling", image=stained((244, 242, 234), 9, amount=.3), rough=.95); M("Tanah", image=stained((128, 126, 122), 14, amount=.6), rough=.97)
M("Pintu", (.13, .15, .17), .55, .3); M("Daun", image=image((116, 124, 132), noise(256, (50, .05), (2, .02), seed=2)), rough=.55, metal=.2); M("Bingkai", (.10, .11, .12), .5, .4); M("Jeruji", (.05, .055, .06), .5, .5); M("Glass", (.10, .13, .15), .12, alpha=.62, coat=.6); M("Kaca kecil", (.10, .14, .16), .1, coat=1.); M("Kabel", (.30, .31, .32), .55, .3)
M("Meja", image=wood((206, 156, 108), seed=5), rough=.6); M("Laci", image=wood((150, 106, 68), seed=9), rough=.65); M("Sekat", image=image((228, 216, 190), noise(256, (1, .05), (3, .03), seed=4)), rough=.98); M("Rangka", (.36, .35, .33), .5, .4); M("Plastik", (.78, .79, .79), .45, double=True); M("Telepon", (.045, .048, .055), .5); M("Papan ketik", image=image((34, 36, 40), noise(64, (1, .3), seed=2)), rough=.7); M("Layar mati", (.012, .014, .018), .12, coat=.8); M("Kertas", (.86, .85, .80), .9, double=True); M("Tempel", (.90, .66, .10), .85); M("Tempel2", (.86, .78, .30), .85); M("Merah", (.42, .05, .045), .6); M("Biru", (.06, .16, .34), .6); M("Kopi", (.06, .03, .015), .3); M("Bilah", (.42, .46, .50), .4, double=True)
M("Kardus", image=image((176, 134, 90), noise(256, (30, .05), (2, .03), seed=8)), rough=.95); M("Krat", (.055, .06, .068), .7); M("Krat merah", (.30, .07, .055), .7); M("Oranye", (.62, .24, .05), .5); M("Hijau", (.05, .30, .10), .5); M("Kuning", (.80, .52, .05), .5); M("Air", (.42, .62, .78), .1, alpha=.55, coat=.6); M("Rak", (.17, .18, .20), .5, .5); M("Kaleng1", (.55, .04, .05), .3, .5); M("Kaleng2", (.05, .12, .45), .3, .5); H.lamp("Lamp", (.95, .96, 1.), (.92, .96, 1.), 2.6); H.lamp("Lampu luar", (.95, .90, .78), (1, .86, .60), 2.2); H.lamp("Lampu kecil", (.10, .75, .25), (.1, 1, .3), 2.); H.office_looks()

# --- ground and shell ------------------------------------------------------------------------------------------------------------------------------------------------------
X0, X1, Z0, Z1 = XL - .5, XR + 1.7, -D - .5, 2.2; H.quad("Tanah", (X0, .02, Z1), (X1, .02, Z1), (X1, .02, Z0), (X0, .02, Z0), 5.); H.floor(X0, X1, Z0, Z1, .02); H.floor(XL, XR, -D, 0, FL)
dr = (.78, 1.80, FL, FL + 2.10); wf = (2.52, 3.72, 2.18, 2.78); dd = (10.35, 11.27, FL, FL + 2.10); ws = [(u, u + 1.42, 2.18, 2.78) for u in (1.60, 4.95, 7.05)]
H.shell("Wall", "Inner", *front, W, [dr, wf], 0, HT, IN, TALL); H.shell("Wall", "Inner", *right, D, [*ws, dd], 0, HT, IN, TALL); H.shell("Wall", "Inner", *left, D, [], 0, HT, IN, TALL); H.shell("Wall", "Inner", *back, W, [], 0, HT, IN, TALL)
H.solidwall(*front, W, [dr[:2]], HT); H.solidwall(*right, D, [dd[:2]], HT); H.solidwall(*left, D, [], HT); H.solidwall(*back, W, [], HT); H.steel("DoorDepan", *front, *dr, 0, 1.70, True); H.steel("DoorSamping", *right, *dd, 1, -1.60); H.grate(*front, *wf); [H.grate(*right, *q) for q in ws]
H.quad("Lantai", (XL + IN, FL, 0), (XR - IN, FL, 0), (XR - IN, FL, -D + IN), (XL + IN, FL, -D + IN), 4.); H.quad("Lantai", (XR - IN, FL, -dd[0]), (XR, FL, -dd[0]), (XR, FL, -dd[1]), (XR - IN, FL, -dd[1]), 4.) ; H.sheet("Ceiling", rect(0, 0, W, D), (XL, CH, -D), R, F, 4.)
for o, a, w, ho in ((*front, W, dr), (*right, D, dd), (*left, D, None), (*back, W, None)):         # a grey plinth, and the band of the roof's edge
    for u0, u1 in (((0, ho[0] - .07), (ho[1] + .07, w)) if ho else ((0, w),)): bar("Beton", o, a, u0, u1, 0, .20, 0, .015)
box("Beton", XL + dr[0] - .16, XL + dr[1] + .16, 0, .10, 0, .36, 2., skip="db"); H.floor(XL + dr[0] - .16, XL + dr[1] + .16, 0, .36, .10); box("Beton", XR, XR + .34, 0, .10, -dd[1] - .16, -dd[0] + .16, 2., skip="dl"); H.floor(XR, XR + .34, -dd[1] - .16, -dd[0] + .16, .10)
for x0, x1, z0, z1 in ((XR - .16, XR + .07, -D - .07, -.02), (XL - .07, XL + .16, -D - .07, -.02), (XL + .16, XR - .16, -D - .07, -D + .16)): box("Beton", x0, x1, HT, 3.88, z0, z1, 4.4, 1.2); box("Kabel", x0 - .03, x1 + .03, 3.88, 3.94, z0 - .03, z1 + .03)
box("Beton", XL + .1, XR - .1, HT + .05, HT + .08, -D + .1, -.1, 4.); H.shell("Wall", "Wall", *front, W, [], HT, 4.45, .32, TALL); [H.quad("Wall", (x, HT, z0), (x, HT, z1), (x, 4.45, z1), (x, 4.45, z0), TALL) for x, z0, z1 in ((XR, 0, -.32), (XL, -.32, 0))]; box("Beton", XL - .03, XR + .03, 4.45, 4.51, -.35, .03, 3.); box("Beton", XL - .10, XR + .10, 3.25, 3.37, -.02, .85, 3.)
im = Image.new("RGB", (1500, 340), (240, 238, 228)); d = ImageDraw.Draw(im); d.rectangle((16, 16, 1484, 324), outline=(44, 48, 54), width=8); d.text((750, 128), "PT DIGITAL MAJU MUNDUR", (36, 40, 46), FN(BLACK, 104), "mm"); d.text((750, 252), "Kantor Administrasi Umum • Tamu Harap Lapor", (70, 74, 80), FN(BOLD, 52), "mm"); bar("Pintu", *front, W / 2 - 1.67, W / 2 + 1.67, 3.52, 4.28, 0, .05); H.print_("Papan", im, (XL + W / 2 - 1.65, 3.54, .052), R, 3.30, .72)

# --- on the outer walls -----------------------------------------------------------------------------------------------------------------------------------------------------
def ac(o, a, x, y):
    H.cooler(o, a, x, y, .92, .66); [H.bar("Rangka", o, a, x + u, x + u + .05, y - .05, y, 0, .40) for u in (.12, .74)]
def run(o, a, pts, z=.035, r=.018, m="Kabel"):
    """A conduit along a wall through points (along, height), with clips and round corners."""
    P = [A(o, float) + A(a, float) * u + UP * A(y) + np.cross(a, UP) * z for u, y in pts]
    for p, q in zip(P[:-1], P[1:]): H.rod(m, p, q, r, 7); l = np.linalg.norm(q - p); [H.turned(m, p + (q - p) * k, q - p, [(-.012, r * 1.5), (.012, r * 1.5)], 8) for k in np.arange(.5, l, 1.1) / l]
    for p in P[1:-1]: H.turned(m, p, np.cross(a, UP), [(-r * 1.4, 0), (-r * 1.3, r * 1.2), (r * 1.3, r * 1.2), (r * 1.4, 0)], 9)
def shade(o, a, x, y):
    H.bar("Rangka", o, a, x - .22, x + .22, y - .02, y + .09, 0, .11); H.bar("Lampu luar", o, a, x - .19, x + .19, y - .05, y - .02, .015, .095)
ac(*front, 4.30, 2.34); ac(*right, 3.40, 2.34); ac(*right, 8.75, 2.34); shade(*front, 1.45, 2.52); shade(*right, 10.8, 2.50); H.camera_((XL + .30, 0, 0), F, 2.72, (-.25, -.45, 1.)); H.block(XR, XR + .35, -4.4, -3.3, 4, 2.2)
run(*front, ((1.70, 2.56), (2.12, 2.56), (2.12, 1.62)), r=.012); bar("Grey", *front, 2.04, 2.20, 1.30, 1.62, 0, .07); bar("Black", *front, 2.08, 2.16, 1.50, 1.56, .07, .075); [bar("White", *front, 2.075 + i * .032, 2.095 + i * .032, 1.36 + j * .03, 1.38 + j * .03, .07, .076) for i in range(3) for j in range(4)]
H.print_("Maklumat", sheet_of("TIDAK\nTERIMA TAMU", 3, RED), (XL + 2.52, 1.28, .004), R, .30, .42); H.meter(*right, .52, 1.55); H.bent("Kabel", [(XR + .05, 2.9, -.4), (XR + .05, 2.55, -1.2), (XR + .05, 2.38, -2.2), (XR + .05, 2.40, -3.3)], .010, 6); run(*right, ((.62, 1.55), (.62, .55), (1.0, .42), (1.0, .12)), r=.022); run(*right, ((.62, 1.89), (.62, 3.75), (.62, 3.95)))
run(*right, ((3.32, 2.55), (3.18, 2.55), (3.18, .50), (.95, .50))); run(*right, ((4.42, 3.95), (4.42, .36), (1.15, .36)), r=.024); run(*right, ((4.58, 3.95), (4.58, 2.70), (4.32, 2.70))); [run(*right, ((9.62 + k, 3.98), (9.62 + k, 2.60 + k), (9.55, 2.60 + k)), r=.02) for k in (0, .10)]; run(*right, ((11.9, 3.05), (9.95, 3.05), (9.95, 1.55)), r=.014); bar("Merah", *right, 9.90, 10.0, 1.38, 1.55, 0, .05)
for k in range(3): H.bent("Black", [(XL + 1.2 + k * .5, 3.24, .06 + k * .02), (XL + 2.1 + k * .3, 3.12 - k * .04, .10), (XL + 3.2 + k * .3, 3.10, .08), (XL + 4.2 + k * .1, 3.02, .10)], .009, 5)
def crate(x, z, y, m="Krat", w=.52, d=.38, h=.33):
    box(m, x - w / 2 + .02, x + w / 2 - .02, y, y + h, z - d / 2 + .02, z + d / 2 - .02)
    for y0, y1 in ((.0, .05), (.15, .19), (h - .06, h)): box(m, x - w / 2, x + w / 2, y + y0, y + y1, z - d / 2, z + d / 2)
    for u in (-w / 2 + .03, -.12, .12, w / 2 - .03): [box(m, x + u - .02, x + u + .02, y, y + h, z + s * d / 2 - .012, z + s * d / 2 + .012) for s in (-1, 1)]
    [box("Black", x - .07, x + .07, y + .205, y + .26, z + s * d / 2 - .011, z + s * d / 2 + .013) for s in (-1, 1)]; H.block(x - w / 2, x + w / 2, z - d / 2, z + d / 2, y + h)
[crate(x, z, y, m) for x, z, y, m in ((1.62, .26, .02, "Krat merah"), (1.62, .27, .35, "Krat merah"), (2.22, .25, .02, "Krat"), (2.22, .26, .35, "Krat"), (2.23, .24, .68, "Krat"), (2.21, .26, 1.01, "Krat"), (3.50, -1.35, .02, "Krat"), (3.50, -1.35, .35, "Krat"), (3.50, -1.92, .02, "Krat"))]

# --- the desks: five along the left wall, two times four in the middle ----------------------------------------------------------------------------------------------------------------
w = 1.14; wx = XL + IN + .64; i = 0
for k in range(5): H.station(wx, -2.15 - k * (w + .025), L, i, w, False, -1 if k < 4 else 0, True); i += 1
mx = .50
for k in range(4):
    for s in (-1, 1): H.station(mx + s * .615, -2.75 - k * (w + .025), (-s, 0, 0), i, w, s > 0, 2 if k == 0 else (1 if s < 0 else -1)); i += 1
wall_l = ((XL + IN, 0, 0), B); u_ = lambda z: -z
def whiteboard(name, im, o, a, x, y, w, h):
    o_, a_ = A(o, float), A(a, float); H.print_(name, im, o_ + a_ * x + UP * A(y) + np.cross(a_, UP) * .029, a, w, h, rough=.35); [bar("Rangka", o, a, *q, 0, .028) for q in ((x - .03, x, y - .03, y + h + .03), (x + w, x + w + .03, y - .03, y + h + .03), (x, x + w, y - .03, y), (x, x + w, y + h, y + h + .03))]; bar("Rangka", o, a, x + .1, x + w - .1, y - .045, y - .03, 0, .08); [bar(m, o, a, x + .2 + k * .16, x + .32 + k * .16, y - .03, y - .012, .04, .06) for k, m in enumerate(("Black", "Merah", "Biru"))]
whiteboard("Papan target", board("TARGET HARIAN", [("Telepon keluar", "312/500"), ("Janji bayar", "14/120"), ("Hubungi kontak darurat", "-88"), ("Ancaman terkirim", "kurang!"), ("Setoran masuk", "-61 jt"), ("Bonus tim", "NIHIL")], 1.5, 1.0, 2), *wall_l, u_(-2.95), 1.62, 1.50, 1.0); whiteboard("Papan tagih", board("PENAGIHAN", [("Lewat 7 hari", "204"), ("Lewat 30 hari", "381"), ("Ganti nomor", "97")], 1.05, .85, 4), *wall_l, u_(-5.90), 1.70, 1.05, .85)
whiteboard("Papan pengawas", board("TARGET PENAGIHAN", [("• JANGAN KASIH", ""), ("   KENDOR", "")], 1.45, .95, 6, True), (XL, 0, -D + IN), R, 1.85, 1.55, 1.45, .95)
H.fan((XL + IN, 0, -2.35), R, 2.35); H.fan((XL + IN, 0, -7.6), R, 2.35)
for n, (t, x, y, c) in enumerate((("JADWAL\nSHIFT", -2.62, 1.62, INK), ("DILARANG\nBAPER", -5.30, 1.60, RED), ("NASKAH\nTELEPON", -7.35, 1.55, INK))): H.print_(f"Kertas{n}", sheet_of(t, n, c), (XL + IN + .004, y, x + .15), B, .30, .40)
H.print_("Kertas4", sheet_of("DENDA\nTERLAMBAT", 8, RED), (-1.35 + 2.65, 1.65, -D + IN + .004), R, .30, .40); H.print_("Kertas5", sheet_of("DAFTAR\nPIKET", 9), (1.75, 1.60, -D + IN + .004), R, .30, .40)

# --- the far end: rack, supervisor, water ----------------------------------------------------------------------------------------------------------------------------------------------
kx, kz = XL + IN + .34, -8.75
for x in (kx - .27, kx + .27):
    for z in (kz - .30, kz + .30): box("Rak", x - .018, x + .018, FL, FL + 1.55, z - .018, z + .018)
for j, y in enumerate((.12, .46, .80, 1.14, 1.50)):
    box("Rak", kx - .29, kx + .29, FL + y, FL + y + .02, kz - .32, kz + .32)
    if j < 4:
        for q in range(2):
            y_ = FL + y + .02 + q * .15; box("Telepon", kx - .24, kx + .25, y_, y_ + .12, kz - .27, kz + .27); [box("Black", kx + .25, kx + .254, y_ + .03, y_ + .06, kz - .22 + v * .055, kz - .18 + v * .055) for v in range(6)]; [box("Lampu kecil" if (v + j) % 3 else "Oranye", kx + .25, kx + .255, y_ + .08, y_ + .09, kz - .22 + v * .05, kz - .212 + v * .05) for v in range(7)]
y = FL + 1.52; H.soft("Telepon", (kx, y + .02, kz - .12), (.18, .04, .24), .01); [H.rod("Telepon", (kx - .07, y + .03, kz - .12 + s * .09), (kx - .09, y + .24, kz - .12 + s * .12), .006, 6) for s in (-1, 1)]; H.soft("White", (kx, y + .022, kz + .17), (.18, .045, .22), .008); H.block(kx - .3, kx + .3, kz - .33, kz + .33, FL + 1.6)
for n in range(26):
    m = ("Kuning", "Oranye", "Black", "Grey", "Black", "Hijau")[n % 6]; p = A([kx + .255, FL + rr.uniform(.2, 1.4), kz + rr.uniform(-.24, .24)]); q = A([kx + .255, FL + rr.uniform(.2, 1.4), kz + rr.uniform(-.24, .24)]); g = rr.uniform(.06, .16)
    if n % 3 == 0: q = A([kx + rr.uniform(.2, .6), FL + .012, kz + rr.uniform(-.7, .8)]); H.bent(m, [p, p + [g, -.05, 0], A([kx + .30 + g, FL + .16, (p[2] + q[2]) / 2]), q, q + A([rr.uniform(-.2, .25), 0, rr.uniform(.1, .4)])], .006, 5, step=.04)
    else: H.bent(m, [p, p + [g * .7, -.03, 0], (p + q) / 2 + [g, -.14, 0], q + [g * .7, -.03, 0], q], .006, 5, step=.04)
for r in (.13, .15, .165): H.bent("Kuning" if r < .16 else "Black", [(kx + .55 + r * np.cos(t), FL + .010 + (r - .13) * .3, kz + .62 + r * np.sin(t)) for t in np.linspace(0, 6.6, 40)], .006, 5, step=.04)
def strip(x, z, a, n=4):
    a = A(a, float); s = np.cross(a, UP); c = A([x, FL, z]); H.bar("White", c - a * (n * .035 + .02) + s * .03, a, 0, n * .07 + .04, 0, .035, -.06, 0)
    for k in range(n): p = c + a * ((k - (n - 1) / 2) * .07) + UP * A(.035); H.turned("Black", p, UP, [(0, .018), (.03, .016), (.034, 0)], 9); H.bent("Black", [p + UP * A(.03), p + UP * A(.07) + s * .03, p + s * (.10 + .04 * k) + UP * A(-.024), p + s * .22 + a * rr.normal(0, .12) + UP * A(-.024)], .005, 5)
strip(kx + .52, kz - .15, F, 5); strip(kx + .10, kz + .78, R, 4); strip(-.62, -1.75, F, 4); strip(1.50, -7.55, R, 4)
for n, p in enumerate((((-.62, -1.95), (-.72, -3.2), (-.70, -5.2), (-.8, -7.4), (kx + .5, kz + .6)), ((1.5, -7.6), (.6, -7.9), (-.6, -8.0), (-1.4, -8.3)), ((-.62, -1.6), (-1.1, -1.2), (-1.9, -1.1), (-2.3, -1.4)))): H.bent("Black", [(x, FL + .009, z) for x, z in p], .009, 5, step=.10)
def folded_laptop(x, y, z):
    box("Grey", x - .17, x + .17, y, y + .018, z - .12, z + .12); box("Papan ketik", x - .15, x + .15, y + .018, y + .020, z - .09, z + .03) ; c = A([x, y + .018, z + .12]); t = A([0, .97, .26]); H.solid("Grey", rect(-.17, 0, .17, .23), c, L, t, .010, back=True); o = c + A([.155, 0, 0]) + t * .012 - A([0, 0, .001]); H.print_("Layar0", SCREENS[0], o, L, .31, .205, tuple(t), .2, .9)
bz = -9.75; bx = .85; at, b, H.s, H.d = H.frame_at(bx, bz - .32, F); b("Meja", -.75, .75, .72, .75, 0, .68); b("Meja", -.75, -.72, 0, .72, .03, .66); b("Meja", .72, .75, 0, .72, .03, .66); b("Meja", -.72, .72, .10, .72, .60, .625); b("Laci", .36, .72, .06, .72, .05, .58); [b("Meja", .37, .71, .10 + j * .21, .29 + j * .21, .036, .05) for j in range(3)]; H.block(bx - .75, bx + .75, bz - .32, bz + .36, FL + .75)
folded_laptop(bx - .05, FL + .75, bz + .02); H.phone(at, b, .52, .28, .75); H.binder(at, b, -.70, .30, .75, ("Telepon", "Kuning", "Biru"), 3); H.lathe("Oranye", at(-.40, .75, .22), [(0, 0), (0, .035), (.10, .045), (.10, .04), (.01, .03), (.01, 0)], 14); [H.quad("Kertas", *(at(-.42 + u + j * .012, .752 + j * .002, .47 + v) for u, v in ((-.10, -.07), (.10, -.07), (.10, .07), (-.10, .07)))) for j in range(3)]
sx, sz = bx, bz - .85; at, b, _, _ = H.frame_at(sx, sz, F); H.soft("Telepon", at(0, S - .04, 0), (.48, .09, .46), .035); H.soft("Telepon", at(0, .86, -.24), (.46, .56, .08), .035); H.rod("Telepon", at(0, .5, -.22), at(0, .7, -.25), .025, 6); H.rod("Metal", at(0, .10, 0), at(0, S - .06, 0), .028, 10)
for k in range(5): t = k * 2 * np.pi / 5; p = at(.27 * np.cos(t), .055, .27 * np.sin(t)); H.rod("Telepon", at(0, .11, 0), p, .018, 6); H.turned("Black", p - UP * A(.028) - A([.014, 0, 0]), R, [(0, 0), (0, .027), (.028, .027), (.028, 0)], 10)
[H.bent("Telepon", [at(s * .23, S - .05, .02), at(s * .29, S + .05, .04), at(s * .29, S + .20, .05), at(s * .27, S + .21, -.16)], .017, 6) for s in (-1, 1)]; H.info["seats"].append([sx, FL, sz, 0.]); H.block(sx - .24, sx + .24, sz - .24, sz + .24, FL + S)
cx, cz = -.62, -D + IN + .19; H.soft("White", (cx, FL + .48, cz), (.32, .96, .32), .02); box("Grey", cx - .12, cx + .12, FL + .60, FL + .86, cz + .160, cz + .164); [box(m, cx + u - .016, cx + u + .016, FL + .74, FL + .775, cz + .16, cz + .20) for u, m in ((-.06, "Merah"), (.06, "Biru"))]; H.lathe("Air", (cx, FL, cz), [(.96, .05), (.99, .06), (1.02, .12), (1.06, .135), (1.18, .13), (1.19, .135), (1.31, .135), (1.33, .11), (1.33, 0)], 24); H.block(cx - .16, cx + .16, cz - .16, cz + .2, FL + 1.3)
H.lathe("Grey", (-1.08, FL, cz), [(0, 0), (0, .11), (.30, .15), (.30, .14), (.02, .10), (.02, 0)], 20); H.block(-1.22, -.94, cz - .14, cz + .14, FL + .3); [H.lathe(m, (x, FL, z), [(0, 0), (0, .028), (.006, .033), (.11, .033), (.118, .027), (.118, 0)], 16) for x, z, m in ((-.30, cz + .15, "Kaleng1"), (-.20, cz + .02, "Kaleng2"))]
# --- along the right wall: boxes, files, a dustbin ------------------------------------------------------------------------------------------------------------------------------------------
def carton(x, z, y, w, d, h, open_=False):
    box("Kardus", x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2, .8); box("Laci", x - .03, x + .03, y + h, y + h + .0015, z - d / 2, z + d / 2, .8) if not open_ else None; H.block(x - w / 2, x + w / 2, z - d / 2, z + d / 2, y + h)
rx = XR - IN - .26
for z, y, w_, d_, h in ((-.62, 0, .46, .62, .52), (-.60, .52, .40, .48, .30), (-1.38, 0, .48, .60, .58), (-2.15, 0, .46, .55, .42), (-2.80, 0, .44, .56, .50), (-2.80, .50, .38, .46, .32), (-4.60, 0, .46, .60, .45), (-5.30, 0, .48, .60, .55), (-5.32, .55, .40, .44, .26), (-7.90, 0, .46, .62, .50)): carton(rx, z, FL + y, w_, d_, h)
for z, y, n in ((-1.38, .58, 6), (-2.15, .42, 9), (-4.60, .45, 5)): [H.box(("Kertas", "Tempel2", "Kertas")[k % 3], rx - .15 + rr.normal(0, .012), rx + .15 + rr.normal(0, .012), FL + y + k * .028, FL + y + k * .028 + .026, z - .11, z + .11) for k in range(n)]
for z, m in ((-3.55, "Krat"), (-3.97, "Krat merah")): crate(rx, z, FL, m, .40, .36, .30)
H.bin(rx, -6.25, FL, "Biru", .62, .19); H.lathe("Oranye", (rx - .05, FL, -6.75), [(0, 0), (0, .10), (.24, .13), (.24, .12), (.02, .09), (.02, 0)], 18); [H.rod("Kuning", (rx - .05, FL + .1, -6.75), (rx - .05 + u, FL + .42, -6.75 + v), .010, 5) for u, v in ((.05, .04), (-.06, .02), (0, -.07))]
for x, z, t in ((1.75, -3.2, .4), (1.75, -5.6, 1.2), (-.95, -8.6, 2.), (1.5, -7.2, .1), (-1.2, -1.2, .8)): c, s = np.cos(t), np.sin(t); H.quad("Kertas", *((x + a * c - b_ * s, FL + .004, z + a * s + b_ * c) for a, b_ in ((-.105, .148), (.105, .148), (.105, -.148), (-.105, -.148))))
# lamps on rods, conduit and boxes under the ceiling, cameras, sockets
for z in (-2.6, -5.4, -8.6):
    x = -.35; box("Rangka", x - .11, x + .11, 2.60, 2.64, z - .72, z + .72); box("White", x - .10, x + .10, 2.575, 2.60, z - .70, z + .70); [H.rod("Lamp", (x + u, 2.560, z - .66), (x + u, 2.560, z + .66), .016, 9) for u in (-.05, .05)]; [H.rod("Rangka", (x, 2.64, z + s * .5), (x, CH, z + s * .5), .008, 5) for s in (-1, 1)]
run(*wall_l, ((.3, 2.86), (11.6, 2.86)), .03, .014); [bar("Grey", *wall_l, u - .06, u + .06, 2.80, 2.92, 0, .06) for u in (1.6, 4.4, 7.2, 9.9)]; run(*wall_l, ((11.6, 2.86), (11.6, .3)), .03, .014); [run(*wall_l, ((u, 2.80), (u, 2.44)), .03, .010) for u in (2.35, 7.6)]
bi = ((XL, 0, -D + IN), R); run(*bi, ((.2, 2.86), (W - .3, 2.86)), .03, .014); H.camera_((XR - .55, 0, -D + IN), F, 2.55, (-.6, -.35, 1.)); H.camera_((XL + 2.1, 0, -IN), B, 2.62, (.2, -.35, -1.)); [bar("White", *wall_l, u_(kz) + s, u_(kz) + s + .11, FL + .34, FL + .45, 0, .012) for s in (.45, -.62, .60)]
H.quiet += ["Papan target", "Papan tagih", "Papan pengawas", "Ceiling", "Maklumat", *(f"Kertas{n}" for n in range(6))]
H.finish(sys.argv[1], "markas-pinjol", (W + .3, 4.51, D + .3), (XL + 1.3, 0, 2.6), use=dict(on="Buka pintu", off="Tutup pintu"), open=True, plain=("Papan", "Glass", "Air"))
