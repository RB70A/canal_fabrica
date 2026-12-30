# Arma maqueta-3-canales.json: la fábrica terminada (nivel 3, tres canales), para ver y recorrer en n8n.
# Es una maqueta: arranca solo a mano, los pasos no hacen nada y ningún nodo sale a internet.
import json,os
AQ=os.path.dirname(os.path.abspath(__file__));N=[];C={};P=230
def nodo(n,tipo,v,x,y,p=None,nota=''):
    N.append(dict(id='m3-%02d'%len(N),name=n,type='n8n-nodes-base.'+tipo,typeVersion=v,position=[int(x*P),y],parameters=p or {},**(dict(notes=nota,notesInFlow=True) if nota else {})));return n
def une(a,b,s=0):
    m=C.setdefault(a,{'main':[]})['main']
    while len(m)<=s:m.append([])
    m[s].append(dict(node=b,type='main',index=0))
def fila(*ns):
    for a,b in zip(ns,ns[1:]):une(a,b)
paso=lambda n,x,y,nota='':nodo(n,'noOp',1,x,y,nota=nota)
def cond(izq,der,tipo,op): return dict(options=dict(caseSensitive=True,leftValue='',typeValidation='strict',version=2),combinator='and',conditions=[dict(id=op+str(der),leftValue=izq,rightValue=der,operator=dict(type=tipo,operation=op,**(dict(singleValue=True) if tipo=='boolean' else {})))])
decide=lambda n,campo,x,y:nodo(n,'if',2.2,x,y,dict(conditions=cond('={{ $json.%s }}'%campo,'','boolean','true'),options={}))
reparte=lambda n,x,y:nodo(n,'switch',3.2,x,y,dict(rules=dict(values=[dict(conditions=cond('={{ $json.canal }}',k,'number','equals'),renameOutput=True,outputKey='Canal %d'%k) for k in(1,2,3)]),options={}))
def cartel(t,x,y,w,h,color): N.append(dict(id='m3-c%02d'%len(N),name='Cartel %d'%len(N),type='n8n-nodes-base.stickyNote',typeVersion=1,position=[int(x),y],parameters=dict(content=t,width=int(w),height=h,color=color)))
F1,F2,F3,F4,F5=0,680,1220,1760,2580
ancho=9.4*P
for t,y,h in(('## 1. Temas y canales\nCada canal tiene su guía: temas, tono, voz, estética, música y formatos',F1,620),('## 2. Guion\nSe escribe y se corrige solo. Te avisa y tenés tiempo para frenarlo',F2,480),('## 3. Video\nTodo solo, en tu PC, un video por vez',F3,480),('## 4. Publicar\nHermes publica según la agenda, en las cuentas de cada canal',F4,760),('## 5. Medir y aprender\nCuando terminaron los tres canales',F5,480)): cartel(t,-90,y-170,ancho,h,7)
prueba=dict(canales=[dict(canal=k,nombre=n,lo_frenaste=False,guion_pasa=True,video_pasa=True,apruebo_mejora=True) for k,n in((1,'X'),(2,'Facebook e Instagram A'),(3,'YouTube y clips'))])
a=nodo('Empezar (a mano)','manualTrigger',1,0,F1)
r=nodo('Respuestas de prueba','set',3.4,1,F1,dict(mode='raw',jsonOutput=json.dumps(prueba,ensure_ascii=False,indent=2),options={}))
t=paso('Proponer temas',2,F1,'Claude: efemérides, noticias y lo que anduvo');ti=paso('Sumar tus ideas',3,F1,'Obsidian. Pasan primero')
sp=nodo('Un tema por canal','splitOut',1,4,F1,dict(fieldToSplitOut='canales',options={}))
lo=nodo('Un video por vez','splitInBatches',3,5,F1,dict(options={}));gu=reparte('¿Qué guía usa?',6,F1)
G=[paso(n,7.3,y,m) for n,y,m in(('Guía canal 1',F1-20,'X: ensayos de archivo, rojo y lápiz'),('Guía canal 2',F1+140,'Facebook e Instagram A'),('Guía canal 3',F1+300,'YouTube, con clips'))]
es=paso('Escribir el guion',0,F2,'Claude');co=paso('Controlar el guion',1,F2,'Ortografía, reglas y fuentes');d1=decide('¿Pasa los controles?','guion_pasa',2,F2)
cs=paso('Corregirlo solo',3,F2+150,'Claude. No frena');av=paso('Avisarte por Telegram',4,F2,'Con tiempo para frenarlo');d2=decide('VOS: ¿lo frenaste?','lo_frenaste',5,F2);fr=paso('Queda frenado',6.3,F2-20,'Sigue el próximo canal')
V=[paso(n,k,F3,m) for k,(n,m) in enumerate((('Generar la voz','PC'),('Armar las escenas','Claude'),('Elegir la música','PC'),('Buscar las imágenes','PC y Claude'),('Controlar las imágenes','Claude'),('Armar el video','PC'),('Control final','PC')))]
d3=decide('¿Pasa el control final?','video_pasa',7,F3);rh=paso('Rehacer lo que falló',8,F3+150,'Solo esas partes')
tx=paso('Escribir el texto de cada post',0,F4+180,'Claude. Uno por red');ag=paso('Agenda',1,F4+180,'Día y hora de cada cuenta');q=reparte('Hermes: ¿qué canal?',2,F4+180)
S1=[paso('Ensayo para X',3,F4,'Horizontal, 3 a 6 min'),paso('Publicar en X',4,F4)]
S2=[paso('Video para redes',3,F4+180,'Con el formato de cada red'),paso('Publicar en Facebook',4,F4+180),paso('Publicar en Instagram A',5,F4+180,'Cuenta del canal 2')]
S3=[paso('Video largo',3,F4+360,'Horizontal'),paso('Publicar en YouTube',4,F4+360),paso('Sacar los clips',5,F4+360,'Verticales, 30 a 90 s'),paso('Publicar en Shorts',6,F4+360),paso('Publicar en Instagram B',7,F4+360,'Cuenta del canal 3'),paso('Publicar en TikTok',8,F4+360)]
an=paso('Anotar lo publicado',8,F4,'Nunca dos veces el mismo')
M=[paso('Juntar las métricas',0,F5,'Hermes'),paso('Informe semanal',1,F5,'Por Telegram'),paso('Proponer mejoras',2,F5,'Claude, para cada canal')]
d4=decide('VOS: ¿pasa a ser regla?','apruebo_mejora',3,F5);si=paso('Sumarla a la guía del canal',4.3,F5-20,'Vuelve al paso 1');no=paso('Descartarla',4.3,F5+150)
fila(a,r,t,ti,sp,lo);une(lo,M[0],0);une(lo,gu,1)
for k in range(3):une(gu,G[k],k);une(G[k],es)
fila(es,co,d1);une(d1,av,0);une(d1,cs,1);fila(cs,av,d2);une(d2,fr,0);une(d2,V[0],1);une(fr,lo)
fila(*V,d3);une(d3,tx,0);une(d3,rh,1);fila(rh,tx,ag,q)
for k,s in enumerate((S1,S2,S3)):une(q,s[0],k);fila(*s,an)
une(an,lo);fila(*M,d4);une(d4,si,0);une(d4,no,1)
cartel('### Cómo leerlo\nLos pasos que dicen **VOS** son tuyos. Lo demás sale solo.\n\n**Es una maqueta:** no escribe, no gasta y no publica nada.\n\nPara probar otros caminos, cambiá las respuestas de un canal en «Respuestas de prueba» y tocá «Execute workflow».',-520,F1-170,390,330,5)
json.dump([dict(id='canalmaqueta0003',name='La fábrica terminada: 3 canales (maqueta)',active=False,nodes=N,connections=C,settings=dict(executionOrder='v1'),pinData={})],open(AQ+'/maqueta-3-canales.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(sum('sticky' not in n['type'] for n in N),'pasos')
