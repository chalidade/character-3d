"""The baby's clothes for wear.py."""
import numpy as np
from scipy.ndimage import gaussian_filter
from tailor import ease, join, smin, unit, waves
from wear import X, Y, Z, block, blouse, bump, cloth_height, curve, hijab, outfit, shirt_field, shoes, trousers
from wear_more import lap, tall_room


def rosette(o, out, up, size, petals=11):
    """A flower of pleated ribbon lying on a surface: centre, direction it faces, direction of its top."""
    e1 = unit(np.cross(up, out)); e2 = np.cross(out, e1); n, m = 132, 9
    q, k = np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(.06, 1, m); parts = []
    for scale, lift, turn in ((1, 0, 0), (.62, .10, .5)):
        w = np.abs(np.sin((q + turn * np.pi / petals) * petals / 2)) ** .5
        rad = size * scale * k[:, None] * (.80 + .20 * w); fold = np.cos((q + turn * np.pi / petals) * petals) * k[:, None] ** .8
        z = size * (lift + .20 * np.sin(k[:, None] * np.pi * .75) - .055 * fold * scale)
        front = o + (rad * np.cos(q))[..., None] * e1 + (rad * np.sin(q))[..., None] * e2 + z[..., None] * out
        back = front - out * size * .06
        v = np.vstack([front.reshape(-1, 3), back.reshape(-1, 3)]); f = []
        for i in range(m - 1):
            for j in range(n):
                a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; h = m * n
                f += [(a, d, c), (a, c, b), (a + h, c + h, d + h), (a + h, b + h, c + h)]
        i = (m - 1) * n
        for j in range(n):
            a, b = i + j, i + (j + 1) % n; f += [(a, a + m * n, b + m * n), (a, b + m * n, b)]
        f = np.array(f); t = v[f]; flip = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ out)[: 2 * n].sum() < 0
        parts.append((v, f[:, ::-1] if flip else f))
    return join(*parts)


@outfit
def bayi(b):
    """Brown slip-on scarf with a frill, ribbon flowers and pearls, long white lace dress, white shoes with a strap."""
    brown, white = np.array([.50, .385, .325]), np.array([.90, .885, .86])
    hem = b.ground + .95; seam = b.waist + .55
    r = tall_room(b, hem - .5, 3.6, .062)
    S = shirt_field(b, r, .12, [(0, .10), (.5, .17), (1, .24), (1.5, .30), (1.74, .24), (1.86, .07), (2.0, .13), (2.2, .12)],
                    [(hem - 1, .13), (seam - .2, .13), (seam, .11), (b.shoulder - .4, .10)], folds=.05, square=2.1)
    trousers(b, white * .97, [(0, -.04), (1, .0), (2, .05)], .30, b.waist - .2, rise=.03, folds=.008, tris=4000, size=256)     # white leggings, so nothing shows when she sits or crawls
    x, y_, z = np.moveaxis(r.x, -1, 0); full = 1 - ease(y_, hem, seam)
    G = b.trunk(r.x, curve([(hem - 1, 1.62), (hem, 1.50), (b.knee, 1.10), (b.hip - .9, .78), (b.hip, .42), (seam - .3, .13), (seam, .10), (seam + 1, .10)]), square=2.05, loose=lambda q: ease(-q, -seam, -b.hip), back=lambda q: .16 * ease(-q, -seam + .3, -b.knee)) \
        - .085 * full ** .7 * np.sin(np.arctan2(x, z) * 13 + .8 * np.sin(np.arctan2(x, z) * 3))      # gathered at the waist, falling in even folds

    def lace(P, N, low):
        x, y = P[..., 0], P[..., 1]; u = np.arctan2(x, P[..., 2]); d = low(P)
        h = .8 * cloth_height(P, N, b, 511) - .018 * bump(y - seam, .018) * (np.abs(x) < 1.5) + (y < seam) * .020 * np.sin(u * 24) * (1 - ease(-y, -seam + .3, -seam + 2.0))
        p, q = u * 1.9 / .52, y / .52; i = np.floor(p) % 2; q = q + .5 * i; a, c = p % 1 - .5, q % 1 - .5       # sprays of leaves and small flowers woven in
        rr, th = np.hypot(a, c), np.arctan2(c, a); flower = np.abs(rr - .17 - .07 * np.cos(5 * th)) < .035
        vine = np.abs(a - .28 * np.sin(q * 2 * np.pi)) < .035; leaf = np.hypot(a + .28, (c - .1) * .55) < .07; ink = flower | vine | leaf | (rr < .05)
        edge = (d < .42) & (np.abs(x) < 3); scal = np.abs(d - .40 - .035 * np.abs(np.sin(u * 22))) < .022; net = (np.abs((u * 40 / np.pi + y * 5) % 1 - .5) < .16) | (np.abs((u * 40 / np.pi - y * 5) % 1 - .5) < .16)
        ink = np.where(edge, net & (d > .06) | (d < .06), ink) | scal
        return white * (.93 + .09 * ink)[..., None] * [1, 1, 1], h + .010 * ink
    def wrist(p):                                            # the bodice ends at the seam, the sleeves at the wrists
        o = p[:, 1] - seam + .04; far = 9.0
        for s in ("Left", "Right"):
            t, q = b.arm(p, s); on = (q < .85) & (t > .28); o = np.where(on, np.minimum(far, (1.95 - t) * .8), o)
        return o
    # below the seam only the sleeves are left: otherwise the loose cloth of the body would grow together with them
    puff = curve([(0, .10), (.5, .17), (1, .24), (1.5, .30), (1.74, .24), (1.86, .07), (2.0, .13), (2.2, .12)]); A = np.full(S.shape, 9.0)
    for s in ("Left", "Right"):
        t, q = b.arm(r.x, s); A = np.minimum(A, r.d - puff(t) + 3 * ease(t, .5, .2) + 3 * ease(q, .8, 1.2) + 9 * (np.sign(x) != (1 if s == "Left" else -1)))
    k = ease(seam - .02 - y_, 0, .35); B = np.minimum(S + 3 * k, A)
    blouse(b, r, B, b.ground - 9, lambda P, N, low: lace(P, N, lambda p: p[..., 1] - b.ground + 9), cuff=9, clips=(wrist,), name="Bodice", tris=8000, size=1024)
    below = lap(b, .7)

    def hung(v, w):                                          # the high waist goes along with the chest
        w = below(v, w); y = v[:, 1]; a, c = ease(y, b.waist - .5, b.waist), ease(y, b.waist, seam); q = w[:, b.J["Hips"]].copy()
        w[:, b.J["Hips"]] = q * (1 - a); w[:, b.J["Spine"]] = q * a * (1 - c); w[:, b.J["Spine1"]] = q * a * c
        return w
    b.add("Skirt", r, G, 9000, lambda P, N: lace(P, N, lambda p: p[..., 1] - hem), [lambda p: p[..., 1] - hem, lambda p: seam + .03 - p[..., 1]], weigh=hung, size=1024, hide=None, calm=6)
    F0 = smin(S, gaussian_filter(S, .35 / r.h) - .05, .3); nz = b.at["Neck"][2]; ch = b.chin[1]

    def drape(p):
        a = np.abs(p[..., 0]); front = b.shoulder - 1.05 + .50 * (a / 1.5) ** 2; back = b.shoulder - 1.70 + 1.10 * (a / 1.5) ** 2
        k = ease(p[..., 2], nz - .5, nz + .4)
        return np.minimum(p[..., 1] - front * k - back * (1 - k), 3.0 - a)
    seam_ = lambda P: brown * (1 - .10 * bump(P[..., 0], .012) * (P[..., 2] > 0) * (P[..., 1] < ch - .1))[..., None]
    scarf, H = hijab(b, r, F0, brown, drape, folds=.8, tris=11000, over=.10, wrap=False, wide=1.0, tall=1.14, hug_=.9, opening=[(0, 0), (.03, .20), (.12, .42), (.32, .67), (.62, .84), (.95, .90), (1.25, .89), (1.52, .81), (1.80, .68), (2.05, .47), (2.28, .24), (2.40, .09), (2.43, 0)], paint=lambda P, N: seam_(P))
    ang = np.arctan2(r.x[..., 0], r.x[..., 2] - nz); d = drape(r.x)
    frill = H - .05 - ease(-d, -.05, .42) * (.17 + .11 * (1 - .75 * bump(np.abs(ang) - np.pi / 2, .5)) * np.sin(ang * 30 + 1.2 * np.sin(ang * 5)))
    b.add("Frill", r, frill, 9000, lambda P, N: (brown * (.96 + .05 * waves(P, (.6, .6, .6), 512))[..., None], -.012 * bump(drape(P) + .30, .012) - .014 * bump(drape(P) - .02, .014)),
          [lambda p: drape(p) + .46, lambda p: .06 - drape(p)], size=1024, hide=None, thick=.035, turn=.05, calm=12, smooth=0, rough=.88,
          allow=lambda q, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("ForeArm", "Hand")) < .1)
    # pearls over the crown from ear to ear, a flower on each side, a tag on the chest
    head = b.bone(Head=1); v = b.base[b.used]; v = v[v[:, 1] > ch + .3]; mid = np.array([0, ch + 1.05, (v[:, 2].min() + v[:, 2].max()) / 2 + .05])
    t = np.linspace(.2, 2.6, 160)

    def out(d_):
        q = mid + d_ * t[:, None]; return mid + d_ * t[(r.at(H, q) > .01).argmax()]
    beads = [block(out(unit(np.array([np.sin(a), np.cos(a), .12]))), (.055, .055, .055), 2, 14, 9) for a in np.linspace(-1.42, 1.42, 7)]
    b.solid("Pearls", *join(*beads), head, (.90, .88, .85), .18)
    for s in (1, -1):
        d_ = unit(np.array([s, -.20, .30])); o = out(d_); d_ = unit(np.array([s * .80, .0, .60])); o = o + np.array([s * .14, 0, 0]); b.solid("Rosette", *rosette(o, d_, Y, .62), head, brown * .92, .8)
        b.solid("Gem", *join(*[block(o + d_ * .22 + [0, .06 * np.sin(a), .06 * np.cos(a)], (.032, .032, .032), 2, 8, 6) for a in np.arange(5) * 1.257]), head, (.80, .74, .70), .15)
    pos, nn, ww = b.drop(np.array([[0, b.shoulder - .70, 3.0]]), Z[None], [scarf], 3)
    n = unit(nn[0] * [0, 1, 1]); e = np.cross(n, X); M = np.stack([X, e, n]); b.solid("Tag", (lambda q: q[0] @ M + pos[0] + n * .03)(block([0, 0, 0], (.17, .075, .02), 8, 20, 8)), block([0, 0, 0], (.17, .075, .02), 8, 20, 8)[1], ww[0], (.88, .36, .52), .7)
    bars = [block([x, 0, .022], (.014, .032, .006), 8, 8, 6) for x in (-.10, -.05, 0, .05, .10)]; q = join(*bars); b.solid("TagMark", q[0] @ M + pos[0] + n * .03, q[1], ww[0], (.97, .90, .92), .7)

    def strap(P, N, c, h, t):
        u = t.u(P); on = bump(u - .56, .05); return c * (1 - .10 * (np.abs(np.abs(u - .56) - .06) < .008))[..., None], h + .02 * on
    shoes(b, (.88, .87, .85), (.80, .77, .73), top=.62, low=.40, mouth=.52, thick=.13, rough=.5, paint=strap)
