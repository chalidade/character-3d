import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import * as THREE from 'three';
import { Character } from '../src/character.js';
import { Motion } from '../src/motion.js';
import { Fight, Hurtboxes, shapes } from '../src/fight.js';
import { Brain, LEVELS } from '../src/brain.js';
import { denser } from '../src/skin.js';
import { Sway } from '../src/sway.js';

const file = await readFile(new URL('../assets/character.glb', import.meta.url));
const json = JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12)).toString()), data = file.subarray(28 + file.readUInt32LE(12));
/** The numbers of an accessor; rotations may be stored as whole numbers. */
function read(i) {
  const a = json.accessors[i], v = json.bufferViews[a.bufferView], n = a.count * { SCALAR: 1, VEC3: 3, VEC4: 4 }[a.type], T = { 5126: Float32Array, 5122: Int16Array, 5120: Int8Array }[a.componentType];
  const at = data.byteOffset + (v.byteOffset ?? 0) + (a.byteOffset ?? 0), list = new T(data.buffer.slice(at, at + n * T.BYTES_PER_ELEMENT));
  return T === Float32Array ? list : Float32Array.from(list, (x) => Math.max(x / (T === Int16Array ? 32767 : 127), -1));
}
const clips = json.animations.map((a) => Object.assign(new THREE.AnimationClip(a.name, json.accessors[a.samplers[0].input].max[0], a.channels.map((c) => {
  const s = a.samplers[c.sampler], name = json.nodes[c.target.node].name;
  return c.target.path === 'rotation' ? new THREE.QuaternionKeyframeTrack(`${name}.quaternion`, read(s.input), read(s.output)) : new THREE.VectorKeyframeTrack(`${name}.position`, read(s.input), read(s.output));
})), { userData: a.extras }));

/** The real skeleton with its real movements. */
function make(options) {
  const bones = json.nodes.map((n) => Object.assign(new THREE.Bone(), { name: n.name }));
  json.nodes.forEach((n, i) => { if (n.translation) bones[i].position.fromArray(n.translation); n.children?.forEach((k) => bones[i].add(bones[k])); });
  const c = new Character({ scene: new THREE.Group().add(bones.find((b) => b.name === 'Hips')), animations: clips });
  if (options !== null) new Motion(c, options);
  return c;
}
const at = (c, n) => { c.object.updateMatrixWorld(true); return c.object.getObjectByName(n).getWorldPosition(new THREE.Vector3()); };
const run = (c, seconds, each) => { for (let i = 0; i < Math.round(seconds * 60); i++) { c.update(1 / 60); each?.(i); } };
const sane = (c) => c.object.traverse((o) => assert.ok(!o.isBone || Number.isFinite(o.quaternion.x + o.quaternion.w + o.position.y), o.name));
/** Mean speed of toes that are on the floor. */
function slide(c, seconds, drive) {
  let sum = 0, n = 0; const old = {};
  for (let i = 0; i < seconds * 60; i++) {
    drive(i / 60); c.update(1 / 60);
    for (const s of ['Left', 'Right']) { const t = at(c, `${s}ToeBase`), low = t.y < 0.062; if (low && old[s]?.low) { sum += Math.hypot(t.x - old[s].t.x, t.z - old[s].t.z) * 60; n++; } old[s] = { t, low }; }
  }
  return sum / n;
}

test('feet on the floor stay where they are, much more than in the bare clips', () => {
  const ways = { walk: (c) => () => c.move(0, 1), slow: (c) => () => c.move(0, 0.45), run: (c) => () => c.move(0, 1, true), bend: (c) => (t) => c.move(Math.sin(t), Math.cos(t)), spin: (c) => (t) => t || c.spin() };
  for (const [name, way] of Object.entries(ways)) { const a = make(), b = make(null), now = slide(a, 3, way(a)), then = slide(b, 3, way(b)); assert.ok(now < then * 0.45, `${name}: ${now} against ${then}`); }
});

test('slow walking takes shorter steps', () => {
  const step = (k) => { const c = make(); let far = 0; c.move(0, k); run(c, 2); run(c, 2, () => { far = Math.max(far, Math.abs(at(c, 'LeftFoot').z - at(c, 'RightFoot').z)); }); return far; };
  assert.ok(step(0.4) < step(1) * 0.8);
});

test('each foot finds its own height and follows the slope', () => {
  const c = make({ ground: (x) => (x > 0 ? 0.12 : 0) }); run(c, 1);
  assert.ok(Math.abs(at(c, 'LeftToeBase').y - at(c, 'RightToeBase').y - 0.12) < 0.02);
  const d = make({ ground: (x, z) => z * 0.3 }); run(d, 1);
  const e = make(); run(e, 1);
  const pitch = (q) => { const a = at(q, 'LeftFoot'), b = at(q, 'LeftToeBase'); return Math.atan2(b.y - a.y, b.z - a.z); };
  assert.ok(Math.abs(pitch(d) - pitch(e) - Math.atan(0.3)) < 0.05);
});

test('leans into the start, and the chest turns against the hips', () => {
  const c = make(); c.move(0, 1, true); let lean = 0;
  run(c, 0.4, () => { lean = Math.max(lean, at(c, 'Neck').z - at(c, 'Hips').z); });
  assert.ok(lean > 0.1);
  const twist = (q) => { let most = 0; q.move(0, 1); run(q, 2); run(q, 1.2, () => { const y = (a, b) => { const l = at(q, a).sub(at(q, b)); return Math.atan2(-l.z, l.x); }; most = Math.max(most, Math.abs(y('LeftArm', 'RightArm') - y('LeftUpLeg', 'RightUpLeg'))); }); return most; };
  assert.ok(twist(make()) > twist(make(null)) * 1.2);
});

test('jump: a longer time at the top, knees bend on landing, and he runs on', () => {
  const top = (c) => { let n = 0; c.jump(); run(c, 2, () => { if (at(c, 'Hips').y > 1.2) n++; }); return n; };
  assert.ok(top(make()) > top(make(null)) * 1.1);
  const c = make(); let y = 1.5, v = 0, low = 9; c.position.y = y; run(c, 0.1);
  run(c, 1.2, () => { v += 9.8 / 60; y = Math.max(0, y - v / 60); c.position.y = y; if (!y) low = Math.min(low, at(c, 'Hips').y); });
  assert.ok(low < 0.88, `hips at ${low}`);
  const d = make(); d.move(0, 1, true); run(d, 1); d.jump(); run(d, 1); assert.equal(d.activity, 'Run');
});

test('no jump of the body when one clip takes over from another', () => {
  for (const act of ['wave', 'punch', 'kick', 'hit', 'jump', 'dance', 'fall']) {
    const c = make(); c.move(0, 1); run(c, 0.7); c.move(0, 0); const hand = at(c, 'Head'); c[act](); c.update(1 / 60);
    assert.ok(at(c, 'Head').distanceTo(hand) < 0.08, act); run(c, 2); sane(c);
  }
});

test('a palm stays on its point, and lets go', () => {
  const c = make(), p = new THREE.Vector3(-0.25, 1.2, 0.42); c.motion.hand('Right', p, new THREE.Vector3(0, 0, -1)); run(c, 0.6);
  assert.ok(at(c, 'RightHandMiddle1').distanceTo(p) < 0.06); c.motion.hand('Right', null); run(c, 0.6); assert.ok(at(c, 'RightHand').y < 1);
  const d = make(); d.move(0, 1); for (let i = 0; i < 100; i++) { d.update(1 / 60); const over = Math.min(0, 1 - d.position.z); d.position.z += over; d.motion.blocked(0, over, 1 / 60, () => 0.35); d.move(0, 1); }
  assert.ok(Math.abs(at(d, 'LeftHandMiddle1').z - 1.35) < 0.1); assert.ok(at(d, 'LeftHandMiddle1').y > 1.15);
});

test('warping ends exactly at the goal, and the player can break it off', () => {
  const c = make(), p = new THREE.Vector3(0.3, 0, 0.5); c.punch(); c.motion.warp({ position: p, heading: 1, seconds: 0.2 }); run(c, 0.3);
  assert.ok(Math.hypot(c.position.x - 0.3, c.position.z - 0.5) < 1e-6); assert.ok(Math.abs(c.heading - 1) < 1e-6);
  const d = make(); d.motion.warp({ position: p, seconds: 1 }); d.move(0, 1); run(d, 0.1); assert.equal(d.motion.goal, null);
});

test('a kerb taken at once is not a fall, and sitting down arrives even when the layer stops', () => {
  const c = make(); c.move(0, 1); run(c, 0.5); c.position.y -= 0.12; run(c, 0.1); assert.equal(c.motion.recover, 0); assert.equal(c.motion.fall, 0);
  const d = make(), seat = { position: new THREE.Vector3(0.6, 0, 0.8), heading: 1 }; d.sit(seat); for (let i = 0; i < 400 && !d.motion.goal; i++) d.update(1 / 60); assert.ok(d.motion.goal); const to = d.motion.goal.position.clone();
  d.motion.paused = true; d.update(1 / 60); assert.ok(Math.hypot(d.position.x - to.x, d.position.z - to.z) < 0.02); assert.equal(d.heading, 1);
});

test('knees bend forwards and never snap, at any speed of the stick', () => {
  for (const [name, drive] of Object.entries({ slow: () => [0, 0.4], stick: (t) => [0, 0.55 + 0.4 * Math.sin(t * 3)], stop: (t) => [0, t % 1.6 < 0.9 ? 1 : 0], back: (t) => [0, t % 1.8 < 0.9 ? 1 : -1], run: (t) => [0, 1, t % 1.5 < 0.7] })) {
    const c = make(); let was = null, speed = null;
    for (let i = 0; i < 240; i++) {
      c.move(...drive(i / 30)); c.update(1 / 30); c.object.updateMatrixWorld(true);
      const [hip, knee, foot] = ['LeftUpLeg', 'LeftLeg', 'LeftFoot'].map((n) => c.object.worldToLocal(at(c, n)));
      const t = (hip.y - knee.y) / (hip.y - foot.y); assert.ok(knee.z > hip.z + (foot.z - hip.z) * t - 0.01, `${name}: knee bends back at ${(i / 30).toFixed(2)} s`);
      if (was) { const v = knee.clone().sub(was).multiplyScalar(30); if (speed) assert.ok(v.distanceTo(speed) < 4.5, `${name}: knee snaps at ${(i / 30).toFixed(2)} s, ${v.distanceTo(speed).toFixed(1)} m/s`); speed = v; }
      was = knee;
    }
  }
});

test('double jump: higher, only once, and he comes down', () => {
  const top = (twice) => { const c = make(); c.move(0, 1, true); run(c, 1); c.jump(); let y = 0, second; for (let i = 0; i < 150; i++) { c.update(1 / 60); if (i === 15 && twice) { second = c.jump(); assert.equal(c.jump(), false); } y = Math.max(y, at(c, 'Hips').y); } assert.equal(second, twice || undefined); assert.equal(c.state, 'free'); assert.equal(c.motion.hopping, null); sane(c); return y; };
  assert.ok(top(true) > top(false) + 0.35);
});

test('carrying: bends down, lifts, walks with it in both hands, and puts it down; a blow makes him drop it', () => {
  const c = make(), box = new THREE.Object3D(), size = [0.36, 0.26, 0.28]; box.position.set(0, 0, 0.45);
  assert.ok(c.motion.carry(box, size)); let low = 2; for (let i = 0; i < 72; i++) { c.update(1 / 60); low = Math.min(low, at(c, 'Head').y); } assert.ok(low < 1.25, `head at ${low}`);
  c.move(0, 1); run(c, 1.5); assert.equal(c.motion.carrying, box); assert.ok(box.position.y > 0.8 && box.position.z > c.position.z + 0.2);
  for (const s of ['Left', 'Right']) assert.ok(Math.abs(Math.abs(at(c, `${s}HandMiddle1`).x - box.position.x) - 0.18) < 0.06);
  c.move(0, 0); run(c, 0.6); assert.ok(c.motion.putDown()); run(c, 1.4); assert.equal(c.motion.load, null); assert.ok(Math.abs(box.position.y) < 1e-6);
  c.motion.carry(box, size); run(c, 1.3); c.hit(); run(c, 1); assert.equal(c.motion.carrying, null); assert.ok(Math.abs(box.position.y) < 1e-6);
});

test('lying down no elbow or foot stays in the air', () => { const c = make(); c.fall(); run(c, 2.5); for (const s of ['Left', 'Right']) { assert.ok(at(c, `${s}ForeArm`).y < 0.17); assert.ok(at(c, `${s}Foot`).y < 0.11); } });

test('jumping onto something: he lands on it, and his body makes no jump in the air', () => {
  for (const H of [0.35, 0.8]) {
    const c = make(), top = (z) => (z > 2.2 && z < 4 ? H : 0); c.move(0, 1, true); run(c, 0.4); let n = 0, was = null, on = false;
    for (let i = 0; i < 150; i++) {
      if (c.position.z > 1.2 && !n) { c.jump(); n = 1; } if (n && n++ === 14 && H > 0.5) c.jump();
      c.update(1 / 60); const feet = c.position.y + c.motion.height; if (top(c.position.z) > feet + 0.2) c.position.z = 2.2;
      if (!c.motion.settle(top(c.position.z) <= feet + 0.2 ? top(c.position.z) : 0)) c.position.y = Math.max(top(c.position.z), c.position.y - 0.1);
      on ||= c.position.y === H; const y = at(c, 'Hips').y; if (was !== null) assert.ok(Math.abs(y - was) < 0.17, `hips ${was.toFixed(2)} to ${y.toFixed(2)}`); was = y;
    }
    assert.ok(on, `stood at ${H}`); assert.equal(c.state, 'free'); sane(c);
  }
});

test('ducking and crouching: lower head, slower steps, feet stay on the floor, up again for a jump', () => {
  const head = {}; for (const name of [null, 'duck', 'crouch']) { const c = make(); c.motion.posture(name); run(c, 1); c.move(0, 1); run(c, 2, () => { for (const s of ['Left', 'Right']) assert.ok(at(c, `${s}ToeBase`).y > -0.01); }); head[name] = [at(c, 'Head').y, c.speed]; sane(c); }
  assert.ok(head.duck[0] < head.null[0] - 0.12 && head.crouch[0] < head.duck[0] - 0.15); assert.ok(head.crouch[1] < head.duck[1] && head.duck[1] < head.null[1]);
  const c = make(); c.motion.posture('crouch'); run(c, 1); c.jump(); run(c, 0.2); assert.equal(c.motion.stance, null);
});

test('walking crouched: knees stay in front of the feet, off the floor, and not out to the side', () => {
  for (const fast of [false, true]) {
    const c = make(); c.motion.posture('crouch'); run(c, 1); c.move(0, 1, fast); run(c, 0.6);
    run(c, 3, () => { for (const [s, side] of [['Left', 1], ['Right', -1]]) {
      const knee = c.object.worldToLocal(at(c, `${s}Leg`)), foot = c.object.worldToLocal(at(c, `${s}Foot`));
      assert.ok(knee.y > 0.25, `knee at ${knee.y.toFixed(2)}`); assert.ok(knee.x * side < 0.3, `knee ${knee.x.toFixed(2)} aside`); assert.ok(knee.z > foot.z, 'knee in front of the foot');
    } });
    assert.ok(c.speed > 0.5); sane(c);
  }
});

test('climbing: both palms on the edge, and he ends exactly where he should', () => {
  const c = make(), to = new THREE.Vector3(0, 1.1, 0.75); c.motion.ground = () => c.position.y; run(c, 0.2); assert.ok(c.motion.climb(to, new THREE.Vector3(0, 1.1, 0.4)));
  run(c, 0.2); for (const s of ['Left', 'Right']) assert.ok(Math.abs(at(c, `${s}HandMiddle1`).y - 1.1) < 0.12, `${at(c, `${s}HandMiddle1`).y}`);
  run(c, 1); assert.ok(c.position.distanceTo(to) < 1e-6); assert.equal(c.motion.climbing, null); sane(c);
});

test('combo: four different punches and four different kicks, left and right in turn; alone it stays the first one', () => {
  for (const kind of ['Punch', 'Kick']) {
    const c = make(), hit = c.info[kind].hit, seen = [], ends = [], what = (n) => (kind === 'Punch' ? `${n}HandMiddle1` : `${n}Foot`);
    for (let n = 0; n < 4; n++) { assert.ok(c[kind.toLowerCase()]()); let far = { z: 0 }; run(c, hit + 0.13, () => { for (const s of ['Left', 'Right']) { const p = c.object.worldToLocal(at(c, what(s))); if (p.z > far.z && c.blow?.time > hit - 0.08) far = { z: p.z, s, y: p.y }; } }); seen.push(c.current); ends.push(far); }
    assert.equal(new Set(seen).size, 4, seen.join()); assert.deepEqual(ends.map((e) => e.s), ['Right', 'Left', 'Right', 'Left'], kind); for (const e of ends) assert.ok(e.z > 0.3, `${kind} reaches ${e.z}`);
    assert.equal(c.activity, kind); run(c, 2.5); assert.equal(c.state, 'free'); c[kind.toLowerCase()](); assert.equal(c.current, kind); sane(c);
  }
  const plain = make(null); plain.punch(); run(plain, 0.2); plain.punch(); assert.equal(plain.current, 'Punch'); // without the layer nothing changed
});

test('no broken joints: in a combo knees bend like hinges, the wrist is straight on impact, nothing jumps within a frame', () => {
  for (const kind of ['Punch', 'Kick']) {
    const c = make(), bone = (n) => c.object.getObjectByName(n), was = {}; let wrist = 0;
    for (let n = 0; n < 4; n++) {
      c[kind.toLowerCase()]();
      run(c, c.info[kind].hit + 0.13, () => {
        for (const s of ['Left', 'Right']) {
          const shin = bone(`${s}Foot`).position.clone().normalize().applyQuaternion(bone(`${s}Leg`).quaternion); assert.ok(Math.abs(shin.x) < 0.27, `${c.current}: ${s} knee ${shin.x.toFixed(2)} sideways`);
          for (const j of ['Arm', 'ForeArm', 'Hand']) { const q = bone(s + j).quaternion; if (was[s + j]) assert.ok(q.angleTo(was[s + j]) < 0.56, `${c.current}: ${s}${j} turns ${q.angleTo(was[s + j]).toFixed(2)} in one frame`); was[s + j] = q.clone(); }
        }
        const b = c.blow; if (kind === 'Punch' && b && Math.abs(b.time - c.info.Punch.hit) < 0.02) wrist = Math.max(wrist, 2 * Math.acos(Math.min(1, Math.abs(bone(`${b.left ? 'Left' : 'Right'}Hand`).quaternion.w))));
      });
    }
    assert.ok(wrist < 0.3, `wrist bends ${wrist.toFixed(2)} on impact`);
  }
});

test('taking something: the palms come onto its sides, also when it is no box, and the wrists stay straight', () => {
  for (const shape of [new THREE.BoxGeometry(0.36, 0.26, 0.28).translate(0, 0.13, 0), new THREE.CylinderGeometry(0.13, 0.13, 0.3, 24).translate(0, 0.15, 0)]) {
    const c = make(), box = new THREE.Mesh(shape, new THREE.MeshBasicMaterial()); new THREE.Scene().add(box); box.position.set(0, 0, 0.46); shape.computeBoundingBox(); const size = shape.boundingBox.getSize(new THREE.Vector3());
    run(c, 0.2); assert.ok(c.motion.carry(box, size.toArray())); run(c, 1.8); box.updateMatrixWorld(true);
    for (const s of ['Left', 'Right']) {
      const palm = box.worldToLocal(at(c, `${s}HandMiddle1`)), far = Math.abs(palm.x) - size.x / 2; assert.ok(far > 0 && far < 0.07, `${s} palm ${far.toFixed(3)} from the side`); assert.ok(palm.y > -0.03 && palm.y < size.y);
      const w = c.object.getObjectByName(`${s}Hand`).quaternion.w; assert.ok(2 * Math.acos(Math.min(1, Math.abs(w))) < 0.9);
    }
    sane(c);
  }
});

test('supple skin: every joint is also there as a turn and a place, and that is the same movement', () => {
  const c = make(null), bones = []; c.object.traverse((o) => { if (o.isBone) bones.push(o); });
  const mesh = new THREE.SkinnedMesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial()); c.object.add(mesh); c.object.updateMatrixWorld(true); mesh.bind(new THREE.Skeleton(bones));
  new Motion(c); c.object.scale.setScalar(0.8); c.kick(); run(c, 0.4); c.object.updateMatrixWorld(true); const s = mesh.skeleton; s.update();
  const d = s.boneMatrices, from = d.length / 2, p = new THREE.Vector3(0.1, 0.9, 0.2);
  for (let i = 0; i < s.bones.length; i++) {
    const k = from + 4 + i * 20, q = new THREE.Quaternion(d[k], d[k + 1], d[k + 2], d[k + 3]), e = new THREE.Quaternion(d[k + 4], d[k + 5], d[k + 6], d[k + 7]).multiply(q.clone().conjugate());
    const one = p.clone().multiplyScalar(d[from]).applyQuaternion(q).add(new THREE.Vector3(e.x, e.y, e.z).multiplyScalar(2)), two = p.clone().applyMatrix4(new THREE.Matrix4().fromArray(d, i * 16)); assert.ok(one.distanceTo(two) < 1e-4, `bone ${i}`);
  }
  assert.ok(d[from + 1] > 7); c.motion.enabled = false; run(c, 0.1); s.update(); assert.equal(d[from + 1], 0);
});

test('ragdoll: a blow throws the chest back and the muscles bring it home', () => {
  const c = make(), b = make(null); let far = 0; c.hit(); b.hit();
  for (let i = 0; i < 60; i++) { c.update(1 / 60); b.update(1 / 60); far = Math.max(far, at(c, 'Spine2').distanceTo(at(b, 'Spine2'))); sane(c); }
  assert.ok(far > 0.03); assert.equal(c.motion.doll, null); assert.ok(at(c, 'Head').distanceTo(at(b, 'Head')) < 0.03);
  c.fall(); run(c, 2); assert.ok(at(c, 'Head').y < 0.3); assert.ok(c.getUp()); run(c, 2); assert.equal(c.state, 'free');
});

test('paused or switched off it leaves the clip alone', () => {
  const c = make(), b = make(null), same = () => assert.ok(at(c, 'LeftFoot').sub(c.position).distanceTo(at(b, 'LeftFoot').sub(b.position)) < 1e-3);
  c.move(0, 1); run(c, 1); c.move(0, 0); c.motion.paused = true; run(c, 2); run(b, 3); same();
  c.motion.paused = false; c.motion.enabled = false; run(c, 1); same();
  const bare = new Character({ scene: new THREE.Group(), animations: clips.map((k) => Object.assign(new THREE.AnimationClip(k.name, k.duration, []), { userData: k.userData })) }); assert.equal(new Motion(bare).ok, false); bare.move(0, 1); run(bare, 0.5); assert.ok(bare.speed > 1);
});

/** Two people with a body: a tube of skin round every limb, so that there is something to measure. */
function dressed() {
  const c = make(null), bones = []; c.object.traverse((o) => { if (o.isBone) bones.push(o); }); c.object.updateMatrixWorld(true);
  const pos = [], idx = [], wgt = [], tri = [], tube = (name, to, r, x = 1) => {
    const i = bones.findIndex((b) => b.name === name), from = bones[i].getWorldPosition(new THREE.Vector3()), end = typeof to === 'string' ? c.object.getObjectByName(to).getWorldPosition(new THREE.Vector3()) : from.clone().add(to), q = new THREE.Quaternion().setFromUnitVectors(THREE.Object3D.DEFAULT_UP, end.clone().sub(from).normalize());
    for (let k = 0; k <= 8; k++) for (let a = 0; a < 12; a++) { const p = new THREE.Vector3(Math.cos(a / 6 * Math.PI) * r * x, 0, Math.sin(a / 6 * Math.PI) * r).applyQuaternion(q).add(from.clone().lerp(end, k / 8)); if (k < 8) { const u = pos.length / 3, v = u - a + (a + 1) % 12; tri.push(u, v, u + 12, v, v + 12, u + 12); } pos.push(...p); idx.push(i, 0, 0, 0); wgt.push(1, 0, 0, 0); }
  };
  for (const s of ['Left', 'Right']) { tube(`${s}Arm`, `${s}ForeArm`, 0.05); tube(`${s}ForeArm`, `${s}Hand`, 0.04); tube(`${s}UpLeg`, `${s}Leg`, 0.08); tube(`${s}Leg`, `${s}Foot`, 0.055); }
  tube('Head', new THREE.Vector3(0, 0.2, 0.02), 0.09); tube('Spine2', 'Neck', 0.11, 1.5); tube('Spine1', 'Spine2', 0.11, 1.4); tube('Hips', 'Spine', 0.12, 1.4);
  const g = new THREE.BufferGeometry(); g.setIndex(tri); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(idx, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(wgt, 4));
  const mesh = new THREE.SkinnedMesh(g, new THREE.MeshStandardMaterial()); mesh.material.name = 'Clothes'; c.object.add(mesh); mesh.updateMatrixWorld(true); mesh.bind(new THREE.Skeleton(bones)); new Motion(c); return c;
}
const ring = (far) => { const a = dressed(), b = dressed(); b.position.z = far; b.heading = Math.PI; const fight = new Fight([a, b]), hits = []; fight.addEventListener('hit', (e) => hits.push(Object.assign(e, { gap: Math.hypot(e.point.x - e.who.position.x, e.point.z - e.who.position.z) }))); for (let i = 0; i < 20; i++) fight.update(1 / 60); return { a, b, fight, hits }; };

test('hurtboxes are as thick as the body, each on its own joint', () => {
  const h = new Hurtboxes(dressed()).follow().list, of = (n) => h.find((o) => o.name === n); assert.equal(h.length, 12);
  for (const [n, r] of [['LeftArm', 0.05], ['RightForeArm', 0.04], ['LeftUpLeg', 0.08], ['Head', 0.09]]) assert.ok(Math.abs(of(n).thick - r) < 0.012, `${n} ${of(n).thick}`);
});

test('every blow of a combo lands once, on the body it is aimed at, and both stand still for a moment', () => {
  for (const kind of ['punch', 'kick']) for (const fps of [60, 30]) {
    const { a, b, fight, hits } = ring(1.3); let still = 0, last = null;
    for (let i = 0; i < 3.6 * fps; i++) { if (hits.length < 4 && i % Math.round(fps / 8) === 0 && (a.combo?.[kind === 'punch' ? 'Punch' : 'Kick'] ?? 0) < 4) a[kind](); fight.update(1 / fps); sane(a); sane(b); const t = b.object.getObjectByName('LeftForeArm').quaternion.toArray().join(); if (t === last) still++; last = t; }
    assert.equal(hits.length, 4, `${kind} at ${fps}: ${hits.map((h) => h.blow)}`); assert.ok(still >= 2, 'freeze frames');
    for (const h of hits) assert.ok(h.by === a && h.who === b && h.gap < 0.6, `${h.blow} ${h.gap}`);
    assert.ok(b.position.z > 1.35, 'thrown back'); assert.ok(a.position.z > 0.1, 'and followed');
  }
});

test('a blow at nobody, or at somebody out of reach, hits nothing', () => {
  const { a, fight, hits } = ring(3.4); a.punch(); for (let i = 0; i < 60; i++) fight.update(1 / 60); a.kick(); for (let i = 0; i < 60; i++) fight.update(1 / 60); assert.equal(hits.length, 0);
});

const play = (fight, n, each) => { for (let i = 0; i < n; i++) { each?.(i); fight.update(1 / 60); } };

test('a guard holds at its own height, just in time it is a parry, and a throw goes through it', () => {
  for (const [low, what, held] of [[false, 'punch', true], [true, 'low', true], [false, 'low', false]]) {
    const { a, b, fight, hits } = ring(1.2); fight.block(b, true, low); play(fight, 15); fight.press(a, what); play(fight, 50, () => fight.block(b, true, low));
    assert.equal(hits.length, 1); assert.equal(hits[0].guarded && !hits[0].parried, held, `${what} ${low}`);
  }
  const { a, b, fight, hits } = ring(1.2); fight.press(a, 'punch'); play(fight, 10); fight.block(b, true); play(fight, 30); assert.ok(hits[0].parried); assert.equal(fight.of(b).health, 1); assert.equal(fight.able(a), false); assert.equal(fight.phase(a).name, 'recovery');
  const r = ring(1); r.fight.block(r.b, true); play(r.fight, 20); assert.ok(r.fight.press(r.a, 'throw')); const z = r.b.position.z; let top = 0, upside = 0; play(r.fight, 80, () => { sane(r.a); sane(r.b); top = Math.max(top, at(r.b, 'Hips').y); upside = Math.max(upside, at(r.b, 'Hips').y - at(r.b, 'Head').y); assert.ok(at(r.b, 'Head').y > 0); }); assert.equal(r.hits[0].blow, 'throw'); assert.equal(r.b.state, 'down'); assert.ok(top > 1.1, 'over the shoulder'); assert.ok(upside > 0.3, 'head over heels'); play(r.fight, 60); assert.ok(at(r.b, 'Head').y < 0.3); assert.ok(r.b.position.z < z - 0.5, 'on the other side'); assert.ok(r.b.getUp()); assert.equal(r.fight.able(r.a), true);
});

test('a step aside makes a straight blow miss, and a miss costs time', () => {
  const { a, b, fight, hits } = ring(1.2); let missed = 0; fight.addEventListener('miss', () => missed++); fight.press(a, 'punch', 'jab'); play(fight, 5); assert.ok(fight.dodge(b, 0, 1)); play(fight, 24); assert.equal(hits.length, 0); assert.equal(missed, 1); assert.ok(a.lag > 0.1); assert.ok(Math.abs(b.position.x) > 0.4); assert.ok(fight.of(b).stamina < 1);
});

test('a wish that comes a little early is kept, a feint is broken off', () => {
  const { a, fight, hits } = ring(1.2); fight.dodge(a, -1, 0); play(fight, 2); assert.equal(fight.press(a, 'punch'), false); play(fight, 10); assert.ok(a.blow); play(fight, 1); assert.ok(a.cancel()); play(fight, 30); assert.equal(hits.length, 0);
});

test('the opponent keeps his distance, mixes his blows, can be hit, and is late', () => {
  for (const level in LEVELS) {
    let seed = 7; const random = () => (seed = seed * 16807 % 2147483647) / 2147483647, { a, b, fight, hits } = ring(2.6), brains = [new Brain(fight, a, { style: 'seimbang', random }), new Brain(fight, b, { level, random })], plans = [], aside = []; let plan = null;
    play(fight, 60 * 40, () => {
      for (const m of brains) m.update(1 / 60); for (const w of [a, b]) { w.motion.ready = true; const o = fight.of(w); if (w.state === 'down' && w.getUp()) o.health = 1; sane(w); }
      if (brains[1].plan && brains[1].plan !== plan) plans.push(brains[1].plan.list.join()); plan = brains[1].plan; if (fight.of(b).dash) aside.push(1);
      assert.ok(Math.hypot(a.position.x - b.position.x, a.position.z - b.position.z) < 8);
    });
    assert.ok(hits.filter((h) => h.by === a).length > 3 && hits.filter((h) => h.by === b).length > 5, level); assert.ok(new Set(plans).size > 4, `${plans}`); assert.ok(aside.length > 60);
    for (let i = 2; i < plans.length; i++) assert.ok(!(plans[i] === plans[i - 1] && plans[i] === plans[i - 2]) || /hook,upper|round|hook,low/.test(plans[i]), plans[i]);
  }
});

test('in a kick the weight stays above the foot he stands on', () => {
  const c = make(); c.kick(); run(c, 0.33); const f = at(c, 'LeftFoot'), m = c.motion.com; assert.ok(Math.hypot(m.x - f.x, m.z - f.z) < 0.16, `${m.x - f.x} ${m.z - f.z}`); assert.ok(f.y < 0.14);
});

test('guard: both fists in front of the chin, and they go down again', () => {
  const c = make(); c.motion.ready = true; run(c, 1); const head = at(c, 'Head').y; for (const s of ['Left', 'Right']) { const h = at(c, `${s}Hand`); assert.ok(Math.abs(h.y - head) < 0.2 && h.z > 0.15, `${s} ${h.y - head} ${h.z}`); } c.motion.ready = false; run(c, 1.5); assert.ok(at(c, 'LeftHand').y < 1);
});

test('more points at the joints, and the shape stays the same', () => {
  const g = new THREE.PlaneGeometry(0.2, 1, 2, 10), n = g.attributes.position.count, at_ = new Uint16Array(n * 4), w = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { const k = THREE.MathUtils.smoothstep(g.attributes.position.getY(i), -0.15, 0.15); at_[i * 4 + 1] = 1; w[i * 4] = 1 - k; w[i * 4 + 1] = k; }
  g.setAttribute('skinIndex', new THREE.BufferAttribute(at_, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(w, 4)); const o = new THREE.SkinnedMesh(g, new THREE.MeshBasicMaterial()), before = g.index.count / 3, more = denser(o);
  const h = o.geometry, area = (x) => { let s = 0; const t = new THREE.Triangle(); for (let i = 0; i < x.index.count; i += 3) { t.setFromAttributeAndIndices(x.attributes.position, x.index.getX(i), x.index.getX(i + 1), x.index.getX(i + 2)); s += t.getArea(); } return s; };
  assert.ok(more > 4 && h.index.count / 3 === before + more); assert.ok(Math.abs(area(h) - area(g)) < 1e-6);
  for (let i = 0; i < h.attributes.position.count; i++) assert.ok(Math.abs([0, 1, 2, 3].reduce((s, k) => s + h.attributes.skinWeight.getComponent(i, k), 0) - 1) < 1e-5);
});

test('cloth comes after the body and comes to rest', () => {
  const c = dressed(), s = new Sway(c.object, c.motion.skin); assert.ok(s.joints.length > 2); let far = 0; const go = (t) => run(c, t, () => { c.object.updateMatrixWorld(true); s.update(1 / 60); far = Math.max(far, ...s.joints.map((j) => j.out.length())); });
  c.move(0, 1, true); go(1); assert.ok(far > 0.02 && far < 0.086, far); c.move(0, 0); go(2); assert.ok(Math.max(...s.joints.map((j) => j.out.length())) < 0.02);
});

test('distance between two line pieces', () => {
  const v = (...a) => new THREE.Vector3(...a), p = v(), q = v(); assert.ok(Math.abs(shapes.between(v(0, 0, 0), v(1, 0, 0), v(0.5, 1, -1), v(0.5, 1, 1), p, q) - 1) < 1e-9); assert.ok(Math.abs(shapes.between(v(0, 0, 0), v(1, 0, 0), v(2, 0, 0), v(3, 0, 0), p, q) - 1) < 1e-9);
});
