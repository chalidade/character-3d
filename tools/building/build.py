"""Walls with real openings, tiled roofs and other parts of houses, in metres: x to the right, y up, z towards the street."""
import os
import sys
import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vehicle"))
from shape import Build, Mesh, lathe, unit


def turn_in(p, t, n, uv):
    """From x, y, z to the axes of the vehicle tools."""
    f = lambda a: np.stack([-a[:, 2], -a[:, 1], a[:, 0]], 1)
    return Mesh(f(np.asarray(p, float)), np.asarray(t)[:, ::-1], f(np.asarray(n, float)), np.asarray(uv, float))


class House:
    def __init__(self):
        self.B = Build(1, (0, 0)); self.M = self.B.material; self.B.node("Building")
        self.B.g.g["samplers"][0].update(wrapS=10497, wrapT=10497)       # pictures repeat along the walls

    def put(self, mat, *meshes, node="Building"):
        self.B.add(node, mat, *meshes)

    def sheet(self, mat, area, o, a, b, tex=1., grid=.9, node="Building"):
        """A flat piece: `area` is a shapely shape in (a, b) from the point o. It faces a x b."""
        o, a, b = (np.asarray(x, float) for x in (o, a, b)); n = unit(np.cross(a, b)[None])[0]
        x0, y0, x1, y1 = area.bounds; P, T, k = [], [], 0
        xs = np.linspace(x0, x1, max(2, int(np.ceil((x1 - x0) / grid)) + 1)); ys = np.linspace(y0, y1, max(2, int(np.ceil((y1 - y0) / grid)) + 1))
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                c = rect(xs[i], ys[j], xs[i + 1], ys[j + 1]).intersection(area)
                for g in getattr(c, "geoms", [c]):
                    if g.geom_type != "Polygon" or g.area < 1e-7:
                        continue
                    for t in shapely.constrained_delaunay_triangles(g).geoms:
                        q = np.array(t.exterior.coords)[:3]
                        if not t.exterior.is_ccw:
                            q = q[::-1]
                        P.append(q); T.append((k, k + 1, k + 2)); k += 3
        q = np.vstack(P); p = o + q[:, :1] * a + q[:, 1:] * b
        self.put(mat, turn_in(p, T, np.tile(n, (len(p), 1)), q / tex), node=node)

    def box(self, mat, x0, x1, y0, y1, z0, z1, tex=1., grid=.9, skip="", node="Building"):
        X, Y, Z = np.eye(3); w, h, d = x1 - x0, y1 - y0, z1 - z0
        for k, o, a, b, r in (("f", (x0, y0, z1), X, Y, rect(0, 0, w, h)), ("b", (x1, y0, z0), -X, Y, rect(0, 0, w, h)), ("r", (x1, y0, z1), -Z, Y, rect(0, 0, d, h)),
                              ("l", (x0, y0, z0), Z, Y, rect(0, 0, d, h)), ("t", (x0, y1, z1), X, -Z, rect(0, 0, w, d)), ("d", (x0, y0, z0), X, Z, rect(0, 0, w, d))):
            if k not in skip:
                self.sheet(mat, r, o, a, b, tex, grid, node)

    def wall(self, mat, o, a, w, h, holes=(), deep=.16, tex=1., inner="Trim"):
        """A wall from the point o along the direction a, with openings (x0, y0, x1, y1) and their reveals."""
        o, a = np.asarray(o, float), np.asarray(a, float); up = np.array([0, 1., 0]); n = np.cross(a, up)
        cut = unary_union([rect(*q) for q in holes]) if len(holes) else Polygon()
        self.sheet(mat, rect(0, 0, w, h).difference(cut), o, a, up, tex)
        for x0, y0, x1, y1 in holes:
            for p, d, e, l in (((x0, y0), a, -n, x1 - x0), ((x1, y0), up, -n, y1 - y0), ((x1, y1), -a, -n, x1 - x0), ((x0, y1), -up, -n, y1 - y0)):
                self.sheet(inner, rect(0, 0, l, deep), o + a * p[0] + up * p[1], d, e)

    def bar(self, mat, o, a, x0, x1, y0, y1, z0, z1, grid=2., node="Building"):
        """A box on a wall: x along it, z out of it. It has a back only where z0 lies in the wall."""
        o, a = np.asarray(o, float), np.asarray(a, float); up = np.array([0, 1., 0]); n = np.cross(a, up); w, h, d = x1 - x0, y1 - y0, z1 - z0
        at = lambda x, y, z: o + a * x + up * y + n * z
        for q, i, j, r in ((at(x0, y0, z1), a, up, (w, h)), (at(x1, y0, z1), -n, up, (d, h)), (at(x0, y0, z0), n, up, (d, h)), (at(x0, y1, z1), a, -n, (w, d)), (at(x0, y0, z0), a, n, (w, d))):
            self.sheet(mat, rect(0, 0, *r), q, i, j, 1, grid, node)
        if z0 < -1e-4:                                              # it reaches into the wall, so one can see it from behind
            self.sheet(mat, rect(0, 0, w, h), at(x1, y0, z0), -a, up, 1, grid, node)

    def window(self, o, a, x0, y0, x1, y1, panes=1, top=.28, frame="Frame", deep=.12, t=.055, hood=False, doors=False):
        """Frame, bars and glass for an opening of a wall."""
        o, a = np.asarray(o, float), np.asarray(a, float); n = np.cross(a, (0, 1, 0))
        self.sheet("Glass", rect(0, 0, x1 - x0, y1 - y0), o + a * x0 + np.array([0, y0, 0]) - n * deep, a, (0, 1, 0), 3, 2)
        z = (-deep, -deep + .06); b = lambda *q: self.bar(frame, o, a, *q, *z)
        b(x0, x1, y1 - t, y1); b(x0, x1, y0, y0 + t); b(x0, x0 + t, y0, y1); b(x1 - t, x1, y0, y1)
        for i in range(1, panes):
            x = x0 + (x1 - x0) * i / panes; b(x - t * .6, x + t * .6, y0, y1)
        if top:
            y = y1 - (y1 - y0) * top; b(x0, x1, y - t * .5, y + t * .5)
        for i in range(panes if doors else 0):
            x = x0 + (x1 - x0) * (i + (.88 if i % 2 == 0 else .12)) / panes; self.bar("Metal", o, a, x - .015, x + .015, y0 + .75, y0 + 1.35, -deep + .06, -deep + .11)
        if hood:
            self.bar("Trim", o, a, x0 - .16, x1 + .16, y1 + .04, y1 + .12, 0, .24); self.bar("Trim", o, a, x0 - .12, x1 + .12, y1, y1 + .04, 0, .16)
            for x in (x0 - .1, x1 + .03):
                self.bar("Trim", o, a, x, x + .07, y1 - .16, y1, 0, .12)
            self.bar("Trim", o, a, x0 - .06, x1 + .06, y0 - .07, y0, 0, .07)

    def slope(self, pts, row=.34, lip=.045, mat="Tiles", tex=1.36):
        """A tiled roof plane: corners in x, y, z, the first two along the eaves. Rows of tiles overlap."""
        p = np.asarray(pts, float); o = p[0]; a = unit((p[1] - p[0])[None])[0]
        n = unit(np.cross(a, p[-1] - p[0])[None])[0]; b = np.cross(n, a)
        s = Polygon(np.stack([(p - o) @ a, (p - o) @ b], 1)); x0, y0, x1, y1 = s.bounds
        for i in range(int(np.ceil((y1 - y0) / row))):
            u = y0 + i * row; c = s.intersection(rect(x0, u, x1, min(u + row, y1)))
            for g in getattr(c, "geoms", [c]):
                if g.geom_type != "Polygon" or g.area < 1e-6:
                    continue
                q = np.vstack([np.array(t.exterior.coords)[:3][:: 1 if t.exterior.is_ccw else -1] for t in shapely.constrained_delaunay_triangles(g).geoms])
                z = lip * (1 - (q[:, 1] - u) / row)
                self.put(mat, turn_in(o + q[:, :1] * a + q[:, 1:] * b + z[:, None] * n, np.arange(len(q)).reshape(-1, 3), np.tile(unit((n + b * lip / row)[None])[0], (len(q), 1)), q / tex))
                e = g.intersection(shapely.LineString([(x0 - 1, u + 1e-4), (x1 + 1, u + 1e-4)]))
                if not e.is_empty and e.geom_type == "LineString":
                    l, r = sorted(x for x, _ in e.coords); f = lambda x, h: o + a * x + b * u + n * h
                    k = np.array([f(l, 0), f(r, 0), f(r, lip), f(l, lip)]); self.put(mat, turn_in(k, [(0, 1, 2), (0, 2, 3)], np.tile(-b, (4, 1)), np.array([(l, .0), (r, .0), (r, .03), (l, .03)]) / tex))

    def ridge(self, p, q, r=.11, mat="Ridge"):
        """Round cap tiles along a ridge or hip."""
        from shape import tube
        p, q = np.asarray(p, float), np.asarray(q, float); n = max(2, int(np.linalg.norm(q - p) / .42)); f = lambda a: np.stack([-a[:, 2], -a[:, 1], a[:, 0]], 1)
        t = np.linspace(0, 1, n * 3 + 1); k = np.arange(len(t)) % 3
        self.put(mat, tube(f(p + (q - p) * t[:, None]), r * np.choose(k, (1.18, 1.06, .96)), 8, smooth_=False))

    def rod(self, mat, p, q, r, seg=10, node="Building"):
        from shape import tube
        f = lambda a: np.stack([-a[:, 2], -a[:, 1], a[:, 0]], 1)
        self.put(mat, tube(f(np.array([p, q], float)), r, seg, smooth_=False), node=node)

    def lathe(self, mat, at, profile, seg=20):
        """profile: (height, radius) from the bottom up."""
        x, y, z = at; self.put(mat, lathe([(h, r) for h, r in profile], (-z, -y, x), (0, -1, 0), seg))

    def picture(self, name, im, o, a, w, h, rough=.6):
        """A picture on a flat piece, bottom left corner at o."""
        self.M(name, image=im, rough=rough); o, a = np.asarray(o, float), np.asarray(a, float); n = np.cross(a, (0, 1, 0)); up = np.array([0, 1., 0])
        p = np.array([o, o + a * w, o + a * w + up * h, o + up * h]); self.put(name, turn_in(p, [(0, 1, 2), (0, 2, 3)], np.tile(n, (4, 1)), [(.002, .002), (.998, .002), (.998, .998), (.002, .998)]))

    def lit(self, name, day, night, rough=.5, metal=0.):
        """A wall with rooms that light up: `night` is what glows. Building.lights says how much; dark until then."""
        self.M(name, image=day, rough=rough, metal=metal); g = self.B.g
        m = g.g["materials"][self.B.mats[name]]; m.update(emissiveTexture=dict(index=g.texture(night, "JPEG")["index"]), emissiveFactor=[1, 1, 1], extras=dict(night=1))

    def save(self, path, extras, reach=1.1, plain=()):
        self.B.save(path, extras, shade=lambda n: n not in ("Glass", "Flag", "Tiles", "Carved", "Leaf", *plain), reach=reach)


# --- pictures that repeat ----------------------------------------------------------------------------------------
def noise(n, *scales, seed=1):
    r = np.random.default_rng(seed); a = np.zeros((n, n))
    for s, k in scales:
        b = gaussian_filter(r.standard_normal((n, n)), s, mode="wrap"); a += k * b / b.std()
    return a


def image(rgb, shade):
    return Image.fromarray((np.clip(np.asarray(rgb, float) * (1 + shade[..., None]), 0, 255)).astype(np.uint8))


def plaster(rgb, seed=1, n=512):
    return image(rgb, noise(n, (40, .018), (12, .012), (1, .016), seed=seed))


def roof_tiles(rgb, n=512, cols=6, rows=4):
    """Clay tiles, rounded across, darker under the row above."""
    y, x = np.mgrid[:n, :n] / n; j = np.floor(y * rows); u = (x * cols) % 1; v = (y * rows) % 1
    r = np.random.default_rng(4); each = r.normal(0, .10, (rows, cols))[j.astype(int), np.floor(x * cols).astype(int)]
    wave = .20 * np.sin(np.pi * u) ** .7 - .13; seam = -.42 * np.exp(-(np.minimum(u, 1 - u) / .045) ** 2)
    shade = wave + seam + each + .16 * (v - .5) - .38 * np.exp(-(v / .07) ** 2) + noise(n, (9, .05), (1, .04), seed=5)
    return image(rgb, shade)


def stone(rgb, n=512, cols=2, rows=4, joint=.012, seed=6):
    y, x = np.mgrid[:n, :n] / n; j = np.floor(y * rows).astype(int); u = (x * cols + .5 * (j % 2)) % 1; v = (y * rows) % 1
    each = np.random.default_rng(seed).normal(0, .07, (rows, cols + 1))[j, np.floor(x * cols + .5 * (j % 2)).astype(int) % cols]
    line = (np.minimum(u, 1 - u) / cols < joint / 2) | (np.minimum(v, 1 - v) / rows < joint / 2)
    return image(rgb, each - .45 * line + noise(n, (14, .05), (1.2, .06), seed=seed))


def plants(H, x0, x1, z0, z1, y, count, seed=1, tall=(.28, .5), mat="Leaf"):
    """Tufts of long leaves that fill a planter."""
    from shape import loft
    r = np.random.default_rng(seed); f = lambda a: np.array([-a[2], -a[1], a[0]]); s = np.linspace(0, 1, 5)
    for _ in range(count):
        x, z = r.uniform(x0, x1), r.uniform(z0, z1)
        for k in range(7):
            t = k * 2.4 + r.uniform(-.4, .4); l, up = r.uniform(.14, .30), r.uniform(*tall); w = .035 * np.sin(np.pi * np.clip(s * .85 + .12, 0, 1)) + .003
            c = np.stack([x + np.cos(t) * l * s, y + up * (1.5 * s - .7 * s ** 2.2), z + np.sin(t) * l * s], 1); sd = np.array([-np.sin(t), 0, np.cos(t)])
            H.put(mat, loft([[f(c[i] - sd * w[i]), f(c[i] - np.array([0, .01, 0])), f(c[i] + sd * w[i])] for i in range(5)]))
