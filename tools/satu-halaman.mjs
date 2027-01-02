#!/usr/bin/env node
// Put everything a page needs inside the page: web/pakai.js and the models it names. The result opens anywhere, also offline.
//   node tools/satu-halaman.mjs halaman.html jadi.html
// A character of your own goes in too: write muat('./budi.glb') and put the file next to the page.
// Needs only Node 18 and a clone of this repo; a clone without its large files is enough, as git then fetches the few that are used.
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { bentuk, naskah } from './naskah.mjs';

const root = new URL('..', import.meta.url), here = fileURLToPath(root);
const read = (path) => existsSync(new URL(path, root)) ? readFileSync(new URL(path, root)) : execFileSync('git', ['show', `HEAD:${path}`], { cwd: here, maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'inherit'] });
const [from, to] = process.argv.slice(2);
if (!from || !to) { console.error('Pakai: node tools/satu-halaman.mjs halaman.html jadi.html'); process.exit(1); }

const html = readFileSync(from, 'utf8'), list = JSON.parse(read('web/daftar.json')), tag = /<script\b[^>]*\bsrc=["'][^"']*\/?pakai\.js["'][^>]*>\s*<\/script>/;
if (!tag.test(html)) { console.error(`${from} tidak memuat pakai.js. Contoh: <script src="https://cdn.jsdelivr.net/npm/character-3d@1/pakai.js"></script>`); process.exit(1); }
const ids = [...new Set([...html.matchAll(/(["'`])([a-z0-9-]+)\1/g)].map((m) => m[2]))].filter((id) => Object.hasOwn(list, id));
const own = [...new Set([...html.matchAll(/(["'`])([^"'`\n]+\.glb)\1/gi)].map((m) => m[2]))];
for (const file of own) { // checked here, where the reason can still be told
  const at = resolve(dirname(from), file), b = existsSync(at) && readFileSync(at);
  if (!b) { console.error(`File ${file} tidak ada di folder ${dirname(resolve(from))}.`); process.exit(1); }
  if (b.toString('latin1', 0, 4) !== 'glTF' || !JSON.parse(b.toString('utf8', 20, 20 + b.readUInt32LE(12))).nodes?.some((n) => n.name === 'Hips')) { console.error(`${file} bukan karakter dari character-3d: rangkanya tidak ditemukan.`); process.exit(1); }
}
const parts = [read('web/pakai.js').toString()];
if (own.length || ids.some((id) => list[id][2])) parts.push(read('web/gerak.js').toString());
for (const id of ids) parts.push(naskah(id, await bentuk(read(list[id][3]))));
for (const file of own) parts.push(naskah(file, await bentuk(readFileSync(resolve(dirname(from), file)))));
const out = html.replace(tag, () => parts.map((p) => `<script>${p}</script>`).join('\n'));
writeFileSync(to, out);
console.log(`${to}: ${(out.length / 1e6).toFixed(1)} MB, aset di dalamnya: ${[...ids, ...own].join(', ') || 'tidak ada'}`);
