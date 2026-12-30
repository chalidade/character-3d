"""Fit the head to the front portrait on the reference sheet and paint it on."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, grey_closing, map_coordinates


def use(portrait):
    """Take the portrait measurements of one character (see README for what each one means)."""
    global CROP, ZOOM, EYES, LANDMARKS, JAW, FACE, INK, NOSTRILS, CLEAN, SMILE, LID, BROAD, EVEN, LOWER_LASH, MOUTH, PLAIN, RIMS, JAW_BASE, SOCKETS, EASE, SOFT, BUTTON, WARM, SMALL, BROW, DRAW, THROAT
    CROP, ZOOM = np.array(portrait["corner"]), portrait["zoom"]
    EYES = np.array(portrait["eyes"])                      # iris centres
    LANDMARKS = portrait["landmarks"]                      # (mesh vertex, or position from the eye midpoint in dm, and portrait position)
    JAW = np.array(portrait["jaw"], float)                       # half-width of the jaw line at heights down the portrait
    FACE = [tuple(p) for p in portrait["skin_area"]]       # clean skin and features: no hair, ears or jaw outline
    INK = portrait["ink"]                                  # how much of the drawn line work is faded out
    NOSTRILS = portrait.get("nostrils", [[342, 616], [400, 616]])
    CLEAN = portrait.get("clean", 0)                       # 0..1: blotches also taken off temples, jaw and the skin before the ears, and a softer hairline
    LID = portrait.get("lid", [434, 444])                  # rows of bare lid between brow and eye
    BROAD = portrait.get("broad_jaw", False)              # also widen a jaw that is narrower than the drawn one; a pair of depths behind the eyes says where that fades in
    EVEN = portrait.get("even", 0)                         # 0..1: take painted shading off cheeks and forehead
    LOWER_LASH = portrait.get("lower_lash", 1)             # strength of the lash line under the eye
    MOUTH = portrait.get("mouth", 706)                     # height of the lips
    JAW_BASE = portrait.get("jaw_base", [5.7, 5.9])         # heights on the mesh between which the jaw fades into the neck
    PLAIN = portrait.get("plain")                          # drawn beard to replace by skin: see shave
    SOCKETS = portrait.get("sockets", 0)                   # 0..1: how black the skin round the eyes is (ghosts)
    RIMS = portrait.get("glasses")                         # drawn spectacles to take off: see no_glasses
    EASE = portrait.get("ease")                            # a cartoon's nose and mouth moved to where a real face has them: see eased
    SOFT = portrait.get("soft", 0)                         # 0..1: a smooth young face: creases ironed out, the drawn shading kept only on eyes, brows, nose and lips
    BROW = portrait.get("brow", [62, 30])                  # how far the drawn brows are above the eyes, and half their height
    BUTTON = portrait.get("button_nose", 0)                # 0..1: the folds of nostrils and nose tip ironed out too: the small round nose of a baby
    WARM = np.array(portrait.get("warm", [1, 1, 1]))       # colour the whole skin is multiplied with, for a drawing that comes out pale
    SMALL = portrait.get("small_mouth", 1)                 # the drawn mouth made this much narrower
    THROAT = portrait.get("flat_throat")                   # a child's flat throat comes close behind the lips: keep the dark of the mouth off it
    DRAW = portrait.get("draw")                            # a child's face: brows and lips are not taken from the drawing but painted anew: see draw_features
    SMILE = portrait.get("smile")                          # set when the portrait shows teeth: see close_mouth


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def narrow(x):
    """Where a point of the drawing goes when the mouth is drawn narrower."""
    d = np.arange(0, 400.); cx = EYES[:, 0].mean(); far = d - (1 - SMALL) * d * (1 - smooth(d, 60, 190))
    return cx + np.sign(x - cx) * np.interp(np.abs(x - cx), d, far)


def features(x, y, room=1., nose_=1., mesh=False):
    """1 on the eyes, brows, nose tip and lips of the portrait, 0 on bare skin."""
    d = np.abs(x - EYES[:, 0].mean()); e = (EYES[1, 0] - EYES[0, 0]) / 2; nose = np.mean(NOSTRILS, 0)[1]
    spots = [((d - e) / 72, (y - EYES[0, 1]) / 36), ((d - e) / 86, (y - EYES[0, 1] + BROW[0]) / BROW[1]), (d / 60, (y - nose + 6) / 30), (d / (94 * SMALL), (y - MOUTH) / 40)]
    return np.max([(1 - smooth(np.hypot(a, b) / room, .80, 1.35)) * k for (a, b), k in zip(spots, (1, 0, 0, 0) if DRAW and not mesh else (1, 1, nose_, 1))], 0)


class Face:
    def __init__(self, sheet, base, eye_l, eye_r):
        self.mid = (eye_l + eye_r) / 2                    # eye midpoint, base units
        self.k = abs(eye_l[0] - eye_r[0]) / (EYES[1, 0] - EYES[0, 0])
        x0, y0 = CROP.astype(int)
        crop = Image.open(sheet).convert("RGB").crop((x0, y0, x0 + round(750 / ZOOM), y0 + round(958 / ZOOM)))
        self.img = np.asarray(crop.resize((750, 958), Image.LANCZOS)).astype(np.float32) / 255
        m = Image.new("L", (750, 958))
        ImageDraw.Draw(m).polygon(FACE, fill=255)
        m = m.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(13))
        if RIMS:
            self.img = no_glasses(self.img, **RIMS)
        if PLAIN:
            self.img = shave(self.img, **PLAIN)
        if SMILE:
            self.img = close_mouth(self.img, **SMILE)
        self.img = close_eyes(remove_ink(self.img))
        if SMALL != 1:
            y, x = np.mgrid[0:958, 0:750].astype(np.float32); d = np.arange(0, 400.); cx = EYES[:, 0].mean()
            back = np.interp(np.abs(x - cx), d - (1 - SMALL) * d * (1 - smooth(d, 60, 190)), d); k = 1 - smooth(np.abs(y - MOUTH), 45, 62)
            x = cx + np.sign(x - cx) * (np.abs(x - cx) * (1 - k) + back * k)
            self.img = np.stack([map_coordinates(self.img[..., i], [y, x], order=1, mode="nearest") for i in range(3)], -1)
        hard = np.asarray(m) / 255
        blur = lambda a: gaussian_filter(a * hard, 42) / np.maximum(gaussian_filter(hard, 42), .02)
        low = np.stack([blur(self.img[..., i]) for i in range(3)], -1)
        cx = int(EYES[:, 0].mean())                               # even out left and right light
        flip = low[:, np.clip(2 * cx - np.arange(750), 0, 749)]
        both = np.sqrt(np.maximum(low, .05) * np.maximum(flip, .05))
        self.img *= (both / np.maximum(low, .05)) ** (smooth(hard, .3, .9)[..., None])
        low = both
        mean = (low * hard[..., None]).sum((0, 1)) / hard.sum()
        self.img *= (mean / np.maximum(low, .05)) ** .8          # flatten baked shading, keep features
        if EVEN:
            y, x = np.mgrid[0:958, 0:750]
            side = smooth(np.abs(x - cx), 78, 112) * smooth(y, 505, 535)
            lips = 1 - smooth(np.hypot((x - cx) / 100, (y - MOUTH) / 44), .85, 1.1)
            chin = smooth(y, 640, 652) * (1 - lips)
            bridge = .8 * (1 - smooth(np.hypot((np.abs(x - cx) - 42) / 30, (y - 478) / 42), .6, 1.1))
            bare = gaussian_filter(np.max([side * (1 - lips), 1 - smooth(y, 360, 385), chin, bridge], 0), 6)
            near = np.stack([gaussian_filter(self.img[..., i] * hard, 16) for i in range(3)], -1) / np.maximum(gaussian_filter(hard, 16), .02)[..., None]
            self.img *= (mean / np.maximum(near, .05)) ** (EVEN * bare * smooth(hard, .3, .9))[..., None]
        self.mask = np.clip(np.asarray(m) / 255 * 1.6 - .5, 0, 1)
        if SOFT:
            y, x = np.mgrid[0:958, 0:750]; f = features(x, y, 1, 1 - BUTTON); bare = (1 - f) * hard ** 2
            wash = lambda s: np.stack([gaussian_filter(self.img[..., i] * bare, s) for i in range(3)], -1) / np.maximum(gaussian_filter(bare, s), 1e-3)[..., None]
            tone = (self.img * bare[..., None]).sum((0, 1)) / bare.sum(); calm = tone * (1 - .35) + wash(60) * .35
            cx, e = EYES[:, 0].mean(), (EYES[1, 0] - EYES[0, 0]) / 2
            blush = np.exp(-((np.abs(x - cx) - e * 1.15) / 62) ** 2 - ((y - EYES[0, 1] - 118) / 48) ** 2)[..., None]
            calm = calm * (1 - blush * np.array([-.015, .055, .045])); k = (SOFT * (1 - f))[..., None]
            self.img = self.img * (1 - k) + calm * k
        self.img = self.img * WARM
        if DRAW:
            self.img = draw_features(self.img, **DRAW)
        if BUTTON:                                            # two small shadows instead of the ironed-out nostrils
            y, x = np.mgrid[0:958, 0:750]
            for nx, ny in NOSTRILS:
                self.img *= 1 - BUTTON * np.array([.42, .58, .60]) * np.exp(-((x - nx) / 8.5) ** 2 - ((y - ny) / 4.5) ** 2)[..., None]
        if EASE:
            y, x = np.mgrid[0:958, 0:750].astype(np.float32)
            sy = np.interp(y, *np.array(EASE["rows"], float).T[::-1])
            sx = cx + np.sign(x - cx) * squeeze(np.abs(x - cx), y)
            flat, seam = EASE.get("flat", 0), eased([cx, MOUTH])[1]              # drawn mouth corners brought down by this much
            sy = sy - flat * smooth(np.abs(x - cx), 15, 85) * (1 - smooth(np.abs(x - cx), 95, 150)) * (1 - smooth(np.abs(y - seam + 8), 22, 60))
            self.img = np.stack([map_coordinates(self.img[..., i], [sy, sx], order=1, mode="nearest") for i in range(3)], -1)
            self.mask = map_coordinates(self.mask, [sy, sx], order=1, mode="nearest")
            JAW[:, 0] = np.interp(JAW[:, 0], *np.array(EASE["rows"], float).T)

    def to_base(self, p):
        return np.stack([(p[..., 0] - EYES[:, 0].mean()) * self.k + self.mid[0],
                         (EYES[0, 1] - p[..., 1]) * self.k + self.mid[1]], -1)

    def to_img(self, q):
        return np.stack([(q[..., 0] - self.mid[0]) / self.k + EYES[:, 0].mean(),
                         EYES[0, 1] - (q[..., 1] - self.mid[1]) / self.k], -1)

    def warp(self, base):
        LANDMARKS[:] = [[a, EASE.get("set", {}).get(str(a), eased(b)) if EASE else b] for a, b in LANDMARKS]
        LANDMARKS[:] = [[a, [float(narrow(b[0])), b[1]]] if a in (407, 7167) and SMALL != 1 else [a, b] for a, b in LANDMARKS]
        src = np.array([base[a, :2] if isinstance(a, int) else np.add(a, self.mid[:2]) for a, _ in LANDMARKS])
        dst = self.to_base(np.array([b for _, b in LANDMARKS], float))
        hold = np.array([(-1, 1.2), (0, 1.3), (1, 1.2), (-1.1, 0), (1.1, 0), (-.9, -.9), (.9, -.9), (-.6, -1.7),
                         (0, -1.7), (.6, -1.7), (0, .7), (-.6, .6), (.6, .6)]) + self.mid[:2]
        f = RBFInterpolator(np.vstack([src, hold]), np.vstack([dst - src, 0 * hold]), smoothing=1e-4)
        near = (np.abs(base[:, 0]) < 1.1) & (np.abs(base[:, 1] - self.mid[1]) < 1.7) & (base[:, 2] > -.2)
        p = base[near]
        base[near, :2] += f(p[:, :2]) * smooth(p[:, 2], self.mid[2] - 1.0, self.mid[2] - .4)[:, None]

    def jaw(self, base):
        """Ease everything outside the drawn cheek and jaw line back onto it; the front of the face stays."""
        y, z = base[:, 1], base[:, 2] - self.mid[2]
        ys = self.mid[1] - (JAW[:, 0] - EYES[0, 1]) * self.k
        line = np.interp(-y, -ys, JAW[:, 1]) * self.k
        x = np.abs(base[:, 0])
        if BROAD:
            front = (z > -1.0) & (x < 1.0) & (y < ys[0] + .3) & (y > ys[-1])
            grid = np.linspace(ys[-1], ys[0], 12)
            have = np.array([x[front & (np.abs(y - g) < .05)].max(initial=.05) for g in grid])
            need = np.interp(-grid, -ys, JAW[:, 1]) * self.k
            r = np.interp(y, grid, np.clip(gaussian_filter(need / have, 1), 1, 1.5 if BROAD is True else 1.9))
            wide = np.interp(y, grid, have)
            x = x * (1 + (r - 1) * smooth(x / wide, .15, .8) * smooth(z, *(-.95, -.5) if BROAD is True else BROAD))
        a = line * .62
        t = np.maximum(x - a, 0) / (line - a)
        eased = np.where(x > a, a + (line - a) * np.tanh(t), x)
        w = smooth(z, *(-1.15, -.7) if BROAD in (True, False) else (BROAD[0] - .2, BROAD[0])) * smooth(y, *JAW_BASE) * (1 - smooth(y, ys[5], ys[2])) * (x < 1.1)
        if JAW[-1, 1] < 92:                                 # a chin drawn to a point must not pinch the neck behind it
            w *= 1 - smooth(self.mid[1] - y, .62, .95) * (1 - smooth(z, -.70, -.30))
        base[:, 0] += np.sign(base[:, 0]) * (eased - np.abs(base[:, 0])) * w

    def soften(self, base, faces):
        """Iron the folds beside nose and mouth and the hollows of the cheeks out of the mesh."""
        e = np.array([(a, c) for f in faces for a, c in zip(f, f[1:] + f[:1])]); e = np.vstack([e, e[:, ::-1]]); n = len(base)
        deg = np.maximum(np.bincount(e[:, 0], minlength=n), 1); q = self.to_img(base[:, :2]); z = base[:, 2] - self.mid[2]
        k = SOFT * (1 - features(q[:, 0], q[:, 1], 1.15, 1 - BUTTON, mesh=True)) * smooth(z, -1.0, -.6) * smooth(base[:, 1], self.mid[1] - 1.25, self.mid[1] - .95) * (1 - smooth(base[:, 1], self.mid[1] + .5, self.mid[1] + .9)) * (np.abs(base[:, 0]) < .95) * (np.bincount(e[:, 0], minlength=n) > 0)
        for step in (.55, -.50) * 14:                       # there and back, so that the face does not shrink
            avg = np.stack([np.bincount(e[:, 0], base[e[:, 1], i], n) / deg for i in range(3)], 1)
            base += (avg - base) * (step * k)[:, None]
        if BUTTON:                                          # the nose is pressed flat and a small round one set in its place
            q = self.to_img(base[:, :2]); x, y = np.abs(q[:, 0] - EYES[:, 0].mean()), q[:, 1]; tip = np.mean(NOSTRILS, 0)[1] - 14
            k = BUTTON * (1 - smooth(x / np.interp(y, [EYES[0, 1], tip], [34, 62]), .75, 1.2)) * smooth(y, EYES[0, 1] - 30, EYES[0, 1] + 25) * (1 - smooth(y, tip + 24, tip + 46)) * smooth(z, -.6, -.3) * (deg > 1)
            for _ in range(40):
                avg = np.stack([np.bincount(e[:, 0], base[e[:, 1], i], n) / deg for i in range(3)], 1); base += (avg - base) * (.6 * k)[:, None]
            q = self.to_img(base[:, :2]); x, y = np.abs(q[:, 0] - EYES[:, 0].mean()), q[:, 1]; bump = lambda cx, cy, rx, ry: np.exp(-((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)
            base[:, 2] += k * self.k * (24 * bump(0, tip, 27, 23) + 9 * bump(33, tip + 5, 15, 13) + 6 * bump(0, tip - 45, 24, 45))

    def paint(self, skin, pos, nrm, uv, faces, lash_roots):
        """Bake the portrait into the skin texture. Returns image and the skin tint."""
        h, w = skin.shape[:2]
        P, N, C = raster(w, h, uv, faces, pos, nrm)
        q = self.to_img(P[..., :2])
        sm = lambda a: map_coordinates(a, [q[..., 1], q[..., 0]], order=1, mode="nearest")
        a = sm(self.mask) * C * smooth(N[..., 2], .3, .62) * (P[..., 2] > self.mid[2] - .8)
        a *= visible(P, C, self.k)
        col = np.stack([sm(self.img[..., i]) for i in range(3)], -1)
        # pull the painted skin tone everywhere, so face, neck and arms agree
        m = a > .5
        tone = np.median(col[m], 0) / np.median(skin[m], 0)
        low = gaussian_filter(skin, (40, 40, 0))
        ref = np.median(skin[m], 0)
        head = smooth(P[..., 1], self.mid[1] - 2.2, self.mid[1] - 1.8)[..., None] * C[..., None]
        out = np.clip(skin * (ref / np.maximum(low, .05)) ** (.6 * head) * tone, 0, 1)
        pores = np.clip((skin / np.maximum(gaussian_filter(skin, (5, 5, 0)), .05)).mean(-1), .9, 1.06)
        if CLEAN:
            k = CLEAN * smooth(P[..., 2], self.mid[2] - 1.25, self.mid[2] - .85) * smooth(P[..., 1], self.mid[1] - 1.45, self.mid[1] - 1.1) * (1 - smooth(np.abs(P[..., 0]), .72, .80)) * C
            inside = gaussian_filter(k, 14); near = np.stack([gaussian_filter(out[..., i] * k, 14) for i in range(3)], -1) / np.maximum(inside, 1e-3)[..., None]
            out = out * (1 - k[..., None]) + (.4 * near + .6 * np.median(col[m], 0)) * k[..., None]; pores = pores ** (1 - .7 * k)
        rng = np.random.default_rng(1)
        grain = gaussian_filter(rng.normal(size=a.shape).astype(np.float32), .9)
        col = col * (pores ** (.6 - .4 * SOFT) * (1 + grain * .035 * (1 - .6 * SOFT)))[..., None]
        out = out * (1 - a[..., None]) + col * a[..., None]
        # lash line, painted along the lid edge so that it travels with the lid
        near = (np.abs(P[..., 1] - self.mid[1]) < .25) & (P[..., 2] > self.mid[2] - .6) & (C > 0)
        d = np.full(a.shape, 9, np.float32)
        d[near], root = cKDTree(lash_roots).query(P[near])
        ink = np.full(a.shape, .88)
        ink[near] *= np.where(lash_roots[root, 1] < self.mid[1] - .02, LOWER_LASH, 1)
        out *= 1 - (ink * np.exp(-(d / .016) ** 2))[..., None]
        if SOCKETS:
            e = self.to_base(EYES)
            r = np.min([np.hypot((P[..., 0] - x) / .30, (P[..., 1] - y + .03) / np.where(P[..., 1] > y - .03, .17, .23)) for x, y in e], 0)
            r = r + .10 * np.sin(P[..., 0] * 31) * np.sin(P[..., 1] * 27)
            dark = SOCKETS * (1 - smooth(r, .35, 1.25)) * (P[..., 2] > self.mid[2] - .8) * C
            out = out * (1 - dark[..., None]) + np.array([.035, .03, .032]) * dark[..., None]
        # mouth cavity: everything behind the lips is dark red
        lip = self.to_base(np.array(eased([371., MOUTH])))
        rx, ry = (P[..., 0] - lip[0]) / .36, (P[..., 1] - lip[1]) / .28
        front = pos[(np.abs(pos[:, 0] - lip[0]) < .03) & (np.abs(pos[:, 1] - lip[1]) < .12), 2].max()
        depth = smooth(front - P[..., 2] - .10 * np.abs(rx) ** 2, .10, .22) * (1 - visible(P, C, self.k)) * (np.hypot(rx, ry) < 1) * (P[..., 2] > front - 1.1) * C
        depth = depth * ~((P[..., 1] < lip[1] - .10) & ((N[..., 1] < -.1) | (N[..., 0] * np.sign(P[..., 0] - lip[0]) > .05)))      # not the underside of the jaw
        if DRAW or THROAT:                                   # a child's flat throat comes close behind the lips
            depth = depth * (P[..., 1] > lip[1] - .20) * (P[..., 2] > front - .75)
        depth = gaussian_filter(depth, .8)[..., None]
        out = out * (1 - depth) + np.array([.30, .085, .08]) * depth
        return np.clip(out, 0, 1), tone


def squeeze(d, y):
    """Drawn distance from the middle of the face for a distance on the real one, at height y (already moved)."""
    top, low = EASE["between"]
    k = smooth(y, top - 25, top) * (1 - smooth(y, low, low + 40))
    return d + (np.interp(d, *np.array(EASE["across"], float).T) - d) * k


def eased(p):
    """Where a point of the drawing goes. rows: [drawn height, real height]; across: [real, drawn] distance from the middle, for heights `between`."""
    if not EASE:
        return p
    x, cx = np.arange(0, 400.), EYES[:, 0].mean()
    y = float(np.interp(p[1], *np.array(EASE["rows"], float).T))
    return [float(cx + np.sign(p[0] - cx) * np.interp(abs(p[0] - cx), squeeze(x, y), x)), y]


def remove_ink(img):
    """Fade the thin drawn outlines (nose, cheek hatching) but keep brows, eyes and lips."""
    y, x = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    clean = gaussian_filter(np.stack([grey_closing(img[..., i], (17, 17)) for i in range(3)], -1), (2.5, 2.5, 0))
    keep = np.zeros(img.shape[:2], np.float32)
    for cx in EYES[:, 0]:
        keep = np.maximum(keep, 1 - smooth(np.hypot((x - cx) / 84, (y - 452) / 66), .85, 1.1))
    keep = np.maximum(keep, 1 - smooth(np.hypot((x - 371) / 108, (y - MOUTH - 4) / 56), .85, 1.1))
    for cx, cy in NOSTRILS:                                        # nostrils stay, softened
        keep = np.maximum(keep, .75 * (1 - smooth(np.hypot((x - cx) / 24, (y - cy) / 13), .7, 1.2)))
    w = INK * (1 - keep)[..., None]
    return img * (1 - w) + clean * w


def skin_over(img, hole, source=None):
    """Smooth skin over the hole, spreading from its rim inwards. `source` limits where the skin colour comes from."""
    h, w = hole.shape
    fill = np.stack([grey_closing(img[..., i], (13, 13)) for i in range(3)], -1)
    known = (~hole if source is None else source & ~hole).astype(np.float32)[..., None]
    plain = np.zeros_like(img)
    done = np.zeros((h, w, 1), np.float32)
    for s in (5, 10, 20, 40, 80):
        n = gaussian_filter(known, (s, s, 0))
        c = gaussian_filter(fill * known, (s, s, 0)) / np.maximum(n, 1e-6)
        k = np.clip(n / .15, 0, 1) * (1 - done)
        plain += c * k; done += k
    return gaussian_filter(plain, (6, 6, 0))


def shave(img, area, keep=()):
    """Take a drawn beard off; build.py grows a beard of its own. Polygons: `area` to clear, `keep` for the lips."""
    h, w = img.shape[:2]

    def poly(p):
        m = Image.new("L", (w, h))
        if len(p):
            ImageDraw.Draw(m).polygon([tuple(q) for q in p], fill=255)
        return np.asarray(m) > 0
    hole, lips = poly(area), poly(keep)
    soft = gaussian_filter(hole.astype(np.float32), 6) * (1 - gaussian_filter(lips.astype(np.float32), 3))
    return img * (1 - soft[..., None]) + skin_over(img, hole, poly(FACE)) * soft[..., None]


def no_glasses(img, rings, boxes=()):
    """Take drawn spectacles off, so the model can wear real ones. rings: [x, y, half width, half height, thickness]; boxes: bridge and hinges."""
    h, w = img.shape[:2]
    m = Image.new("L", (w, h)); d = ImageDraw.Draw(m)
    for x, y, rx, ry, t in rings:
        d.ellipse([x - rx - t / 2, y - ry - t / 2, x + rx + t / 2, y + ry + t / 2], outline=255, width=int(t))
    for q in boxes:
        d.rectangle(q, fill=255)
    hole = np.asarray(m) > 0
    soft = np.clip(gaussian_filter(hole.astype(np.float32), 2.5) * 1.6, 0, 1)[..., None]
    return img * (1 - soft) + skin_over(img, hole) * soft


def close_mouth(img, area, seam, corners, upper, teeth, lower, half_width, lips, curl=4, tint=(1, 1, 1), bow=.16, shade=.90):
    """Redraw a toothy smile as a relaxed, closed mouth: the model opens its own mouth and has its own teeth.

    area: polygon around the mouth and smile folds, filled with plain skin first. corners: x of the
    drawn mouth corners. upper, teeth, lower: the drawn curves (points left to right) along the top of the
    upper lip, the two edges of the teeth, and the bottom of the lower lip. seam, half_width and
    lips (upper, lower height) describe the new mouth, curl how far its corners rise,
    tint the lip colour against the drawing's,
    bow the dip in the middle of the upper lip, shade its darkness.
    """
    h, w = img.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    m = Image.new("L", (w, h))
    ImageDraw.Draw(m).polygon([tuple(p) for p in area], fill=255)
    hole = np.asarray(m) > 0
    plain = skin_over(img, hole)
    soft = gaussian_filter(hole.astype(np.float32), 7)[..., None]
    out = img * (1 - soft) + plain * soft
    cx = (corners[0] + corners[1]) / 2
    u = (x - cx) / half_width
    a = np.clip(np.abs(u), 0, 1)
    sx = cx + u * (corners[1] - corners[0]) / 2 * .93
    curve = lambda pts: np.interp(sx, *np.array(pts, float).T)
    mid = seam - curl * a ** 2 + 1.5 * np.exp(-(u / .2) ** 2)
    top = mid - lips[0] * (1 - a ** 2) ** .7 * (1 - bow * np.exp(-(u / .13) ** 2) + .4 * bow * np.exp(-((a - .3) / .16) ** 2))
    low = mid + lips[1] * (1 - a ** 2) ** .75
    t = np.clip((y - top) / np.maximum(mid - top, 1), 0, 1)
    b = np.clip((y - mid) / np.maximum(low - mid, 1), 0, 1)
    U, T, B, L = curve(upper) + 3, curve(teeth[0]) - 3, curve(teeth[1]) + 4, curve(lower) - 3
    sy = np.where(y < mid, U + (T - U) * t, B + (L - B) * b)
    lip = np.stack([map_coordinates(img[..., i], [sy, sx], order=1, mode="nearest") for i in range(3)], -1)
    tone = np.median(lip[(a < .6) & (y > top + 3) & (y < low - 3)], 0)
    lip = gaussian_filter(lip, (1.2, 1.2, 0)) * .6 + tone * .4
    lip *= np.where(y < mid, shade, 1.0)[..., None] * np.array(tint)
    inside = smooth(y, top - 2.5, top + 2.5) * (1 - smooth(y, low - 3.5, low + 2.5)) * (np.abs(u) < 1) * (1 - smooth(a, .86, 1))
    out = out * (1 - .85 * inside[..., None]) + lip * .85 * inside[..., None]
    line = np.exp(-((y - mid) / 2.0) ** 2) * (1 - smooth(np.abs(u), .82, 1.04))
    under = np.exp(-((y - low - 6) / 6) ** 2) * np.clip(1 - np.abs(u) / .6, 0, 1)
    return out * (1 - .45 * line - .13 * under)[..., None]


def draw_features(img, lips=(56, 15, 20), curl=5, tint=(.93, .70, .68), brow=(58, 9, 9), brow_half=(58, 64), brow_dark=.72, blush=.0):
    """Soft brows and a small closed mouth painted on clean skin, in portrait pixels.

    lips: half width, height of the upper and of the lower lip. curl: how far the corners rise. tint: lip colour against the skin.
    brow: height of the inner end above the eye, how far the arch rises over it, half thickness. brow_half: how far a brow reaches from the eye, inwards and outwards.
    """
    h, w = img.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); cx = EYES[:, 0].mean(); d = np.abs(x - cx); e = (EYES[1, 0] - EYES[0, 0]) / 2
    half, up, low = lips; u = (x - cx) / half; a = np.clip(np.abs(u), 0, 1); seam = MOUTH - curl * a ** 2
    top = seam - up * (1 - a ** 2) ** .8 * (1 - .22 * np.exp(-(u / .16) ** 2)); bottom = seam + low * (1 - a ** 2) ** .8
    k = smooth(y, top - 3, top + 3) * (1 - smooth(y, bottom - 5, bottom + 4)) * (1 - smooth(np.abs(u), .86, 1.02))
    shade = np.where(y < seam, .92, 1.0 + .07 * np.exp(-((y - seam - low * .5) / (low * .25)) ** 2 - (u / .45) ** 2))
    img = img * (1 - k[..., None] * (1 - np.array(tint) * shade[..., None]))
    line = np.exp(-((y - seam) / 1.9) ** 2) * (1 - smooth(np.abs(u), .84, 1.06)); under = np.exp(-((y - bottom - 7) / 6) ** 2) * np.clip(1 - np.abs(u) / .6, 0, 1)
    img = img * (1 - line[..., None] * np.array([.40, .52, .52]) - .06 * under[..., None])
    t = (d - e + brow_half[0]) / sum(brow_half); q = np.clip(t, 0, 1); mid = EYES[0, 1] - brow[0] - brow[1] * np.sin(np.pi * q ** .85 * .82) + 1.5 * q
    thick = brow[2] * (.80 + .45 * np.sin(np.pi * np.clip(q + .12, 0, 1))) * (1 - .55 * q ** 3)
    rng = np.random.default_rng(3); hairs = gaussian_filter(rng.normal(size=(h, w)).astype(np.float32), (.8, 3)); hairs /= hairs.std()
    k = np.exp(-(np.abs(y - mid) / thick) ** 2.6) * smooth(t, -.06, .14) * (1 - smooth(t, .90, 1.05)) * brow_dark * np.clip(1 + .14 * hairs, .5, 1.2)
    img = img * (1 - np.clip(k, 0, 1)[..., None]) + np.array([.17, .115, .085]) * np.clip(k, 0, 1)[..., None]
    red = blush * np.exp(-((d - e * 1.12) / 50) ** 2 - ((y - EYES[0, 1] - 100) / 38) ** 2)
    return img * (1 - red[..., None] * np.array([0, .22, .20]))


def close_eyes(img):
    """Replace the drawn eyes with lid skin: the model has its own eyes, and lids that blink."""
    y, x = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    out = img.copy()
    for cx, sg in zip(EYES[:, 0], (-1, 1)):
        m = 1 - smooth(np.hypot((x - cx + sg * -4) / 72, (y - 477 - sg * (cx - x) * .10) / 30), .86, 1.12)
        lid = np.median(img[LID[0]:LID[1], int(cx) - 25:int(cx) + 25], (0, 1))
        bag = np.median(img[512:522, int(cx) - 25:int(cx) + 25], (0, 1))
        t = smooth(y, 470, 505)[..., None]
        out = out * (1 - m[..., None]) + (lid * (1 - t) + bag * t) * m[..., None]
    return out


def visible(P, cover, k):
    """1 where a texel is the frontmost surface seen from the front (not lids' insides or the mouth)."""
    cell = 2.5 * k
    ij = np.floor((P[..., :2] - P[..., :2].min((0, 1))) / cell).astype(int)
    m = cover > 0
    top = np.full(ij[m].max(0) + 1, -1e9, np.float32)
    np.maximum.at(top, (ij[m][:, 0], ij[m][:, 1]), P[..., 2][m])
    d = np.where(m, top[np.minimum(ij[..., 0], top.shape[0] - 1), np.minimum(ij[..., 1], top.shape[1] - 1)] - P[..., 2], 9)
    return 1 - smooth(gaussian_filter(d.clip(0, .5), .7), .06, .14)


def raster(w, h, uv, faces, *attrs):
    """Interpolate vertex attributes over UV space (plain barycentric fill)."""
    out = [np.zeros((h, w, a.shape[1]), np.float32) for a in attrs]
    cov = np.zeros((h, w), np.float32)
    for vi, ti in faces:
        for k in range(1, len(vi) - 1):
            t = [0, k, k + 1]
            p = uv[[ti[i] for i in t]] * [w, -h] + [0, h]
            v = [vi[i] for i in t]
            x0, y0 = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0)
            x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + 2, [w, h])
            d = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
            if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            a = ((p[1, 1] - p[2, 1]) * (gx - p[2, 0]) + (p[2, 0] - p[1, 0]) * (gy - p[2, 1])) / d
            b = ((p[2, 1] - p[0, 1]) * (gx - p[2, 0]) + (p[0, 0] - p[2, 0]) * (gy - p[2, 1])) / d
            c = 1 - a - b
            lo = np.minimum(np.minimum(a, b), c)              # bleed only into empty texels
            m = (lo >= 0) | ((lo > -.08) & (cov[y0:y1, x0:x1] == 0))
            for o, at in zip(out, attrs):
                o[y0:y1, x0:x1][m] = a[m, None] * at[v[0]] + b[m, None] * at[v[1]] + c[m, None] * at[v[2]]
            cov[y0:y1, x0:x1][m] = 1
    return (*out, cov)
