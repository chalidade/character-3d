"""The workshop behind every stall, cart and set of small things: one class that knows all parts of the other builders, makes a material the first time it is used,
and can place any part turned, scaled and on a node of its own (`with H.at(x, y, z, yaw)`). Parts are drawn round their own origin, standing on y = 0 and facing +z."""
from contextlib import contextmanager
from deret import *
from gerobak import Cart, motif, paint
from booth import Booth
from sayur import Stall
from importlib import import_module

Goods, Table = import_module("barang-bawaan").Goods, import_module("meja-bensin").Table

pt = lambda size, b=BOLD: ImageFont.truetype(b, size)
_grain = lambda rgb, *s, seed=1, **k: (lambda M, n: M(n, image=image(rgb, noise(256, *s, seed=seed)), **k))
_wood = lambda rgb, seed=3, **k: (lambda M, n: M(n, image=wood(rgb, seed=seed), **dict(dict(rough=.7), **k)))
_flat = lambda rgb, rough=.5, metal=0., **k: (lambda M, n: M(n, lin(rgb), rough, metal, **k))


def weave(rgb=(206, 172, 112), n=512, cells=14, dark=.55):
    """Flat strips of bamboo or pandan plaited over and under."""
    y, x = np.mgrid[:n, :n] / n * cells; i, j = np.floor(x).astype(int), np.floor(y).astype(int); over = ((i + j) // 2) % 2 == 0; u, v = x % 1, y % 1; r = np.random.default_rng(4)
    a = np.where(over, np.minimum(v, 1 - v), np.minimum(u, 1 - u)); l = np.where(over, np.minimum(u, 1 - u), np.minimum(v, 1 - v)); each = np.where(over, r.normal(0, .07, cells)[j % cells], r.normal(0, .07, cells)[i % cells])
    return image(rgb, each - dark * (a < .06) + .10 * np.clip(l * 3, 0, 1) - .10 + noise(n, (1, .04), (12, .03), seed=5))


def check(a=(196, 40, 44), b=(236, 232, 224), n=256, cells=8):
    y, x = np.mgrid[:n, :n] * cells // n; k = ((x % 2) + (y % 2))[..., None] / 2; return Image.fromarray((np.array(b) * (1 - k) + np.array(a) * k).astype(np.uint8))


def stripes(cols, n=512, k=1, up=True):
    """Bands of colour side by side, `k` times over."""
    x = np.arange(n) * len(cols) * k // n % len(cols); a = np.array(cols, np.uint8)[x]; a = np.repeat(a[None], n, 0); a = a if up else a.transpose(1, 0, 2); return Image.fromarray(np.clip(a * (1 + noise(n, (30, .03), (2, .02), seed=3))[..., None], 0, 255).astype(np.uint8))


def tarp(cols, n=1024, seed=2):
    """A plastic sheet: soft creases from having been folded, scuffs, a hem; cols: the colours of its panels from left to right."""
    a = np.asarray(stripes(cols, n), float); y, x = np.mgrid[:n, :n] / n; fold = sum(-.10 * np.exp(-(np.abs(((q * k) % 1) - .5) / .004) ** 2) + .05 * np.exp(-(np.abs(((q * k) % 1) - .512) / .010) ** 2) for q, k in ((x, 6), (y, 5)))
    return Image.fromarray(np.clip(a * (1 + fold + noise(n, (60, .05), (9, .035), (2, .02), seed=seed))[..., None], 0, 255).astype(np.uint8))


LOOK = dict(
    Steel=_flat((198, 201, 204), .3, .85), Metal=_flat((206, 206, 206), .35, .7), Iron=_flat((88, 88, 92), .5, .5), CastIron=_grain((46, 46, 48), (2, .10), (20, .05), rough=.7, metal=.35), Brass=_flat((206, 160, 72), .3, .85), Gold=_flat((226, 178, 60), .28, .8), Copper=_flat((190, 110, 70), .35, .8),
    Tin=_grain((158, 162, 165), (30, .05), (3, .04), seed=5, rough=.45, metal=.55), Ash=_grain((166, 170, 173), (40, .04), (3, .03), seed=5, rough=.42, metal=.6), Chrome=_flat((205, 207, 210), .16, .95),
    Black=_flat((38, 38, 40), .5), Dark=_flat((62, 64, 68), .5), Hub=_flat((150, 152, 156), .45, .6), Rubber=_flat((44, 44, 46), .85), Tyre=_grain((40, 40, 42), (2, .08), (14, .05), rough=.88), Grey=_flat((140, 142, 146), .6), LightGrey=_flat((196, 198, 200), .5), White=_flat((236, 236, 230), .4, coat=.15), Cream=_flat((236, 222, 192), .6), Beige=_flat((206, 188, 158), .55),
    Red=_flat((186, 62, 52), .4, coat=.25), Orange=_flat((220, 118, 58), .45), Yellow=_flat((230, 186, 70), .45), Green=_flat((78, 138, 92), .5), Blue=_flat((82, 126, 172), .5, coat=.1), Sky=_flat((126, 178, 214), .5, coat=.1), Navy=_flat((44, 62, 96), .55), Pink=_flat((226, 128, 150), .5), Purple=_flat((122, 88, 168), .5), Teal=_flat((70, 140, 128), .55), Brown=_flat((110, 72, 46), .6), Lime=_flat((150, 180, 60), .5),
    GasGreen=_flat((146, 168, 66), .4, coat=.3), GasGrey=_flat((128, 130, 134), .45, .3), Glass=_flat((216, 230, 234), .04, .1, alpha=.22, double=True), Clear=_flat((226, 236, 240), .08, 0, alpha=.38, double=True), Water=_flat((120, 178, 206), .04, 0, alpha=.55, double=True), WaterBlue=_flat((112, 164, 208), .10, 0, alpha=.55, double=True), Ice=_flat((222, 238, 246), .10, 0, alpha=.72), Foam=_grain((246, 250, 252), (6, .03), (2, .03), rough=.8), Bag=_flat((240, 240, 238), .35, 0, alpha=.70, double=True), Bagged=_flat((240, 238, 232), .35, 0, alpha=.35, double=True),
    Wood=_wood((150, 100, 58)), Top=_wood((176, 122, 74), 9, rough=.55, coat=.1), Oak=_wood((196, 148, 96), 5, rough=.6), Teak=_wood((112, 70, 42), 6, rough=.65), Pale=_wood((214, 182, 136), 7), Board=_wood((142, 94, 54), 12), Crate=_wood((186, 146, 98), 8, rough=.85), Panel=_wood((168, 112, 64), 4),
    Bamboo=_grain((206, 172, 104), (40, .08), (2, .04), rough=.5, coat=.15), Rattan=lambda M, n: M(n, image=weave(), rough=.75), Mat=lambda M, n: M(n, image=weave((214, 190, 132), cells=26, dark=.35), rough=.9), Rope=_grain((190, 160, 112), (2, .14), (10, .05), rough=.95), String=_flat((222, 208, 176), .9), Burlap=lambda M, n: M(n, image=weave((184, 150, 104), cells=40, dark=.4), rough=.95), Card=_grain((196, 152, 100), (20, .03), (1.5, .03), rough=.85), Paper=_grain((226, 206, 170), (26, .03), (1, .02), rough=.85), Sheet=_flat((246, 244, 238), .8), EggTray=_grain((178, 162, 144), (2, .05), rough=.95),
    Clay=_grain((178, 100, 68), (30, .05), (2, .03), seed=33, rough=.8), Concrete=_grain((160, 158, 152), (30, .05), (2, .05), seed=7, rough=.92), Soil=_flat((66, 52, 42), .95), Coal=_grain((40, 40, 42), (3, .25), rough=.8), Leaf=_grain((70, 122, 58), (30, .10), (3, .05), seed=31, rough=.55, coat=.1, double=True), Leaf2=_grain((104, 152, 74), (30, .10), (3, .05), seed=32, rough=.55, coat=.1, double=True), Banana=_grain((84, 134, 58), (30, .06), (1, .05), seed=8, rough=.5, double=True),
    Soy=_flat((44, 28, 24), .15, coat=.6), Chilisauce=_flat((196, 36, 24), .3, coat=.4), Mustard=_flat((234, 178, 40), .3, coat=.4), Oil=_flat((226, 180, 60), .10, 0, coat=.6), Tea=_flat((158, 82, 30), .08, 0, alpha=.85, coat=.5), Fuel=_flat((232, 150, 40), .06, 0, alpha=.80), Milk=_flat((240, 232, 214), .3), Batter=_grain((240, 224, 180), (10, .02), rough=.35, coat=.2), Butter=_flat((246, 214, 110), .45), Cheese=_flat((244, 192, 78), .5), Choc=_grain((74, 42, 28), (2, .2), rough=.6), Nuts=_grain((206, 158, 94), (3, .16), rough=.7), Sesame=_grain((236, 224, 190), (2, .12), rough=.8), Sugar=_flat((248, 247, 242), .8), Onion=_grain((206, 214, 170), (3, .10), rough=.5), Scallion=_grain((92, 148, 62), (3, .20), rough=.55), Meat=_grain((150, 62, 52), (3, .20), (1, .1), rough=.5, coat=.2), Satay=_grain((128, 66, 34), (3, .22), (1, .1), rough=.45, coat=.3), RawMeat=_grain((206, 116, 106), (3, .14), rough=.4, coat=.3), Sausage=_flat((176, 62, 42), .35, coat=.3), Tofu=_grain((120, 66, 34), (4, .12), rough=.5, coat=.2), Cracker=_grain((238, 214, 164), (4, .06), (1, .04), rough=.8), Ginger=_grain((206, 172, 116), (5, .10), rough=.85), Chilli=_flat((200, 34, 26), .3, coat=.4), Tomato=_flat((206, 58, 38), .3, coat=.4), Bread=_grain((196, 128, 62), (14, .10), (3, .04), rough=.7), Pancake=lambda M, n: M(n, image=pancake(), rough=.65), Hair=_flat((58, 44, 38), .9), Egg=_grain((206, 150, 112), (6, .05), rough=.5), GasMark=_flat((236, 236, 230), .5), Motif=lambda M, n: M(n, image=motif(), rough=.3, coat=.3),
    Zinc=lambda M, n: M(n, image=rusted((178, 186, 190)), rough=.5, metal=.15, double=True), ZincOld=lambda M, n: M(n, image=rusted((166, 160, 152), amount=.42, seed=8), rough=.6, metal=.1, double=True), ZincDark=_flat((86, 90, 96), .5, .3, double=True), TarpBlue=lambda M, n: M(n, image=tarp([(58, 104, 168)]), rough=.55, double=True), TarpOrange=lambda M, n: M(n, image=tarp([(222, 116, 62)]), rough=.55, double=True), TarpMix=lambda M, n: M(n, image=tarp([(58, 104, 168), (222, 116, 62), (58, 104, 168)]), rough=.55, double=True), TarpYellow=lambda M, n: M(n, image=tarp([(236, 184, 58)]), rough=.55, double=True), TarpRed=lambda M, n: M(n, image=tarp([(186, 66, 58)]), rough=.55, double=True), Canvas=lambda M, n: M(n, image=tarp([(204, 190, 162)]), rough=.9, double=True), Awning=lambda M, n: M(n, image=stripes([(196, 48, 44), (240, 232, 216)]), rough=.7, double=True), AwningBlue=lambda M, n: M(n, image=stripes([(76, 122, 174), (238, 234, 222)]), rough=.7, double=True),
    Plaster=lambda M, n: M(n, image=stained((214, 206, 188), 3, amount=.35), rough=.93), Inner=lambda M, n: M(n, image=plaster((214, 208, 194)), rough=.93), Render=lambda M, n: M(n, image=stained((176, 174, 166), 5, amount=.5), rough=.94), Brick=lambda M, n: M(n, image=bricks(), rough=.9), Pave=lambda M, n: M(n, image=tiles((168, 166, 160), n=768, cols=6, rows=6, seed=9), rough=.92), Floor=lambda M, n: M(n, image=tiles((206, 200, 188), cols=4, rows=4), rough=.5, coat=.1), Slab=lambda M, n: M(n, image=stained((168, 166, 160), 7, amount=.35), rough=.93), Asphalt=_grain((92, 92, 94), (1, .10), (20, .05), rough=.95), Line=_flat((232, 230, 222), .8), Kuning=_flat((222, 176, 60), .6), Hitam=_flat((56, 56, 56), .6), BlueWall=lambda M, n: M(n, image=paint((96, 142, 176), 4, .8), rough=.7), WoodWall=lambda M, n: M(n, image=paint((186, 146, 98), 6, .3), rough=.8), Frame=_flat((66, 69, 73), .5, .3), Rack=_flat((230, 231, 232), .5, .2), Price=_flat((247, 225, 112), .6), Goods=lambda M, n: M(n, image=packets(), rough=.45), Door=_wood((134, 88, 54), 11), Trim=_flat((214, 210, 200), .7), Rail=_flat((64, 65, 68), .5, .4), Pipe=_flat((190, 190, 186), .6), Rolling=_flat((150, 168, 186), .5, .3), Cola=_flat((58, 28, 22), .15, coat=.5), Teh=_flat((170, 94, 36), .15, coat=.5), Orange2=_flat((236, 132, 40), .2, coat=.5), Soda=_flat((60, 150, 90), .2, coat=.5), Cap=_flat((200, 44, 40), .4))


def pancake(n=512):
    """The honeycombed face of a sweet martabak in its pan."""
    r = np.random.default_rng(3); im = Image.new("RGB", (n, n), (240, 196, 110)); d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, s = *r.uniform(0, n, 2), r.uniform(3, 13); d.ellipse((x - s, y - s, x + s, y + s), fill=(206, 146, 66)); d.ellipse((x - s * .7, y - s * .5, x + s * .7, y + s * .8), fill=(222, 168, 84))
    return Image.fromarray(np.clip(np.asarray(im, float) * (1 + noise(n, (30, .06), (2, .03), seed=2))[..., None], 0, 255).astype(np.uint8))


from barang import Store


class Lapak(Row):
    for _n, _c in (("handles", Cart), ("wok", Cart), ("burner", Cart), ("caster", Booth), ("clad", Booth), ("flap", Booth), *((q, Goods) for q in ("pad", "hollow", "ribbon", "buckle")), ("beam", Table), ("fuel", Table), *((q, Stall) for q in ("one", "piece", "bundle", "crate", "slats", "basket", "heap", "bag"))):
        locals()[_n] = vars(_c)[_n]

    def __init__(self, seed=6):
        Shop.__init__(self); self.r = np.random.default_rng(seed); self.fl = 0; self.info["seats"] = []; self.goods = []; self.T = [(np.eye(3), np.zeros(3), 1.)]; self.into = "Building"; self.shots = {}; self.lo, self.hi = np.full(3, 9e9), np.full(3, -9e9)

    # --- placing ---------------------------------------------------------------------------------------------------------------
    def put(self, mat, *meshes, node="Building"):
        node = self.into if node == "Building" else node; Q, t, s = self.T[-1]
        for m in meshes:
            if not len(m.t):
                continue
            assert np.isfinite(m.p).all() and np.isfinite(m.n).all(), mat
            if len(self.T) > 1:
                F_ = np.array([[0, 0, -1], [0, -1, 0], [1, 0, 0]], float); A = F_ @ Q @ F_.T; m = Mesh(m.p @ A.T * s + F_ @ t, m.t, m.n @ A.T, m.uv)
            w = np.stack([m.p[:, 2], -m.p[:, 1], -m.p[:, 0]], 1); self.lo, self.hi = np.minimum(self.lo, w.min(0)), np.maximum(self.hi, w.max(0)); self.B.add(node, mat, m)

    def packet(self, *q):
        """Packets are drawn all at once at the end, so each must remember where it was put."""
        n = len(self.goods); Store.packet(self, *q); Q, t, s = self.T[-1]
        if len(self.T) > 1:
            self.goods[n:] = [([Q @ np.asarray(p, float) * s + t for p in g[0]], Q @ np.asarray(g[1], float), g[2]) for g in self.goods[n:]]

    def P(self, x0, x1, y0, y1, z0, z1, along="x", mat="Wood", bevel=.005):
        self.plank(x0, x1, y0, y1, z0, z1, along, mat, bevel)

    @contextmanager
    def at(self, x=0, y=0, z=0, yaw=0, s=1., pitch=0, roll=0, node=None, solid=None):
        """Everything drawn inside stands at x, y, z, turned by yaw (degrees), and `s` times as large; node: gets a name of its own."""
        q = turn(np.radians(yaw), np.radians(pitch), np.radians(roll)); Q, t, k = self.T[-1]; p = Q @ np.array([x, y, z], float) * k + t; self.T.append((Q @ q, p, k * s)); old = self.into; n = {a: len(self.info[a]) for a in ("blocks", "seats")}
        if node:
            self.B.node(node, (-p[2], -p[1], p[0])); self.into = node
        yield self
        self.T.pop(); self.into = old; c, e = np.cos(np.radians(yaw)), np.sin(np.radians(yaw)); g = lambda a, b: (x + s * (c * a + e * b), z + s * (-e * a + c * b))
        keep = (abs(pitch) + abs(roll) < 1 and y < .5) if solid is None else solid; b = self.info["blocks"][n["blocks"]:]; del self.info["blocks"][n["blocks"]:]
        for v in b if keep else ():
            w = [g(i, j) for i in v[:2] for j in v[2:4]]; self.block(min(i for i, _ in w), max(i for i, _ in w), min(j for _, j in w), max(j for _, j in w), y + s * v[4], *(y + s * i for i in v[5:]))
        for v in self.info["seats"][n["seats"]:]:
            i, j = g(v[0], v[2]); v[:] = [round(float(i), 3), round(float(y + s * v[1]), 3), round(float(j), 3), round(float((v[3] + np.radians(yaw) + np.pi) % (2 * np.pi) - np.pi), 3)]

    def pivot(self, name, at, parent=None, **extras):
        Q, t, s = self.T[-1]; p = Q @ np.array(at, float) * s + t; self.B.node(name, (-p[2], -p[1], p[0]), parent, extras=extras or None)

    def pic(self, key, im, o, a=R, w=1., h=1., b=UP, rough=.6, glow=0, frame=None, deep=.0):
        """A picture on a flat piece; the same key is stored once. im: a picture or something that makes it."""
        if key not in self.shots:
            self.shots[key] = f"Gambar {key}"; i = im() if callable(im) else im; self.lamp(self.shots[key], (1, 1, 1), (1, 1, 1), glow, rough, i) if glow else self.M(self.shots[key], image=i, rough=rough); self.quiet.append(self.shots[key])
        o, a_, b_ = (np.asarray(v, float) for v in (o, a, b)); n = unit(np.cross(a_, b_)[None])[0]
        if deep:
            self.solid(frame or "Wood", rect(-.0, -.0, w, h), o - n * deep, a, b, deep * .96, back=True)
        k = np.array([0, .04, .35, .65, .96, 1]) if min(w, h) > .25 else np.array([0, 1.]); m = len(k); g = [(u, v) for v in k for u in k]                 # inner points, so that a frame does not darken it all
        self.put(self.shots[key], turn_in([o + a_ * w * u + b_ * h * v for u, v in g], [t for j in range(m - 1) for i in range(m - 1) for t in ((j * m + i, j * m + i + 1, j * m + m + i + 1), (j * m + i, j * m + m + i + 1, j * m + m + i))], np.tile(n, (m * m, 1)), [(.002 + .996 * u, .002 + .996 * v) for u, v in g]))

    def done(self, out, name, stand=None, kind="furniture", reach=.6, **more):
        if self.goods:
            self.stock()
        for _, m in list(self.B.parts):
            if m not in self.B.mats:
                if m in LOOK:
                    LOOK[m](self.M, m)
                elif m == "Sachet":
                    self.sachets()
                elif m == "Kaca":
                    self.lit("Kaca", pane(False), pane(True), .10)
                elif m in ("Lamp", "Neon", "Ember", "Lampion"):
                    self.lamp(m, *dict(Lamp=((.95, .92, .84), (1, .88, .66), 2.2), Neon=((1, .86, .55), (1, .74, .34), 2.4), Ember=((.80, .16, .03), (1, .26, .03), 1.6), Lampion=((.86, .54, .20), (1, .62, .26), 1.6))[m])
                else:
                    self.food(m)
        lost = {m for _, m in self.B.parts} - set(self.B.mats); assert not lost, lost
        size = self.hi - self.lo; s = [round(float(v), 2) for v in size]; st = stand or (round(float(self.lo[0] + self.hi[0]) / 2, 2), 0, round(float(self.hi[2]) + 1.1, 2))
        if any(m in ("Lamp", "Neon", "Ember") for _, m in self.B.parts) and kind == "furniture":
            more.setdefault("use", dict(on="Nyalakan lampu", off="Matikan lampu"))
        House.save(self, f"{out}/{name}.glb", dict(name=name, kind=kind, size=[s[0], round(float(self.hi[1]), 2), s[2]], stand=list(st), **self.info, **more), reach, (*self.quiet, "Leaf", "Leaf2", "Clear", "Bag", "Water", "Ice"))

    # --- small helpers -----------------------------------------------------------------------------------------------------------
    def disc(self, mat, x, y, z, r, t=.004, seg=28):
        self.lathe(mat, (x, y, z), [(0, 0), (0, r), (t, r), (t, 0)], seg)

    def cup(self, mat, x, y, z, r0, r1, h, t=.004, seg=24, fill=None, level=.8):
        """An open round vessel, r0 at the foot and r1 at the rim."""
        self.lathe(mat, (x, y, z), [(0, 0), (0, r0), (h - t, r1), (h, r1), (h, r1 - t), (t * 1.5, max(.001, r0 - t)), (t * 1.5, 0)], seg)
        if fill:
            r = r0 + (r1 - r0) * level - t; self.lathe(fill, (x, y + h * level, z), [(-.001, r), (0, r), (.0005, 0)], seg)

    def tub(self, mat, x, y, z, w, d, h, slope_=.9, t=.004, fill=None, level=.75, lid=None):
        """An open box with leaning sides."""
        a = lambda k, u: [np.array([x + i * (w * k / 2 - u), 0, z + j * (d * k / 2 - u)]) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; up = lambda q, v: q + np.array(UP) * (y + v); o0, o1, i0, i1 = a(slope_, 0), a(1, 0), a(slope_, t), a(1, t)
        for i in range(4):
            j = (i + 1) % 4; self.quad(mat, up(o0[i], 0), up(o0[j], 0), up(o1[j], h), up(o1[i], h)); self.quad(mat, up(i0[j], t), up(i0[i], t), up(i1[i], h), up(i1[j], h)); self.quad(mat, up(o1[i], h), up(o1[j], h), up(i1[j], h), up(i1[i], h))
        self.quad(mat, *(up(q, t) for q in i0)); self.quad(mat, *(up(q, 0) for q in o0[::-1]))
        if fill:
            k = slope_ + (1 - slope_) * level; f_a = [(w * k / 2 - t) * 2, (d * k / 2 - t) * 2]; self.mound(fill, x, z, y + h * level - .012, f_a[0], f_a[1], .022, seed=int(self.r.integers(1e6)))
        if lid:
            self.box(lid, x - w / 2 - .004, x + w / 2 + .004, y + h, y + h + .012, z - d / 2 - .004, z + d / 2 + .004)

    def sheaf(self, mat, x, y, z, n, l, r, spread, thick=.002, tip=None):
        """Sticks standing in something: skewers, straws, chopsticks, spoons."""
        for i in range(n):
            a = i * 2.4; u = np.sqrt((i + .5) / n); p = np.array([x + r * u * .6 * np.cos(a), y, z + r * u * .6 * np.sin(a)]); q = p + [spread * u * np.cos(a), l * self.r.uniform(.94, 1.03), spread * u * np.sin(a)]; m = mat if isinstance(mat, str) else mat[i % len(mat)]; self.rod(m, p, q, thick, 5)
            if tip == "spoon":
                with self.at(*q, yaw=np.degrees(a), solid=False):
                    self.lathe("Steel", (0, -.01, 0), [(0, .003), (.012, .013), (.030, .016), (.046, .009), (.050, 0)], 8)

    def legs(self, mat, w, d, h, r=.012, splay=.0, box_=False):
        for i in (-1, 1):
            for j in (-1, 1):
                self.bent(mat, [(i * w / 2, h, j * d / 2), (i * (w / 2 + splay / 2), h / 2, j * (d / 2 + splay / 2)), (i * (w / 2 + splay), 0, j * (d / 2 + splay))], r, 4 if box_ else 8, step=.6)

    def coil(self, mat, x, y, z, rad, r, turns, h=.0, wobble=.006):
        t = np.linspace(0, 2 * np.pi * turns, int(26 * turns)); k = t / t[-1]; self.bent(mat, np.stack([x + (rad + wobble * np.sin(t * 1.7)) * np.cos(t), y + r + h * k, z + (rad + wobble * np.cos(t * 1.3)) * np.sin(t)], 1), r, 6, step=.05)

    def hose(self, mat, pts, r=.008):
        self.bent(mat, smooth(pts, close=False, n=5), r, 7, step=.04)
