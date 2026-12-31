"""Skin for the close-up copy: the approved face, redrawn at five times the sharpness."""
import cv2
import numpy as np
from PIL import Image


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)


def wide(a, s):
    """A big blur, on a small copy."""
    k = 8; h, w = a.shape[:2]; return cv2.resize(blur(cv2.resize(a, (w // k, h // k), interpolation=cv2.INTER_AREA), s / k), (w, h), interpolation=cv2.INTER_LINEAR)


def noise(rng, shape, s):
    """Even noise with grains of about `s` pixels, spread 1."""
    k = max(1, int(s / 2)); h, w = shape; n = cv2.resize(blur(rng.normal(size=(h // k + 2, w // k + 2)).astype(np.float32), max(s / k, .6)), (w, h), interpolation=cv2.INTER_CUBIC); return n / n.std()


def cells(rng, shape, step):
    """Distance to the nearest and second nearest of scattered points, in steps: skin is a net of fine lines with pores where they meet."""
    h, w = shape; H, W = h // step + 1, w // step + 1; px, py = (rng.uniform(.12, .88, (2, H, W)) + np.stack(np.meshgrid(np.arange(W), np.arange(H)))) * step
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); d1 = np.full(shape, 1e9, np.float32); d2 = d1.copy(); gy, gx = np.mgrid[0:h, 0:w] // step
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            a, b = np.clip(gy + j, 0, H - 1), np.clip(gx + i, 0, W - 1); d = np.hypot(x - px[a, b], y - py[a, b]).astype(np.float32); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return d1 / step, d2 / step


def strokes(shape, lines, dark=1.):
    """Hairs: [(points, half width, strength)], thin at the tip. Returns how much hair covers each pixel."""
    a = np.zeros(shape, np.float32); one = np.zeros(shape, np.uint8)
    for pts, w, k in lines:
        n = len(pts); lo = np.floor(pts.min(0) - 6).astype(int).clip(0); hi = np.ceil(pts.max(0) + 6).astype(int); hi = np.minimum(hi, [shape[1], shape[0]])
        if (hi - lo < 2).any(): continue
        big = np.zeros(((hi - lo)[1] * 2, (hi - lo)[0] * 2), np.uint8); q = (pts - lo) * 2 * 8
        for i in range(n - 1): cv2.line(big, tuple(q[i].astype(int)), tuple(q[i + 1].astype(int)), int(255 * min(1, 1.25 - i / n)), max(1, int(round(w * 4 * (1 - (i / n) ** 2)))), cv2.LINE_AA, 3)
        s = cv2.resize(big, tuple((hi - lo).tolist()), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * k; v = a[lo[1]:hi[1], lo[0]:hi[0]]; v[:] = 1 - (1 - v) * (1 - s)
    return a


def creases(side):
    """Lines that show only while the face moves: forehead (raised brows); frown, crow's feet and cheeks (see `CREASE` in src/materials.js)."""
    k = side / 4096; out = []; rng = np.random.default_rng(9)
    def line(a, pts, w):
        t = np.linspace(0, 1, len(pts)); q = np.linspace(0, 1, 60); p = np.stack([np.interp(q, t, np.float32(pts)[:, j]) for j in (0, 1)], 1); p[1:-1] = (p[:-2] + p[1:-1] * 2 + p[2:]) / 4
        for i in range(59): one = np.zeros((side // 4, side // 4), np.float32); e = np.sin(np.pi * (i + .5) / 59) ** .6; c = (p[i] + p[i + 1]) / 2 * k / 4; r = max(w * k / 4, 1.); lo = np.maximum((c - 4 * r).astype(int), 0); hi = (c + 4 * r).astype(int) + 2; y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]; d = p[i + 1] - p[i]; d /= np.linalg.norm(d) + 1e-6; off = (x - c[0]) * -d[1] + (y - c[1]) * d[0]; along = (x - c[0]) * d[0] + (y - c[1]) * d[1]; v = e * np.exp(-(off / r) ** 2) * (np.abs(along) < np.linalg.norm(p[i + 1] - p[i]) * k / 4 + 1); a[lo[1]:hi[1], lo[0]:hi[0]] = np.maximum(a[lo[1]:hi[1], lo[0]:hi[0]], v[:a.shape[0] - lo[1], :a.shape[1] - lo[0]])
    a = np.zeros((side // 4, side // 4), np.float32)
    for x, half in ((520, 330), (575, 400), (628, 370)): line(a, [(x + rng.normal(0, 7) - 16 * abs(t) ** 2, 2048 + t * half) for t in np.linspace(-1, 1, 9)], 11)
    out.append(a); a = np.zeros_like(a)
    for s in (1, -1):
        line(a, [(690, 2048 + s * 52), (745, 2048 + s * 44), (805, 2048 + s * 50)], 12)
        for dx in (-46, -4, 42): line(a, [(880 + dx * .35, 2048 + s * 402), (880 + dx, 2048 + s * 492)], 8)
        line(a, [(1190, 2048 + s * 138), (1290, 2048 + s * 205), (1400, 2048 + s * 262), (1520, 2048 + s * 292)], 34)
    out.append(a); return [cv2.resize(blur(a, 1.1), (side, side), interpolation=cv2.INTER_LINEAR) for a in out]


def plain(skin, X, Y, Z, on, head, brow, who):
    """Take what a pen drew off somebody's skin: a beard, folds, shaded lids. Returns the bare skin, how thick the beard was, and the folds, to be made again as relief."""
    ax = np.abs(X); lum = skin.mean(-1); face = head * smooth(Z, .0, .04); away = 1 - smooth(blur(brow.astype(np.float32), 8), .02, .2)
    beard = np.zeros_like(lum)
    if who["beard"]:
        fuzz = np.sqrt(blur((lum - blur(lum, 5)) ** 2, 14)); beard = smooth(blur(fuzz, 16), .018, .042) * head * (1 - smooth(Y, np.where(ax < .045, 1.566, 1.585), np.where(ax < .045, 1.572, 1.60))) * (Y > 1.40)
        lips = np.exp(-(ax / .028) ** 6 - ((Y - 1.549) / .0125) ** 6); beard *= 1 - lips
        row, col = np.mgrid[0:lum.shape[0], 0:lum.shape[1]].astype(np.float32) * 4096 / lum.shape[0]; edge = np.interp(np.abs(row - 2048), [500, 850], [1900, 1690]).astype(np.float32); neck = smooth(col, edge - 60, edge) * head; beard *= 1 - neck; red = skin[..., 0] / np.maximum(skin[..., 1], .05); red = np.abs(red - np.median(red[::8, ::8][(face * on * (Z > .08))[::8, ::8] > .5])) < .16
        k = np.maximum(smooth(blur(cv2.dilate(beard, np.ones((25, 25))), 12), .01, .12), neck) * (1 - lips); bare = (1 - k) * on * (1 - brow) * red * head * (1 - np.exp(-(ax / .036) ** 6 - ((Y - 1.552) / .022) ** 6)); m = wide(bare, 200) + 1e-4; far = wide(skin * bare[..., None], 200) / m[..., None]; keep = blur(skin, 26) / np.maximum(blur(skin, 26).mean(-1, keepdims=True), .05)
        far = far * (1 + .5 * (np.clip(wide(lum, 60) / np.maximum(far.mean(-1), .05), .75, 1.05) - 1))[..., None]; skin = skin * (1 - k[..., None]) + far * k[..., None]; lum = skin.mean(-1)
        fuzz = smooth(blur(fuzz, 16), .012, .03) * (1 - head) * (Y > 1.36) * on; fuzz = np.maximum(smooth(blur(cv2.dilate(fuzz, np.ones((41, 41))), 20), .01, .15), 0) * (1 - head); usual = np.median(skin[::8, ::8][(face * on)[::8, ::8] > .5], 0)
        ok = (np.abs(skin / usual - 1) < .22).all(-1) * (1 - fuzz) * on * (1 - head); m = wide(ok, 120) + 1e-4; far = (wide(skin * ok[..., None], 120) + usual * 1e-3) / (m + 1e-3)[..., None]; skin = skin * (1 - fuzz[..., None]) + far * fuzz[..., None]; lum = skin.mean(-1)      # the end of the beard on the pieces of the neck
    # the dark line where the lids meet the eye, the nostrils and the lips stay as they are
    rim = np.exp(-(((ax - .032) / .0165) ** 2 + ((Y - 1.6165) / .0085) ** 2) ** 2); hole = np.exp(-((ax - .008) / .0095) ** 4 - ((Y - 1.577) / .006) ** 4); lips = np.exp(-(ax / .029) ** 6 - ((Y - (1.549 if who["beard"] else 1.551)) / (.0125 if who["beard"] else .0165)) ** 6)
    keep = np.clip(np.maximum(np.maximum(rim, hole), lips), 0, 1) * smooth(Z, .02, .05)
    ground = wide(np.where(brow > .2, wide(lum, 60), lum), 70); line = np.clip(1 - blur(lum, 1.5) / np.maximum(ground, .05), 0, .5) * face * away * (1 - keep)
    glow = np.clip(blur(lum, 3) / np.maximum(ground, .05) - 1, 0, .5) * face * (1 - keep)                      # and the light the pen left beside it
    tone = wide(skin, 45) / np.maximum(wide(lum, 45), .05)[..., None]; near = np.clip(line * 9, 0, 1)[..., None]; skin = skin * (1 - near) + tone * lum[..., None] * near
    skin = skin * ((1 - line * .3) / np.maximum(1 - line, .3) / (1 + .7 * glow))[..., None]
    even = face * away * (1 - keep) * (1 - smooth(beard, 0, .1)); w = even * on; far = wide(skin * w[..., None], 240) / (wide(w, 240) + 1e-3)[..., None]; near = wide(skin * w[..., None], 26) / (wide(w, 26) + 1e-3)[..., None]
    skin = skin * np.clip(far / np.maximum(near, .05), .8, 1.35) ** (.65 * blur(even * (wide(w, 26) > .2), 14))[..., None]      # broad smudges of shade
    if who["cover"]:                                         # where the scarf begins the first picture shows shaved hair
        k = np.maximum(smooth(ax, .064, .072), smooth(Y, 1.690, 1.705)) * head; m = wide((1 - k) * on * face, 90) + 1e-3; far = wide(skin * ((1 - k) * on * face)[..., None], 90) / m[..., None]; k = (k * smooth(m, .002, .02))[..., None]; skin = skin * (1 - k) + far * k; line = line * (1 - k[..., 0])
    return skin, beard, line


def scarred(X, Y, line, wide_, rng):
    """An old cut along `line` ([x, y] in metres on the main character's face): how much of a spot is scar, and how much is its edge."""
    p = np.float32(line); best = np.full(X.shape, 1., np.float32); along = np.zeros(X.shape, np.float32); n = len(p) - 1
    for i in range(n):
        d = p[i + 1] - p[i]; t = np.clip(((X - p[i, 0]) * d[0] + (Y - p[i, 1]) * d[1]) / (d @ d), 0, 1); r = np.hypot(X - p[i, 0] - t * d[0], Y - p[i, 1] - t * d[1])
        near = r < best; best = np.where(near, r, best); along = np.where(near, (i + t) / n, along)
    w = wide_ * (.25 + .75 * np.sin(np.pi * np.clip(along, .02, .98)) ** .7) * (1 + .22 * noise(rng, X.shape, 26)); r = best / np.maximum(w, 1e-5)
    return np.exp(-r ** 4), np.exp(-((r - 1.45) / .5) ** 2)


def paint(old, R, hit, side, who=None):
    """who: None for the main character, else what `nyata.know` found out about this person."""
    rng = np.random.default_rng(3); up = lambda a: cv2.resize(a, (side, side), interpolation=cv2.INTER_LINEAR)
    uv = up(R[..., :2]) * old.shape[0] - .5; skin = cv2.remap(old, uv[..., 0], uv[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
    X, Y, Z = (up(R[..., k]) for k in (2, 3, 4)); hand, tip = np.clip(up(R[..., 8]), 0, 1), np.clip(up(R[..., 9]), 0, 1); on = up(hit.astype(np.float32)); ax = np.abs(X); shape = X.shape
    head = np.zeros(shape, np.float32); head[:, :2100] = 1; face = head * smooth(Z, .02, .06) * smooth(Y, 1.50, 1.53)
    first = skin.copy(); lum = skin.mean(-1); spot = lambda x, y, rx, ry: np.exp(-((ax - x) / rx) ** 2 - ((Y - y) / ry) ** 2) * head * smooth(Z, .03, .06)
    # --- take the drawn hair off the skin
    brow = head * (ax > .008) * (ax < .064) * (Y > 1.638) * (Y < 1.668) * (Z > .09); brow_ink = smooth(.55 - lum, 0, .2) * brow
    part = cv2.connectedComponents(cv2.dilate((brow_ink > .4).astype(np.uint8), np.ones((9, 9))))[1]; size = np.bincount(part.ravel()); size[0] = 0; brow_ink = brow_ink * (cv2.dilate(np.isin(part, np.argsort(size)[-2:]).astype(np.uint8), np.ones((15, 15))) > 0)
    if who and "made_up" in who:                             # painted brows: far darker than the shadow on the lids. A few hairs of the person's own lie under them
        over = cv2.remap(who["made_up"], uv[..., 0], uv[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32).mean(-1) / 255; brow_ink = smooth(.40 - over / np.maximum(lum, .05), 0, .10) * head * (ax > .008) * (ax < .064) * (Y > 1.630) * (Y < 1.672) * (Z > .09)
    brow = np.maximum(smooth(blur(brow_ink.astype(np.float32), 10), .01, .1), 0)
    shaven, folds = None, None
    if who:
        skin, shaven, folds = plain(skin, X, Y, Z, on, head, brow_ink, who); lum = skin.mean(-1)
    around = head * (Z > .04) * (ax < .052) * (Y > 1.53) * (Y < 1.637)               # eyes, nose and lips
    root = smooth(.45 - lum, 0, .12) * head * (1 - brow) * (1 - around) * (Y > 1.5)
    if who: root = up(R[..., 10]) * on * smooth(Y, 1.50, 1.52) * (1 - smooth(ax, .072, .077) * (1 - smooth(Y, 1.640, 1.650)))       # under long hair the skin is dark
    drawn = root; root = root * (blur(cv2.morphologyEx(cv2.morphologyEx((root > .5).astype(np.float32), cv2.MORPH_CLOSE, np.ones((31, 31))), cv2.MORPH_OPEN, np.ones((61, 61))), 12) > .08)      # no loose specks on the temples
    clean = 1 - np.maximum(smooth(cv2.dilate(np.maximum(brow_ink, drawn), np.ones((25, 25))), .05, .3), around * smooth(.5 - lum, 0, .1)); clean *= (on > .5)
    m = wide(clean, 60) + 1e-3; far = wide(skin * clean[..., None], 60) / m[..., None]; m2 = wide(clean, 260) + 1e-4; far = np.where(m[..., None] > .06, far, wide(skin * clean[..., None], 260) / m2[..., None])
    k = smooth(cv2.dilate(np.maximum(brow_ink, drawn), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), .04, .3); k = blur(k, 5)[..., None]; skin = skin * (1 - k) + far * k
    # --- light and shade painted into the picture are not skin: the lamps make those
    l = blur(skin, 3).mean(-1); base = wide(l, 90); r = l / np.maximum(base, .05); flat = np.where(r > 1, 1 + (r - 1) * .30, np.where(r > .8, 1 - (1 - r) * .75, r + .05)); lips_y = smooth(Y, 1.531, 1.537) * (1 - smooth(Y, 1.566, 1.571)) * (ax < .031) * face
    red = skin[..., 0] / np.maximum(skin[..., 1], .05); usual = np.median(red[::8, ::8][(face * on)[::8, ::8] > .5]) - 1.275 if who else 0; lip = blur((smooth(red - usual, 1.30, 1.42) * lips_y).astype(np.float32), 5)
    corner = lips_y * smooth(ax, .017, .021) * smooth(.62 - lum, 0, .2)                 # black corners of the drawn mouth
    ck = blur(cv2.dilate(corner.astype(np.float32), np.ones((9, 9))), 5)[..., None] * .8
    skin = skin * (1 + face * (flat / np.maximum(r, .05) - 1) * (1 - lip * .6))[..., None]; skin = skin * (1 - ck) + np.float32([.56, .36, .30]) * ck
    row, col = np.mgrid[0:side, 0:side].astype(np.float32) * (4096 / side); seam = np.hypot((col - 1517) / 44, (row - 2052) / 205); skin = skin * (1 - .72 * (1 - smooth(seam, .55, 1.05)))[..., None]      # the inner side of the lips is in the dark
    moss = spot(0, 1.574, .020, .008); skin *= np.exp(moss[..., None] * np.float32([.10, .02, .03]))      # the drawing's shade under the nose is green
    # --- living skin: blood, freckles, a hint of beard
    warm = .55 * spot(0, 1.590, .016, .014) + .50 * spot(.040, 1.583, .020, .017) + .25 * spot(0, 1.518, .02, .01) + .5 * head * smooth(ax, .078, .086) * (Y > 1.56) + .5 * tip
    blood = warm + .16 * noise(rng, shape, 70) * head + .10 * noise(rng, shape, 22) + .05 * noise(rng, shape, 7) + .15 * hand * noise(rng, shape, 45); skin *= np.exp(blood[..., None] * np.float32([.008, -.022, -.023]))
    skin *= np.exp(-(.34 * spot(.034, 1.606, .018, .007))[..., None] * np.float32([.10, .13, .07]))                    # thin skin under the eyes
    if who:                                                                               # years: darker lids, uneven colour, a few spots of the sun
        skin *= np.exp(-(who['age'] * .30 * (spot(.034, 1.604, .020, .009) + .7 * spot(.030, 1.632, .020, .007)))[..., None] * np.float32([.12, .20, .20]))
        spots = np.zeros(shape, np.float32)
        for _ in range(int(who['age'] * 26)): x, y = rng.uniform(-.068, .068), rng.uniform(1.565, 1.615) if rng.random() < .7 else rng.uniform(1.67, 1.70); spots += rng.uniform(.3, 1) * np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / rng.uniform(.0007, .0019) ** 2) ** 1.5)
        skin *= np.exp(-(np.clip(spots, 0, 1) * face * .5)[..., None] * np.float32([.10, .19, .24]))
        blood_age = who['age'] * .8 * noise(rng, shape, 55) * head; skin *= np.exp(blood_age[..., None] * np.float32([.008, -.016, -.016]))
    beard = (spot(0, 1.5735, .026, .006) * .3 + spot(0, 1.512, .034, .018) * .7 + .4 * spot(.045, 1.535, .02, .025)) * (1 - lip) * (0 if who and (who['woman'] or who['beard']) else 1); skin *= np.exp(-beard[..., None] * np.float32([.034, .034, .026]))
    skin *= (1 + .013 * noise(rng, shape, 3) + .012 * noise(rng, shape, 12))[..., None]
    look = (clean > .9) * face > .5; skin *= (first[look].mean(0) / skin[look].mean(0) * 1.03)      # as light as the face he approved
    d1, d2 = cells(rng, shape, 15); pore = np.exp(-(d1 / .16) ** 2); net = np.exp(-((d2 - d1) / .13) ** 2)
    oily = np.clip(spot(0, 1.59, .02, .022) + .75 * spot(.028, 1.585, .018, .018) + .5 * spot(0, 1.675, .045, .018) + .4 * spot(0, 1.515, .02, .012), 0, 1)
    skin *= (1 - (.035 + .10 * oily) * pore * face * (1 - lip))[..., None]
    if who and who['beard']:                                                              # days old: roots under the skin, then every hair by itself
        thick = shaven * (1 - lip); skin *= np.exp(-(thick * (.30 + .06 * noise(rng, shape, 18)))[..., None] * np.float32([1.05, 1.0, .85])); s2 = np.argwhere(thick[::3, ::3] > .1) * 3; s2 = s2[rng.random(len(s2)) < .16]; hairs = []
        for y, x in s2:
            if rng.random() > thick[y, x]: continue
            a = np.pi + rng.normal(0, .55) - np.clip((y - 2048) / 900, -1, 1) * .5; L = rng.uniform(4, 10); s = np.linspace(0, 1, 4); ang = a + rng.normal(0, .3) * s; hairs.append((np.stack([x + np.cumsum(np.cos(ang)) * L / 4, y + np.cumsum(np.sin(ang)) * L / 4], 1).astype(np.float32), rng.uniform(.5, .8), rng.uniform(.45, .95)))
        whisker = strokes(shape, hairs); skin = skin * (1 - whisker[..., None]) + np.float32([.10, .085, .08]) * whisker[..., None]
    lines = []; dots = np.argwhere(beard[::4, ::4] > .25) * 4                              # stubble too short to feel
    for y, x in dots[rng.random(len(dots)) < .008]: a = rng.normal(0, .5); lines.append((np.float32([[x, y], [x + 5 * np.cos(a), y + 5 * np.sin(a)]]), .55, .22 * min(1, beard[y, x])))
    skin *= 1 - strokes(shape, lines)[..., None] * .8
    for x, y, s in ((.0335, 1.5705, 5.5), (-.047, 1.602, 4), (-.018, 1.523, 3.5)) if not who else who['moles']: skin *= 1 - (.5 * np.exp(-((np.hypot((X - x) * 16500, (Y - y) * 16500) / s) ** 2)) * face)[..., None] * np.float32([.7, 1, 1])
    cut = rim = np.zeros(shape, np.float32)
    for line, w in (who or {}).get('scars', ()):                                          # healed skin is pale, pink, smooth and a little sunken
        c, e = scarred(X, Y, line, w, np.random.default_rng(11)); cut = np.maximum(cut, c * face); rim = np.maximum(rim, e * face)
    if cut.any(): skin = skin * (1 - .75 * cut[..., None]) + skin * np.float32([1.16, 1.10, 1.10]) * .75 * cut[..., None]; skin *= np.exp(-rim[..., None] * np.float32([.12, .26, .24]))
    # --- brows, hair by hair. In this picture down the face is right, and his left is down
    dens = blur(brow_ink, 7); lines = []; seeds = np.argwhere(dens[::3, ::3] > .10) * 3; seeds = seeds[rng.random(len(seeds)) < (.17 if not who or not who['woman'] else .30)]; rng.shuffle(seeds)
    thin = np.clip(blur(np.repeat((brow_ink > .5).sum(1).astype(np.float32)[:, None], 3, 1), 12)[:, 1] / 95, .34, 1) if who else np.ones(side)      # a narrow brow has short hairs that lie along it
    rows = np.arange(side); mass = dens.sum(1); mid_x = (dens * np.arange(side)).sum(1) / np.maximum(mass, 1e-3); mid_x = np.where(mass > 8, mid_x, np.nan); lean = np.zeros(side)      # which way the drawn brow runs
    for lo, hi in ((0, side // 2), (side // 2, side)):
        ok = np.where(np.isfinite(mid_x[lo:hi]))[0] + lo; lean[lo:hi] = -np.polyval(np.polyder(np.polyfit(ok, mid_x[ok], 3)), np.clip(rows[lo:hi], ok[0], ok[-1])) * (1 if lo else -1)
    for y, x in seeds:
        out = 1 if X[y, x] > 0 else -1; t = np.clip((abs(X[y, x]) - .012) / .046, 0, 1)
        if rng.random() > smooth(dens[y, x], .2, .7) * (smooth(t, -.16, .22) if thin[y] > .8 else 1): continue      # sparse at the nose, as in the drawing
        low = (dens[y, min(x + 22, side - 1)] < dens[y, max(x - 22, 0)]) * 1.
        a = np.interp(t, [0, .2, .55, 1], [.62, .30, .08, .0]) * thin[y] + np.clip(np.arctan(lean[y]), -.6, .6) + .20 * (low - .5) + rng.normal(0, .10); L = np.interp(t, [0, .3, .8, 1], [30, 58, 54, 34]) * rng.uniform(.65, 1.15) * thin[y] ** .6; bend = rng.normal(-.12, .12)
        s = np.linspace(0, 1, 7); ang = a + bend * s; p = np.stack([x - np.cumsum(np.sin(ang)) * L / 7, y + out * np.cumsum(np.cos(ang)) * L / 7], 1); lines.append((p.astype(np.float32), rng.uniform(.45, .85), rng.uniform(.5, .95)))
    brows = strokes(shape, lines); shade = blur(brow_ink, 5) * .5
    skin = skin * (1 - shade[..., None]) + np.float32([.24, .17, .13]) * shade[..., None]; tone = np.float32([.075, .058, .050]); skin = skin * (1 - brows[..., None]) + tone * brows[..., None]
    # --- roots of the hair: a soft edge of single hairs, not a mask
    full = wide(cv2.morphologyEx(root.astype(np.float32), cv2.MORPH_CLOSE, np.ones((41, 41))), 38) * head; full = smooth(full + .05 * noise(rng, shape, 40) * (full > .02), .22, 1.0)
    seeds = np.argwhere((full[::6, ::6] > .10) & (full[::6, ::6] < .97)) * 6; seeds = seeds[rng.random(len(seeds)) < 1.]; lines = []
    for y, x in seeds:
        if rng.random() > .05 + 1.8 * full[y, x]: continue
        side_ = np.clip((y - 2048) / 1000, -1, 1); a = (np.pi - side_ * .55 if abs(y - 2048) < 900 else -np.sign(side_) * 2.0) + rng.normal(0, .22); L = rng.uniform(35, 90) * (.55 if who else 1); s = np.linspace(0, 1, 6); ang = a + rng.normal(0, .25) * s
        lines.append((np.stack([x + np.cos(ang) * L * s, y + np.sin(ang) * L * s], 1).astype(np.float32), rng.uniform(.4, .75), rng.uniform(.3, .75)))
    fine = strokes(shape, lines); cover = np.maximum(smooth(full, .30, .95) * .95, fine); skin = skin * (1 - cover[..., None]) + tone * 1.15 * cover[..., None]
    # --- relief, in pixels of height
    around_y = noise(rng, (side, side), 3); crease = cv2.GaussianBlur(rng.normal(size=shape).astype(np.float32), (0, 0), sigmaX=26, sigmaY=2.6); crease /= crease.std(); del around_y
    bare = (1 - lip) * (1 - full); h = -(1.0 + 1.9 * oily) * pore * face * bare - .42 * net * (face * bare + .55 * (1 - head)) + .20 * noise(rng, shape, 6) * bare + .5 * noise(rng, shape, 28) * bare * .5
    h += lip * (1.15 * crease + .35 * noise(rng, shape, 5)) + brows * .9 + fine * .7
    if who:
        up_, other = creases(side); h -= (who['age'] * (8.0 * up_ + 3.5 * other) + 15 * blur(folds, 4) * (.6 + .6 * who['age'])) * (1 - full) * (1 - smooth(blur(brow_ink, 12), .02, .2))
        if who['beard']: h += whisker * .9
        h = h * (1 - .8 * cut) - 9 * blur(cut, 5) + 3.5 * blur(rim, 4)
    old_l = blur(skin, 2.).mean(-1); h += np.clip(old_l - blur(old_l, 14), -.05, .05) * 34 * (hand + (0 if who else .10) * (1 - hand) * (1 - beard)) * (1 - full) * (1 - smooth(blur(brow_ink, 12), .02, .2))
    h = blur(h.astype(np.float32), .8); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=1 / 8); n = np.dstack([-gx * .42, gy * .42, np.ones_like(h)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    rough = .56 - .15 * oily - .16 * lip + .05 * noise(rng, shape, 9) * bare + .10 * pore * face + .12 * net * .5 + .05 * lip * crease - .10 * spot(.034, 1.617, .02, .004) + .25 * np.maximum(full, brows * .6); rough += .10 * (1 - smooth(Y, 1.50, 1.53)) * (1 - hand); rough -= .14 * cut; rough = np.clip(rough, .24, .95)
    pic = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); small = cv2.resize(np.dstack([np.ones_like(rough), rough, lip]), (side // 2, side // 2), interpolation=cv2.INTER_AREA); up_, other = creases(side) if not who else (up_, other); small[..., 0], small[..., 2] = (cv2.resize(a, (side // 2, side // 2), interpolation=cv2.INTER_AREA) for a in (up_, other))
    if who and "made_up" in who:                             # stage make-up: what it does to the plain skin, on top of pores and hairs
        full_, none = (blur(cv2.remap(a, uv[..., 0], uv[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255, 1.2) for a in (who["made_up"], old)); skin = skin * np.clip(full_ / np.maximum(none, .03), .05, 1.6)
        m_ = blur((np.exp(-(ax / .034) ** 8 - ((Y - 1.549) / .017) ** 8) * (Z > .06) * smooth(np.abs(full_ - none).max(-1), .02, .08)).astype(np.float32), 2)[..., None]; skin = skin * (1 - m_) + full_ * np.clip(skin / np.maximum(blur(skin, 9), .03), .75, 1.3).mean(-1, keepdims=True) * m_      # the lips are covered: the paint's colour, the skin's lines
        small[..., 1] += .13 * cv2.resize(face * (1 - lip), (side // 2, side // 2), interpolation=cv2.INTER_AREA)      # powder takes the shine off
    return pic(skin), pic(n * .5 + .5), pic(small)
