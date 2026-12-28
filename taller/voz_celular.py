# Simula el parlante de un celular y mide cuánto de la voz sobrevive. Uso: voz_celular.py carpeta_salida a.wav b.wav
# Es una aproximación: sin graves por debajo de 350 Hz, sin agudos por encima de 9 kHz y un pico en 2,5 kHz. No reemplaza escucharla en un celular.
import sys,os,subprocess,glob,wave,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));FF=glob.glob(R+'/herramientas/ffmpeg-*/*/bin/ffmpeg.exe')[0]
CEL='highpass=f=350:p=2,highpass=f=350:p=2,lowpass=f=9000,equalizer=f=2500:t=q:w=1:g=4'
def lee(f):
    b=subprocess.run([FF,'-v','error','-i',f,'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32)
def banda(x,a,b):
    X=np.abs(np.fft.rfft(x))**2;F=np.fft.rfftfreq(len(x),1/24000);return X[(F>=a)&(F<b)].sum()
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for f in sys.argv[2:]:
        o=sys.argv[1]+'/'+os.path.basename(f);subprocess.run([FF,'-v','error','-y','-i',f,'-af',CEL+',loudnorm=I=-16:TP=-1.5','-ar','24000',o],check=True)
        a,b=lee(f),lee(o);t=banda(a,60,9000)
        print('%-28s queda en el celular %3.0f%%   cuerpo 350-1000 Hz %3.0f%%   claridad 1-4 kHz %4.1f%%'%(os.path.basename(f),100*banda(a,350,9000)/t,100*banda(a,350,1000)/t,100*banda(a,1000,4000)/t))
