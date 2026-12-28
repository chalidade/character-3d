"""Cuts clothes out of space: a garment is the zero surface of a field drawn around the body.

Everything is in base-mesh units (decimetres, y up, z forward, +x is the wearer's left).
"""
import fast_simplification
import numpy as np
import trimesh
import xatlas
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from face import raster


def ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    """Union of two fields with a soft seam k wide."""
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def waves(p, freq, seed, n=14, sharp=0):
    """Random folds between -1 and 1; `freq` says how quickly they change along x, y and z."""
    rng = np.random.default_rng(seed)
    k = unit(rng.normal(size=(n, 3))) * np.array(freq) * rng.uniform(.7, 1.3, (n, 1))
    q = p + .12 * np.sin(p[..., [1, 2, 0]] * 1.7 + rng.uniform(0, 6, 3))
    s = sum(np.sin(q @ (a * 6.2832) + f) for a, f in zip(k.astype(np.float32), rng.uniform(0, 6.28, n).astype(np.float32))) / np.sqrt(n / 2)
    return np.tanh(s) if not sharp else 1 - 2 * np.minimum(np.abs(s) * sharp, 1)


class Body:
    """Signed distance to the skin, and bone weights near it."""

    def __init__(self, verts, faces, weights):
        tri = np.array([(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)])
        self.tri, self.v, self.w = tri, verts, weights
        m = trimesh.Trimesh(verts, tri, process=False)
        rng = np.random.default_rng(1)
        p, i = trimesh.sample.sample_surface(m, 120000, seed=1)
        n = m.vertex_normals
        b = trimesh.triangles.points_to_barycentric(verts[tri[i]], p)
        self.p, self.n = p, unit(np.einsum("ij,ijk->ik", b, n[tri[i]]))
        self.pw = np.einsum("ij,ijk->ik", b, weights[tri[i]])
        self.tree = cKDTree(p)

    def distance(self, x):
        d, i = self.tree.query(x.reshape(-1, 3), workers=-1)
        s = np.einsum("ij,ij->i", x.reshape(-1, 3) - self.p[i], self.n[i])
        return (np.where(np.abs(s) > .5 * d, np.sign(s), np.where(s < 0, -1, 1)) * np.maximum(np.abs(s) * (d < .3), d * (d >= .3))).reshape(x.shape[:-1]).astype(np.float32)

    def weights(self, x, allow=None, k=24):
        tree, w = self.tree, self.pw
        if allow is not None:
            m = allow(self.p, self.pw)
            tree, w = cKDTree(self.p[m]), self.pw[m]
        d, i = tree.query(x, k=k, workers=-1)
        q = 1 / (d + .02) ** 2
        return np.einsum("ij,ijk->ik", q / q.sum(1, keepdims=True), w[i])


def standoff(verts, faces, cloth, tri):
    """How far cloth lies off the skin at every skin point, along the skin's normal; nan where there is none."""
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    t = np.array([(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)])
    n = np.array(trimesh.Trimesh(verts, t, process=False).vertex_normals); used = np.unique(t); out = np.full(len(verts), np.nan, np.float32)
    p = verts[used] - .15 * n[used]
    hit, ray, _ = RayMeshIntersector(trimesh.Trimesh(cloth, tri, process=False)).intersects_location(p, n[used], multiple_hits=False)
    d = np.einsum("ij,ij->i", hit - p[ray], n[used][ray]) - .15
    ok = d < .5; out[used[ray[ok]]] = d[ok]; return out


class Room:
    """A block of space sampled every `h`, with the body's distance field in it."""

    def __init__(self, body, lo, hi, h, soft=.12):
        self.h, self.lo = h, np.array(lo, float)
        n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1
        self.x = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * h for i in range(3)], indexing="ij"), -1).astype(np.float32)
        self.skin = body.distance(self.x)
        self.d = gaussian_filter(self.skin, soft / h)        # muscles and creases ironed out

    def shape(self, body, soft=.12):
        """Distance to another body, such as the wearer in a plain shirt."""
        return gaussian_filter(body.distance(self.x), soft / self.h)

    def at(self, field, p):
        return map_coordinates(field, ((p - self.lo) / self.h).T, order=1, mode="nearest")

    def cut(self, field, tris, whole=False):
        v, f, *_ = marching_cubes(np.pad(field, 1, constant_values=9), 0)
        v = (v - 1) * self.h + self.lo
        m = trimesh.Trimesh(v, f, process=False)
        if m.volume < 0:
            f = f[:, ::-1]
        lab = connected_components(coo_matrix((np.ones(len(f) * 2), np.vstack([f[:, :2], f[:, 1:]]).T), (len(v),) * 2), directed=False)[1]
        if not whole:
            f = f[lab[f[:, 0]] == np.bincount(lab[f[:, 0]]).argmax()]
        v, f = tidy(v, f)
        if len(f) > tris:
            v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=int(tris))
        return tidy(np.asarray(v, float), np.asarray(f))


def tidy(v, f):
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    used, inv = np.unique(f, return_inverse=True)
    return v[used], inv.reshape(-1, 3)


def clip(v, f, s, snap=.012):
    """Keep the part of the mesh where s > 0, with a clean edge along s = 0."""
    s = np.where(np.abs(s) < snap, 0, s)
    v = list(v); s = list(s); made, out = {}, []

    def mid(a, b):
        key = (min(a, b), max(a, b))
        if key not in made:
            t = s[a] / (s[a] - s[b])
            made[key] = len(v); v.append(v[a] * (1 - t) + v[b] * t); s.append(0.0)
        return made[key]
    S = np.array(s)[f]
    whole = (S >= 0).all(1) & (S > 0).any(1)
    for t in f[~whole & (S > 0).any(1)]:
        poly = []
        for a, b in zip(t, np.roll(t, -1)):
            if s[a] >= 0:
                poly.append(a)
            if s[a] * s[b] < 0:
                poly.append(mid(a, b))
        out += [(poly[0], poly[i], poly[i + 1]) for i in range(1, len(poly) - 1)]
    return tidy(np.array(v), np.vstack([f[whole], np.array(out, int).reshape(-1, 3)]))


def rims(f):
    """Directed edges with a triangle on one side only."""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    n = f.max() + 1
    key, back = e[:, 0].astype(np.int64) * n + e[:, 1], e[:, 1].astype(np.int64) * n + e[:, 0]
    return e[~np.isin(key, back)]


def normals(v, f):
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v)
    for i in range(3):
        np.add.at(n, f[:, i], c)
    return unit(n)


def even(v, f, rounds, amount=.5, hold=None):
    """Average each vertex with its neighbours."""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]])
    a = coo_matrix((np.ones(len(e)), e.T), (len(v),) * 2).tocsr(); a.data[:] = 1
    deg = np.maximum(np.asarray(a.sum(1)), 1)
    k = amount if hold is None else amount * (~hold)[:, None]
    for _ in range(rounds):
        v = v + (a @ v / deg - v) * k
    return v


def hem(v, f, n, thick=.035, turn=.16):
    """Give every open edge a rounded thickness and a strip of lining behind it."""
    e = rims(f)
    if not len(e):
        return v, f, n, np.arange(len(v))
    rim, inv = np.unique(e, return_inverse=True); e = inv.reshape(-1, 2)
    ab = v[rim[e[:, 1]]] - v[rim[e[:, 0]]]
    into = np.zeros((len(rim), 3))                          # along the cloth, away from the edge
    for k in range(2):
        np.add.at(into, e[:, k], np.cross(n[rim[e[:, k]]], ab))
    into = unit(into)
    nr = n[rim]
    rows = [v[rim] - nr * thick * .5 - into * thick * .35, v[rim] - nr * thick, v[rim] - nr * thick * 1.3 + into * turn]
    nn = [-into, unit(-nr - into * .5), -nr]
    base, m = len(v), len(rim)
    idx = [rim] + [base + i * m + np.arange(m) for i in range(3)]
    q = []
    for r in range(3):
        a, b, c, d = idx[r][e[:, 0]], idx[r][e[:, 1]], idx[r + 1][e[:, 1]], idx[r + 1][e[:, 0]]
        q += [np.stack([b, a, d], 1), np.stack([b, d, c], 1)]
    return np.vstack([v] + rows), np.vstack([f] + q), np.vstack([n] + nn), np.concatenate([np.arange(base)] + [rim] * 3)


class Piece:
    """One finished garment: mesh, unwrap, weights and painted cloth."""

    def __init__(self, name, v, f, w, paint, size=1024, rough=.9, thick=.035, turn=.16, fine=1.0, soft=0, alpha=None, colour=None, metal=0):
        self.name, self.rough, self.alpha, self.colour = name, rough, alpha, colour
        n = normals(v, f)
        self.outer = (v, f, n, w)
        if thick:
            v, f, n, src = hem(v, f, n, thick, turn); w = w[src]
        self.v, self.f, self.n, self.w = v, f, n, w
        self.pic = self.bump = self.lit = None
        if paint is None:
            self.uv, self.t = np.zeros((len(v), 2)), np.zeros_like(f)
            return
        vm, idx, uv = xatlas.parametrize(v.astype(np.float32), f.astype(np.uint32))
        self.vm, self.uv, self.t = vm, np.stack([uv[:, 0], 1 - uv[:, 1]], 1), idx.astype(int)
        P, N, C = raster(size, size, self.uv, [(vm[t], t) for t in self.t], v, n)
        N = unit(N)
        rgb, h, *lit = paint(P, N)                         # and, if it shines by itself, the light it gives off
        near = distance_transform_edt(C == 0, return_distances=False, return_indices=True)
        self.lit = Image.fromarray((np.clip(lit[0][near[0], near[1]], 0, 1) * 255).astype(np.uint8)) if lit else None
        rgb, h = rgb[near[0], near[1]], np.broadcast_to(h, C.shape)[near[0], near[1]]
        area = lambda q: np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0]), axis=1).sum()
        on = np.hstack([uv, 0 * uv[:, :1]])
        texel = np.sqrt(area([v[f[:, i]] for i in range(3)]) / area([on[idx[:, i]] for i in range(3)])) / size      # decimetres per texel
        rng = np.random.default_rng(3)
        weave = rng.normal(size=C.shape).astype(np.float32)
        weave = gaussian_filter(weave, (.5, 1.6)) + gaussian_filter(weave.T, (1.6, .5)); weave /= weave.std()
        cavity = h - gaussian_filter(h, .10 / texel)
        rgb = rgb * (1 + np.clip(cavity * 7, -.30, .12) + .022 * fine * weave)[..., None]
        h = gaussian_filter(h, .6) + .0009 * fine * weave
        gy, gx = np.gradient(h / texel)
        nm = np.dstack([-gx, gy, np.ones_like(h)]); nm /= np.linalg.norm(nm, axis=-1, keepdims=True)
        self.pic = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
        self.bump = Image.fromarray(((nm * .5 + .5) * 255).astype(np.uint8))

    def shine(self, g, mat):
        """The light of its own, as a second picture on the same places."""
        if self.lit: g.g["materials"][mat].update(emissiveTexture=g.texture(self.lit.resize((max(256, self.lit.width // 2),) * 2, Image.LANCZOS), quality=86), emissiveFactor=[1, 1, 1])

    def sew(self, g, world):
        tex = g.texture(self.pic, quality=88) if self.pic and not self.alpha else g.texture(self.pic, "PNG") if self.pic else None
        mat = g.material(self.name, tex, color=(*(self.colour or (1, 1, 1)), 1 if not isinstance(self.alpha, float) else self.alpha), rough=self.rough,
                         normal=g.texture(self.bump.resize((self.bump.width,) * 2), quality=88) if self.bump else None, nscale=.8, double=True,
                         alpha="BLEND" if self.alpha else None)
        self.shine(g, mat)
        if getattr(self, "glow", None):                     # lit from inside
            g.g["materials"][mat].update(emissiveFactor=list(self.glow) if isinstance(self.glow, (tuple, list)) else [1, 1, 1], **({"emissiveTexture": {"index": g.g["materials"][mat]["pbrMetallicRoughness"]["baseColorTexture"]["index"]}} if tex is not None else {}))
        faces = [(tuple(a), tuple(b)) for a, b in zip(self.f if self.pic is None else self.vm[self.t], self.t)]
        g.mesh(self.name, world(self.v), self.uv, faces, self.w, mat, self.n)


def tube(path, radius, segs=10, flat=1.0, out=None, closed=False):
    """A cord along a path; `flat` < 1 squashes it along `out`. Returns vertices and triangles."""
    path = np.asarray(path, float); n = len(path)
    tan = unit(np.roll(path, -1, 0) - np.roll(path, 1, 0) if closed else np.gradient(path, axis=0))
    out = np.tile([0, 0, 1.0], (n, 1)) if out is None else np.asarray(out, float)
    a = unit(out - tan * (out * tan).sum(1, keepdims=True)); b = np.cross(tan, a)
    r = np.broadcast_to(radius, n)
    q = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    v = (path[:, None] + (a[:, None] * np.cos(q)[None, :, None] * flat + b[:, None] * np.sin(q)[None, :, None]) * r[:, None, None]).reshape(-1, 3)
    f = []
    for i in range(n if closed else n - 1):
        for s in range(segs):
            p, t = i * segs + s, i * segs + (s + 1) % segs
            u, w = (p + segs) % (n * segs), (t + segs) % (n * segs)
            f += [(p, t, w), (p, w, u)]
    if not closed:
        for c, o in ((0, 1), ((n - 1) * segs, -1)):
            f += [(c, c + s + 1, c + s)[::o] for s in range(1, segs - 1)]
    f = np.array(f)
    if trimesh.Trimesh(v, f, process=False).volume < 0:
        f = f[:, ::-1]
    return v, f


def join(*parts):
    k, vs, fs = 0, [], []
    for v, f in parts:
        vs.append(v); fs.append(np.asarray(f) + k); k += len(v)
    return np.vstack(vs), np.vstack(fs)
