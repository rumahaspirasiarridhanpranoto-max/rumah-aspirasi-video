import numpy as np,cv2,math,subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920;FPS=60;T=12;R='/home/claude/rumah-aspirasi-video/'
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
cut=Image.open('/tmp/cut.png').convert('RGBA');cut=cut.crop(cut.getbbox());ph=600;cut=cut.resize((int(cut.width*ph/cut.height),ph),Image.LANCZOS)
a=cut.split()[3];ol=a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1));pad=30
P=Image.new('RGBA',(cut.width+2*pad,cut.height+pad),(0,0,0,0))
wl=Image.new('RGBA',P.size,(0,0,0,0));wl.paste((255,255,255,255),(pad,pad),ol);
shd=Image.new('RGBA',P.size,(0,0,0,0));shd.paste((0,0,40,140),(pad+10,pad+14),ol)
P.alpha_composite(shd.filter(ImageFilter.GaussianBlur(10)));P.alpha_composite(wl);P.alpha_composite(cut,(pad,pad));A['p']=P
HALO=Image.new('RGBA',(900,900),(0,0,0,0));_hd=ImageDraw.Draw(HALO)
for r in range(420,0,-6):
    a=int(255*(1-r/420)**1.2);_hd.ellipse([450-r,450-r,450+r,450+r],fill=(255,236,120,a) if r<260 else (120,190,255,int(a*0.8)))
HALO=HALO.filter(ImageFilter.GaussianBlur(18))
_hd=None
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

def spring(x):
    x=max(x,0);return 1-math.exp(-7*x)*math.cos(10*x) if x<2 else 1
def expo(x):
    x=min(max(x,0),1);return 1-2**(-10*x) if x<1 else 1
def s1(base,t):
    for k,(key,y) in enumerate([('wapres',700),('baru',1000)]):
        t0=k*0.45
        if t>=t0:
            x=(t-t0)/0.5;paste(base,A[key],W/2,y+(1-expo(x))*80,0.6+0.4*spring(x),min(1,x*3))
    if t>=0.95:x=(t-0.95)/0.5;paste(base,A['ri'],W/2,1230+(1-expo(x))*50,0.7+0.3*spring(x),min(1,x*3))
    if t>=1.25:
        u=wipe(A['ul'],expo((t-1.25)/0.5))
        if u:base.alpha_composite(u,(190,1140))
def s2(base,t):
    for key,y,t0,d in[('andi',640,2.0,-1),('amran',930,2.35,1),('sul',1230,2.7,-1)]:
        if t>=t0:
            x=(t-t0)/0.55;e=expo(x);paste(base,A[key],W/2+d*(1-e)*900,y,0.9+0.1*e,min(1,x*2.5))
    if t>=3.2:x=(t-3.2)/0.5;paste(base,A['resmi'],720,1500,0.5+0.5*spring(x),min(1,x*3))
    if t>=3.3:
        u=wipe(A['ar'],expo((t-3.3)/0.4))
        if u:base.alpha_composite(u,(340,1370))
def s3(base,t):
    x=(t-3.9)/0.6;e=expo(x)
    # glass card grows in
    if e>0.02:
        cx,cy=540,680;hw,hh=480*(0.85+0.15*e),430*(0.85+0.15*e)
        glass(base,(int(cx-hw),int(cy-hh),int(cx+hw),int(cy+hh)),40,int(40*e))
    pulse=1+0.018*(0.5+0.5*math.cos((t-4)*math.pi*4)) if t>5.5 else 1
    if t>=4.0:x=(t-4.0)/0.6;paste(base,A['sel'],W/2,420+(1-expo(x))*40,0.6+0.4*spring(x),min(1,x*3))
    if t>=4.2:x=(t-4.2)/0.6;paste(base,A['suk'],W/2,610+(1-expo(x))*40,(0.6+0.4*spring(x))*pulse,min(1,x*3))
    if t>=4.55:x=(t-4.55)/0.5;paste(base,A['nama'],W/2,800+(1-expo(x))*50,1,min(1,x*2))
    if t>=4.8:x=(t-4.8)/0.6;paste(base,A['jab'],W/2,910,0.6+0.4*spring(x),min(1,x*3))
    if t>=5.15:x=(t-5.15)/0.6;paste(base,A['stik'],W/2,1040,0.5+0.5*spring(x),min(1,x*3),rot=(1-expo(x))*-12)
    if t>=4.6:
        x=(t-4.6)/0.9;pp=A['p'];e=expo(x);sp=spring(x*0.9)
        cy=H-pp.height/2-95+(1-e)*420
        # halo glow behind
        hs=0.4+0.6*e;g=HALO.resize((int(HALO.width*hs),int(HALO.height*hs)),Image.BILINEAR)
        gp=0.85+0.15*math.sin(t*2.4);g.putalpha(g.split()[3].point(lambda v:v*gp*min(1,x*2)))
        base.alpha_composite(g,(int(W/2-g.width/2),int(cy-g.height/2-60)))
        rot=(1-sp)*-9+math.sin((t-4.6)*1.7)*1.6
        sc=(0.9+0.1*sp)*(1+0.018*math.sin((t-4.6)*1.3))
        bob=math.sin((t-4.6)*2.0)*8
        paste(base,pp,W/2+math.sin((t-4.6)*1.1)*10,cy+bob,sc,min(1,x*2.5),rot=rot)
    if t>=5.5:
        x=(t-5.5)/0.6;e=expo(x);y0=int(1680+(1-e)*220);glass(base,(90,y0,990,y0+190),36,int(60*e))
        paste(base,A['n1'],W/2,y0+68,1,min(1,x*2));paste(base,A['n2'],W/2,y0+140,1,min(1,x*2))
    if t>=6.2:
        u=wipe(A['harap'],expo((t-6.2)/1.0))
        if u:base.alpha_composite(u,(int(W/2-A['harap'].width/2),1128))
def frame(fn,t,zoom):
    b=bg(t)+GRAIN[int(t*30)%4];base=Image.fromarray(np.clip(b,0,255).astype(np.uint8)).convert('RGBA')
    fn(base,t)
    fr=np.asarray(base.convert('RGB')).astype(np.float32)
    if abs(zoom-1)>1e-3:fr=cv2.warpAffine(fr,cv2.getRotationMatrix2D((W/2,H/2),0,zoom),(W,H),borderMode=cv2.BORDER_REFLECT)
    return fr
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/beat.wav','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT+'kartu_wapres_smooth.mp4'],stdin=subprocess.PIPE)
prev=None
LA=np.asarray(LOGO).astype(np.float32)
SC=[(s1,0,2.0),(s2,2.0,4.0),(s3,4.0,12.0)];TR=0.3
for i in range(FPS*T):
    t=i/FPS;cur=None
    for k,(fn,a,b) in enumerate(SC):
        z=1+0.035*(t-a)/(b-a)                       # slow continuous push-in
        if a<=t<b and not (k+1<len(SC) and t>=b-TR/2):
            if k>0 and t<a+TR/2:
                x=(t-(a-TR/2))/TR;pf,pa,pb=SC[k-1]
                out=frame(pf,t,(1+0.035)*(1+0.12*expo(x)));inn=frame(fn,t,z*(0.92+0.08*expo(x)))
                cur=out*(1-expo(x))+inn*expo(x)
            else:cur=frame(fn,t,z)
        elif k+1<len(SC) and b-TR/2<=t<b:
            x=(t-(b-TR/2))/TR;nf=SC[k+1][0]
            out=frame(fn,t,(1+0.035)*(1+0.12*expo(x)));inn=frame(nf,t,0.92+0.08*expo(x))
            cur=out*(1-expo(x))+inn*expo(x)
    lx,ly=int(W/2-LOGO.width/2),90;la=LA[...,3:4]/255.0
    cur[ly:ly+LOGO.height,lx:lx+LOGO.width]=cur[ly:ly+LOGO.height,lx:lx+LOGO.width]*(1-la)+LA[...,:3]*la
    if t<0.15:cur=cur*(t/0.15)
    if prev is not None:cur=cur*0.65+prev*0.35   # motion blur
    prev=cur
    p.stdin.write(np.clip(cur,0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait();print('done')
