import * as THREE from 'three';
import { UltraHDRLoader } from 'three/addons/loaders/UltraHDRLoader.js';
import { Character } from '../src/character.js';
import { SUN, buildWorld, softSpot } from './world.js';

const $ = (s) => document.querySelector(s);
const LABEL = { Idle: 'Diam', Walk: 'Jalan', Run: 'Lari', Spin: 'Berputar', Jump: 'Lompat', Wave: 'Melambai', Dance: 'Joget',
  SitDown: 'Mau duduk', SitIdle: 'Duduk', StandUp: 'Berdiri' };

const CAST = { pemuda: '../assets/character.glb', ranger: '../assets/penjaga-safari.glb' };

const canvas = $('#view');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, 1, 0.05, 200);
scene.environmentIntensity = 1.25;
const sun = new THREE.DirectionalLight('#fff0e0', 2.2);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { near: 1, far: 24 });
sun.shadow.normalBias = 0.012;
sun.shadow.radius = 3;
scene.add(sun, sun.target);

function resize() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  camera.fov = camera.aspect < 0.8 ? 50 : 38;
  camera.updateProjectionMatrix();
}
addEventListener('resize', resize);
resize();

const loadSky = (buffer) => new Promise((done, fail) => {
  const loader = new UltraHDRLoader();
  const t = new THREE.DataTexture();
  loader.parse(buffer, (d) => {
    Object.assign(t, { image: { data: d.data, width: d.width, height: d.height }, type: d.type, format: d.format,
      mapping: THREE.EquirectangularReflectionMapping, colorSpace: THREE.LinearSRGBColorSpace,
      minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, flipY: true, needsUpdate: true });
    done(t);
  }, fail);
});

/** The sky as a light source: small, without the sun (that is a lamp here) and less golden than the photo. */
function skyLight({ image }) {
  const w = 512, h = 256, step = image.width / w;
  const data = new Float32Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const rgb = [0, 0, 0];
    for (const [dx, dy] of [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]]) {
      const i = ((Math.floor((y + dy) * step)) * image.width + Math.floor((x + dx) * step)) * 4;
      for (let k = 0; k < 3; k++) rgb[k] += Math.min(THREE.DataUtils.fromHalfFloat(image.data[i + k]), 6) / 4;
    }
    const grey = rgb[0] * 0.3 + rgb[1] * 0.6 + rgb[2] * 0.1;
    for (let k = 0; k < 3; k++) data[(y * w + x) * 4 + k] = grey + (rgb[k] - grey) * 0.32;
    data[(y * w + x) * 4 + 3] = 1;
  }
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat, THREE.FloatType);
  Object.assign(t, { mapping: THREE.EquirectangularReflectionMapping, colorSpace: THREE.LinearSRGBColorSpace,
    minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, flipY: true, needsUpdate: true });
  return t;
}

async function start() {
  // a single-file build embeds the model and the sky in the page; otherwise fetch them
  const bytes = async (id, url) => {
    const inline = document.getElementById(id);
    return inline ? Uint8Array.from(atob(inline.textContent.trim()), (c) => c.charCodeAt(0)).buffer
      : (await fetch(new URL(url, import.meta.url))).arrayBuffer();
  };
  const load = (who) => bytes(who, CAST[who]).then((b) => Character.load(b));
  const wanted = location.hash.slice(1);
  let who = wanted in CAST ? wanted : 'pemuda';
  let [hero, sky] = await Promise.all([load(who), bytes('sky', './park.hdr.jpg').then(loadSky)]);
  const cast = { [who]: hero };
  scene.add(hero.object);
  scene.environment = skyLight(sky);
  const world = buildWorld(scene, hero.info.SitIdle.seat, sky);
  const feet = softSpot(0.62, 0.5, 0.75); // the sky's own shadow under him
  scene.add(feet);

  // --- input ---------------------------------------------------------------
  const keys = new Set();
  const stick = { x: 0, y: 0 };
  const cam = { yaw: 0.3, pitch: 0.1, dist: 3.9, look: new THREE.Vector3(0, 1.05, 0) };
  let runLock = false;

  const nearestSeat = () => world.seats.reduce((a, b) =>
    (a.position.distanceTo(hero.position) < b.position.distanceTo(hero.position) ? a : b));
  const act = {
    sit: () => (hero.state === 'sitting' ? hero.stand() : hero.sit(nearestSeat())),
    jump: () => hero.jump(),
    spin: () => hero.spin(),
    wave: () => hero.wave(),
    dance: () => hero.dance(),
    run: () => {
      runLock = !runLock;
      $('[data-do=run]').setAttribute('aria-pressed', runLock);
    },
  };
  const setFace = (name) => {
    const next = hero.expression === name ? null : name; // pressing it again goes back to normal
    hero.express(next);
    for (const b of document.querySelectorAll('[data-face]')) b.setAttribute('aria-pressed', b.dataset.face === next);
  };
  let faceCam = false;
  const lookAtFace = (on = !faceCam) => {
    if (on === faceCam) return;
    faceCam = on;
    $('[data-look]').setAttribute('aria-pressed', on);
    if (on) { cam.yaw = hero.heading + 0.25; cam.pitch = 0.02; cam.dist = 0.95; } else { cam.pitch = 0.1; cam.dist = 3.9; }
  };
  act.face = () => lookAtFace();
  act.talk = () => hero.talk(4);
  for (const f of ['happy', 'sad', 'angry', 'surprised']) act[f] = () => setFace(f);
  $('#faces').addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    act[b.dataset.face ?? ('look' in b.dataset ? 'face' : 'talk')]();
    b.blur();
  });
  const bind = { KeyE: 'sit', Space: 'jump', KeyQ: 'spin', Digit1: 'wave', Digit2: 'dance',
    KeyF: 'face', Digit3: 'happy', Digit4: 'sad', Digit5: 'angry', Digit6: 'surprised', Digit7: 'talk' };
  addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (/^Arrow|^Space$/.test(e.code)) e.preventDefault();
    if (!e.repeat && bind[e.code]) act[bind[e.code]]();
    keys.add(e.code);
  });
  addEventListener('keyup', (e) => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());
  $('#actions').addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    act[b.dataset.do]();
    b.blur(); // so the space bar keeps meaning "jump"
  });

  const touch = matchMedia('(pointer: coarse)').matches;
  document.body.classList.toggle('touch', touch);
  $('#help').textContent = touch
    ? 'Geser lingkaran untuk jalan. Geser layar untuk memutar kamera.'
    : 'W A S D atau panah untuk jalan. Seret mouse untuk memutar kamera, scroll untuk zoom.';

  const pad = $('#stick');
  const setStick = (e) => {
    const r = pad.getBoundingClientRect();
    let x = (e.clientX - r.left) / r.width * 2 - 1, y = (e.clientY - r.top) / r.height * 2 - 1;
    const l = Math.max(Math.hypot(x, y), 1);
    stick.x = x / l; stick.y = y / l;
    $('#knob').style.transform = `translate(${stick.x * 38}px, ${stick.y * 38}px)`;
  };
  const freeStick = () => { stick.x = stick.y = 0; $('#knob').style.transform = ''; };
  pad.addEventListener('pointerdown', (e) => { pad.setPointerCapture(e.pointerId); setStick(e); });
  pad.addEventListener('pointermove', (e) => pad.hasPointerCapture(e.pointerId) && setStick(e));
  pad.addEventListener('pointerup', freeStick);
  pad.addEventListener('pointercancel', freeStick);

  const fingers = new Map();
  let pinch = 0;
  canvas.addEventListener('pointerdown', (e) => { canvas.setPointerCapture(e.pointerId); fingers.set(e.pointerId, e); pinch = 0; });
  canvas.addEventListener('pointermove', (e) => {
    const old = fingers.get(e.pointerId);
    if (!old) return;
    fingers.set(e.pointerId, e);
    if (fingers.size === 2) {
      const [a, b] = [...fingers.values()];
      const d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
      if (pinch) zoom(pinch / d);
      pinch = d;
      return;
    }
    cam.yaw -= (e.clientX - old.clientX) * 0.006;
    cam.pitch = THREE.MathUtils.clamp(cam.pitch + (e.clientY - old.clientY) * 0.005, -0.12, 1.2);
  });
  const lift = (e) => { fingers.delete(e.pointerId); pinch = 0; };
  canvas.addEventListener('pointerup', lift);
  canvas.addEventListener('pointercancel', lift);
  const zoom = (k) => { cam.dist = THREE.MathUtils.clamp(cam.dist * k, 0.9, 9); };
  canvas.addEventListener('wheel', (e) => { e.preventDefault(); zoom(Math.exp(e.deltaY * 0.001)); }, { passive: false });

  const showActivity = (e) => {
    $('#status').textContent = LABEL[e.activity];
    $('[data-do=sit]').firstChild.textContent = e.activity === 'SitIdle' ? 'Berdiri ' : 'Duduk ';
  };
  hero.addEventListener('activity', showActivity);

  // --- who is on stage -----------------------------------------------------
  const pick = $('#cast');
  const markCast = () => { for (const b of pick.children) b.setAttribute('aria-pressed', b.dataset.who === who); };
  async function swap(name) {
    if (name === who || pick.inert) return;
    pick.inert = true; // one change at a time
    $('#status').textContent = 'Memuat…';
    try {
      const next = cast[name] ??= await load(name);
      if (hero.state !== 'free' && hero.state !== 'action') next.position.set(0, 0, 1.5); // the old one was on a bench
      else next.position.copy(hero.position);
      next.heading = hero.heading;
      hero.removeEventListener('activity', showActivity);
      scene.remove(hero.object);
      hero.express(null);
      hero.move(0, 1); // whatever he was doing, he is on his feet when he comes back
      for (let i = 0; i < 100 && hero.state !== 'free'; i++) hero.update(0.1);
      hero.move(0, 0);
      hero = next; who = name;
      hero.addEventListener('activity', showActivity);
      scene.add(hero.object);
      setFace(hero.expression); // clears the pressed face button
      window.demo.hero = hero;
    } catch (e) {
      console.error(e);
    }
    showActivity(hero);
    markCast();
    pick.inert = false;
  }
  pick.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (b) { swap(b.dataset.who); b.blur(); }
  });
  markCast();

  // --- loop ----------------------------------------------------------------
  const down = (...c) => (c.some((k) => keys.has(k)) ? 1 : 0);
  function step(dt) {
    const x = down('KeyD', 'ArrowRight') - down('KeyA', 'ArrowLeft') + stick.x;
    const y = down('KeyS', 'ArrowDown') - down('KeyW', 'ArrowUp') + stick.y;
    const c = Math.cos(cam.yaw), s = Math.sin(cam.yaw);
    hero.move(x * c + y * s, y * c - x * s, runLock || down('ShiftLeft', 'ShiftRight') === 1);
    hero.update(dt);
    if (hero.speed > 0.3 && faceCam) lookAtFace(false); // step back when he walks off

    // keep him on the square and out of the furniture
    const p = hero.position;
    if (hero.state === 'free' || hero.state === 'action') {
      for (const o of world.obstacles) {
        const dx = p.x - o.x, dz = p.z - o.z, d = Math.hypot(dx, dz), min = o.r + 0.24;
        if (d < min && d > 1e-5) { p.x += dx / d * (min - d); p.z += dz / d * (min - d); }
      }
    }
    const r = Math.hypot(p.x, p.z);
    if (r > world.radius) { p.x *= world.radius / r; p.z *= world.radius / r; }

    const h = THREE.MathUtils.lerp(1.05, 1.57, THREE.MathUtils.smoothstep(2.6 - cam.dist, 0, 1.4)) - (hero.state === 'sitting' ? (cam.dist < 2 ? 0.42 : 0.3) : 0);
    cam.look.lerp(new THREE.Vector3(p.x, h, p.z).addScaledVector(
      new THREE.Vector3(Math.sin(hero.heading), 0, Math.cos(hero.heading)), hero.state === 'sitting' ? hero.info.SitIdle.back : 0), 1 - Math.exp(-8 * dt));
    camera.position.set(Math.sin(cam.yaw) * Math.cos(cam.pitch), Math.sin(cam.pitch), Math.cos(cam.yaw) * Math.cos(cam.pitch))
      .multiplyScalar(cam.dist).add(cam.look);
    camera.position.y = Math.max(camera.position.y, 0.15);
    camera.lookAt(cam.look);
    sun.target.position.copy(p);
    sun.position.copy(p).addScaledVector(SUN, 12);
    const reach = THREE.MathUtils.clamp(cam.dist * 0.9, 1.25, 5); // spend the shadow map on what is in view
    const box = sun.shadow.camera;
    if (Math.abs(box.right - reach) > 0.05) {
      Object.assign(box, { left: -reach, right: reach, top: reach, bottom: -reach });
      box.updateProjectionMatrix();
    }
    feet.position.set(p.x, 0.006, p.z);
  }
  const draw = () => renderer.render(scene, camera);
  let last = performance.now();
  const frame = (now) => { step(Math.min((now - last) / 1000, 0.1)); last = now; draw(); };
  renderer.setAnimationLoop(frame);
  $('#load').hidden = true;
  window.demo = { hero, swap, cam, world, step, draw, renderer, frame }; // handy in the console and for tests
}

start().catch((e) => {
  console.error(e);
  $('#load').hidden = false;
  $('#load').textContent = 'Karakter gagal dimuat. Coba muat ulang halaman, atau pakai browser yang mendukung WebGL.';
});
