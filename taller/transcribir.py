# Transcribe audios con marcas por palabra. Uso: python transcribir.py salida.json a.wav b.wav
import sys,json,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=6)
o={}
for f in sys.argv[2:]:
    a,r=sf.read(f,dtype="float32");a=a if a.ndim==1 else a.mean(1);a=resample_poly(a,16000,r).astype("float32")  # sin PyAV: su version no es compatible
    s,_=m.transcribe(a,language='es',word_timestamps=True)
    w=[(x.word.strip(),round(x.start,2),round(x.end,2)) for g in s for x in g.words]
    o[f.replace('\\','/').split('/')[-1]]=w;print(f.split('/')[-1],' '.join(x[0] for x in w))
json.dump(o,open(sys.argv[1],'w',encoding='utf8'),ensure_ascii=False)
