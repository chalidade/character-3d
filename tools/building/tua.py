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
    a = np.asarray(im, float); g = noise(n, (60, 1), (14, .7), (3, .35), seed=seed + 2) + rise * (y - .55) * 4.2; k = np.clip((g - (1.65 - 2.2 * moss)) * .75, 0, 1) * .78 * (moss > 0); t = (1 + noise(n, (2, .22), (7, .16), seed=seed + 4))[..., None]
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


# --- ruined houses ---------------------------------------------------------------------------------------------------------------------------------------
def arched(x0, x1, y0, y1, rise=None, n=None):
    """An opening whose top is bowed: a half circle, or only `rise` high."""
    h = (x1 - x0) / 2; rise = h if rise is None else rise; t = np.linspace(0, np.pi, n or (7 if LIGHT else 15)); c = (x0 + x1) / 2; return Polygon([(x0, y0), (x1, y0), *[(c + h * np.cos(k), y1 - rise + rise * np.sin(k)) for k in t]])


class Ruin(Old):
    def __init__(self, seed=3, tile=(150, 82, 56), wall=(206, 200, 184), moss=.24):
        super().__init__(seed=seed); M = self.M; M("Dinding", image=weathered(wall, moss, 1.0, 12, 41 + seed, 1024, rise=.5), rough=.95); M("Dalam", image=weathered((112, 108, 98), .10, 1.0, 12, 51, 768), rough=.96); M("Papan lapuk", image=wood((122, 102, 80)), rough=.92); M("Papan gelap", image=wood((74, 60, 48)), rough=.95); M("Daun jendela", image=weathered((96, 74, 58), 0, .8, 0, 61, 256), rough=.85); M("Pecahan", (.10, .13, .14), .08, alpha=.62, double=True); M("Lubang", (.008, .008, .009), .9)
        a = np.asarray(weathered(tile, .10, .8, 0, 71, 768), float); g = np.random.default_rng(5); k = 768 // 6; tone = np.kron(g.normal(1, .13, (6, 6)), np.ones((k, k)))[..., None]; M("Genteng", image=Image.fromarray((a * tone).clip(0, 255).astype(np.uint8)), rough=.9); M("Genteng lumut", image=weathered(tuple(int(c * .72) for c in tile), .70, .7, 0, 73, 512), rough=.97); self.quiet += ["Lubang", "Pecahan", "Papan gelap"]

    def hollow(self, o, a, area, holes=(), outer="Dinding", inner="Dalam", deep=.16, tex=5.5, trim=None, inset=0.):
        """A wall of any outline with openings of any outline (shapes in metres along a and up); one sees it from both sides."""
        o, a = A(o, float), A(a, float); n = np.cross(a, UPv); s = area.difference(unary_union(list(holes))) if len(holes) else area; self.sheet(outer, s, o, a, UPv, tex); x0, y0, x1, y1 = area.bounds; q = s.intersection(rect(x0 + inset, y0, x1 - inset, y1)) if inset else s
        self.sheet(inner, affinity.scale(q, -1, 1, origin=(0, 0)), o - n * deep, -a, UPv, 3.2)
        for h in holes:
            h = h.intersection(area)
            for g in getattr(h, "geoms", [h]):
                c = A(shapely.geometry.polygon.orient(g).exterior.coords)
                for p, r in zip(c[:-1], c[1:]):
                    if abs(p[1] - y0) < 1e-3 and abs(r[1] - y0) < 1e-3: continue
                    self.quad(outer, *(o + a * v[0] + UPv * v[1] - n * z for v, z in ((p, 0), (r, 0), (r, deep), (p, deep))), 2.)
            if trim:
                b = h.buffer(trim, join_style=2).difference(h).intersection(rect(-99, max(y0, h.bounds[1] - (trim if h.bounds[1] > y0 + .5 else 0)), 99, 99)); self.solid("Batu", b, o, a, UPv, .035, tex=1.4)

    def leaf(self, o, a, w, y0, y1, ajar, mat="Daun jendela", side=1, drop=0., louvre=True):
        """A shutter that hangs open: hinged at o, `ajar` radians from the wall's plane towards the street; drop: how far it sags."""
        o, a = A(o, float), A(a, float); n = np.cross(a, UPv); d = (a * np.cos(ajar) + n * np.sin(ajar)); up = unit((UPv + d * drop)[None])[0]; q = lambda u, y, z=0: o + d * u + up * y + np.cross(d, up) * z; t, e, z = .05, .032, .016; sg = 1
        def b(u0, u1, v0, v1, z=z): c = [q(*v) for v in ((u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z), (u0, v0, -z), (u1, v0, -z), (u1, v1, -z), (u0, v1, -z))]; [self.quad(mat, *(c[i] for i in f_), .7) for f_ in ((0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0))]
        for v in ((0, t, y0, y1), (w - t, w, y0, y1), (t, w - t, y0, y0 + t), (t, w - t, y1 - t, y1), (t, w - t, (y0 + y1) / 2 - t / 2, (y0 + y1) / 2 + t / 2)): b(*v)
        k = max(3, int((y1 - y0 - 2 * t) / (.22 if LIGHT else .075))); h = (y1 - y0 - 2 * t) / k
        for i in range(k):
            y = y0 + t + i * h
            if self.g.random() < .12: continue                         # a slat has gone
            for s in (1, -1): c = [q(t, y, z * .8), q(w - t, y, z * .8), q(w - t, y + h * 1.05, -z * .8), q(t, y + h * 1.05, -z * .8)]; self.quad(mat, *(c if s > 0 else c[::-1]), .7)

    def oldwindow(self, o, a, x0, x1, y0, y1, cols=2, rows=2, frame="Daun jendela", glass=.55, deep=.10, rise=0., black=False):
        """What is left of a window: frame, some bars, splinters in the corners. black: nothing to be seen behind it."""
        o_, a_ = A(o, float), A(a, float); n = np.cross(a_, UPv); t = .05; bar_ = lambda *q: self.bar(frame, o, a, *q, -deep - .02, -deep + .03); g = self.g; [bar_(*q) for q in ((x0, x0 + t, y0, y1), (x1 - t, x1, y0, y1), (x0 + t, x1 - t, y0, y0 + t), (x0 + t, x1 - t, y1 - t - rise, y1 - rise))]; p = lambda u, v, z=-deep: o_ + a_ * u + UPv * v + n * z
        if black: self.quad("Lubang", p(x0, y0, -deep - .05), p(x1, y0, -deep - .05), p(x1, y1, -deep - .05), p(x0, y1, -deep - .05))
        for i in range(1, cols): x = x0 + (x1 - x0) * i / cols; bar_(x - .017, x + .017, y0 + t, y1 - rise - t)
        for j in range(1, rows): y = y0 + (y1 - rise - y0) * j / rows; bar_(x0 + t, x1 - t, y - .014, y + .014)
        for i in range(cols):
            for j in range(rows):
                a0, a1, b0, b1 = x0 + (x1 - x0) * i / cols, x0 + (x1 - x0) * (i + 1) / cols, y0 + (y1 - rise - y0) * j / rows, y0 + (y1 - rise - y0) * (j + 1) / rows; cell = rect(a0, b0, a1, b1); k = g.random()
                if k > glass + .25: continue
                if k < glass * .8:                                  # a hole with long points round it
                    m = 9; q = np.arange(m) * 2 * np.pi / m + g.uniform(0, 1); r = g.uniform(.10, .52, m) * min(a1 - a0, b1 - b0); c = A([(a0 + a1) / 2, (b0 + b1) / 2]) + g.normal(0, .05, 2); cell = cell.difference(Polygon(np.stack([c[0] + r * np.cos(q), c[1] + r * np.sin(q)], 1)).buffer(0))
                [self.sheet("Pecahan", s, p(0, 0), a_, UPv) for s in getattr(cell, "geoms", [cell]) if s.area > .002]

    def oldroof(self, pts, gone=.03, holes=(), moss=.25, sag=0., w=.27, row=.30, seed=0, under=True, bend=None):
        """A roof plane laid tile by tile, some slipped, some lost, in places green. pts: the eaves first, seen from outside anticlockwise. holes: (along, up, half width, half height)."""
        p = A(pts, float); o = p[0]; a = unit((p[1] - p[0])[None])[0]; n = unit(np.cross(a, p[-1] - p[0])[None])[0]; b = np.cross(n, a); area = Polygon(np.stack([(p - o) @ a, (p - o) @ b], 1)); x0, y0, x1, y1 = area.bounds; g = np.random.default_rng(seed); inner = area.buffer(.02); l_ = x1 - x0
        if LIGHT: w, row = w * 2.4, row * 2
        wave = lambda q: q - UPv * (sag * np.sin(np.pi * np.clip(((q - o) @ a) / l_, 0, 1)) * np.clip(((q - o) @ b) / y1, 0, 1) ** .7)[..., None] if sag else q; blot = noise(64, (9, 1), (3, .5), seed=seed + 2); P, T, N, U, which = [], [], [], [], []
        for j in range(int(np.ceil((y1 - y0) / row))):
            v0 = y0 + j * row; v1 = v0 + row * 1.10; c = area.intersection(rect(x0, v0 + .01, x1, v0 + .02))
            if c.is_empty: continue
            for i in range(int(np.ceil((x1 - x0) / w))):
                u0 = x0 + i * w; m = A([u0 + w / 2, v0 + row / 2])
                if any(abs((m[0] - h[0]) / h[2]) ** 2 + abs((m[1] - h[1]) / h[3]) ** 2 < 1 + g.normal(0, .3) for h in holes) or g.random() < gone: continue
                cell = rect(u0 + .003, v0, u0 + w - .003, v1); part = cell.intersection(inner)
                if part.is_empty or part.area < .15 * cell.area: continue
                e0, f0, e1, f1 = part.bounds; ends = lambda q: part.bounds if q.is_empty else q.bounds; low = ends(part.intersection(rect(-99, v0 - .01, 99, v0 + .03))); hi = ends(part.intersection(rect(-99, f1 - .03, 99, 99))); t = g.normal(0, .035) if g.random() < .85 else g.normal(0, .16); dv = -abs(g.normal(0, .02)); lift = .040 + abs(g.normal(0, .010)); k = len(P)
                xs = (0, .28, .72, 1.) if not LIGHT else (0, 1.); hh = (.012, .040, .040, .0) if not LIGHT else (.02, .02)
                for vv, (s0, s1), z in ((v0 + dv, (low[0], low[2]), lift), (min(v1, f1), (hi[0], hi[2]), .0)):
                    for s, h in zip(xs, hh): u = s0 + (s1 - s0) * s; q = A([u - m[0], vv - m[1]]); q = A([q[0] - q[1] * t, q[1] + q[0] * t]) + m; P.append(o + a * q[0] + b * q[1] + n * (z + h)); U.append((g.random() * 0 + (i % 6 + s * .98) / 6, (j % 6 + (vv > m[1])) / 6)); N.append(unit((n + a * (s - .5) * .9 * (len(xs) > 2) + b * .1)[None])[0])
                r_ = len(xs); f_ = [(k + s, k + s + 1, k + s + 1 + r_) for s in range(r_ - 1)] + [(k + s, k + s + 1 + r_, k + s + r_) for s in range(r_ - 1)]; T += f_; which += [blot[int(v0 * 5 + 7 * seed) % 64, int(u0 * 5) % 64] > 1.25 - 1.6 * moss] * len(f_)
                k = len(P)                                          # the front edge, and what one sees from below
                for s in range(r_): P.append(P[k - 2 * r_ + s] - n * .035); U.append(U[k - 2 * r_ + s]); N.append(-b)
                for s in range(r_): P.append(P[k - 2 * r_ + s]); U.append((U[k - 2 * r_ + s][0], U[k - 2 * r_ + s][1] + .03)); N.append(-b)
                f_ = [(k + s, k + s + 1, k + s + 1 + r_) for s in range(r_ - 1)] + [(k + s, k + s + 1 + r_, k + s + r_) for s in range(r_ - 1)]; T += f_; which += [False] * len(f_)
        P, T, N, U, which = wave(A(P)), A(T), A(N), A(U), A(which)
        for m, k in (("Genteng", ~which), ("Genteng lumut", which)):
            if k.any(): self.put(m, turn_in(P, T[k], N, U))
        if under:                                                    # battens and rafters, black boards where nothing is missing
            for q in np.arange(y0 + .1, y1, .6 if LIGHT else .32):
                c = area.intersection(shapely.LineString([(x0 - 1, q), (x1 + 1, q)]))
                if c.geom_type == "LineString" and c.length > .1: s = np.linspace(c.bounds[0], c.bounds[2], 2 if not sag else 7); k = wave(o + np.outer(s, a) + b * q - n * .02); [self.rod("Papan gelap", k[i], k[i + 1], .018, 4) for i in range(len(k) - 1)]
            for q in np.arange(x0 + .12, x1, 1.6 if LIGHT else .8):
                c = area.intersection(shapely.LineString([(q, y0 - 1), (q, y1 + 1)]))
                if c.geom_type == "LineString" and c.length > .1: s = np.linspace(c.bounds[1], c.bounds[3], 2 if not sag else 4); k = wave(o + a * q + np.outer(s, b) - n * .07); [self.rod("Papan gelap", k[i], k[i + 1], .036, 4) for i in range(len(k) - 1)]
            low = area
            for h in holes: low = low.difference(affinity.scale(Point(h[0], h[1]).buffer(1, 5), h[2] * 1.25, h[3] * 1.25))
            m = np.cross(-a, b); s = affinity.scale(low.buffer(-.03), -1, 1, origin=(0, 0)); xy = lambda q: q
            P2 = []; T2 = []
            for g_ in getattr(s, "geoms", [s]):
                for i in range(int(np.ceil(l_ / 1.))):               # in strips, so that it can sag with the rest
                    c = g_.intersection(rect(-(x0 + (i + 1) * 1.), -99, -(x0 + i * 1.), 99))
                    for f_ in getattr(c, "geoms", [c]):
                        if f_.geom_type != "Polygon" or f_.area < 1e-4: continue
                        for t in shapely.constrained_delaunay_triangles(f_).geoms: q = A(t.exterior.coords)[:3]; q = q if t.exterior.is_ccw else q[::-1]; k = len(P2); P2 += [o - a * v[0] + b * v[1] - n * .008 for v in q]; T2.append((k, k + 1, k + 2))
            P2 = wave(A(P2)); T2 = A(T2); self.put("Papan gelap", turn_in(P2, T2, np.tile(-n, (len(P2), 1)), P2[:, [0, 2]] / 2)); self.put("Papan gelap", turn_in(P2, T2[:, ::-1], np.tile(n, (len(P2), 1)), P2[:, [0, 2]] / 2))

    def boardwall(self, o, a, l, top, holes=(), y0=0., w=.19, gone=.05, mat="Papan lapuk", back="Papan gelap", seed=0):
        """Upright planks, each cut to the wall's outline, a few short, crooked or missing. top: a height or a function of x."""
        o, a = A(o, float), A(a, float); n = np.cross(a, UPv); g = np.random.default_rng(seed); w = w * 2 if LIGHT else w; k = round(l / w); w = l / k; top = top if callable(top) else (lambda x, t=top: t)
        for i in range(k):
            x0, x1 = i * w, (i + 1) * w; strip = Polygon([(x0 + .004, y0), (x1 - .004, y0), (x1 - .004, top(x1)), (x0 + .004, top(x0))]); strip = strip.difference(unary_union([rect(*h) for h in holes])) if len(holes) else strip
            for s in getattr(strip, "geoms", [strip]):
                if s.is_empty or s.area < .004: continue
                q = g.random(); d = .012 * (i % 2)
                if q < gone: b0, b1 = s.bounds[1], s.bounds[3]; c = g.uniform(.3, .8); s = s.intersection(Polygon([(x0, b0), (x1, b0), (x1, b0 + (b1 - b0) * c), (x0, b0 + (b1 - b0) * (c + g.normal(0, .06)))]))
                elif q < gone * 2.2: s = affinity.rotate(s, g.normal(0, 1.6), origin=(x0, s.bounds[3]))
                if s.is_empty: continue
                v0 = g.uniform(0, 5); self.sheet(mat, affinity.translate(s, 0, 0), o + n * d, a, UPv, .9, 3); self.sheet(back, affinity.scale(s, -1, 1, origin=(0, 0)), o + n * (d - .022), -a, UPv, .9, 3); c = A(s.exterior.coords) if s.geom_type == "Polygon" else []
                for p, r in zip(c[:-1], c[1:]): z = (r - p); [self.quad(back, *(o + a * v[0] + UPv * v[1] + n * (d + e) for v, e in ((p, -.022), (r, -.022), (r, 0), (p, 0))), .9, both=True)] if abs(z[1]) < .2 or not LIGHT else None

    def cobweb(self, corner, u, v, r=.5):
        """A spider's web in a corner between the directions u and v."""
        if "Jaring" not in self.B.mats:
            n = 512; im = Image.new("RGBA", (n, n), (220, 220, 214, 0)); q = ImageDraw.Draw(im); t = np.linspace(0, np.pi / 2, 9); rr = [n * (.97 - .25 * abs(np.sin(k * 2)) * (.6 + .4 * (i % 2))) for i, k in enumerate(t)]; [q.line((0, 0, m * np.cos(k), m * np.sin(k)), fill=(226, 226, 220, 190), width=2) for k, m in zip(t, rr)]
            for s in np.linspace(.12, .92, 11): p = [(m * s * np.cos(k), m * s * np.sin(k)) for k, m in zip(t, rr)]; [q.line((*p[i], *[(p[i][e] + p[i + 1][e]) * .47 for e in (0, 1)], *p[i + 1]), fill=(226, 226, 220, 150), width=2) for i in range(8)]
            self.M("Jaring", image=im, rough=.9, alpha=.75, double=True); self.quiet.append("Jaring")
        c, u, v = (A(k, float) for k in (corner, u, v)); n_ = unit(np.cross(u, v)[None])[0]; self.put("Jaring", turn_in([c, c + u * r, c + u * r + v * r, c + v * r], [(0, 1, 2), (0, 2, 3)], np.tile(n_, (4, 1)), [(0, 1), (1, 1), (1, 0), (0, 0)]))

    def rocker(self, x, z, y=0., turn=0., node="Building", mat="Papan lapuk"):
        """A rocking chair with a slatted back and curved runners."""
        c, s = np.cos(turn), np.sin(turn); q = lambda a, h, b: A([x + a * c + b * s, y + h, z - a * s + b * c]); r_ = lambda p, e, r: self.rod(mat, p, e, r, 5 if LIGHT else 8, node)
        for e in (-1, 1):
            t = np.linspace(-.52, .46, 6 if LIGHT else 15); self.bent(mat, [q(e * .25, .03 + .34 * k * k + (.0 if k < 0 else .0), k) for k in t], .019, 5, node, step=.1); r_(q(e * .25, .07, .22), q(e * .25, .66, .24), .021); r_(q(e * .25, .07, -.20), q(e * .23, 1.12, -.38), .021); self.bent(mat, [q(e * .25, .66, .27), q(e * .27, .675, .05), q(e * .25, .66, -.28)], .024, 6, node, flat=.6, step=.08); r_(q(e * .25, .24, -.21), q(e * .25, .24, .225), .012)
            self.turned(mat, q(e * .23, 1.12, -.38), UPv, [(0, .019), (.02, .028), (.05, .024), (.07, 0)], 10, node)
        for b in (.225, -.21): r_(q(-.25, .22, b), q(.25, .22, b), .012)
        for i in range(6): a = -.205 + i * .082; self.quad(mat, q(a - .036, .43, .25), q(a + .036, .43, .25), q(a + .036, .40, -.22), q(a - .036, .40, -.22), .7, node, both=True); r_(q(a, .40, -.23), q(a, 1.0, -.355), .010)
        for h, b in ((.44, -.25), (1.0, -.355), (.72, -.305)): r_(q(-.24, h, b), q(.24, h, b), .020)
        r_(q(-.25, .415, .24), q(.25, .415, .24), .018)

    def lantern(self, x, y, z, s=1., glow="Nyala", node="Building", hook=0., rust="Karat"):
        """An old storm lantern."""
        if glow not in self.B.mats: self.lamp(glow, (.95, .55, .20), (1., .52, .14), 2.6); self.M("Kaca lentera", (.95, .86, .66), .06, alpha=.28); self.quiet.append("Kaca lentera")
        n = 10 if LIGHT else 28; o = (x, y, z); T = lambda m, p: self.turned(m, o, UPv, [(a * s, b * s) for a, b in p], n, node); T(rust, [(0, 0), (0, .082), (.012, .086), (.045, .082), (.060, .060), (.070, .040), (.092, .038), (.095, .052), (.105, .052), (.105, 0)]); T("Kaca lentera", [(.105, .040), (.14, .062), (.175, .066), (.215, .050), (.24, .036)]); T(rust, [(.235, .0), (.235, .050), (.25, .052), (.262, .040), (.30, .036), (.31, .058), (.318, .058), (.345, .018), (.36, .0)]); T(glow, [(.105, 0), (.115, .012), (.14, .017), (.165, .010), (.195, 0)])
        for e in (-1, 1): self.bent(rust, [(x + e * k * s, y + h * s, z) for k, h in ((.082, .03), (.098, .09), (.098, .22), (.080, .28), (.040, .315))], .007 * s, 6, node, step=.03)
        for h in (.145, .20): self.bent(rust, [(x + .069 * s * np.cos(k), y + h * s, z + .069 * s * np.sin(k)) for k in np.linspace(0, 2 * np.pi, 9 if LIGHT else 17)], .0028 * s, 4, node, step=.05 if LIGHT else .015)
        k = np.linspace(0, np.pi, 5 if LIGHT else 11); self.bent(rust, [(x + .098 * s * np.cos(v), y + (.25 + .19 * np.sin(v)) * s, z) for v in k], .0035 * s, 5, node, step=.05 if LIGHT else .015)
