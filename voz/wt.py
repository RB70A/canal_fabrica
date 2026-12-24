import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ar','16000','-ac','1','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(a,language='es',word_timestamps=True);w=[(x.word.strip(),round(float(x.start),2),round(float(x.end),2),round(x.probability,2)) for g in s for x in g.words]
    json.dump(w,open(f[:-4]+'.json','w'));print(f,' '.join(x[0] for x in w),'| prob',round(float(np.mean([x[3] for x in w])),2),flush=True)
