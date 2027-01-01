import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { isi, jumlah } from '../tools/kartu.mjs';
import { katalog } from '../tools/katalog-json.mjs';

test('katalog.json lists what demo/katalog.js has', () => {
  const saved = JSON.parse(readFileSync(new URL('../katalog.json', import.meta.url), 'utf8'));
  assert.deepEqual(saved, katalog(), 'run: node tools/katalog-json.mjs');
});

test('the README and its cards show the right numbers', () => {
  assert.ok(readFileSync(new URL('../README.md', import.meta.url), 'utf8').includes(isi()), 'run: node tools/kartu.mjs');
  for (const [jenis, n] of Object.entries(jumlah())) assert.match(readFileSync(new URL(`../docs/kartu/jenis-${jenis}.svg`, import.meta.url), 'utf8').slice(0, 200), new RegExp(`aria-label="${n} `), 'run: node tools/kartu.mjs');
});

test('the licence says the same thing everywhere', () => {
  const say = 'Gratis dipakai, termasuk untuk karya yang kamu jual, asal menulis kredit. Yang tidak boleh: menjual aset 3D-nya.';
  for (const f of ['LICENSE.md', 'README.md', 'docs/pakai.md', 'AGENTS.md', 'katalog.json', 'demo/index.html']) assert.ok(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8').includes(say), f);
});
