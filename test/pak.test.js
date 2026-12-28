import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { pathToFileURL } from 'node:url';
import { gunzipSync } from 'node:zlib';
import { pack } from '../tools/pak.mjs';
import { join } from '../demo/pak.js';

test('a packed model comes back byte for byte', async () => {
  const from = new URL('../assets/', import.meta.url), files = ['character.glb', 'motor-ojek-paket.glb', 'motor-sate-keliling.glb'];
  const dir = await mkdtemp(`${tmpdir()}/pak-`), to = pathToFileURL(`${dir}/isi/`);
  try {
    const list = await pack(files, from, to), open = async (path) => gunzipSync(await readFile(new URL(path, to)));
    assert.ok(list['motor-sate-keliling.glb'].length > 1, 'the two motorbikes share parts');
    for (const file of files) {
      const parts = await Promise.all(list[file].slice(1).map(async ([place, name]) => [place, await open(`bagian/${name}.pak`)]));
      assert.ok(Buffer.from(join(await open(file.replace('.glb', '.pak')), parts)).equals(await readFile(new URL(file, from))), file);
    }
  } finally { await rm(dir, { recursive: true }); }
});
