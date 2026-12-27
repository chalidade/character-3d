"""Parts that shops, stalls and roadside things share: ribbed sheets, folding gates, solid letters, lamps, stains. Metres, x to the right, y up, z towards the street."""
import os
import sys
import numpy as np
import shapely
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from PIL import Image, ImageDraw, ImageFont
from shapely import affinity
from shapely.geometry import Point, Polygon, box as rect
from shapely.ops import unary_union
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "furniture"))
from perabot import Thing, bar, f, text, wood
from build import House, image, noise, plants, plaster, stone, turn_in, unit
from shape import Mesh, loft

R, L, F, B, UP = (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)       # directions along walls; a wall that runs along R faces the street
INTER = "/usr/share/fonts/opentype/inter/InterDisplay-%s.otf"
BOLD, BLACK, MEDIUM = INTER % "Bold", INTER % "Black", INTER % "Medium"


def word(s, height, font=BLACK, at=(0, 0), align=0, lean=0):
    """Letters as a flat shape, `height` for a capital; align 0 left, .5 middle, 1 right."""
    up = TextPath((0, 0), "H", size=100, prop=FontProperties(fname=font)).get_extents().height
    rings = [Polygon(r) for r in TextPath((0, 0), s, size=100, prop=FontProperties(fname=font)).to_polygons() if len(r) > 3]
    out = Polygon()
    for r in sorted((r.buffer(0) for r in rings), key=lambda r: -r.area):       # a ring within a letter is its hole
        out = out.difference(r) if out.contains(r.representative_point()) else out.union(r)
    k = height / up; x0, _, x1, _ = out.bounds; g = affinity.scale(affinity.translate(out, -x0 - (x1 - x0) * align), k, k, origin=(0, 0)); return affinity.translate(affinity.skew(g, lean, origin=(0, 0)), *at)


def smooth(points, close=True, n=12):
    """A closed curve through points."""
    from scipy.interpolate import splev, splprep
    q = np.array(points, float); q = np.vstack([q, q[:1]]) if close else q; t, _ = splprep(q.T, s=0, per=close, k=min(3, len(q) - 1)); return np.stack(splev(np.linspace(0, 1, n * len(points)), t), 1)


def stained(rgb, seed=1, n=768, dirt=(96, 84, 66), amount=.5):
    """Old plaster: runs of rain, blotches and fine cracks. Lies once over a wall, so use it with a large `tex`."""
    r = np.random.default_rng(seed); y = np.mgrid[:n, :n][0] / n
    run = noise(n, (3, 1), seed=seed + 1).mean(0, keepdims=True) + .6 * noise(n, (9, 1), seed=seed + 2); blot = np.clip(noise(n, (46, 1), (17, .5), seed=seed) - .9, 0, 2)
    im = image(rgb, noise(n, (40, .022), (12, .014), (1, .014), seed=seed)); d = np.clip(.05 * blot + .035 * np.clip(run, 0, 3), 0, .6)[..., None] * amount * 2
    a = np.asarray(im, float) * (1 - d) + np.array(dirt) * d; im = Image.fromarray(a.astype(np.uint8)); p = ImageDraw.Draw(im)
    for _ in range(int(9 * amount * 2)):
        x, z = r.uniform(0, n, 2); w = r.uniform(0, 2 * np.pi)
        for _ in range(int(r.integers(8, 26))):
            w += r.normal(0, .5); q = x + 9 * np.cos(w), z + 9 * np.sin(w); p.line((x, z, *q), fill=tuple(int(c * .66) for c in rgb), width=1); x, z = q
    return im


def tiles(rgb, n=512, cols=4, rows=4, line=.55, joint=.012, vary=.02, seed=3):
    """Square ceramic tiles, `cols` to a picture."""
    y, x = np.mgrid[:n, :n] / n; u, v = (x * cols) % 1, (y * rows) % 1; each = np.random.default_rng(seed).normal(0, vary, (rows, cols))[(y * rows).astype(int), (x * cols).astype(int)]
    gap = (np.minimum(u, 1 - u) < joint * cols / 2) | (np.minimum(v, 1 - v) < joint * rows / 2); return image(rgb, each - (1 - line) * gap + noise(n, (30, .012), (1, .008), seed=seed))


def bricks(rgb=(158, 88, 66), mortar=(176, 164, 150), n=1024, cols=14, rows=44, seed=3):
    """A brick wall in stretcher bond, 3.2 m to a picture with the usual counts."""
    y, x = np.mgrid[:n, :n] / n; row = (y * rows).astype(int); u = (x * cols + .5 * (row % 2)) % cols; v = (y * rows) % 1; r = np.random.default_rng(seed); i = row, u.astype(int)
    tone = r.normal(0, .10, (rows, cols))[i]; warm = r.normal(0, .05, (rows, cols))[i]; f = u % 1; e = np.minimum(np.minimum(f, 1 - f) * n / cols, np.minimum(v, 1 - v) * n / rows); k = np.clip(e - .9, 0, 1)[..., None]
    b = np.array(rgb) * (1 + tone + noise(n, (3, .06), (1, .05), seed=seed))[..., None] * (1 + warm[..., None] * [1, 0, -1]) * (.86 + .14 * np.clip(e / 4, 0, 1))[..., None]; m = np.array(mortar) * (.80 + noise(n, (2, .05), seed=seed + 1))[..., None]
    return Image.fromarray(np.clip((b * k + m * (1 - k)) * (1 + noise(n, (60, .03), seed=seed + 2))[..., None], 0, 255).astype(np.uint8))

class Shop(Thing):
    def __init__(self):
        super().__init__(); self.info = dict(blocks=[], floors=[]); self.quiet = []

    def lamp(self, name, colour, glow, strength=1.5, rough=.4, im=None):
        """Something that shines when the building's lights are on."""
        self.M(name, colour, rough, image=im) if im is not None else self.M(name, colour, rough); m = self.B.g.g["materials"][self.B.mats[name]]
        m.update(emissiveFactor=list(glow), extras=dict(night=strength)); self.quiet.append(name)
        if im is not None:
            m["emissiveTexture"] = dict(index=m["pbrMetallicRoughness"]["baseColorTexture"]["index"])

    def quad(self, mat, a, b, c, d, tex=1., node="Building", both=False):
        """A flat piece with four corners, anticlockwise seen from the front."""
        p = np.array([a, b, c, d], float); u = unit((p[1] - p[0])[None])[0]; n = unit(np.cross(p[1] - p[0], p[3] - p[0])[None])[0]; v = np.cross(n, u); q = np.stack([(p - p[0]) @ u, (p - p[0]) @ v], 1) / tex
        self.put(mat, turn_in(p, [(0, 1, 2), (0, 2, 3)], np.tile(n, (4, 1)), q), node=node)
        if both:
            self.put(mat, turn_in(p, [(0, 2, 1), (0, 3, 2)], np.tile(-n, (4, 1)), q), node=node)

    def ribbed(self, mat, o, a, b, w, h, profile, pitch, tex=1., step=1.2, both=False, smooth_=False, node="Building"):
        """A sheet from o along a (w) and b (h) whose section repeats every `pitch` along a. profile: (0..1 of the pitch, height) from 0 to 1."""
        o, a, b = (np.asarray(x, float) for x in (o, a, b)); n = unit(np.cross(a, b)[None])[0]; pr = np.array(profile, float); k = max(1, round(w / pitch)); pitch = w / k
        s = np.concatenate([(i + pr[:-1, 0]) * pitch for i in range(k)] + [[w]]); d = np.concatenate([pr[:-1, 1]] * k + [[pr[-1, 1]]]); y = np.linspace(0, h, max(2, int(np.ceil(h / step)) + 1)); m = len(y)
        fn = unit(np.stack([-np.diff(d), np.diff(s)], 1)); P, N, T, U = [], [], [], []; c = 0
        vn = unit(np.vstack([fn[:1], fn[:-1] + fn[1:], fn[-1:]]))
        for i in range(len(s) - 1):
            for j, e in ((i, 0), (i + 1, 1)):
                q = vn[j] if smooth_ else fn[i]; P.append(o + a * s[j] + n * d[j] + np.outer(y, b)); N.append(np.tile(a * q[0] + n * q[1], (m, 1))); U.append(np.stack([np.full(m, s[j]), y], 1) / tex)
            r = np.arange(m - 1); T += [np.stack([c + r, c + m + r, c + m + r + 1], 1), np.stack([c + r, c + m + r + 1, c + r + 1], 1)]; c += 2 * m
        P, N, T, U = np.vstack(P), np.vstack(N), np.vstack(T), np.vstack(U); self.put(mat, turn_in(P, T, N, U), node=node)
        if both:
            self.put(mat, turn_in(P, T[:, ::-1], -N, U), node=node)

    def solid(self, mat, shape, o, a, b, depth, side=None, tex=1., node="Building", grid=3., back=False):
        """A flat shape (letters, a cut-out sign) given a thickness towards a x b."""
        o, a, b = (np.asarray(x, float) for x in (o, a, b)); n = unit(np.cross(a, b)[None])[0]; self.sheet(mat, shape, o + n * depth, a, b, tex, grid, node)
        if back:
            self.sheet(side or mat, affinity.scale(shape, -1, 1, origin=(0, 0)), o, -a, b, tex, grid, node)
        P, N, T, U, k, run = [], [], [], [], 0, 0
        for g in getattr(shape, "geoms", [shape]):
            if g.geom_type != "Polygon":
                continue
            g = shapely.geometry.polygon.orient(g)
            for ring in (g.exterior, *g.interiors):
                q = np.array(ring.coords); e = np.diff(q, axis=0); l = np.linalg.norm(e, axis=1); keep = l > 1e-7
                for p0, p1, d in zip(q[:-1][keep], q[1:][keep], (e[keep] / l[keep][:, None])):
                    w0, w1 = o + a * p0[0] + b * p0[1], o + a * p1[0] + b * p1[1]; P += [w0, w1, w1 + n * depth, w0 + n * depth]; N += [a * d[1] - b * d[0]] * 4; T += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; k += 4; e_ = run + float(np.hypot(*(p1 - p0))); U += [(run, 0), (e_, 0), (e_, depth), (run, depth)]; run = e_
        self.put(side or mat, turn_in(P, T, N, np.array(U) / tex), node=node)

    def print_(self, name, im, o, a, w, h, b=UP, rough=.55, glow=0, node="Building"):
        """A picture on a flat piece, bottom left corner at o; glow: how much it shines with the lights on."""
        o, a, b = (np.asarray(x, float) for x in (o, a, b)); n = unit(np.cross(a, b)[None])[0]
        if name not in self.B.mats:
            self.lamp(name, (1, 1, 1), (1, 1, 1), glow, rough, im) if glow else self.M(name, image=im, rough=rough)
        self.put(name, turn_in([o, o + a * w, o + a * w + b * h, o + b * h], [(0, 1, 2), (0, 2, 3)], np.tile(n, (4, 1)), [(.002, .002), (.998, .002), (.998, .998), (.002, .998)]), node=node)

    def gate(self, node, o, a, w, h, mat="Gate", metal="Metal", hinge=0, scale=.3, pleat=.115, deep=.045, lattice=True):
        """One half of a folding gate, drawn shut: pleats of sheet steel that fold up towards the wall. hinge 0: held at o, 1: at the far end."""
        o, a = np.asarray(o, float), np.asarray(a, float); n = np.cross(a, UP); at = o + a * w * hinge; self.pivot(node, at, openScale=scale); k = max(2, round(w / pleat))
        zig = [(0, -deep / 2), (.42, deep / 2), (.5, deep / 2), (.92, -deep / 2), (1, -deep / 2)]; self.ribbed(mat, o, a, UP, w, h, zig, w / k, both=True, node=node)
        if lattice:                                                 # the scissors that keep the pleats together
            for y in (h * .80, h * .16):
                for i in range(k // 2):
                    x0, x1 = w * 2 * i / k, w * 2 * (i + 1) / k; s = min(.17, x1 - x0)
                    for q0, q1 in ((-s, s), (s, -s)):
                        self.rod(metal, o + a * x0 + UP * np.array(y + q0) + n * (deep / 2 + .012), o + a * x1 + UP * np.array(y + q1) + n * (deep / 2 + .012), .006, 4, node)
        e = w - .03 if hinge == 0 else .03; self.bar(mat, o, a, e - .03, e + .03, 0, h, -deep, deep, node=node); c = e + (-.0 if hinge else .0)
        for z in (1, -1):
            for y in (h * .40, h * .40 + .22):
                self.rod(metal, o + a * c + np.array([0, y, 0]) + n * z * deep, o + a * c + np.array([0, y, 0]) + n * z * (deep + .05), .008, 6, node)
            self.rod(metal, o + a * c + np.array([0, h * .40, 0]) + n * z * (deep + .05), o + a * c + np.array([0, h * .40 + .22, 0]) + n * z * (deep + .05), .010, 6, node)

    def door(self, o, a, x0, y0, x1, y1, mat="Door", frame="Frame", node=None, angle=0, hinge=0, deep=.10, panels=3, metal="Metal", glass=False):
        """A panelled door in an opening of a wall; with a node it can open."""
        o, a = np.asarray(o, float), np.asarray(a, float); n = np.cross(a, UP); b = lambda m, *q: self.bar(m, o, a, *q, node=node or "Building"); t = .06
        for q in ((x0, x0 + t, y0, y1), (x1 - t, x1, y0, y1), (x0, x1, y1 - t, y1)):
            self.bar(frame, o, a, *q, -deep - .02, .015)
        if node:
            self.pivot(node, o + a * (x1 - t if hinge else x0 + t) - n * (deep - .02) + UP * np.array(y0), openAngle=angle)
        c, d = x0 + t + .004, x1 - t - .004; top = y1 - t - .004; b(mat, c, d, y0 + .01, top, -deep, -deep + .04); m = .10; h = (top - y0 - m) / panels
        for i in range(panels):
            q = (c + m, d - m, y0 + m + h * i, y0 + h * (i + 1))
            for z0, z1 in ((-deep + .04, -deep + .052), (-deep - .012, -deep)):
                for e in ((q[0], q[1], q[2], q[2] + .02), (q[0], q[1], q[3] - .02, q[3]), (q[0], q[0] + .02, q[2], q[3]), (q[1] - .02, q[1], q[2], q[3])):
                    b(frame, *e, z0, z1)
                if glass:
                    b("Glass", q[0] + .02, q[1] - .02, q[2] + .02, q[3] - .02, z0, (z0 + z1) / 2)
        k = c + .06 if hinge else d - .06
        for z in (-deep + .04, -deep - .045):
            b(metal, k - .015, k + .015, y0 + .92, y0 + 1.10, z, z + .008 if z > -deep else z + .045); b(metal, k - .06 if not hinge else k, k + .06 if hinge else k, y0 + 1.0, y0 + 1.02, z + .02, z + .04)

    def pail(self, x, y, z, mat="White"):
        self.lathe(mat, (x, y, z), [(0, 0), (0, .105), (.26, .14), (.26, .148), (.285, .148), (.285, .132), (.02, .098), (.02, 0)], 24)
        t = np.linspace(0, np.pi, 13); self.bent("Metal", np.stack([x + .145 * np.cos(t), y + .27 + .13 * np.sin(t), z + .06 * np.sin(t)], 1), .004, 5)

    def block(self, x0, x1, z0, z1, top, *bottom):
        self.info["blocks"].append([round(float(v), 3) for v in (min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1), top, *bottom)])

    def floor(self, x0, x1, z0, z1, h, *ramp):
        self.info["floors"].append([round(float(v), 3) if not isinstance(v, str) else v for v in (x0, x1, z0, z1, h, *ramp)])

    def shell(self, outer, inner, o, a, w, holes, y0, y1, deep=.14, tex=3.2):
        """A wall one can see from both sides, round openings (x0, x1, y0, y1)."""
        o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); cut = unary_union([rect(q[0], q[2], q[1], q[3]) for q in holes]) if holes else Polygon(); s = rect(0, y0, w, y1).difference(cut); self.sheet(outer, s, o, a, UP, tex, .6); self.sheet(inner, affinity.translate(affinity.scale(s.intersection(rect(.02, y0, w - .02, y1)), -1, 1, origin=(0, 0)), w, 0), o + a * w - n * deep, -a, UP, tex, .6)
        for a0, a1, h0, h1 in holes:
            p = lambda u, y, d: o + a * u + UP * np.array(y) - n * d
            self.quad(outer, p(a0, h0, 0), p(a0, h0, deep), p(a0, h1, deep), p(a0, h1, 0), tex); self.quad(outer, p(a1, h0, deep), p(a1, h0, 0), p(a1, h1, 0), p(a1, h1, deep), tex); self.quad(outer, p(a0, h1, 0), p(a0, h1, deep), p(a1, h1, deep), p(a1, h1, 0), tex)
            if h0 > y0 + .01 and abs(h0 - getattr(self, "fl", -9)) > .004:    # no sill in a doorway
                self.quad(outer, p(a0, h0, deep), p(a0, h0, 0), p(a1, h0, 0), p(a1, h0, deep), tex)

    def panes(self, o, a, x0, x1, y0, y1, cols, transom=.0, t=.05, sill=True, mat="Frame", glass="Glass"):
        """A metal window with glass, `transom` below its top."""
        b = lambda *q, d=(-.10, -.04): self.bar(mat, o, a, *q, *d); o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP)
        for q in ((x0, x0 + t, y0, y1), (x1 - t, x1, y0, y1), (x0 + t, x1 - t, y0, y0 + t), (x0 + t, x1 - t, y1 - t, y1)):
            b(*q)
        for i in range(1, cols):
            x = x0 + (x1 - x0) * i / cols; b(x - .02, x + .02, y0 + t, y1 - t)
        if transom:
            b(x0 + t, x1 - t, y1 - transom - .02, y1 - transom + .02)
        self.quad(glass, *(o_ + a_ * u + UP * np.array(y) - n * .07 for u, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))))
        if sill:
            self.bar(mat, o, a, x0 - .05, x1 + .05, y0 - .05, y0, -.10, .05)

    def leaves(self, x0, x1, y0, h, z=-.06, mat="Frame", grip="Top", glass="Glass", reach=1.45, t=.07, kick=.20):
        """Two glass doors facing the street that swing inwards; x0..x1: the opening, h: their height."""
        m = (x0 + x1) / 2; top = y0 + h
        for node, a0, a1, hinge, ang in (("DoorL", x0, m - .005, x0, reach), ("DoorR", m + .005, x1, x1, -reach)):
            self.pivot(node, (hinge, y0, z), openAngle=ang)
            for q in ((a0, a0 + t, y0 + .02, top), (a1 - t, a1, y0 + .02, top), (a0 + t, a1 - t, y0 + .02, y0 + kick), (a0 + t, a1 - t, top - t, top)):
                self.bar(mat, (0, 0, z), R, *q, -.025, .025, node=node)
            self.quad(glass, (a0 + t, y0 + kick, z), (a1 - t, y0 + kick, z), (a1 - t, top - t, z), (a0 + t, top - t, z), node=node); hx = a1 - t / 2 if node == "DoorL" else a0 + t / 2
            for s in (1, -1):
                self.bent(grip, [(hx, y0 + .75, z + s * .025), (hx, y0 + .80, z + s * .07), (hx, y0 + 1.05, z + s * .07), (hx, y0 + 1.30, z + s * .07), (hx, y0 + 1.35, z + s * .025)], .014, 8, node, step=.08)
        self.info["shut"] = [[x0, x1, z - .06, z + .06, top]]

    def kerb(self, path, mats=("Red", "White"), w=.16, h=.15, l=.5, y=0., both=True):
        """A painted kerb along a path of (x, z) points; the pavement lies to its left."""
        p = np.array(path, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(1, round(s[-1] / l)); cut = np.linspace(0, s[-1], n + 1); f = lambda v: np.stack([np.interp(v, s, p[:, 0]), np.interp(v, s, p[:, 1])], -1)
        for i in range(n):
            q = np.r_[cut[i], s[(s > cut[i] + 1e-6) & (s < cut[i + 1] - 1e-6)], cut[i + 1]]; c = f(q); d = f(np.minimum(q + .02, s[-1])) - f(np.maximum(q - .02, 0)); d /= np.linalg.norm(d, axis=1)[:, None]; left = np.stack([d[:, 1], -d[:, 0]], 1); a, b = c - left * .008, c + left * w; m = mats[i % len(mats)]; v = lambda e, hh: np.stack([e[:, 0], np.full(len(e), y + hh), e[:, 1]], 1)
            top = [v(a + left * .02, h), v(b, h)]
            for g in ((v(a, 0), v(a, h - .02)), (v(a, h - .02), top[0]), top) + (((v(b, h), v(b, 0)),) if both else ()):
                for j in range(len(q) - 1):
                    self.quad(m, g[0][j], g[0][j + 1], g[1][j + 1], g[1][j], 1.)

    def finish(self, path, name, size, stand, kind="building", plain=(), reach=1.1, **more):
        """Write the file. size: width, height, depth; stand: where somebody comes to look at it."""
        House.save(self, path, dict(name=name, kind=kind, size=[round(float(v), 2) for v in size], stand=[round(float(v), 2) for v in stand], **self.info, **more), reach, (*self.quiet, *plain))
