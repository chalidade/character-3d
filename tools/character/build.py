"""Build the playable character GLB from CC0 MakeHuman data, shaped to the reference sheet."""
import argparse
import numpy as np
from PIL import Image, ImageDraw
from face import Face, raster, smooth
from hair import Strands, strand_texture
from glb import GLB, smooth_normals
from mh import Proxy, apply_target, load_obj, load_rig, load_weights
from outfit import buckle, lum, nearest_weights, paint_shoes, recolour_suit, ring, stitch

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True, help="folder holding makehuman, makehuman-core, mpfb2, cmu-mocap")
ap.add_argument("--sheet", required=True, help="reference model sheet image")
ap.add_argument("--out", required=True)
ap.add_argument("--no-anim", action="store_true")
ap.add_argument("--no-face", action="store_true")
args = ap.parse_args()
MH, AS = args.src + "/makehuman/makehuman/data", args.src + "/makehuman-core/data"
RIG = args.src + "/mpfb2/src/mpfb/data/rigs/standard"
TEX = 1024
SCALE = 0.1 * 1.05         # base mesh is in decimetres; bring him to about 1.73 m

# --- body shape -------------------------------------------------------------
base, base_uv, base_faces = load_obj(f"{MH}/3dobjs/base.obj")
for t, a in {"macrodetails/asian-male-young": 1,
             "macrodetails/universal-male-young-averagemuscle-averageweight": 1,
             "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions": .4}.items():
    apply_target(base, f"{MH}/targets/{t}.target", a)
eye_verts = {s: sorted({i for grp, vi, _ in base_faces if grp == f"helper-{s}-eye" for i in vi}) for s in "lr"}
eye_mid = {s: base[eye_verts[s]].mean(0) for s in "lr"}
face = Face(args.sheet, base, eye_mid["l"], eye_mid["r"])
if not args.no_face:
    face.warp(base)

names, parent, heads, tails = load_rig(f"{RIG}/rig.mixamo.json", base, base_faces)
names = [n.split(":")[1] for n in names]
weights = load_weights(f"{RIG}/weights.mixamo.json", ["mixamorig:" + n for n in names], len(base))

shirt = Proxy(f"{AS}/clothes/male_casualsuit03", "male_casualsuit03")
shoes = Proxy(f"{AS}/clothes/shoes02", "shoes02")
hair = Proxy(f"{AS}/hair/short02", "short02")
eyes = Proxy(f"{AS}/eyes/high-poly", "high-poly")
lashes = Proxy(f"{AS}/eyelashes/eyelashes01", "eyelashes01")

ground = shoes.fit(base)[:, 1].min()


def world(p):
    return (p - [0, ground, 0]) * SCALE


# --- outfit -----------------------------------------------------------------
J = {n: i for i, n in enumerate(names)}
sv, sw = shirt.fit(base), shirt.skin(weights)
sf = [f[1:] for f in shirt.faces]
jm = Image.new("L", (1024, 1024))
jd = ImageDraw.Draw(jm)
parent_of = list(range(len(sv)))


def find(i):
    while parent_of[i] != i:
        parent_of[i] = parent_of[parent_of[i]]; i = parent_of[i]
    return i


for _, vi, _ in shirt.faces:
    for i in vi[1:]:
        parent_of[find(i)] = find(vi[0])
low_root = find(int(sv[:, 1].argmin()))
is_jeans = np.array([find(i) == low_root for i in range(len(sv))])
for _, vi, ti in shirt.faces:
    if is_jeans[vi[0]]:
        q = [(shirt.uv[k, 0] * 1024, (1 - shirt.uv[k, 1]) * 1024) for k in ti]
        jd.polygon(q, fill=255, outline=255, width=6)

CUT = .30                    # sleeves are rolled up to this fraction of the forearm
kept_skin, extra = set(), []
for side in ("Left", "Right"):
    e, h = heads[J[side + "ForeArm"]], heads[J[side + "Hand"]]
    L, ax = np.linalg.norm(h - e), (h - e) / np.linalg.norm(h - e)
    arm = np.sign(sv[:, 0]) == np.sign(e[0])
    t = (sv - e) @ ax / L
    arm &= np.linalg.norm(np.cross(sv - e, ax), axis=1) < .9
    sf = [f for f in sf if not any(arm[i] and t[i] > CUT + .03 for i in f[0])]
    bt = (base - e) @ ax / L
    near = (np.sign(base[:, 0]) == np.sign(e[0])) & (np.linalg.norm(np.cross(base - e, ax), axis=1) < .9)
    kept_skin |= set(np.where(near & (bt > CUT - .04) & (bt < 1.3))[0])
    pts = sv[arm & (t > CUT - .3) & (t < CUT + .12)]
    prof = [(-.30, -.03), (-.29, .02), (-.15, .035), (.05, .03), (.15, .01), (.17, -.03), (.14, -.10), (-.1, -.16)]
    extra.append(ring(e + ax * L * CUT, ax, np.array([0, 1.0, 0]), pts, .5, prof, max_ratio=1.12))

# tuck the shirt in: draw its lower edge onto the waistband and hide the join with a belt
BELT = .86
waist = np.array([0, BELT, sv[is_jeans & (np.abs(sv[:, 1] - BELT) < .25), 2].mean()])
jp = sv[is_jeans]
belt = ring(waist, np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), jp, .28,
            [(-.17, -.03), (-.17, .03), (0, .04), (.17, .03), (.17, -.03)], 40)
bd = belt[0][80:120] - waist
torso = ~is_jeans & (np.abs(sv[:, 0]) < 2.1) & (sv[:, 1] < 2.3)
d = sv[torso] - waist
th = np.arctan2(d[:, 0], d[:, 2])
bt = np.arctan2(bd[:, 0], bd[:, 2]); o = np.argsort(bt)
rb = np.interp(th, bt[o], np.hypot(bd[:, 0], bd[:, 2])[o], period=2 * np.pi)
r0 = np.hypot(d[:, 0], d[:, 2])
pull = 1 - smooth(sv[torso, 1], BELT + .05, BELT + 1.3)
r1 = r0 + (np.minimum(rb - .03 + .16 * smooth(sv[torso, 1], BELT, BELT + .35), r0) - r0) * pull
sv[torso, 0] = waist[0] + np.sin(th) * r1
sv[torso, 2] = waist[2] + np.cos(th) * r1
sf = [f for f in sf if is_jeans[f[0][0]] or not all(sv[i, 1] < BELT for i in f[0])]
sv[~is_jeans, 1] = np.maximum(sv[~is_jeans, 1], BELT - .12)
under = (np.abs(base[:, 0]) > .72) & (base[:, 1] < 5.75) & (base[:, 1] > 3.5)
hidden = (shirt.deleted | shoes.deleted | set(np.where(under)[0])) - kept_skin
# the waistband, belt and shirt hem all follow the hips so they stay together when he sits
k = (1 - smooth(np.abs(sv[:, 1] - BELT), .15, .75))[:, None] * (np.abs(sv[:, 0]) < 2.1)[:, None]
hips = np.zeros(len(names)); hips[J["Hips"]] = 1
sw = sw * (1 - k) + hips * k
body = [(vi, ti) for grp, vi, ti in base_faces if grp == "body" and not all(i in hidden for i in vi)]
nrm = smooth_normals(base, [f[1] for f in base_faces if f[0] == "body"])


def img(path, size=TEX, mode="RGB"):
    return Image.open(path).convert(mode).resize((size, size), Image.LANCZOS)


skin = np.asarray(img(f"{AS}/skins/young_asian_male/young_lightskinned_male_diffuse3.png", 2048)).astype(np.float32) / 255
if not args.no_face:
    skin, tone = face.paint(skin, base, nrm, base_uv, body)

g = GLB()
g.skeleton(names, parent, world(heads))
g.mesh("Body", world(base), base_uv, body, weights,
       g.material("Skin", g.texture(Image.fromarray((skin * 255).astype(np.uint8))), rough=.62), nrm)


def add(name, proxy, mat, faces=None, pos=None):
    g.mesh(name, world(proxy.fit(base) if pos is None else pos), proxy.uv,
           faces or [f[1:] for f in proxy.faces], proxy.skin(weights), mat)


# the cornea shell is fully transparent in the texture, so leave it out
eye_img = img(f"{AS}/eyes/materials/brown_eye.png", 512, "RGBA")
alpha = np.asarray(eye_img)[..., 3]


def opaque(ti):
    x, y = eyes.uv[ti].mean(0)
    return alpha[min(int((1 - y) * 512), 511), min(int(x * 512), 511)] > 128


e = np.asarray(eye_img)[..., :3].astype(np.float32) / 255
sat = smooth(e.max(-1) - e.min(-1), .12, .3)[..., None]          # iris is the saturated part
eye_tex = (np.clip(e * [.9, .87, .84] * (1 - sat) + e.mean(-1, keepdims=True) * [.62, .47, .38] * sat, 0, 1) * 255).astype(np.uint8)
add("Eyes", eyes, g.material("Eyes", g.texture(Image.fromarray(eye_tex)), rough=.2),
    [f[1:] for f in eyes.faces if opaque(f[2])])

# --- hair -------------------------------------------------------------------
hv = hair.fit(base)
rel = (hv - face.mid) / face.k                       # portrait pixels, y up from the eyes
front = smooth(hv[:, 2], face.mid[2] - 1.0, face.mid[2] - .4) * (1 - smooth(np.abs(rel[:, 0]), 120, 190))
low, line, top = 150, 222, rel[:, 1].max()
hv[:, 1] += front * np.where(rel[:, 1] < low, line - low, (line - low) * (top - rel[:, 1]) / (top - low)) * face.k
hi = img(f"{AS}/hair/short02/short02_diffuse.png", 1024, "RGBA")
hl = lum(hi)
hc = np.clip((.145 + .22 * (hl - .25))[..., None] * [1.0, .96, .91], .03, 1)
cap_tex = Image.fromarray((np.dstack([hc, np.asarray(hi)[..., 3:] / 255]) * 255).astype(np.uint8))
add("HairCap", hair, g.material("HairCap", g.texture(cap_tex, "PNG"), rough=.7, alpha="MASK", cutoff=.4, double=True), pos=hv)
centre = np.array([0, face.mid[1] + .25, hv[:, 2].mean()])
st = Strands(hv, centre)
v, uv, f = st.style()
hw = np.zeros((len(v), len(names))); hw[:, J["Head"]] = 1
n = v - centre; n /= np.linalg.norm(n, axis=1, keepdims=True)
g.mesh("Hair", world(v), uv, [(q, q) for q in f], hw,
       g.material("Hair", g.texture(strand_texture(), "PNG"), rough=.55, alpha="MASK", cutoff=.45, double=True), n)

# --- clothes ----------------------------------------------------------------
c = f"{AS}/clothes/male_casualsuit03/male_casualsuit03_"
suit = recolour_suit(Image.open(c + "diffuse.png"), Image.open(c + "ao.png"), 2048, (.235, .235, .225), (.175, .185, .215), jm)
sn = smooth_normals(sv, [f[0] for f in sf])
P, N, _ = raster(1024, 1024, shirt.uv, [f for f in sf if not is_jeans[f[0][0]]], sv, sn)
suit = stitch(suit, P, N, BELT)
cloth = g.material("Clothes", g.texture(suit), rough=.92, normal=g.texture(img(c + "normal.png")), nscale=.8, double=True)
g.mesh("Clothes", world(sv), shirt.uv, sf, sw, cloth)
plain = g.material("Cuffs", color=(.036, .036, .033, 1), rough=.92, double=True)
for i, (v, uv, f) in enumerate(extra):
    g.mesh(f"Cuff{i}", world(v), uv, [(p, p) for p in f], nearest_weights(v, sv, sw), plain)

leather = g.material("Belt", color=(.012, .011, .010, 1), rough=.5, double=True)
g.mesh("Belt", world(belt[0]), belt[1], [(p, p) for p in belt[2]], np.tile(hips, (len(belt[0]), 1)), leather)
bz = belt[0][80:120][:, 2].max() + .02
bv, bf = buckle(np.array([0, BELT, bz]))
g.mesh("Buckle", world(bv), np.zeros((len(bv), 2)), [(p, [0] * 4) for p in bf], np.tile(hips, (len(bv), 1)),
       g.material("Metal", color=(.25, .24, .22, 1), rough=.35))
pv = shoes.fit(base)
P, _ = raster(1024, 1024, shoes.uv, [f[1:] for f in shoes.faces], pv)
shoe = paint_shoes(lum(img(f"{AS}/clothes/shoes02/shoes02_diffuse.png")), P[..., 1] - ground)
add("Shoes", shoes, g.material("Shoes", g.texture(shoe), rough=.85))
if not args.no_anim:
    from clips import add_clips
    add_clips(g, args.src + "/cmu-mocap/data", names, parent, world(heads), world(tails), world(pv), world(sv[is_jeans]), sw[is_jeans])
g.save(args.out)
print(args.out, len(g.bin) // 1024, "KB, height", round(world(base[:13380])[:, 1].max(), 3))
