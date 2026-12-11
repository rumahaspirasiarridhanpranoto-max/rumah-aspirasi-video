import numpy as np
from scipy.signal import fftconvolve,butter,lfilter
SR=44100;D=12.0;N=int(SR*D);L=np.zeros(N);Rt=np.zeros(N)
rng=np.random.default_rng(5)
hz=lambda m:440*2**((m-69)/12)
def add(x,t0,pan=0.0,g=1.0):
    i=int(t0*SR);x=x[:max(0,N-i)];l=np.sqrt(0.5*(1-pan));r=np.sqrt(0.5*(1+pan))
    L[i:i+len(x)]+=x*g*l;Rt[i:i+len(x)]+=x*g*r
def strings(m,dur,vol=.05,att=.9):
    n=int(dur*SR);t=np.arange(n)/SR;x=np.zeros(n)
    for det in(-0.12,0,0.11):
        f=hz(m+det);vib=1+0.003*np.sin(2*np.pi*5.2*t+det*9)
        ph=2*np.pi*f*np.cumsum(vib)/SR
        for h in range(1,9):x+=np.sin(h*ph)/h**1.35
    env=np.minimum(1,t/att)*np.minimum(1,(dur-t)/0.9)
    return vol*x*env/3
def piano(m,dur=2.2,vol=.12):
    n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
    x=sum((0.55**k)*np.sin(2*np.pi*f*(k+1)*(1+0.0004*k*k)*t)*np.exp(-t*(1.2+k*0.9)) for k in range(6))
    return vol*x*np.minimum(1,t/0.004)
def celesta(m,dur=2.5,vol=.07):
    n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
    return vol*(np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*6)+0.2*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*3))*np.exp(-t*1.4)*np.minimum(1,t/0.002)
def harp(m,vol=.08):
    n=int(1.8*SR);p=max(2,int(SR/hz(m)));buf=rng.uniform(-1,1,p);x=np.zeros(n)
    for i in range(n):x[i]=buf[i%p];buf[i%p]=0.5*(buf[i%p]+buf[(i+1)%p])*0.997
    return vol*x
def timp(dur=1.6,vol=.35,m=38):
    n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
    return vol*(np.sin(2*np.pi*f*t*(1+0.02*np.exp(-t*8)))+0.3*np.sin(2*np.pi*f*1.5*t))*np.exp(-t*2.2)*np.minimum(1,t/0.005)
def swell(dur,vol=.05):
    n=int(dur*SR);t=np.arange(n)/SR;b,a=butter(2,[3000/(SR/2),12000/(SR/2)],'band')
    return vol*lfilter(b,a,rng.normal(0,1,n))*(t/dur)**2.5
# chords (midi): D, Bm, G, A, D
C=[(0,[50,57,62,66,69]),(3,[47,54,59,62,66]),(6,[43,55,59,62,67]),(8.2,[45,52,57,61,64]),(9.4,[38,50,57,62,66,69,74])]
for i,(t0,ns) in enumerate(C):
    dur=(C[i+1][0]-t0+0.8) if i+1<len(C) else D-t0
    for j,m in enumerate(ns):add(strings(m,dur,.045 if m>48 else .06,att=.7 if i else 1.2),t0,pan=(j/len(ns)-.5)*.8)
# harp glissando at start (D major)
sc=[62,64,66,67,69,71,73,74,76,78,79,81,83,85,86]
for i,m in enumerate(sc):add(harp(m),0.15+i*0.055,pan=-0.5+i/len(sc))
for i,m in enumerate(sc[::2]):add(harp(m+12,.05),9.35+i*0.045,pan=0.5-i/8)
# piano arpeggios (eighths at 70bpm -> .43s)
arp={0:[62,66,69,74],3:[59,62,66,71],6:[55,59,62,67],8.2:[57,61,64,69]}
for t0,ns in arp.items():
    end=min([c for c in arp if c>t0]+[9.4]);t=t0+0.9;i=0
    while t<end-0.05:add(piano(ns[i%4]+ (12 if i%8>=4 else 0),vol=.09),t,pan=.25);t+=0.43;i+=1
# celesta melody
mel=[(1.4,78),(2.3,76),(2.75,74),(3.6,74),(4.5,73),(4.95,71),(6.3,71),(7.2,74),(7.65,79),(8.4,76),(9.4,78),(10.3,81)]
for t0,m in mel:add(celesta(m),t0,pan=-.2)
add(timp(),0.0,g=.8);add(swell(1.4),8.0);add(timp(2.4,.45),9.4);add(timp(1.2,.2,45),9.4)
# reverb
ir_n=int(2.8*SR);t=np.arange(ir_n)/SR
for ch in (0,1):
    ir=rng.normal(0,1,ir_n)*np.exp(-t*2.3);ir[0]=0
    src=L if ch==0 else Rt
    wet=fftconvolve(src,ir)[:N]*0.035
    if ch==0:L=L*0.8+wet
    else:Rt=Rt*0.8+wet
y=np.stack([L,Rt],1);fo=int(1.2*SR);y[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5;y[:200]*=np.linspace(0,1,200)[:,None]
y=y/np.max(np.abs(y))*0.89
import wave
with wave.open('/tmp/musik.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes())
print('ok')
