"""Vegetables, crates and baskets for the market stalls. Every piece is a small mesh of its own, placed with a jitter so that no heap looks copied."""
from bagian import *

RNG = np.random.default_rng(21)


def turn(yaw=0, pitch=0, roll=0):
    """Roll around z, then pitch around x, then yaw around y."""
    c, s = np.cos([yaw, pitch, roll]), np.sin([yaw, pitch, roll])
    return np.array([[c[0], 0, s[0]], [0, 1, 0], [-s[0], 0, c[0]]]) @ np.array([[1, 0, 0], [0, c[1], -s[1]], [0, s[1], c[1]]]) @ np.array([[c[2], -s[2], 0], [s[2], c[2], 0], [0, 0, 1]])


def skin(g, closed=True, both=False):
    """Points, triangles, normals and picture place of a grid of points (along x around)."""
    m, k = g.shape[:2]; e = np.concatenate([g[:, -2:-1], g, g[:, 1:2]], 1) if closed else g; du = np.gradient(e, axis=1); du = du[:, 1:-1] if closed else du; dv = np.gradient(g, axis=0)
    n = np.cross(du, dv); l = np.linalg.norm(n, axis=2, keepdims=True); n = np.where(l > 1e-12, n / np.maximum(l, 1e-12), 0)
    for i, j in ((0, 1), (-1, -2)):
        if np.ptp(g[i], axis=0).max() < 1e-6:
            n[i] = unit(n[j].mean(0)[None])[0]
    i, j = (v.ravel() for v in np.meshgrid(np.arange(m - 1), np.arange(k - 1), indexing="ij")); c = i * k + j; t = np.vstack([np.stack([c, c + 1, c + k + 1], 1), np.stack([c, c + k + 1, c + k], 1)])
    p = g.reshape(-1, 3); uv = np.stack(np.meshgrid(np.linspace(0, 1, k), np.linspace(0, 1, m)), 2).reshape(-1, 2); n = n.reshape(-1, 3)
    return (np.vstack([p, p]), np.vstack([t, t[:, ::-1] + len(p)]), np.vstack([n, -n]), np.vstack([uv, uv])) if both else (p, t, n, uv)


def body(l, profile, seg=9, bend=0, squash=1, bump=0, seed=0):
    """A fruit along z, its middle at 0: profile is (0..1 along, radius)."""
    q = np.array(profile, float); a = np.linspace(0, 2 * np.pi, seg + 1); r = np.random.default_rng(seed); z = (q[:, 0] - .5) * l; off = bend * (4 * (q[:, 0] - .5) ** 2 - 1)
    rad = q[:, 1:2] * (1 + bump * np.concatenate([w := r.normal(0, 1, (len(q), seg)), w[:, :1]], 1)); return skin(np.stack([rad * np.cos(a), rad * np.sin(a) * squash + off[:, None], np.repeat(z[:, None], seg + 1, 1)], 2))


def ball(r, flat=.9, n=6, seg=10, bump=0, seed=0):
    t = np.linspace(0, np.pi, n + 1); return body(2 * r * flat, np.stack([.5 - .5 * np.cos(t), r * np.sin(t)], 1), seg, bump=bump, seed=seed)


def leaf(l, w, up, curl, fold=.25, stem=.35, n=7, wave=.06, seed=0):
    """A leaf from the origin along z: bare stalk first, then the blade, curling over."""
    s = np.linspace(0, 1, n); r = np.random.default_rng(seed); b = np.clip((s - stem) / (1 - stem), 0, 1); wide = np.maximum(w * np.sin(np.pi * np.clip(b * .86 + .10 * (b > 0), 0, 1)) ** .7, w * .16 * (1 - .4 * s)); wide[-1] = w * .10
    y = up * s - curl * s ** 2.6; c = np.linspace(-1, 1, 5); g = np.stack([wide[:, None] * c, y[:, None] + np.abs(c) * wide[:, None] * fold + wave * w * r.normal(0, 1, (n, 5)) * (b[:, None] > 0) * np.abs(c), np.repeat((l * s)[:, None], 5, 1)], 2); return skin(g[:, ::-1], False, True)


def look(rgb, *stripes, n=128, grain=.05, seed=1):
    """A picture for a fruit: around runs across, along runs up. stripes: functions of (around, along) giving colour and how much."""
    v, u = np.mgrid[:n, :n] / (n - 1); v = 1 - v; a = np.broadcast_to(np.array(rgb, float), (n, n, 3)).copy()
    for c, k in stripes:
        w = np.clip(k(u, v), 0, 1)[..., None]; a = a * (1 - w) + np.array(c, float) * w
    return Image.fromarray(np.clip(a * (1 + noise(n, (7, grain * .6), (1, grain * .5), seed=seed)[..., None]), 0, 255).astype(np.uint8))


def materials(H):
    M, s = H.M, np.sin; near = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
    veins = lambda k, w: lambda u, v: near(np.abs(((u * k + .35 * s(v * 5)) % 1) - .5), 0, w) * .8
    M("Cabbage", image=look((168, 198, 122), ((226, 236, 196), veins(6, .07)), ((206, 222, 168), lambda u, v: near(v, .5, .25) * .5), ((128, 166, 84), lambda u, v: near((u * 3 + v * 2) % 1, 0, .05) * .6), n=192), rough=.6)
    M("Potato", image=look((178, 138, 84), ((116, 82, 46), lambda u, v: np.clip(noise(128, (1.6, 1), seed=9) - 1.9, 0, 1)), grain=.10), rough=.85); M("Carrot", image=look((226, 104, 26), ((172, 68, 14), lambda u, v: near((v * 13) % 1, .5, .10) * .5), ((240, 142, 52), lambda u, v: near(v, .5, .3) * .25)), rough=.6)
    M("Tomato", (.62, .040, .018), .22, coat=.4); M("Orange", (.78, .20, .02), .25, coat=.35); M("Chili", (.55, .012, .010), .25, coat=.4); M("Eggplant", image=look((62, 24, 78), ((104, 56, 124), lambda u, v: near(u, .25, .10) * .6)), rough=.22, coat=.5)
    M("Cucumber", image=look((42, 92, 34), ((104, 146, 66), lambda u, v: near((u * 8) % 1, .5, .13) * (.35 + .5 * (v < .3)))), rough=.45); M("Squash", image=look((156, 190, 96), ((196, 216, 140), lambda u, v: near((u * 7) % 1, .5, .16) * .5)), rough=.5); M("Bean", (.13, .30, .055), .5); M("Radish", image=look((240, 238, 224), ((200, 206, 160), lambda u, v: np.clip((v - .82) * 6, 0, 1))), rough=.5)
    M("Cap", (.10, .24, .05), .6); M("Curd", image=look((240, 232, 204), ((196, 180, 132), lambda u, v: np.clip(-noise(128, (3, 1), seed=5) - .4, 0, 1) * .55), grain=.08), rough=.85); M("Pumpkin", image=look((126, 124, 72), ((74, 80, 44), lambda u, v: near((u * 9) % 1, 0, .10) * .8)), rough=.6); M("Flesh", (.80, .32, .03), .6)
    M("Greens", image=look((62, 124, 40), ((226, 236, 204), lambda u, v: np.clip((.42 - v) * 5, 0, 1)), ((176, 208, 130), lambda u, v: near(u, .5, .035 + .05 * (1 - v)) * .9), ((112, 164, 74), lambda u, v: near(((v * 7 - np.abs(u - .5) * 5) % 1), .5, .10) * .5 * (v > .4))), rough=.6)
    M("Herb", image=look((44, 104, 34), ((120, 164, 84), lambda u, v: near(u, .5, .06) * .7)), rough=.65); M("Shallot", (.32, .05, .10), .5)
    # crates: the picture has holes, the back shows through
    n = 256; y, x = np.mgrid[:n, :n] / n; u, v = (x * 12) % 1, (y * 4) % 1; hole = (np.abs(u - .5) < .27) & (np.abs(v - .5) < .36)
    for name, c in (("CrateGreen", (28, 116, 74)), ("CrateRed", (186, 48, 40)), ("CrateBlue", (62, 116, 156)), ("CrateWhite", (226, 214, 206)), ("CrateMint", (178, 206, 178))):
        a = np.dstack([np.asarray(image(c, noise(n, (20, .02)) + .08 * ((np.abs(u - .5) < .33) & ~hole))), np.where(hole, 0, 255).astype(np.uint8)]); M(name, image=Image.fromarray(a.astype(np.uint8), "RGBA"), rough=.45, double=True); m = H.B.g.g["materials"][H.B.mats[name]]; m.update(alphaMode="MASK", alphaCutoff=.5); M(name + "Rim", tuple((np.array(c) / 255) ** 2.2), .45)
    M("Slat", image=wood((182, 138, 88), 256), rough=.8); w = ((x * 16).astype(int) + (y * 16).astype(int)) % 2; su, sv = np.abs((x * 16) % 1 - .5), np.abs((y * 16) % 1 - .5)
    M("Weave", image=image((188, 146, 88), np.where(w, .16 - .9 * sv ** 1.6, .02 - .9 * su ** 1.6) + noise(n, (6, .04), (1, .03))), rough=.85, double=True); M("Rim", (.40, .24, .10), .8)


class Stall(Shop):
    def __init__(self):
        super().__init__(); materials(self)

    def one(self, mat, mesh, at, r=None, s=1, node="Building"):
        p, t, n, uv = mesh; r = np.eye(3) if r is None else r; self.put(mat, turn_in(p * s @ r.T + np.asarray(at, float), t, n @ r.T, uv), node=node)

    # --- pieces: each lies along z with its stalk towards +z ---------------------------------------------------------------
    def piece(self, kind, at, yaw=0, pitch=0, s=1., node="Building"):
        k = int(RNG.integers(1 << 30)); r = turn(yaw, pitch, RNG.uniform(0, 6.3)); o = np.asarray(at, float); put = lambda mat, mesh, d=(0, 0, 0), q=None: self.one(mat, mesh, o + s * r @ np.array(d, float), r if q is None else r @ q, s, node)
        if kind == "cabbage":
            put("Cabbage", ball(.098, .90, 8, 14, .012, k))
            for i in range(3):
                put("Cabbage", leaf(.17, .085, .05, -.02, .5, 0, 5, .03, k + i), (0, 0, -.095), turn(0, 0, i * 2.1) @ turn(0, -.62))
        elif kind == "potato":
            t = np.linspace(0, np.pi, 7); l = RNG.uniform(.085, .115); put("Potato", body(l, np.stack([.5 - .5 * np.cos(t), .036 * np.sin(t) ** .8], 1), 9, .004, .85, .05, k))
        elif kind == "yam":
            t = np.linspace(0, np.pi, 8); put("Potato", body(RNG.uniform(.16, .20), np.stack([.5 - .5 * np.cos(t), .036 * np.sin(t) ** .7], 1), 9, .010, .9, .05, k))
        elif kind in ("carrot", "radish"):
            l, w, m = (.20, .024, "Carrot") if kind == "carrot" else (.21, .032, "Radish"); put(m, body(l, [(0, 0), (.04, .12 * w), (.3, .5 * w), (.7, .88 * w), (.93, w), (1, .55 * w), (1, 0)], 9, .003, 1, .03, k))
            for i in range(5):
                put("Herb" if kind == "carrot" else "Greens", leaf(.07 if kind == "carrot" else .20, .008 if kind == "carrot" else .034, .012, .02, .2, .3, 5, .1, k + i), (0, 0, l * .49), turn(0, 0, i * 1.26) @ turn(0, -.25))
        elif kind in ("tomato", "orange"):
            put("Tomato" if kind == "tomato" else "Orange", ball(.034, .84, 6, 10, .01, k))
            t = np.arange(11) * np.pi / 5; w = np.where(np.arange(11) % 2, .006, .023); put("Cap", skin(np.stack([np.zeros((11, 3)) + [0, 0, .001], np.stack([w * np.cos(t), w * np.sin(t), -6.5 * w ** 2 - .0005], 1)])[:, ::-1], False, True), (0, 0, .0295))
        elif kind == "chili":
            put("Chili", body(RNG.uniform(.09, .13), [(0, 0), (.3, .0045), (.75, .0085), (.95, .008), (1, 0)], 5, RNG.uniform(.004, .022))); put("Cap", body(.028, [(0, .004), (.4, .0022), (1, .002), (1, 0)], 5), (0, 0, RNG.uniform(.055, .062)))
        elif kind == "eggplant":
            put("Eggplant", body(.22, [(0, 0), (.03, .018), (.12, .033), (.32, .040), (.6, .034), (.88, .023), (.97, .018), (1, 0)], 12, .012)); put("Cap", body(.05, [(0, .024), (.35, .021), (.6, .008), (1, .006), (1, 0)], 8), (0, -.0, .108))
        elif kind == "cucumber":
            put("Cucumber", body(RNG.uniform(.18, .21), [(0, 0), (.04, .013), (.14, .021), (.5, .0235), (.86, .021), (.96, .012), (1, 0)], 10, .006, 1, .015, k))
        elif kind in ("squash", "luffa"):
            l, w = (.24, .033) if kind == "squash" else (.36, .046); put("Squash", body(l, [(0, 0), (.03, w * .5), (.12, w * .9), (.3, w), (.65, w * .82), (.93, w * .5), (1, w * .25), (1, 0)], 12, .008, 1, .01, k)); put("Cap", body(.03, [(0, .010), (.5, .006), (1, .006), (1, 0)], 6), (0, 0, l * .5 + .01))
        elif kind == "curd":
            g = ball(.075, .80, 7, 14, .07, k); put("Curd", g, (0, 0, .01))
            for i in range(7):
                put("Greens", leaf(.15, .046, .035, -.012, .3, .15, 6, .05, k + i), (0, 0, -.062), turn(0, 0, i * .9) @ turn(0, -.55))
        elif kind in ("greens", "spinach"):
            n_, l, w = (9, .30, .058) if kind == "greens" else (7, .19, .040)
            for i in range(n_):
                e = i % 3; put("Greens" if kind == "greens" else "Herb", leaf(l * RNG.uniform(.85, 1.08), w * RNG.uniform(.8, 1.15), .03 + .02 * e, .045, .22, .38 if kind == "greens" else .3, 7, .09, k + i), (RNG.normal(0, .008), RNG.normal(0, .006), -l * .45), turn(0, 0, i * 2.4) @ turn(RNG.normal(0, .06), -.10 - .07 * e))
        elif kind == "pumpkin":
            a = np.linspace(0, 2 * np.pi, 37); t = np.linspace(0, np.pi, 10); rad = .12 * np.sin(t)[:, None] * (1 + .06 * np.abs(np.sin(a * 4.5)) - .03); self.one("Pumpkin", skin(np.stack([rad * np.cos(a), np.repeat((-.082 * np.cos(t) * (1 - .15 * np.sin(t) ** 8))[:, None], 37, 1), -rad * np.sin(a)], 2)), o, turn(yaw), s, node)

    def bundle(self, x, y, z, yaw=0, l=.52, count=26, drop=0., spread=.075, node="Building"):
        """Long beans; with `drop` their front end hangs over the edge."""
        r = turn(yaw)
        for _ in range(count):
            u, v = RNG.normal(0, spread * .5), abs(RNG.normal(0, spread * .30)); t = np.linspace(-.5, .5, 6); k = l * RNG.uniform(.88, 1.1); w = RNG.normal(0, .025, 2); fall = drop * np.clip(t + RNG.uniform(-.06, .06), 0, 1) ** 1.6 * 3
            p = np.stack([u * (1 + .8 * np.abs(t)) + w[0] * np.sin(t * 5), v + .006 - fall, (t - .25 * np.clip(fall, 0, .3)) * k + w[1] * .3], 1) @ r.T + [x, y, z]; self.bent("Bean", p, .0046, 4, node, step=.12)

    # --- what they lie in; each returns the level of its bottom inside ---------------------------------------------------------
    def crate(self, colour, x, z, y, w, d, h):
        a, b = w / 2, d / 2
        for o, e, l in (((x - a, y, z + b), R, w), ((x + a, y, z - b), L, w), ((x + a, y, z + b), B, d), ((x - a, y, z - b), F, d)):
            self.sheet(colour, rect(0, .015, l, h - .02), o, e, UP, .30, 2.)
        for q in ((x - a - .008, x + a + .008, z + b - .012, z + b + .008), (x - a - .008, x + a + .008, z - b - .008, z - b + .012), (x - a - .008, x - a + .012, z - b, z + b), (x + a - .012, x + a + .008, z - b, z + b)):
            for y0, y1 in ((h - .024, h), (0, .022)):
                self.box(colour + "Rim", q[0], q[1], y + y0, y + y1, q[2], q[3])
        for s_, e in ((1, R), (-1, L)):
            self.bar(colour + "Rim", (x, y, z + s_ * b), e, -w * .16, w * .16, h * .40, h * .72, 0, .006)
        self.box(colour + "Rim", x - a, x + a, y + .012, y + .02, z - b, z + b, skip="d"); return y + h

    def slats(self, x, z, y, w, d, h):
        a, b, t = w / 2, d / 2, .012; k = 2 if h < .2 else 3; g = h / k
        for i in range(k):
            for q in ((x - a, x + a, z + b - t, z + b), (x - a, x + a, z - b, z - b + t), (x - a, x - a + t, z - b + t, z + b - t), (x + a - t, x + a, z - b + t, z + b - t)):
                self.plank(q[0], q[1], y + i * g + .004, y + (i + 1) * g - .004, q[2], q[3], "x" if q[1] - q[0] > .02 else "z", "Slat", .002)
        for sx in (-1, 1):
            for sz in (-1, 1):
                self.plank(*sorted((x + sx * (a - t), x + sx * (a - t - .022))), y, y + h - .006, *sorted((z + sz * (b - t), z + sz * (b - t - .022))), "y", "Slat", .002)
        self.box("Slat", x - a + t, x + a - t, y + .005, y + .015, z - b + t, z + b - t, .42, skip="d"); return y + h

    def basket(self, x, z, y, r, h, low=.72, handle=False, node="Building"):
        a = np.linspace(0, 2 * np.pi, 29); q = [(0, .0), (0, low * r), (h * .5, (low + (1 - low) * .68) * r), (h, r), (h - .004, r - .010), (h * .5, (low + (1 - low) * .68) * r - .010), (.012, low * r - .010), (.012, 0)]
        g = np.array([np.stack([x + k * np.cos(a), y + u + 0 * a, z - k * np.sin(a)], 1) for u, k in q]); p, t, n, uv = skin(g); uv = uv * [round(2 * np.pi * r / .22), 2 * h / .22]; self.put("Weave", turn_in(p, t, n, uv), node=node)
        self.bent("Rim", np.stack([x + r * np.cos(a), y + h + 0 * a, z + r * np.sin(a)], 1), .010, 6, node, step=.05); return y + h

    def heap(self, kind, x, z, y, w, d, layers=2, gap=None, yaw=0., s=1., pitch=0., jitter=.35):
        """Pieces side by side in layers that get smaller, over the area w x d around x, z."""
        gx, gz, up = gap or dict(cabbage=(.185, .185, .13), potato=(.082, .095, .048), yam=(.078, .15, .055), carrot=(.052, .19, .040), radish=(.066, .2, .05), tomato=(.068, .068, .048), orange=(.068, .068, .048), chili=(.026, .075, .012), eggplant=(.078, .2, .05), cucumber=(.050, .19, .038), squash=(.070, .22, .052), curd=(.155, .155, .10), greens=(.105, .24, .05), spinach=(.085, .15, .035), luffa=(.10, .36, .08))[kind]
        gx, gz, up = gx * s, gz * s, up * s
        for l in range(layers):
            a, b = w - l * gx, d - l * min(gz, .1); nx, nz = max(1, int(a / gx + .3)), max(1, int(b / gz + .3))
            for i in range(nx):
                for j in range(nz):
                    px, pz = (i - (nx - 1) / 2) * min(gx, a / nx) + RNG.normal(0, gx * .07 * jitter * 3), (j - (nz - 1) / 2) * min(gz, b / nz) + RNG.normal(0, gz * .05 * jitter * 3); q = turn(yaw) @ np.array([px, 0, pz])
                    self.piece(kind, (x + q[0], y + up * (l + .5) + RNG.uniform(0, up * .12), z + q[2]), yaw + RNG.normal(0, jitter * .6) + (np.pi * RNG.integers(2) if kind in ("potato", "chili", "yam") else 0), pitch + (RNG.normal(0, .2) if kind != "tomato" else -1.2 + RNG.normal(0, .5)), s * RNG.uniform(.93, 1.07))

    def bag(self, x, y, z, mat="Bag", s=1., filling=None):
        """A thin plastic carrier hanging from its handles at y."""
        a = np.linspace(0, 2 * np.pi, 15); k = int(RNG.integers(1 << 30)); r = np.random.default_rng(k); q = [(-.36, 0), (-.355, .05), (-.31, .085), (-.23, .080), (-.15, .052), (-.09, .040)]
        g = np.array([np.stack([x + s * v * np.cos(a) * (1 + .10 * np.sin(a * 5 + k)), y + s * u + 0 * a, z - s * .55 * v * np.sin(a) * (1 + .10 * np.cos(a * 4 + k))], 1) for u, v in q]); self.put(mat, turn_in(*skin(g)))
        for e in (-1, 1):
            t = np.linspace(0, 1, 6)[:, None]; w = np.array([.011, .012, .013, .011, .008, .004])[:, None]; c = np.array([x + e * s * .036, y - s * .10, z]) * (1 - t) + np.array([x, y, z]) * t + np.array([e * s * .012, 0, 0]) * np.sin(np.pi * t); g = np.concatenate([c - [[s, 0, 0]] * w, c, c + [[s, 0, 0]] * w], 1).reshape(6, 3, 3); self.put(mat, turn_in(*skin(g, False, True)))
        if filling:
            for _ in range(12):
                self.piece(filling, (x + r.normal(0, .025 * s), y - s * r.uniform(.24, .33), z + r.normal(0, .016 * s)), r.uniform(0, 6), 0, .62 * s)
