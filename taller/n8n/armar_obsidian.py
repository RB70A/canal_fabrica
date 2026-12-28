# Arma 2-obsidian.json: cada minuto le pregunta a taller/servicio.py si Agus pidió o decidió algo en Obsidian, y llama a Claude solo si hace falta crear.
import json,os
AQ=os.path.dirname(os.path.abspath(__file__));N=[];C={}
def nodo(n,tipo,v,x,y,p,**mas): N.append(dict(id='c2-%02d'%len(N),name=n,type='n8n-nodes-base.'+tipo,typeVersion=v,position=[x,y],parameters=p,**mas));return n
def une(a,b,s=0):
    m=C.setdefault(a,{'main':[]})['main']
    while len(m)<=s:m.append([])
    m[s].append(dict(node=b,type='main',index=0))
def pide(n,accion,x,y,cuerpo,falla=True):
    nodo(n,'httpRequest',4.2,x,y,dict(method='POST',url='http://host.docker.internal:8765/accion/'+accion,authentication='genericCredentialType',genericAuthType='httpHeaderAuth',sendBody=True,specifyBody='json',jsonBody=cuerpo,options=dict(timeout=5400000)),credentials=dict(httpHeaderAuth=dict(id='canalservicio001',name='Servicio local del canal')),**(dict(onError='continueErrorOutput') if falla else {}))
    if falla: une(n,'Anotar la falla',1)
    return n
def cond(izq,der=None):
    op=dict(type='boolean',operation='true',singleValue=True) if der is None else dict(type='string',operation='equals')
    return dict(options=dict(caseSensitive=True,leftValue='',typeValidation='loose',version=2),combinator='and',conditions=[dict(id='a',leftValue=izq,rightValue=der or '',operator=op)])
def si(n,izq,x,y): return nodo(n,'if',2.2,x,y,dict(conditions=cond(izq),looseTypeValidation=True,options={}))
def cartel(t,x,y,w,h,c): N.append(dict(id='c2-%02d'%len(N),name='Cartel %d'%len(N),type='n8n-nodes-base.stickyNote',typeVersion=1,position=[x,y],parameters=dict(content=t,width=w,height=h,color=c)))
V="={{ { video: $json.video } }}";P=240
cartel('## Canal: se maneja desde Obsidian\nCada minuto mira la bóveda. Etiqueta `#guion` en una idea: Claude escribe. Casillas `aprobar` y `corregir` en el guion: decidís vos.\n**Amarillo:** pasos que llaman a Claude. Si no hay nada pendiente, no se gasta nada.',-60,-380,2700,1060,7)
nodo('Cada minuto','scheduleTrigger',1.2,0,100,dict(rule=dict(interval=[dict(field='minutes',minutesInterval=1)])))
pide('¿Agus pidió algo?','pendientes',P,100,'={{ {} }}',False)
nodo('Una tarea','splitOut',1,2*P,100,dict(fieldToSplitOut='tareas',options={}))
T=['escribir','corregir','aprobar','seguir','avisar']
nodo('¿Qué pidió?','switch',3.2,3*P,100,dict(rules=dict(values=[dict(conditions=cond('={{ $json.tarea }}',t),renameOutput=True,outputKey=t) for t in T]),options={}))
pide('Escribir guion y fuentes','guion',4*P,-200,'={{ { idea: $json.idea } }}')
pide('Corregir con sus notas','corregir',4*P,0,'={{ { video: $json.video, agus: true } }}')
pide('Anotar que aprobó','aprobar',4*P,200,V)
pide('Control de escritura','control_guion',5*P,0,V)
si('¿Pasa las reglas?','={{ $json.pasa }}',6*P,0)
pide('Verificar cada dato','verificar',7*P,-100,V)
si('¿Todo con fuente?','={{ $json.pasa }}',8*P,-100)
si('¿Agus ya lo aprobó?','={{ $json.aprobando }}',9*P,-200)
pide('Marcar guion aprobado','aprobar_guion',9*P+120,-20,V)
si('¿Puede corregirlo solo?','={{ $json.reintentar }}',8*P,150)
pide('Corregir solo (2 veces máximo)','corregir',7*P,250,V)
pide('Avisar en Obsidian','avisar',10*P,150,V)
nodo('Anotar la falla','httpRequest',4.2,8*P,450,dict(method='POST',url='http://host.docker.internal:8765/accion/fallo',authentication='genericCredentialType',genericAuthType='httpHeaderAuth',sendBody=True,specifyBody='json',jsonBody="={{ { motivo: String($json.error?.message || $json.error || 'sin detalle').slice(0,300) } }}",options={}),credentials=dict(httpHeaderAuth=dict(id='canalservicio001',name='Servicio local del canal')))
une('Cada minuto','¿Agus pidió algo?');une('¿Agus pidió algo?','Una tarea');une('Una tarea','¿Qué pidió?')
for i,d in enumerate(['Escribir guion y fuentes','Corregir con sus notas','Anotar que aprobó','Control de escritura','Avisar en Obsidian']):une('¿Qué pidió?',d,i)
for a in ['Escribir guion y fuentes','Corregir con sus notas','Anotar que aprobó','Corregir solo (2 veces máximo)']:une(a,'Control de escritura')
une('Control de escritura','¿Pasa las reglas?');une('¿Pasa las reglas?','Verificar cada dato');une('¿Pasa las reglas?','¿Puede corregirlo solo?',1)
une('Verificar cada dato','¿Todo con fuente?');une('¿Todo con fuente?','¿Agus ya lo aprobó?');une('¿Todo con fuente?','¿Puede corregirlo solo?',1)
une('¿Agus ya lo aprobó?','Marcar guion aprobado');une('¿Agus ya lo aprobó?','Avisar en Obsidian',1);une('Marcar guion aprobado','Avisar en Obsidian')
une('¿Puede corregirlo solo?','Corregir solo (2 veces máximo)');une('¿Puede corregirlo solo?','Avisar en Obsidian',1)
for n in list(N):
    if n['name'] in ('Escribir guion y fuentes','Corregir con sus notas','Control de escritura','Verificar cada dato','Corregir solo (2 veces máximo)'):cartel('**Claude**',n['position'][0]-40,n['position'][1]-55,180,175,3)
cartel('**Acá va Telegram**\nFalta el bot de Agus',10*P-40,340,220,120,4)
N.sort(key=lambda n:'sticky' not in n['type'])
json.dump([dict(id='canalobsidian001',name='Canal 2: manejado desde Obsidian',active=False,nodes=N,connections=C,settings=dict(executionOrder='v1',timezone='America/Argentina/Buenos_Aires',saveDataSuccessExecution='none',saveDataErrorExecution='all'))],open(AQ+'/2-obsidian.json','w',encoding='utf8'),ensure_ascii=False,indent=1);print(len(N),'nodos')
