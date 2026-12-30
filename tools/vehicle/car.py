"""Car bodies out of their three views.

The body is everything inside three outlines at once: the side view (bent backwards towards the corners, as cars
are seen from above), and the half-width at every place of the side view. Edges between them are rounded.
Doors, tailgate, windows and lamps are then cut out of that skin.
"""
import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from skimage.measure import marching_cubes
from shape import Build, Mesh, box, crease, curve, cut, lathe, line, loft, mapped, panel, plate, poly, rim, solid, tube, turned, unit
from wheels import rod, tyre


class Skin:
    def __init__(self, outline, width, bow, crown, edge=42, folds=(), cell=22, soft=5):
        """bow: how far (front, rear) the skin runs back at half-width `at`; crown: drop of the roof there."""
        s = poly(outline); x0, y0, x1, y1 = s.bounds
        self.c, self.o = 3., np.array([x0 - 330, y0 - 120])
        gx, gy = np.meshgrid(np.arange(self.o[0], x1 + 330, 3.), np.arange(self.o[1], y1 + 120, 3.))
        shapely.prepare(s); q = np.stack([gx.ravel(), gy.ravel()], 1)
        d = shapely.distance(s.boundary, shapely.points(q)) * np.where(shapely.contains_xy(s, *q.T), -1, 1)
        self.s = gaussian_filter(d.reshape(gx.shape), soft / 3)
        self.w = gaussian_filter(crease(width, folds)(q).reshape(gx.shape), soft / 2)
        self.bow, self.crown, self.edge, self.x = bow, crown, edge, (x0, y0, x1, y1)
        m = 40; ax = [np.arange(x0 - m, x1 + m, cell), np.arange(y0 - m, y1 + m, cell), np.arange(0, self.w.max() + m, cell)]
        G = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
        p, t, _, _ = marching_cubes(self(G.reshape(-1, 3)).reshape(G.shape[:3]), 0)
        p = p * cell + [ax[0][0], ax[1][0], 0]; mid = p[:, 2] < 1e-3
        for _ in range(5):
            g = self.slope(p); p = p - g * (self(p) / np.maximum((g ** 2).sum(1), .05))[:, None]
            p[mid, 2] = 0
        n = unit(self.slope(p)); n[mid, 2] = 0
        m = Mesh(p, t, unit(n))
        c = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        if np.einsum("ij,ij->i", c, m.n[t[:, 0]]).sum() < 0:
            m.t = t[:, ::-1]
        self.half = m; self.mesh = m.both()

    def at(self, a, u, v):
        return map_coordinates(a, [(v - self.o[1]) / self.c, (u - self.o[0]) / self.c], order=1, mode="nearest")

    def __call__(self, p):
        u, v, w = p[:, 0], p[:, 1], np.abs(p[:, 2])
        x0, _, x1, _ = self.x; f = (u - x0) / (x1 - x0)
        (bf, br, at, pw), (cr, cat) = self.bow, self.crown
        k = np.minimum(w / at, 1.25) ** pw
        b = k * (bf * np.clip((.62 - f) / .4, 0, 1) - br * np.clip((f - .5) / .4, 0, 1))
        s = self.at(self.s, u - b, v - cr * (w / cat) ** 2 * np.clip((640 - v) / 250, 0, 1))
        d = (w - self.at(self.w, u, v)) * .97
        e = self.edge(p) if callable(self.edge) else self.edge
        return np.minimum(np.maximum(s, d) + e, 0) + np.hypot(np.maximum(s + e, 0), np.maximum(d + e, 0)) - e

    def slope(self, p, h=1.5):
        return np.stack([self(p + h * e) - self(p - h * e) for e in np.eye(3)], 1) / (2 * h)

    def seek(self, q, ax, start, stop):
        """Where a line along one axis first meets the skin."""
        q = np.asarray(q, float); i, j = [k for k in range(3) if k != ax]
        if ax == 0: i, j = 2, 1                                 # front view: (w, v)
        p = np.zeros((len(q), 3)); p[:, i], p[:, j] = q[:, 0], q[:, 1]
        n = 60; a = np.full(len(q), float(start)); done = np.zeros(len(q), bool); step = (stop - start) / n
        for _ in range(n):
            p[:, ax] = a + step; hit = self(p) < 0; done |= hit
            a = np.where(done, a, a + step)
        lo, hi = a, a + step
        for _ in range(12):
            mid = (lo + hi) / 2; p[:, ax] = mid; ins = self(p) < 0
            lo, hi = np.where(ins, lo, mid), np.where(ins, mid, hi)
        return hi

    side = lambda s, q: s.seek(q, 2, s.w.max() + 20, 0)         # (u, v) -> w
    front = lambda s, q: s.seek(q, 0, s.x[0] - 20, (s.x[0] + s.x[2]) / 2)   # (w, v) -> u
    back = lambda s, q: s.seek(q, 0, s.x[2] + 20, (s.x[0] + s.x[2]) / 2)
    top = lambda s, q: s.seek(q, 1, s.x[1] - 20, s.x[3])       # (u, w) -> v


def sym(pts):
    """Mirror an outline (w, v) given from the middle outwards and back."""
    p = np.array(pts, float)
    return np.vstack([p, [q * [-1, 1] for q in p[::-1] if abs(q[0]) > 1e-6]])


def number_plate(text="B 1227 SIM", low="12·31"):
    im = Image.new("RGB", (512, 176), (16, 16, 18)); d = ImageDraw.Draw(im)
    f = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
    d.rounded_rectangle((7, 7, 505, 169), 14, outline=(225, 225, 225), width=5)
    d.text((256, 74), text, (235, 235, 235), f(74), anchor="mm"); d.text((256, 143), low, (225, 225, 225), f(32), anchor="mm")
    return im


def gauges():
    im = Image.new("RGB", (768, 256), (12, 12, 14)); d = ImageDraw.Draw(im)
    f = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
    for x, r, n, a in ((140, 88, 8, 200), (384, 112, 9, 170), (628, 88, 5, 230)):
        d.ellipse((x - r, 128 - r, x + r, 128 + r), fill=(24, 24, 27), outline=(170, 170, 175), width=5)
        for i in range(n * 4 - 3):
            t = np.radians(140 + 260 * i / (n * 4 - 4)); k = .74 if i % 4 == 0 else .82
            d.line([(x + r * q * np.cos(t), 128 + r * q * np.sin(t)) for q in (k, .9)], fill=(235, 235, 235), width=5 if i % 4 == 0 else 2)
            if i % 4 == 0:
                d.text((x + r * .56 * np.cos(t), 128 + r * .56 * np.sin(t)), str(i // 4 * (20 if r > 100 else 1)), (225, 225, 225), f(16), anchor="mm")
        t = np.radians(a); d.line([(x, 128), (x + r * .75 * np.cos(t), 128 + r * .75 * np.sin(t))], fill=(225, 60, 40), width=6)
        d.ellipse((x - 11, 117, x + 11, 139), fill=(60, 60, 64))
    return im


def radio():
    im = Image.new("RGB", (512, 320), (30, 31, 33)); d = ImageDraw.Draw(im)
    f = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
    d.rounded_rectangle((90, 28, 422, 170), 8, fill=(10, 22, 30), outline=(90, 90, 95), width=3)
    d.text((256, 82), "09:41", (150, 215, 235), f(58), anchor="mm"); d.text((256, 140), "FM 101.4", (150, 215, 235), f(26), anchor="mm")
    for x in (48, 464):
        for y in (52, 100, 148):
            d.rounded_rectangle((x - 26, y - 17, x + 26, y + 17), 5, fill=(52, 53, 56))
    for x in (110, 402):
        d.ellipse((x - 48, 202, x + 48, 298), fill=(18, 18, 20), outline=(160, 160, 165), width=6); d.line((x, 250, x + 18, 222), fill=(230, 230, 230), width=6)
    for x in range(190, 330, 34):
        d.rounded_rectangle((x, 236, x + 26, 264), 4, fill=(60, 61, 64))
    return im


class Car:
    def __init__(self, scale, middle, ground, paint, skin, wheels, r, seat=(.10, .095, .09), trim=(.035, .035, .038), light=(.05, .05, .053)):
        self.B = B = Build(scale, (middle, ground)); self.skin = skin; self.wheels, self.r = wheels, r
        M = B.material
        M("Paint", paint, .32, .15, coat=1); M("Black", (.012, .012, .013), .28, coat=.7); M("Dark", (.016, .016, .017), .8, double=True)
        M("Trim", trim, .75, double=True); M("Light", light, .8, double=True); M("Seat", seat, .9); M("Rubber", (.018, .018, .02), .9)
        M("Glass", (.035, .045, .05), .04, coat=1, alpha=.52, double=True); M("Lens", (.9, .93, .95), .03, coat=1, alpha=.2, double=True)
        M("Chrome", (.86, .87, .88), .12, 1); M("Alloy", (.60, .61, .63), .30, .85, coat=.5); M("Lamp", (.95, .96, 1), .1, .6, glow=(.35, .35, .33))
        M("Housing", (.16, .165, .175), .3, .7); M("Red", (.42, .008, .012), .12, glow=(.10, 0, 0), coat=1); M("Amber", (.8, .28, .03), .2, coat=1)
        M("Mirror", (.75, .8, .84), .04, 1); M("Plate", image=number_plate(), rough=.5); M("Gauges", image=gauges(), rough=.3, glow=None); M("Radio", image=radio(), rough=.3)
        B.node("Body")
        self.rest = skin.mesh

    # --- cutting ---------------------------------------------------------------
    def nose(self, p):                                          # around the front corner: sideways first, then back
        return np.stack([np.abs(p[:, 2]) + p[:, 0] - self.skin.x[0], p[:, 1]], 1)

    def tail(self, p):
        return np.stack([np.abs(p[:, 2]) + self.skin.x[2] - p[:, 0], p[:, 1]], 1)

    def sheet(self, node, m, mat="Paint", lining="Trim", deep=16):
        """A cut-out of the skin with its folded edge and the inside of it."""
        self.B.add(node, mat, m, rim(m, deep))
        if lining:
            self.B.add(node, lining, turned(m.grow(-deep)))

    def lamp(self, outline, plane, toward, border=3):
        """Cut a lamp out of the body, with a thin black joint around it. Returns its skin."""
        o = poly(outline); a, self.rest = cut(self.rest, o, plane, toward)
        a, b = cut(a, o.buffer(-border), plane, toward)
        self.B.add("Body", "Black", b.grow(-1), rim(a.grow(-1), 20))
        return a

    def seams(self, m, node, plane, toward, *paths, width=3.2):
        for p in paths:
            a, m = cut(m, LineString(p).buffer(width / 2), plane, toward)
            self.B.add(node, "Dark", a.grow(-1.5))
        return m

    @staticmethod
    def bowl(m, c, r, deep):
        """Push a round piece of the side in, deepest in its middle."""
        d = np.clip(1 - (np.hypot(m.p[:, 0] - c[0], m.p[:, 1] - c[1]) / r) ** 2, 0, 1)
        q = m.p - m.n * (deep * d)[:, None]
        n = m.n.copy(); n[:, :2] += -np.sign(m.p[:, 2:3]) * 0 + (np.array(c) - m.p[:, :2]) / r * (2 * deep / r)
        return Mesh(q, m.t, unit(n), m.uv)

    def pane(self, node, m, outline, plane, toward, band=0, mat="Glass"):
        """Take a window out of m; `band` keeps a black border on the glass."""
        o = poly(outline); w, m = cut(m, o, plane, toward)
        if band:
            g, b = cut(w, o.buffer(-band, join_style=1).buffer(-band).buffer(band), plane, toward)
            self.B.add(node, "Black", b.grow(-3), turned(b.grow(-7))); w = g
        self.B.add(node, mat, w.grow(-3))
        return m

    def mirrors(self, sh, u, foot, both=("L", "R"), mat="Paint"):
        """Door mirrors: outline (w, v) in the front view, u of their front, foot: path of the arm."""
        sh = curve(sh, 6); w0 = sh[:, 0].min()
        for s, e in ((1, "L"), (-1, "R")):
            k = (lambda m: m) if s > 0 else (lambda m: m.mirror())
            add = lambda mat, *m: self.B.add("DoorF" + e, mat, *[k(x) for x in m])
            add(mat, panel(sh, lambda q: u + .35 * (q[:, 0] - w0), 46, 26, 26, 12, plane="front", both=False))
            add("Black", plate(poly(sh).buffer(-1), u + 50, u + 30, "front"), tube(foot, [12, 13, 14], 10)); add("Mirror", plate(poly(sh).buffer(-8), u + 50, u + 53, "front"))

    def handle(self, node, m, c, s):
        """A pull handle over a round dip in the door."""
        d, m = cut(m, Point(c).buffer(27), "side", s); self.B.add(node, "Paint", self.bowl(d, c, 27, 11)); self.B.add(node, "Trim", turned(d.grow(-22)))
        u, v = c[0] + 5, c[1] - 2; W = lambda x, y: self.skin.side(np.array([[x, y]], float))[0]
        h = tube([(x, v + y, W(x, v + y) + z) for x, y, z in ((u - 58, 8, 2), (u - 45, 6, 11), (u + 40, -3, 12), (u + 56, -4, 4))], [9, 12, 12, 11], 10, .6, up=(0, 0, 1))
        self.B.add(node, "Paint", h if s > 0 else h.mirror())
        return m

    def window(self, node, m, zone, glass, toward):
        """A blackened area of the side with a pane in it."""
        z, m = cut(m, poly(zone), "side", toward); z = self.pane(node, z, glass, "side", toward)
        self.sheet(node, z, "Black", None, 8); self.B.add(node, "Dark", turned(z.grow(-8)))
        return m

    def cockpit(self, du=0, dv=0, lower="Trim", half=318, deep=1, w0=172):
        """Dashboard and steering wheel, for a driver on the right. deep: depth of the dashboard; w0: how far the wheel is from the middle."""
        dash = lambda p: [(716 - (716 - x) * deep, y) for x, y in p]
        add = lambda node, mat, *m: self.B.add(node, mat, *[x.move((du, dv, 0)) for x in m])
        add("Body", "Trim", solid(curve(dash([(540, 408), (590, 401), (660, 402), (712, 424), (716, 458), (690, 496), (672, 520), (600, 540), (548, 520)]), 10), half, 26, 24))
        add("Body", lower, solid(curve(dash([(540, 490), (690, 490), (694, 510), (672, 570), (600, 610), (540, 610)]), 10), half, 20, 24))
        add("Body", "Light", box((690, 610, 0), (70, 190, 170), 16)); add("Body", "Radio", mapped(plate(Polygon([(-75, 440), (75, 440), (75, 540), (-75, 540)]), 700, 713, "front"), "front", (75, 440, -75, 540)))
        add("Body", "Trim", solid(curve([(640, 398), (690, 380), (726, 392), (720, 452), (650, 452)], 8), 92, 14, 16).move((0, 0, -w0)))
        add("Body", "Gauges", mapped(plate(Polygon([(-w0 - 78, 398), (78 - w0, 398), (78 - w0, 450), (-w0 - 78, 450)]), 716, 729, "front"), "front", (78 - w0, 398, -w0 - 78, 450)))
        for w in (-half + 33, -40, 40, half - 33):
            add("Body", "Black", box((712, 420, w), (18, 34, 54), 5))
        tilt = .42; c = np.array([756, 470, -float(w0)])
        self.B.node("SteeringWheel", c + [du, dv, 0], "Body", tilt=-tilt)
        ax = np.array([np.cos(tilt), -np.sin(tilt), 0]); t = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        add("SteeringWheel", "Black", lathe(np.stack([8 * np.sin(t), 82 + 8 * np.cos(t)], 1), c, ax, 40, closed=True), lathe([(-14, 0), (-14, 30), (4, 28), (8, 0)], c, ax, 24))
        for q in (np.array([0, 0, 1.]), np.array([0, 0, -1.]), np.array([np.sin(tilt), np.cos(tilt), 0])):
            add("SteeringWheel", "Housing", tube([c + q * 22, c + q * 78], [13, 8], 10, .5, up=ax, smooth_=False))
        add("Body", "Black", rod(c - ax * 90, c - ax * 12, 20), rod((780, 700, 0), (800, 640, 0), 8), rod((802, 640, 0), (806, 618, 0), 15))
        return [tuple(c + [du, dv, z]) for z in (82, -82)]

    # --- things on the skin -------------------------------------------------------
    def on(self, where, lift=0):
        f = getattr(self.skin, where); s = dict(side=1, front=-1, back=1, top=-1)[where]
        return lambda q: f(q) + s * lift

    def strip(self, node, mat, where, path, r, lift=0, flat=1, seg=8, both=False, step=14):
        """A bar laid along the skin."""
        q = line(path, step); d = self.on(where, lift)(q)
        P = dict(side=lambda: np.stack([q[:, 0], q[:, 1], d], 1), top=lambda: np.stack([q[:, 0], d, q[:, 1]], 1)).get(where, lambda: np.stack([d, q[:, 1], q[:, 0]], 1))()
        if not np.isscalar(r):
            r = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(r)), r)
        m = tube(P, r, seg, flat, smooth_=False); self.B.add(node, mat, m.both() if both else m)

    # --- wheels --------------------------------------------------------------------
    def make_wheels(self, w, width, spokes, arch):
        B, r = self.B, self.r; R = r * .715
        for n, (u, v) in zip(("Front", "Rear"), self.wheels):
            for s, e in ((1, "L"), (-1, "R")):
                c = np.array([u, v, s * w], float); par = "Body"
                if n == "Front":
                    B.node("Steer" + e, c, "Body"); par = "Steer" + e
                node = f"Wheel{n}{e}"; B.node(node, c, par); h = width / 2
                B.add(node, "Rubber", tyre(c, r, width, R, "car", 48, .18))
                B.add(node, "Alloy", lathe([(h * .84, R), (h * .86, R * .95), (h * .55, R * .90), (-h * .8, R * .88), (-h * .8, R)], c, seg=60) if s > 0 else lathe([(h * .8, R), (h * .8, R * .88), (-h * .55, R * .90), (-h * .86, R * .95), (-h * .84, R)], c, seg=60))
                deep = lambda x: w + h * (.72 - .40 * np.clip(1 - x / R, 0, 1) ** 1.3)
                face = lathe([(h * .50, R * .885), (h * .70, R * .90), (h * .80, R * .93), (h * .80, R * .985), (h * .3, R)], (u, v, w), seg=60) + lathe([(h * .1, R * .30), (h * .30, R * .30), (h * .36, R * .27), (h * .36, 0)], (u, v, w), seg=30)
                for path, r0, r1 in spokes:                             # (angle, radius) in degrees and parts of the rim
                    x = line(path, 3) if len(path) > 2 else np.linspace(*path, 8)
                    t, q = np.radians(x[:, 0]), x[:, 1] * R
                    face += tube(np.stack([u + q * np.cos(t), v + q * np.sin(t), deep(q)], 1), np.linspace(r0, r1, len(x)) * R, 8, .55, up=(0, 0, 1), smooth_=False)
                bolts = [Point(u + R * .22 * np.cos(a), v + R * .22 * np.sin(a)) for a in np.arange(5) * 2 * np.pi / 5]
                nuts = [rod((b.x, b.y, w + h * .4), (b.x, b.y, w + h * .52), R * .045, 8) for b in bolts]
                cap = lathe([(h * .3, R * .12), (h * .52, R * .12), (h * .56, R * .09), (h * .57, 0)], (u, v, w), seg=24)
                back = lathe([(-2, 0), (-2, R * .72), (6, R * .72), (6, 0)], (u, v, w), seg=36)
                put = (lambda m: m) if s > 0 else (lambda m: m.mirror())
                B.add(node, "Alloy", put(face)); B.add(node, "Housing", put(cap), *[put(x) for x in nuts]); B.add(node, "Dark", put(back))
            a = np.linspace(np.radians(168), np.radians(372), 28)          # wheel housing
            well = [[(u + arch * np.cos(t), v + arch * np.sin(t), x) for x in np.linspace(w - width * .9, self.skin.side(np.array([[u + arch * np.cos(t), min(v + arch * np.sin(t), v)]]))[0] - 6, 5)] for t in a]
            m = loft(well); B.add("Body", "Dark", m.both(), plate(Point(u, v).buffer(arch + 2).intersection(shapely.box(u - 400, v - 400, u + 400, v + 40)), w - width * .9 - 3, w - width * .9, both=True))

    # --- inside ----------------------------------------------------------------------
    def seat(self, u, v, w, half, lean=.32, tall=250, both=True, long=205, head=True):
        c = solid(curve([(u - long, v + 8), (u - long * .5, v - 6), (u - 8, v + 14), (u + 22, v + 45), (u - 10, v + 76), (u - long * .9, v + 70), (u - long - 14, v + 40)], 8), half, 26, 20)
        b = solid(curve([(u - 18, v + 48), (u - 26, v - 20), (u - 24, v - tall * .55), (u - 14, v - tall), (u + 14, v - tall - 6), (u + 34, v - tall * .55), (u + 40, v + 40), (u + 14, v + 66)], 8), lambda q: half * (1 - .16 * np.clip((v - q[:, 1]) / tall, 0, 1) ** 2), 24, 20)
        parts = [b]
        if head:
            parts.append(solid(curve([(u - 22, v - tall - 26), (u - 18, v - tall - 92), (u + 4, v - tall - 100), (u + 22, v - tall - 84), (u + 22, v - tall - 26), (u, v - tall - 18)], 6), min(half * .55, 56), 24, 11, 2.6))
        parts = [c] + [p.turn((0, 0, 1), lean, (u, v + 40, 0)) for p in parts]
        for m in parts:
            self.B.add("Body", "Seat", m.move((0, 0, w)), *([m.move((0, 0, -w))] if both and w else []))

    def save(self, path, extras):
        B = self.B; at = lambda *q: [round(float(x), 4) for x in B.m(q)[0]]
        d = dict(wheelRadius=round(self.r * B.k, 4), wheelbase=round((self.wheels[1][0] - self.wheels[0][0]) * B.k, 3))
        for k, x in extras.items():
            d[k] = [at(*q) for q in x] if isinstance(x, list) else at(*x) if isinstance(x, tuple) else x
        d["name"] = path.split("/")[-1][:-4]
        B.save(path, d, shade=lambda n: n not in ("Paint", "Black", "Lens", "Chrome", "Red", "Lamp", "Amber", "Boks"), reach=.3)
