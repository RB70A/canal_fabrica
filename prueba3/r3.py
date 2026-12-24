import sys;_a=sys.argv;sys.argv=['x']
import r2;from r2 import *;sys.argv=_a
from scipy.ndimage import gaussian_filter1d as gf
R3=np.random.default_rng(11)
CH=(226,218,200)
# textura de lapiz graso
def noise(s,k): 
    n=cv2.GaussianBlur(R3.normal(0,1,(H,W)).astype(np.float32),(0,0),s);return n/n.std()
GT=[np.clip(222+noise(.8,0)*20+noise(2.6,0)*30+noise(14,0)*16,0,255).astype(np.uint8) for _ in range(3)]
def dens(p,st=3.):
    p=np.asarray(p,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=max(3,int(d[-1]/st));q=np.linspace(0,d[-1],n);return np.c_[np.interp(q,d,p[:,0]),np.interp(q,d,p[:,1])]
class Tr:   # un trazo hecho a mano, con 3 versiones que se alternan
    def __init__(s,p,t0,t1,w=9,jit=5,boil=1.3,sm=5):
        p=dens(p);n=len(p);p=np.c_[gf(p[:,0],sm,mode='nearest'),gf(p[:,1],sm,mode='nearest')]
        lo=np.c_[gf(R3.normal(0,1,n),22,mode='nearest'),gf(R3.normal(0,1,n),22,mode='nearest')];lo/=max(lo.std(),.1);p=p+lo*jit
        s.v=[];s.t0,s.t1=t0,t1
        for k in range(3):
            b=np.c_[gf(R3.normal(0,1,n),7,mode='nearest'),gf(R3.normal(0,1,n),7,mode='nearest')];b/=max(b.std(),.15)
            ww=gf(R3.normal(0,1,n),12,mode='nearest');ww/=max(ww.std(),.12);ww=np.clip(w*(1+.24*ww),w*.6,w*1.4);e=np.minimum(np.arange(n),n-1-np.arange(n))/8;s.v.append((p+b*boil,np.clip(ww*np.clip(.55+.45*e,0,1),2,None)))
        v=1+.55*gf(R3.normal(0,1,n),15,mode='nearest')/(gf(R3.normal(0,1,n),15,mode='nearest').std()+1e-6)*.6;v=np.clip(v,.35,2);s.c=np.cumsum(v)/v.sum()
    def draw(s,m,t,k):
        u=(t-s.t0)/(s.t1-s.t0)
        if u<=0:return
        p,w=s.v[k];n=len(p) if u>=1 else int(np.searchsorted(s.c,u))
        for i in range(1,n): cv2.line(m,tuple(np.int32(p[i-1]*8)),tuple(np.int32(p[i]*8)),255,max(1,int(round(w[i]))),cv2.LINE_AA,3)
def ink(f,T,t,col,op=.95):
    t=np.floor(t*12)/12;k=int(t*6)%3;m=np.zeros(f.shape[:2],np.uint8)
    for x in T:x.draw(m,t,k)
    if not m.any():return f
    g=GT[k] if m.shape==(H,W) else cv2.resize(GT[k],m.shape[::-1])
    m=cv2.multiply(cv2.GaussianBlur(m,(0,0),.8),g,scale=op/255);return over(f,col,m)
# letras y numeros de trazo (caja 0-1 ancho, 0-1 alto)
arc=lambda cx,cy,rx,ry,a,b,n=14:[(cx+rx*np.cos(x),cy+ry*np.sin(x)) for x in np.linspace(np.radians(a),np.radians(b),n)]
G={'1':[[(.18,.24),(.5,.02),(.47,1)]],'9':[arc(.48,.29,.34,.28,-20,-375)+[(.8,.45),(.7,.75),(.52,1.02)]],'4':[[(.62,.02),(.1,.66),(.92,.63)],[(.66,.4),(.63,1.03)]],
'5':[[(.24,.05),(.2,.46)]+arc(.42,.7,.4,.29,-115,135),[(.22,.05),(.82,.02)]],'6':[[(.74,.02),(.36,.32),(.17,.68)]+arc(.48,.73,.31,.26,190,-175)],
'A':[[(.05,1),(.48,.02),(.93,1)],[(.2,.66),(.8,.63)]],'L':[[(.16,.02),(.14,.98),(.8,.95)]],'E':[[(.82,.05),(.16,.04),(.14,.98),(.84,.95)],[(.16,.5),(.68,.48)]],
'M':[[(.05,1),(.14,.04),(.5,.62),(.86,.03),(.96,1)]],'N':[[(.12,1),(.14,.04),(.82,.98),(.84,.02)]],'I':[[(.5,.03),(.48,.98)]],'O':[arc(.5,.5,.41,.48,-80,-455,26)],
'S':[[(.82,.14),(.5,.01),(.18,.2),(.4,.46),(.74,.62),(.72,.9),(.4,1),(.12,.86)]],'T':[[(.04,.05),(.96,.03)],[(.5,.04),(.48,1)]]}
def write(s,x,y,h,t0,dt,w=9,wd=.62,gap0=.22,jit=2.5):
    T=[];t=t0;n=sum(len(G[c]) for c in s)
    for c in s:
        cw=h*(wd if c not in'1I' else wd*.62);dy=R3.normal(0,h*.05);sc=R3.normal(1,.08);a=np.radians(R3.normal(-2,3.5));gap=gap0*R3.uniform(.7,1.35)
        for st in G[c]:
            p=np.array(st,float);p[:,0]*=cw;p[:,1]*=h*sc;p=np.c_[p[:,0]*np.cos(a)-p[:,1]*np.sin(a),p[:,0]*np.sin(a)+p[:,1]*np.cos(a)]+[x,y+dy]
            T.append(Tr(p,t,t+dt/n*.8,w,jit,1.4,sm=max(2,h/90)));t+=dt/n
        x+=cw+h*gap
    return T
A45=write('1945',500,330,400,.62,1.0,w=24,jit=6);A61=write('1961',560,330,400,10.35,.85,w=24,jit=6)
# mapa a mano: contorno simplificado con pulso flojo
X0=-150
o=CT[::-1].astype(float) if CT[len(CT)//4,0]<CT[0,0] else CT.astype(float)
s=dens(np.r_[o,o[:1]],4);n=len(s);s=np.c_[gf(s[:,0],9,mode='wrap'),gf(s[:,1],9,mode='wrap')];idx=np.linspace(0,n-1,64).astype(int);pt=s[idx]+R3.normal(0,8,(64,2));pt[-1]=pt[0]+[14,-11];pt=np.r_[pt,[pt[1]+[10,8]]]+[X0,0]
cut=int(len(pt)*.47);MAP=[Tr(pt[:cut+1],2.75,3.42,11,3,1.1,4),Tr(pt[cut-1:],3.5,4.15,11,3,1.1,4)]
MAP.append(Tr(pt[6:19]+[7,5],4.2,4.55,8,5,1.1,5))
NAME=write('ALEMANIA',1200,470,92,3.55,1.05,w=10,gap0=.2)
ec=max(cv2.findContours((ME>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0];near=cv2.dilate(MW,np.ones((13,13),np.uint8))[ec[:,1],ec[:,0]]>127
q=np.where(~near)[0];g=np.argmax(np.diff(np.r_[q,q[0]+len(ec)]));k0=q[g];B=np.array([ec[i%len(ec)] for i in range(k0,k0+np.diff(np.r_[q,q[0]+len(ec)])[g])],float)
if B[0,1]>B[-1,1]:B=B[::-1]
B=dens(B,4);B=np.c_[gf(B[:,0],14,mode='nearest'),gf(B[:,1],14,mode='nearest')]+[X0,0];B=np.r_[[B[0]+[6,-46]],B,[B[-1]+[30,16]]]
LIN=[Tr(B,8.7,9.12,13,5,1.6,8),Tr(B[::-1]+[5,3],9.17,9.45,10,8,1.6,10)]
LAB=write('OESTE',330,300,70,20,1,w=9) # reemplazado abajo
LAB=write('OESTE',72,480,84,9.3,.35,w=10)+write('ESTE',1200,360,84,9.55,.35,w=10)
# papel oscuro
PAP=np.clip(np.array(RED)[None,None]*.8+noise(1.2,0)[...,None]*2.2+noise(40,0)[...,None]*2.6,0,255).astype(np.uint8)
for _ in range(170):
    x,y=R3.integers(0,W),R3.integers(0,H);a=R3.random()*6.3;l=R3.integers(8,34);cv2.line(PAP,(int(x),int(y)),(int(x+l*np.cos(a)),int(y+l*np.sin(a))),tuple(int(v) for v in np.array(RED)*(.6+R3.random()*.75)),1,cv2.LINE_AA)
MUROC=clip('b61.mpeg',57.15,1.2,cy=.5)
TC[10]=13.72;PC=(.452,.512)
cc=np.linspace(0,1,60);th=-2.3+cc*2*np.pi*1.17;Rr=1+.1*cc+.05*np.sin(2*th+1)
CIR=[Tr(np.c_[PC[0]*2112+Rr*106*np.cos(th),PC[1]*1188+Rr*128*np.sin(th)],17.28,17.85,10,3,1.3,4)]
old=r2.scene
def scene(i,t):
    u=t-TC[i];n=int(t*FPS)
    if i==0: return dim(ink(dim(foot(C['firma'],u,z=1.02+.03*u,n=n),.6),A45,t,CH),min(1,u/.3))
    if i in(1,6):
        f=ink(PAP,MAP+NAME if i==1 else MAP,t,CH)
        if i==6: f=ink(ink(f,LIN,t,ACC),LAB,t,CH)
        return cam(f,z=1.015,n=n//3*3,wob=.7)
    if i==7: return ink(dim(foot(C['alambre'],u,z=1.02+.04*u,n=n),1-.35*io_((t-10.2)/.3)),A61,t,CH)
    if i==10: return foot(MUROC,u,z=1.02+.07*u,n=n)
    if i==12:
        im=DUO[C['balcon'][min(int(u*FPS),len(C['balcon'])-1)]];return cam(ink(im,CIR,t,ACC),z=1.02+.8*io_(u/1.5),cx=PC[0],cy=PC[1],n=n)
    return old(i,t)
r2.scene=scene;r2.W=W
if __name__=='__main__':
    if sys.argv[1]=='s':
        T=[float(x) for x in sys.argv[2].split(',')];c=3;o=np.zeros(((len(T)+c-1)//c*360,c*640,3),np.uint8)
        for k,t in enumerate(T): o[k//c*360:k//c*360+360,k%c*640:k%c*640+640]=cv2.resize(r2.frame(t),(640,360),interpolation=cv2.INTER_AREA)
        cv2.imwrite('P.jpg',o[...,::-1])
    else:
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i mix3.wav -t {DUR} -c:v libx264 -crf 25 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart tmp.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(int(DUR*FPS)): p.stdin.write(r2.frame(n/FPS).tobytes())
        p.stdin.close();sys.exit(p.wait() or os.rename('tmp.mp4','Prueba de estetica 3.mp4'))
