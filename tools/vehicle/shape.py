"""Vehicle parts from drawn outlines.

Every part is described in the pixels of the side view: u runs along the vehicle (nose first), v down the
page, w sideways from the middle (positive on the vehicle's left). `Build.save` turns that into metres,
nose towards +z, left side +x, wheels on y = 0.
"""
import io
import json
import os
import sys
import numpy as np
import shapely
from scipy.interpolate import RBFInterpolator, splev, splprep
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import Delaunay
from shapely.geometry import Point, Polygon

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../character"))
from glb import GLB

AXES = dict(side=(0, 1), front=(2, 1), top=(0, 2))


class Mesh:
    def __init__(self, p, t, n=None, uv=None):
        self.p, self.t = np.asarray(p, float), np.asarray(t, int).reshape(-1, 3)
        self.n = normals(self.p, self.t) if n is None else np.asarray(n, float)
        self.uv = np.zeros((len(self.p), 2)) if uv is None else np.asarray(uv, float)

    def __add__(self, o):
        return Mesh(np.vstack([self.p, o.p]), np.vstack([self.t, o.t + len(self.p)]), np.vstack([self.n, o.n]), np.vstack([self.uv, o.uv]))

    def mirror(self):
        k = [1, 1, -1]
        return Mesh(self.p * k, self.t[:, ::-1], self.n * k, self.uv)

    def both(self):
        return self + self.mirror()

    def move(self, d):
        return Mesh(self.p + d, self.t, self.n, self.uv)

    def grow(self, d):
        """Push the surface out along its normals."""
        return Mesh(self.p + self.n * d, self.t, self.n, self.uv)

    def turn(self, axis, angle, at=(0, 0, 0)):
        """Rotate around a line through `at`."""
        a = unit(axis); c, s = np.cos(angle), np.sin(angle); x, y, z = a
        R = np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                      [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                      [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
        return Mesh((self.p - at) @ R.T + at, self.t, self.n @ R.T, self.uv)

    def take(self, keep):
        t = self.t[keep]
        used, inv = np.unique(t, return_inverse=True)
        return Mesh(self.p[used], inv.reshape(-1, 3), self.n[used], self.uv[used])


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def normals(p, t):
    c = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    n = np.zeros_like(p)
    for k in range(3):
        np.add.at(n, t[:, k], c)
    return unit(n)


def flat(p, t):
    """Every face on its own, for hard edges."""
    p = np.asarray(p, float)[np.asarray(t).reshape(-1)]
    return Mesh(p, np.arange(len(p)).reshape(-1, 3))


def curve(pts, step=6, tight=()):
    """Closed smooth outline through points. Points listed in `tight` stay sharp corners."""
    pts = np.array(pts, float)
    n = len(pts)
    if not len(tight):
        tck, _ = splprep(np.vstack([pts, pts[:1]]).T, s=0, per=1)
        L = np.linalg.norm(np.diff(np.vstack([pts, pts[:1]]), axis=0), axis=1).sum()
        return np.array(splev(np.linspace(0, 1, max(int(L / step), 8), endpoint=False), tck)).T
    out = []
    tight = sorted(tight)
    for a, b in zip(tight, tight[1:] + [tight[0] + n]):
        run = pts[[i % n for i in range(a, b + 1)]]
        out.append(line(run, step)[:-1])
    return np.vstack(out)


def line(pts, step=6):
    """Open smooth line through points."""
    pts = np.array(pts, float)
    L = np.linalg.norm(np.diff(pts, axis=0), axis=1).sum()
    m = max(int(L / step), 1) + 1
    if len(pts) == 2:
        return pts[0] + np.linspace(0, 1, m)[:, None] * (pts[1] - pts[0])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1) ** .5)])   # centripetal: no loops
    tck, _ = splprep(pts.T, u=d / d[-1], s=0, k=min(3, len(pts) - 1))
    return np.array(splev(np.linspace(0, 1, m), tck)).T


def poly(p):
    p = p if isinstance(p, shapely.Geometry) else Polygon(np.asarray(p, float))
    p = p if p.is_valid else p.buffer(0)
    return max(p.geoms, key=lambda g: g.area) if hasattr(p, "geoms") else p


def field(w):
    """A number, a function, or (a, b, value) control points joined by a smooth surface."""
    if callable(w):
        return w
    if np.isscalar(w):
        return lambda q: np.full(len(q), float(w))
    w = np.array(w, float)
    f = RBFInterpolator(w[:, :2], w[:, 2], kernel="thin_plate_spline" if len(w) > 3 else "linear", smoothing=1, degree=1 if len(w) > 2 else 0)
    return lambda q: f(np.asarray(q, float)[:, :2])


def crease(w, folds):
    """Depth w with sharp folds: (line, height, reach) raises a ridge along the line, fading out over reach."""
    g = field(w)

    def f(q):
        z = g(q)
        pts = shapely.points(np.asarray(q, float)[:, :2])
        for path, up, reach in folds:
            z = z + up * np.clip(1 - shapely.distance(shapely.LineString(path), pts) / reach, 0, 1) ** 1.5
        return z
    return f


def fill(shape, h, rings=(), folds=()):
    """Triangles inside an outline. Returns points, triangles and the distance of each point to the rim."""
    shape = poly(shape)
    dense = lambda r, s: np.array(shapely.segmentize(r, s).coords)[:-1]
    rim = np.vstack([dense(r, h * .7) for r in [shape.exterior, *shape.interiors]])
    pts = [rim]
    for d in rings:
        q = shape.buffer(-d)
        for g in getattr(q, "geoms", [q]):
            if not g.is_empty:
                pts += [resample(r, h * .7) for r in [g.exterior, *g.interiors]]
    x0, y0, x1, y1 = shape.bounds
    gx, gy = np.meshgrid(np.arange(x0, x1, h), np.arange(y0, y1, h * .866))
    gx[1::2] += h / 2
    g = np.stack([gx.ravel(), gy.ravel()], 1)
    core = shape.buffer(-(max(rings, default=0) + h * .55))
    pts.append(g[shapely.contains_xy(core, *g.T)] if not core.is_empty else np.zeros((0, 2)))
    if folds:                                                # points on the folds, and none crowding them
        lines = [shapely.LineString(f[0]).intersection(shape.buffer(-.8)) for f in folds]
        near = shapely.union_all(lines).buffer(h * .4)
        pts[1:] = [x[~shapely.contains_xy(near, *x.T)] for x in pts[1:]]
        pts += [shapely.get_coordinates(shapely.segmentize(x, h * .5)) for x in lines if not x.is_empty]
    p = np.vstack(pts)
    _, i = np.unique(np.round(p, 2), axis=0, return_index=True)
    p = p[np.sort(i)]
    t = Delaunay(p).simplices
    c = p[t].mean(1)
    a, b = p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]
    area = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    keep = shapely.contains_xy(shape.buffer(1e-3), *c.T) & (np.abs(area) > 1e-3)
    t = t[keep]; flip = area[keep] < 0
    t[flip] = t[flip][:, ::-1]
    d = shapely.distance(shape.boundary, shapely.points(p))
    return p, t, d


def resample(ring, h):
    n = max(int(ring.length / h), 6)
    return np.array([ring.interpolate(i / n, normalized=True).coords[0] for i in range(n)])


def edges(t):
    """Directed boundary edges."""
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    k = {tuple(x) for x in e}
    return np.array([x for x in e if (x[1], x[0]) not in k])


class Relief:
    """Height over an outline, worked out on a fine grid so that the shading is even: w inside, rolled off over r at the edge."""

    def __init__(self, shape, w, folds, r, p, cell=2.0, soft=3.0):
        shape = poly(shape); x0, y0, x1, y1 = shape.bounds
        cell = max(cell, np.sqrt((x1 - x0) * (y1 - y0) / 3e5))
        self.o, self.c, self.p, self.shape = np.array([x0 - 8 * cell, y0 - 8 * cell]), cell, p, shape
        nx, ny = int((x1 - x0) / cell) + 17, int((y1 - y0) / cell) + 17
        gx, gy = np.meshgrid(self.o[0] + np.arange(nx) * cell, self.o[1] + np.arange(ny) * cell)
        q = np.stack([gx.ravel(), gy.ravel()], 1)
        shapely.prepare(shape)
        d = shapely.distance(shape.boundary, shapely.points(q)) * np.where(shapely.contains_xy(shape, *q.T), 1, -1)
        blur = min(soft * 2, r / 5) / cell
        self.x = gaussian_filter(np.minimum(d, 4 * r).reshape(ny, nx), blur) / r
        self.w = gaussian_filter(crease(w, folds)(q).reshape(ny, nx), soft * .5 / cell, mode="nearest")
        self.dx = np.gradient(gaussian_filter(self.x, soft / cell), cell); self.dw = np.gradient(gaussian_filter(self.w, 1.5 * soft / cell, mode="nearest"), cell)

    def at(self, a, q):
        return map_coordinates(a, ((q - self.o) / self.c)[:, ::-1].T, order=1, mode="nearest")

    def __call__(self, q):
        """Rounding 0..1, depth, and their slopes."""
        x = np.clip(self.at(self.x, q), 0, 1); p = self.p
        x = np.where(shapely.distance(self.shape.boundary, shapely.points(q)) < 1e-3, 0, x)
        f = (1 - (1 - x) ** p) ** (1 / p)
        y = np.clip(x, .004, 1)
        df = (1 - (1 - y) ** p) ** (1 / p - 1) * (1 - y) ** (p - 1)
        return f, self.at(self.w, q), np.stack([df * self.at(self.dx[k], q) for k in (1, 0)], 1), np.stack([self.at(self.dw[k], q) for k in (1, 0)], 1)


def lay(plane, a, b, depth):
    """Points from the coordinates of a view and the depth towards the viewer."""
    c = dict(side=(a, b, depth), front=(depth, b, a), top=(a, depth, b))[plane]
    return np.stack(np.broadcast_arrays(*c), 1).astype(float)


def orient(m, plane, sign=1):
    """Make the triangles face the viewer of a plane (side: +w, front: -u, top: -v)."""
    ax, s = dict(side=(2, 1), front=(0, -1), top=(1, -1))[plane]
    c = np.cross(m.p[m.t[:, 1]] - m.p[m.t[:, 0]], m.p[m.t[:, 2]] - m.p[m.t[:, 0]])
    if (c[:, ax] * s * sign).sum() < 0:
        m = Mesh(m.p, m.t[:, ::-1])
    return m


def solid(outline, w, r=40, h=22, p=2.2, folds=()):
    """A closed body, the same on both sides: half-width w inside, rounded to nothing at the outline over r."""
    q, t, d = fill(outline, h, [r * k for k in (.05, .2, .5)], folds)
    rim = d < 1e-3
    f, W, df, dw = Relief(outline, w, folds, r, p)(q)
    g = dw * f[:, None] + df * W[:, None]
    n = unit(np.column_stack([-g, np.ones(len(q))]))
    a = lay("side", q[:, 0], q[:, 1], np.where(rim, 0, W * f))
    n[rim, 2] = 0; n = unit(n)
    back = np.where(rim, np.arange(len(q)), np.arange(len(q)) + len(q))
    m = orient(Mesh(a, t), "side")
    k = [1, 1, -1]
    return Mesh(np.vstack([a, a * k]), np.vstack([m.t, back[m.t][:, ::-1]]), np.vstack([n, n * k])).take(slice(None))


def panel(outline, w, thick=12, r=14, drop=8, h=22, plane="side", both=True, p=2.0, folds=()):
    """A shell seen in one view: its depth is w (towards the viewer), edges rolled back by `drop` over r."""
    q, t, d = fill(outline, h, [r * k for k in (.08, .45)], folds)
    s = dict(side=1, front=-1, top=-1)[plane]
    f, W, df, dw = Relief(outline, w, folds, r, p)(q)
    z = W - s * drop * (1 - f)
    g = dw + s * drop * np.clip(df, -30 / drop, 30 / drop)
    top = orient(Mesh(lay(plane, q[:, 0], q[:, 1], z), t), plane)
    top.n = unit(lay(plane, -g[:, 0] * s, -g[:, 1] * s, np.full(len(q), float(s))))
    low = lay(plane, q[:, 0], q[:, 1], z - s * thick)
    m = top + Mesh(low, top.t[:, ::-1])
    m += wall(top, low)
    return m.both() if both else m


def wall(top, low):
    e = edges(top.t)
    p, t = [], []
    for a, b in e:
        k = len(p)
        p += [top.p[a], top.p[b], low[b], low[a]]
        t += [(k, k + 2, k + 1), (k, k + 3, k + 2)]
    p, t = np.array(p), np.array(t)
    key = np.round(p, 3); _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    n = normals(p[i], inv.reshape(-1)[t])
    return Mesh(p, t, n[inv.reshape(-1)])


def plate(outline, w0, w1, plane="side", both=False):
    """A flat cut-out between two depths."""
    if (w1 - w0) * dict(side=1, front=-1, top=-1)[plane] < 0:       # w1 is the face towards the viewer of the plane
        w0, w1 = w1, w0
    s = poly(outline)
    t = shapely.constrained_delaunay_triangles(s)
    q = np.array([np.array(g.exterior.coords)[:3] for g in t.geoms]).reshape(-1, 2)
    q, inv = np.unique(np.round(q, 4), axis=0, return_inverse=True)
    top = orient(Mesh(lay(plane, *q.T, np.full(len(q), float(w1))), inv.reshape(-1, 3)), plane)
    low = lay(plane, *q.T, np.full(len(q), float(w0)))
    m = top + Mesh(low, top.t[:, ::-1]) + wall(top, low)
    return m.both() if both else m


def lathe(profile, at, axis=(0, 0, 1), seg=48, sharp=35, closed=False, arc=1):
    """Turn (along, radius) points around an axis."""
    axis = unit(axis)
    x = unit(np.cross(axis, [1, 0, 0] if abs(axis[0]) < .8 else [0, 1, 0])); y = np.cross(axis, x)
    pr = np.array(profile, float)
    if closed:
        pr = np.vstack([pr, pr[:1]])
    a = np.linspace(0, 2 * np.pi * arc, seg + 1)
    dirs = np.outer(np.cos(a), x) + np.outer(np.sin(a), y)
    d = np.diff(pr, axis=0); ang = np.arctan2(d[:, 1], d[:, 0])
    p, n, t, uv = [], [], [], []
    fn = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    m = len(d)
    for i in range(m):
        ends = []
        for j, o in ((i, i - 1), (i + 1, i + 1)):
            o = o % m if closed else o
            nn = fn[i]
            if 0 <= o < m and abs(np.degrees(np.angle(np.exp(1j * (ang[o] - ang[i]))))) < sharp:
                nn = unit(fn[i] + fn[o])
            ends.append((pr[j], nn, j / m))
        k = sum(map(len, p))
        for (z, r), (nz, nr), vv in ends:
            p.append(np.asarray(at) + axis * z + dirs * r); n.append(axis * nz + dirs * nr); uv.append(np.stack([a / (2 * np.pi), np.full(len(a), vv)], 1))
        s = np.arange(seg); q = k + seg + 1
        t.append(np.stack([k + s, k + s + 1, q + s + 1], 1)); t.append(np.stack([k + s, q + s + 1, q + s], 1))
    P, T, N = np.vstack(p), np.vstack(t), np.vstack(n)
    c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    good = np.linalg.norm(c, axis=1) > 1e-9; T, c = T[good], c[good]
    flip = np.einsum("ij,ij->i", c, N[T].mean(1)) < 0
    T[flip] = T[flip][:, ::-1]
    return Mesh(P, T, N, np.vstack(uv))


def tube(path, r, seg=12, flat_=1, up=None, cap=True, smooth_=True, step=8):
    """A round bar along a path. r: one radius or one per path point; flat_ < 1 squashes it along `up`."""
    path = np.array(path, float)
    r = np.full(len(path), float(r)) if np.isscalar(r) else np.array(r, float)
    if smooth_ and len(path) > 2:
        q = line(np.column_stack([path, r]), step); path, r = q[:, :3], q[:, 3]
    tan = unit(np.gradient(path, axis=0))
    ref = np.array(up if up is not None else ([0, 1, 0] if abs(tan[0][1]) < .9 else [1, 0, 0]), float)
    P, N = [], []
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for c, tt, rr in zip(path, tan, r):
        s = unit(np.cross(tt, ref)); b = np.cross(s, tt)
        if up is None:
            ref = b
        o = np.outer(np.cos(a), s) + np.outer(np.sin(a), b) * flat_
        P.append(c + o * rr); N.append(unit(np.outer(np.cos(a), s) * flat_ + np.outer(np.sin(a), b)))
    n = len(path); P, N = np.vstack(P), np.vstack(N)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing="ij"); i, j = i.ravel(), j.ravel(); k = (j + 1) % seg
    T = np.vstack([np.stack([i * seg + j, i * seg + k, (i + 1) * seg + k], 1), np.stack([i * seg + j, (i + 1) * seg + k, (i + 1) * seg + j], 1)])
    c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (np.einsum("ij,ij->i", c, N[T[:, 0]])).sum() < 0:
        T = T[:, ::-1]
    m = Mesh(P, T, N)
    if cap:
        for e, d in ((0, -tan[0]), (n - 1, tan[-1])):
            ring = P[e * seg:(e + 1) * seg]
            tt = np.array([(0, x, x + 1) for x in range(1, seg - 1)])
            f = Mesh(ring, tt, np.tile(d, (seg, 1)))
            if np.cross(ring[1] - ring[0], ring[2] - ring[0]) @ d < 0:
                f.t = f.t[:, ::-1]
            m = m + f
    return m


def loft(rows, thick=0, close=False):
    """A sheet through a grid of points (rows x columns x 3), optionally with a second skin `thick` behind it."""
    P = np.array(rows, float); m, k = P.shape[:2]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(m - (not close)), np.arange(k - 1), indexing="ij")); e = (i + 1) % m
    t = np.vstack([np.stack([i * k + j, e * k + j, e * k + j + 1], 1), np.stack([i * k + j, e * k + j + 1, i * k + j + 1], 1)])
    p = P.reshape(-1, 3)
    uv = np.stack(np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, k), indexing="ij"), -1).reshape(-1, 2)
    a = Mesh(p, t, uv=uv)
    if not thick:
        return a
    b = Mesh(p - a.n * thick, t[:, ::-1], -a.n, uv)
    w = wall(a, b.p)
    return a + b + w


def turned(m):
    """The same sheet facing the other way."""
    return Mesh(m.p, m.t[:, ::-1], -m.n, m.uv)


def mapped(m, plane, area):
    """Lay a picture over a part, seen in one view. area: (left, top, right, bottom)."""
    i, j = AXES[plane]
    uv = np.stack([(m.p[:, i] - area[0]) / (area[2] - area[0]), 1 - (m.p[:, j] - area[1]) / (area[3] - area[1])], 1).clip(.002, .998)
    return Mesh(m.p, m.t, m.n, uv)


def box(c, size, bevel=0, turn=None):
    """A block with optional bevelled edges, given as centre and full size."""
    c, s = np.array(c, float), np.array(size, float) / 2
    o = Polygon([(-s[0], -s[1]), (s[0], -s[1]), (s[0], s[1]), (-s[0], s[1])])
    if bevel:
        bevel = min(bevel, s.min() * .8)
        o = o.buffer(-bevel).buffer(bevel, quad_segs=3)
        m = panel(o, s[2], 2 * s[2] - bevel, bevel, bevel, max(s[:2].max() / 2, 4), both=False)
    else:
        m = plate(o, -s[2], s[2])
    return m.move(c)


def cut(m, outline, plane, toward=None, least=.05):
    """Split a mesh along an outline drawn in a view. Only faces looking `toward` (sign) take part.

    Returns the part inside and the rest. toward: +1/-1 along the axis of the view (side: w, front: u, top: v).
    """
    s = poly(outline) if not hasattr(outline, "geoms") else outline
    shapely.prepare(s)
    c = np.cross(m.p[m.t[:, 1]] - m.p[m.t[:, 0]], m.p[m.t[:, 2]] - m.p[m.t[:, 0]])
    if callable(plane):                                      # the outline is drawn on coordinates of our own, e.g. around a corner
        tri = plane(m.p)[m.t]
        a, b = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
        part = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) > least
        if toward is not None:
            part &= toward(m.p[m.t].mean(1))
    else:
        i, j = AXES[plane]; ax = 3 - i - j
        tri = m.p[:, [i, j]][m.t]
        look = unit(c)[:, ax]
        part = look * toward > least if toward else np.abs(look) > least
    g = shapely.polygons(tri)
    ins = np.zeros(len(tri), bool); cross = np.zeros(len(tri), bool)
    ins[part] = shapely.contains_properly(s, g[part])
    cross[part] = shapely.intersects(s, g[part]) & ~ins[part]
    P, N, U, T, own = [], [], [], [], []
    k = 0
    for f in np.where(cross)[0]:
        a = tri[f]; M = np.array([a[1] - a[0], a[2] - a[0]]).T
        inv = np.linalg.inv(M)
        for piece, mine in ((g[f].intersection(s), True), (g[f].difference(s), False)):
            for d in getattr(piece, "geoms", [piece]):
                if d.geom_type != "Polygon" or d.area < 1e-4:
                    continue
                for e in shapely.constrained_delaunay_triangles(d).geoms:
                    x = np.array(e.exterior.coords)[:3]
                    b = (x - a[0]) @ inv.T; b = np.column_stack([1 - b.sum(1), b])
                    pp = b @ m.p[m.t[f]]
                    if np.cross(pp[1] - pp[0], pp[2] - pp[0]) @ c[f] < 0:
                        b, pp = b[::-1], pp[::-1]
                    P.append(pp); N.append(unit(b @ m.n[m.t[f]])); U.append(b @ m.uv[m.t[f]]); T.append((k, k + 1, k + 2)); own.append(mine); k += 3
    if not P:
        return m.take(ins), m.take(~ins)
    new = Mesh(np.vstack(P), T, np.vstack(N), np.vstack(U)); own = np.array(own)
    return m.take(ins) + new.take(own), m.take(~ins & ~cross) + new.take(~own)


def weld(m):
    """Join corners at the same place, so that open edges are real edges."""
    _, i, inv = np.unique(np.round(m.p * 20).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    t = inv.reshape(-1)[m.t]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    n = np.zeros((len(i), 3)); np.add.at(n, inv.reshape(-1), m.n)
    return Mesh(m.p[i], t, unit(n), m.uv[i])


def rim(m, deep):
    """The folded edge around a cut sheet, going `deep` inwards."""
    m = weld(m)
    return wall(m, m.p - m.n * deep)


def inset(m, outline, plane, toward=None, gap=2, sink=0, least=.05):
    """Cut a panel out with a dark seam around it. Returns panel, seam and the rest."""
    s = poly(outline)
    whole, rest = cut(m, s, plane, toward, least)
    part, seam = cut(whole, s.buffer(-gap), plane, toward, least)
    if sink:
        part = part.grow(-sink)
    return part, seam.grow(-gap * .4), rest


class Build:
    """Collects meshes by moving part (node) and material, then writes the GLB."""

    def __init__(self, scale, origin):
        self.k, self.o = scale, np.array(origin, float)     # metres per pixel; (u, v) of the point on the ground under the middle
        self.g = GLB()
        self.g.g["asset"]["generator"] = "character-3d vehicle builder"
        self.mats, self.nodes, self.parts = {}, {}, {}
        self.used = set()

    def m(self, q):
        """Pixels to metres."""
        q = np.atleast_2d(np.asarray(q, float))
        return np.stack([q[:, 2], self.o[1] - q[:, 1], self.o[0] - q[:, 0]], 1) * self.k

    def material(self, name, colour=(1, 1, 1), rough=.5, metal=0, coat=0, glow=None, alpha=1, image=None, double=False):
        g = self.g
        tex = g.texture(image, "PNG" if image.mode == "RGBA" else "JPEG") if image is not None else None
        i = g.material(name, tex, (*[float(c) for c in colour], float(alpha)), rough, alpha="BLEND" if alpha < 1 or (image is not None and image.mode == "RGBA") else None, double=double)
        d = g.g["materials"][i]
        d["pbrMetallicRoughness"]["metallicFactor"] = metal
        if coat:
            d["extensions"] = dict(KHR_materials_clearcoat=dict(clearcoatFactor=coat, clearcoatRoughnessFactor=.06)); self.used.add("KHR_materials_clearcoat")
        if glow is not None:
            d["emissiveFactor"] = list(glow)
        self.mats[name] = i

    def node(self, name, at=(0, 0, 0), parent=None, tilt=0, extras=None):
        """A moving part. at: its pivot in pixels; tilt: turn of its own axes around the sideways axis, in radians."""
        self.nodes[name] = dict(at=self.m(at)[0], parent=parent, tilt=tilt, extras=extras)

    def add(self, node, mat, *meshes):
        for m in meshes:
            if len(m.t):
                self.parts.setdefault((node, mat), []).append(m)

    def save(self, path, extras=None, shade=lambda n: True, reach=.22):
        g = self.g; G = g.g
        G["nodes"].append(dict(name="Vehicle", children=[], extras=extras or {})); G["scenes"][0]["nodes"] = [0]
        ids, frames = {}, {}
        for n, d in self.nodes.items():
            c, s = np.cos(d["tilt"]), np.sin(d["tilt"])
            R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
            Rp, tp = frames.get(d["parent"], (np.eye(3), np.zeros(3)))
            j = len(G["nodes"]); ids[n] = j
            nd = dict(name=n, translation=(Rp.T @ (d["at"] - tp)).tolist(), children=[])
            Rl = Rp.T @ R; a = np.arctan2(Rl[2, 1], Rl[1, 1])
            if abs(a) > 1e-6:
                nd["rotation"] = [float(np.sin(a / 2)), 0, 0, float(np.cos(a / 2))]
            if d["extras"]:
                nd["extras"] = d["extras"]
            G["nodes"].append(nd); frames[n] = (R, d["at"])
            G["nodes"][ids[d["parent"]] if d["parent"] else 0]["children"].append(j)
        count = 0
        later = []
        for (n, mat), ms in self.parts.items():
            m = ms[0]
            for o in ms[1:]:
                m = m + o
            p = self.m(m.p); nn = unit(m.n[:, [2, 1, 0]] * [1, -1, -1])
            t = m.t[:, ::-1]                              # u, v, w is left-handed
            c = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
            t = t[np.linalg.norm(c, axis=1) > 1e-12]
            key = np.round(np.hstack([p / self.k * (20 if self.k < .1 else 20000), nn * 50, m.uv * 4096])).astype(np.int64)      # join equal corners
            _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            p, nn, uv, t = p[i], nn[i], m.uv[i], inv.reshape(-1)[t]
            t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
            R, o = frames[n]
            lp, ln = (p - o) @ R, nn @ R
            idx = t.astype(np.uint32).reshape(-1)
            at = dict(POSITION=g.acc(lp.astype(np.float32), "VEC3", 34962, True), NORMAL=g.acc(ln.astype(np.float32), "VEC3", 34962))
            if "baseColorTexture" in G["materials"][self.mats[mat]]["pbrMetallicRoughness"]:
                u = uv.astype(np.float32).copy(); u[:, 1] = 1 - u[:, 1]
                at["TEXCOORD_0"] = g.acc(u, "VEC2", 34962)
            prim = dict(attributes=at, material=self.mats[mat], indices=g.acc(idx.astype(np.uint16) if len(p) < 65535 else idx, "SCALAR", 34963))
            G["meshes"].append(dict(name=f"{n}_{mat}", primitives=[prim]))
            G["nodes"].append(dict(name=f"{n}_{mat}", mesh=len(G["meshes"]) - 1)); G["nodes"][ids[n]]["children"].append(len(G["nodes"]) - 1)
            g.placed.append((mat, p, nn, t, at)); count += len(t)
        for nd in G["nodes"]:
            if nd.get("children") == []:
                del nd["children"]
        clear = {k for k, i in self.mats.items() if G["materials"][i].get("alphaMode") == "BLEND" and "baseColorTexture" in G["materials"][i]["pbrMetallicRoughness"]}   # stickers
        g.occlude(lambda k: k not in clear and shade(k), rays=64, reach=reach, strength=.8)
        if self.used:
            G["extensionsUsed"] = sorted(self.used)
        g.save(path)
        print(path, len(g.bin) // 1024, "KB,", count, "triangles")
        if os.environ.get("SIZES"):
            print(*sorted(((len(p[3]), p[0]) for p in g.placed), reverse=True)[:14])
