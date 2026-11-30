from pathlib import Path
import fitz
ROOT=Path(__file__).parent
OUT=ROOT/'output'; OUT.mkdir(exist_ok=True)
W,H=960,640
doc=fitz.open()
fonts={'r':'/Library/Fonts/NBInternationalProReg.otf','b':'/Library/Fonts/NBInternationalProBol.otf','d':'source://user-home/Library/Fonts/TAYLosa.otf'}
ink=(.075,.075,.065); yellow=(1,.78,.03)
imgs={int(p.name[:2]):p for p in (ROOT/'images').glob('*.png')}
def page(bg=None):
 p=doc.new_page(width=W,height=H)
 for n,f in fonts.items():p.insert_font(fontname=n,fontfile=f)
 if bg:p.draw_rect(p.rect,color=None,fill=bg)
 return p
def text(p,s,x,y,w=800,size=16,font='r',color=ink,h=160):
 r=p.insert_textbox(fitz.Rect(x,y,x+w,y+h),s,fontsize=size,fontname=font,color=color,lineheight=1.35)
 if r<0:raise ValueError((s,r))
def pic(p,f,rect):p.insert_image(fitz.Rect(rect),filename=str(f),keep_proportion=True)
def full(n):
 p=page();pic(p,imgs[n],(0,0,W,H));return p
def foot(p,s='Generated concept photograph',white=False):
 col=(1,1,1) if white else ink
 text(p,s,26,613,850,9,color=col,h=20)
 text(p,f'{len(doc):02}',910,613,25,9,color=col,h=20)
def link(p,label,url,x,y,w=250):
 text(p,label,x,y,w,9,h=28)
 p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(x,y,x+w,y+24),'uri':url})
def rail(p,kicker,title,body):
 text(p,kicker,30,28,250,10,font='b',h=30)
 text(p,title,30,67,245,30,font='b',h=135)
 text(p,body,30,207,245,13,h=180)

p=full(1)
text(p,'NAKEDPAK',30,28,450,39,font='d',h=65)
text(p,'Miso Mushroom',32,83,400,20,font='b',h=35)
text(p,'Soup as edible art.\nThe pleasure is making it yours.',32,133,390,18,h=60)
foot(p,'ART DIRECTION / PHYSICAL PROTOTYPE PROPOSAL     •     Generated serving concept')

p=full(2)
p.draw_rect(fitz.Rect(24,24,328,98),fill=(1,1,1),color=None)
text(p,'Start with the broth.',36,34,280,23,font='b',h=40)
text(p,'Texture before explanation.',36,68,280,12,h=25)
foot(p,'Generated serving concept / formulation and ingredients to be confirmed')

p=page()
rail(p,'THE PHOTOGRAPHIC LANGUAGE','Dinner, at a\nhuman distance.','From Heyday: hard light, direct color and an easy arrangement. Here the bowl takes the lead; the spoon and water glass give it a place in daily life.')
pic(p,ROOT/'sources/heyday.jpg',(30,365,198,575))
link(p,'Original reference / Heyday • saved pin','https://www.pinterest.com/pin/2392606049678177/',30,579,250)
pic(p,imgs[3],(293,85,960,530))
text(p,'Changed: the hard light stays; the red-and-blue set and packaging do not.',313,550,590,13,h=45)
foot(p,'Original reference at left / generated serving concept at right')

p=page()
text(p,'Keep the real object.',30,26,800,32,font='b',h=50)
pic(p,ROOT/'prototype-1-0.jpeg',(30,100,258,506))
pic(p,imgs[4],(285,91,960,541))
text(p,'ORIGINAL / NAAMA’S PROTOTYPE',30,522,250,10,font='b',h=25)
text(p,'Hand scale, fine filling and an irregular flecked sheet.',30,547,230,12,h=48)
text(p,'GENERATED / FORM STUDY',310,547,600,10,font='b',h=25)
text(p,'Changed: light and framing. Preserved: the loose fold and palm-sized portion.',310,570,610,13,h=40)
foot(p,'Prototype is a form reference, not verified Miso Mushroom product photography.')

p=full(5)
text(p,'The fold is the detail.',30,29,650,32,font='b',h=60)
text(p,'A seam crossing the filling. Visible seasoning. Uneven edges.',32,81,650,14,h=35)
foot(p,'Generated seam study / based on the folded prototype')

p=page()
rail(p,'MATERIAL, SEEN CLOSE','Let the flecks\ndo the work.','The unfilled sheet reference has finer herb fragments than the folded portion. This separate material study uses backlight to reveal the inclusions and delicate edge.')
pic(p,ROOT/'prototype-1-1.jpeg',(30,365,200,584))
pic(p,imgs[6],(292,80,960,526))
text(p,'ORIGINAL / NAAMA’S SHEET STUDY',30,592,255,9,font='b',h=18)
text(p,'Changed: the light passes through the sheet, making its food character visible.',312,548,600,14,h=55)
foot(p,'Original reference at left / generated material study at right')

p=page(bg=yellow)
rail(p,'THE MAILER','One detail.\nOne strong face.','Rose lets an ingredient detail carry the design. NakedPak gives that role to its own fold and filling: one printed photograph, a broad wordmark and a clear flavor name.')
pic(p,ROOT/'sources/rose.jpg',(30,365,198,575))
link(p,'Original reference / Rose • saved pin','https://www.pinterest.com/pin/2392606049659084/',30,580,250)
pic(p,imgs[7],(292,78,960,524))
text(p,'Changed: a shallow yellow paper mailer with its own type and food image.',312,546,608,14,h=55)
foot(p,'Original reference at left / generated mailer concept at right')

p=full(8)
text(p,'A bite inside.',26,30,220,26,font='b',h=45)
text(p,'The lid returns to\nthe opening photograph.',28,79,200,13,h=60)
foot(p,'Generated mailer concept / first lid lift')

p=full(9)
text(p,'Two places.',27,34,183,25,font='b',h=45)
text(p,'The sealed sample\nsits on the left.\nThe paper has its\nown channel.',28,85,165,14,h=120)
foot(p,'Generated mailer concept / overhead view')

p=full(10)
text(p,'Pull the paper.',702,32,232,23,font='b',h=50)
text(p,'Three panels stay attached.\nThe sealed sample stays put.',704,81,230,13,h=65)
foot(p,'Generated mailer concept / attached accordion, low angle')

p=page()
text(p,'Make the instruction worth remembering.',30,26,885,31,font='b',h=50)
pic(p,ROOT/'sources/graza.jpg',(30,108,277,390))
pic(p,ROOT/'sources/riff.jpg',(345,108,625,390))
text(p,'GRAZA / ORIGINAL REFERENCE',30,403,275,10,font='b',h=25)
text(p,'An opening gesture and a memorable line.\nOur change: three short, literal actions.',30,429,280,13,h=70)
text(p,'RIFF / ORIGINAL SAVED PIN',345,403,285,10,font='b',h=25)
text(p,'From the saved pin: clear hierarchy.\nFrom Riff’s recipe page: a numbered\norder of operations.',345,429,290,13,h=85)
text(p,'Outer pack off.\nWhole portion in.\nSoup.',665,147,270,29,font='b',h=200)
text(p,'Our strip turns that order into one attached piece of paper. It never lifts the sample.',665,365,260,16,h=115)
link(p,'Graza / source pin','https://www.pinterest.com/pin/2392606049678054/',30,544)
link(p,'Riff / source pin','https://www.pinterest.com/pin/2392606049678211/',345,544)
link(p,'Riff / cooking sequence on recipe page','https://eatriff.com/products/sesame-ginger-noodles',345,570,300)
foot(p,'Reference images are original third-party material / NakedPak wording is proposed artwork')

p=full(11)
text(p,'Outer pack off.',30,27,460,31,font='b',h=50)
foot(p,'Generated handling concept / the white outer packet is removed; the flecked food sheet stays on.')

p=full(12)
text(p,'Whole portion in.',655,28,275,28,font='b',h=80)
text(p,'One intact food portion.\nA real, ordinary pot.',658,112,270,15,h=70)
p.draw_rect(fitz.Rect(20,605,480,633),fill=(1,1,1),color=None)
foot(p,'Generated preparation concept / no outer packaging enters the water.')

p=page()
text(p,'The change happens in the broth.',30,27,850,33,font='b',h=60)
pic(p,imgs[13],(0,128,475,445))
pic(p,imgs[14],(485,128,960,445))
text(p,'CONTACT',30,468,400,11,font='b',h=25)
text(p,'The intact portion meets the water.',30,496,420,17,h=70)
text(p,'FIRST STIR',507,468,400,11,font='b',h=25)
text(p,'The filling loosens. The broth clouds.',507,496,420,17,h=70)
foot(p,'Generated preparation concepts / matched camera, pot and light; no timing or performance claim.')

p=full(15)
foot(p,'Dinner takes the foreground. / Generated serving and mailer concept')

p=page(bg=yellow)
text(p,'THE DECISION',30,29,800,11,font='b',h=30)
text(p,'Approve the Miso Mushroom\nart direction and mailer\nfor physical prototyping.',30,92,880,43,font='b',h=195)
text(p,'Not for production.',32,294,700,26,font='b',h=55)
text(p,'Build the shallow shell, sample retention and attached three-panel strip. Check the lid print, fold clearance and pull action with the real sample.',32,380,430,18,h=135)
text(p,'Confirm the launch recipe and photograph the prepared product before production. These generated serving concepts use noodles to connect to Naama’s form reference; the prototype does not verify the Miso Mushroom formulation.',508,382,415,15,h=150)
text(p,'SOURCE BASIS',32,550,400,10,font='b',h=25)
text(p,'Naked Pak_brand recommendations_11-2-2026.pdf • Impossible - Pictures.pdf (Naama)\nJulia’s nkdpk Pinterest board • Riff recipe page. Reference images credited beside the decisions.',32,574,870,11,h=42)
doc.set_metadata({'title':'NakedPak — Miso Mushroom / Art Direction','author':'Creative direction study','subject':'Generated concepts and original references; physical prototyping recommendation'})
doc.subset_fonts()
path=OUT/'NakedPak_Miso_Mushroom_Art_Direction.pdf'
doc.save(path,garbage=4,deflate=True)
render=OUT/'pages';render.mkdir(exist_ok=True)
for i,p in enumerate(doc):p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(render/f'page-{i+1:02}.png')
print(f'{path}: {len(doc)} pages rendered')
