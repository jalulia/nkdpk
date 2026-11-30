from pathlib import Path
import base64, json, re, html, shutil
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parents[1]
V=ROOT/'assets/vector'; R=ROOT/'assets/raster'
F=Path(__file__).resolve().parent/'fonts'
FONT_FILES={'sans':F/'Inter-500-100.ttf','bold':F/'Archivo-800-100.ttf','serif':F/'Roboto-Serif-400-100.ttf','serifbold':F/'Roboto-Serif-700-100.ttf','mono':F/'JetBrains-Mono-700-100.ttf'}
FONTS={k:TTFont(p) for k,p in FONT_FILES.items()}
def rect(x,y,w,h,c,rx=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}"/>'
def path(d,c='none',stroke=None,sw=2):return f'<path d="{d}" fill="{c}"'+(f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else '')+'/>'
def txt(t,x,y,size=20,c='#20211e',font='sans',track=0,anchor=None):
 f=FONTS[font];gs=f.getGlyphSet();cm=f.getBestCmap();scale=size/f['head'].unitsPerEm
 width=sum(f['hmtx'][cm.get(ord(ch),'.notdef')][0]*scale+track for ch in t)-track
 if anchor=='middle':x-=width/2
 if anchor=='end':x-=width
 paths=[]
 for ch in t:
  name=cm.get(ord(ch),'.notdef');pen=SVGPathPen(gs);gs[name].draw(TransformPen(pen,(scale,0,0,-scale,x,y)))
  paths.append(f'<path d="{pen.getCommands()}"/>');x+=f['hmtx'][name][0]*scale+track
 return f'<g fill="{c}" aria-label="{html.escape(t)}">'+''.join(paths)+'</g>'
def uri(p):
 p=Path(p);mime='image/svg+xml' if p.suffix=='.svg' else 'image/jpeg' if p.suffix in ['.jpg','.jpeg'] else 'image/png'
 return 'data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
def photo(file,x,y,w,h,fit='xMidYMid slice'):
 return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="{uri(R/file)}" preserveAspectRatio="{fit}"/>'
def svg(body,w=500,h=700,label=''):
 return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img"><title>{html.escape(label)}</title>{body}</svg>'
MARKS=['quiet-gosh.svg','loud-gosh.svg','secret-ssc.svg','club-ssc.svg']
OLD=['01-gosh-soft-v01.svg','02-gosh-loud-v01.svg','03-secret-supper-club-v01.svg','04-secret-supper-club-v01.svg']
def mark(route,x,y,w,h,c):
 p=V/'lettering'/MARKS[route]
 if not p.exists():p=V/'lettering'/OLD[route]
 s=p.read_text();body=re.sub(r'^.*?<svg[^>]*>','',s,flags=re.S).rsplit('</svg>',1)[0]
 vb=re.search(r'viewBox="([^"]+)"',s).group(1)
 body=re.sub(r'<(?:title|desc|metadata)[^>]*>.*?</(?:title|desc|metadata)>','',body,flags=re.S)
 body=re.sub(r'fill="(?!none)[^"]+"',f'fill="{c}"',body).replace('currentColor',c)
 return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb}" style="color:{c}">{body}</svg>'

def loudstack(x,y,w,h,c):
 import xml.etree.ElementTree as ET
 root=ET.fromstring((V/'lettering/loud-gosh.svg').read_text())
 groups=[[],[]]
 for el in root.iter():
  if el.tag.endswith('path'):
   ss=ET.tostring(el,encoding='unicode').replace('ns0:','').replace(':ns0','')
   groups[0 if el.get('id') in ['loud-G','loud-o'] else 1].append(ss)
 b=f'<g fill="{c}">'+''.join(groups[0])+'</g>'
 d=f'<g fill="{c}">'+''.join(groups[1])+'</g>'
 return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 320 380"><svg x="0" y="0" width="320" height="190" viewBox="0 0 306 190">{b}</svg><svg x="0" y="190" width="320" height="190" viewBox="288 0 320 194">{d}</svg></svg>'

# Original continuous-line drawings. These are artwork, not a recipe diagram.
INK='M45 176 C74 149 120 137 158 148 C198 158 231 184 262 173 C299 157 330 153 368 170 M44 178 C81 262 302 282 369 171 M82 208 C134 240 272 242 328 206 M100 174 C141 155 214 185 254 162 C277 149 290 166 274 176 C254 192 174 161 153 181 C139 198 235 206 262 186 M119 116 C106 88 145 87 135 53 M189 123 C171 94 214 82 199 45 M266 128 C245 102 276 88 274 68 M38 189 C4 183 0 165 18 155 L54 147 M365 186 C402 194 421 180 404 159 L373 151'
hands='M5 341 C58 304 95 283 120 274 C143 268 166 271 190 285 L224 301 C233 309 229 320 215 320 L164 309 M34 365 C81 344 128 347 169 353 C196 359 211 353 233 338 L283 299 C298 288 309 296 301 310 L264 354 C252 371 226 381 195 383 L86 391 M412 61 C374 83 349 110 343 130 L328 173 C325 183 334 188 343 177 L366 143 M451 90 C429 111 424 148 419 172 C414 191 399 207 383 220 L342 247 C327 258 317 250 330 237 L365 205 C380 189 382 169 384 150'
for name,d in [('supper-bowl',INK),('passing-hands',hands)]:
 (V/'illustration'/f'{name}-v01.svg').write_text(svg(path(d,stroke='#19241f',sw=3.5),460,420,name+' original line artwork'))

FLAVORS=[('Scallion & herb','SCALLION & HERB','#b6c55c','original-sheet-herb.jpg'),('Red chili','RED CHILI','#ed613f','original-sheet-chili.jpg'),('Golden broth','GOLDEN BROTH','#edb84a','original-sheet-gold.jpg')]
ROUTES=[dict(id='01',name='Gosh',title='A little discovery',strap='Said softly',bg='#eae6db',ink='#42251c',accent='#b8c86b',ref='ref-clue.jpg',refname='Clue / Morel Map',pin='2392606049710611',principle='The wordmark sits at the seam between calm paper and a dense illustrated band.',test='A reveals a detail of the real portion through an oval aperture. B prints the material as a wraparound band.',a='01A · The glimpse',b='01B · The close-up'),dict(id='02',name='Gosh!',title='An appetite for surprise',strap='Said out loud',bg='#f04b29',ink='#31211e',accent='#ffc3d3',ref='ref-lubalin-ok.jpg',refname='O/K gum / Lubalin archive',pin='2392606049710612',principle='Oversized letters fit together through their contours. The package has the force of one word.',test='A locks the shout into a compact mark. B lets the same letters take over the entire panel.',a='02A · The shout',b='02B · The immersion'),dict(id='03',name='Secret Supper Club',title='Something good inside',strap='The secret',bg='#43232e',ink='#f5ead8',accent='#ff6845',ref='ref-garnishh.jpg',refname='Garnishh',pin='2392606049697583',principle='A legible name gives way to a second voice. The reveal happens within the identity.',test='A slides a narrow invitation band off the carton. B opens a pair of doors onto the supper.',a='03A · The invitation',b='03B · The opening'),dict(id='04',name='Secret Supper Club',title='A place at the table',strap='The club',bg='#bbd942',ink='#243a2f',accent='#f1b6cc',ref='ref-pasta-social-club.jpg',refname='Pasta Social Club',pin='2392606049697373',principle='Monumental type frames one loose drawing. Confidence comes from the scale difference.',test='A turns the pack into a bold illustrated cover. B uses a sideways masthead and food-led menu.',a='04A · The cover',b='04B · The menu')]

def front(route,study,flavor=0):
 cfg=ROUTES[route];n,N,col,sheet=FLAVORS[flavor];ink=cfg['ink'];cream='#f4ead8';b=[]
 if route==0:
  b+=[rect(0,0,500,700,'#f0e7d7'),mark(0,34,26,432,182,ink)]
  if study=='a':
   b += [f'<defs><clipPath id="aperture"><ellipse cx="250" cy="371" rx="148" ry="136"/></clipPath></defs>',f'<g clip-path="url(#aperture)"><svg x="102" y="235" width="296" height="272" viewBox="350 620 560 560">{photo("original-portion-in-hand.jpg",0,0,1152,2048)}</svg></g>',f'<ellipse cx="250" cy="371" rx="155" ry="143" fill="none" stroke="{ink}" stroke-width="3"/>',txt('LOOK WHAT’S INSIDE',250,224,13,ink,'bold',2,'middle')]
  else:
   b=[rect(0,0,500,700,'#f0e7d7'),photo(sheet,0,188,500,316),rect(0,494,500,15,col),mark(0,34,50,432,182,ink)]
   b += [txt('A whole little supper',250,548,21,ink,'serif',0,'middle')]
  b += [txt(n,250,592,31,ink,'serifbold',0,'middle'),txt('NOODLE SOUP · ILLUSTRATIVE FLAVOR',250,621,11,ink,'sans',1.3,'middle'),rect(40,647,420,1,ink),txt('OUTER PACK OFF. WHOLE FOOD PORTION IN.',250,674,11,ink,'bold',.7,'middle')]
 elif route==1:
  if study=='a':
   b += [rect(0,0,500,700,col),mark(1,14,25,472,227,'#31211e'),photo('serving-study-spoon.png',0,300,500,297),txt('OOH, THAT’S DINNER',30,280,15,'#31211e','bold',1.2)]
   b += [rect(0,594,500,106,'#ffc3d3'),txt(N,26,636,27,'#31211e','bold'),txt('NOODLE SOUP · ILLUSTRATIVE FLAVOR',26,663,11,'#31211e','sans',1)]
  else:
   b += [photo('serving-study-broth.png',0,0,500,700),rect(0,0,500,31,'#31211e'),txt('A VERY GOOD REASON TO STAY IN',250,20,11,cream,'bold',1,'middle'),loudstack(20,40,460,490,'#31211e'),rect(0,543,500,157,col),txt(N,25,590,28,'#31211e','bold'),txt('NOODLE SOUP',26,622,16,'#31211e','bold'),txt('ILLUSTRATIVE FLAVOR',26,650,11,'#31211e','sans',1)]
  b += [txt('OUTER PACK OFF. WHOLE FOOD PORTION IN.',250,689,10,'#31211e','bold',.6,'middle')]
 elif route==2:
  b += [rect(0,0,500,700,'#43232e')]
  if study=='a':
   b += [mark(2,58,35,384,231,cream),rect(0,312,500,208,col),txt('TONIGHT,',30,357,17,'#43232e','bold',1),txt('something good.',30,397,32,'#43232e','serifbold'),txt(n,30,455,25,'#43232e','serif'),txt('NOODLE SOUP · ILLUSTRATIVE FLAVOR',30,486,10,'#43232e','sans',1)]
   b += [txt('Pull the invitation free',250,572,19,cream,'serif',0,'middle'),path('M214 598 L284 598 M272 590 L284 598 L272 606',stroke=cream,sw=1.5)]
  else:
   b += [rect(0,0,250,700,'#f5ead8'),rect(250,0,250,700,col),mark(2,38,42,424,251,'#43232e'),f'<g transform="translate(40 297) scale(1 .75)">{path(INK,stroke="#43232e",sw=2.2)}</g>',txt(n,250,565,27,'#43232e','serifbold',0,'middle'),txt('NOODLE SOUP',250,594,12,'#43232e','bold',1,'middle'),txt('ILLUSTRATIVE FLAVOR',250,620,10,'#43232e','sans',1,'middle'),rect(249,305,2,230,'#43232e')]
  b += [txt('OUTER PACK OFF.',250,651,12,cream if study=='a' else '#43232e','bold',1,'middle'),txt('WHOLE FOOD PORTION INTO BOILING WATER.',250,675,10,cream if study=='a' else '#43232e','sans',.6,'middle')]
 elif route==3:
  if study=='a':
   b += [rect(0,0,500,700,col),mark(3,26,24,448,280,'#243a2f'),f'<g transform="translate(35 280) scale(.95 .65)">{path(INK,stroke="#243a2f",sw=3.5)}{path(hands,stroke="#243a2f",sw=3.5)}</g>',rect(25,556,450,1,'#243a2f'),txt(N,250,607,28,'#243a2f','bold',0,'middle'),txt('NOODLE SOUP · ILLUSTRATIVE FLAVOR',250,638,10,'#243a2f','sans',1,'middle')]
  else:
   b += [rect(0,0,500,700,'#f4ead8'),rect(0,0,135,700,col),f'<g transform="translate(17 655) rotate(-90)">{mark(3,0,0,615,102,"#243a2f")}</g>',photo('serving-editorial-v01.png',154,0,346,427),txt('The supper menu',175,470,19,'#243a2f','serif'),txt('0'+str(flavor+1),175,548,67,'#243a2f','serifbold'),txt(N,175,591,20,'#243a2f','bold'),txt('NOODLE SOUP',175,619,13,'#243a2f','sans'),txt('ILLUSTRATIVE FLAVOR',175,643,10,'#243a2f','sans',1)]
  b += [txt('OUTER PACK OFF. WHOLE FOOD PORTION IN.',250,680,10,'#243a2f','bold',.5,'middle')]
 return svg(''.join(b),label=f'{cfg["name"]} study {study.upper()}, {n}. Design concept, flavor unconfirmed.')

def side(route,flavor,study='a'):
 c=ROUTES[route];n,N,col,sheet=FLAVORS[flavor];bg=col if route!=2 else '#ff6845';ink='#322b22'
 b=rect(0,0,150,700,bg)
 if route==0 and study=='b':b+=photo(sheet,0,188,150,316)+rect(0,494,150,15,col)
 if route==2:b=rect(0,0,150,700,'#43232e')+rect(0,312,150,208,col);ink='#f4ead8'
 if route==2:
  b+=txt('THE SUPPER',75,70,12,ink,'bold',0,'middle')+txt('STARTS HERE',75,91,12,ink,'bold',0,'middle')
  b+=txt('INVITATION',75,404,13,'#43232e','bold',1,'middle')+txt('BAND',75,429,13,'#43232e','bold',1,'middle')
  for i,line in enumerate(['Outer pack off.','Whole food','portion into','boiling water.']):b+=txt(line,18,580+i*23,12,ink)
  return svg(b,150,700,'Invitation band wraps continuously around carton. Concept only.')
 if route==0 and study=='b':
  b+=txt('OUTER PACK OFF.',14,77,10,ink,'bold')+txt('WHOLE PORTION IN.',14,102,10,ink,'bold')+txt('Boiling water.',14,132,12,ink)
  b+=txt('PHOTO STUDY',75,578,10,ink,'bold',.5,'middle')+txt('Recipe to be',18,620,12,ink)+txt('confirmed.',18,643,12,ink)
  return svg(b,150,700,'Image wraps from front onto side. Concept panel.')
 b+=txt('THE WHOLE',75,65,14,ink,'bold',0,'middle')+txt('FOOD PORTION',75,87,14,ink,'bold',0,'middle')
 for no,y,lines in [(1,180,['Outer pack','off.']),(2,350,['Whole food','portion in.'])]:
  b+=txt(str(no),25,y,55,ink,'serifbold')
  for i,l in enumerate(lines):b+=txt(l,25,y+38+i*23,17,ink,'sans')
 b+=txt('BOILING WATER',75,476,12,ink,'bold',.6,'middle')+txt('Recipe-specific',22,608,12,ink)+txt('instructions to',22,628,12,ink)+txt('be confirmed.',22,648,12,ink)
 return svg(b,150,700,'Side panel concept; no timing or recipe claims')

for r in range(4):
 for s in ['a','b']:
  for f in range(3):(V/'packs'/f'{r+1:02}{s}-flavor-{f+1:02}.svg').write_text(front(r,s,f))
 (V/'packs'/f'{r+1:02}-sampler-top-v01.svg').write_text(svg(rect(0,0,305,235,FLAVORS[1][2])+mark(r,16,16,270,112,'#31211e')+txt('THE SUPPER SELECTION',20,170,13,'#31211e','bold'),305,235,'Provisional shallow sampler top artwork'))
 for f in range(3):
  for s in ['a','b']:(V/'packs'/f'{r+1:02}{s}-side-{f+1:02}.svg').write_text(side(r,f,s))
  (V/'packs'/f'{r+1:02}-top-{f+1:02}.svg').write_text(svg(rect(0,0,500,170,FLAVORS[f][2])+mark(r,65,20,370,125,'#31251e'),500,170,'Carton top concept'))

def img(file,cls='',style='',alt=''):
 return f'<img class="{cls}" style="{style}" src="{file}" alt="{html.escape(alt)}">'
def pack(r,s='a',f=0,x=0,y=0,w=360,rot=0,cls=''):
 file=f'assets/vector/packs/{r+1:02}{s}-flavor-{f+1:02}.svg';side=f'assets/vector/packs/{r+1:02}{s}-side-{f+1:02}.svg';top=f'assets/vector/packs/{r+1:02}-top-{f+1:02}.svg'
 return f'<div class="pack {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{w*1.4}px;transform:rotate({rot}deg)"><div class="packface">{img(file,alt=ROUTES[r]["name"]+" carton concept")}</div><div class="packside">{img(side)}</div><div class="packtop">{img(top)}</div></div>'
def flat(r,s,f,x,y,w,rot=0):return img(f'assets/vector/packs/{r+1:02}{s}-flavor-{f+1:02}.svg','abs',f'left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg)')
def letter(r,x,y,w,h,color=None):
 return f'<div class="abs mark" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{svg(mark(r,0,0,w,h,color or ROUTES[r]["ink"]),w,h)}</div>'
def text(t,x,y,w,size=30,color=None,klass=''):
 return f'<div class="abs {klass}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;'+(f'color:{color};' if color else '')+f'">{t}</div>'
def ph(name,x,y,w,h,fit='cover',pos='center',extra=''):
 return img('assets/raster/'+name,'abs',f'left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-fit:{fit};object-position:{pos};{extra}')
slides=[]
def add(title,body,bg='#f0ecdf',ink='#252821',note='',tag=''):
 i=len(slides)+1;slides.append(f'<section class="slide" id="s{i}" data-title="{html.escape(title)}" style="background:{bg};color:{ink}"><div class="folio">NAKEDPAK / CONSUMER IDENTITY STUDIES<span>{tag or "R2 / V04 / 30 NOV 2026"}</span><b>{i:02}</b></div>{body}<aside class="notes">{note}</aside></section>')

add('A very good reason to stay in',ph('serving-editorial-v01.png',690,0,910,900)+text('A very<br>good reason<br>to stay in.',62,145,940,112,'#f3ead8','display')+text('Gosh &amp; Secret Supper Club',66,690,650,30,'#f3ead8')+text('Four directions. Eight studies.<br>A new consumer identity for NakedPak.',66,750,570,21,'#f3ead8')+text('ILLUSTRATIVE SERVING / GENERATED PHOTO',1035,850,510,13,'#f3ead8','small'),'#38272d','#f3ead8')
add('The real thing',ph('original-portion-in-hand.jpg',0,0,805,900,pos='center 53%')+text('Small in the hand.<br>Big on possibility.',865,164,670,69,None,'display')+text('An irregular folded food portion.<br>Visible filling. Seasoning flecks.<br>The food goes in intact.',870,410,610,30)+text('OUTER PACK OFF.<br>WHOLE FOOD PORTION<br>INTO BOILING WATER.',870,600,600,33,None,'bold')+text('Client prototype photograph supplied by Naama. Appearance reference, not a verified launch recipe.',55,840,700,17,'#fff')+text('Count, dimensions, recipes and materials remain open.',870,821,620,17),note='This slide is the physical invariant. Do not turn it into a die-cut square, a capsule, or a parcel with printing on the food.')

for r,cfg in enumerate(ROUTES):
 ink=cfg['ink'];bg=cfg['bg'];refbg='#f0ecdf';cream='#f4ead8'
 compare=text(f'{cfg["id"]} / {cfg["strap"]}',60,96,1180,23)+text(cfg['title'],60,142,1480,66,None,'display')
 compare+=ph(cfg['ref'],60,270,390,395,'contain')+flat(r,'a',0,568,255,287)+flat(r,'b',0,1090,255,287)
 compare+=text('REFERENCE',60,704,400,14,None,'small')+text(f'<a href="https://www.pinterest.com/pin/{cfg["pin"]}/" target="_blank">{cfg["refname"]}</a>',60,734,420,26,None,'bold')+text(cfg['principle'],60,778,412,20)
 compare+=text(cfg['a'],555,704,460,25,None,'bold')+text(cfg['b'],1078,704,460,25,None,'bold')
 halves=cfg['test'].split('. B ');at=halves[0]+'.';bt='B '+halves[1] if len(halves)>1 else ''
 compare+=text(at.replace('A ',''),555,750,425,23)+text(bt.replace('B ',''),1078,750,425,23)
 add(cfg['title']+' / reference and tests',compare,refbg,'#302b27',tag=cfg['name'].upper(),note=f'Specific reference from Julia’s board: https://www.pinterest.com/pin/{cfg["pin"]}/. {cfg["test"]} The two studies share a lettering vocabulary while testing materially different pack behaviors. All flavor names are illustrative.')
 # Study A gets an unhurried full-size spread.
 if r==0:
  body=text('01A / THE GLIMPSE',60,100,700,18,None,'small')+letter(0,55,165,750,290)+text('A tiny view.<br>A complete surprise.',65,510,690,61,None,'display')+text('The oval opening echoes the o.<br>Warm serif flavor type makes the food feel close.',66,698,670,25)+pack(0,'a',0,985,160,375,-5)+text('Aperture and portion retention need a physical trial.',907,817,610,18)
 elif r==1:
  body=letter(1,34,115,1020,360,'#ffc3d3')+pack(1,'a',1,1090,173,330,5)+text('02A / THE SHOUT',60,98,640,18,'#31211e','small')+text('Four letters.<br>One big appetite.',60,518,800,76,'#31211e','display')+text('A compact mark holds against the spoonful.<br>The flavor owns the bottom strip.',63,739,800,25,'#31211e')
 elif r==2:
  body=ph('secret-band-scene-v01.png',0,0,1050,900,'contain')+text('03A / THE INVITATION',1110,113,430,18,cream,'small')+letter(2,1100,190,435,270,cream)+text('The first<br>little ritual.',1110,523,430,58,cream,'display')+text('A loose paper band.<br>A readable invitation.<br>Then the supper inside.',1113,689,430,26,cream)+text('Generated structure concept.',1113,842,430,17,cream)
 else:
  body=text('04A / THE COVER',60,99,720,18,None,'small')+letter(3,40,146,900,420,ink)+text('Dinner has a following.',62,626,830,58,None,'display')+text('Big letters. One loose drawing.<br>Flavor names read like the evening’s headline.',65,727,800,26)+pack(3,'a',0,1080,190,340,4)
 add(cfg['a'],body,bg,ink,note='Original vector wordmark and carton artwork. Render is a dimensional graphic concept, not a photograph or production dieline. Essential information remains legible.')
 # B study has deliberately different page composition.
 if r==0:
  body=ph('gosh-folio-scene-v01.png',500,0,1100,900,'contain')+text('01B / THE CLOSE-UP',60,110,670,18,ink,'small')+text('The food’s<br>own signature.',60,188,480,72,ink,'display')+text('A printed image wraps<br>onto the carton’s side.<br>A quiet foil to the word.',63,455,430,27,ink)+text('Carton + printed folio',63,718,430,30,ink,'display')+text('Generated staging concept.<br>Exact artwork remains in SVG.',63,802,430,18,ink)
 elif r==1:
  body=ph('serving-study-broth.png',0,0,900,900)+f'<div class="abs" style="left:35px;top:95px;width:790px;height:730px">{svg(loudstack(0,0,790,730,ink),790,730)}</div>'+pack(1,'b',1,1115,170,325,-4)+text('02B / THE IMMERSION',60,75,760,18,ink,'small')+text('Right in the thick of it.',963,731,565,43,ink,'display')+text('Two lines fill the face.<br>Food moves through the counters.',966,803,565,23,ink)+text('Illustrative serving / generated photo',60,851,750,16,ink)
 elif r==2:
  body=text('03B / THE OPENING',60,100,700,18,'#43232e','small')+text('Supper is<br>the reveal.',65,166,780,94,'#43232e','display')+text('Two doors part at the center.<br>The food image lives on the inside.',66,445,710,29,'#43232e')
  body+=f'<div class="abs gate" style="left:1010px;top:205px;width:360px;height:504px;background:#ff6845">'+ph('serving-editorial-v01.png',0,0,360,504,pos='right')+f'<div class="door left">{flat(2,"b",1,0,0,360)}</div><div class="door right">{flat(2,"b",1,-180,0,360)}</div></div>'
  body+=text('A printed liner supplies appetite.<br>No food film is used as a seal.',65,663,710,27,'#43232e')+text('Opening diagram. Assembly and strength need physical testing.',810,782,710,19,'#43232e')
 else:
  body=ph('serving-editorial-v01.png',0,0,900,900)+text('04B / THE MENU',62,102,800,18,cream,'small')+text('Pull up<br>a chair.',58,158,740,112,cream,'display')+pack(3,'b',2,1090,178,330,-4)+text('An issue on the shelf.',990,729,560,44,ink,'display')+text('Sideways masthead. Numbered flavors.<br>Photography gets the front page.',990,798,560,23,ink)+text('Illustrative serving / generated photo',62,851,700,16,cream)
 add(cfg['b'],body,'#f4ead8' if r in [0,2,3] else '#ed613f','#43232e' if r==2 else ink,note='The alternative tests a different relation between image, lettering and structure. Images of finished dishes are illustrative concepts, not verified recipe photography.')
 # Range + formats. Large products, quiet functional labels.
 body=text('A system with room to grow',60,100,1450,57,None,'display')+text('Three illustrative flavors. Shared food photograph is a placeholder.',62,176,1450,25)
 for f in range(3):body+=pack(r,'a',f,90+f*360,285,240,[-4,1,4][f])
 body+=f'<div class="abs sampler" style="left:1200px;top:330px;width:305px;height:235px;background:{FLAVORS[1][2]};color:#31211e">'+letter(r,16,16,270,112,'#31211e')+text('THE SUPPER SELECTION',20,155,280,13,'#31211e','bold')+'</div>'
 body+=pack(r,'b',2,1270,584,130,7)
 body+=text('CARTON RANGE',86,710,1000,16,None,'small')+text('TRIAL CARTON / SHALLOW BOX',1190,791,370,16,None,'small')
 rules=[('Same warm ground. The flavor tint changes.<br>B wraps the sheet image onto the side; the serif stays fixed.','Uncoated visual finish. Aperture optional; no barrier claim.'),('A fixed pink band unifies the range.<br>Flavor color changes; the mark stays constant.','Dense flat ink appearance. Recipe photography needs a shoot.'),('A deep plum home with a different invitation color.<br>The flavor band continues around the side.','Matte exterior / warm liner appearance; finish unconfirmed.'),('One masthead, one loose drawing, one flavor headline.<br>The menu format trades drawing space for a large photograph.','Cream and colored board appearance; no stock claim.')][r]
 body+=text(rules[0],86,754,1050,24)+text(rules[1],86,841,1060,16)
 add(cfg['name']+' / range and formats',body,'#e5ded0' if r!=2 else '#43232e','#302b27' if r!=2 else cream,note='Architecture stress test only. Carton quantity, trial format, sampler contents, substrate and barrier specification remain open. Each flavor label is illustrative. Full system specifications in asset manifest.')

add('The letters do the work',letter(0,75,165,650,240,'#41251b')+letter(1,850,165,650,240,'#41251b')+letter(2,105,485,580,270,'#41251b')+letter(3,860,477,620,290,'#41251b')+text('The letters do the work',60,92,1300,52,None,'display')+text('Open counters / flared ends',78,429,700,21)+text('Tight fit / independent silhouettes',850,429,700,21)+text('Upright letters / a handwritten interruption',78,803,700,21)+text('Wide rhythm / a masthead, not a stamp',850,803,700,21),note='All four marks are original path constructions. Supporting type is intentionally separate and identified in the manifest. These are drawn studies, not completed brand assets or cleared names.')

add('The opening teaches the action',text('The opening teaches the action',60,105,1480,64,None,'display')+text('Every direction uses the same plain distinction.',63,194,1380,26)+ph('generated-outer-pack-off-neutral-v02.png',60,280,710,465)+ph('generated-portion-over-pot.png',830,280,710,465)+text('1 / Outer pack off',60,768,710,34,None,'bold')+text('2 / Whole food portion into boiling water',830,768,710,31,None,'bold')+text('Generated form studies based on the prototype. Recipe-specific steps remain to be confirmed.',61,852,1450,17),note='These generated concept images came from the older form study and are reused only to show the distinction between outer protection and intact food. No timings, recipe performance or outer material claims are made.')

body=text('Two worth pushing first',60,105,1450,69,None,'display')+pack(0,'b',0,140,265,270,-4)+pack(3,'a',1,920,300,210,4)
body+=text('Gosh / The close-up',515,302,420,39,None,'display')+text('The strongest way to turn the food’s own material into a brand asset.',515,416,360,28)+text('Needs: a warmer, more appetizing finished-food shot beside the sheet.',515,593,350,22)
body+=text('Club / The cover',1245,302,310,39,None,'display')+text('The strongest platform for distinctive lettering and an expanding food culture.',1260,416,280,28)+text('Needs: a more characterful illustration series and final optical lettering work.',1260,615,280,22)
body+=text('Other open tests: aperture retention, gatefold strength, small-size counters, final recipes and name clearance.',63,851,1480,17)
add('Two worth pushing first',body,'#f3ead8','#2e372b',note='Studio recommendation for continued development, not client approval. The explicit remaining weaknesses are retained in the review log.')

body=text('Built to keep working',60,112,1420,73,None,'display')+text('Editable drawings.<br>Honest image labels.<br>Room for the real food.',62,255,1130,66,None,'display')+text('24 pack-front vectors · 24 side panels · 12 top panels<br>4 original lettering systems · 2 original line drawings',65,567,1370,30)+text('Photos and reference images remain raster. Carton SVGs contain editable vectors with embedded raster images.<br>Flavor names, formats, materials and structures are studies. No production or recipe approval is implied.',65,694,1435,23)+text('Reference images: Julia’s Gosh and Sup boards. Sup = Secret Supper Club.<br>Project basis: November 12 brief, Decision Register, R2 v03, Reference Reset v04.',65,794,1435,19)
add('Built to keep working',body,'#32232b','#f3ead8')

fontcss=''.join(f'@font-face{{font-family:{k};src:url(data:font/ttf;base64,{base64.b64encode(p.read_bytes()).decode()})}}' for k,p in FONT_FILES.items())
css='''*{box-sizing:border-box}a{color:inherit;text-decoration:none}a:hover{text-decoration:underline}html,body{margin:0;background:#191b18;color:#252821;font-family:sans,Arial}body{padding-bottom:50px}.slide{width:1600px;height:900px;position:relative;overflow:hidden;transform-origin:top left;margin:0 auto 36px}.abs{position:absolute}.display{font-family:serif,Georgia;letter-spacing:-.055em;line-height:1.06}.bold{font-family:bold;line-height:1.12}.small{letter-spacing:.14em;font-size:16px}.abs:not(.display):not(.bold){line-height:1.35}.folio{position:absolute;z-index:20;top:28px;left:60px;right:60px;display:flex;align-items:center;font-size:12px;letter-spacing:.11em;font-family:mono}.folio span{margin-left:auto;margin-right:60px}.folio b{font-size:17px}.mark svg{width:100%;height:100%;overflow:visible}.pack{position:absolute;isolation:isolate;transform-origin:center bottom;filter:drop-shadow(12px 18px 0px #21180c18)}.packface{position:absolute;inset:0;z-index:2}.packface img{width:100%;height:100%;display:block}.packside{position:absolute;left:100%;top:0;width:30%;height:100%;transform:skewY(-18deg);transform-origin:left top;background:#ddd}.packside:after{content:"";position:absolute;inset:0;background:#25150421}.packside img{width:100%;height:100%;display:block}.packtop{position:absolute;bottom:100%;left:0;width:100%;height:6.962%;transform:skewX(-72deg);transform-origin:left bottom}.packtop:after{content:"";position:absolute;inset:0;background:#fff2}.packtop img{width:100%;height:100%;display:block}.sampler{position:absolute;transform:rotate(-7deg);box-shadow:0 20px 0 #37312c,0 23px 0 #211c17,10px 31px 0 #0002}.sampler:after{content:"";position:absolute;width:25px;height:235px;left:100%;top:0;transform:skewY(35deg);transform-origin:left top;background:#856c50}.gate{box-shadow:12px 14px 0 #43232e20;isolation:isolate}.gate>.abs{z-index:0}.door{position:absolute;top:0;width:180px;height:504px;overflow:hidden;z-index:2;background:#f4ead8;box-shadow:0px 0px 20px #0003}.door.left{left:-126px;transform:scaleX(.7) skewY(12deg);transform-origin:right center}.door.right{right:-126px;transform:scaleX(.7) skewY(-12deg);transform-origin:left center}.notes{display:none}nav{position:fixed;bottom:12px;right:22px;display:flex;gap:8px;z-index:100;background:#201f1de8;padding:6px 10px;color:#fff;font-size:12px;border-radius:3px}nav button{background:none;border:0;color:inherit;cursor:pointer;padding:6px 12px;font:inherit}nav span{padding:6px}.grid .slide{margin-bottom:36px}@page{size:16.666667in 9.375in;margin:0}@media print{html,body{background:white;padding:0}.slide{margin:0!important;zoom:1!important;transform:none!important;break-after:page;page-break-after:always}nav{display:none}}'''
js='''const slides=[...document.querySelectorAll('.slide')];let i=0;function resize(){const z=Math.min(1,(document.documentElement.clientWidth)/1600);slides.forEach(s=>s.style.zoom=z)}resize();addEventListener('resize',resize);function go(n){i=Math.max(0,Math.min(slides.length-1,n));slides[i].scrollIntoView({behavior:'instant'});document.querySelector('#counter').textContent=(i+1)+' / '+slides.length}document.addEventListener('keydown',e=>{if(['ArrowRight','ArrowDown','PageDown',' '].includes(e.key)){e.preventDefault();go(i+1)}if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key)){e.preventDefault();go(i-1)}if(e.key==='Home')go(0);if(e.key==='End')go(slides.length-1);if(e.key==='f')document.documentElement.requestFullscreen()});new IntersectionObserver(es=>{for(const e of es)if(e.isIntersecting){i=slides.indexOf(e.target);document.querySelector('#counter').textContent=(i+1)+' / '+slides.length}},{threshold:.6}).observe(slides[0]);slides.slice(1).forEach(s=>new IntersectionObserver(es=>{for(const e of es)if(e.isIntersecting){i=slides.indexOf(e.target);document.querySelector('#counter').textContent=(i+1)+' / '+slides.length}},{threshold:.6}).observe(s));'''
doc='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NakedPak — A very good reason to stay in — R2 v04</title><style>'+fontcss+css+'</style><body>'+''.join(slides)+'<nav aria-label="Presentation controls"><button onclick="go(i-1)" aria-label="Previous slide">←</button><span id="counter">1 / '+str(len(slides))+'</span><button onclick="go(i+1)" aria-label="Next slide">→</button><button onclick="document.documentElement.requestFullscreen()">Full screen</button></nav><script>'+js+'</script></body></html>'
(ROOT/'NKP-R2-Hype-v04.html').write_text(doc)
(ROOT/'source/slide-index.json').write_text(json.dumps([{'slide':i+1,'title':re.search(r'data-title="([^"]+)"',s).group(1)} for i,s in enumerate(slides)],indent=2))
print('Built',len(slides),'slides, 64 carton/sampler panels; HTML',len(doc),'bytes')
