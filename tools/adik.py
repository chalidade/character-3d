"""The little sister in the game's opening: the schoolgirl with the hair clip, with a younger and calmer face.

Called by ringan.py on the parts of the full model, before they are thinned out. Metres, face towards +z.
"""
import numpy as np
from PIL import Image

EYES = 1.129                                                  # height of the pupils
BOX = (-.092, .985, .184)                                     # left, bottom and size of the square that holds the face
SIZE = 1024

smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def bump(p, at, r):
    return np.exp(-(((p - at) / r) ** 2).sum(1))


def younger(p):
    """Shorter below the eyes, fuller in the cheeks, a small nose and a small chin."""
    q = p.copy(); x, y, z = p.T; front = smooth(z, .0, .07)
    low = EYES - .012; under = smooth(y, .955, 1.02)
    q[:, 1] += np.where(y < low, (low - y) * .17, 0) * under
    side = np.sign(x) * bump(np.c_[np.abs(x), y, z], np.array([.05, 1.066, .085]), np.array([.03, .03, .05]))
    q[:, 0] += side * .0055; q[:, 2] += np.abs(side) * .004
    q[:, 0] *= 1 - .17 * (1 - smooth(y, 1.015, 1.06)) * front * under
    q[:, 0] *= 1 - .2 * np.exp(-(x / .045) ** 4 - ((y - 1.064) / .017) ** 2) * front
    q[:, 2] -= bump(p, np.array([0, 1.09, .15]), np.array([.013, .016, .03])) * .0085
    q[:, 2] -= bump(p, np.array([0, 1.066, .14]), np.array([.03, .014, .03])) * .0035
    return q


def shot(skin):
    """The face seen straight from the front, as a picture, and which part of it is skin."""
    left, bottom, size = BOX; tex = np.asarray(skin["pic"]).astype(np.float32); h, w = tex.shape[:2]
    out = np.zeros((SIZE, SIZE, 3), np.float32); deep = np.full((SIZE, SIZE), -1.0)
    for t in skin["idx"].reshape(-1, 3)[skin["face"]]:
        p, uv = skin["POSITION"][t], skin["TEXCOORD_0"][t]; a = np.c_[(p[:, 0] - left) / size * SIZE, SIZE - (p[:, 1] - bottom) / size * SIZE]
        x0, y0 = np.maximum(np.floor(a.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(a.max(0)).astype(int) + 1, SIZE)
        if x1 <= x0 or y1 <= y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (a[1, 1] - a[0, 1])
        if abs(d) < 1e-6: continue
        b = ((gx - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (gy - a[0, 1])) / d; c = ((a[1, 0] - a[0, 0]) * (gy - a[0, 1]) - (gx - a[0, 0]) * (a[1, 1] - a[0, 1])) / d
        z = p[0, 2] + b * (p[1, 2] - p[0, 2]) + c * (p[2, 2] - p[0, 2]); on = (b >= -.02) & (c >= -.02) & (b + c <= 1.02) & (z > deep[y0:y1, x0:x1])
        u = uv[0] + b[on][:, None] * (uv[1] - uv[0]) + c[on][:, None] * (uv[2] - uv[0]); u = u % 1
        out[y0:y1, x0:x1][on] = tex[np.minimum((u[:, 1] * h).astype(int), h - 1), np.minimum((u[:, 0] * w).astype(int), w - 1)]; deep[y0:y1, x0:x1][on] = z[on]
    return out, deep > -1


def blur(a, r):
    if a.ndim == 3: return np.dstack([blur(a[..., k], r) for k in range(a.shape[2])])
    k = np.exp(-np.arange(-int(r * 3) - 1, int(r * 3) + 2) ** 2 / (2 * r * r)); n = len(k) // 2; long = lambda n_: 2 ** int(np.ceil(np.log2(n_ + 2 * len(k)))); f = a.astype(np.float32)
    for axis in (0, 1): m = long(f.shape[axis]); f = np.take(np.fft.irfft(np.fft.rfft(f, m, axis) * np.expand_dims(np.fft.rfft(k / k.sum(), m), 1 - axis), m, axis), range(n, n + a.shape[axis]), axis)
    return f


def paint(pic, on):
    """Even skin, rosy cheeks and soft lips. The eyes and brows stay as they are."""
    left, bottom, size = BOX; x = left + (np.arange(SIZE) + .5) / SIZE * size; y = bottom + size - (np.arange(SIZE) + .5) / SIZE * size; x, y = np.meshgrid(x, y)
    light = pic.sum(2); red = pic[..., 0] - pic[..., 1]; plain = on & (light > 520) & (red < 75)
    base = blur(pic * plain[..., None], 34) / np.maximum(blur(plain * 1.0, 34), 1e-3)[..., None]
    pic = np.where(on[..., None], pic, base)                  # small gaps between the triangles
    near = lambda cx, cy, rx, ry: np.exp(-(((np.abs(x) if cx else x) - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)
    eyes = np.clip(near(.030, EYES + .004, .026, .024) * 2.2, 0, 1); eyes = np.maximum(eyes, np.clip(near(.032, 1.163, .024, .010) * 2, 0, 1)) * smooth(np.abs(x), .008, .014)
    mouth = np.clip(near(0, 1.063, .036, .0135) * 1.7, 0, 1); lips = np.clip((blur(red, 3) - blur(red, 60) - 8) / 22, 0, 1) * mouth; dark = np.clip((330 - blur(light, 1.5)) / 200, 0, 1) * mouth
    out = base + blur(pic - base, 5) * .25
    blush = near(.047, 1.082, .017, .013) * .34; out = out * (1 - blush[..., None]) + np.array([240, 138, 122]) * blush[..., None]
    lips = blur(lips, 3)[..., None]; out = out * (1 - lips) + np.array([214, 92, 92]) * lips; dark = blur(dark, 1.5)[..., None] * .8; out = out * (1 - dark) + np.array([176, 84, 80]) * dark
    nose = (near(.0062, 1.0965, .0036, .0022) * .2)[..., None]; out = out * (1 - nose) + np.array([176, 108, 84]) * nose
    keep = eyes[..., None]; out = pic * keep + out * (1 - keep)
    edge = smooth(np.hypot(x / .072, (y - 1.105) / .095), .8, 1.0)[..., None]; out = pic * edge + out * (1 - edge)
    fill = blur(out * on[..., None], 6) / np.maximum(blur(on * 1.0, 6), 1e-3)[..., None]; out = np.where(on[..., None], out, np.where(blur(on * 1.0, 6)[..., None] > 1e-3, fill, base))
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def gleam(pic):
    """A small light in each eye, so that they look alive."""
    left, bottom, size = BOX; x, y = np.meshgrid(left + (np.arange(SIZE) + .5) / SIZE * size, bottom + size - (np.arange(SIZE) + .5) / SIZE * size)
    for at, up, r in ((-.0337, .0062, .0026), (.0257, .0062, .0026), (-.0262, -.0052, .0013), (.0332, -.0052, .0013)):
        k = 1 - smooth(np.hypot(x - at, y - EYES - up), r * .8, r * 1.15)[..., None]; pic = pic * (1 - k) + 255 * k
    return Image.fromarray(np.clip(pic, 0, 255).astype(np.uint8))


def adik(parts):
    by = {p["name"]: p for p in parts}; skin = by["Skin"]; pos, t = skin["POSITION"], skin["idx"].reshape(-1, 3); left, bottom, size = BOX
    q = pos[t]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; mid = q.mean(1)
    skin["face"] = (n[:, 2] > .3) & (np.abs(mid[:, 0]) < .076) & (mid[:, 1] > 1.012) & (mid[:, 1] < 1.2) & (mid[:, 2] > .075)
    pic, on = shot(skin); face = {k: v for k, v in skin.items() if k != "face"}; face.update(name="Face", idx=t[skin["face"]].ravel(), size=1024, pic=paint(pic, on))
    face["TEXCOORD_0"] = np.c_[(pos[:, 0] - left) / size, 1 - (pos[:, 1] - bottom) / size]; skin["idx"] = t[~skin.pop("face")].ravel(); parts.append(face)
    eyes = by["Eyes"]; pos, t = eyes["POSITION"], eyes["idx"].reshape(-1, 3); q = pos[t]; eyes["face"] = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2] > 0
    eyes.update(idx=t[eyes["face"]].ravel(), size=512, pic=gleam(shot(eyes | dict(idx=t.ravel()))[0])); eyes["TEXCOORD_0"] = np.c_[(pos[:, 0] - left) / size, 1 - (pos[:, 1] - bottom) / size]; del eyes["face"]
    head = {"Skin", "Face", "Eyes", "Locks", "HairClip"}
    for p in parts:
        if p["name"] not in head: continue
        a = p["POSITION"]; smile = p["morph"].get("smile"); moved = younger(a)
        for k, d in p["morph"].items(): p["morph"][k] = younger(a + d) - moved
        if smile is not None: p["morph"]["smile"] *= np.exp(-(np.maximum(0, np.hypot(a[:, 0] / .034, (a[:, 1] - 1.062) / .016) - .6) / .7) ** 2)[:, None] * .8      # the lips smile, the folds beside the nose stay away
        p["POSITION"] = moved + (0 if smile is None else p["morph"]["smile"] * .5)
        if p["name"] in ("Skin", "Face"): p["NORMAL"] = normals(p, skin, face)
    return parts


def normals(p, *both):
    """Shading for the new shape. Skin and face share their points, so there is no seam."""
    pos = p["POSITION"]; f = np.vstack([q["idx"].reshape(-1, 3) for q in both]); same = np.unique(pos.round(6), axis=0, return_inverse=True)[1].ravel()
    n = np.zeros((same.max() + 1, 3)); q = pos[f]; g = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); np.add.at(n, same[f].ravel(), g.repeat(3, 0)); n = n[same]
    new = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12); on = smooth(pos[:, 1], .98, 1.02)[:, None]; new = np.where((new * p["NORMAL"]).sum(1, keepdims=True) < 0, p["NORMAL"], new)
    n = p["NORMAL"] * (1 - on) + new * on; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
