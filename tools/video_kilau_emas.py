import numpy as np,cv2,subprocess,math
W,H=1080,1920;FPS=30;T=12;N=FPS*T
OUT='/home/claude/rumah-aspirasi-video/ucapan/2026-12-11-wapres-amran/'
img=cv2.imread(OUT+'kartu_mewah.jpg')
gm=cv2.imread('/tmp/goldmask.png',0).astype(np.float32)/255
gm=cv2.GaussianBlur(gm,(0,0),1.2)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
diag=(xx*0.6+yy*0.8)
rng=np.random.default_rng(9)
P=[dict(x=rng.uniform(0,W),y=rng.uniform(0,H),r=rng.uniform(1.5,4.5),v=rng.uniform(15,45),ph=rng.uniform(0,6.28)) for _ in range(70)]
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/musik.wav','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT+'kartu_wapres_mewah.mp4'],stdin=subprocess.PIPE)
for i in range(N):
    t=i/FPS
    s=1.07-0.07*(1-(1-min(t/T,1))**2)          # slow zoom out
    M=cv2.getRotationMatrix2D((W/2,H*0.45),0,s)
    fr=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    g=cv2.warpAffine(gm,M,(W,H))
    # shimmer sweeps
    for t0 in (1.6,6.8):
        if t0<=t<=t0+1.6:
            c=-300+(t-t0)/1.6*(W*0.6+H*0.8+600)
            band=np.exp(-((diag-c)/70)**2)
            fr+=(band*g)[...,None]*np.array([150,215,255],np.float32)*0.85
    # particles
    lay=np.zeros((H,W),np.float32)
    for q in P:
        y=(q['y']-q['v']*t)%H;x=q['x']+12*math.sin(t*0.8+q['ph'])
        a=0.5+0.5*math.sin(t*2+q['ph'])
        cv2.circle(lay,(int(x),int(y)),int(q['r']),a,-1,cv2.LINE_AA)
    lay=cv2.GaussianBlur(lay,(0,0),2)
    fr+=lay[...,None]*np.array([110,185,240],np.float32)
    # fades
    f=min(1,t/1.0)*min(1,(T-t)/0.8+0.25)
    fr*=min(1,f)
    p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait();print('done')
