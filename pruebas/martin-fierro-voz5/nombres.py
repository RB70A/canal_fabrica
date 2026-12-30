import json,os,sys
from voz5 import *
import elige
B=json.load(open(os.path.join(RAIZ,'videos','2026-12-28-el-peaje-para-usar-el-martin-fierro','audio','voz.json'),encoding='utf8'))['bloques']
for n in (7,11):
    x=json.load(open(os.path.join(RAIZ,'videos','2026-12-28-el-peaje-para-usar-el-martin-fierro','audio','tomas','tomas.json'),encoding='utf8'))
    print('voz anterior',n,[w for t in x.values() if t['texto']==B[n]['texto'] for w,*_ in t['marcas'] if w[:2]=='Mi'])
for n,c in ((9,lambda t:t.replace('de Loredo','de Lorédo')),(11,lambda t:t.replace('Milei','Miléi'))):
    for s in (41,42,43):
        f=os.path.join(AQ,'audio','tomas',f'{n:02d}-{s}.wav')
        if not os.path.exists(f): dice(c(voz.hablado(B[n]['texto'])),f,s)
