# El control del video, sin gastar Claude
import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import control as c,escenas as e,voz as v,numpy as np
A=lambda cl,**k:dict(dict(tipo='foto',desde=0.,hasta=3.,personas=[],archivo=dict(clase=cl,titulo='Buenos Aires') if cl else None),**k)
class Pruebas(unittest.TestCase):
    def test_vacias_y_pocas_filmaciones(self):
        g,i=c.cuentas(dict(escenas=[A(None)]*28+[A('foto')]*31+[A('filmacion')]),dict(calcos={'1':[]}),270);self.assertEqual(g,['28 escenas sin imagen']);self.assertEqual(i,['1 filmaciones de 32 imágenes','1 calcos; van 4 o más'])
        self.assertEqual(c.cuentas(dict(escenas=[{**A('foto'),'archivo':dict(clase='foto',titulo='Lejos')}]*2+[A('foto'),A('filmacion')]*9),dict(calcos={str(k):[] for k in range(5)}),270)[1],['1 veces hay dos imágenes de afuera seguidas: 1']);self.assertEqual(c.cuentas(dict(escenas=[A('foto'),{**A('filmacion'),'archivo':dict(clase='filmacion',titulo='Calle de Buenos Aires')}]*20),dict(calcos={str(k):[] for k in range(5)}),270),([],[]))
    def test_persona_que_no_se_ve(self):
        a=dict(personas=[dict(nombre='Ana Ruiz',papel='otra')],escenas=[A('foto')]);self.assertIn('Ana Ruiz no se ve',c.cuentas(a,{},60)[1])
    def test_probos_y_politicos(self):
        voz=dict(bloques=[dict(n=0,palabras=[['Ruiz',0.,.5],['Paz',1.,1.5]])]);P=[dict(nombre='Ana Ruiz',papel='protagonista'),dict(nombre='Leo Paz',papel='politica')];x=lambda *n,**k:dict(dict(bloque=0,desde=0.,hasta=3.,personas=list(n)),**k)
        self.assertIn('misma escena',e.gente(P,[x('Ana Ruiz','Leo Paz')],voz)[0]);self.assertEqual(e.gente(P,[x('Ana Ruiz'),x('Leo Paz')],voz),[]);self.assertIn('Leo Paz no se ve',e.gente(P,[x('Ana Ruiz')],voz)[0])
    def test_pausa_antes_de_una_cita(self):
        W='dijo que "me ha derrotado" esto y "uno" fin'.split();T=[(i*.5,i*.5+.45) for i in range(len(W))];y,t=v.pausa_citas(np.ones(6000,np.float32),W,T,1000)
        self.assertAlmostEqual(t[2][0]-t[1][1],.45,places=2);self.assertAlmostEqual(t[7][0]-t[6][1],.05,places=2);self.assertAlmostEqual(len(y)-6000,400,delta=2)
if __name__ == '__main__': unittest.main()
