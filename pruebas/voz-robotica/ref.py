# arma una referencia larga del hablante 08784 con sus grabaciones originales (OpenSLR 61), y otra igual pero más grave
import glob,os,sys,numpy as np,parselmouth as P
from parselmouth.praat import call
from scipy.io import wavfile
T={l.split('\t')[0].strip():l.split('\t')[1].strip() for l in open('voz/openslr61/line_index_male.tsv',encoding='utf8') if '\t' in l};c=[]
for f in glob.glob('voz/openslr61/wav/arm_08784_*.wav'):
    s=P.Sound(f).convert_to_mono();sr=s.sampling_frequency;x=s.values[0];p=s.to_pitch(.01,50,300);h=p.selected_array['frequency'];h=h[h>0]
    if len(h)<60:continue
    hn=np.median([v for v in call(s,'To Harmonicity (cc)',.01,60,.1,1).values[0] if v>-100]);e=np.abs(x);ru=20*np.log10(np.percentile(e,95)/(np.percentile(e,8)+1e-6))
    X=np.abs(np.fft.rfft(x))**2;F=np.fft.rfftfreq(len(x),1/sr);c.append((ru,f,sr,len(x)/sr,np.median(h),np.std(12*np.log2(h/np.median(h))),hn,np.abs(x).max(),X[F>8000].sum()/X.sum()))
print(len(c),'grabaciones');b=sorted(c,key=lambda z:-(z[0]+z[6]*1.5+min(z[5],4)*2))
for z in b[:10]:print(os.path.basename(z[1]),z[2],'%.1fs tono %.0f var %.1f hnr %.1f ruido %.0fdB pico %.2f'%(z[3],z[4],z[5],z[6],z[0],z[7]),T.get(os.path.basename(z[1])[:-4]))
o=[];t=[];d=0
for z in b:
    n=os.path.basename(z[1])[:-4]
    if n not in T or z[3]<2.5 or z[7]>.98:continue
    x=P.Sound(z[1]).convert_to_mono().values[0];e=np.abs(x)>.03*np.abs(x).max();i=np.where(e)[0];x=x[max(0,i[0]-2400):i[-1]+4800];x=x*.08/np.sqrt(np.mean(x**2));o+=[x,np.zeros(int(.35*z[2]))];t.append(T[n].rstrip('.')+'.' if T[n][-1] not in '?!.' else T[n]);d+=len(x)/z[2]+.35
    if d>9:break
s=P.Sound(np.concatenate(o),48000);D='pruebas/voz-robotica/ref/';s.save(D+'larga.wav','WAV');h=s.to_pitch(.01,60,300).selected_array['frequency'];m=np.median(h[h>0])
call(s,'Change gender',60,300,.96,float(m*.892),1,1).save(D+'grave.wav','WAV')
for n in('larga','grave'):open(D+n+'.txt','w',encoding='utf8').write(' '.join(t))
print('dura',round(d,1),'tono',m,'texto',' '.join(t))
