import test from 'node:test';
import assert from 'node:assert/strict';
import {MAX_BYTES, validateUpload, validateFile, fileHeaders, createHubHandler} from '../supabase/functions/nkdpk-hub/model.mjs';

const BASE = 'https://project.supabase.co';
const API = BASE + '/functions/v1/nkdpk-hub';
const SESSION = 'A'.repeat(43);
const ID = 'f70fbb44-a24f-41bf-b973-d19fbc800235';
const encode = text => new TextEncoder().encode(text);
const PDF = encode('%PDF-1.4\n1 0 obj << /Type /Catalog >> endobj\n%%EOF\n');
const json = (data, status = 200) => new Response(JSON.stringify(data), {status, headers: {'Content-Type': 'application/json'}});

function setup({documents = [], validSession = true, unlock = 'ok'} = {}) {
  const rows = documents.map(item => ({...item}));
  const stored = new Map();
  const calls = [];
  const fetchImpl = async (url, init = {}) => {
    calls.push({url, method: init.method || 'GET'});
    assert.equal(init.headers.Authorization, 'Bearer server-only-secret');
    const u = new URL(url), method = init.method || 'GET';
    if (/\/nkdpk_(hub|boards)_sessions$/.test(u.pathname)) return json(validSession ? [{token_hash: 'valid'}] : []);
    if (u.pathname === '/rest/v1/rpc/nkdpk_hub_unlock') return json(unlock);
    if (u.pathname === '/rest/v1/nkdpk_hub_documents') {
      let matches = rows.filter(row => {
        const id = u.searchParams.get('id'), status = u.searchParams.get('status'), sha = u.searchParams.get('sha256');
        return (!id || id === 'eq.' + row.id) && (!sha || sha === 'eq.' + row.sha256) &&
          (!status || status === 'eq.' + row.status || status === 'neq.archived' && row.status !== 'archived');
      });
      if (method === 'POST') {rows.push({...JSON.parse(init.body), created_at: '2026-11-30T23:00:00.000Z', sha256: null}); return new Response(null, {status: 201});}
      if (method === 'PATCH') {for (const row of matches) Object.assign(row, JSON.parse(init.body)); return json(matches);}
      return json(matches);
    }
    if (u.pathname.startsWith('/storage/v1/object/upload/sign/')) return json({url: u.pathname.slice('/storage/v1'.length) + '?token=upload-token'});
    if (u.pathname.startsWith('/storage/v1/object/authenticated/nkdpk-hub/')) {
      const path = u.pathname.split('/nkdpk-hub/')[1];
      return stored.has(path) ? new Response(stored.get(path)) : json({message: 'missing'}, 404);
    }
    throw new Error('Unexpected request: ' + method + ' ' + url);
  };
  const handle = createHubHandler({base: BASE, service: 'server-only-secret', fetchImpl, now: () => new Date('2026-11-30T23:00:00.000Z')});
  const request = (path, body, owner = true, headers = {}) => handle(new Request(API + path, {
    method: body === undefined ? 'GET' : 'POST',
    headers: {'Content-Type': 'application/json', ...(owner ? {'x-editor-session': SESSION} : {}), ...headers},
    body: body === undefined ? undefined : JSON.stringify(body),
  }));
  return {request, calls, rows, stored};
}

test('metadata rejects unsafe filenames, unsupported formats, invalid dates and oversized files', () => {
  const good = {filename: 'Review v02.pdf', size: PDF.length, sourceDate: '2026-11-30'};
  assert.equal(validateUpload(good).title, 'Review v02');
  for (const patch of [{filename: '../a.pdf'}, {filename: 'a\\b.pdf'}, {filename: 'a\r\n.pdf'}, {filename: 'a.exe'}, {sourceDate: '2026-02-30'}, {size: MAX_BYTES + 1}, {replacesId: 'not-a-uuid'}]) {
    assert.throws(() => validateUpload({...good, ...patch}));
  }
});

test('file validation checks uploaded bytes rather than a client MIME claim', () => {
  assert.equal(validateFile(PDF, 'pdf', PDF.length), 'application/pdf');
  assert.throws(() => validateFile(encode('<html>not a pdf</html>'), 'pdf', 22));
  assert.throws(() => validateFile(PDF, 'pdf', PDF.length + 1));
  assert.throws(() => validateFile(encode('PK\u0003\u0004not a real powerpoint archive'), 'pptx', 33));
  assert.equal(validateFile(encode('<!doctype html><html><h1>Study</h1></html>'), 'html', 42), 'text/html');
});

test('public readers cannot upload, complete, view owner records or archive', async () => {
  const app = setup();
  for (const [path, body] of [['/owner', undefined], ['/upload-url', {filename: 'x.pdf', size: PDF.length}], ['/complete', {id: ID}], [`/${ID}/archive`, {}]]) {
    const response = await app.request(path, body, false);
    assert.equal(response.status, 401);
  }
  assert.equal(app.calls.length, 0);
});

test('invalid or expired sessions cannot mutate data and foreign origins are rejected', async () => {
  const app = setup({validSession: false});
  assert.equal((await app.request('/upload-url', {filename: 'x.pdf', size: PDF.length})).status, 401);
  assert.ok(app.calls.every(call => call.method === 'GET'));
  assert.equal((await app.request('/', undefined, false, {Origin: 'https://unrelated.example'})).status, 403);
});

test('signed upload, validation and completion return an active immutable source with SHA', async () => {
  const app = setup();
  const prepared = await app.request('/upload-url', {filename: 'Review.pdf', size: PDF.length, title: 'Review', version: 'v02'});
  assert.equal(prepared.status, 201);
  const result = await prepared.json();
  assert.equal(result.method, 'PUT');
  assert.equal(result.headers['x-upsert'], 'false');
  assert.equal(app.rows[0].status, 'pending');
  app.stored.set(app.rows[0].path, PDF);
  const completed = await app.request('/complete', {id: result.id});
  assert.equal(completed.status, 200);
  const output = (await completed.json()).document;
  assert.equal(output.status, 'active');
  assert.match(output.sha256, /^[0-9a-f]{64}$/);
  assert.equal(output.version, 'v02');
  assert.ok(!('path' in output));
  assert.ok(!JSON.stringify(output).includes('server-only-secret'));
  assert.equal((await app.request('/complete', {id: result.id})).status, 200);
});

test('permanent archive hides public records and bytes, rejects complete and identical reupload', async () => {
  const app = setup();
  const prepared = await (await app.request('/upload-url', {filename: 'First.pdf', size: PDF.length})).json();
  app.stored.set(app.rows[0].path, PDF);
  await app.request('/complete', {id: prepared.id});
  assert.equal((await app.request(`/${prepared.id}/archive`, {})).status, 200);
  const publicList = await (await app.request('/', undefined, false)).json();
  assert.equal(publicList.documents.length, 0);
  assert.equal((await app.request('/file/' + prepared.id, undefined, false)).status, 404);
  assert.equal((await app.request('/complete', {id: prepared.id})).status, 409);
  const duplicate = await (await app.request('/upload-url', {filename: 'Renamed.pdf', size: PDF.length})).json();
  app.stored.set(app.rows[1].path, PDF);
  assert.equal((await app.request('/complete', {id: duplicate.id})).status, 409);
  assert.equal(app.stored.size, 2, 'Archive must preserve original bytes');
});

test('HTML responses are isolated and downloads cannot inject response headers', () => {
  const headers = fileHeaders({filename: 'a"name.html', extension: 'html', mime: 'text/html'});
  assert.match(headers['Content-Security-Policy'], /^sandbox allow-scripts;/);
  assert.ok(!headers['Content-Security-Policy'].includes('allow-same-origin'));
  assert.match(headers['Content-Security-Policy'], /connect-src 'none'/);
  assert.match(fileHeaders({filename: 'deck.pptx', extension: 'pptx', mime: 'application/octet-stream'})['Content-Disposition'], /^attachment;/);
  assert.equal(headers['Cache-Control'], 'no-store');
});

test('hub unlock returns a new session and honors rate limit rejection', async () => {
  const app = setup();
  const response = await app.request('/unlock', {key: 'K'.repeat(43)}, false);
  assert.equal(response.status, 200);
  const result = await response.json();
  assert.match(result.token, /^[\w-]{43}$/);
  assert.ok(result.expiresAt > Date.parse('2026-11-30T23:00:00Z'));
  const limited = setup({unlock: 'rate_limited'});
  assert.equal((await limited.request('/unlock', {key: 'K'.repeat(43)}, false)).status, 429);
});
