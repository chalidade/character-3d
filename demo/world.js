import * as THREE from 'three';
import { Solid } from '../src/solid.js';
import { GroundedSkybox } from 'three/addons/objects/GroundedSkybox.js';

/** Towards the sun in the panorama, lifted a little so that he stays well lit. */
export const SUN = new THREE.Vector3(0.79, 0.62, 0.61).normalize();

/** A blurred dark patch for where something meets the ground. */
export function softSpot(width, depth, strength) {
  const n = 64;
  const data = new Uint8Array(n * n * 4);
  for (let i = 0; i < n * n; i++) {
    const r = Math.hypot((i % n + 0.5) / n * 2 - 1, (Math.floor(i / n) + 0.5) / n * 2 - 1);
    data[i * 4 + 3] = 255 * strength * Math.max(0, 1 - r) ** 1.6;
  }
  const map = new THREE.DataTexture(data, n, n);
  map.magFilter = THREE.LinearFilter;
  map.needsUpdate = true;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(width, depth).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false }));
  m.position.y = 0.005;
  return m;
}

const ROAD = 24; // outer edge of the ring road, in metres from the middle

/**
 * A small park square with a ring road around it. Returns seats to sit on and round obstacles to walk around.
 * `yard(true)` clears the middle and paves it all, to put a building on.
 */
export function buildWorld(scene, seatHeight, sky) {
  const seats = [];
  const obstacles = [];
  const inTheWay = []; // furniture that has to go for a building
  const mat = (color, roughness = 0.9) => new THREE.MeshStandardMaterial({ color, roughness });
  const add = (geo, material, x, y, z, parent = scene) => {
    const m = new THREE.Mesh(geo, material);
    m.position.set(x, y, z);
    m.castShadow = m.receiveShadow = true;
    parent.add(m);
    return m;
  };

  const photo = new GroundedSkybox(sky, 2.2, 90);
  photo.position.y = 2.2 - 0.08;
  photo.material.color.setScalar(0.88);
  photo.material.onBeforeCompile = (s) => { // the glare around the sun is white, not blotchy
    s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      float glare = dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1));
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.0, 0.97, 0.9) * glare, smoothstep(0.8, 2.5, glare));`);
  };
  photo.renderOrder = -1;
  photo.material.depthWrite = false; // a tower stands taller than the sky
  scene.add(photo);
  const plaza = add(new THREE.CylinderGeometry(11, 11.06, 0.1, 96), [mat('#8f8779'), paving(), mat('#8f8779')], 0, -0.05, 0);
  plaza.castShadow = false;

  const court = add(new THREE.CircleGeometry(ROAD, 96).rotateX(-Math.PI / 2), paving(), 0, 0.002, 0);
  court.castShadow = court.visible = false;
  court.material.map.repeat.setScalar(ROAD * 2 / 4);

  const road = add(new THREE.RingGeometry(11, ROAD, 128, 1).rotateX(-Math.PI / 2), asphalt(), 0, -0.012, 0);
  road.castShadow = false;
  const kerb = add(new THREE.TorusGeometry(ROAD + 0.07, 0.09, 6, 160).rotateX(Math.PI / 2), mat('#a7a298'), 0, -0.02, 0);
  kerb.castShadow = false;

  const wood = mat('#8a5f3c', 0.75);
  const metal = mat('#33373a', 0.5);

  // the round stool from the reference sheet
  const stool = new THREE.Group();
  add(new THREE.CylinderGeometry(0.19, 0.185, 0.04, 32), wood, 0, seatHeight - 0.02, 0, stool);
  for (let i = 0; i < 4; i++) {
    const a = Math.PI / 4 + (i * Math.PI) / 2;
    const leg = add(new THREE.CylinderGeometry(0.016, 0.014, seatHeight - 0.03, 10), wood,
      Math.cos(a) * 0.15, (seatHeight - 0.03) / 2, Math.sin(a) * 0.15, stool);
    leg.rotation.set(-Math.sin(a) * 0.12, 0, Math.cos(a) * 0.12);
  }
  stool.add(softSpot(0.7, 0.7, 0.6));
  stool.position.set(1.9, 0, 0.6);
  scene.add(stool);
  inTheWay.push(stool);
  seats.push({ position: stool.position.clone(), heading: 0 });
  obstacles.push({ x: 1.9, z: 0.6, r: 0.2 });

  // benches facing the middle
  const benches = [];
  for (const a of [0.55, 2.2, 3.7, 5.3]) {
    const b = new THREE.Group();
    for (let i = 0; i < 3; i++) add(new THREE.BoxGeometry(1.7, 0.04, 0.13), wood, 0, seatHeight - 0.02, -0.145 + i * 0.145, b);
    for (let i = 0; i < 2; i++) {
      const s = add(new THREE.BoxGeometry(1.7, 0.13, 0.035), wood, 0, seatHeight + 0.2 + i * 0.17, -0.29 - i * 0.03, b);
      s.rotation.x = -0.16;
    }
    for (const x of [-0.7, 0.7]) {
      add(new THREE.BoxGeometry(0.05, seatHeight - 0.04, 0.38), metal, x, (seatHeight - 0.04) / 2, 0, b);
      add(new THREE.BoxGeometry(0.05, 0.5, 0.04), metal, x, seatHeight + 0.2, -0.33, b).rotation.x = -0.16;
    }
    b.add(softSpot(2.3, 0.95, 0.75));
    b.position.set(Math.sin(a) * 8.2, 0, Math.cos(a) * 8.2);
    b.rotation.y = a + Math.PI;
    scene.add(b);
    if (b.position.z < 0) inTheWay.push(b);
    benches.push(b);
    b.updateMatrixWorld();
    for (const x of [-0.42, 0.42]) seats.push({ position: b.localToWorld(new THREE.Vector3(x, 0, 0)), heading: b.rotation.y });
    for (const x of [-0.6, 0, 0.6]) {
      const p = b.localToWorld(new THREE.Vector3(x, 0, -0.05));
      obstacles.push({ x: p.x, z: p.z, r: 0.27 });
    }
  }

  // a few steps up and a slope down, to walk over: [z0, z1, height at z0, height at z1]
  const course = new THREE.Group(), stone = mat('#9c968a', 0.92), X0 = -6.5, X1 = -4.9;
  const floors = [[1.0, 1.3, 0.15, 0.15], [0.7, 1.0, 0.3, 0.3], [-0.9, 0.7, 0.45, 0.45], [-3.3, -0.9, 0, 0.45]];
  for (const [z0, z1, h0, h1] of floors) {
    const g = new THREE.BoxGeometry(X1 - X0, 1, z1 - z0), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) > 0 ? (p.getZ(i) < 0 ? h0 : h1) : 0);
    g.computeVertexNormals();
    add(g, stone, (X0 + X1) / 2, 0.001, (z0 + z1) / 2, course);
  }
  // a parcel to pick up
  const parcel = new THREE.Group(), card = mat('#b88d5a', 0.95);
  add(new THREE.BoxGeometry(0.36, 0.26, 0.28), card, 0, 0.13, 0, parcel);
  add(new THREE.BoxGeometry(0.062, 0.262, 0.282), mat('#d8c7a2', 0.5), 0, 0.13, 0, parcel);
  add(new THREE.BoxGeometry(0.1, 0.07, 0.004), mat('#efece4', 0.8), 0.1, 0.17, 0.141, parcel);
  parcel.position.set(-1.5, 0, 1.3); parcel.rotation.y = 0.5;
  scene.add(parcel);

  // two bars to go under: bend for the high one, crouch for the low one
  const bars = new THREE.Group();
  for (const [z, under] of [[0, 1.42], [1.5, 1.14]]) {
    for (const x of [-0.85, 0.85]) { add(new THREE.BoxGeometry(0.09, under + 0.12, 0.09), metal, x, (under + 0.12) / 2, z, bars); add(new THREE.BoxGeometry(0.3, 0.05, 0.4), stone, x, 0.025, z, bars); }
    add(new THREE.BoxGeometry(1.9, 0.12, 0.07), mat('#d8742c', 0.6), 0, under + 0.06, z, bars);
    for (const x of [-0.6, -0.2, 0.2, 0.6]) add(new THREE.BoxGeometry(0.16, 0.122, 0.072), mat('#efece4', 0.7), x, under + 0.06, z, bars);
    const s = softSpot(2.2, 0.5, 0.5); s.position.z = z; bars.add(s);
  }
  bars.position.set(4.6, 0, -1.6); bars.rotation.y = -0.35;
  scene.add(bars); inTheWay.push(bars);

  const shade = softSpot(2.3, 5.4, 0.5);
  shade.position.set((X0 + X1) / 2, 0.005, -1);
  course.add(shade);
  scene.add(course);
  /** Height of the ground in the park. */
  const floorAt = ({ x, z }) => {
    if (!course.visible || x < X0 || x > X1) return 0;
    const f = floors.find(([z0, z1]) => z >= z0 && z <= z1);
    return f ? f[2] + (f[3] - f[2]) * (z - f[0]) / (f[1] - f[0]) : 0;
  };

  const solids = [stool, ...benches, bars].map((o) => new Solid(o)), box = new Solid(parcel, { cell: 0.03 });

  const all = { seats: [...seats], obstacles: [...obstacles] };
  const gone = (p) => inTheWay.some((o) => Math.hypot(o.position.x - p.x, o.position.z - p.z) < 1);
  return {
    seats, obstacles, radius: ROAD - 0.4, photo, floorAt, parcel, solids, box, bars, benches, stool,
    yard(on, size = 1) {
      const k = Math.max(1, size); // the sky moves back for tall buildings
      photo.scale.setScalar(k);
      photo.position.y = 2.2 * k - 0.08;
      court.visible = on;
      course.visible = !on;
      for (const o of inTheWay) o.visible = !on;
      seats.splice(0, seats.length, ...all.seats.filter((s) => !on || !gone(s.position)));
      obstacles.splice(0, obstacles.length, ...all.obstacles.filter((o) => !on || !gone(o)));
    },
  };
}

/** Weathered concrete slabs: a 4 m tile, repeated. */
function paving() {
  const size = 1024, slabs = 8, t = size / slabs;
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d');
  let s = 3;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < slabs; i++) for (let j = 0; j < slabs; j++) {
    g.fillStyle = `hsl(${32 + rnd() * 8} ${6 + rnd() * 5}% ${49 + rnd() * 9}%)`;
    g.fillRect(i * t, j * t, t, t);
  }
  for (let i = 0; i < 90; i++) { // damp and dirt, wrapped so that the tile repeats
    const x = rnd() * size, y = rnd() * size, r = 30 + rnd() * 130, a = 0.02 + rnd() * 0.05;
    for (const dx of [-size, 0, size]) for (const dy of [-size, 0, size]) {
      const f = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r);
      f.addColorStop(0, `rgba(48,42,34,${a})`);
      f.addColorStop(1, 'rgba(48,42,34,0)');
      g.fillStyle = f;
      g.fillRect(x + dx - r, y + dy - r, 2 * r, 2 * r);
    }
  }
  const im = g.getImageData(0, 0, size, size);
  for (let i = 0; i < size * size; i++) { // sand grain
    const k = 1 + (rnd() + rnd() - 1) * 0.16 - (rnd() < 0.012 ? 0.25 : 0);
    for (let n = 0; n < 3; n++) im.data[i * 4 + n] *= k;
  }
  g.putImageData(im, 0, 0);
  for (const [w, colour] of [[7, 'rgba(60,53,43,.18)'], [3, 'rgba(45,40,33,.75)']]) {
    g.strokeStyle = colour;
    g.lineWidth = w;
    for (let i = 0; i <= slabs; i++) {
      g.beginPath(); g.moveTo(i * t, 0); g.lineTo(i * t, size); g.moveTo(0, i * t); g.lineTo(size, i * t); g.stroke();
    }
  }
  const map = new THREE.CanvasTexture(c);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.repeat.setScalar(22 / 4);
  map.anisotropy = 16;
  return new THREE.MeshStandardMaterial({ map, bumpMap: map, bumpScale: 1.2, roughness: 0.88 });
}

/** Asphalt for the ring: the texture runs over x and z, the lane marks are drawn in the shader. */
function asphalt() {
  const n = 512;
  const c = document.createElement('canvas');
  c.width = c.height = n;
  const g = c.getContext('2d');
  const im = g.createImageData(n, n);
  let s = 11;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < n * n; i++) {
    const v = 92 + (rnd() + rnd() - 1) * 34 + (rnd() < 0.03 ? 28 : 0);
    im.data.set([v, v * 0.985, v * 0.96, 255], i * 4);
  }
  g.putImageData(im, 0, 0);
  const map = new THREE.CanvasTexture(c);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.repeat.setScalar(26);
  map.anisotropy = 16;
  const m = new THREE.MeshStandardMaterial({ map, roughness: 0.95 });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRoad;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRoad = position.xz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vRoad;').replace('#include <map_fragment>', `#include <map_fragment>
      float r = length(vRoad), w = fwidth(r) + 0.005, a = atan(vRoad.y, vRoad.x) / 6.2832 * 36.0;
      float middle = (1.0 - smoothstep(0.06, 0.06 + w, abs(r - 17.5))) * step(0.5, fract(a));
      float edge = 1.0 - smoothstep(0.05, 0.05 + w, min(abs(r - 11.45), abs(r - 23.55)));
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.75, 0.74, 0.7), max(middle, edge) * 0.8);`);
  };
  return m;
}
