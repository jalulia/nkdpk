from pathlib import Path
import json,hashlib,math,copy
from PIL import Image
BUILD=Path('source://workspace/output/illustrator-master-v01-recovered');OUT=BUILD/'audit-v02'
original=json.loads((BUILD/'manifest.json').read_text());m=copy.deepcopy(original)
if (BUILD/'manifest-v02.json').exists():raise RuntimeError('Refusing to overwrite manifest-v02.json')
def add(b,ident,path,label,round_,source,notes,width,height,type_='vector'):
 p=BUILD/path
 if not p.is_file():raise FileNotFoundError(p)
 a={'id':ident,'direction':b['direction'],'label':label,'round':round_,'type':type_,'notes':notes,'source':str(source),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'file':path,'width':width,'height':height}
 b['assets'].append(a);return a
b=m['artboards'][27]
round_='R2 archival package schematics / exact source constructions'
source='source://mindgut/NakedPak/NakedPak_R2_Presentation.html'
add(b,'A201','assets/vectors/r2-front-pack-schematic-v02.svg','Front-of-pack carton and barrier-bag schematics',round_,source,'Archival R2 schematic, not production packaging. Exact source geometry and Poppins-Black font outlines; original dot pattern expanded to clipped circles.',560,430)
add(b,'A202','assets/vectors/r2-handling-flap-v02.svg','Carton top flap / bag zip header instruction schematic',round_,source,'Archival R2 handling copy preserved verbatim, not approved product claims. Exact source geometry and Poppins-Black font outlines.',380,128)
entries=json.loads((OUT/'duotone-metadata.json').read_text());b=m['artboards'][26]
for i,e in enumerate(entries):
 round_=f'Board-read {e["version"]} / original textures and editable constructions'
 vector=add(b,f'A{203+i:03}',e['file'],e['label']+' / editable construction',round_,e['source'],e['notes']+' Authored reference-image study; not product photography or verified product claims.',400,520)
 rp=f'assets/renders/{e["name"]}-original-v02.png'
 with Image.open(BUILD/rp) as im:w,h=im.size
 raster=add(b,f'A{209+i:03}',rp,e['label']+' / original textured study',round_,e['source'],'Exact source inline SVG rendered at 3× with embedded source font, embedded duotone photograph, and original SVG distress filter. Authored reference-image study; not product photography or verified product claims.',w,h,'raster')
 # Pair original first then clean editable construction.
 b['assets'][-2:]=[raster,vector]
for idx in [26,27]:
 b=m['artboards'][idx];new=[a for a in b['assets'] if int(a['id'][1:])>200];stages=list(dict.fromkeys(a['round'] for a in new));y=b['height']+24
 for stage in stages:
  b['headings'].append({'y':y,'text':stage});y+=28;items=[a for a in new if a['round']==stage]
  for j,a in enumerate(items):
   x=48+(j%4)*382;yy=y+(j//4)*292;w=358;h=272;a['cell']=[x,yy,w,h]
   scale=min(w/a['width'],(h-46)/a['height']);aw=a['width']*scale;ah=a['height']*scale
   a['placed_rect']=[x+(w-aw)/2,yy+((h-46)-ah)/2,x+(w+aw)/2,yy+((h-46)+ah)/2]
  y+=math.ceil(len(items)/4)*292+28
 b['height']=y+46
m['version']='v02-audited-recovery';m['status']='Available-source audit complete; native Illustrator assembly uses this manifest. Newer Library source archives remain unavailable; source recovery is incomplete.'
m['asset_count']=sum(len(b['assets']) for b in m['artboards']);m['canvas_height']=max(-b['origin'][1]+b['height'] for b in m['artboards'])+100
m['audit']={'original_manifest_sha256':hashlib.sha256((BUILD/'manifest.json').read_bytes()).hexdigest(),'original_assets_preserved':200,'additional_source_constructions':8,'additional_exact_source_renders':6,'report':'audit-v02/AUDIT_REPORT.md','source_gaps_preserved':True}
for ob,nb in zip(original['artboards'],m['artboards']):
 assert ob['origin']==nb['origin'] and ob['direction']==nb['direction']
 for oa in ob['assets']:
  assert oa==next(a for a in nb['assets'] if a['id']==oa['id'])
assert len(m['artboards'])==28 and m['asset_count']==214
(BUILD/'manifest-v02.json').write_text(json.dumps(m,indent=2));print(json.dumps({'artboards':28,'assets':214,'rasters':157,'vectors':57,'expected_active_rasterItems':175,'board27_height':m['artboards'][26]['height'],'board28_height':m['artboards'][27]['height'],'canvas_height':m['canvas_height']},indent=2))
