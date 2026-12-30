"""Cloth with sewn seams, real buttons and rounder edges. The picture keeps its layout, because the game paints his other shirts on it."""
import cv2
import numpy as np
from PIL import Image
from nyata_kulit import blur, noise
from subdiv import raster

BELT, U = .966, .105                                         # height of the belt, and the unit outfit.py measures in
POCKET = (.95 * U, BELT + 2.49 * U, .42 * U, .50 * U)        # middle and half sizes, as drawn there
BUTTONS = [BELT + (.45 + .62 * k) * U for k in range(6)]


def cloth(colour, relief, P, front):
    rng = np.random.default_rng(6); c = colour.astype(np.float32) / 255; side = c.shape[0]; l = blur(c.mean(-1), .8); ker = np.ones((9, 9))
    jeans = (cv2.GaussianBlur((c[..., 2] > c[..., 0] + .012).astype(np.float32), (0, 0), 6) > .5).astype(np.float32); jeans = blur(jeans, 3)
    pale = np.clip(cv2.morphologyEx(l, cv2.MORPH_TOPHAT, ker) - .018, 0, .1) * jeans; ink = np.clip(cv2.morphologyEx(l, cv2.MORPH_BLACKHAT, ker) - .02, 0, .1) * (1 - jeans)
    x, y = P[..., 0], P[..., 1]; line = lambda d, w: np.clip(1.5 - np.abs(d) / w, 0, 1); up = front * (y > BELT) * (y < 1.42); px, py, w, t = POCKET
    dx, dy = np.abs(x - px) - w, np.abs(y - py) - t; edge = np.maximum(dx, dy); beat = lambda s: (np.mod(s, .0042) < .0028) * 1.; run = np.where(dx > dy, y, x); flap = y - (py + t - .0168)
    drawn = blur((((np.abs(np.abs(x) - .01785) < .004) & (up > 0)) | ((np.abs(edge) < .007) & (front > 0)) | ((np.abs(flap) < .003) & (edge < .004) & (front > 0)) | ((np.abs(x) < .008) & (up > 0))).astype(np.float32), 2)[..., None]; bare = (1 - drawn[..., 0]) + 1e-3      # the lines and buttons of the drawing go
    clean = blur(c * bare[..., None], 14) / blur(bare, 14)[..., None]; c = c * (1 - drawn) + clean * drawn
    fold = (line(np.abs(x) - .01785, .0006) * up + line(edge, .0007) * front).astype(np.float32); fold = blur(fold, 1)
    sewn = (line(np.abs(x) - .0145, .0004) * beat(y) * up + line(edge + .0042, .0004) * beat(run) * front + line(flap, .0004) * beat(x) * (edge < -.0042) * front).astype(np.float32)
    patch = blur((np.clip(-edge / .0006, 0, 1) * front + np.clip((.01785 - np.abs(x)) / .0006, 0, 1) * up).astype(np.float32), 1.2)
    h = pale * 60 - ink * 14 + sewn * 1.1 - fold * .8 + patch * 2.2 + .25 * noise(rng, l.shape, 26) + jeans * .5 * noise(rng, l.shape, 9)
    pucker = blur(fold, 9) * noise(rng, l.shape, 10) * 1.2; h = blur((h + pucker).astype(np.float32), .7); gx, gy = (cv2.Sobel(h, cv2.CV_32F, *d, scale=1 / 8) for d in ((1, 0), (0, 1)))
    n = cv2.resize(relief, (side, side), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 127.5 - 1; bad = np.linalg.norm(n, axis=-1) < .5; n[bad] = [0, 0, 1]; n[..., :2] *= np.where(jeans > .5, 1.0, .85)[..., None]
    n[..., 0] -= gx * .5; n[..., 1] += gy * .5; n[..., 2] = np.maximum(n[..., 2], .3); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    c = c * (1 + .22 * sewn - .30 * fold - .04 * (1 - jeans) * (noise(rng, l.shape, 60) > 1.2))[..., None]; c *= (1 + jeans * .035 * noise(rng, l.shape, 40) + .02 * noise(rng, l.shape, 4))[..., None]
    pic = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); return pic(c), pic(n * .5 + .5)


def buttons(g, shirt):
    """Seven-millimetre-thin discs with a rim and four holes, on top of the front."""
    m = shirt.mesh; v, n, w, tri = [], [], [], []; turn = np.linspace(0, 2 * np.pi, 21)[:-1]; ring = np.stack([np.cos(turn), np.sin(turn), 0 * turn], 1)
    for b in BUTTONS:
        near = np.where((np.hypot(m.pos[:, 0], m.pos[:, 1] - b) < .010) & (m.pos[:, 2] > 0))[0]; top = near[m.pos[near, 2].argmax()]; q = np.array([0, b, m.pos[top, 2]])
        z = shirt.normal[near][m.pos[near, 2] > q[2] - .006].mean(0); z /= np.linalg.norm(z); z = z if z[2] > 0 else -z; x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); M = np.stack([x, np.cross(z, x), z]); k = len(v)
        rows = [(.0056, -.0010, (1, 0)), (.0056, .0009, (.9, .4)), (.0050, .0016, (0, 1)), (.0043, .0015, (-.6, .8)), (.0038, .0010, (-.2, 1)), (.0001, .0010, (0, 1))]
        for r, up, (a, c) in rows:
            for d in ring: v.append(q + (d * r + [0, 0, up + .0004]) @ M); n.append((d * a + [0, 0, c]) @ M)
        for r in range(5):
            for j in range(20): a, b_ = k + r * 20 + j, k + r * 20 + (j + 1) % 20; tri += [[a, b_, b_ + 20], [a, b_ + 20, a + 20]]
        for hx, hy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):          # holes: dark dots a hair above
            c0 = len(v)
            for d in ring[::4]: v.append(q + (d * .0007 + [hx * .0013, hy * .0013, .00152]) @ M); n.append(M[2] * 0 + M[2])
            tri += [[c0, c0 + j, c0 + j + 1] for j in (1, 2, 3)]
        w += [shirt.w[top]] * (len(v) - k)
    uv_ = np.zeros((len(v), 2)); per = 120 + 20; at = np.arange(len(v)) % per; uv_[:] = np.where(at[:, None] >= 120, [.75, .5], [.25, .5]); n = np.array(n); n /= np.linalg.norm(n, axis=1, keepdims=True)
    tex = Image.fromarray(np.uint8([[[64, 60, 55]] * 4 + [[12, 11, 10]] * 4] * 8)); g.mesh("Kancing", np.array(v), uv_, [(t, t) for t in tri], np.array(w), g.material("Kancing", g.texture(tex, "PNG"), rough=.32), n)


def build(g, part, pic):
    shirt = part["Clothes"].finer().finer(2); q = shirt.mesh; at = np.zeros((len(q.uv), 4)); at[q.uvt.ravel()] = np.column_stack([q.pos, shirt.normal[:, 2]])[q.tri.ravel()]
    P, _ = raster(q.uv, q.uvt, at, 1024); P = cv2.resize(P, (2048, 2048), interpolation=cv2.INTER_LINEAR); c, n = cloth(pic("Clothes"), pic("Clothes", "normalTexture"), P, (P[..., 3] > .25) * (P[..., 2] > 0.) * 1.)
    m = g.material("Clothes", g.texture(c, quality=92), rough=.92, normal=g.texture(n, quality=92), nscale=.8, double=True); g.g["materials"][m]["extras"] = dict(detail=1); shirt.put(g, m); buttons(g, shirt)
    cuff = g.material("Cuffs", color=(.056, .056, .054, 1), rough=.92, double=True); g.g["materials"][cuff]["extras"] = dict(detail=1)
    for k in ("Cuff0", "Cuff1"): part[k].finer().put(g, cuff)
    part["Belt"].finer(2).put(g, g.material("Belt", color=(.012, .011, .01, 1), rough=.42, double=True))
    b = part["Buckle"]; b.put(g, g.material("Metal", color=(.25, .24, .22, 1), rough=.3)); g.g["materials"][-1]["pbrMetallicRoughness"].update(metallicFactor=.85)
    part["Shoes"].finer().put(g, g.material("Shoes", g.texture(Image.fromarray(pic("Shoes")), quality=92), rough=.8))
