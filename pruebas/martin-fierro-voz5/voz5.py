"""Martín Fierro con la voz 5 (VoxCPM2). Uso: voz5.py semilla...   genera las tomas que falten"""
import os, sys, json, subprocess, time
AQ=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(os.path.dirname(AQ)); sys.path.insert(0,os.path.join(RAIZ,'taller'))
import voz
ES="Argentine man, deep voice, lively and curious storyteller, engaged and expressive, wide pitch variation, energetic pace, slight irony, Rioplatense Spanish accent from Buenos Aires"
EXE=os.path.join(RAIZ,'herramientas','audiocpp-0.9.9','audiocpp_cli.exe')
def dice(texto,f,s):
    tmp=f[:-4]+'.tmp.wav'
    r=subprocess.run([EXE,'--task','tts','--family','voxcpm2','--model','modelos/voxcpm2/voxcpm2-q8_0.gguf','--backend','vulkan','--voice-ref','pruebas/voz-viva/ref-corta.wav','--text',f'({ES}){texto}','--seed',str(s),'--out',tmp],cwd=RAIZ,stdin=subprocess.DEVNULL,capture_output=True,encoding='utf8',errors='replace',timeout=600)
    if r.returncode or not os.path.exists(tmp): raise RuntimeError((r.stderr or r.stdout)[-300:])
    os.replace(tmp,f)
if __name__=='__main__':
    B=json.load(open(os.path.join(RAIZ,'videos','2026-12-28-el-peaje-para-usar-el-martin-fierro','audio','voz.json'),encoding='utf8'))['bloques']
    for s in sys.argv[1:]:
        for b in B:
            f=os.path.join(AQ,'audio','tomas',f"{b['n']:02d}-{s}.wav"); t=time.time()
            if os.path.exists(f): continue
            try: dice(voz.hablado(b['texto']),f,s); print(os.path.basename(f),round(time.time()-t),'s',flush=True)
            except Exception as e: print('FALLA',b['n'],s,str(e)[-200:],flush=True)
