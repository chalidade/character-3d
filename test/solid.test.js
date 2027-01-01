import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from 'three';
import { Solid } from '../src/solid.js';

const box = (w, h, d, x = 0, y = h / 2, z = 0) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d)); m.position.set(x, y, z); return m; };
const put = (...parts) => { const scene = new THREE.Scene(), g = new THREE.Group(); g.add(...parts); scene.add(g); scene.updateMatrixWorld(true); return g; };

test('a crate stops a body from every side, also after it was moved and turned', () => {
  const g = put(box(1, 0.8, 1)), s = new Solid(g); g.position.set(5, 0, -3); g.rotation.y = 0.5; g.updateMatrixWorld(true);
  for (let a = 0; a < 6.28; a += 0.3) {
    const p = new THREE.Vector3(5 + Math.sin(a) * 0.55, 0, -3 + Math.cos(a) * 0.55); assert.ok(s.keepOut(p, 0.24));
    const q = g.worldToLocal(p.clone()), far = Math.hypot(Math.max(Math.abs(q.x) - 0.5, 0), Math.max(Math.abs(q.z) - 0.5, 0)); assert.ok(far > 0.2 && far < 0.32, `${far}`);
  }
  const inside = new THREE.Vector3(5, 0, -3); s.keepOut(inside, 0.24); assert.ok(inside.distanceTo(new THREE.Vector3(5, 0, -3)) > 0.65);
});
test('feet above the top are free to go there, and the top is found', () => {
  const s = new Solid(put(box(1, 0.8, 1))), p = new THREE.Vector3(0.2, 0, 0);
  assert.equal(s.keepOut(p, 0.24, 0.75), false); assert.ok(Math.abs(s.topAt(0.2, 0, 0.9) - 0.8) < 1e-5); assert.equal(s.topAt(0.2, 0, 0.5), null); assert.equal(s.topAt(3, 0, 2), null);
});
test('one can go under a bar when low enough, and never through its posts', () => {
  const s = new Solid(put(box(2, 0.1, 0.1, 0, 1.25), box(0.1, 1.3, 0.1, -1), box(0.1, 1.3, 0.1, 1))), at = (x) => new THREE.Vector3(x, 0, 0);
  assert.ok(s.keepOut(at(0), 0.24, 0, 1.6)); assert.equal(s.keepOut(at(0), 0.24, 0, 1.0), false); assert.ok(s.keepOut(at(1), 0.24, 0, 1.0));
});
test('shadows on the floor and hidden things are not solid', () => {
  const shade = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false })); shade.position.y = 0.4;
  assert.equal(new Solid(put(shade)).keepOut(new THREE.Vector3(), 0.24), false);
  const g = put(box(1, 1, 1)), s = new Solid(g); g.visible = false; assert.equal(s.keepOut(new THREE.Vector3(0.6, 0, 0), 0.24), false);
});
test('the view stops at it', () => { const s = new Solid(put(box(1, 2, 1))); assert.ok(Math.abs(s.clear(new THREE.Vector3(3, 1, 0), new THREE.Vector3(-1, 0, 0), 9) - 2.5) < 0.1); assert.equal(s.clear(new THREE.Vector3(3, 1, 0), new THREE.Vector3(1, 0, 0), 9), 9); });
