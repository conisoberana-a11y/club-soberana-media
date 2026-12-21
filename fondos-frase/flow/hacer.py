"""Frase del día con vídeo de Flow (Coni, 20 dic): cámara lenta a DUR s (minterpolate, sin bucle),
sonido propio de Flow estirado (atempo) con fundido final, y frase encima con frase_video.py.
Uso (desde fondos-frase/): python3 flow/hacer.py 2026-12-24 [más fechas] [--dur 12]
Originales: flow/originales/FECHA.mp4 (8 s). Textos: flow/textos.json. Posición: flow/posiciones.json.
Salida: animar/final/frase-FECHA.mp4"""
import sys,json,subprocess,os
args=[a for a in sys.argv[1:] if not a.startswith('--')]
DUR=float(sys.argv[sys.argv.index('--dur')+1]) if '--dur' in sys.argv else 12.0
if '--dur' in sys.argv: args.remove(sys.argv[sys.argv.index('--dur')+1])
T=json.load(open('flow/textos.json')); P=json.load(open('flow/posiciones.json')) if os.path.exists('flow/posiciones.json') else {}
os.makedirs('flow/lentos',exist_ok=True)
for f in args:
    src=f'flow/originales/{f}.mp4'; lento=f'flow/lentos/{f}_{int(DUR)}.mp4'
    k=DUR/8.0
    vf=f"setpts={k}*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,trim=duration={DUR}" if k>1.01 else "fps=30"
    af=(f"atempo={1/k:.4f}," if k>1.01 else "")+f"afade=t=out:st={DUR-0.6}:d=0.6,atrim=duration={DUR}"
    if not os.path.exists(lento) or '--rehacer' in sys.argv:
      subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf',vf,'-af',af,'-c:v','libx264','-crf','16','-preset','medium','-c:a','aac','-b:a','192k',lento],check=True)
    pos=P.get(f,[190,340]); x,y=pos[0],pos[1]; claro=pos[2] if len(pos)>2 else None
    out=f'animar/final/frase-{f}.mp4' if '--prueba' not in sys.argv else f'flow/prueba-{f}-{int(DUR)}s.mp4'
    a={'video':lento,'audio':lento,'bloques':T[f],'x':x,'y':y,'claro':claro,'salida':out}
    env=dict(os.environ)
    if len(pos)>3 and pos[3]: env['HANDLE_IZQ']=str(pos[3])
    if len(pos)>4 and pos[4]=='encoger': env['NO_PARTIR']='1'
    if len(pos)>5 and pos[5]: env['HALO']=str(pos[5])  # sombra más fuerte detrás del texto si el fondo es difícil  # la palabra grande en una sola línea, algo más pequeña  # firma más abajo si arriba tapa algo bonito
    subprocess.run(['python3','frase_video.py',json.dumps(a)],check=True,env=env)
