"""Finer hair in the same style: every ribbon of the first model becomes a base and some thin locks that lie over it."""
import cv2
import numpy as np
from PIL import Image
from hair import Strands, unit

U = .1208                                                    # a unit of hair.py on this head, in metres
EYE = 1.629                                                  # height of his eyes


def picture(w=2048, h=1024, columns=8, seed=5):
    """Locks side by side: four broad ones, four thin and airy. Single hairs, darker towards the root, each its own shade."""
    rng = np.random.default_rng(seed); k = 2; a = np.zeros((h * k, w * k), np.uint8); shade = np.zeros((h * k, w * k), np.uint8); cw = w * k / columns; t = np.linspace(0, 1, 24)
    for c in range(columns):
        thin = c >= 4
        for _ in range(95 if thin else 210):
            x, end = rng.uniform(.06, .94), rng.uniform(.62, 1.); gather = .5 + (x - .5) * (1 - (.8 if thin else .62) * t ** 1.5); wave = .012 * np.sin(t * rng.uniform(3, 9) + rng.uniform(0, 6))
            p = np.stack([(c + np.clip(gather + wave, .03, .97)) * cw, t * end * h * k], 1); s = int(np.clip(rng.normal(120, 34), 40, 230)); n = rng.uniform(2.2, 4.2)
            for i in range(23):
                th = max(1, int(round(n * (1 - max(0, t[i] - .55) * 1.8)))); q = tuple((p[i] * 8).astype(int)), tuple((p[i + 1] * 8).astype(int)); cv2.line(a, *q, 255, th, cv2.LINE_AA, 3); cv2.line(shade, *q, s, th, cv2.LINE_AA, 3)
    small = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    alpha, shade = small(a), small(shade) / np.maximum(small(a), .05); v = np.linspace(0, 1, h)[:, None]
    lum = np.where(alpha > .02, shade, .47) * .27 * (.55 + .45 * np.clip(v / .3, 0, 1)); rgb = np.clip(lum[..., None] * [1.0, .93, .86], .02, 1)
    return Image.fromarray((np.dstack([rgb, np.clip(alpha * 1.25, 0, 1)]) * 255).astype(np.uint8))


class Fine(Strands):
    def ribbon(self, a, b, width, lift, flick=0., bow=(0, 0, 0), n=16):
        R = self.rng
        self.lock(a, b, width * .92, lift * .8, flick * .5, bow, n, R.integers(4))
        a, b = unit(a), unit(b); side = unit(np.cross(b - a, a + b) + 1e-9)
        for k in range(4):
            o = R.uniform(-.5, .5) * width; far = R.uniform(.72, 1.06); end = unit(a + (b - a) * far) if far < 1 else b
            self.lock(unit(a + side * o + R.normal(0, .012, 3)), unit(end + side * (o * .8 + R.normal(0, .03))), width * R.uniform(.26, .46), lift + R.uniform(.004, .032), flick + R.uniform(-.012, .035), np.array(bow) + R.normal(0, .018, 3), n, 4 + R.integers(4))

    def lock(self, a, b, width, lift, flick, bow, n, col):
        keep, self.rng = self.rng, One(self.rng, col)
        super().ribbon(a, b, width, lift, flick, bow, n); self.rng = keep


class One:
    """The dice of hair.py, with the picture's column already chosen."""
    def __init__(self, rng, col): self.rng, self.col = rng, col
    def uniform(self, *a): return self.rng.uniform(*a)
    def integers(self, n): return self.col


def build(g, part, pic, head):
    cap = part["HairCap"]; tex = pic("HairCap").astype(np.float32); tex[..., :3] = np.clip(tex[..., :3] * [.62, .57, .52], 0, 255)
    centre = np.array([0, EYE / U + .25, cap.mesh.pos[:, 2].mean() / U])
    st = Fine(cap.mesh.pos / U, centre, seed=2); v, uv, faces = st.style()
    uv = np.array(uv); uv[:, 0] = uv[:, 0] / 2                # hair.py counts four columns, this picture has eight
    cap.finer(3); cap.normal = unit(cap.mesh.pos / U - centre)
    cap.put(g, g.material("HairCap", g.texture(Image.fromarray(tex.astype(np.uint8)), "PNG"), rough=.75, alpha="MASK", cutoff=.4, double=True))
    w = np.zeros((len(v), cap.w.shape[1])); w[:, head] = 1; n = unit(v - centre)
    m = g.material("Hair", g.texture(picture(), "PNG"), rough=.6, alpha="MASK", cutoff=.35, double=True); g.g["materials"][m]["extras"] = dict(detail=1)
    g.mesh("Hair", v * U, uv, [(q, q) for q in faces], w, m, n)
