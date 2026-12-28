# Ritmo de narración (tabla aprobada para probar por Agus, 27/12/2026; medida en el video de juguetes con la voz B).
# Lleva una toma a la tabla: velocidad al hablar y silencio de cada signo. El tono no cambia (rubberband).
import re,subprocess,unicodedata,glob,os,numpy as np
from difflib import SequenceMatcher
RAIZ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');FF=glob.glob(RAIZ+'/herramientas/ffmpeg-9.1/*/bin/ffmpeg.exe')[0];SR=48000
SILENCIO={',':(.20,.35),';':(.20,.35),':':(.45,.55),'.':(.60,.80),'?':(.60,.80),'!':(.60,.80),'':(0,.35)}   # segundos
IDEA=(.8,1.5);FUERTE=(1.5,2.0);HABLANDO=(190,205);GENERAL=(140,155);SILABAS=6.14;ESTIRA=(.85,1.15)
norma=lambda s:re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower().replace('%','porciento')).encode('ascii','ignore').decode())
def silabas(t): return len(re.findall('[aeiouáéíóúü]+',re.sub('qu|gu(?=[eiéí])','q',t.lower())))
def lee(f,filtro=None): return np.frombuffer(subprocess.run([FF,'-v','error','-i',f]+(['-af',filtro] if filtro else [])+['-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
def silencios(x,minimo=.12):
    # comienzo y fin de la voz, y silencios internos, en segundos
    h=SR//100;e=np.sqrt(np.convolve(x**2,np.ones(SR//40)/(SR//40),'same')[::h]);v=e>np.percentile(e,90)*.06;i=np.where(v)[0];r=[];k=i[0]
    while k<=i[-1]:
        if v[k]:k+=1;continue
        j=k
        while not v[j]:j+=1
        if (j-k)*.01>=minimo:r.append((k*.01,j*.01))
        k=j
    return i[0]*.01,(i[-1]+1)*.01,r
def tiempos(texto,marcas):
    # comienzo y fin de cada palabra del texto, alineadas por letras con lo que oyó el transcriptor; y el parecido
    W=texto.split();ws=[(norma(w),s,e) for w,s,e in marcas];ws=[w for w in ws if w[0]];mio=''.join(map(norma,W));oi=''.join(w[0] for w in ws)
    ti=np.concatenate([np.linspace(s,e,len(w)+1)[:-1] for w,s,e in ws]+[[ws[-1][2]]]);ini=np.concatenate([[s]+[None]*(len(w)-1) for w,s,e in ws]+[[None]]);px,py=[0],[0];sm=SequenceMatcher(None,mio,oi,False)
    for m in sm.get_matching_blocks():
        for q in(0,m.size):
            if m.size and m.a+q>px[-1]:px.append(m.a+q);py.append(m.b+q)
    if px[-1]<len(mio):px.append(len(mio));py.append(len(oi))
    g=lambda c:float(ti[int(round(np.interp(c,px,py)))]);r=[];n=0
    for w in W:
        a=n;n+=len(norma(w));j=int(round(np.interp(n,px,py)));k=max(0,j-1);acum=0
        for ww,s,e in ws:   # el fin de palabra sale de su propia marca, sin el silencio que la sigue
            acum+=len(ww)
            if acum>k:fin=e if acum==j else float(ti[j]);break
        r.append((g(a),fin))
    return W,r,sm.ratio()
def signo(w): z=w.rstrip('»"”)');return z[-1] if z[-1] in SILENCIO else ''
def asigna(W,T,sil):   # a qué palabra sigue cada silencio
    o=[]
    for s,e in sil:
        k=min(range(len(W)-1),key=lambda i:max(0,s-T[i+1][0],T[i][1]-e)+.25*abs(s-T[i][1])-(.12 if signo(W[i]) else 0)) if len(W)>1 else 0;o.append((k,s,e))
    return o
def ajusta(f,texto,marcas,factor):
    # devuelve la toma con la velocidad y los silencios de la tabla, sin silencio en las puntas
    x=lee(f,f'rubberband=tempo={factor}:formant=preserved' if abs(factor-1)>.005 else None);W,T,_=tiempos(texto,marcas);T=[(a/factor,b/factor) for a,b in T]
    a,b,sil=silencios(x);por={}
    for k,s,e in asigna(W,T,sil):
        if k not in por or e-s>por[k][1]-por[k][0]:por[k]=(s,e)
    # punto o pregunta sin silencio: se abre en el lugar más callado cerca del fin de la palabra
    en=np.sqrt(np.convolve(x**2,np.ones(SR//50)/(SR//50),'same'))
    for i,w in enumerate(W[:-1]):
        if signo(w) in('.','?','!',':') and i not in por:
            p,q=int((T[i][1]-.12)*SR),int((T[i+1][0]+.12)*SR);c=(p+int(np.argmin(en[p:q])))/SR if q>p else T[i][1];por[i]=(c,c)
    o=[];p=max(0,a-.02);fa=int(.012*SR)
    for k,(s,e) in sorted(por.items(),key=lambda z:z[1]):
        mi,ma=SILENCIO[signo(W[k])];d=e-s;q=min(max(d,mi),ma)
        if abs(q-d)<.015:continue
        m=min(d/2,q/2,.12);z=x[int(p*SR):int((s+m)*SR)].copy();z[-fa:]*=np.linspace(1,0,fa);
        if o:z[:fa]*=np.linspace(0,1,fa)
        o+=[z,np.zeros(int((q-2*m)*SR),np.float32)];p=e-m
    z=x[int(p*SR):int((b+.06)*SR)].copy();n=int(.04*SR);z[-n:]*=np.linspace(1,0,n)
    if o:z[:fa]*=np.linspace(0,1,fa)
    return np.concatenate(o+[z])
def mide(x,texto,marcas):
    W,T,pa=tiempos(texto,marcas);a,b,sil=silencios(x);h=b-a-sum(e-s for s,e in sil);return dict(palabras=len(W),dura=b-a,habla=h,silabas=silabas(texto),parecido=pa,sil=[(signo(W[k]),round(e-s,2),W[k]) for k,s,e in asigna(W,T,sil)])
