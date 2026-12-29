"""Arms that never swing because they carry something: one fixed pose, used to place what is carried and to hold it in every clip."""
import numpy as np
from anim import Skeleton

ARM = ("Arm", "ForeArm", "Hand")
WAYS = {                                                     # upper arm, forearm, fingers, palm, curl; for the left arm, x mirrored for the right
    "cradle": ((.42, -.90, .10), (-.62, .10, .78), (-.95, .05, .30), (0, 1, .12), .30),
    "lantern": ((.20, -.96, .16), (-.02, -.18, .98), (0, -.10, 1), (-.35, -1, 0), .92),
    "map": ((.30, -.95, -.04), (.10, -.93, .34), (0, -.88, .46), (-1, 0, .05), .22),        # a folder upright against the side
    "cup": ((.22, -.97, .08), (-.12, .16, .98), (-.20, .08, .97), (-1, 0, .2), .62),            # a glass held upright in front
    "hang": ((.26, -.96, .05), (.06, -.98, .18), (0, -1, .10), (-1, 0, -.1), .92)}


class Held:
    """ways: {"Left": "cradle", "Right": "lantern"}. W: world turns of the arm bones while the chest is upright; P: where those joints are then."""

    def __init__(self, names, heads, ways):
        self.names, self.h = names, dict(zip(names, heads)); sk = Skeleton(names, None, heads, None, None); self.W, self.P, self.ways = np.tile(np.eye(3), (len(names), 1, 1)), {}, ways; self.J = sk.J
        for side, way in ways.items():
            m = np.array([1 if side == "Left" else -1, 1, 1]); up, fore, along, palm, curl = (np.array(v, float) * (m if np.ndim(v) else 1) for v in WAYS[way]); W = np.tile(np.eye(3), (len(names), 1, 1)); sk.point_arm(W, side, up, fore); sk.aim_hand(W, side, along, palm); sk.fingers(W[None], float(curl)); mine = [i for i, n in enumerate(names) if n.startswith(side) and any(k in n for k in ARM)]; self.W[mine] = W[mine]
            p = self.h[side + "Arm"]; self.P[side + "Arm"] = p
            for a, b in (("Arm", "ForeArm"), ("ForeArm", "Hand")): p = p + self.W[self.J[side + a]] @ (self.h[side + b] - self.h[side + a]); self.P[side + b] = p

    def rest(self, side, v, turn_only=False):
        """Points as they should be while carried -> where they belong in the rest pose, fixed to that hand."""
        R = self.W[self.J[side + "Hand"]]; return v @ R if turn_only else (v - self.P[side + "Hand"]) @ R + self.h[side + "Hand"]

    def palm(self, side):
        """The middle of the hand while it carries."""
        i = lambda n: self.h[side + "Hand" + n]; return self.P[side + "Hand"] + self.W[self.J[side + "Hand"]] @ ((i("Index1") + i("Pinky1")) / 2 - self.h[side + "Hand"])

    def local(self, parent):
        from scipy.spatial.transform import Rotation as Rot
        return {i: Rot.from_matrix(self.W[parent[i]].T @ self.W[i]).as_quat() for i, n in enumerate(self.names) if any(n.startswith(s) for s in self.ways) and any(k in n for k in ARM)}
