"""Rearma el video con las tomas elegidas (elegidas.json: {bloque: toma}). Uso: arma.py voz | video | mezcla"""
import os, sys, json, shutil, hashlib, numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(os.path.dirname(AQ)); sys.path.insert(0,os.path.join(RAIZ,'taller'))
V=os.path.join(RAIZ,'videos','2026-12-28-el-peaje-para-usar-el-martin-fierro')
J=lambda *p: json.load(open(os.path.join(*p),encoding='utf8'))
def G(x,*p): json.dump(x,open(os.path.join(*p),'w',encoding='utf8'),ensure_ascii=False,indent=1)
def voz_():
    import voz
    a=J(V,'audio','voz.json'); el=J(AQ,'elegidas.json'); d=os.path.join(AQ,'audio'); por={b['texto']:os.path.join(d,'tomas',el[str(b['n'])]) for b in a['bloques']}; hab={voz.hablado(t):f for t,f in por.items()}
    voz.SEMILLAS=(5,); voz.bloques=lambda g:[(b['texto'],b['fin_parrafo']) for b in a['bloques']]; voz.dice=lambda t,f,s: shutil.copy(hab[t],f)
    u=os.path.join(d,'final'); shutil.rmtree(u,ignore_errors=True); r=voz.narra('',u)
    for f in ('voz.wav','voz.mp3','voz.json'): os.replace(os.path.join(u,f),os.path.join(d,f))
    x,y=[0.],[0.]
    for p,q in zip(a['bloques'],r['bloques']):
        assert len(p['palabras'])==len(q['palabras'])
        for (_,i,j),(_,k,l) in zip(p['palabras'],q['palabras']):
            if i>x[-1]+.02 and k>y[-1]+.02: x.append(i); y.append(k)
        if p['hasta']>x[-1]+.02 and q['hasta']>y[-1]+.02: x.append(p['hasta']); y.append(q['hasta'])
    x.append(a['dura']+1.6); y.append(r['dura']+1.6); f=lambda t: round(float(np.interp(t,x,y)),3)
    c=J(V,'archivo.json')
    for e in c['escenas']: e['desde'],e['hasta']=f(e['desde']),f(e['hasta'])
    G(c,AQ,'archivo.json'); shutil.copy(os.path.join(V,'escenas.json'),AQ); shutil.copy(os.path.join(V,'musica.json'),AQ)
    m=J(V,'armado.json'); m['huella']=hashlib.sha256(json.dumps([c,r['dura']],sort_keys=True).encode()).hexdigest()[:16]; G(m,AQ,'armado.json')
    s=[e['hasta']-e['desde'] for e in c['escenas']]; print('voz',r['dura'],'s; antes',a['dura'],'; toma mas corta',round(min(s),2),'mas larga',round(max(s),2)); [print(z) for z in r['escuchar']]
def nada(*a,**k): raise RuntimeError('no tenía que llamar a Claude')
def video():
    import armado, archivo, time; t=time.time(); print(armado.rinde(AQ,nada),round(time.time()-t),'s')
def mezcla():
    import musica as M, control, armado
    r=os.path.join(AQ,'render'); d=os.path.join(AQ,'audio'); vz=J(d,'voz.json'); w=os.path.join(d,'mezcla.wav'); x=J(AQ,'musica.json'); dura=round(vz['dura']+1.6,2)
    print(M.mezcla(os.path.join(d,'voz.wav'),vz,J(AQ,'escenas.json')['musica'],x['opciones'][x['elegida']],w,dura))
    for f in ('','-celular'): M.pega(os.path.join(r,f'video{f}.mp4'),w,os.path.join(r,f'video-musica{f}.mp4'))
    os.remove(w); print('control final:',control.final_(os.path.join(r,'video-musica.mp4'),dura) or 'sin fallas')
if __name__=='__main__': sys.stdout.reconfigure(encoding='utf8'); {'voz':voz_,'video':video,'mezcla':mezcla}[sys.argv[1]]()
