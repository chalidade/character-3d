"""Minimal binary glTF writer: skinned meshes, embedded images, animations."""
import io
import json
import struct
import numpy as np


class GLB:
    def __init__(self):
        self.placed = []                # (name, positions, normals, triangles, attributes) of every mesh
        self.bin = bytearray()
        self.g = dict(asset=dict(version="2.0", generator="simulator-game character builder"),
                      scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[],
                      textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)],
                      accessors=[], bufferViews=[], skins=[], animations=[])

    def view(self, data, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        bv = dict(buffer=0, byteOffset=len(self.bin), byteLength=len(data))
        if target:
            bv["target"] = target
        self.bin += data
        self.g["bufferViews"].append(bv)
        return len(self.g["bufferViews"]) - 1

    def acc(self, a, kind, target=None, bounds=False, normalized=False):
        a = np.ascontiguousarray(a)
        ct = {"float32": 5126, "uint16": 5123, "uint32": 5125, "uint8": 5121, "int16": 5122, "int8": 5120}[a.dtype.name]
        d = dict(bufferView=self.view(a.tobytes(), target), componentType=ct, count=len(a), type=kind)
        if normalized:
            d["normalized"] = True
        if bounds:
            b = a.reshape(len(a), -1)
            d["min"], d["max"] = b.min(0).tolist(), b.max(0).tolist()
        self.g["accessors"].append(d)
        return len(self.g["accessors"]) - 1

    def sparse(self, a):
        """VEC3 accessor that stores only the rows that are not zero."""
        small = a.dtype == np.int8                              # directions: bytes, read as -1..1
        a = a if small else a.astype(np.float32)
        i = np.where(np.abs(a.astype(np.float32)).max(1) > 1e-6)[0]
        d = dict(componentType=5120 if small else 5126, count=len(a), type="VEC3", min=a.min(0).tolist(), max=a.max(0).tolist(), **(dict(normalized=True) if small else {}))
        if len(i):
            d["sparse"] = dict(count=len(i), indices=dict(bufferView=self.view(i.astype(np.uint32).tobytes()), componentType=5125),
                               values=dict(bufferView=self.view(a[i].tobytes())))
        self.g["accessors"].append(d)
        return len(self.g["accessors"]) - 1

    def texture(self, img, fmt="JPEG", **kw):
        b = io.BytesIO()
        img.save(b, fmt, **(kw or (dict(quality=88) if fmt == "JPEG" else {})))
        self.g["images"].append(dict(bufferView=self.view(b.getvalue()), mimeType=f"image/{fmt.lower()}"))
        self.g["textures"].append(dict(source=len(self.g["images"]) - 1, sampler=0))
        return dict(index=len(self.g["textures"]) - 1)

    def material(self, name, tex=None, color=(1, 1, 1, 1), rough=0.8, normal=None, nscale=1.0,
                 alpha=None, cutoff=0.5, double=False, roughmap=None):
        m = dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=list(color), metallicFactor=0,
                                                      roughnessFactor=rough))
        if tex:
            m["pbrMetallicRoughness"]["baseColorTexture"] = tex
        if roughmap:                    # green channel, multiplied by `rough`
            m["pbrMetallicRoughness"]["metallicRoughnessTexture"] = roughmap
        if normal:
            m["normalTexture"] = dict(normal, scale=nscale)
        if alpha:
            m["alphaMode"] = alpha
            if alpha == "MASK":
                m["alphaCutoff"] = cutoff
        if double:
            m["doubleSided"] = True
        self.g["materials"].append(m)
        return len(self.g["materials"]) - 1

    def occlude(self, casts=lambda name: True, rays=96, reach=.22, strength=.85):
        """Store how open each vertex is to the sky as vertex colour, so creases and cavities are dark."""
        import trimesh
        from trimesh.ray.ray_pyembree import RayMeshIntersector
        world = trimesh.util.concatenate([trimesh.Trimesh(p, t, process=False) for n, p, _, t, _ in self.placed if casts(n)])
        caster = RayMeshIntersector(world)
        z, a = np.sqrt(1 - (np.arange(rays) + .5) / rays), np.arange(rays) * 2.39996
        r = np.sqrt(1 - z * z)
        disk = np.stack([r * np.cos(a), r * np.sin(a), z], 1)   # cosine weighted
        for name, p, n, _, at in self.placed:
            n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            t = np.cross(n, np.where(np.abs(n[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]))
            t /= np.linalg.norm(t, axis=1, keepdims=True)
            b = np.cross(n, t)
            d = np.einsum("rk,kvc->vrc", disk, np.stack([t, b, n])).reshape(-1, 3)
            o = np.repeat(p + n * .0015, rays, 0)
            hit, ray, _ = caster.intersects_location(o, d, multiple_hits=False)
            dark = np.zeros(len(o))
            dark[ray] = np.clip(1 - np.linalg.norm(hit - o[ray], axis=1) / reach, 0, 1) ** .5
            open_ = 1 - strength * {"Teeth": .4, "Tongue": .75, "Ceiling": .3, "Gable": .45, "Kaca": .15, "Etalase": .2, "Boks": .2}.get(name, 1) * dark.reshape(-1, rays).mean(1)
            c = np.full((len(p), 4), 255, np.uint8)
            c[:, :3] = (open_[:, None] * 255).astype(np.uint8)
            at["COLOR_0"] = self.acc(c, "VEC4", 34962, normalized=True)

    def skeleton(self, names, parent, heads):
        base = len(self.g["nodes"])
        for i, n in enumerate(names):
            t = heads[i] - (heads[parent[i]] if parent[i] >= 0 else 0)
            self.g["nodes"].append(dict(name=n, translation=[float(x) for x in t]))
        for i, p in enumerate(parent):
            if p >= 0:
                self.g["nodes"][base + p].setdefault("children", []).append(base + i)
            else:
                self.g["scenes"][0]["nodes"].append(base + i)
        ibm = np.tile(np.eye(4, dtype=np.float32), (len(names), 1, 1))
        ibm[:, 3, :3] = -heads   # column-major storage
        self.g["skins"].append(dict(joints=list(range(base, base + len(names))), skeleton=base,
                                    inverseBindMatrices=self.acc(ibm.astype(np.float32), "MAT4")))
        self.joint0 = base

    def mesh(self, name, pos, uv, faces, weights, material, normals=None, morphs=None):
        """faces: [(vi, ti)] polygons. Splits vertices on UV seams, keeps smooth normals."""
        if normals is None:
            normals = smooth_normals(pos, [f[0] for f in faces])
        key, vi, ti, tri = {}, [], [], []
        for a, b in faces:
            c = []
            for x, y in zip(a, b):
                if (x, y) not in key:
                    key[x, y] = len(vi); vi.append(x); ti.append(y)
                c.append(key[x, y])
            tri += [[c[0], c[k], c[k + 1]] for k in range(1, len(c) - 1)]
        vi = np.array(vi); u = uv[ti].astype(np.float32).copy(); u[:, 1] = 1 - u[:, 1]
        w = weights[vi]
        j = np.argsort(-w, 1)[:, :4]
        ww = np.take_along_axis(w, j, 1); ww /= ww.sum(1, keepdims=True)
        q = np.round(ww * 65535).astype(int); q[:, 0] += 65535 - q.sum(1)
        j[q == 0] = 0
        idx = np.array(tri, np.uint32).reshape(-1)
        at = dict(POSITION=self.acc(pos[vi].astype(np.float32), "VEC3", 34962, True),
                  NORMAL=self.acc(normals[vi].astype(np.float32), "VEC3", 34962),
                  TEXCOORD_0=self.acc(u, "VEC2", 34962),
                  JOINTS_0=self.acc(j.astype(np.uint8), "VEC4", 34962),
                  WEIGHTS_0=self.acc(q.astype(np.uint16), "VEC4", 34962, normalized=True))
        prim = dict(attributes=at, material=material,
                    indices=self.acc(idx.astype(np.uint16) if len(vi) < 65535 else idx, "SCALAR", 34963))
        m = dict(name=name, primitives=[prim])
        if morphs:                      # {name: (position deltas, normal deltas)}
            prim["targets"] = [dict(POSITION=self.sparse(p[vi]), NORMAL=self.sparse(n[vi])) for p, n in morphs.values()]
            m["weights"] = [0] * len(morphs)
            m["extras"] = dict(targetNames=list(morphs))
        self.placed.append((name, pos[vi], normals[vi], np.array(tri), at))
        self.g["meshes"].append(m)
        self.g["nodes"].append(dict(name=name, mesh=len(self.g["meshes"]) - 1, skin=0))
        self.g["scenes"][0]["nodes"].append(len(self.g["nodes"]) - 1)

    def animation(self, name, times, rot, root, extras=None, move=None):
        """rot: frames x joints x quat(xyzw) local; root: frames x 3 translation of joint 0; move: the same for other joints, {joint: frames x 3}."""
        a = dict(name=name, channels=[], samplers=[])
        t = self.acc(times.astype(np.float32), "SCALAR", bounds=True)

        def ch(node, path, acc):
            a["samplers"].append(dict(input=t, output=acc, interpolation="LINEAR"))
            a["channels"].append(dict(sampler=len(a["samplers"]) - 1, target=dict(node=node, path=path)))
        ch(self.joint0, "translation", self.acc(root.astype(np.float32), "VEC3"))
        for i, v in (move or {}).items():
            ch(self.joint0 + i, "translation", self.acc(v.astype(np.float32), "VEC3"))
        for i in range(rot.shape[1]):
            q = np.round(rot[:, i] * 32767).astype(np.int16)
            ch(self.joint0 + i, "rotation", self.acc(q, "VEC4", normalized=True))
        if extras:
            a["extras"] = extras
        self.g["animations"].append(a)

    def save(self, path):
        g = {k: v for k, v in self.g.items() if v != []}
        while len(self.bin) % 4:
            self.bin.append(0)
        g["buffers"] = [dict(byteLength=len(self.bin))]
        j = json.dumps(g, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(self.bin)))
            f.write(struct.pack("<II", len(j), 0x4E4F534A) + j)
            f.write(struct.pack("<II", len(self.bin), 0x004E4942) + self.bin)


def smooth_normals(pos, polys):
    n = np.zeros_like(pos)
    for p in polys:
        q = pos[p]
        c = np.zeros(3)
        for k in range(1, len(p) - 1):
            c += np.cross(q[k] - q[0], q[k + 1] - q[0])
        n[p] += c
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
