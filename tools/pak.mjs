// Smaller copies of the models for the demo page that look the same: JPEG pictures get a tighter code for the same pixels, places are
// rounded to 0.03 mm and directions to 0.01 degrees, numbers are laid out so that they compress better, what several models share is kept once, and the rest is compressed.
// src/susun.js and demo/pak.js put a model together again. The models in assets/ stay as they are.
import { createHash } from 'node:crypto';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { promisify } from 'node:util';
import { gzip } from 'node:zlib';
import { execFile } from 'node:child_process';
import { shuffle } from '../src/susun.js';

const SMALLEST = 30000; // a shared part under this size is not worth a download of its own
const zip = promisify(gzip), hash = (b) => createHash('sha1').update(b).digest('hex').slice(0, 16);

/** The parts of a GLB: [start, end] of every buffer view, in order. */
function views(glb) {
  const n = glb.readUInt32LE(12), start = 28 + n;
  return (JSON.parse(glb.toString('utf8', 20, 20 + n)).bufferViews ?? [])
    .map((v) => [start + (v.byteOffset ?? 0), start + (v.byteOffset ?? 0) + v.byteLength]).sort((a, b) => a[0] - b[0]);
}

const CACHE = new URL('../node_modules/.cache/pak/', import.meta.url), WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, BYTES = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 };
const jpegtran = await import('jpegtran-bin').then((m) => m.default, () => null);

/** The same picture in fewer bytes; the picture as it was if that cannot be done here. */
const tighter = (jpeg) => new Promise((done) => {
  if (!jpegtran) return done(jpeg);
  const p = execFile(jpegtran, ['-copy', 'none', '-optimize', '-progressive'], { encoding: 'buffer', maxBuffer: 1 << 27 }, (e, out) => done(e || !out.length || out.length >= jpeg.length ? jpeg : out));
  p.stdin.on('error', () => {}); p.stdin.end(jpeg);
});

/** What was worked out before for the same bytes. */
async function remembered(key, work) {
  const at = new URL(key, CACHE);
  try { return await readFile(at); } catch { const out = await work(); await writeFile(at, out).catch(() => {}); return out; }
}

const FINE = { POSITION: 2 ** 15, NORMAL: 2 ** 13, TEXCOORD_0: 2 ** 16 }; // steps per metre, per unit and per picture width

/** The same floats without the digits that nobody can see. */
function rounded(b, fine) {
  const f = new Float32Array(Uint8Array.from(b).buffer);
  for (let i = 0; i < f.length; i++) f[i] = Math.round(f[i] * fine) / fine + 0;
  return Buffer.from(f.buffer);
}

/** A GLB with smaller pictures and its numbers laid out anew; a buffer view then says how, in extras.pak: [way, numbers side by side, bytes of each]. */
export async function slim(glb) {
  const n = glb.readUInt32LE(12), j = JSON.parse(glb.toString('utf8', 20, 20 + n)), bin = glb.subarray(28 + n), shape = new Map(), list = j.bufferViews ?? [];
  const note = (view, wide, size) => shape.set(view, shape.has(view) || list[view].byteStride ? null : [wide, size]);
  for (const a of j.accessors ?? []) {
    if (a.bufferView !== undefined) note(a.bufferView, a.byteOffset ? 0 : WIDE[a.type], BYTES[a.componentType]);
    if (a.sparse) { note(a.sparse.indices.bufferView, 1, BYTES[a.sparse.indices.componentType]); note(a.sparse.values.bufferView, WIDE[a.type], BYTES[a.componentType]); }
  }
  const fine = new Map();
  for (const { primitives } of j.meshes ?? []) for (const { attributes } of primitives) for (const name in FINE) {
    const a = j.accessors[attributes[name]]; if (a?.componentType === 5126 && a.bufferView !== undefined && !a.sparse) fine.set(a.bufferView, FINE[name]);
  }
  const jpegs = new Set((j.images ?? []).filter((i) => i.mimeType === 'image/jpeg').map((i) => i.bufferView)), parts = [];
  let at = 0;
  for (const [i, v] of list.entries()) {
    let b = bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength);
    const [wide, size] = shape.get(i) ?? [];
    if (wide && fine.has(i)) b = rounded(b, fine.get(i));
    if (jpegs.has(i)) b = await remembered(`${hash(b)}.jpg`, () => tighter(b));
    else if (wide && b.length > 2000 && b.length % (wide * size) === 0) {
      const way = (await remembered(`${hash(b)}-${wide}${size}`, async () => {
        const sizes = await Promise.all([0, 1, 2].map(async (w) => (await zip(w ? shuffle(b, w, wide, size) : b)).length)); return Buffer.from([sizes.indexOf(Math.min(...sizes))]);
      }))[0];
      if (way) { b = Buffer.from(shuffle(b, way, wide, size)); v.extras = { pak: [way, wide, size] }; }
    }
    v.byteOffset = at; v.byteLength = b.length; parts.push(b, Buffer.alloc(-b.length & 3)); at += b.length + (-b.length & 3);
  }
  if (j.buffers) j.buffers[0].byteLength = at;
  let text = Buffer.from(JSON.stringify(j)); text = Buffer.concat([text, Buffer.alloc(-text.length & 3, 32)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF'); [2, 28 + text.length + at, text.length, 0x4E4F534A].forEach((x, i) => head.writeUInt32LE(x, 4 + 4 * i)); mid.writeUInt32LE(at); mid.writeUInt32LE(0x004E4942, 4);
  return Buffer.concat([head, text, mid, ...parts]);
}

/** Run `job` over a list, a few at a time. */
async function each(list, job) {
  const rest = [...list.entries()];
  await Promise.all(Array.from({ length: 4 }, async () => { for (let next; (next = rest.shift());) await job(next[1], next[0]); }));
}

/**
 * Write a .pak for every GLB, and the parts they share.
 * @returns {Promise<Record<string, [number, ...[number, string, number][]]>>} by file: size of its .pak, then place, name and size of each shared part
 */
export async function pack(files, from, to) {
  await rm(to, { recursive: true, force: true });
  await mkdir(new URL('bagian/', to), { recursive: true });
  await mkdir(CACHE, { recursive: true });
  const small = await mkdtemp(join(tmpdir(), 'slim-')), kept = new Map(files.map((f, i) => [f, join(small, `${i}.glb`)])), read = (file) => readFile(kept.get(file));
  await each(files, async (file) => writeFile(kept.get(file), await slim(await readFile(new URL(file, from)))));
  const owners = new Map(); // of every part, by hash
  await each(files, async (file, i) => {
    const glb = await read(file);
    for (const [a, b] of views(glb)) {
      const h = hash(glb.subarray(a, b));
      if (!owners.has(h)) owners.set(h, new Set());
      owners.get(h).add(i);
    }
  });
  const list = {}, written = new Set();
  await each(files, async (file) => {
    const glb = await read(file), runs = [];
    for (const [a, b] of views(glb)) { // neighbours shared by the same models travel together
      const who = [...owners.get(hash(glb.subarray(a, b)))].sort((p, q) => p - q).join(), last = runs.at(-1);
      if (last?.who === who && a - last.b < 4) last.b = b;
      else if (!last || a >= last.b) runs.push({ a, b, who });
    }
    const shared = runs.filter((r) => r.who.includes(',') && r.b - r.a >= SMALLEST);
    const parts = [], own = [];
    let at = 0;
    for (const { a, b } of shared) {
      const part = glb.subarray(a, b), name = hash(part);
      own.push(glb.subarray(at, a)); at = b;
      const packed = await zip(part);
      if (!written.has(name)) { written.add(name); await writeFile(new URL(`bagian/${name}.pak`, to), packed); }
      parts.push([a, name, packed.length]);
    }
    own.push(glb.subarray(at));
    const packed = await zip(Buffer.concat(own));
    await writeFile(new URL(file.replace(/\.glb$/, '.pak'), to), packed);
    list[file] = [packed.length, ...parts];
  });
  await rm(small, { recursive: true, force: true });
  return list;
}
