# Une la voz de todo el video con cajita musical y piano (muestras CC0). Deja audio/video.wav y audio/video.json
import sys,os,json,glob,subprocess,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../taller'))
import dibujo as d
from scipy.signal import resample_poly
from scipy.io import wavfile
SR=48000;A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'audio')
def lee(f): return np.frombuffer(subprocess.run([d.FF,'-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
TOMAS=['f1_44','f2_32','f3_32','f4_31','f5_31']+['f%d_31'%k for k in range(6,30)]  # tomas del video original: video.py las usa de referencia para mover cada toma al ritmo nuevo
GA=lee(A+'/voz-b/final/b0.wav');_v=np.where(np.abs(GA)>.02)[0];GA=GA[max(0,_v[0]-int(.03*SR)):_v[-1]+int(.15*SR)];GA*=.09/np.sqrt(np.mean(GA[np.abs(GA)>.02]**2))  # la pregunta, sin silencio adelante
G0=.05;G1=round(G0+len(GA)/SR,3);O=[];V=[]
# silencio entre bloques: el del video original, llevado a la tabla de taller/ritmo.py
sys.path.insert(0,A+'/../../../taller');import ritmo
IDEAS=[0.95,0.7,0.97,1.2,1.41,1.27,1.43,1.06,1.46,1.39,1.14,1.28,1.16,1.48,0.79,1.06,0.71,0.85,1.76,0.81,1.44,1.04,1.16,1.42,1.69,0.95,1.13,1.94,0]
FUERTES={13,18,24,27};DOSP={3,23}
PAUSA=[float(np.clip(p,*(ritmo.FUERTE if k in FUERTES else ritmo.SILENCIO[':'] if k in DOSP else ritmo.IDEA))) for k,p in enumerate(IDEAS)]
# largo pedido: se acortan o alargan parejo los silencios entre ideas, siempre dentro de la tabla
LARGO=260.;_mi=[ritmo.FUERTE[0] if k in FUERTES else ritmo.SILENCIO[':'][0] if k in DOSP else ritmo.IDEA[0] for k in range(len(PAUSA))];_ma=[ritmo.FUERTE[1] if k in FUERTES else ritmo.SILENCIO[':'][1] if k in DOSP else ritmo.IDEA[1] for k in range(len(PAUSA))]
_voz=sum(len(lee(f'{A}/voz-b/final/b{f}.wav'))/SR-.08 for f in range(1,30))+.08+G1-.15+.8+2.4;_q=min(np.linspace(-.4,.7,1101),key=lambda q:abs(_voz+sum(min(x,max(m,p-q)) for p,m,x in zip(PAUSA[:-1],_mi,_ma))-LARGO))
PAUSA=[min(x,max(m,p-_q)) for p,m,x in zip(PAUSA,_mi,_ma)];
# v7: los dos bloques de Hasbro se rehicieron y duran más; lo compensan los cuatro silencios que siguen, así lo anterior no se mueve
_v6=json.load(open(A+'/video-v6.json'));_ex=0
PAUSA=[round(_v6['O'][k+1]-_v6['O'][k]-len(lee(f'{A}/voz-b/final/b{k+1}.wav'))/SR+.08,4) for k in range(28)]+[0]
for k in(22,23):
    viejo=PAUSA[k];PAUSA[k]=[1.32,.59][k-22];_ex+=PAUSA[k]-viejo
for k in range(24,28):PAUSA[k]-=_ex/4
print('silencios entre ideas: se acortan',round(float(_q),3),'s')
ini=t=round(G1-.15+.8,2)
for f,g in zip(range(1,30),PAUSA):
    a=lee(f'{A}/voz-b/final/b{f}.wav');a*=.09/np.sqrt(np.mean(a[np.abs(a)>.02]**2));O.append(round(t,3));V.append(a);t+=len(a)/SR-.08+g
FV=O[28]+len(V[28])/SR;DUR=round(FV+2.4,2);N=int(DUR*SR);voz=np.zeros(N);mus=np.zeros(N)
voz[int(G0*SR):int(G0*SR)+len(GA)]+=GA
for o,a in zip(O,V): voz[int(o*SR):int(o*SR)+len(a)]+=a
S=d.RAIZ+'/herramientas/samples-cc0/';CAJA=[]
for f in sorted(glob.glob(S+'musicbox/*.flac')):
    a=lee(f);i=int(np.argmax(np.abs(a)>.1*np.abs(a).max()));a=a[max(0,i-200):];w=a[1500:1500+SR];s=np.abs(np.fft.rfft(w*np.hanning(len(w)),SR*4));k=s[1000:].argmax()+1000
    CAJA.append((69+12*np.log2(k/4/440),a/np.abs(a).max()))
print('cajita',[round(x[0],1) for x in CAJA])
def nota(a,semi):
    r=2**(semi/12);return np.interp(np.arange(0,len(a)-1,r),np.arange(len(a)),a)
def pon(t,x,g):
    i=int(t*SR);x=x[:max(0,N-i)];mus[i:i+len(x)]+=x*g
def caja(t,m,g=.1):
    b=min(CAJA,key=lambda x:abs(x[0]-m));pon(t,nota(b[1],m-b[0]),g)
P=S+'VCSL/Chordophones/Zithers/Grand Piano, Kawai/Sustains/GPiano_sus_%s_v1_rr1_Player.wav'
def piano(t,n,g):
    a=lee(P%n);i=int(np.argmax(np.abs(a)>.05*np.abs(a).max()));a=a[max(0,i-300):i+SR*7];a=a/np.abs(a).max();a[-SR*2:]*=np.linspace(1,0,SR*2);pon(t,a,g)
base=min(x[0] for x in CAJA);la=69+12*np.ceil((base-1-69)/12)   # la más grave que entra en la cajita
MEL=[0,7,3,8,7,3,2,-2,0,3,7,5,3,2,0]   # melodía propia, en menor
# base continua de punta a punta: arpegio de piano y bombo suave, para que la música no se apague
import re
NOM=dict(zip(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'],range(12)));PIA={}
for f in glob.glob(glob.escape(S)+'VCSL/Chordophones/Zithers/Grand Piano, Kawai/Sustains/*_v2_rr1_Player.wav'):
    x=re.search(r'sus_([A-G]#?)(-?\d)_',f);PIA[12*(int(x[2])+2)+NOM[x[1]]]=f
_p={}
def tecla(t,m,g,dur=1.6):
    if m not in _p:
        b=min(PIA,key=lambda x:abs(x-m));a=lee(PIA[b]);i=int(np.argmax(np.abs(a)>.05*np.abs(a).max()));a=nota(a[max(0,i-300):i+SR*4],m-b)[:SR*3];_p[m]=a/np.abs(a).max()
    a=_p[m][:int(dur*SR)].copy();q=int(.5*len(a));a[-q:]*=np.linspace(1,0,q)**2;pon(t,a,g)
BO=[lee(f) for f in sorted(glob.glob(S+'VCSL/Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v2_*'))];BO=[a[int(np.argmax(np.abs(a)>.05*np.abs(a).max())):][:SR]/np.abs(a).max() for a in BO]
MENOR=[(45,(0,7,12,15)),(41,(0,7,12,16)),(38,(0,7,12,15)),(40,(0,7,12,15))];MAYOR=[(48,(0,7,12,16)),(43,(0,7,12,16)),(45,(0,7,12,15)),(41,(0,7,12,16))]
PASO=.375;t0=.05;fin=FV-.1;n=int((fin-t0)/PASO);AL=[0,2,1,2,3,2,1,2];CM=[12,7,4,7,9,7,5,4,2,4,7,4,0]
esta=lambda t:O[19]-.6<=t<O[21]-.5
for k in range(n):
    t=t0+k*PASO;ac=(k//16)%4;r,iv=(MAYOR if esta(t) else MENOR)[ac];p=k%16;sube=min(1,k/12)
    tecla(t,r+12+iv[AL[k%8]],(.115 if k%4==0 else .08)*sube)
    if p in(0,8): tecla(t,r-12 if r>=45 else r,.15,3.)
    if p in(0,6,8): pon(t,BO[(k//2)%len(BO)],.11*sube)
    if t<O[4]-.4 and p in(0,2,4,8,10,12): caja(t,la+MEL[(k//16*6+(0,2,4,8,10,12).index(p))%len(MEL)],.12)
    if esta(t) and k%2==0: caja(t,60+12*round((la-60)/12)+iv[(0,2,3,2)[(k//2)%4]]+(r-48),.10)   # con los juguetes vuelve la cajita, en mayor
for j,m in enumerate(MEL[:5]): caja(FV+.1+j*.62*(1+.12*j),la+m,.17)   # cierre
piano(FV+.1,'A1',.16)
env=np.convolve(np.abs(voz),np.ones(SR//5)/(SR//5),'same');mus*=1-.3*np.clip(env/.03,0,1)
mus[-int(.8*SR):]*=np.linspace(1,0,int(.8*SR));m=voz+mus;m*=.89/max(.89,np.abs(m).max())   # sin saturar: aplastar la mezcla ensucia la voz
wavfile.write(A+'/video.wav',SR,np.int16(m*32767));wavfile.write(A+'/musica.wav',SR,np.int16(np.clip(mus,-1,1)*32767));json.dump(dict(G=[G0,G1],O=O,DUR=DUR,tomas=TOMAS),open(A+'/video.json','w'));print(O,DUR)
# volumen final: sube y solo frena los picos
G=-16-float(__import__('re').findall(r'I:\s+(-[\d.]+) LUFS',subprocess.run([d.FF,'-hide_banner','-i',A+'/video.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
subprocess.run([d.FF,'-v','error','-y','-i',A+'/video.wav','-af',f'volume={G:.1f}dB,aresample=192000,alimiter=limit=0.84:attack=5:release=120:level=0,aresample=48000','-c:a','pcm_s16le',A+'/video-fuerte.wav'],check=True)
