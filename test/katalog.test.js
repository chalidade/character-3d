import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { isi, jumlah } from '../tools/kartu.mjs';
import { katalog } from '../tools/katalog-json.mjs';
import { berkas } from '../tools/zip.mjs';
import { daftar, pakai, panduan } from '../tools/paket.mjs';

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

test('the one-script library in web/ is up to date', async () => {
  const read = (f) => readFileSync(new URL(`../web/${f}`, import.meta.url), 'utf8'), list = daftar();
  assert.deepEqual(JSON.parse(read('daftar.json')), list, 'run: node tools/paket.mjs');
  assert.ok(read('pakai.js') === await pakai(list), 'run: node tools/paket.mjs');
  assert.equal(read('panduan-zip.txt'), panduan(list, 'zip'), 'run: node tools/paket.mjs');
  assert.equal(read('panduan.txt'), panduan(list), 'run: node tools/paket.mjs');
});

test('the download of one asset holds all that its page needs', async () => {
  for (const [id, moves] of [['bang-udin', true], ['motor-matic', false]]) {
    const files = await berkas(id), text = (f) => new TextDecoder().decode(files[f]);
    assert.equal(Boolean(files['aset/_gerak.js']), moves);
    assert.match(text('BACA-DULU.txt'), new RegExp(`muat\\('${id}'\\)`));
    assert.doesNotMatch(text('BACA-DULU.txt'), /<<|https?:/);
    assert.doesNotMatch(text('langsung-main.html'), /<script[^>]+src=/);
    assert.ok(text('langsung-main.html').includes(text(`aset/${id}.js`)));
  }
});
