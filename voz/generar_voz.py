import torch,soundfile as sf
torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel as Q
R="En mil novecientos cuarenta y seis, la Argentina era acreedora del mundo. Y unos años después... buena parte de ese capital ya no estaba. No hubo una invasión. Tampoco una catástrofe. Hubo decisiones."
T="Hasta mil novecientos cuarenta y cinco, Alemania era un solo país. La misma lengua. La misma historia. Después la partieron en dos. Y en mil novecientos sesenta y uno, uno de los dos lados levantó un muro. No era para que no entraran los otros. Era para que no se fueran los propios."
m=Q.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base',device_map='cpu',dtype=torch.bfloat16)
for s in (31,32,33):
    torch.manual_seed(s);w,sr=m.generate_voice_clone(text=T,language='Spanish',ref_audio='v_EN11.wav',ref_text=R,temperature=.9,max_new_tokens=450)
    sf.write(f'v_EM{s}.wav',w[0],sr);print(s,len(w[0])/sr,flush=True)
print('FIN')
