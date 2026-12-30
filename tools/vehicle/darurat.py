"""What the emergency vehicles share: outlines given in metres, flat pictures, pipes, lamp bars and beacons."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon
from cab import GROUND, K, MID, Metres, P
from livery import BOLD
from pikap import Pick
from shape import tube

S = lambda z, y: (MID - z / K, GROUND - y / K)                    # side view, from metres
F_ = lambda x, y: (x / K, GROUND - y / K)                         # front view
sv = lambda q: [S(*p) for p in q]; fv = lambda q: [F_(*p) for p in q]
srect = lambda z0, z1, y0, y1, r=.02: Polygon(sv([(z0, y0), (z1, y0), (z1, y1), (z0, y1)])).buffer(-r / K).buffer(r / K)
frect = lambda x0, x1, y0, y1, r=.02: Polygon(fv([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])).buffer(-r / K).buffer(r / K)
font = lambda s: ImageFont.truetype(BOLD, s)
sides = ((1, "L"), (-1, "R"))


def chevron(w, h, step, a=(238, 190, 24), b=(176, 26, 22), both=True):
    """Slanted bars in two colours; both: mirrored about the middle, pointing up."""
    y, x = np.mgrid[:h, :w].astype(float); x = np.abs(x - w / 2) if both else x
    k = ((x + y * (-1 if both else 1)) / step) % 2 < 1
    return Image.fromarray(np.where(k[..., None], np.array(a), np.array(b)).astype(np.uint8))


def phone(number, colour):
    """A handset in a ring and an emergency number."""
    im = Image.new("RGBA", (560, 200), (*colour, 0)); d = ImageDraw.Draw(im); c = (*colour, 255); d.text((370, 100), number, c, font(180), anchor="mm")
    d.arc((42, 28, 172, 158), 100, 215, fill=c, width=30); d.rounded_rectangle((38, 34, 84, 86), 12, fill=c); d.rounded_rectangle((100, 118, 152, 164), 12, fill=c)
    return im


def star(colour, n=256, ring=None):
    """Six bars crossing in the middle, without any snake or cross: ours to use."""
    im = Image.new("RGBA", (n, n), (*colour, 0)); c = n / 2
    for r, k, f in ([(ring, .17, 1.0)] if ring else []) + [(colour, .135, .93)]:
        d = ImageDraw.Draw(im)
        for a in np.radians((90, 30, 150)): u = np.array([np.cos(a), np.sin(a)]) * c * f; v = np.array([-u[1], u[0]]) / f * k * 1.05; d.polygon([tuple(c + p) for p in (u + v, u - v, -u - v, -u + v)], fill=(*r, 255))
    return im


class Rescue(Metres):
    quad, sheet = Pick.quad, Pick.sheet

    def __init__(self, C):
        super().__init__(C); M = C.B.material
        for n, c, e in (("StrobeBiru", (.02, .12, .62), (.10, .42, 1)), ("StrobeMerah", (.62, .015, .02), (1, .05, .04))): M(n, c, .12, glow=e, coat=1); self.night(n, 3.0)
        M("Plastic", (.028, .029, .032), .62); M("Steel", (.52, .54, .56), .42, .6); M("Alu", (.62, .64, .66), .34, .75); M("Iron", (.20, .21, .22), .4, .8); M("White", (.80, .81, .80), .4, coat=.4)

    def pair(self, node, mat, x0, x1, *a, **k):
        """The same block on both sides; node may hold {} for L and R."""
        for s, e in sides: self.bx(node.format(e), mat, *sorted((s * x0, s * x1)), *a, **k)

    def wall(self, node, mat, s, x, z0, z1, y0, y1, uv=(0, 0, 1, 1)):
        """A flat picture on the left (s = 1) or right side, z0 at the left hand of whoever looks at it from the left side."""
        a, b = (z0, z1) if s > 0 else (z1, z0); u0, v0, u1, v1 = uv
        self.quad(node, mat, (s * x, y0, a), (s * x, y0, b), (s * x, y1, b), (s * x, y1, a), ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))

    def pipe(self, node, mat, pts, r, seg=9, smooth=False):
        self.add(node, mat, tube([P(*q) for q in pts], r / K, seg, smooth_=smooth))

    def lightbar(self, node, y, z, half, left="StrobeMerah", right="StrobeBiru", deep=.13, foot=.05):
        """A lamp bar across the roof on two feet, a loudspeaker in the middle."""
        bx = self.bx
        for s in (1, -1): bx(node, "Plastic", s * half * .66 - .04, s * half * .66 + .04, y - foot, y + .03, z - .06, z + .06, .01)
        bx(node, "Plastic", -half, half, y + .015, y + .042, z - deep, z + deep, .012); m = half * .2; bx(node, "Alu", -m, m, y + .04, y + .125, z - deep * .92, z + deep * .92, .03)
        for x in np.linspace(-m * .8, m * .8, 9): bx(node, "Dark", x - .005, x + .005, y + .055, y + .11, z + deep * .9, z + deep * .94, .001)
        for s, mat in ((1, left), (-1, right)):
            for a, b in ((m + .004, half * .60), (half * .605, half * 1.01)): bx(node, mat, *sorted((s * a, s * b)), y + .04, y + .135, z - deep, z + deep, .04)

    def beacon(self, node, mat, at, r=.055, h=.13):
        self.disc(node, "Plastic", at, [(0, r * 1.25), (.025, r * 1.2), (.025, 0)], (0, 1, 0), 18); x, y, z = at
        self.disc(node, mat, (x, y + .02, z), [(0, r), (h * .75, r * .92), (h * .93, r * .7), (h, 0)], (0, 1, 0), 18)
