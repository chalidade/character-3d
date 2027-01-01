import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import * as THREE from 'three';
import { Character } from '../src/character.js';
import { Motion } from '../src/motion.js';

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
    const k = from + i * 16, q = new THREE.Quaternion(d[k], d[k + 1], d[k + 2], d[k + 3]), e = new THREE.Quaternion(d[k + 4], d[k + 5], d[k + 6], d[k + 7]).multiply(q.clone().conjugate());
    const one = p.clone().multiplyScalar(d[from + 8]).applyQuaternion(q).add(new THREE.Vector3(e.x, e.y, e.z).multiplyScalar(2)), two = p.clone().applyMatrix4(new THREE.Matrix4().fromArray(d, i * 16)); assert.ok(one.distanceTo(two) < 1e-4, `bone ${i}`);
  }
  assert.ok(d[from + 9] > 7); c.motion.enabled = false; run(c, 0.1); s.update(); assert.equal(d[from + 9], 0);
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
