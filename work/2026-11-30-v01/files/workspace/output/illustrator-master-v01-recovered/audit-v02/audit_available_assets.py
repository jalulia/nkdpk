from pathlib import Path
import json,hashlib,csv,collections,re,base64,io,zipfile
from xml.etree import ElementTree as ET
from PIL import Image
from bs4 import BeautifulSoup
ROOT=Path('source://workspace')
BUILD=ROOT/'output/illustrator-master-v01-recovered'
OUT=BUILD/'audit-v02'
MANIFEST=next(BUILD/n for n in ['manifest-v03.json','manifest-v02.json','manifest.json'] if (BUILD/n).exists())
m=json.loads(MANIFEST.read_text()); rows=[]; issues=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_csv(name, rows):
 if not rows:return
 fields=list(dict.fromkeys(k for r in rows for k in r))
 with (OUT/name).open('w') as f:
  w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
for b in m['artboards']:
 for a in b['assets']:
  p=BUILD/a['file'];r={k:a[k] for k in ['id','direction','round','type','label','file','source','width','height']};r['artboard']=b['number'];r['exists']=p.is_file();r['expected_sha256']=a['sha256'];r['sha256']=sha(p) if p.is_file() else None;r['hash_matches']=r['sha256']==a['sha256'];r['bytes']=p.stat().st_size if p.is_file() else 0
  r['external_refs']='';r['inline_images']=0;r['svg_text']=0;r['svg_paths']=0
  if p.is_file() and a['type']=='raster':
   with Image.open(p) as im:r['format']=im.format;r['actual_width'],r['actual_height']=im.size;r['mode']=im.mode;im.load()
   r['dimensions_match']=(r['actual_width']==a['width'] and r['actual_height']==a['height'])
  elif p.is_file():
   root=ET.fromstring(p.read_bytes());r['format']='SVG';r['actual_width']=root.get('width');r['actual_height']=root.get('height');r['viewBox']=root.get('viewBox');refs=[]
   for el in root.iter():
    tag=el.tag.split('}')[-1]
    if tag=='text':r['svg_text']+=1
    if tag=='path':r['svg_paths']+=1
    for k,v in el.attrib.items():
     if k.split('}')[-1]=='href':
      if v.startswith('data:'):
       if tag=='image':r['inline_images']+=1
       if ';base64,' in v:base64.b64decode(v.split(',',1)[1],validate=False)
      elif not v.startswith('#'):refs.append(v)
     for u in re.findall(r'url\([\"\']?([^\)\"\']+)',v):
      if not u.startswith(('#','data:')):refs.append(u)
   r['external_refs']=' | '.join(refs);r['dimensions_match']=None
   if refs:issues.append({'id':a['id'],'issue':'external SVG dependency','values':refs})
  x1,y1,x2,y2=a['placed_rect'];r['placed_inside_artboard']=0<=x1<x2<=b['width'] and 0<=y1<y2<=b['height']
  src=Path(a['source']);r['source_exists']=src.is_file();r['source_sha256']=sha(src) if src.is_file() else None;r['source_exact_match']=r['source_sha256']==r['sha256']
  if not r['hash_matches'] or not r['placed_inside_artboard']:issues.append({'id':a['id'],'issue':'hash or placement failure'})
  rows.append(r)
write_csv('manifest-assets.csv',rows)
hashes=collections.defaultdict(list)
for r in rows:hashes[r['sha256']].append(r['id'])
known={r['sha256']:r['id'] for r in rows};sources=collections.Counter(str(Path(r['source']).parent) for r in rows)
assets_files=[p for p in (BUILD/'assets').rglob('*') if p.is_file()]
file_rows=[{'file':str(p.relative_to(BUILD)),'bytes':p.stat().st_size,'sha256':sha(p),'role':'manifest artwork' if any(str(p.relative_to(BUILD))==r['file'] for r in rows) else ('derived vector PDF' if p.suffix=='.pdf' else 'unreferenced build asset')} for p in assets_files]
write_csv('build-file-inventory.csv',file_rows)
# All directly available raster study sources and duplicates. Reference/library files are separately classified.
scopes=[(ROOT/'generated_images','authored generated render'),(ROOT/'images','selected render alias'),(ROOT/'sources','flat master or external reference'),(Path('source://mindgut/sandbox/nkdpk_study/names_png'),'v06 name render'),(Path('source://downloads/NkdPk Board Read v06/names'),'v06 archive name render'),(ROOT/'tmp/illustrator-master-2026-11-30/extracted','extracted Second Sitting/Cut Stock render')]
coverage=[]
for root,role in scopes:
 for p in sorted(root.rglob('*')):
  if p.suffix.lower() not in ('.png','.jpg','.jpeg'):continue
  h=sha(p);coverage.append({'source':str(p),'role':role,'sha256':h,'manifest_id':known.get(h,''),'covered':h in known})
write_csv('source-raster-coverage.csv',coverage)
archive_rows=[]
for p in [Path('source://downloads/NkdPk Board Read v06.zip'),ROOT/'output/claude-handoff/NakedPak_Claude_Source_Pack.zip',ROOT/'output/NakedPak_15_Standalone_Images.zip',Path('source://downloads/NakedPak_R1_Presentation_Moodboards_V02.pptx')]:
 if not p.exists():continue
 with zipfile.ZipFile(p) as z:
  for n in z.namelist():
   if n.endswith('/') or '/__MACOSX/' in n or n.startswith('__MACOSX/') or n.endswith('.DS_Store'):continue
   data=z.read(n);h=hashlib.sha256(data).hexdigest();archive_rows.append({'archive':str(p),'member':n,'bytes':len(data),'sha256':h,'manifest_id':known.get(h,''),'covered_exact':h in known})
write_csv('source-archive-inventory.csv',archive_rows)
html_rows=[]
htmls=[Path('source://mindgut/NakedPak/NakedPak_R2_Presentation.html'),Path('source://mindgut/NakedPak/NakedPak_Naama_Anchors_Moodboard.html'),Path('source://mindgut/sandbox/nkdpk_study/v06_names.html'),Path('source://mindgut/sandbox/nkdpk_study/v07_index.html'),Path('source://mindgut/NakedPak/2026-11-24-board-read-v09/index.html'),Path('source://downloads/NakedPak_R1_Presentation.html'),Path('source://downloads/NakedPak_Second_Sitting_and_Cut_Stock.html')]
for p in htmls:
 soup=BeautifulSoup(p.read_text(),'html.parser')
 for i,svg in enumerate(soup.find_all('svg')):
  if svg.find_parent('svg'):continue
  html_rows.append({'source':str(p),'svg_index':i,'viewBox':svg.get('viewbox',''),'label':svg.get('aria-label',''),'texts':' | '.join(t.get_text(' ',strip=True) for t in svg.find_all('text')),'paths':len(svg.find_all('path')),'images':len(svg.find_all('image')),'svg_sha256':hashlib.sha256(str(svg).encode()).hexdigest()})
write_csv('inline-svg-inventory.csv',html_rows)
summary={'manifest':str(MANIFEST),'manifest_sha256':sha(MANIFEST),'artboards':len(m['artboards']),'asset_count':len(rows),'type_counts':dict(collections.Counter(r['type'] for r in rows)),'hash_failures':[r['id'] for r in rows if not r['hash_matches']],'missing_files':[r['id'] for r in rows if not r['exists']],'raster_dimension_failures':[r['id'] for r in rows if r['type']=='raster' and not r['dimensions_match']],'outside_artboard':[r['id'] for r in rows if not r['placed_inside_artboard']],'duplicate_ids':[k for k,v in collections.Counter(r['id'] for r in rows).items() if v>1],'duplicate_content':[v for v in hashes.values() if len(v)>1],'svg_external_dependencies':[r['id'] for r in rows if r['external_refs']],'source_parent_counts':dict(sources),'raster_source_coverage':dict(collections.Counter((r['role']+': '+str(r['covered'])) for r in coverage)),'issues':issues,'source_gaps':m.get('source_gaps',[])}
(OUT/'audit-summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
