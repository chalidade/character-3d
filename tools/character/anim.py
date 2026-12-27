"""CMU motion capture (BVH) -> clips on our skeleton."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot, Slerp

MAP = {"Hips": "Hips", "Spine": "LowerBack", "Spine1": "Spine", "Spine2": "Spine1", "Neck": "Neck", "Head": "Head"}
for s in ("Left", "Right"):
    for b in ("Shoulder", "Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot", "ToeBase"):
        MAP[s + b] = s + b
LIMBS = ("Arm", "ForeArm", "Hand", "UpLeg", "Leg")
FPS = 30


class BVH:
    def __init__(self, path):
        names, parent, offs, nch, stack, end = [], [], [], [], [], False
        lines = iter(open(path))
        for line in lines:
            p = line.split()
            if not p:
                continue
            if p[0] in ("ROOT", "JOINT"):
                names.append(p[1]); parent.append(stack[-1] if stack else -1)
            elif p[0] == "End":
                end = True
            elif p[0] == "{":
                stack.append(-9 if end else len(names) - 1)
            elif p[0] == "}":
                stack.pop(); end = False
            elif p[0] == "OFFSET" and not end:
                offs.append([float(x) for x in p[1:]])
            elif p[0] == "CHANNELS":
                nch.append(int(p[1]))
            elif p[0] == "Frame":
                step = max(int(round(1 / FPS / float(p[2]))), 1)
                break
        data = np.array([[float(x) for x in l.split()] for l in lines if l.strip()])[1::step]
        self.names, F = names, len(data)
        self.rot = np.zeros((F, len(names), 3, 3)); self.pos = np.zeros((F, len(names), 3))
        c = 0
        for i, n in enumerate(names):
            if nch[i] == 6:
                root = data[:, :3]; c = 3
            r = Rot.from_euler("ZYX", data[:, c:c + 3], degrees=True).as_matrix(); c += 3
            if parent[i] < 0:
                self.rot[:, i], self.pos[:, i] = r, root
            else:
                self.rot[:, i] = self.rot[:, parent[i]] @ r
                self.pos[:, i] = self.pos[:, parent[i]] + self.rot[:, parent[i]] @ np.array(offs[i])
        self.parent, self.off = parent, np.array(offs)

    def __getitem__(self, n):
        return self.names.index(n)


def shortest(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    return Rot.align_vectors([b], [a])[0].as_matrix() if a @ b < .99999 else np.eye(3)


class Skeleton:
    """Target skeleton; rest-pose world rotations are identity."""

    def __init__(self, names, parent, heads, tails, sole):
        self.names, self.parent, self.h, self.t = names, parent, heads, tails
        self.sole = sole            # {side: (heel point, toe point)} in rest space
        self.J = {n: i for i, n in enumerate(names)}

    def palm(self, s):
        """Rest-pose palm normal and finger direction of a hand."""
        h = lambda n: self.h[self.J[s + "Hand" + n]]
        along = h("Middle1") - h("")
        n = np.cross(h("Index1") - h("Pinky1"), along) * (-1 if s == "Left" else 1)
        return n / np.linalg.norm(n), along / np.linalg.norm(along)

    def level(self, b, bone, frames):
        """Correction that makes a bone upright on average over the given frames."""
        up = b.rot[frames, b[MAP[bone]]][:, 1].mean(0)      # world up seen from the bone
        return shortest(np.array([0, 1.0, 0]), up)

    def stance(self, b, side):
        """Frames where a foot is planted flat: ankle and toe both nearly still."""
        v = sum(np.linalg.norm(np.gradient(b.pos[:, b[side + j]], axis=0), axis=1) for j in ("Foot", "ToeBase"))
        v = gaussian_filter1d(v, 1)
        return v <= np.sort(v)[max(len(v) // 8, 3)]

    def straighten(self, b, bone, C, rest, frames):
        """Correction (in the source bone's frame) that makes a standing leg vertical seen from the side."""
        R = Rot.from_matrix(b.rot[frames, b[bone]]).mean().as_matrix()
        f = b.rot[frames, 0, :, 2].mean(0) * [1, 0, 1]
        f /= np.linalg.norm(f)
        d = R @ C @ rest / np.linalg.norm(rest)
        want = d - f * (d @ f - (.035 if bone.endswith("UpLeg") else -.05))      # knees just unlocked
        return R.T @ shortest(d, want) @ R

    def retarget(self, b, a=0, z=None, upright=None):
        """World rotations and root positions for frames a..z of a BVH.

        upright: frames in which the actor simply stands. They calibrate the take: there our
        skeleton must stand straight too. Without them only the head is levelled, over the whole take.
        """
        J, z = self.J, z or len(b.rot)
        stand, upright = upright, slice(None) if upright is None else upright
        level = ("Neck", "Head") if stand is None else ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head")
        fix = {n: self.level(b, n, upright) for n in level}
        for s in ("Left", "Right"):
            for n in ("Foot", "ToeBase"):
                fix[s + n] = self.level(b, s + n, self.stance(b, s))
        W = np.tile(np.eye(3), (z - a, len(self.names), 1, 1))
        hand_roll = {}
        for i, n in enumerate(self.names):
            if n not in MAP:
                W[:, i] = W[:, self.parent[i]]; continue
            C = fix.get(n, np.eye(3))
            if n.endswith(LIMBS) and n not in ("LeftHand", "RightHand"):
                side = n[:4] if n[0] == "L" else n[:5]
                kid = {"Arm": "ForeArm", "ForeArm": "Hand", "UpLeg": "Leg", "Leg": "Foot"}[n[len(side):]]
                C = shortest(self.h[J[side + kid]] - self.h[i], b.off[b[side + kid]])
                if stand is not None and kid in ("Leg", "Foot"):
                    C = self.straighten(b, MAP[n], C, self.h[J[side + kid]] - self.h[i], stand) @ C
                if kid == "Hand":          # roll the forearm so the palm matches the mocap T-pose (down)
                    d = b.off[b[side + kid]] / np.linalg.norm(b.off[b[side + kid]])
                    p = C @ self.palm(side)[0]
                    p -= d * (p @ d)
                    down = np.array([0, -1.0, 0])
                    roll = np.arctan2(np.cross(p, down) @ d, p @ down)
                    C = Rot.from_rotvec(d * roll * .5).as_matrix() @ C
                    hand_roll[side] = d, roll * .5
            elif n.endswith("Hand"):
                side = n[:-4]
                d, roll = hand_roll[side]
                fore = b.rot[a:z, b[MAP[side + "ForeArm"]]]
                rel = np.swapaxes(fore, 1, 2) @ W[:, self.parent[i]]
                W[:, i] = fore @ Rot.from_rotvec(d * roll).as_matrix() @ rel
                continue
            W[:, i] = b.rot[a:z, b[MAP[n]]] @ C
            if n.endswith("Shoulder"):      # let the collarbones drop: natural, sloping shoulders
                W[:, i] = W[:, i] @ Rot.from_euler("z", -.04 if n[0] == "L" else .04).as_matrix()
        ln = lambda p: np.linalg.norm(p)
        src = ln(b.off[b["LeftLeg"]]) + ln(b.off[b["LeftFoot"]])
        tgt = ln(self.h[J["LeftLeg"]] - self.h[J["LeftUpLeg"]]) + ln(self.h[J["LeftFoot"]] - self.h[J["LeftLeg"]])
        mid = (b.pos[a:z, b["LeftUpLeg"]] + b.pos[a:z, b["RightUpLeg"]]) / 2 * tgt / src
        rest = (self.h[J["LeftUpLeg"]] + self.h[J["RightUpLeg"]]) / 2 - self.h[J["Hips"]]
        return W, mid - W[:, J["Hips"]] @ rest

    def fk(self, W, root):
        P = np.zeros((len(W), len(self.names), 3)); P[:, 0] = root
        for i, p in enumerate(self.parent):
            if p >= 0:
                P[:, i] = P[:, p] + W[:, p] @ (self.h[i] - self.h[p])
        return P

    def feet(self, W, root):
        """Height of heel and toe of both shoes: frames x 4 x 3."""
        P = self.fk(W, root); o = []
        for s in ("Left", "Right"):
            for bone, pt in zip(("Foot", "ToeBase"), self.sole[s]):
                i = self.J[s + bone]
                o.append(P[:, i] + W[:, i] @ (pt - self.h[i]))
        return np.stack(o, 1)

    def fingers(self, W, curl):
        """Close the spread fingers and curl them by `curl` (0 open .. 1 fist)."""
        for s, sg in (("Left", 1), ("Right", -1)):
            hand = self.J[s + "Hand"]
            n, along = self.palm(s)
            k = np.cross(along, n)                       # curling axis: fingers bend towards the palm
            for f in ("Index", "Middle", "Ring", "Pinky", "Thumb"):
                j = [self.J[f"{s}Hand{f}{q}"] for q in (1, 2, 3)]
                d = self.h[j[1]] - self.h[j[0]]; d /= np.linalg.norm(d)
                flat = d - n * (d @ n)
                gather = Rot.from_rotvec(Rot.align_vectors([along], [flat / np.linalg.norm(flat)])[0].as_rotvec()
                                         * (.5 if f == "Thumb" else .75))
                ang = 0
                for i, share in zip(j, (.35, .5, .4) if f == "Thumb" else (1.1, 1.5, .9)):
                    ang += share * curl * (.85 if f == "Index" else 1)
                    W[:, i] = W[:, hand] @ (Rot.from_rotvec(k * ang) * gather).as_matrix()

    def reach(self, W, root, side, target, pole, limb=("Arm", "ForeArm", "Hand")):
        """Two-bone IK: put the wrist at `target`, elbow towards `pole` (single pose, in place).

        With limb=("UpLeg", "Leg", "Foot") it places the ankle instead and leaves the foot as it is.
        """
        J = self.J
        a, f, h = (J[side + n] for n in limb)
        P = self.fk(W[None], root[None])[0]
        l1, l2 = np.linalg.norm(self.h[f] - self.h[a]), np.linalg.norm(self.h[h] - self.h[f])
        d = target - P[a]; L = min(np.linalg.norm(d), (l1 + l2) * .995); d /= np.linalg.norm(d)
        x = (l1 ** 2 - l2 ** 2 + L ** 2) / (2 * L)
        p = pole - d * (pole @ d); p /= np.linalg.norm(p)
        elbow = P[a] + d * x + p * np.sqrt(max(l1 ** 2 - x ** 2, 0))
        W[a] = shortest(P[f] - P[a], elbow - P[a]) @ W[a]
        old = P[h] - P[f]
        R = shortest(old, P[a] + d * L - elbow)
        kids = [i for i, n in enumerate(self.names) if n.startswith(side + "Hand")] if limb[2] == "Hand" else []
        for i in [f] + kids:
            W[i] = R @ W[i]

    def square_up(self, W):
        """Stand evenly on both sides, arms hanging as drawn: straight, a little off the body (in place)."""
        J = self.J
        flip = np.diag([-1.0, 1, 1])
        other = [J[n.replace("Left", "?").replace("Right", "Left").replace("?", "Right")] for n in self.names]
        W[:] = Rot.concatenate([Rot.from_matrix([a, flip @ b @ flip]).mean() for a, b in zip(W, W[other])]).as_matrix()
        for s, sg in (("Left", 1), ("Right", -1)):
            a, f, h = (J[s + n] for n in ("Arm", "ForeArm", "Hand"))
            hand = [i for i, n in enumerate(self.names) if n.startswith(s + "Hand")]
            for i, k, want, kids in ((a, f, (sg * .15, -1, -.03), [a, f] + hand), (f, h, (sg * .10, -1, .12), [f] + hand)):
                R = shortest(W[i] @ (self.h[k] - self.h[i]), np.array(want, float))
                W[kids] = R @ W[kids]
            self.aim_hand(W, s, np.array([sg * .02, -1, .12]), np.array([-sg * 1.0, 0, -.25]), share=.6)

    def aim_hand(self, W, side, along, palm, share=0.0):
        """Orient a hand by finger direction and palm normal (single pose, in place).

        share: how much of the roll the forearm takes over, so that the wrist does not twist.
        """
        n, d = self.palm(side)
        i = self.J[side + "Hand"]
        R = Rot.align_vectors([along, palm], [d, n], weights=[1, .8])[0].as_matrix()
        twist = R @ W[i].T
        if share:
            f = self.J[side + "ForeArm"]
            ax = W[f] @ (self.h[i] - self.h[f]); ax /= np.linalg.norm(ax)
            W[f] = Rot.from_rotvec(ax * (Rot.from_matrix(twist).as_rotvec() @ ax) * share).as_matrix() @ W[f]
        for k, nm in enumerate(self.names):
            if nm.startswith(side + "Hand"):
                W[k] = twist @ W[k]

    def roll_arm(self, W, side, angle):
        """Turn the upper arm about its own length; the forearm keeps its direction but rolls along (in place)."""
        J = self.J
        a, f, h = (J[side + n] for n in ("Arm", "ForeArm", "Hand"))
        bone, fore = self.h[f] - self.h[a], self.h[h] - self.h[f]
        ax = W[a] @ bone; ax /= np.linalg.norm(ax)
        d = W[f] @ fore
        W[a] = Rot.from_rotvec(ax * angle).as_matrix() @ W[a]
        new = shortest(W[a] @ fore, d) @ W[a]
        R = new @ W[f].T
        for i, n in enumerate(self.names):
            if n.startswith(side + "ForeArm") or n.startswith(side + "Hand"):
                W[i] = R @ W[i]

    def wrist_twist(self, W, side, along, palm):
        """How far the hand would have to roll against the forearm to be aimed like this (radians)."""
        T = W.copy()
        self.aim_hand(T, side, along, palm)
        f, h = self.J[side + "ForeArm"], self.J[side + "Hand"]
        ax = W[f] @ (self.h[h] - self.h[f]); ax /= np.linalg.norm(ax)
        q = Rot.from_matrix(T[h] @ W[f].T).as_quat()
        a = 2 * np.arctan2(q[:3] @ ax, q[3])
        return (a + np.pi) % (2 * np.pi) - np.pi

    def local(self, W):
        q = np.zeros((len(W), len(self.names), 4))
        for i, p in enumerate(self.parent):
            m = W[:, i] if p < 0 else np.swapaxes(W[:, p], 1, 2) @ W[:, i]
            v = Rot.from_matrix(m).as_quat()
            for k in range(1, len(v)):
                if v[k] @ v[k - 1] < 0:
                    v[k] *= -1
            q[:, i] = v
        return q


def face_forward(W, root):
    """Turn the clip so the average heading is +z and it starts at the origin."""
    f = W[:, 0, :, 2].mean(0)
    travel = root[-1] - root[0]
    if np.hypot(travel[0], travel[2]) > 6:
        f = travel
    R = Rot.from_euler("y", -np.arctan2(f[0], f[2])).as_matrix()
    root = root @ R.T
    root[:, [0, 2]] -= root[0, [0, 2]]
    return R @ W, root


def best_loop(W, root, lo, hi):
    """Start and length whose ends match best in pose and velocity."""
    key = W[:, :, :, 1:].reshape(len(W), -1)
    y = root[:, 1:2] * 1.0
    f = np.hstack([key, y])
    vel = np.gradient(f, axis=0) * 4
    f = np.hstack([f, vel])
    best = (1e9, 0, lo)
    for n in range(lo, min(hi, len(f) - 2) + 1):
        d = ((f[n:] - f[:-n]) ** 2).sum(1)
        i = d.argmin()
        if d[i] < best[0]:
            best = (d[i], i, n)
    return best


def close_loop(q, root):
    """Spread the end mismatch over the whole clip so the last frame equals the first."""
    n = len(q); t = np.linspace(0, 1, n)
    e = t - .5
    out = q.copy()
    for j in range(q.shape[1]):
        a, b = Rot.from_quat(q[0, j]), Rot.from_quat(q[-1, j])
        err = (b.inv() * a).as_rotvec()
        out[:, j] = (Rot.from_quat(q[:, j]) * Rot.from_rotvec(err[None] * e[:, None])).as_quat()
        for k in range(1, n):
            if out[k, j] @ out[k - 1, j] < 0:
                out[k, j] *= -1
    r = root + (root[0] - root[-1])[None] * e[:, None]
    return out, r
