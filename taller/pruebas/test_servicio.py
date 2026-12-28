# Sin gastar Claude: carpetas de mentira y respuestas armadas
import json,os,sys,tempfile,threading,unittest,urllib.request,urllib.error
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import servicio as s, control_escritura as ce
G=dict(titulo='Prueba: uno/dos',guion='¿Quién paga esto?\n\nEn 1958 se creó un gravamen. [1]',fuentes=[dict(numero=1,dato='Gravamen.',medio='Infoleg',fecha='1958',url='https://x.test')],dudas=[])
class Pruebas(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory();r=self.d.name;self.v={k:getattr(s,k) for k in('RAIZ','VIDEOS','BOVEDA','claude','sistema_guion')};self.c=ce.controla
        s.RAIZ,s.VIDEOS,s.BOVEDA=r,r+'/videos',r+'/guiones';s.sistema_guion=lambda:'';os.makedirs(r+'/videos');os.makedirs(r+'/guiones/ideas');os.makedirs(r+'/guiones/guiones')
        ce.escribe(r+'/guiones/ideas/Idea A.md','algo');ce.escribe(r+'/guiones/ideas/Idea A.sync-conflict-1.md','no');ce.escribe(r+'/guiones/Leeme.md','no');ce.escribe(r+'/guiones/Idea B.md','b')
        self.n=0;self.estado='confirmada'
        def claude(si,pe,es,mo,minutos=30):
            self.n+=1;return dict(afirmaciones=[dict(frase='x',fuentes=[1],estado=self.estado,motivo='m')]) if es is s.E_VERIFICA else G
        s.claude=claude
        def controla(ruta,tipo,autor,estado=None,acepta=False):
            t=ce.lee(ruta);a,b=ce.limites(t);x=dict(resultado='pasa',huella=ce.huella(t[a:b],tipo));ce.anota_estado(estado,tipo,x);return x
        ce.controla=controla;self.sv=s.servidor(0,'k');threading.Thread(target=self.sv.serve_forever,daemon=True).start()
    def tearDown(self):
        self.sv.shutdown();self.sv.server_close();ce.controla=self.c
        for k,v in self.v.items():setattr(s,k,v)
        self.d.cleanup()
    def pide(self,a,clave='k',host=None,**p):
        q=urllib.request.Request(f'http://127.0.0.1:{self.sv.server_port}/accion/{a}',json.dumps(p).encode(),{'X-Clave':clave,**({'Host':host} if host else {})})
        try:
            with urllib.request.urlopen(q) as r:return r.status,json.load(r)
        except urllib.error.HTTPError as x:return x.code,json.load(x)
    def test_puerta(self):
        self.assertEqual(self.pide('ideas',clave='otra')[0],401);self.assertEqual(self.pide('ideas',host='malo.com')[0],401);self.assertEqual(self.pide('borrar')[0],404);self.assertEqual(self.pide('publicar')[0],409)
        self.assertEqual(self.sv.server_address[0],'127.0.0.1')
    def test_ideas(self): self.assertEqual([x['idea'] for x in self.pide('ideas')[1]['ideas']],['ideas/Idea A.md','Idea B.md'])
    def test_afuera(self):
        self.assertEqual(self.pide('guion',idea='../secreto.md')[0],409);self.assertEqual(self.pide('verificar',video='../x')[0],409);self.assertEqual(self.n,0)
    def test_camino_feliz_y_repetir(self):
        c,g=self.pide('guion',idea='Idea B.md');self.assertEqual(c,200);v=g['video'];self.assertEqual(g['titulo'],'Prueba unodos')
        self.assertTrue(self.pide('guion',idea='Idea B.md')[1]['repetido']);self.assertEqual(self.n,1)
        self.assertEqual(self.pide('aprobar_guion',video=v)[0],409)
        self.assertTrue(self.pide('control_guion',video=v)[1]['pasa']);self.assertEqual(self.pide('verificar',video=v)[1]['estado'],'verificado');self.pide('verificar',video=v);self.assertEqual(self.n,2)
        self.assertEqual(self.pide('aprobar_guion',video=v)[1]['estado'],'guion_ok');self.assertEqual(self.pide('corregir',video=v,notas='x')[0],409)
    def test_dato_sin_fuente_frena(self):
        self.estado='no_confirmada';v=self.pide('guion',idea='Idea B.md')[1]['video'];self.pide('control_guion',video=v);r=self.pide('verificar',video=v)[1];self.assertEqual((r['pasa'],r['estado']),(False,'frenado'));self.assertEqual(self.pide('aprobar_guion',video=v)[0],409)
        self.assertEqual(self.pide('corregir',video=v)[1]['estado'],'guion')
    def test_si_cambia_el_texto_no_se_aprueba(self):
        g=self.pide('guion',idea='Idea B.md')[1];v=g['video'];self.pide('control_guion',video=v);self.pide('verificar',video=v);p=os.path.join(s.RAIZ,g['nota']);ce.escribe(p,ce.lee(p).replace('gravamen','impuesto'));self.assertEqual(self.pide('aprobar_guion',video=v)[0],409)
    def test_fuente_que_falta(self):
        m=G['guion'];G['guion']+=' [7]'
        try:self.assertEqual(self.pide('guion',idea='Idea B.md')[0],503)
        finally:G['guion']=m
        self.assertEqual(os.listdir(s.VIDEOS),[])
    # ---- Obsidian
    def ruta(self,v): return os.path.join(s.RAIZ,s.estados()[v]['guion'])
    def corre(self):   # lo mismo que hace el flujo de n8n
        o=self.pide('pendientes')[1]['tareas']
        if not o:return None
        t=o[0];v=t.get('video')
        if t['tarea']=='escribir':v=self.pide('guion',idea=t['idea'])[1]['video']
        if t['tarea']=='aprobar':self.pide('aprobar',video=v)
        if t['tarea']=='corregir':self.pide('corregir',video=v,agus=True)
        while t['tarea']!='avisar':
            r=self.pide('control_guion',video=v)[1]
            if r['pasa']:r=self.pide('verificar',video=v)[1]
            if r['pasa']:
                if r['aprobando']:self.pide('aprobar_guion',video=v)
                break
            if not r['reintentar']:break
            self.pide('corregir',video=v)
        return t['tarea'],self.pide('avisar',video=v)[1]
    def marca(self,v,k):
        r=self.ruta(v);ce.escribe(r,ce.lee(r).replace(k+': false',k+': true'))
    def pedir(self): ce.escribe(s.BOVEDA+'/ideas/Idea A.md','algo #guion');return self.corre()
    def test_obsidian_entero(self):
        self.assertIsNone(self.corre());self.assertEqual(self.n,0)
        t,r=self.pedir();v=r['video'];self.assertEqual((t,r['estado']),('escribir','verificado'));n=ce.lee(self.ruta(v));self.assertIn('aprobar: false',n);self.assertIn('## Tus notas',n);self.assertIsNone(self.corre())
        self.assertIn('espera tu respuesta',ce.lee(s.BOVEDA+'/Canal.md'));c=self.n;self.marca(v,'aprobar');t,r=self.corre();self.assertEqual((t,r['estado']),('aprobar','guion_ok'));self.assertEqual(self.n,c);self.assertIsNone(self.corre());self.assertNotIn('aprobar:',ce.lee(self.ruta(v)))
    def test_corregir_con_notas(self):
        v=self.pedir()[1]['video'];self.marca(v,'corregir');self.assertIsNone(self.corre());n=ce.lee(self.ruta(v));self.assertIn('Escribí qué cambiar',n);self.assertIn('corregir: false',n)
        ce.escribe(self.ruta(v),n.replace('## Tus notas\n','## Tus notas\nmás corto\n'));self.marca(v,'corregir');t,r=self.corre();self.assertEqual((t,r['estado']),('corregir','verificado'));self.assertEqual(s.estados()[v]['notas_agus'],['más corto']);self.assertEqual(s.tus_notas(ce.lee(self.ruta(v))),'')
    def test_edita_y_aprueba(self):
        v=self.pedir()[1]['video'];r=self.ruta(v);ce.escribe(r,ce.lee(r).replace('gravamen','impuesto'));self.marca(v,'aprobar');c=self.n;t,x=self.corre();self.assertEqual(x['estado'],'guion_ok');self.assertEqual(self.n,c+1);self.assertIn('impuesto',ce.lee(r));self.assertEqual(s.estados()[v]['autor'],'agus')
    def test_edita_con_dato_malo_no_lo_reescribe(self):
        v=self.pedir()[1]['video'];r=self.ruta(v);ce.escribe(r,ce.lee(r).replace('gravamen','impuesto'));self.marca(v,'aprobar');self.estado='no_confirmada';t,x=self.corre();self.assertEqual(x['estado'],'frenado');self.assertIn('impuesto',ce.lee(r));self.assertIsNone(self.corre())
    def test_dos_correcciones_solo(self):
        self.estado='no_confirmada';t,r=self.pedir();self.assertEqual(r['estado'],'frenado');self.assertEqual(s.estados()[r['video']]['correcciones'],2);self.assertIsNone(self.corre())
    def test_en_espera_no_se_toca(self):
        v=self.pedir()[1]['video'];p=s.VIDEOS+'/'+v+'/estado.json';e=json.loads(ce.lee(p));e['espera']='x';s.guarda(p,e);self.marca(v,'aprobar');self.assertIsNone(self.corre())
    def test_una_por_vez_y_falla(self):
        ce.escribe(s.BOVEDA+'/ideas/Idea A.md','a #guion');ce.escribe(s.BOVEDA+'/Idea B.md','b #guión');self.assertEqual(self.pide('pendientes')[1]['tareas'][0]['idea'],'ideas/Idea A.md');self.assertEqual(self.pide('pendientes')[1]['tareas'],[])
        self.pide('fallo',motivo='sin cupo');self.assertIn('sin cupo',ce.lee(s.BOVEDA+'/Canal.md'));self.assertEqual(self.pide('pendientes')[1]['tareas'][0]['idea'],'Idea B.md')
unittest.main()
