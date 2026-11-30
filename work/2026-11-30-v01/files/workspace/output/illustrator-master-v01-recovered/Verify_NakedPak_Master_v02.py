"""Independent file/manifest audit and visual renders of the native Illustrator master."""
from pathlib import Path
import collections, hashlib, json
import fitz
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
AI = ROOT / 'NakedPak_Recovered_Artwork_Master_v02_2.ai'
REPORTS = ROOT / 'NakedPak_Recovered_Artwork_Master_v02_2_reports'
OUT = REPORTS / 'visual-qa'
OUT.mkdir(exist_ok=True)
manifest = json.loads((ROOT / 'manifest-v03.json').read_text())
assembly = json.loads((REPORTS / 'assembly-report.json').read_text())
reopen = json.loads((REPORTS / 'reopen-report.json').read_text())
complete = json.loads((REPORTS / 'COMPLETE.json').read_text())
assets = [a for b in manifest['artboards'] for a in b['assets']]
assert len(assets) == 216
assert len({a['id'] for a in assets}) == 216
assert len(manifest['artboards']) == 28
assert assembly['totals'] == reopen['totals'] == complete['totals']
assert reopen['totals']['placed'] == 0
assert reopen['totals']['rasters'] == 177
assert {a['id'] for a in assets} == {a['id'] for a in reopen['assets']}
for a in assets:
    assert hashlib.sha256((ROOT / a['file']).read_bytes()).hexdigest() == a['sha256']
for a in reopen['assets']:
    c = a['counts']
    assert c['links'] == c['unembedded'] == 0
    assert c['rasters'] == 1 if a['type'] == 'raster' else c['paths'] > 1

pdf = fitz.open(AI)
assert len(pdf) == 28
contact = Image.new('RGB', (1440, 7 * 540), '#e5e5e5')
cd = ImageDraw.Draw(contact)
vectors = []
page_summary = []
for i, (p, board) in enumerate(zip(pdf, manifest['artboards'])):
    assert abs(p.rect.width - board['width']) < 0.1
    assert abs(p.rect.height - board['height']) < 0.1
    txt = p.get_text()
    missing = [a['id'] for a in board['assets'] if a['id'] not in txt]
    assert not missing, missing
    scale = min(336 / p.rect.width, 496 / p.rect.height)
    pix = p.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    thumb = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
    x, y = (i % 4) * 360 + 12, (i // 4) * 540 + 30
    contact.paste(thumb, (x, y))
    cd.text((x, y - 22), f"{i+1:02} {board['direction']}", fill='black')
    if i in (0, 2, 25, 26, 27):
        p.get_pixmap(matrix=fitz.Matrix(1, 1), alpha=False).save(OUT / f'artboard-{i+1:02}.png')
    for a in board['assets']:
        if a['type'] == 'vector':
            rect = fitz.Rect(a['placed_rect'])
            pix = p.get_pixmap(matrix=fitz.Matrix(2, 2), clip=rect, alpha=False)
            im = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
            im.save(OUT / (a['id'] + '.png'))
            vectors.append((a['id'], a['label'], im))
    page_summary.append({'number':i+1,'direction':board['direction'],'assets':len(board['assets']),'labels_present':len(board['assets']),'page_rect':list(p.rect),'image_placements':len(p.get_image_info())})
contact.save(OUT / 'all-28-artboards.jpg', quality=92)
for n in range(0, len(vectors), 20):
    subset = vectors[n:n+20]
    sheet = Image.new('RGB', (1400, ((len(subset)+4)//5)*350), '#dddddd')
    draw = ImageDraw.Draw(sheet)
    for j, (aid, label, im) in enumerate(subset):
        im.thumbnail((260, 300))
        x, y = (j%5)*280+10, (j//5)*350+35
        sheet.paste(im, (x, y))
        draw.text((x,y-24), aid+' '+label[:30], fill='black')
    sheet.save(OUT / f'vector-inspection-{n//20+1}.jpg',quality=94)
summary = {'file':str(AI),'file_sha256':hashlib.sha256(AI.read_bytes()).hexdigest(),'bytes':AI.stat().st_size,'assets':len(assets),'types':dict(collections.Counter(a['type'] for a in assets)),'native_totals':reopen['totals'],'preserved_documents':reopen['preservedDocuments'],'pages':page_summary,'checks':'All source hashes, unique IDs, native reopen totals, per-asset content, embedding flags, PDF artboard dimensions and every asset label passed.'}
(REPORTS / 'independent-verification.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!='pages'},indent=2))
