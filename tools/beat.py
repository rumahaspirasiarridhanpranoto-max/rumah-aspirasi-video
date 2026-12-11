import numpy as np,wave
from scipy.signal import butter,lfilter,fftconvolve
SR=44100;D=12.0;N=int(SR*D);L=np.zeros(N);R=np.zeros(N);rng=np.random.default_rng(1)
B=0.5;hz=lambda m:440*2**((m-69)/12)
def add(x,t0,pan=0,g=1):
    i=int(t0*SR);x=x[:max(0,N-i)];L[i:i+len(x)]+=x*g*np.sqrt(.5*(1-pan));R[i:i+len(x)]+=x*g*np.sqrt(.5*(1+pan))
def kick(v=.9):
    t=np.arange(int(.4*SR))/SR;return v*np.sin(2*np.pi*(45*t+110/18*(1-np.exp(-t*18))))*np.exp(-t*7)
def clap(v=.35):
    n=int(.3*SR);t=np.arange(n)/SR;b,a=butter(2,[900/(SR/2),5000/(SR/2)],'band');x=lfilter(b,a,rng.normal(0,1,n))
    e=np.exp(-t*20)+sum(np.exp(-np.maximum(0,t-d)*120)*(t>d) for d in(0.0,.012,.024));return v*x*e/2
def hat(v=.12,o=False):
    n=int((.25 if o else .06)*SR);t=np.arange(n)/SR;b,a=butter(2,7000/(SR/2),'high');return v*lfilter(b,a,rng.normal(0,1,n))*np.exp(-t*(12 if o else 60))
def saw(m,dur,v=.05,cut=3000):
    n=int(dur*SR);t=np.arange(n)/SR;x=np.zeros(n)
    for det in(-.1,0,.1):
        f=hz(m+det);x+=2*((f*t)%1)-1
    b,a=butter(2,cut/(SR/2));x=lfilter(b,a,x);return v*x*np.minimum(1,t/.005)*np.exp(-t*2.5)
def bass(m,dur,v=.35):
    n=int(dur*SR);t=np.arange(n)/SR;return v*np.tanh(2*np.sin(2*np.pi*hz(m)*t))*np.minimum(1,t/.01)*np.minimum(1,(dur-t)/.03)
def impact(v=.6):
    n=int(1.2*SR);t=np.arange(n)/SR;return v*(np.sin(2*np.pi*(40+60*np.exp(-t*10))*t)*np.exp(-t*3)+.3*rng.normal(0,1,n)*np.exp(-t*12))
def riser(dur,v=.15):
    n=int(dur*SR);t=np.arange(n)/SR;b,a=butter(2,[2000/(SR/2),9000/(SR/2)],'band');return v*lfilter(b,a,rng.normal(0,1,n))*(t/dur)**2
def sweep_down(v=.3):
    n=int(.5*SR);t=np.arange(n)/SR;return v*np.sin(2*np.pi*np.cumsum(2000*np.exp(-t*8)+80)/SR)*np.exp(-t*5)
# intro slams 0,0.5,1.0 ; riser to drop at 2.0 ; second impact at 4.0
for t0 in(0,.5,1.0):add(impact(.5),t0);add(saw(74,.3,.06,6000),t0)
add(riser(1.0),1.0);add(sweep_down(),2.0);add(impact(.7),2.0);add(impact(.6),4.0);add(sweep_down(.2),4.0)
prog=[(50,[62,66,69,74]),(47,[59,62,66,71]),(43,[59,62,67,71]),(45,[57,61,64,69])]
t=2.0;bar=0
while t<D-0.01:
    root,ch=prog[bar%4]
    for k in range(4):
        tb=t+k*B
        if tb>=D:break
        add(kick(),tb);add(hat(o=True),tb+B/2,pan=.3)
        if k in(1,3):add(clap(),tb)
        for h in(0,.25):add(hat(),tb+h,pan=-.3)
        add(bass(root-12,B*.45),tb+B/2)
        if k in(0,2) or rng.random()<.4:
            for m in ch:add(saw(m+12,.35,.03,5000),tb+(B/2 if k%2 else 0),pan=(m-66)/20)
    t+=4*B;bar+=1
# sidechain pump
env=np.ones(N)
for tb in np.arange(2.0,D,B):i=int(tb*SR);n=int(.25*SR);seg=env[i:i+n];seg*=1-0.6*np.exp(-np.arange(len(seg))/SR*14)
y=np.stack([L,R],1)
ir=rng.normal(0,1,int(1.2*SR))*np.exp(-np.arange(int(1.2*SR))/SR*4)
y=y+0.015*np.stack([fftconvolve(L,ir)[:N],fftconvolve(R,ir[::-1])[:N]],1)
y=np.tanh(y*1.3);fo=int(.8*SR);y[-fo:]*=np.linspace(1,0,fo)[:,None]
y=y/np.max(np.abs(y))*.9
with wave.open('/tmp/beat.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes())
print('ok')
