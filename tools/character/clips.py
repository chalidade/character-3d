"""The character's animation set, cut from CMU mocap takes."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot, Slerp
from actions import add_actions
from anim import BVH, FPS, Skeleton, best_loop, close_loop, face_forward


def ground(sk, W, root, contact=True):
    """Put the soles on y=0: every frame if a foot is always down, else once per clip."""
    low = sk.feet(W, root)[:, :, 1].min(1)
    root = root.copy()
    root[:, 1] -= gaussian_filter1d(low, 1.5, mode="nearest") if contact else np.percentile(low, 8)
    return root


def breathe(sk, W, n, amount=1.0):
    """Living hold: a single pose with breathing and a slow head drift. Loops exactly."""
    t = np.arange(n + 1) / n * 2 * np.pi
    W = np.repeat(W[None], n + 1, 0).copy()
    br = np.sin(2 * t)
    for name, ax, a in (("Spine1", "x", -.010 * br), ("Spine2", "x", -.014 * br), ("Neck", "x", .016 * br),
                        ("Head", "y", .10 * np.sin(t) + .05 * np.sin(2 * t + 1)), ("Head", "x", .025 * np.sin(t + 2)),
                        ("LeftArm", "z", .012 * br), ("RightArm", "z", -.012 * br)):
        i = sk.J[name]
        R = Rot.from_euler(ax, (a * amount)[:, None]).as_matrix()
        kids = [i]
        for k in range(i + 1, len(sk.names)):
            if sk.parent[k] in kids:
                kids.append(k)
        for k in kids:
            W[:, k] = R @ W[:, k]
    return W


def ease_ends(q, r, pose_a=None, pose_b=None, n=8):
    """Blend the first/last n frames towards given (quat, root) poses."""
    q, r = q.copy(), r.copy()
    for pose, order in ((pose_a, range(n)), (pose_b, range(len(q) - 1, len(q) - 1 - n, -1))):
        if pose is None:
            continue
        for k, f in enumerate(order):
            w = 1 - k / n; w = w * w * (3 - 2 * w)
            for j in range(q.shape[1]):
                a, b = Rot.from_quat(q[f, j]), Rot.from_quat(pose[0][j])
                q[f, j] = (a * Rot.from_rotvec((a.inv() * b).as_rotvec() * w)).as_quat()
            r[f] = r[f] * (1 - w) + pose[1] * w
    for j in range(q.shape[1]):
        for k in range(1, len(q)):
            if q[k, j] @ q[k - 1, j] < 0:
                q[k, j] *= -1
    return q, r


def add_clips(g, data, names, parent, heads, tails, shoe, seat_pts, seat_w, extra=(), peaceful=False, stout=(0, 0), rest=None, held=None):
    """stout: how far the arms hang away from a wide body (radians), and how much higher the hands rest on the lap (metres). rest: the face shapes of someone who never looks friendly."""
    sole = {}
    for side, sg in (("Left", 1), ("Right", -1)):
        p = shoe[shoe[:, 0] * sg > 0]
        x = p[:, 0].mean()
        ball = heads[names.index(side + "ToeBase")][2]
        sole[side] = (np.array([x, 0, p[:, 2].min() + .02]), np.array([x, 0, ball + .02]))
    sk = Skeleton(names, parent, heads, tails, sole)
    bvh = lambda n: BVH(f"{data}/{n.split('_')[0].zfill(3)}/{n}.bvh")
    J = sk.J

    drags = "Drag" in extra or "Hover" in extra
    grip = dict(held or {})                                                  # what is held stays held: fingers closed in every movement
    if "Grip" in extra:
        W = np.tile(np.eye(3), (1, len(names), 1, 1)); sk.fingers(W, .92); q0 = sk.local(W)[0]; grip.update({i: q0[i] for i, nm in enumerate(names) if nm.startswith("RightHand") and nm != "RightHand"})

    def emit(name, q, r, **extra):
        if drags and not extra.pop("low", False):              # someone who can't stand up has her own few movements
            return
        for i, k in grip.items():
            q = q.copy(); q[:, i] = k
        g.animation(name, np.arange(len(q)) / FPS, q, r, dict(duration=round((len(q) - 1) / FPS, 3), **extra))
        print(f"  {name:10s} {(len(q) - 1) / FPS:5.2f}s", extra)

    def clear(W):                                              # keep the arms off a wide body
        for side, sg in (("Left", 1), ("Right", -1)) if stout[0] else ():
            for i, nm in enumerate(names):
                if nm.startswith(side) and any(k in nm for k in ("Arm", "Hand")):
                    W[..., i, :, :] = Rot.from_euler("z", sg * stout[0] * (1 if nm == side + "Arm" else .55)).as_matrix() @ W[..., i, :, :]

    def bent(W):                                               # an old man's back, the face kept up
        for nm, a in (("Spine", .05), ("Spine1", .06), ("Spine2", .06), ("Neck", .0), ("Head", -.13)) if "Cane" in extra else ():
            i = J[nm]; kids = [i]
            for k in range(i + 1, len(names)):
                if parent[k] in kids:
                    kids.append(k)
            for k in kids:
                W[..., k, :, :] = Rot.from_euler("x", a).as_matrix() @ W[..., k, :, :]

    def cane(W, r, at, tilt=0):
        """Left hand on a walking stick: `at` is the wrist (one point or one a frame), tilt: how far the stick leans, tip backwards."""
        left = [i for i, nm in enumerate(names) if nm.startswith("LeftHand") and nm != "LeftHand"]
        for k, (w, o, p, a) in enumerate(zip(W, r, np.broadcast_to(at, (len(W), 3)), np.broadcast_to(tilt, len(W)))):
            sk.reach(w, o, "Left", np.array(p), np.array([.55, -.1, -1.0]))
            sk.aim_hand(w, "Left", np.array([.0, -np.cos(a), -np.sin(a)]), np.array([-1.0, 0, 0]), share=.6)
            q = w[None].copy(); sk.fingers(q, .78); w[left] = q[0][left]

    stick = np.array([.325, .815, .13]); on_stick = dict(prop="Cane") if "Cane" in extra else {}

    def cycle(name, take, lo, hi, curl, contact):
        W, r = face_forward(*sk.retarget(bvh(take)))
        d, a, n = best_loop(W, r, lo, hi)
        W, r = W[a:a + n + 1], r[a:a + n + 1]
        R = Rot.from_euler("y", -np.arctan2(*(r[-1] - r[0])[[0, 2]])).as_matrix()     # travel along +z
        W, r = R @ W, r @ R.T
        r = ground(sk, W, r, contact)
        speed = (r[-1, 2] - r[0, 2]) / (n / FPS)
        r[:, 2] -= np.linspace(r[0, 2], r[-1, 2], n + 1); r[:, 0] -= r[:, 0].mean(); r[:, 2] -= r[:, 2].mean()
        sk.fingers(W, curl); clear(W); bent(W)
        # start on the left heel strike so walk and run stay in phase when blended
        f = sk.feet(W, r)[:-1]
        k = int((f[:, 0, 2] - f[:, 2, 2]).argmax())
        if "Cane" in extra and name == "Walk":                 # the stick goes with the right foot: planted from its heel strike on
            p = ((np.arange(n + 1) - k) / n - .5) % 1; hold = p < .62; u = np.where(hold, p / .62, (p - .62) / .38)
            go = np.where(hold, 1 - 2 * u, -np.cos(np.pi * u))    # 1: far in front, -1: behind
            up = np.where(hold, 0, np.sin(np.pi * u))
            cane(W, r, stick + np.stack([0 * go, .035 * up - .02 * go ** 2, .10 * go], 1), -.27 * go)
        q, r = close_loop(sk.local(W), r)
        q = np.concatenate([q[k:-1], q[:k + 1]]); r = np.concatenate([r[k:-1], r[:k + 1]])
        for j in range(q.shape[1]):
            for i in range(1, len(q)):
                if q[i, j] @ q[i - 1, j] < 0:
                    q[i, j] *= -1
        emit(name, q, r, speed=round(float(speed), 3), loop=True, **(on_stick if name == "Walk" else {}))

    # Idle: a relaxed standing frame, kept alive with breathing
    b = bvh("16_01")
    W, r = face_forward(*sk.retarget(b, 0, 12, slice(0, 12)))
    stand = W[3].copy()
    for side, sg in (("Left", 1), ("Right", -1)):              # feet a little apart, as drawn
        for bone in ("UpLeg", "Leg"):
            stand[J[side + bone]] = Rot.from_euler("z", sg * .045).as_matrix() @ stand[J[side + bone]]
    sk.square_up(stand); clear(stand); bent(stand)
    Wi = breathe(sk, stand, 150); sk.fingers(Wi, .22)
    ri = ground(sk, Wi, np.repeat(r[3:4], 151, 0)); ri[:, [0, 2]] = 0
    f = sk.feet(Wi[:1], ri[:1])[0]
    ri[:, [0, 2]] -= f[:, [0, 2]].mean(0) - [0, .0]
    if "Cane" in extra:
        cane(Wi, ri, stick)
    qi = sk.local(Wi)
    emit("Idle", qi, ri, loop=True, **({"peaceful": True} if peaceful else {}), **({"face": rest} if rest else {}), **on_stick)
    idle = (qi[0], ri[0])

    cycle("Walk", "07_01", 28, 42, .35, True)
    cycle("Run", "09_01", 18, 26, .75, False)

    # Sitting: down, hold, up. Horizontal motion stays in the clip.
    b = bvh("143_18")
    h = b.pos[:, 0, 1]
    low = h[:90].min()
    s0 = int(np.where(h[:45] > h[0] * .97)[0].max()) - 8
    s1 = int(np.where(h[:90] < low * 1.02)[0].min()) + 3
    s2 = int(np.where(h[:95] < low * 1.05)[0].max())
    s3 = s2 + int(np.where(h[s2:s2 + 40] > h[0] * .98)[0].min()) + 6
    s0 = max(s0, 0)
    W, r = face_forward(*sk.retarget(b, 0, s3 + 1, slice(0, 10)))
    sk.fingers(W, .3)
    r = ground(sk, W, r)
    f0 = sk.feet(W[s0:s0 + 1], r[s0:s0 + 1])[0][:, [0, 2]].mean(0)
    r[:, [0, 2]] += (sk.feet(np.asarray(Wi[:1]), ri[:1])[0][:, [0, 2]].mean(0) - f0)
    if "Cane" in extra:                                        # it stays beside him, a little nearer once he sits
        u = np.clip((r[:, 2] - r[s0, 2]) / (r[s1, 2] - r[s0, 2]), 0, 1)[:, None]; near = np.array([.285, .800, .03]); cane(W, r, stick * (1 - u) + near * u)
    q = sk.local(W)
    # rest the hands on the thighs
    hold = W[s1].copy()
    P = sk.fk(hold[None], r[s1:s1 + 1])[0]
    for side, sg in (("Left", 1), ("Right", -1)):
        hip, knee = P[J[side + "UpLeg"]], P[J[side + "Leg"]]
        leg = (knee - hip) / np.linalg.norm(knee - hip)
        sk.reach(hold, r[s1], side, hip + (knee - hip) * .62 + [sg * .015, .128 + stout[1], 0], np.array([sg * .9, -.25, -.5]))
        sk.aim_hand(hold, side, leg * .95 + np.array([-sg * .30, -.12, 0]), np.array([-sg * .15, -1.0, 0]))
    W[s1] = hold; sk.fingers(W[s1:s1 + 1], .22)
    if "Cane" in extra:
        cane(W[s1:s1 + 1], r[s1:s1 + 1], near)
    Wh = breathe(sk, W[s1], 150, .8); rh = np.repeat(r[s1:s1 + 1], 151, 0)
    qh = sk.local(Wh)
    # what the chair must match: lowest point of the thighs and seat of the trousers
    P = sk.fk(Wh[:1], rh[:1])[0]
    v = sum(seat_w[:, i:i + 1] * ((seat_pts - heads[i]) @ Wh[0, i].T + P[i]) for i in range(len(names)))
    hip = P[J["Hips"]]
    under = v[(np.abs(v[:, 2] - hip[2]) < .10)]
    qd, rd = ease_ends(q[s0:s1 + 1], r[s0:s1 + 1], idle, (qh[0], rh[0]), 14)
    emit("SitDown", qd, rd, **on_stick)
    emit("SitIdle", qh, rh, loop=True, seat=round(float(np.percentile(under[:, 1], 3)), 3), back=round(float(hip[2]), 3), **on_stick)
    qu, ru = ease_ends(q[s2:s3 + 1], r[s2:s3 + 1], (qh[0], rh[0]), idle, 9)
    emit("StandUp", qu, ru, **on_stick)

    def shot(name, take, a, z, curl=.3, contact=True, **kw):
        W, r = face_forward(*sk.retarget(bvh(take), a, z, slice(0, 10)))
        sk.fingers(W, curl)
        r = ground(sk, W, r, contact)
        r[:, [0, 2]] += ri[0, [0, 2]] - r[0, [0, 2]]
        q, r = ease_ends(sk.local(W), r, idle, idle, 9)
        emit(name, q, r, **kw)

    shot("Jump", "16_01", 18, 66, .4, False)
    # Wave: authored on top of the idle. The elbow stays put beside the chest, the forearm swings
    # from it, and the open hand stays in line with the forearm, trailing it a little. On the way
    # up and down the hand passes in front of the body, elbow bending first, as people do.
    n, up, down = 98, 15, 19
    Ww, rw = Wi[:n].copy(), ri[:n]
    ease = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
    via = lambda a, b, c, u: unit((1 - u) ** 2 * unit(a) + 2 * u * (1 - u) * unit(b) + u ** 2 * unit(c))
    lean = lambda a: np.array([-np.sin(a), np.cos(a), .20])
    for k in range(n):
        u = ease(k / up) * ease((n - 1 - k) / down)
        p = (k - up) / FPS * 2 * np.pi * 1.35
        a = .22 + .25 * np.sin(p)
        sk.point_arm(Ww[k], "Right", via((-.15, -1, -.03), (-.40, -1, .10), (-.54, -.80 + .03 * np.sin(p), .30), u),
                     via((-.10, -1, .12), (-.35, .10, 1.2), lean(a), u))
        sk.aim_hand(Ww[k], "Right", via((-.02, -1, .12), (-.30, .10, 1.2), lean(a - .10 * np.cos(p) - .10), u),
                    via((1, 0, -.25), (.8, -.6, .5), (0, -.20, 1), u), share=.6)
        sk.fingers(Ww[k:k + 1], .22 - .17 * u)
    for i, nm in enumerate(names):
        if not nm.startswith("Right"):
            Ww[:, i] = Wi[:n, i]
    emit("Wave", *ease_ends(sk.local(Ww), rw, idle, idle, 4), **on_stick)
    # Dance: the take only moves the arms, so the hips, knees and chest get the beat added here
    W, _ = face_forward(*sk.retarget(bvh("143_35"), 0, 158, slice(0, 10)))
    sk.fingers(W, .15)
    r = np.repeat(ri[:1], len(W), 0)
    ankles = {s: sk.fk(Wi[:1], ri[:1])[0][J[s + "Foot"]] for s in ("Left", "Right")}
    legs = [i for i, nm in enumerate(names) if nm.endswith(("Leg", "Foot", "ToeBase", "Toe_End"))]
    W[:, legs] = Wi[:1, legs]
    upper = [i for i in range(1, len(names)) if i not in legs]
    turn = lambda roll, yaw: (Rot.from_euler("y", yaw) * Rot.from_euler("z", roll)).as_matrix()
    for k in range(len(W)):
        on = min(k, len(W) - 1 - k, 12) / 12                    # ease in and out
        p = k / FPS * 2 * np.pi / 1.2
        s, bounce = np.sin(p) * on, (.5 + .5 * np.cos(2 * p)) * on
        W[k, 0] = turn(-.13 * s, .12 * s) @ W[k, 0]
        W[k, upper] = turn(.05 * s, -.06 * s) @ W[k, upper]
        W[k, J["Spine"]] = turn(-.08 * s, .08 * s) @ W[k, J["Spine"]]
        W[k, J["Head"]] = Rot.from_euler("xz", [.05 * bounce, .05 * s]).as_matrix() @ W[k, J["Head"]]
        r[k] += [.05 * s, -.018 * on - .022 * bounce, 0]
        for side, sg in (("Left", 1), ("Right", -1)):
            sk.reach(W[k], r[k], side, ankles[side], np.array([sg * .10, 0, 1.0]), ("UpLeg", "Leg", "Foot"))
    emit("Dance", *ease_ends(sk.local(W), r, idle, idle, 9))
    add_actions(emit, sk, Wi[0], ri[0], idle, ease_ends, extra, peaceful, rest)
