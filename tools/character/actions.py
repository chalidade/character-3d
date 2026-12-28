"""Clips that are posed by hand instead of cut from mocap: fighting, falling, and sitting on vehicles.

Every pose is a small set of numbers (where the hips, hands and feet are, how the trunk turns). The numbers are
eased from key to key and the limbs solved each frame, so feet stay planted and hands travel in clean arcs.
"""
import json
import os
import struct
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Rot
from anim import FPS

SIDES = (("Left", 1), ("Right", -1))


class Poser:
    def __init__(self, sk, stand, root):
        self.sk, self.stand, self.root = sk, stand.copy(), root.copy()
        J = self.J = sk.J
        P = sk.fk(stand[None], root[None])[0]
        self.P = P
        self.kids = {}
        for n, i in J.items():
            k = {i}
            for j in range(i + 1, len(sk.names)):
                if sk.parent[j] in k:
                    k.add(j)
            self.kids[n] = sorted(k)
        # a standing pose written in our own numbers; every key starts from it
        self.base = dict(hips=(0, 0, 0), turn=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), curl=(.25, .25), two=(0, 0))
        for s, sg in SIDES:
            c = s[0]
            hand = J[s + "Hand"]
            n, along = sk.palm(s)
            self.base["hand" + c] = P[hand] - [0, 0, 0]; self.base["pole" + c] = (sg * .35, -.2, -1.0)
            self.base["point" + c] = stand[hand] @ along; self.base["palm" + c] = stand[hand] @ n
            self.base["foot" + c] = P[J[s + "Foot"]]; self.base["knee" + c] = (sg * .12, 0, 1.0); self.base["toe" + c] = (0, 0, 0)

    def key(self, **k):
        return {**self.base, **k}

    def rot(self, W, bone, e):
        """Turn a bone and everything on it: e = (pitch forward, turn to his left, lean to his right)."""
        if np.any(np.abs(e) > 1e-6):
            R = Rot.from_euler("YXZ", [e[1], e[0], -e[2]]).as_matrix()
            for i in self.kids[bone]:
                W[i] = R @ W[i]

    def pose(self, k):
        sk, J = self.sk, self.J
        W, r = self.stand.copy(), self.root + k["hips"]
        self.rot(W, "Hips", np.array(k["turn"]))
        for b in ("Spine", "Spine1", "Spine2"):
            self.rot(W, b, np.array(k["chest"]) / 3)
        gone = np.array(k["turn"]) + k["chest"]                  # the head keeps looking ahead unless told otherwise
        for b in ("Neck", "Head"):
            self.rot(W, b, np.array(k["head"]) / 2 - gone * [.35, .42, .35] * (1 - k.get("limp", 0)))
        for s, sg in SIDES:
            c = s[0]
            sk.reach(W, r, s, np.array(k["foot" + c]), np.array(k["knee" + c]), ("UpLeg", "Leg", "Foot"))
            foot = [i for n, i in J.items() if n in (s + "Foot", s + "ToeBase", s + "Toe_End")]
            R = Rot.from_euler("YXZ", [k["toe" + c][1], k["toe" + c][0], 0]).as_matrix()
            for i in foot:
                W[i] = R @ self.stand[i]
            sk.reach(W, r, s, np.array(k["hand" + c]), np.array(k["pole" + c]))
            sk.aim_hand(W, s, np.array(k["point" + c], float), np.array(k["palm" + c], float), share=.6)
        for s, a, two in zip(("Left", "Right"), k["curl"], k["two"]):
            old = W.copy(); sk.fingers(W[None], a)
            other = [i for n, i in J.items() if not n.startswith(s + "Hand")]
            W[other] = old[other]
            if a > .5:                                       # in a fist the thumb lies over the fingers
                n, along = sk.palm(s); h = lambda q: sk.h[J[s + "Hand" + q]]
                over = h("Pinky1") - h("Index1"); over /= np.linalg.norm(over)
                for q, d in (("1", along * .75 + n * .65 - over * .1), ("2", along * .35 + n * .45 + over * .8), ("3", along * -.05 + n * .1 + over)):
                    i = J[f"{s}HandThumb{q}"]; b = h("Thumb" + str(int(q) + 1)) - h("Thumb" + q) if q != "3" else h("Thumb3") - h("Thumb2")
                    R = Rot.align_vectors([d / np.linalg.norm(d)], [b / np.linalg.norm(b)])[0]
                    now = Rot.from_matrix(W[J[s + "Hand"]].T @ W[i])
                    W[i] = W[J[s + "Hand"]] @ (now * Rot.from_rotvec((now.inv() * R).as_rotvec() * min((a - .5) * 2.5, 1))).as_matrix()
            if two > .02:                                    # index and middle finger stretched out and apart
                n, _ = sk.palm(s); n = W[J[s + "Hand"]] @ n; flat = old.copy(); sk.fingers(flat[None], 0)
                for q, d in (("Index", 1), ("Middle", -1)):
                    turn = Rot.from_rotvec(n * d * .17 * two * (1 if s == "Left" else -1)).as_matrix()
                    for i in (J[f"{s}Hand{q}{m}"] for m in "1234" if f"{s}Hand{q}{m}" in J):
                        W[i] = (Rot.from_matrix(W[i]) * Rot.from_rotvec((Rot.from_matrix(W[i]).inv() * Rot.from_matrix(turn @ flat[i])).as_rotvec() * two)).as_matrix()
        return W, r

    def play(self, keys, end):
        """keys: [(time, key)]. Returns world rotations and roots at the clip rate."""
        t = np.array([a for a, _ in keys]); T = np.arange(int(round(end * FPS)) + 1) / FPS
        track = {n: PchipInterpolator(t, np.array([np.atleast_1d(k.get(n, 0)) for _, k in keys], float))(np.clip(T, t[0], t[-1])) for n in {**keys[0][1], "limp": 0}}
        out = [self.pose({n: (v[i] if n != "limp" else v[i][0]) for n, v in track.items()}) for i in range(len(T))]
        return np.array([a for a, _ in out]), np.array([b for _, b in out])


def vehicle(name):
    """Sizes the vehicle builder left in the file: seat, grips, foot rests, in metres."""
    with open(os.path.join(os.path.dirname(__file__), f"../../assets/{name}.glb"), "rb") as f:
        b = f.read(20); return json.loads(f.read(struct.unpack("<I", b[12:16])[0]))["nodes"][0]["extras"]


def add_actions(emit, sk, stand, root, idle, ease_ends, extra=(), peaceful=False, rest=None):
    """peaceful: children neither fight nor get hurt, and don't drive."""
    p = Poser(sk, stand, root); K, P, J = p.key, p.P, p.J
    v = np.array
    hip, chest, head = P[J["Hips"]][1], P[J["Spine2"]][1] + .10, P[J["Head"]][1] + .06
    fL, fR = v(P[J["LeftFoot"]]), v(P[J["RightFoot"]])
    fist = dict(curl=(1, 1))

    def once(name, keys, end, back=True, n=4, **extra):
        q, r = p.play(keys, end)
        q, r = ease_ends(sk.local(q), r, idle, idle if back else None, n)
        emit(name, q, r, **extra)
        return q, r

    # --- what only some people do -------------------------------------------
    b = P[J["Head"]][1]; T = lambda n, f, ends: [(0, K())] + [(t, f(t)) for t in np.linspace(*ends, n)]
    if "Hover" in extra:                                     # a head in the air with what hangs below it: the spine sways like a tail, nothing walks
        def hover(name, n, f, **x):
            w, r = [], []
            for t in np.arange(n + 1) / n * 2 * np.pi:
                y, lean, sway, nod, loop = f(t); W = np.tile(np.eye(3), (len(sk.names), 1, 1))
                for k, b_ in enumerate(("Head", "Neck", "Spine2", "Spine1", "Spine", "Hips")): W[J[b_]] = (Rot.from_euler("x", (nod if k == 0 else lean * (.25 + .15 * k)) + sway * .5 * np.sin(2 * t - .7 * k)) * Rot.from_euler("z", sway * (.4 + .2 * k) * np.sin(t - .55 * k)) * Rot.from_euler("y", .5 * sway * np.sin(t - .3 * k))).as_matrix()
                h = [sk.h[J[b_]] for b_ in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head")]; at = np.array([0., h[-1][1] + y, 0.]) + loop       # the head leads, the rest hangs from it
                for b_, a_, i in zip(("Neck", "Spine2", "Spine1", "Spine", "Hips"), h[-2::-1], range(5)): at = at - W[J[b_]] @ (h[-1 - i] - a_)
                for i, b_ in enumerate(sk.names):
                    if b_ not in ("Head", "Neck", "Spine2", "Spine1", "Spine", "Hips"): W[i] = W[sk.parent[i]]
                w.append(W); r.append(at)
            emit(name, sk.local(np.array(w)), np.array(r), low=True, **x)
        z0 = np.zeros(3); hump = lambda t: .5 - .5 * np.cos(t); hold = dict(loop=True)
        hover("Idle", 120, lambda t: (.04 * np.sin(t), .05, .13, .04 * np.sin(t + 1), z0), face=rest or {}, **hold)
        hover("Walk", 60, lambda t: (.04 * np.sin(2 * t), .34, .16, -.02, z0), speed=1.25, own=True, **hold); hover("Run", 40, lambda t: (.05 * np.sin(2 * t), .72, .20, -.06, z0), speed=3.6, own=True, **hold)
        hover("Punch", 30, lambda t: (.02 * hump(t), .5 * hump(t), .10 * hump(t), .45 * np.sin(t), np.array([0, 0, .45 * hump(t)])), hit=.45); hover("HitReact", 18, lambda t: (0, -.5 * hump(t), .25 * hump(t), -.5 * hump(t), np.array([0, .05, -.25]) * hump(t)))
        return
    if "Drag" in extra:                                      # on the floor, legs trailing behind, pulling herself along on her hands
        far = lambda a, c: np.linalg.norm(P[J[a]] - P[J[c]]); leg = far("LeftUpLeg", "LeftLeg") + far("LeftLeg", "LeftFoot"); arm = far("LeftArm", "LeftForeArm") + far("LeftForeArm", "LeftHand"); trunk = P[J["LeftArm"]][1] - P[J["Hips"]][1]; broad = abs(P[J["LeftArm"]][0]); wide = abs(P[J["LeftUpLeg"]][0])
        base_ = lambda **k: K(**{**dict(turn=(1.02, 0, 0), chest=(-.34, 0, 0), head=(-.52, 0, 0), curl=(.12, .12), limp=.8), **k}); front = trunk * np.sin(.86) + .06
        def legs(s=0., t=0.): return {n + c: v_ for c, sg, l in (("L", 1, .97), ("R", -1, .86)) for n, v_ in (("foot", (sg * (wide * .8 + .02) + .10 * s + (.05 if sg < 0 else 0), .055, -leg * l + .02 * t)), ("knee", (sg * .55, -.55, .2)), ("toe", (1.45, sg * -.25, 0)))}
        def arms_(zl, zr, ul=0., ur=0.): return {n + c: v_ for c, sg, z_, u_ in (("L", 1, zl, ul), ("R", -1, zr, ur)) for n, v_ in (("hand", (sg * broad * (1.25 - .15 * u_), .035 + .11 * u_, front + z_)), ("pole", (sg * 1., .55, -.55)), ("point", (-sg * .12, -.10 - .5 * u_, 1)), ("palm", (0, -1, -.1 - .3 * u_)))}
        drop = lambda y: np.array([0, y - hip, 0]) - [0, 0, root[2]]; low = .135
        def loop(name, n, f, **x): w, r = zip(*[p.pose(f(t)) for t in np.arange(n + 1) / n * 2 * np.pi]); emit(name, sk.local(np.array(w)), np.array(r), loop=True, low=True, **x); return w[0], r[0]
        w0, r0 = loop("Idle", 150, lambda t: base_(hips=drop(low), head=(-.52 + .05 * np.sin(2 * t), .22 * np.sin(t), .16 * np.sin(t + .6)), chest=(-.34 + .025 * np.sin(2 * t), .04 * np.sin(t), 0), **legs(), **arms_(.10, .02)), face=rest or {}, floor=True)
        def crawl(step, amp):
            def f(t):
                go = lambda a: (step * np.cos(a), max(0, -np.sin(a))); (zl, ul), (zr, ur) = go(t), go(t + np.pi); s = np.sin(t); return base_(hips=drop(low + .012 * np.cos(2 * t)) + [.02 * s, 0, .015 * np.sin(2 * t)], turn=(1.02 + .03 * np.cos(2 * t), .10 * amp * s, .10 * amp * s), chest=(-.34 + .05 * np.cos(2 * t), .16 * amp * s, .05 * s), head=(-.50 - .05 * np.cos(2 * t), -.14 * s, .12 * s), **legs(-.5 * s, np.cos(2 * t)), **arms_(.04 + zl, .04 + zr, ul, ur))
            return f
        for name, n, step, amp in (("Walk", 46, .115, 1.), ("Run", 22, .135, 1.35)): loop(name, n, crawl(step, amp), speed=round(4 * step / (n / FPS), 3), own=True)
        rest_ = (sk.local(w0[None])[0], r0); q0 = base_(hips=drop(low), **legs(), **arms_(.10, .02)); reach = dict(handR=(-.05, .62, front + arm * .62), poleR=(-1, -.3, 0), pointR=(.1, .35, 1), palmR=(0, -1, .3))
        for name, ks, end, x in (("Punch", [(0, q0), (.22, {**q0, "turn": (.86, -.20, 0), "chest": (-.45, -.2, 0), **{**reach, "handR": (-.34, .55, front - .10)}}), (.42, {**q0, "turn": (.92, .22, 0), "chest": (-.40, .3, 0), "head": (-.6, -.2, 0), **reach, "curl": (.12, .3)}), (.95, q0)], .95, dict(hit=.40)), ("HitReact", [(0, q0), (.14, {**q0, "turn": (.84, .15, .1), "chest": (-.5, .2, 0), "head": (-.9, .3, .2)}), (.6, q0)], .6, {})):
            q, r = p.play(ks, end); q, r = ease_ends(sk.local(q), r, rest_, rest_, 4); emit(name, q, r, low=True, **x)
        return
    if "Salute" in extra:
        at = K(handR=(-.235, b + .055, .13), poleR=(-1, -.25, -.1), pointR=(.80, .55, .12), palmR=(.35, -.55, .75), chest=(-.04, 0, 0), head=(-.03, 0, 0), curl=(.25, .02))
        once("Salute", [(0, K()), (.45, at), (2.2, at), (2.7, K())], 2.7)
    if "Cheer" in extra:                                     # the rolled diploma held up high
        f = lambda t: K(handR=(-.30, b + .30 + .045 * np.sin(t * 9), .10), poleR=(-1, -.6, -.1), pointR=(-.12, 1, .10), palmR=(.25, .05, 1), chest=(-.07, .10, -.05), turn=(0, .06, 0), head=(-.12, -.08, 0), hips=(-.012, -.012 + .010 * np.sin(t * 9 + 1), 0),
                        curl=(.35, .62))
        once("Cheer", T(16, f, (.5, 2.9)) + [(3.5, K())], 3.5, prop="Diploma")
    if "Scold" in extra:                                     # one fist on the hip, the other hand jabbing the air
        def f(t):
            j = np.sin(t * 11) * (np.sin(t * 2.1) > -.3)
            return K(handR=(-.13 + .02 * np.sin(t * 3), chest + .10 + .045 * j, .50 + .03 * j), poleR=(-.8, -.8, 0), pointR=(.05, .10 - .25 * j, 1), palmR=(.55, -.8, 0), handL=(.27, hip + .055, -.02), poleL=(1, .1, -.55), pointL=(-.70, -.45, .45), palmL=(-.75, .1, -.5),
                     chest=(.16 + .02 * j, .14, 0), turn=(.06, .06, 0), head=(.05 - .04 * j, .10 * np.sin(t * 2.5), .03 * j), curl=(.5, .55), hips=(0, -.015, .02))
        once("Scold", T(34, f, (.4, 3.5)) + [(4.0, K())], 4.0)
    if "Direct" in extra:                                    # stop with one hand, wave on with the other
        def f(t):
            j = np.sin(t * 6)
            return K(handR=(-.36, b + .10, .20), poleR=(-.7, -1, 0), pointR=(-.05, 1, .06), palmR=(0, -.1, 1), handL=(.60 - .07 * j, chest + .10 + .06 * j, .22 + .05 * j), poleL=(.3, -1, -.2), pointL=(1 - .35 * j, .15 + .45 * j, .35), palmL=(-.2, .5, .9),
                     head=(0, .42 * ease_(t, .5, .9), 0), chest=(0, .10, 0), curl=(.10, .05))
        ease_ = lambda t, a, c: np.clip((t - a) / (c - a), 0, 1)
        once("Direct", T(34, f, (.45, 3.9)) + [(4.4, K())], 4.4)
    if "Phone" in extra:
        f = lambda t: K(handR=(-.155, b + .015, .085), poleR=(-.7, -1, .1), pointR=(.10, 1, -.12), palmR=(1, .1, -.15), head=(.05 + .03 * np.sin(t * 2.3), .10 * np.sin(t * 1.1), .10), chest=(0, .03 * np.sin(t), 0), curl=(.25, .42),
                        handL=(.20 + .03 * np.sin(t * 2.2), hip + .16 + .03 * np.sin(t * 2.9), .27), poleL=(.7, -.8, -.7), pointL=(-.1, .15, 1), palmL=(-.35, .9, 0))
        once("Phone", T(20, f, (.7, 4.6)) + [(5.3, K())], 5.3, prop="Phone")
    if "Selfie" in extra:                                    # the phone held out in front, a tilt of the head, two fingers beside the cheek
        f = lambda t: K(handR=(-.19 + .01 * np.sin(t * 1.7), b + .06 + .008 * np.sin(t * 2.3), .40), poleR=(-.9, -1, 0), pointR=(1, .05, .06), palmR=(.12, .10, -1), handL=(.20, b - .10, .13), poleL=(.8, -1, -.2), pointL=(.18, 1, .05), palmL=(.05, -.05, 1),
                        head=(-.03, -.10 + .05 * np.sin(t * 1.3), .10 + .03 * np.sin(t * 1.9)), chest=(-.02, -.06, .03), hips=(.012, 0, 0), curl=(.80, .40), two=(1, 0))
        once("Selfie", T(18, f, (.7, 4.0)) + [(4.7, K())], 4.7, prop="Phone")
    if "Peace" in extra:                                     # two fingers up beside the face
        f = lambda t: K(handR=(-.185, b - .03 + .008 * np.sin(t * 3), .17), poleR=(-.9, -1, -.1), pointR=(-.14, 1, .10), palmR=(.05, -.05, 1), head=(-.02, .08, -.10 + .03 * np.sin(t * 2.2)), chest=(0, .05, -.03), curl=(.25, .80), two=(0, 1))
        once("Peace", T(14, f, (.55, 2.8)) + [(3.4, K())], 3.4)
    if "Offer" in extra:                                     # an open hand towards what is for sale: "please, come in"
        def f(t):
            j = np.sin((t - .55) * 3.2)
            return K(handR=(-.40 - .035 * j, chest - .10 + .015 * j, .36), poleR=(-.55, -1, -.35), pointR=(-.55, .12, 1), palmR=(.25, 1, -.05), handL=(.07, hip + .19, .235), poleL=(1, -.6, -.4), pointL=(-1, .12, .30), palmL=(.05, .2, -1),
                     chest=(.07, -.07, 0), turn=(.03, -.04, 0), head=(.05 + .05 * np.sin(t * 3.2), -.14, -.05), curl=(.18, .06))
        once("Offer", T(16, f, (.55, 2.9)) + [(3.5, K())], 3.5)
    if "Count" in extra:                                     # the thumb slides note after note off the stack
        def f(t):
            j = .5 + .5 * np.sin(t * 9)
            return K(handL=(.095, chest - .16, .285), poleL=(.8, -.8, -.4), pointL=(-.55, .25, .85), palmL=(-.35, .90, -.2), handR=(-.085 - .05 * j, chest - .115 + .03 * j, .335), poleR=(-.8, -.8, -.4), pointR=(.65, .0, .75), palmR=(.40, -.85, .1),
                     head=(.42, 0, 0), chest=(.06, 0, 0), curl=(.35, .30 + .25 * j))
        once("Count", T(34, f, (.6, 3.9)) + [(4.5, K())], 4.5, prop="Money")
    rod = lambda up, palm: tuple(np.cross(palm, up))        # which way the fingers point when the hand closes round a rod
    if "Greet" in extra:                                     # hands together at the chest, with a small bow
        def f(t):
            j = np.sin(np.clip((t - .5) / 1.7, 0, 1) * np.pi)
            return K(handL=(.026, chest - .035, .225 + .02 * j), handR=(-.026, chest - .035, .225 + .02 * j), poleL=(1, -.55, -.35), poleR=(-1, -.55, -.35), pointL=(-.10, .92, .38), pointR=(.10, .92, .38), palmL=(-1, -.05, 0), palmR=(1, -.05, 0),
                     chest=(.10 * j, 0, 0), turn=(.05 * j, 0, 0), head=(.22 * j, 0, 0), curl=(.04, .04))
        once("Greet", T(9, f, (.5, 2.3)) + [(2.9, K())], 2.9)
    if "Sweep" in extra:                                     # both hands on the broom, strokes across the ground in front
        def f(t):
            j = np.sin((t - .6) * 3.9); up_ = v([.10 - .26 * j, .80, -.46]); up_ /= np.linalg.norm(up_); h = v([-.13 - .05 * j, hip - .085, .34 + .02 * j]); g = h + up_ * .30
            palm = v([.9, .0, .42]); palm -= up_ * (palm @ up_); palm /= np.linalg.norm(palm)
            return K(handR=h, poleR=(-1, -.5, -.6), pointR=rod(up_, palm), palmR=palm, handL=g + palm * .05, poleL=(1, -.6, -.3), pointL=rod(up_, palm), palmL=-palm, chest=(.26, -.10 * j, 0), turn=(.10, -.06 * j, 0), head=(.30, .10 * j, 0),
                     hips=(.012 * j, -.018, -.01), curl=(.62, .62))
        once("Sweep", T(40, f, (.6, 4.6)) + [(5.3, K())], 5.3, prop="Broom")
    if "Hoe" in extra:                                       # up over the shoulder and down into the soil
        def f(t):
            c = ((t - .7) / 1.45) % 1; k = np.interp(c, [0, .45, .55, .70, .80, 1], [0, 1, 1, 0, 0, 0]); k = k * k * (3 - 2 * k)      # 1: raised
            aim = v([0, -.42 + 1.30 * k, .90 - .42 * k]); aim /= np.linalg.norm(aim); h = v([-.10, .60 + .62 * k, .50 - .20 * k]) * [1, hip / .92, 1]; g = h - aim * .34; pr = v([1., 0, 0])
            return K(handR=h, poleR=(-1, -.3, -.5), pointR=rod(aim, pr), palmR=pr, handL=g + [.05, 0, 0], poleL=(1, -.3, -.5), pointL=rod(aim, pr), palmL=-pr, chest=(.62 - .55 * k, 0, 0), turn=(.42 - .36 * k, 0, 0), head=(.30 - .15 * k, 0, 0),
                     hips=(0, -.10 + .07 * k, -.10 + .07 * k), footL=fL + [.03, 0, .16], footR=fR + [-.03, 0, -.14], toeR=(.10, -.35, 0), curl=(.68, .68))
        once("Hoe", T(66, f, (.7, 5.05)) + [(5.7, K())], 5.7, prop="Hoe")
    if "Smoke" in extra:                                     # a slow draw, the hand comes down, and the smoke goes up
        low = dict(handR=(-.20, chest - .16, .30), poleR=(-.8, -1, -.2), pointR=(.42, .55, .72), palmR=(.72, -.62, .10)); lips = dict(handR=(-.095, b - .035, .175), poleR=(-.8, -1, .1), pointR=(.62, .78, .05), palmR=(.10, .05, -1))
        rest = dict(curl=(.25, .30))
        once("Smoke", [(0, K()), (.7, K(**low, **rest)), (1.4, K(**lips, **rest, head=(.03, -.03, 0))), (2.5, K(**lips, **rest, head=(.0, -.03, 0), chest=(-.05, 0, 0))), (3.3, K(**low, **rest, head=(-.16, .10, 0), chest=(-.04, 0, 0))), (4.6, K(**low, **rest, head=(-.05, .16, 0))), (5.3, K())], 5.3, prop="Cigarette")
    if "Baby" in extra:
        far = lambda a, c: np.linalg.norm(P[J[a]] - P[J[c]])
        thigh, shank, arm = far("LeftUpLeg", "LeftLeg"), far("LeftLeg", "LeftFoot"), far("LeftArm", "LeftForeArm") + far("LeftForeArm", "LeftHand"); trunk = P[J["LeftArm"]][1] - P[J["LeftUpLeg"]][1]; wide = abs(P[J["LeftUpLeg"]][0]); broad = abs(P[J["LeftArm"]][0])
        low = thigh * .96 + .022; wrist = .030                       # heights of the hips and the wrists while on all fours
        pitch = np.pi / 2 - np.arcsin(np.clip((arm * .93 + wrist - low) / trunk, -.6, .9)); front = low * 0 + trunk * np.sin(pitch); n, step = 32, .055; W, R = [], []
        for t in np.arange(n + 1) / n * 2 * np.pi:
            k = {}
            for c, sg, at in (("L", 1, 0), ("R", -1, np.pi)):        # an arm goes with the opposite knee
                go = lambda a: (step * np.cos(a), max(0, -np.sin(a)))  # sliding back on the floor, then forward through the air
                z, up_ = go(t + at); zk, uk = go(t + at + np.pi - .25)
                k["hand" + c] = (sg * broad * 1.10, wrist + .030 * up_, front + .03 + z); k["pole" + c] = (sg * .8, .2, -1); k["point" + c] = (-sg * .10, -.12 - .5 * up_, 1); k["palm" + c] = (0, -1, -.1 - .4 * up_)
                k["foot" + c] = (sg * (wide * 1.15 + .012), .032 + .008 * uk, zk - .012 - shank * .97); k["knee" + c] = (sg * .10, -1, .55); k["toe" + c] = (1.35, 0, 0)
            sway = np.sin(t - .2)
            w, r = p.pose(K(hips=np.array([.008 * sway, low - .004 * np.cos(2 * t) - hip, 0]) - [0, 0, root[2]], turn=(pitch, .06 * sway, .05 * sway), chest=(-.10, -.08 * sway, 0), head=(-.62 - .04 * np.cos(2 * t), -.05 * sway, 0), curl=(.12, .12), limp=.55, **k)); W.append(w); R.append(r)
        emit("Crawl", sk.local(np.array(W)), np.array(R), speed=round(4 * step / (n / FPS) / 2 * 2 / 2, 3), loop=True)
        # kneeling on the floor, sitting on the heels, patting the lap and looking about
        n, seat = 120, .118; W, R = [], []
        for t in np.arange(n + 1) / n * 2 * np.pi:
            pat = lambda a: max(0, np.sin(4 * t + a)) * (.5 + .5 * np.sin(t))
            k = dict(footL=(wide * .8, .036, -.045), footR=(-wide * .8, .036, -.045), kneeL=(.22, 0, 1), kneeR=(-.22, 0, 1), toeL=(1.35, -.1, 0), toeR=(1.35, .1, 0),
                     handL=(wide * 1.1, seat + .045 + .030 * pat(0), thigh * .75), handR=(-wide * 1.1, seat + .045 + .030 * pat(np.pi), thigh * .75), poleL=(1, -.2, -.6), poleR=(-1, -.2, -.6), pointL=(-.30, -.15, 1), pointR=(.30, -.15, 1), palmL=(-.15, -1, -.1), palmR=(.15, -1, -.1))
            w, r = p.pose(K(hips=np.array([0, seat - hip, 0]) - [0, 0, root[2]], turn=(.02, 0, .02 * np.sin(t)), chest=(.05 + .02 * np.sin(2 * t), .06 * np.sin(t), 0), head=(-.02 + .06 * np.sin(2 * t + 1), .30 * np.sin(t), .05 * np.sin(t + 1)), curl=(.25, .25), **k)); W.append(w); R.append(r)
        emit("SitFloor", sk.local(np.array(W)), np.array(R), loop=True)
    if peaceful:
        return

    # --- fighting -----------------------------------------------------------
    up = lambda s, x=.10, y=0, z=.26: {"hand" + ("L" if s > 0 else "R"): (s * x, chest + .10 + y, z), "pole" + ("L" if s > 0 else "R"): (s * .5, -1, -.2),
                                       "point" + ("L" if s > 0 else "R"): (-s * .25, .85, .45), "palm" + ("L" if s > 0 else "R"): (-s * .9, .1, -.4)}
    guard = {**up(1), **up(-1, .13, -.04, .20), **fist}
    step = dict(footL=fL + [0, 0, .20], footR=fR + [-.03, 0, -.12], toeR=(.25, -.5, 0))
    once("Punch", [(0, K()),
                   (.13, K(**{**guard, "handR": (-.20, chest - .02, .02), "poleR": (-.4, -.6, -1), "pointR": (.1, .15, 1), "palmR": (.6, -.7, 0)}, footL=fL + [0, .05, .12], footR=fR + [-.02, 0, -.08], toeR=(.1, -.3, 0), turn=(0, -.25, 0), chest=(.05, -.45, 0), hips=(0, -.035, -.03))),
                   (.25, K(**{**guard, "handR": (-.02, chest + .14, .66), "poleR": (-.7, -.7, 0), "pointR": (.05, 0, 1), "palmR": (.15, -1, 0)}, **step, turn=(.05, .30, 0), chest=(.12, .55, 0), hips=(0, -.06, .08))),
                   (.32, K(**{**guard, "handR": (-.02, chest + .13, .63), "poleR": (-.7, -.7, 0), "pointR": (.05, 0, 1), "palmR": (.15, -1, 0)}, **step, turn=(.05, .28, 0), chest=(.12, .50, 0), hips=(0, -.06, .08))),
                   (.46, K(**{**guard, "curl": (.8, .8)}, footL=fL + [0, .03, .10], footR=fR + [-.02, 0, -.06], hips=(0, -.03, .02), chest=(.05, .1, 0))), (.62, K())], .62, hit=.25)
    arms = {**up(1, .20, -.02, .24), **up(-1, .24, -.10, .10), **fist}
    once("Kick", [(0, K()),
                  (.18, K(**arms, footR=v([-.10, hip - .30, .16]), kneeR=(-.1, .5, 1), toeR=(.5, 0, 0), hips=(.05, -.03, -.02), turn=(-.05, .10, 0), chest=(.10, .10, 0), kneeL=(.2, 0, 1), toeL=(0, .35, 0))),
                  (.34, K(**arms, footR=v([-.04, hip - .02, .80]), kneeR=(-.1, 1, .3), toeR=(-1.15, 0, 0), hips=(.05, -.02, .06), turn=(-.42, .22, 0), chest=(.10, .10, 0), kneeL=(.2, 0, 1), toeL=(0, .45, 0))),
                  (.42, K(**arms, footR=v([-.04, hip - .04, .76]), kneeR=(-.1, 1, .3), toeR=(-1.1, 0, 0), hips=(.05, -.02, .06), turn=(-.40, .20, 0), chest=(.10, .10, 0), kneeL=(.2, 0, 1), toeL=(0, .45, 0))),
                  (.58, K(**arms, footR=v([-.10, .42, .22]), kneeR=(-.1, .5, 1), toeR=(.3, 0, 0), hips=(.04, -.02, 0), chest=(.06, .05, 0), kneeL=(.2, 0, 1), toeL=(0, .2, 0))),
                  (.80, K())], .80, hit=.35)
    flung = lambda y, z, x=.30: dict(handL=(x + .06, y, z), handR=(-x, y - .05, z + .04), poleL=(.6, -1, -.4), poleR=(-.6, -1, -.4), pointL=(.35, .35, .8), pointR=(-.35, .3, .8), palmL=(-.4, -.5, .6), palmR=(.4, -.5, .6), curl=(.15, .15))
    once("HitReact", [(0, K()),
                      (.10, K(**flung(chest - .12, .22), hips=(.02, -.04, -.10), turn=(-.12, .22, 0), chest=(-.28, .28, .08), head=(-.45, .35, .1), footR=fR + [0, .04, -.10])),
                      (.24, K(**flung(chest - .22, .20), hips=(.02, -.07, -.14), turn=(.10, .12, 0), chest=(.12, .15, .05), head=(.10, .15, .05), footR=fR + [-.02, 0, -.26], toeR=(.15, -.2, 0))),
                      (.52, K())], .52)
    # down on the back: the whole body tips over while the hips drop, feet slide a little forward
    lie = dict(hips=(0, .115 - hip, -.38), turn=(-1.5, .06, 0), chest=(-.05, 0, .06), head=(-.02, .30, 0), limp=1,
               handL=(.50, .055, -.52), handR=(-.46, .055, -.70), poleL=(1, .2, -.6), poleR=(-1, .2, .2), pointL=(.75, 0, .5), pointR=(-.8, 0, -.4), palmL=(0, 1, .1), palmR=(0, 1, .1), curl=(.35, .35),
               footL=v([fL[0] + .05, .085, .44]), footR=v([fR[0] - .05, .16, .26]), kneeL=(.35, 1, 0), kneeR=(-.35, 1, .1), toeL=(-1.25, .3, 0), toeR=(-.45, -.25, 0))
    fall = [(0, K()),
            (.16, K(**flung(chest, .30), hips=(0, -.06, -.12), turn=(-.22, .1, 0), chest=(-.15, .1, 0), head=(-.2, .1, 0), limp=.5)),
            (.40, K(**{**flung(chest - .45, -.02, .42), "pointL": (.8, .1, .3), "pointR": (-.8, .1, .3)}, hips=(0, -.45, -.34), turn=(-.75, .1, 0), chest=(.15, .05, 0), head=(.25, .1, 0), limp=.8,
                      footL=fL + [.02, 0, .14], footR=fR + [-.02, .05, .10], toeL=(-.35, .1, 0), toeR=(-.2, -.1, 0), kneeL=(.25, .6, 1), kneeR=(-.25, .6, 1))),
            (.62, K(**{**lie, "hips": (0, .13 - hip, -.38), "turn": (-1.38, .06, 0), "head": (.25, .2, 0), "handL": (.50, .12, -.45), "handR": (-.46, .10, -.62), "footL": v([fL[0] + .05, .20, .40]), "footR": v([fR[0] - .05, .22, .24]), "toeL": (-.9, .3, 0)})),
            (.74, K(**{**lie, "head": (-.10, .28, 0)})), (.86, K(**{**lie, "hips": (0, .125 - hip, -.38), "footL": v([fL[0] + .05, .11, .43])})), (1.0, K(**lie))]
    q, r = once("Fall", fall, 1.0, back=False)
    down = (q[-1], r[-1])
    emit("Lying", *(np.repeat(a[-1:], 31, 0) for a in (q, r)), loop=True)
    push = dict(handL=(.24, .06, -.62), handR=(-.24, .06, -.62), poleL=(.6, .3, -1), poleR=(-.6, .3, -1), pointL=(.5, -.1, -.8), pointR=(-.5, -.1, -.8), palmL=(0, -1, 0), palmR=(0, -1, 0), curl=(.05, .05))
    near = dict(footL=fL + [.02, 0, -.02], footR=fR + [-.02, 0, .08], kneeL=(.3, .5, 1), kneeR=(-.3, .5, 1), toeL=(0, .1, 0), toeR=(0, -.1, 0))
    W, rr = p.play([(0, K(**lie)),
                    (.35, K(**{**push, "handL": (.34, .06, -.60), "handR": (-.34, .06, -.60)}, hips=(0, .125 - hip, -.38), turn=(-.70, 0, 0), chest=(.45, 0, 0), head=(.3, 0, 0), limp=.4, footL=fL + [.03, .01, .12], footR=fR + [-.03, .01, .16], toeL=(-.15, .1, 0), toeR=(-.15, -.1, 0), kneeL=(.3, 1, .5), kneeR=(-.3, 1, .5))),
                    (.72, K(**push, **near, hips=(0, .30 - hip, -.26), turn=(.10, 0, 0), chest=(.55, 0, 0), head=(-.1, 0, 0))),
                    (1.05, K(**near, hips=(0, .58 - hip, -.13), turn=(.45, 0, 0), chest=(.40, 0, 0), handL=(.15, .56, .20), handR=(-.15, .56, .26), poleL=(.8, 0, -.6), poleR=(-.8, 0, -.6), pointL=(-.1, -.8, .5), pointR=(.1, -.8, .5), palmL=(-.1, -.5, -.8), palmR=(.1, -.5, -.8), curl=(.2, .2))),
                    (1.5, K())], 1.5)
    emit("GetUp", *ease_ends(sk.local(W), rr, down, idle, 5))
    # hands up, trembling: loops
    n = 60; T = np.arange(n + 1) / n * 2 * np.pi; W, R = [], []
    for t in T:
        a = .006 * np.sin(9 * t); b = .010 * np.sin(2 * t)
        w, r = p.pose(K(hips=(0, -.05 + .4 * b, -.03), turn=(0, 0, 0), chest=(-.06 + b, .03 * np.sin(t), 0), head=(.10, .10 * np.sin(t), 0), kneeL=(.05, 0, 1), kneeR=(-.05, 0, 1),
                        handL=(.33 + a, head - .02 + b, .14), handR=(-.33 + a, head + .01 + b, .14), poleL=(.6, -1, .1), poleR=(-.6, -1, .1), pointL=(.12, 1, .06), pointR=(-.12, 1, .06), palmL=(0, -.1, 1), palmR=(0, -.1, 1), curl=(.06, .06)))
        W.append(w); R.append(r)
    emit("HandsUp", sk.local(np.array(W)), np.array(R), loop=True)

    if "Float" in extra:                                     # hanging in the air, arms drifting: loops
        n = 90; W, R = [], []
        for t in np.arange(n + 1) / n * 2 * np.pi:
            up_, a, b = .38 + .05 * np.sin(t), np.sin(t - .9), np.sin(t - 1.6)
            w, r = p.pose(K(hips=(.015 * np.sin(t + 1), up_, -.02), turn=(.05 + .02 * a, .05 * np.sin(t), .02 * b), chest=(-.05 + .03 * a, 0, 0), head=(.10 - .03 * b, .08 * np.sin(t + .6), .05 * a), curl=(.38, .30),
                            handL=(.50 + .03 * a, chest - .20 + up_ + .05 * a, .16), handR=(-.48 - .03 * b, chest - .24 + up_ + .05 * b, .20), poleL=(.6, -.5, -1), poleR=(-.6, -.5, -1), pointL=(.75, -.45, .35 + .1 * b), pointR=(-.75, -.50, .40 + .1 * a), palmL=(0, -1, .1), palmR=(0, -1, .1),
                            footL=fL + [-.02, up_ + .02 + .015 * a, -.05 + .02 * a], footR=fR + [.03, up_ + .07 + .015 * b, -.13 + .02 * b], kneeL=(.05, 0, 1), kneeR=(-.05, 0, 1), toeL=(.95, .05, 0), toeR=(1.05, -.05, 0)))
            W.append(w); R.append(r)
        emit("Float", sk.local(np.array(W)), np.array(R), loop=True)

    # --- on vehicles: the clip is in the vehicle's own space, so give the character the vehicle's place ---
    def ride(name, car, seat, hold, feet, lean, bend=0, knees=.25, pedal=0, toes=(0, 0), sit=.085, **more):
        """seat, hold, feet: points on the vehicle. The hands are set back so that the palms, not the wrists, are on the grips."""
        n = 150 if not pedal else 30
        seat = v(seat, float); W, R = [], []
        for i in range(n + 1):
            t = 2 * np.pi * i / n; k = dict(hips=seat + [0, sit, 0] - root + [0, 0, -.02], turn=(lean, 0, 0), chest=(bend + .012 * np.sin(2 * t) * (not pedal), 0, .03 * np.sin(t) * bool(pedal)), **{"curl": (.72, .72), **more})
            for (s, sg), g, f in zip(SIDES, hold, feet):
                c = s[0]; g, f = v(g, float), v(f, float)
                if pedal:
                    a = t + (0 if sg > 0 else np.pi); f = f + [0, pedal * np.sin(a), -pedal * np.cos(a)]
                k.update({"hand" + c: g + [0, .045, -.085], "pole" + c: (sg * .7, -.8, -.4), "point" + c: (-sg * .15, -.32, 1), "palm" + c: (-sg * .10, -1, -.30),
                          "foot" + c: f + [0, .095, -.05], "knee" + c: (sg * knees, .6, 1), "toe" + c: (toes[0], sg * toes[1], 0)})
            w, r = p.pose(K(**k)); W.append(w); R.append(r)
        extra = dict(crank=-4.169) if pedal else {}       # turn of the crank node at the start of the clip
        emit(name, sk.local(np.array(W)), np.array(R), loop=True, on=car, **extra, seat=[round(float(x), 4) for x in seat])
    for name, car in (("RideScooter", "motor-matic"), ("RideTrail", "motor-trail"), ("Pedal", "becak"), ("Drive", "mobil-hatchback")):
        try:
            x = vehicle(car)
        except FileNotFoundError:
            continue
        s = v(x["seat"])
        if name == "Drive":
            ride(name, car, s, [s + [d, .30, .43] for d in (.16, -.16)], [(s[0] + .12, .22, s[2] + .70), (s[0] - .10, .22, s[2] + .74)], -.28, .10, .12, toes=(-.45, .1), sit=.09)
        elif name == "Pedal":
            ride(name, car, s, x["grips"], [(.13, .333, -.184), (-.13, .333, -.184)], .12, .12, .10, pedal=x["pedal"], sit=.07)
        else:
            ride(name, car, s, x["grips"], x["feet"], .06, .10, .30)
    x = vehicle("motor-matic") if os.path.exists(os.path.join(os.path.dirname(__file__), "../../assets/motor-matic.glb")) else None
    if x:
        s = v(x["pillion"])
        hands = [s + [sg * .13, .10, .22] for sg in (1, -1)]
        ride("RidePillion", "motor-matic", s, hands, [(.20, .40, s[2] + .22), (-.20, .40, s[2] + .22)], .02, .06, .45, curl=(.3, .3))
