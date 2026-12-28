# Baja una voz sin cambiar la velocidad. Uso: voz_grave.py entrada.wav salida.wav tono_en_Hz tamaño (0.96 = garganta un poco más grande)
import sys,parselmouth as P
from parselmouth.praat import call
s=P.Sound(sys.argv[1]).convert_to_mono();call(s,'Change gender',60,300,float(sys.argv[4]),float(sys.argv[3]),1,1).save(sys.argv[2],'WAV')
