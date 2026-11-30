export const SCHEMA = 'nkdpk-selection-v1';

export function filterAssets(assets, filters = {}) {
  const terms = String(filters.search || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
  return assets.filter(asset =>
    (!filters.direction || asset.direction === filters.direction) &&
    (!filters.round || asset.round === filters.round) &&
    (!filters.type || asset.type === filters.type) &&
    (!filters.status || asset.status === filters.status) &&
    terms.every(term => [asset.id, asset.title, asset.direction, asset.round, asset.status, ...(asset.aliases || [])].join(' ').toLowerCase().includes(term))
  );
}

export function moveSelection(items, id, offset) {
  const next = items.map(item => ({...item}));
  const index = next.findIndex(item => item.id === id);
  const destination = index + offset;
  if (index < 0 || destination < 0 || destination >= next.length) return next;
  const [item] = next.splice(index, 1);
  next.splice(destination, 0, item);
  return next;
}

export function exportSelection(catalog, items, title, createdAt = new Date().toISOString()) {
  const byId = new Map(catalog.assets.map(asset => [asset.id, asset]));
  return {
    schema: SCHEMA,
    catalogVersion: catalog.version,
    exportedAt: createdAt,
    title: String(title || 'NakedPak / discussion selection').slice(0, 180),
    items: items.map((item, index) => {
      const asset = byId.get(item.id);
      if (!asset) throw new Error(`Unknown piece: ${item.id}`);
      return {order: index + 1, id: asset.id, sha256: asset.sha256, title: asset.title, direction: asset.direction, round: asset.round, original: asset.original, notes: String(item.notes || '').slice(0, 4000)};
    })
  };
}

export function importSelection(data, catalog, {strict = true} = {}) {
  if (!data || data.schema !== SCHEMA || !Array.isArray(data.items)) throw new Error('Choose a selection JSON exported from this library.');
  if (data.items.length > 10000) throw new Error('This selection is too large.');
  const byId = new Map(catalog.assets.map(asset => [asset.id, asset]));
  const seen = new Set();
  const skipped = [];
  const items = [];
  for (const item of data.items) {
    if (!item || typeof item.id !== 'string' || seen.has(item.id)) throw new Error('Selection contains an invalid or duplicate piece ID.');
    seen.add(item.id);
    const asset = byId.get(item.id);
    if (!asset || item.sha256 !== asset.sha256) {
      skipped.push(item.id);
      continue;
    }
    items.push({id: item.id, notes: String(item.notes || '').slice(0, 4000)});
  }
  if (strict && skipped.length) throw new Error(`Cannot import ${skipped.length} piece(s) with missing IDs or changed source hashes: ${skipped.slice(0, 6).join(', ')}. Your current selection is unchanged.`);
  return {title: String(data.title || 'NakedPak / discussion selection').slice(0, 180), items, skipped};
}
