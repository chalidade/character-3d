"""Side-parted, swept hair: a fitted cap plus layered ribbon strands on top."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


def strand_texture(size=(1024, 1024), columns=4, seed=5, tone=1):
    """Four strand clumps side by side, tapering to separate tips at the bottom."""
    w, h = size
    rng = np.random.default_rng(seed)
    x = np.arange(w)
    shade = gaussian_filter(rng.normal(size=(h // 32, w)), (6, 1.0))
    shade /= shade.std()
    rows = np.linspace(0, len(shade) - 1, h)
    lo = np.minimum(rows.astype(int), len(shade) - 2); t = (rows - lo)[:, None]
    shade = shade[lo] * (1 - t) + shade[lo + 1] * t
    v = np.linspace(0, 1, h)[:, None]
    alpha = np.zeros((h, w))
    cw = w // columns
    for c in range(columns):
        for _ in range(110):
            cx, end = rng.uniform(.08, .92), rng.uniform(.72, 1.0)
            pull = .5 + (cx - .5) * (1 - .75 * v ** 1.6)     # strands gather towards the tip
            half = (.021 * (1 - np.clip((v / end), 0, 1) ** 4)) * cw
            d = np.abs(x[None] - (c + pull) * cw)
            alpha = np.maximum(alpha, np.clip(half - d + .5, 0, 1) * (v < end))
    lum = .16 + .055 * shade + .03 * np.exp(-((v - .35) / .16) ** 2)
    rgb = np.clip(tone * lum[..., None] * np.array([1.0, .96, .91]), .03, 1)
    return Image.fromarray((np.dstack([rgb, alpha]) * 255).astype(np.uint8))


def slerp(a, b, t):
    o = np.arccos(np.clip(a @ b, -1, 1))
    return (np.sin((1 - t) * o)[:, None] * a + np.sin(t * o)[:, None] * b) / np.sin(o)


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v, axis=-1, keepdims=True)


class Strands:
    """Ribbons that follow the cap surface around the head centre."""

    def __init__(self, cap, centre, seed=2):
        d = cap - centre
        self.c, self.r = centre, np.linalg.norm(d, axis=1)
        self.d = d / self.r[:, None]
        self.rng = np.random.default_rng(seed)
        self.v, self.uv, self.f = [], [], []

    def radius(self, dirs):
        w = np.exp(((dirs @ self.d.T) - 1) * 220)
        return (w * self.r).sum(1) / w.sum(1)

    def ribbon(self, a, b, width, lift, flick=0.0, bow=(0, 0, 0), n=16):
        t = np.linspace(0, 1, n)
        q = unit(slerp(unit(a), unit(b), t) + np.sin(np.pi * t)[:, None] * np.array(bow))
        rad = self.radius(q) + lift * np.sin(np.pi * np.clip(t * .8 + .12, 0, 1)) + flick * t ** 3
        p = self.c + q * rad[:, None]
        tan = np.gradient(p, axis=0)
        side = unit(np.cross(tan, q))
        wd = width * (.55 + .45 * np.sin(np.pi * np.clip(t + .15, 0, 1)))
        tilt = self.rng.uniform(-.25, .25)
        s = side + q * tilt
        k, col = len(self.v), self.rng.integers(4)
        for i in range(n):
            for e, u in ((-1, .03), (1, .97)):
                self.v.append(p[i] + s[i] * e * wd[i] / 2)
                self.uv.append(((col + u) / 4, 1 - t[i]))
        for i in range(n - 1):
            j = k + 2 * i
            self.f.append([j, j + 1, j + 3, j + 2])

    def style(self):
        """x is the character's left, y up, z forward. The part sits on his left."""
        R = self.rng
        part = lambda s: np.array([.42 + .05 * s, .93, .62 - 1.0 * s])   # s 0 front .. 1 crown
        for s in np.linspace(0, 1, 15):                 # long sweep over the top to his right
            for j in range(8):
                g = j / 7
                a = part(s + R.normal(0, .03)) + [-.75 * g, .1 * g, .1 * (1 - s) * g]
                end = [-1.0 + .55 * (1 - s) * (1 - g), .42 - .32 * s * g + R.normal(0, .06), 1.0 - 1.45 * s + R.normal(0, .08)]
                if s < .3:                              # fringe: up and across, clear of the brow
                    end = [-.95 + .55 * g * (1 - s) + R.normal(0, .05), .60 + .24 * g + R.normal(0, .03), .98 - .5 * s]
                self.ribbon(a, end, R.uniform(.17, .26), R.uniform(.07, .17), R.uniform(0, .09), (0, .06, .10 * (1 - s)))
        for g in np.linspace(0, 1, 13):                 # quiff: across the forehead, front to top
            for j in range(7):
                a = [.52 - .10 * g + R.normal(0, .04), .60 + .36 * g, .95 - .33 * g]
                end = [-.98 + R.normal(0, .05), .16 + .42 * g + R.normal(0, .08), .78 - .12 * g + R.normal(0, .08)]
                if j < 2:                              # shorter pieces break up the fringe edge
                    end = [R.uniform(-.85, .15), .30 + .3 * g + R.normal(0, .04), 1.0]
                self.ribbon(a, end, R.uniform(.09, .18), R.uniform(.04, .14), R.uniform(.0, .08), (0, .04 + .03 * j + .1 * g, .10))
        for s in np.linspace(0, 1, 11):                 # short side of the part, combed down
            for j in range(3):
                a = part(s + R.normal(0, .03)) + [.05 + .12 * j, -.04 * j, 0]
                end = [1.0, .02 + .16 * (s < .25) + R.normal(0, .06), .62 - 1.35 * s + R.normal(0, .05)]
                self.ribbon(a, end, R.uniform(.16, .24), R.uniform(.03, .08), R.uniform(0, .05))
        for az in np.linspace(-2.6, 2.6, 26):           # back and sides below the crown
            for j in range(2):
                q = az + R.normal(0, .06)
                a = [np.sin(q) * .5, .95 - .3 * j, -np.cos(q) * .5 - .25]
                b = [np.sin(q) * 1.0, -.15 - .15 * j + .25 * (abs(q) > 1.7), -np.cos(q)]
                self.ribbon(a, b, R.uniform(.2, .3), R.uniform(.02, .06), R.uniform(-.01, .03))
        for _ in range(5):                              # loose flyaways at the crown
            q = R.uniform(-1, 1)
            self.ribbon([q * .4, 1, -.2], [q * 1.1, .75, -.5 + R.uniform(-.4, .5)], .10, R.uniform(.05, .09), R.uniform(.01, .06))
        return np.array(self.v), np.array(self.uv), self.f

    def swept(self):
        """Side-parted like `style`, but the front is combed up and over, clear of the forehead, and the sides are cropped."""
        R = self.rng
        part = lambda s: np.array([.44 + .04 * s, .92, .66 - 1.05 * s])
        for s in np.linspace(0, 1, 16):                 # long top, over to his right
            for j in range(8):
                g = j / 7
                a = part(s + R.normal(0, .03)) + [-.80 * g, .1 * g, .06 * (1 - s) * g]
                end = [-1.0 + .45 * (1 - s) * (1 - g), .62 - .40 * s * g + R.normal(0, .05), .80 - 1.35 * s + R.normal(0, .07)]
                front = np.clip(1 - s / .35, 0, 1)      # the quiff: highest over the forehead
                self.ribbon(a, end, R.uniform(.16, .24), R.uniform(.08, .15) + .10 * front, R.uniform(-.02, .04), (0, .10, .12 * (1 - s)))
        for q in np.linspace(.42, -.80, 26):            # front edge, rooted at the hairline and brushed back over
            for j in range(3):
                a = [q + R.normal(0, .02), .50 - .15 * q * q + .09 * j, 1.0 - .4 * q * q - .05 * j]
                b = [q - .60 - .15 * j, .95 - .35 * max(-q, 0), .25 - .1 * j + R.normal(0, .05)]
                self.ribbon(a, b, R.uniform(.13, .20), R.uniform(.14, .22), R.uniform(-.02, .03), (0, .08, .10))
        for s in np.linspace(0, 1, 13):                 # short side of the part, combed down
            for j in range(3):
                a = part(s + R.normal(0, .03)) + [.05 + .12 * j, -.04 * j, 0]
                end = [1.0, .10 + .22 * (s < .25) + R.normal(0, .05), .56 - 1.30 * s + R.normal(0, .05)]
                self.ribbon(a, end, R.uniform(.15, .22), R.uniform(.02, .06), R.uniform(0, .03))
        for az in np.linspace(-2.6, 2.6, 26):           # back and sides, close to the head
            for j in range(2):
                q = az + R.normal(0, .06)
                a = [np.sin(q) * .5, .95 - .3 * j, -np.cos(q) * .5 - .25]
                b = [np.sin(q) * 1.0, -.10 - .12 * j + .30 * (abs(q) > 1.7), -np.cos(q)]
                self.ribbon(a, b, R.uniform(.2, .3), R.uniform(.01, .04), R.uniform(-.01, .01))
        return np.array(self.v), np.array(self.uv), self.f

    def cropped(self):
        """A short crew cut: the top brushed up at the front, the sides left to the cap."""
        R = self.rng
        for z in np.linspace(1.0, -.75, 17):
            for x in np.linspace(-.62, .62, 13):
                a = [x + R.normal(0, .03), .80 - .15 * abs(x) - .18 * max(z, 0) ** 3 - .22 * max(-z, 0), z * .95 + R.normal(0, .03)]
                front = max(0, (z - .55) / .45)
                b = [a[0] * 1.04 + R.normal(0, .05), a[1] + .10 + .10 * front, a[2] + (.24 if z < .6 else -.18) + R.normal(0, .04)]
                self.ribbon(a, b, R.uniform(.13, .20), R.uniform(.01, .035) + .05 * front, R.uniform(.0, .03) + .03 * front, n=6)
        return np.array(self.v), np.array(self.uv), self.f

    def whorl(self, front=1.34, side=1.66, burn=1.80, nape=2.25, length=.35, lift=(.02, .05), flick=.02, width=(.09, .15), turn=.25, sweep=0., rows=7, around=54, ragged=.05):
        """A child's short hair: tufts that run out from the crown whorl in every direction, row over row, down to the hairline.

        front, side, burn, nape: angle from straight up where the hair ends over the forehead, above the ear, before the ear and in the neck.
        length: of a tuft, as a share of the way from crown to hairline. turn: how much the tufts bend round the whorl. sweep: the fringe combed sideways.
        """
        R = self.rng; whorl_ = np.array([.10, 1, -.42]); whorl_ /= np.linalg.norm(whorl_)
        def end(az):
            q = abs((az + np.pi) % (2 * np.pi) - np.pi)
            return np.interp(q, [0, .62, .95, 1.22, 1.45, 1.9, 2.3, np.pi], [front, front + .03, (front + burn) / 2, burn, side, side + .10, nape - .08, nape])
        def point(az, t):                                   # t 0 at the whorl, 1 at the hairline
            th = end(az) + R.normal(0, ragged) * (t > .9); e = np.array([np.sin(th) * np.sin(az), np.cos(th), np.sin(th) * np.cos(az)])
            return slerp(whorl_, e / np.linalg.norm(e), np.array([t]))[0]
        for row in range(rows):                             # the lowest row first: the ones above lie over it
            t1 = 1 - (1 - length * .55) * row / (rows - 1); n = int(around * (.35 + .65 * t1))
            for i in range(n):
                az = 2 * np.pi * (i + R.uniform(-.4, .4)) / n; t = min(t1 + R.normal(0, .03), 1.03); long_ = length * R.uniform(.85, 1.2)
                fr = np.exp(-(((az + np.pi) % (2 * np.pi) - np.pi) / .8) ** 2)
                a = point(az - turn * .5 - sweep * fr, max(t - long_, .02)); b = point(az + turn * .5 + sweep * fr * .35, t)
                self.ribbon(a, b, R.uniform(*width), R.uniform(*lift), R.uniform(0, flick), n=8)
        return np.array(self.v), np.array(self.uv), self.f
