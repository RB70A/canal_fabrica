# La barra de avance, con un Telegram de mentira
import json,os,sys,tempfile,unittest
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import avance as a
class Pruebas(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.g=self.t.name+'/avance.json';self.m=[];self.mal='';v=a.PRENDIDA,a.CADA,a.tg.api,a.tg.listo,a.tg.gente
        self.addCleanup(lambda:(setattr(a,'PRENDIDA',v[0]),setattr(a,'CADA',v[1]),setattr(a.tg,'api',v[2]),setattr(a.tg,'listo',v[3]),setattr(a.tg,'gente',v[4])))
        def api(q,**k):
            if q=='editMessageText' and self.mal:x,self.mal=self.mal,'';raise RuntimeError(x)
            self.m.append((q,k['text']));return dict(message_id=7)
        a.PRENDIDA,a.tg.api,a.tg.listo,a.tg.gente=True,api,lambda:True,lambda:[(1,'Agus'),(2,'Otra')]
    def corre(self,paso,r):
        with a.sigue(self.g,'v','T',paso,self.t.name) as x:x['r']=r
    def test_un_solo_mensaje(self):
        for p in a.PASOS:self.corre(p,dict(pasa=True))
        self.assertEqual([q for q,_ in self.m].count('sendMessage'),1);self.assertIn('100 %\nListo',self.m[-1][1]);p=[int(t.split(' %')[0].split()[-1]) for _,t in self.m];self.assertEqual(p,sorted(p))
        self.corre('archivo',dict(pasa=True));self.assertEqual(self.m[-1][0],'sendMessage')     # se rehace: mensaje nuevo
    def test_frenado_y_cortado(self):
        self.corre('control',dict(pasa=False,motivo='faltan fotos'));self.assertIn('Frenado: faltan fotos',self.m[-1][1])
        with self.assertRaises(ValueError):
            with a.sigue(self.g,'v','T','render',self.t.name):raise ValueError
        self.assertIn('Se cortó',self.m[-1][1])
    def test_telegram_caido_o_mensaje_borrado(self):
        self.corre('voz',{});self.mal='Telegram respondió 400: message to edit not found';self.corre('escenas',{});self.assertEqual(self.m[-1][0],'sendMessage')
        self.mal='no llego a Telegram: URLError';self.corre('musica',dict(pasa=True))     # no corta el paso
    def test_cuenta_del_disco(self):
        with open(self.t.name+'/escenas.json','w') as f:json.dump(dict(escenas=[dict(tipo='foto')]*4+[dict(tipo='dibujo')]),f)
        with open(self.t.name+'/archivo-avance.json','w') as f:json.dump(dict(hecho={'-1':dict(a=1),'0':dict(a=1),'1':None}),f)
        self.assertEqual(a.parte('archivo',self.t.name),(.25,'1 de 4 imágenes'));os.makedirs(self.t.name+'/render/partes-x')
        for n in('000.mp4','001.mp4','002.mp4.tmp.mp4'):open(self.t.name+'/render/partes-x/'+n,'w').close()
        self.assertEqual(a.parte('render',self.t.name,48),(.5,'parte 3 de 4'))
if __name__ == '__main__': unittest.main()
