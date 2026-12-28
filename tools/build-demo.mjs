// Bundle the demo into dist/: a page, the models it can load, their pictures and the sky.
import { build } from 'esbuild';
import { cp, mkdir, readFile, writeFile } from 'node:fs/promises';
import { KATALOG } from '../demo/katalog.js';

const root = new URL('..', import.meta.url);
const js = await build({ entryPoints: [new URL('demo/main.js', root).pathname], bundle: true, minify: true, format: 'esm', write: false });
const html = (await readFile(new URL('demo/index.html', root), 'utf8'))
  .replace('data-assets="../assets/"', 'data-assets="./assets/"')
  .replace('<script type="module" src="./main.js"></script>',
    () => `<script type="module">${js.outputFiles[0].text.replaceAll('</script', '<\\/script')}</script>`);
await mkdir(new URL('dist/', root), { recursive: true });
await writeFile(new URL('dist/index.html', root), html);
await Promise.all([
  cp(new URL('demo/park.hdr.jpg', root), new URL('dist/park.hdr.jpg', root)),
  cp(new URL('demo/pindah.html', root), new URL('dist/pindah.html', root)),      // simpanan game dari alamat lama
  ...KATALOG.filter((k) => k.file).map((k) => cp(new URL(`assets/${k.file}`, root), new URL(`dist/assets/${k.file}`, root))),
  ...KATALOG.map((k) => cp(new URL(`demo/gambar/${k.id}.jpg`, root), new URL(`dist/gambar/${k.id}.jpg`, root))),
]);
console.log(`dist/index.html dan ${KATALOG.length} model`);
