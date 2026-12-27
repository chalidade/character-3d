"""A beard: hair roots painted on the skin, and short strands standing on them."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates

EAR = -.98                                                 # the beard ends this far behind the eyes


def density(q, z, areas):
    """How thick the beard grows at portrait positions q and depth z behind the eyes."""
    out = np.zeros(q.shape[:-1], np.float32)
    for a in areas:                                         # drawn for one half, as (distance from the middle, height)
        im = Image.new("L", (340, 1000))
        ImageDraw.Draw(im).polygon([tuple(p) for p in a["poly"]], fill=255)
        im = np.asarray(im).astype(np.float32) / 255
        im = gaussian_filter(np.hstack([im[:, ::-1], im]), 5)[:, 340:]
        d = map_coordinates(im, [q[..., 1], np.abs(q[..., 0] - 371)], order=1, mode="nearest")
        out = np.maximum(out, d * a["density"])
    side = np.clip((690 - q[..., 1]) / 40, 0, 1) * np.clip((np.abs(q[..., 0] - 371) - 190) / 20, 0, 1)     # beside the cheek only a narrow sideburn
    side = np.maximum(side, np.clip((670 - q[..., 1]) / 20, 0, 1) * np.clip((np.abs(q[..., 0] - 371) - 238) / 6, 0, 1) * 9)    # nothing on the ears
    return out * np.clip((z - EAR) / .10, 0, 1) * np.clip(1 - side * np.clip((z - EAR - .26) / .08, 0, 1) - (side > 1), 0, 1)


def paint(skin, P, C, face, areas, colour, grey=None, stubble=False):
    """Returns the skin with roots, and a function giving density and colour anywhere on the head."""
    colour = np.array(colour)
    tips = np.array(grey if grey else colour)

    def look(p):
        q = face.to_img(p[..., :2])
        white = 0 * q[..., 0] if grey is None else np.clip((q[..., 1] - 750) / 60, 0, 1) * np.clip((165 - np.abs(q[..., 0] - 371)) / 80, 0, 1)
        return density(q, p[..., 2] - face.mid[2], areas), white
    d, white = look(P)
    d = d * C
    rng = np.random.default_rng(12)
    hairs = gaussian_filter(rng.normal(size=C.shape).astype(np.float32), (.8, 3.5)) + gaussian_filter(rng.normal(size=C.shape).astype(np.float32), (3.5, .8))
    if stubble:                                             # days old: fine dots, no crossing strokes
        hairs = gaussian_filter(rng.normal(size=C.shape).astype(np.float32), .7)
    hairs /= hairs.std()
    if stubble:
        hairs *= .45
    k = np.clip(d * 1.25 + (d > .02) * .22 * hairs * (1 - d * .5) - .06, 0, .96)[..., None]
    pale = np.clip(.24 + .60 * white + .20 * hairs, 0, 1)[..., None] if grey else 0
    c = colour * (1 - pale) + tips * pale
    return skin * (1 - k) + c * (1 + .12 * hairs)[..., None] * k, look


def strands(look, pos, nrm, faces, face, count=1500, length=.17, seed=4):
    """Short ribbons on the thick parts. Returns vertices, uvs, faces, colours' u, and the skin vertex each one follows."""
    rng = np.random.default_rng(seed)
    tri = np.array([(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)])
    d, _ = look(pos)
    tri = tri[(d[tri].min(1) > .3)]
    a = np.linalg.norm(np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]), axis=1)
    t = tri[rng.choice(len(tri), count, p=a / a.sum())]
    b = rng.dirichlet((1, 1, 1), count)
    p = np.einsum("ij,ijk->ik", b, pos[t]); n = np.einsum("ij,ijk->ik", b, nrm[t])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    thick, white = look(p)
    down = np.array([0, -1, .12]) + rng.normal(0, .12, (count, 3)) - [[.25, 0, 0]] * np.sign(p[:, :1]) * (np.abs(p[:, :1]) > .1)
    down -= n * ((down * n).sum(1) - .28)[:, None]          # lie along the skin, lifting towards the tip
    down /= np.linalg.norm(down, axis=1, keepdims=True)
    side = np.cross(down, n)
    long = length * (.45 + .75 * np.clip((face.to_img(p)[:, 1] - 700) / 130, 0, 1)) * rng.uniform(.7, 1.15, count) * thick
    v, uv, f, root = [], [], [], []
    for i in range(count):
        k = len(v); w = .035 + .02 * rng.random(); u0 = rng.random() * .4 + (.5 if rng.random() < .22 + .6 * white[i] else 0)
        for s, wide, lift in ((0, 1, .0), (.55, .9, .012), (1, .35, .0)):
            for e in (-1, 1):
                v.append(p[i] + n[i] * lift + down[i] * long[i] * s + side[i] * e * w * wide)
                uv.append((u0 + (e + 1) * .05, 1 - s)); root.append(t[i, b[i].argmax()])
        f += [[k, k + 1, k + 3, k + 2], [k + 2, k + 3, k + 5, k + 4]]
    return np.array(v), np.array(uv), f, np.array(root), nrm[np.array(root)]


def texture(colour, grey=None, seed=9):
    """Left half dark strands, right half grey ones."""
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, 128)[:, None]
    alpha = np.zeros((128, 512))
    x = np.arange(512)
    for _ in range(150):
        cx, end = rng.uniform(0, 512), rng.uniform(.6, 1)
        alpha = np.maximum(alpha, np.clip(1.9 * (1 - (y / end) ** 3) + .3 - np.abs(x - cx), 0, 1) * (y < end))
    tone = gaussian_filter(rng.normal(size=512), 1.2); tone = 1 + .22 * tone / tone.std()
    c = np.where((x < 256)[:, None], np.array(colour), np.array(grey or colour)) * tone[:, None]
    rgb = np.repeat(np.clip(c, 0, 1)[None], 128, 0)
    return Image.fromarray((np.dstack([rgb, alpha]) * 255).astype(np.uint8))
