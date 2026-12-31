"""Build the playable character GLB from CC0 MakeHuman data, shaped to the reference sheet."""
import argparse
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from anim import BVH, Skeleton, face_forward
from face import Face, raster, smooth, use
from hair import Strands, strand_texture
from glb import GLB, smooth_normals
from mh import Proxy, apply_target, load_obj, load_rig, load_weights, lengthen, plain_chest, thicken
import beard
import trim
import wear
import wear_bayi  # noqa: F401  registers the baby's clothes
import wear_more  # noqa: F401  more outfits
import wear_tokoh  # noqa: F401  and the story's own people
import wear_warga  # noqa: F401  the working men among them
import wear_keluarga  # noqa: F401  the parents, the station boss, passers-by
import wear_perempuan  # noqa: F401  the young women
import wear_lemari  # noqa: F401  the main character's wardrobe
import wear_seram  # noqa: F401  the horror cast
import wear_dinas  # noqa: F401  clerks with their papers, a burglar
import wear_hitam  # noqa: F401  thugs, bookmakers, thieves
import wear_stand  # noqa: F401  the crew of a stand
import wear_kreator  # noqa: F401  the video makers
import wear_lapangan  # noqa: F401  a rain shaman, a worker in full gear, a torn mouth, Freekitiew
from outfit import buckle, lum, nearest_weights, paint_shoes, recolour_suit, ring, stitch

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True, help="folder holding makehuman, makehuman-core, mpfb2, cmu-mocap")
ap.add_argument("--character", required=True, help="settings file, such as characters/pemuda.json")
ap.add_argument("--sheet", required=True, help="reference model sheet image")
ap.add_argument("--out", required=True)
ap.add_argument("--no-anim", action="store_true")
ap.add_argument("--fitting", help="only save the measured body to this file")
ap.add_argument("--pattern", help="only save how far this character's shirt and trousers stand off the skin; wear.py cuts the men's clothes by it")
ap.add_argument("--no-face", action="store_true")
args = ap.parse_args()
with open(args.character) as f:
    who = json.load(f)
LIKE = who.get("like")          # the same person in other clothes: his settings, and only what differs from them here
if LIKE:
    with open(f"{args.character.rpartition('/')[0]}/{LIKE}.json") as f:
        who = {**json.load(f), **who}
use(who["portrait"])
WEAR = who.get("wear")          # clothes cut by wear.py; without it the shirt, trousers and belt made here
MH, AS = args.src + "/makehuman/makehuman/data", args.src + "/makehuman-core/data"
RIG = args.src + "/mpfb2/src/mpfb/data/rigs/standard"
TEX = 1024
SCALE = 0.1 * who["scale"]  # base mesh is in decimetres

# --- body shape -------------------------------------------------------------
base, base_uv, base_faces = load_obj(f"{MH}/3dobjs/base.obj")
for t, a in who["targets"].items():
    apply_target(base, f"{MH}/targets/{t}.target", a)
if any("female-" in t for t in who["targets"]) and not any(w in t for t in who["targets"] for w in ("-child", "-baby")):
    plain_chest(base, base_faces, f"{MH}/targets/breast/nipple-size-decr.target", full=who.get("chest", .42))
if "enlarge" in who:                                     # a baby is modelled with a head as big as the others', so that every seam and lash fits it
    k, eye_height = who["enlarge"]; ids = sorted({i for grp, vi, _ in base_faces if grp == "helper-l-eye" for i in vi})
    base[:, 1] -= base[ids, 1].mean(); base *= k; base[:, 1] += eye_height
# A lean trunk, and arms in the proportions of common game characters. Measured on five open models
# (three.js and three-vrm samples), as a share of body height: upper arm 15 %, forearm 13.5 %,
# hand 10.5 %, palm 5 %; the arm is thickest at the shoulder and tapers all the way to the wrist.
bones, _, at, _ = load_rig(f"{RIG}/rig.mixamo.json", base, base_faces)
at = {n.split(":")[1]: p for n, p in zip(bones, at)}
slim = who["slim"]
trunk = smooth(base[:, 1], .7, 1.5) * (1 - smooth(base[:, 1], 3.2, 4.2)) * (1 - smooth(np.abs(base[:, 0]), 1.7, 2.1))
base[:, 2] -= (base[:, 2] - at["Spine1"][2]) * slim["trunk_depth"] * trunk
chest = smooth(base[:, 1], 1.2, 2.7) * (1 - smooth(base[:, 1], 3.6, 4.4))
belly = smooth(base[:, 1], .1, .9) * (1 - smooth(base[:, 1], 1.4, 2.9))
base[:, 2] -= (base[:, 2] - at["Spine1"][2]) * slim["belly_depth"] * belly * (1 - smooth(np.abs(base[:, 0]), 2.1, 2.6))
base[:, 0] *= 1 + (-slim["chest_width"] * chest - slim["belly_width"] * belly) * (1 - smooth(np.abs(base[:, 0]), 2.1, 2.6))
for s in ("Left", "Right"):
    arm, elbow, wrist, tip = (at[s + n] for n in ("Arm", "ForeArm", "Hand", "HandMiddle1"))
    hand = smooth((base - wrist) @ (tip - wrist) / ((tip - wrist) @ (tip - wrist)), -.1, .3) * (np.linalg.norm(base - tip, axis=1) < 1.6)
    thicken(base, [arm, elbow, wrist], who["arms"]["girth"], .9, .5)
    base += (base - wrist) * (who["arms"]["hand"] * hand)[:, None]
    lengthen(base, [arm, elbow, wrist], who["arms"]["length"], .4)
    hip, knee, ankle = (at[s + n] for n in ("UpLeg", "Leg", "Foot"))
    thicken(base, [hip, knee, ankle], who["legs"]["girth"], 1.5, .4)
eye_verts = {s: sorted({i for grp, vi, _ in base_faces if grp == f"helper-{s}-eye" for i in vi}) for s in "lr"}
eye_mid = {s: base[eye_verts[s]].mean(0) for s in "lr"}
face = Face(args.sheet, base, eye_mid["l"], eye_mid["r"])
if not args.no_face:
    face.warp(base)
    face.jaw(base)
    if who["portrait"].get("soft"):
        face.soften(base, [f[1] for f in base_faces if f[0] == "body"])

HEAD = who["head"]              # the drawn head is this much larger than the base mesh's
head_base = base.copy()     # everything on the head is fitted and painted at the original size, then grown
chin = np.array([0, face.mid[1] - 1.05, 0])


def grow(p):
    w = smooth(p[:, 1], chin[1] - .35, chin[1] + .15) * (np.abs(p[:, 0]) < 1.4)
    out = p + (w * (HEAD - 1))[:, None] * (p - chin)
    if "face_width" in who:                              # broaden the whole head, and the cheeks and jaw some more
        whole, low = who["face_width"]
        out[:, 0] += p[:, 0] * w * (whole + low * (1 - smooth(p[:, 1], face.mid[1] - .55, face.mid[1] + .15)))
    return out


base = grow(base)
if who.get("neck"):                                        # a child's neck is a thin stalk under a big round head: this much of its girth is left, across and in depth
    lo, hi = at["Neck"] - [0, .30, 0], at["Head"]; t = (base[:, 1] - lo[1]) / (hi[1] - lo[1]); axis = lo + np.clip(t, 0, 1.2)[:, None] * (hi - lo); jaw_y = chin[1] - .05
    k = smooth(t, 0, .4) * (1 - smooth(base[:, 1], jaw_y + .45, jaw_y + 1.0)) * (np.abs(base[:, 0]) < 1.2)
    k *= 1 - smooth(base[:, 1], jaw_y - .12, jaw_y + .12) * smooth(base[:, 2], face.mid[2] - 1.15, face.mid[2] - .75)      # the chin and the front of the jaw stay
    for ax, share in zip((0, 2), who["neck"]):
        base[:, ax] += (axis[:, ax] - base[:, ax]) * (1 - share) * k
chin_low = grow(np.array([[0, face.mid[1] - 1.236, face.mid[2]]]))[0]      # underside of the chin
names, parent, heads, tails = load_rig(f"{RIG}/rig.mixamo.json", base, base_faces)
names = [n.split(":")[1] for n in names]
weights = load_weights(f"{RIG}/weights.mixamo.json", ["mixamorig:" + n for n in names], len(base))

shirt = Proxy(f"{AS}/clothes/male_casualsuit03", "male_casualsuit03")
SHOES = who.get("shoes", "shoes02")                     # wear.py may make its own: then this only sets the floor
shoes = Proxy(f"{AS}/clothes/{SHOES}", SHOES)
hair = Proxy(f"{AS}/hair/short02", "short02")
eyes = Proxy(f"{AS}/eyes/high-poly", "high-poly")

ground = shoes.fit(base)[:, 1].min()


def connected(faces, count):
    """Label the vertices of every separate piece of a mesh."""
    pairs = np.array([(a, b) for _, f, _ in faces for a, b in zip(f, f[1:] + f[:1])])
    return connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (count, count)), directed=False)[1]


J = {n: i for i, n in enumerate(names)}


def world(p):
    return (p - [0, ground, 0]) * SCALE


# --- outfit -----------------------------------------------------------------
if WEAR:
    if args.fitting:                                     # what wear.py needs, for trying clothes on their own
        import pickle
        with open(args.fitting, "wb") as f:
            pickle.dump((who, base, base_faces, names, heads, weights, ground, face, chin_low, parent, base_uv, SCALE), f)
        raise SystemExit
    outfit = wear.dress(who, base, base_faces, names, heads, weights, ground, face, chin_low, args.src)
    hidden, SHORT = outfit.hidden | (shoes.deleted if outfit.sole is None else set()), False
    if outfit.barefoot:
        ground = outfit.sole[:, 1].min()
else:
    live = True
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

    SHORT = "short" in who["shirt"]
    CUT = who["shirt"]["short" if SHORT else "rolled_to"]     # short sleeves end at this fraction of the upper arm, long ones are rolled up to this fraction of the forearm


    def along_arm(p, side):
        """Position along the arm (0 shoulder, 1 elbow, further on in upper-arm lengths) and distance from the bone."""
        s, e, h = (heads[J[side + n]] for n in ("Arm", "ForeArm", "Hand"))
        U = np.linalg.norm(e - s); ux = (e - s) / U; ax = (h - e) / np.linalg.norm(h - e)
        t = np.where((p - e) @ ax > 0, 1 + (p - e) @ ax / U, (p - s) @ ux / U)
        foot = np.where(t[:, None] > 1, e + np.outer((p - e) @ ax, ax), s + np.outer((p - s) @ ux, ux))
        return np.where(np.sign(p[:, 0]) == np.sign(e[0]), t, -9), np.linalg.norm(p - foot, axis=1), ux, U


    def even_sleeve(side, end):
        """Give a sleeve a round, even girth that tapers from the shoulder to the cuff."""
        stop, turn = (CUT, CUT - .2) if SHORT else (1.3, 1)
        s, e, h = (heads[J[side + n]] for n in ("Arm", "ForeArm", "Hand"))
        U = np.linalg.norm(e - s); ux = (e - s) / U; ax = (h - e) / np.linalg.norm(h - e)
        along = np.where((sv - e) @ ax > 0, 1 + (sv - e) @ ax / U, (sv - s) @ ux / U)
        foot = np.where(along[:, None] > 1, e + np.outer((sv - e) @ ax, ax), s + np.outer((sv - s) @ ux, ux))
        r = np.linalg.norm(sv - foot, axis=1)
        own = (np.sign(sv[:, 0]) == np.sign(e[0])) & (along > .1) & (r < 1.2) & ~is_jeans & live
        grid = np.linspace(.3, stop, 11)
        have = np.array([r[own & (np.abs(along - c) < .09)].mean() for c in grid])
        want = np.interp(grid, [.3, .6, 1, 1.3], who["shirt"]["sleeve"])
        fix = np.interp(along, grid, want / have) - 1
        even = np.interp(along, grid, want) / np.maximum(r, 1e-6) - 1
        round_ = .5 + .5 * smooth(along, turn - .1, turn + .1)             # fully round where the cuff sits
        sv[:] += (sv - foot) * ((fix + round_ * (even - fix)) * own * smooth(along, .15, .45) * (1 - smooth(along, end - .1, end)))[:, None]


    kept_skin, elbow_skin, extra = set(), set(), []
    live = np.ones(len(sv), bool)              # vertices still part of the clothes
    for side in ("Left", "Right") if SHORT else ():
        t, r, ux, U = along_arm(sv, side)
        arm = (r < 1.3) & (t > .3) & ~is_jeans
        gone = [f for f in sf if all(arm[i] and t[i] > CUT for i in f[0])]
        sf = [f for f in sf if not all(arm[i] and t[i] > CUT for i in f[0])]
        rim = np.zeros(len(sv), bool); rim[[i for f in gone for i in f[0]]] = True
        past = arm & ((t > CUT) | rim)                       # the new edge lies in one plane
        dead = np.ones(len(sv), bool); dead[[i for f in sf for i in f[0]]] = False
        live &= ~dead
        sv[past] -= np.outer((sv[past] - heads[J[side + "Arm"]]) @ ux - CUT * U, ux)
        k = (smooth(t, .45, .7) * arm)[:, None]              # the hem stays with the upper arm when the elbow bends
        sw[:] = sw * (1 - k) + np.eye(len(names))[J[side + "Arm"]] * k
        bt, br, *_ = along_arm(base, side)
        kept_skin |= set(np.where((br < 1.0) & (bt > CUT - .22))[0])
    for side in () if SHORT else ("Left", "Right"):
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
    OUTLINE = np.array(who["shirt"]["shoulder_outline"])
    OUTLINE[:, 0] *= who["shirt"]["shoulder_width"]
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
        even_sleeve(side, 9 if SHORT else 1.05)
        if SHORT:                                            # a turned hem, and some lining to see inside the opening
            t, r, ux, U = along_arm(sv, side)
            over = live & (t > CUT) & (r < 1.3) & ~is_jeans
            sv[over] -= np.outer((t[over] - CUT) * U, ux)
            pts = sv[live & (t > CUT - .12) & (t < CUT + .05) & (r < 1.3) & ~is_jeans]
            prof = [(-.27, .000), (-.265, .014), (-.01, .016), (.01, .0), (.0, -.03), (-.12, -.09)]
            extra.append(ring(heads[J[side + "Arm"]] + ux * U * CUT, ux, np.array([0, 1.0, 0]), pts, .5, prof, 36, max_ratio=1.12))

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
    if args.pattern:
        from tailor import standoff
        tri = [np.array([(f[0][0], f[0][i], f[0][i + 1]) for f in sf for i in range(1, len(f[0]) - 1) if is_jeans[f[0][0]] == k]) for k in (False, True)]
        skin_faces = [f[1] for f in base_faces if f[0] == "body"]
        np.savez_compressed(args.pattern, shirt=standoff(base, skin_faces, sv, tri[0]), trousers=standoff(base, skin_faces, sv, tri[1]), belt=BELT)
        raise SystemExit
body = [(vi, ti) for grp, vi, ti in base_faces if grp == "body" and not all(i in hidden for i in vi)]
nrm = smooth_normals(base, [f[1] for f in base_faces if f[0] == "body"])


def img(path, size=TEX, mode="RGB"):
    return Image.open(path).convert(mode).resize((size, size), Image.LANCZOS)


def cap(hv):
    """The hair cap raised to the drawn hairline, and its texture."""
    rel = (hv - face.mid) / face.k                       # portrait pixels, y up from the eyes
    style = who.get("hair", {})
    front = smooth(hv[:, 2], face.mid[2] - 1.0, face.mid[2] - .4) * (1 - smooth(np.abs(rel[:, 0]), *style.get("temples", [120, 190])))
    low, line, top = 150, who.get("hair", {}).get("line", 222), rel[:, 1].max()
    hv[:, 1] += front * np.where(rel[:, 1] < low, line - low, (line - low) * (top - rel[:, 1]) / (top - low)) * face.k
    if "crop" in style:                                  # close to the head: this far off the skin at most
        mid = np.array([0, face.mid[1] + .25, hv[:, 2].mean()])
        head = head_base[sorted({i for vi, _ in body for i in vi})]
        head = head[(head[:, 1] > face.mid[1] - 1.4) & (np.abs(head[:, 0]) < .8)]
        ray = lambda p: (p - mid) / np.linalg.norm(p - mid, axis=1, keepdims=True)
        gap, near = cKDTree(ray(head)).query(ray(hv), k=4)
        scalp_r = (np.linalg.norm(head - mid, axis=1)[near] / (gap + 1e-3)).sum(1) / (1 / (gap + 1e-3)).sum(1)
        r = np.linalg.norm(hv - mid, axis=1)
        hv = mid + ray(hv) * np.clip(r, scalp_r + .015, scalp_r + style["crop"])[:, None]
    hi = img(f"{AS}/hair/short02/short02_diffuse.png", 1024, "RGBA")
    hc = np.clip((.085 + .55 * (lum(hi) - .25))[..., None] * who.get("hair", {}).get("colour", [1.0, .96, .91]), .02, 1)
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
    soft = who["portrait"].get("clean", 0)
    root = 1 - smooth(d + (.012 + .010 * soft) * hairs, .012 - .012 * soft, .06 + .07 * soft)
    root = (root * (1 - smooth(np.abs(P[..., 0]), .74, .80)))[..., None]   # not on the ears
    if "cut" in who.get("hair", {}):                     # nor in specks on the forehead under the hairline
        rel = (P - face.mid) / face.k; line = who["hair"].get("line", 222); inner = who["hair"].get("temples", [120, 190])[0]
        root = root * (1 - (1 - smooth(rel[..., 1], line - 18, line + 6)) * (1 - smooth(np.abs(rel[..., 0]), inner - 50, inner - 5)) * (P[..., 2] > face.mid[2] - .8))[..., None]
    return skin * (1 - .9 * root) + np.array([.10, .085, .075]) * .9 * root


def skin_surface(plain, P, C, mid):
    """Relief (creases, knuckles, veins) as a normal map, and where the skin is oily or dry."""
    l = plain.mean(-1)
    h = gaussian_filter(l, .8) - gaussian_filter(l, 7)
    h = np.clip(h, -.06, .06) * 7 * C * (1 - .85 * who["portrait"].get("soft", 0))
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
skin = np.asarray(img(f"{AS}/skins/{who.get('skin', 'young_asian_male/young_lightskinned_male_diffuse3')}.png", 2048)).astype(np.float32) / 255
plain_skin = skin
if not args.no_face:
    skin, tone = face.paint(skin, head_base, nrm, base_uv, body, roots)
SP, SC = raster(*skin.shape[1::-1], base_uv, body, head_base)
if "skin_tint" in who:                                  # a sheet's white light taken out of the skin
    skin = np.clip(skin * who["skin_tint"], 0, 1)
if who.get("even_skin"):                                # legs and trunk in the colour of the arms, without the red knees of the photo they come from
    m = (SC > 0).astype(np.float32); blur = lambda q, s: gaussian_filter(q, s); far = np.stack([blur(skin[..., k] * m, 22) for k in range(3)], -1) / np.maximum(blur(m, 22), 1e-3)[..., None]
    arms = (np.abs(SP[..., 0]) > 2.6) & (SC > 0); aim = np.median(skin[arms], 0); k = (1 - smooth(SP[..., 1], face.mid[1] - 4.5, face.mid[1] - 2.6))[..., None] * m[..., None] * who["even_skin"]; skin = np.clip(skin * (1 - k + k * aim / np.maximum(far, .05)), 0, 1)
style = who.get("hair", {"style": "style"})             # None: covered by a scarf or a helmet
if style is not None:
    if "trim" in style:                                  # no long points of hair down the neck: the cap ends this far below the eyes
        low = hair.fit(head_base)[:, 1] < face.mid[1] - style["trim"]; hair.faces = [f for f in hair.faces if not low[list(f[1])].any()]
    cap_img, cap_at = cap(hair.fit(head_base))
    skin = scalp(skin, SP, SC, cap_img, cap_at)
if who.get("beard"):
    skin, beard_at = beard.paint(skin, SP, SC, face, **who["beard"])
if WEAR and outfit.ink:                                # tattoos
    skin = outfit.ink(SP, skin)
if who.get("silver"):                                   # painted from head to toe: only light and dark are left
    l = skin.mean(-1, keepdims=True); l = np.clip(l / np.median(l[SC > 0]), .55, 1.4); skin = np.clip(np.array([.66, .68, .71]) * l ** .9, 0, 1)
near = distance_transform_edt(SC == 0, return_distances=False, return_indices=True)
skin = skin[near[0], near[1]]                         # no background colour bleeding in at the seams
relief, gloss = skin_surface(plain_skin, SP, SC, face.mid)
if "undershirt" in who:                               # a crew-neck shirt, seen in the open collar
    q = SP - face.mid
    d = who["undershirt"]["neck"] + .5 * q[..., 0] ** 2 - SP[..., 1]
    k = (smooth(d, -.012, .012) * (np.abs(SP[..., 0]) < 1.4))[..., None]
    rib = 1 - .10 * (np.sin(np.arctan2(SP[..., 0], SP[..., 2] + 1.2) * 260) > .3) * (d < .16) - .35 * np.exp(-((d - .17) / .012) ** 2) - .3 * np.exp(-(d / .012) ** 2)
    skin = skin * (1 - k) + np.array(who["undershirt"]["colour"]) * rib[..., None] * k
    gloss = Image.composite(Image.new("RGB", gloss.size, (255, 235, 0)), gloss, Image.fromarray((k[..., 0] * 255).astype(np.uint8)).resize(gloss.size))

g = GLB()
g.skeleton(names, parent, world(heads))
HELD = None
if "carry" in who:                                      # his arms hold something in every movement; without `headless` that is all
    from carry import Held
    HELD = Held(names, world(heads), who["carry"])
if "headless" in who:                                   # his own head sits in that hand: everything on it moves there, turned with the hand
    side, plain = who["headless"], g.mesh; neck = world(np.array([[0, outfit.cut, heads[J["Neck"]][2] + .25]]))[0]; crown = world(np.array([[0, base[:13380][:, 1].max(), heads[J["Head"]][2] + .3]]))[0]
    shift = HELD.palm(side) + ([.0, .035, .01] - neck if HELD.ways[side] == "cradle" else [0, .010, 0] - crown); there = lambda v: HELD.rest(side, v + shift); turned = lambda n: HELD.rest(side, n, True)
    own = np.zeros((1, len(names))); own[0, J[side + "Hand"]] = 1

    def mesh(name, pos, uv, faces, w, mat, normals=None, moves=None):
        if name == "Body":
            above = pos[:, 1] > neck[1]; rest = [f for f in faces if not above[list(f[0])].all()]; plain(name, pos, uv, rest, w, mat, normals, None); name, faces = "Head", [f for f in faces if above[list(f[0])].any()]
        elif not name.startswith(("Eyes", "Teeth", "Tongue", "Lashes", "Hair", "Beard", "HeadStump")):
            return plain(name, pos, uv, faces, w, mat, normals, moves)
        normals = smooth_normals(pos, [f[0] for f in faces]) if normals is None else normals
        plain(name, there(pos), uv, faces, np.repeat(own, len(pos), 0), mat, turned(normals), moves and {k: (turned(a), turned(b)) for k, (a, b) in moves.items()})
    g.mesh = mesh
g.mesh("Body", world(base), base_uv, body, weights,
       g.material("Skin", g.texture(Image.fromarray((skin * 255).astype(np.uint8))), rough=1,
                  normal=g.texture(relief), nscale=1, roughmap=g.texture(gloss)), nrm,
       morphs(lambda b: b, [f[1] for f in base_faces if f[0] == "body"]))


def add(name, proxy, mat, faces=None, pos=None, normals=None, expressive=False):
    faces = faces or [f[1:] for f in proxy.faces]
    g.mesh(name, world(grow(proxy.fit(head_base)) if pos is None else pos), proxy.uv, faces, proxy.skin(weights), mat, normals,
           morphs(proxy.fit, [f[0] for f in faces]) if expressive else None)


def iris_picture(colour, pupil, n=512):
    """A brown eye from the front: radius .16 of the picture. Soft rim, fibres, a round pupil and the reflection of a window."""
    y, x = (np.mgrid[:n, :n] + .5) / n; x, y = (x - .5) / .16, (.5 - y) / .16; r, t = np.hypot(x, y), np.arctan2(y, x); rng = np.random.default_rng(5)
    fibre = sum(np.interp(t, np.linspace(-np.pi, np.pi, k + 1), np.r_[v := rng.normal(0, 1, k), v[0]]) * w for k, w in ((44, .45), (90, .35), (150, .25)))
    c = np.array(colour, float) / 255; tone = .62 + .62 * np.exp(-((r - pupil - .14) / .20) ** 2) + .13 * fibre * smooth(r, pupil, pupil + .15) - .22 * y; iris = c * np.clip(tone, .25, 1.7)[..., None]; iris = iris * (1 - .72 * smooth(r, .72, 1.0))[..., None]
    iris = iris * (1 - .97 * (1 - smooth(r, pupil - .05, pupil + .05)))[..., None]; white = np.array([.93, .905, .885]) - np.array([.02, .07, .07]) * smooth(r, 1.6, 2.9)[..., None]
    k = smooth(r, .95, 1.10)[..., None]; out = iris * (1 - k) + white * k * (1 - .16 * np.exp(-((r - 1.05) / .16) ** 2))[..., None]
    for gx, gy, gr, on in ((-.30, .34, .185, 1), (.30, -.36, .085, .45)):
        w = (on * (1 - smooth(np.hypot((x - gx) * 1.08, y - gy), gr * .72, gr * 1.12)))[..., None]; out = out * (1 - w) + w
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


# the cornea shell is fully transparent in the texture, so leave it out
eye_img = img(f"{AS}/eyes/materials/brown_eye.png", 512, "RGBA")
alpha = np.asarray(eye_img)[..., 3]


def opaque(ti):
    x, y = eyes.uv[ti].mean(0)
    return alpha[min(int((1 - y) * 512), 511), min(int(x * 512), 511)] > 128


e = np.asarray(eye_img)[..., :3].astype(np.float32) / 255
sat = smooth(e.max(-1) - e.min(-1), .12, .3)[..., None]          # iris is the saturated part
eye_tex = (np.clip(e * [.9, .87, .84] * (1 - sat) + e.mean(-1, keepdims=True) * who["eyes"]["iris"] * sat, 0, 1) * 255).astype(np.uint8)
glow = who["eyes"].get("glow")                                  # colour of eyes that shine out of black sockets
if glow:
    x, y = np.meshgrid(np.arange(512), np.arange(512))
    r = np.minimum(np.hypot(x - 361, y - 152), np.hypot(x - 149, y - 363)) / 58        # 1 at the rim of the iris
    lit = (1 - smooth(r, .18, .62))[..., None] * np.array(glow) + (1 - smooth(r, .4, 1.15))[..., None] * np.array(glow) ** 2 * .22
    eye_tex = (eye_tex * .07).astype(np.uint8)
    if who["eyes"].get("blind"):                                # white eyeballs: a clouded iris, red veins towards the lids
        w = np.random.default_rng(9).normal(size=(512, 512)); vein = 1 - np.minimum(np.abs(gaussian_filter(w, 5)) * 5 / .035, 1); rim = np.exp(-((r - 1) / .16) ** 2)
        eye_tex = (np.clip(np.array([.80, .79, .75]) * (1 - .10 * (r < 1) - .20 * rim)[..., None] - np.array([.05, .42, .40]) * (vein * smooth(r, 1.1, 1.9))[..., None] * .7, 0, 1) * 255).astype(np.uint8); lit = lit * 0 + np.array(glow) * .10
eye_mat = g.material("Eyes", g.texture(Image.fromarray(eye_tex)), rough=.08)
if glow:
    g.g["materials"][eye_mat].update(emissiveTexture=g.texture(Image.fromarray((np.clip(lit, 0, 1) * 255).astype(np.uint8))), emissiveFactor=[1, 1, 1])
if glow or "pemuda" in (who["name"], LIKE):                             # pemuda is frozen, down to the last byte
    add("Eyes", eyes, eye_mat, [f[1:] for f in eyes.faces if opaque(f[2])])
else:                                                           # round irises whatever the eyeball was stretched to, painted with their own glint
    ep = grow(eyes.fit(head_base)); balls = [f[1:] for f in eyes.faces if opaque(f[2])]; at_, tx = np.array([(v, t) for vi, ti in balls for v, t in zip(vi, ti)]).T
    q = eyes.uv[tx] * [512, -512] + [0, 512]; rim = np.minimum(np.hypot(*(q - [361, 152]).T), np.hypot(*(q - [149, 363]).T)) / 58; euv, en = np.zeros((len(ep), 2)), np.zeros((len(ep), 3))
    for sg in (1, -1):
        mine = np.unique(at_[ep[at_, 0] * sg > 0]); edge = np.unique(at_[(ep[at_, 0] * sg > 0) & (np.abs(rim - 1) < .12)]); lo, hi = ep[edge].min(0), ep[edge].max(0); c = (lo + hi) / 2; rx, ry = (hi - lo)[:2] / 2; R_ = min(rx, ry, 1.15 * max(rx, ry)) * who["eyes"].get("size", 1); print("eye", sg, "iris half width, height", rx.round(4), ry.round(4))
        euv[mine] = .5 + (ep[mine, :2] - c[:2]) / R_ * .16; a0, a1 = ep[mine].min(0), ep[mine].max(0); en[mine] = (ep[mine] - (a0 + a1) / 2) / ((a1 - a0) / 2) ** 2
    en /= np.maximum(np.linalg.norm(en, axis=1, keepdims=True), 1e-9)
    eye_mat = g.material("Eyes", g.texture(Image.fromarray(iris_picture(who["eyes"].get("colour", (104, 64, 38)), who["eyes"].get("pupil", .40)))), rough=.30); g.g["materials"][eye_mat]["extras"] = dict(glint=1)
    g.mesh("Eyes", world(ep), euv, [(v, v) for v, _ in balls], eyes.skin(weights), eye_mat, en)

teeth = Proxy(f"{AS}/teeth/teeth_base", "teeth_base")
tongue = Proxy(f"{AS}/tongue/tongue01", "tongue01")
tp = teeth.fit(head_base); tp = grow((tp - face.mid) * [.66, 1, 1] + face.mid - [0, 0, .05])      # keep them clear of the lips
drop = who["portrait"].get("teeth_back", 0)             # draw the teeth and tongue back behind slimmer lips
if drop:
    q = teeth.fit(head_base)
    piece = connected(teeth.faces, len(q)); size = np.bincount(piece)
    mid = np.stack([np.bincount(piece, q[:, k]) / size for k in range(3)], 1)[piece]
    mid = np.where((size > 200)[piece, None], q, mid)       # the gums of both jaws are one piece
    crowns = (size == 63)[piece]                            # each tooth; fit the plane where the two rows meet
    slope, level = np.polyfit(mid[crowns, 2], mid[crowns, 1], 1)
    bite = level + slope * mid[:, 2]
    tp[:, 1] += np.where(mid[:, 1] < bite, -drop, .7 * drop)
if not who.get("toothless"):
    add("Teeth", teeth, g.material("Teeth", g.texture(img(f"{AS}/teeth/teeth_base/teeth.png", 256)), rough=.35), pos=tp, expressive=True)
add("Tongue", tongue, g.material("Tongue", g.texture(img(f"{AS}/tongue/tongue01/tongue01_diffuse.png", 128)), rough=.5), pos=grow(tongue.fit(head_base)) - [0, drop, drop] if drop else None, expressive=True)

lashes = Proxy(f"{AS}/eyelashes/eyelashes01", "eyelashes01")
la = np.asarray(img(f"{AS}/eyelashes/eyelashes01/eyelashes01.png", 512, "RGBA"))[..., 3]
lash_tex = Image.fromarray(np.dstack([np.full((512, 512, 3), 18, np.uint8), la]))
lash0 = lashes.fit(head_base)
short = (roots[cKDTree(roots).query(lash0)[1]] - lash0) * .5       # short lashes, as drawn
if "size" in who["eyes"]:                                 # and hardly any under a child's eye
    short *= np.where(lash0[:, 1] < face.mid[1], 1.9, 1.15)[:, None]
lash_fit, lashes.fit = lashes.fit, lambda b: lash_fit(b) + short
add("Lashes", lashes, g.material("Lashes", g.texture(lash_tex, "PNG"), rough=.9, alpha="BLEND", double=True), expressive=True)

def silvered(im):
    a = np.asarray(im).astype(np.float32) / 255; l = a[..., :3].mean(-1); l = l / np.median(l[a[..., 3] > .5])
    return Image.fromarray((np.dstack([np.clip(l[..., None] ** .7 * [.62, .64, .67], 0, 1), a[..., 3]]) * 255).astype(np.uint8))


# --- hair -------------------------------------------------------------------
def tinted(im):
    k = style.get("strand") if style else None
    return im if k is None else Image.fromarray(np.clip(np.asarray(im, float) * [*k, 1], 0, 255).astype(np.uint8), im.mode)


if style is not None:
    hv = cap_at
    if WEAR and outfit.covered:                          # no hair poking through a hat
        under = outfit.covered(grow(hv))
        hair.faces = [f for f in hair.faces if not under[list(f[1])].all()]
    centre = np.array([0, face.mid[1] + .25, hv[:, 2].mean()])
    radial = lambda p: (p - centre) / np.linalg.norm(p - centre, axis=1, keepdims=True)
    if hair.faces: add("HairCap", hair, g.material("HairCap", g.texture(silvered(cap_img) if who.get("silver") else cap_img, "PNG"), rough=.7, alpha="MASK", cutoff=.4, double=True), pos=grow(hv),
        normals=radial(hv))
    st = Strands(hv, centre)
if style is not None and style.get("style", "style"):
    v, uv, f = getattr(st, style.get("style", "style"))(**style.get("cut", {}))
    if WEAR and outfit.covered and not style.get("over"):      # `over`: strands laid over a hair shell cut by wear.py
        under = outfit.covered(grow(v)); f = [q for q in f if not under[list(q)].any()]
    hw = np.zeros((len(v), len(names))); hw[:, J["Head"]] = 1
    if f: g.mesh("Hair", world(grow(v)), uv, [(q, q) for q in f], hw,
           g.material("HairCap" if style.get("style") in ("cropped", "whorl") else "Hair", g.texture(silvered(strand_texture()) if who.get("silver") else tinted(strand_texture(tone=style.get("tone", 1))), "PNG"), rough=.6, alpha="MASK", cutoff=.45, double=True), radial(v))

if who.get("beard") and any(q["density"] > .35 for q in who["beard"]["areas"]):      # strands move with the skin they grow on
    q = {k: who["beard"].get(k) for k in ("colour", "grey")}
    n0 = smooth_normals(head_base, [f[1] for f in base_faces if f[0] == "body"])
    v, uv, f, at, bn = beard.strands(beard_at, head_base, n0, [vi for vi, _ in body], face)
    follow = lambda b: v + (b - head_base)[at]
    g.mesh("Beard", world(grow(v)), uv, [(p, p) for p in f], weights[at],
           g.material("Beard", g.texture(beard.texture(**q), "PNG"), rough=.75, alpha="MASK", cutoff=.4, double=True), bn,
           {n: ((grow(follow(head_base + d)) - grow(v)) * SCALE, np.zeros_like(v)) for n, d in shapes.items()})

# --- clothes ----------------------------------------------------------------
if WEAR:
    outfit.sew(g, world, skin)
else:
    c = f"{AS}/clothes/male_casualsuit03/male_casualsuit03_"
    if "hem" in who["jeans"]:                               # trouser legs end higher, over the boot
        h, low = sv[:, 1] - ground, sv[is_jeans, 1].min() - ground
        leg = is_jeans & (h < 3.5)
        sv[leg, 1] = ground + 3.5 - (3.5 - h[leg]) * (3.5 - who["jeans"]["hem"]) / (3.5 - low)
        for s in (1, -1):                                   # and hang a little wider there
            m = leg & (np.sign(sv[:, 0]) == s)
            d = sv[:, [0, 2]] - sv[m & (sv[:, 1] < ground + 1.8)][:, [0, 2]].mean(0)
            sv[:, [0, 2]] += d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), .1) * (.09 * m * smooth(-sv[:, 1], -ground - 3.2, -ground - 1.6))[:, None]
    suit = recolour_suit(Image.open(c + "diffuse.png"), Image.open(c + "ao.png"), 2048, who["shirt"]["colour"], who["jeans"]["colour"], jm, denim=who["jeans"].get("denim", 1))
    sn = smooth_normals(sv, [f[0] for f in sf])
    on_arm = sum(sw[:, J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm"))[:, None]
    P, N, A, _ = raster(1024, 1024, shirt.uv, [f for f in sf if not is_jeans[f[0][0]]], sv, sn, on_arm)
    suit = stitch(suit, P, N, A[..., 0], BELT, **who["shirt"].get("details", {}))
    cloth = g.material("Clothes", g.texture(suit), rough=.92, normal=g.texture(img(c + "normal.png")), nscale=.5, double=True)
    g.mesh("Clothes", world(sv), shirt.uv, sf, sw, cloth)
    plain = g.material("Cuffs", color=(*who["shirt"].get("cuff", np.array(who["shirt"]["colour"]) ** 2.2 * .86), 1), rough=.92, double=True)
    for i, (v, uv, f) in enumerate(extra):
        g.mesh(f"Cuff{i}", world(v), uv, [(p, p) for p in f], nearest_weights(v, sv, sw), plain)

    leather = g.material("Belt", color=(*who["belt"]["colour"], 1), rough=.5, double=True)
    g.mesh("Belt", world(belt[0]), belt[1], [(p, p) for p in belt[2]], np.tile(hips, (len(belt[0]), 1)), leather)
    bz = belt[0][80:120][:, 2].max() + .02
    bv, bf = buckle(np.array([0, BELT, bz]))
    g.mesh("Buckle", world(bv), np.zeros((len(bv), 2)), [(p, [0] * 4) for p in bf], np.tile(hips, (len(bv), 1)),
           g.material("Metal", color=(*who["belt"]["buckle"], 1), rough=.35))
if WEAR and outfit.sole is not None:
    pv = outfit.sole
else:
    pv = shoes.fit(base)
    shoe = lum(img(f"{AS}/clothes/{SHOES}/{SHOES}_diffuse.png"))
    if "boots" in who:
        pv = trim.boots(pv, ground, shoes.faces)
        P, N, _ = raster(1024, 1024, shoes.uv, [f[1:] for f in shoes.faces], pv, smooth_normals(pv, [f[1] for f in shoes.faces]))
        shoe = trim.boot_paint(shoe, P, N, ground, who["boots"]["colour"])
    else:
        P, _ = raster(1024, 1024, shoes.uv, [f[1:] for f in shoes.faces], pv)
        shoe = paint_shoes(shoe, P[..., 1] - ground)
    add("Shoes", shoes, g.material("Shoes", g.texture(shoe), rough=who.get("boots", {}).get("rough", .85)), pos=pv)
if "uniform" in who:
    t = trim.Trim(sv, sf, sn, sw)
    at = dict(zip(names, heads))
    trim.uniform(t, at, BELT)
    trim.loops(t, belt[0][80:120], hips)
    arm, wrist = at["LeftForeArm"], at["LeftHand"]
    ax = (wrist - arm) / np.linalg.norm(wrist - arm)
    up = np.array([0, 1.0, 0]); up -= ax * (up @ ax); up /= np.linalg.norm(up)
    c = wrist - ax * .22
    near = base[:13380][np.linalg.norm(base[:13380] - c, axis=1) < .8]
    trim.watch(t, c, ax, up, near, np.eye(len(names))[J["LeftForeArm"]], ring)
    trim.shafts(t, pv, ground, shoes.skin(weights), ring)
    v, uv, f, w, n = t.mesh()
    pic = trim.atlas(who["shirt"]["colour"], who["jeans"]["colour"], who["boots"]["colour"], who["uniform"]["tag"])
    g.mesh("Trim", world(v), uv, f, w, g.material("Trim", g.texture(pic, quality=92), rough=.85, double=True), n)
    t.clear()
    trim.prints(t, at)
    v, uv, f, w, n = t.mesh()
    g.mesh("Print", world(v), uv, f, w, g.material("Print", g.texture(trim.print_cell(**who["uniform"]), "PNG"), rough=.9, alpha="BLEND"), n)
if not args.no_anim:
    from clips import add_clips
    add_clips(g, args.src + "/cmu-mocap/data", names, parent, world(heads), world(tails), world(pv), *((outfit.legs, outfit.legs_w) if WEAR else (world(sv[is_jeans]), sw[is_jeans])), extra=who.get("clips", ()), peaceful=who.get("peaceful", False), stout=who.get("stout", (0, 0)), rest=who.get("rest_face"), held=HELD and HELD.local(parent))
if who.get("silver"):                                   # metallic paint over everything but the eyes
    for m in g.g["materials"]:
        if m["name"] in ("Skin", "Trousers", "Hair", "HairCap", "Belt", "Buckle", "Tin"):
            m["pbrMetallicRoughness"].pop("metallicRoughnessTexture", None)
            m["pbrMetallicRoughness"].update(metallicFactor=.55, roughnessFactor=.36)
g.occlude(lambda name: not name.startswith("Prop_") and name not in ("Hair", "Lashes", "Print") and not (name == "HairCap" and "cut" in (style or {})) and not (SHORT and name.startswith("Cuff")))   # a hem would blacken the cloth it covers, the see-through edge of the cap the forehead
g.save(args.out)
print(args.out, len(g.bin) // 1024, "KB, height", round(world(base[:13380])[:, 1].max(), 3))
