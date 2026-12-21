"""Pone el estilo nuevo (como la del jarrón) a las frases de Flow antiguas (animar/lentos/FECHA.mp4, 16 s,
música de la web de Coni). Texto de animar/textos.json, posición en flow/posiciones.json.
Uso (desde fondos-frase/): python3 flow/restilo.py FECHA [FECHA...]"""
import sys,json,subprocess,os
T=json.load(open('animar/textos.json')); P=json.load(open('flow/posiciones.json'))
for f in sys.argv[1:]:
    pos=P.get(f,[190,340]); x,y=pos[0],pos[1]; claro=pos[2] if len(pos)>2 else None
    env=dict(os.environ)
    if len(pos)>4 and pos[4]=='encoger': env['NO_PARTIR']='1'
    if len(pos)>5 and pos[5]: env['HALO']=str(pos[5])
    a={'video':f'animar/lentos/{f}.mp4','audio':'musica/frase-16s.m4a','bloques':T[f]['bloques'],'x':x,'y':y,'claro':claro,'salida':f'animar/final/frase-{f}.mp4'}
    subprocess.run(['python3','frase_video.py',json.dumps(a)],check=True,env=env)
