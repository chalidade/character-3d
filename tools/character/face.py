"""Fit the head to the front portrait on the reference sheet and paint it on."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, grey_closing, map_coordinates

# Portrait landmarks in sheet pixels are CROP + p / ZOOM, with p listed below.
CROP, ZOOM = np.array([2380.0, 280.0]), 750 / 180
EYES = np.array([[262.0, 476.0], [482.0, 476.0]])      # iris centres
# (mesh position in decimetres relative to the eye midpoint, portrait position)
LANDMARKS = [
    ((-.434, .008), (207, 480)), ((-.189, -.023), (311, 491)), ((.434, .008), (543, 480)), ((.189, -.023), (432, 491)),
    ((-.314, .053), (262, 455)), ((.314, .053), (482, 455)), ((-.314, -.034), (262, 499)), ((.314, -.034), (482, 499)),
    ((-.159, -.408), (303, 603)), ((.159, -.408), (438, 603)), ((0, -.453), (371, 628)),
    ((-.208, -.710), (284, 696)), ((.208, -.710), (457, 696)), ((0, -.612), (371, 672)), ((0, -.710), (371, 693)),
    ((0, -.831), (371, 754)), ((0, -1.114), (371, 862)),
    ((-.665, -.408), (147, 600)), ((.665, -.408), (598, 600)), ((-.65, 0), (142, 476)), ((.65, 0), (603, 476)),
]
# Half-width of the drawn jaw line at heights down the portrait (portrait pixels).
JAW = np.array([(600, 232), (620, 226), (640, 220), (660, 215), (680, 210), (700, 204), (720, 194), (740, 182), (760, 167),
                (780, 149), (800, 130), (820, 114), (840, 100), (855, 92)], float)
INK = .55                                              # how much of the drawn line work is faded out
# Area of the portrait that is clean skin and features: no hair, ears or jaw outline.
FACE = [(205, 385), (262, 368), (292, 268), (400, 256), (500, 262), (540, 330), (562, 372), (580, 470), (572, 580), (545, 680),
        (500, 755), (425, 824), (372, 836), (317, 824), (242, 755), (198, 680), (172, 580), (164, 470), (172, 400)]


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Face:
    def __init__(self, sheet, base, eye_l, eye_r):
        self.mid = (eye_l + eye_r) / 2                    # eye midpoint, base units
        self.k = abs(eye_l[0] - eye_r[0]) / (EYES[1, 0] - EYES[0, 0])
        x0, y0 = CROP.astype(int)
        crop = Image.open(sheet).convert("RGB").crop((x0, y0, x0 + 180, y0 + 230))
        self.img = np.asarray(crop.resize((750, 958), Image.LANCZOS)).astype(np.float32) / 255
        m = Image.new("L", (750, 958))
        ImageDraw.Draw(m).polygon(FACE, fill=255)
        m = m.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(13))
        self.img = close_eyes(remove_ink(self.img))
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
        self.mask = np.clip(np.asarray(m) / 255 * 1.6 - .5, 0, 1)

    def to_base(self, p):
        return np.stack([(p[..., 0] - EYES[:, 0].mean()) * self.k + self.mid[0],
                         (EYES[0, 1] - p[..., 1]) * self.k + self.mid[1]], -1)

    def to_img(self, q):
        return np.stack([(q[..., 0] - self.mid[0]) / self.k + EYES[:, 0].mean(),
                         EYES[0, 1] - (q[..., 1] - self.mid[1]) / self.k], -1)

    def warp(self, base):
        src = np.array([a for a, _ in LANDMARKS]) + self.mid[:2]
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
        a = line * .62
        t = np.maximum(x - a, 0) / (line - a)
        eased = np.where(x > a, a + (line - a) * np.tanh(t), x)
        w = smooth(z, -1.15, -.7) * smooth(y, 5.7, 5.9) * (1 - smooth(y, ys[5], ys[2])) * (x < 1.1)
        base[:, 0] += np.sign(base[:, 0]) * (eased - x) * w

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
        rng = np.random.default_rng(1)
        grain = gaussian_filter(rng.normal(size=a.shape).astype(np.float32), .9)
        col = col * (pores ** .6 * (1 + grain * .035))[..., None]
        out = out * (1 - a[..., None]) + col * a[..., None]
        # lash line, painted along the lid edge so that it travels with the lid
        near = (np.abs(P[..., 1] - self.mid[1]) < .25) & (P[..., 2] > self.mid[2] - .6) & (C > 0)
        d = np.full(a.shape, 9, np.float32)
        d[near] = cKDTree(lash_roots).query(P[near])[0]
        out *= 1 - (.88 * np.exp(-(d / .016) ** 2))[..., None]
        # mouth cavity: everything behind the lips is dark red
        lip = self.to_base(np.array([371., 706.]))
        rx, ry = (P[..., 0] - lip[0]) / .36, (P[..., 1] - lip[1]) / .28
        front = pos[(np.abs(pos[:, 0] - lip[0]) < .03) & (np.abs(pos[:, 1] - lip[1]) < .12), 2].max()
        depth = smooth(front - P[..., 2] - .10 * np.abs(rx) ** 2, .10, .22) * (1 - visible(P, C, self.k)) * (np.hypot(rx, ry) < 1) * (P[..., 2] > front - 1.1) * C
        depth = gaussian_filter(depth, .8)[..., None]
        out = out * (1 - depth) + np.array([.30, .085, .08]) * depth
        return np.clip(out, 0, 1), tone


def remove_ink(img):
    """Fade the thin drawn outlines (nose, cheek hatching) but keep brows, eyes and lips."""
    y, x = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    clean = gaussian_filter(np.stack([grey_closing(img[..., i], (17, 17)) for i in range(3)], -1), (2.5, 2.5, 0))
    keep = np.zeros(img.shape[:2], np.float32)
    for cx in EYES[:, 0]:
        keep = np.maximum(keep, 1 - smooth(np.hypot((x - cx) / 84, (y - 452) / 66), .85, 1.1))
    keep = np.maximum(keep, 1 - smooth(np.hypot((x - 371) / 108, (y - 710) / 56), .85, 1.1))
    for cx in (342, 400):                                         # nostrils stay, softened
        keep = np.maximum(keep, .75 * (1 - smooth(np.hypot((x - cx) / 24, (y - 616) / 13), .7, 1.2)))
    w = INK * (1 - keep)[..., None]
    return img * (1 - w) + clean * w


def close_eyes(img):
    """Replace the drawn eyes with lid skin: the model has its own eyes, and lids that blink."""
    y, x = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    out = img.copy()
    for cx, sg in zip(EYES[:, 0], (-1, 1)):
        m = 1 - smooth(np.hypot((x - cx + sg * -4) / 72, (y - 477 - sg * (cx - x) * .10) / 30), .86, 1.12)
        lid = np.median(img[434:444, int(cx) - 25:int(cx) + 25], (0, 1))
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
