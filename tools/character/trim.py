"""Uniform details laid over the finished clothes: pockets, flaps, epaulettes, badges, watch, boots."""
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter
from trimesh.ray.ray_pyembree import RayMeshIntersector

S = 256                                                     # atlas cell in pixels
CELLS = {n: (i % 4, i // 4) for i, n in enumerate((
    "pocket", "flap", "epaulette", "strap", "cargo", "cargo_flap", "back_flap", "loop",
    "tag", "leather", "badge", "dial"))}


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


class Trim:
    """Collects panels that share one texture, so the whole trim is a single mesh."""

    def __init__(self, verts, faces, normals, weights):
        tri = np.array([(f[0][0], f[0][i], f[0][i + 1]) for f in faces for i in range(1, len(f[0]) - 1)])
        self.tri, self.pos, self.nrm, self.w = tri, verts, normals, weights
        self.caster = RayMeshIntersector(trimesh.Trimesh(verts, tri, process=False))
        self.clear()

    def clear(self):
        self.v, self.n, self.uv, self.f, self.sw = [], [], [], [], []

    def cell(self, name, a, b):
        if name not in CELLS:                               # a texture of its own
            return np.stack([a * .5 + .5, b * .5 + .5], 1)
        c, r = CELLS[name]
        m = 3 / S
        return np.stack([(c + m + (a * .5 + .5) * (1 - 2 * m)) / 4, 1 - (r + 1 - m - (b * .5 + .5) * (1 - 2 * m)) / 4], 1)

    def land(self, p, out):
        """Drop points along -out on to the cloth. Returns positions, normals and bone weights."""
        o = p + out * .9
        hit, ray, t = self.caster.intersects_location(o, np.tile(-out, (len(p), 1)), multiple_hits=False)
        pos, n, w = np.full(p.shape, np.nan), np.tile(out, (len(p), 1)), np.zeros((len(p), self.w.shape[1]))
        ok = np.linalg.norm(hit - p[ray], axis=1) < 1.2
        hit, ray, t = hit[ok], ray[ok], t[ok]
        b = trimesh.triangles.points_to_barycentric(self.pos[self.tri[t]], hit).clip(0, 1)
        pos[ray] = hit
        n[ray] = np.einsum("ij,ijk->ik", b, self.nrm[self.tri[t]])
        w[ray] = np.einsum("ij,ijk->ik", b, self.w[self.tri[t]])
        miss = np.isnan(pos[:, 0])
        if miss.all():
            raise ValueError("panel misses the cloth")
        for i in np.where(miss)[0]:                         # past the edge: carry on from the nearest hit
            k = np.where(~miss)[0][np.linalg.norm(p[~miss] - p[i], axis=1).argmin()]
            pos[i], w[i] = pos[k] + (p[i] - p[k]), w[k]
        n *= np.sign(n @ out)[:, None] + (n @ out == 0)[:, None]
        n = n / np.linalg.norm(n, axis=1, keepdims=True) + out * .6
        return pos, n / np.linalg.norm(n, axis=1, keepdims=True), w

    def panel(self, name, at, out, up, w, h, thick=.03, lift=.0, shape=None, grid=(13, 13), round_=.0, calm=0, puff=0):
        """A sheet of cloth w x h centred over `at`, seen from `out`, following what lies under it."""
        out = unit(out); up = unit(up - out * (up @ out)); right = np.cross(up, out)
        nx, ny = grid
        a, b = (g.ravel() for g in np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny)))
        x, y = shape(a, b) if shape else (a, b)
        p = at + np.outer(x * w / 2, right) + np.outer(y * h / 2, up)
        pos, n, sw = self.land(p, out)
        if calm:                                            # stiffer than the cloth below: smooth its folds away
            d = ((pos - p) @ out).reshape(ny, nx)
            move = gaussian_filter(d, calm, mode="nearest") - d
            pos += np.outer((move - (.9 * move.min() if calm > 2 else 0)).ravel(), out)      # a stiff piece lets no cloth show through
            n = gaussian_filter(n.reshape(ny, nx, 3), (calm, calm, 0), mode="nearest").reshape(-1, 3)
        bulge = puff * np.clip(1 - a ** 4, 0, 1) * np.clip(1 - b ** 4, 0, 1)
        top = pos + n * (thick + lift + bulge)[:, None]
        rim = np.array([i for i in range(nx)] + [i * nx + nx - 1 for i in range(1, ny)]
                       + [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)] + [i * nx for i in range(ny - 2, 0, -1)])
        side = unit_rows((pos[rim] - pos.mean(0)) - n[rim] * np.einsum("ij,ij->i", pos[rim] - pos.mean(0), n[rim])[:, None])
        k = sum(map(len, self.v))
        m = len(rim)
        edge = top[rim] + side * .012 - n[rim] * .010
        low = pos[rim] + side * .016 + n[rim] * (lift - .03 - .08 * bool(calm))
        uv = self.cell(name, a, b)
        self.v += [top, edge, low]
        self.n += [n, unit_rows(n[rim] + side), side]
        self.uv += [uv, uv[rim], uv[rim]]
        self.sw += [sw, sw[rim], sw[rim]]
        q = lambda i, j: k + j * nx + i
        self.f += [[q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)] for j in range(ny - 1) for i in range(nx - 1)]
        e, l = k + nx * ny, k + nx * ny + m
        for s in range(m):
            t = (s + 1) % m
            self.f += [[k + rim[t], k + rim[s], e + s, e + t], [e + t, e + s, l + s, l + t]]

    def add(self, v, n, uv, f, w):
        k = sum(map(len, self.v))
        self.v.append(v); self.n.append(n); self.uv.append(uv); self.sw.append(w)
        self.f += [[i + k for i in q] for q in f]

    def mesh(self):
        return (np.concatenate(self.v), np.concatenate(self.uv), [(q, q) for q in self.f], np.concatenate(self.sw), np.concatenate(self.n))


def unit_rows(v):
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


# outlines, as maps from the square [-1, 1]^2
def pointed(depth):
    """Flap whose lower edge comes to a blunt point in the middle."""
    return lambda a, b: (a, b - depth * np.clip(1 - np.abs(a) * 1.05, 0, 1) * (1 - b) / 2)


def disc(a, b):
    return a * np.sqrt(1 - b * b / 2), b * np.sqrt(1 - a * a / 2)


def rounded(r=.18):
    def f(a, b):
        x, y = a.copy(), b.copy()
        k = np.clip((np.abs(b) - (1 - r)) / r, 0, 1)
        return x * (1 - r * (1 - np.sqrt(1 - k ** 2 * .75))), y
    return f


def tongue(a, b):
    """Strap with a pointed inner end (b = 1)."""
    return a, b - .16 * np.abs(a) * (b > .6) * (b - .6) / .4


GREEN, GOLD = (38, 92, 58), (196, 152, 62)
K = 4                                                       # drawn this much larger, then scaled down


def bold(s):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(s * K))


def emblem(d, cx, cy, r, ink, sun, leaf):
    """Our own mark: a sun over two hills with a leaf in front."""
    q = lambda x, y: ((cx + x * r) * S * K, (cy + y * r) * S * K)
    d.pieslice([*q(-.62, -.80), *q(.62, .44)], 180, 360, fill=sun)
    d.polygon([q(-1, .25), q(-.45, -.35), q(-.1, .02), q(.35, -.52), q(1, .25)], fill=ink)
    d.polygon([q(-.85, .32), q(.85, .32), q(.62, .5), q(-.62, .5)], fill=ink)
    d.ellipse([*q(-.17, -.1), *q(.17, .44)], fill=leaf); d.line([q(0, -.05), q(0, .5)], fill=ink, width=2 * K)


def print_cell(tag, crest):
    """The mark and two words in green ink, see-through around it."""
    n = S * K
    im = Image.new("RGBA", (n, n), (*GREEN, 0))
    d = ImageDraw.Draw(im)
    emblem(d, .5, .36, .42, (*GREEN, 255), (*GOLD, 255), (205, 206, 176, 255))
    for w, y in zip(crest, (.70, .88)):
        d.text((.5 * n, y * n), w, font=bold(48), fill=(*GREEN, 255), anchor="mm")
    return im.resize((2 * S, 2 * S), Image.LANCZOS)


def atlas(shirt, pants, leather, tag):
    """Draw every trim piece."""
    n = S * K
    rng = np.random.default_rng(6)
    im = Image.new("RGB", (S * 4, S * 4))
    sh, pa = (tuple(int(c * k) for c in q) for q, k in ((shirt, 243), (pants, 255)))
    le = tuple(int(v * 225) for v in leather)
    dark = lambda c, f: tuple(int(v * f) for v in c)
    green, gold, font = GREEN, GOLD, bold

    def cloth(c):
        g = rng.normal(size=(n // 4, n // 4)).astype(np.float32)
        fold = gaussian_filter(g, (22, 6)); fold /= fold.std()
        a = np.array(c, np.float32) * (1 + .018 * fold)[..., None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)

    def sew(d, pts, c, f=.70, w=1.6):                         # stitch line: soft groove with thread
        d.line([(x * n, y * n) for x, y in pts], fill=dark(c, f), width=int(w * K))

    def button(d, x, y, r, c, tall=1):                         # `tall` undoes the stretch of the panel it lands on
        def dot(cx, cy, q, **k):
            d.ellipse([(x + cx - q) * n, (y + (cy - q) * tall) * n, (x + cx + q) * n, (y + (cy + q) * tall) * n], **k)
        dot(0, 0, r, fill=dark(c, .62), outline=dark(c, .38), width=2 * K)
        dot(0, 0, r * .62, fill=dark(c, .72))
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            dot(dx * r * .22, dy * r * .22, r * .11, fill=dark(c, .3))

    def frame(d, c, m, top=True):
        e = [(m, 0 if not top else m), (m, 1 - m), (1 - m, 1 - m), (1 - m, 0 if not top else m)]
        sew(d, e + ([e[0]] if top else []), c)

    def pocket(d, c):
        frame(d, c, .055, False); frame(d, c, .10, False)
        for x in (.36, .64):                                 # box pleat
            d.rectangle([(x - .012) * n, 0, (x + .012) * n, .93 * n], fill=dark(c, .74))
        d.rectangle([.376 * n, 0, .624 * n, .93 * n], fill=dark(c, .965))

    def flap(d, c, depth=.2):
        pts = lambda m: [(m, 0), (m, 1 - m * 1.0), (1 - m, 1 - m * 1.0), (1 - m, 0)]
        sew(d, pts(.06), c); sew(d, [(0, .07), (1, .07)], c, .8)

    def draw(name, base, paint):
        c = cloth(base) if base else Image.new("RGB", (n, n), (0, 0, 0))
        paint(ImageDraw.Draw(c))
        x, y = CELLS[name]
        im.paste(c.resize((S, S), Image.LANCZOS), (x * S, y * S))

    draw("pocket", sh, lambda d: pocket(d, sh))
    draw("flap", sh, lambda d: (flap(d, sh), button(d, .5, .66, .055, sh, 2.6)))
    draw("epaulette", sh, lambda d: (frame(d, sh, .10), button(d, .5, .17, .15, sh, .45)))
    draw("strap", None, lambda d: (d.rectangle([0, 0, n, n], fill=(24, 24, 25)), [d.rectangle([0, y * n, n, (y + .012) * n], fill=(8, 8, 8)) for y in np.arange(.05, 1, .11)]))
    draw("cargo", pa, lambda d: pocket(d, pa))
    draw("cargo_flap", pa, lambda d: (flap(d, pa), button(d, .5, .60, .045, pa, 2.7)))
    draw("back_flap", pa, lambda d: (flap(d, pa), button(d, .5, .68, .05, pa, 2.3)))
    draw("loop", pa, lambda d: (sew(d, [(.2, 0), (.2, 1)], pa), sew(d, [(.8, 0), (.8, 1)], pa)))

    def tagged(d):
        d.rectangle([0, 0, n, n], fill=(232, 232, 224)); d.rectangle([.012 * n, .05 * n, .988 * n, .95 * n], outline=(40, 40, 38), width=3 * K)
    draw("tag", None, tagged)
    t = Image.new("L", (n, n)); f = font(150)                 # lettering, squashed to fill the wide tag
    b = f.getbbox(tag); word = Image.new("L", (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(word).text((-b[0], -b[1]), tag, font=f, fill=255)
    word = word.resize((int(.74 * S), int(.52 * S)), Image.LANCZOS)
    x, y = CELLS["tag"]; im.paste((30, 30, 30), (x * S + int(.13 * S), y * S + int(.24 * S)), word)

    def round_badge(d):
        d.rectangle([0, 0, n, n], fill=gold)
        d.ellipse([.05 * n, .05 * n, .95 * n, .95 * n], fill=green); d.ellipse([.2 * n, .2 * n, .8 * n, .8 * n], fill=(222, 222, 200), outline=gold, width=4 * K)
        for a in np.linspace(0, 2 * np.pi, 16, endpoint=False):
            x, y, r = .5 + .375 * np.cos(a), .5 + .375 * np.sin(a), .024
            d.ellipse([(x - r) * n, (y - r) * n, (x + r) * n, (y + r) * n], fill=gold)
        emblem(d, .5, .52, .25, green, gold, (222, 222, 200))
    draw("badge", None, round_badge)

    def dial(d):
        d.rectangle([0, 0, n, n], fill=(22, 22, 23)); d.ellipse([.1 * n, .1 * n, .9 * n, .9 * n], fill=(62, 64, 66)); d.ellipse([.17 * n, .17 * n, .83 * n, .83 * n], fill=(16, 18, 18))
        for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
            d.line([((.5 + r * np.cos(a)) * n, (.5 + r * np.sin(a)) * n) for r in (.27, .31)], fill=(190, 190, 185), width=3 * K)
        d.rectangle([.28 * n, .40 * n, .72 * n, .62 * n], fill=(150, 162, 146)); d.text((.5 * n, .51 * n), "07:30", font=font(34), fill=(20, 24, 20), anchor="mm")
    draw("dial", None, dial)
    def hide(d):
        for y in (.12, .20, .62):
            sew(d, [(0, y), (1, y)], le, .6)
    draw("leather", le, hide)
    return im


def uniform(t, bones, belt):
    """Place every piece of the ranger uniform. `bones` maps names to rest positions."""
    X, Y, Z = np.eye(3)
    for s in (1, -1):                                       # s = 1 is his left
        at = np.array([s * 1.02, 3.42, 1.0])
        out = unit([s * .28, .05, 1])
        t.panel("pocket", at, out, Y, 1.08, 1.0, .03, shape=rounded(.12), calm=1.5, puff=.05)
        t.panel("flap", at + [0, .50, 0], out, Y, 1.14, .40, .045, lift=.045, shape=pointed(.45), calm=1.5)
        arm, elbow = (bones[("Left" if s > 0 else "Right") + n] for n in ("Arm", "ForeArm"))
        ax = unit(elbow - arm)
        side = unit(Y - ax * (Y @ ax))
        length = np.linalg.norm(elbow - arm)
        # epaulette: from the shoulder seam towards the collar
        inner = np.array([s * .78, arm[1] + .9, arm[2]]); outer = arm + side * .6 - ax * .42
        t.panel("epaulette", (inner + outer) / 2, unit(np.cross(np.cross(inner - outer, Y), inner - outer)) * 1.0, inner - outer, .44, np.linalg.norm(inner - outer), .035, lift=.02, shape=tongue, grid=(7, 15), calm=.8)
        if s < 0:
            t.panel("badge", arm + ax * length * .40 + side * .6 + Z * .06, side + Z * .12, -ax, .70, .70, .012, lift=.012, shape=disc)
        hip, knee = (bones[("Left" if s > 0 else "Right") + n] for n in ("UpLeg", "Leg"))
        leg = unit(knee - hip); L = np.linalg.norm(knee - hip)
        out = unit(X * s - leg * (X[0] * s * leg[0]) + Z * .15)
        mid = hip + leg * L * .70 + out * .9
        t.panel("cargo", mid, out, -leg, 1.35, 1.5, .06, shape=rounded(.08), calm=2, puff=.10)
        t.panel("cargo_flap", mid - leg * .74, out, -leg, 1.42, .50, .06, lift=.10, shape=pointed(.25), calm=2)
        t.panel("back_flap", np.array([s * .82, belt - .85, -1.2]), unit([s * .25, 0, -1]), Y, 1.0, .40, .035, shape=pointed(.35), calm=1.5)
    t.panel("tag", np.array([1.02, 4.30, 1.0]), unit([.28, .2, 1]), Y, 1.08, .25, .02, calm=4)


def prints(t, bones):
    """The mark printed on his right chest and left sleeve."""
    arm, elbow = bones["LeftArm"], bones["LeftForeArm"]
    ax = unit(elbow - arm)
    side = unit([0, 1, 0] - ax * ax[1])
    t.panel("print", arm + ax * np.linalg.norm(elbow - arm) * .40 + side * .6 + [0, 0, .06], side + [0, 0, .12], -ax, .74, .78, .008)
    t.panel("print", np.array([-.98, 4.54, 1.0]), unit([-.28, .3, 1]), [0, 1, 0], .74, .74, .008)


def shafts(t, v, ground, w, ring):
    """Padded boot shafts that close the gap between shoe and sock, laced at the front."""
    h = v[:, 1] - ground
    for s in (1, -1):
        m = (np.sign(v[:, 0]) == s) & (h > .75) & (h < 1.7)
        c = np.array([*v[m & (h > 1.2)].mean(0)]); c[1] = ground + 1.05
        prof = [(-.30, -.06), (-.24, .02), (-.08, .045), (.04, .04), (.12, .01), (.22, -.04), (.40, -.08)]
        p, uv, f = ring(c, np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), v[m], .30, prof, 32, max_ratio=1.3)
        n = p - c; n[:, 1] = 0; n = unit_rows(n)
        near = np.where(m)[0][((p[:, None] - v[m][None]) ** 2).sum(-1).argmin(1)]
        t.add(p, n, t.cell("leather", np.clip(uv[:, 0] / 2 - 1, -1, 1), uv[:, 1] * 2 - 1), f, w[near])
        front = p.reshape(len(prof), 32, 3)
        for i, y in enumerate((-.18, -.07, .04)):      # laces: short bars across the front
            q = np.array([[np.interp(y, [a for a, _ in prof[:5]], front[:5, k, j]) for j in range(3)] for k in (-3, -2, -1, 0, 1, 2, 3)])
            out = unit_rows((q - c) * [1, 0, 1])
            tube, tn = [], []
            for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
                d = out * np.cos(a) + np.array([0, 1, 0]) * np.sin(a)
                tube.append(q + out * (.012 + .05 * np.cos(np.linspace(-1.4, 1.4, 7)))[:, None] + d * .018); tn.append(d)
            k = 7
            t.add(np.concatenate(tube), np.concatenate(tn), t.cell("strap", np.zeros(42), np.zeros(42)),
                  [[a * k + j, a * k + j + 1, (a + 1) % 6 * k + j + 1, (a + 1) % 6 * k + j] for a in range(6) for j in range(6)], np.tile(w[near[32 * 3]], (42, 1)))


def loops(t, hoop, hips):
    """Belt loops, wrapped over the belt."""
    c = hoop.mean(0)
    for a in (.42, -.42, 1.35, -1.35, 2.5, -2.5):
        ang = np.arctan2(hoop[:, 0] - c[0], hoop[:, 2] - c[2])
        p = hoop[np.abs(np.angle(np.exp(1j * (ang - a)))).argmin()]
        out = unit([p[0] - c[0], 0, p[2] - c[2]]); right = np.cross([0, 1, 0], out)
        v, n, uv = [], [], []
        for y, o in ((-.24, -.03), (-.235, .035), (-.12, .05), (0, .052), (.12, .05), (.215, .035), (.22, -.03)):
            for i, u in enumerate((-1, -.8, .8, 1)):
                v.append(p + right * u * .055 + [0, y, 0] + out * (o - (.02 if abs(u) == 1 else 0)))
                n.append(unit(out + right * u * .5 + [0, y, 0])); uv.append((u, y / .24))
        uv = np.array(uv)
        t.add(np.array(v), np.array(n), t.cell("loop", uv[:, 0], uv[:, 1]),
              [[r * 4 + i, r * 4 + i + 1, r * 4 + i + 5, r * 4 + i + 4] for r in range(6) for i in range(3)], np.tile(hips, (len(v), 1)))


def watch(t, wrist, ax, out, pts, w, ring):
    """Rubber strap and a round digital face on the back of the wrist."""
    v, uv, f = ring(wrist, ax, out, pts, .12, [(-.14, -.03), (-.135, .035), (0, .045), (.135, .035), (.14, -.03)], 32)
    n = v - wrist; n -= np.outer(n @ ax, ax); n = unit_rows(n)
    t.add(v, n, t.cell("strap", np.clip(uv[:, 1] * 2 - 1, -1, 1), (uv[:, 0] / 2 % 1) * 2 - 1), f, np.tile(w, (len(v), 1)))
    d = (v[32 * 2:32 * 3] - wrist) @ out
    c = wrist + out * (d.max() - .035)
    right = np.cross(out, ax)
    seg = 28
    q = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    rad = np.outer(np.cos(q), right) + np.outer(np.sin(q), ax)
    prof = [(.235, 0, 1.0), (.245, .05, 1.0), (.235, .10, .94), (.205, .115, .80), (.19, .10, .74), (0.001, .10, 0)]
    v = np.concatenate([c + rad * r + out * z for r, z, _ in prof])
    tilt = [1, 1, .6, .2, .0, 0]
    n = np.concatenate([unit_rows(rad * k + out * (1 - k * .8)) for k in tilt])
    uv = np.concatenate([t.cell("dial", np.cos(q) * u, np.sin(q) * u) for *_, u in prof])
    f = [[i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s] for i in range(len(prof) - 1) for s in range(seg)]
    t.add(v, n, uv, f, np.tile(w, (len(v), 1)))


def boots(v, ground, faces, sole=.30):
    """Turn the lace-up shoe and its sock into a work boot: chunky sole, padded shaft."""
    out = v.copy()
    h = v[:, 1] - ground
    out[:, 1] = ground + np.where(h > sole, sole + (h - sole) * 1.18, h)
    for s in (1, -1):
        m = np.sign(v[:, 0]) == s
        shaft = m & (h > 1.0)
        c = v[shaft][:, [0, 2]].mean(0)
        d = v[:, [0, 2]] - c
        k = np.clip((h - .75) / .35, 0, 1) * m
        out[:, [0, 2]] += d * (.16 * k)[:, None]
        foot = m & (h < .8)
        c = v[foot][:, [0, 2]].mean(0)
        d = v[:, [0, 2]] - c
        k = np.clip(1 - (h - sole) / .10, 0, 1) * m
        out[:, [0, 2]] += d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), .1) * (.10 * k)[:, None]
        k = np.clip(1 - h / 1.1, 0, 1) * m                   # rounder, roomier toe
        out[:, 0] += d[:, 0] * .10 * k
    return out


def boot_paint(l, P, N, ground, colour, sole=.34):
    """Oiled leather with seams, over a dark lugged sole."""
    h = P[..., 1] - ground
    grain = gaussian_filter(np.random.default_rng(4).normal(size=h.shape).astype(np.float32), 1.6)
    c = (.86 + .5 * (l - gaussian_filter(l, 8)) + .10 * grain / grain.std() * .5 + .10 * np.clip(N[..., 1], 0, 1))[..., None] * np.array(colour)
    s = np.clip((sole - h) / .02, 0, 1)[..., None]
    lug = .75 + .25 * (np.sin(P[..., 2] * 26) * np.clip((.20 - h) / .03, 0, 1))[..., None]
    c = c * (1 - s) + np.array([.115, .10, .088]) * lug * s
    c *= 1 - .6 * np.clip(1 - np.abs(h - sole) / .02, 0, 1)[..., None]
    return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
