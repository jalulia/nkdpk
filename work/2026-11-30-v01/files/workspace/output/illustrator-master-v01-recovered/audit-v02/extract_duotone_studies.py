from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image
import copy,json,base64,subprocess,re,hashlib,io
ROOT=Path('source://workspace');BUILD=ROOT/'output/illustrator-master-v01-recovered';OUT=BUILD/'audit-v02';SRC=OUT/'source-svg';SRC.mkdir(exist_ok=True)
font=ROOT/'tmp/illustrator-master-2026-11-30/fonts/Archivo-900-62.ttf'
font_hash=hashlib.sha256(font.read_bytes()).hexdigest()
requests=[];entries=[]
fix={'viewbox':'viewBox','textlength':'textLength','lengthadjust':'lengthAdjust','preserveaspectratio':'preserveAspectRatio','color-interpolation-filters':'color-interpolation-filters','basefrequency':'baseFrequency','numoctaves':'numOctaves','xchannelselector':'xChannelSelector','ychannelselector':'yChannelSelector'}
tags={'feturbulence':'feTurbulence','fedisplacementmap':'feDisplacementMap','fecolormatrix':'feColorMatrix','fecomposite':'feComposite'}
for version,path in [('v07',Path('source://mindgut/sandbox/nkdpk_study/v07_index.html')),('v09',Path('source://mindgut/NakedPak/2026-11-24-board-read-v09/index.html'))]:
 soup=BeautifulSoup(path.read_text(),'html.parser')
 for idx,orig in enumerate(soup.find_all('svg')[1:],1):
  svg=copy.deepcopy(orig);svg['xmlns']='http://www.w3.org/2000/svg';svg['width']='400';svg['height']='520';svg['viewBox']=svg.attrs.pop('viewbox')
  defs=soup.new_tag('defs');defs.append(copy.deepcopy(soup.find('filter',id='rA')));svg.insert(0,defs)
  style=soup.new_tag('style');style.string="@font-face{font-family:'ArchivoExact';src:url(data:font/ttf;base64,"+base64.b64encode(font.read_bytes()).decode()+") format('truetype');font-weight:900;} text.f-arcc{font-family:'ArchivoExact';font-weight:900;font-stretch:normal;}";svg.insert(1,style)
  for el in svg.find_all(True):
   if el.name in tags:el.name=tags[el.name]
   for old,new in fix.items():
    if old in el.attrs and new!=old:el[new]=el.attrs.pop(old)
  raw=SRC/f'demo-{version}-{idx}-original.svg';raw.write_text(str(svg))
  text=svg.find('text');ident=f'demo-{version}-{idx}'
  requests.append({'id':ident,'font':str(font),'size':float(text['font-size']),'spacing':float(text.get('letter-spacing','0')),'text':text.get_text()})
  entries.append({'name':ident,'version':version,'index':idx,'source':str(path),'label':text.get_text(),'svg':svg,'original_svg':str(raw)})
(OUT/'duotone-outline-requests.json').write_text(json.dumps(requests))
subprocess.run([str(ROOT/'tmp/illustrator-master-2026-11-30/outline'),str(OUT/'duotone-outline-requests.json'),str(OUT/'duotone-outline-results.json')],check=True)
shapes={x['id']:x for x in json.loads((OUT/'duotone-outline-results.json').read_text())}
metadata=[]
for e in entries:
 svg=e.pop('svg');svg.find('style').decompose();svg.find('defs').decompose()
 for el in svg.find_all(attrs={'filter':True}):del el['filter']
 t=svg.find('text');shape=shapes[e['name']];path=soup.new_tag('path',attrs={'d':shape['d'],'fill':t['fill'],'transform':f'translate({t["x"]},{t["y"]}) scale({float(t["textLength"])/shape["width"]},1)'})
 t.replace_with(path)
 # Preserve source image xMidYMid slice as explicit geometry plus rectangular clip.
 im=svg.find('image');pic=Image.open(io.BytesIO(base64.b64decode(im['href'].split(',',1)[1])));w,h=pic.size;scale=max(400/w,400/h);iw,ih=w*scale,h*scale
 defs=soup.new_tag('defs');clip=soup.new_tag('clipPath',attrs={'id':'source-photo-crop'});clip.append(soup.new_tag('rect',attrs={'x':'0','y':'0','width':'400','height':'400'}));defs.append(clip);svg.insert(0,defs)
 im['x']=str((400-iw)/2);im['y']=str((400-ih)/2);im['width']=str(iw);im['height']=str(ih);im['preserveAspectRatio']='none';g=soup.new_tag('g',attrs={'clip-path':'url(#source-photo-crop)'});im.wrap(g)
 out=BUILD/'assets/vectors'/f'{e["name"]}-construction-v02.svg';out.write_text(str(svg))
 e.update({'file':str(out.relative_to(BUILD)),'width':400,'height':520,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'font':str(font),'font_sha256':font_hash,'inline_rasters':1,'notes':'Exact source duotone photograph with crop and outlined Archivo 900 width 62% construction. Procedural lettering distress preserved in paired original raster; clean editable paths here.'});metadata.append(e)
(OUT/'duotone-metadata.json').write_text(json.dumps(metadata,indent=2));print(json.dumps([{k:v for k,v in e.items() if k in ['name','label','file','font_sha256']} for e in metadata],indent=2))
