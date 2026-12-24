# aproximacion a voz/pit.py sin librerias: tono por autocorrelacion y diferencia del final con la mediana de la frase
import wave,array,math,sys,statistics as st
from concurrent.futures import ProcessPoolExecutor
def an(f):
    w=wave.open(f);sr=w.getframerate();a=array.array('h',w.readframes(w.getnframes()))
    k=sr//6000;x=[sum(a[i:i+k])/k for i in range(0,len(a)-k,k)];sr=sr//k
    W=int(.04*sr);H=sr//100;lo,hi=sr//300,sr//60;T=[]
    for s in range(0,len(x)-W-hi,H):
        c=x[s:s+W+hi];e=sum(v*v for v in c[:W]);db=10*math.log10(e/W+1);best=0;L=0
        if e/W>2500:
            E2=sum(v*v for v in c[lo:lo+W]);R=[]
            for l in range(lo,hi):
                q=sum(c[i]*c[i+l] for i in range(0,W));R.append(q/math.sqrt(e*E2+1));E2+=c[l+W]**2-c[l]**2 if l+W<len(c) else 0
            m=max(R)
            if m>.6:
                j=next(i for i in range(1,len(R)-1) if R[i]>=.9*m and R[i]>=R[i-1] and R[i]>=R[i+1]) if any(R[i]>=.9*m and R[i]>=R[i-1] and R[i]>=R[i+1] for i in range(1,len(R)-1)) else R.index(m)
                L=sr/(lo+j)
        T.append((db,L))
    mx=max(d for d,_ in T);seg=[];cur=[];q=0
    for d,l in T:
        if d>mx-32: cur.append(l);q=0
        elif cur:
            q+=1
            if q>25: seg.append(cur);cur=[];q=0
    if cur: seg.append(cur)
    out=[]
    for s in seg:
        v=[p for p in s if p]
        if len(v)>=30: out.append(round(12*math.log2(st.median(v[-12:])/st.median(v)),1))
    return f.split('/')[-1],round(len(a)/w.getframerate(),1),round(st.median([l for _,l in T if l])),out
if __name__=='__main__':
    with ProcessPoolExecutor(6) as p:
        for r in p.map(an,sys.argv[1:]): print('%-22s %5ss  tono %s Hz  finales (semitonos) %s'%r)
