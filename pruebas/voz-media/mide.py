import os,sys,json
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQ,'..','martin-fierro-voz5')); import elige; from elige import voz,RAIZ
s=sys.argv[1]; B=json.load(open(RAIZ+'/videos/2026-12-28-el-peaje-para-usar-el-martin-fierro/audio/voz.json',encoding='utf8'))['bloques']
fs=[f for f in sorted(os.listdir(AQ)) if f.endswith('.wav') and f.split('-')[0]==s]; d=os.path.join(AQ,'tr-'+s); os.makedirs(d,exist_ok=True); T=voz.transcribe([os.path.join(AQ,f) for f in fs],d); M={}
for f in fs:
    n=int(f.split('-')[1]); p,av=voz.revisa(os.path.join(AQ,f),B[n]['texto'],T[f]); m=elige.mide(os.path.join(AQ,f)); M[f]=dict(tono=m['tono'],varia=m['varia'],dura=m['dura'],p=float(p),av=av)
    print(f,round(m['dura'],1),'tono',round(m['tono']),'varia',round(m['varia'],1),round(float(p),2),av or '', '' if p>.985 else ' '.join(w for w,*_ in T[f]))
json.dump(M,open(os.path.join(AQ,s+'.json'),'w'))
