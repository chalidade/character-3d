import * as THREE from 'three';
import { Solid } from '../src/solid.js';
import { softSpot } from './world.js';

/** Start: where he stands, and which way the course goes. */
export const START = { x: -18.4, z: 9, heading: Math.PI / 2 };

/**
 * An obstacle course on the square: crates, two parked cars, a climb to the first roof, and three roofs to jump between.
 * `goals` are the places to reach in order, each `{ name, x0, x1, z0, z1, y }`.
 * @param {THREE.Object3D[]} cars two vehicles to park on the course
 */
export function buildArena(cars) {
  const root = new THREE.Group(), solids = [], goals = [];
  root.name = 'Tantangan';
  const shades = new Map(), mat = (color, roughness = 0.85, more = {}) => { const k = color + roughness; if (!shades.has(k)) shades.set(k, new THREE.MeshStandardMaterial({ color, roughness, ...more })); return shades.get(k); };
  const box = (parent, color, w, h, d, x, y, z, rough) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), typeof color === 'string' ? mat(color, rough) : color);
    m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m;
  };
  const stand = (x, z, turn = 0) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = turn; root.add(g); return g; };
  const shade = (g, w, d, k = 0.6) => g.add(softSpot(w, d, k));
  const goal = (name, x, z, w, d, y) => goals.push({ name, x0: x - w / 2, x1: x + w / 2, z0: z - d / 2, z1: z + d / 2, y });

  const planks = ['#a9794b', '#9c6d41', '#b38354'];
  const crate = (x, z, w, h, d, turn = 0) => {
    const g = stand(x, z, turn), rows = Math.max(2, Math.round(h / 0.17)), p = h / rows;
    box(g, '#7d5632', w - 0.05, h - 0.03, d - 0.05, 0, h / 2, 0);
    for (let i = 0; i < rows; i++) for (const s of [-1, 1]) {
      box(g, planks[(i + (s > 0 ? 1 : 0)) % 3], w, p - 0.014, 0.022, 0, p * (i + 0.5), s * (d / 2 - 0.011));
      box(g, planks[(i + 1) % 3], 0.022, p - 0.014, d - 0.044, s * (w / 2 - 0.011), p * (i + 0.5), 0);
    }
    const n = Math.max(3, Math.round(w / 0.17)), q = w / n;
    for (let i = 0; i < n; i++) box(g, planks[i % 3], q - 0.012, 0.024, d, -w / 2 + q * (i + 0.5), h - 0.012, 0);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(g, '#8a6038', 0.07, h, 0.02, sx * (w / 2 - 0.035), h / 2, sz * (d / 2 + 0.008));
    shade(g, w + 0.5, d + 0.5);
    solids.push(new Solid(g));
  };

  const house = (x, z, w, h, d, wall, door, roofAt) => {
    const g = stand(x, z), white = '#e9e4d8', glass = mat('#2e4450', 0.25);
    box(g, wall, w - 0.24, h - 0.16, d - 0.24, 0, (h - 0.16) / 2, 0, 0.9);
    box(g, '#6f6a62', w - 0.2, 0.3, d - 0.2, 0, 0.15, 0);
    box(g, '#b9b3a6', w, 0.16, d, 0, h - 0.08, 0); // the concrete roof, with a little edge all round
    for (const s of [-1, 1]) for (const c of [-1, 1]) box(g, white, 0.14, h - 0.16, 0.14, s * (w / 2 - 0.13), (h - 0.16) / 2, c * (d / 2 - 0.13));
    for (const s of [-1, 1]) { // the same front on both long sides, so that it looks right from everywhere
      const f = new THREE.Group(); f.rotation.y = s > 0 ? 0 : Math.PI; g.add(f);
      const at = d / 2 - 0.12;
      box(f, white, 0.96, 2.06, 0.06, -w * 0.2, 1.03, at); box(f, door, 0.82, 1.98, 0.08, -w * 0.2, 0.99, at); box(f, '#d8b45a', 0.04, 0.12, 0.1, -w * 0.2 + 0.32, 1, at);
      box(f, white, 1.16, 0.98, 0.06, w * 0.2, 1.42, at);
      for (const k of [-1, 1]) { box(f, glass, 0.48, 0.84, 0.08, w * 0.2 + k * 0.26, 1.42, at); for (const b of [-0.12, 0, 0.12]) box(f, '#d9d4c8', 0.015, 0.84, 0.02, w * 0.2 + k * 0.26 + b, 1.42, at + 0.05); }
      box(f, '#8f4a35', w * 0.92, 0.05, 0.5, 0, 2.2, at + 0.22).rotation.x = 0.28;
      for (const k of [-1, 1]) { const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.1, 0.22, 14), mat('#a5533a')); pot.position.set(w * 0.2 + k * 0.3, 0.11, at + 0.25); pot.castShadow = true; f.add(pot); const leaf = new THREE.Mesh(new THREE.IcosahedronGeometry(0.2, 1), mat('#4f7a3a')); leaf.position.set(w * 0.2 + k * 0.3, 0.38, at + 0.25); leaf.castShadow = true; f.add(leaf); }
    }
    if (roofAt) { // a water tank on legs, as on every second roof
      const [tx, tz] = roofAt;
      const tank = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.5, 24), mat('#d9772f', 0.5)); tank.position.set(tx, h + 0.35, tz); tank.castShadow = true; g.add(tank);
      const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.3, 0.08, 24), mat('#c76522', 0.5)); lid.position.set(tx, h + 0.63, tz); g.add(lid);
      box(g, '#7d7a74', 0.7, 0.1, 0.7, tx, h + 0.05, tz);
    }
    for (const [sx, sz, lw, ld] of [[0, -1, w, 0.06], [0, 1, w, 0.06], [-1, 0, 0.06, d], [1, 0, 0.06, d]]) box(g, '#e0813a', lw, 0.012, ld, sx * (w / 2 - 0.03), h + 0.003, sz * (d / 2 - 0.03)); // painted edge: jump here
    shade(g, w + 1.1, d + 1.1, 0.7);
    solids.push(new Solid(g));
  };

  // 1. crates, each a little higher
  crate(-15, 9, 1.3, 0.35, 1.5); goal('Kotak 1', -15, 9, 1.3, 1.5, 0.35);
  crate(-12.5, 9, 1.3, 0.55, 1.5, 0.06); goal('Kotak 2', -12.5, 9, 1.3, 1.5, 0.55);
  crate(-10, 9, 1.4, 0.8, 1.5, -0.05); goal('Kotak 3', -10, 9, 1.4, 1.5, 0.8);
  // 2. two cars, side on
  let x = -7;
  cars.forEach((car, i) => {
    const g = stand(0, 9); g.add(car); car.position.set(0, 0, 0); car.rotation.set(0, 0, 0); car.updateWorldMatrix(true, true);
    const b = new THREE.Box3().setFromObject(car), wide = Math.min(b.max.x - b.min.x, 2.1), long = b.max.z - b.min.z;
    if (i) x += 1.3; x += wide / 2; g.position.x = x; x += wide / 2;
    shade(g, wide + 0.9, long + 0.8, 0.8);
    solids.push(new Solid(car));
    goal(`Mobil ${i + 1}`, g.position.x, 9, wide, long, 0.5);
  });
  // 3. up to the first roof
  crate(1, 9, 1.4, 1.1, 1.6); crate(3.1, 9, 1.4, 1.9, 1.6);
  house(6.6, 9, 3.8, 2.6, 4, '#d9b26a', '#3f6b57', [1.3, 1.4]); goal('Atap 1', 6.6, 9, 3.8, 4, 2.6);
  house(12.8, 9, 4, 2.8, 4, '#86a9a6', '#7a3d2c', null); goal('Atap 2', 12.8, 9, 4, 4, 2.8);
  house(12.8, 1.9, 4, 2.5, 4, '#cf8a72', '#2f5577', [1.35, -1.3]); goal('Atap 3', 12.8, 1.9, 4, 4, 2.5);
  house(5.4, 1.9, 4, 2.7, 4, '#b9c48a', '#5b3b66', null); goal('Atap 4', 5.4, 1.9, 4, 4, 2.7);
  // 4. down on the mat
  const mat4 = stand(0, 1.9); box(mat4, '#2f6fb0', 3, 0.3, 3.4, 0, 0.15, 0, 0.7); for (const s of [-1, 1]) box(mat4, '#f2efe6', 0.12, 0.304, 3.4, s * 1.2, 0.152, 0); shade(mat4, 3.6, 4);
  solids.push(new Solid(mat4)); goal('Matras', 0, 1.9, 3, 3.4, 0.3);

  // small flags that turn green once reached
  const flags = goals.map((g) => {
    const f = new THREE.Group(), pole = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.7, 6), mat('#e9e4d8')), cloth = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.19), new THREE.MeshStandardMaterial({ color: '#ff8a3d', roughness: 0.8, side: THREE.DoubleSide }));
    pole.position.y = 0.35; cloth.position.set(0.16, 0.59, 0); f.add(pole, cloth); f.cloth = cloth;
    const car = g.name.startsWith('Mobil');
    f.position.set(car ? (g.x0 + g.x1) / 2 : g.x1 - 0.08, car ? 1.9 : g.y, car ? 9 : g.z1 - 0.1); if (car) f.visible = false;
    root.add(f); return f;
  });
  root.updateMatrixWorld(true);
  return { root, solids, goals, flags };
}
