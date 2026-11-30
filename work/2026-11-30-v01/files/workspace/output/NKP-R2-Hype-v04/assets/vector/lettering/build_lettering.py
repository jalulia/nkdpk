from pathlib import Path
import json
from xml.sax.saxutils import escape
OUT=Path(__file__).parent

def path(d,name,transform=''):
 return f'<path id="{name}" fill-rule="evenodd" d="{d}"'+(f' transform="{transform}"' if transform else '')+'/>'
def svg(name,title,body,vb):
 (OUT/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-labelledby="title"><title id="title">{escape(title)}</title><g fill="#111111">{body}</g></svg>')

# Quiet Gosh. Original outlines; one real open counter each in g and o.
soft=[]
soft.append(path('M80 37 C70 30 61 28 51 28 C20 28 3 49 3 76 C3 102 20 118 45 118 C61 118 72 112 80 102 L80 117 C80 133 68 142 52 142 C42 142 34 138 31 132 C29 126 24 123 19 124 C12 125 9 131 12 138 C17 150 33 157 52 157 C85 157 103 141 103 113 L103 28 L98 28 C93 33 87 36 80 37 Z M79 62 C82 81 78 103 60 106 C43 109 30 97 28 77 C26 58 33 42 49 40 C64 38 76 46 79 62 Z','soft-g'))
soft.append(path('M163 28 C132 28 115 47 115 74 C115 102 133 118 161 118 C191 118 210 99 210 72 C210 45 191 28 163 28 Z M156 40 C172 37 183 50 186 71 C189 92 182 105 168 107 C153 109 142 96 139 76 C136 55 143 42 156 40 Z','soft-o'))
soft.append(path('M289 32 L289 58 L280 58 C275 44 267 38 254 38 C243 38 236 43 236 51 C236 60 248 64 260 68 C280 74 293 81 293 96 C293 111 279 119 259 119 C246 119 233 115 224 110 L222 84 L232 84 C238 101 246 109 260 109 C270 109 277 105 277 98 C277 90 266 86 252 81 C231 74 221 66 221 53 C221 38 236 28 254 28 C266 28 277 30 289 32 Z','soft-s'))
soft.append(path('M308 8 L334 2 L340 2 L340 43 C349 32 361 28 374 28 C395 28 405 39 405 62 L405 98 C405 107 410 109 417 110 L417 116 L369 116 L369 110 C378 109 381 107 381 98 L381 64 C381 49 375 42 364 42 C350 42 340 53 340 68 L340 98 C340 107 344 109 351 110 L351 116 L305 116 L305 110 C314 109 317 106 317 98 L317 25 C317 17 314 15 308 14 Z','soft-h'))
svg('01-gosh-soft-v01','Gosh — softly, original drawn lettering',''.join(soft),'-1 -2 423 163')

# Loud Gosh: deliberately unlike the quiet mark, compact high contrast block brush construction.
loud=[]
loud.append(path('M150 36 C132 15 110 5 80 5 C31 5 4 40 4 97 C4 150 28 181 73 181 C107 181 130 167 148 151 L149 91 L80 91 L80 120 L111 119 L110 139 C100 148 90 152 79 151 C55 149 43 131 43 96 C43 58 56 36 79 35 C95 34 107 43 114 58 Z','loud-G'))
loud.append(path('M216 47 C180 47 159 71 159 114 C159 157 181 182 216 182 C254 182 277 157 277 111 C277 70 256 47 216 47 Z M214 79 C228 77 238 89 238 112 C238 136 229 150 216 150 C203 150 196 137 196 116 C196 94 201 82 214 79 Z','loud-o'))
loud.append(path('M379 55 L372 85 C360 78 346 75 334 77 C326 78 322 83 325 88 C329 94 341 96 353 100 C375 107 385 118 382 139 C379 167 355 183 325 181 C307 180 291 176 281 170 L288 138 C302 147 315 151 328 151 C338 152 346 148 347 142 C349 135 339 130 325 126 C303 119 286 111 287 89 C288 64 307 49 334 46 C352 44 365 48 379 55 Z','loud-s'))
loud.append(path('M396 11 L433 4 L433 66 C443 53 456 47 470 47 C495 47 508 65 508 96 L508 143 C508 155 510 166 513 177 L473 179 C471 167 471 156 471 143 L471 101 C471 85 467 78 457 79 C444 80 434 93 433 108 L433 178 L396 178 Z','loud-h'))
loud.append(path('M535 12 L578 8 L565 124 L535 125 Z M552 140 C567 140 576 149 576 162 C576 176 566 186 552 186 C538 186 528 177 528 164 C528 150 538 140 552 140 Z','loud-exclamation'))
svg('02-gosh-loud-v01','Gosh! — aloud, original drawn lettering',''.join(loud),'-2 -2 586 194')

# Secret. Narrow custom capitals, open joints, soft bowls, wedge feet.
secret={
'S':(51,'M46 5 L46 26 L40 26 C37 14 32 9 23 9 C15 9 10 15 10 23 C10 33 17 38 27 46 C41 56 48 65 48 78 C48 95 38 103 24 103 C15 103 6 100 1 96 L1 73 L7 73 C10 88 16 96 25 96 C34 96 39 90 39 82 C39 73 32 66 22 59 C8 48 2 40 2 27 C2 11 11 2 25 2 C33 2 40 3 46 5 Z'),
'E':(49,'M2 4 L46 4 L47 25 L41 25 C39 14 36 11 28 11 L17 11 L17 47 L29 47 C35 47 37 44 38 37 L43 37 L43 66 L38 66 C37 57 35 54 29 54 L17 54 L17 94 L29 94 C37 94 40 89 43 77 L49 77 L47 101 L2 101 L2 96 C7 95 8 92 8 85 L8 20 C8 13 7 10 2 9 Z'),
'C':(53,'M48 7 L48 29 L42 29 C39 15 34 10 26 10 C14 10 10 25 10 51 C10 78 16 95 28 95 C36 95 42 86 45 75 L51 77 C46 95 38 103 26 103 C9 103 0 85 0 53 C0 20 10 2 28 2 C35 2 42 4 48 7 Z'),
'R':(53,'M2 4 L24 4 C42 4 50 13 50 28 C50 42 41 51 31 54 C38 60 41 70 45 83 C47 91 49 95 54 97 L54 101 L39 101 C35 89 33 79 30 69 C28 62 24 57 18 56 L17 56 L17 85 C17 92 18 95 23 96 L23 101 L2 101 L2 96 C7 95 8 92 8 85 L8 20 C8 13 7 10 2 9 Z M17 11 L17 49 L23 49 C34 49 40 43 40 29 C40 17 35 11 25 11 Z'),
'T':(51,'M0 4 L51 4 L52 28 L46 28 C44 16 41 11 35 11 L30 11 L30 85 C30 92 32 95 37 96 L37 101 L13 101 L13 96 C19 95 20 92 20 85 L20 11 L15 11 C9 11 6 16 5 28 L-1 28 Z'),
'U':(54,'M0 4 L22 4 L22 9 C17 10 16 13 16 20 L16 70 C16 87 21 95 30 95 C39 95 44 86 44 70 L44 20 C44 13 42 10 37 9 L37 4 L56 4 L56 9 C51 10 50 13 50 20 L50 71 C50 92 41 103 27 103 C12 103 6 92 6 72 L6 20 C6 13 5 10 0 9 Z'),
'P':(49,'M2 4 L25 4 C42 4 51 14 51 31 C51 49 40 58 23 58 L17 58 L17 85 C17 92 19 95 25 96 L25 101 L2 101 L2 96 C7 95 8 92 8 85 L8 20 C8 13 7 10 2 9 Z M17 11 L17 51 L23 51 C34 51 40 44 40 31 C40 17 34 11 25 11 Z'),
'L':(48,'M2 4 L25 4 L25 9 C19 10 17 13 17 20 L17 94 L28 94 C36 94 40 87 43 74 L49 74 L47 101 L2 101 L2 96 C7 95 8 92 8 85 L8 20 C8 13 7 10 2 9 Z'),
'B':(51,'M2 4 L26 4 C41 4 49 13 49 27 C49 39 42 47 33 50 C46 52 53 60 53 74 C53 92 42 101 24 101 L2 101 L2 96 C7 95 8 92 8 85 L8 20 C8 13 7 10 2 9 Z M17 11 L17 47 L23 47 C33 47 39 40 39 28 C39 17 34 11 25 11 Z M17 54 L17 94 L24 94 C36 94 42 87 42 74 C42 60 35 54 23 54 Z')}

secret_body=[]
for row,word in enumerate(['SECRET','SUPPER','CLUB']):
 widths=[secret[c][0] for c in word]; gap=10 if row<2 else 25
 total=sum(widths)+gap*(len(word)-1);x=(370-total)/2
 for i,c in enumerate(word):
  secret_body.append(path(secret[c][1],f'secret-{row}-{i}-{c}',f'translate({x:.2f} {row*115})'));x+=secret[c][0]+gap
svg('03-secret-supper-club-v01','Secret Supper Club — the invitation, original drawn lettering',''.join(secret_body),'0 -1 370 338')

# Club. Wide exuberant editorial shapes. Broad slabs cut by thin continuous counters.
club={
'S':(73,'M68 4 L68 32 L52 32 C49 20 44 16 35 16 C27 16 22 20 22 26 C22 34 32 36 44 40 C63 46 73 54 73 71 C73 91 56 103 34 103 C22 103 10 100 2 96 L2 67 L19 67 C23 82 28 89 38 89 C46 89 52 85 52 79 C52 71 41 67 28 63 C10 57 1 47 1 32 C1 13 16 1 37 1 C49 1 59 2 68 4 Z'),
'E':(71,'M0 4 L68 4 L69 31 L54 31 C51 21 47 17 37 17 L29 17 L29 44 L47 44 L47 57 L29 57 L29 88 L39 88 C50 88 55 82 58 70 L73 70 L71 101 L0 101 L0 88 L9 86 L9 19 L0 17 Z'),
'C':(76,'M70 6 L70 36 L54 36 C51 21 47 15 38 15 C27 15 23 27 23 50 C23 76 28 89 42 89 C52 89 60 80 63 68 L77 72 C72 93 58 104 38 104 C14 104 0 85 0 54 C0 20 14 1 39 1 C50 1 62 3 70 6 Z'),
'R':(80,'M0 4 L39 4 C63 4 76 14 76 31 C76 46 65 54 52 57 C60 61 66 73 72 87 L81 90 L81 101 L53 101 L37 63 L30 63 L30 87 L40 89 L40 101 L0 101 L0 89 L9 87 L9 19 L0 17 Z M30 17 L30 50 L37 50 C49 50 55 45 55 34 C55 22 49 17 38 17 Z'),
'T':(77,'M0 4 L78 4 L79 35 L65 35 C62 23 58 18 50 17 L50 87 L62 90 L62 101 L16 101 L16 90 L28 87 L28 17 C20 18 15 23 12 35 L-1 35 Z'),
'U':(80,'M0 4 L41 4 L41 17 L31 20 L31 69 C31 82 35 89 45 89 C55 89 61 82 61 69 L61 20 L51 17 L51 4 L83 4 L83 17 L75 20 L75 69 C75 91 61 104 40 104 C19 104 9 91 9 70 L9 20 L0 17 Z'),
'P':(77,'M0 4 L39 4 C65 4 78 15 78 34 C78 54 63 66 39 66 L30 66 L30 87 L43 90 L43 101 L0 101 L0 90 L9 87 L9 19 L0 17 Z M30 17 L30 53 L37 53 C49 53 55 47 55 35 C55 23 49 17 37 17 Z'),
'L':(69,'M0 4 L43 4 L43 17 L30 20 L30 88 L39 88 C49 88 55 80 58 65 L73 65 L70 101 L0 101 L0 89 L9 87 L9 19 L0 17 Z'),
'B':(78,'M0 4 L42 4 C64 4 75 14 75 28 C75 41 67 48 56 51 C71 53 80 62 80 76 C80 92 66 101 43 101 L0 101 L0 89 L9 87 L9 19 L0 17 Z M30 17 L30 45 L38 45 C49 45 54 40 54 31 C54 22 49 17 39 17 Z M30 59 L30 88 L40 88 C52 88 58 84 58 74 C58 64 51 59 40 59 Z')}
club_body=[]
# Shallow arch in the SECRET baseline: this is a composed word, not a warped font.
for row,word in enumerate(['SECRET','SUPPER','CLUB']):
 gap=5 if row<2 else 25
 total=sum(club[c][0] for c in word)+gap*(len(word)-1)
 scale=1 if row<2 else 1.21
 x=(500-total*scale)/2
 for i,c in enumerate(word):
  y=row*115 + ([8,3,0,0,3,8][i] if row==0 else 0)
  club_body.append(path(club[c][1],f'club-{row}-{i}-{c}',f'translate({x:.2f} {y}) scale({scale})'));x+=(club[c][0]+gap)*scale
svg('04-secret-supper-club-v01','Secret Supper Club — the club masthead, original drawn lettering',''.join(club_body),'0 -1 500 360')

notes=[
 {'file':'01-gosh-soft-v01.svg','name':'Gosh / softly','construction':'Original Bézier paths. Broad single-storey g with a short recurved descender; oval o has an oblique stress; narrow s waist and squared beak on h. Open counters, slightly overshooting rounds. No typeface scaffold.','reference':'Clue packaging: https://www.pinterest.com/pin/2392606049710611/','remaining':'Small-size optical proof and stencil/aperture conversion remain separate studies. Descender makes this a wide rather than square lockup.'},
 {'file':'02-gosh-loud-v01.svg','name':'Gosh! / aloud','construction':'Original Bézier paths. Large open G, low round o, narrow flowing s, high h; curved mass alternates with straight upright strokes. Deliberately uneven letter widths with open counters; ordinary punctuation does not mimic the food. No typeface scaffold.','reference':'Well&Truly: https://www.pinterest.com/pin/2392606049697839/ and Lubalin OK: https://www.pinterest.com/pin/2392606049710612/','remaining':'Will need final optical fitting on actual carton sizes. Avoid adding outlines or shadows that close counters.'},
 {'file':'03-secret-supper-club-v01.svg','name':'Secret Supper Club / secret','construction':'Original narrow uppercase skeleton. Soft bowls, wedge feet, broad open C; three lines with a generous CLUB cadence. Full name stays readable. No typeface scaffold.','reference':'Full-name hierarchy informed by current club references; secret is expressed in package opening, not hidden letters.','remaining':'Fine serifs require a production minimum-size proof. This is an exploratory display mark, not an installed font.'},
 {'file':'04-secret-supper-club-v01.svg','name':'Secret Supper Club / club','construction':'Original broad slab skeleton. Strong contrast in bowls and rectangular stems; SECRET follows a shallow arch, SUPPER has a flat steady line, CLUB opens wider. No typeface scaffold.','reference':'Pasta Social Club: https://www.pinterest.com/pin/2392606049697373/','remaining':'Heavy slab vocabulary is intentionally a test; independent critique should reject it if it reads too generic nostalgia once paired with imagery.'}
]
(OUT/'lettering-manifest.json').write_text(json.dumps(notes,indent=2))
print('\n'.join(str(OUT/f['file']) for f in notes))
