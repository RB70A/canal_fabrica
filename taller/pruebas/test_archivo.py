import json
"""Pruebas del buscador de archivo, sin internet y sin Claude. Uso: test_archivo.py"""
import csv,json,os,sys,tempfile,unittest,urllib.parse as up
import numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import archivo as a
IM=a.jpg(np.full((900,1200,3),90,np.uint8))
def pagina(t,lic='CC BY-SA 4.0',w=1200): return dict(title='File:'+t+'.jpg',index=1,imageinfo=[dict(url='https://x.org/'+t,thumburl='https://x.org/m/'+t,width=w,descriptionurl='https://x.org/d/'+t,extmetadata=dict(LicenseShortName=dict(value=lic),Artist=dict(value='<a>Ana</a>'),ImageDescription=dict(value='Buenos Aires')))])
VOZ=dict(bloques=[dict(palabras=[['Uno',0.,1.],['dos',2.,3.],['tres',4.,5.]])])
def esc(tipo='foto',q=('gato',),d=0.,h=2.,**k): return dict(dict(tipo=tipo,se_ve='algo',busquedas=list(q),cita='',desde=d,hasta=h),**k)
class Pruebas(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.b=a.BIB;a.BIB=self.t.name;self.hay={'gato':[pagina('gato1'),pagina('gato2')]};self.pedidos=[];self.veo=[]
    def tearDown(self): a.BIB=self.b;self.t.cleanup()
    def red(self,u):
        self.pedidos.append(u)
        z=up.parse_qs(up.urlsplit(u).query)
        if 'api.php' in u: t,_,q=z['gsrsearch'][0].partition(' ');return json.dumps(dict(query=dict(pages={str(i):{**p,'index':i} for i,p in enumerate(self.hay.get(q,[]) if 'bitmap' in t else [])}))).encode()
        if 'openverse' in u: return b'{"results":[]}'
        if 'archive.org' in u: return b'{"response":{"docs":[]}}'
        return a.jpg(np.random.default_rng(sum(map(ord,u.rsplit('/',1)[-1]))).integers(0,255,(9,12,3),np.uint8).repeat(100,0).repeat(100,1))
    def elige(self,f):
        def mira(s,partes,e):
            self.veo.append(e)
            if e is a.E_ELIGE: return dict(elecciones=[f(int(p['text'].split('Escena ')[1].split('\n')[0]),p['text']) for p in partes if p['type']=='text'])
            return self.otra(e)
        return mira
    def arma(self,es,f,**k): return a.arma(dict(escenas=es,portada=k.pop('portada',{})),VOZ,k.pop('fuentes',''),self.t.name+'/v',self.elige(f),red=self.red,**k)
    def test_licencias(self):
        for l in ('Public domain','CC0','CC BY 2.0','CC BY-SA 4.0','by-sa','pdm','http://creativecommons.org/licenses/publicdomain/','https://creativecommons.org/licenses/by/4.0/'): self.assertTrue(a.libre(l),l)
        for l in ('','CC BY-NC 2.0','by-nd','CC BY-NC-SA 4.0','Fair use','Copyrighted','https://creativecommons.org/licenses/by-nc-nd/3.0/'): self.assertFalse(a.libre(l),l)
    def test_descarta_lo_que_no_es_libre_o_es_chico(self):
        self.hay['gato']=[pagina('nc','CC BY-NC 4.0'),pagina('chica',w=300),pagina('bien')];self.assertEqual([c['titulo'] for c in a.busca(['gato'],'foto',self.red)],['bien']);self.assertEqual(a.busca(['gato'],'foto',self.red,lambda t:'bien' in t),[])
    def test_pixabay_solo_objetos_y_nada_de_ia(self):
        from unittest import mock
        def h(i,et,y='2022',ia=False): return dict(id=i,tags=et,type='film',heading='v%d'%i,user='u',pageURL='https://pixabay.com/videos/id-%d/'%i,duration=12,isAiGenerated=ia,videos={k:dict(url=f'https://cdn.pixabay.com/video/{y}/03/19/{i}_{k}.mp4',thumbnail='https://cdn.pixabay.com/m.jpg',width=w,height=w*9//16) for k,w in (('large',3840),('small',1920),('tiny',960))})
        hs=[h(1,'libro antiguo, vela'),h(2,'libros antiguos, vela',ia=True),h(3,'libro antiguo, generado por IA'),h(4,'martín pescador, río'),h(5,'libro antiguo','2009')];ps=[]
        def red(u): ps.append(u);return json.dumps(dict(hits=hs)).encode()
        with mock.patch.object(a.claves,'clave',lambda n:'k'):
            o=a.pixabay('libros antiguos','filmacion',red,(2016,2036));self.assertEqual([c['id'] for c in o],['px:1']);self.assertIn('_small',o[0]['url']);self.assertEqual(a.ano(o[0]),2022);ps.clear()
            self.assertEqual(a.pixabay('Martín Fierro','filmacion',red),[]);self.assertEqual(a.pixabay('libro','foto',red),[]);self.assertEqual(ps,[])
        with mock.patch.object(a.claves,'clave',lambda n:''): self.assertEqual(a.pixabay('libro','filmacion',red),[])
    def test_no_repite_y_dice_lo_que_se_oye(self):
        r=self.arma([esc(),esc(d=2.,h=5.),esc('dibujo')],lambda k,t:dict(escena=k,opciones=[1,2],motivo='m',otras_busquedas=[]));x=[y['archivo'] for y in r['escenas']];self.assertEqual({x[0]['titulo'],x[1]['titulo']},{'gato1','gato2'});self.assertIsNone(x[2]);self.assertEqual(r['faltan'],[]);self.assertTrue(os.path.exists(self.t.name+'/'+x[0]['ruta']));self.assertEqual(x[0]['autor'],'Ana');self.assertEqual(a.dice(VOZ,esc(d=2.,h=5.)),'dos tres')
    def test_busca_de_nuevo_y_si_no_hay_sigue(self):
        self.hay['perro']=[pagina('perro')]
        def f(k,t): return dict(escena=k,opciones=[1] if k==0 and 'perro.' in t else [],motivo='no',otras_busquedas=['perro'] if k==0 else ['nada'])
        r=self.arma([esc(),esc(q=['vaca'])],f);self.assertEqual(r['escenas'][0]['archivo']['titulo'],'perro');self.assertIsNone(r['escenas'][1]['archivo']);self.assertTrue(r['escenas'][1]['sigue']);self.assertEqual(r['faltan'],[])     # sin material: sigue la imagen anterior
    def test_retoma_sin_gastar(self):
        p=self.t.name+'/avance.json';f=lambda k,t:dict(escena=k,opciones=[1],motivo='m',otras_busquedas=[]);es=[esc()];x=self.arma(es,f,progreso=p);self.veo.clear();self.pedidos.clear();self.assertEqual(self.arma(es,f,progreso=p),x);self.assertEqual((self.veo,self.pedidos),([],[]))
        os.remove(self.t.name+'/'+x['escenas'][0]['archivo']['ruta']);self.arma(es,f,progreso=p);self.assertTrue(self.veo)
    def test_documento_sale_de_las_fuentes(self):
        R=[[['Renglon',100,100*j+100,300,40],[str(j),420,100*j+100,80,40]] for j in range(6)];self.otra=lambda e:dict(pasajes=[dict(escena=0,fuente=2 if self.si else 0,desde=2,hasta=3,subraya='Renglon 1 Renglon 2'),dict(escena=1,fuente=2,desde=3,hasta=4,subraya='Renglon 2')]) if e is a.E_PASAJE else dict(ingles=[],castellano=[]) if e is a.E_TEMAS else dict(escenas=[]);fu='1. Dato. Uno, 2000. https://uno.com/a\n2. Dato. Dos, 2001. https://dos.com/b';ab=[];blanca=np.random.default_rng(1).integers(0,255,(1000,1000,3),np.uint8)
        lee=lambda im:R;saca=lambda u:ab.append(u) or blanca;no=lambda k,t:dict(escena=k,opciones=[],motivo='no',otras_busquedas=[])
        self.si=True;x=[y['archivo'] for y in self.arma([esc('documento',q=['nada']),esc('documento',q=['nada'],d=2.,h=5.)],no,fuentes=fu,saca=saca,lee=lee)['escenas']];self.assertEqual((sorted(ab),x[0]['enlace'],x[0]['subraya'],a.cv2.imread(self.t.name+'/'+x[0]['ruta']).shape[:2],x[1]),(['https://dos.com/b','https://uno.com/a'],'https://dos.com/b','Renglon 1 Renglon 2',(240,600),None))     # el segundo pasaje pisaba al primero: no va
        self.si=False;self.assertIsNone(self.arma([esc('documento',q=['nada'])],no,fuentes=fu,saca=saca,lee=lee)['escenas'][0]['archivo']);ab.clear();self.arma([esc('documento',q=['nada'])],no,fuentes=fu,saca=saca,lee=lee,vetada=lambda t:'dos.com' in t);self.assertEqual(ab,['https://uno.com/a'])
    def test_ubica_la_frase(self):     # completa, en más de un renglón, con palabras pegadas y alguna letra mal leída; si no está, nada
        R=[[['corrupción.El',100,10,130,20],['55%',240,10,40,20],['aceptaría',290,10,90,20]],[['a',100,40,10,20],['lun',120,40,30,20],['político',160,40,80,20],['corrupto',250,40,80,20]]]
        self.assertEqual(a.ubica('El 55% aceptaría a un político',R),[(0,100,30,380),(1,100,60,240)]);self.assertEqual(a.ubica('Un 40% lo rechazaría',R),[]);self.assertEqual(a.ubica('',R),[])
    def test_la_cita_del_guion_se_busca_sola(self):     # entre comillas en el guion: la encuentra el programa y no se llama a Claude
        voz=dict(bloques=[dict(texto='Escribió: "a mí me ha derrotado esta sociedad" y nada más.',palabras=[['Escribió:',0.,.5],['"a',.6,.7],['mí',.7,.8],['me',.8,.9],['ha',.9,1.],['derrotado',1.,1.5],['esta',1.5,1.7],['sociedad"',1.7,2.]])])
        R=[[[w,100+90*i,100*j+100,80,40] for i,w in enumerate(l.split())] for j,l in enumerate(('Un título cualquiera de nota','Otro renglón que no va','A mí me ha derrotado','esta sociedad y sigo','El final de la nota'))]
        x=a.arma(dict(escenas=[esc('documento',h=2.)],portada={}),voz,'1. Carta. Uno, 2000. https://uno.com/a',self.t.name+'/v',lambda *z:self.fail('llamó a Claude'),red=self.red,saca=lambda u:np.random.default_rng(1).integers(0,255,(900,1000,3),np.uint8),lee=lambda im:R)['escenas'][0]['archivo']
        self.assertEqual((x['pasaje'],x['subraya']),([1,3,4],'a mí me ha derrotado esta sociedad'))
    def test_rotulo_de_la_nota_que_se_ve(self):
        f='1. Algo dicho. Infobae, 29/07/2020. https://a.com/1\n2. Lo mismo. Página/12, 13/09/2000. https://b.com/2\n3. Sin fecha. https://c.com/3'
        self.assertEqual([a.rotulo(n,f) for n in (1,1002,3)],['(Infobae, 2020)','(Página/12, 2000)',''])
        self.assertEqual([a.rotulo(1,'1. Pereira y Melo estudian Brasil. Una Revista, 2015. https://a.com/1',d) for d in ('(Pereira y Melo, 2015)','(Otro, 2015)')],['(Pereira y Melo, 2015)','(Una Revista, 2015)'])
    def test_leer_no_corre_a_la_persona_nombrada(self):
        import armado as m;D,F=dict(clase='documento'),dict(clase='foto');es=[dict(desde=0.,hasta=4.,archivo=F),dict(desde=4.,hasta=5.,archivo=D),dict(desde=5.,hasta=9.,archivo=F,personas=['Uno'])];m.tiempo_de_leer(es)
        self.assertEqual((es[2]['desde'],es[1]['hasta'],round(es[1]['desde'],2)),(5.,5.,2.6))
    def test_busca_por_tema_y_anos(self):
        ps=[pagina(t) for t in('Acto 01','Acto 02','Marcha')];[p['imageinfo'][0]['extmetadata'].update(DateTimeOriginal=dict(value='2001-12-20')) for p in ps];us=[]
        def red(u): us.append(up.unquote_plus(u));return json.dumps(dict(query=dict(pages={str(i):{**p,'index':i} for i,p in enumerate(ps)}))).encode()
        o=a.por_tema('Partido Justicialista','acto',red,(2000,2002));self.assertEqual([x['titulo'] for x in o],['Acto 01','Marcha']);self.assertTrue(all(a.de_aca(x) for x in o));self.assertIn('deepcat:"Partido Justicialista" acto insource:/[Dd]ate *= *[^|]*(2000|2001|2002)/',us[0])
    def test_fotos_gemelas(self):
        g=a.cv2.GaussianBlur(np.random.default_rng(3).integers(0,255,(400,600,3),np.uint8),(0,0),40);g=a.cv2.normalize(g,None,0,255,a.cv2.NORM_MINMAX);h=a.huella_de(g);self.assertTrue(a.gemelas(h,a.huella_de(a.cv2.resize(a.cv2.convertScaleAbs(g,alpha=.8),(300,200)))));self.assertFalse(a.gemelas(h,a.huella_de(g[:,::-1])))
    def test_reemplazos(self):     # sigue la anterior hasta 4,5 segundos; después un dibujo, sin pasar del 20 % del tiempo; al lado de otro dibujo o en un documento, una frase
        f=dict(clase='foto');x=lambda d,h,v=None,t='foto':dict(tipo=t,desde=d,hasta=h,archivo=v,dibujo='',idea='una deuda',cita='',calco='')
        self.assertEqual(a.reemplazos([x(0,2,f),x(2,4),x(4,8),x(8,60,f)]),({1},{2},set()));self.assertEqual(a.reemplazos([x(0,3,f),x(3,5),x(5,60,f)]),(set(),{1},set()))
        self.assertEqual(a.reemplazos([x(0,9,f),x(9,12,None,'documento'),x(12,60,f)]),(set(),{1},{1}));self.assertEqual(a.reemplazos([x(0,9,f),x(9,12,None,'dibujo'),x(12,15),x(15,60,f)]),(set(),{2},{2}))
        self.assertEqual(a.reemplazos([x(0,9,f),x(9,20,None,'dibujo'),x(20,22,f),x(22,25),x(25,60,f)]),(set(),set(),set()))     # ya hay 11 de 60 segundos dibujados: no entra otro
        es=[x(i*4,i*4+4,None if i%3==1 else f) for i in range(70)];self.assertEqual(len(a.reemplazos(es)[1]),8);self.assertEqual([a.de_aca(dict(titulo=t)) for t in('The Fed Today','Marcha en Buenos Aires')],[False,True])
        es=[x(i*4,i*4+4,None if i%4==1 else f) for i in range(25)];r=a.rellena(dict(portada=f,escenas=es),set());self.assertTrue(r['ultimo']);self.assertTrue(.2<a.dibujado(es)/100<=.25)     # último recurso: hasta 25 %
        o=dict(portada=f,escenas=[x(0,9,f),x(9,12,f),x(12,20,f),x(20,23,None,'dibujo'),x(23,60,f)]);r=a.rellena(o,{-1,1,3});self.assertEqual((r['portada'],r['escenas'][1]['tipo'],r['escenas'][1]['dibujo'],r['escenas'][3]['dibujo'],r['faltan']),(None,'dibujo','una deuda',a.FRASE,[]))
        self.assertEqual(round(a.dibujado(r['escenas'])),6)
    def test_archivo_propio_es_respaldo(self):     # solo se mira lo ya bajado si internet no dio nada, y lo reciente no se repite
        no=lambda k,t:dict(escena=k,opciones=[1],motivo='m',otras_busquedas=[]);b0=a.BIB;self.addCleanup(lambda:setattr(a,'BIB',b0));ru='vieja.jpg';np.frombuffer(a.jpg(np.random.default_rng(5).integers(0,255,(9,12,3),np.uint8).repeat(100,0).repeat(100,1)),np.uint8).tofile(a.BIB+'/'+ru);v=[]
        def propio(x,ep,us): v.append(x['se_ve']);return [] if 'propio:'+ru in us else [dict(id='propio:'+ru,titulo='Vieja',detalle='d',autor='u',licencia='CC0',fecha='2000',enlace='e',origen='o',clase='foto',local=ru,mini=a.BIB+'/'+ru)]
        r=self.arma([esc(d=0.,h=9.)],no,propio=propio)['escenas'][0]['archivo'];self.assertEqual((r['titulo'],v),('perro' if 0 else r['titulo'],[]));self.assertFalse(r.get('propio'))
        x=self.arma([esc(q=['nada'],d=0.,h=9.)],no,propio=propio)['escenas'][0]['archivo'];self.assertEqual((x['ruta'],x['propio'],len(v)),(ru,True,1))
        y=self.arma([esc(d=0.,h=9.)],no,recientes=({r['enlace']},{}))['escenas'][0]['archivo'];self.assertTrue(y is None or y['enlace']!=r['enlace'])
    def test_ficticio(self):     # Martín Fierro puede ser un grabado de 1880 en un video de 2020, y va siempre rastreado, fuera del tope
        import armado as R
        g=dict(clase='foto',fecha='1880',titulo='Grabado');z=lambda **q:dict(tipo='foto',archivo=g,calco='',personas=[],desde=0,hasta=4,**q);self.assertEqual(a.fuera(dict(epoca=dict(desde=2016,hasta=2026),escenas=[z(),z(ficticio='Martín Fierro')])),[0])
        self.assertEqual(R.ficticios([z(),z(ficticio='Martín Fierro')]),[1]);self.assertEqual(R.reparte_calcos([z(ficticio='Martín Fierro')]),[])
    def test_calco_entero(self):     # si el objeto no entra en pantalla no se rastrea; si entra, la cámara nunca lo corta
        import armado as m
        self.assertFalse(m.cabe([239,28,775,962],1000,1500));self.assertTrue(m.cabe([300,300,600,700],1000,1500))
        for c in([300,300,600,700],[0,100,300,800],[600,500,1000,1000]):
            z0,z1,q=m.camara(c,1000,1500)
            for z in(z0,z1):
                M=m.encuadre(1000,1500,z=z,cx=q[0],cy=q[1],wob=0);p=np.array([[c[0]*1.5,c[1]],[c[2]*1.5,c[3]]])@M[:,:2].T+M[:,2];self.assertTrue((p>=-1).all() and (p<=[m.W+1,m.H+1]).all(),(c,z,p))
        im=np.full((600,900,3),200,np.uint8);a.cv2.circle(im,(450,300),150,(30,30,30),-1);a.cv2.line(im,(400,250),(500,350),(220,220,220),8);b,ad=m.silueta(im,[310,220,690,780]);self.assertAlmostEqual(float(np.ptp(b[:,0]*900)),300,delta=12);self.assertTrue(ad);self.assertIsNone(m.silueta(np.full((600,900,3),90,np.uint8),[310,220,690,780]))
    def test_documento_se_llega_a_leer(self):
        import armado as m
        D,F=dict(clase='documento'),dict(clase='foto');es=[dict(desde=0.,hasta=3.,archivo=F),dict(desde=3.,hasta=4.,archivo=D),dict(desde=4.,hasta=8.,archivo=F)];m.tiempo_de_leer(es);self.assertEqual([(round(x['desde'],1),round(x['hasta'],1)) for x in es],[(0.,3.),(3.,5.4),(5.4,8.)])
    def test_cita_se_agranda(self):     # un renglón largo de letra chica: se parte y la frase marcada queda completa (Agus, 29/12/2026)
        import armado as m
        R=[[[f'palabra{i}',20+i*105,30,95,19] for i in range(20)]];g=np.full((80,2150),240,np.uint8);[g.__setitem__((slice(32,48),slice(z[1],z[1]+z[3])),20) for z in R[0]];mk=[(R[0][8][1],49,R[0][12][1]+95)]
        G,M,e=m.agranda(g,R,mk);self.assertGreaterEqual(19*e,m.LETRA_BIEN-1);self.assertLessEqual(G.shape[1]*e,1780);self.assertLessEqual(G.shape[0]*e,700);self.assertGreater(len(M),0);self.assertAlmostEqual(sum(x1-x0 for x0,_,x1 in M),5*95+10*(5-len(M)),delta=1);self.assertIsNone(m.agranda(g,R,[(0,900,50)]))
        for x0,y,x1 in M: self.assertLess(G[int(y-12),int((x0+x1)/2)-60:int((x0+x1)/2)+60].min(),60)     # arriba de cada marca hay letra
    def test_dibujo_termina_antes_del_corte(self):
        import armado as m
        P=[('a',10.1,.8),('b',11.2,.7)];q=m.a_tiempo(P,10.,1.6);self.assertLessEqual(max(a+e for _,a,e in q),10+1.6*.65+1e-6);self.assertGreaterEqual(q[0][1],10.);self.assertEqual(m.a_tiempo(P,10.,6.),P)
        F=dict(clase='foto');es=[dict(desde=0.,hasta=4.,archivo=F),dict(desde=4.,hasta=5.6,archivo=None,tipo='dibujo'),dict(desde=5.6,hasta=9.,archivo=F)];m.tiempo_de_leer(es);self.assertEqual([round(x['hasta'],1) for x in es],[4.,6.2,9.])
    def test_personas(self):     # nombradas juntas: recortadas juntas; la que no tiene foto libre queda con su nombre
        self.hay={'Ana Ruiz':[pagina('Ana Ruiz')],'Leo Paz':[]};self.otra=lambda e:dict(personas=[dict(nombre='Ana Ruiz',fotos=[dict(numero=1,x0=0,y0=0,x1=500,y1=1000)],cuadros=[])]) if e is a.E_PERSONAS else dict(ingles=[],castellano=[]) if e is a.E_TEMAS else {}
        r=self.arma([esc('collage',personas=['Ana Ruiz','Leo Paz'])],lambda k,t:dict(escena=k,opciones=[],motivo='no',otras_busquedas=[]));x=r['escenas'][0]['archivo'];self.assertEqual((x['clase'],[(y['nombre'],bool(y['ruta'])) for y in x['retratos']]),('personas',[('Ana Ruiz',True),('Leo Paz',False)]));self.assertEqual(a.cv2.imread(self.t.name+'/'+x['ruta']).shape[:2],(900,600));self.assertEqual(len(a.filas(r)),1)
    def test_filmacion_primero_y_tramos_distintos(self):
        P=dict(id='ia:n',titulo='noticiero argentino',detalle='',autor='x',licencia='PD',fecha='',enlace='e',url='u',mini='https://x.org/n',dura=60.,origen='IA',clase='filmacion');vi=a.internet_archive;cu=a.cuadros;ff=a.ff;a.internet_archive=lambda q,t,r:[P];a.cuadros=lambda u,d,n=12:([5.,30.],[a.abre(IM)]*2)
        def corte(*z,**k): open(z[-1],'wb').write(b'x'*20000);return type('R',(),dict(returncode=0))
        a.ff=corte;self.otra=lambda e:dict(tramos=[dict(escena=0,cuadro=1),dict(escena=1,cuadro=2),dict(escena=2,cuadro=1)])
        try:self.assertEqual([a.busca(['gato'],t,self.red)[0]['id'] for t in('filmacion','foto')],['ia:n','File:gato1.jpg']);r=self.arma([esc('filmacion'),esc('filmacion',d=2.,h=5.),esc(d=5.,h=7.)],lambda k,t:dict(escena=k,opciones=[1,2],motivo='m',otras_busquedas=[]))
        finally:a.internet_archive=vi;a.cuadros=cu;a.ff=ff
        x=[y['archivo'] for y in r['escenas']];self.assertEqual([y['clase'] for y in x],['filmacion','filmacion','foto']);self.assertEqual([y['tramo'] for y in x[:2]],[[5.,8.5],[30.,34.5]])
    def test_banco_de_filmaciones(self):     # la toma se elige mirando los cuadros; la foto que falta también sale del banco, y no se pisan
        P=dict(id='ia:n',titulo='oficina en Buenos Aires',detalle='',autor='x',licencia='PD',fecha='',enlace='e',url='u',mini='',dura=60.,origen='IA',clase='filmacion');g={k:getattr(a,k) for k in('peliculas','cuadros','ff','toma_entera')}
        def corte(*z,**k): open(z[-1],'wb').write(b'x'*20000);return type('R',(),dict(returncode=0))
        a.peliculas=lambda *z:[P];a.cuadros=lambda u,d,n=12:([5.,15.,30.,45.],[a.abre(IM)]*4);a.ff=corte;a.toma_entera=lambda u,t,d,pide:(t,pide)
        op=lambda *c:[dict(pelicula=1,cuadro=n) for n in c];self.otra=lambda e:dict(ingles=['office'],castellano=[]) if e is a.E_TEMAS else dict(escenas=[dict(escena=0,opciones=op(1),calco='sello',motivo='m'),dict(escena=1,opciones=op(1,3),calco='',motivo='m'),dict(escena=2,opciones=op(4),calco='',motivo='m'),dict(escena=9,opciones=op(1),calco='',motivo='m')])
        arma=lambda:self.arma([esc('filmacion',calco='x'),esc('filmacion',d=2.,h=5.,calco=''),esc(q=['nada'],d=5.,h=7.,calco='')],lambda k,t:dict(escena=k,opciones=[],motivo='no',otras_busquedas=[]))
        try:r=arma();P['titulo']='office';z=arma()['escenas'];self.assertEqual(sum(bool(y['archivo']) for y in z),2 if z[2]['archivo'] else 1);self.assertFalse(any(z[k]['archivo'] and z[k+1]['archivo'] for k in(0,1)))     # nunca dos de afuera seguidas
        finally:
            for k,f in g.items(): setattr(a,k,f)
        x=r['escenas'];self.assertEqual([y['archivo']['clase'] for y in x],['filmacion']*3);self.assertEqual(sorted(y['archivo']['tramo'][0] for y in x),[5.,30.,45.]);self.assertEqual(r['faltan'],[]);self.assertEqual(x[0]['calco'],'sello')
    def test_toma_entera(self):     # no se pasa del corte
        n=lambda k,c:np.full((k,48,64),c,np.uint8);g=a.ff;a.ff=lambda *z,**k:type('R',(),dict(stdout=np.concatenate([n(20,30),n(50,200),n(20,90)]).tobytes()))
        try:i,l=a.toma_entera('u',10.,60.,6.)
        finally:a.ff=g
        self.assertAlmostEqual(i,6.15,2);self.assertAlmostEqual(l,4.7,2)
    def test_balance(self):     # filmación primero, mezclada con fotos, y los calcos repartidos
        import escenas as E,armado as m
        f=lambda fi,fo,c=():[dict(tipo='filmacion' if k<fi else 'foto',calco='x' if k in c else '',archivo=dict(clase='filmacion' if k<fi else 'foto')) for k in range(fi+fo)]
        self.assertEqual(E.balance(f(8,12,(0,3,14,18))),[]);self.assertIn('51 filmaciones',E.balance(f(51,9,(0,3,55,58)))[0]);self.assertIn('repartilos',E.balance(f(8,12,(0,3,5)))[0]);self.assertEqual(E.balance([{**x,'hasta':10} for x in f(3,1)]),[]);self.assertEqual([E.calcos_por(d) for d in(60,260,520)],[(4,8),(4,8),(8,16)]);self.assertIn('entre 8 y 16',E.balance([{**x,'hasta':520} for x in f(8,12,(0,3,14,18))])[0]);self.assertEqual(len(m.reparte_calcos([{**x,'hasta':520} for x in f(20,20,range(40))])),16)
        x=m.reparte_calcos(f(20,20,range(40)));self.assertEqual((len(x),sum(k<20 for k in x)),(8,4));self.assertEqual(len(m.reparte_calcos(f(20,2,range(22)))),8);self.assertEqual(m.reparte_calcos(f(3,3)),[])
    def test_lista_de_archivos(self):     # primero el archivo que eligió Claude; lo general, solo si trae poco
        F=a.fondos();self.assertGreater(len(F),8);self.assertIn('Argentina histórica',a.lista_fondos());self.assertNotIn('RTA',a.lista_fondos());u=[]
        def red(x):u.append(x);return b'{"pages":[],"results":[],"response":{"docs":[]}}'
        a.busca(['tango'],'foto',red,en=['Argentina histórica','Prelinger','no existe']);self.assertIn('PD-AR-Photo',u[0]);self.assertNotIn('PD-AR',u[1]);u.clear();a.busca(['money'],'filmacion',red,en=['Prelinger']);self.assertIn('collection%3A%28prelinger%29',u[0])
        w=json.dumps(dict(results=[dict(id='x',locations=[dict(url='https://iiif.x/image/A/info.json',license=dict(label='CC BY 4.0'),credit='Eva')],source=dict(id='s',title='Sala'))])).encode();r=a.wellcome('ward','foto',lambda u:w)[0];self.assertEqual((r['url'],r['autor']),('https://iiif.x/image/A/full/2400,/0/default.jpg','Eva'))
    def test_corregir_solo_lo_que_cambia(self):
        import escenas as E
        v=dict(dura=6.,escuchar=[],bloques=[dict(n=n,texto=t,desde=d,hasta=d+3,palabras=[[t,d,d+3]]) for n,(t,d) in enumerate((('Uno.',0.),('Dos.',3.)))]);x=lambda b,t,**k:dict(bloque=b,empieza=t,tipo='foto',se_ve='a',busquedas=['a'],archivos=[],dibujo='',calco='',en_pantalla='',cita='',color=False)|k;ped=[]
        def c(s,q,e=None):ped.append(e);return dict(portada={},objeto='o',linea='l',musica={},escenas=[x(0,'Uno'),x(1,'Dos',en_pantalla='1999')]) if e is None else dict(escenas=[x(1,'Dos')])
        r=E.arma(v,'t','g',c);self.assertEqual((len(ped),ped[1] is E.PARCHE,r['objeto'],[y['bloque'] for y in r['escenas']],r['avisos']),(2,True,'o',[0,1],[]))
    def test_sin_internet_no_da_por_hecho(self):
        def cae(u): raise OSError('sin red')
        self.assertRaises(OSError,a.arma,dict(escenas=[esc()]*5,portada={}),VOZ,'',self.t.name+'/v',self.elige(None),red=cae)
    def test_planillas_sin_duplicar(self):
        r=self.arma([esc()],lambda k,t:dict(escena=k,opciones=[1],motivo='m',otras_busquedas=[]));i=self.t.name+'/indice.csv'
        for _ in range(2): a.planillas(r,'v',self.t.name,i)
        with open(i,encoding='utf-8-sig',newline='') as f: self.assertEqual([x['usado_en'] for x in csv.DictReader(f)],['v'])
        with open(self.t.name+'/material.csv',encoding='utf-8-sig') as f: self.assertIn('CC BY-SA 4.0',f.read())
        a.resumen(r,self.t.name+'/l.jpg');self.assertTrue(os.path.getsize(self.t.name+'/l.jpg'))
    def test_epoca(self):
        ep=a.anos(dict(desde=2000,hasta=2000));f=lambda x,t='',**k:dict(fecha=x,titulo=t,**k)
        self.assertEqual(ep,(1990,2010));self.assertEqual([a.en_rango(f(x),ep) for x in('1946','1989-12-31','1990-01-01','circa 1999','2010','2011','')],[False,False,True,True,True,False,False]);self.assertTrue(a.en_rango(f('1946'),None))
        self.assertEqual(a.fuera(dict(epoca=dict(desde=2000,hasta=2000),portada=None,escenas=[dict(archivo=f('1946',clase='foto')),dict(archivo=f('',clase='foto',nombre='Ana')),dict(archivo=f('2001',clase='filmacion')),dict(archivo=None)])),[0])
        self.assertEqual([a.subida(f'https://www.flickr.com/photos/x/{n}') for n in(3000000000,49750000000,60000000000)],['subida a Flickr hacia 2008','subida a Flickr hacia 2020',''])
    def test_otras_bibliotecas(self):     # Wikimedia no puede ser lo único: primero las demás, y el buscador general al final (Agus, 29/12/2026)
        h='<img data-src="/media/djmediatools/cache/320x240-crop-90-images_202612_acto.jpg" alt="Acto del Presidente en el Sal&oacute;n Blanco" class="x"><img data-src="/media/djmediatools/cache/320x240-crop-90-images_202612_acto.jpg" alt="President Blanco">'.encode()
        r=a.casa_rosada('salón blanco','foto',lambda u:h,(2016,2036));self.assertEqual([(x['url'],x['fecha'],x['licencia']) for x in r],[('https://www.casarosada.gob.ar/images/202612/acto.jpg','2026-12','CC BY 2.5 AR')]);self.assertEqual((a.casa_rosada('gaucho','foto',lambda u:h),a.casa_rosada('salón blanco','foto',lambda u:h,(1990,2010))),([],[]))
        u=[];l=lambda x:u.append(x) or json.dumps(dict(response=dict(docs=[dict(identifier='mf',title='Martín Fierro',date='1894-01-01',creator=['Hernández'])]))).encode();self.assertEqual(a.libros('grabado Martín Fierro','foto',l)[0]['fecha'],'1894-01-01');self.assertIn('NOT_IN_COPYRIGHT',u[0]);self.assertNotIn('grabado',u[0]);self.assertEqual(a.libros('Martín Fierro','foto',l,(2006,2036)),[])
        o=[];f=lambda n,k:lambda q,t,red,ep=None:o.append(n) or [dict(id=f'{n}{i}',titulo=n+'abcd'[i],enlace='e',clase='foto') for i in range(k)]
        from unittest import mock
        with mock.patch.multiple(a,aca=f('aca',1),casa_rosada=f('cr',1),openverse=f('ov',4),libros=f('li',0),internet_archive=f('ia',0),general=f('ge',1)),mock.patch.object(a.claves,'clave',lambda n:'x'): a.busca(['q'],'foto',a.baja);self.assertEqual(o,['aca','cr','ov','aca','ia'])
    def test_medios(self):
        self.assertEqual([a.cita_medio(t) for t in('Fragmento Telenoche | Canal 13 | 2002','Telenoche','Charla 2002')],[('(Telenoche, 2002)','2002'),('',''),('','')])
        red=lambda u:a.json.dumps(dict(response=dict(docs=[dict(identifier='x',title='Telenoche 2002'),dict(identifier='y',title='Telenoche 2015')])));self.assertEqual([c['cita'] for c in a.medios(red,(1990,2010))],['(Telenoche, 2002)']);self.assertEqual(a.medios(red,None),[])
    def test_ocupado(self):     # si el buscador dice «ocupado» reintenta; tras tres búsquedas perdidas lo deja descansar
        from unittest import mock
        n=[];resp=[]
        def com(*z):
            n.append(1);r=resp.pop(0) if resp else None
            if r is None: raise ValueError('Search is currently too busy')
            return r
        with mock.patch.object(a,'commons',com),mock.patch.object(a.time,'sleep',lambda x:None),mock.patch.object(a,'_ocupado',[0,0.]):
            resp[:]=[None,['x']];self.assertEqual(a.general('q','foto',a.baja),['x']);self.assertEqual(len(n),2);n.clear();resp.clear()
            for _ in range(3): self.assertRaises(ValueError,a.general,'q','foto',a.baja_local)
            self.assertEqual(len(n),9);self.assertEqual(a.general('q','foto',a.baja_local),[]);self.assertEqual(len(n),9)
if __name__=='__main__': unittest.main()
