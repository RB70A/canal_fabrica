# Sin X, sin Hermes y con carpetas de mentira
import json,os,sys,tempfile,time,unittest,urllib.request,urllib.error
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import publicar as p, servicio as s
K='k'*24
class Pruebas(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.v=(p.RAIZ,p.VIDEOS);p.RAIZ,p.VIDEOS=self.t.name,self.t.name+'/videos';self.arma('a')
    def tearDown(self): p.RAIZ,p.VIDEOS=self.v;self.t.cleanup()
    def arma(self,v,**mas):
        c=f'{p.VIDEOS}/{v}';os.makedirs(c+'/render',exist_ok=True);h=p.huella('hola')
        with open(c+'/guion.md','w',encoding='utf8') as f:f.write('hola\n')
        for n in('video-musica.mp4','video-musica-celular.mp4'):
            with open(f'{c}/render/{n}','wb') as f:f.write(b'x'*9)
            os.utime(f'{c}/render/{n}',(time.time()-7200,)*2)
        e={'video':v,'estado':'video_ok','guion':f'guiones/guiones/Tema {v}.md','huella_aprobada':h,'render':{'huella':h,'dura':60},'musica':{'huella':h},'control_final':{'huella':h,'mal':[]},'post':{'huella':h,'texto':'¿Quién paga?','aprobado':'2026-12-29T19:47'},'salidas':[{'formato':'ensayo','destino':'X'}],'decisiones':[{'fecha':time.strftime('%Y-%m-%dT%H:%M'),'quien':'Agus','que':'videook'}],**mas}
        with open(c+'/estado.json','w',encoding='utf8') as f:json.dump(e,f)
        return e
    def traba(self,**k): return p.trabas('a',self.arma('a',**k))
    def test_huella_igual_a_la_del_servicio(self): self.assertEqual(p.huella(' ñandú \n'),s.huella(' ñandú \n'))
    def test_listo(self): self.assertEqual(self.traba(),[])
    def test_lo_que_frena(self):
        h=p.huella('hola')
        for k in({'estado':'render'},{'estado':'publicado'},{'publicado':{'id':'1'}},{'huella_aprobada':None},{'huella_aprobada':'otra'},{'decisiones':[]},{'salidas':[]},{'post':{'huella':h,'texto':'x'}},{'post':{'huella':h,'texto':'x'*281,'aprobado':'s'}},{'post':{'huella':h,'texto':' ','aprobado':'s'}},{'post':{'huella':'vieja','texto':'x','aprobado':'s'}},{'control_final':{'huella':h,'mal':['negro']}},{'render':{}},{'musica':None}):
            with self.subTest(k):self.assertTrue(self.traba(**k))
    def test_archivo_cambiado_o_ausente(self):
        e=self.arma('a');f=p.archivo('a');os.utime(f,(time.time()+7200,)*2);self.assertTrue(p.trabas('a',e));os.remove(f);self.assertTrue(p.trabas('a',e))
    def test_guion_cambiado(self):
        e=self.arma('a')
        with open(p.VIDEOS+'/a/guion.md','w') as f:f.write('otro')
        self.assertTrue(p.trabas('a',e))
    def test_simula_de_a_uno_sin_repetir_ni_tocar_el_estado(self):
        self.arma('b');self.arma('c',estado='render');antes=[p.lee(f'{p.VIDEOS}/{v}/estado.json') for v in 'abc']
        self.assertEqual([p.simula().get('pedido',{}).get('video') for _ in range(3)],['a','b',None]);self.assertEqual(antes,[p.lee(f'{p.VIDEOS}/{v}/estado.json') for v in 'abc'])
        self.assertFalse(os.path.exists(p.VIDEOS+'/c/'+p.ANOTADO));self.assertTrue(p.ya('a')['pedido']['archivo'].endswith('video-musica.mp4'));self.assertEqual(p.ya('a')['modo'],'prueba')
    def test_anotacion_rota_se_rehace(self):
        with open(p.VIDEOS+'/a/'+p.ANOTADO,'w') as f:f.write('{"mo')
        self.assertEqual(p.simula()['resultado'],'simulado')
    def test_aviso_de_peso(self):
        m=p.MB_SIN_PREMIUM;p.MB_SIN_PREMIUM=0
        try:self.assertIn('Premium',p.cuenta(p.simula()))
        finally:p.MB_SIN_PREMIUM=m
    def test_no_puede_salir_a_internet(self):
        t=p.lee(p.__file__)
        for x in('urllib','requests','http.client','socket','subprocess','xurl','api.x.com'):self.assertNotIn(x,t)
    def test_puerta(self):
        z=p.puerta(K,0);self.addCleanup(z.server_close);self.addCleanup(z.shutdown);self.assertEqual(z.server_address[0],'127.0.0.1')
        def pide(m,clave=K,host=None,ruta='/mcp',crudo=None):
            q=urllib.request.Request(f'http://127.0.0.1:{z.server_port}{ruta}',crudo or json.dumps(m).encode(),{'X-Clave':clave,**({'Host':host} if host else {})})
            try:
                with urllib.request.urlopen(q) as r:b=r.read();return r.status,json.loads(b) if b else None
            except urllib.error.HTTPError as x:return x.code,None
        c=lambda n,**a:{'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':n,'arguments':a}}
        self.assertEqual(pide(c('publicar_siguiente'),clave='')[0],401);self.assertEqual(pide(c('publicar_siguiente'),host='malo.com')[0],401);self.assertEqual(pide({},ruta='/accion/guion')[0],404);self.assertEqual(pide(0,crudo=b'{')[0],400)
        self.assertEqual(pide({'jsonrpc':'2.0','method':'notifications/initialized'}),(202,None))
        self.assertEqual([x['name'] for x in pide({'jsonrpc':'2.0','id':1,'method':'tools/list'})[1]['result']['tools']],['publicar_siguiente'])
        self.assertTrue(pide(c('publicar_siguiente',video='c'))[1]['result']['isError']);self.assertIn('error',pide(c('borrar'))[1]);self.assertEqual(p.ya('a'),{})
        self.assertIn('SIN publicar',pide(c('publicar_siguiente'))[1]['result']['content'][0]['text']);self.assertEqual(p.ya('a')['modo'],'prueba')
    def test_clave_corta(self): self.assertRaises(ValueError,p.puerta,'',0)
if __name__=='__main__':unittest.main()
