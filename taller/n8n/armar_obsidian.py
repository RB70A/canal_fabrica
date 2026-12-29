# Arma 2-obsidian.json: cada minuto le pregunta a taller/servicio.py si Agus pidió o decidió algo en Obsidian, y llama a Claude solo si hace falta crear.
import glob,json,os,sys
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'..'));import servicio as srv
N=[];C={}
def nodo(n,tipo,v,x,y,p,**mas): N.append(dict(id='c2-%02d'%len(N),name=n,type='n8n-nodes-base.'+tipo,typeVersion=v,position=[x,y],parameters=p,**mas));return n
def une(a,b,s=0):
    m=C.setdefault(a,{'main':[]})['main']
    while len(m)<=s:m.append([])
    m[s].append(dict(node=b,type='main',index=0))
def pide(n,accion,x,y,cuerpo,falla=True,horas=1.5):
    nodo(n,'httpRequest',4.2,x,y,dict(method='POST',url='http://host.docker.internal:8765/accion/'+accion,authentication='genericCredentialType',genericAuthType='httpHeaderAuth',sendBody=True,specifyBody='json',jsonBody=cuerpo,options=dict(timeout=int(horas*3600000))),credentials=dict(httpHeaderAuth=dict(id='canalservicio001',name='Servicio local del canal')),**(dict(onError='continueErrorOutput') if falla else {}))
    if falla: une(n,'Anotar la falla',1)
    return n
def cond(izq,der=None):
    op=dict(type='boolean',operation='true',singleValue=True) if der is None else dict(type='string',operation='equals')
    return dict(options=dict(caseSensitive=True,leftValue='',typeValidation='loose',version=2),combinator='and',conditions=[dict(id='a',leftValue=izq,rightValue=der or '',operator=op)])
def si(n,izq,x,y): return nodo(n,'if',2.2,x,y,dict(conditions=cond(izq),looseTypeValidation=True,options={}))
def cartel(t,x,y,w,h,c): N.append(dict(id='c2-%02d'%len(N),name='Cartel %d'%len(N),type='n8n-nodes-base.stickyNote',typeVersion=1,position=[x,y],parameters=dict(content=t,width=w,height=h,color=c)))
V="={{ { video: $json.video } }}";P=240
cartel('## Canal: se decide por Telegram\nCada minuto pregunta si alguien pidió algo. Las ideas se escriben en Obsidian; el guion se pide, se corrige y se aprueba con los botones del bot.\n**Amarillo:** pasos que llaman a Claude. Si no hay nada pendiente, no se gasta nada.',-60,-380,2700,1060,7)
nodo('Cada minuto','scheduleTrigger',1.2,0,100,dict(rule=dict(interval=[dict(field='minutes',minutesInterval=1)])))
pide('¿Agus pidió algo?','pendientes',P,100,'={{ {} }}',False)
nodo('Una tarea','splitOut',1,2*P,100,dict(fieldToSplitOut='tareas',options={}))
T=['escribir','corregir','aprobar','seguir','avisar','producir']
nodo('¿Qué pidió?','switch',3.2,3*P,100,dict(rules=dict(values=[dict(conditions=cond('={{ $json.tarea }}',t),renameOutput=True,outputKey=t) for t in T]),options={}))
pide('Escribir guion con la estructura de su guía','guion',4*P,-200,'={{ { idea: $json.idea } }}')
pide('Corregir con sus notas','corregir',4*P,0,'={{ { video: $json.video, agus: true } }}')
pide('Anotar que aprobó','aprobar',4*P,200,V)
pide('Corregir la ortografía','ortografia',5*P,-200,V)
pide('Control de escritura','control_guion',5*P,0,V)
si('¿Pasa las reglas?','={{ $json.pasa }}',6*P,0)
pide('Verificar cada dato','verificar',7*P,-100,V)
si('¿Todo con fuente?','={{ $json.pasa }}',8*P,-100)
si('¿Agus ya lo aprobó?','={{ $json.aprobando }}',9*P,-200)
pide('Marcar guion aprobado','aprobar_guion',9*P+120,-20,V)
si('¿Puede corregirlo solo?','={{ $json.reintentar }}',8*P,150)
pide('Corregir solo (2 veces máximo)','corregir',7*P,250,V)
pide('Avisar en Obsidian','avisar',10*P,150,V)
nodo('Anotar la falla','httpRequest',4.2,8*P,450,dict(method='POST',url='http://host.docker.internal:8765/accion/fallo',authentication='genericCredentialType',genericAuthType='httpHeaderAuth',sendBody=True,specifyBody='json',jsonBody="={{ { motivo: String($json.error?.message || $json.error || ($json.guia ? 'la guía ' + $json.guia + ' no tiene camino en n8n' : 'sin detalle')).slice(0,300) } }}",options={}),credentials=dict(httpHeaderAuth=dict(id='canalservicio001',name='Servicio local del canal')))
une('Cada minuto','¿Agus pidió algo?');une('¿Agus pidió algo?','Una tarea');une('Una tarea','¿Qué pidió?')
for i,d in enumerate(['Escribir guion con la estructura de su guía','Corregir con sus notas','Anotar que aprobó','Corregir la ortografía','Avisar en Obsidian']):une('¿Qué pidió?',d,i)
for a in ['Escribir guion con la estructura de su guía','Corregir con sus notas','Anotar que aprobó','Corregir solo (2 veces máximo)']:une(a,'Corregir la ortografía')
une('Corregir la ortografía','Control de escritura')
une('Control de escritura','¿Pasa las reglas?');une('¿Pasa las reglas?','Verificar cada dato');une('¿Pasa las reglas?','¿Puede corregirlo solo?',1)
une('Verificar cada dato','¿Todo con fuente?');une('¿Todo con fuente?','¿Agus ya lo aprobó?');une('¿Todo con fuente?','¿Puede corregirlo solo?',1)
une('¿Agus ya lo aprobó?','Marcar guion aprobado');une('¿Agus ya lo aprobó?','Avisar en Obsidian',1);une('Marcar guion aprobado','Avisar en Obsidian')
une('¿Puede corregirlo solo?','Corregir solo (2 veces máximo)');une('¿Puede corregirlo solo?','Avisar en Obsidian',1)
# un nodo por guía de estilo: de ahí sale cada formato hacia sus destinos
G=[srv.lee_guia(os.path.basename(f)[:-3]) for f in sorted(glob.glob(os.path.join(srv.RAIZ,'fichas','lineas','[0-9]*.md')))]
Y=820
def elige(n,campo,vals,x,y): return nodo(n,'switch',3.2,x,y,dict(rules=dict(values=[dict(conditions=cond('={{ $json.%s }}'%campo,v),renameOutput=True,outputKey=v) for v in vals]),options=dict(fallbackOutput='extra',renameFallbackOutput='sin camino')))
elige('¿Qué guía de estilo usa?','guia',[g['guia'] for g in G],4*P,Y);une('¿Qué pidió?','¿Qué guía de estilo usa?',5)
pide('Generar la voz','voz',6*P+40,Y,V);si('¿Salió la voz?','={{ $json.pasa }}',7*P+40,Y);une('Generar la voz','¿Salió la voz?');une('¿Salió la voz?','Avisar en Obsidian',1)
pide('Armar las escenas','escenas',8*P+40,Y,V);une('¿Salió la voz?','Armar las escenas')
pide('Elegir la música','musica',9*P+40,Y,V);une('Armar las escenas','Elegir la música')
pide('Buscar y elegir el archivo','archivo',10*P+40,Y,V,horas=4);N[-1].update(notes='Fotos, filmaciones y archivo de medios citado. Años del tema, 10 para cada lado',notesInFlow=True);une('Elegir la música','Buscar y elegir el archivo')
# nada le llega a Agus sin pasar el control (28/12/2026): antes de armar mira cada toma y cambia las malas; al final mide el archivo
pide('Control de las imágenes','control',11*P+40,Y,V,horas=4);une('Buscar y elegir el archivo','Control de las imágenes')
si('¿Pasan las imágenes?','={{ $json.pasa }}',12*P+40,Y);une('Control de las imágenes','¿Pasan las imágenes?');une('¿Pasan las imágenes?','Avisar en Obsidian',1)
pide('Armar el video','render',13*P+40,Y,V,horas=10);une('¿Pasan las imágenes?','Armar el video')
pide('Poner la música','mezcla',14*P+40,Y,V);une('Armar el video','Poner la música')
pide('Control final','control',15*P+40,Y,V);une('Poner la música','Control final');une('Control final','Avisar en Obsidian')
# lo que falta para la fábrica entera, dibujado en su lugar. No hace nada: no está unido al camino que trabaja
Z=Y+640
FALTA=[('Falta: Agus aprueba el video','Botones Aprobar y Pedir cambios en Telegram'),('Falta: rehacer con sus cambios','Solo las escenas que marcó'),('Falta: texto del post','Claude, con las reglas de escritura'),('Falta: clips','De 30 a 90 segundos, horizontal y vertical'),('Falta: agenda','Día y hora; nunca dos veces el mismo video')]
for k,(n,t) in enumerate(FALTA): nodo(n,'noOp',1,6*P+40+k*P,Z,{},notes=t,notesInFlow=True)
for (a,_),(b,_) in zip(FALTA[:1]+FALTA[2:],FALTA[2:]): une(a,b)
nodo('Un camino por destino','splitOut',1,11*P+40,Z,dict(fieldToSplitOut='salidas',include='selectedOtherFields',fieldsToInclude='video, canal, guia',options={}));une('Falta: agenda','Un camino por destino')
elige('¿A dónde sale?','salidas.destino',srv.DESTINOS,12*P+40,Z);une('Un camino por destino','¿A dónde sale?')
OTROS=[('Falta: medir y reporte semanal','Vistas y retención, los lunes por Telegram'),('Falta: aviso de reclamos','Se prepara la respuesta; la envía Agus'),('Falta: copia de seguridad','Cada noche: proyecto, notas y n8n'),('Falta: limpiar el disco','Cada video pesa más de 1 GB'),('Falta: temas automáticos','Recién en el nivel 3')]
for k,(n,t) in enumerate(OTROS): nodo(n,'noOp',1,6*P+40+k*P,Z+230,{},notes=t,notesInFlow=True)
pide('Avisar por Telegram','telegram',11*P,150,'={{ { video: $json.video, mensaje: $json.mensaje } }}',False);une('Avisar en Obsidian','Avisar por Telegram')
for i,g in enumerate(G):
    n='Guía '+g['guia'];nodo(n,'noOp',1,5*P+20,Y+i*200,{},notes=g['orientada_a']+'. Sale: '+srv.sale(g['guia']),notesInFlow=True)
    une('¿Qué guía de estilo usa?',n,i);une(n,'Generar la voz')
nodo('Guía sin camino en n8n','noOp',1,5*P+20,Y+len(G)*200,{});une('¿Qué guía de estilo usa?','Guía sin camino en n8n',len(G));une('Guía sin camino en n8n','Anotar la falla')
for i,d in enumerate(srv.DESTINOS): nodo(d+' (sin conectar)','noOp',1,14*P,Z-200+i*150,{});une('¿A dónde sale?',d+' (sin conectar)',i)
cartel('## Un camino por guía de estilo\nCada guía de `fichas/lineas` dice para qué está orientada y a dónde sale cada formato. El canal de la nota define la guía.\nLa estructura del guion también sale de la guía: el nodo que escribe la recibe con el canal.\nLa música se elige sola apenas están las escenas y se pone con el video armado.\nEl video llega a Telegram solo si pasa los dos controles.',4*P-60,Y-240,3020,740,5)
cartel('## Lo que falta para la fábrica entera\nNada de esto trabaja todavía. No se publica nada.',6*P-20,Z-150,2100,620,4)
for n in list(N):
    if n['name'] in ('Escribir guion con la estructura de su guía','Corregir con sus notas','Corregir la ortografía','Control de escritura','Verificar cada dato','Corregir solo (2 veces máximo)','Armar las escenas','Buscar y elegir el archivo','Control de las imágenes','Armar el video'):cartel('**Claude**',n['position'][0]-40,n['position'][1]-55,180,175,3)
N.sort(key=lambda n:'sticky' not in n['type'])
json.dump([dict(id='canalobsidian001',name='Canal 2: manejado desde Obsidian',active=False,nodes=N,connections=C,settings=dict(executionOrder='v1',timezone='America/Argentina/Buenos_Aires',errorWorkflow='canalalarma00001',saveDataSuccessExecution='none',saveDataErrorExecution='all'))],open(AQ+'/2-obsidian.json','w',encoding='utf8'),ensure_ascii=False,indent=1);print(len(N),'nodos')
# la alarma: si el flujo se corta por algo que no previmos, avisa por Telegram
N=[];C={}
nodo('Se cortó un flujo','errorTrigger',1,0,0,{});pide('Avisar por Telegram','telegram',P,0,"={{ { mensaje: 'n8n se cortó en «' + $json.workflow.name + '»: ' + String($json.execution?.error?.message || $json.trigger?.error?.message || 'sin detalle').slice(0,300) } }}",False);une('Se cortó un flujo','Avisar por Telegram')
json.dump([dict(id='canalalarma00001',name='Canal: alarma',active=False,nodes=N,connections=C,settings=dict(executionOrder='v1',timezone='America/Argentina/Buenos_Aires'))],open(AQ+'/3-alarma.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
