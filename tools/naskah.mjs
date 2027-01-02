// A model as a script: packed, written as text, and handed to web/pakai.js. Needs only Node.
import { promisify } from 'node:util';
import { gzip } from 'node:zlib';
import { slim } from './pak.mjs';

/** A GLB, packed, as base64. */
export const bentuk = async (glb) => (await promisify(gzip)(await slim(glb), { level: 9 })).toString('base64');
export const naskah = (id, text) => `Character3D.terima(${JSON.stringify(id)},"${text}");\n`;

/** The same GLB with bones and movements, but no body. */
export function TANPA_BADAN(glb) {
  const n = glb.readUInt32LE(12), j = JSON.parse(glb.toString('utf8', 20, 20 + n)), bin = glb.subarray(28 + n), views = [], parts = [];
  let at = 0;
  const keep = new Map(), accessors = [], view = (i) => {
    const v = j.bufferViews[i], b = bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength);
    views.push({ ...v, buffer: 0, byteOffset: at }); parts.push(b, Buffer.alloc(-b.length & 3)); at += b.length + (-b.length & 3);
    return views.length - 1;
  }, seen = new Map();
  const accessor = (i) => {
    if (!keep.has(i)) { const a = { ...j.accessors[i] }; if (!seen.has(a.bufferView)) seen.set(a.bufferView, view(a.bufferView)); a.bufferView = seen.get(a.bufferView); keep.set(i, accessors.push(a) - 1); }
    return keep.get(i);
  };
  for (const a of j.animations) {
    a.channels = a.channels.filter((c) => c.target.path !== 'weights'); // faces that are not there
    for (const s of a.samplers) { s.input = accessor(s.input); s.output = accessor(s.output); }
  }
  for (const node of j.nodes) { delete node.mesh; delete node.skin; }
  for (const k of ['meshes', 'skins', 'materials', 'textures', 'images', 'samplers', 'extensionsUsed', 'extensionsRequired']) delete j[k];
  Object.assign(j, { accessors, bufferViews: views, buffers: [{ byteLength: at }] });
  let text = Buffer.from(JSON.stringify(j)); text = Buffer.concat([text, Buffer.alloc(-text.length & 3, 32)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8);
  head.write('glTF'); [2, 28 + text.length + at, text.length, 0x4E4F534A].forEach((x, i) => head.writeUInt32LE(x, 4 + 4 * i)); mid.writeUInt32LE(at); mid.writeUInt32LE(0x004E4942, 4);
  return Buffer.concat([head, text, mid, ...parts]);
}
