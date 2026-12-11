import math,random,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920;R='/home/claude/rumah-aspirasi-video/';FN='/tmp/fnt/'
OUT=R+'ucapan/2026-12-11-wapres-amran/'
F=lambda n,s:ImageFont.truetype(FN+n+'.ttf',s)
rng=np.random.default_rng(3)
# ---------- background ----------
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
d=np.sqrt((xx-W/2)**2+((yy-760)*0.8)**2)/1150
k=np.clip(1-d,0,1)**1.6
bg=np.zeros((H,W,3),np.float32)
bg[...,0]=6+22*k;bg[...,1]=7+20*k;bg[...,2]=12+38*k   # RGB: deep navy-black
# light rays from top
ang=np.arctan2(xx-W/2,yy+300)
rays=(np.sin(ang*26)*0.5+0.5)**6*np.clip(1-(yy/1300),0,1)*np.clip(1-np.abs(ang)/0.9,0,1)
bg+=rays[...,None]*np.array([60,48,22])*0.55
bg+=rng.normal(0,2.2,(H,W,1))
base=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)).convert('RGBA')
# bokeh
bk=Image.new('RGBA',(W,H),(0,0,0,0));b=ImageDraw.Draw(bk)
random.seed(11)
for i in range(38):
    x,y=random.randrange(W),random.choice([random.randrange(0,700),random.randrange(1100,1700)]);r=random.randrange(6,26)
    b.ellipse([x-r,y-r,x+r,y+r],fill=(235,195,110,random.randrange(18,55)))
base=Image.alpha_composite(base,bk.filter(ImageFilter.GaussianBlur(4)))
# ---------- gold foil helper ----------
def foil(size):
    w,h=size;t=np.linspace(0,1,h)[:,None]
    stops=[(0,(120,86,34)),(.22,(246,222,150)),(.42,(201,154,64)),(.58,(255,240,190)),(.78,(176,128,48)),(1,(236,203,124))]
    out=np.zeros((h,w,3),np.float32)
    for c in range(3):
        out[...,c]=np.interp(t,[s[0] for s in stops],[s[1][c] for s in stops])
    diag=(np.sin((np.arange(w)[None,:]*0.012+np.arange(h)[:,None]*0.02))*0.08+1)
    out*=diag[...,None];out+=rng.normal(0,4,(h,w,1))
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
GOLDMASK=Image.new('L',(W,H),0)
def gold_text(img,xy,s,font,anchor='mt',shadow=True,spacing=0):
    m=Image.new('L',(W,H),0);dm=ImageDraw.Draw(m)
    if spacing:
        tw=sum(dm.textlength(ch,font=font) for ch in s)+spacing*(len(s)-1);x=xy[0]-tw/2
        for ch in s:dm.text((x,xy[1]),ch,font=font,fill=255,anchor='lt');x+=dm.textlength(ch,font=font)+spacing
    else:dm.text(xy,s,font=font,fill=255,anchor=anchor)
    if shadow:
        sh=Image.new('RGBA',(W,H),(0,0,0,0));sh.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v:v*0.85))
        img.alpha_composite(sh,(3,6))
    g=foil((W,H)).convert('RGBA');g.putalpha(m);img.alpha_composite(g)
    GOLDMASK.paste(255,mask=m)
def plain(img,xy,s,font,fill,spacing=0,anchor='mt'):
    dr=ImageDraw.Draw(img)
    if spacing:
        tw=sum(dr.textlength(ch,font=font) for ch in s)+spacing*(len(s)-1);x=xy[0]-tw/2
        for ch in s:dr.text((x,xy[1]),ch,font=font,fill=fill,anchor='lt');x+=dr.textlength(ch,font=font)+spacing
    else:dr.text(xy,s,font=font,fill=fill,anchor=anchor)
im=base
# ---------- frame ----------
fr=Image.new('L',(W,H),0);f=ImageDraw.Draw(fr)
for ins,wd in [(34,3),(48,1)]:f.rectangle([ins,ins,W-ins,H-ins],outline=255,width=wd)
for cx,cy,sx,sy in [(34,34,1,1),(W-34,34,-1,1),(34,H-34,1,-1),(W-34,H-34,-1,-1)]:
    f.line([(cx,cy+sy*90),(cx+sx*28,cy+sy*28),(cx+sx*90,cy)],fill=255,width=3)
    f.polygon([(cx+sx*28,cy+sy*14),(cx+sx*42,cy+sy*28),(cx+sx*28,cy+sy*42),(cx+sx*14,cy+sy*28)],fill=255)
g=foil((W,H)).convert('RGBA');g.putalpha(fr);im.alpha_composite(g)
def divider(y,w=560):
    m=Image.new('L',(W,H),0);dm=ImageDraw.Draw(m)
    dm.line([(W/2-w/2,y),(W/2-40,y)],fill=255,width=2);dm.line([(W/2+40,y),(W/2+w/2,y)],fill=255,width=2)
    dm.polygon([(W/2,y-14),(W/2+16,y),(W/2,y+14),(W/2-16,y)],fill=255)
    for s in(-1,1):dm.ellipse([W/2+s*28-4,y-4,W/2+s*28+4,y+4],fill=255);dm.ellipse([W/2+s*w/2-5,y-5,W/2+s*w/2+5,y+5],fill=255)
    g=foil((W,H)).convert('RGBA');g.putalpha(m);im.alpha_composite(g)
# ---------- logo (small, required) ----------
logo=Image.open(R+'brand/logo_resmi.jpg').convert('RGB').crop((130,290,960,530))
lw=250;logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
lm=Image.new('L',logo.size,0);ImageDraw.Draw(lm).rounded_rectangle([0,0,logo.width-1,logo.height-1],12,fill=255)
im.paste(logo,(int(W/2-lw/2),86),lm)
bd=ImageDraw.Draw(im);bd.rounded_rectangle([W/2-lw/2-4,82,W/2+lw/2+4,86+logo.height+4],14,outline=(214,176,98),width=2)
# ---------- text ----------
y=86+logo.height+44
gold_text(im,(W/2,y),'Selamat & Sukses',F('Pinyon',112));y+=150
plain(im,(W/2,y),'ATAS PELANTIKAN',F('Cinzel-Medium',30),(226,214,186),spacing=10);y+=70
gold_text(im,(W/2,y),'ANDI AMRAN',F('Cinzel-Bold',104));y+=122
gold_text(im,(W/2,y),'SULAIMAN',F('Cinzel-Bold',104));y+=140
divider(y);y+=40
plain(im,(W/2,y),'WAKIL PRESIDEN',F('Cinzel-Bold',50),(245,238,222),spacing=6);y+=66
plain(im,(W/2,y),'REPUBLIK INDONESIA',F('Cinzel-Medium',36),(245,238,222),spacing=8);y+=60
plain(im,(W/2,y),'Sisa Masa Jabatan 2024–2029  ·  11 Desember 2026',F('Cormorant-Medium',36),(205,190,160));y+=70
fi=F('Cormorant-SemiBoldItalic',44)
for s in ['“Semoga amanah, sehat, dan senantiasa','dalam lindungan-Nya, membawa kesejahteraan','bagi seluruh rakyat Indonesia.”']:
    plain(im,(W/2,y),s,fi,(240,232,214));y+=52
print('text end',y)
# ---------- person ----------
cut=Image.open('/tmp/cut.png').convert('RGBA');cut=cut.crop(cut.getbbox())
ph=640;cut=cut.resize((int(cut.width*ph/cut.height),ph),Image.LANCZOS)
top=H-ph-160
gl=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(gl).ellipse([W/2-330,top-40,W/2+330,top+600],fill=(230,186,100,90))
im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(90)))
# gold rim arch behind person
am=Image.new('L',(W,H),0);ImageDraw.Draw(am).arc([W/2-300,top-30,W/2+300,top+570],180,360,fill=255,width=3)
g=foil((W,H)).convert('RGBA');g.putalpha(am);im.alpha_composite(g)
im.alpha_composite(cut,(int(W/2-cut.width/2),top))
# bottom plate
pl=Image.new('RGBA',(W,H),(0,0,0,0));p=ImageDraw.Draw(pl)
for i in range(240):
    a=int(255*min(1,i/120));p.line([(0,H-240+i),(W,H-240+i)],fill=(6,7,12,a))
im.alpha_composite(pl)
gold_text(im,(W/2,H-205),'ARRIDHAN PRANOTO',F('Cinzel-Bold',60))
divider(H-122,520)
plain(im,(W/2,H-104),'Anggota DPRD Kota Binjai  |  Fraksi NasDem',F('Cormorant-Bold',38),(236,226,204))
# redraw frame on top of bottom plate
g=foil((W,H)).convert('RGBA');g.putalpha(fr);im.alpha_composite(g)
im.convert('RGB').save(OUT+'kartu_mewah.jpg',quality=94)
GOLDMASK.save('/tmp/goldmask.png')
