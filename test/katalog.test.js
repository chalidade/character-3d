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
