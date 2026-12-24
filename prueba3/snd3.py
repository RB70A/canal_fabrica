import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
sr=48000;N=int(21*sr);t=np.arange(N)/sr;rng=np.random.default_rng(5);v,_=sf.read('voz.wav')
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
o=np.zeros(N)
def add(s,at,g):
    i=int(at*sr);e=min(N,i+len(s));o[i:e]+=s[:e-i]*g
def boom(f=48,d=.9,nz=.35):
    x=np.arange(int(d*sr))/sr;return np.sin(2*np.pi*(f*x+14*(1-np.exp(-x*22))/22*3))*np.exp(-x*5)+nz*bp(rng.normal(0,1,len(x)),120,900)*np.exp(-x*28)
def tick(): x=np.arange(int(.05*sr))/sr;return bp(rng.normal(0,1,len(x)),900,3500)*np.exp(-x*110)
def brick(): x=np.arange(int(.22*sr))/sr;return bp(rng.normal(0,1,len(x)),90+rng.random()*60,700+rng.random()*500)*np.exp(-x*32)
def pen(): x=np.arange(int(.5*sr))/sr;return bp(rng.normal(0,1,len(x)),1800,5200)*(.5+.5*np.sin(2*np.pi*9*x)**2)*np.sin(np.pi*x/.5)
def lap(d):   # lapiz sobre papel
    x=np.arange(int(d*sr))/sr;n=len(x);e=np.interp(x,np.linspace(0,d,max(4,int(d*14))),rng.uniform(.25,1,max(4,int(d*14))))
    return bp(rng.normal(0,1,n),700,4200)*e*np.clip(np.minimum(x,d-x)/.03,0,1)
for a0,d,g in((.62,.95,.05),(2.75,.67,.045),(3.5,.65,.045),(3.6,.9,.02),(4.2,.35,.035),(8.7,.42,.07),(9.17,.28,.07),(9.3,.35,.03),(9.55,.35,.03),(10.35,.8,.05),(17.28,.57,.05)): add(lap(d),a0,g)
dr=sum(np.sin(2*np.pi*f*t+p)*a for f,p,a in((55,0,1),(55.35,1,.8),(82.4,2,.45),(110.3,.5,.25),(130.8,1.7,.14)))*(.75+.25*np.sin(2*np.pi*.07*t))
o+=dr*.016*np.clip(t/1.5,0,1)*np.clip((21-t)/1.8,0,1)
o+=bp(rng.normal(0,1,N),200,3000)*.0012
o[int(.5*sr):int(.5*sr)+len(v)]+=v[:N-int(.5*sr)]*.9
pk=np.abs(o).max();print('pico',pk);o*=min(1,.85/pk);sf.write('mix3.wav',o,sr)
