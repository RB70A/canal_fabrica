# Tramo 1. Uso: tramo1.py hoja salida.jpg t1,t2,...  |  tramo1.py parte k total salida.mp4
import sys,os,json,subprocess
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'../../taller'))
from dibujo import *
B=RAIZ+'/biblioteca/juguetes/';J=json.load(open(AQ+'/audio/tramo1.json'));O,DUR=J['O'],J['DUR'];a=lambda k,s:O[k]+s
MAR=json.load(open(AQ+'/audio/tomas/marcas.json',encoding='utf8'))
SUB=[['¿Te acordás de Beyblade?','¿Te acordás cuando lo veías','en Cartoon Network?'],
['¿Te acordás lo buenos que estaban','los que vos mismo podías armar?','¿Esos Beyblade que eran importados?'],
['¿Y te acordás que de un día para el otro,','ya no se conseguían más esos trompos','que pedimos en Navidad','y en su lugar nos empezaron a regalar','los caballitos saltarines?'],
['Quizás vos eras muy chico','para acordarte, pero:'],
['En agosto de 2005,','el gobierno de Néstor Kirchner','crea un trámite nuevo:','el Certificado de Importación de Juguetes.','A partir de ese momento,','todos los juguetes que venían de afuera','necesitarían un permiso previo','para entrar al país.']]
ST=[]
for k,(fr,to) in enumerate(zip(SUB,J['tomas'])):
    w=MAR[to+'.wav'];assert sum(len(x.split()) for x in fr)==len(w),(to,sum(len(x.split()) for x in fr),len(w));i=0
    for x in fr:
        n=len(x.split());ST.append([a(k,w[i][1])-.05,a(k,w[i+n-1][2])+.25,x]);i+=n
for p,q in zip(ST,ST[1:]): p[1]=min(p[1],q[0]) if q[0]-p[1]<.35 and q[0]<=p[1] else (q[0] if q[0]-p[1]<.35 else p[1])
BEY=B+'beyblade-lento-2015.webm';POR=B+'puerto-cork-2022.webm'
TC=[0,a(0,-.1),a(0,2.05),a(1,-.1),a(1,1.95),a(1,4.05),a(2,-.1),a(2,1.95),a(2,4.2),a(2,5.72),a(3,-.15),a(4,-.15),a(4,1.95),a(4,3.95),a(4,7.8),a(4,9.5),a(4,12.3),a(4,13.2),DUR]
CR={1:'Video: GolhaMedia, CC BY-SA 4.0',2:'Video: GolhaMedia, CC BY-SA 4.0',3:'Foto: Fuerza Aérea de EE. UU., 2012',5:'Video ilustrativo: puerto de Cork, Filming Cork, CC BY 3.0',6:'Video: GolhaMedia, CC BY-SA 4.0',7:'Foto: Fuerza Aérea de EE. UU., 2012',10:'Foto ilustrativa: Ingolfson, 2011',11:'Foto: Presidencia de la Nación, 2007, CC BY 2.0',12:'Foto: Presidencia de la Nación, 2007, CC BY 2.0',13:'Resolución 485/2005, InfoLEG',14:'Modelo oficial del certificado, Resolución 485/2005',15:'Video ilustrativo: puerto de Cork, Filming Cork, CC BY 3.0',16:'Foto ilustrativa: Dvortygirl, CC BY 4.0',17:'Modelo oficial del certificado, Resolución 485/2005'}
CL={0:(BEY,95,2.6,(0,50,570,371),2.),1:(BEY,97,2.4,(130,60,610,330),2.),2:(BEY,58,3.4,(150,40,790,400),2.),5:(POR,.5,2.9,(300,0,1600,731),1.5),6:(BEY,108,2.5,(120,90,760,450),2.),15:(POR,97,3.2,(300,150,1900,1050),1.5)}
_c={}
def C(i):
    if i not in _c: r,s,n,cj,v=CL[i];_c.clear();_c[i]=clip(r,s,n,cj,v)
    return _c[i]
TOR=foto(B+'beyblade-torneo-2012.jpg',mx=235);KIR=foto(B+'kirchner-2007.jpg',mx=235);VID=foto(B+'vidriera-autitos-2011.jpg',(690,40,1600,1130),mx=200);SEL=foto(B+'sello-2019.jpg',mx=215)
RES=cv2.convertScaleAbs(foto(B+'resolucion-485-2005.png',(0,200,3000,1890),gama=1.3),alpha=.86)
q=cv2.imdecode(np.fromfile(B+'certificado-res485-2005.jpg',np.uint8),0);q=cv2.resize(q,None,fx=3.2,fy=3.2,interpolation=cv2.INTER_CUBIC);q=cv2.LUT(cv2.GaussianBlur(q,(0,0),1.2),np.clip((np.arange(256)-90)*2.,0,255).astype(np.uint8))
CER=np.full((q.shape[0]+850,W),14,np.uint8);x0=(W-q.shape[1])//2;CER[150:150+q.shape[0],x0:x0+q.shape[1]]=(q*.78+8).astype(np.uint8)
LIN0=[Trazo([(1420,300),(1640,400),(1730,540),(1700,650),(1640,705)],1.15,1.75,12,6,1.5,9)]
T0=escribe('LO QUE PEDISTE',110,180,120,.1,.75,w=11)+escribe('LO QUE HABÍA',110,730,120,.75,.65,w=11);H0=figura(CABALLITO,1230,580,4.4,.2,1.0,w=8,pulso=3)
TV=figura(TELE,520,110,8.4,TC[2]-.7,1.3,w=11,pulso=5);TR=figura(TROMPO,560,70,8,TC[4]+.05,1.5,w=10,pulso=4);FL=[Trazo([(1420,y0),(1330,y0+6),(1290,y0+3)],t,t+.18,8,3) for y0,t in ((245,TC[4]+1.0),(475,TC[4]+1.2),(760,TC[4]+1.4))]
EQ=[Trazo([(470,190),(1450,850)],a(2,2.45),a(2,2.75),24,9,1.8,9),Trazo([(1440,170),(500,870)],a(2,2.85),a(2,3.15),24,9,1.8,9)]
AR=figura(ARBOL,600,70,7.6,TC[8],1.15,w=10,pulso=4);CA=figura(CABALLITO,560,60,8.1,a(2,6.0),2.1,w=12,pulso=5);SU=[Trazo([(-20,815),(500,800),(1100,812),(1940,790)],a(2,5.85),a(2,7.4),12,6,1.5,9)]
CH=figura(CHICO,380,300,5.4,TC[10]+.15,1.5,w=11,pulso=4);PI=[Trazo([(-20,795),(420,835),(1100,838),(1940,820)],TC[10]-.3,TC[10]+1.1,12,6,1.5,9)]
AN=escribe('2005',560,330,400,a(4,.7),.95,w=24,pulso=6)
SB=[Trazo([(548,495),(1000,499),(1440,494)],a(4,5.4),a(4,6.9),9,2,1.3,9)]
th=np.linspace(0,1,70);an_=-2.4+th*2*np.pi*1.15;ra=1+.09*th+.04*np.sin(2*an_)
CI=[Trazo(np.c_[1374+ra*285*np.cos(an_),548+ra*80*np.sin(an_)],a(4,13.75),a(4,14.5),12,4,1.4,5)]
def escena(i,t):
    u=t-TC[i];n=int(t*FPS);D_=TC[i+1]-TC[i] if i+1<len(TC) else 2
    if i in CL: c=C(i);k=min(max(int(u*FPS),0),len(c)-1)
    if i==0:
        f=PAPEL.copy();f[:535]=baja(arch(c[k],z=1.03,cy=.6,n=n),.62)[270:805];f[531:539]=(10,8,8)
        return tinta(tinta(f,T0+H0,t),LIN0,t,ACENTO)
    if i in(1,6): return arch(c[k],z=1.03+.03*u,n=n)
    if i==2:
        f=PAPEL.copy();x,y,w,h=560,246,680,510;v=cam(c[k],z=1.1,n=n);v=cv2.resize(v[:,240:1680],(w,h),interpolation=cv2.INTER_AREA);m=np.zeros((h,w),np.uint8);cv2.rectangle(m,(34,34),(w-34,h-34),255,68);cv2.rectangle(m,(40,40),(w-40,h-40),255,-1);m=cv2.GaussianBlur(m,(0,0),5)
        f[y:y+h,x:x+w]=sobre(f[y:y+h,x:x+w],(0,0,0),m);ff=f[y:y+h,x:x+w].astype(np.float32);al=(m[...,None]/255*suave(u/.5+.3));f[y:y+h,x:x+w]=(ff*(1-al)+DUO[v]*al).astype(np.uint8)
        return tinta(f,TV,t)
    if i==3: return arch(TOR,z=1.05+.12*u,cx=.62,cy=.55,n=n)
    if i==4: return tinta(tinta(PAPEL.copy(),TR,t),FL,t,ACENTO)
    if i in(5,15): return arch(c[k],z=1.02+.02*u,n=n)
    if i==7: return tinta(baja(arch(TOR,z=1.5+.03*u,cx=.64,cy=.55,n=n),1-.6*suave((t-a(2,2.6))/1.4)),EQ,t,ACENTO)
    if i==8: return tinta(PAPEL.copy(),AR,t)
    if i==9: return tinta(tinta(PAPEL.copy(),SU,t,ACENTO),CA,t)
    if i==10: return tinta(tinta(baja(arch(VID,z=1.02+.03*u,cy=.75,n=n),.62),PI,t,ACENTO),CH,t)
    if i==11: return tinta(baja(arch(KIR,z=1.02+.03*u,cx=.7,cy=.5,n=n),.5),AN,t)
    if i==12: return arch(KIR,z=1.75+.12*u,cx=.735,cy=.55,n=n)
    if i==13:
        e=suave((t-a(4,4.6))/.8);z=1.25+.2*e;f=arch(RES,z=1.25+.4*e,cx=.25+.335*e,cy=.17+.09*e,n=0,wob=0)
        return tinta(f,SB,t,ACENTO)
    if i==14: return arch(CER,z=1.0+.02*u,cy=.15+.09*suave(u/1.7),n=n)
    if i==16: return arch(SEL,z=1.1+.08*u,cx=.5,cy=.5,n=n)
    e=suave(u/.6);return tinta(arch(CER,z=1.,cy=.5+.229*e,n=0,wob=0),CI,t,ACENTO)
def cuadro(n):
    t=n/FPS;i=max(k for k in range(len(TC)-1) if t>=TC[k]-1e-6);f=escena(i,t);u=t-TC[i]
    if i and u<.2 and i not in(14,): f=mezcla(ULT.get(i) if i in ULT else ULT.setdefault(i,escena(i-1,TC[i]-1/FPS)),f,suave((u+.03)/.2))
    f=final(f,n)
    if i in(13,14,17): f=cv2.multiply(f,PIE,scale=1/255)
    if i in CR: f=sobre(f,(200,192,176),cv2.convertScaleAbs(letra(CR[i],24,40,36,'lm'),alpha=.75))
    for p,q_,s in ST:
        if p<=t<q_: f=subtitulo(f,s);break
    return baja(f,min(1,(DUR-t)/.5)) if t>DUR-.5 else f
ULT={}
PIE=np.repeat(np.repeat((255*(1-.8*suave((np.arange(H)-760)/170))*(1-.75*suave((70-np.arange(H))/40))).astype(np.uint8)[:,None,None],W,1),3,2)
if __name__=='__main__':
    if sys.argv[1]=='hoja':
        T=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [TC[k]+(TC[k+1]-TC[k])*.82 for k in range(len(TC)-1)];o=[cv2.resize(cuadro(int(t*FPS)),(640,360),interpolation=cv2.INTER_AREA) for t in T]
        while len(o)%3:o.append(o[0]*0)
        cv2.imencode('.jpg',np.vstack([np.hstack(o[k:k+3]) for k in range(0,len(o),3)])[...,::-1])[1].tofile(sys.argv[2])
    else:
        k,tt=int(sys.argv[2]),int(sys.argv[3]);N=int(DUR*FPS);r=range(N*k//tt,N*(k+1)//tt)
        p=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','2','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for n in r:p.stdin.write(cuadro(n).tobytes())
        p.stdin.close();sys.exit(p.wait())
