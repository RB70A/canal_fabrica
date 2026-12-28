# Mide voces con el texto de voz_casting.sh: tono, variación, velocidad y final de cada frase. Uso: voz_medir.py marcas.json a.wav b.wav
# marcas.json sale de transcribir.py. Final en semitonos: última parte de la frase contra su mediana (positivo = sube).
import sys,json,re,parselmouth as P,numpy as np
M=json.load(open(sys.argv[1],encoding='utf8'))
for f in sys.argv[2:]:
    n=f.replace('\\','/').split('/')[-1];w=M[n];s=P.Sound(f)
    if s.n_channels>1:s=s.convert_to_mono()
    p=s.to_pitch(.01,50,300);t=p.xs();h=p.selected_array['frequency'];v=h[h>0];med=np.median(v);st=lambda x:12*np.log2(x/med)
    fr=[];a=None
    for x,b,e in w:
        a=b if a is None else a
        if re.search(r'[.?!:]$',x):fr.append((a,e,x));a=None
    out=[]
    for b,e,x in fr:
        y=h[(t>=b)&(t<=e+.15)];y=y[y>0]
        if len(y)>=30:out.append(('?' if x[-1]=='?' else '')+'%+.1f'%(np.median(st(y[-10:]))-np.median(st(y))))
    vo=st(v);print(f'{n:18} {s.duration:5.1f}s  tono {med:4.0f} Hz  variación {np.percentile(vo,90)-np.percentile(vo,10):4.1f} st  {len(w)/(w[-1][2]-w[0][1])*60:4.0f} pal/min  finales {" ".join(out)}')
