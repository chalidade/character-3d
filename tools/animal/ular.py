"""Snakes: a giant python, a crowned naga, a cobra. python3 ular.py out-folder [name...] [--no-anim]

Decimetres; the GLB is in metres. At rest the snake lies stretched out along z, head joint at z = 0, mouth agape; every pose is a curve
through space that the bones are laid along. s: distance from the head joint towards the tail. th: angle round the body from the back, belly at pi."""
import sys
from pathlib import Path
import numpy as np
import trimesh
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot

sys.path.insert(0, str(Path(__file__).parent.parent / "character"))
from glb import GLB
from sculpt import ball, solid
from tailor import Piece, ease, join, smin, tidy, tube, unit, waves
from kucing import mirror, rods

A = np.array; tau = 2 * np.pi; FPS = 20
hexa = lambda s: A([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 1.0
mix = lambda a, b, k: a * (1 - np.asarray(k)[..., None]) + b * np.asarray(k)[..., None]
bump = lambda x, c, w: np.exp(-((x - c) / w) ** 2)


def lathe(prof, c, tilt=0, n=28, squash=1.):
    """prof: (height, radius); tilt: degrees the axis leans back."""
    t = np.linspace(0, tau, n, endpoint=False); v = A([[r * np.sin(k), y, r * np.cos(k) * squash] for y, r in prof for k in t]); m = len(prof); i = np.arange(m * n).reshape(m, n); a, b, d, e = (x.ravel() for x in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); f = np.vstack([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])
    return Rot.from_euler("x", -tilt, degrees=True).apply(v) + c, f


def leaf(base, way, out, l, w, curl=.25, n=9, lobes=0.):
    """A pointed, ridged leaf from `base` along `way`, its face towards `out`, the tip curling that way."""
    base, d, o = A(base, float), unit(A(way, float)), A(out, float); o = unit(o - d * (o @ d)); a = np.cross(d, o); t = np.linspace(0, 1, n); c = base + d * (t * l)[:, None] + o * (curl * l * t ** 2.2)[:, None]; r = w * np.interp(t, [0, .15, .4, .7, 1], [.45, .85, 1., .62, .02]) * (1 + lobes * np.sin(t * 5 * np.pi)); rim = c[:, None] + a * (np.linspace(-1, 1, 3)[None, :, None] * r[:, None, None])
    f_ = rim + o * (A([0, .32, 0])[None, :, None] * r[:, None, None]); b_ = rim - o * (A([.0, .20, .0])[None, :, None] * r[:, None, None]) - o * .02 * w; v = np.vstack([f_.reshape(-1, 3), b_.reshape(-1, 3)]); i = np.arange(3 * n).reshape(n, 3); p, q, s, u = (k.ravel() for k in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); f = np.vstack([np.stack([p, q, s], 1), np.stack([p, s, u], 1)]); K = 3 * n
    side = np.vstack([[(i[j, 0], i[j + 1, 0], i[j + 1, 0] + K), (i[j, 0], i[j + 1, 0] + K, i[j, 0] + K), (i[j, 2], i[j + 1, 2] + K, i[j + 1, 2]), (i[j, 2], i[j, 2] + K, i[j + 1, 2] + K)] for j in range(n - 1)]); f = np.vstack([f, f[:, ::-1] + K, side]); return (v, f) if trimesh.Trimesh(v, f, process=False).volume > 0 else (v, f[:, ::-1])


class Snake:
    scale = 1.; N = 38; open0 = 26.; hl = 4.4; lift = 14.; tris = 26000; step = .046; eye_r = .040; slit = (.16, .74); tail_up = 0.; around = 42; belly_at = .70; teeth = "python"; mouth = 2.; hiss = 0.; plate = .75; fat = 1.18; big = 1.35; tiny = 1.; grid = (620, 56)

    # --- form
    def prepare(self):
        self.L = L = self.shape[-1][0]; s, w, h = A(self.shape, float).T * A([[1.], [self.fat], [self.fat]]); self.w_, self.h_ = PchipInterpolator(s, w), PchipInterpolator(s, h); self.d = d = L / self.N; self.fore = max(3, round(self.neck_s / d)); self.sb = self.fore * d; nb = self.N - self.fore
        n = ["Hips"] + [f"Spine{i}" for i in range(1, self.fore - 1)] + ["Neck"] + [f"Tail{i}" for i in range(nb)] + ["Head", "Jaw", "Tongue"]; self.names, self.J = n, {k: i for i, k in enumerate(n)}
        self.seg = lambda k: k if k >= 0 else self.fore - 1 - k                      # the bone of the k-th stretch, counted from the root towards the head
        par = [-1] + list(range(self.fore - 1)) + [0] + [self.fore + i for i in range(nb - 1)] + [self.fore - 1, self.J["Head"], self.J["Head"]]; self.parent = par; at = lambda s: A([0, self.lift, -s]); self.hinge = self.on_head((0, *self.corner)); self.root_t = self.on_head((0, self.corner[0] - .03, .42))
        self.heads = A([at(self.sb - k * d) for k in range(self.fore)] + [at(self.sb + k * d) for k in range(nb)] + [at(0), self.hinge, self.root_t]); g = np.linspace(0, L, 900); self.scale_run = np.r_[0, np.cumsum(np.diff(g) / np.maximum(self.girth(g[1:]) / self.around, .012))]; self.g_ = g

    girth = lambda self, s: np.pi * (3 * (self.w_(s) + self.h_(s)) - np.sqrt((3 * self.w_(s) + self.h_(s)) * (self.w_(s) + 3 * self.h_(s)))) * .5 * 2 / 2
    on_head = lambda self, p: A(p, float) * self.hl + [0, self.lift, 0]

    def section(self, s, th, lift=0.):
        """A place on the body."""
        s, th = np.broadcast_arrays(A(s, float), A(th, float)); w, h = self.w_(s) + lift, self.h_(s) + lift; c = np.cos(th); k = np.where(c < 0, .84, 1.); return np.stack([w * np.sin(th) * (1 + .06 * np.sin(th) ** 2 * (c < 0)), self.lift + h * k * c, -s], -1)

    def trunk(self):
        m, n = self.grid; s = np.r_[np.linspace(-.15, self.L - .25, m), np.linspace(self.L - .22, self.L, 6)]; th = np.linspace(0, tau, n, endpoint=False); S, T = np.meshgrid(s, th, indexing="ij"); v = self.section(np.maximum(S, 0), T, -.012 * (S < .3)); v[..., 2] = -S; k = np.sqrt(np.clip((self.L - S) / .25, 0, 1)); v[..., 0] *= k; v[..., 1] = self.lift + (v[..., 1] - self.lift) * k; v = v.reshape(-1, 3); i = np.arange(len(s) * n).reshape(-1, n)
        a, b, c, d = (x.ravel() for x in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); f = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); return v, f if trimesh.Trimesh(v, f, process=False).volume > 0 else f[:, ::-1]

    def jaw_turn(self, p, deg):
        return (p - self.hinge) @ Rot.from_euler("x", deg, degrees=True).as_matrix().T + self.hinge

    def field(self, p):
        q = mirror(p); u = (q - [0, self.lift, 0]) / self.hl; lip = self.lip(u[..., 2]); U = self.forms(u, self.upper); U = np.maximum(U, np.minimum(lip - u[..., 1], u[..., 2] - self.corner[1])); v = (self.jaw_turn(q, -self.open0) - [0, self.lift, 0]) / self.hl; D = np.maximum(self.forms(v, self.lower), v[..., 1] - self.lip(v[..., 2]) + .004); d = smin(U, D, .035)
        s = np.clip(-(p[..., 2]), 0, 3); w, h = self.w_(s), self.h_(s); y = p[..., 1] - self.lift; h = np.where(y < 0, h * .84, h); n = (np.hypot(p[..., 0] / w, y / h) - 1) * np.minimum(w, h); n = np.maximum(n, np.abs(p[..., 2] + .3) - .55); e = np.linalg.norm(q - self.EYE, axis=-1) - self.ER * 1.02
        return -smin(-smin(d * self.hl, n, .45), e, .10)

    def forms(self, u, l):
        d = None
        for kind, *a, k in l: e = ball(u, *a) if kind == "b" else rods(u, *a); d = e if d is None else smin(d, e, k)
        return d

    # --- weights
    def along(self, v):
        """Weights by the place along the body."""
        x = np.clip((self.sb + v[:, 2]) / self.d - .5, -(self.N - self.fore) + 0., self.fore - .5); i = np.floor(x).astype(int); g = ease(x - i, .05, .95); w = np.zeros((len(v), len(self.names))); lo = A([self.seg(k) for k in range(-(self.N - self.fore), self.fore)] + [self.J["Head"]]); o = self.N - self.fore; r = np.arange(len(v)); w[r, lo[np.clip(i + o, 0, self.N)]] += 1 - g; w[r, lo[np.clip(i + 1 + o, 0, self.N)]] += g; return w

    def only(self, n, v): return np.tile(np.eye(len(self.names))[self.J[n]], (len(v), 1))

    def jawed(self, v):
        """Of the skin round the head: how much of it goes with the lower jaw."""
        a = self.along(v); hd = ease(v[:, 2], -.02 * self.hl, .14 * self.hl)[:, None]; w = a * (1 - hd) + self.only("Head", v) * hd; u = (v - self.hinge); ang = np.degrees(np.arctan2(-u[:, 1], u[:, 2])); k = ease(ang, self.open0 * .30, self.open0 * .70) * ease(u[:, 2], -.10 * self.hl, .07 * self.hl) * (1 - ease(ang, 115, 175)); k = np.where(u[:, 2] > .16 * self.hl, (ang > self.open0 * .5) * 1., k)[:, None]; return w * (1 - k) + self.only("Jaw", v) * k

    # --- skin
    def cells(self, P):
        """Scales in slanting rows. Returns the place of the scale's middle (s, th), how far from its edge, and where on it from front to back."""
        s = np.clip(-P[..., 2], 0, self.L); th = np.arctan2(P[..., 0] / self.w_(s), (P[..., 1] - self.lift) / self.h_(s)); a = th / tau * self.around; b = np.interp(s, self.g_, self.scale_run) * .62; p, q = a + b, a - b; fp, fq = p - np.round(p), q - np.round(q); da, db = (fp + fq) / 2, (fp - fq) / 2; edge = 1 - 2 * np.maximum(np.abs(fp), np.abs(fq))
        return s - db / .62 * self.girth(s) / self.around, (a - da) / self.around * tau, edge, db, s, th

    def body_paint(self, P, N):
        sc, tc, edge, back, s, th = self.cells(P); col = self.pattern(sc, tc, P); at = np.abs(th); e = ease(edge, .0, .30); col = col * (.50 + .55 * e + .16 * back)[..., None]; r = self.girth(s) / self.around; h = .055 * r * (1 - (1 - np.clip(edge, 0, 1)) ** 2.5) + .10 * r * back
        run = np.interp(s, self.g_, self.scale_run) * self.around / tau / self.around / self.plate; k = run - np.floor(run); lim = self.belly_at * np.pi + .05 * np.sin(run * tau); b = ease(at, lim - .03, lim + .03); seam = np.exp(-((k - .5) / .07) ** 2); bc = self.belly(s, at, P) * (.93 + .14 * k)[..., None] * (1 - .42 * seam)[..., None]; self.edge = edge
        return mix(self.gild(col, edge, sc, tc), bc, b), h * (1 - b) + b * (.05 * r * 6 * (np.abs(k - .5) * .5) + .0)

    def gild(self, col, edge, s, th): return col
    def belly(self, s, at, P): return np.broadcast_to(hexa(self.cream), P.shape) * (1 + .06 * waves(P, (.5,) * 3, 4))[..., None]

    def head_paint(self, P, N):
        if not hasattr(self, "dots"): m = trimesh.Trimesh(self.hv, self.hf, process=False); q, _ = trimesh.sample.sample_surface_even(m, 1500, seed=2); self.dots = cKDTree(np.vstack([q, q * [-1, 1, 1]]))
        d, i = self.dots.query(P.reshape(-1, 3), 2, workers=-1); size = .036 * self.hl; edge = np.clip((d[:, 1] - d[:, 0]) / size, 0, 1).reshape(P.shape[:-1]); mid = self.dots.data[i[:, 0]].reshape(P.shape); u = (mirror(P) - [0, self.lift, 0]) / self.hl; um = (mirror(mid) - [0, self.lift, 0]) / self.hl
        c = self.head_pattern(um, u, P, N); c = c * (.62 + .42 * ease(edge, 0, .45))[..., None]; v = (self.jaw_turn(mirror(P), -self.open0) - [0, self.lift, 0]) / self.hl; ang = np.degrees(np.arctan2(self.hinge[1] - P[..., 1], P[..., 2] - self.hinge[2])); lowj = ang > self.open0 / 2; inU, inD = self.forms(u, self.upper), self.forms(v, self.lower)
        ins = np.where(lowj, ease(-inD, .010, .018) * ease(v[..., 1] - self.lip(v[..., 2]), -.05, -.02), ease(-inU, .010, .018) * ease(self.lip(u[..., 2]) - u[..., 1], -.05, -.02)) * (u[..., 2] > self.corner[1] - .03); deep = ease(u[..., 2], self.corner[1] - .02, .55)[..., None]; flesh = mix(hexa("4a1014"), hexa("d8807c"), deep[..., 0]) * (1 + .08 * np.sin(u[..., 2] * 120))[..., None]; c = mix(c, flesh, ins)
        e = np.linalg.norm(mirror(P) - self.EYE, axis=-1); c = c * (1 - .75 * (1 - ease(e, self.ER * 1.05, self.ER * 1.45)))[..., None]; no = np.exp(-(np.linalg.norm((u - self.nostril) / A([.02, .014, .022]), axis=-1)) ** 4); c = c * (1 - .85 * no)[..., None]
        z = ease(-P[..., 2], -.12 * self.hl, .02 * self.hl); body, hb = self.body_paint(np.stack([P[..., 0], P[..., 1], np.minimum(P[..., 2], -.001)], -1), N); return mix(c, body, z), .03 * ease(edge, 0, .6) * (1 - ins) * (1 - z) + hb * z

    def eyes(self, P, N):
        d = mirror(P) - self.EYE; d = unit(d); side = unit(np.cross([0, 1., 0], self.GAZE)); up = np.cross(self.GAZE, side); a, b, f = d @ side, d @ up, d @ self.GAZE; r = np.where(f > 0, np.hypot(a, b), 2); lo, hi = hexa(self.iris[0]), hexa(self.iris[1]); c = mix(np.broadcast_to(hi, P.shape), np.broadcast_to(lo, P.shape), ease(r, .35, .85)) * (1 + .16 * np.sin(np.arctan2(b, a) * 34))[..., None]; w, t = self.slit; c = c * ease(np.abs(a) / w + (np.abs(b) / t) ** 2, .75, 1.05)[..., None]; c = c * (1 - ease(r, .86, .97))[..., None] + .01
        return mix(c, np.ones(3) * .97, .9 * (1 - ease(np.hypot(a * np.sign(P[..., 0]) - .30, b - .36), .07, .13))), 0 * a

    # --- parts
    def add(self, name, parts, colour, w, rough=.5, metal=0., paint=None, size=512):
        v, f = join(*parts) if isinstance(parts, list) else parts; Piece(name, v, f, w(v) if callable(w) else self.only(w, v), paint, size, rough, thick=0, colour=colour).sew(self.g, self.world)
        if metal: self.g.g["materials"][-1]["pbrMetallicRoughness"]["metallicFactor"] = metal

    def fang(self, p, l, r, jaw=False, lean=(0, -1, -.25), sides=(1, -1)):
        """A tooth; p on the closed head, in head lengths."""
        o = []; l, r = l * self.big, r * self.big
        for s in sides:
            d = unit(A(lean, float)); q = self.on_head(p) * [s, 1, 1]; t = np.linspace(0, 1, 7)[:, None]; c = q + d * t * l + A([0, 0, -1.]) * .22 * l * t ** 2; o.append(tube(self.jaw_turn(c, self.open0) if jaw else c, r * (1 - t[:, 0] ** 1.3) + .004, 8))
        return o

    def tongue(self):
        z = self.root_t; l = .92 * self.hl; k = np.linspace(0, 1, 12); m = z + A([0, 0, 1]) * (k * l)[:, None] + [0, 0, 0]; parts = [tube(m, .10 * (1 - .35 * k), 8, flat=.45, out=np.tile([0, 1., 0], (12, 1)))]
        for s in (1, -1): t = np.linspace(0, 1, 8); c = m[-1] + np.stack([s * .34 * t ** 1.3, .06 * t, .85 * t], 1); parts.append(tube(c, .065 * (1 - .85 * t), 6, flat=.5, out=np.tile([0, 1., 0], (8, 1))))
        self.add("Lidah", parts, (.55, .03, .06), "Tongue", .35)

    def band(self, s0, s1, thick, rows=8, n=48):
        """A belt round the body between two places."""
        t = np.linspace(0, 1, rows); th = np.linspace(0, tau, n, endpoint=False); S, T = np.meshgrid(np.r_[s0, s0 + (s1 - s0) * t, s1], th, indexing="ij"); l = np.r_[-.03, thick * (.55 + .45 * np.sin(np.pi * t)), -.03]; v = self.section(S, T, l[:, None]).reshape(-1, 3); i = np.arange((rows + 2) * n).reshape(-1, n); a, b, c, d = (x.ravel() for x in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); f = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); m = trimesh.Trimesh(v, f, process=False); return v, f if (m.face_normals * (m.triangles_center - [0, self.lift, 0]) * [1, 1, 0]).sum() > 0 else f[:, ::-1]

    def gem(self, s, th, r, lift=0., flat=.55, tall=1.):
        m = trimesh.creation.icosphere(2, 1.); p, n = self.section(s, th, lift), unit(self.section(s, th, 1.) - self.section(s, th, 0.)); a = np.cross([0, 0, 1.], n); return m.vertices[:, :1] * r * a + m.vertices[:, 1:2] * r * flat * n + m.vertices[:, 2:] * r * tall * A([0, 0, 1.]) + p, m.faces

    def ornament(self): pass

    # --- poses
    def pose(self, col, ground, jaw=None, head=(0, 0, 0), tongue=0., flick=0., tail=None, wag=0., roll=0., root=None):
        """col: places (m) from the head joint down to where the body meets the ground; ground: (x, z) from there on. head: yaw, pitch (down), roll."""
        J, H, N = self.J, self.heads, len(self.names); c = A(col, float) * 10 / self.scale; g_ = A(ground, float) * 10 / self.scale; P = np.vstack([c, np.stack([g_[:, 0], 0 * g_[:, 0] + c[-1, 1], g_[:, 1]], 1)]); fl = np.r_[np.ones(len(c) - 1), 0.5, np.zeros(len(g_))]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, t[-1], 700); C = CubicSpline(t, P)(q); F = np.interp(q, t, fl); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; S = np.linspace(0, self.L, self.N * 8 + 1)
        C = np.stack([np.interp(S, a, C[:, i]) for i in range(3)], 1); F = np.interp(S, a, F); T = unit(-np.gradient(C, axis=0)); low = self.h_(S) * .84; C[:, 1] = np.maximum(C[:, 1], low); C[:, 1] = np.where(F < .02, low, C[:, 1]); flat = np.cross([0, 1., 0], T); flat = unit(flat); up_ = self.tail_up if tail is None else tail
        if up_ > 0 or wag:
            D = np.diff(C, axis=0); u = ease(S[1:], self.L - 17 / self.scale, self.L - 3 / self.scale); an = np.radians(up_) * u; l = np.linalg.norm(D, axis=1); hz = unit(D * [1, 0, 1]); tw = np.radians(wag) * ease(S[1:], self.L - 12 / self.scale, self.L); hz = np.stack([hz[:, 0] * np.cos(tw) + hz[:, 2] * np.sin(tw), 0 * tw, hz[:, 2] * np.cos(tw) - hz[:, 0] * np.sin(tw)], 1); D2 = (hz * np.cos(an)[:, None] + A([0, 1., 0]) * np.sin(an)[:, None]) * l[:, None]; k = u > 0; D[k | (tw != 0)] = D2[k | (tw != 0)]; C = np.vstack([C[:1], C[0] + np.cumsum(D, 0)])
        x = np.array([1., 0, 0]); side = unit(flat * (1 - F)[:, None] + x * F[:, None]); W, Pp = [None] * N, np.zeros((N, 3)); loc = [None] * N
        def frame(k):
            i1 = int(round((self.fore - k) * 8)); i0 = i1 - 8; tt = unit(C[max(i0, 0)] - C[i1]); sd = side[(i0 + i1) // 2]; sd = unit(sd - tt * (sd @ tt)); R = Rot.from_matrix(np.stack([sd, np.cross(tt, sd), tt], 1)); f = np.clip(F[(i0 + i1) // 2], 0, 1); return R * Rot.from_euler("z", roll * f, degrees=True)
        W[0] = frame(0); Pp[0] = C[self.fore * 8]; loc[0] = W[0]
        for k in list(range(1, self.fore)) + list(range(-1, -(self.N - self.fore) - 1, -1)): i = self.seg(k); W[i] = frame(k); p = self.parent[i]; loc[i] = W[p].inv() * W[i]; Pp[i] = Pp[p] + W[p].apply(H[i] - H[p])
        h = J["Head"]; W[h] = Rot.from_euler("YXZ", head, degrees=True); loc[h] = W[self.parent[h]].inv() * W[h]; loc[J["Jaw"]] = Rot.from_euler("x", (self.mouth if jaw is None else jaw) - self.open0, degrees=True); loc[J["Tongue"]] = Rot.from_euler("x", flick + 3, degrees=True)
        return A([r.as_quat() for r in loc]), Pp[0], self.root_t - self.heads[h] + [0, 0, -(1 - tongue) * 1.25 * self.hl]

    def coil(self, c=None, grow=0.):
        """The rings on the ground, c times the python's."""
        c = c or self.ring; p = [(0, -.18), (.12, -.42), (.33, -.51), (.54, -.42), (.645, -.16)]; an = np.arange(18, 900, 24); ro = np.interp(an, [0, 90, 180, 270, 360, 450, 540, 630, 720, 900], [.66, .70, .74, .88, 1.02, 1.05, 1.08, 1.22, 1.38, 1.75]) + grow; p += [(r * np.cos(np.radians(k)), r * np.sin(np.radians(k))) for k, r in zip(an, ro)]; return A(p) * c

    def wave(self, z0, ph, lam, amp, n=60):
        """The track of a crawling snake: x over z, from z0 backwards."""
        z = z0 - np.linspace(.0, self.L * .1 * self.scale * 1.05, n) - .12; return np.stack([amp * ease(z0 - z, .0, 1.0) * np.sin(tau * (z / lam + ph)), z], 1)

    def clips(self, only=True):
        g = self.g; sc = self.scale * self.tiny; J = self.J; wanted = lambda n: only is True or n in only
        def emit(name, fr, **x):
            q = A([f[0] for f in fr])
            for i in range(1, len(q)): q[i] = np.where((q[i] * q[i - 1]).sum(1)[:, None] < 0, -q[i], q[i])
            g.animation(name, np.arange(len(q)) / FPS, q, A([f[1] for f in fr]) * .1 * sc, dict(duration=round((len(q) - 1) / FPS, 3), **x), {J["Tongue"]: A([f[2] for f in fr]) * .1 * sc}); print(f"  {name:8s}{(len(q) - 1) / FPS:.2f}s", x)
        def loop(name, T, f, **x): n = round(T * FPS); wanted(name) and emit(name, [f(i / n % 1) for i in range(n + 1)], loop=True, **x)
        def once(name, T, f, **x): n = round(T * FPS); wanted(name) and emit(name, [f(min(i / FPS, T)) for i in range(n + 1)], **x)
        up, out, low, dead = (A(self.stand[k], float) for k in ("up", "strike", "low", "dead")); ring = self.coil(); bow = self.bow
        def blend(k, a=up, b=low): return a * (1 - k) + b * k
        def sway(c, x=0., y=0., z=0.): k = np.linspace(1, 0, len(c))[:, None] ** 1.4; return c + A([x, y, z]) * k
        tongue = lambda t: sum(bump(t, c, .035) * (1 + .15 * np.sin(t * 260)) for c in self.licks)
        def idle(t): a = tau * t; return self.pose(sway(up, .05 * np.sin(a) * self.sway, .015 * np.sin(2 * a), .025 * np.sin(2 * a + .7)), ring, self.mouth + 5 * tongue(t) + self.hiss * np.sin(2 * a), (9 * np.sin(a + .5) + 6 * np.sin(2 * a), bow + 3 * np.sin(2 * a), 3 * np.sin(a)), tongue(t), 14 * np.sin(t * 190), wag=18 * np.sin(2 * a) if self.tail_up else 10 * np.sin(a))
        loop("Idle", 6., idle)
        def crawl(v, lam, amp): 
            c0 = A(self.stand["go"], float)
            def f(t): c = c0.copy(); c[:, 0] += .10 * amp / .3 * np.sin(tau * t + 1.2) * np.linspace(1, .0, len(c)); return self.pose(c, self.wave(c0[-1, 2], t, lam, amp), self.mouth * .6, (7 * np.sin(tau * t + 1.8), self.gobow, 0), wag=8 * np.sin(tau * t))
            return f
        v, lam, amp = self.walk; loop("Walk", lam / v, crawl(v, lam, amp), speed=round(v * self.tiny, 3)); v, lam, amp = self.run; loop("Run", lam / v, crawl(v, lam, amp), speed=round(v * self.tiny, 3))
        rest = lambda k, t=0.: self.pose(sway(blend(k), 0, .008 * np.sin(tau * 2 * t), 0), ring, self.mouth * (1 - k), (6 * np.sin(tau * t) * k, bow * (1 - k) + 2 * k, 0), .8 * tongue(t) * k if t else 0, 14 * np.sin(t * 190), wag=6 * np.sin(tau * t))
        once("SitDown", 1.3, lambda t: rest(ease(t, .05, 1.25))); loop("SitIdle", 6., lambda t: rest(1, t), floor=True, back=0, seat=.05); once("StandUp", 1.1, lambda t: rest(1 - ease(t, .05, 1.05)))
        def bite(t): b = ease(t, 0, .26) * (1 - ease(t, .30, .40)); s = ease(t, .30, .43) * (1 - ease(t, .56, 1.05)); c = sway(blend(s, up, out), 0, .04 * b, -.16 * b * self.ring); return self.pose(c, ring, self.mouth + (58 - self.mouth) * ease(t, .20, .40) * (1 - ease(t, .47, .54)), (0, bow - 16 * b + (6 - bow) * s, 0))
        once("Punch", 1.15, bite, hit=.43)
        def hurt(t): b = ease(t, 0, .12) * (1 - ease(t, .25, .75)); return self.pose(sway(up, .16 * b * np.sin(t * 16), -.06 * b, -.26 * b), ring, self.mouth + 22 * b, (22 * b, bow - 26 * b, 14 * b))
        once("HitReact", .8, hurt)
        fallen = lambda k, y=0.: self.pose(blend(k, up, dead) + [0, 0, 0], ring, self.mouth + 14 * k, (28 * k, bow * (1 - k) + 2 * k, 60 * k), .55 * k, 6, roll=60 * k, tail=self.tail_up * (1 - k))
        once("Fall", 1.2, lambda t: fallen(ease(t, .1, .85) * (1 - .04 * bump(t, .95, .06)))); once("GetUp", 1.5, lambda t: fallen(1 - ease(t, .1, 1.4)))
        def dance(t): a = tau * t; return self.pose(sway(up, .22 * np.sin(a) * self.sway, .03 * np.cos(2 * a), .04 * np.sin(2 * a)), ring, self.mouth, (-16 * np.sin(a), bow + 5 * np.cos(2 * a), -12 * np.sin(a)), tongue(t), 14 * np.sin(t * 190), wag=22 * np.sin(a))
        once("Dance", 6.4, lambda t: dance(0) if t < 0 else self.pose_mix(ease(t, 0, .5) * (1 - ease(t, 5.9, 6.4)), lambda k: self.dancing(k, t / 2.6, up, ring, bow, sway, tongue)))

    pose_mix = staticmethod(lambda k, f: f(k))
    def dancing(self, k, t, up, ring, bow, sway, tongue):
        a = tau * t; return self.pose(sway(up, .24 * np.sin(a) * k * self.reach_, .03 * np.cos(2 * a) * k, .05 * np.sin(2 * a) * k), ring, self.mouth, (-14 * np.sin(a) * k, bow + 5 * np.sin(2 * a) * k, -14 * np.sin(a) * k), 0, 0, wag=22 * np.sin(a) * k)
    sway = 1.; reach_ = 1.; licks = (.22, .30, .74)

    def build(self, path, anim=True):
        self.EYE = self.on_head(self.eye); self.ER = self.eye_r * self.hl; self.GAZE = unit(A(self.gaze, float)); self.hinge = self.on_head((0, *self.corner)); self.prepare(); self.g = g = GLB(); self.world = world = lambda p: p * .1 * self.scale * self.tiny; g.skeleton(self.names, self.parent, world(self.heads))
        jaw = lambda p, w: {"mouthOpen": (world((self.jaw_turn(p, 16) - p) * w[:, [self.J["Jaw"]]]), 0 * p)}
        def skin(name, v, f, w, paint, size): p = Piece(name, v, f, w, paint, size, self.gloss, thick=0, fine=.2); mat = g.material(name, g.texture(p.pic, quality=90), rough=self.gloss, normal=g.texture(p.bump, quality=88), nscale=1.); g.mesh(name, world(p.v), p.uv, [(tuple(a), tuple(b)) for a, b in zip(p.vm[p.t], p.t)], p.w, mat, p.n, jaw(p.v, p.w) if name == "Head skin" else None)
        v, f = self.trunk(); skin("Skin", v, f, self.along(v), self.body_paint, 2048)
        hw = max(self.w_(0) * 1.2, .45 * self.hl); v, f = solid(self.field, [-hw, self.lift - .75 * self.hl, -.9], [hw, self.lift + .55 * self.hl, 1.12 * self.hl], self.step, self.tris); self.hv, self.hf = v, f; skin("Head skin", v, f, self.jawed(v), self.head_paint, 1024)
        for s in (1, -1): m = trimesh.creation.icosphere(4, self.ER); keep = m.faces[(m.vertices[m.faces].mean(1) @ (self.GAZE * [s, 1, 1])) > -.3 * self.ER]; ve, fe = tidy(m.vertices, keep); ve = ve + self.EYE * [s, 1, 1]; Piece("Eyes", ve, fe, self.only("Head", ve), self.eyes, 256, .06, thick=0, fine=0).sew(g, world)
        self.tongue(); up, lo = self.bite(); self.add("Teeth", up, (.86, .80, .66), "Head", .35); self.add("Teeth", lo, (.86, .80, .66), "Jaw", .35); self.ornament()
        if anim: self.clips(anim)
        g.occlude(lambda n: True, reach=.12 * self.scale * self.tiny); g.save(path); print(path, len(g.bin) // 1024, "KB,", sum(len(t) for _, _, _, t, _ in g.placed), "segitiga", flush=True)


class Sanca(Snake):
    name = "ular-sanca"; L = 72; hl = 4.7; gloss = .42; cream = "d9c79a"; iris = ("c98a1c", "e9c04a"); neck_s = 17.; ring = 1.12; lift = 13.; bow = 12.; gobow = 6.; mouth = 1.5
    shape = [(0, .74, .60), (1.5, .80, .72), (4, 1.02, .98), (9, 1.28, 1.24), (20, 1.52, 1.48), (40, 1.58, 1.54), (52, 1.30, 1.26), (62, .78, .76), (69, .34, .33), (72, .10, .10)]
    eye = (.158, .085, .60); gaze = (.80, .22, .52); nostril = (.062, .045, .93); corner = (-.045, .20)
    lip = staticmethod(lambda z: -.040 + .018 * np.sin(np.clip((z - .2) / .7, 0, 1) * np.pi * 1.6))
    upper = [("b", (0, .01, .16), (.235, .150, .30), 0), ("b", (.13, -.005, .22), (.13, .115, .22), .06), ("r", [(0, .035, .3), (0, .020, .62), (0, -.005, .90)], (.150, .112, .068), .08), ("r", [(.075, .0, .45), (.070, -.012, .70), (.030, -.015, .92)], (.095, .078, .055), .05), ("r", [(.10, .100, .42), (.135, .108, .60), (.095, .070, .75)], (.035, .032, .02), .05)]
    lower = [("r", [(.15, -.075, .06), (.135, -.085, .35), (.075, -.075, .75), (.0, -.070, .90)], (.075, .055, .045, .042), 0), ("r", [(0, -.085, .1), (0, -.080, .5), (0, -.070, .88)], (.105, .080, .045), .06)]
    stand = dict(up=[(0, 1.30, .50), (0, 1.36, .34), (0, 1.31, .16), (0, 1.12, .06), (0, .86, .11), (0, .56, .25), (0, .31, .27), (0, .17, .10)], strike=[(0, .72, 1.42), (0, .74, 1.24), (0, .74, 1.02), (0, .70, .78), (0, .62, .56), (0, .46, .38), (0, .28, .26), (0, .17, .08)],
                 low=[(0, .46, .74), (0, .47, .58), (0, .46, .42), (0, .42, .30), (0, .36, .22), (0, .29, .16), (0, .22, .09), (0, .17, .02)], dead=[(.42, .44, .98), (.34, .46, .82), (.24, .47, .66), (.13, .45, .50), (.05, .39, .36), (.01, .31, .25), (0, .22, .14), (0, .17, .04)], go=[(0, .42, .62), (0, .43, .46), (0, .38, .30), (0, .27, .14), (0, .19, -.04), (0, .16, -.22)])
    walk = (.8, 1.9, .30); run = (2.6, 2.3, .38)

    def pattern(self, s, th, P):
        n = .09 * waves(np.stack([np.sin(th) * 1.5, np.cos(th) * 1.5, s], -1), (.25, .25, .25), 7); p = 4.6; at = np.abs(th); ground, net, dark, brown = (hexa(c) for c in ("8d7a48", "cdb473", "17120c", "54401f"))
        d1 = np.hypot((((s / p + n) + .5) % 1 - .5) * p / 1.75, (at - 0) / .88) ; d1 = d1 - .12 * np.cos(4 * np.arctan2(at, ((s / p + .5) % 1 - .5) * 2)); d2 = np.hypot((((s / p + .5 + n) + .5) % 1 - .5) * p / 1.15, (at - 1.55) / .48); d = np.minimum(d1, d2 + .08) + n
        c = mix(np.broadcast_to(ground, P.shape), np.broadcast_to(net, P.shape), ease(d, 1.0, 1.10) * (1 - ease(d, 1.18, 1.42))); c = mix(c, np.broadcast_to(dark, P.shape), 1 - ease(d, .95, 1.02)); c = mix(c, np.broadcast_to(brown, P.shape), 1 - ease(d, .62, .80)); return mix(c, np.broadcast_to(net * .8, P.shape), .8 * (1 - ease(np.abs(d2), .12, .28)))

    def head_pattern(self, m, u, P, N):
        x, y, z = np.moveaxis(m, -1, 0); c = mix(np.broadcast_to(hexa("a58d52"), P.shape), np.broadcast_to(hexa("86703c"), P.shape), .5 + .5 * waves(m, (6,) * 3, 3)); dark = hexa("1d160e"); k = np.exp(-(x / .012) ** 2) * (y > 0) * (z < .75); line = ease(.030 - np.abs(y - (.085 - .16 * (.60 - z))), 0, .012) * (z < .62) * (x > .09); line = np.maximum(line, ease(.018 - np.abs(y - .085 + .12 * (z - .60)), 0, .01) * (z > .60) * (z < .88) * (x > .06)); c = mix(c, dark, np.clip(k * .8 + line, 0, 1)); return mix(c, hexa("dfd0a4"), ease(-y, .045, .075) * 1.)

    def bite(self):
        a, b = [], []
        for i, z in enumerate(np.linspace(.42, .86, 7)): a += self.fang((np.interp(z, [.4, .7, .9], [.135, .105, .045]), -.035, z), .30 if i > 4 else .24, .040); b += self.fang((np.interp(z, [.4, .7, .9], [.115, .078, .025]), -.050, z - .01), .22, .034, True, (0, 1, -.25))
        return a, b


class Naga(Snake):
    name = "ular-naga"; hl = 5.0; gloss = .38; cream = "c3cf9c"; iris = ("d98a10", "ffd84a"); neck_s = 19.5; ring = 1.14; lift = 17.; bow = 6.; gobow = 0.; mouth = 21.; open0 = 30.; hiss = 3.; tail_up = 88.; around = 26; eye_r = .044; slit = (.13, .62); tris = 32000; step = .048; licks = (.2, .3, .7)
    shape = [(0, .92, .92), (2, .95, .98), (6, 1.12, 1.14), (12, 1.38, 1.38), (22, 1.56, 1.54), (42, 1.50, 1.48), (56, 1.12, 1.10), (68, .62, .60), (76, .30, .30), (78, .16, .16)]
    eye = (.150, .165, .50); gaze = (.72, .12, .68); nostril = (.070, .118, .985); corner = (-.02, .22)
    lip = staticmethod(lambda z: -.02 + .035 * np.sin(np.clip((z - .25) / .75, 0, 1) * np.pi * 2.))
    upper = [("b", (0, .07, .18), (.235, .215, .30), 0), ("r", [(.12, .02, .12), (.150, .0, .40)], (.14, .09), .08), ("r", [(0, .115, .35), (0, .055, .68), (0, .050, .96)], (.155, .105, .085), .08), ("r", [(.09, .02, .45), (.085, .012, .75), (.060, .018, .98)], (.10, .080, .070), .05), ("b", (.062, .092, .975), (.055, .050, .060), .04), ("r", [(.05, .205, .62), (.13, .238, .52), (.215, .255, .34)], (.035, .052, .025), .045), ("r", [(0, .16, .62), (0, .115, .84)], (.030, .022), .06)]
    lower = [("r", [(.15, -.085, .08), (.135, -.095, .38), (.080, -.080, .75), (.0, -.075, .93)], (.090, .066, .056, .055), 0), ("r", [(0, -.11, .1), (0, -.10, .5), (0, -.080, .90)], (.12, .09, .058), .06)]
    stand = dict(up=[(0, 1.62, .46), (0, 1.62, .28), (0, 1.52, .11), (0, 1.28, .05), (0, .96, .13), (0, .62, .27), (0, .33, .28), (0, .17, .10)], strike=[(0, .95, 1.40), (0, .96, 1.22), (0, .92, .98), (0, .84, .74), (0, .70, .52), (0, .50, .37), (0, .29, .26), (0, .17, .08)],
                 low=[(0, .56, .70), (0, .57, .54), (0, .55, .40), (0, .48, .30), (0, .40, .23), (0, .31, .17), (0, .23, .09), (0, .17, .02)], dead=[(.42, .48, .98), (.34, .49, .82), (.24, .49, .66), (.13, .46, .50), (.05, .39, .36), (.01, .31, .25), (0, .22, .14), (0, .17, .04)], go=[(0, .92, .60), (0, .92, .42), (0, .80, .27), (0, .56, .17), (0, .32, .05), (0, .18, -.17)])
    walk = (.9, 2.0, .28); run = (3.0, 2.4, .36)

    def pattern(self, s, th, P):
        n = waves(P, (.18,) * 3, 5); return mix(np.broadcast_to(hexa("124a3c"), P.shape), np.broadcast_to(hexa("26735a"), P.shape), np.clip(.45 + .4 * n + .25 * np.cos(np.abs(th) * 2.2 + 2.4), 0, 1)) * (1 - .35 * (1 - ease(np.abs(th), .05, .5)))[..., None]
    def gild(self, col, edge, s, th): return mix(col, hexa("c4a24c"), .75 * (1 - ease(edge, .06, .24)) * ease(np.abs(th), .5, 1.4))
    def head_pattern(self, m, u, P, N):
        x, y, z = np.moveaxis(m, -1, 0); c = mix(np.broadcast_to(hexa("175745"), P.shape), np.broadcast_to(hexa("358a6b"), P.shape), np.clip(.5 + .5 * waves(m, (5,) * 3, 3) + 2.0 * y, 0, 1)); c = mix(c, hexa("c9a24a"), ease(.035 - np.abs(u[..., 1] - self.lip(u[..., 2]) - .02), 0, .02) * (z > .25) * .85); return mix(c, hexa("cdd3a0"), ease(-y, .10, .15))

    def bite(self):
        a, b = [], []
        for z in np.linspace(.42, .82, 6): a += self.fang((np.interp(z, [.4, .7, .9], [.150, .120, .09]), -.0, z), .26, .055, lean=(0, -1, -.05)); b += self.fang((np.interp(z, [.4, .7, .9], [.130, .092, .05]), -.035, z), .24, .05, True, (0, 1, -.05))
        a += self.fang((.080, .01, .93), .62, .085, lean=(.05, -1, -.02)) + self.fang((.025, .01, 1.01), .22, .045, lean=(0, -1, 0)); b += self.fang((.050, -.03, .90), .50, .075, True, (.05, 1, 0)); return a, b

    def ornament(self):
        gold = (.72, .42, .09); K = dict(rough=.32, metal=.85); H = self.on_head; hl = self.hl; P = lambda *q: H(q); L_ = []
        for s in (1, -1):
            for i, (th, l) in enumerate(((20, .34), (48, .42), (76, .44), (104, .42), (132, .36), (156, .26))):      # the mane: two rings of flames behind the jaw
                for j, (z, k, back) in enumerate(((.10, 1., 1.0), (.24, .66, .8))): a = np.radians(th + 9 * j); d = A([s * np.sin(a), np.cos(a), 0]); L_.append(leaf(P(s * np.sin(a) * .20, .05 + np.cos(a) * .19, z), d * .9 + A([0, .15, -back]), d * .2 + A([0, .0, 1.]), l * k * hl, .070 * hl * k ** .4, .28))
            for p, w, l in (((.135, .245, .50), (.35, .35, -.9), .30), ((.115, .215, .56), (.5, .9, -.2), .16), ((.17, .0, .36), (.6, -.2, -.8), .30), ((.045, .105, .80), (.25, 1, -.4), .13)): L_.append(leaf(P(s * p[0], *p[1:]), (s * w[0], *w[1:]), (s * .6, .3, .6), l * hl, .05 * hl, .3))
        for i, t in enumerate((-32, -11, 11, 32)): L_.append(leaf(self.jaw_turn(P(.05 * np.sin(np.radians(t)), -.13, .86 - .03 * abs(i - 1.5)), self.open0), (np.sin(np.radians(t)), -1, -.5), (0, -.3, 1), .22 * hl, .035 * hl, -.2)) if i > 9 else None
        self.add("Emas", L_, gold, lambda v: self.only("Head", v), **K); beard = [leaf(self.jaw_turn(P(.045 * k, -.12, .80 - .05 * abs(k)), self.open0), (.25 * k, -1, -.55), (0, -.3, 1), (.26 - .05 * abs(k)) * hl, .035 * hl, .2) for k in (-1.4, -.5, .5, 1.4)]; self.add("Emas", beard, gold, "Jaw", **K)
        base = P(0, .235, .20); c = [lathe([(y * hl, r * hl) for y, r in ((-.06, .150), (.0, .172), (.03, .178), (.05, .160), (.07, .150), (.10, .162), (.12, .150), (.15, .118), (.20, .128), (.225, .118), (.25, .085), (.31, .092), (.33, .080), (.36, .045), (.41, .050), (.44, .030), (.56, .0))], base, 8)]; T = Rot.from_euler("x", -8, degrees=True)
        for y, r, n, l in ((.05, .160, 11, .16), (.17, .118, 9, .12), (.30, .080, 7, .09)):
            for k in range(n): a = tau * k / n; d = A([np.sin(a), 0, np.cos(a)]); c.append(leaf(base + T.apply(d * r * hl + [0, y * hl, 0]), T.apply(d * .28 + [0, 1, 0]), T.apply(d), l * hl * (1.35 if k == 0 else 1), .045 * hl, .10))
        self.add("Emas", c, gold, "Head", **K); m = trimesh.creation.icosphere(2, 1.); G = lambda p, r, tall=1.2: (m.vertices * [r, r * tall, r * .6] + p, m.faces); fr = lambda y, r: base + T.apply([0, y * hl, r * hl])
        self.add("Permata merah", [G(fr(.085, .165), .034 * hl), G(fr(.285, .10), .022 * hl), *[G(base + T.apply([np.sin(a) * .168 * hl, .02 * hl, np.cos(a) * .172 * hl]), .016 * hl) for a in np.linspace(-1.9, 1.9, 7)]], (.55, .015, .02), "Head", .08); self.add("Permata hijau", [G(fr(.195, .132), .026 * hl)], (.01, .32, .20), "Head", .08)
        an = []
        for s in (1, -1):
            for pts, r in (([(.12, .22, .16), (.20, .38, .02), (.27, .52, -.10), (.30, .70, -.12), (.27, .86, -.06)], .036), ([(.235, .46, -.05), (.33, .52, -.16), (.36, .62, -.24)], .024), ([(.285, .60, -.12), (.21, .68, -.20), (.19, .78, -.24)], .020)): t = np.linspace(0, 1, 20); q = CubicSpline(np.linspace(0, 1, len(pts)), A([P(s * a, b, c_) for a, b, c_ in pts]))(t); an.append(tube(q, r * hl * (1 - .85 * t ** 1.2) * (1 + .05 * np.sin(t * 40)), 10))
        self.add("Tanduk", an, (.62, .52, .36), "Head", .6); wh = []
        for s in (1, -1):
            for pts, r in (([(.105, .055, .96), (.24, .10, 1.06), (.40, .02, .98), (.52, -.14, .84), (.66, -.12, .74), (.74, .02, .70)], .016), ([(.10, .02, .88), (.20, -.06, .96), (.28, -.22, .90), (.36, -.28, .80)], .011)): t = np.linspace(0, 1, 26); q = CubicSpline(np.linspace(0, 1, len(pts)), A([P(s * a, b, c_) for a, b, c_ in pts]))(t); wh.append(tube(q, r * hl * (1 - .8 * t), 7))
        self.add("Sungut", wh, (.70, .48, .16), "Head", .5); n0 = 8.2                 # the neck: a broad collar with stones and hanging flames
        col = [self.band(n0, n0 + 1.5, .10), self.band(n0 - .12, n0 + .10, .17), self.band(n0 + 1.38, n0 + 1.62, .17)]; w = self.along
        for k in range(16): th = tau * (k + .5) / 16; p = self.section(n0 + 1.55, th, .10); o = unit(self.section(n0, th, 1.) - self.section(n0, th)); big = np.exp(-((np.abs(th - np.pi)) / .9) ** 2); col.append(leaf(p, o * .15 + A([0, 0, -1.]), o, .45 + 1.0 * big, .20 + .12 * big, .06))
        self.add("Emas", col, gold, w, **K); self.add("Permata merah", [self.gem(n0 + .75, np.pi, .42, .10, .5, 1.15), *[self.gem(n0 + .75, np.pi + k, .20, .10) for k in (-1.9, -1.35, 1.35, 1.9)]], (.55, .015, .02), w, .08); self.add("Permata hijau", [self.gem(n0 + .75, np.pi + k, .26, .10) for k in (-.72, .72)] + [self.gem(n0 + 2.0, np.pi, .20, .13)], (.01, .32, .20), w, .08)
        fins = [];                                                     # spines down the back
        for s in np.arange(4.5, 74, 1.05): h = float(self.h_(s)); fins.append(leaf(self.section(s, 0, -.08), (0, .75, -1.), (1, 0, 0) , .55 + .55 * h, .26 + .12 * h, 0, 5))
        self.add("Sirip", fins, (.42, .40, .12), w, .45, .35); z = self.L - .8; f = []; e = A([0, self.lift, -z]); 
        for a, d, l, r in ((0, 0, 4.6, .62), (30, .42, 3.4, .5), (-30, .42, 3.4, .5), (62, .7, 2.3, .4), (-62, .7, 2.3, .4), (18, .2, 4.0, .4), (-18, .2, 4.0, .4)): q = np.radians(a); f += [leaf(e + [0, .12 * np.sin(q), 0], (0, np.sin(q), -np.cos(q)), (s, 0, 0), l, r, .05 if a else .0, 11) for s in (1, -1)]; 
        f += [leaf(e, (np.sin(np.radians(a)), 0, -np.cos(np.radians(a))), (0, 1, 0), l, .42, .1) for a, l in ((35, 2.4), (-35, 2.4))]; tip = lambda v: self.only(self.names[self.seg(-(self.N - self.fore))], v); self.add("Emas", f + [lathe([(-.3, .1), (-.2, .34), (.1, .42), (.4, .30), (.5, .1)], (0, 0, 0), 0)] [:len(f)], gold, tip, **K); m2 = trimesh.creation.icosphere(2, 1.); self.add("Permata hijau", [(m2.vertices * [.30, .34, .62] + e + [0, 0, -1.3], m2.faces)], (.01, .36, .22), tip, .08)


class Kobra(Snake):
    name = "ular-kobra"; hl = 3.0; gloss = .36; cream = "c8a873"; iris = ("c98a10", "ffd23a"); neck_s = 12.; ring = .70; lift = 10.; bow = 14.; gobow = 6.; mouth = 13.; open0 = 34.; hiss = 3.; around = 30; step = .031; belly_at = .66; plate = .85; eye_r = .046; reach_ = .8
    shape = [(0, .52, .46), (.8, .60, .46), (1.8, 1.25, .46), (3.0, 1.92, .46), (4.3, 1.98, .48), (5.8, 1.55, .56), (7.6, 1.02, .72), (10, .88, .84), (18, .94, .92), (30, .92, .90), (38, .66, .65), (45, .32, .31), (50, .07, .07)]
    eye = (.175, .085, .56); gaze = (.80, .16, .56); nostril = (.090, .040, .90); corner = (-.055, .20)
    lip = staticmethod(lambda z: -.050 + .016 * np.sin(np.clip((z - .2) / .7, 0, 1) * np.pi * 1.6))
    upper = [("b", (0, .02, .16), (.260, .165, .32), 0), ("b", (.14, -.01, .22), (.13, .120, .22), .06), ("r", [(0, .035, .3), (0, .025, .62), (0, .0, .86)], (.165, .130, .090), .08), ("r", [(.09, .0, .45), (.085, -.010, .70), (.045, -.010, .88)], (.105, .092, .075), .05), ("r", [(.11, .118, .40), (.165, .128, .56), (.115, .085, .72)], (.035, .036, .022), .05)]
    lower = [("r", [(.16, -.090, .06), (.145, -.095, .35), (.090, -.085, .70), (.0, -.080, .85)], (.080, .060, .050, .046), 0), ("r", [(0, -.10, .1), (0, -.09, .5), (0, -.080, .83)], (.115, .085, .050), .06)]
    stand = dict(up=[(0, 1.10, .36), (0, 1.145, .26), (0, 1.10, .14), (0, .95, .06), (0, .74, .05), (0, .48, .12), (0, .24, .17), (0, .10, .06)], strike=[(0, .56, .98), (0, .58, .87), (0, .58, .72), (0, .54, .56), (0, .46, .40), (0, .33, .27), (0, .19, .18), (0, .10, .05)],
                 low=[(0, .27, .48), (0, .28, .38), (0, .27, .28), (0, .25, .20), (0, .22, .14), (0, .18, .10), (0, .13, .05), (0, .10, .0)], dead=[(.26, .26, .62), (.21, .28, .52), (.15, .28, .42), (.08, .27, .32), (.03, .23, .23), (0, .18, .15), (0, .13, .08), (0, .10, .02)], go=[(0, .40, .44), (0, .41, .33), (0, .35, .21), (0, .24, .11), (0, .13, -.01), (0, .10, -.14)])
    walk = (.75, 1.25, .19); run = (2.4, 1.5, .24)

    def pattern(self, s, th, P): return mix(np.broadcast_to(hexa("20242c"), P.shape), np.broadcast_to(hexa("3d4654"), P.shape), np.clip(.4 + .4 * waves(P, (.35,) * 3, 5) + .35 * ease(np.abs(th), .9, 1.8), 0, 1))
    def gild(self, col, edge, s, th): return mix(col, hexa("6c7a8e"), .65 * (1 - ease(edge, .05, .20)))
    def body_paint(self, P, N):
        c, h = super().body_paint(P, N); s = np.clip(-P[..., 2], 0, self.L); y = P[..., 1] - self.lift; x = np.abs(P[..., 0]); hood = ease(s, 1.0, 2.2) * (1 - ease(s, 6.0, 8.0)); front = ease(-N[..., 1], .05, .30) * hood; lim = np.interp(s, [0, 2, 4, 7, 9], [.45, .62, .66, .62, .7]); dark = front * ease(x, lim, lim + .10); warm = mix(np.broadcast_to(hexa("a2814f"), P.shape), np.broadcast_to(hexa("2b2a2e"), P.shape), ease(x / np.maximum(self.w_(s), .1), .62, .86)); c = mix(c, warm * (.8 + .25 * ease(self.edge, 0, .3))[..., None], dark)
        d = np.hypot((x - 1.12) / .34, (s - 3.35) / .52); c = mix(c, hexa("16130f"), front * (1 - ease(d, .92, 1.02))); c = mix(c, hexa("d9b878"), front * ease(d, .50, .58) * (1 - ease(d, .74, .82))); return c, h
    def belly(self, s, at, P): k = np.interp(s, [0, 10, 24, 50], [0, .05, .5, .7]); return mix(np.broadcast_to(hexa(self.cream), P.shape), np.broadcast_to(hexa("7d6e58"), P.shape), k) * (1 + .06 * waves(P, (.5,) * 3, 4))[..., None]
    def head_pattern(self, m, u, P, N): x, y, z = np.moveaxis(m, -1, 0); c = mix(np.broadcast_to(hexa("23272f"), P.shape), np.broadcast_to(hexa("475060"), P.shape), np.clip(.4 + .4 * waves(m, (6,) * 3, 3), 0, 1)); return mix(c, hexa("c2a270"), ease(-y, .09, .14))

    def bite(self):
        a, b = self.fang((.075, -.03, .76), .62, .062, lean=(0, -1, -.12)), []
        for z in np.linspace(.40, .64, 4): a += self.fang((.135, -.04, z), .16, .030)
        for z in np.linspace(.40, .78, 5): b += self.fang((np.interp(z, [.4, .7, .9], [.125, .085, .04]), -.055, z), .16, .030, True, (0, 1, -.2))
        return a, b

    def ornament(self):
        tip = self.on_head((.075, -.03, .76)) + unit(A([0, -1, -.12])) * .66 * self.big + [0, 0, -.17]; m = trimesh.creation.icosphere(2, 1.); self.add("Bisa", [(m.vertices * [.045, .075, .045] + tip * [s, 1, 1] - [0, .05, 0], m.faces) for s in (1, -1)], (.75, .80, .55), "Head", .05); w = self.along; s0 = 7.4; n = 34; th = np.linspace(0, tau, n, endpoint=False); drop = lambda t: s0 + 1.5 * np.exp(-((t - np.pi) / .75) ** 2)
        links = [];                                                 # a chain with a stone on the breast
        for k in range(n): p, q = self.section(drop(th[k]), th[k], .07), self.section(drop(th[k] + tau / n), th[k] + tau / n, .07); o = unit(self.section(s0, th[k], 1.) - self.section(s0, th[k])); links.append(tube([p, (p + q) / 2, q], A([.05, .085, .05]), 6, flat=.8 if k % 2 else 1.2, out=[o] * 3))
        e = drop(np.pi) + .62; links.append(self.gem(e, np.pi, .36, .02, .28, 1.35)); links += [leaf(self.section(e + .30, np.pi + k, .05), (k * 1.2, 0, -1), (0, -1, 0), .42, .13, .05) for k in (-.18, 0, .18)]; self.add("Emas", links, (.62, .38, .10), w, .35, .8); self.add("Permata hijau", [self.gem(e, np.pi, .23, .13, .45, 1.45)], (.015, .33, .16), w, .06)


class Raja(Kobra):
    """The king cobra: olive brown with pale rings, a long narrow hood, no jewels."""
    name = "ular-king-kobra"; cream = "c9b27c"; gloss = .46; iris = ("8a6418", "c99a34"); grid = (440, 44)
    shape = [(0, .56, .50), (.8, .64, .50), (1.8, 1.00, .50), (3.2, 1.42, .52), (5.0, 1.46, .56), (7.0, 1.20, .66), (9.4, .96, .80), (12, .92, .88), (20, .98, .96), (32, .94, .92), (40, .66, .65), (46, .32, .31), (50, .07, .07)]
    def pattern(self, s, th, P):
        n = waves(P, (.35,) * 3, 5); c = mix(np.broadcast_to(hexa("5c5030"), P.shape), np.broadcast_to(hexa("766640"), P.shape), np.clip(.5 + .5 * n, 0, 1)); k = (s / 2.3 + .20 * np.cos(th)) % 1; b = ease(np.abs(k - .5), .33, .41); return mix(mix(c, hexa("c3ad72"), .85 * b), hexa("3a3220"), .55 * ease(np.abs(k - .5), .24, .32) * (1 - b))
    def gild(self, col, edge, s, th): return col
    def body_paint(self, P, N):
        c, h = Snake.body_paint(self, P, N); s = np.clip(-P[..., 2], 0, self.L); front = ease(-N[..., 1], .05, .30) * ease(s, 1.0, 2.2) * (1 - ease(s, 7.0, 9.5)); bars = np.maximum(bump(s, 6.2, .32), bump(s, 7.7, .30)); return mix(c, hexa("4a3a22"), .8 * front * bars), h
    def belly(self, s, at, P): return mix(np.broadcast_to(hexa(self.cream), P.shape), np.broadcast_to(hexa("9a8858"), P.shape), np.interp(s, [0, 12, 26], [0, .2, .8])) * (1 + .06 * waves(P, (.5,) * 3, 4))[..., None]
    def head_pattern(self, m, u, P, N): x, y, z = np.moveaxis(m, -1, 0); c = mix(np.broadcast_to(hexa("5a4e2e"), P.shape), np.broadcast_to(hexa("7a6a40"), P.shape), np.clip(.5 + .4 * waves(m, (6,) * 3, 3), 0, 1)); k = np.exp(-((z - .10 + .3 * np.abs(x)) / .045) ** 2) * (y > .02); return mix(mix(c, hexa("c8b27a"), .7 * k), hexa("cdb886"), ease(-y, .05, .10))
    def ornament(self): pass


class Jawa(Raja):
    """The Javan spitting cobra: nearly black, a wide hood."""
    name = "ular-kobra-jawa"; tiny = .52; cream = "8a8478"; gloss = .4; iris = ("5a4a2a", "2a2012"); shape = Kobra.shape
    def pattern(self, s, th, P): return mix(np.broadcast_to(hexa("211f22"), P.shape), np.broadcast_to(hexa("3b383c"), P.shape), np.clip(.4 + .4 * waves(P, (.35,) * 3, 5) + .3 * ease(np.abs(th), .9, 1.8), 0, 1))
    def body_paint(self, P, N):
        c, h = Snake.body_paint(self, P, N); s = np.clip(-P[..., 2], 0, self.L); front = ease(-N[..., 1], .05, .30) * ease(s, 1.0, 2.2) * (1 - ease(s, 6.0, 8.0)); x = np.abs(P[..., 0]); c = mix(c, hexa("5e5a55"), .5 * front); return mix(c, hexa("1b191b"), .9 * front * bump(s, 6.6, .55)), h
    def belly(self, s, at, P): return mix(np.broadcast_to(hexa("8f897c"), P.shape), np.broadcast_to(hexa("4e4a48"), P.shape), np.interp(s, [0, 6, 14], [0, .3, 1.])) * (1 + .06 * waves(P, (.5,) * 3, 4))[..., None]
    def head_pattern(self, m, u, P, N): x, y, z = np.moveaxis(m, -1, 0); c = mix(np.broadcast_to(hexa("232124"), P.shape), np.broadcast_to(hexa("423f42"), P.shape), np.clip(.4 + .4 * waves(m, (6,) * 3, 3), 0, 1)); return mix(c, hexa("8d877b"), ease(-y, .09, .14))


class Hijau(Raja):
    """The island pit viper: leaf green, a head like an arrow, a rust red tail."""
    name = "ular-hijau"; tiny = .42; hl = 3.6; cream = "c4d978"; gloss = .44; iris = ("c9a21c", "e8cf4a"); slit = (.13, .74); eye_r = .044; hiss = 0.; mouth = 2.; around = 24; bow = 10.
    shape = [(0, .56, .50), (1.0, .56, .52), (3, .74, .72), (8, .98, .96), (18, 1.16, 1.14), (30, 1.10, 1.08), (38, .74, .72), (44, .38, .37), (50, .08, .08)]; eye = (.182, .080, .56)
    upper = [("b", (0, .02, .14), (.265, .150, .26), 0), ("b", (.20, -.01, .16), (.14, .115, .19), .07), ("r", [(0, .035, .3), (0, .025, .62), (0, .0, .82)], (.170, .125, .092), .08), ("r", [(.12, .0, .42), (.09, -.010, .68), (.045, -.010, .84)], (.110, .092, .075), .05), ("r", [(.12, .112, .40), (.165, .120, .55), (.115, .080, .70)], (.034, .034, .022), .05)]
    lower = [("r", [(.21, -.090, .04), (.165, -.095, .33), (.090, -.085, .68), (.0, -.080, .81)], (.085, .062, .050, .046), 0), ("r", [(0, -.10, .1), (0, -.09, .5), (0, -.080, .79)], (.125, .088, .050), .06)]
    def pattern(self, s, th, P): c = mix(np.broadcast_to(hexa("3f9a1e"), P.shape), np.broadcast_to(hexa("62bd30"), P.shape), np.clip(.5 + .5 * waves(P, (.35,) * 3, 5), 0, 1)); c = mix(c, hexa("d9e88a"), .75 * np.exp(-((np.abs(th) - self.belly_at * np.pi + .22) / .10) ** 2)); return mix(c, hexa("9a3f22"), ease(s, 38, 43) * (1 - .6 * ease(np.abs(th), 1.2, 1.9)))
    def body_paint(self, P, N): return Snake.body_paint(self, P, N)
    def belly(self, s, at, P): return np.broadcast_to(hexa(self.cream), P.shape) * (1 + .06 * waves(P, (.5,) * 3, 4))[..., None]
    def head_pattern(self, m, u, P, N): y = m[..., 1]; c = mix(np.broadcast_to(hexa("3f9c1e"), P.shape), np.broadcast_to(hexa("66c234"), P.shape), np.clip(.5 + .5 * waves(m, (6,) * 3, 3), 0, 1)); return mix(c, hexa("cfe08a"), ease(-y, .02, .07))


class Welang(Raja):
    """The banded krait: broad black and yellow rings, a ridge along the back, a blunt tail."""
    name = "ular-welang"; tiny = .5; hl = 2.7; cream = "e6cf7c"; gloss = .3; iris = ("120e0a", "120e0a"); slit = (.8, 2.); hiss = 0.; mouth = 1.; bow = 8.; around = 22; eye_r = .036
    shape = [(0, .50, .44), (1.0, .54, .48), (3, .70, .72), (8, .90, .98), (18, 1.00, 1.10), (32, .98, 1.08), (41, .70, .78), (47, .44, .46), (49.4, .30, .30), (50, .16, .16)]
    stand = dict(Kobra.stand, up=[(0, .42, .50), (0, .45, .40), (0, .44, .29), (0, .39, .20), (0, .32, .14), (0, .24, .11), (0, .16, .07), (0, .10, .0)])
    def pattern(self, s, th, P): k = np.abs((s / 3.5) % 1 - .5); n = .02 * waves(P, (.6,) * 3, 5); c = mix(np.broadcast_to(hexa("1b1a1c"), P.shape), np.broadcast_to(hexa("dcb53c"), P.shape), ease(k + n, .235, .265)); return c
    def body_paint(self, P, N): return Snake.body_paint(self, P, N)
    def belly(self, s, at, P): return mix(np.broadcast_to(hexa(self.cream), P.shape), np.broadcast_to(hexa("2a2826"), P.shape), 1 - ease(np.abs((s / 3.5) % 1 - .5), .235, .265))
    def head_pattern(self, m, u, P, N): x, y, z = np.moveaxis(m, -1, 0); c = np.broadcast_to(hexa("1d1b1d"), P.shape); v = np.exp(-((np.abs(x) - .02 - .32 * np.clip(.62 - z, 0, 1)) / .028) ** 2) * (z < .62); return mix(c, hexa("dcb84a"), np.clip(.9 * v + ease(-y, .03, .08), 0, 1))


ALL = {k.name: k for k in (Sanca, Naga, Kobra, Raja, Jawa, Hijau, Welang)}
if __name__ == "__main__":
    a = [v for v in sys.argv[2:] if v[0] != "-"]
    for n in a or ALL: ALL[n]().build(f"{sys.argv[1]}/{n}.glb", "--no-anim" not in sys.argv and ([v[2:] for v in sys.argv if v[:2] == "--"] or True))
