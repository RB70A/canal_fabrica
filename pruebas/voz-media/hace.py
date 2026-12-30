"""Voces a mitad de camino entre la actual y la 5. Mismo texto: bloques 0, 2, 7 y 21 de Martín Fierro."""
import os,sys,json,subprocess
AQ=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(os.path.dirname(AQ)); sys.path.insert(0,os.path.join(RAIZ,'taller')); os.chdir(RAIZ)
import voz
B=json.load(open('videos/2026-12-28-el-peaje-para-usar-el-martin-fierro/audio/voz.json',encoding='utf8'))['bloques']
X=RAIZ+'/herramientas/audiocpp-0.9.9/audiocpp_cli.exe'; C='pruebas/voz-viva/ref-corta.wav'
V=['--family','voxcpm2','--model','modelos/voxcpm2/voxcpm2-q8_0.gguf','--voice-ref',C]; Q=['--config-file','taller/voz-prueba.yaml','--voice-ref','voz/voz_B_grave_referencia.wav','--max-tokens','450']
S='(Argentine man, deep voice, calm documentary narrator, sober and conversational, natural subtle intonation, steady pace, Rioplatense Spanish accent from Buenos Aires)'
for s in (31,32,33):
    for n in (0,2,7,21):
        t=voz.hablado(B[n]['texto'])
        for k,a,p in (('sobria',V,S),('libre',V,''),('actual',Q,'')):
            f=f'pruebas/voz-media/{k}-{n:02d}-{s}.wav'
            if os.path.exists(f): continue
            r=subprocess.run([X,'--task','tts','--backend','vulkan',*a,'--text',p+t,'--seed',str(s+(3 if k=='actual' else 0)),'--out',f],stdin=subprocess.DEVNULL,capture_output=True,encoding='utf8',errors='replace')
            print(f,r.returncode,(r.stderr or '')[-120:] if r.returncode else '',flush=True)
