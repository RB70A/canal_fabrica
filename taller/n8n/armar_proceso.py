# Arma proceso-canal.json: maqueta del proceso completo para ver en n8n. Los pasos no hacen nada todavía; las decisiones usan las respuestas de prueba.
import json,os
AQ=os.path.dirname(os.path.abspath(__file__));N=[];C={}
def nodo(n,tipo,v,x,y,p=None,nota=''):
    N.append(dict(id='canal-%02d'%len(N),name=n,type='n8n-nodes-base.'+tipo,typeVersion=v,position=[x,y],parameters=p or {},**(dict(notes=nota,notesInFlow=True) if nota else {})));return n
def une(a,b,s=0):
    m=C.setdefault(a,{'main':[]})['main']
    while len(m)<=s:m.append([])
    m[s].append(dict(node=b,type='main',index=0))
paso=lambda n,x,y,nota='':nodo(n,'noOp',1,x,y,nota=nota)
def decide(n,campo,x,y):
    return nodo(n,'if',2.2,x,y,dict(conditions=dict(options=dict(caseSensitive=True,leftValue='',typeValidation='strict',version=2),combinator='and',conditions=[dict(id=campo,leftValue="={{ $('Respuestas de prueba').first().json."+campo+' }}',rightValue='',operator=dict(type='boolean',operation='true',singleValue=True))]),options={}))
def cartel(t,x,y,w,h,color): N.append(dict(id='cartel-%02d'%len(N),name='Cartel %d'%len(N),type='n8n-nodes-base.stickyNote',typeVersion=1,position=[x,y],parameters=dict(content=t,width=w,height=h,color=color)))
P=220;Y1,Y2,Y3=0,560,1120
# colores de n8n: 3 rojo claro, 4 verde, 5 azul, 7 gris
cartel('## 1. Idea y guion',-60,Y1-140,7*P+420,460,7);cartel('## 2. Fabricar el video\nTodo solo, en tu PC',-60,Y2-140,6*P+620,460,7);cartel('## 3. Publicar y medir',-60,Y3-140,4*P+420,460,7)
a=nodo('Empezar','manualTrigger',1,0,Y1)
r=nodo('Respuestas de prueba','set',3.4,P,Y1,dict(assignments=dict(assignments=[dict(id=c,name=c,type='boolean',value=True) for c in('elijo_idea','control_pasa','apruebo_guion','apruebo_video','publico')]),options={}))
i=paso('Traer ideas de la bóveda',2*P,Y1);d1=decide('VOS: ¿va esta idea?','elijo_idea',3*P,Y1);g=paso('Escribir guion y fuentes',4*P,Y1,'Claude');c=decide('Control: ¿pasa las reglas?','control_pasa',5*P,Y1);d2=decide('VOS: ¿aprobás el guion?','apruebo_guion',6*P,Y1)
g2=paso('Guardar la idea para después',3*P,Y1+190);fr=paso('Frenar y avisarte',5*P,Y1+190);co=paso('Corregir con tus notas',6*P+20,Y1+190,'Claude')
S=[paso(n,k*P,Y2,t) for k,(n,t) in enumerate((('Armar escenas','Claude'),('Generar la voz','PC'),('Juntar archivo','PC'),('Exportar el video','PC'),('Control del video','Claude')))]
d3=decide('VOS: ¿aprobás el video?','apruebo_video',5*P,Y2);rh=paso('Corregir el video con tus notas',5*P+20,Y2+190)
pt=paso('Preparar el post',0,Y3,'Claude');d4=decide('VOS: ¿lo publico?','publico',P,Y3);pu=paso('Publicar en X',2*P,Y3);me=paso('Medir resultados',3*P,Y3);es=paso('Queda guardado, sin publicar',P,Y3+190)
for x,y in((a,r),(r,i),(i,d1),(d1,g),(g,c),(c,d2),(d2,S[0]),(S[0],S[1]),(S[1],S[2]),(S[2],S[3]),(S[3],S[4]),(S[4],d3),(d3,pt),(pt,d4),(d4,pu),(pu,me)):une(x,y)
for x,y in((d1,g2),(c,fr),(d2,co),(d3,rh),(d4,es)):une(x,y,1)
for x,y in((3*P,Y1),(6*P,Y1),(5*P,Y2),(P,Y3)):cartel('**ACÁ DECIDÍS VOS**',x-50,y-60,200,215,3)
cartel('### Cómo leerlo\n**Rojo:** acá decidís vos.\nLa salida **true** es sí; **false** es no.\n\n**Es una maqueta:** los pasos todavía no hacen nada. Para probar otros caminos, cambiá las respuestas en "Respuestas de prueba" y tocá "Execute workflow".',-460,Y1-140,360,300,5)
json.dump([dict(id='canalproceso0001',name='Canal: proceso completo (maqueta)',active=False,nodes=N,connections=C,settings=dict(executionOrder='v1'),pinData={})],open(AQ+'/proceso-canal.json','w',encoding='utf8'),ensure_ascii=False,indent=1);print(len(N),'nodos')
