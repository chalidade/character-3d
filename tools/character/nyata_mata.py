"""Eyes with an iris of fibres that lies behind the clear front (see `Eyes` in src/materials.js), a wet line on the lower lid, and the mouth."""
import cv2
import numpy as np
from PIL import Image
from nyata_kulit import blur, noise, smooth

IRIS = [(.7051, .2969), (.2910, .7090)]; ROUND = .1133       # where the two irises are in the picture, and how big


def picture(old, side=2048):
    rng = np.random.default_rng(4); eye = cv2.resize(old[..., :3], (side, side), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255; eye = blur(eye, 2)
    eye = eye * .96 + np.float32([.035, .03, .025]); y, x = (np.mgrid[0:side, 0:side].astype(np.float32) + .5) / side
    for cx, cy in IRIS:
        dx, dy = (x - cx) / ROUND, (y - cy) / ROUND; r, a = np.hypot(dx, dy), np.arctan2(dy, dx); on = r < 1.5
        ring = lambda s, seed: np.interp((a[on] + np.pi) / (2 * np.pi) * 2048, np.arange(2049), np.append(*(lambda q: (q, q[0]))(smooth_ring(seed, s))))
        fibre = .55 * ring(2.2, 1) + .35 * ring(5, 2) + .35 * ring(1.2, 3); wavy = .06 * ring(40, 4); q = r[on]
        petals = np.exp(-((q - .52 - wavy) / .10) ** 2); l = .5 + .20 * fibre * smooth(q, .33, .5) + .34 * petals - .28 * smooth(q, .72, .98); l = np.clip(l, .1, 1.4)
        col = np.float32([.300, .172, .100]) * l[:, None] + np.float32([.10, .045, .012]) * petals[:, None]; pupil = 1 - smooth(q, .30 + wavy * .15, .345 + wavy * .15)
        col = col * (1 - pupil[:, None]) + .012 * pupil[:, None]; limb = smooth(q, .84, 1.0) * .72; col = col * (1 - limb[:, None]) + np.float32([.07, .05, .045]) * limb[:, None]
        k = 1 - smooth(q, .95, 1.10); white = eye[on] * (1 - .35 * np.exp(-((q - 1.08) / .10) ** 2))[:, None]; eye[on] = white * (1 - k[:, None]) + col * k[:, None]
        blood = (np.abs(noise(rng, r.shape, 9)) < .035) * smooth(r, 1.45, 2.3) * (1 - smooth(r, 2.5, 2.8)); eye *= 1 - blur(blood.astype(np.float32), .9)[..., None] * np.float32([.02, .22, .22])
    return Image.fromarray((np.clip(eye, 0, 1) * 255).astype(np.uint8))


def smooth_ring(seed, s):
    n = np.random.default_rng(seed).normal(size=2048); f = np.fft.rfft(n); f *= np.exp(-(np.arange(len(f)) * s / 326) ** 2); n = np.fft.irfft(f, 2048); return n / n.std()


def wet(g, part, colour):
    """A thin bead of water where the lower lid meets the eye."""
    body, eyes = part["Body"], part["Eyes"]; P = body.mesh.pos; v, w, tri, near = [], [], [], []
    for sg in (1, -1):
        e = eyes.mesh.pos[eyes.mesh.pos[:, 0] * sg > 0]; c = (e.min(0) + e.max(0)) / 2; front = e[e[:, 2] > np.percentile(e[:, 2], 25)]
        d = P - c; lid = np.where((np.abs(d[:, 0]) < .0145) & (np.abs(d[:, 1]) < .012) & (P[:, 2] > .13))[0]; gap = np.linalg.norm(P[lid, None] - front[None], axis=-1).min(1); lid = lid[gap < .0016]
        xs = np.linspace(P[lid, 0].min() + .002, P[lid, 0].max() - .002, 22); low = lid[P[lid, 1] < c[1] - .001]; row = []
        for x in xs: q = low[np.abs(P[low, 0] - x) < .0011]; row.append(q[P[q, 1].argmax()] if len(q) else (row[-1] if row else low[0]))
        a = P[row]; s = np.clip(np.linspace(0, 1, 22) * 21, 0, 21); a = np.stack([np.polyval(np.polyfit(s, a[:, k], 5), s) for k in range(3)], 1); k0 = len(v)
        for i in range(22):
            on = front[np.hypot(front[:, 0] - a[i, 0], front[:, 1] - a[i, 1] - .0007).argmin()]; edge = a[i] + [0, .0001, .00025]; mid = (edge + on) / 2 + [0, .0001, .00035]; up = np.array([a[i, 0], a[i, 1] + .0011, on[2] + .0002])
            for q in (edge, mid, up): v.append(q); near.append(row[i])
            if i: j = k0 + 3 * i; tri += [[j - 3, j, j + 1], [j - 3, j + 1, j - 2], [j - 2, j + 1, j + 2], [j - 2, j + 2, j - 1]]
    v, near = np.array(v), np.array(near); from subdiv import normals; n = normals(v, np.array(tri)); tri = [t if sum(n[t][:, 2]) > 0 else t[::-1] for t in tri]; n[n[:, 2] < 0] *= -1
    m = g.material("Basah", color=(.75, .66, .62, .30), rough=.06, alpha="BLEND", double=True)
    g.mesh("Basah", v, np.zeros((len(v), 2)), [(t, t) for t in tri], body.w[near], m, n, {k: (d[near], np.zeros_like(v)) for k, d in body.shapes.items()})


def jaw(t):
    """The borrowed face shapes bent the teeth. The upper row belongs to the skull and stays; the lower one goes down with the jaw. Both sit a little lower, so that a laugh shows the upper row."""
    like = t.shapes.pop("like", None)                          # the same teeth where the main character has them
    P = like if like is not None else t.mesh.pos; key, inv = np.unique(P.round(5), axis=0, return_inverse=True); inv = inv.ravel(); up = np.arange(len(key)); tri = inv[np.asarray(t.mesh.tri).reshape(-1, 3)]
    while True:      # which corners hang together: each crown is its own piece
        low = up[tri].min(1); new = up.copy(); np.minimum.at(new, tri.ravel(), np.repeat(low, 3)); new = new[new]
        if (new == up).all(): break
        up = new
    piece = up[inv]; upper = np.zeros(len(P), bool)
    for c in np.unique(piece):
        on = piece == c; lo, hi = P[on, 1].min(), P[on, 1].max(); upper[on] = (lo + hi) / 2 > 1.5615 if hi - lo < .02 else P[on, 1] > 1.562
    d = np.zeros_like(P); d[~upper] = [0, -.0225, -.010]; t.shapes.clear(); t.shapes["mouthOpen"] = d      # nothing else moves them, and every shape costs memory on a phone
    t.mesh.pos += np.where(upper[:, None], [0, -.0050, .0015], [0, -.0055, -.0010])


def build(g, part, pic):
    m = g.material("Eyes", g.texture(picture(pic("Eyes")), quality=92), rough=.06); g.g["materials"][m]["extras"] = dict(detail=1); e = part["Eyes"].finer(3); P = e.mesh.pos
    for name, axis, a in (("lookLeft", 1, .36), ("lookRight", 1, -.36), ("lookUp", 0, -.26), ("lookDown", 0, .26)):      # his left; small turns of the eyeballs
        d = np.zeros_like(P); R = np.eye(3); i, j = ((2, 0), (1, 2))[1 - axis]; R[i, i] = R[j, j] = np.cos(a); R[i, j], R[j, i] = -np.sin(a), np.sin(a)
        for sg in (1, -1):
            on = P[:, 0] * sg > 0; q = P[on]; mid = (q.min(0) + q.max(0)) / 2; r = np.ptp(q[:, 0]) / 2; mid[2] = q[:, 2].max() - r * 1.05; d[on] = (q - mid) @ R.T + mid - q
        e.shapes[name] = d
    e.put(g, m); wet(g, part, None)
    jaw(part["Teeth"])
    part["Tongue"].mesh.pos += [0, -.0065, -.006]            # it lay against the upper teeth and hid them
    for n, r in (("Teeth", .28), ("Tongue", .42)): part[n].put(g, g.material(n, g.texture(Image.fromarray(np.uint8(255 * (pic(n)[..., :3] / 255.) ** (.62 if n == 'Teeth' else 1)))), rough=r))
    part["Lashes"].put(g, g.material("Lashes", g.texture(Image.fromarray(pic("Lashes")), "PNG"), rough=.9, alpha="BLEND", double=True))
