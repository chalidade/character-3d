import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import * as THREE from 'three';
import { Character, EXPRESSIONS } from '../src/character.js';
import { Building } from '../src/building.js';
import { Furniture } from '../src/furniture.js';
import { Vehicle } from '../src/vehicle.js';
import { refineMaterials } from '../src/materials.js';

const file = await readFile(new URL('../assets/character.glb', import.meta.url));
const json = JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12)).toString());

/** The real clip list and metadata, without textures or a browser. */
function make() {
  const animations = json.animations.map((a) => {
    const clip = new THREE.AnimationClip(a.name, json.accessors[a.samplers[0].input].max[0], []);
    clip.userData = a.extras;
    return clip;
  });
  const head = new THREE.Mesh();
  const names = json.meshes.find((m) => m.name === 'Body').extras.targetNames;
  head.morphTargetDictionary = Object.fromEntries(names.map((n, i) => [n, i]));
  head.morphTargetInfluences = names.map(() => 0);
  return new Character({ scene: new THREE.Group().add(head), animations });
}
/** Give him his skeleton, standing; the clips above carry no movement. */
function skeleton(c) {
  const bones = json.nodes.map((n) => Object.assign(new THREE.Bone(), { name: n.name }));
  json.nodes.forEach((n, i) => { if (n.translation) bones[i].position.fromArray(n.translation); n.children?.forEach((k) => bones[i].add(bones[k])); });
  c.object.add(bones.find((b) => b.name === 'Hips'));
}
const run = (c, seconds) => { for (let i = 0; i < seconds * 60; i++) c.update(1 / 60); };

test('punches while walking and in the middle of a kick', () => {
  const c = make();
  c.move(1, 0);
  run(c, 1);
  assert.ok(c.punch());
  run(c, 0.2);
  assert.equal(c.activity, 'Punch');
  assert.ok(c.speed > 1, 'keeps walking');
  assert.ok(c.actions.PunchUpper.getEffectiveWeight() > 5, 'the arms take over');
  run(c, 3);
  assert.notEqual(c.activity, 'Punch');
  assert.ok(c.kick());
  run(c, 0.1);
  assert.ok(c.punch());
  assert.equal(c.current, 'Kick');
  assert.ok(c.speed > 0.3, 'kicks on the move');
});

test('model has every clip the controller needs', () => {
  assert.deepEqual(json.animations.map((a) => a.name).sort(),
    ['Dance', 'Drive', 'Fall', 'GetUp', 'HandsUp', 'HitReact', 'Idle', 'Jump', 'Kick', 'Lying', 'Pedal', 'Punch', 'RidePillion', 'RideScooter', 'RideTrail',
      'Run', 'SitDown', 'SitIdle', 'StandUp', 'Walk', 'Wave']);
});

test('walks and runs in the asked direction, then stops', () => {
  const c = make();
  c.move(1, 0); run(c, 2);
  assert.equal(c.activity, 'Walk');
  assert.ok(c.position.x > 2 && Math.abs(c.position.z) < 0.6);
  c.move(1, 0, true); run(c, 1);
  assert.equal(c.activity, 'Run');
  c.move(0, 0); run(c, 1);
  assert.equal(c.activity, 'Idle');
});

test('walks to a seat, sits facing the right way and stands up again', () => {
  const c = make();
  assert.ok(c.sit({ position: new THREE.Vector3(2, 0, 1), heading: Math.PI }));
  run(c, 8);
  assert.equal(c.state, 'sitting');
  assert.ok(Math.abs(Math.cos(c.heading) + 1) < 0.01);
  const hips = c.position.z - c.info.SitIdle.back; // facing -z, so "back" points to +z
  assert.ok(Math.abs(hips - 1) < 0.1 && Math.abs(c.position.x - 2) < 0.1);
  c.stand(); run(c, 2);
  assert.equal(c.state, 'free');
});

test('one-shots return to idle and a full spin ends where it began', () => {
  const c = make();
  for (const name of ['jump', 'wave', 'dance', 'punch', 'kick', 'hit']) {
    assert.ok(c[name]());
    run(c, 0.2);
    assert.notEqual(c.activity, 'Idle');
    run(c, 7);
    assert.equal(c.activity, 'Idle');
  }
  c.spin(); run(c, 1);
  assert.equal(c.activity, 'Spin');
  run(c, 3);
  assert.ok(Math.abs(c.heading - Math.PI * 2) < 1e-3);
});

test('expressions use shapes the model has, blend in and expire', () => {
  const c = make();
  for (const [name, shapes] of Object.entries(EXPRESSIONS)) {
    const own = Object.keys(shapes).filter((s) => !/[LR]$/.test(s)); // one-sided shapes exist only on the close-up copy
    for (const s of own) assert.ok(s in c.face, `${name} needs the face shape ${s}`);
  }
  assert.equal(c.express('nope'), false);
  c.express('sad', 1); run(c, 0.9);
  assert.ok(c.face.browInnerUp > 0.9);
  run(c, 1);
  assert.ok(Math.abs(c.face.browInnerUp - EXPRESSIONS.neutral.browInnerUp) < 0.05);
});

test('blinks by himself and moves his mouth only while talking', () => {
  const c = make();
  const peak = (shape, seconds) => {
    let top = 0;
    for (let i = 0; i < seconds * 60; i++) {
      c.update(1 / 60);
      top = Math.max(top, c.faces[0].morphTargetInfluences[c.faces[0].morphTargetDictionary[shape]]);
    }
    return top;
  };
  assert.ok(peak('blinkL', 8) > 0.7);
  c.talk(1);
  assert.ok(peak('mouthOpen', 1) > 0.2);
  run(c, 1);
  assert.ok(peak('mouthOpen', 2) < 0.02);
});

test('refines single, grouped and cloned materials', () => {
  const skin = new THREE.MeshStandardMaterial({ name: 'Skin' });
  const cloth = new THREE.MeshStandardMaterial({ name: 'Clothes' });
  const mesh = new THREE.Mesh(new THREE.BufferGeometry(), [skin, cloth]);
  refineMaterials(mesh);
  const before = skin.onBeforeCompile;
  refineMaterials(mesh);
  assert.equal(skin.onBeforeCompile, before);
  mesh.material = cloth.clone();
  refineMaterials(mesh);
  assert.ok(Object.hasOwn(mesh.material, 'onBeforeCompile'));
});

test('a ghost floats, others refuse, and missing clips are refused too', async () => {
  const c = make();
  assert.ok(!c.float());
  const b = await readFile(new URL('../assets/kuntilanak.glb', import.meta.url));
  const names = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()).animations.map((a) => a.name);
  assert.ok(names.includes('Float'));
  const clip = (n) => Object.assign(new THREE.AnimationClip(n, 1, []), { userData: { loop: true, speed: n === 'Run' ? 3 : 1 } });
  const g = new Character({ scene: new THREE.Group(), animations: ['Idle', 'Walk', 'Run', 'Float'].map(clip) });
  assert.ok(g.float()); g.move(0, 1); run(g, 2);
  assert.equal(g.activity, 'Float');
  assert.ok(g.position.z > 1 && g.weights.Float > 0.95);
  for (const what of ['jump', 'punch', 'fall', 'handsUp']) assert.ok(!g[what](), what);
  assert.ok(!g.sit({ position: new THREE.Vector3(), heading: 0 }));
  g.float(false); g.move(0, 0); run(g, 2);
  assert.equal(g.activity, 'Idle');
});

test('every character file has what the controller cannot do without', async () => {
  const { KATALOG } = await import('../demo/katalog.js');
  for (const k of KATALOG.filter((k) => ['karakter', 'baju', 'hantu', 'hewan'].includes(k.jenis))) {
    const b = await readFile(new URL(`../assets/${k.file}`, import.meta.url));
    const g = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString());
    if (k.jenis === 'baju' || k.gerak || k.pinjam) { // the first character in other clothes, who moves with his movements
      assert.ok(!g.animations && g.skins[0].joints.map((j) => g.nodes[j].name).join() === json.skins[0].joints.map((j) => json.nodes[j].name).join(), k.id);
      continue;
    }
    const clips = Object.fromEntries(g.animations.map((a) => [a.name, a.extras]));
    assert.ok(clips.Idle.loop && clips.Walk.speed > 0 && clips.Run.speed > clips.Walk.speed, k.id);
    assert.ok(g.nodes.some((n) => n.name === 'Head'), k.id);
  }
});

test('a cat sits down where it stands and keeps its own pace', () => {
  const clip = (n, extra) => Object.assign(new THREE.AnimationClip(n, 1, []), { userData: { loop: true, ...extra } });
  const c = new Character({ scene: new THREE.Group(), animations: [clip('Idle'), clip('Walk', { speed: 0.7 }), clip('Run', { speed: 3 }), clip('SitIdle', { floor: true, back: 0 }), clip('SitDown', { loop: false }), clip('StandUp', { loop: false })] });
  assert.ok(c.sit()); run(c, 1.5);
  assert.equal(c.activity, 'SitIdle');
  assert.equal(c.position.length(), 0);
  assert.ok(c.stand()); run(c, 2); c.move(0, 1); run(c, 3);
  assert.ok(Math.abs(c.speed - 0.7) < 0.02);
});

const OWN = { 'pawang-hujan': ['Greet'], 'pekerja-apd': ['Direct'], 'kuntilanak-sobek': ['Float'], freekitiew: ['Greet'], 'spg-stand': ['Peace'], 'preman-jalanan': ['Scold'], 'preman-penagih': ['Scold'], 'perampok-topeng': ['Scold'], 'perampok-bandana': ['Scold'], 'bandar-judi': ['Phone', 'Count'], 'bos-mafia': ['Smoke'], 'copet-wanita': ['Phone'], kuntilanak: ['Float'], 'biarawati-retak': ['Float'], 'biarawati-cakar': ['Float'], 'biarawati-bayangan': ['Float'], 'jeruk-purut-jubah': ['Float'], 'jeruk-purut-penjaga': ['Float'], 'jeruk-purut-kabut': ['Float'], 'ibu-kos': ['Scold'], wisudawan: ['Cheer'], wisudawati: ['Cheer'], 'manusia-silver': ['Salute'], 'tukang-parkir': ['Direct', 'Phone', 'Count'],
  'bu-tini': ['Offer', 'Count'], 'bang-jek': ['Offer', 'Count'], 'bang-udin': ['Offer', 'Count'], 'mandor-gino': ['Direct', 'Phone'], 'pak-hansip': ['Salute', 'Direct'], dodi: ['Phone'], 'anak-matematika': ['Peace', 'Greet'], ibu: ['Greet', 'Sweep'], 'bapak-petani': ['Greet', 'Hoe'], 'om-gun': ['Scold', 'Count', 'Smoke'], pencopet: ['Phone', 'Count'], 'anak-sma': ['Phone'], 'ibu-belanja': ['Greet'],
  'bang-rompal': ['Scold', 'Count'],
  'mbak-jamu': ['Offer', 'Greet'], 'mbak-kebaya': ['Peace', 'Greet'],
  ...Object.fromEntries(['mbak-kaus-garis', 'mbak-kaus-hitam', 'mbak-terakota', 'mbak-rajut-krem', 'mbak-sweter-biru', 'mbak-kardigan-pink', 'mbak-kardigan-biru', 'mbak-hijab-cokelat', 'mbak-mustard', 'streamer-game'].map((id) => [id, ['Selfie', 'Peace']])),
  'kakek-darmo': ['Idle', 'Walk', 'SitDown', 'SitIdle', 'StandUp', 'Wave'] };

test('light copies share the bones, are small, and bring only the movements that cannot be lent', async () => {
  const read = async (path) => { const b = await readFile(new URL(path, import.meta.url)); return [JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()), b.length]; };
  const bones = (g) => g.skins[0].joints.map((j) => g.nodes[j].name).join();
  const { KATALOG } = await import('../demo/katalog.js');
  for (const k of KATALOG.filter((k) => ['karakter', 'baju', 'hantu', 'hewan'].includes(k.jenis) && !k.gerak && !k.pinjam)) { // the close-up copy is the same man: far away he is Pemuda
    const [g, size] = await read(`../assets/ringan/${k.file}`), clips = (g.animations ?? []).map((a) => a.name);
    assert.ok(size < (/^(buto|genderuwo|rangda|banaspati)/.test(k.id) ? 1.5e6 : 1e6), k.id); // giants fill the screen and bring their own movements
    assert.equal(g.meshes[0].primitives.length, 1);
    if (k.id === 'kucing-oren') { // the lids are folded away at rest, and once got lost when the mesh was thinned
      const i = g.meshes[0].extras.targetNames.indexOf('blink'), t = g.accessors[g.meshes[0].primitives[0].targets[i].POSITION];
      assert.ok(t.sparse.count > 300 && t.min[1] < -0.012);
    }
    if (k.jenis === 'hewan' || ['pocong', 'banaspati-merangkak'].includes(k.id) || g.animations?.some((a) => a.name === 'Walk' && a.extras?.own)) assert.ok(clips.includes('Walk'), k.id); // creatures move in their own way
    else { assert.equal(bones(g), bones(json), k.id); assert.deepEqual(clips, OWN[k.id] ?? (k.id === 'bayi' ? ['Idle', 'SitDown', 'SitIdle', 'StandUp', 'Crawl', 'SitFloor'] : k.id.startsWith('anak-sd') || k.id === 'adik' ? ['Idle', 'SitDown', 'SitIdle', 'StandUp'] : [])); }
  }
});

test('lent movements are scaled to the height of the hips', () => {
  const scene = (y) => { const s = new THREE.Group(), h = new THREE.Bone(); h.name = 'Hips'; h.position.y = y; return s.add(h); };
  const walk = new THREE.AnimationClip('Walk', 1, [new THREE.VectorKeyframeTrack('Hips.position', [0, 1], [0, 1, 0, 0, 0.9, 0.1])]);
  walk.userData = { loop: true, speed: 1 };
  const idle = Object.assign(new THREE.AnimationClip('Idle', 1, []), { userData: { loop: true } });
  const donor = new Character({ scene: scene(1), animations: [idle, walk] });
  const lent = donor.lend(scene(0.5))[1];
  assert.deepEqual([...lent.tracks[0].values].map((v) => +v.toFixed(3)), [0, 0.5, 0, 0, 0.45, 0.05]);
  assert.equal(lent.userData.speed, 1);
  assert.equal(walk.tracks[0].values[1], 1);
});

test('falls, stays down, gets up again', () => {
  const c = make();
  assert.ok(c.fall()); run(c, 3);
  assert.equal(c.activity, 'Lying');
  assert.ok(!c.punch());
  assert.ok(c.getUp()); run(c, 2);
  assert.equal(c.state, 'free');
  assert.ok(c.handsUp()); run(c, 3);
  assert.equal(c.activity, 'HandsUp');
  c.handsUp(false); run(c, 1);
  assert.equal(c.activity, 'Idle');
});

for (const [name, clip] of [['motor-matic', 'RideScooter'], ['motor-trail', 'RideTrail'], ['motor-bebek-pedagang', 'RideTrail'], ['becak', 'Pedal'], ['mobil-hatchback', 'Drive'], ['mobil-keluarga', 'Drive'], ['mobil-damkar', 'Drive'], ['mobil-ambulans', 'Drive'], ['mobil-polisi', 'Drive'], ['motor-patroli', 'RideTrail']]) {
  test(`${name} drives off with him on it`, async () => {
    const b = await readFile(new URL(`../assets/${name}.glb`, import.meta.url));
    const { nodes } = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString());
    const all = nodes.map((n) => Object.assign(new THREE.Group(), { name: n.name, userData: n.extras ?? {} }));
    nodes.forEach((n, i) => n.children?.forEach((k) => all[i].add(all[k])));
    const v = new Vehicle(new THREE.Group().add(all[0]));
    const world = new THREE.Group().add(v.object);
    const c = make(); skeleton(c);
    world.add(c.object);
    assert.ok(c.ride(v.body, clip, v.info.seat));
    v.parked = false; v.speed = 5;
    for (let i = 0; i < 60; i++) { v.update(1 / 60); c.update(1 / 60); }
    world.updateMatrixWorld(true);
    assert.ok(Math.abs(v.position.z - 5) < 0.01);
    assert.ok(c.object.getWorldPosition(new THREE.Vector3()).z > 4.8);
    assert.equal(c.activity, clip);
    v.steer = 1; for (let i = 0; i < 60; i++) v.update(1 / 60);
    assert.ok(v.heading > 0.3 && v.position.x > 0.3); // left is +x
    if (v.info.kind === 'car') { v.door('DoorFR'); for (let i = 0; i < 120; i++) v.update(1 / 60); assert.ok(v.parts.DoorFR.rotation.y > 1); }
    if (v.parts.RollingAL) { v.door('RollingAL'); for (let i = 0; i < 120; i++) v.update(1 / 60); assert.ok(v.parts.RollingAL.scale.y < 0.1); } // a roller shutter goes up
    if (v.info.kind === 'motorbike') { // the hand goes along with the turned handlebar
      const bar = v.parts.Steer, turned = bar.rotation.y;
      c.update(1 / 60); world.updateMatrixWorld(true);
      bar.rotation.y = 0; bar.updateWorldMatrix(true, true);
      const grip = bar.worldToLocal(v.body.localToWorld(new THREE.Vector3().fromArray(v.info.grips[0])));
      bar.rotation.y = turned; bar.updateWorldMatrix(true, true);
      const hand = c.object.getObjectByName('LeftHand').getWorldPosition(new THREE.Vector3());
      assert.ok(turned > 0.1 && hand.distanceTo(bar.localToWorld(grip)) < 0.11);
    }
    if (v.info.kind === 'motorbike') { // the reach starts from the clip's pose every time, so the legs do not drift; the hands stay when he leans
      v.speed = 0; const knee = () => c.object.worldToLocal(c.object.getObjectByName('LeftLeg').getWorldPosition(new THREE.Vector3())), k = knee();
      const hand = () => c.object.worldToLocal(c.object.getObjectByName('LeftHand').getWorldPosition(new THREE.Vector3())), h = hand();
      for (let i = 0; i < 200; i++) c.update(1 / 60);
      assert.ok(knee().distanceTo(k) < 0.02);
      c.sway.pitch = 0.2; c.sway.roll = 0.1; c.update(1 / 60);
      assert.ok(hand().distanceTo(h) < 0.03);
      c.sway.pitch = c.sway.roll = 0;
    }
    v.speed = 0; v.steer = 0;
    assert.ok(c.leave());
    assert.equal(c.object.parent, world);
    assert.ok(Math.abs(c.position.y) < 1e-6);
  });
}

test('a building keeps people out of its walls and lifts them onto its steps', () => {
  const root = new THREE.Group(), info = new THREE.Group();
  info.name = 'Vehicle';
  info.userData = { blocks: [[-5, 5, -8, 0, 7]], floors: [[-1, 1, 0, 1, 0.3]] };
  const b = new Building(root.add(info));
  b.position.set(10, 0, 0);
  b.heading = Math.PI / 2; // the entrance looks towards +x
  const p = new THREE.Vector3(9.9, 0, 0);
  assert.equal(b.keepOut(p, 0.25), true);
  assert.ok(Math.abs(p.x - 10.25) < 1e-6 && Math.abs(p.z) < 1e-6);
  assert.equal(b.keepOut(p, 0.25), false);
  assert.equal(b.floorAt(p), 0.3);
  assert.equal(b.floorAt(new THREE.Vector3(13, 0, 0)), 0);
  assert.ok(Math.abs(b.clear(new THREE.Vector3(14, 1, 0), new THREE.Vector3(-1, 0, 0), 20) - 4) < 1e-6);
  assert.equal(b.clear(new THREE.Vector3(14, 1, 0), new THREE.Vector3(1, 0, 0), 20), 20);
});

test('furniture: a door blocks until it is opened, a fan turns, a chair can be sat on', () => {
  const build = (userData, ...parts) => {
    const root = new THREE.Group();
    const info = new THREE.Group(); info.name = 'Vehicle'; info.userData = userData;
    for (const [name, data, child] of parts) {
      const o = new THREE.Group(); o.name = name; o.userData = data;
      if (child) { const c = new THREE.Group(); [c.name, c.userData] = child; o.add(c); }
      info.add(o);
    }
    return new Furniture(root.add(info));
  };
  const wait = (f, s) => { for (let i = 0; i < s * 60; i++) f.update(1 / 60); };
  const door = build({ blocks: [], shut: [-0.4, 0.4, -0.03, 0.03, 2], use: { on: 'Buka', off: 'Tutup' } }, ['Leaf', { openAngle: -1.7 }]);
  assert.ok(door.keepOut(new THREE.Vector3(0, 0, 0.1)));
  assert.equal(door.label, 'Buka');
  door.use(); wait(door, 2);
  assert.ok(!door.keepOut(new THREE.Vector3(0, 0, 0.1)));
  assert.ok(door.movers[0].rotation.y < -1.6);
  const fan = build({ blocks: [], swing: 0.7, use: { on: 'a', off: 'b' } }, ['Head', {}, ['Blades', { spin: 26 }]]);
  wait(fan, 1);
  assert.equal(fan.blades.rotation.z, 0);
  fan.use(); wait(fan, 2);
  assert.ok(fan.blades.rotation.z < -10 && fan.head.rotation.y !== 0);
  const chair = build({ blocks: [], seats: [[0, 0, 0.1]] });
  chair.position.set(2, 0, 0); chair.heading = Math.PI / 2;
  assert.ok(Math.abs(chair.seats[0].position.x - 2.1) < 1e-6);
  assert.equal(chair.use(), false);
});

test('gestures bring their own prop, and children have no rough movements', async () => {
  const read = async (n) => { const b = await readFile(new URL(`../assets/${n}.glb`, import.meta.url)); return JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()); };
  for (const [who, clips] of Object.entries(OWN).filter(([who]) => who !== 'kuntilanak')) {
    const g = await read(who);
    for (const n of clips) {
      const clip = g.animations.find((a) => a.name === n);
      assert.ok(clip, `${who} ${n}`);
      if (clip.extras.prop) assert.ok(g.meshes.some((m) => m.name.startsWith(`Prop_${clip.extras.prop}`)), `${who} ${n}: prop`);
    }
  }
  for (const who of ['anak-sd-cepak', 'anak-sd-poni', 'anak-sd-kuncir', 'anak-sd-bob']) {
    const g = await read(who);
    assert.ok(g.animations.find((a) => a.name === 'Idle').extras.peaceful, who);
    assert.ok(!g.animations.some((a) => /Punch|Kick|HitReact|Fall|Ride|Drive/.test(a.name)), who);
  }
  const c = make();
  const prop = new THREE.Mesh(); prop.name = 'Prop_Phone0';
  const talker = new Character({ scene: new THREE.Group().add(prop), animations: [...c.clips, Object.assign(new THREE.AnimationClip('Phone', 1, []), { userData: { prop: 'Phone' } })] });
  run(talker, 0.1);
  assert.ok(!prop.visible);
  assert.ok(talker.act('Phone')); run(talker, 0.2);
  assert.ok(prop.visible);
  run(talker, 2);
  assert.ok(!prop.visible);
});

test('the sound truck shows, and its trailer follows', () => {
  const root = new THREE.Group(), part = (name, data = {}, parent = root) => { const o = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshStandardMaterial()); Object.assign(o, { name, userData: data }); parent.add(o); return o; };
  part('Vehicle', { kind: 'car', wheelRadius: 0.3, wheelbase: 2.4, use: { on: 'Nyalakan', off: 'Matikan' } });
  const trailer = part('Trailer', { length: 3 });
  trailer.position.z = -2;
  part('Head0', { pan: 0.2, tilt: 0.3 }, trailer);
  const jacks = part('Jacks', { up: 0.4 }, trailer);
  const lamp = part('Lamp', {}, trailer);
  lamp.material.userData.night = 2;
  const car = new Vehicle(root);
  assert.equal(car.label, 'Nyalakan');
  car.use();
  for (let i = 0; i < 60; i++) car.update(1 / 30);
  assert.equal(car.label, 'Matikan');
  assert.ok(lamp.material.emissiveIntensity > 1.8 && car.beat > 3);
  assert.ok(car.length > car.size.z);
  Object.assign(car, { parked: false, speed: 4, steer: 1 });
  for (let i = 0; i < 40; i++) car.update(1 / 30);
  assert.ok(jacks.position.y > 0.35);
  assert.ok(Math.sign(car.fold) === -Math.sign(car.heading) && Math.abs(car.fold) < 1.1);
});

test('a footbridge is walked over and under, and a clock shows the time', () => {
  const root = new THREE.Group(), info = new THREE.Object3D(); info.name = 'Vehicle';
  info.userData = { floors: [[0, 4, 0, 1, 0, 3], [4, 10, 0, 1, 3]], blocks: [[4, 10, 1, 1.1, 4, 3]], use: { on: 'Buka', off: 'Tutup' }, open: true, shut: [[-2, -1, 0, 1, 2]] };
  const gate = new THREE.Object3D(); gate.userData = { openScale: 0.25 };
  const segments = [...'abcdefg'].map((segment, i) => Object.assign(new THREE.Object3D(), { name: `Clock${i}`, userData: { digit: 1, segment } }));
  const bridge = new Building(root.add(info, gate, ...segments));
  const p = new THREE.Vector3(0, 0, 0.5);
  for (; p.x < 6; p.x += 0.05) p.y = bridge.floorAt(p);
  assert.equal(p.y, 3);
  assert.equal(bridge.floorAt(new THREE.Vector3(6, 0, 0.5)), 0);
  assert.ok(!bridge.keepOut(new THREE.Vector3(6, 0, 1.05)));
  assert.ok(bridge.keepOut(new THREE.Vector3(6, 3, 1.05)));
  assert.equal(gate.scale.x, 0.25);
  assert.ok(!bridge.keepOut(new THREE.Vector3(-1.5, 0, 0.5)));
  bridge.use();
  for (let i = 0; i < 90; i++) bridge.update(1 / 30);
  assert.ok(gate.scale.x > 0.99);
  assert.ok(bridge.keepOut(new THREE.Vector3(-1.5, 0, 0.5)));
  bridge.showTime(new Date(2026, 0, 1, 7, 5));
  assert.equal(segments.filter((o) => o.visible).map((o) => o.userData.segment).join(''), 'abc');
});

test('a traffic light goes round by itself, and a handle slides out', () => {
  const info = new THREE.Object3D(); info.name = 'Vehicle';
  info.userData = { use: { on: 'Ganti lampu', off: 'Ganti lampu' }, cycle: [['merah', 2], ['hijau', 2], ['kuning', 1]] };
  const lamps = ['merah', 'kuning', 'hijau'].map((signal) => { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial()); m.material.userData = { signal }; return m; });
  const light = new Building(new THREE.Group().add(info, ...lamps));
  const lit = () => lamps.filter((m) => m.material.emissiveIntensity > 0).map((m) => m.material.userData.signal).join();
  assert.equal(lit(), 'merah');
  for (let i = 0; i < 65; i++) light.update(1 / 30);
  assert.equal(lit(), 'hijau');
  light.use();
  assert.equal(light.signal, 'kuning');
  light.signal = 'merah';
  assert.equal(lit(), 'merah');

  const bag = new THREE.Object3D(); bag.name = 'Vehicle'; bag.userData = { use: { on: 'Tarik', off: 'Masukkan' } };
  const handle = new THREE.Object3D(); handle.position.y = 0.7; handle.userData = { openShift: [0, 0.3, 0] };
  const suitcase = new Building(new THREE.Group().add(bag, handle));
  suitcase.use();
  for (let i = 0; i < 90; i++) suitcase.update(1 / 30);
  assert.ok(Math.abs(handle.position.y - 1) < 1e-3);
});

test('the close-up copy is Pemuda: same parts, same shirt picture, every expression', async () => {
  const b = await readFile(new URL('../assets/pemuda-detail.glb', import.meta.url)), g = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString());
  for (const m of json.meshes) assert.ok(g.meshes.some((q) => q.name === m.name), m.name); // the game changes his clothes by these names
  const shapes = g.meshes.find((m) => m.name === 'Body').extras.targetNames, eyes = g.meshes.find((m) => m.name === 'Eyes').extras.targetNames;
  for (const n of json.meshes.find((m) => m.name === 'Body').extras.targetNames) assert.ok(shapes.includes(n), n);
  for (const e of Object.values(EXPRESSIONS)) for (const n of Object.keys(e)) assert.ok(shapes.includes(n) || eyes.includes(n), n);
  for (const n of ['lookLeft', 'lookRight', 'lookUp', 'lookDown']) assert.ok(eyes.includes(n), n);
  assert.ok(g.materials.filter((m) => m.extras?.detail).length >= 4);
  assert.ok(b.length < 12e6);
});

test('the engine made close-up copies of others too: their own bones and parts, every expression', async () => {
  const read = async (n) => { const b = await readFile(new URL(`../assets/${n}.glb`, import.meta.url)); return [JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()), b.length]; };
  for (const n of ['ibu', 'bu-tini', 'bang-rompal', 'freekitiew']) {
    const [[a], [b, size]] = [await read(n), await read(`${n}-detail`)], name = (g) => g.skins[0].joints.map((j) => g.nodes[j].name);
    assert.deepEqual(name(b), name(a)); assert.ok(size < 11e6);
    for (const m of a.meshes) assert.ok(b.meshes.some((q) => q.name === m.name), `${n}: ${m.name}`);
    const shapes = ['Body', 'Eyes'].flatMap((p) => b.meshes.find((m) => m.name === p).extras.targetNames);
    for (const e of Object.values(EXPRESSIONS)) for (const k of Object.keys(e)) assert.ok(shapes.includes(k), `${n}: ${k}`);
  }
});
