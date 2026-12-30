"""The outfits that build.py cannot make from the ready-made shirt: each one is a function that cuts and paints its pieces."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter1d
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import trimesh
from shapely.geometry import MultiPoint
from hair import strand_texture
from pathlib import Path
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


def drop_scraps(v, f, share=.02):
    m = trimesh.Trimesh(v, f, process=False); lab = trimesh.graph.connected_component_labels(m.face_adjacency, node_count=len(f)); f = np.asarray(f)[np.bincount(lab)[lab] > share * len(f)]
    used, back = np.unique(f, return_inverse=True); return v[used], back.reshape(-1, 3)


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
        self.cut_shirt = self.cut_legs = None
        if any("asian-male-young" in t or "asian-male-old" in t for t in who["targets"]):
            self.follow_pattern()                           # men's clothes have the cut of the first character's
        arm = sum(weights[:, self.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand"))
        if "enlarge" in who:                                # a baby's short arms leave the fingers next to the belly
            arm = sum(weights[:, i] for n, i in self.J.items() if "Arm" in n or "Hand" in n)
        t = self.used[arm[self.used] < .25]                 # outline of the trunk and legs, slice by slice
        t = (base if self.cut_shirt is None else self.cut_shirt.v)[t]; t = t[np.abs(t[:, 0]) < 2.4]
        ys = np.arange(ground, self.shoulder + .3, .25)
        near = [t[np.abs(t[:, 1] - y) < .3] for y in ys]
        rows = np.array([(np.abs(p[:, 0]).max(), p[:, 2].min(), p[:, 2].max()) if len(p) > 3 else (np.nan,) * 3 for p in near])
        ok = ~np.isnan(rows[:, 0])
        self.slice = [lambda y, c=gaussian_filter(rows[ok, k], 1.0): np.interp(y, ys[ok], c) for k in range(3)]
        g = ys[ok]; chest = g < self.shoulder - .5           # the same outline for loose cloth, which falls straight from its widest point
        hung = []
        for k, sign in ((0, 1), (1, -1), (2, 1)):
            c = self.slice[k](g) * sign
            c[chest] = np.maximum.accumulate(c[chest][::-1])[::-1]
            hung.append(lambda y, c=gaussian_filter(c, 1.2) * sign: np.interp(y, g, c))
        self.hung = hung
        self.pieces, self.hidden, self.sole, self.covered, self.ink, self.barefoot = [], set(), None, None, None, False

    def follow_pattern(self):
        """The body as it looks in the approved shirt and jeans: pola-pria.npz says how far those stand off every skin point."""
        cut = np.load(Path(__file__).with_name("pola-pria.npz")); n = len(self.base)
        e = np.array([(a, c) for f in self.polys for a, c in zip(f, f[1:] + f[:1])]); e = np.vstack([e, e[:, ::-1]])
        deg = np.maximum(np.bincount(e[:, 0], minlength=n), 1)

        def spread(d, times):
            for _ in range(times):
                d = np.where(fixed, d, np.bincount(e[:, 0], d[e[:, 1]], n) / deg)
            return d
        belt = float(cut["belt"])                           # everything round the belt follows the hips, so that it stays together when he sits
        k = ((1 - ease(np.abs(self.base[:, 1] - belt), .15, .75)) * (np.abs(self.base[:, 0]) < 2.1))[:, None]
        self.w = self.w * (1 - k) + np.eye(len(self.J))[self.J["Hips"]] * k; self.body = Body(self.base, self.polys, self.w)
        normal = np.zeros((n, 3)); normal[self.used] = trimesh.Trimesh(self.base, self.body.tri, process=False).vertex_normals[self.used]
        shirt, legs = cut["shirt"], cut["trousers"]
        free = self.w[:, [self.J[s + k] for s in ("Left", "Right") for k in ("Foot", "ToeBase")]].sum(1) > .5
        for name, d in (("cut_shirt", np.where(np.isnan(shirt), legs + .02, shirt)), ("cut_legs", np.where(np.isnan(legs), shirt - .04, legs))):
            fixed = ~np.isnan(d) & ~free
            still = (self.base[:, 1] > self.neck + .1) | free | (np.abs(self.base[:, 0]) > np.abs(self.at["LeftHand"][0]))
            fixed |= still; d = spread(np.where(still, 0, np.nan_to_num(d)), 60)
            fixed = still; d = spread(d, 4)
            setattr(self, name, Body(self.base + normal * d[:, None], self.polys, self.w))
        self.waist = belt + .02                # and the belt sits where his does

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

    def limb(self, kind, straight=False):
        """Thickness of the bare limb as a function of the position along it."""
        form = self.cut_legs if kind == "leg" else self.cut_shirt
        t, r = getattr(self, kind)((self.base if form is None else form.v)[self.used], "Left")
        g = np.linspace(.35, 1.8, 16)
        m = [np.percentile(r[(np.abs(t - c) < .06) & (r < 1.3)], 80) for c in g]
        if kind == "leg" and straight:                      # loose cloth skips the hollow above and below the calf
            m = np.maximum(m, np.interp(g, [.6, 1.35, 1.8], [m[3], np.max(m[8:12]), m[-1] + .06]))
        return lambda x: np.interp(x, g, m)

    def trunk(self, p, room, front=None, back=None, side=None, square=2.4, loose=1.0):
        """An even tube round the trunk: room (and front/back/side extras) are functions of height.
        loose: 0 follows the waist, 1 falls straight from the chest."""
        y = p[..., 1]
        nil = lambda y: 0
        k = loose(y) if callable(loose) else loose
        s = [(lambda y, a=a, h=h: a(y) * (1 - k) + h(y) * k) for a, h in zip(self.slice, self.hung)]
        a = s[0](y) + room(y) + (side or nil)(y)
        z0, z1 = s[1](y) - room(y) - (back or nil)(y), s[2](y) + room(y) + (front or nil)(y)
        c, b = (z0 + z1) / 2, (z1 - z0) / 2
        q = (np.abs(p[..., 0] / a) ** square + np.abs((p[..., 2] - c) / b) ** square) ** (1 / square)
        return (q - 1) * np.minimum(a, b)

    def skirt(self, p, low, hip=.07, flare=.45, depth=.30, top=.04, square=2.1):
        """A skirt or the lower part of a dress: it follows waist and hips closely, and only below the hips widens in a
        straight line, by `flare` to each side and `depth` to the front and back at height `low`. No bulge at the belly."""
        ys = np.linspace(self.ground - 1.5, self.shoulder, 240); h = self.hip - .45; wide = np.clip((h - ys) / max(h - low, .1), 0, 1.3)
        room = top + (hip - top) * ease(self.waist + .3 - ys, 0, self.waist + .3 - h); cols = []
        for k, sign, more in ((0, 1, flare), (1, -1, depth), (2, 1, depth)):
            c = self.slice[k](ys) * sign; body = self.slice[k](np.minimum(self.waist, np.maximum(ys, h))) * sign
            if k:                                            # in front and behind the cloth falls from belly and seat
                start = ys <= self.waist; q = np.where(start, c + .16 * (self.waist - ys), -9); fall = np.maximum.accumulate(q[::-1])[::-1] - .16 * (self.waist - ys)
                body = np.where(ys > h, np.where(start, fall, c), fall[np.searchsorted(ys, h)])
            c = np.where(ys > self.waist, c, body) + room + more * wide
            cols.append(gaussian_filter(c, .28 / (ys[1] - ys[0]), mode="nearest") * sign)
        a, z0, z1 = (np.interp(p[..., 1], ys, c) for c in cols); c, d = (z0 + z1) / 2, (z1 - z0) / 2
        return ((np.abs(p[..., 0] / a) ** square + np.abs((p[..., 2] - c) / d) ** square) ** (1 / square) - 1) * np.minimum(a, d)

    def room(self, lo, hi, h, soft=.12):
        return Room(self.body, lo, hi, h, soft)

    def add(self, name, r, field, tris, paint, clips=(), hide=.3, allow=None, calm=6, weigh=None, whole=False, smooth=1, crumbs=False, **k):
        """Cut a piece out of `field`, trim it with `clips` (functions that are positive where cloth stays), and paint it."""
        v, f = r.cut(field, tris, whole)
        v = even(v, f, smooth, .5)
        for c in clips:
            v, f = clip(v, f, c(v))
        if crumbs:                                           # scraps that a torn edge cuts loose
            v, f = drop_scraps(v, f)
        w = self.body.weights(v, allow)
        w = even(w, f, calm, .7)
        if weigh:
            w = weigh(v, w)
        w = np.maximum(w, 0); w /= w.sum(1, keepdims=True)
        p = Piece(name, v, f, w, paint, **k)
        self.pieces.append(p)
        if hide is not None:                                # skin well under the cloth is left out
            b = self.base[self.used]
            deep = r.at(field, b) < (-.03 if self.cut_shirt is None else .25)       # the men's cut lies inside the bare chest here and there
            inside = ((b > r.lo) & (b < r.lo + (np.array(field.shape) - 1) * r.h)).all(1)
            for c in clips:
                deep &= c(b) > (hide if self.cut_shirt is None else min(hide, .14))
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
        seat = {p.name: p for p in self.pieces}
        legs = seat.get("Trousers") or (seat.get("Gown") or seat.get("Robe") or self.pieces[0])        # what touches a chair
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


def trousers(b, colour, room, hem, top, tris=9000, rise=.10, crease=.0, folds=.02, paint=None, size=1024, freq=(1.0, .35, 1.0), break_=.022, under=None, edge=None):
    """room: extra radius from hip to ankle as [(0..2, r)], hem: height above the ground, top: height of the waistband."""
    lo, hi = [-2.9, b.ground - .1, -1.9], [2.9, top + .35, 2.3]
    r = b.room(lo, hi, .085)
    x = r.x
    extra, bare = curve(room), b.limb("leg", b.cut_legs is None)
    F = r.d - rise + 2 * ease(b.knee + .6 - x[..., 1], 0, 1.2)      # no cloth on the feet
    near = (.2, .2, .75)
    if b.cut_legs is not None:                              # the room asked for counts from a plain pair of jeans
        asked = extra; extra = lambda t: np.maximum(asked(t) - np.interp(t, [0, 1, 1.5, 2], [.05, .06, .08, .20]), 0); near = (1.3, 1.35, 1.7)
        t = np.where(x[..., 0] > 0, b.leg(x, "Left")[0], b.leg(x, "Right")[0])
        F = r.shape(b.cut_legs) - extra(t) - .6 * folds * waves(x, freq, 5, sharp=.7) * ease(t, .15, .6) + 2 * ease(b.ankle + 1.5 - x[..., 1], 0, 1.1)
        y = x[..., 1]; F = smin(F, np.maximum.reduce([np.abs(x[..., 0]) - .75, b.slice[1](y) + .02 + .22 * x[..., 0] ** 2 + .9 * np.maximum(b.crotch + .40 - y, 0) ** 2 - x[..., 2], x[..., 2], b.crotch - .55 - y]) + .5 * ease(y, b.waist - .5, b.waist - .1), .2) + .07 * ease(y, top - .42, top - .2)      # the seat is one smooth cloth
    for s in ("Left", "Right"):
        t, q = b.leg(x, s)
        cuff = ease(t, .9, 1.9)
        fold = folds * waves(x, freq, 5, sharp=.7) * ease(t, .15, .6) + break_ * waves(x, (.4, 2.2, .4), 6) * (bump(t - 1.0, .12) + ease(t, 1.6, 1.95))
        tube_ = np.where(t > near[0], q - bare(t) - extra(t) - fold + .8 * (1 - ease(t, *near[1:])), 9)
        F = smin(F, tube_, .25)
    if b.cut_legs is None:                                  # full calves stay inside the cloth
        F = np.minimum(F, r.d - .06 + 2 * ease(b.ankle + .7 - x[..., 1], 0, .5) + 2 * ease(x[..., 1], b.knee, b.knee + .5))
    F = np.maximum(F, (x[..., 1] - top - .3))
    if under:                                               # stay inside the top that hangs over them
        q, G, low = under
        F = np.maximum(F, np.where(x[..., 1] > low, q.at(G, x.reshape(-1, 3)).reshape(F.shape) + .10, -9))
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
    return b.add("Trousers", r, F, tris, cloth, [lambda p: p[:, 1] - b.ground - hem - (edge(p) if edge else 0), lambda p: top - p[:, 1]], weigh=by_side(b), size=size, hide=.3 if b.cut_legs is None else .04,
                 allow=lambda p, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) < .1)


def shirt_field(b, r, chest, sleeve, waist, shoulder=.08, neck=.05, seat=None, square=2.5, blend=.45, folds=.05, slouch=.06, loose=1.0, tucked=False, bare=False, skirt=None):
    """A loose top with sleeves. chest: room over the skin; waist: [(height, room)] for the tube below the chest;
    sleeve: [(0..2, room)] along the arm. skirt: for a dress, what `Fitting.skirt` needs for the part below the waist."""
    x = r.x
    y = x[..., 1]
    over = chest + (neck - chest) * ease(y, b.neck - .1, b.neck + .35) + (shoulder - chest) * ease(y, b.shoulder + .2, b.shoulder + .7) * (1 - ease(y, b.neck - .1, b.neck + .35))
    extra = curve(sleeve)
    for s in ("Left", "Right"):                             # the sleeve is an even layer over the arm, creased at elbow and cuff
        t, q = b.arm(x, s)
        bend = bump(t - 1.0, .28) + .7 * ease(t, 1.55, 1.9)
        ring = slouch * waves(x, (1.3, 1.3, 1.3), 12) * bend + .5 * slouch * waves(x, (.8, .8, .8), 13) * ease(t, .3, .7)
        on = ease(t, .0, .55) * (1 - ease(q, 1.3, 1.9))
        over = over * (1 - on) + (extra(t) + ring) * on
    F = r.d - over
    fall = curve(waist)
    if b.cut_shirt is not None:                             # the room asked for counts from the approved shirt
        usual = .11 + .0 * y
        for s in ("Left", "Right"):
            t, q = b.arm(x, s); usual = np.where(q < 1.4, np.interp(t, [0, .4, 1, 1.4], [.09, .11, .13, .08]), usual)
        F = r.shape(b.cut_shirt) - np.maximum(over - usual, .25 * over - .02) * ease(-y, -b.neck, -b.neck + .5) - .03 * ease(y, b.neck - .5, b.neck)
        for s in ("Left", "Right"):                         # his sleeves are rolled up, so below that the cloth is measured from the arm
            t, q = b.arm(x, s); k = ease(t, 1.2, 1.45) * (q < 1.4); F = F * (1 - k) + (r.d - over) * k
        F = np.minimum(F, r.d - .035 + .5 * ease(np.abs(x[..., 0]), 1.25, 1.75) + .5 * ease(b.shoulder + .5 - y, 0, .4)) if not bare else np.minimum(F, r.d - over)
        if tucked:                                          # drawn in under the belt
            return F + .15 * ease(b.waist + .42 - y, 0, .3)
        asked = fall; fall = lambda y: np.maximum(asked(y) - .13, .25 * asked(y))
    hang = waves(x, (.9, .12, .9), 11) * folds
    T = b.trunk(x, fall, square=square, loose=loose)
    if skirt:
        k = ease(b.waist + .7 - y, 0, .9); T = T * (1 - k) + b.skirt(x, square=square, **skirt) * k
    T = T - hang * ease(-y, -b.shoulder + .6, -b.hip + .2)
    T = np.where(y < b.shoulder - .35, T + .9 * ease(y, b.shoulder - 2.6, b.shoulder - .35), 9)
    F = np.where(y < min(waist)[0] - .4, T, smin(F, T, blend))
    return F


def sleeve_end(b, at, start=1.2):
    def c(p):
        out = np.full(len(p), 9.0)
        for s in ("Left", "Right"):
            t, q = b.arm(p, s)
            L = np.linalg.norm(b.at[s + "Hand"] - b.at[s + "ForeArm"]) if at > 1 else np.linalg.norm(b.at[s + "ForeArm"] - b.at[s + "Arm"])
            out = np.where((q < 1.4) & (t > start), np.minimum(out, (at - t) * L), out)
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
    r = b.room([-6.2, hem - .5, -2.4], [6.2, b.neck + .9, 3.2], .09)
    F = shirt_field(b, r, .16, [(0, .10), (.5, .11), (1, .15), (1.6, .17), (1.9, .12), (2.2, .12)],
                    [(hem - 1, .42), (b.hip - .5, .22), (b.waist, .15), (b.shoulder - .4, .14)], folds=.06, loose=.6)
    trousers(b, c * .98, [(0, .04), (.5, .06), (1, .12), (1.6, .18), (2, .16)], .75, b.waist - .4, folds=.03, under=(r, F, hem + .1))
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


def head_room(b, h=.05, soft=.14, low=0, wide=.5):
    """Space round the head, from `low` below the chin."""
    m = b.base[b.used]; m = m[m[:, 1] > b.chin[1] + .4]
    return b.room([m[:, 0].min() - wide, b.chin[1] - low, m[:, 2].min() - wide], [m[:, 0].max() + wide, m[:, 1].max() + wide, m[:, 2].max() + wide], h, soft)


def on_head(b):
    w = b.bone(Head=1)
    return lambda v, _: np.tile(w, (len(v), 1))


def knitted_cap(b, front=7.18, back=6.9, colour=(.90, .89, .86)):
    """White skullcap with an eyelet pattern."""
    r = head_room(b)
    top, mid = b.base[b.used][:, 1].max(), b.at["Head"][2] + .4
    edge = lambda p: p[..., 1] - (back + (front - back) * ease(p[..., 2], -.8, 1.3))
    F = r.d - .10 - .06 * ease(r.x[..., 1], front, top)

    def knit(P, N):
        e, a = edge(P), np.arctan2(P[..., 0], P[..., 2] - mid)
        R = np.hypot(P[..., 0], P[..., 2] - mid)
        rib = np.sin(a * 110)
        k = a * 14 / np.pi
        row = (e - .30) / .11
        zig = np.abs(((k + .5) % 1) - .5) * 2               # diamonds between the border and the crown
        dia = np.abs(np.abs(e - .56) / .24 + zig - 1)
        hole = ((np.sin(a * 56 + np.pi * (np.floor(row) % 2)) > .35) & (np.abs(row % 1 - .5) < .28) & (e > .28) & (e < .86) & (dia > .22)).astype(float)
        crown = e >= .92
        ring_ = np.sin(R * 62) * .5
        h = .006 * rib * (e < .22) + .012 * bump(e - .24, .02) + .012 * bump(e - .90, .02) - .016 * gaussian_filter(hole, 1) + .006 * ring_ * crown + .004 * rib * (~crown & (e >= .22))
        h = h + .010 * bump(dia, .16) * (e > .28) * (e < .86)
        out = np.array(colour) * (1 - .30 * gaussian_filter(hole, .8))[..., None]
        return out, h
    b.covered = lambda p: edge(p) > .15
    b.add("Cap", r, F, 2600, knit, [edge], weigh=on_head(b), size=1024, hide=.25, smooth=0)


class Foot:
    """Outline of a foot seen from above and rulers along it."""

    def __init__(self, b, side):
        self.side, s = side, 1 if side == "Left" else -1
        v = b.base[b.used]
        self.v = v = v[(v[:, 0] * s > 0) & (v[:, 1] < b.at[side + "Foot"][1])]
        self.low, self.heel, self.toe = v[:, 1].min(), v[:, 2].min(), v[:, 2].max()
        self.shape = MultiPoint(v[v[:, 1] < self.low + .45][:, [0, 2]]).convex_hull

    def u(self, p):
        return (p[..., 2] - self.heel) / (self.toe - self.heel)


def slab(shape, y0, y1, bevel=.05, step=.12):
    """A sole: the outline pulled up from y0 to y1 with a rounded edge."""
    ring = shape.segmentize(step).exterior
    n = int(ring.length / step)
    rows = []
    for d, y in ((-bevel, y0), (0, y0 + bevel), (0, y1 - bevel * .4), (-bevel * .4, y1)):
        q = shape.buffer(d).exterior
        k = np.array([q.interpolate(i / n, normalized=True).coords[0] for i in range(n)])
        j = np.hypot(*(k - np.array(ring.coords[0])).T).argmin()      # start every row at the same place
        rows.append(np.insert(np.roll(k, -j, 0), 1, y, 1))
    v = np.vstack(rows); f = []
    for r in range(3):
        for i in range(n):
            a, c, d, e = r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i
            f += [(a, c, d), (a, d, e)]
    for r, o in ((0, 1), (3, -1)):
        v = np.vstack([v, v[r * n:r * n + n].mean(0)]); f += [(r * n + (i + 1) % n, r * n + i, len(v) - 1)[::o] for i in range(n)]
    f = np.array(f)
    return v, f if trimesh.Trimesh(v, f, process=False).volume > 0 else f[:, ::-1]


def foot_weights(b, side, v):
    """Soles bend at the ball of the foot."""
    k = ease(v[:, 2], b.at[side + "ToeBase"][2] - .15, b.at[side + "ToeBase"][2] + .25)[:, None]
    return b.bone(**{side + "Foot": 1}) * (1 - k) + b.bone(**{side + "ToeBase": 1}) * k


def soles(b, colour, wide=.07, top=.10, rough=.8, name="Sole", trim=None):
    """Soles under both feet. The person stands on them, so b.ground is their underside."""
    parts, w = [], []
    for s in ("Left", "Right"):
        t = Foot(b, s)
        v, f = slab(t.shape.buffer(wide), b.ground, t.low + top)
        parts.append((v, f)); w.append(foot_weights(b, s, v))
    v, f = join(*parts)
    b.solid(name, v, f, np.vstack(w), colour, rough)
    b.sole = v


def barefoot(b):
    """No shoes: the person stands on the skin of the feet."""
    b.sole = np.vstack([Foot(b, s).v for s in ("Left", "Right")])
    b.barefoot = True


def sandals(b, colour=(.17, .13, .11), sole=(.10, .085, .08)):
    """Leather sandals: two straps over the foot and one round the heel."""
    soles(b, sole, .09, .05)
    for s in ("Left", "Right"):
        t = Foot(b, s)
        r = b.room([t.v[:, 0].min() - .3, t.low - .2, t.heel - .3], [t.v[:, 0].max() + .3, b.at[s + "Foot"][1] + .5, t.toe + .3], .04, .07)
        out = 1 if s == "Left" else -1

        def straps(p, t=t, out=out):
            u, y = t.u(p), p[..., 1] - t.low
            x = (p[..., 0] - t.shape.centroid.x) * out
            fore = .105 - np.abs(u - .70 + .10 * x)
            step = .085 - np.abs(u - .47 - .22 * x)
            heel = np.minimum(.10 - np.abs(y - .62 - .35 * np.maximum(u - .1, 0)) * .8, (.42 - u))
            return np.maximum(np.maximum(fore, step), heel) * 2

        def leather(P, N, t=t):
            e = straps(P)
            h = -.012 * bump(e - .05, .012) + .004 * waves(P, (3, 3, 3), 41)
            return np.array(colour) * (1 + .10 * waves(P, (1.2, 1.2, 1.2), 42))[..., None], h
        b.add("Straps" + s, r, r.d - .055, 2600, leather, [straps, lambda p, t=t: p[..., 1] - t.low - .02], size=512, hide=None, smooth=0, calm=1, thick=.03, turn=.06, rough=.6)


# --- shared parts, second half ---------------------------------------------------
TAPERED = [(0, .05), (.5, .05), (1, .05), (1.4, .05), (1.8, .13), (2, .16)]
SLACKS = [(0, .05), (.5, .05), (1, .06), (1.4, .07), (1.8, .22), (2, .26)]
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def stamp(text, at, height, turn=0.0, font=FONT):
    """A word printed on the cloth: returns f(a, b) in 0..1 for coordinates in the plane of the print."""
    size = 160
    f = ImageFont.truetype(font, size)
    x0, y0, x1, y1 = f.getbbox(text)
    im = Image.new("L", (x1 - x0 + 16, y1 - y0 + 16)); ImageDraw.Draw(im).text((8 - x0, 8 - y0), text, fill=255, font=f)
    m = np.asarray(im, float) / 255
    k = (y1 - y0) / height
    c, s = np.cos(turn), np.sin(turn)

    def ink(a, b):
        a, b = a - at[0], b - at[1]
        a, b = a * c + b * s, -a * s + b * c
        return map_coordinates(m, [m.shape[0] / 2 - b * k, m.shape[1] / 2 + a * k], order=1, cval=0)
    return ink


def box(P, at, half, corner=.0):
    """Signed distance to a rectangle on the front, with cut lower corners."""
    dx, dy = np.abs(P[..., 0] - at[0]) - half[0], np.abs(P[..., 1] - at[1]) - half[1]
    e = np.maximum(dx, dy)
    if corner:
        e = np.maximum(e, (np.abs(P[..., 0] - at[0]) + at[1] - P[..., 1] - half[0] - half[1] + corner) * .7)
    return e


def shoes(b, colour, sole, top=1.0, mouth=.72, low=.42, round_=.10, paint=None, thick=.12, rough=.75, band=None):
    """Closed shoes around the foot. top: height at the heel, low: height over the instep, mouth: where the opening ends (0 heel, 1 toe)."""
    soles(b, sole, .065, thick, .85)
    for s in ("Left", "Right"):
        t = Foot(b, s)
        r = b.room([t.v[:, 0].min() - .35, t.low - .2, t.heel - .35], [t.v[:, 0].max() + .35, b.at[s + "Foot"][1] + .8, t.toe + .35], .05, .12)
        F = np.minimum(r.d - round_, gaussian_filter(r.skin, .7) - .055)
        edge = lambda p, t=t: t.low + low + (top - low) * (1 - ease(t.u(p), .12, mouth)) + 9 * (t.u(p) > mouth + .05) - p[..., 1]
        rim = lambda p, t=t: np.maximum(edge(p), (t.u(p) - mouth) * 2.4)

        def skin(P, N, t=t):
            c = np.array(colour) * np.ones(P.shape)
            h = -.010 * bump(rim(P) - .07, .012) + .003 * waves(P, (4, 4, 4), 51)
            return paint(P, N, c, h, t) if paint else (c, h)
        b.add("Shoe" + s, r, F, 1500, skin, [rim, lambda p, t=t: p[..., 1] - t.low - .02], size=512, hide=.05, smooth=1, calm=2, thick=.04, turn=.12, rough=rough)


def collar(b, r, F, colour, stand=.30, fall=.42, front=.5, spread=.42, gap=.0, tip=.28, back=.42, lean=.10, name="Collar", paint=None):
    """A folded shirt collar laid round the neck opening of the top in field F.
    front/back: height of its foot above the shoulder line's neck joint; tip: extra length of the points."""
    ax = np.array([0, 0, b.at["Neck"][2] + .12])
    n = 48
    a = np.linspace(gap, 2 * np.pi - gap, n)                # from the front, round the back
    d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    f = (1 + np.cos(a)) / 2                                 # 1 in front, 0 behind
    y0 = b.neck + back + (front - back) * f ** 1.2

    def radius(y):
        p = ax + d * 0; p[:, 1] = y
        t = np.linspace(.2, 2.6, 80)
        q = r.at(F, (p[:, None] + d[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(n, -1)
        i = (q > 0).argmax(1)
        return t[i]
    base = gaussian_filter(radius(y0 - .05), 2)
    point = np.exp(-(np.minimum(a - gap, 2 * np.pi - gap - a) / .55) ** 2)
    rows = []
    for k, (out, up) in enumerate([(-.01, -.10), (.03, stand * .5), (.03 + lean, stand), (.09 + lean, stand + .02), (.13 + lean, stand - .06), (.18 + lean, stand - fall * .55), (.22 + lean, stand - fall)]):
        rad = base + out + (spread * .25 * point * max(0, k - 3) / 3)
        y = y0 + up - (tip * point * max(0, k - 3) / 3)
        rows.append(np.stack([ax[0] + d[:, 0] * rad, y, ax[2] + d[:, 2] * rad], 1))
    v = np.vstack(rows); m = len(rows)
    fall_ = v.reshape(m, n, 3)
    for i in range(4, m):                                   # keep the leaf outside the cloth below it
        q = r.at(F, fall_[i])
        fall_[i] += d * np.maximum(.05 - q, 0)[:, None] * 1.2
    v = fall_.reshape(-1, 3)
    tri = []
    for i in range(m - 1):
        for j in range(n - 1):
            p = i * n + j
            tri += [(p, p + 1, p + n + 1), (p, p + n + 1, p + n)]
    tri = np.array(tri)
    c = np.array(colour)

    def cloth(P, N):
        return (c * np.ones(P.shape)) if paint is None else paint(P, N), .004 * waves(P, (2, 2, 2), 61)
    w = b.body.weights(v, lambda p, w: w[:, b.J["Head"]] < .5)
    w = np.maximum(even(w, tri, 6, .7), 0); w /= w.sum(1, keepdims=True)
    p = Piece(name, v, tri, w, cloth, size=512, thick=.03, turn=.05)
    b.pieces.append(p)
    return p


def clear(r, F, p, margin, rounds=8):
    """Move points out along the field until they are `margin` away from the cloth."""
    p = p.copy()
    for _ in range(rounds):
        g = unit(np.stack([r.at(F, p + e * r.h) - r.at(F, p - e * r.h) for e in np.eye(3)], 1))
        p += g * np.clip(margin - r.at(F, p), 0, .1)[:, None]
    return p


def lanyard(b, over, r, F, colour, low, card=None, width=.13, back=None, half=.62):
    """A ribbon from the back of the neck down to a card on the chest."""
    back = back or b.neck + .34
    n0 = back - .04
    pts = []
    for s in (1, -1):
        k = np.linspace(0, 1, 26)
        x = s * half * (1 - ease(k, .0, 1.0) ** 1.2) + s * .03
        y = n0 + (low - n0) * k
        pts.append(np.stack([x, y, 0 * k], 1))
    path = np.vstack([pts[0], pts[1][::-1]])
    path[:, 2] = 3
    pos, nn, ww = b.drop(path, np.tile(Z, (len(path), 1)), over, reach=3)
    ok = ~np.isnan(pos[:, 0]); pos, nn, ww = pos[ok], nn[ok], ww[ok]
    pos = gaussian_filter(pos, (1.2, 0)) + nn * .06
    i0, i1 = pos[0], pos[-1]                                # close it behind the neck, resting on the cloth
    ax = np.array([0, 0, b.at["Neck"][2] + .1])
    a0, a1 = np.arctan2(i0[0], i0[2] - ax[2]), np.arctan2(i1[0], i1[2] - ax[2])
    q = np.linspace(a1 % (2 * np.pi), a0 % (2 * np.pi), 18)[1:-1]
    d = np.stack([np.sin(q), 0 * q, np.cos(q)], 1)
    y = i0[1] + (back - i0[1]) * np.sin(np.linspace(0, np.pi, 18)[1:-1]) 
    t = np.linspace(.2, 2.6, 100)
    line = ax + d[:, None] * t[None, :, None]; line[..., 1] = y[:, None]
    far = t[(r.at(F, line.reshape(-1, 3)).reshape(len(q), -1) > .05).argmax(1)]
    ends = [np.hypot(i[0], i[2] - ax[2]) for i in (i1, i0)]
    far = gaussian_filter(np.concatenate([[ends[0]] * 3, far, [ends[1]] * 3]), 1.2)[3:-3]
    loop = ax + d * far[:, None]; loop[:, 1] = y
    ring_ = gaussian_filter(np.vstack([pos, loop]), (1.5, 0), mode="wrap")
    ring_ = clear(r, F, ring_, .09)
    nr = np.vstack([nn, unit(d + [0, .4, 0])])
    v, f = tube(ring_, width / 2, 4, .25, nr, closed=True)
    w = np.vstack([ww, b.body.weights(loop, lambda p, w: w[:, b.J["Head"]] < .5)])
    b.solid("Lanyard", v, f, np.repeat(w, 4, 0), colour, .7)
    k = len(pts[0])
    at = pos[np.argmin(pos[:, 1])]
    if card:
        cw, ch = .30, .46
        y1 = at[1] - .10
        g = np.array([[x, y, 0] for y in np.linspace(y1, y1 - 2 * ch, 5) for x in (-cw, cw)])
        g[:, 2] = 3
        hit, hn, hw = b.drop(g, np.tile(Z, (len(g), 1)), over, reach=3)
        z = np.nanmax(hit[:, 2]) + .07
        v = np.array([[x, y, zz] for zz in (z, z - .035) for y in (y1, y1 - 2 * ch) for x in (-cw, cw)]) + [at[0], 0, 0]
        f = np.array([(0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)])
        one = ww[np.argmin(pos[:, 1])]

        def face(P, N):
            a, e = (P[..., 0] - at[0]) / cw, (y1 - P[..., 1]) / ch
            out = np.ones(P.shape) * [.95, .96, .95]
            out[e < .45] = card
            head = np.hypot(a, (e - .85) * 1.4) < .26
            body = (np.hypot(a / 1.4, (e - 1.36) * 1.3) < .30) & (e < 1.32)
            out[(np.abs(a) < .55) & (e > .55) & (e < 1.32)] = [.75, .84, .90]
            out[head] = [.62, .42, .30]; out[body] = [.25, .30, .32]
            for i, (y, l) in enumerate([(1.45, .7), (1.60, .5), (1.72, .6)]):
                out[(np.abs(e - y) < .035) & (np.abs(a) < l)] = .25
            return out, 0 * a
        b.pieces.append(Piece("Card", v, f, np.tile(one, (8, 1)), face, size=256, thick=0, rough=.35, fine=0))


def peci(b, colour, front=7.52, back=7.10, height=8.5, fold=True):
    """A tall cap with an oval crown."""
    r = head_room(b, .055, .16, wide=.7)
    x, y, z = np.moveaxis(r.x, -1, 0)
    edge = lambda p: p[..., 1] - (back + (front - back) * ease(p[..., 2], -.8, 1.4))
    h = b.base[b.used]; h = h[(h[:, 1] > front - .15) & (h[:, 1] < front + .25)]
    a, z0, z1 = np.abs(h[:, 0]).max() + .11, h[:, 2].min() - .12, h[:, 2].max() + .12
    k = 1 - .10 * ease(y, front, height)
    q = (np.abs(x / a) ** 2.3 + np.abs((z - (z0 + z1) / 2) / ((z1 - z0) / 2)) ** 2.3) ** (1 / 2.3)
    crown = height - .10 * (x / a) ** 2 - .05 * ease(-z, -.6, .8)
    F = smax((q - k) * a, y - crown, .12)
    F = np.minimum(F, r.d - .06)                            # never thinner than the head

    def felt(P, N):
        e = edge(P)
        h = -.010 * bump(e - .10, .014) - .012 * bump(P[..., 1] - height + .20, .018) * (np.abs(N[..., 1]) < .8) - .010 * bump(P[..., 0], .014) * (N[..., 1] > .6)
        return np.array(colour) * np.ones(P.shape), h + .004 * waves(P, (1.2, 1.2, 1.2), 71)
    b.covered = lambda p: edge(p) > .15
    b.add("Cap", r, F, 2200, felt, [edge], weigh=on_head(b), size=512, hide=.2, smooth=1)


def smax(a, b, k):
    return -smin(-a, -b, k)


# --- more outfits ----------------------------------------------------------------
@outfit
def rompi(b):
    """White stand-collar shirt under a green field vest, with a lanyard, a white peci and dark trousers."""
    white, green = np.array([.90, .90, .88]), np.array([.40, .45, .28])
    hem = b.crotch + .10
    r = b.room([-6.2, hem - .5, -2.4], [6.2, b.neck + .9, 3.2], .09)
    S = shirt_field(b, r, .13, [(0, .09), (.5, .10), (1, .14), (1.6, .17), (1.9, .13), (2.2, .13)],
                    [(hem - 1, .26), (b.hip, .24), (b.waist, .20), (b.shoulder - .4, .13)], folds=.05, loose=.8)
    trousers(b, [.17, .17, .175], SLACKS, .34, b.waist - .4, crease=.012, folds=.02, under=(r, S, hem))
    top = lambda p: b.neck + .46 - .42 * ease(p[..., 2], -.4, .9) - p[..., 1]
    low = lambda p: p[..., 1] - hem - .18 * ease(np.abs(p[..., 0]), 1.0, 1.7)
    neck_open = lambda p: np.maximum(np.abs(p[..., 0]) - .16 * ease(p[..., 1], b.neck - .35, b.neck + .1), np.where(p[..., 2] > .2, b.neck - .35 - p[..., 1], 9))

    def cotton(P, N):
        x, y = P[..., 0], P[..., 1]
        h = cloth_height(P, N, b) - .010 * arm_line(b, P, 1.82, .035) - .010 * bump(y - (b.neck + .06 - .25 * ease(P[..., 2], -.3, .9)), .014) * (np.abs(x) < 1.1) - .009 * bump(low(P) - .12, .014)
        h -= .010 * bump(np.abs(x) - .16, .012) * (P[..., 2] > .3)
        a = white * np.ones(P.shape)
        for i in range(2):
            m, q, holes = button(P, (0, b.neck - .0 - i * .42), .05)
            a[m] = [.80, .79, .76]; h = np.where(m, h + q, h)
        return a, h
    shirt = b.add("Shirt", r, S, 11000, cotton, [top, low, neck_open, sleeve_end(b, 2.0)], weigh=skirted(b, .3), size=1024, calm=8)
    # vest
    vh = hem + .42
    chest, belly = (.98, b.shoulder - 1.05), (1.02, b.hip + .80)
    x, y, z = np.moveaxis(r.x, -1, 0)
    V = S - .10
    zmid = b.at["Spine"][2] + .1
    for (px, py), (w, hh) in ((chest, (.52, .50)), (belly, (.60, .62))):       # pockets stand off the cloth
        d = np.maximum(np.abs(np.abs(x) - px) - w, np.abs(y - py) - hh)
        V = V - .07 * (1 - ease(d, -.10, .02)) * ease(z, zmid, zmid + .5)
    body_ = lambda p: np.interp(p[..., 1], [b.shoulder - 1.75, b.shoulder - 1.25, b.shoulder - .4, b.shoulder + .3], [2.45, 1.86, 1.78, 1.62]) - np.abs(p[..., 0])
    vneck = lambda p: np.where(p[..., 2] > .1, np.abs(p[..., 0]) - np.interp(p[..., 1], [b.shoulder - 1.25, b.neck + .3], [.0, .72]), .1 + b.neck + .02 - p[..., 1])
    vneck_ = lambda p: np.where((p[..., 1] > b.shoulder - 1.25) | (p[..., 2] <= .1), vneck(p), 9)
    vlow = lambda p: p[..., 1] - vh

    def drill(P, N):
        x, y = P[..., 0], P[..., 1]
        front = (N[..., 2] > .15) & (P[..., 2] > zmid)
        h = .8 * cloth_height(P, N, b, 36)
        a = green * (1 + .03 * waves(P, (.6, .6, .6), 37))[..., None]
        for (px, py), (w, hh) in ((chest, (.52, .50)), (belly, (.60, .62))):
            q = P.copy(); q[..., 0] = np.abs(x)
            e = box(q, (px, py), (w, hh), .16)
            flap = box(q, (px, py + hh - .17), (w + .03, .20), .10)
            h += front * (-.016 * bump(e, .014) - .008 * bump(e + .07, .010) + .014 * (flap < 0) - .018 * bump(flap, .013) - .007 * bump(flap + .06, .009))
            h += front * .010 * (np.abs(np.abs(x) - px) < .10) * (e < -.03) * (flap > 0)
            for sx in (-1, 1):
                m, k, _ = button(P, (sx * px, py + hh - .27), .045)
                a[m] = green * .55; h = np.where(m, h + k, h)
        zipper = front * (np.abs(x) < .05) * (y < b.shoulder - 1.2)
        teeth = zipper * (np.sin(y * 90) > 0)
        a = np.where(zipper[..., None] > 0, np.array([.16, .17, .14]) + .22 * teeth[..., None], a)
        h -= .012 * bump(np.abs(x) - .13, .012) * front + .010 * bump(vlow(P) - .14, .013)
        edge = np.minimum(body_(P), np.abs(vneck_(P)))
        h -= .009 * bump(edge - .10, .012)
        yoke = np.abs(y - (b.shoulder - .15)) * (~front) + 9 * front
        h -= .010 * bump(yoke, .014)
        tag = box(P, (-.98, b.shoulder - .38), (.34, .075))
        a = np.where(((tag < 0) & front)[..., None], [.42, .27, .14], a); h += .012 * (tag < 0) * front
        X, Y = np.abs(x - .98), np.abs(y - b.shoulder + .36)
        hexa = np.maximum(X * .866 + Y * .5, Y) - .17
        a = np.where(((hexa < 0) & front)[..., None], np.where((np.abs(hexa + .05) < .018)[..., None], [.60, .45, .24], [.42, .27, .14]), a); h += .012 * (hexa < 0) * front
        return a, h
    vest = b.add("Vest", r, V, 11000, drill, [body_, vneck_, vlow, lambda p: b.neck + .28 - p[..., 1]], weigh=skirted(b, .3), size=2048, calm=8, hide=None)
    lanyard(b, [vest, shirt], r, V, (.10, .42, .24), b.shoulder - 1.75, card=(.16, .52, .32))
    peci(b, (.92, .92, .90))
    shoes(b, (.19, .19, .19), (.33, .33, .33), top=.95, low=.55, mouth=.42)


def rider_jacket(b, colour, marks, top=None, neck_open=None, legs=None):
    """A zipped nylon jacket with ribbed hem and cuffs. marks(P, N, a, h, on, along, trunk, front) paints it."""
    colour = np.array(colour)
    hem = b.hip - .15
    r = b.room([-6.2, hem - .5, -2.4], [6.2, b.neck + 1.1, 3.2], .09)
    J = shirt_field(b, r, .20, [(0, .13), (.5, .15), (1, .20), (1.6, .23), (1.85, .16), (2.2, .12)],
                    [(hem - 1, .16), (hem, .18), (hem + .35, .36), (b.waist + .3, .36), (b.shoulder - .4, .20)], neck=.12, folds=.05, slouch=.08, loose=.9)
    legs(r, J, hem) if legs else trousers(b, [.16, .165, .18], SLACKS, .30, b.waist - .3, folds=.03, under=(r, J, hem + .05))
    top = top or (lambda p: b.neck + .58 - .50 * ease(p[..., 2], -.4, 1.0) - p[..., 1])
    low = lambda p: p[..., 1] - hem
    neck_open = neck_open or (lambda p: np.maximum(np.abs(p[..., 0]) - .20 * ease(p[..., 1], b.neck - .25, b.neck + .1), np.where(p[..., 2] > .2, b.neck - .25 - p[..., 1], 9)))

    def nylon(P, N):
        x, y = P[..., 0], P[..., 1]
        front = P[..., 2] > b.at["Spine2"][2]
        h = 1.2 * cloth_height(P, N, b, 81)
        a = colour * np.ones(P.shape)
        t = {s: b.arm(P, s) for s in ("Left", "Right")}
        on = np.maximum(*[(t[s][1] < 1.35) * ease(t[s][0], .12, .2) * (np.sign(x) == (1 if s == "Left" else -1)) for s in t]) > .5
        along = np.where(x > 0, t["Left"][0], t["Right"][0])
        trunk = ~on
        a, h = marks(P, N, a, h, on, along, trunk, front)
        zipper = front & (np.abs(x) < .045) & (N[..., 2] > 0)
        a = np.where(zipper[..., None], np.array([.10, .12, .11]) + .25 * (np.sin(y * 90) > 0)[..., None], a)
        h -= .012 * bump(np.abs(x) - .12, .012) * front
        rib = (low(P) < .42) | (on & (along > 1.84))
        h += rib * .010 * np.sin((np.arctan2(x, P[..., 2]) * 60) * trunk + on * (N @ Y * 26)) - .016 * bump(low(P) - .42, .016) * trunk - .016 * arm_line(b, P, 1.84, .03)
        h -= .010 * armhole(b, P, 1.74) + .010 * bump(y - (b.neck + .10 - .32 * ease(P[..., 2], -.3, .9)), .016) * (np.abs(x) < 1.1)
        pk = np.abs((np.abs(x) - 1.12) * .94 + (y - hem - .95) * .34); al = np.abs((y - hem - .95) * .94 - (np.abs(x) - 1.12) * .34)
        h -= .020 * bump(pk, .014) * (al < .45) * front; h += .010 * bump(pk - .05, .02) * (al < .47) * front
        return a, h
    p = b.add("Jacket", r, J, 14000, nylon, [top, low, neck_open, sleeve_end(b, 2.02)], weigh=skirted(b, .3), size=2048, calm=8, rough=.62)
    return p, r, J


@outfit
def ojol(b):
    """Green rider's jacket and helmet with our own OJOL mark, black mask, dark trousers."""
    green, dark, grey = np.array([.08, .56, .26]), np.array([.05, .36, .18]), np.array([.72, .75, .74])
    chest, back = stamp("OJOL", (.88, b.shoulder - .62), .22), stamp("OJOL", (0, b.shoulder - .72), .40)

    def marks(P, N, a, h, on, along, trunk, front):
        x, y = P[..., 0], P[..., 1]
        v = y - (b.shoulder - 1.35 + .34 * np.minimum(np.abs(x), 2.0))        # chevron
        a = np.where((trunk & front & (v < .30) & (v > -.10))[..., None], dark, a)
        line = trunk & (np.where(front, np.abs(v - .36), np.abs(v + .05)) < .055)
        arms = on & (np.abs(along - .62) < .035)
        a = np.where((on & (along > .40) & (along < .585))[..., None], dark, a)
        a = np.where((line | arms)[..., None], grey, a); h += .008 * (line | arms)
        ink = np.where(front, chest(x, y), back(-x, y)) * trunk
        for s, sg in (("Left", 1), ("Right", -1)):          # down the outside of the forearm
            A, B = b.at[s + "ForeArm"], b.at[s + "Hand"]
            ax = unit(B - A); q = P - (A + (B - A) * .36)
            word = stamp("OJOL", (0, 0), .24)
            face_ = N @ unit(np.cross(ax, Z) * -sg)
            ink = np.maximum(ink, word(q @ ax, -(q @ Z) * sg) * (face_ > .25) * on * (np.sign(x) == sg))
        return a * (1 - ink[..., None]) + .95 * ink[..., None], h
    rider_jacket(b, green, marks)
    helmet(b, green, stamp)
    mask(b, (.055, .055, .06))
    shoes(b, (.22, .23, .25), (.42, .42, .42), top=.95, low=.50, mouth=.45)


def helmet(b, colour, stamp=stamp, word="OJOL", visor=True, chin=None, paint=None):
    """An open-face helmet: painted shell, black lining, clear visor."""
    r = head_room(b, .07, .30, low=.5, wide=1.0)
    x, y, z = np.moveaxis(r.x, -1, 0)
    cz, cy = b.at["Head"][2] + .42, b.chin[1] + 1.45
    H = b.base[b.used]; H = H[H[:, 1] > b.chin[1] + .5]
    top = H[:, 1].max()
    a, c = np.abs(H[:, 0]).max() + .29, (H[:, 2].max() - H[:, 2].min()) / 2 + .16
    up = np.where(y > cy, top + .31 - cy, 2.2)
    q = np.sqrt((x / a) ** 2 + ((z - cz + .10) / c) ** 2 + ((y - cy) / up) ** 2)
    E_ = (q - 1) * min(a, c)
    F = smax(E_, -(y - b.chin[1] + .05), .2)
    ang = lambda p: np.abs(np.arctan2(p[..., 0], p[..., 2] - cz + .35))
    brow = b.chin[1] + 2.02
    rim = lambda p: np.where(p[..., 1] < brow + .3, np.minimum(1.6, smax(ang(p) - 1.02, (p[..., 1] - brow) * .9, .25)), 1.6)
    low = lambda p: p[..., 1] - (b.chin[1] + .30 - .30 * ease(-p[..., 2], -.6, 1.0))
    mark = stamp(word, (0, brow + .58), .30) if word else None

    def shell(P, N):
        a_ = np.array(colour) * np.ones(P.shape)
        h = -.012 * bump(np.minimum(rim(P), low(P)) - .10, .02)
        if paint:
            a_, h = paint(P, a_, h)
        edge = np.minimum(rim(P), low(P)) < .13
        a_ = np.where(edge[..., None], .04, a_)
        if mark:
            ink = np.where(P[..., 2] > cz, mark(P[..., 0], P[..., 1]), 0) + np.where(P[..., 2] < cz - .4, stamp(word, (0, brow + .30), .34)(-P[..., 0], P[..., 1]), 0)
            a_ = a_ * (1 - ink[..., None]) + .96 * ink[..., None]
        return a_, h
    b.covered = lambda p: np.minimum(rim(p), low(p)) > .05
    b.add("Helmet", r, F, 3200, shell, [rim, low], weigh=on_head(b), size=1024, hide=.12, smooth=1, thick=.10, turn=.10, rough=.22, fine=0)
    b.add("Lining", r, F + .16, 1800, lambda P, N: (np.full(P.shape, .05), .01 * waves(P, (2, 2, 2), 91)), [lambda p: rim(p) + .11, lambda p: low(p) + .06], weigh=on_head(b), size=256, hide=None, thick=.05, turn=.22)
    if visor:
        glass = lambda p: np.minimum(np.minimum(1.32 - ang(p), p[..., 1] - brow + .62), brow + .92 - p[..., 1])
        p = b.add("Visor", r, F - .10 - .10 * ease(brow - y, -.6, .6), 700, None, [glass], weigh=on_head(b), hide=None, thick=0, colour=(.75, .85, .88), alpha=.28, rough=.08)
        for s in (1, -1):                                   # hinges
            n = 14; q = np.linspace(0, 2 * np.pi, n, endpoint=False)
            o = np.array([s * np.sin(1.42), 0, np.cos(1.42)])
            t = np.linspace(.4, 2.4, 100); y0 = brow + .12
            line = np.array([0, y0, cz - .35]) + o * t[:, None]
            at = line[np.argmax(r.at(F, line) > .02)]
            e = unit(np.cross(o, Y))
            disk = [at + (e * np.cos(k) + Y * np.sin(k)) * .12 for k in q]
            v = np.vstack([disk - o * .05, disk + o * .05, [at + o * .07]])
            f = [(i, (i + 1) % n, n + (i + 1) % n) for i in range(n)] + [(i, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
            f = np.array(f); f = f if ((v[f[-1]].mean(0) - at) @ o) * (np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]]) @ o) > 0 else f[:, ::-1]
            b.solid("Hinge" + "LR"[s < 0], v, f, b.bone(Head=1), (.10, .11, .11), .4)


def mask(b, colour):
    """A cloth face mask from the nose to under the chin."""
    r = head_room(b, .045, .12, low=.4)
    nose = b.chin[1] + 1.12
    cz = b.at["Head"][2] + .4
    ang = lambda p: np.abs(np.arctan2(p[..., 0], p[..., 2] - cz + .1))
    up = lambda p: nose + .10 - .22 * ease(np.abs(p[..., 0]), .25, .9) - p[..., 1]
    side = lambda p: (1.30 - ang(p)) * .8
    low = lambda p: p[..., 1] - b.chin[1] + .12 + .0 * p[..., 0]

    def cloth(P, N):
        y = P[..., 1]
        h = .010 * waves(P, (.6, 2.5, .6), 95) - .012 * bump(up(P) - .10, .014) - .010 * bump(low(P) - .10, .014) - .012 * bump(P[..., 0], .014)
        return np.array(colour) * np.ones(P.shape), h
    x, y, z = np.moveaxis(r.x, -1, 0)
    m = b.base[b.used]; m = m[(m[:, 1] > b.chin[1]) & (np.abs(m[:, 0]) < .3)]
    tent = (np.sqrt((x / .82) ** 2 + ((y - b.chin[1] - .72) / .95) ** 2 + ((z - m[:, 2].max() + 1.0) / 1.09) ** 2) - 1) * .9      # pulled taut from the nose to the chin
    F = smin(np.minimum(r.d - .075, r.skin - .05), tent, .12)
    b.add("Mask", r, F, 1600, cloth, [up, side, low], weigh=None, size=512, hide=.12, smooth=2, calm=2, thick=.03, turn=.05)


# --- head scarves and long hair -----------------------------------------------------
def hijab(b, r, S, colour, drape, wide=1.0, folds=1.0, tris=9000, name="Hijab", over=.08, size=2048, wrap=True, paint=None, tall=1.0, hug_=.48, opening=None):
    """A scarf: a hood round the face that falls in folds over the top in field S (sampled in room r).
    drape(p) is positive where the scarf reaches; wide, tall: size of the face, 1 for most;
    hug_: how far from the opening the cloth still lies close to the head; opening: its own outline, (height above the chin, half width)."""
    x, y, z = np.moveaxis(r.x, -1, 0)
    ch = b.chin[1]
    head = b.base[b.used]; head = head[head[:, 1] > ch]
    top, zc = head[:, 1].max(), (head[:, 2].min() + head[:, 2].max()) / 2 - .15
    soft = gaussian_filter(r.skin, .26 / r.h)
    v_front = b.chin[2] - zc + .07                          # snug under the chin
    hood = soft - .13 - .10 * ease(-z, -zc, 1.2 - zc) * ease(y, ch, ch + 1.2) - .06 * ease(y, top - .6, top)
    # from the jaw down the scarf is a cone that rests on the shoulders
    k = ease(ch + .9 - y, 0, 1.7 + b.chin[1] - b.neck)
    a, c = .92 + (.62 if wrap else .85) * k ** 1.4, v_front + .42 * k + (1.02 - v_front) * ease(zc - z, -.4, .2) + .24 * (z < zc) * ease(zc - z, 0, .6)
    cone = (np.sqrt((x / a) ** 2 + ((z - zc + .02 - .10 * k) / c) ** 2) - 1) * .95
    cone = np.maximum(cone, y - ch - .75)
    cone = np.maximum(cone, b.neck - .55 - y) if wrap else smax(cone, b.neck - .45 - y, .7)
    F = smin(hood, cone, .40)
    F = smin(F, S - over, .30 if wrap else .70)
    ang = np.arctan2(x, z - zc)
    # folds: swags round the neck, long ones down the chest and back
    swag = np.sin((y - ch - .30 * np.cos(ang + .5)) * 11 + 1.2 * np.sin(ang * 2 + .4)) * bump(y - ch + .55, .62)
    hang = waves(r.x, (.55, .10, .55), 101) * ease(b.neck - .1 - y, 0, 1.2)
    calm_ = .25 + .75 * ease(drape(r.x), .1, .6)             # the hem itself lies flat
    F = F - folds * calm_ * ((.075 if wrap else .035) * swag + .045 * hang + .03 * waves(r.x, (.5, .25, .5), 102) * ease(y, ch - .4, ch + .8))
    # the opening follows the face: under the chin, along the jaw, in front of the ears and over the hairline
    line = np.array([(.14, 0), (.15, .17), (.21, .32), (.36, .435), (.55, .52), (.80, .59), (1.1, .635), (1.4, .645), (1.65, .59), (1.85, .46), (1.98, .28), (2.03, .11), (2.04, 0)])
    m = b.base[b.used]; m = m[(np.abs(m[:, 0]) < .1) & (m[:, 2] > b.chin[2]) & (m[:, 1] > ch)]; low = m[:, 1].min() - ch + .07      # just above the edge of the chin
    line[:, 0] = np.where(line[:, 0] < 1.4, low + (line[:, 0] - .14) * (1.4 - low) / 1.26, line[:, 0])
    line[:, 0] = low + (line[:, 0] - low) * tall
    if opening is not None: line = np.array(opening, float); line[:, 0] = low + line[:, 0] * (line[-1, 0] - low) / line[-1, 0]
    k_ = np.linspace(0, 1, len(line)); g_ = np.linspace(0, 1, 90); line = np.stack([PchipInterpolator(k_, line[:, 0])(g_), PchipInterpolator(k_, line[:, 1])(g_) * wide], 1)
    ring_ = np.vstack([line, line[::-1] * [1, -1]]); near_ = cKDTree(np.vstack([ring_[:-1] + (ring_[1:] - ring_[:-1]) * t for t in np.linspace(0, 1, 6)]))

    def hole(p):
        u = np.stack([p[..., 1] - ch, p[..., 0]], -1); inside = (np.abs(u[..., 1]) < np.interp(u[..., 0], line[:, 0], line[:, 1])) & (u[..., 0] > low) & (u[..., 0] < line[-1, 0])
        return np.where(p[..., 2] > zc - .1, near_.query(u.reshape(-1, 2))[0].reshape(u.shape[:-1]) * np.where(inside, -1, 1), 3)
    e = hole(r.x); hug = (1 - ease(e, .05, hug_)) * ease(z, zc - .1, zc + .3)
    # and there the cloth lies on the skin; below the jaw it hangs straight down from it, so that no neck shows under the chin
    under = gaussian_filter(np.where(e < -.10, 1.5, gaussian_filter(r.skin, .06 / r.h)), .04 / r.h); reach = max(2, int(1.1 / r.h))
    under = gaussian_filter(minimum_filter1d(under, reach, axis=1, origin=-((reach - 1) // 2)), .05 / r.h)
    # folds that run round the face, deeper towards the neck, and one end thrown across to the other shoulder
    ridge = np.sin(e * 15 + 1.6 * np.sin(ang * 1.5 + .6)) * ease(e, .08, .25) * (1 - ease(e, .8, 1.3)) * ease(z, zc - .1, zc + .3) * (1.2 - 1.05 * ease(y, ch + .3, ch + 1.5))
    F = F - folds * .042 * ridge
    if wrap:
        t = (y - ch) + .42 * x + .42; F = F - folds * calm_ * .05 * (ease(t, -.05, .05) - ease(t, .05, .7)) * ease(z, zc + .1, zc + .6) * ease(-e, -1.6, -.9) * ease(e, .1, .3)
    F = F * (1 - hug) + (under - .045) * hug
    pit = ease(e, .04, .20) * ease(ch + 1.0 - y, 0, .4) * ease(z, zc - .1, zc + .2)
    F = np.minimum(F, F * (1 - pit) + (gaussian_filter(F, .26 / r.h) - .05) * pit)      # no deep pits beside the chin
    F = np.minimum(F, S - over * .5)                        # no fold dips into the clothes below

    def cloth(P, N):
        an = np.arctan2(P[..., 0], P[..., 2] - zc)
        up = ease(P[..., 1], ch - .2, ch + .9)
        e = hole(P)
        lines = np.sin(e * 16 + 1.5 * np.sin(an * 3)) * bump(e, .45) * up
        h = folds * (.028 * lines + .016 * waves(P, (1.1, .22, 1.1), 103) * (1 - up) + .012 * waves(P, (.5, 1.8, .5), 104) * bump(P[..., 1] - ch + .45, .7))
        h = h - .010 * bump(e - .10, .014) - .009 * bump(drape(P) - .07, .012)
        return (np.array(colour) if paint is None else paint(P, N)) * (1 + .02 * waves(P, (.6, .6, .6), 105))[..., None], h
    b.covered = lambda p: np.ones(len(p), bool)
    p = b.add(name, r, F, tris, cloth, [hole, drape], size=size, hide=.22, calm=14, thick=.045, turn=.07, rough=.88,
              allow=lambda q, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("ForeArm", "Hand")) < .1)
    return p, F


def blouse(b, r, S, hem, paint, top=None, tris=10000, cuff=2.0, name="Blouse", curve_=.18, size=1024, clips=(), sp=.35):
    top = top or (lambda p: b.neck + .30 - .42 * ease(p[..., 2], -.4, .9) - p[..., 1])
    low = lambda p: p[..., 1] - hem - curve_ * ease(np.abs(p[..., 0]), .8, 1.6)
    return b.add(name, r, S, tris, lambda P, N: paint(P, N, low), [top, low, sleeve_end(b, cuff), *clips], weigh=skirted(b, sp), size=size, calm=8)


@outfit
def hijab_blus(b):
    """Blue scarf, patterned cream blouse, dark trousers, flats."""
    cream = np.array([.76, .69, .61])
    hem = b.crotch - .05
    r = b.room([-6, hem - .5, -2.4], [6, b.base[b.used][:, 1].max() + .6, 2.9], .085)
    S = shirt_field(b, r, .12, [(0, .09), (.5, .11), (1, .17), (1.6, .22), (1.86, .13), (2.2, .11)],
                    [(hem - 1, .30), (b.hip, .22), (b.waist, .20), (b.shoulder - .6, .12)], folds=.05, loose=.75, square=2.2)
    trousers(b, [.27, .245, .235], SLACKS, .50, b.waist - .3, crease=.010, under=(r, S, hem))

    def print_(P, N, low):
        x, y = P[..., 0], P[..., 1]
        side = np.abs(N[..., 0]) > .75
        u = np.where(side, P[..., 2], x) + .15 * np.sign(N[..., 2]); v = y
        p, q = (u + v) / .30, (u - v) / .30                 # small diamonds with a flower in each
        a_, c_ = p % 1 - .5, q % 1 - .5
        line = np.minimum(.5 - np.abs(a_), .5 - np.abs(c_)) < .06
        rr, th = np.hypot(a_, c_), np.arctan2(c_, a_)
        flower = rr < .20 + .10 * np.cos(4 * th)
        dot = rr < .07
        ink = np.where(flower & ~dot, .85, np.where(line, .55, 0)) * (.8 + .2 * waves(P, (.6, .6, .6), 7))
        a = cream * (1 - ink[..., None]) + np.array([.62, .50, .42]) * ink[..., None]
        h = cloth_height(P, N, b) - .010 * arm_line(b, P, 1.80, .035) - .009 * bump(low(P) - .10, .013) - .010 * armhole(b, P, 1.52)
        front = N[..., 2] > .1
        h -= .010 * bump(np.abs(x) - .14, .012) * front
        for i in range(7):
            m, k, _ = button(P, (0, b.shoulder - .8 - i * .55), .05)
            a[m] = [.62, .52, .44]; h = np.where(m, h + k, h)
        return a, h
    front = lambda p: p[..., 1] - (b.shoulder - 2.35 + 1.02 * np.abs(p[..., 0] + .42))
    back = lambda p: p[..., 1] - (b.shoulder - 1.75 + .95 * np.abs(p[..., 0]))
    side = lambda p: 1.98 - np.abs(p[..., 0])
    drape = lambda p: np.minimum(np.where(p[..., 2] > b.at["Neck"][2] + .05, front(p), back(p)), side(p))
    fold = lambda p: np.maximum(np.hypot((np.abs(p[..., 0]) - 1.2) / .85, (p[..., 1] - b.shoulder + 1.4) / .95) - 1, np.where(p[..., 2] > .2, .27 - drape(p), 9))      # the arm would lift the blouse through the scarf here
    blouse(b, r, S, hem, print_, clips=[fold])
    x, y, z = np.moveaxis(r.x, -1, 0)                        # clear of the blouse where the arm folds it up
    hijab(b, r, S - .12 * bump(np.abs(x) - 1.2, .35) * bump(y - b.shoulder + 1.4, .6) * (z > 0), (.47, .55, .65), drape)
    flats(b, (.20, .18, .175))


def flats(b, colour, sole=(.10, .09, .09)):
    shoes(b, colour, sole, top=.62, mouth=.56, low=.14, round_=.09, thick=.06, rough=.55)


@outfit
def mukena(b):
    """White robe under a long cape scarf, lanyard, shoulder bag, watch and soft shoes."""
    white = np.array([.90, .895, .88])
    hem = b.ground + .75
    r = b.room([-6, hem - .5, -2.7], [6, b.base[b.used][:, 1].max() + .6, 3.0], .10)
    S = shirt_field(b, r, .13, [(0, .12), (.5, .14), (1, .20), (1.6, .26), (2.1, .28)],
                    [(hem - 1, .90), (b.knee, .82), (b.hip, .42), (b.waist, .16), (b.shoulder - .6, .13)], folds=.06, square=2.2, skirt=dict(low=hem, hip=.12, flare=.80, depth=.55, top=.12))

    def robe(P, N, low):
        x, y = P[..., 0], P[..., 1]
        h = 1.2 * cloth_height(P, N, b) - .010 * bump(low(P) - .16, .014)
        a = white * np.ones(P.shape)
        for s in ("Left", "Right"):                         # embroidered cuffs
            t, q = b.arm(P, s)
            on = (q < 1.4) & (np.sign(x) == (1 if s == "Left" else -1)) & (t > 1.4)
            ax = unit(b.at[s + "Hand"] - b.at[s + "ForeArm"]); e1 = unit(np.cross(ax, Z)); e2 = np.cross(ax, e1)
            d = P - b.at[s + "Hand"]; an = np.arctan2(d @ e2, d @ e1) * 12 / (2 * np.pi)
            c_ = an % 1 - .5; m = (t - 1.80) * 4
            fl = np.hypot(c_, m) < .30 + .10 * np.cos(5 * np.arctan2(m, c_))
            rim_ = (np.abs(t - 1.92) < .012) | (np.abs(t - 1.68) < .012) | (np.abs(np.hypot(c_, m) - .46) < .04)
            k = on & (fl | rim_)
            h = h + .014 * k; a = np.where(k[..., None], [.80, .80, .79], a)
        return a, h
    blouse(b, r, S, hem, robe, cuff=1.97, name="Robe", curve_=0, tris=13000, size=2048, sp=.75)
    F0 = smin(S, gaussian_filter(S, .5 / r.h) - .10, .3)

    def drape(p):
        low = b.waist - .55 + .95 * ease(np.abs(p[..., 0]), .3, 2.6) + .25 * (p[..., 2] < b.at["Neck"][2])
        o = p[..., 1] - low
        for s in ("Left", "Right"):
            t, q = b.arm(p, s)
            L = np.linalg.norm(b.at[s + "ForeArm"] - b.at[s + "Arm"])
            o = np.where((q < 1.3) & (t > .35) & (np.sign(p[..., 0]) == (1 if s == "Left" else -1)), (.80 - t) * L, o)
        return o
    cape, F = hijab(b, r, F0, white, drape, folds=.9, tris=12000, name="Hijab", over=.10, wrap=False)
    lanyard(b, [cape], r, F, (.12, .45, .26), b.shoulder - 1.55, card=(.80, .84, .82), back=b.neck + .55, half=.92)
    handbag(b, [cape], r, F, (.42, .36, .31))
    wristwatch(b, "Left", (.03, .03, .03))
    shoes(b, (.36, .32, .29), (.55, .52, .48), top=.95, low=.50, mouth=.45)


def handbag(b, over, r, F, colour, side="Left", drop=2.9, size=(.80, .66, .32), strap=.11, flare=1.0):
    """A soft shoulder bag hanging at the hip, with its strap over the shoulder."""
    s = 1 if side == "Left" else -1
    sx = s * 1.05                                           # where the strap crosses the shoulder
    y1 = b.shoulder - drop
    t = np.linspace(0, 1, 22)
    x = sx + s * flare * ease(t, 0, 1)
    ys = b.shoulder + .75 - (b.shoulder + .75 - y1) * t
    col = lambda d: np.stack([x, ys, np.full(22, 4.0 * d)], 1)
    paths = []
    for d in (1, -1):
        pos, nn, ww = b.drop(col(d), np.tile(Z * d, (22, 1)), over, reach=4)
        paths.append(pos + nn * .09)
    front, back = paths
    ok = ~np.isnan(front[:, 0]) & ~np.isnan(back[:, 0])
    i = np.where(ok)[0]
    last = np.array([s * (b.hung[0](y1) + .42), y1, .15])
    f_, b_ = front[i], back[i]
    keep = f_[:, 1] > y1 + 1.0
    path = np.vstack([last + [0, .0, .34], (f_[keep])[::-1], b_[keep], last + [0, 0, -.30]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    q = np.linspace(0, d[-1], 60)
    path = gaussian_filter(np.stack([np.interp(q, d, path[:, k]) for k in range(3)], 1), (1.5, 0))
    path = np.vstack([path[:3], clear(r, F, path[3:-3], .05), path[-3:]])
    path = gaussian_filter(path, (2.2, 0), mode="nearest")
    path = np.vstack([path[:3], clear(r, F, path[3:-3], .035, 3), path[-3:]])
    n = unit(np.stack([.4 * s + 0 * q, ease(path[:, 1], b.shoulder - .6, b.shoulder + .5) * 2, path[:, 2]], 1))
    v, f = tube(path, strap, 4, .4, n)
    w = np.repeat(b.body.weights(path, lambda p, w: sum(w[:, b.J[a + c]] for a in ("Left", "Right") for c in ("Arm", "ForeArm", "Hand")) + w[:, b.J["Head"]] < .2), 4, 0)
    b.solid("Strap", v, f, even(w, f, 8, .7), np.array(colour) * .9, .7)
    # the bag: a rounded, slightly sagging box
    g = np.stack(np.meshgrid(*[np.linspace(-1.5, 1.5, 44)] * 3, indexing="ij"), -1) * np.array([size[2], size[1], size[0]])
    slim = np.stack([size[2] * (1 - .35 * ease(g[..., 1], -.3, size[1])), 0 * g[..., 1] + size[1], size[0] * (1 - .16 * ease(g[..., 1], -.3, size[1]))], -1)
    q = np.abs(g / slim)
    sd = ((q ** 3.2).sum(-1) ** (1 / 3.2) - 1) * size[2]
    vv, ff, *_ = marching_cubes(sd, 0)
    vv = (vv / 43 * 3 - 1.5) * np.array([size[2], size[1], size[0]])
    ff = ff if trimesh.Trimesh(vv, ff, process=False).volume > 0 else ff[:, ::-1]
    import fast_simplification
    vv, ff = fast_simplification.simplify(vv.astype(np.float32), ff.astype(np.int32), target_count=900)
    c = last + [s * .04, -size[1] + .06, .02]
    vv = vv + c

    def hide_(P, N):
        y = P[..., 1] - c[1]; z = P[..., 2] - c[2]
        flap = y - (-.05 + .10 * (z / size[0]) ** 2)
        h = -.016 * bump(flap, .016) + .012 * (flap > 0) + .012 * waves(P, (.7, .7, .7), 111) - .010 * bump(flap - .06, .010)
        return np.array(colour) * (1 + .05 * waves(P, (1, 1, 1), 112))[..., None], h
    hip = b.bone(Hips=.6, Spine=.4)
    b.pieces.append(Piece("Bag", np.asarray(vv, float), np.asarray(ff), np.tile(hip, (len(vv), 1)), hide_, size=512, thick=0, rough=.6))


def wristwatch(b, side, colour, up=.20):
    """A plain round watch."""
    e, h = b.at[side + "ForeArm"], b.at[side + "Hand"]
    ax = unit(h - e); c = h - ax * up
    v = b.base[b.used]; near = v[np.abs((v - c) @ ax) < .15]; near = near[np.linalg.norm(near - c, axis=1) < .8]
    o = unit(np.cross(ax, np.cross(Y + Z * .2 + X * (.6 if side == "Left" else -.6), ax))); q = np.cross(ax, o)
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    d = np.cos(a)[:, None] * o + np.sin(a)[:, None] * q
    m = near.mean(0); m = m - ax * ((m - c) @ ax)
    rad = np.array([np.percentile((near - m) @ k, 96) for k in d]) + .03
    ring_ = m + d * gaussian_filter(rad, 1.0, mode="wrap")[:, None]
    w = b.bone(**{side + "ForeArm": .75, side + "Hand": .25})
    v, f = tube(ring_, .10, 6, .3, d, closed=True)
    b.solid("WatchBand", v, f, w, colour, .5)
    p = ring_[0]
    v, f = tube(np.array([p - o * .02, p + o * .07]), .17, 20, 1, np.tile(ax, (2, 1)))
    b.solid("WatchCase", v, f, w, (.25, .25, .26), .3, metal=0)
    v, f = tube(np.array([p + o * .06, p + o * .075]), .14, 20, 1, np.tile(ax, (2, 1)))
    b.solid("WatchFace", v, f, w, (.02, .02, .025), .15)


class Ribbons:
    """Flat strands with a cut-out texture, laid along the locks of long hair."""

    def __init__(self, b, r, F, S, paths, axis, hole, weigh, colour, each=18, n=16, seed=8, below=None, flat=False):
        rng = np.random.default_rng(seed)
        V, UV, T, Nn = [], [], [], []
        for P_, rad, a in paths:
            for j in range(each):
                t0, t1 = rng.uniform(0, .16) if j % 3 else rng.uniform(.25, .5), rng.uniform(.84, 1.0)
                t = np.linspace(t0, t1, n) * 59
                c = np.stack([np.interp(t, np.arange(60), P_[:, k]) for k in range(3)], 1); q = np.interp(t, np.arange(60), rad)
                tan = unit(np.gradient(c, axis=0))
                out = c - axis * [1, 0, 1]; out[:, 1] = 0; out[:12] += [0, .0, 0]
                out = unit(unit(out) + [0, 1, 0] * ease(c[:, 1:2], b.chin[1] + 1.6, b.chin[1] + 2.6) * 2)
                out = unit(out - tan * (out * tan).sum(1, keepdims=True)); side = np.cross(tan, out)
                psi = rng.uniform(-1.5, 1.5) * (.5 if flat else 1) + .35 * np.sin(np.linspace(0, 3, n) + rng.uniform(0, 6))
                nn = out * np.cos(psi)[:, None] + side * np.sin(psi)[:, None]
                p = c + nn * (q * rng.uniform(.78, 1.12) * (np.interp(np.arange(n), [0, 5], [.2, 1]) if flat else 1))[:, None]
                p = clear(r, F, p, .012, 4)
                w = rng.uniform(.20, .32) * np.interp(np.linspace(0, 1, n), [0, .15, .7, 1], [.6 if below is None and not flat else .12, 1, 1, .5])
                sd = unit(np.cross(tan, nn))
                k = len(V) * 2 * n; col = rng.integers(4)
                v = np.stack([p - sd * w[:, None] / 2, p + sd * w[:, None] / 2], 1).reshape(-1, 3)
                if (hole(v) < .03).any():
                    continue
                V.append(v); Nn.append(np.repeat(unit(nn + .5 * out), 2, 0))
                UV.append(np.stack([np.tile([(col + .03) / 4, (col + .97) / 4], n), np.repeat(1 - np.linspace(0, 1, n), 2)], 1))
                T += [[k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2] for i in range(n - 1)]
        if below is not None:                               # nothing sticks out through a hat
            k = below(np.vstack(V)) > 0; T = [q for q in T if k[q].all()]
        self.name, self.v, self.uv, self.f, self.n = "Hair", np.vstack(V), np.vstack(UV), T, np.vstack(Nn)
        self.w = weigh(self.v, b.body.weights(self.v, lambda q, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) < .1))
        self.w /= self.w.sum(1, keepdims=True)
        im = np.asarray(strand_texture(), float) / 255
        tone = im[..., :1] / .16
        im[..., :3] = np.clip(tone * np.array(colour) * .95, 0, 1)
        self.pic = Image.fromarray((im * 255).astype(np.uint8)).resize((512, 512), 1)

    def sew(self, g, world):
        g.mesh(self.name, world(self.v), self.uv, [(q, q) for q in self.f], self.w,
               g.material("Hair", g.texture(self.pic, "PNG"), rough=.6, alpha="MASK", cutoff=.4, double=True), self.n)


def combed_back(b, r, d, S, c, end, rng):
    """Locks that start at the hairline, run back over the skull and fall behind the shoulders."""
    out = []
    t = np.linspace(.2, 3, 160)
    for lat in np.linspace(-1.22, 1.22, 15):
        a = np.linspace(.62 - .25 * np.abs(lat), np.pi + .12, 34)      # from the hairline over the top to the nape
        k = np.stack([np.sin(lat) + 0 * a, np.cos(lat) * np.sin(a), np.cos(lat) * np.cos(a)], 1)
        hit = t[(r.at(d, (c + k[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(34, -1) > .06).argmax(1)]
        top = c + k * gaussian_filter(hit, 1.5)[:, None]
        ys = np.linspace(top[-1, 1], min(end + .30 * rng.random(), top[-1, 1] - .3), 27)[1:]
        an = np.arctan2(top[-1, 0], top[-1, 2] - c[2]); an = np.sign(lat + 1e-6) * np.interp(np.abs(an), [.9, np.pi], [1.85, np.pi])
        go = np.stack([np.sin(an) + 0 * ys, 0 * ys, np.cos(an) + 0 * ys], 1)
        line = np.stack([0 * ys, ys, c[2] + 0 * ys], 1)[:, None] + go[:, None] * t[None, :, None]
        q = np.minimum(r.at(d, line.reshape(-1, 3)), r.at(S, line.reshape(-1, 3)) - .02).reshape(26, -1)
        h = np.maximum(t[(q > .06).argmax(1)], np.linspace(np.hypot(*(top[-1, [0, 2]] - c[[0, 2]])), .86, 26) * .92)
        P = np.vstack([top, line[:, 0] - go * t[0] + go * h[:, None]])
        w = np.r_[np.zeros(34), np.linspace(0, 1, 26)]; ph = rng.uniform(0, 6.3)
        P[:, 0] += .09 * w * np.sin(P[:, 1] * 2.6 + ph)
        P = gaussian_filter(P, (1.6, 0), mode="nearest")
        out.append((P, np.interp(np.arange(60), [0, 5, 14, 30, 46, 59], [.0, .02, .10, .18, .19, .06]), lat))
    return out


def locks(b, r, S, colour, part=0.0, tris=11000, size=2048, back=False, end=None, below=None, face_=(.74, 1.24), sleek=False, blown=None, weighed=None):
    """Long wavy hair with a centre parting: thick locks laid over the skull and shoulders, cut out as one piece.
    back: combed back and behind the shoulders; end: height of the tips; below(p): positive under the edge of a hat."""
    x, y, z = np.moveaxis(r.x, -1, 0)
    ch = b.chin[1]
    v = b.base[b.used]; v = v[v[:, 1] > ch - .1]
    top, zc = v[:, 1].max(), (v[:, 2].min() + v[:, 2].max()) / 2 - .10
    skull = gaussian_filter(r.skin, .12 / r.h)
    d = gaussian_filter(r.skin, .30 / r.h)
    rng = np.random.default_rng(5)
    paths = []
    for side in (1, -1):
        for i, a in enumerate(np.linspace(.86, np.pi - .06, 11)):       # from the face to the back of the head
            front = 1 - ease(a, 1.0, 2.0)
            stop = b.shoulder - 1.75 - .25 * rng.random() + .55 * front - (.45 if side < 0 and i < 2 else 0)
            if end is not None:
                stop = end + .5 * rng.random()
            t = np.linspace(0, 1, 60)
            z0 = np.interp(a, [.86, np.pi], [zc + .62, zc - .55])
            ys = np.concatenate([top + .06 - (top - ch - .9) * (1 - np.cos(np.linspace(0, np.pi / 2, 24))), np.linspace(ch + .9, stop, 37)[1:]])
            th = np.concatenate([np.linspace(0, 1, 24) ** .7, np.ones(36)])
            to = np.interp(a, [.86, 1.30], [.78, 1.02]) if a < 1.35 else np.interp(a, [1.35, np.pi], [2.42, np.pi - .05])      # in front of the shoulder or behind it
            turn = a + (to - a) * ease(-ys, -ch - .55, -b.neck + .1)
            dr = np.stack([side * np.sin(turn), 0 * t, np.cos(turn)], 1)
            cx = np.concatenate([np.zeros(24), np.zeros(36)])
            zz = zc + (z0 - zc) * (1 - th)
            w = np.linspace(.02, 2.6, 90)
            line = np.stack([cx + 0 * ys, ys, zz], 1)[:, None] + dr[:, None] * w[None, :, None]
            q = line.reshape(-1, 3)
            out = np.minimum(r.at(d, q), r.at(S, q) - .02).reshape(60, -1)
            hit = w[(out > (0 if sleek else .07)).argmax(1)]
            hit[:24] = np.minimum(hit[:24], np.maximum.accumulate(hit[:24]))
            jaw = hit[26:30].mean()
            free = np.arange(60) > 27
            hit = np.where(free, np.maximum(hit, np.minimum(jaw * .94, (.90 if sleek else 1.05) + .05 * front)), hit)
            hit = gaussian_filter(hit, 2.0)
            P_ = np.stack([cx, ys, zz], 1) + dr * hit[:, None]
            along = np.clip((ch + 1.0 - ys) / 2.5, 0, 1.5)
            ph = rng.uniform(0, 6.28) * .35 + i * .8
            tang = np.stack([dr[:, 2], 0 * t, -dr[:, 0]], 1)
            P_ += tang * (np.sin(ys * 3.6 + ph) * .13 * along)[:, None] + dr * (np.cos(ys * 3.6 + ph) * .07 * along)[:, None]
            rad = np.interp(np.arange(60), [0, 10, 24, 44, 56, 59], [.10, .13, .17, .22, .12, .05] if sleek else [.13, .20, .25, .25, .13, .05])
            if below is not None and not sleek:                  # pressed flat where the hat sits
                q = 1 - ease(below(P_), .05, .95); P_ -= dr * (.17 * q)[:, None]; rad = rad * (1 - .45 * q)
            paths.append((P_, rad, a * side))
    if back:
        paths = combed_back(b, r, d, S, np.array([0, ch + 1.35, zc]), b.shoulder - 1.75 if end is None else end, rng)
    if blown is not None:                                   # hair in the wind: every lock bent by a function of the lock and its number
        paths = [(blown(P_, i), rad, a) for i, (P_, rad, a) in enumerate(paths)]
    F = np.full(x.shape, 9.0, np.float32)
    crown = np.maximum(skull - .13, -(y - ch - 1.35) + .9 * ease(z, zc + .1, zc + 1.0))      # a base layer so that no skin shows through
    F = np.minimum(F, crown)
    pts = r.x.reshape(-1, 3)
    for P_, rad, a in paths:
        fine = np.linspace(0, 59, 240)
        p_ = np.stack([np.interp(fine, np.arange(60), P_[:, k]) for k in range(3)], 1); q_ = np.interp(fine, np.arange(60), rad)
        dist, i = cKDTree(p_).query(pts, distance_upper_bound=.7)
        f_ = np.where(np.isfinite(dist), dist - q_[np.minimum(i, 239)], 9).reshape(x.shape)
        F = smin(F, f_, .07)
    all_p = np.vstack([p for p, *_ in paths]); all_a = np.concatenate([[k] * 60 for k in range(len(paths))])
    tan_ = np.vstack([unit(np.gradient(p, axis=0)) for p, *_ in paths])
    near = cKDTree(all_p)
    # face: nothing in front of it
    hole = lambda p: np.where(p[..., 2] > zc + .25, (np.sqrt((p[..., 0] / face_[0]) ** 2 + ((p[..., 1] - ch - .95) / np.where(p[..., 1] > ch + .95, face_[1], 1.02)) ** 2) - 1) * face_[0], 3)

    def strands_(P, N):
        shape = P.shape[:-1]
        _, i = near.query(P.reshape(-1, 3))
        t = tan_[i].reshape(P.shape); k = all_a[i].reshape(shape)
        across = np.cross(t, N); across = unit(across)
        u = ((P - all_p[i].reshape(P.shape)) * across).sum(-1) + k * 1.7
        v_ = P[..., 1]
        rg = np.random.default_rng(2)
        prof = [gaussian_filter(rg.normal(size=8192), g) for g in (1.0, 3, 12)]
        prof = [q / q.std() for q in prof]
        at = (u * 260 + 7 * np.sin(v_ * 1.7 + k)) % 8191
        grain = lambda at: sum(np.interp(at, np.arange(8192), q) * m for q, m in zip(prof, (.62, .28, .14)))
        up = ease(N[..., 1], .25, .85)                      # on the skull: away from the parting, then straight down
        crown_u = np.abs(np.arctan2(P[..., 0], P[..., 2] - zc)) * (1 - up) + (P[..., 0] if back else 1.2 - (P[..., 2] - zc)) * up
        fine_ = grain(at) + (grain(crown_u * 300 + 1200 * (P[..., 0] > 0)) - grain(at)) * ease(v_, ch + .5, ch + 1.1)
        shade = .72 + .05 * fine_
        tip = ease(b.neck - v_, -1.2, 1.6)
        c = np.array(colour) + np.array([.06, .04, .025]) * tip[..., None]
        parting = bump(P[..., 0] - part, .022) * (P[..., 1] > top - .9) * (P[..., 2] > zc - .5) * (not back)
        c = c * shade[..., None] * (1 - .55 * parting[..., None])
        return c, .003 * fine_ - .03 * parting

    def weigh(v, w):
        k = ease(v[:, 1], ch - .75, ch + .35)[:, None]
        chest = b.bone(Spine2=.75, Neck=.25)
        return b.bone(Head=1) * k + (w * .5 + chest * .5) * (1 - k)
    if weighed is not None:
        weigh = weighed
    b.covered = lambda p: np.ones(len(p), bool)
    F = F + .05                                             # the core; ribbons lie over it
    p = b.add("Locks", r, F, tris, strands_, [hole] + ([below] if below else []), size=size, hide=None, calm=10, thick=0, rough=.8, fine=0, weigh=weigh, smooth=0,
              allow=lambda q, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) < .1)
    b.pieces.append(Ribbons(b, r, F, S, paths, np.array([0, 0, zc]), hole, weigh, colour, below=below, flat=back))
    deep = r.at(F, b.base[b.used]) < -.06
    keep = b.base[b.used]
    b.hidden |= set(b.used[deep & (hole(keep) > .30) & (keep[:, 1] > ch)])
    return p


@outfit
def kardigan(b):
    """Cropped black ribbed cardigan over a black top, wide pink trousers, flats, long brown hair."""
    black = np.array([.115, .115, .12])
    waist = b.waist + .15
    hem = b.waist - .22
    r = b.room([-6, b.hip - 1.4, -2.5], [6, b.base[b.used][:, 1].max() + .6, 2.8], .075)
    S = shirt_field(b, r, .095, [(0, .08), (.5, .10), (1, .13), (1.6, .12), (1.85, .12), (2.05, .26), (2.3, .3)],
                    [(hem - 1, .12), (b.waist, .12), (b.shoulder - .6, .07)], neck=.05, shoulder=.06, folds=.015, slouch=.03, loose=.15, square=2.1)
    T = np.minimum(r.d - .065, r.skin - .05)                                          # the plain top underneath
    trousers(b, [.72, .55, .53], [(0, .07), (.4, .10), (1, .16), (1.4, .20), (1.8, .38), (2, .42)], .62, waist, rise=.06, crease=.014, folds=.05, under=(r, S, hem))
    scoop = lambda p: np.where(p[..., 2] > .1, b.shoulder - .42 + .5 * ease(np.abs(p[..., 0]), .35, .95), b.shoulder - .2) - p[..., 1]
    b.add("Top", r, T, 4600, lambda P, N: (black * .8 * np.ones(P.shape), .004 * waves(P, (2, 2, 2), 131) - .008 * bump(scoop(P) - .08, .012)),
          [scoop, lambda p: p[..., 1] - hem - .1, lambda p: 1.55 - np.abs(p[..., 0])], size=256, hide=.15, calm=4)
    vee = lambda p: np.where(p[..., 2] > .05, np.where(p[..., 1] > b.shoulder - 1.45, np.abs(p[..., 0]) - np.interp(p[..., 1], [b.shoulder - 1.45, b.shoulder - .5, b.neck + .2], [0, .66, .95]), 9), b.neck - .32 + 1.2 * ease(np.abs(p[..., 0]), .75, 1.15) - p[..., 1])
    gap = lambda p: np.where((p[..., 2] > .05) & (p[..., 1] < b.shoulder - 1.6), np.abs(p[..., 0]) - .42 * ease(b.shoulder - 1.6 - p[..., 1], 0, 1.4), 9)

    def rib(P, N, low):
        x, y = P[..., 0], P[..., 1]
        on = np.zeros(x.shape); u = np.arctan2(x, P[..., 2] - .1) * 1.35
        for s in ("Left", "Right"):
            t, q = b.arm(P, s)
            ax = unit(b.at[s + "Hand"] - b.at[s + "Arm"])
            e1 = unit(np.cross(ax, Z)); e2 = np.cross(ax, e1)
            k = (t > .12) & (q < 1.2) & (np.sign(x) == (1 if s == "Left" else -1))
            d_ = P - b.at[s + "Arm"]; bow = d_ - np.outer(np.clip(d_.reshape(-1, 3) @ ax, 0, 9), ax).reshape(P.shape)
            u = np.where(k, np.arctan2(bow @ e2, bow @ e1) * .55, u)
        w = np.sin(u * 78)
        h = .012 * w + .5 * cloth_height(P, N, b, 141)
        edge = np.minimum(np.abs(vee(P)), np.abs(gap(P)))
        h = np.where(edge < .10, .008 * np.sin(y * 70), h) - .014 * bump(edge - .10, .012) - .012 * bump(low(P) - .14, .012)
        a = black * (1 + .22 * w)[..., None]
        m, k, _ = button(P, (0, b.shoulder - 1.52), .055)
        a[m] = .05; h = np.where(m, h + k, h)
        return a, h
    blouse(b, r, S, hem, rib, top=lambda p: b.neck + .3 - p[..., 1], clips=[vee, gap], cuff=2.12, name="Cardigan", curve_=0, size=2048, tris=9000)
    flats(b, (.13, .125, .13))
    from wear_perempuan import long_hair                     # which itself builds on this file
    long_hair(b, r, S, (.27, .185, .135))


# --- shirts with a collar, uniforms ---------------------------------------------------
def glasses(b, lens=(.02, .02, .025), alpha=None, frame=(.12, .12, .13), wide=.33, tall=.27, drop=.10, up=None, thick=.018, square=2.3):
    """Spectacles in front of the eyes; `up` = (rise, back, tilt) pushes them onto the head."""
    eye = b.base[[3, 1069]].mean(0) * [1, 1, 0] + [0, 0, b.base[[3, 1069]][:, 2].max()]
    ex, ey, ez = np.abs(eye[0]), eye[1], eye[2]
    a = np.linspace(0, 2 * np.pi, 30, endpoint=False)
    sg = lambda v: np.sign(v) * np.abs(v) ** (2 / square)
    nose = b.base[b.used]; nose = nose[(np.abs(nose[:, 0]) < .12) & (np.abs(nose[:, 1] - ey + .12) < .1)][:, 2].max()
    ear = b.base[b.used]; ear = ear[np.abs(ear[:, 1] - ey) < .12]; half = np.abs(ear[:, 0]).max() * .87
    out, lenses, tubes = b.bone(Head=1), [], []
    for s in (1, -1):
        x = sg(np.cos(a)) * wide; y = sg(np.sin(a)) * tall
        y = y - drop * .5 - drop * ease(-np.sin(a), -.2, 1) * (1 - .4 * np.cos(a)); x = x * (1 - .10 * (np.sin(a) < 0) * np.abs(np.sin(a)))
        bow = lambda x_: nose + .05 - .16 * (np.abs(x_) / .8) ** 2 - .02
        rim = np.stack([s * (ex + .02 + x), ey + y, bow(ex + x)], 1)
        c = rim.mean(0) + [0, 0, .03]
        v = np.vstack([rim, c]); f = np.array([(i, (i + 1) % 30, 30) for i in range(30)])
        lenses.append((v, f if s > 0 else f[:, ::-1]))
        tubes.append(tube(rim, thick, 6, 1, np.tile(Z, (30, 1)), closed=True))
        hinge = np.array([s * (ex + wide + .02), ey + .10, bow(ex + wide)])
        side = np.array([hinge, hinge + [s * (half - ex - wide - .02) * .8, 0, -.10], [s * half, ey + .08, hinge[2] - .5], [s * half, ey + .04, b.at["Head"][2] + .32], [s * (half - .02), ey - .16, b.at["Head"][2] + .12]])
        tubes.append(tube(side, thick * 1.2, 6, 1, np.tile(Y, (5, 1))))
    tubes.append(tube(np.array([[-(ex - wide + .02), ey + .06, nose + .02], [0, ey + .09, nose + .05], [ex - wide + .02, ey + .06, nose + .02]]), thick, 6, 1, np.tile(Y, (3, 1))))
    tubes.append(tube(np.array([[-(ex - wide * .4), ey + tall * .55, nose - .01], [0, ey + tall * .55, nose + .03], [ex - wide * .4, ey + tall * .55, nose - .01]]), thick * .9, 6, 1, np.tile(Y, (3, 1)))) if drop > .06 else None

    def place(v):
        if up is None:
            return v
        rise, back, tilt = up; o = np.array([0, ey, nose])
        q = v - o; c, s_ = np.cos(tilt), np.sin(tilt)
        return np.stack([q[:, 0], q[:, 1] * c - q[:, 2] * s_ + o[1] + rise, q[:, 1] * s_ + q[:, 2] * c + o[2] - back], 1)
    v, f = join(*tubes); b.solid("Frame", place(v), f, out, frame, .35)
    if lens is not None:
        v, f = join(*lenses); b.solid("Lenses", place(v), f, out, lens, .06, alpha=alpha)


def belt(b, y, colour=(.03, .03, .03), buckle=(.55, .55, .56), half=.18, out=.20, plate=(.26, .15), over=None):
    r = b.room([-2.6, y - .6, -2.2], [2.6, y + .6, 2.4], .07, .16)
    if not over and b.cut_legs is None and "school" not in b.who:
        b.add("Belt", r, r.d - out, 1000, lambda P, N: (np.array(colour) * np.ones(P.shape), .010 * (bump(np.abs(P[..., 1] - y) - half + .05, .012))),
              [lambda p: half - np.abs(p[..., 1] - y)], size=512, hide=None, thick=.04, turn=.05, rough=.45, calm=20, fine=.5,
              allow=lambda q, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand", "UpLeg", "Leg")) < .3)
    else:                                                   # a stiff hoop round whatever is worn there
        worn = [p.outer[0] for p in b.pieces if p.name in (over or ("Trousers", "Shirt"))]
        worn = np.vstack([v[(np.abs(v[:, 1] - y) < half) & (np.abs(v[:, 0]) < 2.2)] for v in worn])
        hoop = np.array(MultiPoint(worn[:, [0, 2]]).convex_hull.buffer(.035).exterior.coords)
        n = 72; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hoop, axis=0), axis=1))]; at = np.linspace(0, far[-1], n, endpoint=False)
        hoop = np.stack([gaussian_filter(np.interp(at, far, hoop[:, k]), 1.2, mode="wrap") for k in (0, 1)], 1); middle = hoop.mean(0); away = unit(hoop - middle)
        rows = [(-half, -.05), (-half, .03), (-half + .03, .05), (half - .03, .05), (half, .03), (half, -.05)]
        v = np.vstack([np.stack([hoop[:, 0] + away[:, 0] * o, np.full(n, y + h), hoop[:, 1] + away[:, 1] * o], 1) for h, o in rows])
        f = np.array([q for i in range(5) for j in range(n) for q in ((i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))])
        if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * (v[f[:, 0]] - [middle[0], y, middle[1]])).sum() < 0:
            f = f[:, ::-1]
        w = b.bone(Hips=1)
        if over:                                             # a high waist bends with the back
            w = b.body.weights(v, lambda q, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand", "UpLeg", "Leg")) < .3); w = np.tile(w.reshape(len(rows), n, -1).mean(0), (len(rows), 1))
        b.solid("Belt", v, f, w, colour, .45)
    z = b.pieces[-1].outer[0]; z = z[np.abs(z[:, 0]) < .3][:, 2].max()
    w, h = plate
    ring_ = np.array([[-w, -h], [w, -h], [w, h], [-w, h]]); v = np.array([[x, y + yy, z + d] for d, k in ((-.02, 1), (.05, 1), (.075, .86)) for x, yy in ring_ * k])
    f = [(i + 4 * k, (i + 1) % 4 + 4 * k, (i + 1) % 4 + 4 * k + 4) for k in (0, 1) for i in range(4)] + [(i + 4 * k, (i + 1) % 4 + 4 * k + 4, i + 4 * k + 4) for k in (0, 1) for i in range(4)] + [(8, 9, 10), (8, 10, 11)]
    b.solid("Buckle", v, np.array(f), b.pieces[-1].outer[3].mean(0), buckle, .3)


def flap_pocket(P, N, h, at, half=(.46, .50), pleat=True, flap=True):
    """Relief of a chest pocket with a pointed flap."""
    front = N[..., 2] > .15
    e = box(P, at, half, .16)
    h = h + front * (.010 * (e < 0) - .015 * bump(e, .013) - .008 * bump(e + .06, .009))
    if flap:
        x, y = np.abs(P[..., 0] - at[0]), P[..., 1]
        top = at[1] + half[1] + .03
        fl = np.maximum(np.maximum(x - half[0] - .02, y - top), top - .30 - .10 * (1 - x / half[0]) - y)
        h = h + front * (.014 * (fl < 0) - .018 * bump(fl, .013) - .007 * bump(fl + .05, .008))
        if pleat:
            h = h + front * .010 * (x < .09) * (fl > 0) * (e < -.02)
    return h


def kemeja(b, r, colour, bottom, tuck=None, sleeve=.80, rooms=None, arms=None, extra=None, pockets=((.86, -1.12), (-.86, -1.12)), pocket=None, buttons=(.8, .78, .72), epaulettes=None,
           neck_v=.30, loose=.8, folds=.05, tris=11000, size=2048, collar_=True, collar_colour=None, chest=.11, name="Shirt", close=.12):
    """A buttoned shirt with a folded collar. bottom: height of the hem (tucked in when `tuck` is the belt's height)."""
    c = np.array(colour)
    long = sleeve > 1
    rooms = rooms or ([(tuck - .5, .05), (tuck, .06), (tuck + .45, .17), (b.waist + .9, .18), (b.shoulder - .5, .11)] if tuck else [(bottom - 1, .26), (b.hip, .24), (b.waist, .19), (b.shoulder - .5, .11)])
    arms = arms or ([(0, .08), (.5, .10), (1, .14), (1.6, .16), (1.9, .12), (2.2, .12)] if long else [(0, .08), (.4, .12), (.8, .18), (1.2, .2)])
    S = shirt_field(b, r, chest, arms, rooms, folds=folds, loose=(lambda y: loose * ease(y, tuck + .1, tuck + 1.1)) if tuck else loose, neck=.03, tucked=bool(tuck))
    high = .14 if "school" in b.who else 0                 # children's necks are thin: the collar closes higher up
    foot = lambda p: b.neck + .30 + high - .52 * ease(p[..., 2], -.4, .9) - p[..., 1]
    vee = lambda p: np.where(p[..., 2] > .2, np.maximum(np.abs(p[..., 0]) - .62 * ease(p[..., 1], b.neck - .30 - neck_v, b.neck + .15), b.neck - .30 - neck_v - p[..., 1]), 9)
    low = lambda p: p[..., 1] - bottom - (0 if tuck else .16 * ease(np.abs(p[..., 0]), 1.0, 1.7))

    def cloth(P, N):
        x, y = P[..., 0], P[..., 1]
        front = N[..., 2] > .1
        h = cloth_height(P, N, b, 151)
        a = c * np.ones(P.shape)
        h = h - .010 * armhole(b, P, 1.74) - .010 * arm_line(b, P, sleeve - (.07 if not long else .20), .03) - (0 if tuck else .009 * bump(low(P) - .12, .013))
        h = h + .008 * (np.abs(x) < .15) * front - .012 * bump(np.abs(x) - .15, .012) * front
        h = h - .010 * bump(y - b.shoulder + .15, .014) * (N[..., 2] < -.2)
        for px, py in pockets:
            h = pocket(P, N, h, (px, b.shoulder + py)) if pocket else flap_pocket(P, N, h, (px, b.shoulder + py))
        for i in range(8):
            m, k, holes = button(P, (.0, b.neck - .48 - neck_v - i * .52), .048)
            a[m] = buttons; h = np.where(m, h + k, h)
        for px, py in pockets:
            if pocket is None:
                m, k, _ = button(P, (px, b.shoulder + py + .20), .042); a[m] = buttons; h = np.where(m, h + k, h)
        return extra(P, N, a, h) if extra else (a, h)
    p = b.add(name, r, S, tris, cloth, [foot, vee, low, sleeve_end(b, sleeve, 1.2 if sleeve > 1.4 else .8 if long else .4)], weigh=None if tuck else skirted(b, .3), size=size, calm=8)
    if collar_:
        shirt_collar(b, r, S, collar_colour or colour, neck_v, close=close)
    if epaulettes is not None:
        for s in (1, -1):
            t = np.linspace(0, 1, 9)
            line = np.stack([s * (.80 + 1.02 * t), 0 * t + b.shoulder + 1.6, 0 * t + b.at["LeftArm"][2] + .10], 1)
            pos, nn, ww = b.drop(line, np.tile(Y, (9, 1)), [p], reach=.5)
            ok = ~np.isnan(pos[:, 0]); pos, nn, ww = pos[ok], nn[ok], ww[ok]
            v, f = tube(pos + nn * .03, np.interp(np.linspace(0, 1, len(pos)), [0, .12, .2, 1], [.10, .19, .20, .23]), 6, .16, nn)
            b.solid("Epaulette" + "LR"[s < 0], v, f, np.repeat(ww, 6, 0), epaulettes, .85)
    return p, S


def shirt_collar(b, r, S, colour, neck_v=.3, stand=.30, fall=.46, tip=.26, paint=None, close=.12):
    """Stand and leaf of a shirt collar, laid along the edge of the neck opening."""
    ax = np.array([0, 0, b.at["Neck"][2] + .10])
    if b.cut_shirt is not None or "school" in b.who:        # men's and children's collars lie close to the neck and low, so that the neck shows
        close, stand, fall, tip = max(close, .36), stand * .85, fall * .88, tip * .8
    if b.cut_shirt is not None:                             # and end in points instead of lying round on the shoulders
        fall, tip = fall * .78, tip * 1.55
    n = 53
    a = np.linspace(.36, 2 * np.pi - .36, n)
    d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    f = ease(np.cos(a), -.6, .95)
    y0 = b.neck + (.17 if b.cut_shirt is not None else .31 if "school" in b.who else .27) - .60 * f
    t = np.linspace(.2, 2.4, 110)

    def out(y, m):
        line = ax + d[:, None] * t[None, :, None]; line[..., 1] = np.broadcast_to(y, n)[:, None]
        q = np.minimum(r.at(S, line.reshape(-1, 3)), r.at(r.d, line.reshape(-1, 3)) - .05).reshape(n, -1) if m else r.at(r.d, line.reshape(-1, 3)).reshape(n, -1) - .06
        return gaussian_filter(t[np.minimum((q > 0).argmax(1), 109)], 1.5)
    ends = np.minimum(a - .36, 2 * np.pi - .36 - a)
    point = np.exp(-(ends / .42) ** 2)
    r0, r1 = out(y0, True), out(y0 + stand, False)
    rise = stand * (1 - .25 * f)
    base = ax + d * (r0 - .02)[:, None]; base[:, 1] = y0 - .06
    crest = ax + d * np.maximum(r1 + .05, r0 - close)[:, None]; crest[:, 1] = y0 + rise
    drop_ = fall + tip * point
    leaf_y = y0 + rise - drop_
    r2 = out(leaf_y, True)
    side = np.stack([d[:, 2], 0 * a, -d[:, 0]], 1) * np.sign(np.pi - a)[:, None]
    leaf = ax + d * np.maximum(r2 + .06, r0 + .05)[:, None]; leaf[:, 1] = leaf_y
    leaf -= side * (.10 * point)[:, None]
    mid = (crest + leaf) / 2 + d * .05
    rows = [base, (base + crest) / 2 + d * .0, crest - [0, .02, 0], crest + d * .045 + [0, .015, 0], crest + d * .085 - [0, .03, 0], mid, (mid + leaf) / 2 + d * .012, leaf]
    v = np.vstack(rows); m = len(rows)
    v[4 * n:] = clear(r, np.minimum(S, r.d - .05), v[4 * n:], .055)
    tri = np.array([q for i in range(m - 1) for j in range(n - 1) for q in ((i * n + j, i * n + j + 1, (i + 1) * n + j + 1), (i * n + j, (i + 1) * n + j + 1, (i + 1) * n + j))])
    if (normals(v, tri)[6 * n:] * np.tile(d, (2, 1))).sum() < 0:
        tri = tri[:, ::-1]
    c = np.array(colour)
    tone = lambda P, N: (paint(P, N) if paint else c * np.ones(P.shape), .004 * waves(P, (2, 2, 2), 61))
    w = b.body.weights(v, lambda p, w: w[:, b.J["Head"]] < .3)
    w = np.maximum(even(w, tri, 10, .7), 0); w /= w.sum(1, keepdims=True)
    b.pieces.append(Piece("Collar", v, tri, w, tone, size=512, thick=.03, turn=.05))


def shield(P, at, half, ax=0):
    """Distance to a shield-shaped patch; `ax` picks the coordinate that runs across it."""
    x, y = np.abs(P[..., ax] - at[0]), P[..., 1] - at[1]
    return np.maximum(np.maximum(x - half, y - half * 1.15), (x * .9 - (y + half * 1.35) * .8) * .8)


@outfit
def seragam(b):
    """Civil servant: khaki short-sleeved uniform, black belt, sunglasses, watch, black shoes."""
    khaki = np.array([.70, .565, .36])
    y = b.waist + .02
    r = b.room([-5, y - .9, -2.4], [5, b.neck + 1.2, 2.9], .08)
    trousers(b, khaki * .97, TAPERED, .30, y + .16, rise=.09, crease=.012)

    def marks(P, N, a, h):
        x, yy = P[..., 0], P[..., 1]
        front = N[..., 2] > .15
        tag = box(P, (-.86, b.shoulder - .46), (.36, .065))
        k = (tag < 0) & front
        a = np.where(k[..., None], .05, a); h = h + .014 * k
        ink = stamp("PEGAWAI", (-.86, b.shoulder - .46), .065)(x, yy) * k
        a = a + ink[..., None] * .85
        pin = np.hypot(x - .86, yy - b.shoulder + .40) - .11
        a = np.where(((pin < 0) & front)[..., None], np.where((pin > -.03)[..., None], [.80, .66, .28], [.62, .48, .16]), a); h = h + .014 * (pin < 0) * front
        out_ = (np.abs(N[..., 0]) > .45) & (x > 1.7)
        c_ = b.at["LeftArm"] * .55 + b.at["LeftForeArm"] * .45
        q = shield(P, (c_[2] + .02, c_[1] + .10), .26, 2)
        a = np.where(((q < 0) & out_)[..., None], np.where((q > -.045)[..., None], [.85, .70, .28], [.12, .24, .42]), a); h = h + .012 * (q < 0) * out_
        st = np.hypot(P[..., 2] - c_[2] - .02, yy - c_[1] - .12) - .09
        a = np.where(((st < 0) & out_)[..., None], [.90, .80, .45], a)
        return a, h
    kemeja(b, r, khaki, y - .1, tuck=y, sleeve=.80, extra=marks, buttons=(.50, .40, .26), epaulettes=khaki * .97)
    belt(b, y)
    wristwatch(b, "Left", (.05, .05, .05))
    glasses(b)
    shoes(b, (.035, .033, .033), (.03, .03, .03), top=.80, low=.42, mouth=.46, rough=.32)


# --- uniforms, office and delivery ------------------------------------------------
def block(at, half, square=4, n=20, m=10, taper=0.0):
    """A box with rounded edges; taper narrows its foot."""
    u, t = np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, m)
    p = lambda k: np.sign(k) * np.abs(k) ** (2 / square)
    v = np.array([[p(np.cos(j)) * p(np.cos(i)), p(np.sin(j)), p(np.cos(j)) * p(np.sin(i))] for j in t for i in u])
    v[:, [0, 2]] *= (1 - taper * (1 - v[:, 1:2]) / 2)
    f = np.array([q for j in range(m - 1) for i in range(n) for q in ((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n), (j * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))])
    return v * np.array(half) + at, f


def undershirt(b, r, colour, low=1.2, over=None):
    """What shows of a T-shirt in the opening of a shirt. over: the field of that shirt, if it would come through."""
    F = r.d - .035 if b.cut_shirt is None else np.minimum(r.d - .06, r.skin - .06)
    b.add("Under", r, F if over is None else np.maximum(F, over + .09), 1600, lambda P, N: (np.array(colour) * np.ones(P.shape), .010 * bump(b.neck + .02 - P[..., 1], .015)),
          [lambda p: b.neck + .10 - .22 * ease(p[..., 2], 0, .9) - p[..., 1], lambda p: p[..., 1] - b.shoulder + low, lambda p: .75 - np.abs(p[..., 0]), lambda p: p[..., 2] - .1], size=256, hide=None if b.cut_shirt is None else .05, thick=.02, turn=.02)


def necktie(b, over, colour, low, paint=None):
    """A tie lying on the shirt front, from the collar down to `low`."""
    y0 = b.neck - .44
    k = np.linspace(0, 1, 26)
    y = y0 + (low - y0) * k
    w = np.interp(y - low, [0, .30, .5, (y0 - low) * .6, y0 - low], [.02, .30, .29, .20, .12])
    a = np.linspace(-1, 1, 7)
    g = np.stack([(w[:, None] * a).ravel(), np.repeat(y, 7), np.full(26 * 7, 3.0)], 1)
    pos, nn, ww = b.drop(g, np.tile(Z, (len(g), 1)), over, reach=3)
    z = pos[:, 2].reshape(26, 7)
    z = np.maximum(gaussian_filter(np.maximum(z, z.max(1, keepdims=True) - .02), (1.6, 1.2)), z) + .035
    v = g.copy(); v[:, 2] = z.ravel()
    f = np.array([q for i in range(25) for j in range(6) for q in ((i * 7 + j, (i + 1) * 7 + j, (i + 1) * 7 + j + 1), (i * 7 + j, (i + 1) * 7 + j + 1, i * 7 + j + 1))])
    c = np.array(colour)
    ww = gaussian_filter(ww.reshape(26, 7, -1).mean(1), (1, 0)); ww /= ww.sum(1, keepdims=True)

    def silk(P, N):
        t = c * np.ones(P.shape)
        if paint is not None:
            t = np.where((np.abs(((P[..., 0] + P[..., 1]) / .30) % 1 - .5) < .045)[..., None], paint, t)
        return t, .006 * waves(P, (.8, .4, .8), 131) + .002 * np.sin((P[..., 0] - P[..., 1]) * 120)
    b.pieces.append(Piece("Tie", v, f, np.repeat(ww, 7, 0), silk, size=512, thick=.025, turn=.03, rough=.55))
    v, f = block([0, y0 + .09, z[0].max() + .035], (.23, .19, .11), 3, taper=.45)
    b.solid("Knot", v, f, ww[0], colour, .55)


def sash(b, r, F, colour, high, low, width=.17, name="Sash", centre=.15):
    """A belt worn across the body: over the shoulder at `high` = (x, y) and round the other hip at `low`."""
    hi, lo = np.array([*high, centre]), np.array([*low, centre])
    c, e = (hi + lo) / 2, unit(hi - lo)
    a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    d = np.cos(a)[:, None] * e + np.sin(a)[:, None] * Z
    t = np.linspace(.3, 4.2, 260)
    q = r.at(F, (c + d[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(72, -1)
    path = c + d * gaussian_filter(t[(q > .05).argmax(1)], 1.3, mode="wrap")[:, None]
    path = clear(r, F, path, .055)
    n = unit(np.stack([r.at(F, path + k * r.h) - r.at(F, path - k * r.h) for k in np.eye(3)], 1))
    v, f = tube(path, width, 4, .18, n, closed=True)
    w = b.body.weights(path, lambda p, w: sum(w[:, b.J[i + j]] for i in ("Left", "Right") for j in ("Arm", "ForeArm", "Hand")) + w[:, b.J["Head"]] < .35)
    b.solid(name, v, f, even(np.repeat(w, 4, 0), f, 10, .7), colour, .5)
    return path, n


def peaked_cap(b, white, checks, strap, brim=(.05, .05, .055)):
    """An officer's cap: checked band, wide crown rising in front, black peak and a badge of our own."""
    h = b.base[b.used]; h = h[(h[:, 1] > 7.35) & (h[:, 1] < 7.85)]
    a, z0, z1 = np.abs(h[:, 0]).max() + .10, h[:, 2].min() - .10, h[:, 2].max() + .10
    cz, c = (z0 + z1) / 2, (z1 - z0) / 2
    n = 72
    q = np.linspace(0, 2 * np.pi, n, endpoint=False)        # from the front, round the wearer's left
    s_, c_ = np.sin(q), np.cos(q)
    f = (1 + c_) / 2                                        # 1 in front, 0 behind
    foot = 7.36 + .26 * ease(c_, -.8, .7)
    ring = lambda out, y: np.stack([(a + out) * s_, y * np.ones(n), cz + (c + out) * c_], 1)
    edge = foot + .46 + .16 + .42 * f ** 1.3                # rim of the crown, high in front
    rows = [ring(-.03, foot + .02), ring(0, foot), ring(.01, foot + .44), ring(.03, foot + .47), ring(.26 + .04 * f, edge - .22), ring(.42 + .06 * f, edge - .07), ring(.45 + .06 * f, edge + .02), ring(.40 + .05 * f, edge + .09)]
    top = [ring((-a) * k + .38 * (1 - k), 0) for k in (.25, .5, .75, .97)]
    for k, t in zip((.25, .5, .75, .97), top):
        t[:, 1] = edge * (1 - k) + (edge.mean() + .10) * k + .11 + .05 * np.sin(k * np.pi / 2); rows.append(t)
    v = np.vstack(rows); m = len(rows)
    tri = np.array([p for i in range(m - 1) for j in range(n) for p in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))])
    head = b.bone(Head=1)
    white, checks = np.array(white), np.array(checks)

    def cloth(P, N):
        ang = np.arctan2(P[..., 0] / a, (P[..., 2] - cz) / c)
        ft = 7.36 + .26 * ease(np.cos(ang), -.8, .7)
        y = P[..., 1] - ft
        out = white * np.ones(P.shape)
        k = (np.floor(ang * 36 / (2 * np.pi) * 1.0) + np.floor((y - .10) / .115)) % 2 == 0
        band = (y > .10) & (y < .445)
        out = np.where((band & k)[..., None], checks, out)
        out = np.where((y < .10)[..., None], .06, out)
        return out, -.012 * bump(y - .455, .012) + .006 * waves(P, (.8, .8, .8), 141) * (y > .5)
    b.pieces.append(Piece("Cap", v, tri, np.tile(head, (len(v), 1)), cloth, size=1024, thick=0, rough=.75))
    b.covered = lambda p: p[..., 1] - (7.36 + .26 * ease((p[..., 2] - cz) / c, -.8, .7)) > .12
    # the peak
    g = np.linspace(-1.22, 1.22, 31); e = np.cos(g / 1.22 * np.pi / 2) ** .55
    foot_ = 7.36 + .26 * ease(np.cos(g), -.8, .7)
    P_ = [np.stack([(a + .02 + .20 * e * k) * np.sin(g), foot_ + .05 - .27 * e * k ** 1.3, cz + (c + .02) * np.cos(g) + .66 * e * k], 1) for k in (0, .3, .6, .85, 1)]
    v = np.vstack(P_); tri = np.array([p for i in range(4) for j in range(30) for p in ((i * 31 + j, (i + 1) * 31 + j, (i + 1) * 31 + j + 1), (i * 31 + j, (i + 1) * 31 + j + 1, i * 31 + j + 1))]); f = f[:, ::-1] if back else f
    b.pieces.append(Piece("Peak", v, tri, np.tile(head, (len(v), 1)), lambda P, N: (np.array(brim) * np.ones(P.shape), 0 * P[..., 0]), size=128, thick=.03, turn=.03, rough=.16, fine=0))
    # gold strap with its two buttons
    path = np.stack([(a + .045) * np.sin(g), foot_ + .115 + 0 * g, cz + (c + .045) * np.cos(g)], 1)
    v, f_ = tube(path, .055, 6, .4, np.stack([np.sin(g), 0 * g, np.cos(g)], 1)); b.solid("Strap", v, f_, head, strap, .35)
    for i in (0, -1):
        v, f_ = block(path[i], (.07, .07, .07), 2, 12, 8); b.solid("Button" + "LR"[i], v, f_, head, strap, .3)
    # the badge: a silver star in a ring
    k = n // 1; o = np.array([0, foot[0] + .62, 0]); lean = unit(np.array([0, .40, 1.0])); lean = unit(Z * .9 - Y * .42)
    up = np.cross(lean, X); up = up if up[1] > 0 else -up
    o[2] = cz + c + .30
    th = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    rim = lambda R, d: o + d * lean + np.cos(th)[:, None] * X * R + np.sin(th)[:, None] * up * R * 1.12
    v = np.vstack([rim(.30, -.12), rim(.32, .0), rim(.28, .04), rim(.15, .06), [o + lean * .08]])
    tri = [p for i in range(3) for j in range(32) for p in ((i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32), (i * 32 + j, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j))] + [(96 + j, 96 + (j + 1) % 32, 128) for j in range(32)]

    def emblem(P, N):
        x, y = (P - o) @ X / .30, (P - o) @ up / .335
        rr, t = np.hypot(x, y), np.arctan2(x, y)
        star = rr < .17 / np.cos((t + np.pi / 5) % (2 * np.pi / 5) - np.pi / 5) * 1.0
        star = rr * (1 + .62 * np.abs(((t / (2 * np.pi / 5)) % 1) - .5) * 0 + .9 * (1 - 2 * np.abs(((t / (2 * np.pi / 5)) % 1) - .5))) < .52
        leaf = (np.abs(rr - .70 - .07 * np.sin(t * 22)) < .07) & (np.abs(t) > .35)
        ring_ = rr > .90
        out = np.where((star | leaf | ring_)[..., None], [.82, .83, .85], [.06, .07, .10])
        return out, .012 * (star | leaf | ring_)
    b.pieces.append(Piece("Badge", v, np.array(tri), np.tile(head, (len(v), 1)), emblem, size=256, thick=0, rough=.35, fine=0))


@outfit
def polantas(b):
    """Traffic police: grey-brown shirt, white cap, belt and shoulder strap, striped cuffs, black cargo trousers."""
    drab, white = np.array([.565, .515, .465]), np.array([.93, .93, .92])
    y = b.waist + .02
    r = b.room([-6.2, y - .9, -2.4], [6.2, b.neck + 1.2, 2.9], .085)

    def cargo(P, N, c, h):
        cy = b.crotch - 1.35
        side = np.abs(N[..., 0]) > .35
        e = np.maximum(np.abs(P[..., 2] - .1) - .55, np.abs(P[..., 1] - cy) - .62)
        fl = np.maximum(np.abs(P[..., 2] - .1) - .58, np.abs(P[..., 1] - cy - .58) - .16)
        h = h + side * (.022 * (e < 0) + .020 * (fl < 0) - .016 * bump(e, .016) - .016 * bump(fl, .014) - .010 * bump(P[..., 2] - .1, .02) * (e < 0) * (fl > 0))
        return c, h
    trousers(b, [.085, .087, .095], [(0, .06), (.5, .10), (1, .12), (1.4, .12), (1.8, .20), (2, .20)], .34, y + .16, rise=.09, folds=.035, paint=cargo, break_=.04)
    tag, chest = stamp("RAKA", (-.86, b.shoulder - .50), .10), b.shoulder

    def marks(P, N, a, h):
        x, yy = P[..., 0], P[..., 1]
        front = N[..., 2] > .15
        k = (box(P, (-.86, chest - .50), (.40, .10)) < 0) & front
        rim = k & (box(P, (-.86, chest - .50), (.40, .10)) > -.018)
        a = np.where(k[..., None], drab * 1.12, a); a = np.where(rim[..., None], .12, a); h = h + .012 * k
        a = a * (1 - (tag(x, yy) * k)[..., None]) + .06 * (tag(x, yy) * k)[..., None]
        q = shield(P, (.84, chest - .42), .17)               # gold badge
        a = np.where(((q < 0) & front)[..., None], np.where((np.hypot(x - .84, yy - chest + .42) < .075)[..., None], [.55, .40, .10], [.83, .64, .20]), a); h = h + .022 * np.clip(-q / .04, 0, 1) * front
        for sx in (.86, -.86):                              # winged pin on the pocket flap
            u, w = np.abs(x - sx), yy - chest + .80
            wing = (np.abs(w - .22 * u) < .045 * (1 - u / .24)) & (u < .22) & front
            a = np.where(wing[..., None], [.92, .90, .88], a); a = np.where(((np.hypot(u, w) < .042) & front)[..., None], [.70, .12, .12], a)
        out_ = (np.abs(N[..., 0]) > .45) & (np.abs(x) > 1.6)
        for s, col in (("Left", [.10, .16, .34]), ("Right", [.72, .10, .12])):
            c_ = b.at[s + "Arm"] * .60 + b.at[s + "ForeArm"] * .40
            on = out_ & (np.sign(x) == np.sign(c_[0]))
            q = shield(P, (c_[2] + .02, c_[1] + .10), .27, 2)
            a = np.where(((q < 0) & on)[..., None], np.where((q > -.045)[..., None], [.88, .72, .25] if s == "Left" else [.93, .93, .92], col), a); h = h + .012 * (q < 0) * on
            d = np.hypot(P[..., 2] - c_[2] - .02, yy - c_[1] - .13)
            a = np.where(((d < .11) & on)[..., None], [.85, .72, .30] if s == "Left" else [.35, .60, .85], a)
            a = np.where(((d < .055) & on)[..., None], [.95, .95, .95], a)
        return a, h
    shirt, S = kemeja(b, r, drab, y - .1, tuck=y, sleeve=1.99, extra=marks, buttons=drab * .62, epaulettes=drab * .96, neck_v=.20, close=.26, loose=.45,
                       rooms=[(y - .5, .03), (y, .04), (y + .25, .05), (y + .7, .11), (b.waist + .9, .13), (b.shoulder - .5, .11)])
    undershirt(b, r, [.42, .39, .37])
    for s, sg in (("Left", 1), ("Right", -1)):              # collar tabs
        pos, nn, ww = b.drop(np.array([[sg * .47, b.neck - .22, 3.0]]), Z[None], [b.pieces[-2]], reach=3)
        if not np.isnan(pos[0, 0]):
            v, f = block([0, 0, 0], (.075, .12, .02), 5, 12, 6); e = unit(np.cross(Y, nn[0])); g = np.cross(nn[0], e)
            b.solid("Tab" + s[0], pos[0] + nn[0] * .015 + v[:, :1] * e + v[:, 1:2] * g + v[:, 2:] * nn[0], f, ww[0], (.07, .07, .08), .6)
    # striped cuffs over the forearms
    navy = np.array([.07, .12, .27])
    G = S.copy(); x = r.x
    for s in ("Left", "Right"):
        t, q = b.arm(x, s)
        G = np.where((t > 1.2) & (q < 1.6), np.minimum(S - .11, q - np.interp(t, [1.3, 1.45, 1.98], [.60, .60, .44])), G)

    def stripes(P, N):
        a = navy * np.ones(P.shape); h = 0 * P[..., 0]
        for s, sg in (("Left", 1), ("Right", -1)):
            A, B = b.at[s + "ForeArm"], b.at[s + "Hand"]; ax = unit(B - A)
            u = unit(np.cross(ax, Z)); w = np.cross(ax, u); q = P - A
            ang = np.arctan2(q @ u, q @ w); t, _ = b.arm(P, s)
            on = np.sign(P[..., 0]) == sg
            line = (np.abs((ang * 7 / (2 * np.pi)) % 1 - .5) < .17) & (t > 1.50) & (t < 1.90)
            a = np.where((line & on)[..., None], white, a); h = h - on * (.012 * bump(t - 1.50, .012) + .012 * bump(t - 1.90, .012))
        return a, h
    arms = lambda p: np.maximum(*[np.where(b.arm(p, s)[1] < 1.2, np.minimum(b.arm(p, s)[0] - 1.42, 1.96 - b.arm(p, s)[0]) * 2.4, -9) for s in ("Left", "Right")])
    b.add("Cuffs", r, G, 1600, stripes, [arms], size=512, hide=None, thick=.04, turn=.05, rough=.6, whole=True)
    belt(b, y, white, (.80, .80, .80), half=.20, out=.30, plate=(.24, .19))
    sash(b, r, np.minimum(S, r.d - .16), white, (1.05, b.shoulder + .55), (-1.60, y + .02))
    hips = b.bone(Hips=.7, Spine=.3); edge = b.pieces[[p.name for p in b.pieces].index("Belt")].outer[0]
    for i, (sx, z, half) in enumerate([(-1, .15, (.17, .46, .30)), (1, .25, (.17, .30, .25)), (1, -.55, (.15, .26, .20)), (-1, -.60, (.15, .24, .18))]):
        near = edge[(np.sign(edge[:, 0]) == sx) & (np.abs(edge[:, 2] - z) < .25)]
        v, f = block([sx * (np.abs(near[:, 0]).max() + half[0] * .75), y - half[1] * .55, z], half, 5, taper=.12)
        b.solid(f"Pouch{i}", v, f, hips, white * .97, .5)
        v, f = block([sx * (np.abs(near[:, 0]).max() + half[0] * .80), y - half[1] * .55 + half[1] * .62, z], (half[0] * 1.06, half[1] * .42, half[2] * 1.05), 5)
        b.solid(f"Flap{i}", v, f, hips, white, .5)
    peaked_cap(b, (1, 1, .99), [.12, .36, .72], (.82, .62, .22))
    shoes(b, (.035, .034, .036), (.03, .03, .03), top=1.0, low=.62, mouth=.42, rough=.34)


def food_mark(scale):
    """Our delivery mark: a paper bag with a fork and spoon cut out of it. Returns f(x, y), centre at 0."""
    im = Image.new("L", (256, 300)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([18, 74, 238, 290], 26, fill=255)
    d.arc([78, 12, 178, 140], 180, 360, fill=255, width=20)
    for x in (72, 90, 108):
        d.line([(x, 112), (x, 158)], fill=0, width=9)
    d.arc([68, 130, 112, 180], 0, 180, fill=0, width=10); d.line([(90, 170), (90, 256)], fill=0, width=14)
    d.ellipse([146, 108, 194, 178], fill=0); d.line([(170, 170), (170, 256)], fill=0, width=14)
    m = np.asarray(im, float) / 255; k = 300 / scale
    return lambda x, y: map_coordinates(m, [150 - y * k, 128 + x * k], order=1, cval=0)


@outfit
def kurir(b):
    """Food delivery: orange jacket and helmet, dark collar, grey bands, and a delivery box on the back."""
    orange, dark, grey = np.array([.93, .33, .10]), np.array([.13, .135, .155]), np.array([.70, .72, .72])
    sh = b.shoulder
    icon, word = food_mark(.52), stamp("ANTAR MAKAN", (.58, sh - 1.13), .095)
    neck_v = .22

    def marks(P, N, a, h, on, along, trunk, front):
        x, y = P[..., 0], P[..., 1]
        ax_ = np.abs(x)
        rag = np.abs((ax_ - .82) * .55 - (sh + .20 - y) * .32 - .02) < .045            # raglan piping, neck to armpit
        rag &= (y > sh - 1.15) & (np.abs(N[..., 2]) > .15) & (ax_ < 1.75)
        band = on & (np.abs(along - .66) < .055)
        a = np.where((rag | band)[..., None], grey, a); h = h + .008 * (rag | band)
        ink = np.maximum.reduce([icon(x - .58, y - sh + .74), word(x, y)]) * front * trunk
        a = a * (1 - ink[..., None]) + .96 * ink[..., None]
        rib = y - (b.hip - .15) < .42
        return np.where((rib & trunk)[..., None], a * .93, a), h
    foot = lambda p: b.neck + .30 - .52 * ease(p[..., 2], -.4, .9) - p[..., 1]
    vee = lambda p: np.where(p[..., 2] > .2, np.maximum(np.abs(p[..., 0]) - .62 * ease(p[..., 1], b.neck - .30 - neck_v, b.neck + .15), b.neck - .30 - neck_v - p[..., 1]), 9)
    J, r, F = rider_jacket(b, orange, marks, foot, vee)
    shirt_collar(b, r, F, dark, neck_v, stand=.32, fall=.52, tip=.30)
    undershirt(b, r, dark * .8)
    helmet(b, orange, stamp, None, visor=False)
    shell = b.covered
    b.covered = lambda p: shell(p) | (p[..., 1] < b.chin[1] + .75)          # no loose hair under the rim
    q = np.linspace(0, np.pi, 26)                           # chin strap
    H = head_room(b, .05, .12, low=.4)
    cz = b.at["Head"][2] + .30
    path = np.stack([.78 * np.cos(q), b.chin[1] + .42 - .50 * np.sin(q) ** .7, cz + (b.chin[2] - .28 - cz) * np.sin(q)], 1)
    path = gaussian_filter(clear(H, H.skin, path, .035), (1, 0))
    v, f = tube(path, .065, 4, .2, unit(np.stack([np.cos(q), -np.sin(q), .3 * np.sin(q)], 1))); b.solid("ChinStrap", v, f, b.bone(Head=1), (.05, .05, .055), .6)
    # the box: a hard, square bag against the back
    back = J.outer[0]; back = back[np.abs(back[:, 0]) < 1.2]
    half = np.array([1.62, 1.55, 1.18]); y = sh - 1.05
    z = back[np.abs(back[:, 1] - y) < 1.3][:, 2].min() - half[2] + .10
    v, f = block([0, y, z], half, 14, 32, 14)
    big, w3 = food_mark(1.15), stamp("ANTAR MAKAN", (0, y - .92), .26)

    def canvas(P, N):
        a = orange * np.ones(P.shape); yy = P[..., 1] - y
        lid = np.abs(yy - 1.02)
        a = np.where((np.abs(yy - .86) < .055)[..., None], grey, a)
        edge = np.sort(np.abs(P - [0, y, z]) / half, axis=-1)[..., 1] > .955
        a = np.where(edge[..., None], dark, a)
        rear = N[..., 2] < -.6; ink = np.maximum(big(-P[..., 0], yy - .10), w3(-P[..., 0], P[..., 1])) * rear
        for s in (1, -1):
            ink = np.maximum(ink, big((P[..., 2] - z) * -s, yy - .02) * (N[..., 0] * s > .6))
        a = a * (1 - ink[..., None]) + .96 * ink[..., None]
        return a, -.02 * bump(lid, .015) + .008 * waves(P, (.6, .6, .6), 161)
    hold = b.bone(Spine2=.6, Spine1=.4)
    b.pieces.append(Piece("Box", v, f, np.tile(hold, (len(v), 1)), canvas, size=1024, thick=0, rough=.7))
    for s in (1, -1):
        t = np.linspace(0, 1, 30)
        g = np.stack([s * (1.12 + .42 * ease(t, .35, 1)), sh + .55 - 2.55 * t, 0 * t + 3], 1)
        pos, nn, ww = b.drop(g, np.tile(Z, (30, 1)), [J], reach=3); ok = ~np.isnan(pos[:, 0]); pos, nn = pos[ok], nn[ok]
        up = np.stack([np.full(8, s * 1.12), 0 * np.arange(8) + 9, np.linspace(z + half[2], pos[0, 2], 8, endpoint=False)], 1)
        top_, n2, _ = b.drop(up, np.tile(Y, (8, 1)), [J], reach=1); ok = ~np.isnan(top_[:, 0])
        tail = np.array([[s * 1.62, sh - 2.10, z + half[2] + .60], [s * 1.40, sh - 2.15, z + half[2] - .05]])
        path = np.vstack([top_[ok] + n2[ok] * .05, pos + nn * .05, tail]); n = np.vstack([n2[ok], nn, [[s, 0, 0], [s, 0, 0]]])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; k = np.linspace(0, d[-1], 44)
        path = gaussian_filter(np.stack([np.interp(k, d, path[:, i]) for i in range(3)], 1), (1.2, 0)); n = unit(np.stack([np.interp(k, d, n[:, i]) for i in range(3)], 1))
        path = clear(r, F, path, .05)
        v, f = tube(path, .16, 4, .2, n)
        w = b.body.weights(path, lambda p, w: sum(w[:, b.J[i + j]] for i in ("Left", "Right") for j in ("Arm", "ForeArm", "Hand")) + w[:, b.J["Head"]] < .3)
        b.solid("BoxStrap" + "LR"[s < 0], v, f, even(np.repeat(w, 4, 0), f, 8, .7), dark, .7)
    shoes(b, (.09, .09, .10), (.16, .16, .17), top=.90, low=.50, mouth=.45)


def batik_cloth(width=2.3, size=1100, seed=4):
    """A repeating batik of our own: winged leaves and curling vines on black. Returns colour(u, v) in decimetres."""
    g = np.random.default_rng(seed)
    im = Image.new("RGB", (size, size), (30, 24, 23)); d = ImageDraw.Draw(im)
    rust, cream, ochre, brown = (132, 58, 34), (206, 172, 122), (164, 114, 64), (92, 56, 38)
    each = [(i * size, j * size) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    line = lambda p, c, w: [d.line([(x + a, y + b_) for x, y in p], fill=c, width=w, joint="curve") for a, b_ in each]
    poly = lambda p, c: [d.polygon([(x + a, y + b_) for x, y in p], fill=c) for a, b_ in each]

    def curl(x, y, turn, size_, c, w, hand=1):
        """A fern that rolls up, with small leaves along its back."""
        t = np.linspace(0, 1, 40); ang = turn + hand * 5.2 * t ** 1.6; st = size_ * (1 - .82 * t) / 14
        p = np.cumsum(np.stack([np.cos(ang) * st, np.sin(ang) * st], 1), 0) + [x, y]
        line([tuple(q) for q in p], c, w)
        for i in range(4, 30, 4):
            n = np.array([np.sin(ang[i]), -np.cos(ang[i])]) * hand; q = p[i]; e = np.array([np.cos(ang[i]), np.sin(ang[i])])
            L = size_ * .11 * (1 - t[i] * .6)
            poly([tuple(q), tuple(q + n * L * .6 + e * L * .5), tuple(q + n * L * 1.3 + e * L * .9), tuple(q + n * L * .4 + e * L * 1.1)], c)

    def wing(x, y, turn, L, c, vein, n=7, hand=1):
        """A bird-like leaf: long lobes fanning out from a curved spine."""
        for i in range(n):
            k = i / (n - 1); a = turn + hand * (k * 1.7 - .3); r = L * (1 - .52 * k)
            o = np.array([x, y]) + L * .16 * i * np.array([np.cos(turn + hand * 2.2), np.sin(turn + hand * 2.2)]) * .5
            t = np.linspace(0, 1, 14); mid = o + np.stack([np.cos(a + hand * .7 * t), np.sin(a + hand * .7 * t)], 1) * (r * t)[:, None]
            nn = np.stack([-np.sin(a + hand * .9 * t), np.cos(a + hand * .9 * t)], 1); wd = (r * .13 * np.sin(np.pi * np.minimum(t * .95 + .05, 1)) ** .7)[:, None]
            edge = np.vstack([mid + nn * wd, (mid - nn * wd)[::-1]])
            out = np.vstack([mid + nn * (wd + 5), (mid - nn * (wd + 5))[::-1]])
            poly([tuple(q) for q in out], (34, 25, 22)); poly([tuple(q) for q in edge], c)
            line([tuple(q) for q in mid[1:-1]], vein, 3)
            for j in range(2, 12, 2):
                line([tuple(mid[j]), tuple(mid[j] + nn[j] * wd[j] * .8 + (mid[j] - mid[j - 1]) * .8)], vein, 2)
    for _ in range(110):
        curl(*g.uniform(0, size, 2), g.uniform(0, 6.3), g.uniform(60, 130), [brown, ochre, rust][g.integers(3)], int(g.integers(3, 6)), g.choice([-1, 1]))
    spots = [(.22, .20, 2.2, 1), (.74, .34, .4, -1), (.30, .66, .9, -1), (.78, .82, 2.9, 1), (.50, .06, 3.6, -1), (.04, .46, 5.2, 1), (.55, .56, 4.4, 1)]
    for i, (x, y, t, h) in enumerate(spots):
        wing(x * size, y * size, t, size * .30, [cream, rust][i % 2], [ochre, (60, 26, 18)][i % 2], hand=h)
        wing(x * size + 40, y * size + 60, t + 2.6, size * .19, [rust, cream][i % 2], [(60, 26, 18), ochre][i % 2], 5, -h)
        curl(x * size, y * size, t + 1.2, 230, cream, 7, h); curl(x * size, y * size, t - 1.4, 200, ochre, 6, -h)
    for x, y in g.uniform(0, size, (520, 2)):
        if sum(im.getpixel((int(x), int(y)))) < 90:
            d.ellipse([x - 3.5, y - 3.5, x + 3.5, y + 3.5], fill=ochre)
    m = np.asarray(im, float) / 255; k = size / width
    return lambda u, v: np.stack([map_coordinates(m[..., c], [(-v * k) % size, (u * k) % size], order=1, mode="grid-wrap") for c in range(3)], -1)


@outfit
def batik(b):
    """Long-sleeved batik shirt worn loose, charcoal trousers, watch, black shoes."""
    bottom = b.crotch - .02
    r = b.room([-6.2, bottom - .5, -2.4], [6.2, b.neck + 1.2, 3.0], .09)
    tile = batik_cloth()

    def pattern(P, N):
        x, y = P[..., 0], P[..., 1]
        tone = tile(1.75 * np.abs(np.arctan2(x, P[..., 2] - .1)) + .95, y)
        for s, sg in (("Left", 1), ("Right", -1)):
            A, B = b.at[s + "Arm"], b.at[s + "Hand"]; ax = unit(B - A)
            t, q = b.arm(P, s); on = (t > .16) & (q < 1.3) & (np.sign(x) == sg)
            u = unit(np.cross(ax, Z)) * sg; w = Z
            tone = np.where(on[..., None], tile(.62 * np.arctan2((P - A) @ w, (P - A) @ u) + 1.1, -(P - A) @ ax), tone)
        return tone

    def dye(P, N, a, h):
        buttons_ = np.abs(a - np.array([.12, .09, .08])).sum(-1) < 1e-6
        return np.where(buttons_[..., None], a, pattern(P, N)), h
    shirt, S = kemeja(b, r, [.5, .4, .3], bottom, sleeve=1.99, extra=dye, buttons=(.12, .09, .08), pockets=(), neck_v=.12, collar_=False)
    shirt_collar(b, r, S, [.5, .4, .3], .12, paint=lambda P, N: tile(P[..., 0] * 1.0 + .4, P[..., 1] * 1.0 - P[..., 2] * .5))
    trousers(b, [.17, .17, .18], SLACKS, .30, b.waist - .3, crease=.012, under=(r, S, bottom + .05))
    wristwatch(b, "Left", (.05, .05, .05))
    shoes(b, (.04, .038, .038), (.03, .03, .03), top=.80, low=.42, mouth=.46, rough=.32)


@outfit
def kantoran(b):
    """Office worker: white shirt, dark tie, navy trousers, black belt and shoes."""
    y = b.waist + .02
    r = b.room([-6.2, y - .9, -2.4], [6.2, b.neck + 1.2, 2.9], .085)
    trousers(b, [.115, .14, .20], SLACKS, .30, y + .16, rise=.09, crease=.012)
    shirt, S = kemeja(b, r, [.90, .915, .94], y - .1, tuck=y, sleeve=1.99, buttons=(.80, .81, .84), pockets=((.86, -1.12),),
                      pocket=lambda P, N, h, at: flap_pocket(P, N, h, at, (.40, .44), flap=False), neck_v=.0, close=.30, loose=.45,
                      rooms=[(y - .5, .03), (y, .04), (y + .25, .05), (y + .7, .11), (b.waist + .9, .13), (b.shoulder - .5, .11)])
    necktie(b, [shirt], [.10, .115, .155], y + .02)
    belt(b, y, out=.29)
    wristwatch(b, "Left", (.05, .05, .05))
    shoes(b, (.035, .033, .033), (.03, .03, .03), top=.80, low=.42, mouth=.46, rough=.32)


# --- streetwear and the office, second batch -----------------------------------------
def neck_chain(b, r, F, colour, back=.62, front=-.62, thick=.015, drop=0):
    """A thin chain round the neck, resting on the skin or the shirt. drop: how far it hangs below that ring in front, for an open collar."""
    c = np.array([0, b.neck + (back + front) / 2, b.at["Neck"][2] + .15])
    e = unit(np.array([0, (front - back) / 2, .85]))
    a = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    d = np.sin(a)[:, None] * X + np.cos(a)[:, None] * e
    t = np.linspace(.15, 2.2, 200)
    if drop: c = c - Y * drop * np.maximum(0, np.cos(a))[:, None] ** 3
    q = r.at(F, (np.broadcast_to(c, d.shape)[:, None] + d[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(90, -1)
    path = clear(r, F, c + d * gaussian_filter(t[(q > .03).argmax(1)], 1.2, mode="wrap")[:, None], .035)
    v, f = tube(path, thick * (1 + .35 * (np.arange(90) % 2)), 6, 1, d, closed=True)
    w = b.body.weights(path, lambda p, w: w[:, b.J["Head"]] < .3)
    b.solid("Chain", v, f, np.repeat(w, 6, 0), colour, .25)


def tattoo(b, width=2.0, size=1000, seed=11):
    """Two full sleeves in our own drawing: waves and scales in slate, red flowers between them."""
    g = np.random.default_rng(seed)
    im = Image.new("RGB", (size, size), (255, 255, 255)); d = ImageDraw.Draw(im)
    slate, deep, red, amber = (112, 118, 118), (62, 66, 70), (190, 84, 62), (214, 160, 108)
    each = [(i * size, j * size) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    line = lambda p, c, w: [d.line([(x + a, y + e) for x, y in p], fill=c, width=w, joint="curve") for a, e in each]
    poly = lambda p, c, o=None: [d.polygon([(x + a, y + e) for x, y in p], fill=c, outline=o) for a, e in each]
    for j in range(18):                                     # rows of scales
        for i in range(18):
            x, y = (i + .5 * (j % 2)) * size / 18, j * size / 18
            for a, e in each:
                d.ellipse([x + a - 34, y + e - 34, x + a + 34, y + e + 34], fill=slate if (i * 7 + j * 3) % 5 else (150, 152, 148), outline=deep, width=4)
    for _ in range(16):                                     # curling bands
        x, y = g.uniform(0, size, 2); t = np.linspace(0, 1, 46); h = g.choice([-1, 1]); a = g.uniform(0, 6.3) + h * 5.6 * t ** 1.5; s = g.uniform(260, 380) * (1 - .8 * t) / 22
        p = np.cumsum(np.stack([np.cos(a) * s, np.sin(a) * s], 1), 0) + [x, y]
        for c, w in ((deep, 60), ((236, 222, 205), 48), (slate, 26), ((236, 222, 205), 12)):
            line([tuple(q) for q in p], c, w)
    for k, (x, y) in enumerate([(.2, .22), (.68, .12), (.45, .52), (.88, .62), (.18, .78), (.62, .88)]):
        for ring, n, c in ((92, 9, red), (62, 7, (206, 106, 78)), (34, 5, amber)):
            for i in range(n):
                a = 2 * np.pi * (i + .5 * (ring == 62)) / n + k
                o = np.array([x * size + np.cos(a) * ring * .62, y * size + np.sin(a) * ring * .62]); q = np.linspace(0, 2 * np.pi, 16)
                pet = np.stack([o[0] + ring * .46 * np.cos(q), o[1] + ring * .46 * np.sin(q)], 1)
                poly([tuple(m) for m in pet], c, deep)
    m = gaussian_filter(np.asarray(im, float) / 255, (1, 1, 0)); k = size / width

    def ink(P, skin):
        for s, sg in (("Left", 1), ("Right", -1)):
            A, B = b.at[s + "Arm"], b.at[s + "Hand"]; ax = unit(B - A); u = unit(np.cross(ax, Z)); w = np.cross(ax, u)
            t, q = b.arm(P, s)
            on = ease(t, .30, .36) * (1 - ease(t, 1.84, 1.90)) * (q < 1.2) * (np.sign(P[..., 0]) == sg)
            d_ = P - A; a = np.arctan2(d_ @ u, d_ @ w) / (2 * np.pi) * width; v = d_ @ ax
            c = np.stack([map_coordinates(m[..., i], [(v * k) % size, (a * k) % size], order=1, mode="grid-wrap") for i in range(3)], -1)
            skin = skin * (1 - on[..., None] * .92 * (1 - c))
        return skin
    b.ink = ink


@outfit
def bertato(b):
    """Black T-shirt, charcoal jeans, canvas shoes, a chain, tattooed arms and long combed-back hair."""
    black = np.array([.115, .118, .125])
    hem = b.crotch + .02
    r = b.room([-5.4, hem - .5, -2.5], [5.4, b.base[b.used][:, 1].max() + .6, 2.9], .085)
    S = shirt_field(b, r, .10, [(0, .08), (.4, .13), (.8, .20), (1.2, .22)], [(hem - 1, .20), (b.hip, .18), (b.waist, .17), (b.shoulder - .5, .10)], folds=.05, loose=.75)

    def denim(P, N, c, h):
        fade = bump(P[..., 1] - (b.hip + b.knee) / 2 - .4, .9) * (N[..., 2] > .2)
        c = c * (1 + .22 * fade * ease(N[..., 2], .2, .8) + .05 * waves(P, (3, 1.2, 3), 171))[..., None]
        for sx in (-1, 1):                                  # back pockets
            e = np.maximum(np.abs(P[..., 0] - sx * .82) - .42, np.abs(P[..., 1] - b.hip + .35) - .46); back = N[..., 2] < -.2
            h = h + back * (.010 * (e < 0) - .014 * bump(e, .014) - .008 * bump(e + .05, .01))
        return c, h
    trousers(b, [.19, .20, .225], [(0, .05), (.5, .07), (1, .11), (1.4, .13), (1.8, .16), (2, .16)], .24, b.waist - .2, paint=denim, under=(r, S, hem + .05))
    crew = lambda p: b.neck + .18 - .36 * ease(p[..., 2], -.3, .9) - p[..., 1]
    low = lambda p: p[..., 1] - hem - .05 * ease(np.abs(p[..., 0]), 1.0, 1.7)
    w1, w2 = stamp("COWO", (.86, b.shoulder - .74), .15), stamp("MAHAL", (.86, b.shoulder - .96), .15)

    def jersey(P, N):
        a = black * np.ones(P.shape)
        ink = np.maximum(w1(P[..., 0], P[..., 1]), w2(P[..., 0], P[..., 1])) * (N[..., 2] > .1)
        h = cloth_height(P, N, b, 181) - .010 * bump(crew(P) - .15, .014) - .008 * bump(low(P) - .12, .013) - .009 * arm_line(b, P, .76, .03) - .008 * armhole(b, P, 1.72)
        return a * (1 - ink[..., None]) + .90 * ink[..., None], h
    b.add("Tee", r, S, 9000, jersey, [crew, low, sleeve_end(b, .82, .4)], weigh=skirted(b, .3), size=2048, calm=8)
    neck_chain(b, r, np.minimum(S, r.d - .02), (.72, .72, .74))
    canvas_shoes(b, (.06, .06, .065))
    tattoo(b)
    locks(b, r, S, (.105, .09, .085), back=True, end=b.shoulder - .55, face_=(.80, 1.30))


def canvas_shoes(b, colour, sole=(.88, .87, .84)):
    """Low skate shoes: white sole, white wave of our own on the side, laces."""
    def side(P, N, c, h, t):
        u, y = t.u(P), P[..., 1] - t.low
        wave = np.abs(y - .30 - .10 * np.sin((u - .15) * 9)) < .028
        c = np.where((wave & (u > .15) & (u < .62) & (np.abs(N[..., 0]) > .3))[..., None], .88, c)
        lace = (np.abs(((u - .40) / .042) % 1 - .5) < .20) & (u > .38) & (u < .66) & (np.abs(P[..., 0] - t.shape.centroid.x) < .22) & (N[..., 1] > .45)
        return np.where(lace[..., None], .86, c), h + .02 * lace - .012 * bump(u - .72, .012)
    shoes(b, colour, sole, top=.78, low=.46, mouth=.44, paint=side, thick=.20)


def ball_cap(b, colour, back=False):
    """A six-panel cap with a curved peak, or worn back to front. Returns the height above its edge."""
    h = b.base[b.used]; h = h[(h[:, 1] > 7.35) & (h[:, 1] < 7.9)]
    a, z0, z1 = np.abs(h[:, 0]).max() + .17, h[:, 2].min() - .20, h[:, 2].max() + .13
    top = b.base[b.used][:, 1].max() + .17
    cz, c = (z0 + z1) / 2, (z1 - z0) / 2
    line = lambda z: 7.12 + .34 * ease(z, -.7, .8)          # low behind, over the brow in front
    n, m = 60, 12
    q = np.linspace(0, 2 * np.pi, n, endpoint=False)
    foot = line(np.cos(q)); rows = []
    for k in np.linspace(0, 1, m):
        s = np.sin(k * np.pi / 2); cc = np.cos(k * np.pi / 2 * .985) ** .70
        rows.append(np.stack([a * cc * np.sin(q), foot + (top - foot) * s ** 1.06, cz - .06 * k + c * cc * np.cos(q)], 1))
    v = np.vstack(rows)
    f = np.array([p for i in range(m - 1) for j in range(n) for p in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))])
    head = b.bone(Head=1); col = np.array(colour)

    def twill(P, N):
        an = np.arctan2(P[..., 0] / a, (P[..., 2] - cz) / c); y = P[..., 1] - line(np.cos(an))
        rad = np.hypot(P[..., 0], P[..., 2] - cz)
        seam = np.abs((an / (np.pi / 3) + 0) % 1 - .5 + .5 * 0) ; seam = np.minimum(an % (np.pi / 3), np.pi / 3 - an % (np.pi / 3)) * rad
        h_ = -.016 * bump(seam, .014) + .007 * bump(seam - .045, .01) - .012 * bump(y - .13, .012) + .006 * waves(P, (.7, .7, .7), 191)
        eye = np.hypot((np.minimum(an % (np.pi / 3), np.pi / 3 - an % (np.pi / 3)) - np.pi / 6) * rad, P[..., 1] - top + .42) < .035
        gap = np.abs(an) if back else np.pi - np.abs(an); gap = ((gap * rad / .62) ** 2 + ((y - .24) / .46) ** 2 < 1) & (y > .24)             # the half moon above the strap
        return np.where(gap[..., None], [.05, .045, .045], np.where(eye[..., None], col * .5, col * np.ones(P.shape))), h_ - .03 * gap
    b.pieces.append(Piece("Cap", v, f, np.tile(head, (len(v), 1)), twill, size=1024, thick=.03, turn=.04, rough=.85))
    g = np.linspace(-1.12, 1.12, 31); e = np.cos(g / 1.12 * np.pi / 2) ** .7; ft = line(np.cos(g) * (-1 if back else 1)); w = -1 if back else 1
    P_ = [np.stack([(a + .01 + .02 * e * k) * np.sin(g), ft + .05 - (.20 * k + .10 * k * k) * e - .34 * k ** .8 * np.sin(g) ** 2 * e ** .5, cz + w * ((c + .01) * np.cos(g) + .90 * e * k)], 1) for k in (0, .25, .5, .75, 1)]
    v = np.vstack(P_); f = np.array([p for i in range(4) for j in range(30) for p in ((i * 31 + j, (i + 1) * 31 + j, (i + 1) * 31 + j + 1), (i * 31 + j, (i + 1) * 31 + j + 1, i * 31 + j + 1))])
    b.pieces.append(Piece("Peak", v, f, np.tile(head, (len(v), 1)), lambda P, N: (col * .92 * np.ones(P.shape), .005 * np.sin(np.hypot(P[..., 0], P[..., 2] - cz) * 60)), size=256, thick=.035, turn=.03, rough=.85))
    v, f = block([0, top + .01, cz - .06], (.07, .04, .07), 2, 12, 6); b.solid("CapButton", v, f, head, col, .8)
    return lambda p: p[..., 1] - line((p[..., 2] - cz) / c)


@outfit
def singlet(b):
    """White singlet, dark shorts, sandals, brown cap over long straight hair."""
    white = np.array([.90, .885, .855])
    hem = b.crotch + .28
    r = b.room([-5, hem - .5, -2.5], [5, b.base[b.used][:, 1].max() + .6, 2.9], .08)
    S = shirt_field(b, r, .10, [(0, .05), (.5, .05), (1, .05)], bare=True, waist=[(hem - 1, .16), (b.hip, .14), (b.waist, .13), (b.shoulder - .9, .07)], folds=.045, loose=.6, neck=.03, shoulder=.065)
    trousers(b, [.235, .215, .205], [(0, .08), (.4, .11), (.8, .13), (1, .13)], b.knee - b.ground + .30, b.waist - .25, folds=.05, under=(r, S, hem + .05))
    sides = lambda p: np.interp(p[..., 1], [b.shoulder - 1.55, b.shoulder - 1.15, b.shoulder - .5, b.shoulder + .3], [2.5, 1.62, 1.30, 1.16]) - np.abs(p[..., 0])

    def scoop(p):
        deep = b.neck + .1 - b.shoulder + .18 + .70 * ease(p[..., 2], -.2, .5)
        return ((np.abs(p[..., 0] / .90) ** 2.6 + np.abs(np.minimum(p[..., 1] - b.neck - .1, 0) / deep) ** 2.6) ** (1 / 2.6) - 1) * .85
    low = lambda p: p[..., 1] - hem

    def rib(P, N):
        u = np.arctan2(P[..., 0], P[..., 2] - .1) * 1.5
        edge = np.minimum(sides(P), scoop(P))
        h = cloth_height(P, N, b, 201) + .004 * np.sin(u * 95) - .012 * bump(edge - .09, .012) - .008 * bump(low(P) - .10, .012)
        return white * np.ones(P.shape), h
    b.add("Singlet", r, S, 10000, rib, [sides, scoop, low, lambda p: b.neck + .35 - p[..., 1]], weigh=skirted(b, .3), size=1024, calm=8, hide=.10)
    over = ball_cap(b, (.30, .225, .185))
    locks(b, r, np.minimum(S, r.d - .02), (.10, .085, .08), back=True, end=b.shoulder - 2.7, below=lambda p: .10 - over(p))
    sandals(b)


@outfit
def blazer(b):
    """Office woman: brown suit over a white blouse, wrapped scarf, round glasses, tote bag, heels off."""
    brown = np.array([.42, .315, .265])
    hem = b.crotch + .15
    r = b.room([-6, hem - .5, -2.6], [6, b.base[b.used][:, 1].max() + .6, 2.9], .085)
    U = shirt_field(b, r, .075, [(0, .05), (1, .05)], [(hem - 1, .08), (b.waist, .06), (b.shoulder - .6, .045)], folds=.01, loose=.2, neck=.03, shoulder=.03)
    J = shirt_field(b, r, .13, [(0, .10), (.5, .11), (1, .13), (1.6, .15), (2, .15), (2.3, .16)],
                    [(hem - 1, .34), (hem, .30), (b.hip, .24), (b.waist, .17), (b.shoulder - .6, .13)], folds=.03, slouch=.04, loose=.35, neck=.07, shoulder=.12, square=2.2)
    trousers(b, brown * .97, [(0, .06), (.5, .09), (1, .12), (1.4, .15), (1.8, .24), (2, .26)], .42, b.waist, crease=.014, under=(r, J, hem + .05))
    b.add("Blouse", r, U, 1800, lambda P, N: (.92 * np.ones(P.shape), .4 * cloth_height(P, N, b, 211) + .008 * (np.abs(P[..., 0]) < .12) - .010 * bump(np.abs(P[..., 0]) - .12, .012)),
          [lambda p: b.neck + .2 - p[..., 1], lambda p: p[..., 1] - b.waist + .3, lambda p: 1.15 - np.abs(p[..., 0]), lambda p: p[..., 2] - .15], size=512, hide=.05, calm=4)
    one = b.waist + .25                                     # the single button
    open_ = lambda y: np.interp(y, [one, b.shoulder - .4, b.neck + .1], [0, .52, .62])
    front_ = lambda p: 6 * np.maximum(.05 - p[..., 2], 0)   # the opening is cut in front only
    vee = lambda p: np.abs(p[..., 0]) - open_(p[..., 1]) + np.maximum(one - p[..., 1], 0) + front_(p)
    cut = lambda p: np.abs(p[..., 0]) - .55 * ease(one - .12 - p[..., 1], 0, 1.7) ** 1.5 + np.maximum(p[..., 1] - one + .12, 0) + front_(p)
    low = lambda p: p[..., 1] - hem - .10 * ease(np.abs(p[..., 0]), 1.0, 1.7)

    def wool(P, N):
        x, y = P[..., 0], P[..., 1]; front = N[..., 2] > .1
        h = .6 * cloth_height(P, N, b, 221) - .010 * armhole(b, P, 1.52) - .010 * bump(low(P) - .12, .013)
        dart = np.abs(np.abs(x) - .80 - .10 * bump(y - b.waist, 1.0)); h -= .010 * bump(dart, .012) * (y < b.shoulder - 1.4)
        h -= .012 * bump(x, .012) * ~front
        e = np.maximum(np.abs(np.abs(x) - 1.02) - .42, np.abs(y - b.hip - .42 + .06 * (np.abs(x) - 1.0)) - .10)
        h += front * (.018 * (e < 0) - .018 * bump(e, .014))
        a = brown * np.ones(P.shape)
        m, k, _ = button(P, (.03, one - .06), .065); a[m] = brown * .45; h = np.where(m, h + k, h)
        for s in ("Left", "Right"):
            t, _q = b.arm(P, s)
            for i in range(3):
                at = b.at[s + "ForeArm"] + (b.at[s + "Hand"] - b.at[s + "ForeArm"]) * (.78 + .07 * i)
                m = (np.hypot(P[..., 0] - at[0], P[..., 1] - at[1]) < .042) & (N[..., 2] < -.3) & (np.sign(x) == np.sign(at[0])); a[m] = brown * .45
        return a, h
    coat = b.add("Blazer", r, J, 17000, wool, [lambda p: b.neck + .20 - p[..., 1], low, vee, cut, sleeve_end(b, 2.04)], weigh=skirted(b, .3), size=2048, calm=8)
    wide = lambda y: np.interp(y, [one, one + .9, b.shoulder - .42, b.shoulder - .36, b.shoulder - .30, b.neck + .2], [.02, .40, .60, .36, .46, .30])
    lapel = lambda p: np.minimum.reduce([vee(p) + .02, open_(p[..., 1]) + wide(p[..., 1]) - np.abs(p[..., 0]), p[..., 1] - one, p[..., 2] - .05])
    b.add("Lapel", r, J - .055, 18000, lambda P, N: (brown * .96 * np.ones(P.shape), -.008 * bump(lapel(P) - .05, .01)), [lapel, lambda p: b.neck + .15 - p[..., 1]], size=512, hide=None, thick=.03, turn=.05, smooth=1)
    front = lambda p: p[..., 1] - (b.neck - .45 + .5 * np.abs(p[..., 0]))
    tails = lambda p: np.minimum(p[..., 1] - b.shoulder + 1.75 - .5 * p[..., 0], .34 + .16 * (b.neck - p[..., 1]) - np.abs(p[..., 0]))
    back = lambda p: np.maximum(p[..., 1] - (b.neck - .10), tails(p))
    
    def drape(p):
        k = ease(p[..., 2], b.at["Neck"][2] - .3, b.at["Neck"][2] + .4)
        return front(p) * k + back(p) * (1 - k)
    _, F = hijab(b, r, J, (.70, .62, .575), drape, over=.06, tris=12000)
    v, f = block([0, b.neck + .02, 0], (.24, .20, .14), 2.6)
    z = np.linspace(-2.4, 0, 120); at = z[(r.at(F, np.stack([0 * z, 0 * z + b.neck + .02, z], 1)) < 0).argmax()]
    b.solid("KnotTie", v + [0, 0, at - .02], f, b.bone(Neck=.6, Spine2=.4), (.68, .60, .555), .88)
    glasses(b, None, None, (.05, .045, .05), wide=.275, tall=.245, drop=.04, thick=.016, square=2.05)
    handbag(b, [coat], r, np.minimum(J, F), (.50, .40, .325), drop=2.9, size=(1.20, 1.35, .24), strap=.08, flare=.45)
    flats(b, (.24, .155, .12))


@outfit
def hijab_pink(b):
    """Striped pink scarf with sunglasses on top, white blouse with gathered cuffs, khaki cargo trousers, brown bag."""
    white, khaki = np.array([.93, .925, .91]), np.array([.60, .515, .41])
    hem = b.crotch + .15
    r = b.room([-6, hem - .5, -2.4], [6, b.base[b.used][:, 1].max() + .6, 2.9], .085)
    S = shirt_field(b, r, .13, [(0, .10), (.5, .14), (1, .22), (1.5, .36), (1.72, .36), (1.84, .10), (2.2, .10)],
                    [(hem - 1, .34), (b.hip, .28), (b.waist, .27), (b.shoulder - .6, .14)], folds=.06, slouch=.07, loose=.85, square=2.2)

    def cargo(P, N, c, h):
        cy = b.crotch - 1.15; side = np.abs(N[..., 0]) > .35
        e = np.maximum(np.abs(P[..., 2] - .05) - .52, np.abs(P[..., 1] - cy) - .62)
        fl = np.maximum(np.abs(P[..., 2] - .05) - .55, np.abs(P[..., 1] - cy - .56) - .17)
        return c * (1 - .10 * side * (np.abs(e) < .02))[..., None], h + side * (.024 * (e < 0) + .022 * (fl < 0) - .018 * bump(e, .016) - .018 * bump(fl, .014) - .012 * bump(P[..., 2] - .05, .02) * (e < 0) * (fl > 0))
    trousers(b, khaki, [(0, .08), (.5, .15), (1, .20), (1.4, .22), (1.8, .28), (2, .26)], .34, b.waist - .3, paint=cargo, folds=.04, break_=.05, under=(r, S, hem))

    def linen(P, N, low):
        x, y = P[..., 0], P[..., 1]
        h = 1.2 * cloth_height(P, N, b, 231) - .012 * arm_line(b, P, 1.83, .03) - .009 * bump(low(P) - .10, .013) - .010 * armhole(b, P, 1.52) - .010 * bump(np.abs(x) - .13, .012) * (N[..., 2] > .1)
        a = white * np.ones(P.shape)
        for i in range(8):
            m, k, _ = button(P, (0, b.shoulder - .8 - i * .5), .045); a[m] = [.80, .78, .74]; h = np.where(m, h + k, h)
        return a, h
    top = blouse(b, r, S, hem, linen, curve_=.25)
    ch = b.chin[1]
    rose, cream, olive, plum = np.array([.80, .60, .635]), np.array([.90, .85, .77]), np.array([.67, .635, .49]), np.array([.62, .42, .47])

    def stripes(P, N):
        an = np.arctan2(P[..., 0], P[..., 2])
        k = .55 * P[..., 1] + .75 * P[..., 2] * (P[..., 1] > ch - .3) + .30 * np.abs(P[..., 0]) + .12 * waves(P, (.5, .5, .5), 241)
        low_ = ease(ch - .05 - P[..., 1] + .25 * np.sin(an), -.15, .35)         # olive where it wraps the neck
        tail = ease(b.neck - .55 - P[..., 1], 0, .5)
        base = rose * (1 - low_ * (1 - tail))[..., None] + olive * (low_ * (1 - tail))[..., None]
        s = np.sin((k * (1 - low_) + low_ * (P[..., 1] + .35 * P[..., 0])) * 26)
        base = base + (cream - base) * (ease(s, .45, .7) * .85)[..., None]
        base = base + (plum - base) * (ease(-s, .82, .95) * .6 * (1 - low_ * (1 - tail)))[..., None]
        return base
    front = lambda p: p[..., 1] - (b.shoulder - 2.35 + 2.1 * np.abs(p[..., 0] - .10))
    ring = lambda p: p[..., 1] - (b.shoulder - .15)
    back = lambda p: p[..., 1] - (b.shoulder - 1.45 + 1.0 * np.abs(p[..., 0]))
    drape = lambda p: np.minimum(np.where(p[..., 2] > b.at["Neck"][2] + .05, np.maximum(front(p), ring(p)), back(p)), 1.85 - np.abs(p[..., 0]))
    hijab(b, r, S, rose, drape, paint=stripes, tris=12000)
    glasses(b, (.10, .07, .06), None, (.16, .11, .09), wide=.30, tall=.23, up=(1.02, .20, -.45), thick=.022)
    handbag(b, [top], r, S, (.50, .245, .13), side="Right", drop=2.9, size=(1.05, .66, .30), strap=.08, flare=.45)
    canvas_plain = (.33, .295, .27)
    shoes(b, canvas_plain, (.42, .39, .36), top=.70, low=.44, mouth=.44, thick=.14)


# --- ghosts -------------------------------------------------------------------------------
def ragged(u, turns, seed, low=.35):
    """Torn edge: straight cuts between random points, `turns` of them round the hem. u runs once from 0 to 1."""
    r = np.random.default_rng(seed); n = turns * 2
    at = (np.arange(n) + r.uniform(-.32, .32, n)) / n; h = np.where(np.arange(n) % 2, r.uniform(low, 1, n), r.uniform(-1, -low, n))
    return np.interp(u % 1, np.concatenate([[at[-1] - 1], at, [at[0] + 1]]), np.concatenate([[h[-1]], h, [h[0]]]))


@outfit
def kuntilanak(b):
    """A worn-out white dress with a torn hem and sleeves, bare feet, long black hair."""
    cloth_ = np.array([.80, .765, .69]); rust = np.array([.36, .12, .09])
    hem = b.ground + 2.7; seam = b.waist + .55
    r = b.room([-6, hem - 1.2, -2.7], [6, b.base[b.used][:, 1].max() + .6, 3.0], .085)
    S = shirt_field(b, r, .09, [(0, .10), (.5, .13), (1, .20), (1.4, .32), (1.7, .46), (2, .55)],
                    [(hem - 1, 1.05), (b.knee, .80), (b.hip, .42), (seam - .15, .12), (seam, .07), (b.shoulder - .6, .08)], neck=.05, folds=.085, square=2.15, loose=lambda y: ease(-y, -seam - .2, -b.hip))

    def cuffs(p):
        out = np.full(len(p), 9.0)
        for s in ("Left", "Right"):
            t, q = b.arm(p, s); ax = unit(b.at[s + "Hand"] - b.at[s + "ForeArm"]); e1 = unit(np.cross(ax, Z)); e2 = np.cross(ax, e1); d = p - b.at[s + "Hand"]
            u = np.arctan2(d @ e2, d @ e1) / (2 * np.pi)
            L = np.linalg.norm(b.at[s + "Hand"] - b.at[s + "ForeArm"])
            out = np.where((q < 1.6) & (t > 1.1), np.minimum(out, (1.66 + .13 * ragged(u, 8, 3 + (s == "Left")) - t) * L), out)
        return out
    round_ = lambda p: np.arctan2(p[..., 0], p[..., 2]) / (2 * np.pi)
    torn = lambda p: p[..., 1] - hem - .55 * ragged(round_(p), 13, 5) - .5 * bump(round_(p) - .07, .025) - .8 * bump(round_(p) + .42, .02)
    scoop = lambda p: np.where(p[..., 2] > 0, b.shoulder - .38 + .75 * ease(np.abs(p[..., 0]), .25, 1.0), b.neck - .05 + .3 * ease(np.abs(p[..., 0]), .5, 1.1)) - p[..., 1]
    slit = lambda p: np.where((p[..., 2] > .1) & (p[..., 1] > b.shoulder - 1.1), np.abs(p[..., 0]) - .10 * ease(p[..., 1], b.shoulder - 1.0, b.shoulder - .5) + .012, 9)
    hole = lambda p: np.where(p[..., 2] > .2, (np.abs(p[..., 0] + .62) / .14 + np.abs(p[..., 1] - hem - 1.55) / .26 - 1) * .14, 9)
    spots = [(.05, seam - .75, .42), (-1.0, b.hip - 1.0, .55), (1.05, b.hip - .75, .50), (.45, b.knee + .45, .62), (-1.25, b.knee + .1, .45), (0, b.shoulder - .75, .40), (-.45, b.shoulder - .5, .30), (.5, b.shoulder - .55, .28)]

    def worn(P, N, low):
        x, y, z = np.moveaxis(P, -1, 0)
        w1, w2, w3 = waves(P, (1.0, 1.0, 1.0), 61), waves(P, (.35, .35, .35), 62), waves(P, (.12, .12, .12), 63)
        a = cloth_ * (1 + .05 * w1 + .03 * w2)[..., None]
        k = np.zeros(x.shape)
        for i, (sx, sy, rad) in enumerate(spots):
            front = z > 0 if i != 4 else np.ones(x.shape, bool)
            d = np.hypot(x - sx + .10 * w1, (y - sy) * np.where(y < sy, .55, 1))                    # soaked in and run down
            k = np.maximum(k, ease(rad * (.72 + .42 * w1 + .34 * w2 + .12 * w3) - d, -.12, .30) * front * (.60 + .25 * w2))
        dirt = ease(hem + 1.3 - y, 0, 1.6) * (np.abs(x) < 3) * (y < b.hip) * (.45 + .35 * w1 + .25 * w2)
        for s in ("Left", "Right"):
            t, q = b.arm(P, s); k = np.maximum(k, ease(t, 1.22, 1.62) * (q < 1.6) * (np.sign(x) == (1 if s == "Left" else -1)) * (.55 + .35 * w1 + .3 * w2))
        k = np.clip(np.maximum(k, dirt), 0, .85)[..., None]
        a = a * (1 - k) + rust * (1 + .2 * w2[..., None]) * k
        h = 1.3 * cloth_height(P, N, b, 71)
        below = (y < seam) * (y > hem) * (np.abs(x) < 2.6); u = np.arctan2(x, z)
        h = h + below * .030 * np.sin(u * 34 + 2 * w1) * ease(-y, -seam, -seam + .1) * (1 - ease(-y, -seam + .2, -seam + 1.6)) - .03 * bump(y - seam, .02) * (np.abs(x) < 1.9)
        strip = (z > 0) & (y < b.shoulder - .7) & (y > seam)
        h = h - .016 * strip * bump(np.abs(x) - .11, .012)
        for i in range(5):
            m, up, _ = button(P, (0, b.shoulder - .95 - .42 * i), .05)
            a[m & strip] = (.42, .36, .28); h = np.where(m & strip, h + up, h)
        return a, h
    b.add("Robe", r, S, 15000, lambda P, N: worn(P, N, None), [scoop, slit, torn, cuffs, hole], weigh=skirted(b, .75), size=2048, calm=8, hide=.55)
    locks(b, r, S, (.050, .050, .058), tris=11000, face_=(.70, 1.26))
    barefoot(b)
