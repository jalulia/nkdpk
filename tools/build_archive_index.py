#!/usr/bin/env python3
"""Generate a browsable dated archive from the hash inventory."""
import html
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
def esc(value):
    return html.escape(str(value), quote=True)

def build():
    inventories = [json.loads(p.read_text()) for p in sorted((ROOT / 'work').glob('*/inventory.json'), reverse=True)]
    data = inventories[0]
    policy_path = ROOT / 'data/library-archive.json'
    policy = json.loads(policy_path.read_text()) if policy_path.exists() else {}
    hidden_hashes = set()
    def hashes(value):
        if isinstance(value, dict):
            if 'sha256' in value: hidden_hashes.add(value['sha256'])
            for child in value.values(): hashes(child)
        elif isinstance(value, list):
            for child in value: hashes(child)
    hashes(policy)
    delivery_path = ROOT / 'work/delivery.json'
    delivery = json.loads(delivery_path.read_text()) if delivery_path.exists() else {'assets': []}
    releases = {a['sha256']: a['url'] for a in delivery['assets']}
    files = []
    seen = set()
    for inventory in inventories:
        for entry in inventory['files']:
            key = (entry['source'], entry['sha256'])
            if key in seen or entry['sha256'] in hidden_hashes: continue
            seen.add(key)
            f = {**entry, 'edition': inventory['version']}
            if f['sha256'] in releases:
                f.update(status='release', destination=releases[f['sha256']])
            files.append(f)
    rows = []
    documents = []
    document_hashes = set()
    for f in files:
        path = f.get('destination', '')
        status = f['status']
        filename = esc(f['filename'])
        if path and status != 'pending-large-file':
            href = path if path.startswith('https://') else '../' + quote(path)
            filename = f'<a href="{esc(href)}">{filename}</a>'
        date = f.get('sourceDate') or 'Not recorded'
        version = ', '.join(f.get('versionTokens', [])) or '—'
        rows.append(f'<tr><td>{filename}<small>{esc(f["source"])} · {esc(f["edition"])}</small></td><td>{esc(version)}</td><td>{esc(date)}</td><td>{f["size"]/1e6:.1f} MB</td><td>{esc(status.replace("pending-large-file", "Awaiting publication"))}</td></tr>')
        ext = Path(f['filename']).suffix.lower().lstrip('.')
        if (ext in ('pdf','html','htm','ppt','pptx','ppsx','potx','odp','key') and status != 'pending-large-file'
            and f['sha256'] not in document_hashes and '/artboards/' not in f['source']
            and '/review/' not in f['source'] and 'Import_Check' not in f['filename']):
            document_hashes.add(f['sha256'])
            documents.append({'id': 'source-' + f['sha256'][:16], 'title': Path(f['filename']).stem.replace('_',' '),
                'filename':f['filename'], 'extension':ext, 'mime':{'pdf':'application/pdf','html':'text/html','htm':'text/html'}.get(ext,'application/octet-stream'),
                'size':f['size'], 'sha256':f['sha256'], 'version':version if version != '—' else f['edition'],
                'sourceDate':f.get('sourceDate'), 'notes':'Archived source · ' + f['edition'], 'status':'active',
                'createdAt':f.get('archivedDate', '2026-11-30')+'T00:00:00Z', 'replacesId':None,
                'url':path if path.startswith('https://') else '../'+quote(path), 'static':True})
    (ROOT/'hub').mkdir(exist_ok=True)
    (ROOT/'hub/catalog.json').write_text(json.dumps({'documents':documents},ensure_ascii=False,indent=2)+'\n')
    pending = sum(f['status'] == 'pending-large-file' for f in files)
    notice = f'{pending} large originals await publication.' if pending else 'Large originals are available as verified release downloads.'
    doc = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="robots" content="noindex,nofollow"><title>NakedPak / Dated work archive</title><link rel="stylesheet" href="../assets/site/manifest.css"><style>
html,body{background:white;color:black;color-scheme:light}main{max-width:1500px;margin:auto;padding:36px 4vw 80px}nav{display:flex;gap:24px;font-size:14px}h1{font-size:clamp(42px,7vw,92px);line-height:1;letter-spacing:-.06em;font-weight:550;margin:50px 0 25px}header>p{max-width:760px;line-height:1.5;margin:16px 0}.edition{font-size:13px}input{font:inherit;background:#fff;color:#000;border:1px solid #aaa;border-radius:0;padding:14px;width:100%;margin:24px 0}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;vertical-align:top;border-top:1px solid #ddd;padding:14px 16px 14px 0;line-height:1.4}th{font-weight:600}td:first-child{width:58%;overflow-wrap:anywhere}td small{display:block;font-size:11px;color:#666;margin-top:6px;overflow-wrap:anywhere}.table-wrap{overflow:auto}td:nth-child(4){white-space:nowrap}.footer{font-size:12px;color:#666;margin-top:25px}@media(max-width:700px){main{padding:24px 18px 60px}h1{margin-top:38px}table{min-width:680px}header>p{font-size:15px}}
</style></head><body><main><nav><a href="../">Project index</a><a href="../library/">Master image library</a><a href="https://github.com/jalulia/nkdpk">GitHub</a></nav><header><p class="edition">SNAPSHOT / 2026-11-30 / v01</p><h1>Dated work archive.</h1><p>Earlier versions, original source files and the work available for discussion. Original version labels are retained; this snapshot's date is separate from each source date.</p><p>'''
    doc = doc.replace('SNAPSHOT / 2026-11-30 / v01', 'AVAILABLE WORK / '+esc(data['version']))
    doc += f'{len(files)} visible source records. {esc(notice)}</p>'
    doc += '<p><a href="2026-11-30-v01/inventory.json">Download the source and hash inventory</a> · <a href="https://github.com/jalulia/nkdpk/releases/tag/archive-2026-11-30-v01">Large originals</a></p><p>Known missing packages remain documented in the SOURCE_GAPS files below. Archived and withdrawn studies remain part of the history; inclusion does not mean approval.</p></header><label for="search">Find a filename, version or source</label><input id="search" type="search" placeholder="Gosh, v03, Second Sitting, SOURCE_GAPS…"><div class="table-wrap"><table><thead><tr><th>File / original source</th><th>Version labels</th><th>Source date</th><th>Size</th><th>Storage</th></tr></thead><tbody>'
    doc += ''.join(rows)
    doc += '</tbody></table></div><p class="footer">Dates use explicit source evidence. File modification times are not used. The JSON inventory records date evidence, original and archived hashes, duplicate aliases and any source-path redactions.</p></main><script>document.getElementById("search").addEventListener("input",event=>{const terms=event.target.value.toLowerCase().trim().split(/\\s+/).filter(Boolean);for(const row of document.querySelectorAll("tbody tr"))row.hidden=!terms.every(term=>row.textContent.toLowerCase().includes(term));});</script></body></html>'
    (ROOT / 'work/index.html').write_text(doc + '\n')
    print(f'Archive index: {len(files)} visible files; {pending} awaiting release publication; {len(documents)} hub documents.')

if __name__ == '__main__':
    build()
