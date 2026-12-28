"""Things that cool a room: four air conditioners with their remote and three fans. python3 pendingin.py out-folder [name...]

Same axes as perabot.py. What hangs on a wall has its back at z 0 and says so with `hang`: "dinding" or "plafon", the height in `high`.
`use()` opens the `Louver` nodes, lights the displays and turns `Blades`; the fans also look from side to side with `Head`.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from shapely.geometry import Point, box as rect
from perabot import FONT, Thing, f, text
from build import noise, turn_in
from shape import Mesh, lathe, loft, unit

X, Y, Z = np.eye(3)


def skin(rows, sharp=38, wrap=False, out=None, skip=None):
    """Quads between rows of points, rounded where neighbours bend less than `sharp` degrees. `out`: a point inside, `skip(middle)`: leave a hole."""
    r = np.asarray(rows, float); r = np.concatenate([r, r[:, :1]], 1) if wrap else r; m, n = r.shape[:2]; P = r.reshape(-1, 3); T = []
    for i in range(m - 1):
        for j in range(n - 1):
            a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
            if skip is not None and skip(P[[a, b, c, d]].mean(0)):
                continue
            T += [(a, b, c), (a, c, d)]
    T = np.array(T); q = P[T]; N = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ok = np.linalg.norm(N, axis=1) > 1e-12; T, q, N = T[ok], q[ok], N[ok]
    if out is not None and (N * (q.mean(1) - out)).sum() < 0:
        T, q, N = T[:, ::-1], q[:, ::-1], -N
    F = unit(N); _, key = np.unique(np.round(P, 6), axis=0, return_inverse=True); key = key.ravel()[T]; own = {}
    for t, k in enumerate(key):
        for v in k:
            own.setdefault(v, []).append(t)
    c = np.cos(np.radians(sharp)); C = np.array([[sum(N[o] for o in own[v] if F[o] @ F[t] > c) for v in k] for t, k in enumerate(key)])
    p = q.reshape(-1, 3); g = unit(C.reshape(-1, 3)); a = np.abs(np.repeat(F, 3, 0)).argmax(1)
    uv = np.where((a == 1)[:, None], p[:, [0, 2]], np.where((a == 0)[:, None], p[:, [2, 1]], p[:, [0, 1]]))
    return p, np.arange(len(p)).reshape(-1, 3), g, uv


class Cold(Thing):
    def save(self, path, extras, reach, plain=()):
        self.B.save(path, extras, shade=lambda n: n not in plain, reach=reach)

    def skin(self, mat, rows, node="Building", tex=1., **k):
        p, t, n, uv = skin(rows, **k); self.put(mat, turn_in(p, t, n, uv / tex), node=node)

    def round(self, mat, c, a, b, w, h, r, lift, bevel=.003, node="Building", hole=None):
        """A plate with round corners in the plane of a and b, standing `lift` out of it along a x b, with a soft edge."""
        c, a, b = (np.asarray(v, float) for v in (c, a, b)); n = np.cross(a, b); k = np.linspace(0, np.pi / 2, 7)
        def ring(e, up):
            q = max(r - e, .0004); o = [(sx * (w / 2 - r) + q * np.cos(t + s), sy * (h / 2 - r) + q * np.sin(t + s)) for sx, sy, s in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 3 * np.pi / 2)) for t in k]
            return np.array([c + a * x + b * y + n * up for x, y in o])
        top = min(bevel, lift); rows = [ring(0, 0), ring(0, lift - top), ring(top * .3, lift - top * .3), ring(top, lift)]
        if hole:                                                    # a frame: down again on the inside
            rows += [ring(hole, lift), ring(hole, 0)]
        self.skin(mat, rows, node, wrap=True, sharp=50, out=None if hole else c - n * .01)
        if not hole:
            m = ring(top, lift); s = np.stack([m, 0 * m + m.mean(0)]); p, t, g, uv = skin(s, wrap=True, out=c - n)
            self.put(mat, turn_in(p, t, np.tile(n, (len(p), 1)), uv), node=node)

    def screen(self, name, at, a, b, w, h, word, colour=(170, 240, 90), size=None):
        """A dark display; the word glows when the thing is on."""
        k = 1600; W, H_ = int(w * k * 2), int(h * k * 2); day = Image.new("RGB", (W, H_), (22, 28, 26)); night = Image.new("RGB", (W, H_)); t = text(word, size or int(H_ * .72), colour)
        night.paste(t, ((W - t.width) // 2, (H_ - t.height) // 2), t); dim = Image.new("RGBA", t.size, (48, 58, 52, 255)); dim.putalpha(t.getchannel("A")); day.paste(dim, ((W - t.width) // 2, (H_ - t.height) // 2), dim)
        self.lit(name, day, night, .15); self.quad(name, at, a, b, w, h)

    def quad(self, mat, at, a, b, w, h, node="Building"):
        at, a, b = (np.asarray(v, float) for v in (at, a, b)); p = np.array([at + a * i * w / 2 + b * j * h / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        self.put(mat, turn_in(p, [(0, 1, 2), (0, 2, 3)], np.tile(np.cross(a, b), (4, 1)), [(.004, .004), (.996, .004), (.996, .996), (.004, .996)]), node=node)

    def picture(self, name, im, at, a, b, w, h, rough=.5, node="Building"):
        self.M(name, image=im, rough=rough); self.quad(name, at, a, b, w, h, node)

    def lamp(self, name, colour, at, a, b, w, h):
        im = lambda c: Image.new("RGB", (16, 16), c); self.lit(name, im(tuple(int(v * .45) for v in colour)), im(colour), .3); self.quad(name, at, a, b, w, h)

    def coil(self, mat, path, r, ribs, depth, node="Building"):
        """A corrugated hose along a path."""
        p = np.array(path, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, s[-1], ribs * 4 + 1); from scipy.interpolate import CubicSpline as S
        c = S(s, p)(u); t = unit(S(s, p)(u, 1)); n = unit(np.cross(t, Z)); b = np.cross(t, n); k = np.linspace(0, 2 * np.pi, 25)[:-1]; R = r + depth * np.sin(np.arange(len(u)) * np.pi / 2)
        rows = c[:, None] + R[:, None, None] * (n[:, None] * np.cos(k)[None, :, None] + b[:, None] * np.sin(k)[None, :, None]); q, tri, g, uv = skin(rows, 80, True)
        mid = np.repeat(c[np.argmin(np.linalg.norm(q[::3][:, None] - c[None], axis=2), 1)], 3, 0)
        if (g * (q - mid)).sum() < 0:
            tri, g = tri[:, ::-1], -g
        self.put(mat, turn_in(q, tri, g, uv), node=node)

    def plug(self, end, way):
        """The end of a cord that lies on the floor."""
        e, w = np.array(end, float), np.array(way, float); s = np.cross(Y, w); self.turned("Dark", e, w, [(0, .004), (.012, .008), (.02, .013), (.04, .013), (.042, .0)], 16)
        for k in (-1, 1):
            self.turned("Metal", e + w * .042 + s * k * .0095, w, [(0, .0024), (.017, .0024), (.019, 0)], 10)


def worn(rgb, n=1024, rust=.35, seed=4):
    """Paint that has stood in the rain: streaks, scratches and rust near the lower edge."""
    r = np.random.default_rng(seed); c = np.array(rgb, float) * (1 + .035 * noise(n, (90, 1), (14, .5), seed=seed))[..., None]; y = np.mgrid[:n, :n][0] / n
    s = gaussian_filter(r.standard_normal((n, n)), (60, 3)); s = np.clip(s / s.std() - 1.1, 0, 2) * .035; c *= 1 - s[..., None]
    a = gaussian_filter(r.standard_normal((n, n)), 26, mode="wrap"); b = gaussian_filter(r.standard_normal((n, n)), (7, 3), mode="wrap"); m = a / a.std() + .75 * b / b.std() + 2.6 * np.clip((y - .80) / .2, 0, 1) - 2.75 / rust ** .3
    k = np.clip(m * 2.2, 0, 1)[..., None] * .8; c = c * (1 - k) + np.array([142, 88, 52]) * (1 + .15 * noise(n, (2, 1), seed=seed + 1))[..., None] * k
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- air conditioners

def dinding(out):
    """Split unit for a wall: a white front, a display, a louver that opens, copper pipes to the outside."""
    H = Cold(); M = H.M; M("White", (.82, .83, .84), .28, coat=.4); M("Grey", (.62, .64, .67), .4); M("Slot", (.045, .05, .06), .7); M("Copper", (.62, .27, .14), .35, .75); M("Drain", (.66, .64, .60), .5); M("Louver", (.80, .81, .83), .35); M("Bezel", (.05, .06, .06), .2, coat=.5); M("Amber", (.85, .45, .10), .4)
    w, hx = .425, .325                                              # half widths of the unit and of its mouth
    side = np.array([(0, .0), (0, .300), (.05, .300), (.10, .300), (.150, .297), (.178, .284), (.196, .262), (.205, .225), (.209, .18), (.209, .13), (.204, .096), (.197, .080), (.160, .036), (.118, .006), (.095, .0), (.04, .0)])   # z, y
    deep = side.copy(); deep[11] = (.190, .075); deep[12] = (.150, .100); deep[13] = (.098, .062); deep[14] = (.112, .004)
    mid = np.array([.10, .15]); row = lambda x, s, k=1.: np.stack([np.full(len(s), x), mid[1] + (s[:, 1] - mid[1]) * k, np.where(s[:, 0] < .06, s[:, 0], .06 + (s[:, 0] - .06) * k)], 1)
    ends = [(w, .90), (w - .003, .94), (w - .010, .975), (w - .022, .995), (w - .034, 1)]
    R = [row(-x, side, k) for x, k in ends]; L = [row(x, side, k) for x, k in ends[::-1]]
    H.skin("Grey", R + [row(-hx, side)], out=(0, .15, .08), wrap=True, sharp=30); H.skin("Grey", [row(hx, side)] + L, out=(0, .15, .08), wrap=True, sharp=30)
    for s in (-1, 1):                                              # end caps
        e = row(s * w, side, .90); p, t, _, uv = skin(np.stack([e, 0 * e + e.mean(0)]), wrap=True, out=(0, .15, .08)); H.put("Grey", turn_in(p, t, np.tile((s, 0, 0), (len(p), 1)), uv))
    x = np.linspace(-hx, hx, 13); strip = lambda mat, s, a, b: H.skin(mat, np.stack([np.stack([x, 0 * x + s[i, 1], 0 * x + s[i, 0]], 1) for i in range(a, b)]), out=(0, .15, .08), sharp=30)
    strip("Grey", side, 0, 12); strip("Slot", deep, 11, 15); strip("Grey", np.vstack([deep[14:], side[:1]]), 0, 3)
    for s in (-1, 1):                                              # the cheeks of the mouth
        c = np.array([[s * hx, y, z] for z, y in np.vstack([deep[11:15], side[11:15][::-1]])]); p, t, _, uv = skin(np.stack([c, 0 * c + c.mean(0)]), wrap=True); n = np.tile((-s, 0, 0), (len(p), 1))
        g = np.cross(p[1::3] - p[::3], p[2::3] - p[::3])[:, 0]; H.put("Slot", turn_in(p, np.where((g * -s < 0)[:, None], t[:, ::-1], t), n, uv))
    # the white front, a skin of its own with rounded ends
    q = side[4:11]; d = unit(np.gradient(q, axis=0)); nrm = np.stack([d[:, 1] * -1, d[:, 0]], 1); nrm *= np.sign((nrm * (q - mid)).sum(1))[:, None]
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; c, g = .028, np.linspace(0, np.pi / 2, 7)
    def front(up, e):                                               # corners rounded by c
        o = [(-(w - e) + c * (1 - np.cos(t)), c * (1 - np.sin(t))) for t in g]; o = o + [(x, 0) for x in np.linspace(-.33, .33, 7)] + [(-x, t) for x, t in o[::-1]]; rows = []
        for x, t in o:
            u = arc[0] + t + (arc - arc[0]) * (1 - 2 * t / arc[-1]); rows.append(row(x, np.stack([np.interp(u, arc, (q + nrm * up)[:, i]) for i in (0, 1)], 1), 1))
        return np.stack(rows)
    a = front(.008, .003); H.skin("White", a, out=(0, .15, .08), sharp=30)
    for i, j in ((0, slice(None)), (-1, slice(None)), (slice(None), 0), (slice(None), -1)):    # its edges
        H.skin("White", np.stack([a[i, j], front(-.004, .003)[i, j]]), out=(0, .15, .08))
    # intake slots on top
    for i in range(7):
        for j in range(5):
            H.quad("Slot", (-.33 + i * .11, .3006, .045 + j * .022), X, -Z, .098, .013)
    H.round("Bezel", (0, .124, .2172), X, Y, .150, .036, .006, .003, .0015); H.screen("Layar", (0, .124, .2204), X, Y, .130, .027, "24°C")
    t = text("DinginTerus", 60, (110, 114, 120)); im = Image.new("RGB", (t.width + 20, t.height + 14), (222, 224, 226)); im.paste(t, (10, 7), t); H.picture("Merek", im, (.315, .122, .2176), X, Y, .055, .055 * im.height / im.width)
    H.round("Amber", (.362, .122, .2170), X, Y, .013, .012, .003, .002, .0008)
    d = unit(np.array([[0, .044, .037]]))[0]; n = np.cross(X, d); m = np.array([0, .054, .1752]) + n * .0008; H.round("White", m + X * .372 + d * .012, X, d, .036, .013, .003, .002, .001); H.lamp("Hijau", (120, 230, 70), m + X * .372 + d * .012 + n * .0025, X, d, .024, .006); H.round("White", m + X * .372 - d * .012, X, d, .036, .013, .003, .002, .001)
    for i in np.linspace(-.26, .26, 7):                            # vanes that send the air left and right
        H.box("Grey", i - .001, i + .001, .040, .085, .108, .165)
    H.pivot("Louver", (0, .010, .124), openAngle=.62, axis="x"); a, b = np.array([.010, .124]), np.array([.080, .1975]); rows = []
    for o, up in ((0, .001), (.004, .004), (.5, .0075), (.996, .004), (1, .001), (.996, -.001), (.004, -.001)):
        y, z = a + (b - a) * o; k = np.array([-(b - a)[1], (b - a)[0]]) / -np.hypot(*(b - a)); k = k if k[1] > 0 else -k; xs = np.linspace(-hx + .004, hx - .004, 9); rows.append(np.stack([xs, 0 * xs + y + k[0] * up, 0 * xs + z + k[1] * up], 1))
    H.skin("Louver", rows + rows[:1], node="Louver", out=(0, .044, .160), sharp=25)
    H.bent("Copper", [(.40, .055, .035), (.455, .055, .035), (.480, .066, .035), (.492, .095, .035), (.492, .2, .035), (.492, .42, .035)], .0125, 14); H.bent("Drain", [(.40, .022, .035), (.450, .022, .035), (.478, .012, .035), (.489, -.02, .035), (.489, -.12, .035), (.489, -.24, .035)], .008, 12)
    H.soft("Grey", (.492, .165, .028), (.042, .016, .056), .004)
    H.save(out, dict(name="ac-dinding", kind="furniture", size=[.95, .5, .22], blocks=[], hang="dinding", high=2.05, use=dict(on="Nyalakan AC", off="Matikan AC"), pace=2.5, stand=[.2, 0, 1.0]), .15, ("White",))


def blower(out):
    """Outdoor unit: a fan behind a wire grille, a service panel, brass valves, and brackets (node `Siku`) for a wall."""
    H = Cold(); M = H.M; paint = worn((206, 203, 192)); M("Body", image=paint, rough=.55); M("Lid", image=worn((214, 211, 201), seed=9, rust=.2), rough=.5); M("Dark", (.03, .033, .037), .8); M("Fan", (.10, .105, .11), .45, double=True); M("Wire", (.16, .165, .17), .4, .3); M("Boss", (.60, .59, .55), .5); M("Metal", (.42, .43, .45), .4, .8); M("Brass", (.70, .47, .16), .3, .9); M("Copper", (.62, .27, .14), .35, .75); M("Blue", (.13, .20, .31), .5); M("Fin", (.30, .31, .32), .55, .4)
    w, h, z0, z1, b = .40, .55, .09, .37, .05; cx, cy, R = -.112, b + .270, .232
    A = np.array([X, Y]); face = rect(-w, 0, w, h - .03); T = .84
    H.sheet("Body", face.difference(Point(cx, cy - b).buffer(R, 40)), (0, b, z1), X, Y, T, .3)
    k = np.linspace(0, 2 * np.pi, 81); ring = lambda r, z: np.stack([cx + r * np.cos(k), cy + r * np.sin(k), 0 * k + z], 1)
    p = skin([ring(R + .010, z1), ring(R + .008, z1 + .007), ring(R + .001, z1 + .008), ring(R - .004, z1 + .002), ring(R - .010, z1 - .03), ring(R - .010, z1 - .13)], 50); g = p[2].copy(); t = p[1]
    if (p[2][:, 2]).sum() < 0: t, g = t[:, ::-1], -g
    H.put("Boss", turn_in(p[0], t, g, p[3])); H.turned("Dark", (cx, cy, z1 - .13), Z, [(0, R), (0, 0)][::1], 48)
    H.sheet("Dark", Point(0, 0).buffer(R + .002, 24), (cx, cy, z1 - .128), X, Y)
    H.sheet("Fin", rect(0, 0, 2 * w - .10, h - .10), (w - .05, b + .04, z0 - .001), -X, Y, 1, .3); H.sheet("Body", rect(0, 0, 2 * w, h - .03).difference(rect(.05, .04, 2 * w - .05, h - .06)), (w, b, z0), -X, Y, T, .3)
    H.sheet("Body", rect(0, 0, z1 - z0, h - .03), (w, b, z1), -Z, Y, T, .2)
    holes = [rect(.025 + i * .080, .035 + j * .046, .025 + i * .080 + .070, .035 + j * .046 + .034) for i in range(3) for j in range(10)]; s = rect(0, 0, z1 - z0, h - .03)
    for q in holes: s = s.difference(q)
    H.sheet("Body", s, (-w, b, z0), Z, Y, T, .3); H.sheet("Dark", rect(.01, .02, z1 - z0 - .01, h - .05), (-w + .012, b, z0), Z, Y)
    for q in holes:                                                 # a slanting slat in each opening
        a0, b0, a1, b1 = q.bounds; H.sheet("Fin", rect(0, 0, a1 - a0, .030), (-w + .002, b + b0, z0 + a0), Z, unit(np.array([[.35, 1, 0]]))[0])
    H.sheet("Dark", rect(0, 0, 2 * w, z1 - z0), (-w, b, z0), X, Z, 1, .3)
    H.soft("Lid", (0, b + h - .015, (z0 + z1) / 2), (2 * w + .012, .034, z1 - z0 + .012), .006, .84)
    for i in range(3):
        H.round("Lid", (0, b + h + .0015, z0 + .055 + i * .085), X, -Z, 2 * w - .10, .058, .016, .005, .004)
    # grille
    G = "Building"; zf = z1 + .012
    for r in np.linspace(.060, R - .004, 20):
        z = zf + .010 * (1 - (r / R) ** 2); H.put("Wire", lathe([(z + .0018 * np.cos(a), r + .0018 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 5)[::-1]], f((cx, cy, 0))[0], f(Z)[0], 56, 80))
    for i in range(8):
        a = i * np.pi / 4 + 0; d = np.array([np.sin(a), np.cos(a), 0]); far = R + (.020 if i % 2 else 0); H.bent("Wire", [np.array([cx, cy, zf + .013]) + d * .045, np.array([cx, cy, zf + .010]) + d * R * .6, np.array([cx, cy, zf + .001]) + d * far], .0032, 6, step=.05)
        if i % 2:
            H.turned("Wire", np.array([cx, cy, z1]) + d * (R + .020), Z, [(0, .011), (.012, .010), (.015, .006), (.015, 0)], 14)
    H.turned("Boss", (cx, cy, zf + .002), Z, [(0, .052), (.010, .052), (.016, .048), (.018, .036), (.018, 0)], 40)
    # fan
    H.pivot("Blades", (cx, cy, z1 - .055), spin=20); n = "Blades"; H.turned("Fan", (cx, cy, z1 - .055), Z, [(-.03, 0), (-.03, .045), (.03, .045), (.035, .038), (.035, 0)], 24, n)
    for i in range(4):
        rows = []
        for t in np.linspace(0, 1, 9):
            r = .040 + (R - .058) * t; a = np.linspace(-.50 - .12 * t, .42 + .06 * t, 9) + .55 * t + i * np.pi / 2; rows.append(f(np.stack([cx + r * np.sin(a), cy + r * np.cos(a), z1 - .055 + np.linspace(-1, 1, 9) * .030], 1)))
        H.put("Fan", loft(rows), node=n)
    # service panel
    px = .262; H.round("Body", (px, b + .275, z1), X, Y, .205, .465, .020, .007, .005); H.round("Blue", (px, b + .455, z1 + .007), X, Y, .160, .050, .006, .001, .0008)
    for y in (.120, .177, .235, .292):
        H.round("Boss", (px, b + y, z1 + .007), X, Y, .152, .008, .0038, .003, .003)
    for x, y in ((cx, .012), (-w + .045, .012), (px + .05, .018), (cx, h - .05), (px + .03, h - .05)):
        H.turned("Metal", (x, b + y, z1), Z, [(0, .006), (.002, .006), (.003, .004), (.003, 0)], 12)
    # right side: electric box, valves and pipes
    H.soft("Boss", (w + .013, b + .400, .25), (.030, .150, .110), .010); H.soft("Metal", (w + .006, b + .115, .24), (.014, .170, .100), .004)
    for y, r in ((.150, .011), (.075, .013)):
        c = np.array([w + .012, b + y, .24]); H.turned("Brass", c, X, [(0, r), (.022, r), (.022, r * 1.5), (.030, r * 1.5), (.030, r), (.042, r * .9), (.042, r * 1.25), (.050, r * 1.25), (.052, 0)], 6 if 0 else 18); H.turned("Brass", c + X * .014, -Z, [(0, r * .8), (.030, r * .8), (.030, r * 1.2), (.040, r * 1.2), (.041, 0)], 14)
        H.bent("Copper", [c + X * .014 - Z * .035, c + X * .014 - Z * .075, c + X * .010 + Y * .02 - Z * .115, c + X * .006 + Y * .09 - Z * .135, c + X * .004 + Y * .14 - Z * .19, c + X * .004 + Y * .15 - Z * .24], r * .55, 10)
    H.bent("Dark", [(w + .014, b + .33, .27), (w + .022, b + .29, .272), (w + .024, b + .23, .270), (w + .014, b + .185, .262)], .005, 8)
    for x in (-.27, .27):                                           # feet, and the brackets below them
        H.box("Metal", x - .035, x + .035, b - .012, b, z0 - .035, z1 + .035); H.box("Metal", x - .035, x - .031, b - .035, b - .012, z0 - .035, z1 + .035); H.box("Metal", x + .031, x + .035, b - .035, b - .012, z0 - .035, z1 + .035)
        for z in (z0 - .02, z1 + .02): H.turned("Boss", (x, b, z), Y, [(0, .010), (.007, .010), (.007, .005), (.014, .005), (.014, 0)], 6)
    H.pivot("Siku", (0, 0, 0)); n = "Siku"
    for x in (-.27, .27):
        H.box("Metal", x - .022, x + .022, -.18, .19, 0, .006, node=n); H.box("Metal", x - .022, x + .022, b - .042, b - .036, .006, z1 + .045, node=n)
        for s in (-.022, .019):
            q = np.array([[0, b - .042, .006], [0, b - .165, .006], [0, b - .060, z1 + .045], [0, b - .042, z1 + .045]]); a = q + X * (x + s); c = q + X * (x + s + .003)
            for r, g in ((a, -X), (c, X)): H.put("Metal", turn_in(r, [(0, 2, 1), (0, 3, 2)] if g[0] < 0 else [(0, 1, 2), (0, 2, 3)], np.tile(g, (4, 1)), np.zeros((4, 2))), node=n)
            r = np.array([a[1], c[1], c[2], a[2]]); H.put("Metal", turn_in(r, [(0, 1, 2), (0, 2, 3)], np.tile(unit(np.array([[0, -.36, .105]]))[0], (4, 1)), np.zeros((4, 2))), node=n)
        for y in (-.15, .15): H.turned("Boss", (x, y, .006), Z, [(0, .010), (.006, .010), (.007, 0)], 6, n)
    H.save(out, dict(name="blower-ac", kind="furniture", size=[.9, .65, .42], blocks=[[-.42, .48, 0, .42, .62, 0]], hang="dinding", high=.55, use=dict(on="Nyalakan blower", off="Matikan blower"), pace=1.6, stand=[.7, 0, .9]), .2)


def kaset(out):
    """Ceiling cassette: the panel hangs under the ceiling (y 0), the machine and its rods are above it. Four louvers."""
    H = Cold(); M = H.M; M("White", (.80, .81, .82), .35, coat=.2); M("Grey", (.50, .53, .56), .45); M("Slot", (.05, .055, .065), .7); M("Steel", image=Image.fromarray(np.clip(np.array([150, 156, 162.]) * (1 + .10 * noise(256, (18, 1), (3, .5), seed=2))[..., None], 0, 255).astype(np.uint8)), rough=.45, metal=.6); M("Rod", (.30, .31, .33), .4, .8); M("Louver", (.70, .72, .75), .35)
    s, y = .475, -.030; D = -Y
    # the panel: outside edge, flat border with four mouths, a raised middle
    k = np.linspace(0, np.pi / 2, 7); ring = lambda a, r, h: np.array([(sx * (a - r) + r * np.cos(t + o), h, sz * (a - r) + r * np.sin(t + o)) for sx, sz, o in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 3 * np.pi / 2)) for t in k])
    H.skin("White", [ring(s - .012, .02, 0), ring(s, .025, -.002), ring(s, .025, -.012), ring(s - .006, .022, y + .006), ring(s - .030, .02, y + .001)], wrap=True, sharp=45, out=(0, .3, 0))
    border = rect(-s + .030, -s + .030, s - .030, s - .030); hole = [rect(-.24, .348, .24, .412), rect(-.24, -.412, .24, -.348), rect(.348, -.24, .412, .24), rect(-.412, -.24, -.348, .24)]
    for q in hole: border = border.difference(q)
    H.sheet("White", border, (0, y + .001, 0), X, Z, 1, .2)
    H.skin("White", [ring(.300, .060, y + .001), ring(.298, .060, y - .008), ring(.290, .055, y - .012), ring(.262, .040, y - .012), ring(.258, .038, y - .006), ring(.258, .038, y + .01)], wrap=True, sharp=50, out=None); H.sheet("Slot", rect(-.27, -.27, .27, .27), (0, y + .0005, 0), X, Z)
    H.skin("Grey", [ring(.440, .130, y - .0002), ring(.437, .128, y - .004), ring(.432, .125, y - .004), ring(.429, .123, y - .0002)], wrap=True, sharp=30)
    for i in range(27):
        z = -.247 + i * .019; H.box("Grey", -.258, .258, y - .010, y - .004, z - .0042, z + .0042)
    for x in (-.13, 0, .13): H.box("Grey", x - .003, x + .003, y - .0115, y - .003, -.258, .258)
    t = text("DinginTerus", 60, (110, 114, 120)); im = Image.new("RGB", (t.width + 20, t.height + 14), (222, 224, 226)); im.paste(t, (10, 7), t); H.picture("Merek", im, (0, y - .0124, .277), X, -Z, .075, .075 * im.height / im.width) if 0 else H.picture("Merek", im, (0, y - .0124, .277), X, Z, .070, .070 * im.height / im.width)
    H.lamp("Hijau", (120, 230, 70), (.20, y - .0124, -.277), X, Z, .024, .012); H.lamp("Kuning", (230, 220, 70), (.165, y - .0124, -.277), X, Z, .012, .012)
    for i, (dx, dz) in enumerate(((0, 1), (0, -1), (1, 0), (-1, 0))):
        d = np.array([dx, 0, dz], float); a = np.cross(Y, d); c = .380 * d + Y * y; m = c + Y * .055                    # mouth
        H.quad("Slot", m, a, np.cross(D, a), .5, .09)
        for v, l, o in ((a, .064, .24), (-a, .064, .24), (d, .48, .032), (-d, .48, .032)): H.quad("Slot", c + v * o + Y * .028, Y, np.cross(-v, Y), .056, l)
        n = f"Louver{i}"; p = c + d * .030 + Y * .002; H.pivot(n, p, openAngle=.75 * (-1 if dx < 0 or dz > 0 else 1) * (1 if dz else -1), axis="x" if dz else "z"); rows = []
        for o, up in ((0, 0), (.02, .004), (.5, .007), (.98, .004), (1, 0), (.98, -.002), (.02, -.002)):
            q = np.linspace(-.234, .234, 9); rows.append(p + a * q[:, None] - d * .060 * o - Y * up)
        H.skin("Louver", rows + rows[:1], node=n, out=c + Y * .001, sharp=30)
    # above the ceiling
    e = .40; o = [(-e, -e + .1), (-e, e - .1), (-e + .1, e), (e - .1, e), (e, e - .1), (e, -e + .1), (e - .1, -e), (-e + .1, -e)]; low, top = [np.array([(x, h, z) for x, z in o]) for h in (0, .27)]
    H.skin("Steel", [low, top], wrap=True, sharp=5, out=(0, .1, 0)); p, t, _, uv = skin(np.stack([top, 0 * top + top.mean(0)]), wrap=True, out=(0, 0, 0)); H.put("Steel", turn_in(p, t, np.tile(Y, (len(p), 1)), uv))
    p, t, _, uv = skin(np.stack([ring(s, .025, -.001), 0 * ring(s, .025, -.001) + [0, -.001, 0]]), wrap=True, out=(0, -1, 0)); H.put("Grey", turn_in(p, t, np.tile(Y, (len(p), 1)), uv))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * (e + .02), sz * (e - .16); H.box("Rod", *sorted((sx * e, x + sx * .015)), .14, .146, z - .02, z + .02); H.turned("Rod", (x, 0, z), Y, [(.10, 0), (.10, .005), (.60, .005), (.60, 0)], 10)
            for q in (.128, .146): H.turned("Rod", (x, q, z), Y, [(0, 0), (0, .012), (.010, .012), (.010, 0)], 6)
    H.save(out, dict(name="ac-plafon", kind="furniture", size=[.95, .65, .95], blocks=[], hang="plafon", high=2.45, use=dict(on="Nyalakan AC", off="Matikan AC"), pace=2.5, stand=[.7, 0, .7]), .2, ("White",))


def remote(H, at, turn=0., node="Building", top="LayarR"):
    """A remote control lying on its back, its front up, `at` the middle of its underside."""
    c, s = np.cos(turn), np.sin(turn); a, b = np.array([c, 0, -s]), np.array([-s, 0, -c]); at = np.array(at, float); H.round("White", at, a, b, .048, .150, .011, .019, .005, node)
    e = at + Y * .0192; H.round("Bezel", e + b * .042, a, b, .036, .042, .004, .0008, .0004, node); H.screen(top, e + b * .042 + Y * .0011, a, b, .030, .035, "24°", (40, 60, 45), 62)
    m = H.B.g.g["materials"][H.B.mats[top]]; glass = Image.new("RGB", (96, 112), (168, 182, 160)); t = text("24°", 46, (34, 44, 36)); glass.paste(t, (48 - t.width // 2, 40), t); m["pbrMetallicRoughness"]["baseColorTexture"]["index"] = H.B.g.texture(glass, "JPEG")["index"]
    glow = Image.new("RGB", (96, 112), (60, 105, 60)); d = Image.new("RGBA", t.size, (4, 10, 4, 255)); d.putalpha(t.getchannel("A")); glow.paste(d, (48 - t.width // 2, 40), d); m["emissiveTexture"]["index"] = H.B.g.texture(glow, "JPEG")["index"]
    H.round("Amber", e + b * .008, a, b, .014, .010, .0045, .0025, .001, node)
    for i in (-1, 1): H.round("Grey", e + b * .008 + a * i * .0155, a, b, .011, .008, .0035, .002, .001, node)
    for j in range(3):
        for i in (-1, 0, 1): H.round("Grey", e - b * (.012 + j * .016) + a * i * .0145, a, b, .010, .0085, .0035, .002, .001, node)


def remote_ac(out):
    H = Cold(); M = H.M; M("White", (.82, .82, .80), .35); M("Grey", (.55, .57, .60), .5); M("Bezel", (.30, .32, .33), .3); M("Amber", (.85, .45, .10), .4); remote(H, (0, 0, 0))
    H.save(out, dict(name="remote-ac", kind="furniture", size=[.05, .02, .15], blocks=[], use=dict(on="Tekan tombol", off="Matikan"), stand=[.4, 0, .4]), .02)


def portable(out):
    """Air conditioner on castors with a hose for the warm air, a cord and its remote on the floor."""
    H = Cold(); M = H.M; M("White", (.82, .83, .84), .3, coat=.35); M("Grey", (.42, .44, .47), .45); M("Pale", (.62, .64, .67), .4); M("Frame", (.36, .38, .41), .4); M("Slot", (.04, .045, .05), .7); M("Dark", (.03, .032, .036), .6); M("Hose", (.74, .75, .76), .6); M("Metal", (.5, .5, .52), .35, .8); M("Bezel", (.05, .06, .06), .2); M("Amber", (.80, .30, .20), .4); M("Louver", (.60, .62, .65), .4)
    w, d, r = .180, .175, .050; k = np.linspace(0, np.pi / 2, 9); hx = .120; y0, y1 = .485, .610
    def ring(y, e=0, back=0., front=0.):
        o = [(sx * (w - r) + (r - e) * np.cos(t + q), sz * (d - r) + (r - e) * np.sin(t + q)) for sx, sz, q in ((-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 3 * np.pi / 2), (1, 1, 0)) for t in k]
        o = o + [(x, d - e) for x in (hx, hx / 3, -hx / 3, -hx)]; return np.array([(x, y, z - (front if z > 0 else 0)) for x, z in o])
    low = [ring(y, e) for y, e in ((.052, .030), (.055, .012), (.064, .004), (.075, .0), (.20, 0), (.34, 0), (y0, 0), (y1, 0), (.640, 0), (.655, .0))]
    top = np.array(low[-1]); cap = []
    for e, up in ((.003, .012), (.010, .021), (.022, .026)):       # the top slopes down to the front
        q = ring(.655, e); q[:, 1] += up + .040 * np.clip((d - .02 - q[:, 2]) / (2 * d), 0, 1); cap.append(q)
    H.skin("White", low + cap, wrap=True, sharp=35, out=(0, .3, 0), skip=lambda m: m[2] > d - .001 and abs(m[0]) < hx and y0 < m[1] < y1)
    p, t, g, uv = skin(np.stack([cap[-1], 0 * top + cap[-1].mean(0)]), wrap=True, out=(0, 0, 0)); H.put("White", turn_in(p, t, g, uv))
    H.skin("Slot", [ring(.052, .030), 0 * top + [0, .052, 0]], wrap=True, out=(0, 1, 0))
    # mouth
    z = d - .055; H.quad("Slot", (0, (y0 + y1) / 2, z), X, Y, 2 * hx, y1 - y0); m = (y0 + y1) / 2
    for v, o, l in ((X, hx, y1 - y0), (-X, hx, y1 - y0), (Y, (y1 - y0) / 2, 2 * hx), (-Y, (y1 - y0) / 2, 2 * hx)): H.quad("Slot", np.array([0, m, d - .0275]) + v * o, Z, np.cross(-v, Z), .055, l)
    H.round("Frame", (0, m, d - .001), X, Y, 2 * hx + .034, y1 - y0 + .034, .024, .008, .004, hole=.020)
    for i in range(4):
        y = y0 + .016 + i * .031; n = f"Louver{i}"; H.pivot(n, (0, y, d - .012), openAngle=.55, axis="x"); H.soft("Louver", (0, y, d - .010), (2 * hx - .008, .013, .022), .004, node=n)
    for x in (-hx / 3, hx / 3): H.box("Grey", x - .0015, x + .0015, y0, y1, d - .045, d - .035)
    H.round("Pale", (0, .415, d), X, Y, .070, .020, .009, .003, .002); t = text("SEJUK", 44, (70, 74, 80)); im = Image.new("RGB", (t.width + 30, t.height + 16), (165, 169, 176)); im.paste(t, (15, 8), t); H.picture("Merek", im, (0, .415, d + .0034), X, Y, .045, .045 * im.height / im.width)
    # control panel on the sloping top
    b = unit(np.array([[0, .040, -2 * d]]))[0]; n = np.cross(X, b); c = np.array([0, .7008, .055]) ; c[1] = np.interp(c[2], [-d + .02, d - .02], [.655 + .026 + .040, .655 + .026]) ; H.round("Grey", c - n * .001, X, b, .250, .115, .030, .005, .003); e = c + n * .0042
    H.round("Bezel", e + b * .018, X, b, .080, .036, .004, .001, .0005); H.screen("Layar", e + b * .018 + n * .0013, X, b, .070, .028, "24°C")
    for x in (-.095, -.062, .062, .095): H.round("Amber" if x > .09 else "Pale", e + b * .018 + X * x, X, b, .020, .013, .005, .0025, .001)
    for x in (-.075, -.045, -.015, .015, .045, .075): H.round("Pale", e - b * .026 + X * x, X, b, .018, .010, .004, .002, .001)
    for s in (-1, 1):                                              # handles and vents in the sides
        a, q = -Z * s, X * s * w; H.round("Pale", q + Y * .560 - Z * .01, a, Y, .095, .034, .014, .003, .002); H.round("Slot", q + Y * .558 - Z * .01 + X * s * .002, a, Y, .075, .020, .009, .0016, .0008)
        for i in range(12): H.round("Grey", q + Y * (.13 + i * .016) - Z * .035, a, Y, .130, .007, .003, .002, .001)
    for x in (-.125, .125):
        for z_ in (-.12, .12):
            H.turned("Dark", (x, .036, z_), Y, [(0, 0), (0, .010), (.018, .010)], 12); H.soft("Dark", (x, .036, z_), (.034, .030, .034), .008)
            for s in (-1, 1): H.turned("Dark", (x + s * .010, .021, z_ - .008), X * s, [(-.007, 0), (-.007, .019), (-.005, .021), (.005, .021), (.007, .019), (.007, 0)], 20)
    # hose and cord
    o = [(.165, .40, -.07), (.215, .395, -.07), (.262, .35, -.07), (.285, .27, -.07), (.310, .18, -.07), (.365, .125, -.07), (.43, .115, -.07)]; H.turned("Pale", (.176, .40, -.07), X, [(0, .070), (.012, .068), (.014, .056)], 32); H.coil("Hose", o, .052, 34, .0045); H.turned("Pale", (.425, .115, -.07), X, [(0, .054), (.0, .063), (.045, .063), (.045, .056), (.01, .054)], 32); H.turned("Slot", (.43, .115, -.07), X, [(0.02, .055), (.02, 0)], 24)
    H.bent("Dark", [(-.10, .10, -.17), (-.11, .07, -.215), (-.15, .010, -.25), (-.23, .005, -.24), (-.29, .005, -.16), (-.30, .005, -.06), (-.315, .009, .0)], .0045, 8); H.plug((-.315, .012, .0), unit(np.array([[-.1, 0, 1.]]))[0])
    remote(H, (-.30, 0, .24), -.5)
    H.save(out, dict(name="ac-portable", kind="furniture", size=[.80, .73, .52], blocks=[[-.19, .19, -.19, .19, .72], [.19, .48, -.14, 0, .45]], use=dict(on="Nyalakan AC", off="Matikan AC"), pace=2.5, stand=[.75, 0, .5]), .15)


# ---------------------------------------------------------------- fans

def daun(n=256):
    """Blue plastic with fine ribs that run out from the hub."""
    x = np.mgrid[:n, :n][1] / n; s = .5 + .5 * np.cos(x * 2 * np.pi * 15); c = np.array([120, 178, 208.]) * (.80 + .22 * s ** .5)[..., None]; return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))


def kepala(H, cy, z, R, rim, hub, brand):
    """Motor, cage and blades. They turn from side to side about (0, z)."""
    M = H.M; M("Blade", image=daun(), rough=.3, double=True); M("Wire", (.66, .68, .69), .35, .4); n = "Head"; H.pivot(n, (0, cy, z)); zc = z + .135; c = np.array([0, cy, zc])
    # motor: a box with round edges that gets narrower to the back, slots in its back
    k = np.linspace(0, 2 * np.pi, 49); sq = np.stack([np.sign(np.cos(k)) * np.abs(np.cos(k)) ** .62, np.sign(np.sin(k)) * np.abs(np.sin(k)) ** .62], 1); at = lambda s, dz: np.stack([sq[:, 0] * s, cy + sq[:, 1] * s, 0 * k + z + dz], 1)
    H.skin("White", [at(s, dz) for s, dz in ((.0, .085), (.040, .085), (.052, .080), (.058, .070), (.060, .02), (.057, -.060), (.053, -.078), (.044, -.086), (0, -.088))], n, sharp=50, out=(0, cy, z)); H.turned("Pale", (0, cy, z + .08), Z, [(0, .030), (.045, .022), (.045, 0)], 20, n)
    for i in range(9):
        for j in (-1, 1): H.soft("Dark", (-.032 + i * .008, cy + j * .017, z - .0862), (.0035, .022, .004), .001, node=n)
    H.turned("Rim", (0, cy + .058, z - .035), Y, [(0, .008), (.020, .007), (.020, .0115), (.032, .0115), (.035, .009), (.035, 0)], 18, n)
    q = cy + .058; H.bent("White", [(0, q - .004, z + .070), (0, q + .020, z + .070), (0, q + .036, z + .060), (0, q + .040, z + .035), (0, q + .038, z + .012), (0, q + .026, z + .004)], .0075, 10, n, step=.008)
    H.soft("White", (0, cy - .070, z), (.044, .050, .058), .010, node=n)
    # cage: two bowls that meet in the rim
    circ = lambda mat, r, dz, t, s=64: H.put(mat, lathe([(dz + t * np.cos(a), r + t * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 7)[::-1]], f(c)[0], f(Z)[0], s, 80), node=n)
    circ("Rim", R, .004, .0058, 80); circ("Rim", R, -.007, .0050, 80); r = np.r_[np.linspace(.055, R * .75, 4), R * .90, R * .975, R]; bowl = lambda r, far: far * np.clip(1 - ((r - .05) / (R - .05)) ** 3.4, 0, 1)
    for i in range(72):
        a = 2 * np.pi * i / 72; H.bent("Wire", np.stack([r * np.sin(a), cy + r * np.cos(a), zc + bowl(r, .072)], 1), .0012, 4, n, step=.05)
        if i % 3: H.bent("Wire", np.stack([r * np.sin(a), cy + r * np.cos(a), zc - bowl(r, .062)], 1), .0012, 4, n, step=.05)
    for s, g in ((1, .072), (-1, .062)):
        circ("Wire", R * .72, s * bowl(R * .72, g), .0019); circ("Wire", .056, s * g, .0024, 32)
    for i in range(6):
        a = i * np.pi / 3; e = c + R * np.array([np.sin(a), np.cos(a), 0]); H.soft("Rim", e, (.024 if i % 3 == 0 else .016, .014 if i % 3 == 0 else .020, .022), .003, node=n)
    H.turned("Hub", c + Z * .072, Z, [(-.004, .058), (.006, .062), (.012, .060), (.016, .050), (.018, .030), (.0185, 0)], 44, n)
    if brand:
        t = text(brand, 80, (120, 128, 134)); im = Image.new("RGB", (t.width + 24, t.height + 24), (226, 229, 230)); im.paste(t, (12, 12), t); H.picture("Merek", im, c + Z * .0908, X, Y, .050, .050 * im.height / im.width, node=n)
    H.pivot("Blades", c, n, spin=26); n = "Blades"; H.turned("Hub", c, Z, [(-.040, 0), (-.040, .040), (.018, .043), (.030, .036), (.034, 0)], 28, n)
    for i in range(3):                                              # broad petals
        rows, T = [], np.linspace(0, 1, 15)
        for t in T:
            q = .034 + (R - .056) * t; half = (.34 + .42 * np.sin(np.pi * min(t * .70 + .10, 1)) ** 1.1) * np.sqrt(max(1 - max(t - .62, 0) ** 2 / .150, .02)); a = np.linspace(-half, half, 13) + .34 * t + i * 2 * np.pi / 3
            rows.append(f(np.stack([q * np.sin(a), cy + q * np.cos(a), zc + np.linspace(-1, 1, 13) * (.030 - .012 * t) - .012 * np.linspace(-1, 1, 13) ** 2], 1)))
        m = loft(rows); m.uv = np.stack(np.meshgrid(np.linspace(.03, .97, 13), T * .94 + .03), -1).reshape(-1, 2); H.put("Blade", m, node=n)
    return zc


def bahan(H, rim, hub):
    M = H.M; M("White", (.80, .81, .80), .35, coat=.3); M("Pale", (.62, .65, .67), .4); M("Dark", (.05, .055, .06), .55); M("Rim", rim, .35, coat=.2); M("Hub", hub, .3, coat=.3); M("Teal", (.20, .42, .47), .4, coat=.2); M("Metal", (.55, .55, .56), .3, .85)


def kipas_berdiri(out):
    H = Cold(); bahan(H, (.62, .66, .70), (.78, .80, .81)); R, cy = .235, .985
    H.turned("White", (0, 0, 0), Y, [(.006, 0), (.006, .188), (.012, .196), (.022, .197), (.032, .190), (.044, .150), (.054, .090), (.064, .050), (.082, .034), (.084, .028), (.10, .026)], 64)
    for i in range(4): H.turned("Teal", (.15 * np.sin(i * np.pi / 2 + .78), 0, .15 * np.cos(i * np.pi / 2 + .78)), Y, [(0, 0), (0, .014), (.008, .014)], 14)
    H.turned("White", (0, 0, 0), Y, [(y, .024) for y in np.linspace(.09, .41, 12)] + [(.44, .018), (.50, .0175), (.56, .0175)], 28); H.turned("Teal", (0, 0, 0), Y, [(.372, .0), (.372, .030), (.378, .032), (.436, .031), (.442, .026), (.442, 0)], 32)
    y = np.array([.500, .512, .53, .60, .68, .74, .80, .86, .895]); w = np.array([.020, .032, .037, .043, .045, .043, .036, .028, .024]); k = np.linspace(0, 2 * np.pi, 41); sq = np.sign(np.cos(k)) * np.abs(np.cos(k)) ** .7, np.sign(np.sin(k)) * np.abs(np.sin(k)) ** .7
    H.skin("White", [np.stack([sq[0] * a, 0 * k + h, sq[1] * a * .85], 1) for h, a in zip(y, w)], sharp=50, out=(0, .7, 0))
    H.round("Teal", (0, .655, .0368), X, Y, .046, .115, .021, .004, .002); 
    for h in (.632, .682): H.turned("White", (0, h, .040), Z, [(0, .013), (.007, .012), (.009, .009), (.009, 0)], 24)
    H.round("Dark", (0, .657, .0405), X, Y, .018, .008, .002, .001, .0005)
    kepala(H, cy, 0, R, None, None, "SEJUK")
    H.bent("Dark", [(-.03, .53, -.02), (-.045, .44, -.05), (-.075, .22, -.10), (-.14, .05, -.17), (-.21, .005, -.20), (-.30, .005, -.14), (-.32, .005, -.02), (-.30, .009, .06)], .0042, 8); H.plug((-.30, .012, .06), unit(np.array([[.15, 0, 1.]]))[0])
    H.save(out, dict(name="kipas-berdiri", kind="furniture", size=[.55, 1.23, .5], blocks=[[-.19, .19, -.19, .19, 1.2]], use=dict(on="Nyalakan", off="Matikan"), swing=.7, stand=[.75, 0, .5]), .25)


def kipas_meja(out):
    H = Cold(); teal = (.16, .40, .43); bahan(H, teal, (.30, .58, .58)); R, cy, z = .205, .420, -.045; k = np.linspace(0, 2 * np.pi, 49); sq = np.stack([np.sign(np.cos(k)) * np.abs(np.cos(k)) ** .55, np.sign(np.sin(k)) * np.abs(np.sin(k)) ** .55], 1)
    at = lambda y, a, b, c=0.: np.stack([sq[:, 0] * a, 0 * k + y, sq[:, 1] * b + c], 1)
    H.skin("Teal", [at(.004, 0, 0), at(.004, .118, .140), at(.007, .124, .147), at(.022, .124, .147)], sharp=40, out=(0, .05, 0)); 
    H.skin("White", [at(.022, .127, .150), at(.030, .127, .150), at(.040, .122, .145), at(.054, .100, .118, -.008), at(.066, .066, .072, -.036), at(.082, .045, .046, -.045), at(.13, .036, .036, -.045), at(.26, .027, .028, -.045), at(.335, .024, .026, -.045)], sharp=45, out=(0, .05, -.03))
    # button plate on the sloping front
    b = unit(np.array([[0, .014, -.024]]))[0]; n = np.cross(X, b); c = np.array([0, .0475, .1225]); H.round("Teal", c - n * .003, X, b, .125, .034, .008, .0065, .002)
    for i, x in enumerate((-.042, -.014, .014, .042)): H.round(("White", "White", "Pale", "Dark")[i], c + n * .003 + X * x, X, b, .017, .021, .008, .006, .003)
    kepala(H, cy, z, R, None, None, None)
    H.bent("Dark", [(.10, .016, -.12), (.15, .012, -.17), (.21, .005, -.17), (.27, .005, -.10), (.30, .009, -.02)], .0042, 8); H.plug((.30, .012, -.02), unit(np.array([[.2, 0, 1.]]))[0])
    H.save(out, dict(name="kipas-meja", kind="furniture", size=[.48, .63, .4], blocks=[[-.13, .13, -.15, .15, .6]], use=dict(on="Nyalakan", off="Matikan"), swing=.7, table=.45, stand=[.7, 0, .5]), .2)


def kipas_dinding(out):
    H = Cold(); bahan(H, (.52, .60, .70), (.66, .72, .78)); R, cy, z = .220, .30, .175; k = np.linspace(0, 2 * np.pi, 41); sq = np.stack([np.sign(np.cos(k)) * np.abs(np.cos(k)) ** .6, np.sign(np.sin(k)) * np.abs(np.sin(k)) ** .6], 1)
    # the box on the wall, narrower towards the top, and the arm that carries the motor
    y = np.array([.0, .003, .012, .03, .10, .20, .27, .285, .289]); w = np.array([.034, .046, .053, .057, .058, .050, .044, .038, .030]); d = np.array([.034, .046, .054, .058, .060, .055, .050, .042, .034])
    q = np.linspace(-1, 1, 25); H.skin("White", [np.stack([q * a, 0 * q + h, b * np.clip(1 - np.abs(q) ** 5, 0, 1) ** .4], 1) for h, a, b in zip(y, w, d)], sharp=50, out=(0, .15, -.01))
    for i, s in ((0, 0), (-1, 0)):
        e = np.stack([q * w[i], 0 * q + y[i], d[i] * np.clip(1 - np.abs(q) ** 5, 0, 1) ** .4], 1); H.skin("White", [e, e * [1, 1, 0]], out=(0, .15, .01))
    H.bent("White", [(0, .215, .045), (0, .222, .09), (0, .226, .14), (0, .232, .175)], [.024, .022, .021, .020], 16, step=.015)
    H.round("Teal", (0, .075, .0585), X, Y, .078, .100, .020, .004, .002); H.turned("White", (0, .075, .062), Z, [(0, .026), (.010, .024), (.014, .021), (.014, 0)], 32); H.soft("Pale", (0, .075, .078), (.007, .042, .010), .002)
    ft = ImageFont.truetype(FONT, 60); im = Image.new("RGB", (400, 90), (84, 140, 150)); ImageDraw.Draw(im).text((200, 45), "0 1 2 3", (240, 245, 245), ft, anchor="mm"); H.picture("Angka", im, (0, .113, .0626), X, Y, .056, .0126)
    for x, l in ((-.022, .13), (.024, .17)):
        H.bent("Dark", [(x, .006, .040), (x, -l / 2, .040), (x, -l, .040)], .0012, 6, step=.03); H.turned("White", (x, -l, .040), -Y, [(0, .003), (.006, .006), (.030, .0085), (.034, .007), (.034, 0)], 16)
    H.bent("Dark", [(.03, .02, .015), (.05, -.01, .008), (.055, -.10, .006), (.055, -.32, .006)], .0040, 8)
    kepala(H, cy, z, R, None, None, None)
    H.save(out, dict(name="kipas-dinding", kind="furniture", size=[.48, .75, .45], blocks=[], hang="dinding", high=1.75, use=dict(on="Nyalakan", off="Matikan"), swing=.6, stand=[.2, 0, 1.0]), .2)


ALL = {"ac-dinding": dinding, "blower-ac": blower, "ac-plafon": kaset, "ac-portable": portable, "remote-ac": remote_ac, "kipas-berdiri": kipas_berdiri, "kipas-meja": kipas_meja, "kipas-dinding": kipas_dinding}
if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](f"{sys.argv[1]}/{n}.glb")
