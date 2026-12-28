# Une la voz del tramo 1 con cajita musical y piano (muestras CC0). Deja audio/tramo1.wav y audio/tramo1.json
import sys,os,json,glob,subprocess,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../taller'))
import dibujo as d
from scipy.signal import resample_poly
from scipy.io import wavfile
SR=48000;A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'audio')
def lee(f): return np.frombuffer(subprocess.run([d.FF,'-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
TOMAS=['f1_31','f2_32','f3_32','f4_31','f5_31'];ini=2.4;O=[];t=ini;V=[]
for f,g in zip(TOMAS,(.35,.3,.45,.45,0)):
    a=lee(f'{A}/tomas/{f}.wav');a*=.09/np.sqrt(np.mean(a[np.abs(a)>.02]**2));O.append(round(t,3));V.append(a);t+=len(a)/SR+g
DUR=round(t+.9,2);N=int(DUR*SR);voz=np.zeros(N);mus=np.zeros(N)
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
t=.05;q=0
while t<O[4]-1.6: caja(t,la+MEL[q%len(MEL)],.10 if t>ini-.3 else .2);t+=[.75,.75,1.5][q%3]*(1+.012*q);q+=1   # se va quedando sin cuerda
for k,n in ((0,'A1'),(O[1],'F#1'),(O[2]+2,'A1'),(O[3],'D2'),(O[4],'A0'),(O[4]+4.1,'A1'),(O[4]+7.8,'D#1'),(O[4]+12.2,'A0'),(DUR-1.9,'A1')): piano(max(0,k),n,.16)
env=np.convolve(np.abs(voz),np.ones(SR//5)/(SR//5),'same');mus*=1-.45*np.clip(env/.03,0,1)
mus[-int(.8*SR):]*=np.linspace(1,0,int(.8*SR));m=voz+mus;m=np.tanh(m*1.5)/1.5;m*=.89/np.abs(m).max()
wavfile.write(A+'/tramo1.wav',SR,np.int16(m*32767));json.dump(dict(O=O,DUR=DUR,tomas=TOMAS),open(A+'/tramo1.json','w'));print(O,DUR)
