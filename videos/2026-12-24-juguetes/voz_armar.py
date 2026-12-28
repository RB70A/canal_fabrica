# Narración con una voz de voz/argentinas (acá, la 5) y el ritmo de taller/ritmo.py. Uso: voz_armar.py elegir | voz_armar.py ajustar
# elegir: mide las tomas de audio/voz-ar y guarda la mejor de cada bloque. ajustar: deja audio/voz-ar/final/bN.wav, con el tono de voces.json, velocidad y silencios de la tabla.
import sys,os,json,glob,numpy as np,re
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'../../taller'));import ritmo as R
import parselmouth as P
from scipy.io import wavfile
VOZ=json.load(open(AQ+'/../../voz/argentinas/voces.json',encoding='utf8'))['5'];D=AQ+'/audio/voz-ar/';SUB=re.search("SUB='''(.*?)'''",open(AQ+'/video.py',encoding='utf8').read(),re.S)[1].replace('|',' ').split('\n');TX=['¿Quién te robó los juguetes de tu infancia?']+SUB
HABLA=[l.strip() for l in open(AQ+'/audio/voz5.txt',encoding='utf8')]
def finales(x,texto,marcas):   # semitonos del final de cada oración contra su mediana; positivo = sube
    W,T,_=R.tiempos(texto,marcas);p=P.Sound(x.astype(float),R.SR).to_pitch(.01,60,300);t=p.xs();h=p.selected_array['frequency'];o=[];i=0
    for k,w in enumerate(W):
        if R.signo(w) in('.','?') or k==len(W)-1:
            y=h[(t>=T[i][0])&(t<=T[k][1]+.1)];y=y[y>0];i=k+1
            if len(y)>=25:o.append((R.signo(w),round(float(12*np.log2(np.median(y[-10:])/np.median(y))),1)))
    return o
if sys.argv[1]=='elegir':
    M=json.load(open(D+'marcas.json',encoding='utf8'));E={}
    for k,t in enumerate(TX):
        op=[]
        for f in sorted(glob.glob(D+f'f{k}_*.wav')):
            n=os.path.basename(f)
            if n not in M or not M[n]:continue
            x=R.lee(f);m=R.mide(x,t,M[n]);fi=finales(x,t,M[n]);v=silab=R.silabas(HABLA[k])/m['habla'];su=max([z for s,z in fi if s!='?']+[-9])
            pen=(1-m['parecido'])*30+max(0,su-.5)*1.5+abs(np.log(v/R.SILABAS))*2+sum(max(0,s-.45) for g,s,w in m['sil'] if g=='')*2
            op.append((round(pen,2),n,round(m['parecido'],3),round(v,2),fi,' '.join(w for w,_,_ in M[n])))
        op.sort();E[k]=op[0][1];print(k,*[o[:5] for o in op],sep='\n   ');print('   ',op[0][5] if op[0][2]<.995 else 'igual al texto')
    json.dump(E,open(D+'elegidas.json','w'))
else:
    M=json.load(open(D+'marcas.json',encoding='utf8'));E=json.load(open(D+'elegidas.json'));os.makedirs(D+'final',exist_ok=True);os.makedirs(D+'grave',exist_ok=True)
    for f in E.values():   # baja el tono en proporción, así cada frase conserva su melodía
        q=P.Sound(D+f).convert_to_mono();h=q.to_pitch(.01,60,300).selected_array['frequency'];P.praat.call(q,'Change gender',60,300,VOZ['tamano'],float(np.median(h[h>0]))*VOZ['baja'],1,1).save(D+'grave/'+f,'WAV')
    me=[R.mide(R.lee(D+'grave/'+E[str(k)]),t,M[E[str(k)]]) for k,t in enumerate(TX)];tot=sum(m['habla'] for m in me)
    pal=sum(m['palabras'] for m in me);g=np.mean(R.HABLANDO)/(pal/tot*60);print('hablando',round(pal/tot*60),'pal/min; factor general',round(g,3))
    vel=[R.silabas(HABLA[k])/m['habla'] for k,m in enumerate(me)];med=sum(R.silabas(h) for h in HABLA)/tot
    for k,t in enumerate(TX):   # factor general, y se acercan los bloques que se alejan más de 8 %
        r=vel[k]/med;f=g*(np.clip(r,.92,1.08)/r);f=1.0  # no se acelera ni se frena: estirar la voz la vuelve robótica (Agus, 27/12/2026)
        y=R.ajusta(D+'grave/'+E[str(k)],t,M[E[str(k)]],f);y*=.09/np.sqrt(np.mean(y[np.abs(y)>.02]**2));wavfile.write(D+f'final/b{k}.wav',R.SR,y.astype(np.float32));print(k,E[str(k)],'factor',round(f,3),'dura',round(len(y)/R.SR,2))
