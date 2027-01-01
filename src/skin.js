import * as THREE from 'three';

const FLAG = 7.25, m = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
const STEP = 5; // pictures points per joint in the second half: turn, place, joint and swell, smear or squash, sway and how round

const BLEND = /* glsl */`
#ifdef USE_SKINNING
  mat4 boneMatX, boneMatY, boneMatZ, boneMatW;
  vec4 jointTurn[4], jointPlace[4]; float round_ = 1.0;
  {
    int wide = textureSize(boneTexture, 0).x, half_ = wide * wide / 2; // the second half of the picture holds the joints as turns
    ivec2 mark = ivec2(half_ % wide, half_ / wide);
    vec4 extra = texelFetch(boneTexture, mark, 0);
    if (extra.y == ${FLAG}) {
      vec4 real = vec4(0.0), dual = vec4(0.0), first = vec4(0.0); round_ = 0.0;
      for (int i = 0; i < 4; i++) {
        float w = skinWeight[i]; if (w <= 0.0) continue;
        int j = half_ + 1 + int(skinIndex[i]) * ${STEP};
        vec4 a = texelFetch(boneTexture, ivec2(j % wide, j / wide), 0), b = texelFetch(boneTexture, ivec2((j + 1) % wide, (j + 1) / wide), 0);
        jointTurn[i] = a; jointPlace[i] = b; round_ += w * texelFetch(boneTexture, ivec2((j + 4) % wide, (j + 4) / wide), 0).w;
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
 * On top of the joints, in world space: a fist that swells or a cheek that is squashed by a blow, a limb that is so fast
 * that it leaves a smear behind, and cloth and hair that come after the body (attribute `loose`).
 */
const LIVELY = (normal) => /* glsl */`
#include <skinning_vertex>
#ifdef USE_SKINNING
  {
    int wide = textureSize(boneTexture, 0).x, half_ = wide * wide / 2;
    vec4 extra = texelFetch(boneTexture, ivec2(half_ % wide, half_ / wide), 0);
    if (extra.y == ${FLAG} && round_ < 0.99) { // shoulders, back and hips: the average of the places, or they puff up
      vec3 flat_ = vec3(0.0);
      for (int i = 0; i < 4; i++) {
        float w = skinWeight[i]; if (w <= 0.0) continue;
        vec4 a = jointTurn[i], b = jointPlace[i]; vec3 p = skinVertex.xyz * extra.x;
        flat_ += w * (p + 2.0 * cross(a.xyz, cross(a.xyz, p) + a.w * p) + 2.0 * (a.w * b.xyz - b.w * a.xyz + cross(a.xyz, b.xyz)));
      }
      skinned.xyz = mix(flat_, skinned.xyz, round_); transformed = (bindMatrixInverse * skinned).xyz;
    }
    bool struck = extra.z > 0.0, swings = extra.w > 0.0 && loose > 0.0;
    if (extra.y == ${FLAG} && (struck || swings)) {
      vec3 more = vec3(0.0), smear = vec3(0.0), sway = vec3(0.0);
      for (int i = 0; i < 4; i++) {
        float w = skinWeight[i]; if (w <= 0.0) continue;
        int j = half_ + 1 + int(skinIndex[i]) * ${STEP};
        if (struck) {
          vec4 a = texelFetch(boneTexture, ivec2((j + 2) % wide, (j + 2) / wide), 0), b = texelFetch(boneTexture, ivec2((j + 3) % wide, (j + 3) / wide), 0);
          vec3 from = skinned.xyz - a.xyz;
          more += from * a.w * w;
          if (b.w > 0.0) { float deep = dot(from, b.xyz); more += (from * 0.5 - b.xyz * deep * 1.5) * b.w * w; } else smear += b.xyz * w;
        }
        if (swings) sway += texelFetch(boneTexture, ivec2((j + 4) % wide, (j + 4) / wide), 0).xyz * w;
      }
${normal ? `      vec3 out_ = normalize((vec4(objectNormal, 0.0) * bindMatrixInverse).xyz);
      float l = length(smear);
      if (l > 1e-4) { // what faces backwards stays behind a little
        float behind = max(0.0, dot(out_, smear / l));
        more += smear * behind * behind;
      }
      sway *= loose; float in_ = dot(sway, out_); if (in_ < 0.0) sway -= out_ * in_ * 0.85; // pressed against the body, not into it
` : '      sway *= loose;\n'}
      skinned.xyz += more + sway;
      transformed = (bindMatrixInverse * skinned).xyz;
    }
  }
#endif`;

/** What one joint does on top of its turn: `swell` (0.2: a fifth bigger), `smear` (a way back, in metres) or `squash` along a direction. */
class Extra {
  constructor() { this.swell = 0; this.smear = new THREE.Vector3(); this.squash = 0; this.way = new THREE.Vector3(); this.sway = null; this.from = null; }
}

/**
 * Supple joints. Ordinary skinning averages matrices, so an elbow, a knee or a twisted wrist gets thin when it bends far.
 * Here the turns themselves are blended (dual quaternions): the limb keeps its thickness. That is only right for a limb:
 * a shoulder, a waist or a seat puffs up from it, so those keep the average of the places (`ROUND`). Materials without the patch still work as before.
 *
 *     const skin = supple(hero.object); skin.on = false; // to compare
 */
export function supple(root) {
  const state = {
    on: true, extras: new Map(),
    /** The extras of a joint by its bone. `from`: the bone it swells around, itself if left out. */
    extra(bone, from = bone) { let e = this.extras.get(bone); if (!e) { this.extras.set(bone, e = new Extra()); e.from = from; } return e; },
  }, seen = new Set();
  root.traverse((o) => {
    if (!o.isSkinnedMesh) return;
    for (const material of [o.material].flat()) soften(material);
    o.customDepthMaterial ??= shade; // the shadow bends the same way
    if (!seen.has(o.skeleton)) { seen.add(o.skeleton); turns(o.skeleton, state); }
  });
  return state;
}

/** How much of its thickness a joint keeps: everything for the forearm and hand, which twist, less for the leg, nothing for the trunk. */
const ROUND = (name) => (/ForeArm|Hand/.test(name) ? 1 : /Leg|Foot|Toe/.test(name) && !/UpLeg/.test(name) ? 0.5 : 0);

const shade = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
function soften(material, normal = true) {
  if (material.userData.supple) return;
  material.userData.supple = true;
  const before = material.onBeforeCompile, key = material.customProgramCacheKey();
  material.onBeforeCompile = function (shader, renderer) { before.call(this, shader, renderer); shader.vertexShader = shader.vertexShader.replace('void main() {', 'attribute float loose;\nvoid main() {').replace('#include <skinbase_vertex>', BLEND).replace('#include <skinning_vertex>', LIVELY(normal)); };
  material.customProgramCacheKey = () => `${key}-supple`;
  material.needsUpdate = true;
}

soften(shade, false);

/** The bone picture gets a second half: for each joint its turn and its place, and once the scale. */
function turns(skeleton, state) {
  const n = skeleton.bones.length, wide = Math.max(4, Math.ceil(Math.sqrt((n * STEP + 1) * 2) / 4) * 4), data = new Float32Array(wide * wide * 4), from = wide * wide * 2, round = skeleton.bones.map((b) => ROUND(b.name));
  skeleton.boneTexture?.dispose();
  skeleton.boneMatrices = data;
  skeleton.boneTexture = new THREE.DataTexture(data, wide, wide, THREE.RGBAFormat, THREE.FloatType); skeleton.boneTexture.needsUpdate = true;
  const update = skeleton.update;
  skeleton.update = function () {
    update.call(this);
    data[from + 1] = state.on ? FLAG : 0; if (!state.on) return;
    const scale = Math.hypot(data[0], data[1], data[2]); data[from] = scale; let struck = 0, swings = 0; one.setScalar(1 / scale);
    for (let i = 0; i < n; i++) {
      m.fromArray(data, i * 16); v.setFromMatrixPosition(m); q.setFromRotationMatrix(m.scale(one));
      const at = from + 4 + i * STEP * 4, { x, y, z, w } = q;
      data[at] = x; data[at + 1] = y; data[at + 2] = z; data[at + 3] = w;
      data[at + 4] = (v.x * w + v.y * z - v.z * y) / 2; data[at + 5] = (v.y * w + v.z * x - v.x * z) / 2; data[at + 6] = (v.z * w + v.x * y - v.y * x) / 2; data[at + 7] = -(v.x * x + v.y * y + v.z * z) / 2;
      data[at + 19] = round[i];
      const e = state.extras.get(skeleton.bones[i]); if (!e) continue;
      const j = e.from.matrixWorld.elements; data[at + 8] = j[12]; data[at + 9] = j[13]; data[at + 10] = j[14]; data[at + 11] = e.swell;
      (e.squash ? e.way : e.smear).toArray(data, at + 12); data[at + 15] = e.squash;
      if (e.swell || e.squash || e.smear.lengthSq() > 1e-7) struck = 1;
      if (e.sway) { e.sway.toArray(data, at + 16); if (e.sway.lengthSq() > 1e-8) swings = 1; }
    }
    data[from + 2] = struck; data[from + 3] = swings;
  };
}

/**
 * More rings of points where a body bends. A sleeve with few rows of points folds at the elbow like cardboard; here every
 * edge that spans a joint and is longer than `longest` gets a point in the middle, so the bend is spread over more rows.
 * At rest the shape stays exactly the same. Returns how many triangles were added.
 */
export function denser(root, { longest = 0.02, most = 30000 } = {}) {
  let added = 0; const done = new Map();
  root.traverse((o) => {
    if (!o.isSkinnedMesh || !o.geometry.index || /^(Hair|HairCap|Eyes|Teeth|Tongue|Lashes|Locks|Beard)$/.test(o.material.name) || o.geometry.index.count / 3 > most) return;
    let g = done.get(o.geometry); if (!g) { g = split(o.geometry, longest); done.set(o.geometry, g); added += (g.index.count - o.geometry.index.count) / 3; }
    o.geometry = g;
  });
  return added;
}
function split(from, longest) {
  const index = from.index, at = from.attributes, n = at.position.count, mids = new Map(), pairs = [], a = new THREE.Vector3(), b = new THREE.Vector3();
  const share = (i, joint) => { let w = 0; for (let k = 0; k < 4; k++) if (at.skinIndex.getComponent(i, k) === joint) w += at.skinWeight.getComponent(i, k); return w; };
  const bends = (i, j) => { let d = 0; for (const [u, v] of [[i, j], [j, i]]) for (let k = 0; k < 4; k++) { const w = at.skinWeight.getComponent(u, k); if (w > 0) d += Math.max(0, w - share(v, at.skinIndex.getComponent(u, k))); } return d / 2 > 0.12 && a.fromBufferAttribute(at.position, i).distanceTo(b.fromBufferAttribute(at.position, j)) > longest; };
  const mid = (i, j) => { const key = i < j ? i * n + j : j * n + i; let m = mids.get(key); if (m === undefined) { m = bends(i, j) ? n + pairs.push([i, j]) - 1 : -1; mids.set(key, m); } return m; };
  const list = [];
  for (let t = 0; t < index.count; t += 3) {
    let p = [index.getX(t), index.getX(t + 1), index.getX(t + 2)], m = [mid(p[0], p[1]), mid(p[1], p[2]), mid(p[2], p[0])]; const many = m.filter((x) => x >= 0).length;
    if (!many) { list.push(...p); continue; }
    if (many === 3) { list.push(p[0], m[0], m[2], m[0], p[1], m[1], m[2], m[1], p[2], m[0], m[1], m[2]); continue; }
    while (many === 1 ? m[0] < 0 : m[2] >= 0) { p = [p[1], p[2], p[0]]; m = [m[1], m[2], m[0]]; }
    if (many === 1) list.push(p[0], m[0], p[2], m[0], p[1], p[2]); else list.push(m[0], p[1], m[1], p[0], m[0], m[1], p[0], m[1], p[2]);
  }
  const g = new THREE.BufferGeometry(); g.setIndex(new THREE.BufferAttribute(new Uint32Array(list), 1)); g.morphTargetsRelative = from.morphTargetsRelative; g.userData = from.userData;
  const longer = (x, name) => {
    const s = x.itemSize, whole = name === 'skinIndex', out = new (whole ? Uint16Array : Float32Array)((n + pairs.length) * s);
    for (let i = 0; i < n; i++) for (let k = 0; k < s; k++) out[i * s + k] = x.getComponent(i, k);
    if (!whole && name !== 'skinWeight') pairs.forEach(([i, j], m) => { let l = 0; for (let k = 0; k < s; k++) { const v = (x.getComponent(i, k) + x.getComponent(j, k)) / 2; out[(n + m) * s + k] = v; if (k < 3) l += v * v; } if (name === 'normal' && l > 1e-9) for (let k = 0; k < 3; k++) out[(n + m) * s + k] /= Math.sqrt(l); });
    return new THREE.BufferAttribute(out, s);
  };
  for (const name in at) g.setAttribute(name, longer(at[name], name));
  for (const name in from.morphAttributes) g.morphAttributes[name] = from.morphAttributes[name].map((x) => Object.assign(longer(x, 'morph'), { name: x.name }));
  pairs.forEach(([i, j], m) => { // the four joints that count most at the two ends
    const w = new Map(); for (const u of [i, j]) for (let k = 0; k < 4; k++) { const v = at.skinWeight.getComponent(u, k) / 2, q = at.skinIndex.getComponent(u, k); if (v > 0) w.set(q, (w.get(q) ?? 0) + v); }
    const best = [...w].sort((x, y) => y[1] - x[1]).slice(0, 4), all = best.reduce((s, x) => s + x[1], 0);
    for (let k = 0; k < 4; k++) { g.attributes.skinIndex.setComponent(n + m, k, best[k]?.[0] ?? 0); g.attributes.skinWeight.setComponent(n + m, k, (best[k]?.[1] ?? 0) / all); }
  });
  return g;
}
