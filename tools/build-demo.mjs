// Bundle the demo into dist/: a page, the models it can load, their pictures and the sky.
import { build } from 'esbuild';
import { existsSync } from 'node:fs';
import { cp, mkdir, readFile, writeFile } from 'node:fs/promises';
import { KATALOG } from '../demo/katalog.js';
import { pack } from './pak.mjs';

const root = new URL('..', import.meta.url);
const js = await build({ entryPoints: [new URL('demo/main.js', root).pathname], bundle: true, minify: true, format: 'esm', write: false });
const models = [...new Set(KATALOG.map((k) => k.file).filter(Boolean))];
const pak = await pack(models, new URL('assets/', root), new URL('dist/assets/', root)); // the originals are over the 1 GB a page may hold
// Counts visits without cookies, in the owner's Cloudflare account. Only the published page has it, so local runs are not counted.
const hitung = `<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{"token": "a77cc21795954a47bd0fda5ac5fef200"}'></script>`;
const html = (await readFile(new URL('demo/index.html', root), 'utf8'))
  .replace('data-assets="../assets/"', 'data-assets="./assets/"').replace('data-web="../web/"', 'data-web="./web/"')
  .replace('<script type="module" src="./main.js"></script>',
    () => `<script>window.PAK=${JSON.stringify(pak)}</script><script type="module">${js.outputFiles[0].text.replaceAll('</script', '<\\/script')}</script>${hitung}`);
await mkdir(new URL('dist/', root), { recursive: true });
await writeFile(new URL('dist/index.html', root), html);
await Promise.all([
  cp(new URL('demo/park.hdr.jpg', root), new URL('dist/park.hdr.jpg', root)),
  cp(new URL('demo/huruf/', root), new URL('dist/huruf/', root), { recursive: true }),
  cp(new URL('demo/pratinjau.jpg', root), new URL('dist/pratinjau.jpg', root)),
  cp(new URL('docs/video/peluncuran.mp4', root), new URL('dist/video/peluncuran.mp4', root)), // the README links to it here, where a browser plays it
  cp(new URL('katalog.json', root), new URL('dist/katalog.json', root)),          // the same list for programs and AI assistants
  ...['web/pakai.js', 'web/gerak.js', 'web/rakit.mjs', 'web/panduan-zip.txt', 'web/daftar.json', 'web/panduan.txt'].map((f) => cp(new URL(f, root), new URL(`dist/${f}`, root))), // for the ZIP of one asset
  cp(new URL('AGENTS.md', root), new URL('dist/llms.txt', root)),
  cp(new URL('demo/pindah.html', root), new URL('dist/pindah.html', root)),      // simpanan game dari alamat lama
  ...KATALOG.map((k) => { const type = existsSync(new URL(`demo/gambar/${k.id}.webp`, root)) ? 'webp' : 'jpg'; return cp(new URL(`demo/gambar/${k.id}.${type}`, root), new URL(`dist/gambar/${k.id}.${type}`, root)); }), // the cut-out, or the older photo where there is none yet
]);
const shared = new Map(Object.values(pak).flatMap(([, ...parts]) => parts.map(([, name, size]) => [name, size])));
const size = Object.values(pak).reduce((n, [own]) => n + own, 0) + [...shared.values()].reduce((n, s) => n + s, 0);
console.log(`dist/index.html dan ${KATALOG.length} model, ${Math.round(size / 1e6)} MB (batas GitHub Pages 1000 MB)`);
