"""Old and overgrown things: weathered concrete with moss, broken plaster over brick, creepers, roots, ferns, water. Shared by the wells, graves and haunted houses."""
import os
import sys
from deret import *
from scipy.ndimage import gaussian_filter
from shape import lathe, tube
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "furniture"))
from perabot import f

A = np.array
UPv = A([0, 1., 0]); X = A([1., 0, 0]); Z = A([0, 0, 1.])


def blend(a, b, k):
    k = np.clip(k, 0, 1)[..., None]; return a * (1 - k) + A(b, float) * k


def weathered(rgb=(158, 154, 144), moss=.35, dark=.5, cracks=6, seed=3, n=768, rise=0., green=(92, 98, 60)):
    """Old concrete: blotches, runs of rain, hair cracks and moss in patches. rise: more moss and damp towards the bottom of the picture."""
    r = np.random.default_rng(seed); y = np.mgrid[:n, :n][0] / n
    a = A(rgb, float) * (1 + noise(n, (90, .05), (24, .05), (5, .035), (1, .045), seed=seed))[..., None]; run = gaussian_filter(r.standard_normal((n, n)), (n / 9, n / 130), mode="wrap"); run /= run.std()
    a = blend(a, (86, 80, 68), dark * (np.clip(run - .7, 0, 2) * .30 + np.clip(noise(n, (50, 1), (9, .5), seed=seed + 1) - .7, 0, 1.4) * .32 + rise * np.clip(y - .72, 0, 1) * 1.1)); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); q = ImageDraw.Draw(im)
    for _ in range(cracks):
        x, z = r.uniform(0, n, 2); w = r.uniform(0, 6.3)
        for i in range(int(r.integers(14, 40))):
            w += r.normal(0, .55); e = x + 10 * np.cos(w), z + 10 * np.sin(w); q.line((x, z, *e), fill=tuple(int(c * .42) for c in rgb), width=2 if i < 16 else 1); x, z = e
    pits = r.uniform(0, n, (int(n * .5), 2)); [q.ellipse((x - s, z - s, x + s, z + s), fill=tuple(int(c * .62) for c in rgb)) for (x, z), s in zip(pits, r.uniform(.5, 2., len(pits)))]
    a = np.asarray(im, float); g = noise(n, (60, 1), (14, .7), (3, .35), seed=seed + 2) + rise * (y - .55) * 4.2; k = np.clip((g - (1.65 - 2.2 * moss)) * .75, 0, 1) * .78; t = (1 + noise(n, (2, .22), (7, .16), seed=seed + 4))[..., None]
    a = a * (1 - k[..., None]) + A(green, float) * t * k[..., None]; return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def rope(n=128):
    y, x = np.mgrid[:n, :n] / n; return image((150, 118, 78), .22 * np.sin((x * 2 + y * 6) * 2 * np.pi) + noise(n, (1, .12), (6, .06), seed=4))


class Old(Row):
    coarse = .25                                                     # how finely stones are divided, for the soft shade in corners

    def __init__(self, paint=(226, 222, 208), seed=2, dirt=.8, look=None):
        super().__init__(paint, seed, dirt, look); M = self.M; g = np.random.default_rng(seed); self.g = g
        M("Batu", image=weathered(seed=seed), rough=.95); M("Lumut", image=weathered((140, 136, 122), .62, .6, 4, seed + 3), rough=.97); M("Gelap", image=weathered((74, 72, 66), .45, .6, 2, seed + 5), rough=.98); M("Bata", image=bricks((138, 78, 58), (146, 138, 124)), rough=.95)
        M("Wood", image=wood((112, 84, 60)), rough=.88); M("Kayu", image=wood((112, 84, 60)), rough=.88); M("Besi", (.045, .046, .046), .62, .5); M("Tali", image=rope(), rough=.95); M("Rumput", (.13, .22, .05), .9, double=True); M("Sulur", (.13, .085, .045), .9); M("Air", (.10, .20, .23), .06, coat=.6); M("Basah", (.09, .15, .16), .05, alpha=.55)
        from payung import rust
        M("Karat", image=rust(6, (112, 70, 52)), rough=.8, metal=.3); self.quiet += ["Rumput"]

    # --- shapes ---------------------------------------------------------------------------------------------------------------------------------------------
    def ring(self, mat, at, profile, tex=1., seg=48, axis=UPv, sharp=35, wob=0., node="Building", arc=1):
        """Turned like a pot, but with a picture that keeps its size: profile (height, radius)."""
        m = lathe(profile, f(A(at, float))[0], f(A(axis, float))[0], seg, sharp, arc=arc); pr = A(profile, float); k = len(pr) - 1; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; w = max(1, round(2 * np.pi * pr[:, 1].max() / tex)); v = m.uv[:, 1] * k
        m.uv = np.stack([m.uv[:, 0] * w * arc, np.interp(v, np.arange(k + 1), s) / tex], 1); self.put(mat, m, node=node)

    def stoneblock(self, mat, x0, x1, y0, y1, z0, z1, r=.02, tex=1.2, node="Building"):
        """A block with worn edges."""
        from perabot import bar as rounded
        p, n, k = rounded(A([x1 - x0, y1 - y0, z1 - z0]), min(r, (x1 - x0) * .45, (y1 - y0) * .45, (z1 - z0) * .45), 9 if LIGHT else self.coarse, 1 if LIGHT else 2); uv = np.where((k == 1)[:, None], p[:, [0, 2]], np.where((k == 0)[:, None], p[:, [2, 1]], p[:, [0, 1]])); c = A([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
        self.put(mat, turn_in(p + c, np.arange(len(p)).reshape(-1, 3), n, uv / tex + .5 + (c[[0, 1]] + c[2]) * .37), node=node)

    def stepped(self, mat, x, z, y, layers, tex=1.2, node="Building"):
        """Courses on top of one another: (width, depth, height, r or flare). Returns the top."""
        for w, d, h, r in layers:
            self.stoneblock(mat, x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2, r, tex, node); y += h
        return y

    def taper(self, mat, x, z, y0, y1, w0, d0, w1, d1, tex=1.2):
        c = [(-1, 1), (1, 1), (1, -1), (-1, -1)]; p = lambda i, w, d, y: (x + c[i % 4][0] * w / 2, y, z + c[i % 4][1] * d / 2); [self.quad(mat, p(i, w0, d0, y0), p(i + 1, w0, d0, y0), p(i + 1, w1, d1, y1), p(i, w1, d1, y1), tex) for i in range(4)]

    # --- growth -------------------------------------------------------------------------------------------------------------------------------------------
    def tuft(self, x, z, y=0., n=18, h=.22, r=.10, seed=None):
        """Grass: thin blades that lean outwards."""
        g = self.g if seed is None else np.random.default_rng(seed); n = max(5, n // 3) if LIGHT else n; P, T, N = [], [], []
        for i in range(n):
            a, d, l = g.uniform(0, 6.3), r * np.sqrt(g.random()), h * g.uniform(.5, 1.1); o = A([np.sin(a), 0, np.cos(a)]); s = A([o[2], 0, -o[0]]) * (.016 if LIGHT else .0075) * (.6 + h * 2); p = A([x, y, z]) + o * d; m = p + UPv * l * .62 + o * l * .22; e = p + UPv * l * .95 + o * l * .60; k = len(P); P += [p - s, p + s, m + s * .75, m - s * .75, e]; q = unit((o * .5 + UPv * .8)[None])[0]; N += [q] * 5; T += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 3, k + 2, k + 4)]
        T = A(T); self.put("Rumput", turn_in(P, np.vstack([T, T[:, ::-1]]) if False else T, N, np.zeros((len(P), 2))))

    def fern(self, x, z, y=0., h=.4, n=11, seed=0):
        """Arching fronds with small leaflets."""
        g = np.random.default_rng(seed); n = 6 if LIGHT else n; k = 5 if LIGHT else 11
        for i in range(n):
            a = i * 2.4 + g.normal(0, .2); l = h * g.uniform(.8, 1.15); d = A([np.sin(a), 0, np.cos(a)]); s = A([d[2], 0, -d[0]]); t = np.linspace(0, 1, k + 1); c = A([x, y, z]) + d * (l * t * .85)[:, None] + UPv * (l * (1.05 * t - .85 * t ** 2.2))[:, None]; P, T, N = [], [], []
            for j in range(1, k + 1):
                w = l * .30 * np.sin(np.pi * (t[j] * .86 + .12)); b = c[j] - c[j - 1]; q = unit(np.cross(s, b)[None])[0]; q = q if q[1] > 0 else -q
                for e in (-1, 1):
                    m = len(P); P += [c[j] - b * .5, c[j] + s * e * w * .55 + b * .55, c[j] + s * e * w - UPv * w * .25 + b * .45, c[j] + b * .15]; N += [q] * 4; T += [(m, m + 1, m + 3), (m + 1, m + 2, m + 3)]
            self.put("Leaf" if i % 3 else "Leaf2", turn_in(P, T, N, np.zeros((len(P), 2))))

    def leaflet(self, mat, o, d, n, s):
        """Leaves on a wall, many at once: points, the way each hangs, the wall's outward direction, size."""
        o, d, n = (np.atleast_2d(A(v, float)) for v in (o, d, n)); m = len(o); n = np.broadcast_to(n, (m, 3)); d = unit(d); w = unit(np.cross(d, n)); s = np.broadcast_to(np.asarray(s, float), m)[:, None]; P = np.stack([o, o + (d * .45 + w * .42 + n * .16) * s, o + (d + n * .10) * s, o + (d * .45 - w * .42 + n * .16) * s], 1).reshape(-1, 3); k = np.arange(m)[:, None] * 4
        t = np.vstack([k + [0, 1, 2], k + [0, 2, 3]]); nn = np.repeat(unit(n + d * .15), 4, 0); c = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); t = np.where(((c * nn[t[:, 0]]).sum(1) < 0)[:, None], t[:, ::-1], t); self.put(mat, turn_in(P, t, nn, np.tile([(0, 0), (1, 0), (1, 1), (0, 1)], (m, 1))))

    def creeper(self, o, a, path, seed=0, r=.011, size=.075, dense=26, branch=3, n=None):
        """A climber on a wall from o along a: path in (along, height); it puts out side shoots."""
        g = np.random.default_rng(seed); o, a = A(o, float), A(a, float); n = np.cross(a, UPv) if n is None else A(n, float); w = lambda q, z=.012: o + a * q[0] + UPv * q[1] + n * z; q = smooth_path(path); L, D = [], []
        def shoot(q, r, k):
            self.bent("Sulur", [w(p, r) for p in q[::(3 if LIGHT else 1)]], r, 3 if LIGHT else 5, step=.12)
            l = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); m = int(l * dense * (.45 if LIGHT else 1))
            for _ in range(m):
                i = g.integers(0, len(q)); L.append(w(q[i] + g.normal(0, .045, 2), .02 + g.uniform(0, .03))); t = g.normal(0, 1.1); D.append(a * np.sin(t) - UPv * np.cos(t) * .8 + n * .25)
            for _ in range(k):
                i = g.integers(len(q) // 5, len(q) - 1); d = q[min(i + 1, len(q) - 1)] - q[i - 1]; t = np.arctan2(d[1], d[0]) + g.choice([-1, 1]) * g.uniform(.5, 1.0); p = [q[i]]
                for _ in range(5): t += g.normal(0, .3); p.append(p[-1] + A([np.cos(t), np.sin(t)]) * l * .055)
                shoot(smooth_path(p), r * .6, 0)
        shoot(q, r, branch); s = size * (1.6 if LIGHT else 1) * g.uniform(.7, 1.2, len(L)); i = g.random(len(L)) < .35
        if len(L): L, D = A(L), A(D); [self.leaflet(m, L[k], D[k], n, s[k]) for m, k in (("Leaf", ~i), ("Leaf2", i)) if k.any()]

    def root(self, path, r0, r1, mat="Sulur", seg=7):
        q = smooth_path(path, 3 if max(r0, r1) > .05 or len(path) > 3 else 2); self.put(mat, tube(f(q), np.linspace(r0, r1, len(q)), 4 if LIGHT else seg, smooth_=False))

    def stones(self, x, z, y=0, n=5, s=.10, spread=.3, seed=0, mat="Batu"):
        from cetak import mould, pour
        g = np.random.default_rng(seed)
        for _ in range(n):
            a, d = g.uniform(0, 6.3), spread * np.sqrt(g.random()); k = s * g.uniform(.5, 1.2); self.lump(mat, (x + np.sin(a) * d, y + k * .25, z + np.cos(a) * d), k * 2, k * 1.4, g.uniform(0, 3), 0, .7, int(g.integers(1e6)), .22)

    # --- things ------------------------------------------------------------------------------------------------------------------------------------------
    def bucket(self, at, r=.13, h=.24, mat="Hijau tosca", node="Building", water=None, bail=.16, metal=False, lean=0.):
        """A pail that hangs from its bail; `at` is the middle of its foot."""
        x, y, z = at; self.ring(mat, at, [(0, 0), (0, r * .74), (.008, r * .77), (h * .5, r * .89), *([(h * .5, r * .915), (h * .53, r * .915), (h * .53, r * .895)] if metal else []), (h - .02, r * .985), (h - .02, r * 1.06), (h, r * 1.07), (h, r * .97), (.02, r * .74), (.02, 0)], .4, 16 if LIGHT else 30, node=node)
        t = np.linspace(0, np.pi, 6 if LIGHT else 15); self.bent("Besi", np.stack([x + r * 1.05 * np.cos(t), y + h - .015 + bail * np.sin(t) * np.cos(lean), z + bail * np.sin(t) * np.sin(lean)], 1), .0042, 5, node=node)
        [self.soft(mat, (x + s * r * 1.05, y + h - .015, z), (.018, .035, .03), .005, node=node) for s in (-1, 1)]
        if water: self.sheet("Air", Point(0, 0).buffer(r * .93, 6), (x, y + h * water, z), X, -Z, node=node)

    def rope(self, path, r=.008, node="Building"):
        self.bent("Tali", path, r, 4 if LIGHT else 6, node=node, step=.05)

    def wound(self, x0, x1, y, z, r, turns, t=.008, node="Building"):
        """Rope wound on a beam along x."""
        k = np.linspace(0, 2 * np.pi * turns, turns * (6 if LIGHT else 14)); self.bent("Tali", np.stack([np.linspace(x0, x1, len(k)), y + (r + t) * np.cos(k), z + (r + t) * np.sin(k)], 1), t, 4 if LIGHT else 6, node=node, step=.03)

    def puddle(self, x, z, y, rx, rz, seed=0):
        g = np.random.default_rng(seed); t = np.linspace(0, 2 * np.pi, 30)[:-1]; k = 1 + .16 * np.sin(2 * t + g.uniform(0, 6)) + .12 * np.sin(3 * t + g.uniform(0, 6)) + .06 * np.sin(5 * t); self.sheet("Basah", Polygon(np.stack([rx * k * np.cos(t), rz * k * np.sin(t)], 1)), (x, y + .003, z), X, -Z)


def smooth_path(points, n=6):
    from cetak import path as even
    q = A(points, float)
    if len(q) < 3: return q[0] + (q[-1] - q[0]) * np.linspace(0, 1, n)[:, None]
    from scipy.interpolate import splev, splprep
    t, _ = splprep(q.T, s=0, k=min(3, len(q) - 1)); return np.stack(splev(np.linspace(0, 1, n * len(q)), t), 1)
