export const MAX_BYTES = 50 * 1024 * 1024;
export const FORMATS = Object.freeze({
  pdf: 'application/pdf', html: 'text/html', htm: 'text/html',
  ppt: 'application/vnd.ms-powerpoint',
  pptx: 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
  ppsx: 'application/vnd.openxmlformats-officedocument.presentationml.slideshow',
  potx: 'application/vnd.openxmlformats-officedocument.presentationml.template',
  odp: 'application/vnd.oasis.opendocument.presentation',
  key: 'application/vnd.apple.keynote',
});
export class HubError extends Error {
  constructor(message, status = 400) { super(message); this.status = status; }
}
export const isId = value => typeof value === 'string' && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(value);
export const isSession = value => typeof value === 'string' && /^[A-Za-z0-9_-]{43}$/.test(value);
export function allowedOrigin(origin) {
  return origin === 'https://jalulia.github.io' || /^http:\/\/(localhost|127\.0\.0\.1):\d+$/.test(origin);
}
function field(value, name, limit, fallback = '') {
  if (value === undefined || value === null) return fallback;
  if (typeof value !== 'string' || value.length > limit || /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/.test(value)) throw new HubError(`Invalid ${name}.`);
  return value.trim();
}
export function validateUpload(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) throw new HubError('Missing upload details.');
  const filename = field(body.filename, 'filename', 180).normalize('NFC');
  if (!filename || /[\\/\r\n]/.test(filename) || filename.startsWith('.') || !filename.includes('.')) throw new HubError('Use a normal filename with its file extension.');
  const extension = filename.split('.').pop().toLowerCase();
  if (!FORMATS[extension]) throw new HubError('Choose a PDF, HTML, PowerPoint, OpenDocument or Keynote file.');
  if (!Number.isSafeInteger(body.size) || body.size < 12 || body.size > MAX_BYTES) throw new HubError('Choose a file between 12 bytes and 50 MB.', 413);
  const sourceDate = field(body.sourceDate, 'source date', 10) || null;
  if (sourceDate && (!/^\d{4}-\d{2}-\d{2}$/.test(sourceDate) || !Number.isFinite(Date.parse(sourceDate)) || new Date(sourceDate).toISOString().slice(0, 10) !== sourceDate)) throw new HubError('Use a real source date in YYYY-MM-DD format, or leave it blank.');
  const replacesId = body.replacesId || null;
  if (replacesId !== null && !isId(replacesId)) throw new HubError('Invalid earlier version.');
  return {filename, extension, mime: FORMATS[extension], size: body.size,
    title: field(body.title, 'title', 200, filename.slice(0, -(extension.length + 1))) || filename,
    version: field(body.version, 'version', 80), sourceDate,
    notes: field(body.notes, 'notes', 4000), replacesId};
}
function zipNames(bytes) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let end = -1;
  for (let p = bytes.length - 22; p >= Math.max(0, bytes.length - 65557); p--) {
    if (view.getUint32(p, true) === 0x06054b50 && p + 22 + view.getUint16(p + 20, true) === bytes.length) {end = p; break;}
  }
  if (end < 0 || view.getUint16(end + 4, true) || view.getUint16(end + 6, true)) throw new HubError('This presentation archive is incomplete or unsupported.');
  const count = view.getUint16(end + 10, true), centralSize = view.getUint32(end + 12, true);
  let offset = view.getUint32(end + 16, true);
  if (!count || count === 65535 || offset + centralSize > end) throw new HubError('This presentation archive is incomplete or unsupported.');
  const names = [];
  for (let i = 0; i < count; i++) {
    if (offset + 46 > end || view.getUint32(offset, true) !== 0x02014b50) throw new HubError('This presentation archive is incomplete.');
    const nameLength = view.getUint16(offset + 28, true), extraLength = view.getUint16(offset + 30, true), commentLength = view.getUint16(offset + 32, true);
    const next = offset + 46 + nameLength + extraLength + commentLength;
    if (next > end || view.getUint16(offset + 8, true) & 1) throw new HubError('Encrypted or damaged presentation archives are not supported.');
    names.push(new TextDecoder().decode(bytes.subarray(offset + 46, offset + 46 + nameLength)));
    offset = next;
  }
  return names;
}
export function validateFile(bytes, extension, expectedSize) {
  if (!(bytes instanceof Uint8Array) || bytes.length !== expectedSize || bytes.length < 12 || bytes.length > MAX_BYTES) throw new HubError('The uploaded file size does not match. Choose the file again.');
  const head = new TextDecoder().decode(bytes.subarray(0, Math.min(bytes.length, 65536)));
  if (extension === 'pdf') {
    if (!head.slice(0, 1024).includes('%PDF-') || !new TextDecoder().decode(bytes.subarray(Math.max(0, bytes.length - 2048))).includes('%%EOF')) throw new HubError('This file is not a complete PDF.');
  } else if (extension === 'html' || extension === 'htm') {
    if (bytes.subarray(0, 65536).includes(0) || !/<(?:!doctype\s+html|html|head|body|section|div)\b/i.test(head)) throw new HubError('This file does not contain an HTML document.');
  } else if (extension === 'ppt') {
    const ole = [0xd0, 0xcf, 0x11, 0xe0, 0xa1, 0xb1, 0x1a, 0xe1];
    if (bytes.length < 512 || !ole.every((value, index) => bytes[index] === value)) throw new HubError('This file is not a PowerPoint binary document.');
  } else if (['pptx', 'ppsx', 'potx', 'odp', 'key'].includes(extension)) {
    if (bytes[0] !== 0x50 || bytes[1] !== 0x4b || bytes[2] !== 3 || bytes[3] !== 4) throw new HubError('This file is not a presentation archive.');
    const names = zipNames(bytes);
    const valid = ['pptx', 'ppsx', 'potx'].includes(extension) ? names.includes('[Content_Types].xml') && names.includes('ppt/presentation.xml')
      : extension === 'odp' ? names.includes('mimetype') && names.includes('content.xml')
      : names.some(name => name.startsWith('Index/') || name === 'index.apxl');
    if (!valid) throw new HubError('The file contents do not match the presentation format.');
  } else throw new HubError('Unsupported document format.');
  return FORMATS[extension];
}
export function publicDocument(row, api) {
  return {id: row.id, title: row.title, filename: row.filename, extension: row.extension,
    mime: row.mime, size: row.size, sha256: row.sha256, version: row.version,
    sourceDate: row.source_date, notes: row.notes, status: row.status,
    createdAt: row.created_at, archivedAt: row.archived_at, replacesId: row.replaces_id,
    url: row.status === 'active' ? `${api}/file/${row.id}` : null};
}
export function fileHeaders(row, download = false) {
  const inline = !download && ['pdf', 'html', 'htm'].includes(row.extension);
  const ascii = row.filename.replace(/[^\x20-\x7e]|["\\;]/g, '_');
  const encoded = encodeURIComponent(row.filename).replace(/['()*]/g, ch => '%' + ch.charCodeAt(0).toString(16));
  const headers = {'Content-Type': row.mime, 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer',
    'Content-Disposition': `${inline ? 'inline' : 'attachment'}; filename="${ascii}"; filename*=UTF-8''${encoded}`};
  if (row.extension === 'html' || row.extension === 'htm') {
    headers['Content-Security-Policy'] = "sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval' https: blob:; style-src 'unsafe-inline' https:; img-src data: blob: https:; font-src data: https:; media-src data: blob: https:; connect-src 'none'; frame-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'";
  }
  return headers;
}
const bytesHash = async bytes => [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(n => n.toString(16).padStart(2, '0')).join('');
const stringHash = text => bytesHash(new TextEncoder().encode(text));
const token = () => btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(32)))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const COLS = 'id,title,filename,extension,mime,size,sha256,version,source_date,notes,status,created_at,archived_at,replaces_id';

export function createHubHandler({base, service, fetchImpl = fetch, now = () => new Date()}) {
  const api = base + '/functions/v1/nkdpk-hub';
  const BUCKET = 'nkdpk-hub';
  async function sb(path, init = {}) {
    const response = await fetchImpl(base + path, {...init, headers: {apikey: service, Authorization: 'Bearer ' + service, ...init.headers}});
    if (!response.ok) {
      const detail = await response.json().catch(() => ({}));
      if (detail.code === '23505') throw new HubError('This exact file is already in the hub or its permanent archive.', 409);
      throw new HubError(response.status === 404 ? 'The uploaded file was not found. Try uploading it again.' : 'The storage service could not finish this request. Please try again.', response.status === 404 ? 404 : 502);
    }
    return response;
  }
  const rows = async query => (await sb('/rest/v1/nkdpk_hub_documents?' + query)).json();
  const row = async id => (await rows('select=*&id=eq.' + id))[0];
  async function authenticated(req) {
    const value = req.headers.get('x-editor-session') || '';
    if (!isSession(value)) return false;
    const digest = await stringHash(value), query = '?select=token_hash&token_hash=eq.' + digest + '&expires_at=gt.' + encodeURIComponent(now().toISOString());
    for (const table of ['nkdpk_hub_sessions', 'nkdpk_boards_sessions']) {
      const list = await (await sb('/rest/v1/' + table + query)).json();
      if (list.length === 1) return true;
    }
    return false;
  }
  async function boundedBody(req, max = 16384) {
    if (Number(req.headers.get('content-length')) > max) throw new HubError('The request is too large.', 413);
    const bytes = await boundedBytes(req, max);
    try {return JSON.parse(new TextDecoder().decode(bytes));} catch {throw new HubError('Send valid JSON.');}
  }
  async function boundedBytes(response, max) {
    if (Number(response.headers.get('content-length')) > max) {await response.body?.cancel(); throw new HubError('The file is too large.', 413);}
    const reader = response.body?.getReader();
    if (!reader) return new Uint8Array();
    let size = 0;
    const chunks = [];
    try {
      for (;;) {
        const part = await reader.read();
        if (part.done) break;
        size += part.value.byteLength;
        if (size > max) {await reader.cancel(); throw new HubError('The file is too large.', 413);}
        chunks.push(part.value);
      }
    } finally {reader.releaseLock();}
    const bytes = new Uint8Array(size);
    let offset = 0;
    for (const chunk of chunks) {bytes.set(chunk, offset); offset += chunk.length;}
    return bytes;
  }
  return async req => {
    const origin = req.headers.get('origin') || '';
    const cors = origin && allowedOrigin(origin) ? {'Access-Control-Allow-Origin': origin, Vary: 'Origin'} : {};
    const headers = {...cors, 'Access-Control-Allow-Headers': 'content-type,x-editor-session,apikey', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'};
    const json = (body, status = 200) => new Response(JSON.stringify(body), {status, headers: {...headers, 'Content-Type': 'application/json'}});
    if (origin && !allowedOrigin(origin)) return json({error: 'Origin not allowed.'}, 403);
    if (req.method === 'OPTIONS') return new Response(null, {status: 204, headers});
    try {
      const url = new URL(req.url), path = (url.pathname.split('/nkdpk-hub')[1] || '/').replace(/\/$/, '') || '/';
      if (req.method === 'GET' && path === '/') {
        const list = await rows('select=' + COLS + '&status=eq.active&order=created_at.desc,id.desc&limit=1000');
        return json({documents: list.map(item => publicDocument(item, api)), maxBytes: MAX_BYTES});
      }
      if (req.method === 'GET' && path.startsWith('/file/')) {
        const id = path.slice(6);
        if (!isId(id)) return json({error: 'Document not found.'}, 404);
        const item = await row(id);
        if (!item || item.status !== 'active') return json({error: 'Document not found.'}, 404);
        const response = await sb('/storage/v1/object/authenticated/' + BUCKET + '/' + item.path);
        return new Response(response.body, {headers: {...headers, ...fileHeaders(item, url.searchParams.get('download') === '1')}});
      }
      if (req.method === 'POST' && path === '/unlock') {
        const body = await boundedBody(req, 1024);
        if (!isSession(body.key)) return json({error: 'Use your private hub editing link.'}, 401);
        const value = token();
        const fingerprint = (req.headers.get('x-forwarded-for') || req.headers.get('cf-connecting-ip') || 'unknown').split(',')[0].trim().slice(0, 200);
        const result = await (await sb('/rest/v1/rpc/nkdpk_hub_unlock', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({p_key_hash: await stringHash(body.key), p_fingerprint: await stringHash(fingerprint), p_token_hash: await stringHash(value)})})).json();
        if (result !== 'ok') return json({error: result === 'rate_limited' ? 'Too many attempts. Try again in five minutes.' : 'That hub editing key did not match.'}, result === 'rate_limited' ? 429 : 401);
        return json({token: value, expiresAt: now().getTime() + 12 * 60 * 60 * 1000});
      }
      if (!await authenticated(req)) return json({error: 'Open your private hub editing link to upload or archive files.'}, 401);
      if (req.method === 'GET' && path === '/owner') {
        const list = await rows('select=' + COLS + '&order=created_at.desc,id.desc&limit=1000');
        return json({documents: list.map(item => publicDocument(item, api)), maxBytes: MAX_BYTES});
      }
      if (req.method === 'POST' && path === '/upload-url') {
        const meta = validateUpload(await boundedBody(req));
        if (meta.replacesId && !await row(meta.replacesId)) throw new HubError('The earlier version could not be found.', 404);
        const id = crypto.randomUUID(), path = id + '.' + meta.extension;
        const stored = {id, path, filename: meta.filename, title: meta.title, extension: meta.extension, mime: meta.mime, size: meta.size, version: meta.version, source_date: meta.sourceDate, notes: meta.notes, replaces_id: meta.replacesId, status: 'pending'};
        await sb('/rest/v1/nkdpk_hub_documents', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(stored)});
        const signed = await (await sb('/storage/v1/object/upload/sign/' + BUCKET + '/' + path, {method: 'POST', headers: {'Content-Type': 'application/json', 'x-upsert': 'false'}, body: '{}'})).json();
        if (typeof signed.url !== 'string' || !signed.url.startsWith('/object/upload/sign/')) throw new HubError('Could not prepare the upload.', 502);
        return json({id, uploadUrl: base + '/storage/v1' + signed.url, method: 'PUT', headers: {'Content-Type': meta.mime, 'x-upsert': 'false'}, maxBytes: MAX_BYTES}, 201);
      }
      if (req.method === 'POST' && path === '/complete') {
        const body = await boundedBody(req);
        if (!isId(body.id)) throw new HubError('Invalid upload ID.');
        const item = await row(body.id);
        if (!item) throw new HubError('Upload not found.', 404);
        if (item.status === 'archived') throw new HubError('This upload has been permanently archived.', 409);
        if (item.status === 'active') return json({document: publicDocument(item, api)});
        const response = await sb('/storage/v1/object/authenticated/' + BUCKET + '/' + item.path);
        const bytes = await boundedBytes(response, MAX_BYTES);
        validateFile(bytes, item.extension, item.size);
        const digest = await bytesHash(bytes);
        const duplicates = await rows('select=id,status&sha256=eq.' + digest + '&limit=1');
        if (duplicates.length) throw new HubError(duplicates[0].status === 'archived' ? 'These exact file bytes are permanently archived. Upload a revised file instead.' : 'This exact file is already in the hub.', 409);
        const updated = await (await sb('/rest/v1/nkdpk_hub_documents?id=eq.' + body.id + '&status=eq.pending', {method: 'PATCH', headers: {'Content-Type': 'application/json', Prefer: 'return=representation'}, body: JSON.stringify({status: 'active', sha256: digest, completed_at: now().toISOString()})})).json();
        if (!updated.length) throw new HubError('This upload changed while it was being checked. Reload the hub.', 409);
        return json({document: publicDocument(updated[0], api)});
      }
      if (req.method === 'POST' && /^\/[0-9a-f-]+\/archive$/.test(path)) {
        const id = path.split('/')[1];
        if (!isId(id)) throw new HubError('Invalid document ID.');
        const item = await row(id);
        if (!item) throw new HubError('Document not found.', 404);
        if (item.status === 'archived') return json({document: publicDocument(item, api)});
        const updated = await (await sb('/rest/v1/nkdpk_hub_documents?id=eq.' + id + '&status=neq.archived', {method: 'PATCH', headers: {'Content-Type': 'application/json', Prefer: 'return=representation'}, body: JSON.stringify({status: 'archived', archived_at: now().toISOString()})})).json();
        return json({document: publicDocument(updated[0] || {...item, status: 'archived'}, api)});
      }
      return json({error: 'Not found.'}, 404);
    } catch (error) {
      return json({error: error instanceof HubError ? error.message : 'The hub could not finish this request. Please try again.'}, error instanceof HubError ? error.status : 500);
    }
  };
}
