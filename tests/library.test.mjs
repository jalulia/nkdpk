import test from 'node:test';
import assert from 'node:assert/strict';
import {filterAssets, moveSelection, exportSelection, importSelection} from '../library/selection.mjs';

const catalog = {version: '2026-11-30-v01', assets: [
  {id: 'A001', title: 'Gosh window carton', direction: 'Gosh', round: 'Reference Reset v04', type: 'raster', status: 'study', sha256: 'aaa', original: 'originals/a.png'},
  {id: 'A002', title: 'Yellow mailer', direction: 'Archive', round: 'v01', type: 'raster', status: 'archive', sha256: 'bbb', original: 'originals/b.png'},
  {id: 'A003', title: 'Abra lettering', direction: 'Abra', round: 'Board read v06', type: 'vector', status: 'study', sha256: 'ccc', original: 'originals/c.svg'}
]};
test('search combines words and filters while retaining archive access', () => {
  assert.deepEqual(filterAssets(catalog.assets, {search: 'gosh v04'}).map(a => a.id), ['A001']);
  assert.deepEqual(filterAssets(catalog.assets, {type: 'vector', status: 'study'}).map(a => a.id), ['A003']);
  assert.deepEqual(filterAssets(catalog.assets, {status: 'archive'}).map(a => a.id), ['A002']);
  assert.equal(filterAssets(catalog.assets, {search: 'not present'}).length, 0);
});
test('moving a selected piece preserves its notes and the input list', () => {
  const source = [{id: 'A001', notes: 'Keep window'}, {id: 'A002', notes: 'Compare'}];
  const moved = moveSelection(source, 'A002', -1);
  assert.deepEqual(moved, [source[1], source[0]]);
  assert.equal(source[0].id, 'A001');
  assert.deepEqual(moveSelection(source, 'A001', -1), source);
});
test('selection export/import round trip preserves order, notes and source identity', () => {
  const items = [{id: 'A003', notes: 'Lettering\nKeep this form'}, {id: 'A001', notes: 'Compare carton'}];
  const data = exportSelection(catalog, items, 'My master', '2026-11-30T12:00:00Z');
  assert.equal(data.catalogVersion, catalog.version);
  assert.deepEqual(data.items.map(x => [x.order, x.sha256]), [[1, 'ccc'], [2, 'aaa']]);
  assert.deepEqual(importSelection(JSON.parse(JSON.stringify(data)), catalog), {title: 'My master', items, skipped: []});
});
test('imports reject changed hashes, unknown IDs, duplicate IDs and wrong schema', () => {
  const original = exportSelection(catalog, [{id: 'A001', notes: ''}], 'Master');
  const changed = structuredClone(original); changed.items[0].sha256 = 'different';
  assert.throws(() => importSelection(changed, catalog), /changed source hashes/);
  const missing = structuredClone(original); missing.items[0].id = 'A999';
  assert.throws(() => importSelection(missing, catalog), /missing IDs/);
  const duplicate = structuredClone(original); duplicate.items.push(duplicate.items[0]);
  assert.throws(() => importSelection(duplicate, catalog), /duplicate/);
  assert.throws(() => importSelection({items: []}, catalog), /exported from this library/);
  assert.deepEqual(importSelection(changed, catalog, {strict: false}).skipped, ['A001']);
});
