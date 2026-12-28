// Smaller copies of the models for the demo page, without losing a byte: what several models share is kept once, the rest is
// compressed. demo/pak.js puts the original file together again. The models in assets/ stay as they are.
import { createHash } from 'node:crypto';
import { mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { promisify } from 'node:util';
import { gzip } from 'node:zlib';

const SMALLEST = 30000; // a shared part under this size is not worth a download of its own
const zip = promisify(gzip), hash = (b) => createHash('sha1').update(b).digest('hex').slice(0, 16);

/** The parts of a GLB: [start, end] of every buffer view, in order. */
function views(glb) {
  const n = glb.readUInt32LE(12), start = 28 + n;
  return (JSON.parse(glb.toString('utf8', 20, 20 + n)).bufferViews ?? [])
    .map((v) => [start + (v.byteOffset ?? 0), start + (v.byteOffset ?? 0) + v.byteLength]).sort((a, b) => a[0] - b[0]);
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
  const owners = new Map(); // of every part, by hash
  await each(files, async (file, i) => {
    const glb = await readFile(new URL(file, from));
    for (const [a, b] of views(glb)) {
      const h = hash(glb.subarray(a, b));
      if (!owners.has(h)) owners.set(h, new Set());
      owners.get(h).add(i);
    }
  });
  const list = {}, written = new Set();
  await each(files, async (file) => {
    const glb = await readFile(new URL(file, from)), runs = [];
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
  return list;
}
