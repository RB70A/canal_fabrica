# Sonoridad de la s de Hasbro: cuánto vibra la voz en el tramo de más siseo. Uso: ese.py archivo...
import sys,json,os,numpy as np,parselmouth as P
sys.path.insert(0,'D:/Proyectos/canal/taller');import ritmo as R
from scipy.signal import butter,sosfiltfilt
M=json.load(open(sys.argv[1],encoding='utf8'))
for f in sys.argv[2:]:
    m=M[os.path.basename(f)];x=R.lee(f);w=[q for q in m if R.norma(q[0]).endswith(('bro','broz','ro')) and R.norma(q[0])[0] in 'hjgay'];
    if not w:print(f,'sin palabra',' '.join(q[0] for q in m));continue
    n,s,e=w[0];y=x[int((s-.05)*48000):int((e+.05)*48000)]
    A=lambda lo,hi:np.sqrt(np.convolve(sosfiltfilt(butter(4,[lo,hi],'band',fs=48000,output='sos'),y)**2,np.ones(960)/960,'same'))
    h,b=A(4000,10000),A(60,300);r=h/(b+1e-6);i0=int(.12*48000);k=i0+int(np.argmax(r[i0:-2400]));an=r>r[k]*.4
    dur=an[max(0,k-4800):k+4800].sum()/48000
    print(os.path.basename(f),n,'siseo/vibración %.2f'%r[k],'dura %.0f ms'%(dur*1000),'siseo %.4f'%h[k],'en %.2f s'%(k/48000))
