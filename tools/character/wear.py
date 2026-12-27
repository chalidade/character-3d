"""The outfits that build.py cannot make from the ready-made shirt: each one is a function that cuts and paints its pieces."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
import trimesh
from tailor import Body, Piece, Room, clip, ease, even, join, normals, rims, smin, tube, unit, waves

X, Y, Z = np.eye(3)
OUTFITS = {}


def outfit(fn):
    OUTFITS[fn.__name__] = fn
    return fn


def bump(d, w):
    return np.exp(-(d / w) ** 2)


def curve(points):
    a = np.array(sorted(points), float)
    f = PchipInterpolator(a[:, 0], a[:, 1])
    return lambda x: f(np.clip(x, a[0, 0], a[-1, 0]))


class Fitting:
    """The person being dressed, with rulers along the body."""

    def __init__(self, who, base, faces, names, heads, weights, ground, face, chin):
        self.who, self.base, self.w, self.ground, self.face, self.chin = who, base, weights, ground, face, chin
        self.J = {n: i for i, n in enumerate(names)}
        self.at = dict(zip(names, heads))
        self.polys = [vi for grp, vi, _ in faces if grp == "body"]
        self.used = np.array(sorted({i for f in self.polys for i in f}))
        self.body = Body(base, self.polys, weights)
        at = self.at
        self.neck, self.shoulder, self.hip = at["Neck"][1], at["LeftArm"][1], at["LeftUpLeg"][1]
        self.waist, self.knee, self.ankle = at["Spine"][1], at["LeftLeg"][1], at["LeftFoot"][1]
        self.crotch = self.hip - .45
        arm = sum(weights[:, self.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand"))
        t = self.used[arm[self.used] < .25]                 # outline of the trunk and legs, slice by slice
        t = base[t][np.abs(base[t][:, 0]) < 2.4]
        ys = np.arange(ground, self.shoulder + .3, .25)
        near = [t[np.abs(t[:, 1] - y) < .3] for y in ys]
        rows = np.array([(np.abs(p[:, 0]).max(), p[:, 2].min(), p[:, 2].max()) if len(p) > 3 else (np.nan,) * 3 for p in near])
        ok = ~np.isnan(rows[:, 0])
        self.slice = [lambda y, c=gaussian_filter(rows[ok, k], 1.0): np.interp(y, ys[ok], c) for k in range(3)]
        self.pieces, self.hidden, self.cover = [], set(), []

    def arm(self, p, side):
        """Along the arm (0 shoulder, 1 elbow, 2 wrist), distance from the bone, and the angle round it."""
        s, e, h = (self.at[side + n] for n in ("Arm", "ForeArm", "Hand"))
        ux, U = unit(e - s), np.linalg.norm(e - s); ax, L = unit(h - e), np.linalg.norm(h - e)
        a, b = (p - s) @ ux, (p - e) @ ax
        up = np.linalg.norm(p - s - a[..., None] * ux, axis=-1); lo = np.linalg.norm(p - e - b[..., None] * ax, axis=-1)
        k = ease((p - e) @ unit(ux + ax), -.35, .35)
        return a / U * (1 - k) + (1 + b / L) * k, up * (1 - k) + lo * k

    def leg(self, p, side):
        """Along the leg (0 hip, 1 knee, 2 ankle) and distance from the bone."""
        s, e, h = (self.at[side + n] for n in ("UpLeg", "Leg", "Foot"))
        ux, U = unit(e - s), np.linalg.norm(e - s); ax, L = unit(h - e), np.linalg.norm(h - e)
        a, b = (p - s) @ ux, (p - e) @ ax
        up = np.linalg.norm(p - s - a[..., None] * ux, axis=-1); lo = np.linalg.norm(p - e - b[..., None] * ax, axis=-1)
        k = ease((p - e) @ unit(ux + ax), -.4, .4)
        return a / U * (1 - k) + (1 + b / L) * k, up * (1 - k) + lo * k

    def limb(self, kind, sides=("Left", "Right")):
        """Thickness of the bare limb as a function of the position along it."""
        t, r = getattr(self, kind)(self.base[self.used], "Left")
        g = np.linspace(.35, 1.8, 16)
        m = [np.percentile(r[(np.abs(t - c) < .06) & (r < 1.3)], 80) for c in g]
        return lambda x: np.interp(x, g, m)

    def trunk(self, p, room, front=None, back=None, side=None, square=2.4):
        """An even tube round the trunk: room (and front/back/side extras) are functions of height."""
        y = p[..., 1]
        nil = lambda y: 0
        a = self.slice[0](y) + room(y) + (side or nil)(y)
        z0, z1 = self.slice[1](y) - room(y) - (back or nil)(y), self.slice[2](y) + room(y) + (front or nil)(y)
        c, b = (z0 + z1) / 2, (z1 - z0) / 2
        q = (np.abs(p[..., 0] / a) ** square + np.abs((p[..., 2] - c) / b) ** square) ** (1 / square)
        return (q - 1) * np.minimum(a, b)

    def room(self, lo, hi, h, soft=.12):
        return Room(self.body, lo, hi, h, soft)

    def add(self, name, r, field, tris, paint, clips=(), hide=.3, allow=None, calm=6, weigh=None, whole=False, smooth=1, **k):
        """Cut a piece out of `field`, trim it with `clips` (functions that are positive where cloth stays), and paint it."""
        v, f = r.cut(field, tris, whole)
        v = even(v, f, smooth, .5)
        for c in clips:
            v, f = clip(v, f, c(v))
        w = self.body.weights(v, allow)
        w = even(w, f, calm, .7)
        if weigh:
            w = weigh(v, w)
        w = np.maximum(w, 0); w /= w.sum(1, keepdims=True)
        p = Piece(name, v, f, w, paint, **k)
        self.pieces.append(p)
        if hide is not None:                                # skin well under the cloth is left out
            b = self.base[self.used]
            deep = r.at(field, b) < -.03
            inside = ((b > r.lo) & (b < r.lo + (np.array(field.shape) - 1) * r.h)).all(1)
            for c in clips:
                deep &= c(b) > hide
            self.hidden |= set(self.used[deep & inside])
        return p

    def drop(self, p, out, onto, reach=2.5):
        """Slide points along -out until they touch the pieces in `onto`."""
        v, f = join(*[(q.outer[0], q.outer[1]) for q in onto])
        n = np.vstack([q.outer[2] for q in onto]); w = np.vstack([q.outer[3] for q in onto])
        m = trimesh.Trimesh(v, f, process=False)
        from trimesh.ray.ray_pyembree import RayMeshIntersector
        hit, ray, t = RayMeshIntersector(m).intersects_location(p + out * reach, -out, multiple_hits=False)
        pos, nn, ww = np.full(p.shape, np.nan), np.array(out, float), np.zeros((len(p), w.shape[1]))
        b = trimesh.triangles.points_to_barycentric(v[f[t]], hit).clip(0, 1)
        pos[ray], nn[ray], ww[ray] = hit, unit(np.einsum("ij,ijk->ik", b, n[f[t]])), np.einsum("ij,ijk->ik", b, w[f[t]])
        return pos, nn, ww

    def solid(self, name, v, f, w, colour, rough=.5, **k):
        p = Piece(name, v, f, np.broadcast_to(w, (len(v), self.w.shape[1])).copy(), None, thick=0, colour=tuple(np.array(colour) ** 2.2), rough=rough, **k)
        self.pieces.append(p)
        return p

    def bone(self, **k):
        w = np.zeros(self.w.shape[1])
        for n, a in k.items():
            w[self.J[n]] = a
        return w

    def sew(self, g, world, skin):
        for p in self.pieces:
            p.sew(g, world)
        legs = [p for p in self.pieces if p.name in ("Trousers", "Robe")][0]
        self.legs, self.legs_w = world(legs.outer[0]), legs.outer[3]


def dress(who, base, faces, names, heads, weights, ground, face, chin, src):
    b = Fitting(who, base, faces, names, heads, weights, ground, face, chin)
    OUTFITS[who["wear"]](b)
    return b


# --- shared cuts -------------------------------------------------------------
def by_side(b):
    """Trousers: each leg's cloth follows its own leg."""
    legs = {s: [b.J[s + n] for n in ("UpLeg", "Leg", "Foot", "ToeBase")] for s in ("Left", "Right")}

    def weigh(v, w):
        w = w.copy()
        k = ease(v[:, 0], -.12, .12)
        w[:, legs["Right"]] *= (1 - k)[:, None]; w[:, legs["Left"]] *= k[:, None]
        for s in legs:                                      # the hem stays with the shin, not the foot
            w[:, legs[s][1]] += w[:, legs[s][2]] + w[:, legs[s][3]]; w[:, legs[s][2:]] = 0
        return w / np.maximum(w.sum(1, keepdims=True), 1e-9)
    return weigh


def skirted(b, spread=.55):
    """Skirts and long tunics: the thighs pull their own side along, shared softly in the middle."""
    def weigh(v, w):
        w = w.copy()
        k = ease(v[:, 0], -spread, spread)
        for n in ("UpLeg", "Leg"):
            i, j = b.J["Left" + n], b.J["Right" + n]
            both = w[:, i] + w[:, j]
            if n == "Leg":
                both = both + sum(w[:, b.J[s + m]] for s in ("Left", "Right") for m in ("Foot", "ToeBase"))
            w[:, i], w[:, j] = both * k, both * (1 - k)
        for s in ("Left", "Right"):
            for m in ("Foot", "ToeBase"):
                w[:, b.J[s + m]] = 0
        return w
    return weigh


def trousers(b, colour, room, hem, top, tris=9000, rise=.10, crease=.0, folds=.03, paint=None, size=1024, freq=(1.0, .35, 1.0), break_=.05):
    """room: extra radius from hip to ankle as [(0..2, r)], hem: height above the ground, top: height of the waistband."""
    lo, hi = [-2.9, b.ground - .1, -1.9], [2.9, top + .35, 2.3]
    r = b.room(lo, hi, .085)
    x = r.x
    extra, bare = curve(room), b.limb("leg")
    F = r.d - rise
    for s in ("Left", "Right"):
        t, q = b.leg(x, s)
        cuff = ease(t, .9, 1.9)
        fold = folds * waves(x, freq, 5, sharp=.7) * ease(t, .15, .6) + break_ * waves(x, (.4, 2.2, .4), 6) * (bump(t - 1.0, .12) + ease(t, 1.6, 1.95))
        tube_ = np.where(t > .1, q - bare(t) - extra(t) - fold + .8 * (1 - ease(t, .1, .4)), 9)
        F = smin(F, tube_, .25)
    F = np.maximum(F, (x[..., 1] - top - .3))
    knee = [b.at[s + "Leg"] for s in ("Left", "Right")]
    c = np.array(colour)

    def cloth(P, N):
        y, xx = P[..., 1], P[..., 0]
        h = .012 * waves(P, (1.6, .8, 1.6), 21) * ease(-y, -b.hip, 1.0 - b.hip) + .010 * waves(P, (.8, 3.0, .8), 22, sharp=.8) * sum(bump(np.linalg.norm(P - k, axis=-1), .7) for k in knee)
        line = np.zeros_like(y)
        if crease:                                          # pressed front crease
            for s in ("Left", "Right"):
                hp, kn, an = (b.at[s + n] for n in ("UpLeg", "Leg", "Foot"))
                cx = np.interp(-y, [-hp[1], -kn[1], -an[1]], [hp[0], kn[0], an[0]])
                h = h + crease * bump(xx - cx, .03) * (N[..., 2] > .3) * ease(hp[1] - y, .2, 1.2)
        seam = bump(xx, .02) * (y > b.crotch + .1) * (np.abs(N[..., 2]) > .4)          # fly and seat seam
        band = bump(y - (top - .32), .015)
        side = bump(P[..., 2] - (b.slice[1](y) + b.slice[2](y)) / 2, .015) * (np.abs(N[..., 0]) > .7)
        h = h - .010 * (seam + band + .7 * side) - .010 * bump(y - b.ground - hem - .22, .015)
        out = c * np.ones(y.shape + (1,))
        if paint:
            out, h = paint(P, N, out, h)
        return out, h
    return b.add("Trousers", r, F, tris, cloth, [lambda p: p[:, 1] - b.ground - hem, lambda p: top - p[:, 1]], weigh=by_side(b), size=size,
                 allow=lambda p, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) < .1)


def shirt_field(b, r, chest, sleeve, waist, shoulder=.08, neck=.05, seat=None, square=2.5, blend=.45, folds=.05, slouch=.06):
    """A loose top with sleeves. chest: room over the skin; waist: [(height, room)] for the tube below the chest;
    sleeve: [(0..2, room)] along the arm."""
    x = r.x
    y = x[..., 1]
    over = chest + (neck - chest) * ease(y, b.neck - .1, b.neck + .35) + (shoulder - chest) * ease(y, b.shoulder + .2, b.shoulder + .7) * (1 - ease(y, b.neck - .1, b.neck + .35))
    F = r.d - over
    fall = curve(waist)
    hang = waves(x, (.9, .12, .9), 11) * folds
    T = b.trunk(x, fall, square=square) - hang * ease(-y, -b.shoulder + .6, -b.hip + .2)
    T = np.where(y < b.shoulder - .35, T, 9)
    T = np.where(y < b.shoulder - .35, T + 1.2 * ease(y, b.shoulder - 1.6, b.shoulder - .35), 9)
    F = np.where(y < min(waist)[0] - .4, T, smin(F, T, blend))
    bare, extra = b.limb("arm"), curve(sleeve)
    for s in ("Left", "Right"):
        t, q = b.arm(x, s)
        bend = bump(t - 1.0, .28) + .7 * ease(t, 1.55, 1.9)
        ring = slouch * waves(x, (1.3, 1.3, 1.3), 12) * bend + .5 * slouch * waves(x, (.8, .8, .8), 13) * ease(t, .1, .5)
        S = np.where((t > .1) & (t < 2.3), q - bare(t) - extra(t) - ring + .8 * (1 - ease(t, .1, .42)), 9)
        F = smin(F, S, .22)
    return F


def sleeve_end(b, at):
    def c(p):
        out = np.full(len(p), 9.0)
        for s in ("Left", "Right"):
            t, q = b.arm(p, s)
            L = np.linalg.norm(b.at[s + "Hand"] - b.at[s + "ForeArm"])
            out = np.where((q < 1.4) & (t > 1.2), np.minimum(out, (at - t) * L), out)
        return out
    return c


def arm_line(b, P, at, w):
    """1 along a ring round both sleeves."""
    k = 0
    for s in ("Left", "Right"):
        t, q = b.arm(P, s)
        k = np.maximum(k, bump((t - at) * 2.6, w) * (q < 1.3) * (np.sign(P[..., 0]) == (1 if s == "Left" else -1)))
    return k


def armhole(b, P, x0, w=.014):
    """The seam where the sleeve is set in."""
    return bump(np.abs(P[..., 0]) - x0 - .10 * (P[..., 1] - b.shoulder), w) * (P[..., 1] > b.shoulder - 1.1)


def cloth_height(P, N, b, seed=31, amount=1.0):
    """Small creases for the normal map: hanging ones on the trunk, twisted ones on the sleeves."""
    arms = ease(np.abs(P[..., 0]), 1.6, 2.1)
    low = ease(b.shoulder - P[..., 1], .5, 3)
    return amount * ((.012 * waves(P, (1.0, .16, 1.0), seed) + .010 * waves(P, (1.6, .25, 1.6), seed + 3, sharp=.5)) * (1 - arms) * (.35 + .65 * low)
                     + .012 * waves(P, (.9, .5, 1.5), seed + 1) * arms + .006 * waves(P, (.5, .8, .5), seed + 2))


def button(P, at, r):
    """Height and mask of a flat round button facing forward."""
    d = np.hypot(P[..., 0] - at[0], P[..., 1] - at[1])
    m = (d < r) & (P[..., 2] > 0)
    holes = sum(np.hypot(P[..., 0] - at[0] - i * r * .25, P[..., 1] - at[1] - j * r * .25) < r * .13 for i in (-1, 1) for j in (-1, 1)) > 0
    return m, .012 * m * (.7 + .3 * (d > r * .7)) - .008 * (m & holes), holes & m


# --- the outfits ----------------------------------------------------------------
@outfit
def koko(b):
    """Long grey tunic with a stand collar and a chest pocket, matching trousers, sandals, knitted cap."""
    c = np.array([.70, .69, .68])
    hem = b.knee + .15
    trousers(b, c * .98, [(0, .12), (.5, .22), (1, .26), (1.6, .26), (2, .20)], .75, b.waist - .4, folds=.05)
    r = b.room([-6.2, hem - .5, -2.4], [6.2, b.neck + .9, 3.2], .09)
    F = shirt_field(b, r, .16, [(0, .16), (.5, .18), (1, .20), (1.6, .20), (1.9, .10), (2.2, .10)],
                    [(hem - 1, .60), (b.hip - .5, .46), (b.waist, .34), (b.shoulder - .4, .16)], folds=.075)
    top = lambda p: b.neck + .46 - .42 * ease(p[..., 2], -.4, .9) - p[..., 1]
    slit = lambda p: np.hypot(np.maximum(b.hip - .75 - p[..., 1], 0) * 0 + np.abs(p[..., 2] - (b.slice[1](p[..., 1]) + b.slice[2](p[..., 1])) / 2), 0) - .30 * ease(b.hip - .7 - p[..., 1], 0, 1.6) + 9 * (p[..., 1] > b.hip - .7) + 9 * (np.abs(p[..., 0]) < 1.1)
    low = lambda p: p[..., 1] - hem - .55 * ease(1.0 - np.abs(p[..., 2] - .1), 0, .75) * (np.abs(p[..., 0]) > .9)
    neck_open = lambda p: np.maximum(np.abs(p[..., 0]) - .30 * ease(p[..., 1], b.neck - .62, b.neck + .1), np.where(p[..., 2] > .2, b.neck - .62 - p[..., 1], 9))
    pocket = (.95, b.shoulder - 1.25)

    def cloth(P, N):
        x, y = P[..., 0], P[..., 1]
        front = N[..., 2] > .1
        h = cloth_height(P, N, b)
        plack = (y > b.shoulder - 2.1) & (y < b.neck + .1) & front & (P[..., 2] > .3)
        h += .010 * plack * (np.abs(x) < .17) - .012 * bump(np.abs(x) - .17, .012) * plack - .012 * bump(y - b.shoulder + 2.1, .014) * (np.abs(x) < .17) * front
        dx, dy = np.abs(x - pocket[0]) - .48, np.abs(y - pocket[1]) - .55
        e = np.maximum(np.maximum(dx, dy), (np.abs(x - pocket[0]) + (pocket[1] - y) - .92) * .7)
        h += .010 * (e < 0) * front - .013 * bump(e, .012) * front - .008 * bump(e + .06, .010) * front - .010 * bump(y - pocket[1] - .40, .012) * (dx < 0) * front
        h -= .010 * armhole(b, P, 1.72) + .010 * arm_line(b, P, 1.82, .035) + .010 * bump(y - (b.neck + .06 - .25 * ease(P[..., 2], -.3, .9)), .014) * (np.abs(x) < 1.1)
        h -= .009 * bump(low(P) - .14, .014)
        a = c * np.ones(y.shape + (1,))
        for i in range(4):
            m, q, holes = button(P, (0, b.neck - .02 - i * .52), .055)
            a[m] = [.86, .85, .82]; a[holes] = [.3, .3, .3]; h = np.where(m, h + q, h)
        return a, h
    b.add("Tunic", r, F, 15000, cloth, [top, low, slit, neck_open, sleeve_end(b, 2.02)], weigh=skirted(b), size=2048, calm=10)
    knitted_cap(b)
    sandals(b)


def knitted_cap(b):
    pass


def sandals(b):
    pass
