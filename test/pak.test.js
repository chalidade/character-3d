import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { pathToFileURL } from 'node:url';
import { gunzipSync } from 'node:zlib';
import { pack } from '../tools/pak.mjs';
import { join, restore } from '../demo/pak.js';

const open = (glb) => { const n = glb.readUInt32LE(12), j = JSON.parse(glb.toString('utf8', 20, 20 + n)); return [j, (i) => glb.subarray(28 + n + (j.bufferViews[i].byteOffset ?? 0)).subarray(0, j.bufferViews[i].byteLength)]; };

test('a packed model comes back with the same numbers (places within 0.02 mm), pictures of the same size, and the same description', async () => {
  const from = new URL('../assets/', import.meta.url), files = ['character.glb', 'motor-ojek-paket.glb', 'motor-sate-keliling.glb'];
  const dir = await mkdtemp(`${tmpdir()}/pak-`), to = pathToFileURL(`${dir}/isi/`);
  try {
    const list = await pack(files, from, to), get = async (path) => gunzipSync(await readFile(new URL(path, to)));
    for (const file of files) {
      const parts = await Promise.all(list[file].slice(1).map(async ([place, name]) => [place, await get(`bagian/${name}.pak`)]));
      const [was, old] = open(await readFile(new URL(file, from))), [is, now] = open(Buffer.from(restore(join(await get(file.replace('.glb', '.pak')), parts))));
      const jpeg = new Set(was.images.filter((i) => i.mimeType === 'image/jpeg').map((i) => i.bufferView)), size = (b) => { for (let i = 2; ; i += 2 + b.readUInt16BE(i + 2)) if ([0xc0, 0xc1, 0xc2].includes(b[i + 1])) return b.readUInt32BE(i + 5); };
      const fine = new Map(was.meshes.flatMap((m) => m.primitives).flatMap(({ attributes: a }) => [[a.POSITION, 2e-5], [a.NORMAL, 7e-5], [a.TEXCOORD_0, 1e-5]]).filter(([a]) => was.accessors[a]?.componentType === 5126).map(([a, off]) => [was.accessors[a].bufferView, off]));
      const floats = (b) => new Float32Array(Uint8Array.from(b).buffer), near = (a, b, off) => a.length === b.length && a.every((x, i) => Math.abs(x - b[i]) <= off);
      for (const i of was.bufferViews.keys()) if (jpeg.has(i)) assert.equal(size(now(i)), size(old(i))); else if (fine.has(i)) assert.ok(near(floats(now(i)), floats(old(i)), fine.get(i)), `${file} ${i}`); else assert.ok(now(i).equals(old(i)), `${file} ${i}`);
      const rest = (j) => ({ ...j, buffers: 0, bufferViews: 0 }); assert.deepEqual(rest(is), rest(was));
    }
  } finally { await rm(dir, { recursive: true }); }
});
