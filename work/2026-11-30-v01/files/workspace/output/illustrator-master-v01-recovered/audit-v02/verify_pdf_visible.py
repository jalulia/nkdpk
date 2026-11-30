from pathlib import Path
import json,csv,re,sys,collections
import fitz
from PIL import Image,ImageChops,ImageStat
BUILD=Path('source://workspace/output/illustrator-master-v01-recovered')
manifest=json.loads((BUILD/'manifest-v03.json').read_text());file=Path(sys.argv[1]);doc=fitz.open(file)
rows=[];warnings=[];ids_found=[];thumbs=[]
for b,page in zip(manifest['artboards'],doc):
 text=page.get_text();found=re.findall(r'\bA\d{3}\b',text);ids_found+=found
 for a in b['assets']:
  rect=fitz.Rect(a['placed_rect']);r={'id':a['id'],'artboard':b['number'],'type':a['type'],'label_present':a['id'] in found,'rect':a['placed_rect']}
  px=page.get_pixmap(matrix=fitz.Matrix(2,2),clip=rect,alpha=False);im=Image.frombytes('RGB',[px.width,px.height],px.samples)
  r['visible_stddev']=max(ImageStat.Stat(im).stddev)
  if a['type']=='raster':
   src=Image.open(BUILD/a['file']).convert('RGB').resize(im.size,Image.Resampling.LANCZOS)
   r['raster_mean_abs_error']=sum(ImageStat.Stat(ImageChops.difference(src,im)).mean)/3
   if r['raster_mean_abs_error']>20:warnings.append({'id':a['id'],'issue':'raster appearance differs','mae':r['raster_mean_abs_error']})
  if a['type']=='vector':
   ref=Image.open(BUILD/'audit-v02/svg-reference-renders'/f'{a["id"]}.png').convert('RGB').resize(im.size,Image.Resampling.LANCZOS)
   r['vector_mean_abs_error']=sum(ImageStat.Stat(ImageChops.difference(ref,im)).mean)/3
   if r['vector_mean_abs_error']>20:warnings.append({'id':a['id'],'issue':'vector appearance differs','mae':r['vector_mean_abs_error']})
  if not r['label_present']:warnings.append({'id':a['id'],'issue':'asset ID missing from PDF text'})
  if r['visible_stddev']<1:warnings.append({'id':a['id'],'issue':'blank/flat art region'})
  rows.append(r)
 pix=page.get_pixmap(matrix=fitz.Matrix(.18,.18),alpha=False);thumbs.append(Image.frombytes('RGB',[pix.width,pix.height],pix.samples))
with (BUILD/'audit-v02/native-pdf-visible-assets.csv').open('w') as f:
 writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));writer.writeheader();writer.writerows(rows)
from PIL import ImageDraw
sheet=Image.new('RGB',(1400,7*500),'#d4d4d0');draw=ImageDraw.Draw(sheet)
for i,(im,b) in enumerate(zip(thumbs,manifest['artboards'])):
 im.thumbnail((330,455));x=(i%4)*350+10;y=(i//4)*500+10;sheet.paste(im,(x,y));draw.text((x,y+465),f'{b["number"]:02} '+b['direction'],fill='black')
sheet.save(BUILD/'audit-v02/native-pdf-contact-sheet.jpg',quality=93)
result={'file':str(file),'pages':len(doc),'expected_pages':28,'assets_checked':len(rows),'unique_asset_ids_in_pdf':len(set(ids_found)),'all_asset_ids_present':set(a['id'] for b in manifest['artboards'] for a in b['assets'])<=set(ids_found),'raster_mean_abs_error_median':sorted([r['raster_mean_abs_error'] for r in rows if 'raster_mean_abs_error'in r])[79],'warnings':warnings}
(BUILD/'audit-v02/native-pdf-visible-summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
