import * as THREE from 'three';

/** A small park square. Returns seats to sit on and round obstacles to walk around. */
export function buildWorld(scene, seatHeight) {
  const seats = [];
  const obstacles = [];
  const mat = (color, roughness = 0.9) => new THREE.MeshStandardMaterial({ color, roughness });
  const add = (geo, material, x, y, z, parent = scene) => {
    const m = new THREE.Mesh(geo, material);
    m.position.set(x, y, z);
    m.castShadow = m.receiveShadow = true;
    parent.add(m);
    return m;
  };

  scene.background = new THREE.Color('#c9d6dc');
  scene.fog = new THREE.Fog('#c9d6dc', 22, 60);

  const grass = add(new THREE.CircleGeometry(70, 48).rotateX(-Math.PI / 2), mat('#7f9463', 1), 0, -0.03, 0);
  grass.castShadow = false;
  const plaza = add(new THREE.CylinderGeometry(11, 11, 0.06, 72), [mat('#a59c8c'), paving(), mat('#a59c8c')], 0, -0.03, 0);
  plaza.castShadow = false;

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
  stool.position.set(1.9, 0, 0.6);
  scene.add(stool);
  seats.push({ position: stool.position.clone(), heading: 0 });
  obstacles.push({ x: 1.9, z: 0.6, r: 0.2 });

  // benches facing the middle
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
    b.position.set(Math.sin(a) * 8.2, 0, Math.cos(a) * 8.2);
    b.rotation.y = a + Math.PI;
    scene.add(b);
    b.updateMatrixWorld();
    for (const x of [-0.42, 0.42]) seats.push({ position: b.localToWorld(new THREE.Vector3(x, 0, 0)), heading: b.rotation.y });
    for (const x of [-0.6, 0, 0.6]) {
      const p = b.localToWorld(new THREE.Vector3(x, 0, -0.05));
      obstacles.push({ x: p.x, z: p.z, r: 0.27 });
    }
  }

  // trees around the square; fixed seed so the park always looks the same
  let s = 7;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const leaves = [mat('#5c7a45', 1), mat('#6c8a4c', 1), mat('#4d6b41', 1)];
  const bark = mat('#6a5442', 1);
  const crown = new THREE.IcosahedronGeometry(1, 2);
  for (let i = 0; i < 30; i++) {
    const a = (i / 30) * Math.PI * 2 + rnd() * 0.15;
    const d = 13.5 + rnd() * 14;
    const h = 1.7 + rnd() * 0.9;
    const x = Math.sin(a) * d, z = Math.cos(a) * d;
    add(new THREE.CylinderGeometry(0.1, 0.17, h, 8), bark, x, h / 2, z);
    for (let k = 0; k < 4; k++) {
      const c = add(crown, leaves[(i + k) % 3], x + (rnd() - 0.5) * 1.3, h + 0.5 + rnd() * 1.1, z + (rnd() - 0.5) * 1.3);
      c.scale.setScalar(0.8 + rnd() * 0.5);
      c.rotation.set(rnd() * 3, rnd() * 3, 0);
    }
  }
  return { seats, obstacles, radius: 10.6 };
}

function paving() {
  const c = document.createElement('canvas');
  c.width = c.height = 1024;
  const g = c.getContext('2d');
  let s = 3;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const n = 22;
  const t = 1024 / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    g.fillStyle = `hsl(${36 + rnd() * 6} ${9 + rnd() * 4}% ${66 + rnd() * 6}%)`;
    g.fillRect(i * t, j * t, t, t);
  }
  g.strokeStyle = 'rgba(70,62,50,.35)';
  g.lineWidth = 1.6;
  for (let i = 0; i <= n; i++) {
    g.beginPath(); g.moveTo(i * t, 0); g.lineTo(i * t, 1024); g.moveTo(0, i * t); g.lineTo(1024, i * t); g.stroke();
  }
  const map = new THREE.CanvasTexture(c);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 8;
  return new THREE.MeshStandardMaterial({ map, roughness: 0.95 });
}
