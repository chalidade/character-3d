// Bundle the demo into one self-contained HTML file: dist/index.html
import { build } from 'esbuild';
import { mkdir, readFile, writeFile } from 'node:fs/promises';

const root = new URL('..', import.meta.url);
const js = await build({ entryPoints: [new URL('demo/main.js', root).pathname], bundle: true, minify: true, format: 'esm', write: false });
const glb = (await readFile(new URL('assets/character.glb', root))).toString('base64');
const sky = (await readFile(new URL('demo/park.hdr.jpg', root))).toString('base64');
const html = (await readFile(new URL('demo/index.html', root), 'utf8')).replace(
  '<script type="module" src="./main.js"></script>',
  () => `<script type="application/octet-stream" id="glb">${glb}</script>\n<script type="application/octet-stream" id="sky">${sky}</script>\n<script type="module">${js.outputFiles[0].text.replaceAll('</script', '<\\/script')}</script>`);
await mkdir(new URL('dist/', root), { recursive: true });
await writeFile(new URL('dist/index.html', root), html);
console.log('dist/index.html', (html.length / 1e6).toFixed(1), 'MB');
