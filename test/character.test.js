import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import * as THREE from 'three';
import { Character } from '../src/character.js';

const file = await readFile(new URL('../assets/character.glb', import.meta.url));
const json = JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12)).toString());

/** The real clip list and metadata, without textures or a browser. */
function make() {
  const animations = json.animations.map((a) => {
    const clip = new THREE.AnimationClip(a.name, json.accessors[a.samplers[0].input].max[0], []);
    clip.userData = a.extras;
    return clip;
  });
  return new Character({ scene: new THREE.Group(), animations });
}
const run = (c, seconds) => { for (let i = 0; i < seconds * 60; i++) c.update(1 / 60); };

test('model has every clip the controller needs', () => {
  assert.deepEqual(json.animations.map((a) => a.name).sort(),
    ['Dance', 'Idle', 'Jump', 'Run', 'SitDown', 'SitIdle', 'StandUp', 'Walk', 'Wave']);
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
  for (const name of ['jump', 'wave', 'dance']) {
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
