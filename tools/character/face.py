"""Fit the head to the front portrait on the reference sheet and paint it on."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates

# Portrait landmarks in sheet pixels are CROP + p / ZOOM, with p listed below.
CROP, ZOOM = np.array([2380.0, 280.0]), 750 / 180
EYES = np.array([[262.0, 476.0], [482.0, 476.0]])      # iris centres
# (mesh position in decimetres relative to the eye midpoint, portrait position)
LANDMARKS = [
    ((-.434, .008), (207, 480)), ((-.189, -.023), (311, 491)), ((.434, .008), (543, 480)), ((.189, -.023), (432, 491)),
    ((-.314, .053), (262, 455)), ((.314, .053), (482, 455)), ((-.314, -.034), (262, 499)), ((.314, -.034), (482, 499)),
    ((-.159, -.408), (303, 603)), ((.159, -.408), (438, 603)), ((0, -.453), (371, 628)),
    ((-.208, -.710), (284, 708)), ((.208, -.710), (457, 708)), ((0, -.612), (371, 672)), ((0, -.710), (371, 705)),
    ((0, -.831), (371, 754)), ((0, -1.114), (371, 862)),
    ((-.616, -.710), (165, 700)), ((.616, -.710), (580, 700)), ((-.49, -.937), (235, 788)), ((.49, -.937), (512, 788)),
    ((-.665, -.408), (147, 600)), ((.665, -.408), (598, 600)), ((-.65, 0), (142, 476)), ((.65, 0), (603, 476)),
]
# Area of the portrait that is clean skin and features: no hair, ears or jaw outline.
FACE = [(205, 385), (262, 368), (292, 268), (400, 256), (500, 262), (540, 330), (562, 372), (588, 470), (586, 580), (565, 680),
        (520, 762), (430, 836), (372, 846), (312, 836), (222, 755), (180, 680), (162, 580), (158, 470), (172, 400)]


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
        hard = np.asarray(m) / 255
        blur = lambda a: gaussian_filter(a * hard, 42) / np.maximum(gaussian_filter(hard, 42), .02)
        low = np.stack([blur(self.img[..., i]) for i in range(3)], -1)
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

    def paint(self, skin, pos, nrm, uv, faces):
        """Bake the portrait into the skin texture. Returns image and the skin tint."""
        h, w = skin.shape[:2]
        P, N, C = raster(w, h, uv, faces, pos, nrm)
        q = self.to_img(P[..., :2])
        sm = lambda a: map_coordinates(a, [q[..., 1], q[..., 0]], order=1, mode="nearest")
        a = sm(self.mask) * C * smooth(N[..., 2], .22, .5) * (P[..., 2] > self.mid[2] - .8)
        col = np.stack([sm(self.img[..., i]) for i in range(3)], -1)
        # pull the painted skin tone everywhere, so face, neck and arms agree
        m = a > .5
        tone = np.median(col[m], 0) / np.median(skin[m], 0)
        low = gaussian_filter(skin, (40, 40, 0))
        ref = np.median(skin[m], 0)
        head = smooth(P[..., 1], self.mid[1] - 2.2, self.mid[1] - 1.8)[..., None] * C[..., None]
        out = np.clip(skin * (ref / np.maximum(low, .05)) ** (.6 * head) * tone, 0, 1)
        out = out * (1 - a[..., None]) + col * a[..., None]
        return np.clip(out, 0, 1), tone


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
