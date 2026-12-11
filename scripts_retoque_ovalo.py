import cv2,numpy as np,sys
src,dst,K=sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 1.0
S='/tmp/claude-0/-home-user/c888c1db-9f14-5a7e-ab63-d7e1b2ccff8e/scratchpad/'
cap=cv2.VideoCapture(src); fps=cap.get(cv2.CAP_PROP_FPS)
ok,fr=cap.read(); H,W=fr.shape[:2]
det=cv2.FaceDetectorYN.create(S+'models/yunet.onnx','',(W,H),0.6)
import subprocess
out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',dst],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
last=None
while ok:
    _,f=det.detect(fr)
    if f is not None and len(f): 
        b=max(f,key=lambda r:r[2]*r[3])[:4]
        last=b if last is None else 0.7*last+0.3*b
    img=fr
    if last is not None:
        x,y,w,h=last; cx=x+w/2
        mx=xx.copy(); my=yy.copy()
        for side in (-1,1):
            jx=cx+side*0.38*w; jy=y+0.82*h; sg=0.30*w
            g=np.exp(-((xx-jx)**2+(yy-jy)**2)/(2*sg*sg))*K
            mx+= g*side*0.07*w      # sample from outside -> contour moves in
            my+= g*0.06*h           # sample from below -> lifts up
        cg=np.exp(-((xx-cx)**2+(yy-(y+1.0*h))**2)/(2*(0.35*w)**2))*K
        my+= cg*0.05*h              # chin/neck lift
        img=cv2.remap(fr,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    out.stdin.write(img.tobytes()); ok,fr=cap.read()
out.stdin.close();out.wait(); print('ok',W,H,fps)
