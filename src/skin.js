import * as THREE from 'three';

const FLAG = 7.25, m = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);

const BLEND = /* glsl */`
#ifdef USE_SKINNING
  mat4 boneMatX, boneMatY, boneMatZ, boneMatW;
  {
    int wide = textureSize(boneTexture, 0).x, half_ = wide * wide / 2; // the second half of the picture holds the joints as turns
    ivec2 mark = ivec2((half_ + 2) % wide, (half_ + 2) / wide);
    vec4 extra = texelFetch(boneTexture, mark, 0);
    if (extra.y == ${FLAG}) {
      vec4 real = vec4(0.0), dual = vec4(0.0), first = vec4(0.0);
      for (int i = 0; i < 4; i++) {
        float w = skinWeight[i]; if (w <= 0.0) continue;
        int j = half_ + int(skinIndex[i]) * 4;
        vec4 a = texelFetch(boneTexture, ivec2(j % wide, j / wide), 0), b = texelFetch(boneTexture, ivec2((j + 1) % wide, (j + 1) / wide), 0);
        if (first == vec4(0.0)) first = a; else if (dot(first, a) < 0.0) w = -w;
        real += a * w; dual += b * w;
      }
      float l = 1.0 / length(real); real *= l; dual *= l;
      vec3 t = 2.0 * (real.w * dual.xyz - dual.w * real.xyz + cross(real.xyz, dual.xyz));
      vec3 d = real.xyz + real.xyz; float s = extra.x;
      float xx = real.x * d.x, yy = real.y * d.y, zz = real.z * d.z, xy = real.x * d.y, xz = real.x * d.z, yz = real.y * d.z, wx = real.w * d.x, wy = real.w * d.y, wz = real.w * d.z;
      boneMatX = mat4(vec4(1.0 - yy - zz, xy + wz, xz - wy, 0.0) * s, vec4(xy - wz, 1.0 - xx - zz, yz + wx, 0.0) * s, vec4(xz + wy, yz - wx, 1.0 - xx - yy, 0.0) * s, vec4(t, 1.0));
      boneMatY = boneMatX; boneMatZ = boneMatX; boneMatW = boneMatX;
    } else {
      boneMatX = getBoneMatrix(skinIndex.x); boneMatY = getBoneMatrix(skinIndex.y); boneMatZ = getBoneMatrix(skinIndex.z); boneMatW = getBoneMatrix(skinIndex.w);
    }
  }
#endif`;

/**
 * Supple joints. Ordinary skinning averages matrices, so an elbow, a knee or a twisted wrist gets thin when it bends far.
 * Here the turns themselves are blended (dual quaternions): the limb keeps its thickness. It reads fewer numbers per
 * point than the ordinary way, so it costs nothing extra. Materials without the patch still work as before.
 *
 *     const skin = supple(hero.object); skin.on = false; // to compare
 */
export function supple(root) {
  const state = { on: true }, seen = new Set();
  root.traverse((o) => {
    if (!o.isSkinnedMesh) return;
    for (const material of [o.material].flat()) soften(material);
    o.customDepthMaterial ??= shade; // the shadow bends the same way
    if (!seen.has(o.skeleton)) { seen.add(o.skeleton); turns(o.skeleton, state); }
  });
  return state;
}

const shade = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
function soften(material) {
  if (material.userData.supple) return;
  material.userData.supple = true;
  const before = material.onBeforeCompile, key = material.customProgramCacheKey();
  material.onBeforeCompile = function (shader, renderer) { before.call(this, shader, renderer); shader.vertexShader = shader.vertexShader.replace('#include <skinbase_vertex>', BLEND); };
  material.customProgramCacheKey = () => `${key}-supple`;
  material.needsUpdate = true;
}

soften(shade);

/** The bone picture gets a second half: for each joint its turn and its place, and once the scale. */
function turns(skeleton, state) {
  const n = skeleton.bones.length, wide = Math.max(4, Math.ceil(Math.sqrt(n * 8) / 4) * 4), data = new Float32Array(wide * wide * 4), from = wide * wide * 2;
  skeleton.boneTexture?.dispose();
  skeleton.boneMatrices = data;
  skeleton.boneTexture = new THREE.DataTexture(data, wide, wide, THREE.RGBAFormat, THREE.FloatType); skeleton.boneTexture.needsUpdate = true;
  const update = skeleton.update;
  skeleton.update = function () {
    update.call(this);
    data[from + 9] = state.on ? FLAG : 0; if (!state.on) return;
    const scale = Math.hypot(data[0], data[1], data[2]); data[from + 8] = scale; one.setScalar(1 / scale);
    for (let i = 0; i < n; i++) {
      m.fromArray(data, i * 16); v.setFromMatrixPosition(m); q.setFromRotationMatrix(m.scale(one));
      const at = from + i * 16, { x, y, z, w } = q;
      data[at] = x; data[at + 1] = y; data[at + 2] = z; data[at + 3] = w;
      data[at + 4] = (v.x * w + v.y * z - v.z * y) / 2; data[at + 5] = (v.y * w + v.z * x - v.x * z) / 2; data[at + 6] = (v.z * w + v.x * y - v.y * x) / 2; data[at + 7] = -(v.x * x + v.y * y + v.z * z) / 2;
    }
  };
}
