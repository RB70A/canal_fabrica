import csv,json,os,sys,tempfile,unittest
import cv2,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import fichas as f
class Pruebas(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup);v=(f.RAIZ,f.BIB,f.DIR);self.addCleanup(lambda:[setattr(f,k,x) for k,x in zip(('RAIZ','BIB','DIR'),v)]);f.RAIZ=d.name;f.BIB=d.name+'/biblioteca';f.DIR=d.name+'/guiones/archivo';os.makedirs(f.BIB+'/v');os.makedirs(d.name+'/videos')
        for n in ('a','b'): cv2.imwrite(f'{f.BIB}/v/{n}.jpg',np.full((60,90,3),90,np.uint8))
        with open(f.BIB+'/indice.csv','w',encoding='utf-8-sig',newline='') as h:
            w=csv.writer(h);w.writerow(['archivo','titulo','origen','enlace','fecha_real','licencia','usado_en'])
            for n in ('a','b','falta'): w.writerow([f'v/{n}.jpg','Título: '+n,'yo','https://x',"1998-02-01",'CC0','2026-01-01-uno'])
    def test_crea_y_no_pisa(self):
        self.assertEqual(f.al_dia(),(2,2));n=sorted(f.todas());self.assertEqual(len(n),2);p=f.DIR+'/'+n[0];d,_=f.lee(p);self.assertEqual((d['año'],d['usado_en'],d['no_usar'],d['titulo']),(1998,['2026-01-01-uno'],False,'Título: a'));self.assertTrue(os.path.exists(f.DIR+'/miniaturas/'+n[0][:-3]+'.jpg'))
        d.update(no_usar=True,se_ve='lo que puso Agus',año=1990,mio='x');f.guarda(p,d,'una nota de Agus\n');self.assertEqual(f.al_dia(),(2,0));d,c=f.lee(p);self.assertEqual((d['no_usar'],d['se_ve'],d['año'],d['mio'],c),(True,'lo que puso Agus',1990,'x','una nota de Agus\n'))
    def test_nota_rota(self):     # una nota mal escrita no se toca ni corta el resto
        f.al_dia();p=f.DIR+'/'+sorted(f.todas())[0];open(p,'w',encoding='utf8').write('---\na: [1\n---\n');self.assertEqual(f.al_dia()[1],0);self.assertEqual(open(p,encoding='utf8').read(),'---\na: [1\n---\n');self.assertEqual(len(f.todas()),1)
    def test_clasifica(self):
        f.al_dia();p=f.DIR+'/'+sorted(f.todas())[1];d,c=f.lee(p);d['se_ve']='de Agus';f.guarda(p,d,c);v=[]
        def mira(s,m,e): v.append(m[0]['text']);return dict(fichas=[dict(numero=1,se_ve='un gato',lugar='',pais='',personas=[],temas=['calle'],objetos=['gato']),dict(numero=9,se_ve='x',lugar='',pais='',personas=[],temas=[],objetos=[])])
        self.assertEqual(f.clasifica(mira),(1,1));self.assertEqual(sorted(x['se_ve'] for x in f.todas().values()),['de Agus','un gato']);self.assertEqual(f.clasifica(mira),(0,0));self.assertEqual(len(v),1)
        def falla(*a): raise RuntimeError('sin red')
        d['se_ve']='';f.guarda(p,d,c);self.assertEqual(f.clasifica(falla),(0,1))
    def test_candidatas(self):     # parecidas a la escena, de la época, sin las marcadas «No usar» ni las de los últimos videos
        f.al_dia();ns=sorted(f.todas());ps=[f.DIR+'/'+n for n in ns]
        for p in ps: d,c=f.lee(p);d.update(se_ve='un gato negro sobre la mesa',objetos=['gato'],usado_en=['2020-01-01-viejo']);f.guarda(p,d,c)
        x=dict(se_ve='Gatos en una mesa',idea='',busquedas=[],desde=0,hasta=3);b=lambda *z:[c['local'] for c in f.candidatas('2027-01-01-otro')(x,*z)];self.assertEqual(b((1990,2010),set()),['v/a.jpg','v/b.jpg']);self.assertEqual(b((2005,2010),set()),[]);self.assertEqual(b(None,{'propio:v/a.jpg'}),['v/b.jpg'])
        d,c=f.lee(ps[1]);d['no_usar']=True;f.guarda(ps[1],d,c);self.assertEqual(b(None,set()),['v/a.jpg']);d,c=f.lee(ps[0]);d['usado_en']=['2026-01-01-uno'];f.guarda(ps[0],d,c);self.assertEqual(b(None,set()),[]);self.assertEqual(f.recientes('2027-01-01-otro')[0],{'https://x'})
if __name__=='__main__':unittest.main()
