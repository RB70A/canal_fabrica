"""Mide las tomas. Uso: elige.py semilla...   deja medidas.json"""
import os, sys, json, numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(os.path.dirname(AQ)); sys.path.insert(0,os.path.join(RAIZ,'taller'))
import voz, ritmo as R, parselmouth as P, cv2
def mide(f):
    x=R.lee(f).astype(float); s=P.Sound(x,R.SR); h=s.to_pitch(.01,50,350).selected_array['frequency']; h=h[h>0]; m=s.to_mfcc(12).to_array()[1:]; e=s.to_intensity().values[0]
    return dict(dura=len(x)/R.SR, tono=float(np.median(h)), varia=float(12*np.log2(np.percentile(h,90)/np.percentile(h,10))), timbre=m.mean(1).tolist())
if __name__=='__main__':
    B=json.load(open(os.path.join(RAIZ,'videos','2026-12-28-el-peaje-para-usar-el-martin-fierro','audio','voz.json'),encoding='utf8'))['bloques']; d=os.path.join(AQ,'audio','tomas'); r=os.path.join(AQ,'medidas-'+'-'.join(sys.argv[1:])+'.json'); M=json.load(open(r,encoding='utf8')) if os.path.exists(r) else {}
    fs=[(b,s,os.path.join(d,f"{b['n']:02d}-{s}.wav")) for b in B for s in sys.argv[1:]]; fs=[x for x in fs if os.path.exists(x[2]) and os.path.basename(x[2]) not in M]
    dt=os.path.join(d,'tr-'+'-'.join(sys.argv[1:])); os.makedirs(dt,exist_ok=True); T=voz.transcribe([f for *_,f in fs],dt); g=mide(os.path.join(RAIZ,'pruebas','voz-viva','vox_31.wav')); print('muestra 5',{k:round(v,1) for k,v in g.items() if k!='timbre'})
    for b,s,f in fs:
        k=os.path.basename(f); p,av=voz.revisa(f,b['texto'],T[k]); m=mide(f); M[k]={**m,'n':b['n'],'semilla':s,'puntaje':float(p),'avisos':av,'marcas':T[k],'dist':float(np.linalg.norm(np.array(m['timbre'])-g['timbre'])),'pal_min':len(voz.hablado(b['texto']).split())/m['dura']*60}
    json.dump(M,open(r,'w',encoding='utf8'),ensure_ascii=False)
    for k in sorted(M): m=M[k]; print(k,f"{m['dura']:.1f}s tono {m['tono']:.0f} varia {m['varia']:.1f} dist {m['dist']:.0f} ppm {m['pal_min']:.0f} punt {m['puntaje']:.2f}",m['avisos'] or '')
