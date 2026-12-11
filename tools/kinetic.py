import numpy as np,cv2,math,subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920;FPS=30;T=12;R='/home/claude/rumah-aspirasi-video/'
OUT=R+'ucapan/2026-12-11-wapres-amran/'
ANTON='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
MONT='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
MARK=R+'tools/fonts/PermanentMarker-Regular.ttf'
YEL=(245,238,27);NAVY=(12,20,70);WHITE=(255,255,255)
def font(p,s,w=None):
    f=ImageFont.truetype(p,s)
    if w:
        try:f.set_variation_by_axes([w])
        except Exception:pass
    return f
def txt(s,f,fill,stroke=0,sc=None,shadow=True):
    d=ImageDraw.Draw(Image.new('L',(1,1)));b=d.textbbox((0,0),s,font=f,stroke_width=stroke)
    w,h=b[2]-b[0]+40,b[3]-b[1]+40;im=Image.new('RGBA',(w,h),(0,0,0,0));dd=ImageDraw.Draw(im)
    if shadow:
        sh=Image.new('RGBA',(w,h),(0,0,0,0));ImageDraw.Draw(sh).text((20-b[0]+6,20-b[1]+10),s,font=f,fill=(0,0,30,150),stroke_width=stroke,stroke_fill=(0,0,30,150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    dd.text((20-b[0],20-b[1]),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
    return im
def fitw(s,p,maxw,maxs,w=None):
    s0=maxs
    while s0>40:
        f=font(p,s0,w);
        if ImageDraw.Draw(Image.new('L',(1,1))).textlength(s,font=f)<=maxw:return f
        s0-=6
    return font(p,s0,w)
ease=lambda x:1-(1-min(max(x,0),1))**3
def back(x):
    x=min(max(x,0),1);c=1.7;return 1+(c+1)*(x-1)**3+c*(x-1)**2
# ---------- assets ----------
logo=Image.open(R+'brand/logo_resmi.jpg').convert('RGB').crop((130,290,960,530));lw=260
logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS);lm=Image.new('L',logo.size,0)
ImageDraw.Draw(lm).rounded_rectangle([0,0,logo.width-1,logo.height-1],14,fill=255);LOGO=logo.convert('RGBA');LOGO.putalpha(lm)
A=dict(
 wapres=txt('WAPRES',font(ANTON,300),YEL),baru=txt('BARU',font(ANTON,300),WHITE),
 ri=txt('REPUBLIK INDONESIA',font(MONT,54,900),WHITE),
 andi=txt('ANDI',fitw('ANDI',ANTON,960,330),WHITE),amran=txt('AMRAN',fitw('AMRAN',ANTON,960,330),WHITE),
 sul=txt('SULAIMAN',fitw('SULAIMAN',ANTON,980,330),YEL),
 resmi=txt('resmi dilantik!',font(MARK,74),YEL).rotate(8,expand=True,resample=Image.BICUBIC),
 sel=txt('SELAMAT &',font(ANTON,150),WHITE),suk=txt('SUKSES',font(ANTON,230),YEL),
 nama=txt('Bapak Andi Amran Sulaiman',fitw('Bapak Andi Amran Sulaiman',MONT,860,60,800),WHITE),
 harap=txt('Semoga amanah & sukses selalu!',font(MARK,58),WHITE).rotate(-3,expand=True,resample=Image.BICUBIC),
)
def pill(s,f,bg,fg,pad=(34,16),r=None):
    d=ImageDraw.Draw(Image.new('L',(1,1)));b=d.textbbox((0,0),s,font=f);w,h=b[2]-b[0]+2*pad[0],b[3]-b[1]+2*pad[1]
    im=Image.new('RGBA',(w,h),(0,0,0,0));dd=ImageDraw.Draw(im);dd.rounded_rectangle([0,0,w-1,h-1],r or h//2,fill=bg);dd.text((pad[0]-b[0],pad[1]-b[1]),s,font=f,fill=fg);return im
A['jab']=pill('WAKIL PRESIDEN RI  •  2024–2029',font(MONT,40,800),YEL,NAVY)
st=pill('DILANTIK  11.12.2026',font(MONT,38,900),WHITE,NAVY,pad=(30,18),r=14)
sh=Image.new('RGBA',(st.width+30,st.height+30),(0,0,0,0));sh.alpha_composite(st,(15,15));A['stik']=sh.rotate(-7,expand=True,resample=Image.BICUBIC)
# underline marker
ul=Image.new('RGBA',(700,60),(0,0,0,0));ud=ImageDraw.Draw(ul)
pts=[(10+i*6.9,32+8*math.sin(i*0.25)) for i in range(100)];ud.line(pts,fill=YEL,width=18,joint='curve');A['ul']=ul
# arrow marker
ar=Image.new('RGBA',(220,200),(0,0,0,0));ad=ImageDraw.Draw(ar)
ad.line([(200,20),(120,60),(50,150)],fill=YEL,width=12,joint='curve');ad.line([(50,150),(45,95)],fill=YEL,width=12);ad.line([(50,150),(100,130)],fill=YEL,width=12);A['ar']=ar
# person sticker
cut=Image.open('/tmp/cut.png').convert('RGBA');cut=cut.crop(cut.getbbox());ph=540;cut=cut.resize((int(cut.width*ph/cut.height),ph),Image.LANCZOS)
a=cut.split()[3];ol=a.filter(ImageFilter.MaxFilter(25));pad=30
P=Image.new('RGBA',(cut.width+2*pad,cut.height+pad),(0,0,0,0))
wl=Image.new('RGBA',P.size,(0,0,0,0));wl.paste((255,255,255,255),(pad,pad),ol);
shd=Image.new('RGBA',P.size,(0,0,0,0));shd.paste((0,0,40,140),(pad+10,pad+14),ol)
P.alpha_composite(shd.filter(ImageFilter.GaussianBlur(10)));P.alpha_composite(wl);P.alpha_composite(cut,(pad,pad));A['p']=P
# name plate (glass drawn live); text layers
A['n1']=txt('ARRIDHAN PRANOTO',font(MONT,56,900),WHITE)
A['n2']=txt('Anggota DPRD Kota Binjai  |  Fraksi NasDem',font(MONT,32,600),(225,235,255),shadow=False)
# ---------- background ----------
sw,shh=270,480;yy,xx=np.mgrid[0:shh,0:sw].astype(np.float32)
COLS=np.array([[52,78,184],[83,166,245],[30,24,140],[14,22,90],[140,90,240]],np.float32)
def bg(t):
    img=np.zeros((shh,sw,3),np.float32)+np.array([18,26,96]);wsum=np.ones((shh,sw))*0.25
    for i,c in enumerate(COLS):
        cx=sw*(0.5+0.42*math.sin(t*0.35+i*1.7));cy=shh*(0.5+0.42*math.cos(t*0.28+i*2.3))
        w=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*(95+20*i)**2))
        img+=w[...,None]*c;wsum+=w
    img=img/wsum[...,None]*1.0
    big=cv2.resize(img,(W,H),interpolation=cv2.INTER_CUBIC)
    return big
GRAIN=[np.random.default_rng(i).normal(0,5,(H,W,1)).astype(np.float32) for i in range(4)]
def paste(base,im,cx,cy,s=1.0,alpha=1.0,rot=0):
    if s<=0.01 or alpha<=0.01:return
    if rot:im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    if abs(s-1)>0.005:im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
    if alpha<1:
        a=im.split()[3].point(lambda v:v*alpha);im=im.copy();im.putalpha(a)
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def wipe(im,frac):
    frac=min(max(frac,0),1);w=int(im.width*frac)
    if w<1:return None
    return im.crop((0,0,w,im.height))
def glass(base,box,r=40,tint=40):
    x0,y0,x1,y1=box;reg=base.crop(box).filter(ImageFilter.GaussianBlur(28))
    ov=Image.new('RGBA',reg.size,(255,255,255,tint));reg=Image.alpha_composite(reg.convert('RGBA'),ov)
    m=Image.new('L',reg.size,0);ImageDraw.Draw(m).rounded_rectangle([0,0,reg.width-1,reg.height-1],r,fill=255)
    base.paste(reg,(x0,y0),m)
    hl=Image.new('RGBA',base.size,(0,0,0,0));hd=ImageDraw.Draw(hl)
    hd.rounded_rectangle(box,r,outline=(255,255,255,150),width=3)
    hd.arc([x0+10,y0+10,x0+2*r+20,y0+2*r+20],180,270,fill=(255,255,255,200),width=4)
    base.alpha_composite(hl)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/beat.wav','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT+'kartu_wapres_kinetik.mp4'],stdin=subprocess.PIPE)
for i in range(FPS*T):
    t=i/FPS
    b=bg(t)+GRAIN[i%4];base=Image.fromarray(np.clip(b,0,255).astype(np.uint8)).convert('RGBA')
    shx=shy=0
    if t<2.0:
        for k,(key,y) in enumerate([('wapres',700),('baru',1000)]):
            t0=k*0.5
            if t>=t0:s=1+0.6*(1-ease((t-t0)/0.14));paste(base,A[key],W/2,y,s)
        if t>=1.0:paste(base,A['ri'],W/2,1230,back((t-1.0)/0.3))
        if t>=1.3:
            u=wipe(A['ul'],(t-1.3)/0.35)
            if u:base.alpha_composite(u,(190,1140))
        for t0 in(0,.5,1.0):
            if t0<=t<t0+.25:a=(1-(t-t0)/.25)*22;shx+=a*math.sin(t*90);shy+=a*math.cos(t*77)
    elif t<4.0:
        for key,y,t0,d in[('andi',640,2.0,-1),('amran',930,2.5,1),('sul',1230,3.0,-1)]:
            if t>=t0:e=ease((t-t0)/0.25);paste(base,A[key],W/2+d*(1-e)*1200,y)
        if t>=3.4:paste(base,A['resmi'],720,1500,back((t-3.4)/0.3));
        if t>=3.5:
            u=wipe(A['ar'],(t-3.5)/0.25)
            if u:base.alpha_composite(u,(340,1370))
    else:
        glass(base,(60,250,1020,1110))
        pulse=1+0.025*max(0,1-((t-4)%0.5)/0.18) if t>5 else 1
        paste(base,A['sel'],W/2,420,1+0.5*(1-ease((t-4.0)/0.14)))
        if t>=4.25:paste(base,A['suk'],W/2,610,(1+0.5*(1-ease((t-4.25)/0.14)))*pulse)
        if t>=4.6:e=ease((t-4.6)/0.3);paste(base,A['nama'],W/2,800+(1-e)*60,1,e)
        if t>=4.9:paste(base,A['jab'],W/2,910,back((t-4.9)/0.3))
        if t>=5.3:paste(base,A['stik'],W/2,1040,back((t-5.3)/0.3),rot=0)
        if t>=4.8:e=back((t-4.8)/0.45);pp=A['p'];base.alpha_composite(pp,(int(W/2-pp.width/2),int(H-pp.height-105+(1-e)*700)))
        if t>=5.6:
            e=ease((t-5.6)/0.3);y0=int(1680+(1-e)*300);glass(base,(90,y0,990,y0+190),36,60)
            paste(base,A['n1'],W/2,y0+68);paste(base,A['n2'],W/2,y0+140)
        if t>=6.3:
            u=wipe(A['harap'],(t-6.3)/0.9)
            if u:
                wpx=A['harap'].width;base.alpha_composite(u,(int(W/2-wpx/2),1128))
        if 4.0<=t<4.25:a=(1-(t-4)/.25)*20;shx+=a*math.sin(t*90);shy+=a*math.cos(t*80)
    base.alpha_composite(LOGO,(int(W/2-LOGO.width/2),90))
    fr=np.asarray(base.convert('RGB')).astype(np.float32)
    if shx or shy:fr=cv2.warpAffine(fr,np.float32([[1,0,shx],[0,1,shy]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    for tf in(2.0,4.0):
        if tf<=t<tf+0.15:fr=fr+(255-fr)*(1-(t-tf)/0.15)
    if t<0.08:fr*=t/0.08
    p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
    if i==FPS*T-30:Image.fromarray(np.clip(fr,0,255).astype(np.uint8)).save(OUT+'kartu_kinetik_akhir.jpg',quality=92)
p.stdin.close();p.wait();print('done')
