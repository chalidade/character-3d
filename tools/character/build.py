"""Build the playable character GLB from CC0 MakeHuman data, shaped to the reference sheet."""
import argparse
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
from anim import BVH, Skeleton, face_forward
from face import Face, raster, smooth
from hair import Strands, strand_texture
from glb import GLB, smooth_normals
from mh import Proxy, apply_target, load_obj, load_rig, load_weights, lengthen, thicken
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
             "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions": .4,
             # the sheet shows broad shoulders over a straight waist
             "measure/measure-shoulder-dist-incr": .4, "torso/torso-vshape-incr": .4, "hip/hip-scale-horiz-incr": .35,
             # open, alert eyes
             "expression/units/asian/eye-left-opened-up": .35, "expression/units/asian/eye-right-opened-up": .35,
             "armslegs/l-upperarm-shoulder-muscle-decr": .5, "armslegs/r-upperarm-shoulder-muscle-decr": .5}.items():
    apply_target(base, f"{MH}/targets/{t}.target", a)
# A lean trunk, and arms in the proportions of common game characters. Measured on five open models
# (three.js and three-vrm samples), as a share of body height: upper arm 15 %, forearm 13.5 %,
# hand 10.5 %, palm 5 %; the arm is thickest at the shoulder and tapers all the way to the wrist.
bones, _, at, _ = load_rig(f"{RIG}/rig.mixamo.json", base, base_faces)
at = {n.split(":")[1]: p for n, p in zip(bones, at)}
trunk = smooth(base[:, 1], .7, 1.5) * (1 - smooth(base[:, 1], 3.2, 4.2)) * (1 - smooth(np.abs(base[:, 0]), 1.7, 2.1))
base[:, 2] -= (base[:, 2] - at["Spine1"][2]) * .12 * trunk
chest = smooth(base[:, 1], 1.2, 2.7) * (1 - smooth(base[:, 1], 3.6, 4.4))
belly = smooth(base[:, 1], .1, .9) * (1 - smooth(base[:, 1], 1.4, 2.9))
base[:, 2] -= (base[:, 2] - at["Spine1"][2]) * .09 * belly * (1 - smooth(np.abs(base[:, 0]), 2.1, 2.6))
base[:, 0] *= 1 + (-.02 * chest - .12 * belly) * (1 - smooth(np.abs(base[:, 0]), 2.1, 2.6))
for s in ("Left", "Right"):
    arm, elbow, wrist, tip = (at[s + n] for n in ("Arm", "ForeArm", "Hand", "HandMiddle1"))
    hand = smooth((base - wrist) @ (tip - wrist) / ((tip - wrist) @ (tip - wrist)), -.1, .3) * (np.linalg.norm(base - tip, axis=1) < 1.6)
    thicken(base, [arm, elbow, wrist], [1.10, 1.10, 1.32], .9, .5)
    base += (base - wrist) * (-.06 * hand)[:, None]
    lengthen(base, [arm, elbow, wrist], [.07, -.055], .4)
    hip, knee, ankle = (at[s + n] for n in ("UpLeg", "Leg", "Foot"))
    thicken(base, [hip, knee, ankle], [1.08, 1.13, 1.0], 1.5, .4)
eye_verts = {s: sorted({i for grp, vi, _ in base_faces if grp == f"helper-{s}-eye" for i in vi}) for s in "lr"}
eye_mid = {s: base[eye_verts[s]].mean(0) for s in "lr"}
face = Face(args.sheet, base, eye_mid["l"], eye_mid["r"])
if not args.no_face:
    face.warp(base)
    face.jaw(base)

HEAD = 1.15                 # the drawn head is this much larger than the base mesh's
head_base = base.copy()     # everything on the head is fitted and painted at the original size, then grown
chin = np.array([0, face.mid[1] - 1.05, 0])


def grow(p):
    w = smooth(p[:, 1], chin[1] - .35, chin[1] + .15) * (np.abs(p[:, 0]) < 1.4)
    return p + (w * (HEAD - 1))[:, None] * (p - chin)


base = grow(base)
chin_low = grow(np.array([[0, face.mid[1] - 1.236, face.mid[2]]]))[0]      # underside of the chin
names, parent, heads, tails = load_rig(f"{RIG}/rig.mixamo.json", base, base_faces)
names = [n.split(":")[1] for n in names]
weights = load_weights(f"{RIG}/weights.mixamo.json", ["mixamorig:" + n for n in names], len(base))

shirt = Proxy(f"{AS}/clothes/male_casualsuit03", "male_casualsuit03")
shoes = Proxy(f"{AS}/clothes/shoes02", "shoes02")
hair = Proxy(f"{AS}/hair/short02", "short02")
eyes = Proxy(f"{AS}/eyes/high-poly", "high-poly")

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

def even_sleeve(side, end):
    """Give a sleeve a round, even girth that tapers from the shoulder to the cuff."""
    s, e, h = (heads[J[side + n]] for n in ("Arm", "ForeArm", "Hand"))
    U = np.linalg.norm(e - s); ux = (e - s) / U; ax = (h - e) / np.linalg.norm(h - e)
    along = np.where((sv - e) @ ax > 0, 1 + (sv - e) @ ax / U, (sv - s) @ ux / U)
    foot = np.where(along[:, None] > 1, e + np.outer((sv - e) @ ax, ax), s + np.outer((sv - s) @ ux, ux))
    r = np.linalg.norm(sv - foot, axis=1)
    own = (np.sign(sv[:, 0]) == np.sign(e[0])) & (along > .1) & (r < 1.2) & ~is_jeans
    grid = np.linspace(.3, 1.3, 11)
    have = np.array([r[own & (np.abs(along - c) < .09)].mean() for c in grid])
    want = np.interp(grid, [.3, .6, 1, 1.3], [.66, .615, .575, .56])
    fix = np.interp(along, grid, want / have) - 1
    even = np.interp(along, grid, want) / np.maximum(r, 1e-6) - 1
    round_ = .5 + .5 * smooth(along, .9, 1.1)             # fully round where the cuff sits
    sv[:] += (sv - foot) * ((fix + round_ * (even - fix)) * own * smooth(along, .15, .45) * (1 - smooth(along, end - .1, end)))[:, None]


CUT = .30                    # sleeves are rolled up to this fraction of the forearm
kept_skin, elbow_skin, extra = set(), set(), []
for side in ("Left", "Right"):
    e, h = heads[J[side + "ForeArm"]], heads[J[side + "Hand"]]
    L, ax = np.linalg.norm(h - e), (h - e) / np.linalg.norm(h - e)
    arm = np.sign(sv[:, 0]) == np.sign(e[0])
    t = (sv - e) @ ax / L
    arm &= np.linalg.norm(np.cross(sv - e, ax), axis=1) < .9
    even_sleeve(side, 1.4)
    sf = [f for f in sf if not all(arm[i] and t[i] > CUT + .04 for i in f[0])]
    past = arm & (t > CUT + .04)                        # the sleeve ends in one clean edge inside the cuff
    sv[past] -= np.outer((t[past] - CUT - .04) * L, ax)
    t = np.minimum(t, np.where(arm, CUT + .04, t))
    bt = (base - e) @ ax / L
    near = (np.sign(base[:, 0]) == np.sign(e[0])) & (np.linalg.norm(np.cross(base - e, ax), axis=1) < .9)
    kept_skin |= set(np.where(near & (bt > CUT + .04) & (bt < 1.3))[0])
    elbow_skin |= set(np.where(near & (bt > -.5) & (bt <= CUT + .04))[0])
    pts = sv[arm & (t > CUT - .3) & (t < CUT + .12)]
    prof = [(-.30, -.05), (-.29, .01), (-.15, .025), (.05, .02), (.15, 0), (.17, -.04), (.14, -.10), (-.1, -.16)]
    under_cuff = np.where(arm & (t > CUT - .09))[0]     # and stays inside it all round
    out = sv[under_cuff] - e; out -= np.outer(out @ ax, ax)
    far = np.linalg.norm(out, axis=1)
    sv[under_cuff] -= out * np.maximum(1 - .9 * np.median(far) / far, 0)[:, None]
    # from just below the elbow on, sleeve, cuff and skin all follow the forearm alone
    fore = np.eye(len(names))[J[side + "ForeArm"]]
    for w, along, own in ((sw, t, arm), (weights, bt, near & (bt < .6))):
        k = (smooth(along, .02, CUT - .14) * own)[:, None]
        w[:] = w * (1 - k) + fore * k
    extra.append(ring(e + ax * L * CUT, ax, np.array([0, 1.0, 0]), pts, .5, prof, max_ratio=1.05))

# Shape the shoulders as they look with the arms down, then carry that back to the rest pose.
# The drawn outline from collar over the shoulder to the elbow: (half-width, height), chin to sole = 1.
OUTLINE = np.array([(.086, .993), (.111, .972), (.142, .957), (.160, .9445), (.171, .931), (.1776, .917), (.183, .903), (.189, .877),
                    (.193, .821), (.200, .770)])
OUTLINE[:, 0] *= .94                    # the user wants him slimmer than the drawing
PIVOT = np.array([.09, .84])
sk = Skeleton(names, parent, heads, tails, None)
stand = BVH(f"{args.src}/cmu-mocap/data/016/16_01.bvh")
W, r = face_forward(*sk.retarget(stand, 3, 4, slice(0, 12)))
sk.square_up(W[0])
offset = sk.fk(W, r)[0] - np.einsum("jab,jb->ja", W[0], heads)
Mr, Mt = np.einsum("vj,jab->vab", sw, W[0]), sw @ offset
posed = np.einsum("vab,vb->va", Mr, sv) + Mt
near = np.min([np.linalg.norm(posed - (W[0, J[n]] @ heads[J[n]] + offset[J[n]]), axis=1) for n in ("LeftArm", "RightArm")], 0)
mask = (1 - smooth(near, .8, 1.6)) * smooth(np.abs(sv[:, 0]), .75, 1.15) * ~is_jeans
edges = np.array([(a, b) for f in sf for a, b in zip(f[0], f[0][1:] + f[0][:1])]); edges = np.vstack([edges, edges[:, ::-1]])
deg = np.maximum(np.bincount(edges[:, 0], minlength=len(sv)), 1)[:, None]
calm = .5 * smooth(sv[:, 1], 1.2, 1.8) * (1 - smooth(sv[:, 1], 4.2, 4.8)) * (1 - smooth(np.abs(sv[:, 0]), 2.0, 2.4)) * ~is_jeans * smooth(np.abs(sv[:, 0]), .35, .9)
mask = np.maximum(mask, calm)                # and iron the lumps out of the front, sides and back
for _ in range(14):
    avg = np.zeros_like(posed); np.add.at(avg, edges[:, 0], posed[edges[:, 1]])
    posed += (avg / deg - posed) * .6 * mask[:, None]
tall = chin_low[1] - ground
top = W[0, J["Head"]] @ chin_low + offset[J["Head"]]
tris = np.array([(f[0][0], f[0][i], f[0][i + 1]) for f in sf for i in range(1, len(f[0]) - 1) if not is_jeans[f[0][0]]])
bary = np.array([(i, j, 5 - i - j) for i in range(6) for j in range(6 - i)]) / 5


def polar(p, sg):
    d = np.stack([(p[:, 0] - top[0]) * sg / tall, 1 + (p[:, 1] - top[1]) / tall], 1) - PIVOT
    return np.degrees(np.arctan2(d[:, 0], d[:, 1])), np.hypot(*d.T)


drawn = OUTLINE - PIVOT
drawn_at, drawn_r = np.degrees(np.arctan2(*drawn.T)), np.hypot(*drawn.T)
for _ in range(2):
    for sg in (1, -1):
        angle, radius = polar(np.einsum("kb,tba->tka", bary, posed[tris]).reshape(-1, 3), sg)
        grid = np.arange(-40, 160, 4.0)
        have = np.array([radius[np.abs(angle - g) < 3].max(initial=1e-6) for g in grid])
        want = np.interp(grid, drawn_at, drawn_r)
        fit = np.interp(grid, [4, 16, 75, 105], [0, 1, 1, 0])
        ratio = gaussian_filter(1 + (want / have - 1) * fit, .7)
        angle, radius = polar(posed, sg)
        g = np.interp(angle, grid, ratio, left=1, right=1)
        k = (g - 1) * smooth(radius / np.interp(angle, grid, have), .35, .9) * ~is_jeans * (1 - sw[:, J["Neck"]] - sw[:, J["Head"]]) * ((posed[:, 0] - top[0]) * sg > 0)
        centre = top[:2] + (PIVOT * [sg, 1] - [0, 1]) * tall
        posed[:, :2] += (posed[:, :2] - centre) * k[:, None]
        mask = np.maximum(mask, np.abs(k) > 1e-4)
move = mask > 0
sv[move] = np.linalg.solve(Mr[move], (posed - Mt)[move][..., None])[..., 0]
for side in ("Left", "Right"):
    even_sleeve(side, 1.05)

# tuck the shirt in: draw its lower edge onto the waistband and hide the join with a belt
BELT = .86
waist = np.array([0, BELT, sv[is_jeans & (np.abs(sv[:, 1] - BELT) < .25), 2].mean()])
jp = sv[is_jeans]
jp = jp[np.abs(jp[:, 1] - BELT) < .12]
half, deep = np.abs(jp[:, 0]).max(), np.ptp(jp[:, 2]) / 2
waist[2] = jp[:, 2].min() + deep
t = np.linspace(0, 2 * np.pi, 240)
oval = lambda c: np.sign(c) * np.abs(c) ** .8               # a slightly squared ellipse
hoop = waist + np.stack([(half + .08) * oval(np.sin(t)), 0 * t, (deep + .08) * oval(np.cos(t))], 1)
belt = ring(waist, np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), hoop, .14,
            [(-.17, -.03), (-.17, .03), (0, .04), (.17, .03), (.17, -.03)], 40)
bd = belt[0][80:120] - waist
torso = ~is_jeans & (np.abs(sv[:, 0]) < 2.1) & (sv[:, 1] < 2.3)
d = sv[torso] - waist
th = np.arctan2(d[:, 0], d[:, 2])
bt = np.arctan2(bd[:, 0], bd[:, 2]); o = np.argsort(bt)
rb = np.interp(th, bt[o], np.hypot(bd[:, 0], bd[:, 2])[o], period=2 * np.pi)
r0 = np.hypot(d[:, 0], d[:, 2])
pull = 1 - smooth(sv[torso, 1], BELT + .05, BELT + 1.3)
r1 = r0 + (np.minimum(rb - .07 + .20 * smooth(sv[torso, 1], BELT, BELT + .35), r0) - r0) * pull
sv[torso, 0] = waist[0] + np.sin(th) * r1
sv[torso, 2] = waist[2] + np.cos(th) * r1
sf = [f for f in sf if is_jeans[f[0][0]] or not all(sv[i, 1] < BELT for i in f[0])]
sv[~is_jeans, 1] = np.maximum(sv[~is_jeans, 1], BELT - .12)
under = (np.abs(base[:, 0]) > .60) & (base[:, 1] < 5.75) & (base[:, 1] > 3.5)
hidden = (shirt.deleted | shoes.deleted | elbow_skin | set(np.where(under)[0])) - kept_skin
# the waistband, belt and shirt hem all follow the hips so they stay together when he sits
k = (1 - smooth(np.abs(sv[:, 1] - BELT), .15, .75))[:, None] * (np.abs(sv[:, 0]) < 2.1)[:, None]
hips = np.zeros(len(names)); hips[J["Hips"]] = 1
sw = sw * (1 - k) + hips * k
body = [(vi, ti) for grp, vi, ti in base_faces if grp == "body" and not all(i in hidden for i in vi)]
nrm = smooth_normals(base, [f[1] for f in base_faces if f[0] == "body"])


def img(path, size=TEX, mode="RGB"):
    return Image.open(path).convert(mode).resize((size, size), Image.LANCZOS)


def cap(hv):
    """The hair cap raised to the drawn hairline, and its texture."""
    rel = (hv - face.mid) / face.k                       # portrait pixels, y up from the eyes
    front = smooth(hv[:, 2], face.mid[2] - 1.0, face.mid[2] - .4) * (1 - smooth(np.abs(rel[:, 0]), 120, 190))
    low, line, top = 150, 222, rel[:, 1].max()
    hv[:, 1] += front * np.where(rel[:, 1] < low, line - low, (line - low) * (top - rel[:, 1]) / (top - low)) * face.k
    hi = img(f"{AS}/hair/short02/short02_diffuse.png", 1024, "RGBA")
    hc = np.clip((.085 + .55 * (lum(hi) - .25))[..., None] * [1.0, .96, .91], .02, 1)
    ha = np.asarray(hi)[..., 3].astype(np.float32) / 255
    ha *= smooth(gaussian_filter(ha, 5), .3, .5)          # drop stray specks along the hairline
    return Image.fromarray((np.dstack([hc, ha]) * 255).astype(np.uint8)), hv


def scalp(skin, P, C, cap_img, hv):
    """Hair roots painted on the skin under the cap, thinning out past its edge."""
    Q, qc = raster(512, 512, hair.uv, [f[1:] for f in hair.faces], hv)
    solid = np.asarray(cap_img.resize((512, 512)))[..., 3] > 110
    mid = np.array([0, face.mid[1] + .25, hv[:, 2].mean()])
    ray = lambda p: (p - mid) / np.linalg.norm(p - mid, axis=-1, keepdims=True)     # seen from inside the head
    tree = cKDTree(ray(Q[(qc > 0) & solid]))
    head = (C > 0) & (P[..., 1] > face.mid[1] - 1.4)
    d = np.full(C.shape, 9, np.float32)
    d[head] = tree.query(ray(P[head]))[0]
    rng = np.random.default_rng(8)
    n = rng.normal(size=C.shape).astype(np.float32)
    hairs = gaussian_filter(n, (4, .8)); hairs /= hairs.std()
    root = 1 - smooth(d + .012 * hairs, .012, .06)
    root = (root * (1 - smooth(np.abs(P[..., 0]), .74, .80)))[..., None]   # not on the ears
    return skin * (1 - .9 * root) + np.array([.10, .085, .075]) * .9 * root


def skin_surface(plain, P, C, mid):
    """Relief (creases, knuckles, veins) as a normal map, and where the skin is oily or dry."""
    l = plain.mean(-1)
    h = gaussian_filter(l, .8) - gaussian_filter(l, 7)
    h = np.clip(h, -.06, .06) * 7 * C
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    q = P - mid
    spot = lambda x, y, rx, ry: np.exp(-((np.abs(q[..., 0]) - x) / rx) ** 2 - ((q[..., 1] - y) / ry) ** 2) * (q[..., 2] > -.5)
    rough = .60 - .13 * spot(0, .55, .35, .22) - .15 * spot(0, -.25, .13, .30) - .07 * spot(.42, -.25, .18, .16)
    rough -= .20 * spot(0, -.71, .20, .09)               # lips
    pores = l - gaussian_filter(l, 3)
    rough = np.clip(rough - np.clip(pores, -.05, .05) * 1.2, .3, .8)
    small = lambda a: Image.fromarray((a * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
    return Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)), small(np.dstack([np.ones_like(rough), rough, np.zeros_like(rough)]))


# --- expressions: MakeHuman face units combined into the shapes the game uses ----
UNITS = dict(
    blinkL={"eye-left-closure": 1}, blinkR={"eye-right-closure": 1},
    eyesWide={"eye-left-opened-up": 1, "eye-right-opened-up": 1},
    squint={"eye-left-slit": 1, "eye-right-slit": 1},
    browUp={"eyebrows-left-up": 1, "eyebrows-right-up": 1},
    browInnerUp={"eyebrows-left-inner-up": 1, "eyebrows-right-inner-up": 1},
    browDown={"eyebrows-left-down": 1, "eyebrows-right-down": 1},
    smile={"mouth-corner-puller": .5, "mouth-retraction": .25},
    frown={"mouth-depression": 1},
    mouthOpen={"mouth-open": .65},
    mouthWide={"mouth-retraction": 1},
    pucker={"mouth-pursing": 1},
    sneer={"nose-left-elevation": 1, "nose-right-elevation": 1},
)
shapes = {}
for name, parts in UNITS.items():
    d = np.zeros_like(base)
    for unit, amount in parts.items():
        apply_target(d, f"{MH}/targets/expression/units/asian/{unit}.target", amount)
    shapes[name] = d


def morphs(pos_of, faces, only=None):
    """Position and normal deltas of a mesh for every expression shape."""
    p0 = grow(pos_of(head_base)); n0 = smooth_normals(p0, faces)
    out = {}
    for name, d in shapes.items():
        p = grow(pos_of(head_base + d))
        if only is None or name in only:
            out[name] = ((p - p0) * SCALE, smooth_normals(p, faces) - n0)
    return out


skin_verts = head_base[sorted({i for vi, _ in body for i in vi})]
skin_verts = skin_verts[np.abs(skin_verts[:, 1] - face.mid[1]) < .4]
roots = []
for grp in sorted({f[0] for f in base_faces if "eyelashes" in f[0]}):     # lid edges as smooth curves
    q = head_base[sorted({i for g0, vi, _ in base_faces if g0 == grp for i in vi})]
    gap = np.linalg.norm(q[:, None] - skin_verts[None], axis=-1).min(1)
    q = q[gap < .006 + np.percentile(gap, 25)]
    q = q[np.argsort(q[:, 0])]
    x = np.linspace(q[0, 0], q[-1, 0], 160)
    roots.append(np.stack([x] + [np.polyval(np.polyfit(q[:, 0], q[:, k], 4), x) for k in (1, 2)], 1))
roots = np.concatenate(roots)
skin = np.asarray(img(f"{AS}/skins/young_asian_male/young_lightskinned_male_diffuse3.png", 2048)).astype(np.float32) / 255
plain_skin = skin
if not args.no_face:
    skin, tone = face.paint(skin, head_base, nrm, base_uv, body, roots)
SP, SC = raster(*skin.shape[1::-1], base_uv, body, head_base)
cap_img, cap_at = cap(hair.fit(head_base))
skin = scalp(skin, SP, SC, cap_img, cap_at)
near = distance_transform_edt(SC == 0, return_distances=False, return_indices=True)
skin = skin[near[0], near[1]]                         # no background colour bleeding in at the seams
relief, gloss = skin_surface(plain_skin, SP, SC, face.mid)

g = GLB()
g.skeleton(names, parent, world(heads))
g.mesh("Body", world(base), base_uv, body, weights,
       g.material("Skin", g.texture(Image.fromarray((skin * 255).astype(np.uint8))), rough=1,
                  normal=g.texture(relief), nscale=1, roughmap=g.texture(gloss)), nrm,
       morphs(lambda b: b, [f[1] for f in base_faces if f[0] == "body"]))


def add(name, proxy, mat, faces=None, pos=None, normals=None, expressive=False):
    faces = faces or [f[1:] for f in proxy.faces]
    g.mesh(name, world(grow(proxy.fit(head_base)) if pos is None else pos), proxy.uv, faces, proxy.skin(weights), mat, normals,
           morphs(proxy.fit, [f[0] for f in faces]) if expressive else None)


# the cornea shell is fully transparent in the texture, so leave it out
eye_img = img(f"{AS}/eyes/materials/brown_eye.png", 512, "RGBA")
alpha = np.asarray(eye_img)[..., 3]


def opaque(ti):
    x, y = eyes.uv[ti].mean(0)
    return alpha[min(int((1 - y) * 512), 511), min(int(x * 512), 511)] > 128


e = np.asarray(eye_img)[..., :3].astype(np.float32) / 255
sat = smooth(e.max(-1) - e.min(-1), .12, .3)[..., None]          # iris is the saturated part
eye_tex = (np.clip(e * [.9, .87, .84] * (1 - sat) + e.mean(-1, keepdims=True) * [1.75, 1.30, .98] * sat, 0, 1) * 255).astype(np.uint8)
add("Eyes", eyes, g.material("Eyes", g.texture(Image.fromarray(eye_tex)), rough=.08),
    [f[1:] for f in eyes.faces if opaque(f[2])])

teeth = Proxy(f"{AS}/teeth/teeth_base", "teeth_base")
tongue = Proxy(f"{AS}/tongue/tongue01", "tongue01")
tp = teeth.fit(head_base); tp = grow((tp - face.mid) * [.66, 1, 1] + face.mid - [0, 0, .05])      # keep them clear of the lips
add("Teeth", teeth, g.material("Teeth", g.texture(img(f"{AS}/teeth/teeth_base/teeth.png", 256)), rough=.35), pos=tp, expressive=True)
add("Tongue", tongue, g.material("Tongue", g.texture(img(f"{AS}/tongue/tongue01/tongue01_diffuse.png", 128)), rough=.5), expressive=True)

lashes = Proxy(f"{AS}/eyelashes/eyelashes01", "eyelashes01")
la = np.asarray(img(f"{AS}/eyelashes/eyelashes01/eyelashes01.png", 512, "RGBA"))[..., 3]
lash_tex = Image.fromarray(np.dstack([np.full((512, 512, 3), 18, np.uint8), la]))
lash0 = lashes.fit(head_base)
short = (roots[cKDTree(roots).query(lash0)[1]] - lash0) * .5       # short lashes, as drawn
lash_fit, lashes.fit = lashes.fit, lambda b: lash_fit(b) + short
add("Lashes", lashes, g.material("Lashes", g.texture(lash_tex, "PNG"), rough=.9, alpha="BLEND", double=True), expressive=True)

# --- hair -------------------------------------------------------------------
hv = cap_at
centre = np.array([0, face.mid[1] + .25, hv[:, 2].mean()])
radial = lambda p: (p - centre) / np.linalg.norm(p - centre, axis=1, keepdims=True)
add("HairCap", hair, g.material("HairCap", g.texture(cap_img, "PNG"), rough=.7, alpha="MASK", cutoff=.4, double=True), pos=grow(hv),
    normals=radial(hv))
st = Strands(hv, centre)
v, uv, f = st.style()
hw = np.zeros((len(v), len(names))); hw[:, J["Head"]] = 1
g.mesh("Hair", world(grow(v)), uv, [(q, q) for q in f], hw,
       g.material("Hair", g.texture(strand_texture(), "PNG"), rough=.6, alpha="MASK", cutoff=.45, double=True), radial(v))

# --- clothes ----------------------------------------------------------------
c = f"{AS}/clothes/male_casualsuit03/male_casualsuit03_"
suit = recolour_suit(Image.open(c + "diffuse.png"), Image.open(c + "ao.png"), 2048, (.285, .285, .28), (.23, .235, .255), jm)
sn = smooth_normals(sv, [f[0] for f in sf])
on_arm = sum(sw[:, J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm"))[:, None]
P, N, A, _ = raster(1024, 1024, shirt.uv, [f for f in sf if not is_jeans[f[0][0]]], sv, sn, on_arm)
suit = stitch(suit, P, N, A[..., 0], BELT)
cloth = g.material("Clothes", g.texture(suit), rough=.92, normal=g.texture(img(c + "normal.png")), nscale=.5, double=True)
g.mesh("Clothes", world(sv), shirt.uv, sf, sw, cloth)
plain = g.material("Cuffs", color=(.056, .056, .054, 1), rough=.92, double=True)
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
g.occlude(lambda name: name not in ("Hair", "Lashes"))
g.save(args.out)
print(args.out, len(g.bin) // 1024, "KB, height", round(world(base[:13380])[:, 1].max(), 3))
