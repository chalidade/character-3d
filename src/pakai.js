// The whole library behind one <script>, for pages that may load scripts but may not fetch files, such as the preview of
// Claude on the web. Models come as scripts too: each one hands over its bytes with `Character3D.terima(id, text)`.
// tools/paket.mjs bundles this with three.js into web/pakai.js and writes the npm packages that hold the models.
import * as THREE from 'three';
import { Building } from './building.js';
import { Character } from './character.js';
import { Furniture } from './furniture.js';
import { restore } from './susun.js';
import { Vehicle } from './vehicle.js';

/* global DAFTAR, VERSI */
const KELAS = [Character, Vehicle, Building, Furniture]; // DAFTAR: id -> [class, package, 1 if the movements are borrowed]
const CDN = ['https://cdn.jsdelivr.net/npm/', 'https://unpkg.com/'];
const GERAK = '_gerak'; // the first character without his body: lends his movements
const bytes = {}, waiting = {}, people = {};

/** Called by the script of a model. */
export function terima(id, text) { bytes[id] = text; }

const script = (src) => new Promise((done, fail) => {
  const s = document.createElement('script');
  s.src = src; s.onload = () => { s.remove(); done(); }; s.onerror = () => { s.remove(); fail(); };
  document.head.append(s);
});

async function glb(id, pack) {
  for (const host of pack ? CDN : []) {
    if (bytes[id]) break;
    await (waiting[id] ??= script(`${host}${pack}@${VERSI}/aset/${id}.js`)).catch(() => {});
    delete waiting[id];
  }
  if (!bytes[id] && !pack) throw new Error(`File "${id}" belum ada di dalam halaman. Rakit dulu dengan tools/satu-halaman.mjs.`);
  if (!bytes[id]) throw new Error(`Aset "${id}" tidak bisa dimuat. Pratinjau ini mungkin memblokir cdn.jsdelivr.net dan unpkg.com; pakai cara "satu halaman" di docs/claude-web.md.`);
  const raw = Uint8Array.from(atob(bytes[id]), (c) => c.charCodeAt(0));
  return restore(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}

const lender = () => people[GERAK] ??= glb(GERAK, 'character-3d').then((b) => Character.load(b));

/**
 * Load an asset by its id in katalog.json and give back its `Character`, `Vehicle`, `Building` or `Furniture`.
 * A character of your own, such as './budi.glb', works in a page put together by tools/satu-halaman.mjs or from a ZIP of tools/zip.mjs:
 * a person on the library's skeleton, who borrows the movements.
 */
export async function muat(id) {
  if (/\.glb$/i.test(id) || (bytes[id] && !Object.hasOwn(DAFTAR, id))) return Character.load(await glb(id, ''), { clips: await lender() });
  const row = Object.hasOwn(DAFTAR, id) && DAFTAR[id];
  if (!row) {
    const near = cari(id.split('-')[0]).slice(0, 8);
    throw new Error(`Tidak ada aset "${id}".${near.length ? ` Yang mirip: ${near.join(', ')}` : ''}`);
  }
  const [kind, pack, borrows] = row;
  const clips = borrows ? await lender() : undefined;
  return KELAS[kind].load(await glb(id, pack), { clips });
}

/** Ids that contain a word. */
export const cari = (word = '') => Object.keys(DAFTAR).filter((id) => id.includes(word.toLowerCase()));

const el = (style, text = '') => Object.assign(document.createElement('div'), { style: `position:fixed;z-index:5;font:14px system-ui,sans-serif;${style}`, textContent: text });

/**
 * A lit stage that fills the page: sky, sun with shadows, ground, and a loop.
 * `setiap(fn)` runs every frame with the seconds since the last one; `mainkan(orang)` lets the player steer someone.
 */
export function panggung({ langit = '#a9d4f5', tanah = '#8f9a7a', kredit = true } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1.1;
  renderer.domElement.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;touch-action:none';
  document.body.style.margin = 0;
  document.body.append(renderer.domElement);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(45, 1, 0.1, 400);
  scene.background = new THREE.Color(langit);
  scene.fog = new THREE.Fog(langit, 40, 160);
  const around = new THREE.Scene(); // what shiny things reflect
  around.add(new THREE.HemisphereLight('#ffffff', tanah, 3), new THREE.Mesh(new THREE.SphereGeometry(50, 16, 8), new THREE.MeshStandardMaterial({ color: '#dfe9f2', side: THREE.BackSide, roughness: 1 })));
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(around).texture;
  pm.dispose();
  const sun = new THREE.DirectionalLight('#fff0e0', 2.6);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, far: 60 });
  sun.shadow.normalBias = 0.03;
  scene.add(sun, sun.target);
  const ground = new THREE.Mesh(new THREE.CircleGeometry(200, 48), new THREE.MeshStandardMaterial({ color: tanah, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  scene.add(ground);
  const fit = () => { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / Math.max(innerHeight, 1); camera.updateProjectionMatrix(); };
  addEventListener('resize', fit); fit();
  camera.position.set(0, 1.9, 6);
  camera.lookAt(0, 1, 0);

  const jobs = [], focus = new THREE.Vector3();
  let last;
  renderer.setAnimationLoop((now) => {
    const dt = Math.min((now - (last ?? now)) / 1000, 0.05); last = now;
    for (const job of jobs) job(dt);
    sun.target.position.copy(focus); sun.position.copy(focus).add({ x: 9, y: 16, z: 11 });
    renderer.render(scene, camera);
  });
  if (kredit) { // the licence asks for it; `kredit: false` only if the page shows it somewhere else
    const a = Object.assign(document.createElement('a'), { href: 'https://github.com/chalidade/character-3d', target: '_blank', rel: 'noopener', textContent: 'Aset 3D oleh chalidade', style: 'color:inherit' });
    const box = el('left:10px;bottom:8px;font-size:12px;color:#fff;text-shadow:0 1px 3px #000'); box.append(a); document.body.append(box);
  }

  /** Arrow keys or WASD, Shift to run, Space to jump, drag to look around; on a touch screen the left half steers. */
  function mainkan(who, { jarak = 5, halangan = [] } = {}) {
    const keys = new Set(), stick = { id: null, x: 0, y: 0, dx: 0, dy: 0 }, ring = el('width:110px;height:110px;margin:-55px;border-radius:50%;background:#fff3;border:2px solid #fff8;pointer-events:none;display:none');
    document.body.append(ring);
    let yaw = 0, pitch = 0.22, drag = null;
    const typing = (e) => /INPUT|TEXTAREA|SELECT/.test(e.target.tagName);
    addEventListener('keydown', (e) => { if (typing(e)) return; if (/^(Arrow|Space)/.test(e.code)) e.preventDefault(); if (e.code === 'Space' && !e.repeat) who.jump(); keys.add(e.code); });
    addEventListener('keyup', (e) => keys.delete(e.code));
    addEventListener('blur', () => keys.clear());
    const view = renderer.domElement;
    view.addEventListener('pointerdown', (e) => {
      window.focus(); view.setPointerCapture(e.pointerId);
      if (e.pointerType === 'touch' && e.clientX < innerWidth / 2 && stick.id === null) { Object.assign(stick, { id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, dy: 0 }); Object.assign(ring.style, { display: 'block', left: `${e.clientX}px`, top: `${e.clientY}px` }); } else drag = e.pointerId;
    });
    view.addEventListener('pointermove', (e) => {
      if (e.pointerId === stick.id) { stick.dx = (e.clientX - stick.x) / 55; stick.dy = (e.clientY - stick.y) / 55; } else if (e.pointerId === drag) { yaw -= e.movementX * 0.006; pitch = THREE.MathUtils.clamp(pitch + e.movementY * 0.004, 0.02, 1.2); }
    });
    const up = (e) => { if (e.pointerId === stick.id) { Object.assign(stick, { id: null, dx: 0, dy: 0 }); ring.style.display = 'none'; } if (e.pointerId === drag) drag = null; };
    view.addEventListener('pointerup', up); view.addEventListener('pointercancel', up);
    const on = (...c) => Number(c.some((k) => keys.has(k))), at = new THREE.Vector3();
    jobs.push((dt) => {
      let x = on('KeyD', 'ArrowRight') - on('KeyA', 'ArrowLeft') + stick.dx, z = on('KeyS', 'ArrowDown') - on('KeyW', 'ArrowUp') + stick.dy;
      const push = Math.hypot(x, z);
      if (push < 0.15) x = z = 0;
      const s = Math.sin(yaw), c = Math.cos(yaw);
      who.move(x * c + z * s, z * c - x * s, Boolean(on('ShiftLeft', 'ShiftRight')) || (stick.id !== null && push > 1.1));
      who.update(dt);
      for (const thing of halangan) thing.keepOut?.(who.position, 0.3);
      focus.copy(who.position);
      at.copy(who.position); at.y += (who.height ?? 1.5) * 0.85;
      camera.position.set(at.x + Math.sin(yaw) * Math.cos(pitch) * jarak, at.y + Math.sin(pitch) * jarak, at.z + Math.cos(yaw) * Math.cos(pitch) * jarak);
      camera.lookAt(at);
    });
  }

  /** Look at one thing: the camera goes round it until someone drags, and keeps all of it in the picture. */
  function lihat(thing) {
    const box = new THREE.Box3().setFromObject(thing.object ?? thing), middle = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3()).length() / 2;
    let yaw = 0.6, pitch = 0.18, drag = false;
    const view = renderer.domElement;
    view.addEventListener('pointerdown', (e) => { drag = true; view.setPointerCapture(e.pointerId); });
    view.addEventListener('pointermove', (e) => { if (drag) { yaw -= e.movementX * 0.006; pitch = THREE.MathUtils.clamp(pitch + e.movementY * 0.004, 0.02, 1.2); } });
    for (const name of ['pointerup', 'pointercancel']) view.addEventListener(name, () => { drag = false; });
    jobs.push((dt) => {
      if (!drag) yaw += dt * 0.25;
      const far = size / Math.sin(THREE.MathUtils.degToRad(camera.fov / 2)) / Math.min(camera.aspect, 1);
      focus.set(middle.x, 0, middle.z);
      camera.position.set(middle.x + Math.sin(yaw) * Math.cos(pitch) * far, Math.max(middle.y + Math.sin(pitch) * far, 0.3), middle.z + Math.cos(yaw) * Math.cos(pitch) * far);
      camera.lookAt(middle);
    });
  }
  return { scene, camera, renderer, sun, ground, setiap: (fn) => { jobs.push(fn); }, mainkan, lihat };
}

export { Building, Character, Furniture, THREE, Vehicle };
