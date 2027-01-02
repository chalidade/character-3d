#!/usr/bin/env node
// Masukkan pakai.js dan semua aset yang dipakai ke dalam halaman. Tidak butuh internet dan tidak butuh npm.
//   node rakit.mjs halaman.html jadi.html
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';

const here = new URL('.', import.meta.url), read = (f) => readFileSync(new URL(f, here), 'utf8');
const [from = 'halaman.html', to = 'jadi.html'] = process.argv.slice(2);
const html = readFileSync(from, 'utf8'), tag = /<script\b[^>]*\bsrc=["'][^"']*pakai\.js["'][^>]*>\s*<\/script>/;
if (!tag.test(html)) { console.error(`${from} harus berisi baris ini: <script src="pakai.js"></script>`); process.exit(1); }
const ada = readdirSync(new URL('aset/', here)).filter((f) => f.endsWith('.js')).map((f) => f.slice(0, -3));
const dipakai = ada.filter((id) => id !== '_gerak' && new RegExp(`(["'\`])${id}\\1`).test(html));
const parts = [read('pakai.js'), ...(existsSync(new URL('aset/_gerak.js', here)) ? [read('aset/_gerak.js')] : []), ...dipakai.map((id) => read(`aset/${id}.js`))];
const out = html.replace(tag, () => parts.map((p) => `<script>${p}</script>`).join('\n'));
writeFileSync(to, out);
console.log(`${to}: ${(out.length / 1e6).toFixed(1)} MB, aset di dalamnya: ${dipakai.join(', ') || 'tidak ada'} (yang tersedia: ${ada.filter((id) => id !== '_gerak').join(', ')})`);
