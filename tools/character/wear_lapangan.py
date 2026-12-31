"""A rain shaman, a kuntilanak with a torn mouth, a worker in full protective gear, and Freekitiew (with the owner's permission)."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from tailor import ease, join, smin, tube, unit, waves
from wear import (X, Y, Z, arm_line, armhole, barefoot, belt, block, blouse, bump, button, canvas_shoes, cloth_height, flap_pocket, head_room, kemeja, locks, on_head, outfit, ragged, shirt_field, skirted, sleeve_end, trousers)
from wear_dinas import carried, mix
from wear_hitam import bot
from wear_keluarga import last, worn_denim
from wear_more import tall_room
from wear_perempuan import combed, drape, earrings, fringe, head_of, ladies_jeans, long_hair, tail, tie
from wear_seram import BLOOD, claws, haunted, head_size, round_, torn_sleeves
from wear_tokoh import plain_tee
from wear_warga import on_belt, radio

no_arms = lambda b, lim=.25: (lambda p, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) + w[:, b.J["Head"]] < lim)


# --- shared parts -------------------------------------------------------------------------------------------------------------------------
def rings(rows):
    """Skin over closed rings of equal length, facing away from their axis."""
    n = len(rows[0]); v = np.vstack(rows); f = np.array([q for i in range(len(rows) - 1) for j in range(n) for q in ((i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))]); return v, f


def eye_height(b): return b.base[[3, 1069]].mean(0)[1]


def hard_hat(b, colour, lift=.50, wide=.20, rough=.28):
    """A builder's helmet: ribbed crown, a short brim all round with a peak in front, and the band inside. Returns its middle, half width, half depth, rim height."""
    ch, top, zc, _ = head_size(b); ey = eye_height(b); v = b.base[b.used]; v = v[(v[:, 1] > ey + .35) & (np.abs(v[:, 0]) < 1.2)]; a = np.abs(v[:, 0]).max() + wide; z0, z1 = v[:, 2].min(), v[:, 2].max(); m, c = (z0 + z1) / 2, (z1 - z0) / 2 + wide + .03
    y0 = ey + lift; H = top + .26 - y0; q = np.linspace(0, 2 * np.pi, 112, endpoint=False); S, C = np.sin(q), np.cos(q); peak = np.clip(C, 0, 1) ** 2.2; tilt = np.radians(-5)
    def ring(rad, y, out=0., rib=False):
        x, z = S * (a * rad + out), C * (c * rad + out); y = y + 0 * q
        if rib:                                              # a broad ridge from front to back and one on each side
            h = .075 * ease(.24 - np.abs(x), 0, .07) + .055 * ease(.075 - np.abs(np.abs(x) - .50), 0, .05); k = ease(np.sin(rib), .18, .42) * ease(1.25 - np.abs(z / c), 0, .35); up = np.sin(rib); x, z, y = x * (1 + h * k * (1 - up) / a), z * (1 + h * k * (1 - up) / c), y + h * k * (.35 + .65 * up)
        d = z; return np.stack([x, y0 + y * np.cos(tilt) + d * -np.sin(tilt), m + d * np.cos(tilt)], 1)
    P = np.linspace(np.pi / 2 - .02, 0, 26); crown = [ring(np.cos(p) ** .78, H * np.sin(p) ** .95, rib=max(p, 1e-3)) for p in P]
    brim = [ring(1, -.09, .015), ring(1, -.13, .05 + .05 * peak), ring(1, -.15 - .05 * peak, .11 + .36 * peak), ring(1, -.18 - .06 * peak, .12 + .38 * peak), ring(1, -.205 - .06 * peak, .10 + .36 * peak), ring(1, -.18, .0), ring(1, -.12, -.05)]
    head = b.bone(Head=1); shell, f = rings(crown + brim); b.solid("Helm", shell, f if _outward(shell, f, [0, y0, m]) else f[:, ::-1], head, colour, rough)
    inner = [ring(1, -.12, -.05)] + [ring(np.cos(p) ** .78, H * np.sin(p) * .93 - .03, -.07) for p in np.linspace(.05, 1.45, 10)]; v_, g = rings(inner); b.solid("Dalam helm", v_, g[:, ::-1] if _outward(v_, g, [0, y0, m]) else g, head, np.array(colour) * .45, .8)
    band = [ring(1, -.22, -.12), ring(1, -.22, -.09), ring(1, .06, -.09), ring(1, .06, -.12)]; v_, g = rings(band); b.solid("Ikat helm", v_, g if _outward(v_, g, [0, y0, m]) else g[:, ::-1], head, (.10, .10, .11), .8)
    return m, a, c, y0


def _outward(v, f, c): t = v[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); return ((t.mean(1) - np.array(c)) * n).sum() > 0


def strap(b, pts, outs, over, width, colour, name, n=70, lift=.05, reach=1.2, flat=.16, closed=False, rough=.75):
    """A flat webbing laid on the clothes. pts: points near the surface, outs: which way is out there."""
    t = np.linspace(0, 1, n); k = np.linspace(0, 1, len(pts)); p = CubicSpline(k, np.array(pts, float))(t); o = unit(np.stack([np.interp(t, k, np.array(outs, float)[:, i]) for i in range(3)], 1)); q, nn, w = b.drop(p, o, over, reach); ok = ~np.isnan(q[:, 0]); q = np.stack([np.interp(t, t[ok], q[ok, i]) for i in range(3)], 1); w = np.stack([np.interp(t, t[ok], w[ok, i]) for i in range(w.shape[1])], 1); nn = unit(np.where(ok[:, None], nn, o)); nn = unit(gaussian_filter(nn, (2, 0), mode="nearest")); q = gaussian_filter(q, (1.4, 0), mode="nearest") + nn * lift
    v, f = tube(q, width, 6, flat, nn); b.solid(name, v, f, np.repeat(gaussian_filter(w, (2, 0), mode="nearest"), 6, 0), colour, rough); return q, nn, w


def hood_down(b, J, r, F, colour, paint=None, name="Hood", fat=1., seed=643, off=None):
    """A hood that lies round the neck and on the back."""
    c = np.array(colour); sh = b.shoulder; x = r.x; nz = b.at["Neck"][2] + .05; v = J.outer[0]; back = v[(np.abs(v[:, 0]) < .6) & (np.abs(v[:, 1] - sh + .3) < .5)][:, 2].min(); e_ = 2.75 if off is None else 2.25; a = np.linspace(-e_, e_, 60); k = (1 + np.cos(a)) / 2; ring = np.stack([(.98 - .20 * (1 - k)) * np.sin(a) * (1 - .12 * k), b.neck - .10 + .42 * k ** .8 - .35 * (1 - k) ** 2, nz - .86 * np.cos(a) - .02], 1)
    d, i = cKDTree(ring).query(x.reshape(-1, 3), distance_upper_bound=1.4); tubes = np.where(np.isfinite(d), d - fat * np.interp(np.minimum(i, 59), np.arange(60), .17 + .17 * k), 9).reshape(F.shape); sag = (np.sqrt((x[..., 0] / (1.18 - .30 * ease(sh - x[..., 1], 0, 1.2))) ** 2 + ((x[..., 1] - sh + .25) / 1.18) ** 2 + ((x[..., 2] - back + .02) / (.30 * fat)) ** 2) - 1) * .30; H = smin(tubes, sag, .45) - .045 * waves(x, (.7, .5, .7), seed); H = H if off is None else np.maximum(H, .13 - gaussian_filter(off, .8))

    def fleece(P, N): h = .016 * waves(P, (.8, .5, .8), seed + 1) - .016 * bump(P[..., 0], .016) * (P[..., 2] < nz); q = paint(P, N) if paint else c * np.ones(P.shape); return q * (1.02 + .05 * waves(P, (.6,) * 3, seed + 2))[..., None], h
    return b.add(name, r, H, 5000, fleece, [lambda p: 9 + 0 * p[..., 0]], size=1024, hide=None, calm=8, thick=0, allow=no_arms(b))


def ears(b, colour, pad, rough=.35, size=1., name="Penutup telinga", y=-.16, out=.0, big=1.):
    """A closed cup over each ear: (centre, direction) per side."""
    ch, top, zc, _ = head_size(b); ey = eye_height(b); v = b.base[b.used]; e = v[(np.abs(v[:, 1] - ey + .15) < .3) & (np.abs(v[:, 2] - zc) < .4)]; wide = np.abs(e[:, 0]).max() + out; head = b.bone(Head=1); at = {}
    for s in (1, -1):
        o = np.array([s * (wide - .02), ey + y, zc + .02]); ax = unit(np.array([s, -.06, .05])); T = lambda q, seg=30: _oval(o, ax, q, size, seg)
        b.solid("Busa telinga" + "LR"[s < 0], *T([(-.02, .24), (.0, .33), (.08, .375), (.16, .37), (.20, .30)]), head, pad, .9); b.solid(name + "LR"[s < 0], *T([(.15, .30), (.16, .365), (.24, .372), (.34, .33), (.40, .22), (.415, .02)]), head, colour, rough); at[s] = (o, ax)
    return at


def _oval(o, ax, q, size, seg):
    v, f = tube(np.array([o + ax * d for d, _ in q]), np.array([w for _, w in q]) * size, seg, .84, np.tile(Z, (len(q), 1))); return v, f


def lathe(rows, at, n=40):
    """Rings round an upright axis: (height, radius)."""
    q = np.linspace(0, 2 * np.pi, n, endpoint=False); v, f = rings([np.stack([w * np.sin(q), 0 * q + y, w * np.cos(q)], 1) + at for y, w in rows]); return v, f


def ikat(u, v, base=(.330, .050, .135), pink=(.640, .215, .345), pale=(.760, .520, .560), dark=(.105, .030, .055), P=1.55):
    """Our own ikat: rows of blurred diamonds between narrow stripes."""
    u = np.asarray(u) + .030 * np.sin(np.asarray(v) * 95) + .022 * np.sin(np.asarray(v) * 41 + 2); w = (v / P) % 1; e = np.abs(w - .5); tri = np.abs((u / .62) % 1 - .5) * 2; d = tri + e / .30; a = np.array(base) * np.ones(w.shape + (3,)); inn = e < .31
    a = mix(a, pink, inn * np.maximum(1 - ease(np.abs(d - 1.02), .14, .26), 1 - ease(d, .20, .36))); a = mix(a, dark, .8 * inn * (1 - ease(np.abs(d - .66), .05, .13))); a = mix(a, pale, .7 * inn * (1 - ease(np.abs(d - 1.02), .02, .07))); s = (e - .31) / .19
    for at, wd, c in ((.12, .10, dark), (.32, .07, pale), (.52, .10, pink), (.72, .06, dark), (.90, .08, pink)): a = mix(a, c, (~inn) * (1 - ease(np.abs(s - at), wd * .6, wd)) * .85)
    return a


# --- the rain shaman ------------------------------------------------------------------------------------------------------------------------
@outfit
def pawang(b):
    """Rain shaman: a white hard hat, a charcoal hooded jacket with ikat sleeves, wet dark trousers, worn canvas shoes, a brass bowl and incense."""
    hem = b.hip - .20; r = tall_room(b, hem - .7, 6.0, .08, 3.0); grey, rib = np.array([.185, .185, .198]), np.array([.120, .118, .128]); hair = (.040, .035, .037); sh = b.shoulder
    S = shirt_field(b, r, .15, [(0, .13), (.5, .17), (1, .22), (1.6, .24), (1.86, .13), (2.2, .10)], [(hem - 1, .08), (hem, .06), (hem + .40, .20), (b.waist, .21), (sh - .6, .14)], folds=.055, loose=.45, square=2.25); S = drape(b, r, S)

    def wet(P, N, c, h): k = np.clip(.5 * waves(P, (.5, .16, .5), 31) + .4 * waves(P, (1.6, .3, 1.6), 32), 0, 1); return mix(c * (1 + .10 * waves(P, (.6,) * 3, 33))[..., None], (.105, .080, .062), .55 * k), h + .010 * waves(P, (1.2, .3, 1.2), 34)
    ladies_jeans(b, (.095, .088, .085), b.waist - .1, (r, S, hem), fade=.03); py0, py1 = hem + .42, hem + 1.42

    def cloth(P, N, low):
        x, y = P[..., 0], P[..., 1]; ax = np.abs(x); front = N[..., 2] > -.1; h = cloth_height(P, N, b, 91); a = grey * (1 + .05 * waves(P, (.5,) * 3, 92) + .03 * waves(P, (3.,) * 3, 93))[..., None]; seam = ax - (.60 + .62 * np.maximum(sh + .55 - y, 0)); t = 0 * x; g = 0 * x
        for s in ("Left", "Right"):
            m = np.sign(x) == (1 if s == "Left" else -1); q, d = b.arm(P, s); o = b.at[s + "Arm"]; e = unit(b.at[s + "Hand"] - o); e1 = unit(np.cross(e, Z)); D = P - o; an = np.arctan2(D @ e1, D @ np.cross(e, e1)); t = np.where(m, q, t); g = np.where(m, an * .50, g)
        raglan = (seam > 0) & (y > sh - 2.2) | (t > .35) & (ax > 1.9 + .45 * np.maximum(sh - 2.2 - y, 0)); a = np.where(raglan[..., None], ikat(g, t * 2.62 + .35), a); h = h - .016 * bump(seam, .015) * (y > sh - 1.4)
        pk = np.maximum(np.maximum(ax - 1.12 + .46 * ease(y, py0 + .45, py1), py0 - y), y - py1); inn = (pk < 0) & front & (P[..., 2] > .2); a = np.where(inn[..., None], ikat(x + .3, y - py0 + .26, P=1.55), a); h = h + .020 * inn - .018 * bump(pk, .014) * front - .010 * bump(pk + .07, .010) * inn
        lo = low(P); band = lo < .36; cuff = (t > 1.80) & (ax > 1.9); rb = np.sin(np.arctan2(x, P[..., 2]) * 80); a = np.where(band[..., None], np.where(((ax < .62) & front)[..., None], ikat(x + .3, lo * 1.4 + .55), rib * (1 + .12 * rb[..., None])), a); a = np.where(cuff[..., None], rib * np.ones(P.shape), a); h = h + .010 * rb * band - .018 * bump(lo - .36, .016) - .018 * arm_line(b, P, 1.80, .03) + .010 * cuff * np.sin(g * 60)
        zp = (ax < .030) & (P[..., 2] > .2) & (N[..., 2] > 0); a = np.where(zp[..., None], .16 + .20 * (np.sin(y * 130) > 0)[..., None] * np.ones(3), a); return mix(a, a * .62, .6 * ease(waves(P, (.8, .3, .8), 94), .35, .9) * (~cuff)), h - .016 * bump(ax - .12, .012) * front * (P[..., 2] > .2)
    top = blouse(b, r, S, hem, cloth, top=lambda p: b.neck + .24 - .44 * ease(p[..., 2], -.4, .9) - p[..., 1], cuff=1.98, name="Shirt", size=2048, tris=12000, curve_=0)
    h = hood_down(b, top, r, S, (.33, .05, .135), lambda P, N: ikat(np.arctan2(P[..., 0], P[..., 2]) * .9, P[..., 1] * 1.1 + .2))
    for s in (1, -1): t = np.linspace(0, 1, 12); strap(b, np.stack([s * (.42 + .05 * t), b.neck - .42 - 1.05 * t, 0 * t + 1.2], 1)[[0, 4, 8, 11]], [Z] * 4, [top, h], .028, (.045, .045, .05), "Tali tudung" + "LR"[s < 0], 24, .03, 3.5, 1.)
    canvas_shoes(b, (.235, .180, .135), (.40, .35, .28))
    ch, tp, zc, v = head_of(b); knot = np.array([-.62, ch + .42, zc - .62]); combed(b, r, S, hair, [knot], part=None, front=2.08); G = np.minimum(S, r.d - .05)
    tail(b, r, G, hair, [knot + [.05, .02, .08], knot + [-.18, -.10, .02], knot + [-.26, -.42, .30], [-.88, sh + .30, zc + .62], [-.80, sh - .45, zc + 1.05], [-.72, sh - 1.15, zc + 1.18]], [(0, .13), (.15, .17), (.5, .24), (.8, .18), (1, .05)], n=9, wave=.12, seed=12); tie(b, knot + [-.10, -.03, .02], (-1, -.4, .1), (.52, .07, .12), .27, .13)
    earrings(b, hoop=.12); hard_hat(b, (.86, .865, .87)); mangkuk(b)
    b.ink = lambda P, skin: skin


def mangkuk(b):
    """A brass singing bowl on the open hand, its mallet inside, incense sticks under the thumb."""
    o = np.array([.0, .10, .10]); brass = (.62, .455, .180); rows = [(0, .02), (0, .20), (.04, .30), (.14, .40), (.28, .445), (.40, .44), (.455, .425), (.48, .44), (.50, .435), (.50, .40), (.47, .385), (.36, .40), (.20, .37), (.08, .27), (.06, .02)]; v, f = lathe(rows, o); f = f if _outward(v[:40 * 7], f[:80 * 5], o + [0, .25, 0]) else f[:, ::-1]
    band = [lathe([(y - .008, .428), (y, .452), (y + .008, .436)], o, 40) for y in (.32, .36)]; g = np.random.default_rng(4); sticks, tips, embers = [], [], []; d = unit(np.array([-.55, .02, 1.]))
    for i in range(9):
        k = o + np.array([.10, -.06, .16]) + g.uniform(-1, 1, 3) * [.05, .03, .05]; e = unit(d + g.uniform(-.09, .09, 3)); l = g.uniform(.95, 1.1); sticks.append(tube(np.array([k - e * .30, k + e * l]), .017, 6)); tips.append(tube(np.array([k - e * .75, k - e * .28]), .010, 5)); embers.append(tube(np.array([k + e * l, k + e * (l + .03)]), .018, 6))
    m = unit(np.array([.55, .62, -.45])); c = o + [-.06, .16, .04]; mal = tube(np.array([c + m * q for q in (-.02, .0, .14, .16, .20, .22, .30, .66, .72, .74)]), np.array([.02, .085, .092, .075, .075, .09, .062, .066, .055, .01]), 14)
    carried(b, "Left", [("Mangkuk", v, f, brass, .28), ("Garis mangkuk", *join(*band), (.36, .25, .09), .4), ("Dupa", *join(*sticks), (.50, .055, .080), .85), ("Batang dupa", *join(*tips), (.66, .52, .34), .85), ("Bara dupa", *join(*embers), (.95, .42, .12), .6), ("Pemukul", *mal, (.33, .180, .100), .5)])


# --- the torn mouth ----------------------------------------------------------------------------------------------------------------------------
@outfit
def kuntilanak_sobek(b):
    """A long cream dress in rags with a stitched front, matted black hair, scratched arms, and a mouth torn open from cheek to cheek."""
    cream, mud = np.array([.76, .715, .62]), np.array([.30, .205, .135]); hem = b.ground + 2.1; seam = b.waist + .55; r = b.room([-6, hem - 1.3, -2.8], [6, b.base[b.used][:, 1].max() + .6, 3.0], .085); sh = b.shoulder
    S = shirt_field(b, r, .09, [(0, .11), (.5, .16), (1, .28), (1.4, .44), (1.7, .52), (2, .55)], [(hem - 1, .92), (b.knee, .62), (b.hip, .27), (seam - .15, .12), (seam, .10), (sh - .6, .09)], neck=.05, folds=.10, square=2.15, loose=lambda y: ease(-y, -seam - .2, -b.hip)); S = drape(b, r, S)
    torn = lambda p: p[..., 1] - hem - .60 * ragged(round_(p), 11, 8) - .16 * ragged(round_(p) + .3, 41, 9) - 2.0 * bump(round_(p) - .085, .016) - 1.4 * bump(round_(p) + .10, .012) - 1.5 * bump(round_(p) + .43, .015); scoop = lambda p: np.where(p[..., 2] > 0, sh + .02 + .80 * ease(np.abs(p[..., 0]), .30, 1.0), b.neck + .10 + .6 * ease(np.abs(p[..., 0]), .5, 1.1)) - p[..., 1]
    slit = lambda p: np.where((p[..., 2] > .1) & (p[..., 1] > sh - .7), np.abs(p[..., 0]) - .11 * ease(p[..., 1], sh - .6, sh - .1) + .012, 9); hole = lambda p: np.where(p[..., 2] > .2, np.minimum((np.abs(p[..., 0] - .95) / .16 + np.abs(p[..., 1] - hem - 1.75) / .34 - 1) * .14, (np.abs(p[..., 0] + .90) / .11 + np.abs(p[..., 1] - hem - 2.4) / .20 - 1) * .1), 9)
    g_ = np.random.default_rng(21); spots = [(x0 + g_.normal(0, .16), y0 + g_.normal(0, .22), rad * g_.uniform(.35, 1.)) for x0, y0, rad in ((.72, b.hip - .7, .26), (-.95, b.knee + .8, .20), (.25, sh - .85, .13), (1.05, b.knee + .2, .16), (-.35, b.hip + .2, .10)) for _ in range(7)]

    def worn(P, N):
        x, y, z = np.moveaxis(P, -1, 0); w1, w2, w3 = waves(P, (.9,) * 3, 61), waves(P, (.35,) * 3, 62), waves(P, (.12,) * 3, 63); a = cream * (1 + .05 * w1 + .03 * w2)[..., None]; edge = np.where((np.abs(x) < 2.6) & (y < b.hip + .3), y - hem, 9.); k = np.clip(ease(3.0 - edge, 0, 2.6) * (.85 + .40 * w1 + .35 * w2 + .12 * w3), 0, .92)
        for s in ("Left", "Right"): t, q = b.arm(P, s); k = np.maximum(k, np.clip(ease(t, .95, 1.55) * (q < 1.8) * (np.sign(x) == (1 if s == "Left" else -1)) * (.65 + .4 * w1 + .35 * w2), 0, .9))
        k = np.maximum(k, .30 * ease(w1 + .5 * w2 + .3 * w3, .1, 1.6)); a = mix(a, mud * (1 + .25 * w2[..., None]), k); red = 0 * x
        for sx, sy, rad in spots: d = np.hypot(x - sx + .08 * w2, (y - sy) * np.where(y < sy, .55, 1)); red = np.maximum(red, ease(rad * (.6 + .55 * w2 + .4 * w3) - d, -.04, .05) * (z > 0))
        a = mix(a, (.30, .055, .040), .82 * red); h = 1.3 * cloth_height(P, N, b, 71); below = (y < seam) * (y > hem) * (np.abs(x) < 2.6); h = h + below * .024 * np.sin(np.arctan2(x, z) * 30 + 2 * w1) * ease(-y, -seam, -seam + .1) * (1 - ease(-y, -seam + .2, -seam + 1.8))
        pl = (z > 0) & (N[..., 2] > 0) & (y < sh - .28) & (y > sh - 1.75) & (np.abs(x) < .34); u, v_ = np.abs(x), y * 1.0; pat = np.maximum(bump(np.hypot((u - .20) , ((v_ / .24) % 1 - .5) * .24) - .075, .018), bump(np.hypot(u - .20, ((v_ / .24) % 1 - .5) * .24), .022)); pat = np.maximum(pat, bump(u - .315, .012)); a = mix(a, (.52, .43, .29), .75 * pat * pl); h = h + .020 * pat * pl - .014 * bump(u, .010) * pl; return a, h
    b.add("Robe", r, S, 15000, worn, [scoop, slit, torn, torn_sleeves(b, 1.50, .15, 5, 8), hole], weigh=skirted(b, .75), size=2048, calm=8, hide=.55, crumbs=True); hair = (.046, .042, .046); long_hair(b, r, np.minimum(S, r.d - .03), hair, end=b.waist + .15, sleek=False, open_=.62); helai(b, r, S, hair); barefoot(b); claws(b, .12, (.13, .10, .08)); sobek(b)


GRIN = lambda x: .09 * (x / .28) ** 2 * (x < .28) + (x >= .28) * (.09 + .64 * (np.maximum(x, .28) - .28))      # the tear climbs over the cheeks


def sobek(b):
    """The torn grin: the wound is painted, the teeth are real."""
    eyes = np.array(b.who["portrait"]["eyes"], float); k = b.face.k; m = b.face.mid; ym = (b.who["portrait"].get("mouth", 699) - eyes[:, 1].mean()) * k; dead = haunted(b, (.90, .88, .86), .92, .45, lips=(.16, .02, .025), hands=(.17, .10, .09), seed=11); end = .49; open_ = lambda x: .100 * np.sqrt(np.clip(1 - (x / end) ** 2, 0, 1)) + .012

    def ink(P, skin):
        a = dead(P, skin); x, y = np.abs(P[..., 0]), P[..., 1] - m[1] + ym; face_ = (P[..., 2] > m[2] - .85) & (P[..., 1] > m[1] - 1.25); w2, w3 = waves(P, (.16,) * 3, 14), waves(P, (.05,) * 3, 15); e = np.abs(y - GRIN(x)) - open_(x) + 9 * (x > end + .03)
        a = mix(a, (.40, .035, .035), face_ * (1 - ease(e + .035 * w2, .02, .13)) * .85); a = mix(a, (.075, .008, .010), face_ * (1 - ease(e + .015 * w3, -.015, .025)))
        for i, (o, l) in enumerate([(-.42, .30), (-.30, .46), (-.17, .30), (-.05, .40), (.08, .52), (.21, .34), (.33, .50), (.44, .28)]): top_ = GRIN(abs(o)) - .06; a = mix(a, (.30, .02, .022), face_ * .9 * bump(P[..., 0] - o - .012 * np.sin(y * 17 + i), .020 + .008 * (i % 2)) * (y < top_) * ease(y, top_ - l, top_ - l + .10))
        u, v = P[..., 0] + .03 + .035 * np.sin(P[..., 1] * 14), P[..., 1] - m[1] - .62; q = np.abs(u) / .085 + np.abs(v / .34) ** 2 + .25 * w2 + .2 * w3; up = P[..., 2] > m[2] - .9; a = mix(a, (.38, .04, .035), up * (1 - ease(q, .8, 1.7)) * .85); a = mix(a, (.10, .012, .012), up * (1 - ease(q, .35, .75))); a = mix(a, (.32, .02, .02), up * .85 * bump(P[..., 0] + .05 + .01 * np.sin(v * 20), .016) * (v < -.1) * ease(v, -.62, -.45))
        g = np.random.default_rng(3)                              # scratches on forearms, hands and shins
        for s in ("Left", "Right"):
            A, B = b.at[s + "ForeArm"], b.at[s + "HandMiddle1"]; d = unit(B - A); L = np.linalg.norm(B - A); e2 = unit(np.cross(d, Z)); near = (np.sign(P[..., 0]) == (1 if s == "Left" else -1)) & (np.abs(P[..., 0]) > 2.0); D = P - A; along, over_, deep = D @ d / L, D @ e2, D @ np.cross(d, e2)
            for _ in range(9): t0, o0, sl, ln, sd = g.uniform(.45, 1.02), g.uniform(-.2, .2), g.uniform(-.5, .5), g.uniform(.10, .26), g.choice([-1, 1]); q = np.abs(over_ - o0 - sl * (along - t0) * L * .6); a = mix(a, (.34, .035, .03), near * (deep * sd > 0) * .9 * bump(q, .018 + .008 * w2) * bump((along - t0) * L, ln))
            K, F = b.at[s + "Leg"], b.at[s + "Foot"]
            for _ in range(6): y0, x0, ln = g.uniform(F[1] - .2, K[1] - .3), g.uniform(-.25, .25), g.uniform(.10, .22); a = mix(a, (.30, .05, .04), (P[..., 2] > 0) * (np.sign(P[..., 0]) == np.sign(K[0])) * .8 * bump(P[..., 0] - np.interp(P[..., 1], [F[1], K[1]], [F[0], K[0]]) - x0 - .3 * (P[..., 1] - y0), .018) * bump(P[..., 1] - y0, ln))
        low = P[..., 1] < b.ground + .9; a = mix(a, (.15, .10, .075), low * np.clip(.45 + .4 * waves(P, (.6,) * 3, 17) + .5 * ease(b.ground + .35 - P[..., 1], 0, .3), 0, .8)); return np.clip(a, 0, 1)
    b.ink = ink; H = b.who["head"]; ch = m[1] - 1.05; Yh = lambda y: ch + (m[1] - ym + y - ch) * H; v = b.base[b.used]; v = v[(v[:, 2] > m[2] - .9) & (v[:, 1] > ch - .1) & (np.abs(v[:, 0]) < .9)]; T = cKDTree(v[:, :2]); g2 = np.random.default_rng(8); up, lo = [], []
    def skin_z(x, y): d, i = T.query([x, y], k=5); z = v[i, 2]; z = np.where(z > z.max() - .25, z, z.max()); w = 1 / (d + .02); return (z * w).sum() / w.sum()
    for i, x in enumerate(np.arange(-.4275, .43, .057)):
        big = 1 - .35 * (abs(x) / .5) ** 2; c = GRIN(abs(x)); o = open_(abs(x)); sl = np.sign(x) * (.64 if abs(x) > .28 else 2 * .09 * abs(x) / .0784); X_ = x * H
        for row, y, half in ((up, c + o * .36 + g2.uniform(-.008, .008), (.0315, .066 * big, .030)), (lo, c - o * .58 + g2.uniform(-.008, .008), (.029, .046 * big, .026))):
            y_ = Yh(y); z = skin_z(X_, y_); dz = (skin_z(X_ + .06, y_) - skin_z(X_ - .06, y_)) / .12; t, f = block((0, 0, 0), half, 4, 12, 8); an = np.arctan(sl) * .55; R = np.array([[np.cos(an), np.sin(an), 0], [-np.sin(an), np.cos(an), 0], [0, 0, 1]]); t = t @ R; ya = np.arctan(dz); t = t @ np.array([[np.cos(ya), 0, np.sin(ya)], [0, 1, 0], [-np.sin(ya), 0, np.cos(ya)]]); row.append((t + [X_, y_, z + .010], f))
    a, f = join(*up, *lo); b.solid("Gigi sobek", a, f, b.bone(Head=1), (.60, .50, .32), .35)


def helai(b, r, S, colour):
    """Loose strands that stand off from matted hair."""
    ch, top, zc, v = head_of(b); g = np.random.default_rng(5); parts, ws = [], []; F = np.minimum(S, r.d - .03); head, chest = b.bone(Head=1), b.bone(Spine2=.75, Neck=.25)
    for i in range(33):
        a = g.uniform(.75, 5.53) if i < 30 else (.20 + .09 * (i % 4)) * (-1) ** (i // 4); d = np.array([np.sin(a), 0, np.cos(a)]); y0 = ch + g.uniform(1.0, 2.2); y1 = g.uniform(b.waist + .3, b.shoulder + .2); t = np.linspace(0, 1, 26); R = .86 + .42 * np.sin(t * 2.6) * g.uniform(.5, 1.1) + .10 * np.sin(t * g.uniform(8, 14) + i); p = np.array([0, 0, zc]) + d * R[:, None] + np.outer(y0 + (y1 - y0) * t, Y) + np.outer(.12 * np.sin(t * 9 + i * 2), np.cross(Y, d))
        for _ in range(8): n = np.stack([r.at(F, p + e * r.h) - r.at(F, p - e * r.h) for e in np.eye(3)], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); p = p + n * np.clip(.10 - r.at(F, p), 0, .2)[:, None]
        p = gaussian_filter(p, (1.2, 0), mode="nearest"); u, f = tube(p, (.030 if i < 30 else .018) * np.interp(t, [0, .1, .7, 1], [.4, 1, .8, .1]), 5, .5); parts.append((u, f)); k = ease(p[:, 1], ch - .75, ch + .35)[:, None]; ws.append(np.repeat(head * k + chest * (1 - k), 5, 0))
    v_, f = join(*parts); b.solid("Helai", v_, f, np.vstack(ws), np.array(colour) * .8, .8)


# --- the worker ------------------------------------------------------------------------------------------------------------------------------------
ORANGE, NAVY, SILVER = np.array([.86, .270, .065]), np.array([.085, .110, .185]), np.array([.72, .74, .76])


@outfit
def apd(b):
    """Full protective gear: helmet with ear muffs, goggles, half mask, hi-vis suit, body harness, tool belt, radio, gloves, boots, a rolled drawing."""
    sh = b.shoulder; hem = b.crotch + .12; r = tall_room(b, hem - .6, 6.2, .085); split_ = b.waist + 1.05
    def tape(a, h, k): return mix(a, SILVER, k), h + .010 * k
    def shirt(P, N, a, h):
        x, y = P[..., 0], P[..., 1]; ax = np.abs(x); t = np.where(x > 0, b.arm(P, "Left")[0], b.arm(P, "Right")[0]); on = (ax > 1.55 + .12 * (y - sh)) & (y > sh - 9) & (t > .12); keep = np.abs(a - .22).sum(-1) < 1e-6; o = ORANGE * (1 + .05 * waves(P, (.6,) * 3, 11))[..., None]; n = NAVY * (1 + .06 * waves(P, (.6,) * 3, 12))[..., None]
        c = np.where((on & (t > 1.22) | ~on & (y < split_))[..., None], n, o); k = ~on & (np.abs(y - split_) < .15) | on & (np.abs(t - 1.16) < .055) | on & (np.abs(t - .46) < .055) | ~on & (np.abs(ax - 1.02) < .12) & (y > split_) & (N[..., 2] < .3); c, h = tape(c, h, k); h = h - .012 * bump(y - hem - .42, .013) * ~on; return np.where(keep[..., None], a, c), h
    top, S = kemeja(b, r, ORANGE, hem, sleeve=1.98, extra=shirt, buttons=(.22, .22, .22), pockets=((.92, -1.05), (-.92, -1.05)), collar_colour=tuple(NAVY), neck_v=.10, loose=.65)

    def legs(P, N, c, h):
        y = P[..., 1]; c = ORANGE * (1 + .05 * waves(P, (.6,) * 3, 13))[..., None]; n = NAVY * (1 + .06 * waves(P, (.6,) * 3, 14))[..., None]; pad = (y > b.knee - .55) & (y < b.knee + .62) & (N[..., 2] > -.25); c = np.where((pad | (y < b.ground + 1.75))[..., None], n, c); e = np.maximum(np.abs(y - b.knee - .035) - .585, -.25 - N[..., 2]); h = h + .014 * pad - .014 * bump(e, .015); c, h = tape(c, h, np.abs(y - b.knee + 1.05) < .16)
        cy = b.crotch - .95; side = np.abs(N[..., 0]) > .35; q = np.maximum(np.abs(P[..., 2] - .05) - .50, np.abs(y - cy) - .56); fl = np.maximum(np.abs(P[..., 2] - .05) - .53, np.abs(y - cy - .50) - .15); return c, h + side * (.024 * (q < 0) + .022 * (fl < 0) - .018 * bump(q, .016) - .018 * bump(fl, .014))
    pants = trousers(b, ORANGE, [(0, .07), (.5, .12), (1, .16), (1.4, .17), (1.8, .18), (2, .17)], .52, b.waist - .15, paint=legs, under=(r, S, hem), folds=.03, break_=.03, size=2048); pants = last(b, "Trousers")
    gear(b, r, S, top, pants); bot(b, (.27, .165, .095), (.055, .050, .048), 1.5); m, a, c, y0 = hard_hat(b, (.90, .600, .045), lift=.52, wide=.24); at = ears(b, (.88, .58, .04), (.055, .055, .06), out=.03)
    head = b.bone(Head=1)
    for s, (o, ax) in at.items():                                       # the arm of the muff, clicked into the helmet
        t = np.linspace(0, 1, 14)[:, None]; hi = np.array([s * (a + .05), y0 + .12, o[2]]); lo = o + ax * .36; mid = (hi + lo) / 2 + [s * .16, 0, 0]; g = (1 - t) ** 2 * hi + 2 * t * (1 - t) * mid + t ** 2 * lo
        for d in (-.15, .15): v, f = tube(g + [0, 0, d] * (1 - .55 * t), .026, 7); b.solid("Lengan telinga", v, f, head, (.09, .09, .10), .4)
        b.solid("Dudukan telinga", *block(hi, (.07, .13, .22), 5, 16, 8), head, (.07, .07, .075), .45)
    goggles(b); respirator(b); id_card(b, top, (.62, sh - 1.22)); b.ink = work_gloves(b); drawing(b)


def work_gloves(b):
    def ink(P, skin):
        for s in ("Left", "Right"):
            t, q = b.arm(P, s); m = np.sign(P[..., 0]) == (1 if s == "Left" else -1); k = ease(t, 1.84, 1.86) * (q < 2.2) * m; h = lambda n: b.at[s + "Hand" + n]; al = unit(h("Middle1") - h("")); out = unit(np.cross(h("Index1") - h("Pinky1"), al)) * (-1 if s == "Left" else 1); D = P - h("Middle1"); back = ease(-(D @ out), -.10, .02); tip = ease(D @ al, .28, .34)
            c = mix(np.broadcast_to([.115, .118, .125], P.shape), (.80, .400, .070), back * (1 - tip)); c = c * (1 + .08 * waves(P, (.5,) * 3, 5) - .3 * bump(((D @ al) % .22) - .11, .02) * back * (D @ al > 0))[..., None]; c = mix(c, (.10, .10, .11), bump(t - 1.90, .02)); skin = mix(skin, c, k)
        return skin
    return ink


def gear(b, r, S, top, pants):
    """The harness and what hangs on it."""
    web, dark, steel, sh, w0 = (.62, .330, .070), (.070, .068, .070), (.62, .63, .65), b.shoulder, b.waist - .02; over = [top]; hips = b.bone(Hips=1); zf, zb = b.slice[2](sh - 1.) + .3, b.slice[1](sh - 1.) - .3
    for s in (1, -1):
        p = [[s * .92, w0, zf], [s * .90, sh - 1.9, zf], [s * .88, sh - 1.0, zf], [s * .86, sh - .2, .75], [s * .84, sh + .60, .05], [s * .72, sh - .05, -.75], [s * .30, sh - .85, zb], [-s * .30, sh - 1.7, zb], [-s * .80, w0, zb]]; o = [Z, Z, Z, [0, .7, .8], Y, [0, .6, -.8], -Z, -Z, -Z]; strap(b, p, o, over, .170, web, "Harnes" + "LR"[s < 0], 90, .05 + .015 * (s < 0)); q, n, w = strap(b, p[:3], o[:3], over, .185, dark, "Tepi harnes" + "LR"[s < 0], 24, .035)
        pos, nn, ww = b.drop(np.array([[s * .88, sh - 1.62, 4.]]), Z[None], over, 4); b.solid("Gesper bahu" + "LR"[s < 0], *_frame(pos[0] + [0, 0, .10], (.19, .10)), ww[0], steel, .3)
    strap(b, [[-1.0, sh - 1.42, zf], [0, sh - 1.42, zf], [1.0, sh - 1.42, zf]], [Z] * 3, over, .135, dark, "Tali dada", 40, .085); pos, _, ww = b.drop(np.array([[0, sh - 1.42, 4.]]), Z[None], over, 4); b.solid("Gesper dada", *block(pos[0] + [0, 0, .12], (.17, .14, .035), 6), ww[0], (.055, .055, .06), .4); b.solid("Kunci dada", *_frame(pos[0] + [0, 0, .16], (.12, .085)), ww[0], steel, .3)
    pos, _, ww = b.drop(np.array([[0, sh - 1.25, -4.]]), -Z[None], over, 4); b.solid("Pelat punggung", *block(pos[0] - [0, 0, .09], (.24, .22, .04), 5), ww[0], dark, .6); q = np.linspace(0, 2 * np.pi, 24, endpoint=False); b.solid("Cincin punggung", *tube(pos[0] + np.stack([.15 * np.cos(q), .10 + .17 * np.sin(q), 0 * q - .17], 1), .030, 8, closed=True), ww[0], steel, .28)
    belt(b, w0, web, (.06, .06, .065), half=.17, plate=(.27, .19), over=("Shirt",)); y = w0
    for s in (1, -1):                                                 # round each thigh, up to the hips outside
        side = "Left" if s > 0 else "Right"; c = b.at[side + "UpLeg"]; q = np.linspace(0, 2 * np.pi, 49)[:-1]; d = np.stack([s * np.cos(q), 0 * q, np.sin(q)], 1); hgt = b.crotch - .80 + .72 * ease(np.cos(q), -.6, 1.); p = np.stack([0 * q + c[0], hgt, 0 * q + .08], 1); pos, nn, w = b.drop(p, d, [pants], 1.6); bad = np.isnan(pos[:, 0]) | (d[:, 0] * s < -.25); pos2, nn2, w2 = b.drop(p, d, [pants], .72); pos[bad], nn[bad], w[bad] = pos2[bad], nn2[bad], w2[bad]; ok = ~np.isnan(pos[:, 0]) & (pos[:, 0] * s > .05); i = np.arange(48)
        pos = np.stack([np.interp(i, i[ok], pos[ok, j], period=48) for j in range(3)], 1); w = np.stack([np.interp(i, i[ok], w[ok, j], period=48) for j in range(w.shape[1])], 1); pos = gaussian_filter(pos, (1.5, 0), mode="wrap") + d * .095; v, f = tube(pos, .155, 6, .22, d, closed=True); b.solid("Tali paha" + "LR"[s < 0], v, f, np.repeat(gaussian_filter(w, (2, 0), mode="wrap"), 6, 0), dark, .75)
        j = np.argmin(np.abs(q - 1.25)); b.solid("Gesper paha" + "LR"[s < 0], *_frame(pos[j] + d[j] * .06, (.13, .15)), w[j], steel, .3)
    hide = np.array([.30, .185, .105]); on_belt(b, "Kantong", -1, .20, (.20, .46, .34), y, hide, low=.55, rough=.8); c = on_belt(b, "Saku kantong", -1, .28, (.27, .26, .26), y, hide * 1.15, low=1.4, rough=.8); tools = [(-.12, (.62, .12, .06), .055, .42), (.04, (.10, .30, .62), .05, .36), (.20, (.86, .60, .08), .055, .46), (.34, (.45, .46, .48), .035, .50)]
    for dz, col, rad, l in tools: o = np.array([c[0] + .03, y + .10, c[2] + dz - .10]); b.solid("Alat", *tube(np.array([o, o + [0, .02, 0], o + [-.02, l - .04, .01], o + [-.02, l, .01]]), np.array([.03, rad, rad, .02]), 10), hips, col, .5)
    on_belt(b, "Kantong belakang", -1, -.55, (.15, .30, .24), y, hide * .9, low=.5, flap=hide * 1.15, rough=.8); radio(b, 1, .30, y)
    pos, _, ww = b.drop(np.array([[.50, y, 4.]]), Z[None], [last(b, "Belt")], 4); o = pos[0] + [0, 0, .12]; a = np.linspace(0, 2 * np.pi, 34, endpoint=False); ring = np.stack([.13 * np.cos(a) * (1 + .25 * np.sin(a)), .30 * np.sin(a) + .10, 0 * a], 1); b.solid("Karabiner", *tube(o + ring, .036, 8, closed=True), hips, steel, .25); b.solid("Kunci karabiner", *tube(o + np.array([[.135, -.06, .0], [.17, .10, .0], [.155, .24, .0]]), .046, 8), hips, (.42, .43, .45), .3)
    g = CubicSpline(np.linspace(0, 1, 7), np.array([o + [0, -.22, .02], o + [.02, -.50, .05], o + [.12, -.95, .06], o + [.42, -1.28, -.10], o + [.86, -1.22, -.52], [1.62, b.hip - .10, -.30], [1.52, y - .10, -.42]]))(np.linspace(0, 1, 60)); k = .45 * ease(y - g[:, 1], .5, 1.3)[:, None]; w = hips * (1 - k) + b.bone(LeftUpLeg=1) * k; v, f = tube(g, .050 * (1 + .10 * np.sin(np.arange(60) * 2.1)), 9); b.solid("Tali pengaman", v, f, np.repeat(w, 9, 0), (.70, .47, .20), .8); b.solid("Ujung tali", *tube(g[:9], .066, 10), hips, dark, .7)


def _frame(at, half, thick=.028):
    a, h = half; p = np.array([[-a, -h, 0], [0, -h, 0], [a, -h, 0], [a, 0, 0], [a, h, 0], [0, h, 0], [-a, h, 0], [-a, 0, 0]]) + at; v, f = tube(p, thick, 6, closed=True); u, g = tube(np.array([[0, -h, 0], [0, h, 0]]) + at, thick * .8, 6); return join((v, f), (u, g))


def id_card(b, over, at):
    pos, _, w = b.drop(np.array([[*at, 4.]]), Z[None], [over], 4); o = pos[0] + [0, 0, .07]
    for n, c, h, col in (("Kartu", (0, -.30, 0), (.20, .28, .016), (.90, .91, .92)), ("Kepala kartu", (0, -.09, .014), (.19, .055, .006), (.12, .30, .55)), ("Foto kartu", (0, -.27, .014), (.09, .11, .006), (.60, .74, .84)), ("Orang kartu", (0, -.30, .018), (.055, .06, .006), (.80, .30, .09)), ("Muka kartu", (0, -.22, .018), (.034, .042, .006), (.62, .42, .30)), ("Tulisan kartu", (0, -.44, .014), (.13, .012, .005), (.25, .26, .28)), ("Tulisan kartu2", (0, -.49, .014), (.09, .010, .005), (.25, .26, .28)), ("Jepit kartu", (0, .03, .01), (.035, .06, .025), (.6, .61, .63))): v, f = block(np.array(c) * 1.35, np.array(h) * 1.35, 7, 18, 8); b.solid(n, v + o, f, w[0], col, .5)


def goggles(b):
    """Clear safety glasses that close against the face."""
    ch, top, zc, _ = head_size(b); ey = eye_height(b); r = head_room(b, .045, .10, low=.1); d = gaussian_filter(r.d, .22 / r.h); x, y, z = np.moveaxis(r.x, -1, 0); F = d - .13 - .05 * ease(np.abs(x), .1, .5)
    box = lambda p, g=0.: np.where(p[..., 2] > zc + .05, np.minimum(.245 - g - np.abs(p[..., 1] - ey - .02) - .10 * bump(p[..., 0], .13) * (p[..., 1] < ey), 9.), -1); on = on_head(b)
    b.add("Kaca pelindung", r, F, 1500, None, [lambda p: box(p, .015)], weigh=on, hide=None, thick=0, colour=(.80, .88, .90), alpha=.20, rough=.05)
    q = np.linspace(-1.28, 1.28, 46); o = np.array([0, 0, zc]); g = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); t = np.linspace(.3, 2.2, 300); rows = []
    for side in (1, -1):
        y_ = ey + .02 + side * .225 * np.interp(np.abs(q), [0, 1.0, 1.28], [1, .95, .62]); y_ = y_ + (side < 0) * .13 * bump(q * .75, .15); c = o + np.outer(y_, Y); val = r.at(F, (c[:, None] + g[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(len(q), -1); R_ = gaussian_filter(t[(val > .0).argmax(1)], 1.5, mode="nearest") + .015; rows.append(c + g * R_[:, None])
    loop = np.vstack([rows[0], rows[1][::-1]]); loop = gaussian_filter(loop, (.8, 0), mode="wrap"); b.solid("Bingkai pelindung", *tube(loop, .038, 8, 1, np.vstack([g, g[::-1]]), closed=True), b.bone(Head=1), (.50, .55, .58), .25)
    for s in (1, -1):
        i = -1 if s > 0 else 0; hi, lo = rows[0][i], rows[1][i]; m = (hi + lo) / 2; b.solid("Gagang pelindung" + "LR"[s < 0], *tube(np.array([m, m + [s * .04, .0, -.22], m + [s * .02, -.02, -.50]]), .075, 8, .35, np.tile(X, (3, 1))), b.bone(Head=1), (.50, .55, .58), .25)


def respirator(b):
    """A grey half mask with two round filters and a valve."""
    ch, top, zc, front = head_size(b); ey = eye_height(b); r = head_room(b, .045, .10, low=.35); d = gaussian_filter(r.d, .20 / r.h); x, y, z = np.moveaxis(r.x, -1, 0); F = d - .10 - .10 * ease(z, front - .75, front - .15); hi, lo = ey - .20, ch - .02
    edge = lambda p: np.where(p[..., 2] > zc + .42, np.minimum(np.interp(p[..., 1], [lo, lo + .25, lo + .55, hi - .15, hi], [.34, .52, .54, .30, .15]) - np.abs(p[..., 0]), np.minimum(p[..., 1] - lo, hi - p[..., 1])), -1); grey = np.array([.225, .235, .245])
    p = b.add("Respirator", r, F, 4000, lambda P, N: (grey * np.ones(P.shape), -.016 * bump(edge(P) - .09, .014)), [edge], weigh=on_head(b), size=512, hide=None, thick=.06, turn=.06, rough=.6); head = b.bone(Head=1); my = lo + .42; at, _, _ = b.drop(np.array([[0, my, 4.]]), Z[None], [p], 4); o = at[0]
    T = lambda c, ax, q, n=30: tube(np.array([c + ax * k for k, _ in q]), np.array([w for _, w in q]), n); b.solid("Katup", *T(o - [0, 0, .06], unit(np.array([0, -.15, 1.])), [(0, .20), (.10, .20), (.16, .17), (.18, .03)]), head, (.10, .105, .11), .5); b.solid("Jembatan", *block(o + [0, .16, -.02], (.26, .10, .10), 3), head, grey * .8, .55)
    for s in (1, -1):
        ax = unit(np.array([s * .82, -.10, .62])); c = o + np.array([s * .36, .0, -.20]); b.solid("Dudukan filter" + "LR"[s < 0], *T(c - ax * .06, ax, [(0, .14), (.12, .20), (.16, .26)]), head, (.10, .105, .11), .5); b.solid("Filter" + "LR"[s < 0], *T(c, ax, [(.08, .02), (.085, .255), (.12, .275), (.24, .275), (.27, .25), (.275, .02)]), head, (.74, .75, .75), .6); b.solid("Tutup filter" + "LR"[s < 0], *T(c, ax, [(.27, .02), (.272, .19), (.295, .18), (.30, .02)]), head, (.56, .57, .58), .5)
    body = [q for q in b.pieces if q.name == "Respirator"]
    for i, (y1, y2) in enumerate(((ey - .50, ey + .10), (lo + .30, ch + .15))):
        q = np.linspace(-np.pi, np.pi, 90, endpoint=False); q = q[np.abs(q) > .62]; k = (np.abs(q) - .62) / (np.pi - .62); g = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); c = np.array([0, 0, zc]) + np.stack([0 * q, y1 + (y2 - y1) * k, 0 * q], 1); t = np.linspace(.2, 2.2, 240); val = r.at(r.d, (c[:, None] + g[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(len(q), -1); R = t[(val > .03).argmax(1)]; v_ = c + g * gaussian_filter(R, 2)[:, None]
        order = np.argsort(q % (2 * np.pi)); v, f = tube(v_[order], .055, 6, .25, g[order]); b.solid("Karet masker" + str(i), v, f, head, (.075, .075, .08), .85)


def drawing(b):
    """A rolled drawing in the fist."""
    d = unit(np.array([-.22, .10, 1.])); o = np.array([-.13, -.02, 0]); path = lambda a, c: np.array([o + d * k for k in np.linspace(a, c, 8)]); outer = tube(path(-.95, 1.25), .21, 26); a = np.linspace(0, 2 * np.pi * 2.6, 90); e1 = unit(np.cross(d, Y)); e2 = np.cross(d, e1); ends = []
    for k in (-.952, 1.252): ends.append(tube(o + d * k + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * np.linspace(.03, .200, 90)[:, None], .010, 5))
    line = [tube(np.array([o + d * k + (e1 * np.cos(q) + e2 * np.sin(q)) * .2115 for q in np.linspace(s, s + l, 14)]), .006, 4) for k, s, l in ((-.55, 0, 3), (-.42, 1, 2.4), (.45, 0, 3.4), (.62, .8, 2.2), (.80, 0, 4))] + [tube(np.array([o + d * k + (e1 * np.cos(s) + e2 * np.sin(s)) * .2115 for k in np.linspace(u, w, 6)]), .006, 4) for u, w, s in ((-.7, -.4, .6), (-.7, -.4, 1.9), (.4, .85, .5), (.4, .85, 1.5), (.4, .85, 2.6))]
    caps = [tube(np.array([o + d * k, o + d * (k + .004)]), np.array([.02, .200]), 26) for k in (1.24,)] ; carried(b, "Left", [("Gambar kerja", *outer, (.87, .885, .90), .85), ("Gulungan", *join(*ends), (.45, .48, .52), .85), ("Garis gambar", *join(*line), (.30, .42, .58), .85)])


# --- Freekitiew ---------------------------------------------------------------------------------------------------------------------------------------
@outfit
def freekitiew(b):
    """A burgundy hooded coat open over a black tee, a knotted fuchsia scarf, a beige head wrap, studio headphones with their cable, dark jeans, worn canvas shoes."""
    wine = np.array([.330, .058, .110]); hem = b.knee + .30; sh = b.shoulder; r = tall_room(b, hem - .6, 6.2, .085, 3.1); T = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(b.crotch - 1, .11), (b.hip, .11), (b.waist, .10), (sh - .5, .07)], folds=.03, loose=.5); trousers(b, (.098, .085, .082), [(0, .05), (.5, .07), (1, .10), (1.4, .11), (1.8, .12), (2, .12)], .28, b.waist - .25, paint=worn_denim(b, .10), under=(r, T, b.crotch + .15), break_=.03); tee = plain_tee(b, r, T, (.060, .060, .066), b.crotch + .10, tris=6000, size=1024, cut=.5)
    S = shirt_field(b, r, .16, [(0, .09), (.5, .10), (1, .13), (1.6, .17), (2, .18), (2.3, .18)], [(hem - 1, .50), (hem, .44), (b.hip, .28), (b.waist, .23), (sh - .6, .15)], neck=.08, shoulder=.09, folds=.05, slouch=.05, loose=.85, square=2.3); S = np.minimum(S, T - .10); gap = lambda y: np.interp(y, [hem, b.hip, b.waist, sh - 1.0, b.neck + .2], [.62, .56, .54, .60, .70]); split = lambda p: np.where(p[..., 2] > .2, np.abs(p[..., 0]) - gap(p[..., 1]), 9); py = b.hip - .10

    def wool(P, N, low):
        x, y = P[..., 0], P[..., 1]; ax = np.abs(x); front = N[..., 2] > .05; h = .9 * cloth_height(P, N, b, 221) + .006 * waves(P, (5.,) * 3, 224) - .014 * armhole(b, P, 1.76) - .014 * bump(low(P) - .16, .014) - .014 * bump(split(P) - .17, .013) - .012 * bump(x, .012) * (N[..., 2] < -.1); a = wine * (1 + .06 * waves(P, (.5,) * 3, 222) + .05 * waves(P, (4.,) * 3, 223))[..., None]
        q = np.maximum(ax - 1.02 - .44, np.maximum(py - .95 - y, y - py)) ; q = np.maximum(q, .58 - ax); fl = np.maximum(np.maximum(ax - 1.50, .54 - ax), np.maximum(py - .16 - y, y - py - .18)); h = h + front * (.020 * (q < 0) - .018 * bump(q, .014) + .026 * (fl < 0) - .022 * bump(fl, .014)); yoke = np.abs(y - sh + .62); h = h - .014 * bump(yoke, .013) * (ax < 1.7)
        for i in range(4): m, k, _ = button(P, (gap(sh - 1.45 - i * .95) + .11, sh - 1.45 - i * .95), .075); a[m] = (.045, .035, .038); h = np.where(m, h + 1.6 * k, h)
        for s in (-1, 1): m, k, _ = button(P, (s * 1.02, py + .0), .05); a[m] = (.045, .035, .038); h = np.where(m, h + k, h)
        return a, h - .016 * arm_line(b, P, 1.74, .03) - .012 * arm_line(b, P, 1.62, .03)
    coat = blouse(b, r, S, hem, wool, top=lambda p: b.neck + .32 - .52 * ease(p[..., 2], -.4, .9) - p[..., 1], cuff=2.02, name="Shirt", size=2048, tris=14000, curve_=0, clips=(split,), sp=.6); G = np.minimum(S, T); scarf = syal(b, r, G, [coat, tee], (.740, .150, .345)); hood = hood_down(b, coat, r, S, wine * 1.04, fat=1.12, off=scarf)
    canvas_shoes(b, (.235, .195, .160), (.66, .62, .52)); beige = (.80, .715, .545); zb = ikat_kepala(b, beige); ch, top, zc, v = head_of(b); parts = []
    for s, l in ((.20, 1.05), (-.16, .85)): t = np.linspace(0, 1, 16); parts.append(tube(np.stack([s * (.4 + 1.1 * t), ch + 1.35 - l * t, zb - .02 - .16 * np.sin(t * 2.4)], 1), .20 * np.interp(t, [0, .2, .75, 1], [.45, .8, 1, .45]), 10, .22, np.tile([.5 * np.sign(s), 0, -1], (16, 1))))
    b.solid("Ujung ikat", *join(*parts), b.bone(Head=1), beige, .9); studio(b, [coat, hood, tee]); b.ink = riasan(b)


def syal(b, r, G, over, colour):
    """A soft scarf: two turns round the neck, a knot, and two ends down the front."""
    c = np.array(colour); nz = b.at["Neck"][2] + .10; x = r.x; a = np.linspace(0, 2 * np.pi, 90, endpoint=False); F = np.full(G.shape, 9., np.float32); knot = np.array([-.10, b.neck - .62, 0.]); knot[2] = np.linspace(2.8, .3, 120)[(r.at(np.minimum(G, r.d), np.stack([0 * a[:1].repeat(120) + knot[0], 0 * a[:1].repeat(120) + knot[1], np.linspace(2.8, .3, 120)], 1)) < .05).argmax()] + .16; skin = r.d
    def add(path, rad, soft=.10):
        nonlocal F
        d, i = cKDTree(path).query(x.reshape(-1, 3), distance_upper_bound=1.); F = smin(F, np.where(np.isfinite(d), d - np.append(rad, 0)[np.minimum(i, len(path) - 1)], 9).reshape(F.shape).astype(np.float32), soft)
    for y, dip, R, rad in ((b.neck + .16, .42, .76, .25), (b.neck - .10, .50, .89, .27)):
        k = (1 + np.cos(a)) / 2; path = np.stack([R * np.sin(a), y - dip * k ** 1.5 + .06 * np.sin(a), nz + (R - .02) * np.cos(a) * np.where(np.cos(a) > 0, .92, .86)], 1); add(path, np.full(90, rad))
    q = np.sqrt(((x[..., 0] - knot[0]) / .33) ** 2 + ((x[..., 1] - knot[1]) / .27) ** 2 + ((x[..., 2] - knot[2] - .04) / .26) ** 2) - 1; F = smin(F, q * .25, .08)
    ang = lambda P: np.arctan2(P[..., 0], P[..., 2] - nz); fold = lambda P: np.sin(P[..., 1] * 26 + 2.2 * np.sin(ang(P) * 1.5) + 1.5 * waves(P, (.6,) * 3, 7)); F = F - .030 * fold(x); 
    def cloth(P, N): f = fold(P); w = waves(P, (1.2,) * 3, 8); return c * (1 + .10 * f + .06 * w)[..., None], .014 * f + .010 * waves(P, (2.2, 1.2, 2.2), 9)
    b.add("Syal", r, F, 7000, cloth, [lambda p: 9 + 0 * p[..., 0]], size=1024, hide=None, calm=10, thick=0, rough=.9, allow=no_arms(b, .3)); out = F
    for i, (x0, x1, l, wd) in enumerate(((-.14, -.36, 2.05, .33), (.02, .20, 1.65, .29))):
        t = np.linspace(0, 1, 34); p = np.stack([x0 + (x1 - x0) * t, knot[1] - .10 - l * t, 0 * t + 1.], 1); pos, nn, w = b.drop(p, np.tile(Z, (34, 1)), over, 3.5); ok = ~np.isnan(pos[:, 0]); z = np.interp(t, t[ok], pos[ok, 2]); z = gaussian_filter(np.maximum(z, 0), 3, mode="nearest") + .11 + .05 * (i == 0) + .10 * (1 - ease(t, 0, .2)); w = np.stack([np.interp(t, t[ok], w[ok, j]) for j in range(w.shape[1])], 1)
        n = 40; u = np.linspace(0, 2 * np.pi, n, endpoint=False); W = wd * np.interp(t, [0, .15, .5, 1], [.42, .72, 1, 1.02]); cx, sz = np.sign(np.cos(u)) * np.abs(np.cos(u)) ** .8, np.sin(u); V = np.zeros((34, n, 3)); crease = np.sin(cx * 9 + 1.3 * i)[None] * (1 - .35 * t[:, None]); V[..., 0] = p[:, :1] + W[:, None] * cx; V[..., 1] = p[:, 1:2] - .05 * cx * t[:, None]; V[..., 2] = z[:, None] + (.060 * sz + .045 * crease); v = V.reshape(-1, 3); f = np.array([q for k in range(33) for j in range(n) for q in ((k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n), (k * n + j, (k + 1) * n + (j + 1) % n, (k + 1) * n + j))]); e = 33 * n; f = np.vstack([f, [(e + j, e + (j + 1) % n, e + (n - j) % n) for j in range(1, n // 2)]])
        f = f if _outward(v[:n * 34], f[:66 * n], v.mean(0)) else f[:, ::-1]; b.solid("Ujung syal" + str(i), v, f, np.repeat(w, n, 0), c * (.94 + .06 * i), .9)
    return out


def ikat_kepala(b, colour):
    """A stretched cloth over the whole head, low on the forehead, knotted behind. Returns how far back the knot lies."""
    ch, top, zc, v = head_of(b); ey = eye_height(b); r = head_room(b, .05, .10, wide=.6); x, y, z = np.moveaxis(r.x, -1, 0); d = gaussian_filter(np.minimum(r.skin, r.d), .14 / r.h); zb = v[:, 2].min(); c = np.array(colour); ky = ch + .95
    edge = lambda p: p[..., 1] - (ch + .55 + (ey + .52 - .50 * np.minimum(np.abs(p[..., 0]), .9) ** 2 - ch - .55) * ease(p[..., 2], zc - .60, zc + .45)); F = d - .085; q = np.sqrt((x / .26) ** 2 + ((y - ky) / .20) ** 2 + ((z - zb + .06) / .17) ** 2) - 1; F = smin(F, q * .18, .12)
    fold = lambda P: np.sin((np.hypot(P[..., 1] - ky, (P[..., 2] - zb) * .55) + .10 * np.sin(P[..., 0] * 3)) * 21 + 1.6 * waves(P, (.5,) * 3, 796)); F = F + .009 * fold(r.x)
    def cloth(P, N): f = fold(P); e = edge(P); return c * (1 + .045 * f)[..., None] * (1 - .25 * bump(e - .02, .03))[..., None], .010 * f - .012 * bump(e - .10, .014)
    b.covered = lambda p: np.ones(len(p), bool); b.add("Cap", r, F, 4500, cloth, [edge], weigh=on_head(b), size=1024, hide=.12, smooth=1, thick=.03, turn=.04); return zb


def studio(b, over):
    """Closed studio headphones worn over the wrap, and their cable."""
    ch, top, zc, v = head_of(b); black = (.045, .046, .050); at = ears(b, black, (.075, .076, .082), .38, 1.12, "Cangkang", y=-.13, out=.0); head = b.bone(Head=1); L = at[1][0]; W = L[0] + .16; y0 = L[1]
    a = np.linspace(-1.42, 1.42, 60); g = np.stack([W * np.sin(a) / np.sin(1.42), y0 + .28 + (top + .33 - y0 - .28) * (np.cos(a) - np.cos(1.42)) / (1 - np.cos(1.42)), 0 * a + zc + .02], 1); o = unit(np.stack([np.sin(a), np.cos(a), 0 * a], 1)); b.solid("Bando", *tube(g, .15 * np.interp(np.abs(a), [0, .9, 1.42], [1.15, 1, .55]), 10, .38, o), head, black, .5); b.solid("Busa bando", *tube(g[14:46] - o[14:46] * .06, .135, 10, .42, o[14:46]), head, (.080, .080, .086), .9)
    for s, (c, ax) in at.items():
        b.solid("Engsel", *block(c + [s * .22, .40, 0], (.045, .12, .11), 5, 16, 8), head, (.12, .12, .13), .35); f = np.array([c + [s * .30, .40, 0], c + [s * .40, .34, -.18], c + [s * .42, .05, -.26], c + [s * .40, -.05, -.24]]); [b.solid("Garpu", *tube(f * [1, 1, 0] + np.outer(c[2] + d * (f[:, 2] - c[2]), Z), .035, 8), head, (.10, .10, .11), .4) for d in (1, -1)]; b.solid("Cincin cangkang", *tube(np.array([c + ax * .41, c + ax * .43, c + ax * .435]), np.array([.17, .15, .02]), 26, .84, np.tile(Z, (3, 1))), head, (.115, .118, .125), .3)
    c = L + [.16, -.34, .02]; sh = b.shoulder; t = np.linspace(0, 1, 46); k = [0, .25, .5, .8, 1]; q = CubicSpline(k, [[.86, sh + .15], [.78, sh - .6], [.80, sh - 1.6], [.92, b.waist], [1.10, b.hip - .12]])(t); p = np.column_stack([q, 0 * t + 1.]); pos, nn, w = b.drop(p, np.tile(Z, (46, 1)), over, 3.5); ok = ~np.isnan(pos[:, 0]); pos = gaussian_filter(np.stack([np.interp(t, t[ok], pos[ok, j]) for j in range(3)], 1), (1.5, 0), mode="nearest") + [0, 0, .06]; w = np.stack([np.interp(t, t[ok], w[ok, j]) for j in range(w.shape[1])], 1)
    s = np.linspace(0, 1, 14)[:, None]; m1, m2 = c + [.02, -.35, .02], pos[0] + [.03, .35, .10]; link = (1 - s) ** 3 * c + 3 * s * (1 - s) ** 2 * m1 + 3 * s ** 2 * (1 - s) * m2 + s ** 3 * pos[0]; line = np.vstack([link[:-1], pos]); W_ = np.vstack([head * (1 - e) + w[0] * e for e in ease(s[:-1, 0], .1, 1.)[:, None]] + [w]); W_ = W_ / W_.sum(1, keepdims=True); b.solid("Kabel", *tube(line, .028, 7), np.repeat(W_, 7, 0), (.035, .035, .038), .5)


def riasan(b):
    """Stage make-up: smoky eyes, dark lips, pink cheeks."""
    eyes = np.array(b.who["portrait"]["eyes"], float); k = b.face.k; m = b.face.mid; ex = abs(eyes[1, 0] - eyes[0, 0]) / 2 * k; set_ = b.who.get("riasan", {})

    ym = (b.who["portrait"].get("mouth", 699) - eyes[:, 1].mean()) * k; wide = set_.get("bibir", .255)

    def ink(P, skin):
        x, y = np.abs(P[..., 0]), P[..., 1] - m[1]; f = (P[..., 2] > m[2] - .95) & (y > -1.1) & (y < .8); e = np.sqrt(((x - ex - .03) / .22) ** 2 + ((y - .035) / np.where(y > .035, .155, .13)) ** 2); a = mix(skin, skin * np.array([.24, .20, .22]), set_.get("mata", .70) * (1 - ease(e, .50, 1.35)) * f)
        q = np.sqrt(((x - .50) / .24) ** 2 + ((y + .36 - .35 * (x - .50)) / .19) ** 2); a = mix(a, a * np.array([1.08, .70, .76]) + np.array([.04, .0, .02]), set_.get("pipi", .60) * (1 - ease(q, .15, 1.25)) * f)
        u = np.clip(x / max(wide, 1e-9), 0, 1); v = y + ym; up_ = .058 * (1 - u ** 1.6) * (1 - .22 * bump(x, .035)) + .004; lo_ = .088 * (1 - u ** 2) ** .8 + .004; q = np.where(v > 0, v / up_, -v / lo_) * (x < wide) + 9 * (x >= wide); lip = (1 - ease(q, .82, 1.12)) * f; a = mix(a, np.array([.185, .095, .110]) * (1 + .25 * bump(v + .06, .025) * (x < .14))[..., None], .80 * lip); a = mix(a, (.035, .015, .018), .8 * lip * bump(v, .010))
        t = np.clip((x - .10) / .50, 0, 1); by = set_.get("alis", .175) + .085 * np.sin(np.pi * t ** .8 * .85) - .02 * t; h = .050 * (1 - .75 * t ** 1.5) + .004; br = (1 - ease(np.abs(y - by) / h, .55, 1.25)) * ease(x, .08, .15) * (1 - ease(x, .56, .62)) * f; return np.clip(mix(a, (.060, .042, .040), set_.get("tinta_alis", .86) * br), 0, 1)
    return ink
