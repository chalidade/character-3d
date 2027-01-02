import { gunzipSync } from 'three/addons/libs/fflate.module.js';
import { restore } from '../src/susun.js';
export { restore, shuffle, unshuffle } from '../src/susun.js';

/** Download a file. `note(bytes)` hears how much has arrived. */
export async function bytes(url, note) {
  const res = await fetch(new URL(url, document.baseURI));
  if (!res.ok) throw new Error(`${url}: ${res.status}`);
  const parts = [];
  for (const reader = res.body.getReader(); ;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value); note?.(value.length, Number(res.headers.get('content-encoding') ? 0 : res.headers.get('content-length')));
  }
  return new Blob(parts).arrayBuffer();
}

const unzip = async (b) => typeof DecompressionStream === 'undefined' ? gunzipSync(new Uint8Array(b))
  : new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());

/** Put a model together again: its own bytes, with the shared parts [place, bytes] back in between. */
export function join(own, parts) {
  const all = new Uint8Array(parts.reduce((n, [, p]) => n + p.length, own.length));
  let from = 0, to = 0;
  for (const [place, part] of parts) {
    all.set(own.subarray(from, from += place - to), to);
    all.set(part, place); to = place + part.length;
  }
  all.set(own.subarray(from), to);
  return all.buffer;
}

/** Download a model. On the page it comes packed by tools/pak.mjs, while developing it is the GLB itself. `note(megabytes, share)` hears of the progress. */
export async function model(folder, file, note) {
  let size = 0;
  const [own, ...shared] = window.PAK?.[file] ?? [];
  const total = own && shared.reduce((n, [, , s]) => n + s, own);
  const count = (n, length) => { size += n; note?.(size / 1e6, total || length ? Math.min(size / (total || length), 1) : 0); };
  if (!own) return bytes(folder + file, count);
  const get = async (path) => unzip(await bytes(folder + path, count));
  const [first, ...parts] = await Promise.all([get(file.replace(/\.glb$/, '.pak')), ...shared.map(async ([place, name]) => [place, await get(`bagian/${name}.pak`)])]);
  return restore(join(first, parts));
}
