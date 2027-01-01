import * as THREE from 'three';
import { UltraHDRLoader } from 'three/addons/loaders/UltraHDRLoader.js';
import { Character, EXPRESSIONS } from '../src/character.js';
import { Motion } from '../src/motion.js';
import { Fur } from '../src/fur.js';
import { denser } from '../src/skin.js';
import { Sway } from '../src/sway.js';
import { Spar } from './lawan.js';
import { LEVELS, STYLES } from '../src/brain.js';
import { GoldenHour } from './emas.js';
import { Vehicle } from '../src/vehicle.js';
import { Building } from '../src/building.js';
import { buildArena, START } from './arena.js';
import { Solid } from '../src/solid.js';
import { Horeg } from './horeg.js';
import { Sirene } from './sirene.js';
import { Furniture } from '../src/furniture.js';
import { Pustaka, gambar } from './pustaka.js';
import { JENIS, KATALOG } from './katalog.js';
import { bytes, model } from './pak.js';
import { Bedah, MODE } from './bedah.js';
import { SUN, buildWorld, softSpot } from './world.js';

const $ = (s) => document.querySelector(s);
const LABEL = { Idle: 'Diam', Walk: 'Jalan', Run: 'Lari', Spin: 'Berputar', Jump: 'Lompat', Wave: 'Melambai', Dance: 'Joget',
  SitDown: 'Mau duduk', SitIdle: 'Duduk', StandUp: 'Berdiri',
  Punch: 'Memukul', Kick: 'Menendang', HitReact: 'Kena pukul', Fall: 'Jatuh', Lying: 'Terbaring', GetUp: 'Bangun', HandsUp: 'Angkat tangan', Float: 'Melayang', Stretch: 'Meregang', Eat: 'Makan', Crow: 'Berkokok', Scold: 'Marah-marah', Cheer: 'Angkat ijazah', Salute: 'Hormat', Direct: 'Mengatur parkir', Phone: 'Menelepon', Count: 'Menghitung uang', Offer: 'Mempersilakan', Greet: 'Memberi salam', Selfie: 'Foto selfie', Peace: 'Pose dua jari', Sweep: 'Menyapu', Hoe: 'Mencangkul', Smoke: 'Merokok', Crawl: 'Merangkak', SitFloor: 'Duduk di lantai',
  RideScooter: 'Naik motor', RideTrail: 'Naik motor', Pedal: 'Mengayuh', Drive: 'Menyetir' };

const TYPE = { karakter: Character, baju: Character, hantu: Character, hewan: Character, kendaraan: Vehicle, bangunan: Building, perabot: Furniture, lapak: Furniture, properti: Furniture, perintilan: Furniture };
const CLIP = { sit: 'SitDown', jump: 'Jump', wave: 'Wave', dance: 'Dance', punch: 'Punch', kick: 'Kick', hit: 'HitReact', fall: 'Fall', hands: 'HandsUp', float: 'Float', stretch: 'Stretch', eat: 'Eat', crow: 'Crow',
  scold: 'Scold', cheer: 'Cheer', salute: 'Salute', direct: 'Direct', phone: 'Phone', count: 'Count', offer: 'Offer', greet: 'Greet', selfie: 'Selfie', peace: 'Peace', sweep: 'Sweep', hoe: 'Hoe', smoke: 'Smoke', crawl: 'Crawl', floor: 'SitFloor' }; // what a button needs from the model

const item = (id) => KATALOG.find((k) => k.id === id);

const canvas = $('#view');
const wanted = location.hash.slice(1).split('+').map(item).filter(Boolean);
const first = wanted.find((k) => TYPE[k.jenis] === Character)?.id ?? (matchMedia('(pointer: coarse)').matches ? 'pemuda' : 'pemuda-detail'); // the close-up copy is 15 MB in all: phones get it only when asked
// the library is there at once; what is pressed before the first person has arrived waits for him
let ready = null, waiting = null;
const later = (what) => () => { if (ready) ready[what](); else { waiting = [what]; lib.say(`Sebentar, ${item(first).nama} masih dimuat`); } };
const lib = new Pustaka({ pick: (id) => { if (ready) ready.choose(id); else { waiting = ['choose', id]; lib.progress(id); lib.say(`Sebentar, menyiapkan ${item(id).nama}`); } }, close: later('close') });
const title = (id) => { $('#name').textContent = item(id).nama; $('#hero').textContent = item(id).nama.replace(' versi detail', ''); gambar($('#face'), id); gambar($('#poster'), id); };
title(first);
lib.mark([first, 'taman']);
if (!wanted.length) { $('#gallery').hidden = false; $('#load').hidden = true; }
const failed = (e) => {
  console.error(e);
  $('#gallery').hidden = true;
  $('#load').hidden = false;
  $('#load').textContent = 'Karakter gagal dimuat. Coba muat ulang halaman, atau pakai browser yang mendukung WebGL.';
};

let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); } catch (e) { failed(e); throw e; }
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, 1, 0.05, 900);
scene.environmentIntensity = 1.25;
const sun = new THREE.DirectionalLight('#fff0e0', 2.2);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { near: 1, far: 70 });
sun.shadow.normalBias = 0.012;
sun.shadow.radius = 3;
scene.add(sun, sun.target);

function resize() {
  const shown = !$('#gallery').hidden, box = shown ? $('#win') : document.documentElement; // in the library the 3D world is a window at the top
  const w = box.clientWidth, h = box.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  // what covers a part of the picture pushes him to the middle of the rest
  const sheet = !shown && document.body.classList.contains('sheet') && $('#dock').getBoundingClientRect(), side = sheet && sheet.height > h * 0.9;
  if (shown) camera.setViewOffset(w, h, -w * 0.27, 0, w, h); // the words have the left of the tile
  else if (sheet) camera.setViewOffset(w, h, side ? sheet.width / 2 : 0, side ? 0 : sheet.height / 2, w, h);
  else camera.clearViewOffset();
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
function skyLight({ image }, warmth = 0.32, tint = [1, 1, 1]) {
  const w = 512, h = 256, step = image.width / w;
  const data = new Float32Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const rgb = [0, 0, 0];
    for (const [dx, dy] of [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]]) {
      const i = ((Math.floor((y + dy) * step)) * image.width + Math.floor((x + dx) * step)) * 4;
      for (let k = 0; k < 3; k++) rgb[k] += Math.min(THREE.DataUtils.fromHalfFloat(image.data[i + k]), 6) / 4;
    }
    const grey = rgb[0] * 0.3 + rgb[1] * 0.6 + rgb[2] * 0.1;
    for (let k = 0; k < 3; k++) data[(y * w + x) * 4 + k] = (grey + (rgb[k] - grey) * warmth) * tint[k];
    data[(y * w + x) * 4 + 3] = 1;
  }
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat, THREE.FloatType);
  Object.assign(t, { mapping: THREE.EquirectangularReflectionMapping, colorSpace: THREE.LinearSRGBColorSpace,
    minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, flipY: true, needsUpdate: true });
  return t;
}

async function start() {
  const { dataset } = document.documentElement;
  const loaded = {}; // promises, by id
  const load = (id) => loaded[id] ??= model(dataset.assets, item(id).file, (mb, part) => { busy(`Memuat ${item(id).nama}, ${mb.toFixed(1).replace('.', ',')} MB`, part); })
    .then(async (b) => TYPE[item(id).jenis].load(b, item(id).jenis === 'baju' || item(id).gerak || item(id).pinjam ? { clips: await wearer() } : {})).catch((e) => { delete loaded[id]; throw e; });
  let owner; // the wardrobe is Pemuda's: his clothes and his close-up copy come without movements and borrow them from him
  const wearer = () => owner ??= load('pemuda');
  let busy = (text) => { $('#load').textContent = text; if (waiting) lib.say(text); };
  let who = first;
  let [hero, sky] = await Promise.all([load(who), bytes('./park.hdr.jpg').then(loadSky)]);
  scene.add(hero.object);
  scene.environment = skyLight(sky);
  const world = buildWorld(scene, hero.info.SitIdle?.seat ?? 0.45, sky);
  const gold = new GoldenHour({ scene, sun, photo: world.photo, renderer, warm: () => skyLight(sky, 0.5, [1.12, 0.97, 0.82]) });
  const feet = softSpot(0.62, 0.5, 0.75); // the sky's own shadow under him
  scene.add(feet);

  // --- input ---------------------------------------------------------------
  const keys = new Set();
  const stick = { x: 0, y: 0 };
  const cam = { yaw: 0.3, pitch: 0.1, dist: 4.2, look: new THREE.Vector3(0, 1.05, 0) };
  let runLock = false, autoCam = true;
  const follow = { rest: 0, pitch: 0, rise: 0, open: 99, y: 0 }; // rest: seconds since he was last turned by hand
  let car = null; // the vehicle on stage, and its catalogue entry
  let carItem = null;
  let house = null; // the building on stage, and its catalogue entry; none means the park
  let houseItem = null;
  let thing = null; // the piece of furniture on stage, and its catalogue entry
  let thingItem = null;
  const riding = () => hero.state === 'riding';
  const at = new THREE.Vector3();

  const nearestSeat = () => ([thing, house].find((o) => o?.seats.length) ?? world).seats.reduce((a, b) =>
    (a.position.distanceTo(hero.position) < b.position.distanceTo(hero.position) ? a : b));
  const act = {
    sit: () => (hero.state === 'sitting' ? hero.stand() : hero.sit(nearestSeat())),
    jump: () => leap(),
    spin: () => hero.spin(),
    wave: () => hero.wave(),
    dance: () => hero.dance(),
    punch: () => (spar ? spar.press('punch') : hero.punch()),
    kick: () => (spar ? spar.press('kick') : hero.kick()),
    strong_: () => spar?.heavy('punch'), stamp_: () => spar?.heavy('kick'), fist_: () => (chord('KeyU') ? both() : act.punch()), leg_: () => (chord('KeyJ') ? both() : low() ? spar?.press('low') : act.kick()),
    sweep_: () => spar?.press('low'), throw_: () => spar?.press('throw'), dodge: () => spar?.dodge(), guard: () => {},
    level: () => { const l = Object.keys(LEVELS); spar.brain.level = l[(l.indexOf(spar.brain.level) + 1) % l.length]; }, style: () => { const l = Object.keys(STYLES); spar.brain.style = l[(l.indexOf(spar.brain.style) + 1) % l.length]; },
    hit: () => hero.hit(),
    fall: () => (hero.state === 'down' ? hero.getUp() : hero.fall()),
    hands: () => hero.handsUp(hero.state !== 'pose'),
    stretch: () => hero.stretch(),
    eat: () => hero.eat(),
    crow: () => hero.act('Crow'),
    scold: () => hero.act('Scold'), cheer: () => hero.act('Cheer'), salute: () => hero.act('Salute'), direct: () => hero.act('Direct'), phone: () => hero.act('Phone'), count: () => hero.act('Count'), offer: () => hero.act('Offer'), greet: () => hero.act('Greet'), selfie: () => hero.act('Selfie'), peace: () => hero.act('Peace'), sweep: () => hero.act('Sweep'), hoe: () => hero.act('Hoe'), smoke: () => hero.act('Smoke'),
    clothes: () => { if (dressed()) { gallery(true); lib.show('baju'); } },
    use: () => { usable()?.use(); play(); showUse(); },
    float: () => hero.float(!hero.floating),
    crawl: () => hero.crawl(!hero.crawling),
    floor: () => hero.sitFloor(hero.current !== 'SitFloor' || hero.state !== 'pose'),
    ride: () => (riding() ? getOff() : getOn()),
    doors: () => {
      const open = !car.doorsOpen;
      car.doorsOpen = open;
      for (const d of ['DoorFL', 'DoorFR', 'DoorRL', 'DoorRR']) car.door(d, open);
    },
    boot: () => {
      car.bootOpen = !car.bootOpen;
      for (const n of ['Tailgate', 'DoorBL', 'DoorBR']) car.door(n, car.bootOpen);
      for (const n in car.parts) if (/^Rolling[A-C][LR]$/.test(n)) car.door(n, car.bootOpen); // a fire engine opens all its lockers
    },
    carry: () => { // the parcel: walk up to it, or put it down where there is room
      const m = hero.motion;
      if (m.load) { const to = room(); if (to) m.putDown(to); return; }
      if (hero.state === 'free') errand = errand ? null : { left: 14 };
    },
    arena: () => challenge(!race),
    spar: () => sparring(!spar),
    boxes: () => { boxes = !boxes; $('[data-do=boxes]').setAttribute('aria-pressed', boxes); spar?.showBoxes(boxes); },
    autocam: () => { autoCam = !autoCam; $('[data-do=autocam]').setAttribute('aria-pressed', autoCam); },
    golden: () => $('[data-do=golden]').setAttribute('aria-pressed', gold.toggle()),
    fur: () => { furry = !furry; $('[data-do=fur]').setAttribute('aria-pressed', furry); },
    duck: () => lower('duck'), crouch: () => lower('crouch'),
    natural: () => { natural = !natural; $('[data-do=natural]').setAttribute('aria-pressed', natural); lib.say(null); },
    run: () => {
      runLock = !runLock;
      $('[data-do=run]').setAttribute('aria-pressed', runLock);
    },
  };
  function getOn() {
    if (spar) sparring(false);
    if (!car || !hero.ride(car.body, carItem.clip, car.info.seat)) return;
    car.parked = false;
    if (car.doorsOpen) act.doors();
    lookAtFace(false);
    showTab('kendaraan');
    Object.assign(cam, { yaw: car.heading + Math.PI, pitch: car.trailer ? 0.62 : 0.16, dist: far(car) + (car.trailer ? 4 : 0) });
  }
  function getOff() {
    car.speed = car.steer = 0;
    car.parked = true;
    hero.leave(car.info.kind === 'car' ? car.size.x / 2 + 0.45 : 0.8);
    cam.dist = 4.2;
    showTab('gerakan');
  }
  const far = (v) => (2.6 + v.length * 1.05) * (camera.aspect < 0.8 ? 1.3 : 1);
  const setFace = (name) => {
    const next = hero.expression === name ? null : name; // pressing it again goes back to normal
    hero.express(next);
    for (const b of document.querySelectorAll('[data-face]')) b.setAttribute('aria-pressed', b.dataset.face === next);
  };
  const tall = () => hero.height / 1.5; // 1 for a grown-up; the camera comes down to a cat
  /** Height of the floor he walks on. */
  const SIZE = [0.36, 0.26, 0.28], parcelHeld = () => hero.motion?.load || hero.motion?.loose;
  let carSolids = [], thingSolid = null, errand = null; // errand: on his way to the parcel
  /** Everything he can bump into and stand on, measured from what is drawn. */
  const solids = (parcel = true) => [...world.solids, ...carSolids, ...(race ? race.solids : []), ...(thingSolid ? [thingSolid] : []), ...(parcel && !parcelHeld() ? [world.box] : [])];
  /** Height of what is under a point: the floor, or a top no higher than `reach`. */
  const floorAt = (p, reach = p.y + 0.2, parcel = true) => {
    let y = house ? house.floorAt(spare.set(p.x, reach - 0.2, p.z)) : world.floorAt(p);
    for (const s of house ? [house, ...solids(parcel)] : solids(parcel)) { const t = s.topAt(p.x, p.z, reach); if (t !== null && t > y) y = t; }
    return y;
  };
  const spare = new THREE.Vector3(), probe = new THREE.Vector3();
  /** Is there room for a body here? */
  const free = (x, z, feet, radius, tall, parcel = true) => { probe.set(x, feet, z); return !solids(parcel).some((s) => s.keepOut(probe, radius, feet, tall)) && !house?.keepOut(probe, radius, tall); };
  /** Where the parcel can go down: in front of him, or a little to the side; on a bench as well. */
  const room = () => {
    const c = hero.position, far = 0.3 + hero.motion.load.size[2] / 2;
    for (const more of [0, 0.12]) for (const turn of [0, 0.4, -0.4, 0.8, -0.8]) {
      const a = hero.heading + turn, x = c.x + Math.sin(a) * (far + more), z = c.z + Math.cos(a) * (far + more), y = floorAt(probe.set(x, c.y, z), c.y + 0.95, false);
      if (Math.abs(y - c.y) < 0.95 && [[0.1, 0], [-0.1, 0], [0, 0.1], [0, -0.1]].every(([i, j]) => Math.abs(floorAt(probe.set(x + i, c.y, z + j), c.y + 0.95, false) - y) < 0.06) && free(x, z, y - 0.15, 0.17, 0.45, false)) return new THREE.Vector3(x, y, z);
    }
    return null;
  };
  // --- the obstacle course ---
  let race = null, arena = null; // race: the course while it is on, with how far he is
  const putAt = (x, y, z, heading) => { hero.state = 'free'; hero.position.set(x, y, z); hero.heading = heading; hero.speed = 0; falling = 0; was.copy(hero.position); errand = null; hero.motion?.posture(null); cam.look.set(x, y + 1.05, z); };
  async function challenge(on) {
    if (on && spar) await sparring(false);
    if (on && house) await build('taman');
    if (on && !arena) {
      const cars = await Promise.all(['mobil-hatchback', 'pikap-biru-tua'].map((id) => load(id))).catch(() => null);
      busy('');
      if (!cars) { $('#tip').hidden = false; $('#tip').classList.remove('gone'); $('#tip').textContent = 'Mobil untuk tantangan gagal dimuat. Cek koneksi, lalu coba lagi.'; return; }
      arena = buildArena(cars.map((c) => c.object.clone(true)));
      await renderer.compileAsync(arena.root, camera, scene);
    }
    if (riding()) getOff();
    race = on ? arena : null;
    world.yard(on); world.parcel.visible = !on; for (const b of world.benches) b.visible = !on; world.stool.visible = world.bars.visible = !on;
    if (on) scene.add(arena.root); else if (arena) scene.remove(arena.root);
    if (car) { car.object.visible = !on; }
    $('[data-do=arena]').setAttribute('aria-pressed', on); $('#run').hidden = !on;
    openSheet(false); lookAtFace(false);
    if (on) { restart(); } else { putAt(0, 0, 1.5, 0); Object.assign(cam, { yaw: 0.3, pitch: 0.1, dist: 4.2 * near() }); }
  }
  const restart = () => {
    Object.assign(race, { at: 0, time: 0, moving: false }); for (const f of race.flags) f.cloth.material.color.set('#ff8a3d');
    putAt(START.x, 0, START.z, START.heading); Object.assign(cam, { yaw: START.heading + Math.PI + 0.35, pitch: 0.2, dist: 5 }); $('#run').classList.remove('done');
  };
  const again = () => {
    if (!race) return;
    if (!race.at || race.at === race.goals.length) return restart();
    const g = race.goals[race.at - 1], n = race.goals[race.at], x = (g.x0 + g.x1) / 2, z = (g.z0 + g.z1) / 2;
    const y = floorAt(probe.set(x, 3.2, z), 3.2), a = Math.atan2((n.x0 + n.x1) / 2 - x, (n.z0 + n.z1) / 2 - z);
    putAt(x, y, z, a); Object.assign(cam, { yaw: a + Math.PI + 0.3, pitch: 0.2, dist: 5 });
  };
  $('#again').addEventListener('click', (e) => { again(); e.currentTarget.blur(); });
  const clock = (t) => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, '0')}`;
  const judge = (dt) => {
    const all = race.goals.length, p = hero.position;
    if (hero.speed > 0.2) race.moving = true;
    if (race.moving && race.at < all) race.time += dt;
    race.goals.forEach((g, i) => { // a later one counts as well: whoever jumps over a crate is not sent back
      if (i < race.at || i > race.at + 1 || !(p.x > g.x0 - 0.1 && p.x < g.x1 + 0.1 && p.z > g.z0 - 0.1 && p.z < g.z1 + 0.1 && p.y > g.y - 0.12)) return;
      race.at = i + 1; for (let j = 0; j <= i; j++) race.flags[j].cloth.material.color.set('#3fbf7a');
      if (race.at === all) { $('#run').classList.add('done'); hero.express('happy', 4); const best = Math.min(race.time, race.best ?? Infinity); race.record = best < (race.best ?? Infinity); race.best = best; }
    });
    const done = race.at === all, title = done ? `Selesai, ${clock(race.time)}` : `${race.at} dari ${all}`, text = done ? (race.record ? 'Waktu terbaik' : `Terbaik ${clock(race.best)}`) : `${race.goals[race.at].name} · ${clock(race.time)}`;
    const [b, t, k] = $('#run').children; if (b.textContent !== title) b.textContent = title; if (t.textContent !== text) t.textContent = text;
    const label = done ? 'Main lagi' : race.at ? 'Ulang dari titik terakhir' : 'Mulai lagi'; if (k.textContent !== label) k.textContent = label;
  };
  // --- a sparring partner ---
  let spar = null, boxes = false;
  const fine = !matchMedia('(pointer: coarse)').matches; // a few thousand triangles more at the joints, not on phones
  async function sparring(on) {
    if (on === Boolean(spar)) return;
    if (!on) { spar.dispose(); spar = null; } else {
      if (race) await challenge(false);
      if (riding()) getOff();
      if (hero.state === 'sitting') hero.stand();
      const other = await load(who === 'preman-jalanan' ? 'preman-penagih' : 'preman-jalanan').catch(() => null); busy('');
      if (!other) { $('#tip').hidden = false; $('#tip').classList.remove('gone'); $('#tip').textContent = 'Lawan gagal dimuat. Cek koneksi, lalu coba lagi.'; return; }
      if (spar || !able()) return;
      hero.motion.drop(); hero.motion.posture(null); errand = null;
      if (!house && !car && !thing) { const p = hero.position; if (Math.hypot(p.x, p.z) > 9) putAt(0, 0, 1.5, hero.heading); }
      const a = hero.heading, far = [0, 0.5, -0.5, 1, -1, 1.6, -1.6, 2.4, -2.4, 3.14].map((n) => a + n).find((n) => free(hero.position.x + Math.sin(n) * 2.6, hero.position.z + Math.cos(n) * 2.6, hero.position.y, 0.3, 1.6)) ?? a;
      other.position.set(hero.position.x + Math.sin(far) * 2.6, hero.position.y, hero.position.z + Math.cos(far) * 2.6); other.heading = far + Math.PI; hero.heading = far;
      spar = new Spar({ hero, foe: other, fine, scene, calm: still, ground: (x, z, y) => floorAt(at.set(x, y, z)), keep: (p) => { for (const s of solids()) s.keepOut(p, 0.24, p.y, 1.6); house?.keepOut(p, 0.24); } });
      spar.showBoxes(boxes); window.demo.spar = spar; await renderer.compileAsync(other.object, camera, scene);
      cam.pitch = 0.1; cam.dist = camera.aspect < 0.8 ? 5 : 3.9; cam.yaw = far + Math.PI / 2; follow.rest = 9;
      $('#tip').textContent = document.body.classList.contains('touch') ? 'Tahan Tangkis saat lawan menyerang. Tekan Pukul berkali-kali untuk kombo.' : 'U dan I pukul, J dan K tendang, O banting. Mundur atau tahan L untuk menangkis. Ketuk arah dua kali untuk menghindar, S + J untuk sapuan bawah.'; $('#tip').hidden = false; $('#tip').classList.remove('gone');
    }
    if (!race && !house) world.stool.visible = world.parcel.visible = !spar; // room to move
    document.body.classList.toggle('fight', Boolean(spar)); $('[data-do=spar]').setAttribute('aria-pressed', Boolean(spar)); $('[data-do=boxes]').hidden = !spar;
    openSheet(false); lookAtFace(false);
  }
  /** How much further back the camera has to be to keep both of them in the picture. */
  const framed = (dt) => {
    const across = Math.abs(Math.sin(cam.yaw - Math.atan2(spar.foe.position.x - hero.position.x, spar.foe.position.z - hero.position.z))), half = Math.min(spar.apart ?? 2, 6) / 2 * Math.max(across, 0.45) + 0.62, want = half / (Math.tan(camera.fov * Math.PI / 360) * Math.min(camera.aspect, 1.3));
    const held = spar.me.grab?.caught || spar.it.grab?.caught; // a throw is worth a closer look
    spar.wide += ((held ? -0.22 * cam.dist : Math.max(0, want - cam.dist)) - spar.wide) * (1 - Math.exp(-3 * dt)); return spar.wide;
  };
  const put = (el, text) => { if (el.textContent !== text) el.textContent = text; }, NAMES = { rushdown: 'Gaya cepat menekan', seimbang: 'Gaya seimbang', 'jaga jarak': 'Gaya jaga jarak' };
  const scoreboard = () => {
    const box = $('#foe'), [me, mid, it] = box.children;
    for (const [el, one] of [[me, spar.me], [it, spar.it]]) { const [, h, e] = el.children; h.style.setProperty('--left', `${Math.round(one.health * 100)}%`); e.style.setProperty('--left', `${Math.round(one.stamina * 100)}%`); e.classList.toggle('tired', one.stamina < 0.3); }
    put(mid, spar.word?.text ?? (spar.combo > 1 && spar.since < 1.4 ? `Kombo ${spar.combo}` : `Ronde ${spar.round}`));
    const [level, style] = box.querySelectorAll('button'); put(level, `Tingkat ${spar.brain.level}`); put(style, NAMES[spar.brain.style]);
  };

  /** Something in front of him that he can pull himself up on: where he will stand, and its edge. */
  const ledge = (feet, most = 1.45) => {
    const p = hero.position, dx = Math.sin(hero.heading), dz = Math.cos(hero.heading), tops = house ? [house, ...solids()] : solids();
    const top = (d, high) => tops.reduce((y, s) => Math.max(y, s.topAt(p.x + dx * d, p.z + dz * d, high, 0.05) ?? -1), -1);
    for (let d = 0.12; d < 0.75; d += 0.05) {
      const y = top(d, feet + most); if (y < feet + 0.25) continue;
      const on = new THREE.Vector3(p.x + dx * (d + 0.3), y, p.z + dz * (d + 0.3));
      if (Math.abs(top(d + 0.3, y + 0.15) - y) > 0.16 || !free(on.x, on.z, y, 0.15, 1.5)) continue;
      on.y = Math.max(top(d + 0.3, y + 0.15), y);
      return { on, edge: new THREE.Vector3(p.x + dx * d, y, p.z + dz * d) };
    }
    return null;
  };
  const leap = () => {
    if (hero.motion.climbing) return;
    const l = hero.state === 'free' && able() && hero.speed < 1 && !hero.motion.load ? ledge(hero.position.y) : null; // right in front of it he climbs at once
    if (l && l.on.y - hero.position.y > 0.5) hero.motion.climb(l.on, l.edge); else hero.jump();
  };
  const able = () => hero.motion?.ok && natural && !bedah.mode && tall() >= 0.9;
  const lower = (name) => {
    const m = hero.motion, now = m.stance === name ? null : name;
    if (now !== 'crouch' && !free(hero.position.x, hero.position.z, hero.position.y, 0.16, now ? 1.34 : 1.6)) return; // something hangs over him
    m.posture(now);
  };
  /** Walk to the nearest free side of the parcel, turn to it and take it. */
  const fetch = (dt) => {
    const box = world.parcel, c = hero.position, d = at.copy(box.position).sub(c);
    if (hero.state !== 'free' || (errand.left -= dt) < 0) { errand = null; return null; }
    const sides = [0, 1, 2, 3].map((n) => { const a = box.rotation.y + n * Math.PI / 2, far = 0.3 + SIZE[n % 2 ? 0 : 2] / 2; return { x: box.position.x - Math.sin(a) * far, z: box.position.z - Math.cos(a) * far, a }; })
      .filter((s) => free(s.x, s.z, c.y, 0.2, 1.6, false)).sort((s, t) => Math.hypot(s.x - c.x, s.z - c.z) - Math.hypot(t.x - c.x, t.z - c.z));
    const s = sides[0]; if (!s || d.y > 0.95 || d.y < -0.3) { errand = null; return null; }
    const x = s.x - c.x, z = s.z - c.z, l = Math.hypot(x, z);
    if (l > 0.22) {
      const k = Math.min(1, 0.35 + l), past = Math.hypot(d.x, d.z) < 0.55 && l > 0.45 ? 0.9 : 0, a = Math.atan2(x, z) + past; // round the corner of it
      return [Math.sin(a) * k, Math.cos(a) * k, l > 4];
    }
    errand = null; hero.move(0, 0); hero.motion.posture(null);
    hero.motion.warp({ position: at.set(s.x, 0, s.z), heading: s.a, seconds: 0.35 }); hero.motion.carry(box, SIZE, s.a);
    return [0, 0, false];
  };
  let natural = true; // the layer of src/motion.js; the button shows the difference
  const COATS = { 'kucing-oren': 0.02, 'anjing-kintamani': 0.04, 'anjing-kampung': 0.013, 'anjing-hitam': 0.013, 'anak-anjing': 0.015, 'kambing-kacang': 0.018, 'kambing-etawa': 0.03, 'anak-kambing': 0.014, 'sapi-bali': 0.011, 'sapi-po': 0.011, 'sapi-limosin': 0.016 }; // metres of hair
  let furry = true;
  const groom = (dt) => { // fur only on the animal on stage, and only as much of it as one can see
    const long = COATS[who]; $('[data-do=fur]').hidden = !long; if (!long) return;
    const few = matchMedia('(pointer: coarse)').matches, coat = hero.coat ??= new Fur(hero.object, { length: long, shells: few ? 8 : 16 });
    coat.visible = furry && !bedah.mode; if (furry) coat.update(dt);
    const d = camera.position.distanceTo(hero.position); for (const c of coat.parts) c.geometry.instanceCount = Math.max(4, Math.round((few ? 8 : 16) * Math.min(1, 3.2 / d)));
  };
  const enliven = () => { if (!hero.motion) new Motion(hero, { ground: (x, z, y) => floorAt(at.set(x, y, z)) }); hero.motion.enabled = natural && !bedah.mode; $('[data-do=natural]').hidden = !hero.motion.ok; $('[data-do=carry]').hidden = !hero.motion.ok || !natural || !!bedah.mode || tall() < 0.9 || !!race;
    const word = hero.motion.load ? 'Taruh' : 'Angkat'; if ($('[data-do=carry] span').textContent !== word) $('[data-do=carry] span').textContent = word;
    $('[data-do=arena]').hidden = $('[data-do=spar]').hidden = !able(); if (spar && !able()) sparring(false);
    if (hero.motion.ok && !hero.sway) { if (fine) denser(hero.object); hero.sway = new Sway(hero.object, hero.motion.skin); }
    for (const n of ['duck', 'crouch']) { const b = $(`[data-do=${n}]`); b.hidden = !able(); if (b.getAttribute('aria-pressed') !== String(hero.motion.stance === n)) b.setAttribute('aria-pressed', hero.motion.stance === n); }
    $('#low').hidden = $('[data-do=crouch]').hidden || riding(); $('#low').setAttribute('aria-pressed', Boolean(hero.motion.stance));
    if (!parcelHeld()) { const q = world.parcel.position; q.y += (floorAt(q, q.y + 0.1, false) - q.y) * 0.3; if (house) house.keepOut(q, 0.3); } };
  const near = () => Math.max(tall(), hero.height < 0.06 ? 0.06 : hero.height < 0.15 ? 0.12 : 0.4); // closer still to a chick or a sparrow
  let faceCam = false;
  const lookAtFace = (on = !faceCam) => {
    if (on === faceCam) return;
    faceCam = on;
    $('[data-do=look]').setAttribute('aria-pressed', on);
    if (on) { cam.yaw = (riding() ? car.heading + (car.info.kind === 'motorbike' ? 0.25 : 1.15) : hero.heading + 0.25); cam.pitch = hero.state === 'down' ? 1.15 : 0.02; cam.dist = 0.95 * near(); } else { cam.pitch = 0.1; cam.dist = 4.2 * near(); }
  };
  act.look = () => lookAtFace();
  act.talk = () => hero.talk(4);
  const bedah = new Bedah({ renderer, scene, camera, sun, sky: () => world.photo });
  const showPart = (id) => {
    const on = bedah.set(id, hero);
    for (const b of document.querySelectorAll('[data-bedah]')) b.setAttribute('aria-pressed', b.dataset.bedah === on);
    $('#caption').hidden = !on;
    if (!on) return;
    if (riding()) getOff();
    lookAtFace(false);
    const m = MODE[on];
    if (m.near) lookAtFace(true); else Object.assign(cam, { yaw: hero.heading + 0.35, pitch: 0.06, dist: (m.dist ?? 2.9) * near() * (camera.aspect < 0.8 ? 1.25 : 1) });
  };
  for (const [id, m] of Object.entries(MODE)) {
    const b = document.createElement('button');
    b.dataset.bedah = id; b.setAttribute('aria-pressed', false);
    b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${m.icon}"/></svg><span>${m.nama}</span>`;
    $('[data-panel=bedah]').append(b);
  }
  for (const f of ['happy', 'sad', 'angry', 'surprised', 'laughing', 'afraid', 'disgusted', 'sleepy', 'smug', 'wink']) act[f] = () => setFace(f);
  const bind = { KeyE: 'sit', Space: 'jump', KeyQ: 'spin', Digit1: 'wave', Digit2: 'dance',
    KeyF: 'look', Digit3: 'happy', Digit4: 'sad', Digit5: 'angry', Digit6: 'surprised', Digit7: 'talk',
    Enter: 'carry', KeyJ: 'punch', KeyK: 'kick', KeyH: 'hit', KeyL: 'fall', KeyU: 'hands', KeyG: 'float', KeyT: 'stretch', KeyI: 'eat', BracketRight: 'crow', KeyZ: 'scold', Equal: 'cheer', Minus: 'salute', KeyX: 'duck', KeyC: 'crouch', KeyV: 'direct', KeyN: 'phone', KeyM: 'count', KeyY: 'offer', Slash: 'greet', Digit8: 'selfie', Digit9: 'peace', Digit0: 'clothes', Semicolon: 'sweep', Quote: 'hoe', BracketLeft: 'smoke', Period: 'crawl', Comma: 'floor', Backslash: 'arena', KeyR: 'ride', KeyP: 'use', KeyO: 'doors', KeyB: 'boot', Backquote: 'spar' };
  // while he fights the keys are those of a fighting game: U I punch, J K kick, both left ones together throw
  const fists = { KeyU: 'fist_', KeyI: 'strong_', KeyJ: 'leg_', KeyK: 'stamp_', KeyO: 'throw_', KeyL: 'guard', KeyC: 'guard', KeyX: 'guard', KeyE: 'guard', KeyQ: 'dodge', KeyH: 'guard', KeyG: 'guard' }, hitAt = {};
  function chord(code) { hitAt[code] = performance.now(); return Math.abs(performance.now() - (hitAt[code === 'KeyU' ? 'KeyJ' : 'KeyU'] ?? -1e9)) < 90; }
  const both = () => { hero.cancel(); spar?.press('throw'); }; // the first of the two keys had started a blow
  const low = () => keys.has('KeyS') || keys.has('ArrowDown') || keys.has('KeyC');
  let tapped = { code: '', at: 0 };
  const twice = (code) => { const now = performance.now(), yes = tapped.code === code && now - tapped.at < 260; tapped = { code: yes ? '' : code, at: now }; return yes; }; // the same way twice: a dash
  addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (!$('#gallery').hidden) { 
      if (e.code === 'Escape') { if (lib.search.value) lib.clear(); else gallery(false); }
      if (e.code === 'Slash' && document.activeElement !== lib.search) { e.preventDefault(); lib.search.focus(); }
      return;
    }
    if (e.code === 'Escape') openSheet(false);
    if (/^Arrow|^Space$/.test(e.code)) e.preventDefault();
    const name = spar && fists[e.code] || bind[e.code]; if (!e.repeat && name) { run(name); press(SAME[name] ?? name); }
    if (!e.repeat && spar && /^(Key[WASD]|Arrow)/.test(e.code) && twice(e.code)) { run('dodge'); press('dodge'); }
    keys.add(e.code);
  });
  addEventListener('keyup', (e) => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());
  let music = null; // the sound truck's, or a siren
  const play = () => {
    if (Boolean(car?.on) === Boolean(music)) return;
    if (music) { music.stop(); music = null; } else music = car.info.towWheel ? new Horeg(car.tempo) : new Sirene();
  };
  const usable = () => [thing, car, house].find((o) => o?.label);
  const showUse = () => { for (const s of document.querySelectorAll('[data-do=use] span')) s.textContent = usable()?.label ?? ''; };
  const needs = { use: () => usable(), ride: () => car && hero.actions[carItem.clip], doors: () => car?.parts.DoorFL, boot: () => car?.parts.Tailgate || car?.parts.DoorBL };
  const onFoot = ['sit', 'jump', 'spin', 'wave', 'dance', 'punch', 'kick', 'hit', 'fall', 'hands', 'float', 'stretch', 'eat', 'crow', 'scold', 'cheer', 'salute', 'direct', 'phone', 'count', 'offer', 'greet', 'selfie', 'peace', 'sweep', 'hoe', 'smoke', 'crawl', 'floor'];
  const run = (name) => {
    if ((needs[name] && !needs[name]()) || (CLIP[name] && !hero.actions[CLIP[name]])) return;
    if (riding() && onFoot.includes(name)) getOff();
    act[name]();
    if (hero.state === 'down') Object.assign(cam, { pitch: 0.5, dist: 4.6 * near() }); // see all of him on the ground
  };
  const SAME = { fist_: 'punch', leg_: 'kick' };
  const press = (name) => { // a key lights its button up
    const b = $(`[data-do=${name}], [data-face=${name}]`);
    b?.classList.add('lit');
    setTimeout(() => b?.classList.remove('lit'), 140);
  };
  // on a phone: the stick, one big button, and everything else behind "Aksi"
  const openSheet = (on) => {
    document.body.classList.toggle('sheet', on);
    $('#more').setAttribute('aria-expanded', on);
    resize();
  };
  $('#more').addEventListener('click', () => openSheet(true));
  $('#less').addEventListener('click', () => openSheet(false));
  // on the press, not on the click: a browser gives no click to a second finger while the first one holds the stick
  const tap = (b, go) => { b.addEventListener('pointerdown', (e) => { if (e.button === 0) { go(); b.at = e.timeStamp; } }); b.addEventListener('click', (e) => { if (!e.detail) go(); }); };
  tap($('#main'), () => run(riding() ? 'ride' : 'jump'));
  tap($('#fist'), () => run('punch')); tap($('#foot'), () => run('kick'));
  for (const b of document.querySelectorAll('#thumb [data-fight]')) tap(b, () => run(b.dataset.fight));
  const shield = $('#shield'); shield.addEventListener('pointerdown', (e) => { shield.setPointerCapture(e.pointerId); shield.held = true; shield.setAttribute('aria-pressed', true); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) shield.addEventListener(n, () => { shield.held = false; shield.setAttribute('aria-pressed', false); });
  for (const b of document.querySelectorAll('#foe button')) b.addEventListener('click', () => { run(b.dataset.fight); b.blur(); });
  tap($('#low'), () => run(hero.motion.stance === 'duck' ? 'duck' : 'crouch'));
  $('#near').addEventListener('click', (e) => { run('ride'); e.currentTarget.blur(); });
  $('#dock').addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.bedah) showPart(b.dataset.bedah === bedah.mode ? null : b.dataset.bedah);
    else if (b.dataset.tab) { showTab(b.dataset.tab); lookAtFace(b.dataset.tab === 'ekspresi' && !riding()); }
    else if (b.dataset.do || b.dataset.face) run(b.dataset.do ?? b.dataset.face);
    if (b.dataset.do === 'ride') openSheet(false); // both hands on the wheel
    if (b.dataset.do === 'guard' && spar) spar.brief = 0.8; // with the mouse: for a moment
    b.blur(); // so the space bar keeps meaning "jump"
  });
  const showTab = (name) => {
    for (const b of document.querySelectorAll('[data-tab]')) b.setAttribute('aria-pressed', b.dataset.tab === name);
    for (const p of document.querySelectorAll('[data-panel]')) p.hidden = p.dataset.panel !== name;
    if (name !== 'bedah') showPart(null);
  };

  const useTouch = (on) => {
    document.body.classList.toggle('touch', on);
    openSheet(false);
    $('#tip').textContent = on
      ? 'Geser lingkaran untuk jalan, dorong sampai tepi untuk lari. Geser layar untuk melihat sekeliling.'
      : 'W A S D atau panah untuk jalan. Seret mouse untuk memutar kamera, scroll untuk zoom.';
  };
  useTouch(matchMedia('(pointer: coarse)').matches);
  addEventListener('pointerdown', (e) => { // a touch laptop, or a phone that calls its pen a mouse
    if (e.pointerType === 'touch' && !document.body.classList.contains('touch')) useTouch(true);
  }, true);
  const learnt = () => { $('#tip').classList.add('gone'); setTimeout(() => { $('#tip').hidden = true; }, 500); };

  const pad = $('#stick');
  const setStick = (e) => {
    const r = pad.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width * 2 - 1, y = (e.clientY - r.top) / r.height * 2 - 1;
    const l = Math.max(Math.hypot(x, y), 1);
    stick.x = x / l; stick.y = y / l;
    stick.fast = Math.hypot(x, y) > 0.92;
    pad.classList.toggle('fast', stick.fast);
    $('#knob').style.transform = `translate(${stick.x * 40}px, ${stick.y * 40}px)`;
  };
  const freeStick = () => { stick.x = stick.y = 0; stick.fast = false; pad.classList.remove('fast'); $('#knob').style.transform = ''; };
  pad.addEventListener('pointerdown', (e) => { pad.setPointerCapture(e.pointerId); setStick(e); });
  pad.addEventListener('pointermove', (e) => pad.hasPointerCapture(e.pointerId) && setStick(e));
  pad.addEventListener('pointerup', freeStick);
  pad.addEventListener('pointercancel', freeStick);
  addEventListener('contextmenu', (e) => { if (e.target.closest('#stick, #dock, canvas')) e.preventDefault(); }); // a long press is not a menu

  const fingers = new Map();
  let pinch = 0;
  canvas.addEventListener('pointerdown', (e) => { if (!$('#gallery').hidden) return; canvas.setPointerCapture(e.pointerId); fingers.set(e.pointerId, e); pinch = 0; });
  canvas.addEventListener('pointermove', (e) => {
    const old = fingers.get(e.pointerId);
    if (!old) return;
    fingers.set(e.pointerId, e); follow.rest = 0;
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
  const zoom = (k) => { cam.dist = THREE.MathUtils.clamp(cam.dist * k, 0.9 * near(), house ? Math.max(40, house.info.size[1] * 2.6) : 16); };
  canvas.addEventListener('wheel', (e) => { if (!$('#gallery').hidden) return; e.preventDefault(); zoom(Math.exp(e.deltaY * 0.001)); }, { passive: false });

  const showActivity = (e) => {
    $('#status').textContent = e.activity === 'Punch' && hero.info.SitIdle?.floor ? { Gigit: 'Menggigit', Seruduk: 'Menyeruduk', Patuk: 'Mematuk' }[hero.info.Punch.label] ?? 'Mencakar' : ['Float', 'Stretch', 'Wave'].includes(e.activity) && hero.info[e.activity] ? { 'Rapikan bulu': 'Merapikan bulu' }[hero.info[e.activity].label] ?? hero.info[e.activity].label ?? LABEL[e.activity] : LABEL[e.activity];
    const name = (b, text) => { $(`[data-do=${b}] span`).textContent = text; };
    name('sit', e.activity === 'SitIdle' ? 'Berdiri' : 'Duduk');
    const animal = hero.info.SitIdle?.floor;
    name('fall', e.activity === 'Lying' ? 'Bangun' : animal ? 'Rebahan' : 'Jatuh');
    name('float', hero.info.Float?.label ?? 'Melayang');
    name('wave', hero.info.Wave?.label ?? 'Lambai');
    name('stretch', hero.info.Stretch?.label ?? 'Meregang');
    name('punch', animal ? hero.info.Punch?.label ?? 'Cakar' : 'Pukul');
    $('[data-do=float]').setAttribute('aria-pressed', hero.floating);
    $('[data-do=crawl]').setAttribute('aria-pressed', !!hero.crawling);
    name('ride', riding() ? 'Turun' : 'Naik');
    $('#main span').textContent = riding() ? 'Turun' : 'Lompat';
    $('#main').hidden = !riding() && !hero.actions.Jump;
    $('#main').classList.toggle('off', riding());
  };
  hero.addEventListener('activity', showActivity);

  // --- the front page: pick who and what is on stage -----------------------
  const mark = () => {
    lib.mark([who, carItem?.id, thingItem?.id, houseItem?.id ?? 'taman']);
    title(who);
    if (car) $('#near i').textContent = carItem.nama.toLowerCase();
    $('[data-tab=kendaraan]').hidden = !['ride', 'doors', 'boot'].some((n) => needs[n]()); // a ghost can't ride a motorbike
    for (const n in needs) for (const b of document.querySelectorAll(`[data-do=${n}]`)) b.hidden = !needs[n]();
    $('[data-do=clothes]').hidden = !dressed();
    for (const n in CLIP) $(`#dock [data-do=${n}]`).hidden = !hero.actions[CLIP[n]];
    for (const b of document.querySelectorAll('[data-face]')) b.hidden = !Object.keys(EXPRESSIONS[b.dataset.face])[b.dataset.side ? 'every' : 'some']((n) => n in hero.face);
    $('[data-tab=bedah]').hidden = !hero.object.getObjectByName('Body')?.isSkinnedMesh; // the taking apart was made for people
    if ($('[data-tab=kendaraan]').hidden && !$('[data-panel=kendaraan]').hidden) showTab('gerakan');
    history.replaceState(null, '', `#${who}${carItem ? `+${carItem.id}` : ''}${houseItem ? `+${houseItem.id}` : ''}${thingItem ? `+${thingItem.id}` : ''}`);
  };
  function gallery(open) {
    $('#gallery').hidden = !open;
    if (open) { openSheet(false); lookAtFace(false); showPart(null); keys.clear(); freeStick(); $('#win').prepend(canvas); $('#gallery h1').focus({ preventScroll: true }); } else document.body.prepend(canvas);
    resize();
  }
  const dressed = () => 'baju' in JENIS && (who === 'pemuda' || item(who).gerak || item(who).jenis === 'baju');
  /** Phones run out of memory: keep what is on stage and the last few, let go of the rest. */
  const recent = [];
  async function tidy() {
    for (const id of [houseItem?.id, carItem?.id, who]) if (id) { recent.splice(0, recent.length, id, ...recent.filter((k) => k !== id)); }
    for (const id of recent.splice(4)) {
      const old = await loaded[id];
      delete loaded[id];
      old?.object.traverse((o) => {
        o.geometry?.dispose();
        o.skeleton?.dispose();
        for (const m of [o.material ?? []].flat()) { for (const t of Object.values(m)) if (t?.isTexture) { t.dispose(); t.source.data?.close?.(); } m.dispose(); }
      });
    }
  }

  async function swap(name) {
    if (name === who) return;
    await sparring(false);
    const next = await load(name);
    const part = bedah.mode;
    showPart(null);
    if (riding()) getOff();
    if (['free', 'action', 'pose', 'down', 'getUp'].includes(hero.state)) next.position.copy(hero.position);
    else next.position.set(0, 0, 1.5); // the old one was on a bench
    next.heading = hero.heading;
    hero.removeEventListener('activity', showActivity);
    scene.remove(hero.object);
    hero.express(null);
    for (let i = 0; i < 100 && hero.state !== 'free'; i++) { hero.move(0, 1); hero.update(0.1); } // on his feet when he comes back
    hero.move(0, 0);
    hero = next; who = name;
    hero.addEventListener('activity', showActivity);
    scene.add(hero.object);
    setFace(hero.expression); // clears the pressed face button
    window.demo.hero = hero;
    if (!riding()) { faceCam = false; Object.assign(cam, { pitch: 0.1, dist: 4.2 * near() }); }
    showActivity(hero);
    if (part) showPart(part);
  }
  async function bring(name) {
    if (race) await challenge(false);
    if (name === carItem?.id) return;
    const next = await load(name);
    await sparring(false); if (riding()) getOff();
    if (car) { car.on = false; play(); scene.remove(car.object); }
    car = next; carItem = item(name);
    Object.assign(car, { speed: 0, steer: 0, parked: true });
    park(); // side on and with the sun behind the camera
    car.heading = Math.PI / 2;
    if (car.trailer) car.position.x += car.length / 2 - car.size.z / 2; // the middle of the whole train
    scene.add(car.object); car.update(1 / 60, hero);
    carSolids = [new Solid(car.object, { skip: (o) => o === car.trailer?.object || o === hero.object }), ...(car.trailer ? [new Solid(car.trailer.object)] : [])];
    hero.position.set(car.position.x + car.size.z / 2 + 0.75, 0, car.position.z + car.size.x / 2 + 0.6);
    hero.heading = 0.5;
    Object.assign(cam, { yaw: 0.6, pitch: 0.18, dist: far(car) + 1.4 });
    window.demo.car = car;
    showUse();
    showTab('kendaraan');
  }
  /** The vehicle's place: on the ring road, or in front of the building. */
  const park = () => { const at = house?.info.slots?.[0]; car.position.set(at?.[0] ?? 0, at?.[1] ?? 0, at ? house.position.z + at[2] : house ? 14 : -14.6); car.heading = at ? at[3] : Math.PI / 2; Object.assign(car, { speed: 0, steer: 0 }); };
  async function build(name) {
    if (race && name !== 'taman') await challenge(false);
    if (name === (houseItem?.id ?? 'taman')) return;
    const next = item(name).file ? await load(name) : null;
    if (riding()) getOff();
    if (hero.state === 'sitting') hero.stand();
    if (house) scene.remove(house.object);
    house = next; houseItem = next && item(name);
    world.yard(Boolean(house), house ? house.info.size[1] / 25 : 1);
    if (house) {
      house.position.set(0, 0, -8);
      scene.add(house.object);
      const [x, , z] = house.info.stand;
      hero.position.set(x, 0, z - 8);
      hero.heading = 0.2;
      Object.assign(cam, { yaw: -0.3, pitch: 0.03, dist: Math.max(13, house.info.size[1] * (camera.aspect < 0.8 ? 2.4 : 1.6)) });
    } else {
      hero.position.set(0, 0, 1.5);
      Object.assign(cam, { yaw: 0.3, pitch: 0.1, dist: 4.2 * near() });
    }
    lookAtFace(false);
    if (car) park();
    window.demo.house = house;
    showUse();
    showTab('gerakan');
  }
  /** What belongs on a wall or a ceiling brings a piece of it along. */
  function hangUp(it) {
    const { hang, high, blocks } = it.info;
    const material = new THREE.MeshStandardMaterial({ color: 0xd9cdb4, roughness: 0.95 });
    const slab = (w, h, d, x, y, z) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
      m.position.set(x, y, z);
      m.castShadow = m.receiveShadow = true;
      it.object.add(m);
    };
    const back = hang === 'plafon' ? -0.8 : 0;
    const top = hang === 'plafon' ? 0.6 : 0.8;
    slab(1.7, high + top, 0.12, 0, (top - high) / 2, back - 0.061);
    if (hang === 'plafon') slab(1.7, 0.1, 1.5, 0, top + 0.05, back + 0.63);
    blocks.push([-0.85, 0.85, back - 0.12, back, top, -high]);
    it.position.y = high;
  }
  /** Furniture stands in the middle, next to him. Picking the same piece again takes it away. */
  async function place(name) {
    const next = name === thingItem?.id ? null : await load(name);
    if (riding()) getOff();
    if (hero.state === 'sitting') hero.stand();
    if (thing) scene.remove(thing.object);
    thing = next; thingItem = next && item(name); thingSolid = null;
    window.demo.thing = thing;
    showUse();
    if (!thing) return;
    const hung = typeof thing.info.hang === 'string'; // a hanging plant has numbers there
    const big = Math.max(...thing.info.size, hung ? 1.6 : 0);
    thing.position.set(-0.6, 0, (house ? 7 : 2.6) - Math.max(thing.info.size[2] - 1, 0) / 2);
    thing.heading = 0.25;
    if (big < 0.3 || thing.info.table) thing.position.set(1.9, hero.info.SitIdle?.seat ?? 0.45, 0.6); // a small thing goes on the stool
    if (hung) hangUp(thing);
    scene.add(thing.object);
    if (!hung) thingSolid = new Solid(thing.object); else thingSolid = thing;
    hero.position.copy(thing.object.localToWorld(new THREE.Vector3(...(hung ? [1.05, 0, 0.9] : thing.info.stand))));
    hero.position.y = 0;
    hero.heading = 0.3;
    lookAtFace(false);
    const overhead = hung && thing.info.high > 1.5;
    Object.assign(cam, { yaw: hung ? 0.1 : 0.35, pitch: overhead ? -0.12 : 0.2, dist: (overhead ? 1.7 : 0) + Math.max(3.4, 1.2 + big * 1.7 * (camera.aspect < 0.8 ? 1.5 : 1)) });
    showTab('gerakan');
  }
  let choosing = false;
  async function choose(id) {
    if (choosing) return;
    choosing = true;
    busy = (text, part) => { lib.say(text); lib.progress(id, part); };
    lib.progress(id); lib.say(`Menyiapkan ${item(id).nama}`);
    try {
      await ({ kendaraan: bring, bangunan: build, perabot: place, lapak: place, properti: place, perintilan: place }[item(id).jenis] ?? swap)(id);
      lib.say(null);
      gallery(false);
    } catch (e) {
      console.error(e);
      lib.say(`${item(id).nama} gagal dimuat. Cek koneksi, lalu coba lagi.`);
    }
    lib.progress(null);
    mark();
    await tidy();
    choosing = false;
  }
  $('#open').addEventListener('click', () => gallery(true));

  // --- loop ----------------------------------------------------------------
  const down = (...c) => (c.some((k) => keys.has(k)) ? 1 : 0);
  let falling = 0; // speed
  const was = new THREE.Vector3(); // where he was a frame ago
  function drive(dt, x, y) {
    const want = -y * (y < 0 ? carItem.top : 3); // forward, or back up slowly
    const rate = want * car.speed < 0 || Math.abs(want) < Math.abs(car.speed) ? 7 : 3.2;
    car.speed += THREE.MathUtils.clamp(want - car.speed, -rate * dt, rate * dt);
    car.steer = -x / (1 + Math.abs(car.speed) * 0.22); // gentler when fast
    const p = car.position;
    const wide = car.size.x / 2;
    for (const o of parcelHeld() || !world.parcel.visible ? world.obstacles : [...world.obstacles, { x: world.parcel.position.x, z: world.parcel.position.z, r: 0.2 }]) {
      const dx = p.x - o.x, dz = p.z - o.z, d = Math.hypot(dx, dz), min = o.r + wide + 0.5;
      if (d < min && d > 1e-5) { p.x += dx / d * (min - d); p.z += dz / d * (min - d); car.speed *= Math.exp(-6 * dt); }
    }
    for (const end of house ? [1, 0, -1] : []) { // nose, middle and tail stay out of the walls
      const l = end * (car.size.z / 2 - wide);
      at.set(p.x + Math.sin(car.heading) * l, 0, p.z + Math.cos(car.heading) * l);
      const x0 = at.x, z0 = at.z;
      if (house.keepOut(at, wide + 0.1)) { p.x += at.x - x0; p.z += at.z - z0; car.speed *= Math.exp(-8 * dt); }
    }
    const r = Math.hypot(p.x, p.z), max = world.radius - wide - 0.6;
    if (r > max) { p.x *= max / r; p.z *= max / r; car.speed *= Math.exp(-3 * dt); }
    const turn = car.heading + Math.PI - cam.yaw; // the camera drifts back behind the vehicle
    if (!fingers.size) cam.yaw += Math.atan2(Math.sin(turn), Math.cos(turn)) * (1 - Math.exp(-1.8 * Math.min(Math.abs(car.speed) / 3, 1) * dt));
  }
  function step(dt) {
    const x = down('KeyD', 'ArrowRight') - down('KeyA', 'ArrowLeft') + stick.x;
    const y = down('KeyS', 'ArrowDown') - down('KeyW', 'ArrowUp') + stick.y;
    const c = Math.cos(cam.yaw), s = Math.sin(cam.yaw);
    if (riding()) drive(dt, x, y);
    else {
      if (x || y) errand = null;
      const go = errand && fetch(dt);
      if (go) hero.move(...go); else hero.move(x * c + y * s, y * c - x * s, runLock || stick.fast || down('ShiftLeft', 'ShiftRight') === 1);
    }
    if ((x || y) && !$('#tip').hidden && !$('#tip').classList.contains('gone')) learnt();
    if (car) car.update(dt, hero);
    if (race) judge(dt);
    if (music) { if (music.beat) car.beat = music.beat; music.loudness(document.hidden ? 0 : 0.5 / (1 + hero.position.distanceTo(car.position) / 9)); }
    enliven();
    bedah.before();
    if (spar) { spar.auto = document.body.classList.contains('touch'); spar.guard = Boolean($('#shield').held) || keys.has('KeyL') || (spar.brief = (spar.brief ?? 0) - dt) > 0; spar.low = low(); spar.update(dt, camera); scoreboard(); } else hero.update(dt);
    if (hero.sway) { hero.sway.on = natural; if (!(spar?.me.stop > 0)) hero.sway.update(dt); }
    groom(dt); gold.update(dt, camera.position);
    $('#caption').innerHTML = bedah.after(dt) ?? $('#caption').innerHTML;
    if (hero.speed > 0.3 && faceCam) lookAtFace(false); // step back when he walks off

    // keep him on the square and out of the furniture
    const p = hero.position, kept = { x: p.x, z: p.z };
    if (hero.state === 'free' || hero.state === 'action') {
      const feet = p.y + (hero.motion.height ?? 0), body = 1.6 * tall() * (hero.motion.tall ?? 1);
      if (!house && world.floorAt(p) - feet > 0.28) { // the side of the platform is a wall
        const x0 = was.x, z0 = was.z;
        if (world.floorAt({ x: p.x, z: z0 }) - feet <= 0.28) p.z = z0; else if (world.floorAt({ x: x0, z: p.z }) - feet <= 0.28) p.x = x0; else { p.x = x0; p.z = z0; }
      }
      const loaded = hero.motion.carrying && hero.motion.load.t > 1.15 ? hero.motion.load.size : null, r = 0.24 * Math.min(1, tall());
      const clear = (who, radius, low, high) => { for (const s of solids()) s.keepOut(who, radius, low, high); };
      if (!hero.motion.climbing) clear(p, r, feet, body);
      if (hero.motion.height > 0.05 && !hero.motion.load && able() && hero.wish.length() > 0.3 && hero.motion.rising < 1.2 && Math.hypot(p.x - kept.x, p.z - kept.z) > 1e-3) { // he jumped against something: up he goes, if the edge is within reach
        const l = ledge(feet); if (l) hero.motion.climb(l.on, l.edge);
      }
      if (loaded) { // what he carries does not go through things either
        const far = 0.17 + loaded[2] / 2; at.set(p.x + Math.sin(hero.heading) * far, feet, p.z + Math.cos(hero.heading) * far); spare.copy(at);
        clear(spare, 0.17, feet + 0.62, 0.5); house?.keepOut(spare, 0.17);
        p.x += spare.x - at.x; p.z += spare.z - at.z;
      }
      const wall = { x: p.x, z: p.z };
      if (house) { spare.set(p.x, feet, p.z); if (house.keepOut(spare, r, body)) { p.x = wall.x = spare.x; p.z = wall.z = spare.z; } }
      wall.x = house ? wall.x - kept.x : 0; wall.z = house ? wall.z - kept.z : 0;
      hero.motion.blocked(wall.x, wall.z, dt, (way) => { const d = house?.clear(at.set(p.x, p.y + 1.3, p.z), way, 1) ?? 1; return d < 1 ? d : null; });
    }
    was.copy(p);
    const r = riding() ? 0 : Math.hypot(p.x, p.z);
    if (r > world.radius) { p.x *= world.radius / r; p.z *= world.radius / r; }

    if (!riding() && !hero.motion.climbing) {
      const lift = hero.motion.height ?? 0, y = floorAt(p, p.y + lift + 0.2);
      if (!hero.motion.settle(y)) {
        if (p.y - y > 0.2) { falling += 9.8 * dt; p.y = Math.max(y, p.y - falling * dt); } else { falling = 0; p.y += (y - p.y) * (1 - Math.exp(-14 * dt)); } // off an edge, or up and down the steps
      } else falling = 0;
    }
    house?.update(dt);
    thing?.update(dt);

    follow.rest = fingers.size ? 0 : follow.rest + dt;
    if (spar && autoCam && !faceCam && follow.rest > 0.9 && spar.foe.position.distanceTo(hero.position) < 4) { // a fight is seen from the side: both outlines are free, and every blow can be read
      const line = Math.atan2(spar.foe.position.x - hero.position.x, spar.foe.position.z - hero.position.z), one = Math.atan2(Math.sin(line + Math.PI / 2 - cam.yaw), Math.cos(line + Math.PI / 2 - cam.yaw)), two = Math.atan2(Math.sin(line - Math.PI / 2 - cam.yaw), Math.cos(line - Math.PI / 2 - cam.yaw)), turn = Math.abs(one) < Math.abs(two) ? one : two;
      if (Math.abs(turn) > 0.3) cam.yaw += THREE.MathUtils.clamp((turn - Math.sign(turn) * 0.3) * 2, -1.6, 1.6) * dt;
    } else if (autoCam && !riding() && !faceCam && !bedah.mode && follow.rest > 0.9 && hero.speed > 0.4 && hero.state !== 'down' && hero.wish.length() > 0.2) { // the camera comes round behind him by itself; walking towards it does not turn it
      const turn = Math.atan2(Math.sin(hero.heading + Math.PI - cam.yaw), Math.cos(hero.heading + Math.PI - cam.yaw)), off = Math.abs(turn);
      const k = Math.min(1, (follow.rest - 0.9) / 0.6) * Math.min(1, hero.speed / 2.4) * (1 - THREE.MathUtils.smoothstep(off, 2.1, 2.9));
      cam.yaw += THREE.MathUtils.clamp(turn * 1.5, -1.25, 1.25) * k * dt;
      if (!house) cam.pitch += ((race ? 0.27 : 0.16) - cam.pitch) * (1 - Math.exp(-0.9 * k * dt));
    }
    const head = hero.object.getObjectByName('Head');
    const lying = hero.state === 'down';
    const spot = ((riding() || lying) && faceCam ? head : hero.object).getWorldPosition(new THREE.Vector3());
    const shown = !$('#gallery').hidden && !riding() && !house && !thing; // the tile in the library: him alone, turning a little
    $('#win').classList.toggle('live', shown);
    const view = shown ? { yaw: hero.heading + 0.3 + (still ? 0 : Math.sin(turn += dt * 0.5) * 0.25), pitch: 0.06, dist: 3.3 * near() } : spar ? { yaw: cam.yaw, pitch: cam.pitch, dist: cam.dist + framed(dt) } : cam;
    const h = hero.floating && hero.info.Float.speed ? head.getWorldPosition(at).y - p.y : riding() || lying ? (faceCam ? head.getWorldPosition(at).y + 0.06 : lying ? 0.35 * near() : 1) : THREE.MathUtils.lerp(1.05, 1.57, THREE.MathUtils.smoothstep(2.6 - view.dist / near(), 0, 1.4)) * tall() - (hero.state === 'sitting' && !hero.info.SitIdle.floor ? (view.dist < 2 ? 0.42 : 0.3) : 0);
    const up = house ? THREE.MathUtils.clamp((view.dist - 13) * 0.3, 0, house.info.size[1] * 0.42) : 0; // from far away, look at the building instead of the feet
    const feetAt = p.y + (hero.motion?.height ?? 0); // over a gap the floor under him is far down, but he is not
    if (Math.abs(feetAt - follow.y) > 4 || riding()) follow.y = feetAt; else follow.y += (feetAt - follow.y) * (1 - Math.exp(-(hero.motion?.height ? 3.5 : 7) * dt));
    cam.look.lerp(new THREE.Vector3(spot.x, h + up + (riding() ? 0 : follow.y), spot.z).addScaledVector(
      new THREE.Vector3(Math.sin(hero.heading), 0, Math.cos(hero.heading)), hero.state === 'sitting' ? hero.info.SitIdle.back : lying && !faceCam ? -0.7 * tall() : 0), 1 - Math.exp(-8 * dt));
    if (spar) { const q = spar.foe.position, near_ = 1 - THREE.MathUtils.smoothstep(q.distanceTo(hero.position), 2.5, 5); spar.mid = (spar.mid ?? 0) + (near_ * 0.5 - (spar.mid ?? 0)) * (1 - Math.exp(-4 * dt)); cam.look.x += (q.x - p.x) * spar.mid * (1 - Math.exp(-8 * dt)); cam.look.z += (q.z - p.z) * spar.mid * (1 - Math.exp(-8 * dt)); }
    const walls = race ? race.solids : spar && !house ? solids() : null, shins = new THREE.Vector3(); let legs = 0; // what hides his legs is looked over too
    const see = (pitch, low = false) => { // how far one can see back from him at that height
      camera.position.set(Math.sin(view.yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(view.yaw) * Math.cos(pitch));
      let d = house ? house.clear(cam.look, camera.position, view.dist) : view.dist;
      if (walls) for (const s of walls) d = s.clear(cam.look, camera.position, d);
      if (low) { // from his knees to where the camera would be
        shins.copy(cam.look).setY(cam.look.y - 0.65 * tall()); const way = camera.position.multiplyScalar(view.dist).add(cam.look).sub(shins), l = way.length(); way.divideScalar(l);
        legs = 1; for (const s of walls) legs = Math.min(legs, s.clear(shins, way, l) / l);
        d = Math.min(d, view.dist * (0.75 + 0.25 * legs));
      }
      return d;
    };
    let rise = 0; // a roof or a wall between them: look over it instead of creeping up to his back
    if (walls && !shown) { const want = view.dist * 0.96; let best = see(view.pitch, true); for (let n = 1; n <= 6 && best < want; n++) { const d = see(Math.min(view.pitch + n * 0.16, 1.25), true); if (d > best + 0.15) { best = d; rise = Math.min(n * 0.16, 1.25 - view.pitch); } } }
    follow.rise += (rise - follow.rise) * (1 - Math.exp(-(rise > follow.rise ? 7 : 1.6) * dt));
    const open = see(Math.min(view.pitch + follow.rise, 1.3)), room_ = open < view.dist ? Math.max(open - 0.2, 0.6) : view.dist;
    follow.open = room_ < follow.open ? room_ : Math.min(room_, follow.open + (room_ - follow.open) * (1 - Math.exp(-4 * dt)) + (shown ? 99 : 0)); // in at once, out slowly
    if (!walls && !house) follow.open = view.dist;
    camera.position.multiplyScalar(follow.open).add(cam.look);
    camera.position.y = Math.max(camera.position.y, 0.15 * near());
    if (spar) camera.position.add(spar.jolt);
    camera.lookAt(cam.look);
    const close = THREE.MathUtils.clamp(view.dist / 80, 0.05, 2);
    if (Math.abs(camera.near / close - 1) > 0.05) { camera.near = close; camera.updateProjectionMatrix(); }
    sun.target.position.copy(spot);
    sun.position.copy(spot).addScaledVector(SUN, house ? Math.max(32, house.info.size[1] * 1.5) : 12);
    const reach = THREE.MathUtils.clamp(view.dist * (house ? 1.5 : 0.9), 1.25 * near(), house ? Math.max(24, house.info.size[1] * 0.75) : 9); // spend the shadow map on what is in view
    const box = sun.shadow.camera;
    if (Math.abs(box.right - reach) > 0.05) {
      Object.assign(box, { left: -reach, right: reach, top: reach, bottom: -reach, far: Math.max(70, reach * 4) });
      box.updateProjectionMatrix();
    }
    $('#near').hidden = !needs.ride() || hero.state !== 'free' || faceCam || (document.body.classList.contains('touch') ? document.body.classList.contains('sheet') : !$('[data-panel=kendaraan]').hidden) || Math.hypot(p.x - car.position.x, p.z - car.position.z) > car.size.z / 2 + 1.6;
    feet.visible = !riding();
    feet.scale.setScalar(near());
    feet.position.set(spot.x, p.y + 0.006, spot.z);
  }
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let turn = 0;
  const alone = () => { // in the library he stands on the dark tile without the park
    const sky = scene.background, was = scene.children.map((c) => [c, c.visible]);
    for (const c of scene.children) c.visible = c === hero.object || c.isLight || c === sun.target;
    scene.background = null; renderer.setClearColor(0, 0);
    renderer.render(scene, camera);
    scene.background = sky; for (const [c, v] of was) c.visible = v;
  };
  const draw = () => { if (!$('#gallery').hidden) { if ($('#win').classList.contains('live')) alone(); } else if (!bedah.draw()) renderer.render(scene, camera); };
  let last = performance.now();
  let slow = 0;
  const ease = (ms) => { // a phone that can't keep up gets fewer pixels, not a stutter
    slow = slow * 0.96 + ms * 0.04;
    if (slow < 36 || renderer.getPixelRatio() <= 1) return;
    renderer.setPixelRatio(Math.max(renderer.getPixelRatio() * 0.8, 1));
    slow = 0;
  };
  const frame = (now) => { if (!$('#gallery').hidden && !lib.stageSeen) { last = now; return; } ease(Math.min(now - last, 100)); step(Math.min((now - last) / 1000, 0.1)); last = now; draw(); };
  renderer.setAnimationLoop(frame);
  window.demo = { arena: (on) => challenge(on), race: () => race, hero, car, house, choose, gallery, cam, world, step, draw, renderer, camera, frame }; // handy in the console and for tests
  for (const k of ['bangunan', 'kendaraan', 'perabot', 'lapak', 'properti', 'perintilan']) {
    const one = wanted.find((w) => w.jenis === k);
    if (one) await choose(one.id);
  }
  mark();
  showActivity(hero);
  gallery(!wanted.length);
  $('#stage').classList.add('live');
  $('#load').hidden = true;
  ready = { choose, close: () => gallery(false) };
  lib.say(null);
  if (waiting) ready[waiting[0]](waiting[1]);
  else if (!wanted.length && !still) run('wave');
}

start().catch(failed);
