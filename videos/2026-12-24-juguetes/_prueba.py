# Video completo. Uso: video.py hoja salida.jpg [t1,t2,...]  |  video.py parte k total salida.mp4  |  video.py lista  |  video.py planilla
import sys,os,json,subprocess,re,unicodedata
from difflib import SequenceMatcher
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'../../taller'))
from dibujo import *
B=RAIZ+'/biblioteca/juguetes/';J=json.load(open(AQ+'/audio/video.json'));O,DUR=J['O'],J['DUR']
MAR=json.load(open(AQ+'/audio/tomas/marcas.json',encoding='utf8'));MV=json.load(open(AQ+'/audio/voz5/final/marcas.json',encoding='utf8'));import ritmo
SUB='''¿Te acordás de Beyblade?|¿Te acordás cuando lo veías|en Jetix?
¿Te acordás lo buenos que estaban|los que vos mismo podías armar?|¿Esos Beyblade que eran importados?
¿Y te acordás que de un día para el otro,|ya no se conseguían más esos trompos|que pedimos en Navidad|y en su lugar nos empezaron a regalar|los caballitos saltarines?
Quizás vos eras muy chico|para acordarte, pero:
En agosto de 2005,|el gobierno de Néstor Kirchner|crea un trámite nuevo:|el Certificado de Importación de Juguetes.|A partir de ese momento,|todos los juguetes que venían de afuera|necesitarían un permiso previo|para entrar al país.
El motivo oficial era hacer|un seguimiento de las importaciones,|pero en la realidad funcionaba|como medida proteccionista para limitar|la entrada de productos que no redituaran|de alguna forma a algún empresario|prebendario o amigo del poder.
Desde ese momento, la industria que se nutría|de alimentar la ilusión|de los chicos argentinos|cambió sus prioridades.|Nadie quería perderse el negoción|que les estaba dando el Gobierno,|aunque a vos te costara tu Beyblade.
Así llegamos a agosto de 2011.|Faltan días para el Día del Niño.|Clarín recorre jugueterías.|Faltan Legos, Hot Wheels y Barbies.
A Mattel, que distribuye dos de esas marcas,|el Estado le había suspendido|la licencia para importar.|La acusaba de infracciones aduaneras.
¿Había juguetes?|Sí, había.|Pero solo aquellos que permitía el Estado,|como el caballito saltarín de goma.
En el primer semestre de 2012|ingresaron al país un 35 % menos|de juguetes importados que el año anterior.|El dato es de la propia|cámara de fabricantes.
En las vidrieras empezaron a faltar,|sobre todo, los electrónicos|y los personajes de películas infantiles.
Es cierto que alguien ganó.|Rasti, la marca de ladrillos,|tenía 11 empleados en 2001.|Diez años después tenía 90,|y su gerente de marketing decía|que aquellas trabas, en realidad, ayudaron.
Lo que no se ve es el resto:|el papá que recorrió jugueterías,|el que pagó todo más caro,|o el chico que abrió el paquete|y era el caballito.
Un importador de juguetes no se resignó|y fue a la Justicia.|Su empresa se llamaba El Brujo.
Y aunque en 2009 la Cámara le dio la razón,|en septiembre de 2012 la Corte se la quitó.|Dijo que no había demostrado|que el trámite fuera un obstáculo.
Pero hubo otro importador|que sí lo demostró.|Lyon Toys pidió un certificado|en abril de 2009,|certificado que salió en junio de 2010.
Más de 400 días|para un permiso de juguetes,|aun cuando las reglas internacionales|sitúan el plazo en 60, como máximo.|Recién en diciembre de 2012,|la Cámara le dio la razón.
Al mes siguiente, el propio gobierno|eliminó ese permiso.
Y entonces los juguetes volvieron:|los Legos, los Hot Wheels,|las Barbies, los Beyblades.
En los primeros meses de 2013,|la importación creció cerca de un 80 %,|según los propios fabricantes.
Pero todavía quedaba otra barrera.|Desde 2012, casi todo lo importado|necesitaba una declaración previa.|En 2015, la Organización Mundial del Comercio|confirmó que aquel requisito violaba las reglas.
Y acá, volvemos al Beyblade.|Fuera de Asia y Medio Oriente,|Hasbro se ocupaba de comercializarlo.
En 2013, un directivo de la empresa|que representaba a Hasbro en Argentina|lo explicó así:
«Se firman acuerdos,|entran oleadas de mercadería|y después, cierra de nuevo».
Un día había.|Al otro día, no.
Lo que cambiaba no era|la disponibilidad del producto,|la materia prima, los recursos humanos|o la logística necesaria para traerlo.|Todo eso estaba.
Lo único que cambiaba|eran las trabas: el permiso.
Y el que daba el permiso|no era el que compraba.'''.split('\n')
norma=lambda s:re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower().replace('%','porciento')).encode('ascii','ignore').decode())
# Los tiempos de las escenas están escritos sobre la voz B. a(bloque, segundo) los pasa a la voz nueva, palabra por palabra
def paso(k,ln):
    t=ln.replace('|',' ');_,v,_=ritmo.tiempos(t,MAR[J['tomas'][k]+'.wav']);_,n,_=ritmo.tiempos(t,MV[f'b{k+1}.wav']);x,y=[v[0][0]],[n[0][0]]
    for p,q in zip([(p[0],q[0]) for p,q in zip(v[1:],n[1:])]+[(v[-1][1],n[-1][1])],range(len(v))):
        if p[0]>x[-1]+.05 and p[1]>y[-1]+.03:x.append(p[0]);y.append(p[1])
    return x,y
PASO_=[paso(k,l) for k,l in enumerate(SUB)]
def a(k,s):
    x,y=PASO_[k]
    if s<=x[0]:return O[k]+(y[0]+s-x[0] if s>=0 else s)
    return O[k]+(y[-1]+s-x[-1] if s>=x[-1] else float(np.interp(s,x,y)))
ST=[]
assert len(SUB)==len(O)==len(J['tomas']),(len(SUB),len(O))
for k,(ln,to) in enumerate(zip(SUB,J['tomas'])):  # alinea por letras: el transcriptor parte o escribe distinto algunas palabras
    ws=[(norma(w),s,e) for w,s,e in MV[f'b{k+1}.wav']];ws=[x for x in ws if x[0]];oi=''.join(x[0] for x in ws)
    ti=np.concatenate([np.linspace(s,e,len(w)+1)[:-1] for w,s,e in ws]+[[ws[-1][2]]]);fr=ln.split('|');mio=''.join(map(norma,fr));px,py=[0],[0]
    for m in SequenceMatcher(None,mio,oi,False).get_matching_blocks():
        for q in(0,m.size):
            if m.size and m.a+q>px[-1]: px.append(m.a+q);py.append(m.b+q)
    assert SequenceMatcher(None,mio,oi,False).ratio()>.85,(to,mio,oi)
    if px[-1]<len(mio):px.append(len(mio));py.append(len(oi))
    i=0
    for x in fr:
        n=len(norma(x));g=lambda c:float(ti[int(round(np.interp(c,px,py)))]);ST.append([O[k]+g(i)-.05,O[k]+g(i+n)+(.25 if i+n>=len(mio) else 0),x]);i+=n
for p,q in zip(ST,ST[1:]): p[1]=q[0] if q[0]-p[1]<.35 else p[1]

_i={}
def I(n,caja=None,k=1.,**q):  # foto de archivo, se carga una vez
    c=(n,caja)
    if c not in _i:
        g=foto(B+n,caja,**q);s=min(1,2800/g.shape[1]);_i[c]=baja(cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else g,k)
    return _i[c]
def Doc(n,caja=None): return I('doc-'+n+'.png',caja,k=.86,gama=1.3,lo=1)
_c={}
def V(i,t,r,ss,seg,cj,v=1.):
    if i not in _c: _c.clear();_c[i]=clip(B+r,ss,seg,cj,v)
    c=_c[i];return c[min(max(int((t-T0S[i])*FPS),0),len(c)-1)]
BEY='beyblade-lento-2015.webm';JET='tv-jetix-beyblade-2004.mp4';POR='puerto-cork-2022.webm'
raya=lambda x0,y0,x1,y1,t0,t1,w=9:Trazo([(x0,y0),((x0+x1)/2,y0+4),(x1,y1)],t0,t1,w,2,1.3,9)

# ---- calcos
def caballo(esc,ox,oy,t0,dt,w=10):
    r=recorte(B+'caballito-agus.webp',esc,ox,oy,gama=.6,mx=185)
    pa=[arco(368,305,38,40,-60,300,18),arco(372,310,17,19,0,350,10),[(292,232),(338,300),(340,390),(318,462)],[(205,455),(245,440),(270,405)],arco(200,368,16,14,-200,20,8),arco(600,608,33,35,-40,310,14),arco(592,692,22,26,-60,290,10),arco(646,654,14,28,-60,290,10),[(415,872),(470,884),(515,868)]]
    T=rastreo(r[2],pa,t0,dt,esc,ox,oy,w,4,.0);return lambda f,t:tinta(pega(f,r,suave((t-t0+.5)/.5)),T,t)
def calco(n,esc,ox,oy,t0,dt,pa,w=9,hocico=None,**k):  # recorte sobre rojo con la silueta rastreada
    if hocico:  # el hocico blanco se confunde con el fondo: se suma a mano
        c=cv2.imread(B+n);m=cv2.morphologyEx((np.abs(255-c.astype(int)).max(2)>22).astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((9,9)));cv2.ellipse(m,hocico,255,-1)
        b=max(cv2.findContours(m,0,2)[0],key=cv2.contourArea);r=recorte(B+n,esc,ox,oy,cv2.erode(cv2.drawContours(np.zeros_like(m),[b],-1,255,-1),np.ones((3,3))),**k)[:2]+(b,)
    else:r=recorte(B+n,esc,ox,oy,**k)
    T=rastreo(r[2],pa,t0,dt,esc,ox,oy,w,4,.0);return lambda f,t:tinta(pega(f,r,suave((t-t0+.5)/.5)),T,t)
def colores(t0,dt): return calco('caballitos-colores.png',.84,530,65,t0,dt,[[(405,300),(400,420),(440,500),(405,590),(470,700)],[(625,300),(615,430),(560,500),(610,590),(600,700)],[(450,140),(520,225),(585,140)],[(270,420),(310,470),(370,420)],[(645,420),(700,470),(750,410)],[(470,690),(535,735),(600,680)],[(95,720),(150,760),(190,690)],[(870,660),(900,730),(960,730)]],mx=205)
def verde(t0,dt): return calco('caballito-verde.png',.74,700,55,t0,dt,[arco(407,298,48,44,-60,310,14),arco(407,300,28,28,0,340,10),[(345,240),(400,228),(470,232),(520,262)],[(262,545),(380,575),(470,565)],[(520,570),(540,640),(590,740)],[(195,545),(262,548)],[(300,1020),(345,1005),(400,1028)]],gama=.42,mx=215)
def gris(t0,dt): return calco('caballito-gris.png',1.46,610,30,t0,dt,[arco(152,177,18,19,-60,300,12),arco(70,258,17,18,0,340,10),[(72,198),(105,205),(135,235),(145,255),(200,232),(238,190)],[(96,160),(115,125),(150,115),(185,120)],[(262,264),(310,275),(350,320),(368,350)],[(105,462),(130,485),(168,492)],[(218,535),(255,538),(296,534)],[(358,445),(385,442),(410,430)]],gama=.85,mx=205,hocico=((90,252),(118,122),0))
def casero(t0,dt):
    e=1.92;g=cam(I('caballito-casero-2026.png',(0,10,1000,572),k=.8),n=0,wob=0)
    L=[[(690,120),(650,95),(660,40),(690,5),(698,60),(690,95)],[(690,150),(730,80),(785,32),(765,100),(720,175),(695,170)],[(735,120),(765,170),(785,230),(790,280),(745,305),(690,295),(640,310)],[(640,310),(632,370),(610,440),(570,500),(572,530),(540,565),(490,545),(480,515)],[(480,515),(400,505),(300,490),(210,475),(205,515),(150,545),(112,520),(118,460)],[(118,460),(108,380),(112,290),(150,210),(230,180),(330,195)],[(330,195),(440,212),(520,205),(590,150),(650,100)],[(200,180),(140,130),(150,108),(175,130),(200,178)],[(322,200),(308,330),(350,430)],[(448,212),(440,320),(400,430)],[(630,170),(690,250),(740,285)]]
    T=figura([[(x,y-10) for x,y in l] for l in L],0,0,e,t0,dt,9,4);return lambda t:tinta(DUO[g],T,t)
def tele(t0,dt):
    m=np.zeros((1280,1280),np.uint8);cv2.fillPoly(m,[np.int32([(10,262),(60,243),(990,243),(1022,268),(1005,700),(978,1060),(960,1072),(60,1092),(40,1050),(12,640)])],255);e=.92;ox,oy=960-515*e,-120
    r=recorte(B+'tele-sylvania.jpg',e,ox,oy,m,mx=190);L=[[(14,640),(10,264),(62,243),(520,238),(992,244),(1022,270)],[(1022,266),(1008,700),(976,1062),(520,1084),(60,1094),(38,1050),(10,630)],[(66,352),(300,333),(720,335),(948,350),(955,640),(925,902)],[(932,900),(520,972),(140,952),(88,640),(66,345)],arco(478,1045,11,11,0,360,8),arco(520,1045,11,11,0,360,8),[(585,1030),(770,1022)]]
    s=np.zeros((1280,1280),np.uint8);cv2.fillPoly(s,[np.int32([(72,360),(300,341),(720,343),(942,358),(948,640),(918,895),(520,964),(146,944),(95,640)])],255);M=np.float32([[e,0,ox],[0,e,oy]]);s=cv2.GaussianBlur(cv2.warpAffine(s,M,(W,H)),(0,0),4)
    T=figura(L,ox,oy,e,t0,dt,11,5);x0,x1,y0,y1=int(66*e+ox),int(955*e+ox),int(335*e+oy),int(972*e+oy)
    def f(fr,t,v,k):
        fr=pega(fr,r,suave((t-t0+.4)/.5));g=np.zeros((H,W),np.uint8);g[y0:y1,x0:x1]=cv2.resize(v,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA);return tinta(pega(fr,(g,s),k),T,t)
    return f
def partes(t0,dt):
    e=1920/3600;g=cam(I('beyblade-partes.jpg',(400,590,4000,2615),k=.72),n=0,wob=0)
    L=[arco(650,945,520,505,-150,40,26),[(1165,740),(1175,860),(1090,1020)],arco(650,945,520,505,30,205,26),arco(222,1088,60,60,-30,330,14),arco(1060,715,60,60,150,510,14),arco(655,905,212,212,-80,290,26),arco(655,905,130,130,-40,320,18),
     arco(1650,1055,528,515,-100,262,40),arco(1650,1055,470,462,-60,290,36),arco(1410,668,52,52,0,340,12),arco(1935,1400,52,52,0,340,12),[(1210,1005),(1420,1025),(1430,1130),(1360,1180),(1500,1220),(1590,1270),(1545,1470)],[(1790,620),(1735,800),(1880,860),(1910,950),(1920,1045),(2110,1050)],
     arco(2720,1050,522,508,-120,245,40),arco(2740,1040,410,400,-70,280,34),arco(2850,935,165,160,-30,325,20),arco(2855,935,55,52,0,350,12),[(2390,1180),(2480,1110),(2620,1210),(2500,1370),(2380,1240)],[(2890,740),(2980,665),(3080,810),(3030,870)]]
    T=figura(L,0,0,e,t0,dt,9,4);F=[Trazo([(x+60,190),(x+8,225),(x,300)],t,t+.2,10,3) for x,t in((350,t0+.9),(880,t0+1.2),(1450,t0+1.5))];return lambda t:tinta(tinta(DUO[g],T,t),F,t,ACENTO)
def arbolito(t0,dt):
    e=1080/2420;ox,oy=960-880*e,-60*e;c=cv2.warpAffine(I('arbol.jpg',k=.72),np.float32([[e,0,ox],[0,e,oy]]),(W,H),flags=cv2.INTER_AREA);bo=int(ox)+4;m=np.zeros((H,W),np.uint8);m[:,bo+30:W-bo-30]=255;m=cv2.GaussianBlur(m,(0,0),14)
    L=[[(890,95),(800,300),(690,520),(760,530),(610,850),(560,960),(640,970),(480,1330),(400,1500),(480,1510),(330,1830),(310,1980),(600,2060)],[(890,95),(990,310),(1120,540),(1050,560),(1170,880),(1240,1010),(1160,1040),(1290,1330),(1380,1530),(1300,1560),(1380,1800),(1420,1990),(1000,2080),(590,2055)],arco(890,60,45,45,-90,240,12),
     arco(850,730,38,40,0,340,10),arco(790,1270,42,42,0,340,10),arco(1090,1500,40,40,0,340,10),arco(640,1880,42,42,0,340,10),[(930,320),(960,560),(900,800),(870,1050),(840,1350),(740,1600)],[(330,2090),(900,2110),(890,2360),(320,2340),(335,2080)],[(750,2185),(1290,2120),(1350,2350),(800,2460),(745,2180)],[(1010,2150),(1070,2400)]]
    T=figura(L,ox,oy,e,t0,dt,9,4);return lambda t:tinta(pega(PAPEL.copy(),(c,m)),T,t)

# ---- color: solo cuando vuelven los juguetes. Entra de a poco y se va con la nueva barrera
_m={}
def tinte(ruta,caja=None):  # matiz de la foto original, chico
    if (ruta,caja) not in _m:
        c=cv2.imdecode(np.fromfile(B+ruta,np.uint8),1)
        if caja:x0,y0,x1,y1=caja;c=c[y0:y1,x0:x1]
        _m[ruta,caja]=cv2.cvtColor(cv2.resize(c,(960,int(960*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2LAB)[...,1:]
    return _m[ruta,caja]
_mv={}
def tintev(i,r,ss,seg,cj,v):
    if i not in _mv:
        _mv.clear();x0,y0,x1,y1=cj;b=subprocess.run([FF,'-v','error','-ss',str(ss),'-i',B+r,'-vf',f'crop={x1-x0}:{y1-y0}:{x0}:{y0},setpts=PTS/{v},fps={FPS},scale=520:292,format=bgr24','-frames:v',str(int(seg*FPS)+2),'-f','rawvideo','-'],capture_output=True).stdout
        _mv[i]=[cv2.resize(cv2.cvtColor(q,cv2.COLOR_BGR2LAB)[...,1:],(W+160,H+90)) for q in np.frombuffer(b,np.uint8).reshape(-1,292,520,3)]
    return _mv[i]
def colorea(f,mz,t,**k):  # f: cuadro ya virado; mz: matiz con el mismo encuadre
    q=.8*suave((t-a(19,-.1))/1.6);l=cv2.cvtColor(f,cv2.COLOR_RGB2LAB);c=cam(mz,**k).astype(np.float32)-128;l=l.astype(np.float32);l[...,1:]=l[...,1:]*(1-.6*q)+128*.6*q+c*q;return cv2.cvtColor(np.clip(l,0,255).astype(np.uint8),cv2.COLOR_LAB2RGB)
# ---- logos de medios, pegados como recorte de papel
def logo(n,an,cx,cy,ang,pad=34):
    g=cv2.imdecode(np.fromfile(B+n,np.uint8),-1);e=an/g.shape[1];g=cv2.resize(g,None,fx=e,fy=e,interpolation=cv2.INTER_AREA if e<1 else cv2.INTER_CUBIC);h,w=g.shape[0]+2*pad,g.shape[1]+2*pad
    al=np.zeros((h,w,1),np.float32);al[pad:-pad,pad:-pad,0]=g[...,3]/255;tn=np.zeros((h,w,3),np.float32);tn[pad:-pad,pad:-pad]=g[...,2::-1];p=np.float32([226,217,198])*(1-al)+tn*al*.9
    q=np.random.default_rng(len(n));bo=np.array([(6+q.uniform(-4,4),5+q.uniform(-4,4)),(w*.5,4+q.uniform(-3,3)),(w-7+q.uniform(-4,4),7+q.uniform(-4,4)),(w-5,h*.55),(w-8+q.uniform(-4,4),h-6+q.uniform(-4,4)),(w*.45,h-4+q.uniform(-3,3)),(7+q.uniform(-4,4),h-7+q.uniform(-4,4))])
    m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.int32(bo)],255,cv2.LINE_AA);M=cv2.getRotationMatrix2D((w/2,h/2),ang,1);M[:,2]+=(cx-w/2,cy-h/2);v=lambda x:cv2.warpAffine(x,np.float32(M),(W,H),flags=cv2.INTER_LINEAR)
    m=v(m);so=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,9],[0,1,13]]),(W,H)),(0,0),11);return v(p.astype(np.uint8)),m,so
def pega_logo(l,t1):  # sobre la última toma: aparece con un fundido corto, quieto
    fn=SHOTS[-1][1]
    def f(t,u,n,d):
        k=float(suave((t-t1)/.3));x=fn(t,u,n,d);c,m,so=l;g=lambda y,z:cv2.merge([cv2.convertScaleAbs(y,alpha=z)]*3);x=cv2.multiply(x,255-g(so,.6*k),scale=1/255);q=g(m,k);return cv2.add(cv2.multiply(x,255-q,scale=1/255),cv2.multiply(c,q,scale=1/255))
    SHOTS[-1][1]=f;SHOTS[-1][2]+=' + '+l_n[id(l)]
l_n={}
def L_(n,*k): l=logo(n,*k);l_n[id(l)]=n;return l

_g=lambda l,w,h:[[(x/w,y/h) for x,y in q] for q in l]
AUTOS=_g([[(180,285),(187,240),(215,212),(290,218),(375,238),(440,268),(470,310),(472,372)],[(465,382),(440,390),(390,398),(355,378),(280,345),(225,340),(190,325),(182,300)],[(98,135),(100,112),(150,75),(168,85),(165,98),(250,110),(320,120),(355,160),(352,205),(290,222),(240,200),(160,190),(122,170),(125,150)],[(308,60),(312,40),(345,35),(420,50),(490,75),(518,110),(520,145),(440,160),(400,130),(340,115),(312,95)]],574,430)
AUTOS23=_g([[(525,120),(540,92),(590,95),(612,130),(615,230),(600,270),(540,265),(522,230),(524,135)],[(455,95),(520,88),(525,130),(495,235),(470,248),(410,240),(410,210),(450,105)],[(195,160),(230,85),(270,45),(305,45),(300,75),(255,180),(200,180)]],640,285)
SELLO=_g([[(125,137),(78,80),(80,55),(100,35),(140,40),(192,98)],[(125,137),(248,78),(300,95),(390,190),(478,280)],[(476,284),(385,398),(250,260),(130,145)]],574,430)
TROMPOS=[[(x/640,y/426) for x,y in q] for q in (arco(357,220,56,58,-150,190,40),arco(357,220,21,22,-60,280,20),arco(473,265,59,57,-120,220,40),arco(473,265,21,21,-60,280,20))]
RASTI=_g([arco(290,303,109,91,-140,200,40),arco(100,310,58,54,-60,285,30),[(525,214),(502,208),(490,235),(482,258),(465,255),(470,230),(455,215),(435,235),(440,268),(485,270),(500,236)],arco(172,174,42,33,-90,255,24)],587,430)
SHOTS=[]  # (inicio, función(t,u,n), archivos, cita, banda oscura abajo)
def S(t0,fn,arch_='',cita=None,pie=False): SHOTS.append([t0,fn,arch_,cita,pie])
def F(t0,n,z=(1.03,1.10),c=(.5,.5),c2=None,caja=None,k=1.,cita=None,encima=None,color=False,calca=None,**q):
    if calca:  # (dibujos en 0-1 de la foto, inicio, duración): se mueve con el acercamiento
        g=I(n,caja,**q);M0=encuadre(*g.shape[:2],z=z[0],cx=c[0],cy=c[1],wob=0);CT=figura([(np.asarray(l,float)*g.shape[1::-1])@M0[:,:2].T+M0[:,2] for l in calca[0]],0,0,1,calca[1],calca[2],9,4);CV=[x.v for x in CT];Mi=np.linalg.inv(np.r_[M0,[[0,0,1]]])
    def f(t,u,m,d):
        e=u/d;d2=c2 or c;kk=dict(z=z[0]+(z[1]-z[0])*e,cx=c[0]+(d2[0]-c[0])*e,cy=c[1]+(d2[1]-c[1])*e,n=m);x=baja(arch(I(n,caja,**q),**kk),k)
        if color:x=colorea(x,tinte(n,caja),t,**kk)
        if calca:
            A=np.r_[encuadre(*g.shape[:2],**kk),[[0,0,1]]]@Mi
            for y,v in zip(CT,CV):y.v=[(p@A[:2,:2].T+A[:2,2],w) for p,w in v]
            x=tinta(x,CT,t)
        for T,col in encima or[]:x=tinta(x,T,t,col)
        return x
    S(t0,f,n,cita)
def Cl(t0,r,ss,cj,v=1.,seg=4.,z=1.03,encima=None,cita=None,k=1.,color=False,calca=None):
    # calca: ([(x,y,rx,ry) en 0-1 del primer cuadro],inicio,duración,segundos que se lo sigue)
    i=len(SHOTS);el=[];RA=[]
    if calca:h=calca[3] if len(calca)>3 else None;RA=[rastro(el,calca[1]+.25*j,calca[2],sale=h and t0+h-.35,cual=j) for j in range(len(calca[0]))]
    def f(t,u,m,d):
        x=baja(arch(V(i,t,r,ss,seg,cj,v),z=z+.02*u,n=m),k)
        if color:q=tintev(i,r,ss,seg,cj,v);x=colorea(x,q[min(max(int((t-T0S[i])*FPS),0),len(q)-1)],t,z=z+.02*u,n=m)
        if RA:
            if not el:q=V(i,t,r,ss,seg,cj,v);el.extend(sigue(_c[i],x_*2080,y_*1170,rx*2080,ry*1170,hasta=h and int(h*FPS)) for x_,y_,rx,ry in calca[0])
            M=encuadre(H+90,W+160,z=z+.02*u,n=m)
            for g in RA:x=g(x,t,int((t-T0S[i])*FPS),M)
        for T,col in encima or[]:x=tinta(x,T,t,col)
        return x
    S(t0,f,r,cita)
def D(t0,n,cita,va,vb,marcas=(),dur=1.,caja=None,arch_=None):
    # va, vb: (centro x, centro y, ancho visible) en píxeles del documento; marcas: (x0,y0,x1,t0,t1)
    g=Doc(n,caja) if isinstance(n,str) else n
    def pos(e): return [va[j]+(vb[j]-va[j])*e for j in range(3)]
    x,y,an=vb;s=W/an;TT=[raya((p-x)*s+W/2,(q-y)*s+H/2,(r-x)*s+W/2,(q-y)*s+H/2-3,t1,t2,9) for p,q,r,t1,t2 in marcas]
    def f(t,u,m,d):
        cx,cy,an=pos(suave(u/dur));s=W/an;fr=DUO[cv2.warpAffine(g,np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]]),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderValue=12)]
        return tinta(fr,TT,t,ACENTO)
    S(t0,f,'doc-'+n+'.png' if isinstance(n,str) else arch_,cita,True)
C11,C13,CR12='Clarín, 12/8/2011','Clarín, 11/8/2013','El Cronista, 2/8/2012';LY='Cámara Contencioso Administrativo Federal, «Lyon Toys», 19/12/2012, en Mercojuris'

CAR=(110,64,748,422);BB,CB=12.,'Aviso de Barbie en Cartoon Network, abril de 2005'
# ---- arranque
# portada: es el primer cuadro, ya completa. La voz hace la pregunta; el título queda debajo y no se lee
TITULO='Juguetes 2005-2015'
def renglon(s,cx,y,h):  # centrado, dibujado desde antes del segundo 0
    T=escribe(s,0,y,h,-9,1,w=12);x=[p[:,0] for q in T for p,_ in q.v];d=cx-(min(map(np.min,x))+max(map(np.max,x)))/2
    for q in T:q.v=[(p+[d,0],w) for p,w in q.v]
    return T
T0=renglon('¿QUIÉN TE ROBÓ',960,215,150)+renglon('LOS JUGUETES',960,450,150)+renglon('DE TU INFANCIA?',960,685,150)
LIN0=[Trazo([(1262,398),(1380,388),(1540,402),(1700,392),(1945,405)],J['G'][0]+.75,J['G'][1]-.2,14,5,1.4,9)]
def e0(t,u,n,d):
    f=cv2.GaussianBlur(baja(arch(I('jugueteria-francia-2008.jpg',gama=1.2),z=1.6+.03*u,cy=.42,n=n),.42),(0,0),9);f=tinta(tinta(f,T0,t),LIN0,t,ACENTO)
    return sobre(f,CREMA,letra(TITULO,58,960,925))
S(0,e0,'jugueteria-francia-2008.jpg')
Cl(a(0,-.1),JET,5.9,(107,60,747,420),1.,2.6,1.02,cita='Beyblade, en Jetix, agosto de 2004')
tl=tele(a(0,1.35),1.5);LOGO=foto(B+'tv-jetix-2004-logo.png',(110,20,810,414),gama=.9,lo=20,hi=99.7,mx=235)
S(a(0,1.75),lambda t,u,n,d:tl(PAPEL.copy(),t,cam(LOGO,z=1.02+.05*u,n=n,wob=.4)[:, :],suave((u-.1)/.4)),'tele-sylvania.jpg + tv-jetix-2004-logo.png','Jetix, agosto de 2004')
F(a(1,-.1),'beyblade-torneo-2012.jpg',(1.05,1.28),(.62,.55),mx=235,calca=(TROMPOS,a(1,.1),1.2))
pt=partes(a(1,1.9),1.75);S(a(1,1.85),lambda t,u,n,d:pt(t),'beyblade-partes.jpg')
F(a(1,4.05),'puerto-nuevo-2012-6.jpg',(1.05,1.14))
Cl(a(2,-.1),BEY,108,(120,90,760,450),2.,2.5,calca=([(.6,.38,.14,.17)],a(2,.1),.9))
EQ=[Trazo([(900,270),(1810,880)],a(2,2.45),a(2,2.75),24,9,1.8,9),Trazo([(1800,250),(890,900)],a(2,2.85),a(2,3.15),24,9,1.8,9)]
Cl(a(2,1.95),BEY,174,(320,150,800,420),1.,2.8,k=.8,encima=[(EQ,ACENTO)],calca=([(.69,.52,.13,.15)],a(2,1.8),.6))
ab=arbolito(a(2,4.15),1.2);S(a(2,4.2),lambda t,u,n,d:ab(t),'arbol.jpg')
c1=colores(a(2,5.9),2.1);SU=[Trazo([(-20,790),(500,778),(1100,786),(1940,770)],a(2,5.85),a(2,7.4),12,6,1.5,9)]
S(a(2,5.72),lambda t,u,n,d:c1(tinta(PAPEL.copy(),SU,t,ACENTO),t),'caballitos-colores.png')
CH=figura(CHICO,380,300,5.4,a(3,0),1.5,w=11,pulso=4);PI=[Trazo([(-20,795),(420,835),(1100,838),(1940,820)],a(3,-.3),a(3,.95),12,6,1.5,9)]
F(a(3,-.15),'vidriera-autitos-2011.jpg',(1.02,1.1),(.5,.75),caja=(690,40,1600,1130),k=.62,mx=200,encima=[(PI,ACENTO),(CH,CREMA)])
F(a(4,-.15),'kirchner-2007.jpg',(1.02,1.2),(.7,.5),k=.5,mx=235,encima=[(escribe('2005',560,330,400,a(4,.7),.95,w=24,pulso=6),CREMA)])
RES=cv2.convertScaleAbs(foto(B+'resolucion-485-2005.png',(0,200,3000,2700),gama=1.3),alpha=.86);R485='Resolución 485/2005'
D(a(4,3.95),RES,R485,(1100,420,2100),(1530,440,2750),[(1359,462,2190,a(4,5.4),a(4,6.9))],.8,arch_='resolucion-485-2005.png')
q=cv2.imdecode(np.fromfile(B+'certificado-res485-2005.jpg',np.uint8),0);q=cv2.resize(q,None,fx=3.2,fy=3.2,interpolation=cv2.INTER_CUBIC);q=cv2.LUT(cv2.GaussianBlur(q,(0,0),1.2),np.clip((np.arange(256)-90)*2.,0,255).astype(np.uint8))
CER=np.full((q.shape[0]+850,W),14,np.uint8);x0=(W-q.shape[1])//2;CER[150:150+q.shape[0],x0:x0+q.shape[1]]=(q*.78+8).astype(np.uint8)
CC='Modelo oficial del certificado, Resolución 485/2005'
S(a(4,7.8),lambda t,u,n,d:arch(CER,z=1.0+.02*u,cy=.15+.09*suave(u/1.7),n=n),'certificado-res485-2005.jpg',CC,True)
F(a(4,9.5),'puerto-nuevo-2012-4.jpg',(1.03,1.13));Cl(a(4,12.3),POR,77,(0,0,1920,1080),1.,2.2)
def circulo(t0):
    th=np.linspace(0,1,70);an_=-2.4+th*2*np.pi*1.15;ra=1+.09*th+.04*np.sin(2*an_);return [Trazo(np.c_[1374+ra*285*np.cos(an_),548+ra*80*np.sin(an_)],t0,t0+.75,12,4,1.4,5)]
def cert(t0,tc):
    CI=circulo(tc);S(t0,lambda t,u,n,d:tinta(arch(CER,z=1.,cy=.5+.229*suave(u/.6),n=0,wob=0),CI,t,ACENTO),'certificado-res485-2005.jpg',CC,True)
cert(a(4,13.2),a(4,13.75))
# ---- motivo oficial
D(a(5,-.15),RES,R485,(1530,440,2750),(1100,440,1950),[(453,462,1340,a(5,2.6),a(5,3.7))],2.4,arch_='resolucion-485-2005.png')
F(a(5,4.),'puerto-nuevo-2012-2.jpg',(1.03,1.12));F(a(5,6.5),'ar-puerto-infobae12.jpg',(1.02,1.1),(.5,.55))
F(a(5,8.5),'ar-puerto-nacion12.jpg',(1.04,1.12));Cl(a(5,10.2),POR,57,(0,0,1920,1080),1.,4.)
F(a(6,-.15),'rasti-junior-2012.jpg',(1.03,1.12));Cl(a(6,2.8),'tv-cartoon-2005.mp4',5.2,CAR,1.,3.2,cita='Tanda de Cartoon Network, 2005');F(a(6,4.95),'ar-jug-gaceta19.jpg',(1.02,1.1),(.5,.35))
Cl(a(6,7.1),'monedas-1962.mp4',0,(0,60,640,420),1.,4.5)
Cl(a(6,10.85),BEY,614,(0,0,800,450),2.,3.4,calca=([(.67,.55,.125,.17)],a(6,10.75),.5,.85))  # la mano se lo lleva
# ---- 2011
D(a(7,-.15),'clarin2011L',C11,(880,660,1760),(850,700,1700),[],3.)
F(a(7,3.),'barbie-2017.jpg',(1.05,1.18),(.6,.4))
F(a(7,5.4),'doc-clarin2011L.png',(1.02,1.08),(.4,.5),caja=(26,972,1774,1846),cita=C11);pega_logo(L_('logo-clarin.png',430,1590,250,-4),a(7,5.55))
D(a(7,7.35),'clarin2011L',C11,(700,690,1400),(700,690,1400),[(26,672,1005,a(7,7.45),a(7,8.0))])
F(a(7,8.3),'lego-local-2012.jpg',(1.05,1.1));F(a(7,8.75),'hotwheels.jpg',(1.05,1.1),calca=(AUTOS,a(7,8.75),.5));Cl(a(7,9.5),'tv-barbie-2005.mp4',BB,(0,90,960,630),1.,1.8,cita=CB)
F(a(8,-.15),'mattel-2012.jpg',(1.03,1.12))
D(a(8,3.4),'clarin2011L',C11,(900,3560,1700),(900,3600,1500),[(1143,3562,1475,a(8,4.1),a(8,4.8)),(300,3622,505,a(8,4.9),a(8,5.4)),(300,3682,730,a(8,7.5),a(8,8.6))],1.)
F(a(9,-.15),'ar-jug-tn21.jpg',(1.03,1.1));F(a(9,2.1),'ar-jug-clarin17.jpg',(1.03,1.1),(.35,.5));F(a(9,3.9),'giorgi-2011.jpg',(1.05,1.15),(.6,.45))
c2=verde(a(9,6.0),2.0);S(a(9,5.85),lambda t,u,n,d:c2(PAPEL.copy(),t),'caballito-verde.png')
# ---- 2012
D(a(10,-.15),'cronista2012',CR12,(850,1060,1700),(790,1070,1560),[(440,1116,860,a(10,3.2),a(10,4.2))],1.4);pega_logo(L_('logo-cronista.png',560,1490,250,3),a(10,.2))
Cl(a(10,4.9),POR,96,(0,0,1920,1080),1.,3.6,k=.6)
D(a(10,7.6),'cronista2012',CR12,(840,2560,1680),(800,2590,1600),[(14,2790,1420,a(10,8.8),a(10,9.8))],1.)
F(a(11,-.15),'doc-cronista2012.png',(1.02,1.1),(.55,.45),caja=(16,1332,1782,2320),cita=CR12);pega_logo(L_('logo-cronista.png',520,1540,240,-3),a(11,.05))
D(a(11,2.35),'clarin2013L',C13,(890,2110,1500),(890,2110,1400),[(1000,2080,1480,a(11,3.3),a(11,4.1)),(300,2140,1370,a(11,4.4),a(11,5.6)),(300,2200,480,a(11,5.6),a(11,5.9))],1.)
F(a(12,-.15),'ar-rasti-nacion.jpg',(1.03,1.1));F(a(12,2.3),'ar-rasti-c26b.png',(1.03,1.12),(.5,.4))
F(a(12,4.6),'ar-rasti-iprof.jpg',(1.02,1.08),k=.5,encima=[(escribe('11',690,280,430,a(12,4.85),.6,w=24,pulso=6),CREMA)])
F(a(12,7.3),'ar-rasti-clarin1.jpg',(1.02,1.1),k=.5,encima=[(escribe('90',620,280,430,a(12,7.75),.7,w=24,pulso=6),CREMA)])
F(a(12,9.75),'ar-rasti-cronista.jpg',(1.03,1.1),(.5,.4))
D(a(12,11.3),'clarin2011L',C11,(890,6780,1500),(890,6780,1400),[(790,6772,1487,a(12,11.9),a(12,12.8)),(300,6832,890,a(12,12.9),a(12,13.8))],1.)
F(a(13,-.15),'ar-jug-p12.jpg',(1.02,1.12));F(a(13,2.25),'jugueteria-francia-2008.jpg',(1.04,1.16),(.5,.45))
# propio: el precio que sube y el paquete
PES=lambda x,y,h,t0:escribe('S',x,y,h,t0,.35,w=max(9,h/22),pulso=4)+[Trazo([(x+h*.3,y-h*.14),(x+h*.29,y+h*1.14)],t0+.3,t0+.5,max(9,h/22),4,1.4,9)]
PE=PES(330,640,170,a(13,4.6))+PES(760,480,290,a(13,5.))+PES(1270,250,440,a(13,5.4))
S(a(13,4.5),lambda t,u,n,d:tinta(PAPEL.copy(),PE,t))
PQ=figura([[(12,38),(13,97),(89,95),(88,37),(11,39)],[(6,24),(7,39),(95,37),(94,22),(5,25)],[(44,24),(45,96)],[(56,24),(56,95)],[(50,23),(34,4),(20,6),(26,19),(49,23)],[(51,23),(64,3),(81,5),(74,19),(50,23)]],560,130,8.,a(13,6.25),1.35,w=11,pulso=4)
S(a(13,6.2),lambda t,u,n,d:tinta(PAPEL.copy(),PQ,t))
c3=casero(a(13,8.2),1.2);S(a(13,8.05),lambda t,u,n,d:c3(t),'caballito-casero-2026.png')
# ---- Justicia
F(a(14,-.15),'tribunales-2019.jpg',(1.03,1.12))
D(a(14,3.9),'lyon','Mercojuris, 21/2/2013',(790,980,1580),(790,1000,1500),[(975,1066,1365,a(14,5.1),a(14,5.7))],1.)
F(a(15,-.15),'tribunales-galeria-1910.jpg',(1.03,1.12));F(a(15,2.9),'ar-corte-herald23.jpg',(1.03,1.14));D(a(15,5.95),RES,R485,(1530,440,2750),(1100,430,1950),[(790,420,2075,a(15,7.6),a(15,8.8))],1.,arch_='resolucion-485-2005.png')
D(a(16,-.15),'lyon',LY,(790,1000,1560),(810,2590,1450),[(1063,2566,1300,a(16,3.6),a(16,4.3))],3.4)
PL=escribe('ABRIL 2009',330,190,170,a(16,5.5),1.2,w=15,pulso=4);PM=escribe('JUNIO 2010',330,620,170,a(16,8.2),1.2,w=15,pulso=4);PN=[Trazo([(1700,280),(1790,420),(1690,560),(1000,500),(380,540),(230,640),(300,700)],a(16,6.8),a(16,8.2),12,6,1.5,9)]
S(a(16,5.45),lambda t,u,n,d:tinta(tinta(mezcla(PAPEL,arch(CER,z=1.3,cy=.3,n=n),.22),PL+PM,t),PN,t,ACENTO),'certificado-res485-2005.jpg')
M4=escribe('400',150,150,230,a(17,.45),.8,w=18,pulso=5)+escribe('DÍAS',720,250,130,a(17,1.2),.5,w=12);M4L=[Trazo([(150,450),(900,458),(1780,448)],a(17,1.5),a(17,2.7),16,5,1.4,9)]
M6=escribe('60',150,590,230,a(17,5.9),.5,w=18,pulso=5)+escribe('DÍAS',540,690,130,a(17,6.35),.4,w=12);M6L=[Trazo([(150,885),(394,888)],a(17,6.8),a(17,7.2),16,4,1.4,9)]
pla=lambda t,u,n,d:tinta(tinta(PAPEL.copy(),M4+M6,t),M4L+M6L,t,ACENTO)
S(a(17,-.15),pla);Cl(a(17,3.1),POR,115,(0,0,1920,1080),1.,2.8);S(a(17,5.),pla)
D(a(17,7.85),'lyon',LY,(810,2500,1580),(810,2620,1450),[(584,2674,1035,a(17,10.4),a(17,11.4))],2.6)
D(a(18,-.15),'res11','Resolución 11/2013',(700,330,1400),(630,340,1220),[(70,386,1136,a(18,1.9),a(18,3.2))],1.4)
# ---- vuelven
F(a(19,-.15),'ar-import-infobae13.jpg',(1.03,1.12),color=True);F(a(19,3.3),'lego-2008.jpg',(1.03,1.1),color=True);F(a(19,4.5),'hotwheels-2023.jpg',(1.03,1.1),color=True,calca=(AUTOS23,a(19,4.5),.8));Cl(a(19,5.8),'tv-barbie-2005.mp4',8.5,(0,90,960,630),1.,1.8,cita=CB,color=True)
Cl(a(19,6.9),BEY,61,(150,40,790,400),1.6,2.8,color=True,calca=([(.39,.61,.075,.09),(.62,.665,.075,.09)],a(19,7.),.7))
F(a(20,-.15),'puerto-nuevo-2012-1.jpg',(1.03,1.12),color=True)
D(a(20,2.3),'clarin2013L',C13,(880,680,1760),(860,700,1720),[(543,770,795,a(20,3.),a(20,4.1))],1.2);pega_logo(L_('logo-clarin.png',430,1590,250,4),a(20,2.5))
Cl(a(20,5.),POR,131,(0,0,1920,1080),1.,3.6,color=True)
Cl(a(21,-.15),POR,18,(0,0,1920,1080),1.,3.6);F(a(21,2.5),'ar-moreno-rtve13.jpg',(1.03,1.12),(.5,.4));F(a(21,4.95),'ar-puerto-cda.jpg',(1.03,1.12))
D(a(21,7.4),'omc','Organización Mundial del Comercio, caso DS438',(800,780,1760),(800,780,1640),[(325,768,1590,a(21,10.3),a(21,11.4)),(90,868,865,a(21,11.4),a(21,12.2))],1.4)
# ---- Beyblade
Cl(a(22,-.15),BEY,722,(0,0,800,450),1.2,3.2,calca=([(.645,.45,.19,.3)],a(22,.1),1.1));Cl(a(22,2.7),BEY,1118,(0,0,800,450),.55,3.2,calca=([(.49,.5,.15,.17)],a(22,2.8),.8));Cl(a(22,4.5),BEY,152,(80,90,720,450),1.2,4.6,calca=([(.485,.63,.15,.17)],a(22,4.7),1.))
D(a(23,-.15),'clarin2013L',C13,(890,1420,1760),(890,2790,1500),[(960,2867,1480,a(23,2.9),a(23,3.7)),(300,2927,1020,a(23,3.7),a(23,4.5))],1.6)
D(a(24,-.15),'clarin2013L',C13,(890,2790,1500),(890,2770,1330),[(1085,2748,1480,a(24,.1),a(24,1.6)),(300,2807,1350,a(24,2.0),a(24,4.9))],1.)
HA=escribe('HABÍA',130,170,190,a(25,.5),.7,w=16);NO_=escribe('NO',1300,640,230,a(25,2.6),.45,w=20,pulso=5)
def e25(t,u,n,d):
    g=arch(I('ar-jug-infobae17.jpg'),z=1.05+.02*u,n=n);k=1-.93*suave((t-a(25,1.9))/.5);return tinta(tinta(baja(g,.75*k),HA,t),NO_,t,ACENTO)
S(a(25,-.15),e25,'ar-jug-infobae17.jpg')
F(a(26,-.15),'barbie-1964.jpg',(1.05,1.25),(.55,.4));F(a(26,3.05),'rasti.jpg',(1.05,1.12),calca=(RASTI,a(26,3.1),1.));F(a(26,4.3),'ar-rasti-c26a.png',(1.03,1.1),(.5,.4));Cl(a(26,5.5),POR,4,(0,0,1920,1080),1.,3.4);F(a(26,7.75),'puerto-ba-2017-b.jpg',(1.02,1.1),caja=(2380,560,3840,1381))
F(a(27,-.15),'sello-2019.jpg',(1.15,1.4),mx=215);cert(a(27,2.7),a(27,3.1))
F(a(28,-.15),'hacienda-2010.jpg',(1.3,1.2),(.5,.45))
c4=gris(a(28,1.75),1.9);LF=[Trazo([(1940,420),(1640,470),(1330,360),(1130,390)],a(28,2.6),a(28,3.9),12,6,1.5,9)]
S(a(28,1.6),lambda t,u,n,d:tinta(c4(PAPEL.copy(),t),LF,t,ACENTO),'caballito-gris.png')

T0S=[s[0] for s in SHOTS];assert all(x<y for x,y in zip(T0S,T0S[1:])),[i for i in range(1,len(T0S)) if T0S[i]<=T0S[i-1]]
def escena(i,t): fin=T0S[i+1] if i+1<len(SHOTS) else DUR;return SHOTS[i][1](t,t-T0S[i],int(t*FPS),fin-T0S[i])
PIE=np.repeat(np.repeat((255*(1-.8*suave((np.arange(H)-760)/170))*(1-.93*suave((120-np.arange(H))/45))).astype(np.uint8)[:,None,None],W,1),3,2)
CIT=np.repeat(np.repeat((255*(1-.6*suave((110-np.arange(H))/70))).astype(np.uint8)[:,None,None],W,1),3,2);ULT={}
def cuadro(n):
    t=n/FPS;i=max(k for k in range(len(T0S)) if t>=T0S[k]-1e-6);f=escena(i,t);u=t-T0S[i]
    if i and u<.2:
        if i not in ULT:ULT.clear();ULT[i]=escena(i-1,T0S[i]-1/FPS)
        f=mezcla(ULT[i],f,suave((u+.03)/.2))
    f=final(f,n);ci,pie=SHOTS[i][3:]
    if pie or ci:f=cv2.multiply(f,PIE if pie else CIT,scale=1/255)
    if ci:f=sobre(f,(214,206,190),cv2.convertScaleAbs(letra(ci,34,44,42,'lm'),alpha=.9))
    for p,q_,s in ST:
        if p<=t<q_:f=subtitulo(f,s);break
    return baja(f,min(1,(DUR-t)/.6)) if t>DUR-.6 else f
if __name__=='__main__':
    if sys.argv[1]=='lista':
        for i,s in enumerate(SHOTS):print(i,f'{s[0]:.2f}',s[2],'|',s[3] or '')
        for p,q,s in ST:print(f'{p:.2f} {q:.2f} {q-p:.2f} {len(s)} {s}')
    elif sys.argv[1]=='planilla':  # material.csv: qué se ve, cuándo y de dónde salió
        import csv
        D_={r['archivo'].split('/')[1]:r for r in csv.DictReader(open(RAIZ+'/biblioteca/indice.csv',encoding='utf-8-sig'))};mm=lambda t:f'{int(t)//60}:{int(t)%60:02d}'
        w=csv.writer(open(AQ+'/material.csv','w',encoding='utf-8-sig',newline=''),delimiter=';');w.writerow(['desde','hasta','qué se ve','archivo','origen','enlace','fecha real','licencia','cita en pantalla'])
        for i,s in enumerate(SHOTS):
            z=[mm(s[0]),mm(T0S[i+1] if i+1<len(SHOTS) else DUR)]
            for x in (s[2].split(' + ') if s[2] else ['']):
                r=D_[x] if x else None;w.writerow(z+([r['titulo'],'biblioteca/'+r['archivo'],r['origen'],r['enlace'],r['fecha_real'],r['licencia']] if r else ['Dibujo propio','','','','',''])+[s[3] or ''])
    elif sys.argv[1]=='hoja':
        r=sys.argv[3].split('-') if len(sys.argv)>3 and '-' in sys.argv[3] else None;fin=T0S[1:]+[DUR]
        T=[T0S[k]+(fin[k]-T0S[k])*.85 for k in range(int(r[0]),min(int(r[1]),len(T0S)))] if r else [T0S[int(x[1:])]+(fin[int(x[1:])]-T0S[int(x[1:])])*.85 if x[0]=='e' else float(x) for x in sys.argv[3].split(',')];o=[]
        for t in T:
            j=cv2.resize(cuadro(int(t*FPS)),(640,360),interpolation=cv2.INTER_AREA);cv2.putText(j,f'{t:.1f}',(570,20),0,.5,(255,255,0),1);o.append(j)
        while len(o)%3:o.append(o[0]*0)
        cv2.imencode('.jpg',np.vstack([np.hstack(o[k:k+3]) for k in range(0,len(o),3)])[...,::-1])[1].tofile(sys.argv[2])
    else:  # con un quinto dato, solo los primeros segundos: parte k total salida.mp4 15
        k,tt=int(sys.argv[2]),int(sys.argv[3]);N=int(min(DUR,float(sys.argv[5]) if len(sys.argv)>5 else DUR)*FPS);r=range(N*k//tt,N*(k+1)//tt)
        p=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','2','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for n in r:p.stdin.write(cuadro(n).tobytes())
        p.stdin.close();sys.exit(p.wait())
