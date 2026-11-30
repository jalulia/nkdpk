import {filterAssets, moveSelection, exportSelection, importSelection} from './selection.mjs';

const $ = id => document.getElementById(id);
const STORAGE_KEY = 'nkdpk-master-image-selection-v1';
let catalog;
let byId = new Map();
let selected = [];
let visible = [];
let view = 'browse';
let title = 'NakedPak / discussion selection';
let storageAvailable = true;
let printing = false;

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}
function message(text, error = false) {
  $('message').textContent = text;
  $('message').classList.toggle('error', error);
}
function sourceDate(asset) {
  if (!asset.date) return 'Creation date not recorded';
  const basis = String(asset.dateBasis || '').toLowerCase();
  const label = basis.includes('reference capture') ? 'Reference captured' : basis.includes('dated source presentation') ? 'Source presentation' : basis.includes('audit') ? 'Source audit' : 'Documented date';
  return `${label}: ${asset.date}`;
}
function assetURL(path) {
  const url = new URL(path, location.href);
  if (!['http:', 'https:', 'file:'].includes(url.protocol) || url.username || url.password) throw new Error('Invalid asset URL.');
  return url.href;
}
function sourceLink(asset, text = 'Open original ↗') {
  const link = element('a', '', text);
  link.href = assetURL(asset.original);
  link.target = '_blank';
  link.rel = 'noopener';
  return link;
}
function imageButton(asset) {
  const button = element('button', 'image-button');
  button.type = 'button';
  button.setAttribute('aria-label', `Preview ${asset.id}: ${asset.title}`);
  const img = element('img');
  img.src = assetURL(asset.thumbnail || asset.preview);
  img.alt = asset.title;
  img.loading = 'lazy';
  img.decoding = 'async';
  img.addEventListener('error', () => {img.alt = `Preview unavailable: ${asset.title}`;});
  button.append(img);
  button.addEventListener('click', () => preview(asset));
  return button;
}
function preview(asset) {
  $('preview-id').textContent = `${asset.id} / ${asset.type}`;
  $('preview-title').textContent = asset.title;
  $('preview-meta').textContent = [asset.direction, asset.round, sourceDate(asset), asset.status].filter(Boolean).join(' · ');
  $('preview-date-evidence').textContent = asset.dateBasis ? `Date evidence: ${asset.dateBasis}` : '';
  $('preview-notes').textContent = asset.notes || '';
  $('preview-image').src = assetURL(asset.preview || asset.thumbnail);
  $('preview-image').alt = asset.title;
  $('preview-original').href = assetURL(asset.original);
  $('preview-dialog').showModal();
}
function persist() {
  if (!catalog) return;
  try {localStorage.setItem(STORAGE_KEY, JSON.stringify(exportSelection(catalog, selected, title)));}
  catch {storageAvailable = false; message('This browser cannot save the selection. Use Export selection to keep a copy.', true);}
}
function updateCounts() {
  const count = selected.length;
  $('selection-count').textContent = count;
  $('dock-count').textContent = count;
  $('export-selection').disabled = !count;
  $('print-pdf').disabled = !count || printing;
  $('clear-selection').disabled = !count;
  $('dock-selection').setAttribute('aria-label', `Open selection, ${count} pieces`);
}
function selectAsset(id, checked) {
  if (checked && !selected.some(item => item.id === id)) selected.push({id, notes: ''});
  else if (!checked) selected = selected.filter(item => item.id !== id);
  updateCounts();
  persist();
}
function renderBrowse() {
  visible = filterAssets(catalog.assets, Object.fromEntries(new FormData($('filters'))));
  $('result-count').textContent = `${visible.length} of ${catalog.assets.length} pieces`;
  $('empty-results').hidden = !!visible.length;
  $('select-visible').disabled = !visible.length;
  const selectedIds = new Set(selected.map(item => item.id));
  const fragment = document.createDocumentFragment();
  for (const asset of visible) {
    const card = element('article', 'asset-card');
    card.classList.toggle('is-selected', selectedIds.has(asset.id));
    const top = element('div', 'card-top');
    const label = element('label', 'select-label');
    const checkbox = element('input');
    checkbox.type = 'checkbox';
    checkbox.checked = selectedIds.has(asset.id);
    checkbox.setAttribute('aria-label', `Select ${asset.id}: ${asset.title}`);
    checkbox.addEventListener('change', () => {selectAsset(asset.id, checkbox.checked); card.classList.toggle('is-selected', checkbox.checked);});
    label.append(checkbox, element('span', '', asset.id));
    top.append(label, element('span', 'card-tag', asset.status || 'study'));
    const round = [asset.direction, asset.round].filter(Boolean).join(' / ');
    card.append(top, imageButton(asset), element('h2', '', asset.title), element('p', 'card-round', round), element('p', 'card-date', sourceDate(asset)));
    const links = element('div', 'card-links');
    links.append(sourceLink(asset));
    card.append(links);
    fragment.append(card);
  }
  $('asset-grid').replaceChildren(fragment);
}
function renderSelection() {
  $('empty-selection').hidden = !!selected.length;
  $('pdf-title').value = title;
  const fragment = document.createDocumentFragment();
  selected.forEach((item, index) => {
    const asset = byId.get(item.id);
    const row = element('article', 'selected-row');
    row.append(element('span', 'sequence-number', String(index + 1).padStart(2, '0')), imageButton(asset));
    const info = element('div', 'selected-info');
    info.append(element('h3', '', asset.title), element('p', '', `${asset.id} · ${asset.direction} · ${asset.round}`), element('p', '', sourceDate(asset)));
    if (asset.notes) info.append(element('p', '', asset.notes));
    const label = element('label', '', 'Discussion notes');
    const textarea = element('textarea');
    textarea.rows = 2;
    textarea.maxLength = 4000;
    textarea.value = item.notes;
    textarea.placeholder = 'What to keep, compare or change…';
    textarea.setAttribute('aria-label', `Discussion notes for ${asset.id}`);
    textarea.addEventListener('input', () => {item.notes = textarea.value; persist();});
    label.append(textarea);
    info.append(label);
    const controls = element('div', 'order-controls');
    for (const [offset, caption] of [[-1, '↑ Earlier'], [1, '↓ Later']]) {
      const button = element('button', '', caption);
      button.type = 'button';
      button.disabled = offset < 0 ? index === 0 : index === selected.length - 1;
      button.setAttribute('aria-label', `Move ${asset.id} ${offset < 0 ? 'earlier' : 'later'}`);
      button.addEventListener('click', () => {selected = moveSelection(selected, item.id, offset); persist(); renderSelection();});
      controls.append(button);
    }
    const remove = element('button', 'remove-piece', 'Remove');
    remove.type = 'button';
    remove.setAttribute('aria-label', `Remove ${asset.id} from selection`);
    remove.addEventListener('click', () => {selectAsset(item.id, false); renderSelection();});
    controls.append(remove);
    info.append(controls);
    row.append(info);
    fragment.append(row);
  });
  $('selected-list').replaceChildren(fragment);
}
function setView(next) {
  view = next;
  $('browse-panel').hidden = view !== 'browse';
  $('selection-panel').hidden = view !== 'selection';
  for (const kind of ['browse', 'selection']) {
    $(`${kind}-tab`).classList.toggle('active', view === kind);
    $(`${kind}-tab`).setAttribute('aria-pressed', String(view === kind));
  }
  if (catalog) view === 'browse' ? renderBrowse() : renderSelection();
}
function downloadJSON() {
  const output = exportSelection(catalog, selected, title);
  const blob = new Blob([JSON.stringify(output, null, 2) + '\n'], {type: 'application/json'});
  const url = URL.createObjectURL(blob);
  const link = element('a');
  link.href = url;
  link.download = `NakedPak_selection_${new Date().toISOString().slice(0, 10)}.json`;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
  message(`Exported ${selected.length} pieces in order, with notes and original source hashes.`);
}
async function loadSelection(file) {
  if (!file) return;
  try {
    if (file.size > 2 * 1024 * 1024) throw new Error('Choose a selection file smaller than 2 MB.');
    const result = importSelection(JSON.parse(await file.text()), catalog);
    selected = result.items;
    title = result.title;
    persist();
    updateCounts();
    setView('selection');
    message(`Imported ${selected.length} pieces. Their source hashes match this library.`);
  } catch (error) {message(error.message || 'This selection file could not be read.', true);}
  finally {$('import-file').value = '';}
}
function notePages(notes) {
  const lines = [];
  for (let line of notes.split('\n')) {
    if (!line) {lines.push(''); continue;}
    while (line.length > 60) {
      let split = line.lastIndexOf(' ', 60);
      if (split < 20) split = 60;
      lines.push(line.slice(0, split));
      line = line.slice(split).trimStart();
    }
    lines.push(line);
  }
  const pages = [];
  for (let offset = 0; offset < lines.length; offset += 22) pages.push(lines.slice(offset, offset + 22).join('\n'));
  return pages;
}
function pageHeader(asset, number) {
  const header = element('div', 'print-top');
  header.append(element('strong', '', title), element('span', '', `${asset.id} / ${number}`));
  return header;
}
async function makePDF() {
  if (!selected.length || printing) return;
  printing = true;
  updateCounts();
  message('Preparing your discussion PDF. Loading the selected images…');
  const print = $('print-document');
  const fragment = document.createDocumentFragment();
  const images = [];
  let pageNumber = 0;
  const selectedSnapshot = selected.map(item => ({...item}));
  for (const item of selectedSnapshot) {
    const asset = byId.get(item.id);
    const page = element('section', 'print-page');
    page.append(pageHeader(asset, ++pageNumber));
    const imageWrap = element('div', 'print-image');
    const image = element('img');
    image.alt = asset.title;
    image.src = assetURL(asset.preview || asset.thumbnail);
    imageWrap.append(image);
    images.push(image);
    page.append(imageWrap);
    const caption = element('div', 'print-caption');
    const details = element('div');
    details.append(element('h2', '', asset.title), element('p', '', [asset.id, asset.direction, asset.round, asset.status].filter(Boolean).join(' / ')), element('p', '', sourceDate(asset)));
    caption.append(details);
    const note = element('div');
    const continuation = item.notes.length > 220 || item.notes.split('\n').length > 4;
    note.append(element('div', 'print-notes-label', 'DISCUSSION NOTES'), element('div', 'print-notes', continuation ? 'Full notes on the following page.' : item.notes || ''));
    caption.append(note);
    page.append(caption, element('div', 'print-foot', `Library ${catalog.version} · Discussion selection · Original: ${asset.original}`));
    fragment.append(page);
    if (continuation) for (const text of notePages(item.notes)) {
      const notes = element('section', 'print-page print-continuation');
      notes.append(pageHeader(asset, ++pageNumber), element('h2', '', `${asset.title} / discussion notes`), element('p', '', text));
      fragment.append(notes);
    }
  }
  print.replaceChildren(fragment);
  const oldTitle = document.title;
  try {
    await Promise.all(images.map(img => new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Image took too long to load: ${img.alt}. Try again.`)), 25000);
      const done = () => {clearTimeout(timer); img.naturalWidth ? resolve() : reject(new Error(`Could not load image: ${img.alt}. PDF was not opened.`));};
      img.onload = done;
      img.onerror = done;
      if (img.complete) done();
    })));
    await document.fonts.ready;
    document.title = title.replace(/[\\/:*?"<>|]/g, ' - ');
    message(`Ready: ${pageNumber} pages. In the print dialog, choose Save as PDF, landscape, and no headers or footers.`);
    window.print();
  } catch (error) {message(error.message, true);}
  finally {document.title = oldTitle; printing = false; updateCounts();}
}

$('browse-tab').addEventListener('click', () => setView('browse'));
$('selection-tab').addEventListener('click', () => setView('selection'));
$('dock-selection').addEventListener('click', () => setView('selection'));
$('start-browsing').addEventListener('click', () => setView('browse'));
$('close-preview').addEventListener('click', () => $('preview-dialog').close());
$('preview-dialog').addEventListener('click', event => {if (event.target === $('preview-dialog')) $('preview-dialog').close();});
$('filters').addEventListener('submit', event => event.preventDefault());
$('filters').addEventListener('input', () => catalog && renderBrowse());
$('clear-filters').addEventListener('click', () => {$('filters').reset(); renderBrowse();});
$('select-visible').addEventListener('click', () => {
  const ids = new Set(selected.map(item => item.id));
  for (const asset of visible) if (!ids.has(asset.id)) {selected.push({id: asset.id, notes: ''}); ids.add(asset.id);}
  persist(); updateCounts(); renderBrowse();
  message(`${selected.length} pieces selected. Open My selection to arrange them.`);
});
$('clear-selection').addEventListener('click', () => {
  if (!window.confirm('Clear all selected pieces and their discussion notes? Export a copy first if you want to keep them.')) return;
  selected = []; persist(); updateCounts(); renderSelection(); message('Selection cleared.');
});
$('pdf-title').addEventListener('input', event => {title = event.target.value; persist();});
$('export-selection').addEventListener('click', downloadJSON);
$('import-selection').addEventListener('click', () => $('import-file').click());
$('import-file').addEventListener('change', event => loadSelection(event.target.files[0]));
$('print-pdf').addEventListener('click', makePDF);

async function init() {
  try {
    const response = await fetch('./catalog.json');
    if (!response.ok) throw new Error(`Catalog could not load (${response.status}).`);
    catalog = await response.json();
    if (!Array.isArray(catalog.assets)) throw new Error('This catalog is not valid.');
    byId = new Map(catalog.assets.map(asset => [asset.id, asset]));
    if (byId.size !== catalog.assets.length) throw new Error('The catalog contains duplicate piece IDs.');
    $('edition').textContent = catalog.version;
    $('collection-date').textContent = `Collected ${catalog.date}`;
    $('all-count').textContent = catalog.assets.length;
    for (const key of ['direction', 'round', 'type', 'status']) {
      const values = [...new Set(catalog.assets.map(asset => asset[key]).filter(Boolean))].sort((a, b) => a.localeCompare(b, undefined, {numeric: true}));
      for (const value of values) {const option = element('option', '', value); option.value = value; $(key).append(option);}
    }
    let skipped = [];
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {const result = importSelection(JSON.parse(saved), catalog, {strict: false}); selected = result.items; title = result.title; skipped = result.skipped;}
    } catch {storageAvailable = false;}
    renderBrowse(); updateCounts();
    if (skipped.length) message(`${skipped.length} saved pieces were not restored because their IDs or source hashes changed. Import your saved selection to inspect the mismatch.`, true);
    else if (!storageAvailable) message('Browser storage is unavailable or the saved selection could not be read. Export your selection to keep a copy.', true);
    else message(selected.length ? `Restored ${selected.length} selected pieces from this browser.` : 'Select any piece to start. Click an image for a larger view.');
  } catch (error) {message(`${error.message} Reload this page to try again.`, true);}
}
init();
