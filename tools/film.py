"""Close-up copies of the characters, for cut scenes. python3 film.py assets out-folder name...

Every triangle, every face shape and the cloth relief stay; only the storage is tighter: pictures of at most
1024 pixels as WebP, numbers in bytes instead of floats. No clips: `Character.light()` lends them the player's.
"""
import io
import sys
from pathlib import Path
import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "character")]
from glb import GLB
from ringan import File

SIDE = dict(Body=1024)      # pictures of the other parts get CLOTH
CLOTH = 768


def film(src, out, side=SIDE, cloth=CLOTH, quality=86, creases=False):
    """creases: keep how the light turns on a moving face too, not only where it moves."""
    sides = side
    f = File(src); g = f.g; o = GLB(); o.g["asset"]["generator"] = "character-3d tools/film.py"
    o.g["nodes"] = g["nodes"]; o.g["scenes"] = g["scenes"]; o.g["samplers"] = g.get("samplers", o.g.get("samplers", []))
    o.g["skins"] = [dict(s, inverseBindMatrices=o.acc(f.acc(s["inverseBindMatrices"]).astype(np.float32), "MAT4")) for s in g["skins"]]
    side = {}                                            # picture -> its largest side
    for m in g["meshes"]:
        q = g["materials"][m["primitives"][0]["material"]]; pbr = q["pbrMetallicRoughness"]
        for t in (pbr.get("baseColorTexture"), pbr.get("metallicRoughnessTexture"), q.get("normalTexture")):
            if t: i = g["textures"][t["index"]]["source"]; side[i] = max(side.get(i, 0), sides.get(m["name"], cloth))
    for i in range(len(g["images"])):
        pic = f.image(next(k for k, t in enumerate(g["textures"]) if t["source"] == i)); pic.thumbnail((side.get(i, 64),) * 2); b = io.BytesIO(); pic.save(b, "WEBP", quality=quality, method=4 if creases else 6)
        o.g["images"].append(dict(bufferView=o.view(b.getvalue()), mimeType="image/webp"))
    o.g["textures"] = [dict({k: v for k, v in t.items() if k != "source"}, extensions=dict(EXT_texture_webp=dict(source=t["source"]))) for t in g["textures"]]
    o.g["materials"] = g["materials"]
    byte4 = lambda a, t, k: np.pad(np.round(a * k), ((0, 0), (0, 4 - a.shape[1]))).astype(t)

    def packed(a, kind, normalized=False):
        i = o.acc(a, "VEC4", 34962, normalized=normalized)
        if kind == "VEC3": o.g["accessors"][i]["type"] = "VEC3"; o.g["bufferViews"][o.g["accessors"][i]["bufferView"]]["byteStride"] = 4 * a.dtype.itemsize
        return i
    for m in g["meshes"]:
        n = {k: v for k, v in m.items() if k != "primitives"}; n["primitives"] = []; o.g["meshes"].append(n)
        for p in m["primitives"]:
            a = {k: f.acc(v) for k, v in p["attributes"].items()}; uv = a["TEXCOORD_0"]; w = np.round(a["WEIGHTS_0"] * 255).astype(int); w[np.arange(len(w)), w.argmax(1)] += 255 - w.sum(1); j = a["JOINTS_0"].astype(np.uint8); j[w == 0] = 0
            idx = f.acc(p["indices"]).ravel()
            q = dict(material=p["material"], indices=o.acc(idx.astype(np.uint16 if len(uv) < 65536 else np.uint32), "SCALAR", 34963), attributes=dict(
                POSITION=o.acc(a["POSITION"].astype(np.float32), "VEC3", 34962, True), NORMAL=packed(byte4(a["NORMAL"], np.int8, 127), "VEC3", True),
                TEXCOORD_0=o.acc(np.round(uv * 65535).astype(np.uint16), "VEC2", 34962, normalized=True) if uv.min() >= 0 and uv.max() <= 1 else o.acc(uv.astype(np.float32), "VEC2", 34962),
                JOINTS_0=packed(j, "VEC4"), WEIGHTS_0=packed(w.astype(np.uint8), "VEC4", True)))
            if "COLOR_0" in a: q["attributes"]["COLOR_0"] = packed(byte4(np.clip(a["COLOR_0"], 0, 1), np.uint8, 255), "VEC4", True)
            if "targets" in p: q["targets"] = [dict(POSITION=o.sparse(np.where(np.abs(d) < 2e-5, 0, d)), **(dict(NORMAL=o.sparse(np.clip(np.round(f.acc(t["NORMAL"]) * 127), -127, 127).astype(np.int8))) if creases else {})) for t, d in ((t, f.acc(t["POSITION"])) for t in p["targets"])]
            n["primitives"].append(q)
    o.g["extensionsUsed"] = o.g["extensionsRequired"] = ["KHR_mesh_quantization", "EXT_texture_webp"]
    o.save(out); print(Path(out).name, Path(out).stat().st_size >> 10, "KB")


if __name__ == "__main__":
    src, out = map(Path, sys.argv[1:3]); out.mkdir(exist_ok=True, parents=True)
    for name in sys.argv[3:]: film(src / f"{name}.glb", out / f"{name}.glb")
