"""Una toma por bloque: dicha bien, viva, y sin saltos de tono entre bloques vecinos."""
import json,glob,math
M={}
for f in glob.glob('medidas-*.json'): M.update(json.load(open(f,encoding='utf8')))
def costo(m):
    c=abs(12*math.log2(m['tono']/86))*1.0+max(0,10-m['varia'])*.5+m['dist']/60+max(0,165-m['pal_min'],m['pal_min']-212)/8
    return c+(100 if m['avisos'] else 0)+max(0,.985-m['puntaje'])*100
B=[[(k,m) for k,m in M.items() if m['n']==n] for n in range(24)]
best={k:(costo(m),[k]) for k,m in B[0]}
for n in range(1,24):
    best={k:min(((c+costo(m)+.8*abs(12*math.log2(m['tono']/M[p[-1]]['tono'])),p+[k]) for c,p in best.values())) for k,m in B[n]}
c,p=min(best.values()); json.dump({str(M[k]['n']):k for k in p},open('elegidas.json','w'),indent=1)
V=json.load(open('../../videos/2026-12-28-el-peaje-para-usar-el-martin-fierro/audio/voz.json',encoding='utf8'))['bloques']
for k in p:
    m=M[k]; print(k,round(m['tono']),round(m['varia'],1),round(m['pal_min']),m['puntaje'],m['avisos']); 
    if m['puntaje']<1: print('   guion:',V[m['n']]['texto']); print('   oyó:  ',' '.join(w for w,*_ in m['marcas']))
