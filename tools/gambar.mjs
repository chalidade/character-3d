// Pictures for the library: every asset alone on a see-through background, demo/gambar/<id>.webp.
//   node tools/gambar.mjs --semua        all that have no picture yet
//   node tools/gambar.mjs becak pocong   these, again
// Needs Playwright with Chromium. Each model is drawn on white and on black; the difference is how see-through a pixel is.
import { createRequire } from 'node:module';
import { existsSync } from 'node:fs';
import { writeFile } from 'node:fs/promises';
import { createServer } from 'vite';
import { KATALOG } from '../demo/katalog.js';

const need = (name) => { try { return createRequire(import.meta.url)(name); } catch { return createRequire('/')(name); } };
const { chromium } = need('playwright');
const root = new URL('..', import.meta.url);
const out = (id) => new URL(`demo/gambar/${id}.webp`, root);
const asked = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const list = KATALOG.filter((k) => k.file && (asked.length ? asked.includes(k.id) : !existsSync(out(k.id))));
const KIND = { kendaraan: 'car', bangunan: 'house', perabot: 'thing', lapak: 'thing', properti: 'thing', perintilan: 'thing' };

const server = await createServer({ root: root.pathname, logLevel: 'error', server: { port: 5197, host: '127.0.0.1', hmr: false, watch: null } });
await server.listen();
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const SIDE = 720, SIZE = 480;

async function studio() {
  const page = await (await browser.newContext({ viewport: { width: SIDE, height: SIDE }, deviceScaleFactor: 1 })).newPage();
  await page.goto('http://127.0.0.1:5197/demo/#pemuda');
  await page.waitForFunction(() => window.demo && document.querySelector('#load').hidden, null, { timeout: 120000 });
  await page.evaluate(async () => {
    demo.renderer.setAnimationLoop(null);
    const src = await (await fetch('/demo/main.js')).text();
    const T = window.T = await import(src.match(/from "(\/node_modules\/\.vite\/deps\/three\.js[^"]*)"/)[1]); // the copy of three the page itself uses
    const scene = window.S = demo.hero.object.parent;
    window.sun = scene.children.find((o) => o.isDirectionalLight);
    const floor = window.floor = new T.Mesh(new T.PlaneGeometry(400, 400), new T.ShadowMaterial({ opacity: 0.2 }));
    floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  });
  return page;
}

const shoot = (page, id, kind) => page.evaluate(async ([id, kind, SIDE, SIZE]) => {
  await demo.choose(id);
  for (let i = 0; i < 25; i++) demo.step(0.05);
  const t = { hero: demo.hero, car: demo.car, house: demo.house, thing: demo.thing }[kind], o = t.object;
  const keep = new Set([o, sun, sun.target, floor]), was = S.children.map((c) => [c, c.visible]);
  for (const c of S.children) c.visible = keep.has(c);
  o.updateMatrixWorld(true);
  const box = new T.Box3().setFromObject(o), c = box.getCenter(new T.Vector3()), s = box.getSize(new T.Vector3());
  if (kind === 'hero') s.x = Math.max(s.x, 0.5);
  const R = 0.5 * s.length(), cam = demo.camera, h = t.heading ?? 0;
  const [yaw, pitch] = { hero: [h + 0.35, 0.07], car: [h - 0.8, 0.17], house: [-0.55, 0.2], thing: [h + 0.45, 0.22] }[kind];
  Object.assign(cam, { fov: 26, aspect: 1, near: R / 50, far: R * 60 }); cam.clearViewOffset(); cam.updateProjectionMatrix();
  const d = R / Math.sin(13 * Math.PI / 180) * (kind === 'hero' ? 1.02 : 0.93);
  cam.position.set(c.x + Math.sin(yaw) * Math.cos(pitch) * d, c.y + Math.sin(pitch) * d, c.z + Math.cos(yaw) * Math.cos(pitch) * d); cam.lookAt(c);
  floor.position.y = box.min.y + 0.002;
  sun.target.position.copy(c); sun.position.set(c.x + Math.sin(yaw + 0.8) * R * 2.2, c.y + R * 6, c.z + Math.cos(yaw + 0.8) * R * 2.2); sun.shadow.radius = 7;
  Object.assign(sun.shadow.camera, { left: -R * 1.6, right: R * 1.6, top: R * 1.6, bottom: -R * 1.6, near: 0.1, far: R * 14 }); sun.shadow.camera.updateProjectionMatrix();
  const grab = (colour) => {
    S.background = new T.Color(colour); demo.renderer.render(S, cam);
    const g = Object.assign(document.createElement('canvas'), { width: SIDE, height: SIDE }).getContext('2d');
    g.drawImage(demo.renderer.domElement, 0, 0, SIDE, SIDE); return g.getImageData(0, 0, SIDE, SIDE).data;
  };
  const sky = S.background;
  const take = () => {
    const W = grab('#ffffff'), B = grab('#000000'), white = W[0] / 255 || 1, px = new ImageData(SIDE, SIDE);
    let x0 = SIDE, y0 = SIDE, x1 = -1, y1 = -1;
    for (let i = 0; i < W.length; i += 4) {
      const a = Math.min(1, Math.max(0, 1 - (W[i] - B[i] + W[i + 1] - B[i + 1] + W[i + 2] - B[i + 2]) / (765 * white)));
      for (let k = 0; k < 3; k++) px.data[i + k] = a > 0.004 ? Math.min(255, B[i + k] / a) : 0;
      px.data[i + 3] = a * 255;
      if (a > 0.5) { const x = (i / 4) % SIDE, y = Math.floor(i / 4 / SIDE); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    }
    return { px, x0, y0, x1, y1 };
  };
  let shot = take(), view = [0, 0, SIDE];
  for (let n = 0; n < 3 && shot.x1 >= 0; n++) { // the box of a model can be far off what is seen of it: frame what was drawn
    const { x0, y0, x1, y1 } = shot, size = Math.max(x1 - x0, y1 - y0) + 1, cut = !x0 || !y0 || x1 === SIDE - 1 || y1 === SIDE - 1;
    if (!cut && size > SIDE * 0.72 && size < SIDE * 0.9) break;
    const k = view[2] / SIDE, side = (cut ? size * 1.5 : size / 0.82) * k;
    view = [view[0] + (x0 + x1 + 1) / 2 * k - side / 2, view[1] + (y0 + y1 + 1) / 2 * k - side / 2, side];
    cam.setViewOffset(SIDE, SIDE, ...view, side); cam.updateProjectionMatrix();
    shot = take();
  }
  cam.clearViewOffset(); cam.updateProjectionMatrix();
  const { px } = shot;
  if (shot.x1 - shot.x0 < SIDE * 0.2 && shot.y1 - shot.y0 < SIDE * 0.2) throw new Error('nothing to see');
  S.background = sky; for (const [c2, v] of was) c2.visible = v;
  const big = Object.assign(document.createElement('canvas'), { width: SIDE, height: SIDE }); big.getContext('2d').putImageData(px, 0, 0);
  const small = Object.assign(document.createElement('canvas'), { width: SIZE, height: SIZE }), g = small.getContext('2d');
  g.imageSmoothingQuality = 'high'; g.drawImage(big, 0, 0, SIZE, SIZE);
  return small.toDataURL('image/webp', 0.86);
}, [id, kind, SIDE, SIZE]);

let done = 0, failed = [];
await Promise.all(Array.from({ length: Math.min(4, list.length) }, async (_, n) => {
  let page = await studio();
  for (let i = n; i < list.length; i += 4) {
    const k = list[i];
    try {
      const url = await Promise.race([shoot(page, k.id, KIND[k.jenis] ?? 'hero'), new Promise((_, no) => setTimeout(() => no(new Error('terlalu lama')), 90000))]);
      await writeFile(out(k.id), Buffer.from(url.split(',')[1], 'base64')); done++;
    } catch (e) { failed.push(k.id); console.log('gagal', k.id, String(e.message).slice(0, 120)); await page.close().catch(() => {}); page = await studio(); }
    if (done % 25 === 0) console.log(`${done} dari ${list.length}`);
  }
}));
console.log(`${done} gambar jadi${failed.length ? `, gagal: ${failed.join(' ')}` : ''}`);
await browser.close(); await server.close();
