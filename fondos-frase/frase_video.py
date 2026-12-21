"""Frase del día sobre fondo en vídeo (estilo del perfil de @club.soberana).
Uso: python3 frase_video.py '{"fondo":"03_jarron","pequeno":["línea 1","línea 2"],"grande":["palabra."],"orden":"pequeno_arriba"|"grande_arriba","salida":"frase-2026-12-03.mp4"}'
Opcional: "bloques":[["p",[..]],["g",[..]],["p",[..]]] (orden libre), "video"/"audio" (fondo propio, p. ej. animar/lentos/AAAA-MM-DD.mp4), "y" (altura del texto).
Fondos (fondos-frase/lentos/NN_nombre.mp4 + .m4a): 16 s seguidos a cámara lenta, sin bucle ni retroceso.
El texto va arriba a la izquierda; marrón en fondos claros y crema en los de color (se decide solo).
"""
import sys, json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQUI=os.path.dirname(os.path.abspath(__file__))
W,H=1080,1920
FT=os.path.join(AQUI,'fuentes','Lora-SemiBold.ttf')
FS=os.path.join(AQUI,'fuentes','SourceSans-SemiBold.ttf')
HANDLE_Y=1560
MARGEN_DER=190
HANDLE_RIGHT=930
ESCALA=float(os.environ.get('ESCALA','1.3'))  # estilo B aprobado por Coni (21 dic): como la del jarrón
HANDLE_IZQ=os.environ.get('HANDLE_IZQ','1612')  # firma a la derecha, a salvo de los iconos de Instagram
def font(p,s,peso=None):
    return ImageFont.truetype(p,s)
def overlay(frame, pequeno, grande, orden, out, x=90, y=300, bloques=None, claro=None):
    bg=Image.open(frame).convert('L').resize((W,H))
    reg=bg.crop((x,y,x+800,y+420)); lum=sum(reg.get_flattened_data() if hasattr(reg,'get_flattened_data') else reg.getdata())/(800*420)
    if claro is None: claro=lum>150
    c1=(74,46,20) if claro else (250,240,228); c2=(74,46,20) if claro else (255,248,238)
    fs=font(FS,int(50*ESCALA),600); fb=font(FT,int(112*ESCALA),600); fh=font(FS,int(36*(1.25 if HANDLE_IZQ else 1)),600)
    items=[]; yy=y
    if not bloques:
        bloques=[('p',pequeno),('g',grande)] if orden!='grande_arriba' else [('g',grande),('p',pequeno)]
    # margen seguro: el móvil recorta unos 95 px por cada lado en Reels a pantalla completa
    maxw=W-x-MARGEN_DER
    _d=ImageDraw.Draw(Image.new('L',(10,10)))
    def rehacer(lineas,f):
        pal=' '.join(lineas).split(); out=[]; cur=''
        for w in pal:
            t=(cur+' '+w).strip()
            if _d.textlength(t,font=f)<=maxw or not cur: cur=t
            else: out.append(cur); cur=w
        if cur: out.append(cur)
        return out
    for i,(k,lineas) in enumerate(bloques):
        f0=fs if k=='p' else fb
        if any(_d.textlength(l,font=f0)>maxw for l in lineas) and not (k=='g' and os.environ.get('NO_PARTIR')): lineas=rehacer(lineas,f0)
        for l in lineas:
            f,c,paso=(fs,c1,int(66*ESCALA)) if k=='p' else (fb,c2,int(128*ESCALA))
            if k=='g' and _d.textlength(l,font=f)>maxw:
                t=int(112*ESCALA)
                while t>60 and _d.textlength(l,font=font(FT,t))>maxw: t-=4
                f=font(FT,t)
            items.append((l,f,c,yy)); yy+=paso
        yy+=14
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    m=Image.new('L',(W,H),0); dm=ImageDraw.Draw(m)
    for t,f,c,y0 in items:
        tw=dm.textlength(t,font=f); dm.rounded_rectangle((x-30,y0-10,x+tw+30,y0+f.size*1.25),radius=30,fill=int(os.environ.get('HALO',90 if claro else 70)))
    m=m.filter(ImageFilter.GaussianBlur(40))
    halo=(250,244,236) if claro else (20,14,10)
    sh=Image.new('RGBA',(W,H),halo+(0,)); sh.putalpha(m); im=Image.alpha_composite(im,sh); d=ImageDraw.Draw(im)
    for t,f,c,y0 in items: d.text((x,y0),t,font=f,fill=c+(255,))
    # @club.soberana abajo, por encima de la zona que tapa Instagram, legible siempre
    _tw=ImageDraw.Draw(Image.new('L',(10,10))).textlength('@club.soberana',font=fh); hx,hy=(int(HANDLE_RIGHT-_tw),HANDLE_Y) if not HANDLE_IZQ else (x,int(HANDLE_IZQ))
    hreg=bg.crop((hx,hy,hx+360,hy+50)); hl=sum(hreg.get_flattened_data() if hasattr(hreg,'get_flattened_data') else hreg.getdata())/(360*50)
    hc=(74,46,20) if hl>150 else (250,240,228); hs=(250,244,236) if hl>150 else (20,14,10)
    hm=Image.new('L',(W,H),0); ImageDraw.Draw(hm).rounded_rectangle((hx-24,hy-8,hx+ImageDraw.Draw(hm).textlength('@club.soberana',font=fh)+24,hy+52),radius=26,fill=110)
    hm=hm.filter(ImageFilter.GaussianBlur(22)); hsh=Image.new('RGBA',(W,H),hs+(0,)); hsh.putalpha(hm); im=Image.alpha_composite(im,hsh); d=ImageDraw.Draw(im)
    d.text((hx,hy),'@club.soberana',font=fh,fill=hc+(255,))
    im.save(out)
def main(a):
    v=a.get('video') or os.path.join(AQUI,'lentos',a['fondo']+'.mp4')
    au=a.get('audio') or os.path.join(AQUI,'musica','frase-16s.m4a')  # música de conisoberana.com (regla de Coni, 1 dic)
    t=tempfile.mkdtemp(); fr=os.path.join(t,'f.png'); ov=os.path.join(t,'o.png')
    subprocess.run(['ffmpeg','-v','error','-y','-ss','0.5','-i',v,'-frames:v','1',fr],check=True)
    overlay(fr,a.get('pequeno',[]),a.get('grande',[]),a.get('orden','pequeno_arriba'),ov,x=a.get('x',90),y=a.get('y',300),bloques=a.get('bloques'),claro=a.get('claro'))
    subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-i',au,'-loop','1','-i',ov,'-filter_complex',
      '[2:v]format=rgba,fade=t=in:st=0.4:d=1.2:alpha=1[o];[0:v][o]overlay=0:0:shortest=1,format=yuv420p[v]',
      '-map','[v]','-map','1:a','-shortest','-c:v','libx264','-crf','18','-preset','slow','-c:a','aac','-b:a','160k','-movflags','+faststart',a['salida']],check=True)
    print('OK',a['salida'])
if __name__=='__main__': main(json.loads(sys.argv[1]))
