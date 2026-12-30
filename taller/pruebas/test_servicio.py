import re
# Sin gastar Claude: carpetas de mentira y respuestas armadas
import json,os,sys,tempfile,threading,unittest,urllib.request,urllib.error
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import servicio as s, control_escritura as ce
G=dict(titulo='Prueba: uno/dos',guion='¿Quién paga esto?\n\nEn 1958 se creó un gravamen. [1]',fuentes=[dict(numero=1,dato='Gravamen.',medio='Infoleg',fecha='1958',url='https://x.test')],dudas=[])
class Pruebas(unittest.TestCase):
    def setUp(self):
        self.fn=s.ficha_nuevas;s.ficha_nuevas=lambda:None     # las pruebas no tocan el archivo propio de verdad
        self.addCleanup(lambda:setattr(s,'ficha_nuevas',self.fn))
        self.d=tempfile.TemporaryDirectory();r=self.d.name;self.v={k:getattr(s,k) for k in('RAIZ','VIDEOS','BOVEDA','claude','sistema_guion')};self.c=ce.controla
        s.RAIZ,s.VIDEOS,s.BOVEDA=r,r+'/videos',r+'/guiones';s.sistema_guion=lambda g=None:self.guias.append(g) or '';self.guias=[];s.QUIETO_PEDIDO=0;self.li=s.tg.listo;s.tg.listo=lambda:False;os.makedirs(r+'/videos');os.makedirs(r+'/guiones/ideas');os.makedirs(r+'/guiones/guiones')
        ce.escribe(r+'/guiones/ideas/Idea A.md','algo');ce.escribe(r+'/guiones/ideas/Idea A.sync-conflict-1.md','no');ce.escribe(r+'/guiones/Leeme.md','no');ce.escribe(r+'/guiones/Idea suelta.md','suelta #guion');ce.escribe(r+'/fichas/lineas/01-archivo-rojo-lapiz.md','---\norientada_a: "política"\nensayo: "X"\nclip: "X"\n---\nx');ce.escribe(r+'/guiones/ideas/Idea B.md','b')
        self.n=0;self.estado='confirmada';self.orto=[];self.fallas=[]
        def claude(si,pe,es,mo,minutos=30):
            self.n+=1;return dict(afirmaciones=[dict(frase='x',fuentes=[1],estado=self.estado,motivo='m')]) if es is s.E_VERIFICA else G
        s.claude=claude;R=s.a_ortografia
        def orto(p):
            c=s.claude;s.claude=lambda si,pe,es,mo,**k:dict(errores=self.orto)
            try:return R(p)
            finally:s.claude=c
        s.ACCIONES['ortografia']=orto;self.addCleanup(s.ACCIONES.update,ortografia=R)
        def controla(ruta,tipo,autor,estado=None,acepta=False,claude=None):
            t=ce.lee(ruta);a,b=ce.limites(t);f=self.fallas if autor=='agus' else [];x=dict(resultado='decide_agus' if f else 'pasa',huella=ce.huella(t[a:b],tipo),vueltas=[dict(fallas=f)]);ce.anota_estado(estado,tipo,x);return x
        ce.controla=controla;self.sv=s.servidor(0,'k');threading.Thread(target=self.sv.serve_forever,daemon=True).start()
    def tearDown(self):
        self.sv.shutdown();self.sv.server_close();s.tg.listo=self.li;ce.controla=self.c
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
    def test_ideas(self): self.assertEqual([x['idea'] for x in self.pide('ideas')[1]['ideas']],['ideas/Idea A.md','ideas/Idea B.md'])
    def test_afuera(self):
        self.assertEqual(self.pide('guion',idea='../secreto.md')[0],409);self.assertEqual(self.pide('verificar',video='../x')[0],409);self.assertEqual(self.n,0)
    def test_camino_feliz_y_repetir(self):
        c,g=self.pide('guion',idea='ideas/Idea B.md');self.assertEqual(c,200);v=g['video'];self.assertEqual(g['titulo'],'Prueba unodos')
        self.assertTrue(self.pide('guion',idea='ideas/Idea B.md')[1]['repetido']);self.assertEqual(self.n,1)
        self.assertEqual(self.pide('aprobar_guion',video=v)[0],409)
        self.assertTrue(self.pide('control_guion',video=v)[1]['pasa']);self.assertEqual(self.pide('verificar',video=v)[1]['estado'],'verificado');self.pide('verificar',video=v);self.assertEqual(self.n,2)
        self.assertEqual(self.pide('aprobar_guion',video=v)[1]['estado'],'guion_ok');self.assertEqual(self.pide('corregir',video=v,notas='x')[0],409)
    def test_dato_sin_fuente_frena(self):
        self.estado='no_confirmada';v=self.pide('guion',idea='ideas/Idea B.md')[1]['video'];self.pide('control_guion',video=v);r=self.pide('verificar',video=v)[1];self.assertEqual((r['pasa'],r['estado']),(False,'frenado'));self.assertEqual(self.pide('aprobar_guion',video=v)[0],409)
        self.assertEqual(self.pide('corregir',video=v)[1]['estado'],'guion')
    def test_si_cambia_el_texto_no_se_aprueba(self):
        g=self.pide('guion',idea='ideas/Idea B.md')[1];v=g['video'];self.pide('control_guion',video=v);self.pide('verificar',video=v);p=os.path.join(s.RAIZ,g['nota']);ce.escribe(p,ce.lee(p).replace('gravamen','impuesto'));self.assertEqual(self.pide('aprobar_guion',video=v)[0],409)
    def test_fuente_que_falta(self):
        m=G['guion'];G['guion']+=' [7]'
        try:self.assertEqual(self.pide('guion',idea='ideas/Idea B.md')[0],503)
        finally:G['guion']=m
        self.assertEqual(os.listdir(s.VIDEOS),[])
    # ---- Obsidian
    def ruta(self,v): return os.path.join(s.RAIZ,s.estados()[v]['guion'])
    def corre(self):   # lo mismo que hace el flujo de n8n
        o=self.pide('pendientes')[1]['tareas']
        if not o:return None
        t=o[0];v=t.get('video')
        if t['tarea']=='producir':s.guarda(s.CURSO(),{**s.curso(),'clave':''});return 'producir',t
        if t['tarea']=='escribir':v=self.pide('guion',idea=t['idea'])[1]['video']
        if t['tarea']=='aprobar':self.pide('aprobar',video=v)
        if t['tarea']=='corregir':self.pide('corregir',video=v,agus=True)
        while t['tarea']!='avisar':
            self.pide('ortografia',video=v);r=self.pide('control_guion',video=v)[1]
            if r['pasa']:r=self.pide('verificar',video=v)[1]
            if r['pasa']:
                if r['aprobando']:self.pide('aprobar_guion',video=v)
                break
            if not r['reintentar']:break
            self.pide('corregir',video=v)
        return t['tarea'],self.pide('avisar',video=v)[1]
    def anota(self,v,t): r=self.ruta(v);ce.escribe(r,ce.lee(r).replace('## Tus notas\n','## Tus notas\n'+t+'\n'))
    def marca(self,v,k,notas=''):     # lo que hacen los botones del bot
        if notas:self.anota(v,notas)
        self.assertEqual(s.decide(v,'Agus','posponer',pospuesto=True) if k=='posponer' else s.pide(v,k),'')
    def canal(self,v,c): self.assertEqual(s.decide(v,'Agus','poner',canal=c),'')
    def pedir(self): ce.escribe(s.BOVEDA+'/ideas/Idea A.md','algo #guion');return self.corre()
    def test_obsidian_entero(self):
        self.assertIsNone(self.corre());self.assertEqual(self.n,0)
        t,r=self.pedir();v=r['video'];self.assertEqual((t,r['estado']),('escribir','verificado'));n=ce.lee(self.ruta(v));self.assertTrue(n.startswith('---\ntipo: "guion"\n---\n# '),n[:90]);self.assertIn('## Tus notas\n\n\n## Guion',n);self.assertIsNone(self.corre())
        self.assertIn('espera tu respuesta',ce.lee(s.BOVEDA+'/Canal.md'));c=self.n;self.marca(v,'aprobar');self.assertEqual(ce.lee(self.ruta(v)),n);t,r=self.corre();self.assertEqual((t,r['estado']),('aprobar','guion_ok'));self.assertEqual(self.n,c);self.assertEqual(self.corre()[0],'producir');self.assertNotIn('pedido',s.estados()[v]);self.assertEqual(ce.lee(self.ruta(v)),n)
    def test_corregir_con_notas(self):
        v=self.pedir()[1]['video'];self.marca(v,'corregir','más corto');t,r=self.corre();self.assertEqual((t,r['estado']),('corregir','verificado'));e=s.estados()[v];self.assertEqual(e['notas_agus'],['más corto']);self.assertEqual(s.tus_notas(ce.lee(self.ruta(v))),'');self.assertIn('## Tus notas',ce.lee(self.ruta(v)));self.assertNotIn('pedido',e);self.assertIsNone(self.corre())
    def test_cambia_despues_de_aprobar(self):
        v=self.pedir()[1]['video'];self.marca(v,'aprobar');r=self.ruta(v);ce.escribe(r,ce.lee(r).replace('gravamen','impuesto'));t,x=self.corre();self.assertEqual((t,x['estado']),('avisar','verificado'));self.assertIn('El texto cambió',x['mensaje']);self.assertIsNone(self.corre())
    def test_saca_las_casillas_viejas(self):
        v=self.pedir()[1]['video'];r=self.ruta(v);t=s.sin_cabecera(ce.lee(r)).replace('## Tus notas\n\n\n','');ce.escribe(r,'---\nestado: x\ntags: [y]\naprobar: false\ncanal: "Principal"\nposponer: false\n---\n'+t.replace('## Guion','## Tus notas\n\n\n## Guion'));s.pon_cabecera(r);self.assertEqual(ce.lee(r),'---\ntags: [y]\ntipo: "guion"\n---\n'+t.replace('## Guion','## Tus notas\n\n\n## Guion'));self.anota(v,'ojo');x=ce.lee(r);s.pon_cabecera(r);self.assertEqual(ce.lee(r),x)
    def test_edita_y_aprueba(self):
        v=self.pedir()[1]['video'];r=self.ruta(v);ce.escribe(r,ce.lee(r).replace('gravamen','impuesto'));self.marca(v,'aprobar');c=self.n;t,x=self.corre();self.assertEqual(x['estado'],'guion_ok');self.assertEqual(self.n,c+1);self.assertIn('impuesto',ce.lee(r));self.assertEqual(s.estados()[v]['autor'],'agus')
    def test_edita_con_dato_malo_no_lo_reescribe(self):
        v=self.pedir()[1]['video'];r=self.ruta(v);ce.escribe(r,ce.lee(r).replace('gravamen','impuesto'));self.marca(v,'aprobar');self.estado='no_confirmada';t,x=self.corre();self.assertEqual(x['estado'],'frenado');self.assertIn('impuesto',ce.lee(r));self.assertIsNone(self.corre())
    def test_sin_fuente_avisa_sin_gastar_mas(self):
        self.estado='no_confirmada';t,r=self.pedir();self.assertEqual((r['estado'],self.n),('frenado',2));self.assertNotIn('correcciones',s.estados()[r['video']]);self.assertIsNone(self.corre())
    def test_en_espera_no_se_toca(self):
        v=self.pedir()[1]['video'];p=s.VIDEOS+'/'+v+'/estado.json';e=json.loads(ce.lee(p));e['espera']='x';s.guarda(p,e);self.marca(v,'aprobar');self.assertIsNone(self.corre())
    def test_una_por_vez_y_falla(self):
        ce.escribe(s.BOVEDA+'/ideas/Idea A.md','a #guion');ce.escribe(s.BOVEDA+'/ideas/Idea B.md','b #guión');self.assertEqual(self.pide('pendientes')[1]['tareas'][0]['idea'],'ideas/Idea A.md');self.assertEqual(self.pide('pendientes')[1]['tareas'],[])
        self.pide('fallo',motivo='sin cupo');self.assertIn('sin cupo',ce.lee(s.BOVEDA+'/Canal.md'));self.assertEqual(self.pide('pendientes')[1]['tareas'][0]['idea'],'ideas/Idea B.md')
    # ---- canales, casillas y carpetas
    def viejo(self,r): os.utime(r,(1,1))
    def test_nota_suelta_no_cuenta(self):
        self.assertIsNone(self.corre());self.assertEqual(ce.lee(s.BOVEDA+'/Idea suelta.md'),'suelta #guion');self.assertNotIn('suelta',ce.lee(s.BOVEDA+'/Canal.md').split('## Guiones')[1]);self.assertEqual(self.pide('guion',idea='Idea suelta.md')[0],409)
        os.rename(s.BOVEDA+'/Idea suelta.md',s.BOVEDA+'/ideas/Idea suelta.md');self.assertEqual(self.corre()[0],'escribir')
    def test_guion_fuera_de_su_carpeta(self):
        v=self.pedir()[1]['video'];r=self.ruta(v);self.marca(v,'aprobar');os.rename(r,s.BOVEDA+'/x.md');self.assertIsNone(self.corre());self.assertIn('Fuera de su carpeta',ce.lee(s.BOVEDA+'/Canal.md'));os.rename(s.BOVEDA+'/x.md',r);self.assertEqual(self.corre()[0],'aprobar')
    def test_la_idea_no_se_toca(self):
        r=s.BOVEDA+'/ideas/Idea A.md';t='---\ntags: [x]\n---\nmi texto\n';ce.escribe(r,t);self.viejo(r);self.assertIsNone(self.corre());s.anota_idea('ideas/Idea A.md',pedida=True);self.assertEqual(self.corre()[0],'escribir');self.assertEqual(ce.lee(r),t);self.assertEqual(self.guias[0],'01-archivo-rojo-lapiz')
    def test_posponer_una_idea_gana(self):
        ce.escribe(s.BOVEDA+'/ideas/Idea A.md','algo #guion');s.anota_idea('ideas/Idea A.md',pedida=True,pospuesta=True);self.assertIsNone(self.corre());self.assertEqual(self.n,0);self.assertIn('## Pospuestos\n- [[Idea A]]',ce.lee(s.BOVEDA+'/Canal.md'))
    def test_posponer_un_guion(self):
        v=self.pedir()[1]['video'];self.marca(v,'aprobar');self.marca(v,'posponer');self.assertIsNone(self.corre());s.decide(v,'Agus','retomar',pospuesto=False);self.assertEqual(self.corre()[1]['estado'],'guion_ok')
    def test_canal_sin_guia(self):
        r=s.BOVEDA+'/ideas/Idea A.md'
        for c in('proceres','Inventado'):
            ce.escribe(r,f'---\ncanal: {c}\n---\nalgo #guion');self.assertIsNone(self.corre());self.assertIn('no tiene guía',ce.lee(s.BOVEDA+'/Canal.md'));self.assertEqual(self.pide('guion',idea='ideas/Idea A.md')[0],409)
        self.assertEqual(self.n,0);ce.escribe(s.RAIZ+'/fichas/lineas/02-x.md','x');ce.escribe(s.BOVEDA+'/Canales.md','- Principal: 01-archivo-rojo-lapiz\n- Próceres: 02-x\n');ce.escribe(r,'---\ncanal: proceres\n---\nalgo #guion')
        v=self.corre()[1]['video'];self.assertEqual(self.guias,['02-x']);self.assertEqual(s.estados()[v]['canal'],'Próceres')
        self.marca(v,'corregir','más corto');self.corre();self.assertEqual(self.guias[-1],'02-x');self.assertEqual(s.estados()[v]['canal'],'Próceres')
    # ---- guía, voz, escenas y Telegram
    def otra_guia(self): ce.escribe(s.RAIZ+'/fichas/lineas/02-x.md','x');ce.escribe(s.BOVEDA+'/Canales.md','- Principal: 01-archivo-rojo-lapiz\n- Otro: 02-x\n')
    def test_cambia_el_canal_despues_de_escrito(self):
        v=self.pedir()[1]['video'];self.otra_guia();self.canal(v,'Otro');self.marca(v,'aprobar');x=self.corre()[1];self.assertEqual(x['estado'],'frenado');self.assertIn('02-x',x['mensaje']);self.assertNotIn('guia',s.estados()[v])
        self.marca(v,'corregir');x=self.corre()[1];self.assertEqual((x['estado'],s.estados()[v]['guia_guion'],self.guias[-1]),('verificado','02-x','02-x'))
    def test_vuelve_al_canal_anterior(self):
        v=self.pedir()[1]['video'];self.otra_guia();self.canal(v,'Otro');self.marca(v,'aprobar');self.corre();self.canal(v,'Principal');self.marca(v,'aprobar');self.assertEqual(self.corre()[1]['estado'],'guion_ok')
    def aprobado(self): v=self.pedir()[1]['video'];self.marca(v,'aprobar');self.corre();return v
    VOZ=dict(dura=6.,escuchar=[],bloques=[dict(n=0,texto='¿Quién paga esto?',desde=0.,hasta=2.,palabras=[['¿Quién',0.,.5],['paga',.5,1.],['esto?',1.,2.]]),dict(n=1,texto='En 1958 se creó un gravamen.',desde=3.,hasta=6.,palabras=[['En',3.,3.2],['1958',3.2,4.],['se',4.,4.2],['creó',4.2,4.6],['un',4.6,4.8],['gravamen.',4.8,6.]])])
    ES=lambda self,**k:dict(dict(bloque=0,empieza='¿Quién paga',tipo='foto',se_ve='un libro',busquedas=[],dibujo='',calco='',en_pantalla='',cita='',color=False),**k)
    def r_esc(self,*e): return dict(objeto='o',linea='l',portada=dict(fondo='f',busquedas=[],palabra_subrayada='paga'),escenas=list(e),musica=dict(epoca_y_lugar='x',sonido_propio='y',tramos=[dict(desde_bloque=0,clima='c',instrumentos='i')],evitar='z'))
    def test_voz_y_escenas(self):
        v=self.aprobado();o=self.pide('pendientes')[1]['tareas'];self.assertEqual((o[0]['tarea'],o[0]['guia']),('producir','01-archivo-rojo-lapiz'));self.nar=0
        def narra(g,d,vivo): self.nar+=1;os.makedirs(d,exist_ok=True);ce.escribe(d+'/voz.json',json.dumps(self.VOZ));open(d+'/voz.mp3','wb').write(b'x');return self.VOZ
        self.assertEqual(self.pide('escenas',video=v)[0],409);n0=s.narra;s.narra=narra;c0=s.claude;s.claude=lambda *a,**k:self.r_esc(self.ES(),self.ES(bloque=1,empieza='En 1958',tipo='documento',cita='(Infoleg, 1958)',en_pantalla='1958'))
        ce.escribe(s.RAIZ+'/fichas/musica.md','m')
        try:
            x=self.pide('voz',video=v)[1];self.assertTrue(x['pasa']);self.pide('voz',video=v);self.assertEqual(self.nar,1);self.assertEqual(s.estados()[v]['estado'],'audio')
            c,x=self.pide('escenas',video=v);self.assertEqual((c,x['estado'],len(x['salidas'])),(200,'escenas',2));self.pide('avisar',video=v)
        finally:s.narra=n0;s.claude=c0
        t=x['titulo'];self.assertIn('0:03',ce.lee(f'{s.BOVEDA}/escenas/Escenas {t}.md'));self.assertTrue(os.path.exists(f'{s.BOVEDA}/escenas/Voz {t}.mp3'));self.assertIn('Voz y escenas listas',self.pide('avisar',video=v)[1]['mensaje']);self.assertEqual(self.pide('pendientes')[1]['tareas'][0]['tarea'],'producir')
        import archivo as A;ab=A.arma,A.planillas,A.resumen;self.na=0
        def arma(*z,**k): self.na+=1;return dict(portada=None,escenas=[dict(archivo=dict(clase='documento',ruta='x'),tipo='documento',desde=0,hasta=3),dict(archivo=None,tipo='foto',desde=3,hasta=6)],faltan=[dict(escena=1,motivo='')])
        A.arma,A.planillas,A.resumen=arma,lambda *z:None,lambda r,x:open(x,'wb').close()
        try:x=self.pide('archivo',video=v)[1];self.pide('archivo',video=v);av=self.pide('avisar',video=v)[1]['mensaje']
        finally:A.arma,A.planillas,A.resumen=ab
        self.assertEqual((x['estado'],self.na),('archivo',1));self.assertEqual(ce.lee(f'{s.BOVEDA}/escenas/Escenas {t}.md').count('Archivo '+t),1);self.assertIn('1 imágenes. Sin imagen: 1',av);self.assertEqual(self.pide('pendientes')[1]['tareas'][0]['tarea'],'producir')
        # control antes del armado: una toma mala se busca de nuevo y a la segunda pasa
        import control as C,armado as R;c0=C.cuentas,C.imagenes,C.final_,R.prepara,s.junta_archivo;self.addCleanup(lambda:[setattr(C,'cuentas',c0[0]),setattr(C,'imagenes',c0[1]),setattr(C,'final_',c0[2]),setattr(R,'prepara',c0[3]),setattr(s,'junta_archivo',c0[4])])
        self.assertEqual(self.pide('render',video=v)[0],409);J=[];R.prepara=lambda *a,**k:{};C.cuentas=lambda *a:([],[]);C.imagenes=lambda *a:[dict(escena=0,regla='',motivo='otra persona')]*(0 if J else 1);s.junta_archivo=lambda e,propio=False:J.append(1)
        s.guarda(s.AVANCE(v),dict(hecho={'0':dict(clase='filmacion',id='ia:x',tramo=[1,3]),'1':None}));r=self.pide('control',video=v);self.assertEqual((r[0],r[1]['pasa'],len(J)),(200,True,1),r);self.pide('control',video=v);self.assertEqual(len(J),1);a=json.loads(ce.lee(s.AVANCE(v)));self.assertEqual((a['hecho'],a['malas']),({},{'0':['film:["ia:x", 1, 3]']}))
        r0=s.rinde;self.nr=0;T,M,D=self.bot()
        def rinde(c,mira,vivo,ocupada):
            self.nr+=1;os.makedirs(c+'/render',exist_ok=True)
            for f in('video','video-celular'):open(f'{c}/render/{f}.mp4','wb').write(b'x')
            return dict(dura=9.,tomas=3)
        s.rinde=rinde;T.manda=lambda t,b=None,audio=None,responde=False,a=None,video=None:M.append((t,video or audio,b)) or True
        try:x=self.pide('render',video=v)[1];self.pide('render',video=v);av=self.pide('avisar',video=v)[1]['mensaje'];self.pide('telegram',video=v,mensaje='hola')
        finally:s.rinde=r0
        self.assertEqual((x['estado'],self.nr),('render',1));self.assertIn('sin música',av);self.assertEqual([m for m in M if m[1]],[]);     # sin control final no se manda ningún video
        self.assertEqual(self.pide('pendientes')[1]['tareas'][0]['tarea'],'producir')     # falta la música: se retoma
        m=s.mus;g={k:getattr(m,k) for k in('propone','mezcla','pega','creditos','muestra')};self.addCleanup(lambda:[setattr(m,k,x) for k,x in g.items()]);Z=[];os.makedirs(f'{s.VIDEOS}/{v}/audio',exist_ok=True);open(f'{s.VIDEOS}/{v}/audio/voz.mp3','wb').close()
        m.propone=lambda f,vz,us,n:Z.append((us,n)) or [dict(temas=['Uno',None])];m.pega=lambda a,b,c:open(c,'wb').write(b'm');m.creditos=lambda o:['cr '+o['temas'][0]];m.muestra=lambda vz:(0,20)
        def mezcla(w,vz,f,o,sale,*z):
            if o.get('propia'): Z.append('propia'); raise ValueError('faltan las muestras')     # si la propia no sale, va la de repuesto
            Z.append(o['temas'][0]);open(sale,'wb').close();return ['Sello']
        m.mezcla=mezcla;x=json.loads(ce.lee(f'{s.VIDEOS}/{v}/escenas.json'));x['musica']=dict(tramos=[dict(desde_bloque=0,clima='c',instrumentos='i',animos=['Somber'],timbres=['Piano'],pulso='lento',nivel='normal')]);ce.escribe(f'{s.VIDEOS}/{v}/escenas.json',json.dumps(x));self.assertEqual(self.pide('mezcla',video=v)[0],409);M.clear();r=self.pide('musica',video=v);self.assertEqual(r[0],200,r);self.pide('musica',video=v);self.assertEqual((Z,M),([(set(),1)],[]));o=s.musica_de(v)['opciones'];self.assertEqual((o[0]['propia'],o[0]['receta'],o[1]['temas']),(v,'espera',['Uno',None]))     # la elige sola: primero la propia, después la de repuesto, sin mandar nada
        r=self.pide('mezcla',video=v);self.assertEqual(r[0],200,r);self.pide('mezcla',video=v);self.assertEqual(Z[1:],['propia','Uno']);self.assertIn('cr Uno',ce.lee(f'{s.VIDEOS}/{v}/post.md'));s.guarda(s.CURSO(),{**s.curso(),'clave':''});self.assertEqual(self.pide('pendientes')[1]['tareas'][0]['tarea'],'producir');C.final_=lambda *a:['el volumen está mal'];r=self.pide('control',video=v)[1];self.assertEqual((r['pasa'],r['estado']),(False,'control'))
        self.pide('telegram',video=v,mensaje=self.pide('avisar',video=v)[1]['mensaje']);self.assertEqual([m for m in M if m[1]],[]);self.assertIn('no pasó el control',M[-1][0]);self.assertEqual(self.pide('pendientes')[1]['tareas'],[]);self.assertIn('no',s.tg_boton('rehacer:'+s.corto(v)+':','9','Otra').lower()+'no')
        open(f'{s.VIDEOS}/{v}/render/video-musica-celular.mp4','wb').close();s.tg_boton('igual:'+s.corto(v)+':',T.gente()[0][0],'Agus');self.assertTrue(M[-1][1].endswith('video-musica-celular.mp4'));self.assertEqual(s.estados()[v]['estado'],'render');self.assertEqual(self.pide('pendientes')[1]['tareas'],[]);n0=ce.lee(self.ruta(v));self.assertIn('con música',self.pide('avisar',video=v)[1]['mensaje']);self.assertEqual(ce.lee(self.ruta(v)),n0)     # la nota ya no se toca
        self.assertEqual(s.estados()[v]['musica']['temas'],['Uno'])
    def armado(self):     # un video con todo hecho, esperando el control de las imágenes
        import archivo as A,control as C,armado as R
        v='2026-12-29-v';h=s.huella('x');ce.escribe(s.BOVEDA+'/guiones/V.md','## Guion\nx\n');ce.escribe(self.ruta2(v,'guion.md'),'x\n');foto=lambda n:dict(clase='foto',id=n,ruta=n+'.jpg',titulo=n,autor='a',origen='o',enlace='e',fecha='2000',licencia='CC0')
        es=[dict(archivo=foto(f'f{i}'),tipo='foto',desde=i*4.,hasta=i*4.+4,se_ve='s',idea='i',dibujo='',calco='',cita='',en_pantalla='') for i in range(15)]
        s.guarda(self.ruta2(v,'estado.json'),dict(video=v,estado='archivo',idea='i',guion='guiones/guiones/V.md',guia='01-archivo-rojo-lapiz',canal='Principal',huella_aprobada=h,voz=dict(huella=h,dura=60.),escenas=dict(huella=h),archivo=dict(huella=h,con=15,faltan=0)))
        s.guarda(self.ruta2(v,'archivo.json'),dict(portada=None,escenas=es,faltan=[]));s.guarda(self.ruta2(v,'escenas.json'),dict(escenas=[]));s.guarda(s.AVANCE(v),dict(hecho={str(i):es[i]['archivo'] for i in range(15)}))
        g=[(C,'imagenes'),(R,'prepara'),(s,'junta_archivo'),(A,'planillas'),(s,'ficha_nuevas')]
        for o,n in g: self.addCleanup(setattr,o,n,getattr(o,n))
        R.prepara=lambda *a,**k:{};A.planillas=lambda *a:None;s.ficha_nuevas=lambda:None;return v,h,C
    ruta2=lambda self,v,n:f'{s.VIDEOS}/{v}/{n}'
    def test_control_resuelve_solo(self):     # tres búsquedas en internet, el archivo propio, dos más, y lo que siga mal se llena solo: no espera ni pregunta (Agus, 29/12/2026)
        v,h,C=self.armado();J=[];s.junta_archivo=lambda e,propio=False:J.append(propio);C.imagenes=lambda *a:[dict(escena=4,regla='',motivo='otro país')]
        r=self.pide('control',video=v);self.assertEqual((r[0],r[1]['pasa'],J),(200,True,[False,False,True,False,False]),r);x=json.loads(ce.lee(self.ruta2(v,'archivo.json')))['escenas'][4];self.assertEqual((x['archivo'],x['tipo']),(None,'dibujo'));self.assertIsNone(json.loads(ce.lee(s.AVANCE(v)))['hecho']['4']);self.assertNotIn('nota_imagenes',s.estados()[v])
        v,h,C=self.armado();C.imagenes=lambda *a:[dict(escena=k,regla='',motivo='m') for k in (2,6,10)];r=self.pide('control',video=v)[1];e=s.estados()[v];self.assertEqual((r['pasa'],e['estado']),(True,'archivo'));self.assertIn('20% del tiempo',e['nota_imagenes']) if 'nota_imagenes' in e else None
        v,h,C=self.armado();C.imagenes=lambda *a:[dict(escena=k,regla='',motivo='m') for k in range(2,12)];self.assertEqual(self.pide('control',video=v)[1]['estado'],'control')     # sin imágenes para casi nada: ahí sí avisa
    def test_arregla_la_misma(self):     # «no se lee» en una cita la agranda, «se corta» en un dibujo lo rehace; ninguna de las dos busca otra imagen (Agus, 29/12/2026)
        v,h,C=self.armado();p=self.ruta2(v,'archivo.json');a=json.loads(ce.lee(p));a['escenas'][2]['archivo']=dict(clase='documento',ruta='d');a['escenas'][5].update(archivo=None,tipo='dibujo');s.guarda(p,a)
        self.assertEqual(s.mismas(v,[dict(escena=2,texto='el recorte es muy chico, que se pueda leer'),dict(escena=5,texto='el dibujo se corta al medio'),dict(escena=2,texto='esa cita es de otra ley'),dict(escena=3,texto='no se lee')]),[2,5])
    def test_personaje_ficticio(self):     # siempre lleva su silueta: si no salió, se prueba con otra imagen dos veces
        v,h,C=self.armado();J=[];s.junta_archivo=lambda e,propio=False:J.append(1);C.imagenes=lambda *a:[];p=self.ruta2(v,'archivo.json');a=json.loads(ce.lee(p));a['escenas'][3]['ficticio']='Martín Fierro';s.guarda(p,a)
        self.assertEqual((self.pide('control',video=v)[1]['pasa'],len(J)),(True,2));self.assertEqual(C.sin_silueta(a,dict(calcos={'3':[0,0,9,9]})),[])
    def test_video_aprobar_y_rehacer(self):
        v,h,C=self.armado();T,M,D=self.bot();T.manda=lambda t,b=None,audio=None,responde=False,a=None,video=None:M.append((t,video or audio,b)) or True;yo=T.gente()[0][0];self.assertIn('ningún video',s.tg_texto('0:17 no es argentino',yo,'Agus'))
        def listo(): e=s.estados()[v];e.update(estado='render',render=dict(huella=h,dura=60.),musica=dict(huella=h,fecha='f1'),control=dict(huella=h),control_final=dict(huella=h,mal=[]),archivo=dict(huella=h,con=15,faltan=0));s.guarda(self.ruta2(v,'estado.json'),e);return s.version_video(e)
        k=listo();os.makedirs(self.ruta2(v,'render'));open(self.ruta2(v,'render/video-celular.mp4'),'wb').close();s.manda_ficha(v,yo);self.assertEqual([b[0] for b in M[-1][2]],['Aprobar el video','Cambiar una escena'])
        self.assertIsNone(s.tg_texto('0:17 ese hospital no es argentino\n1:59 nada',yo,'Agus'));self.assertIn('No encontré: 1:59',M[-1][0]);self.assertEqual([x['escena'] for x in s.estados()[v]['cambios']],[4]);c=s.corto(v)
        self.assertIn('Agus',s.tg_boton(f'videook:{c}:{k}','otro','Otra'));self.assertIn('versión anterior',s.tg_boton(f'videook:{c}:zzz',yo,'Agus'));self.assertIn('1 escena',s.tg_boton(f'videorehacer:{c}:{k}',yo,'Agus'))
        a=json.loads(ce.lee(s.AVANCE(v)));e=s.estados()[v];self.assertEqual((a['pedidos'],'4' in a['hecho'],len(a['hecho']),a['malas'],e['solo'],e['estado']),({'4':'ese hospital no es argentino'},False,14,{'4':['f4']},[4],'escenas'));self.assertNotIn('render',e)
        e.update(estado='archivo',archivo=dict(huella=h,con=15,faltan=0));s.guarda(self.ruta2(v,'estado.json'),e);C.imagenes=lambda *a:[dict(escena=7,regla='',motivo='x')];s.junta_archivo=lambda e,propio=False:self.fail('tocó otra escena');r=self.pide('control',video=v);self.assertTrue(r[1].get('pasa'),r);self.assertNotIn('solo',s.estados()[v])
        k=listo();self.assertIn('aprobado',s.tg_boton(f'videook:{c}:{k}',yo,'Agus'));self.assertEqual(self.pide('pendientes')[1]['tareas'],[dict(tarea='post',video=v)])
        P=['Son 99 pesos.','¿Quién paga?'];s.claude=lambda *a,**q:dict(post=P.pop(0));r=self.pide('post',video=v);self.assertEqual(r[0],200,r);self.assertEqual(s.estados()[v]['post']['texto'],'¿Quién paga?');self.assertIn('## Texto\n¿Quién paga?',ce.lee(self.ruta2(v,'post.md')))     # la cifra que no está en el guion no pasa
        self.pide('telegram',video=v,mensaje=self.pide('avisar',video=v)[1]['mensaje']);self.assertIn('¿Quién paga?',M[-1][0]);self.assertEqual(self.pide('pendientes')[1]['tareas'],[]);b=M[-1][2];self.assertEqual([x[0] for x in b],['Aprobar el texto','Escribir otro']);self.assertIn('Agus',s.tg_boton(b[0][1],'otro','Otra'));self.assertIn('Texto aprobado',s.tg_boton(b[0][1],yo,'Agus'));self.assertTrue(s.estados()[v]['post']['aprobado']);self.assertIn('ya está aprobado',s.tg_boton(b[0][1],yo,'Agus'));self.assertIn('anterior',s.tg_boton(f'postok:{c}:zzz',yo,'Agus'));s.tg_boton(b[1][1],yo,'Agus');self.assertEqual(self.pide('pendientes')[1]['tareas'][0]['tarea'],'post')
    def test_copia(self):
        import zipfile
        self.assertTrue(s.va_en_copia('voz/a.wav',9)and s.va_en_copia('.git/objects/pack/x.pack',9e8));[self.assertFalse(s.va_en_copia(x,9),x) for x in('herramientas/servicio/clave.txt','.env','a/x.pem','videos/v/render/a.jpg','videos/v/video.mp4','herramientas/hermes/a.txt','videos/v/audio/voz.wav')]
        s.COPIAS=self.d.name+'-copias';self.addCleanup(setattr,s,'COPIAS','');self.addCleanup(__import__('shutil').rmtree,s.COPIAS,True);os.makedirs(s.COPIAS)
        for i in range(1,8): open(f'{s.COPIAS}/canal-2020-01-0{i}.zip','wb').close();os.utime(f'{s.COPIAS}/canal-2020-01-0{i}.zip',(1,1))
        open(s.COPIAS+'/mio.txt','w').close();self.assertEqual(self.pide('pendientes')[1]['tareas'],[dict(tarea='copia')]);r=self.pide('copia');self.assertEqual(r[0],200,r);fs=sorted(os.listdir(s.COPIAS));self.assertEqual((len(fs),fs[-1],r[1]['salteados']),(6,'mio.txt',[]))
        with zipfile.ZipFile(f"{s.COPIAS}/{r[1]['copia']}") as z:self.assertIn('guiones/ideas/Idea A.md',z.namelist())
        self.assertEqual(self.pide('pendientes')[1]['tareas'],[])
    def test_voz_espera_memoria(self):     # la placa sin memoria es pasajero: espera y repite la misma toma
        import voz;R=voz.subprocess.run,voz.time.sleep;n=[];d=self.d.name+'/x.wav'
        def run(a,**k):
            n.append(1)
            if len(n)>2:open(a[a.index('--out')+1],'wb').close()
            return type('r',(),dict(returncode=int(len(n)<3),stderr='vk::Device::allocateMemory: ErrorOutOfDeviceMemory',stdout=''))
        voz.subprocess.run,voz.time.sleep=run,lambda x:None
        try:voz.dice('hola',d,1);self.assertEqual((len(n),os.path.exists(d)),(3,True))
        finally:voz.subprocess.run,voz.time.sleep=R
    def test_voz_que_no_sabe_leer_frena(self):
        v=self.aprobado();n0=s.narra;s.narra=lambda *a:(_ for _ in ()).throw(ValueError('no sé cómo se lee 1224/58'))
        try:x=self.pide('voz',video=v)[1]
        finally:s.narra=n0
        self.assertEqual((x['pasa'],x['estado']),(False,'frenado'));self.pide('avisar',video=v);self.marca(v,'aprobar');self.assertEqual(self.corre()[1]['estado'],'guion_ok')
    def test_escenas_que_no_respetan(self):
        import escenas as E
        o,mal=E.ata(self.r_esc(self.ES(en_pantalla='1999',cita='(Yo, 2000)'),self.ES(bloque=1,empieza='no está'),self.ES(bloque=1,empieza='un gravamen'),self.ES(bloque=7)),self.VOZ);self.assertEqual(len(mal),3,mal);self.assertEqual([x['desde'] for x in o],[0.,3.,4.6]);self.assertRaises(ValueError,E.arma,self.VOZ,'t','g',lambda *a:self.r_esc(self.ES()))
    def test_escenas_con_cita_inventada(self):
        import escenas as E
        f='1. Decreto 1224/58. Infoleg, 1958.';r=lambda c:self.r_esc(self.ES(),self.ES(bloque=1,empieza='En 1958',tipo='documento',cita=c))
        self.assertEqual(E.ata(r('(Infoleg, 1958)'),self.VOZ,fuentes=f)[1],[]);self.assertIn('no está en las fuentes',E.ata(r('(Clarín, 1958)'),self.VOZ,fuentes=f)[1][0]);self.assertIn('no está en las fuentes',E.ata(r('(Infoleg, 1999)'),self.VOZ,fuentes=f)[1][0]);self.assertRaises(ValueError,E.arma,self.VOZ,'t','g',lambda *a:r('(Clarín, 1958)'),fuentes=f)
    def test_escenas_con_signo_suelto(self):
        import escenas as E
        v=dict(dura=4.,escuchar=[],bloques=[dict(n=0,texto='Entró un 35 % menos.',desde=0.,hasta=4.,palabras=[['Entró',0.,1.],['un',1.,1.5],['35',1.5,2.],['%',2.,3.],['menos.',3.,4.]])])
        o,mal=E.ata(self.r_esc(self.ES(empieza='Entró'),self.ES(empieza='un 35 % menos')),v);self.assertEqual((mal,o[1]['desde']),([],1.))
    def test_jugando_espera(self):
        self.aprobado();j=s.jugando;s.jugando=lambda:True
        try:self.assertIsNone(self.corre())
        finally:s.jugando=j
    def bot(self):
        T=s.tg;g={k:getattr(T,k) for k in('listo','manda','anota','datos','api')};M=[];D=dict(chat=5)
        self.addCleanup(lambda:[setattr(T,k,x) for k,x in g.items()]);T.listo=lambda:True;T.manda=lambda t,b=None,audio=None,responde=False,a=None:M.append((a or 5,t,b)) or True;T.anota=lambda **p:D.update(p);T.datos=lambda:D;return T,M,D
    def test_telegram(self):
        T,M,D=self.bot();v=self.pedir()[1]['video'];self.pide('telegram',video=v,mensaje='hola');self.assertNotIn('¿Quién paga esto?',M[-1][1]);b=M[-1][2];self.assertEqual([x[0] for x in b],['Aprobar','Corregir con mis notas','Dejar para después','Cambiar canal']);self.assertTrue(all(len(x[1].encode())<=64 for x in b))
        n=len(M);self.pide('telegram',mensaje='se cortó');self.pide('telegram',mensaje='se cortó');self.assertEqual(len(M),n+1)
        self.assertIsNone(s.tg_texto('estado',5,'Agus'));self.assertIn('espera tu respuesta',M[-1][1]);self.assertIn('Idea: Idea B',[x[0] for x in M[-1][2]]);s.tg_boton(M[-1][2][0][1],5,'Agus');self.assertEqual(M[-1][2],b)
        self.assertIn('No hay nada escrito',s.tg_boton(b[1][1],5,'Agus'));self.assertIsNone(self.corre());self.anota(v,'más corto\ny seco');self.assertIn('corrijo',s.tg_boton(b[1][1],5,'Agus'));self.assertEqual(self.corre()[0],'corregir');self.assertEqual(s.estados()[v]['notas_agus'],['más corto\ny seco']);self.assertIn('estado',s.tg_texto('hola',5,'Agus'))
        r=self.ruta(v);t=ce.lee(r);ce.escribe(r,t.replace('gravamen','impuesto'));self.assertIsNone(s.tg_boton(b[0][1],5,'Agus'));self.assertIn('cambió',M[-1][1]);self.assertNotIn('pedido',s.estados()[v]);ce.escribe(r,t);self.assertIn('Anotado',s.tg_boton(b[0][1],5,'Agus'));self.assertEqual(self.corre()[1]['estado'],'guion_ok');self.assertIn('ya está aprobado',s.tg_boton(b[0][1],5,'Agus'))
    def test_telegram_ideas_y_canal(self):
        T,M,D=self.bot();D['otros']=[dict(chat=7,nombre='Eva')];s.manda_idea('ideas/Idea B.md',7);b=dict(M[-1][2]);self.assertEqual(list(b),['Escribir guion','Dejar para después','Cambiar canal'])
        self.assertIn('para después',s.tg_boton(b['Dejar para después'],7,'Eva'));self.assertIn('Eva dejó',M[-1][1]);s.tg_boton('ver:'+b['Escribir guion'].split(':')[1]+':',7,'Eva');self.assertEqual([x[0] for x in M[-1][2]],['Retomar']);s.tg_boton(M[-1][2][0][1],7,'Eva')
        s.tg_boton(b['Cambiar canal'],7,'Eva');op=dict(M[-1][2]);self.assertTrue(all(len(x.encode())<=64 for x in op.values()));s.tg_boton(op['Próceres (sin guía)'],7,'Eva');self.assertIn('Canal: Próceres',M[-1][1]);self.assertIn('no tiene guía',s.tg_boton(b['Escribir guion'],7,'Eva'));self.assertIsNone(self.corre());s.tg_boton(op['Principal'],7,'Eva')
        self.assertIn('Anotado',s.tg_boton(b['Escribir guion'],7,'Eva'));self.assertIn('ya está pedido',s.tg_boton(b['Escribir guion'],5,'Agus'));self.assertEqual(self.corre()[0],'escribir');self.assertIn('ya tiene guion',s.tg_boton(b['Escribir guion'],5,'Agus'));self.assertIsNone(self.corre())
        v=next(iter(s.estados()));self.otra_guia();s.tg_boton(f'poner:{s.corto(v)}:{s.corto("Otro")}',5,'Agus');self.assertEqual(M[-1][2][0][0],'Adaptarlo al canal');s.tg_boton(M[-1][2][0][1],5,'Agus');self.assertEqual(self.corre()[0],'corregir');self.assertEqual(self.guias[-1],'02-x')
    def test_telegram_ocupado_y_largo(self):
        T,M,D=self.bot();v=self.pedir()[1]['video'];s.guarda(s.CURSO(),{**s.curso(),'clave':v+':x'});self.assertEqual(s.pide(v,'aprobar'),s.OCUPADO);self.assertNotIn('pedido',s.estados()[v])
        x=s.partes('\n\n'.join(['a'*900]*9)+'\n\n'+'b'*8000);self.assertTrue(all(len(y)<=3900 for y in x));self.assertEqual(sum(y.count('b') for y in x),8000)
    def test_telegram_dos_personas(self):
        T,M,D=self.bot();D['otros']=[dict(chat=7,nombre='Eva')];v=self.pedir()[1]['video'];self.pide('telegram',video=v,mensaje='hola');self.assertEqual([x[0] for x in M],[5,7]);b=M[-1][2];self.assertEqual(b[0][0],'Aprobar')
        n=len(M);self.pide('telegram',mensaje='falla');self.assertEqual([x[0] for x in M[n:]],[5])
        self.assertIn('Escribí «estado»',s.tg_texto('cualquier cosa',5,'Agus'));self.assertIsNone(s.tg_texto('estado',7,'Eva'))
        self.assertIn('Anotado',s.tg_boton(b[0][1],7,'Eva'));self.assertEqual(M[-1][:2][0],5);self.assertIn('Eva aprobó',M[-1][1]);self.assertEqual([(x['quien'],x['que']) for x in s.estados()[v]['decisiones']],[('Eva','aprobar')])
        self.assertEqual(self.corre()[1]['estado'],'guion_ok');h=b[0][1].split(':',1)[1];self.assertIn('solo Agus',s.tg_boton(s.SIN_FUENTE+':'+h,7,'Eva'))
        self.assertNotIn('número',s.tg_texto('sumar',7,'Eva'));self.assertIn('ya no recibe',s.tg_texto('sacar eva',5,'Agus'));self.assertEqual(D['otros'],[])
    def test_telegram_novedades(self):
        T,M,D=self.bot();D['otros']=[dict(chat=7,nombre='Eva')];b=s.BOVEDA;q=s.ASENTADA;self.addCleanup(lambda:setattr(s,'ASENTADA',q));s.ASENTADA=0
        s.novedades();s.novedades();self.assertEqual(M,[]);v=self.pedir()[1]['video'];s.novedades();self.assertEqual([x for x in M if 'Recibí' in x[1]],[])
        ce.escribe(b+'/ideas/Vacía.md','---\nguion: false\n---\n');ce.escribe(b+'/ideas/Nueva.sync-conflict-2.md','x');s.novedades();self.assertEqual(M,[])
        ce.escribe(b+'/ideas/Nueva.md','texto');s.ASENTADA=60;s.novedades();self.assertEqual(M,[]);s.ASENTADA=0;s.novedades();self.assertEqual([x[0] for x in M],[5,7]);self.assertIn('«Nueva»',M[0][1]);self.assertEqual(M[0][2][0][0],'Escribir guion');s.novedades()
        os.replace(b+'/ideas/Nueva.md',b+'/guiones/Nueva.md');s.novedades();self.assertEqual(len(M),2)
        ce.escribe(b+'/ideas/Pedida.md','texto');s.novedades();self.assertIn('Pedida',M[-1][1]);ce.escribe(b+'/guiones/A mano.md','hola');s.novedades();self.assertIn('guion nuevo: «A mano»',M[-1][1]);self.assertEqual(len(M),6)
    def test_telegram_alta(self):
        T,M,D=self.bot();U=[];T.api=lambda m,**p:[U.pop(0)] if m=='getUpdates' and U else [];L=[]
        def llega(i,t): U.append(dict(update_id=1,message=dict(chat=dict(id=i,type='private'),**{'from':dict(id=i,first_name='Eva')},text=t)));T.una_vuelta(lambda *a:'b',lambda t,c,n:L.append((t,c,n)))
        llega(9,'estado');llega(9,'123456');self.assertEqual((M,L,len(T.gente())),([],[],1))
        c=re.search(r'\d{6}',s.tg_texto('sumar',5,'Agus'))[0];llega(9,'000000' if c!='000000' else '111111');self.assertEqual(len(T.gente()),1);llega(9,c);self.assertEqual(T.gente(),[(5,'Agus'),(9,'Eva')]);llega(9,'estado');self.assertEqual(L,[('estado',9,'Eva')]);llega(8,c);self.assertEqual(len(T.gente()),2)
        c=T.invita()
        for _ in range(5):llega(8,'000000' if c!='000000' else '111111')
        llega(8,c);self.assertEqual(len(T.gente()),2)
    # ---- ortografía
    def test_ortografia_chica(self):
        o=s.ort;T='Lo dejo por escrito. Había escrito que a le debían 18 millones. Preguntarle quien empujó. Dijo "a mi me ha derrotado" [8].'
        q=lambda a,b:dict(frase=a,correccion=b,motivo='')
        t,si,no=o.aplica(T,[q('Lo dejo por escrito','Lo dejó por escrito'),q('que a le debían','que le debían'),q('Preguntarle quien empujó','Preguntarle quién empujó'),q('a mi me ha','a mí me ha'),q('debían 18 millones','debían 19 millones'),q('Había escrito','Había denunciado')])
        self.assertEqual(t,'Lo dejó por escrito. Había escrito que le debían 18 millones. Preguntarle quién empujó. Dijo "a mi me ha derrotado" [8].');self.assertEqual((len(si),len(no)),(3,3))
    def test_ortografia_en_el_camino(self):
        self.orto=[dict(frase='un gravamen',correccion='un gravámen',motivo='x')];r=self.pedir()[1];v=r['video'];e=s.estados()[v]
        self.assertIn('gravámen',s.texto_guion(e));self.assertEqual((e['autor'],e['estado']),('sistema','verificado'));self.assertIn('Ortografía corregida: 1',r['mensaje'])
    def test_lo_de_agus_se_avisa(self):
        T,M,D=self.bot();v=self.pedir()[1]['video'];r=self.ruta(v);ce.escribe(r,ce.lee(r).replace('gravamen','impuesto'));V=[];c=s.claude
        def cl(si,pe,es,mo,**k):V.append(si);return c(si,pe,es,mo)
        s.claude=cl;self.fallas=[dict(regla=3,frase='¿Quién paga esto?',motivo='corta',reescritura='¿Quién termina pagando esto?'),dict(regla=1,frase='En 1958 se creó',motivo='x',reescritura='En 1960 se creó')]
        self.marca(v,'aprobar');n=ce.lee(r);x=self.corre()[1];self.assertEqual(x['estado'],'verificado');self.assertIn('lo escribió o editó Agus',V[-1]);self.assertEqual(ce.lee(r),n);self.assertIn('Para mirar: 2',x['mensaje'])     # aunque ya había aprobado, primero avisa, y no toca la nota
        self.pide('telegram',video=v,mensaje=x['mensaje']);t,b=M[-1][1],dict(M[-1][2]);self.assertEqual(list(b)[:3],['Aprobar como está','Cambiar con IA','Editar en Obsidian']);self.assertIn('La IA pondría: «¿Quién termina pagando esto?»',t);self.assertIn('a mano',t);self.assertTrue(all(len(y.encode())<=64 for y in b.values()));self.assertIsNone(self.corre())
        s.tg_boton(b['Editar en Obsidian'],5,'Agus');ya=M[-1][2][0][1];self.assertIn('no me llegó',s.tg_boton(ya,5,'Agus'))
        k=self.n;self.assertIn('puse esos cambios',s.tg_boton(b['Cambiar con IA'],5,'Agus'));self.assertIn('termina pagando',ce.lee(r));self.assertIn('En 1958',ce.lee(r));x=self.corre()[1];self.assertEqual((x['estado'],self.n),('verificado',k+1));self.assertNotIn('Para mirar',x['mensaje'])
        ce.escribe(r,ce.lee(r).replace('impuesto','tributo'));self.fallas=[dict(regla=3,frase='un tributo',motivo='y',reescritura='una tasa')];self.assertIn('Me llegó tu versión',s.tg_boton(ya,5,'Agus'));x=self.corre()[1];self.assertIn('Para mirar: 1',x['mensaje'])
        self.pide('telegram',video=v,mensaje=x['mensaje']);self.assertIn('Anotado',s.tg_boton(dict(M[-1][2])['Aprobar como está'],5,'Agus'));self.assertEqual(self.corre()[1]['estado'],'guion_ok');self.assertIn('un tributo',ce.lee(r))
    # ---- fuentes
    def test_aprobar_sin_fuente(self):
        T,M,D=self.bot();D['otros']=[dict(chat=7,nombre='Eva')];c0=s.claude;self.addCleanup(lambda:None);A=[dict(frase='frase una',fuentes=[1],estado='no_confirmada',motivo='m'),dict(frase='buena',fuentes=[1],estado='confirmada',motivo=''),dict(frase='frase dos',fuentes=[1],estado='no_confirmada',motivo='m')]
        def cl(si,pe,es,mo,minutos=30): self.n+=1;return dict(afirmaciones=json.loads(json.dumps(A))) if es is s.E_VERIFICA else G
        s.claude=cl;r=self.pedir()[1];v=r['video'];self.assertEqual(r['estado'],'frenado');self.pide('telegram',video=v,mensaje=r['mensaje']);t=M[-2][1];self.assertIn('2 frases sin fuente',t);self.assertIn('1. «frase una»\n\n2. «frase dos»',t);self.assertNotIn('buena',t);self.assertNotIn('¿Quién',t);b=dict(M[-2][2]);self.assertEqual(list(b)[0],'Aprobar sin fuente');self.assertNotIn('Aprobar sin fuente',dict(M[-1][2]))
        c=self.n;self.assertIsNone(s.tg_boton(b['Aprobar sin fuente'],5,'Agus'));e=s.estados()[v];self.assertEqual((e['estado'],self.n,[x['frase'] for x in e['aceptadas_sin_fuente']['frases']]),('verificado',c,['frase una','frase dos']));self.assertIsNone(self.corre());self.assertEqual(M[-1][2][0][0],'Aprobar')
        s.tg_boton(M[-1][2][0][1],5,'Agus');x=self.corre()[1];self.assertEqual(x['estado'],'guion_ok');self.assertEqual(self.n,c);self.assertIn('aceptado por vos: 2',x['mensaje'])
    def test_aprobar_comun_sigue_frenando(self):
        self.estado='no_confirmada';v=self.pedir()[1]['video'];self.marca(v,'aprobar');self.assertEqual(self.corre()[1]['estado'],'frenado')
    def test_lo_sabido_no_frena(self):
        self.estado='sabida';self.assertEqual(self.pedir()[1]['estado'],'verificado')
    def test_lista_negra(self):
        self.assertEqual(s.vetadas(),[('Chequeado','chequeado.com')]);self.assertEqual(s.vetada('https://www.chequeado.com/x'),'Chequeado');self.assertIsNone(s.vetada('un dato chequeado en nochequeado.com'))
        ce.escribe(s.BOVEDA+'/Fuentes vetadas.md','- Infoleg\n- [x](https://www.malo.com/a)\n- https://otro.com.ar\n');self.assertEqual([d for _,d in s.vetadas()],['','malo.com','otro.com.ar']);ce.escribe(s.BOVEDA+'/ideas/Idea A.md','algo #guion')
        self.assertEqual(self.pide('guion',idea='ideas/Idea A.md')[0],503);self.assertEqual(self.n,2);self.assertEqual(os.listdir(s.VIDEOS),[])
    def test_vetada_despues_de_escribir_frena(self):
        v=self.pedir()[1]['video'];ce.escribe(s.BOVEDA+'/Fuentes vetadas.md','- Infoleg\n');self.marca(v,'aprobar');r=self.corre()[1];self.assertEqual(r['estado'],'frenado');self.assertIn('vetadas',s.sin_fuente(s.estados()[v])[0]['motivo'])
    def test_falla_no_pierde_el_pedido(self):
        v=self.pedir()[1]['video'];self.marca(v,'corregir','más corto');self.pide('pendientes');self.pide('fallo',motivo='x');self.assertEqual(s.tus_notas(ce.lee(self.ruta(v))),'más corto');q=s.curso();q['fallas']={};s.guarda(s.CURSO(),q);t,x=self.corre();self.assertEqual((t,x['estado']),('corregir','verificado'))
    def test_espera_a_que_termine_de_escribir(self):
        s.QUIETO_PEDIDO=60;r=s.BOVEDA+'/ideas/Idea A.md';ce.escribe(r,'algo #guion');self.assertIsNone(self.corre());self.viejo(r);self.assertEqual(self.corre()[0],'escribir')
    def test_destinos(self):
        ce.escribe(s.RAIZ+'/fichas/lineas/02-y.md','---\nensayo: YouTube\nclip: "youtube, Instagram, TikTok"\n---\nx');self.assertEqual([(x['formato'],x['destino']) for x in s.lee_guia('02-y')['salidas']],[('ensayo','YouTube'),('clip','YouTube'),('clip','Instagram'),('clip','TikTok')])
        ce.escribe(s.RAIZ+'/fichas/lineas/03-z.md','---\nclip: Facebook\n---\nx');self.assertRaises(s.Falla,s.lee_guia,'03-z')
        v=self.pedir()[1]['video'];self.marca(v,'aprobar');self.corre();e=s.estados()[v];self.assertEqual((e['canal'],e['guia'],len(e['salidas'])),('Principal','01-archivo-rojo-lapiz',2));self.assertIn('ensayo a X; clip a X',ce.lee(s.BOVEDA+'/Canal.md'))
    def test_idea_que_cambio_de_carpeta(self):
        v=self.pedir()[1]['video'];p=s.VIDEOS+'/'+v+'/estado.json';e=json.loads(ce.lee(p));e['idea']='Idea A.md';s.guarda(p,e);self.assertIsNone(self.corre());self.assertEqual(self.n,2)
if __name__ == '__main__': unittest.main()
