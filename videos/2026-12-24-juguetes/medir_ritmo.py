# Mide la narración terminada contra la tabla de taller/ritmo.py
import sys,os,json,re,collections,numpy as np
sys.path.insert(0,'../../taller');import ritmo as R
S=re.search("SUB='''(.*?)'''",open('video.py',encoding='utf8').read(),re.S)[1].replace('|',' ').split('\n');TX=['¿Quién te robó los juguetes de tu infancia?']+S
M=json.load(open('audio/voz-b/final/marcas.json',encoding='utf8'));J=json.load(open('audio/video.json'));O=[J['G'][0]]+J['O'];P=collections.defaultdict(list);h=n=0;L=[];G=[]
for k,t in enumerate(TX):
    m=R.mide(R.lee(f'audio/voz-b/final/b{k}.wav'),t,M[f'b{k}.wav']);h+=m['habla'];n+=m['palabras'];a,b,_=R.silencios(R.lee(f'audio/voz-b/final/b{k}.wav'));G.append((O[k]+a,O[k]+b))
    if m['parecido']<.995:print('oído distinto',k,round(m['parecido'],3),' '.join(w[0] for w in M[f'b{k}.wav']))
    for s,d,w in m['sil']:
        P[s].append(d);mi,ma=R.SILENCIO[s]
        if d>ma+.06 or (s and d<mi-.06):print('fuera',k,repr(s),d,w)
print('hablando',round(n/h*60),'| general',round(n/(G[-1][1]-G[0][0])*60),'pal/min')
for s,v in P.items():print(repr(s),len(v),'mediana',round(float(np.median(v)),2),'de',min(v),'a',max(v))
g=[round(float(G[k+1][0]-G[k][1]),2) for k in range(len(G)-1)];print('entre bloques',g,'mediana',np.median(g),'DUR',J['DUR'])
