from pathlib import Path
p=Path(__file__).parent
s=(p/'03-secret-supper-club-v02.svg').read_text().replace(' M289 55 C298 51 303 47 307 42 L312 46 C305 56 297 61 289 64 Z','')
# actual string has Z before M rather than space? remove explicitly:
s=s.replace('M289 55 C298 51 303 47 307 42 L312 46 C305 56 297 61 289 64 Z','')
(p/'03-secret-supper-club-v03.svg').write_text(s);(p/'secret-ssc.svg').write_text(s)
s=(p/'04-secret-supper-club-v02.svg').read_text().replace(' M34 46 L49 46 L49 49 L34 49 Z','').replace('M17 17 L20 17 L20 88 L17 88 Z','M16 4 L20 4 L20 101 L16 101 Z')
(p/'04-secret-supper-club-v03.svg').write_text(s);(p/'club-ssc.svg').write_text(s)
