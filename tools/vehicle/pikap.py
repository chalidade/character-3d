"""Three small pickups from the vehicle sheet: open bed, tarpaulin, and one loaded for the stall. python3 pikap.py out-folder [name...]
The tailgate folds down with the doors."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
from shape import Mesh, box, lathe, loft, normals, tube, turned, unit
from cab import FW, K, MID, R, RW, SEAT, Metres, P, pickup, rect
from livery import BOLD, fit, split, stick, words, yellow_plate
from paint import srgb, worn
from scipy.ndimage import gaussian_filter

A = np.array
Z1, Z0, W, FL, H = .40, -2.20, .82, .74, .36                    # the bed: front, back, half width, floor, height of the sides
SW = lambda z, u: (900 - z / K, 952 - u / K)


class Pick(Metres):
    def __init__(self, plate, paint, face="Black", bumper="Trim", old=None):
        self.C, self.grips = pickup(yellow_plate(plate), paint, face, bumper); super().__init__(self.C); self.M = M = self.B.material; self.paint = paint
        M("PlateB", image=yellow_plate(plate), rough=.5); M("Under", (.045, .045, .048), .75, .2); M("Hook", (.30, .31, .32), .4, .7)
        if old: M("Paint", rough=.5, metal=.1, coat=.25, image=old)
        self.old = old is not None

    def ring(self, node, mat, at, prof, axis, seg=16):
        self.disc(node, mat, at, prof, axis, seg)

    def quad(self, node, mat, a, b, c, d, uv=((0, 0), (1, 0), (1, 1), (0, 1)), both=False):
        """Four corners in metres, anticlockwise from the outside."""
        q = A([P(*v) for v in (a, b, c, d)]); n = np.cross(A(b, float) - a, A(d, float) - a); n /= np.linalg.norm(n); n = A([-n[2], -n[1], n[0]]); t = A([(0, 1, 2), (0, 2, 3)]); g = np.cross(q[1] - q[0], q[2] - q[0]) @ n; m = Mesh(q, t if g > 0 else t[:, ::-1], np.tile(n, (4, 1)), A(uv, float)); self.add(node, mat, m)
        if both: self.add(node, mat, turned(m))

    def sheet(self, node, mat, G, UV, side=None, both=True):
        """A cloth from a grid of points in metres. side: a point that lies behind it."""
        G = A(G, float); m, n = G.shape[:2]; p = A([P(*v) for v in G.reshape(-1, 3)]); i, j = (v.ravel() for v in np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij")); c = i * n + j; t = np.vstack([np.stack([c, c + 1, c + n + 1], 1), np.stack([c, c + n + 1, c + n], 1)]); s = Mesh(p, t, uv=A(UV, float).reshape(-1, 2))
        if side is not None and ((p - A(P(*side))) * s.n).sum() < 0: s = turned(s)
        if side is not None: bad = np.linalg.norm(s.n, axis=1) < .5; s.n[bad] = unit(p[bad] - A(P(*side)))
        self.add(node, mat, s)
        if both: self.add(node, mat, turned(s.grow(-1)))

    def bed(self, tail=True, hooks=6):
        bx, bar = self.bx, self.bar; z0, z1, w, fl, h = Z0, Z1, W, FL, H
        for s in (1, -1): bx("Body", "Under", *sorted((s * .30, s * .38)), .42, .56, z0 + .05, 1.5); bx("Body", "Under", *sorted((s * (w - .10), s * (w - .03))), fl - .13, fl - .05, z0 + .02, z1 - .02)
        for z in np.linspace(z0 + .15, z1 - .15, 6): bx("Body", "Under", -w + .04, w - .04, fl - .14, fl - .06, z - .03, z + .03)
        bx("Body", "Bed", -w + .02, w - .02, fl - .06, fl - .004, z0 + .02, z1); bar("Body", "Under", (-.70, .316, -1.145), (.70, .316, -1.145), .035)
        for x in np.linspace(-w + .12, w - .12, 11): bx("Body", "Bed", x - .035, x + .035, fl - .006, fl + .006, z0 + .05, z1 - .05, .004)
        self.ring("Body", "Under", (0, .316, -1.145), [(-.09, 0), (-.09, .06), (-.05, .11), (.05, .11), (.09, .06), (.09, 0)], (0, 0, 1), 20)
        for s in (1, -1):                                           # leaf springs, mudflaps, lamps
            t = np.linspace(-1, 1, 9)
            for k in range(4): q = [(s * .56, .36 + .11 * v * v - k * .016, -1.145 + v * (.52 - .11 * k)) for v in t]; self.add("Body", "Under", tube([P(*v) for v in q], .013 / K, 4, .5))
            x0, x1 = sorted((s * w, s * (w - .035))); bx("Body", "Paint", x0, x1, fl - .02, fl + h, z0 + .035, z1, .008)
            a, b = sorted((s * w, s * (w + .016)))                   # pressed side: a frame, ribs between
            for y0, y1 in ((fl - .02, fl + .035), (fl + h - .06, fl + h + .012)): bx("Body", "Paint", *sorted((s * (w - .040), s * (w + .020))) if y1 > fl + h else (a, b), y0, y1, z0 + .035, z1, .008)
            for z in np.linspace(z0 + .07, z1 - .035, 6): bx("Body", "Paint", a, b, fl + .03, fl + h - .055, z - .028, z + .028, .008)
            bx("Body", "Paint", a, b, fl + .165, fl + .19, z0 + .06, z1 - .02, .006)
            for z in np.linspace(z0 + .20, z1 - .16, hooks): bar("Body", "Hook", (s * (w + .015), fl - .005, z), (s * (w + .045), fl - .012, z), .006, 6); bar("Body", "Hook", (s * (w + .045), fl - .012, z), (s * (w + .048), fl - .050, z), .006, 6)
            bx("Body", "Rubber", s * .71 - .13, s * .71 + .13, .22, .60, -1.62, -1.606, .004); bx("Body", "Rubber", s * .70 - .11, s * .70 + .11, .22, .46, .70, .713, .004)
            u, v = z0 - .035, z0 + .01; bx("Body", "Under", s * .60 - .19, s * .60 + .19, fl - .215, fl - .085, u + .012, v + .03, .01); bx("Body", "Red", s * .68 - .085, s * .68 + .085, fl - .20, fl - .10, u, v, .008); bx("Body", "Amber", s * .53 - .055, s * .53 + .055, fl - .20, fl - .10, u, v, .008); bx("Body", "Lens", s * .445 - .022, s * .445 + .022, fl - .20, fl - .10, u, v, .006)
            arch = [(s * (w - .10), .318 + .37 * np.sin(q), -1.145 + .40 * np.cos(q)) for q in np.linspace(.35, np.pi - .35, 11)]; self.add("Body", "Under", tube([P(*q) for q in arch], .020 / K, 6))
        bx("Body", "Paint", -w, w, fl - .02, fl + h, z1 - .035, z1, .008)
        bx("Body", "Under", -.80, .80, .42, .50, z0 + .02, z0 + .08, .012); bx("Body", "Under", -.62, -.44, .44, .62, z0 + .02, z0 + .06); bx("Body", "Under", .44, .62, .44, .62, z0 + .02, z0 + .06)
        bx("Body", "Under", -.18, .18, fl - .225, fl - .09, z0 + .02, z0 + .035, .006); self.pic("Body", "PlateB", -.165, .165, fl - .215, fl - .102, z0 + .018, back=True)
        # tank, battery box, spare wheel, exhaust
        self.ring("Body", "Hook", (-.60, .44, .05), [(-.26, 0), (-.26, .11), (-.24, .13), (.24, .13), (.26, .11), (.26, 0)], (0, 0, 1), 24); [self.ring("Body", "Under", (-.60, .44, .05 + q), [(-.015, .131), (-.015, .137), (.015, .137), (.015, .131)], (0, 0, 1), 24) for q in (-.15, .15)]
        bx("Body", "Under", .52, .76, .34, .58, -.12, .22, .015); bx("Body", "Under", .755, .77, .38, .54, -.08, .18, .01); e = [(.20, .34, .9), (.20, .33, 0), (.18, .34, -.6), (.18, .46, -1.1), (.20, .40, -1.7), (.24, .36, z0 - .02)]; self.add("Body", "Hook", tube([P(*q) for q in e], .020 / K, 9)); self.ring("Body", "Hook", (.19, .335, -.15), [(-.24, 0), (-.24, .06), (-.21, .075), (.21, .075), (.24, .06), (.24, 0)], (0, 0, 1), 18)
        # tailgate on its hinges
        T = "Tailgate" if tail else "Body"
        if tail: self.B.node(T, P(0, fl - .005, z0 + .018), "Body", extras=dict(openAngle=-1.62))
        bx(T, "Paint", -w + .004, w - .004, fl - .015, fl + h, z0, z0 + .034, .008)
        for y0, y1 in ((fl - .015, fl + .035), (fl + h - .055, fl + h + .010)): bx(T, "Paint", -w + .004, w - .004, y0, y1, z0 - .014, z0 + .001, .006)
        for x in (-w + .035, -.40, .40, w - .035): bx(T, "Paint", x - .028, x + .028, fl + .03, fl + h - .05, z0 - .014, z0 + .001, .006)
        for s in (1, -1): bx(T, "Hook", s * (w - .10) - .035, s * (w - .10) + .035, fl + h - .12, fl + h - .085, z0 - .034, z0 - .012, .004); bar(T, "Hook", (s * (w - .06), fl + h - .10, z0 - .03), (s * (w - .16), fl + h - .10, z0 - .03), .007, 6); [bar(T, "Under", (x - .05, fl - .012, z0 + .004), (x + .05, fl - .012, z0 + .004), .014, 8) for x in (s * .55, s * .18)]; bx("Body", "Hook", *sorted((s * (w + .018), s * (w + .030))), fl + h - .13, fl + h - .08, z0 + .05, z0 + .12, .004)

    def guard(self, top=2.13, mat="Paint", r=.022, rungs=(1.34, 1.72)):
        """Pipe frame behind the cab."""
        z, w = Z1 - .03, W - .05; q = [(-w, FL, z), (-w, top - .10, z), (-w + .10, top, z), (w - .10, top, z), (w, top - .10, z), (w, FL, z)]; self.add("Body", mat, tube([P(*v) for v in q], r / K, 10, smooth_=False)); [self.bar("Body", mat, (-w, y, z), (w, y, z), r * .8) for y in rungs]; [self.bar("Body", mat, (x, FL + H, z), (x, rungs[0], z), r * .6) for x in np.linspace(-.5, .5, 5)]

    def emblem(self, mark=True):
        """Our own badge between the lamps."""
        u = self.C.skin.front(A([[0., 586.]]))[0]; m = A([u - 16, 586, 0]); ax = A([-1., 0, 0]); self.add("Body", "Chrome", lathe([(0, 30), (5, 30), (8, 27), (8, 21), (5, 18), (5, 0)], m, ax, 6, sharp=20), lathe([(4, 9), (10, 8), (12, 0)], m, ax, 6, sharp=20))

    def finish(self, path, **more):
        if self.old:                                                # lay the worn paint round the body without a seam
            for (n, mat), ms in self.B.parts.items():
                if mat == "Paint":
                    for m in ms: w = np.abs(m.p[:, 2]); m.uv = np.stack([(m.p[:, 0] - w) / 1100, 1 - (m.p[:, 1] - .6 * w) / 550], 1)
            self.B.g.g["samplers"].append(dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)); i = self.B.g.g["materials"][self.B.mats["Paint"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]; self.B.g.g["textures"][i]["sampler"] = len(self.B.g.g["samplers"]) - 1
        self.C.save(path, dict(kind="car", seat=SEAT, passengers=[(505, 566, 165)], grips=self.grips, lights=[(70, 584, s * 260) for s in (1, -1)], **more))


def terbuka(out):
    """White city pickup, blue stripes on the doors."""
    H_ = Pick("00 1721 BAK", (.80, .80, .78)); H_.emblem(); H_.bed(); H_.guard(); C = H_.C; n = 900, 260; im = Image.new("RGBA", n, (60, 110, 170, 0)); d = ImageDraw.Draw(im)
    for k, (c, y0, y1, a, b) in enumerate((((44, 92, 158), 40, 96, 60, 880), ((120, 142, 164), 112, 146, 20, 760), ((44, 92, 158), 160, 178, 0, 620))): d.polygon([(a + 70, y0), (b, y0), (b - (y1 - y0) * 1.3, y1), (a, y1)], fill=(*c, 255))
    H_.M("Stripe", image=im, rough=.35)
    for s in (1, -1):
        e = "LR"[s < 0]; ar = (196, 500, 590, 610) if s > 0 else (196, 500, 590, 610); a = im if s > 0 else im; stick(C, "DoorF" + e, "Stripe", ar, "side", s, 2)
    w = words("MUATAN RINGAN", (44, 92, 158), 90, stretch=1.05); H_.M("Tulisan", image=w, rough=.5); h = .075; l = h * w.width / w.height; H_.pic("Tailgate", "Tulisan", -l / 2, l / 2, FL + .20, FL + .20 + h, Z0 - .0012, back=True); H_.finish(out)


def canvas(rgb=(44, 56, 84), n=1024, seed=5):
    a = np.random.default_rng(seed); y, x = np.mgrid[:n, :n]; g = lambda s, k: (lambda q: q / q.std() * k)(gaussian_filter(a.standard_normal((n, n)), s, mode="wrap")); c = A(rgb, float) * (1 + g(70, .06) + g(14, .035) + g(1, .03) + .02 * np.sin(x * 1.5) * np.sin(y * 1.5))[..., None]; dust = np.clip(g(60, .12) + g(9, .05) - .02, 0, .35)[..., None]; c = c * (1 - dust) + A((132, 128, 120)) * dust; im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for q in (n // 3, 2 * n // 3): d.line([(q, 0), (q, n)], fill=tuple(int(v * .66) for v in rgb), width=3); d.line([(q + 9, 0), (q + 9, n)], fill=tuple(int(v * 1.25) for v in rgb), width=2)
    return im


def terpal(out):
    """Dark teal, tarpaulin over hoops, rack on the roof, bull bar."""
    H_ = Pick("00 1845 TRP", (.022, .115, .130)); H_.emblem(); H_.bed(tail=False, hooks=8); M = H_.M; M("Canvas", image=canvas(), rough=.85, double=True); M("Rope", (.52, .47, .38), .9); w, top, eave, y0 = W + .035, 2.36, 2.16, FL + H - .10; zf, zb = Z1 + .02, Z0 - .05
    hoop = np.linspace(zf - .06, zb + .06, 5); half = lambda t: None
    # cross-section from the left hem over the top to the right one, by its length
    c = [(w, y0), (w - .005, 1.5), (w - .02, eave), (w - .10, eave + .11), (w - .35, top - .03), (0, top), (-w + .35, top - .03), (-w + .10, eave + .11), (-w + .02, eave), (-w + .005, 1.5), (-w, y0)]; from shape import line; q = line(c, .02); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; v = np.linspace(0, s[-1], 75); q = np.stack([np.interp(v, s, q[:, k]) for k in (0, 1)], 1); s = v / v[-1]; r = np.random.default_rng(4); f1, f2 = r.uniform(0, 6, 8), r.uniform(0, 6, 8)
    Z = np.linspace(zf, zb, 73); G, U = [], []
    for z in Z:
        d = np.abs(z - hoop).min(); g = np.clip(d / (hoop[0] - hoop[1]) * 2, 0, 1); sag = np.sin(g * np.pi / 2) ** 1.3; e = q.copy(); up = np.clip((q[:, 1] - eave + .05) / .2, 0, 1); side = 1 - up; hem = np.clip((eave - q[:, 1]) / .9, 0, 1)
        wr = .010 * np.sin(z * 9 + q[:, 1] * 7 * np.sign(q[:, 0]) + f1[0]) + .007 * np.sin(z * 17 - q[:, 1] * 11 + f1[1]) + .012 * np.sin(z * 23 + f1[2]) * hem ** 1.5; e[:, 0] -= np.sign(q[:, 0]) * side * (.030 * sag * np.sin(np.pi * np.clip(hem, 0, 1)) - wr); e[:, 1] -= up * (.045 * sag + .008 * np.sin(z * 13 + q[:, 0] * 6)); pull = hem ** 6 * .030 * (.5 - .5 * np.cos((z - Z0 - .20) / (Z1 - .16 - Z0 - .20) * 2 * np.pi * 7)); e[:, 1] += pull
        G.append(np.stack([e[:, 0], e[:, 1], 0 * s + z], 1)); U.append(np.stack([0 * s + (zf - z) / 1.3, s * 3], 1))
    G = A(G); H_.sheet("Body", "Canvas", G, U, (0, 1.6, -.9))
    for k, back in ((0, 0), (-1, 1)):                               # both ends, drawn in like a curtain
        rim_ = G[k]; n = len(rim_) // 2 + 1; L, Rr = rim_[:n], rim_[::-1][:n]; t = np.linspace(0, 1, 31); E = [(a[None] * (1 - t[:, None]) + b[None] * t[:, None]) for a, b in zip(L, Rr)]; E = A(E); x, y = E[..., 0], E[..., 1]; low = np.clip((eave - y) / .8, 0, 1); bump = (.012 * np.sin(x * 15 + f2[0]) + .016 * np.sin(x * 9 + y * 5 + f2[1])) * low + .010 * np.sin(y * 8 + x * 4); edge = np.clip((1 - np.abs(x) / w) * 6, 0, 1); E[..., 2] += (-1 if back else 1) * (.012 + np.abs(bump)) * edge; H_.sheet("Body", "Canvas", E, np.stack([x / 1.2 + .5, y / 1.2], -1), (0, 1.6, -.9), both=bool(back))
    rope = lambda p, k=.0055: H_.add("Body", "Rope", tube([P(*a) for a in p], k / K, 5, smooth_=False)); hz = np.linspace(Z0 + .20, Z1 - .16, 8)
    M("Ring", (.62, .60, .55), .35, .8)
    for s_ in (1, -1):                                             # rope from eyelet to hook and back
        path = []
        for i, z in enumerate(hz):
            path.append((s_ * (w + .012), FL - .045, z))
            if i < 7: m = (z + hz[i + 1]) / 2; path.append((s_ * (w + .012), y0 + .035 + .03, m)); H_.ring("Body", "Ring", (s_ * (w + .004), y0 + .065, m), [(-.004, .008), (.006, .010), (.006, .018), (-.004, .020)], (s_, 0, 0), 12)
        rope(path)
        for z in (hoop[0] - .02, hoop[-1] + .02): rope([(s_ * (w + .010), y, z + .05 * (-1) ** i) for i, y in enumerate(np.linspace(y0 + .08, eave - .10, 7))], .004)
    for i, y in enumerate(np.linspace(y0 + .10, eave - .05, 6)):
        for s_ in (1, -1): rope([(s_ * .05, y, zb - .046), (-s_ * .05, y + .10, zb - .046)], .0045); H_.ring("Body", "Ring", (s_ * .05, y, zb - .040), [(-.004, .008), (.006, .010), (.006, .018), (-.004, .020)], (0, 0, -1), 12)
    # rack on the roof
    M("Pipe", (.035, .037, .04), .45, .5); a0, a1, ww, y = 1.12, .50, .60, 2.17; loop = lambda y, g=0: [(-ww, y, a1), (-ww, y, a0 - .1), (-ww + .1, y, a0), (ww - .1, y, a0), (ww, y, a0 - .1), (ww, y, a1), (0, y, a1), (-ww, y, a1)]
    for yy in (y, y + .11): H_.add("Body", "Pipe", tube([P(*q) for q in loop(yy)], .013 / K, 8, smooth_=False))
    for x in np.linspace(-ww + .12, ww - .12, 7): H_.bar("Body", "Pipe", (x, y, a1), (x, y, a0), .008, 6)
    for x in (-ww, ww):
        for z in (a1 + .02, .82, a0 - .12): H_.bar("Body", "Pipe", (x, y - .13, z), (x, y + .11, z), .010, 6)
    # bull bar
    u = 2.17; b = [(-.56, .40, u - .13), (-.56, .46, u), (-.56, .78, u), (-.47, .87, u), (.47, .87, u), (.56, .78, u), (.56, .46, u), (.56, .40, u - .13)]; H_.add("Body", "Pipe", tube([P(*q) for q in b], .024 / K, 12, smooth_=False)); H_.bar("Body", "Pipe", (-.56, .52, u), (.56, .52, u), .022, 12); [H_.bar("Body", "Pipe", (x, .52, u), (x, .87, u), .016, 10) for x in (-.30, .30)]; [H_.bar("Body", "Pipe", (x, .52, u), (x, .50, u - .20), .016, 8) for x in (-.40, .40)]; H_.finish(out)


def crate_pic(rgb, seed):
    """The moulded side of a bottle crate."""
    im = Image.new("RGB", (256, 192), rgb); d = ImageDraw.Draw(im); dk, li = tuple(int(v * .30) for v in rgb), tuple(min(255, int(v * 1.25 + 12)) for v in rgb)
    d.rounded_rectangle((78, 14, 178, 40), 12, fill=dk)
    for x in range(16, 240, 38):
        for y0, y1 in ((56, 108), (122, 172)): d.rounded_rectangle((x, y0, x + 26, y1), 5, fill=dk); d.line([(x, y1 + 2), (x + 26, y1 + 2)], fill=li, width=2)
    d.line([(0, 3), (256, 3)], fill=li, width=5); d.line([(0, 48), (256, 48)], fill=li, width=3); a = np.asarray(im).astype(float) * (1 + np.random.default_rng(seed).normal(0, .02, (192, 256, 1))); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def carton_pic(rgb, word, seed):
    r = np.random.default_rng(seed); n = 256; a = np.ones((n, n, 3)) * rgb * (1 + (lambda q: q / q.std() * .05)(gaussian_filter(r.standard_normal((n, n)), (1, 30)))[..., None]); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); from PIL import ImageFont
    d.rectangle((0, 112, n, 140), fill=(206, 186, 140)); d.text((n / 2, 66), word, (96, 60, 34), ImageFont.truetype(BOLD, 40), anchor="mm"); d.rectangle((3, 3, n - 4, n - 4), outline=(134, 98, 62), width=3); [d.polygon([(x, 212), (x + 12, 192), (x + 24, 212)], fill=(96, 60, 34)) for x in (180, 210)]; return im


def warung(out):
    """Grey and rusty, loaded with crates, cartons and gas."""
    grey = (.27, .285, .295); H_ = Pick("00 1290 WRG", grey, bumper="Paint", old=worn(grey, .6, .85, (2048, 1024), seed=6)); H_.emblem(); H_.bed(); M = H_.M; H_.guard(2.12, "Under", .018); r = np.random.default_rng(8)
    from paint import wood; w_ = wood(seed=5); a = np.asarray(w_).astype(float); g = a.mean(-1, keepdims=True); M("Plank", image=Image.fromarray(np.clip((a * .35 + g * .65) * [1.12, 1.02, .86] * 1.45, 0, 255).astype(np.uint8)), rough=.85)
    def board(p, q, h, t, n):
        """A plank from p to q, h high and t thick along the direction n."""
        p, q, n = A(p, float), A(q, float), A(n, float); u = A([0, h / 2, 0]) if abs((q - p)[1]) < .3 else np.cross(n, unit(q - p)) * h / 2; o = r.uniform(0, .7); l = np.linalg.norm(q - p); uv = ((0, o), (l, o), (l, o + .2), (0, o + .2)); m = n * t / 2
        for a_, b_, c_, d_ in ((p - u + m, q - u + m, q + u + m, p + u + m), (q - u - m, p - u - m, p + u - m, q + u - m), (p + u + m, q + u + m, q + u - m, p + u - m), (p - u - m, q - u - m, q - u + m, p - u + m), (q - u + m, q - u - m, q + u - m, q + u + m), (p - u - m, p - u + m, p + u + m, p + u - m)): H_.quad("Body", "Plank", a_, b_, c_, d_, uv, both=False)
    for s in (1, -1):
        x = s * (W + .045); e = (0, 0, s)
        for y in (1.26, 1.44, 1.62): board((x, y + r.uniform(-.01, .01), Z1 - .02), (x, y + r.uniform(-.015, .015), Z0 + .02), .085, .022, (s, 0, 0)) if s > 0 else board((x, y, Z0 + .02), (x, y + r.uniform(-.015, .015), Z1 - .02), .085, .022, (s, 0, 0))
        for z in (Z1 - .15, -.90, Z0 + .20): H_.bx("Body", "Plank", *sorted((s * (W + .012), s * (W + .034))), FL + .10, 1.70, z - .035, z + .035, .003)
    # crates: red, green, blue, with bottles or snacks in them
    cols = dict(CrR=(178, 34, 32), CrG=(30, 112, 58), CrB=(28, 72, 150)); [M(k, image=crate_pic(v, i), rough=.5) for i, (k, v) in enumerate(cols.items())]; M("CapA", (.62, .06, .05), .3, .5); M("CapB", (.80, .62, .10), .3, .4); M("BottleG", (.02, .10, .045), .08, coat=1); M("Snack", (.72, .46, .10), .5); M("SnackB", (.60, .16, .06), .5); M("Deep", (.02, .02, .022), .9)
    cw, cd, ch = .46, .36, .30
    def crate(mat, x, y, z, fill, yaw=0.):
        x0, x1, z0, z1 = x - cw / 2, x + cw / 2, z - cd / 2, z + cd / 2; c = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
        for i in range(4): a, b = c[i], c[(i + 1) % 4]; H_.quad("Body", mat, (a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + ch, b[1]), (a[0], y + ch, a[1])); i_ = lambda p: (x + (p[0] - x) * .92, z + (p[1] - z) * .90); a, b = i_(a), i_(b); H_.quad("Body", mat, (b[0], y + ch * .4, b[1]), (a[0], y + ch * .4, a[1]), (a[0], y + ch, a[1]), (b[0], y + ch, b[1]), ((0, .97), (1, .97), (1, .99), (0, .99)))
        i_ = [(x + (p[0] - x) * .92, z + (p[1] - z) * .90) for p in c]; [H_.quad("Body", mat, (c[i][0], y + ch, c[i][1]), (c[(i + 1) % 4][0], y + ch, c[(i + 1) % 4][1]), (i_[(i + 1) % 4][0], y + ch, i_[(i + 1) % 4][1]), (i_[i][0], y + ch, i_[i][1]), ((0, .97), (1, .97), (1, .99), (0, .99))) for i in range(4)]; H_.quad("Body", "Deep", *[(p[0], y + ch * .55, p[1]) for p in i_])
        if fill == "bottles":
            for i in range(6):
                for j in range(4): q = (x + (i - 2.5) * .068, y + .05, z + (j - 1.5) * .078); H_.ring("Body", "BottleG", q, [(.11, .029), (.18, .027), (.215, .012), (.255, .011)], (0, 1, 0), 8); H_.ring("Body", "CapA" if (i + j) % 3 else "CapB", q, [(.250, .0135), (.264, .0135), (.266, 0)], (0, 1, 0), 8)
        elif fill == "snacks":
            for i in range(26):
                a, e = r.uniform(-.17, .17), r.uniform(-.12, .12); h = y + ch * .80 + .06 * (1 - (a / .2) ** 2) * (1 - (e / .15) ** 2) + r.uniform(0, .03); t = r.uniform(0, 3); k = A([np.cos(t), 0, np.sin(t)]); H_.ring("Body", "Snack" if i % 4 else "SnackB", tuple(A([a + x, h, e + z]) - k * .04), [(0, 0), (.004, .020), (.03, .034), (.05, .034), (.076, .020), (.08, 0)], tuple(k), 7)
    y = FL + .008; zz = Z1 - .06 - cd / 2
    for i, row in enumerate((("CrR", "CrG", "CrR"), ("CrB", "CrR", "CrG"), ("CrG", "CrB", "CrB"))):
        for j, m in enumerate(row):
            for k in range(3 if i < 2 else 2): crate(list(cols)[(list(cols).index(m) + k * (i + 1)) % 3], (j - 1) * (cw + .03), y + k * (ch + .002), zz - i * (cd + .02) + r.uniform(-.008, .008), (("snacks", "bottles")[(i + j) % 2]) if k == (2 if i < 2 else 1) else None)
    M("BoxA", image=carton_pic(A((188, 142, 92)), "MI INSTAN", 1), rough=.85); M("BoxB", image=carton_pic(A((172, 126, 80)), "KECAP", 2), rough=.85); M("BoxC", image=carton_pic(A((196, 154, 104)), "BISKUIT", 3), rough=.85)
    def carton(m, x, y, z, w, h, d, yaw):
        c, s = np.cos(yaw), np.sin(yaw); q = lambda a, b, e: (x + a * w / 2 * c + e * d / 2 * s, y + b * h, z - a * w / 2 * s + e * d / 2 * c); v = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
        for i in range(4): a, b = v[i], v[(i + 1) % 4]; H_.quad("Body", m, q(a[0], 0, a[1]), q(b[0], 0, b[1]), q(b[0], 1, b[1]), q(a[0], 1, a[1]))
        H_.quad("Body", m, *(q(a, 1, e) for a, e in v), ((0, .30), (1, .30), (1, .56), (0, .56)))
    for a in (("BoxA", -.50, y, -1.05, .50, .34, .40, .05), ("BoxB", .02, y, -1.02, .46, .40, .40, -.06), ("BoxC", .53, y, -1.04, .48, .32, .42, .04), ("BoxB", -.48, y + .34, -1.06, .46, .32, .38, .12), ("BoxA", .05, y + .40, -1.02, .50, .32, .38, .03), ("BoxC", .52, y + .32, -1.05, .46, .36, .38, -.10), ("BoxC", -.20, y + .73, -1.03, .44, .24, .34, .18), ("BoxB", -.52, y, -1.52, .50, .38, .42, -.05)): carton(*a)
    M("Gas", (.12, .40, .06), .45, .2, coat=.4); M("Brass", (.60, .42, .14), .3, .8)
    for x, z in ((.0, -1.50), (.30, -1.52), (.60, -1.50), (.46, -1.80), (.14, -1.82)):
        c = (x, y, z); g = 1.02; H_.ring("Body", "Gas", c, [(0, 0), (0, .092), (.03, .097), (.035, .110), (.06, .128), (.21, .129), (.255, .112), (.285, .068), (.295, .03), (.30, 0)], (0, 1, 0), 26); H_.ring("Body", "Brass", (x, y + .29, z), [(0, .017), (.05, .017), (.055, 0)], (0, 1, 0), 10); t = np.linspace(.5, 2 * np.pi - .5, 17) + r.uniform(0, 6); H_.add("Body", "Gas", tube([P(x + .075 * np.cos(a), y + .43, z + .075 * np.sin(a)) for a in t], .010 / K, 6)); [H_.bar("Body", "Gas", (x + .075 * np.cos(a), y + .27, z + .075 * np.sin(a)), (x + .075 * np.cos(a), y + .43, z + .075 * np.sin(a)), .010, 6) for a in t[[1, 6, 11, 15]]]
    M("Tali", (.45, .36, .20), .9); hi = y + 3 * ch + .10                                                                               # rope over the crates
    for z in (zz, zz - .38): H_.add("Body", "Tali", tube([P(*q) for q in ((-W - .06, FL, z), (-W + .06, hi - .10, z), (-.6, hi + .02, z), (0, hi + .03, z), (.6, hi + .02, z), (W - .06, hi - .10, z), (W + .06, FL, z))], .007 / K, 6, smooth_=False))
    H_.finish(out)


def biru_tua(out):
    """The plain working pickup, navy blue."""
    H_ = Pick("00 1455 NVY", (.018, .040, .115)); H_.emblem(); H_.bed(); H_.guard(1.95); H_.finish(out)


def boks(out):
    """The box van: an aluminium body with ribs, corner posts and two doors at the back."""
    H_ = Pick("00 1808 BOX", (.80, .80, .78)); H_.emblem(); H_.bed(tail=False); bx, M = H_.bx, H_.M; M("Boks", (.70, .72, .74), .42, .35); M("Sudut", (.46, .48, .50), .35, .6); w, y0, y1, z0, z1 = .90, FL - .06, 2.52, Z0 - .12, Z1 + .02
    bx("Body", "Sudut", -w, w, y0 - .05, y0 + .02, z0, z1); bx("Body", "Boks", -w + .01, w - .01, y1 - .02, y1, z0 + .01, z1 - .01, .006); bx("Body", "Boks", -w + .02, w - .02, y0, y1, z1 - .03, z1 - .01, .004); bx("Body", "Under", -w + .05, w - .05, y0 + .02, y0 + .03, z0 + .05, z1 - .05, .002)
    for s in (1, -1):
        a, b = sorted((s * (w - .012), s * (w - .032))); bx("Body", "Boks", a, b, y0, y1, z0 + .02, z1 - .02, .004)
        for z in np.linspace(z0 + .12, z1 - .12, 15): bx("Body", "Boks", *sorted((s * (w - .013), s * (w - .001))), y0 + .07, y1 - .07, z - .035, z + .035, .005)
        for z in (z0 + .025, z1 - .025): bx("Body", "Sudut", *sorted((s * (w - .05), s * (w + .008))), y0, y1 + .01, z - .03, z + .03, .008)
        for y in (y0 + .02, y1 - .015): bx("Body", "Sudut", *sorted((s * (w - .04), s * (w + .008))), y - .035, y + .035, z0, z1, .008)
        for z in (z0 + .06, -.9, z1 - .06): bx("Body", "Red" if z < -2 else "Amber", *sorted((s * (w + .006), s * (w + .018))), y0 - .02, y0 + .015, z - .045, z + .045, .004)
        n = "DoorB" + "LR"[s < 0]; H_.B.node(n, P(s * (w - .03), y0, z0 + .02), "Body", extras=dict(openAngle=round(s * 1.9, 2))); a, b = sorted((s * .006, s * (w - .05))); bx(n, "Boks", a, b, y0 + .05, y1 - .05, z0, z0 + .03, .006)      # rear doors
        for q in ((a, b, y0 + .05, y0 + .11), (a, b, y1 - .11, y1 - .05), (a, a + .05, y0 + .05, y1 - .05), (b - .05, b, y0 + .05, y1 - .05)): bx(n, "Sudut", *q, z0 - .010, z0 + .002, .004)
        for x in (s * .14, s * .30): H_.bar(n, "Chrome", (x, y0 + .02, z0 - .028), (x, y1 - .03, z0 - .028), .012); [bx(n, "Hook", x - .03, x + .03, y - .02, y + .02, z0 - .04, z0 - .008, .004) for y in (y0 + .16, 1.55, y1 - .16)]; H_.bar(n, "Hook", (x, 1.18, z0 - .04), (x + s * .13, 1.18, z0 - .045), .010)
        [bx("Body", "Hook", *sorted((s * (w - .06), s * (w + .012))), y - .05, y + .05, z0 - .014, z0 + .004, .004) for y in (y0 + .25, 1.6, y1 - .25)]
    for x in (-.6, 0, .6): bx("Body", "Red", x - .05, x + .05, y1 - .035, y1 - .008, z0 - .018, z0, .004)
    H_.finish(out)


ALL = {"pikap-biru-tua": biru_tua, "mobil-boks": boks, "pikap-bak": terbuka, "pikap-terpal": terpal, "pikap-warung": warung}
if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](f"{sys.argv[1]}/{n}.glb")
