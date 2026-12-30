import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { katalog } from '../tools/katalog-json.mjs';

test('katalog.json lists what demo/katalog.js has', () => {
  const saved = JSON.parse(readFileSync(new URL('../katalog.json', import.meta.url), 'utf8'));
  assert.deepEqual(saved, katalog(), 'run: node tools/katalog-json.mjs');
});
