"""Pruebas de la música, con sonidos armados acá. Sin internet y sin Claude. Uso: test_musica.py"""
import csv,os,sys,tempfile,unittest,numpy as np
from scipy.io import wavfile
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import musica as m
SR=m.SR
def tono(f,s,g=.2): t=np.arange(int(s*SR))/SR;return (g*np.sin(2*np.pi*f*t)*(.6+.4*np.sin(2*np.pi*2*t)))[:,None].repeat(2,1).astype(np.float32)
VOZ=dict(dura=30.,bloques=[dict(n=k,texto='a',desde=k*6.,hasta=k*6.+5) for k in range(5)])
def tr(b,**k): return dict(dict(desde_bloque=b,clima='',instrumentos='',animos=['Somber'],timbres=['Piano'],pulso='lento',nivel='normal'),**k)
class Pruebas(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory();self.b=m.BIB;m.BIB=self.d.name;os.makedirs(m.BIB+'/musica');os.makedirs(m.BIB+'/efectos');fi=[]
        for n,f,a,i,p in(('Grave',220,'Somber, Dark','Piano','60'),('Claro',440,'Bright','Guitar','120'),('Otro',330,'Somber','Cello','70'),('Mas',550,'Bouncy','Marimba','110')):
            wavfile.write(f'{m.BIB}/musica/{n}.wav',SR,tono(f,12));fi.append(dict(nombre=n,ruta=f'musica/{n}.wav',autor='x',enlace='x',licencia='CC BY 4.0',mirado='x',credito=f'"{n}" x',animo=a,instrumentos=i,pulso=p,dura=12,volumen=m.volumen(f'{m.BIB}/musica/{n}.wav')[0]))
        fi.append(dict(fi[0],nombre='Sin licencia',licencia=''))
        with open(m.BIB+'/musica/indice.csv','w',encoding='utf-8-sig',newline='') as h:w=csv.DictWriter(h,m.CAMPOS);w.writeheader();w.writerows(fi)
        wavfile.write(m.BIB+'/efectos/sello.wav',SR,tono(1500,.4,.5))
        with open(m.BIB+'/efectos/indice.csv','w',encoding='utf-8-sig',newline='') as h:w=csv.DictWriter(h,['nombre','ruta','autor','enlace','licencia','mirado','descripcion']);w.writeheader();w.writerow(dict(nombre='Sello',ruta='efectos/sello.wav',autor='x',enlace='x',licencia='CC0',mirado='x',descripcion='un golpe'))
    def tearDown(self): m.BIB=self.b;self.d.cleanup()
    def fuerza(self,x,a,b): return float(np.sqrt(np.mean(x[int(a*SR):int(b*SR)]**2)))
    def test_elegir(self):
        self.assertNotIn('Sin licencia',[x['nombre'] for x in m.indice()]);self.assertIn('Sello: un golpe',m.sonidos())
        o=m.propone(dict(tramos=[tr(0)]),VOZ);self.assertEqual((len(o),o[0]['temas']),(3,['Grave']));self.assertEqual(len({x['temas'][0] for x in o}),3)
        o=m.propone(dict(tramos=[tr(0),tr(2,nivel='silencio'),tr(3,animos=['Bright'],timbres=['Guitar'],pulso='rapido')]),VOZ)[0];self.assertEqual((o['temas'][1],set(o['temas'])),(None,{'Grave','Claro',None}));self.assertEqual(len(m.creditos(o)),2)
        self.assertEqual(m.propone(dict(tramos=[tr(0)]),VOZ,{'Grave'},n=1)[0]['temas'],['Otro'])     # no repite lo de los últimos videos
        with self.assertRaises(ValueError):m.propone(dict(tramos=[]),VOZ)
    def test_repite_sin_corte(self):
        x=m.largo(tono(220,12),40*SR);self.assertEqual(len(x),40*SR);v=[self.fuerza(x,a,a+.5) for a in np.arange(1,39,.5)];self.assertGreater(min(v),.6*max(v));self.assertLess(np.abs(np.diff(x[:,0])).max(),.02)
    def test_silencio_bajo_y_final(self):
        t=m.tramos(dict(tramos=[tr(0),tr(1,nivel='bajo'),tr(2,nivel='silencio'),tr(3)]),VOZ);x=m.pista(dict(temas=['Grave','Grave',None,'Claro']),t,30.);n=self.fuerza(x,2,4);self.assertAlmostEqual(self.fuerza(x,8,10)/n,.5,delta=.08);self.assertEqual(self.fuerza(x,14,17),0);self.assertGreater(self.fuerza(x,20,24),.5*n);self.assertLess(np.abs(x[-50:]).max(),.001)
    def test_mezcla(self):
        v=np.zeros((30*SR,2),np.float32)
        for b in VOZ['bloques']: i=int(b['desde']*SR);v[i:i+5*SR]=tono(300,5)
        f=m.BIB+'/voz.wav';wavfile.write(f,SR,v);s=m.BIB+'/sale.wav';pu=m.mezcla(f,VOZ,dict(tramos=[tr(0)],sonidos=[dict(nombre='Sello: un golpe',bloque=2),dict(nombre='Sello',bloque=0),dict(nombre='nada',bloque=1)]),dict(temas=['Grave']),s,32.)
        x=m.lee(s);self.assertEqual((pu,round(len(x)/SR,1)),(['Sello'],32.));self.assertAlmostEqual(m.volumen(s)[0],-16,delta=1.);self.assertGreater(self.fuerza(x,1,4),3*self.fuerza(x,5.3,5.8));self.assertGreater(self.fuerza(x,11.1,11.4),1.5*self.fuerza(x,17.1,17.4));self.assertGreater(self.fuerza(x,5.3,5.8),0)
        a,b=m.muestra(VOZ);self.assertTrue(0<=a<b<=30 and b-a>15);m.mezcla(f,VOZ,dict(tramos=[tr(0)]),dict(temas=['Grave']),m.BIB+'/m.mp3',30.,a,b);self.assertAlmostEqual(len(m.lee(m.BIB+'/m.mp3'))/SR,b-a,delta=.1)
    def test_catalogo(self):
        d=lambda t,**k:dict(dict(title=t,length='00:03:00',instruments='Piano, Bass',feel='Calming',bpm='80',description='',license='https://creativecommons.org/licenses/by/4.0/'),**k)
        self.assertEqual([x[0]['title'] for x in m.candidatos([d('Bien'),d('Epico',feel='Epic'),d('Corto',length='00:00:40'),d('Sinte',instruments='Piano, Synths'),d('Christmas'),d('NC',license='https://creativecommons.org/licenses/by-nc/4.0/'),d('Ya')],9,{'Ya'})],['Bien'])
    @unittest.skipUnless(os.path.isdir(os.path.join(m.RAIZ,'herramientas','samples-cc0')),'faltan las muestras')
    def test_propia(self):     # la misma ficha da siempre lo mismo; otro video, otra música; calla donde la voz va sola; y suena donde un celular la reproduce
        t=m.tramos(dict(tramos=[tr(0,timbres=['Marimba'],pulso='medio'),tr(2,nivel='silencio'),tr(3,nivel='bajo'),tr(4)]),VOZ);h=lambda v:m.pista(dict(propia=v,temas=[]),t,32.);x=h('uno');self.assertEqual(x.shape,(32*SR,2));self.assertTrue(np.array_equal(x,h('uno')));self.assertGreater(np.abs(x-h('dos')).max(),.01)
        self.assertGreater(self.fuerza(x,3,11),0.02);self.assertLess(self.fuerza(x,13.2,17.8),1e-4);self.assertLess(self.fuerza(x,19,23),self.fuerza(x,3,11));self.assertLess(np.abs(x[-50:]).max(),.001)
        p=np.abs(np.fft.rfft(x[:11*SR].mean(1)))**2;f=np.fft.rfftfreq(11*SR,1/SR);self.assertLess(p[f<150].sum()/p.sum(),.4);self.assertIn('CC0',m.creditos(dict(propia='uno',temas=[]))[0])
    @unittest.skipUnless(os.path.isdir(os.path.join(m.RAIZ,'herramientas','samples-cc0')),'faltan las muestras')
    def test_recetas(self):     # todas suenan, callan donde la voz va sola, bajan donde tienen que bajar, terminan limpias y son distintas entre sí
        import compone as c
        t=m.tramos(dict(tramos=[tr(0,pulso='medio'),tr(2,nivel='silencio'),tr(3,nivel='bajo'),tr(4)]),VOZ);o={}
        for k in c.RECETAS:
            x=o[k]=m.pista(dict(propia='uno',receta=k,temas=[]),t,32.)
            with self.subTest(k):
                self.assertGreater(self.fuerza(x,3,11),.02);self.assertLess(self.fuerza(x,13.2,17.8),1e-4);self.assertLess(self.fuerza(x,19.5,23.5),self.fuerza(x,3,11));self.assertLess(np.abs(x[-50:]).max(),.001);self.assertLess(np.abs(x).max(),1)
                p=np.abs(np.fft.rfft(x[:11*SR].mean(1)))**2;f=np.fft.rfftfreq(11*SR,1/SR);self.assertLess(p[f<150].sum()/p.sum(),.5)
        self.assertTrue(np.array_equal(o['vals'],m.pista(dict(propia='uno',receta='vals',temas=[]),t,32.)))
    def test_turnos(self):     # no repite las tres últimas, y lo lento y sobrio no cae en una movida
        import compone as c
        t=m.tramos(dict(tramos=[tr(0)]),VOZ);self.assertEqual(c.elige(t,'x'),'espera');us=[]
        for k in range(12): r=c.elige(t,f'video {k}',us);self.assertNotIn(r,us[:3]);us.insert(0,r)
        self.assertGreaterEqual(len(set(us)),4)
if __name__=='__main__':unittest.main()
