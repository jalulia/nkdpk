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
    data = json.loads((ROOT / 'work/2026-11-30-v01/inventory.json').read_text())
    rows = []
    for f in data['files']:
        path = f.get('destination', '')
        status = f['status']
        filename = esc(f['filename'])
        if path and status != 'pending-large-file':
            href = path if path.startswith('https://') else '../' + quote(path)
            filename = f'<a href="{esc(href)}">{filename}</a>'
        date = f.get('sourceDate') or 'Not recorded'
        version = ', '.join(f.get('versionTokens', [])) or '—'
        rows.append(f'<tr><td>{filename}<small>{esc(f["source"])}</small></td><td>{esc(version)}</td><td>{esc(date)}</td><td>{f["size"]/1e6:.1f} MB</td><td>{esc(status.replace("pending-large-file", "Awaiting publication"))}</td></tr>')
    pending = sum(f['status'] == 'pending-large-file' for f in data['files'])
    notice = f'{pending} large originals await publication.' if pending else 'Large originals are available as verified release downloads.'
    doc = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="robots" content="noindex,nofollow"><title>NakedPak / Dated work archive</title><link rel="stylesheet" href="../assets/site/manifest.css"><style>
html,body{background:white;color:black;color-scheme:light}main{max-width:1500px;margin:auto;padding:36px 4vw 80px}nav{display:flex;gap:24px;font-size:14px}h1{font-size:clamp(42px,7vw,92px);line-height:1;letter-spacing:-.06em;font-weight:550;margin:50px 0 25px}header>p{max-width:760px;line-height:1.5;margin:16px 0}.edition{font-size:13px}input{font:inherit;background:#fff;color:#000;border:1px solid #aaa;border-radius:0;padding:14px;width:100%;margin:24px 0}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;vertical-align:top;border-top:1px solid #ddd;padding:14px 16px 14px 0;line-height:1.4}th{font-weight:600}td:first-child{width:58%;overflow-wrap:anywhere}td small{display:block;font-size:11px;color:#666;margin-top:6px;overflow-wrap:anywhere}.table-wrap{overflow:auto}td:nth-child(4){white-space:nowrap}.footer{font-size:12px;color:#666;margin-top:25px}@media(max-width:700px){main{padding:24px 18px 60px}h1{margin-top:38px}table{min-width:680px}header>p{font-size:15px}}
</style></head><body><main><nav><a href="../">Project index</a><a href="../library/">Master image library</a><a href="https://github.com/jalulia/nkdpk">GitHub</a></nav><header><p class="edition">SNAPSHOT / 2026-11-30 / v01</p><h1>Dated work archive.</h1><p>Earlier versions, original source files and the work available for discussion. Original version labels are retained; this snapshot's date is separate from each source date.</p><p>'''
    doc += f'{len(data["files"])} source records · {data["stats"]["catalogImages"]} unique images. {esc(notice)}</p>'
    doc += '<p><a href="2026-11-30-v01/inventory.json">Download the source and hash inventory</a> · <a href="https://github.com/jalulia/nkdpk/releases/tag/archive-2026-11-30-v01">Large originals</a></p><p>Known missing packages remain documented in the SOURCE_GAPS files below. Archived and withdrawn studies remain part of the history; inclusion does not mean approval.</p></header><label for="search">Find a filename, version or source</label><input id="search" type="search" placeholder="Gosh, v03, Second Sitting, SOURCE_GAPS…"><div class="table-wrap"><table><thead><tr><th>File / original source</th><th>Version labels</th><th>Source date</th><th>Size</th><th>Storage</th></tr></thead><tbody>'
    doc += ''.join(rows)
    doc += '</tbody></table></div><p class="footer">Dates use explicit source evidence. File modification times are not used. The JSON inventory records date evidence, original and archived hashes, duplicate aliases and any source-path redactions.</p></main><script>document.getElementById("search").addEventListener("input",event=>{const terms=event.target.value.toLowerCase().trim().split(/\\s+/).filter(Boolean);for(const row of document.querySelectorAll("tbody tr"))row.hidden=!terms.every(term=>row.textContent.toLowerCase().includes(term));});</script></body></html>'
    (ROOT / 'work/index.html').write_text(doc + '\n')
    print(f'Archive index: {len(data["files"])} files; {pending} awaiting release publication.')

if __name__ == '__main__':
    build()
