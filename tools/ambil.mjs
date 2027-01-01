#!/usr/bin/env node
// Fetch assets of character-3d into your own project, without cloning the 2 GB repo. Needs only Node 18 or newer.
//   node ambil.mjs --cari becak           look for assets by name
//   node ambil.mjs --jenis hantu          list one kind
//   node ambil.mjs becak kuntilanak       download them to ./aset-3d (or --ke <folder>)
import { mkdir, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

const RAW = process.env.CHARACTER_3D ?? 'https://raw.githubusercontent.com/chalidade/character-3d/main/'; // another copy of the repo, for trying this out
const args = process.argv.slice(2), ids = [];
let folder = 'aset-3d', find = null, kind = null;
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--ke') folder = args[++i]; else if (args[i] === '--cari') find = args[++i] ?? ''; else if (args[i] === '--jenis') kind = args[++i] ?? ''; else ids.push(args[i]);
}
const get = async (path) => { const r = await fetch(RAW + path); if (!r.ok) throw new Error(`${path}: ${r.status}`); return r; };
const data = await (await get('katalog.json')).json();
const mb = (n) => `${(n / 1e6).toFixed(1)} MB`;
const line = (a) => `${a.id.padEnd(30)} ${a.jenis.padEnd(11)} ${a.kelas.padEnd(10)} ${mb(a.ukuran).padStart(8)}  ${a.nama}`;

if (find !== null || kind !== null || !ids.length) {
  const words = (find ?? '').toLowerCase().split(/\s+/).filter(Boolean);
  const found = data.aset.filter((a) => (!kind || a.jenis === kind) && words.every((w) => `${a.id} ${a.nama} ${a.jenis}`.toLowerCase().includes(w)));
  if (find === null && kind === null) console.log(`Pakai: node ambil.mjs <id> [<id> ...] [--ke folder] | --cari <kata> | --jenis <${Object.keys(data.jenis).join('|')}>\n`);
  console.log(found.map(line).join('\n') || 'Tidak ada yang cocok.');
  console.log(`\n${found.length} aset. Lihat semuanya di ${data.halaman}`);
  process.exit(0);
}

const picked = ids.map((id) => data.aset.find((a) => a.id === id) ?? (console.error(`Tidak ada aset "${id}". Cari dengan: node ambil.mjs --cari ${id.split('-')[0]}`), process.exit(1)));
const files = new Set(['LICENSE.md', 'CREDITS.md']);
for (const a of picked) {
  files.add(a.file); files.add(data.modul[a.kelas]);
  if (a.gerak) files.add(a.gerak);
  if (a.kelas === 'Character') { files.add('src/materials.js'); files.add('src/motion.js'); files.add('src/solid.js'); files.add('src/skin.js'); files.add('src/fur.js'); }
  if (a.kelas === 'Furniture') files.add('src/building.js');
}
for (const path of files) {
  const to = join(folder, path.replace(/^assets\//, ''));
  await mkdir(dirname(to), { recursive: true });
  await writeFile(to, Buffer.from(await (await get(path)).arrayBuffer()));
  console.log(`✓ ${to}`);
}
console.log(`\nSelesai. Butuh three.js (npm install three). Contoh pemakaian: ${data.panduan}\n\nLisensi: ${data.lisensi}\nKredit yang ditulis: ${data.kredit}`);
