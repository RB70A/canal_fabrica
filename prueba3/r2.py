import cv2,numpy as np,subprocess,sys,os,re,io,cairosvg
sys.path.insert(0,'.')
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,30;DUR=21.0
SER='/tmp/eb-garamond-latin-500-normal.ttf'
CREAM=(232,222,202);RED=(66,14,18);ACC=(196,34,30)
ease=lambda x:1-(1-np.clip(x,0,1))**3
io_=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
def clip(f,ss,d,g=1.15,cy=.42,yad=True,lo=3,hi=99,mx=225):
    n=int(d*FPS)+2
    vf=('yadif,' if yad else '')+'crop=iw*0.93:ih*0.95:iw*0.045:ih*0.025,fps=30,hqdn3d=2:2:5:5,scale=2112:1584:flags=lanczos,format=gray'
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',f,'-vf',vf,'-frames:v',str(n),'-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,1584,2112);y=int((1584-1188)*cy);a=a[:,y:y+1188]
    l,h=np.percentile(a[::8,::8,::8],[lo,hi]);x=np.arange(256);lut=(np.clip((x-l)/(h-l),0,1)**g*mx).astype(np.uint8)
    return np.array([cv2.LUT(i,lut) for i in a])
D,L=np.array((9,10,13)),np.array((222,214,197));tt=np.arange(256)[:,None]/255;DUO=(D*(1-tt)+L*tt).astype(np.uint8)
rng=np.random.default_rng(3)
wv=np.cumsum(rng.normal(0,.5,(900,2)),0);wv-=np.array([np.convolve(wv[:,k],np.ones(25)/25,'same') for k in(0,1)]).T
def cam(img,z=1.,cx=.5,cy=.5,n=0,rot=0,wob=1.):
    h,w=img.shape[:2];s=z*W/w;M=cv2.getRotationMatrix2D((cx*w,cy*h),rot,s);dx,dy=wv[n%900]*wob
    ox=np.clip(W/2,W-(w*(1-cx))*s,cx*w*s);oy=np.clip(H/2,H-(h*(1-cy))*s,cy*h*s)
    M[:,2]+=[ox-cx*w+dx,oy-cy*h+dy];return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def foot(c,u,**k):
    i=min(int(u*FPS),len(c)-1);return DUO[cam(c[i],**k)]
def mix(a,b,k): return cv2.addWeighted(a,1-k,b,k,0)
def dim(a,k): return cv2.convertScaleAbs(a,alpha=k)
def over(bg,rgb,al):
    al3=cv2.merge([al]*3);return cv2.add(cv2.multiply(bg,255-al3,scale=1/255),cv2.multiply(np.full_like(bg,rgb),al3,scale=1/255))
def txtmask(s,size,sp=0):
    f=ImageFont.truetype(SER,size);im=Image.new('L',(W,H));ImageDraw.Draw(im).text((W//2,H//2),s,font=f,fill=255,anchor='mm');return np.array(im)
def scalem(m,z,dx=0,dy=0): 
    return cv2.warpAffine(m,np.float32([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)+dy]]),(W,H))
YR={y:txtmask(str(y),430) for y in range(1939,1946)};Y61=txtmask('1961',430)
# mapa
svg=open('../clip/pk/node_modules/@svg-maps/germany/germany.svg').read()
ids=re.findall(r'id="(\w+)"',svg);EAST={'bb','be','mv','sn','st','th'};print(ids)
def mp(keep):
    s=re.sub(r'<path[^>]*?id="(\w+)"[^>]*?/>|<path[^>]*?id="(\w+)".*?</path>',lambda m:m[0].replace('<path','<path fill="#fff" stroke="#fff" stroke-width="1.2"',1) if (m[1] or m[2]) in keep else '',svg,flags=re.S)
    a=np.array(Image.open(io.BytesIO(cairosvg.svg2png(s.encode(),output_height=940))))[...,3];o=np.zeros((H,W),np.uint8);x=(W-a.shape[1])//2;o[70:70+940,x:x+a.shape[1]]=a;return o
ME,MW=mp(EAST),mp(set(ids)-EAST);MA=cv2.morphologyEx(cv2.max(ME,MW),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
CT=max(cv2.findContours((MA>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0]
# frontera interior
bd=cv2.bitwise_and(cv2.dilate((ME>127).astype(np.uint8),np.ones((7,7))),cv2.dilate((MW>127).astype(np.uint8),np.ones((7,7))))*255
REDB=np.full((H,W,3),RED,np.uint8)
tex=cv2.GaussianBlur(rng.normal(0,1,(H//4,W//4)).astype(np.float32),(0,0),3);tex=cv2.resize((tex/tex.std()*5+128).astype(np.uint8),(W,H))
def texd(f): return cv2.addWeighted(f,1,cv2.merge([tex]*3),.5,-64)
def shade(m,d=16):
    s=cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),5);s=cv2.resize(s,(W,H));return np.roll(s,(d,-d),(0,1))
print('clips')
C=dict(firma=clip('a45.mp4',21,2.8,yad=False,g=1.3),gente=clip('jouA.mp4',11.1,2.6),gorra=clip('jouA.mp4',14.3,.9),puerta=clip('docA.mp4',7,1.1,cy=.3,mx=200),puerta2=clip('docA.mp4',14,1,cy=.55,mx=200),
 alambre=clip('w62.mpeg',31.45,2,cy=.6),obrero=clip('b61.mpeg',63.05,.9),mano=clip('b61.mpeg',66.0,1.3),sold=clip('b61.mpeg',78.1,2.6,cy=.75),balcon=clip('b61.mpeg',96.3,1.6,cy=.5),llora=clip('b61.mpeg',106.05,2.9,cy=.25))
# ladrillos
BWD,BHT=274,135;BR=[]
rows=H//BHT
for r in range(rows+1):
    for c in range(-1,W//BWD+1):
        x=c*BWD+(r%2)*BWD//2;y=H-(r+1)*BHT
        n=cv2.GaussianBlur(rng.normal(0,1,(BHT-7,BWD-7)).astype(np.float32),(0,0),1.6);n=n/n.std()*9
        b=np.clip(62+rng.normal(0,9)+n,0,255);b[:5]+=26;b[:,:4]+=14;b[-6:]-=26;b[:,-5:]-=16
        BR.append((x,y,DUO[np.clip(b*1.15,0,255).astype(np.uint8)],r/(rows+1)*.72+rng.random()*.16))
def bricks(f,u):
    f=f.copy()
    for x,y,b,t0 in BR:
        k=(u-t0)/.16
        if k<=0: continue
        yy=int(y-(1-min(k,1)**2)*420);h,w=b.shape[:2]
        if k>=1:
            X0,Y0,X1,Y1=max(x-4,0),max(yy-4,0),min(x+w+4,W),min(yy+h+4,H)
            if X1>X0 and Y1>Y0:f[Y0:Y1,X0:X1]=(10,10,12)
        x0,y0,x1,y1=max(x,0),max(yy,0),min(x+w,W),min(yy+h,H)
        if x1>x0 and y1>y0:f[y0:y1,x0:x1]=b[y0-yy:y1-yy,x0-x:x1-x]
    return f
g0,g1=np.mgrid[0:H,0:W].astype(np.float32);r=np.hypot((g1-W/2)/(W/2),(g0-H/2)/(H/2));VIG=cv2.merge([(np.clip(1-.5*np.clip(r-.35,0,None)**1.5,0,1)*255).astype(np.uint8)]*3)
GR=[]
for i in range(8):
    n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.9);GR.append(cv2.merge([np.clip(n/n.std()*6+24,0,48).astype(np.uint8)]*3))
TC=[0,2.65,4.85,5.6,6.4,7.4,8.2,10.05,11.9,12.65,13.45,14.62,16.95,18.35,DUR]
def slam(t,t0): return 1+.35*(1-ease((t-t0)/.22))
def scene(i,t):
    u=t-TC[i];n=int(t*FPS)
    if i==0:
        f=dim(foot(C['firma'],u,z=1.02+.03*u,n=n),.55)
        if t>.15:
            y=1939+min(6,int(max(0,(t-.15))/.14));z=slam(t,.99) if y==1945 else 1.0;m=scalem(YR[y],z+.012*u,0,0 if y==1945 else rng.integers(-6,7))
            f=over(f,CREAM,m if t>.99 else (m*.6).astype(np.uint8))
        return dim(f,min(1,u/.3))
    if i==1 or i==6:
        z=1+.022*u if i==1 else 1.05+.02*u
        f=texd(REDB)
        if i==1:
            k=io_(u/.75);p=CT[:max(2,int(len(CT)*k))];fill=io_((u-.55)/.45)
            if fill>0:
                m=(MA*fill).astype(np.uint8);f=over(f,(8,4,5),(shade(MA)*.6*fill).astype(np.uint8));f=over(f,CREAM,m)
            cv2.polylines(f,[p.astype(np.int32)],False,CREAM,5,cv2.LINE_AA)
        else:
            s=t-8.78;k=ease(s/.55);dx=int(120*k)+(int(5*u) if s>0 else 0)
            for m,sg,c in((MW,-1,CREAM),(ME,1,tuple(int(a*(1-k)+b*k) for a,b in zip(CREAM,(22,18,20))))):
                M=cv2.getRotationMatrix2D((W/2,H/2),-sg*3.2*k,1);M[0,2]+=sg*dx;q=cv2.warpAffine(m,M,(W,H))
                f=over(f,(8,4,5),(shade(q)*.6).astype(np.uint8));f=over(f,c,q)
            if -.32<s<.1:
                yy=int(70+940*io_((s+.32)/.32));l=bd.copy();l[yy:]=0;f=over(f,ACC,l)
        sh=rng.integers(-9,10,2)*(1 if i==6 and 0<t-8.78<.22 else 0)
        return cam(f,z=z,n=n,wob=.6)if not sh.any() else np.roll(cam(f,z=z,n=n),tuple(sh),(0,1))
    if i==2: return foot(C['gente'],u,z=1.02+.09*u,n=n)
    if i==3: return foot(C['gorra'],u,z=1.12-.06*u,n=n)
    if i==4: return foot(C['puerta'],u,z=1.0+.08*u,n=n)
    if i==5: return foot(C['puerta2'],u,z=1.1+.08*u,n=n)
    if i==7:
        f=foot(C['alambre'],u,z=1.02+.05*u,n=n)
        if t>10.5: f=over(dim(f,1-.45*ease((t-10.5)/.12)),CREAM,scalem(Y61,slam(t,10.5)+.012*u))
        return f
    if i==8: return foot(C['obrero'],u,z=1.05+.05*u,n=n)
    if i==9: return foot(C['mano'],u,z=1.0+.1*u,n=n)
    if i==10: 
        f=bricks(dim(foot(C['gente'],u+1.1,z=1.0+.03*u,n=n),.9),u);j=rng.integers(-3,4,2) if u<.95 else (0,0);return np.roll(f,tuple(j),(0,1))
    if i==11: return foot(C['sold'],u,z=1.02+.045*u,cx=.45,cy=.7,n=n)
    if i==12:
        k=io_(u/1.4);cx,cy=PC;im=C['balcon'][min(int(u*FPS),len(C['balcon'])-1)];f=cv2.cvtColor(im,cv2.COLOR_GRAY2RGB);f=DUO[im].copy()
        a=np.linspace(0,1,90)[:max(2,int(90*io_((u-.3)/.5)))];th=-2.2+a*2*np.pi*1.13;R=1+.07*a+.03*np.sin(3*th)
        if u>.3: cv2.polylines(f,[np.int32(np.c_[(cx*2112+R*108*np.cos(th))*16,(cy*1188+R*132*np.sin(th))*16])],False,ACC,9,cv2.LINE_AA,4)
        return cam(f,z=1.02+1.0*k,cx=cx,cy=cy,n=n)
    f=foot(C['llora'],u,z=1.02+.035*u,cx=.5,cy=.4,n=n);return dim(f,np.clip((20.75-t)/.6,0,1))
PC=(.452,.512)
DS={3:.16,4:.2,5:.16,8:.13,11:.3,13:.2,2:.2}  # fundidos cortos
def frame(t):
    i=max(k for k in range(len(TC)-1) if t>=TC[k]);f=scene(i,t);d=DS.get(i)
    if d and t-TC[i]<d: f=mix(LAST(i,t),f,io_((t-TC[i])/d))
    f=cv2.multiply(f,VIG,scale=1/255);return cv2.subtract(cv2.add(f,GR[int(t*FPS)//2%8]),(24,24,24,0))
def LAST(i,t): return scene(i-1,t)
if __name__=='__main__':
    if sys.argv[1]=='s':
        T=[float(x) for x in sys.argv[2].split(',')];c=4;o=np.zeros(((len(T)+c-1)//c*270,c*480,3),np.uint8)
        for k,t in enumerate(T): o[k//c*270:k//c*270+270,k%c*480:k%c*480+480]=cv2.resize(frame(t),(480,270),interpolation=cv2.INTER_AREA)
        cv2.imwrite('P.jpg',o[...,::-1])
    else:
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i mix.wav -t {DUR} -c:v libx264 -crf 25 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart tmp.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(int(DUR*FPS)): p.stdin.write(frame(n/FPS).tobytes())
        p.stdin.close();sys.exit(p.wait() or os.rename('tmp.mp4','Prueba de estetica 2.mp4'))
