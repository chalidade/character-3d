#!/usr/bin/env node
// Put everything a page needs inside the page: web/pakai.js and the models it names. The result opens anywhere, also offline.
//   node tools/satu-halaman.mjs halaman.html jadi.html
// Needs only Node 18 and a clone of this repo; a clone without its large files is enough, as git then fetches the few that are used.
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { bentuk, naskah, TANPA_BADAN } from './naskah.mjs';

const root = new URL('..', import.meta.url), here = fileURLToPath(root);
const read = (path) => existsSync(new URL(path, root)) ? readFileSync(new URL(path, root)) : execFileSync('git', ['show', `HEAD:${path}`], { cwd: here, maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'inherit'] });
const [from, to] = process.argv.slice(2);
if (!from || !to) { console.error('Pakai: node tools/satu-halaman.mjs halaman.html jadi.html'); process.exit(1); }

const html = readFileSync(from, 'utf8'), list = JSON.parse(read('web/daftar.json')), tag = /<script\b[^>]*\bsrc=["'][^"']*\/?pakai\.js["'][^>]*>\s*<\/script>/;
if (!tag.test(html)) { console.error(`${from} tidak memuat pakai.js. Contoh: <script src="https://cdn.jsdelivr.net/npm/character-3d@1/pakai.js"></script>`); process.exit(1); }
const ids = [...new Set([...html.matchAll(/(["'`])([a-z0-9-]+)\1/g)].map((m) => m[2]))].filter((id) => Object.hasOwn(list, id));
const parts = [read('web/pakai.js').toString()];
if (ids.some((id) => list[id][2])) parts.push(naskah('_gerak', await bentuk(TANPA_BADAN(read('assets/character.glb')))));
for (const id of ids) parts.push(naskah(id, await bentuk(read(list[id][3]))));
const out = html.replace(tag, () => parts.map((p) => `<script>${p}</script>`).join('\n'));
writeFileSync(to, out);
console.log(`${to}: ${(out.length / 1e6).toFixed(1)} MB, aset di dalamnya: ${ids.join(', ') || 'tidak ada'}`);
