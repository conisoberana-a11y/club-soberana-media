"""Fondo animado gratis a partir de una imagen fija (tarjeta de Canva):
polvo/motas de luz que flotan, luz que respira y zoom muy lento. 16 s, 30 fps, 1080x1920.
Uso: python3 animar_gratis.py entrada.png salida.mp4 '{"zona":[x0,y0,x1,y1],"n":140,"sube":1,"seed":1,"nieve":0}'"""
import sys,json,subprocess,numpy as np,cv2
src,dst=sys.argv[1],sys.argv[2]; P=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}
W,H,FPS,T=1080,1920,30,16
img=cv2.resize(cv2.imread(src),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
rng=np.random.default_rng(P.get('seed',1))
x0,y0,x1,y1=P.get('zona',[0,0,W,H]); n=P.get('n',140); nieve=P.get('nieve',0)
px=rng.uniform(x0,x1,n); py=rng.uniform(y0,y1,n); r=rng.uniform(2.0,6.5,n)
vx=rng.normal(0,0.25,n); vy=(-rng.uniform(0.15,0.6,n) if not nieve else rng.uniform(0.6,1.6,n))*P.get('sube',1)
ph=rng.uniform(0,6.28,n); fr=rng.uniform(0.3,1.1,n)
lum=cv2.cvtColor(img.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)/255
luzmask=cv2.GaussianBlur(np.clip((lum-0.55)/0.45,0,1),(0,0),25)[...,None]
glow=cv2.GaussianBlur(img,(0,0),18)
out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',dst],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W]
for f in range(FPS*T):
    t=f/FPS
    br=1+0.07*np.sin(2*np.pi*t/5.5)
    fr_img=img*(1+(br-1)*luzmask)+glow*0.06*(0.5+0.5*np.sin(2*np.pi*t/7))*luzmask
    lay=np.zeros((H,W),np.float32)
    px+=vx+0.3*np.sin(t*fr+ph); py+=vy
    if nieve: py[py>y1]=y0
    else: py[py<y0]=y1
    for i in range(n):
        a=0.35+0.65*(0.5+0.5*np.sin(t*fr[i]*2+ph[i]))
        cv2.circle(lay,(int(px[i]),int(py[i])),int(r[i]),float(a),-1,lineType=cv2.LINE_AA)
    lay=cv2.GaussianBlur(lay,(0,0),2.2)[...,None]
    col=np.array(P.get('col',[235,245,255]),np.float32) if not nieve else np.array([255,255,255],np.float32)
    fr_img=fr_img*(1-lay*0.8)+col*lay*0.8
    z=1+0.035*f/(FPS*T); M=cv2.getRotationMatrix2D((W/2,H*0.55),0,z)
    fr_img=cv2.warpAffine(np.clip(fr_img,0,255).astype(np.uint8),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    out.stdin.write(fr_img.tobytes())
out.stdin.close(); out.wait(); print('OK',dst)
