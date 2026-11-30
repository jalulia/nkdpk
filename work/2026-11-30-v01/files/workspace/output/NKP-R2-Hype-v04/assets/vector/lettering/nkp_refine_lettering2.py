from pathlib import Path
import re
p=Path(__file__).parent
def change(s,key,d):return re.sub(fr'(<path id="{key}" fill-rule="evenodd" d=")[^"]*(")',lambda m:m[1]+d+m[2],s)
# Quiet reduced slab feet, sliced g terminal.
s=(p/'01-gosh-soft-v01.svg').read_text()
s=s.replace('C42 142 34 138 31 132 C29 126 24 123 19 124 C12 125 9 131 12 138 C17 150 33 157 52 157','C42 142 34 137 30 128 L14 134 C20 150 35 157 52 157')
s=s.replace('L222 84 L232 84','L221 87 L232 83')
s=change(s,'soft-h','M309 8 L333 2 L339 2 L339 43 C349 33 360 28 373 28 C394 28 405 40 405 62 L405 98 C405 106 409 110 413 111 L412 116 L373 116 L372 111 C378 109 382 106 382 98 L382 64 C382 49 375 42 364 42 C350 42 339 53 339 68 L339 98 C339 106 342 110 347 111 L346 116 L309 116 L308 111 C314 109 317 106 317 98 L317 25 C317 17 314 15 309 14 Z')
(p/'01-gosh-soft-v02.svg').write_text(s);(p/'quiet-gosh.svg').write_text(s)
# Loud expand o, compress s vertically, improve rhythm and apertures.
s=(p/'02-gosh-loud-v02.svg').read_text()
s=s.replace('id="loud-o"','transform="translate(8 0) translate(157 0) scale(1.1 1) translate(-157 0)" id="loud-o"')
s=s.replace('id="loud-s"','transform="translate(18 7) translate(0 47) scale(1 .95) translate(0 -47)" id="loud-s"')
s=change(s,'loud-h','M394 17 L435 4 L443 4 L438 65 C448 53 461 47 476 47 C502 47 516 64 515 94 L512 144 C511 157 513 167 518 176 L478 179 C474 167 473 157 474 143 L477 102 C478 86 473 78 463 79 C448 80 439 93 438 108 L435 178 L396 178 L404 44 C405 36 400 34 394 35 Z')
s=s.replace('id="loud-h"','transform="translate(18 0)" id="loud-h"').replace('id="loud-exclamation"','transform="translate(18 0)" id="loud-exclamation"')
s=s.replace('viewBox="-2 -2 592 194"','viewBox="-2 -2 612 194"')
(p/'02-gosh-loud-v03.svg').write_text(s);(p/'loud-gosh.svg').write_text(s)
# Secret mixed voice. Original script outlines — no font or rendered text.
s=(p/'03-secret-supper-club-v01.svg').read_text()
s=re.sub(r'<path id="secret-1-[^"]+"[^>]*/>','',s)
script={
's':'M46 9 C36 2 21 7 12 19 C4 30 11 37 21 42 C28 46 29 51 24 55 C20 59 13 59 8 54 L0 62 C9 69 21 68 31 60 C44 49 40 40 28 34 C19 29 18 25 23 20 C28 15 35 15 40 18 Z',
'u':'M58 16 L68 14 L56 47 C52 59 60 62 69 54 C76 48 82 35 89 17 L100 15 L84 55 C82 60 85 60 95 54 L99 59 C84 73 71 69 74 57 C63 68 49 69 45 60 C40 51 49 34 58 16 Z',
'p1':'M112 18 L123 15 L119 26 C130 14 141 13 148 20 C157 30 147 52 131 61 C124 65 116 66 110 62 L97 98 L85 98 Z M117 39 L112 54 C118 58 125 55 132 47 C140 38 143 28 138 26 C132 22 123 29 117 39 Z',
'p2':'M163 18 L174 15 L170 26 C181 14 192 13 199 20 C208 30 198 52 182 61 C175 65 167 66 161 62 L148 98 L136 98 Z M168 39 L163 54 C169 58 176 55 183 47 C191 38 194 28 189 26 C183 22 174 29 168 39 Z',
'e':'M247 52 C237 63 224 69 214 64 C202 58 208 39 220 25 C230 14 244 10 250 18 C258 29 243 44 221 48 C218 56 221 60 228 57 C234 55 239 52 243 48 Z M224 41 C237 36 245 28 242 24 C239 20 229 30 224 41 Z',
'r':'M260 20 L272 15 L267 31 C280 16 288 15 293 21 L287 32 C282 26 275 31 267 43 L258 65 L247 65 Z M289 55 C298 51 303 47 307 42 L312 46 C305 56 297 61 289 64 Z'}
body=''.join(f'<path id="secret-script-{k}" fill-rule="evenodd" d="{d}"/>' for k,d in script.items())
s=s.replace('</g></svg>',f'<g transform="translate(17 116) scale(1.07 .92)">{body}</g></g></svg>')
(p/'03-secret-supper-club-v02.svg').write_text(s);(p/'secret-ssc.svg').write_text(s)
# Club stencil accents: cuts interrupt only E horizontal joins and U bottom.
s=(p/'04-secret-supper-club-v01.svg').read_text()
# Add precise rectangular counter cuts inside the black E stems, contained in glyphs.
s=re.sub(r'(<path id="club-[^"]*-E" fill-rule="evenodd" d=")([^"]+)(")',lambda m:m[1]+m[2]+' M17 17 L20 17 L20 88 L17 88 Z'+m[3],s)
# C open already, leave readable. An S has an internal white notch rather than arbitrary allover clipping.
s=re.sub(r'(<path id="club-[^"]*-S" fill-rule="evenodd" d=")([^"]+)(")',lambda m:m[1]+m[2]+' M34 46 L49 46 L49 49 L34 49 Z'+m[3],s)
(p/'04-secret-supper-club-v02.svg').write_text(s);(p/'club-ssc.svg').write_text(s)
