# Narración con la voz B grave, tal cual sale del programa: solo se empareja el volumen y se saca el silencio de las puntas. Uso: voz_b_armar.py revisar | voz_b_armar.py armar
# revisar: compara cada toma de audio/voz-b con el guion y avisa si sube el final de una frase que no es pregunta. armar: deja audio/voz-b/final/bN.wav con las tomas de elegidas.json (por defecto, semilla 31)
import sys,os,json,glob,re,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'../../taller'));import ritmo as R
import parselmouth as P
from scipy.io import wavfile
D=AQ+'/audio/voz-b/';SUB=re.search("SUB='''(.*?)'''",open(AQ+'/video.py',encoding='utf8').read(),re.S)[1].replace('|',' ').split('\n');TX=['¿Quién te robó los juguetes de tu infancia?']+SUB
def finales(x,texto,marcas):   # semitonos del final de cada oración contra su mediana; positivo = sube
    W,T,_=R.tiempos(texto,marcas);p=P.Sound(x.astype(float),R.SR).to_pitch(.01,45,300);t=p.xs();h=p.selected_array['frequency'];o=[];i=0
    for k,w in enumerate(W):
        if R.signo(w) in('.','?') or k==len(W)-1:
            y=h[(t>=T[i][0])&(t<=T[k][1]+.1)];y=y[y>0];i=k+1
            if len(y)>=25:o.append((R.signo(w),round(float(12*np.log2(np.median(y[-10:])/np.median(y))),1)))
    return o
if sys.argv[1]=='revisar':
    M=json.load(open(D+'marcas.json',encoding='utf8'));tot=0
    for k,t in enumerate(TX):
        for f in sorted(glob.glob(D+f'f{k}_*.wav')):
            n=os.path.basename(f);x=R.lee(f);m=R.mide(x,t,M[n]);fi=finales(x,t,M[n]);tot+=len(x)/R.SR*(n.endswith('_31.wav'))
            av=(['SUBE'] if any(z>1 for s,z in fi if s!='?') else [])+[f'silencio {s:.2f} en {w}' for g,s,w in m['sil'] if s>.9 or (g=='' and s>.45)]
            print(n,round(len(x)/R.SR,1),'s',round(m['palabras']/m['habla']*60),'pal/min',fi,*av,'' if m['parecido']>=.995 else '\n    OYE: '+' '.join(w[0] for w in M[n]))
    print('total semilla 31',round(tot,1))
else:
    E=json.load(open(D+'elegidas.json')) if os.path.exists(D+'elegidas.json') else {}
    M=json.load(open(D+'marcas.json',encoding='utf8'));F={}
    for k in range(len(TX)):
        n=E.get(str(k),f'f{k}_31.wav');y=R.lee(D+n);a,b,_=R.silencios(y);a=max(0,a-.03);y=y[int(a*R.SR):int((b+.08)*R.SR)].copy();q=int(.04*R.SR);y[-q:]*=np.linspace(1,0,q);y=y*(.09/np.sqrt(np.mean(y[np.abs(y)>.02]**2)));wavfile.write(D+f'final/b{k}.wav',R.SR,y.astype(np.float32));F[f'b{k}.wav']=[(w,max(0,s-a),max(0,e-a)) for w,s,e in M[n]]
    json.dump(F,open(D+'final/marcas.json','w',encoding='utf8'),ensure_ascii=False);print('listo',len(F))
