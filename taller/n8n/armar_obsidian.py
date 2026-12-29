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
V="={{ { video: $json.video } }}";P=250
x=lambda k:k*P
A,B,D,F=0,620,1240,1900     # las cuatro filas: guion, video, después de aprobado, lo que falta
# entrada
nodo('Cada minuto','scheduleTrigger',1.2,x(0),B,dict(rule=dict(interval=[dict(field='minutes',minutesInterval=1)])))
pide('¿Hay algo para hacer?','pendientes',x(1),B,'={{ {} }}',False)
nodo('Una tarea','splitOut',1,x(2),B,dict(fieldToSplitOut='tareas',options={}))
T=['escribir','corregir','aprobar','seguir','avisar','producir','post','copia']
nodo('¿Qué toca?','switch',3.2,x(3),B-60,dict(rules=dict(values=[dict(conditions=cond('={{ $json.tarea }}',t),renameOutput=True,outputKey=t) for t in T]),options={}))
une('Cada minuto','¿Hay algo para hacer?');une('¿Hay algo para hacer?','Una tarea');une('Una tarea','¿Qué toca?')
# 1. el guion
pide('Escribir el guion','guion',x(5),A-150,'={{ { idea: $json.idea } }}')
pide('Corregir con las notas de Agus','corregir',x(5),A,'={{ { video: $json.video, agus: true } }}')
pide('Anotar que aprobó','aprobar',x(5),A+150,V)
pide('Corregir la ortografía','ortografia',x(6),A,V)
pide('Control de escritura','control_guion',x(7),A,V)
si('¿Pasa las reglas?','={{ $json.pasa }}',x(8),A)
pide('Verificar cada dato','verificar',x(9),A-100,V)
si('¿Todo con fuente?','={{ $json.pasa }}',x(10),A-100)
si('¿Agus ya lo aprobó?','={{ $json.aprobando }}',x(11),A-100)
pide('Marcar guion aprobado','aprobar_guion',x(12),A-150,V)
si('¿Puede corregirlo solo?','={{ $json.reintentar }}',x(10),A+150)
pide('Corregir solo (2 veces máximo)','corregir',x(8),A+200,V)
# el aviso y las fallas, a la derecha de todo
pide('Preparar el aviso','avisar',x(16),B,V)
pide('Avisar por Telegram','telegram',x(17),B,'={{ { video: $json.video, mensaje: $json.mensaje } }}',False);une('Preparar el aviso','Avisar por Telegram')
nodo('Anotar la falla','httpRequest',4.2,x(16),D,dict(method='POST',url='http://host.docker.internal:8765/accion/fallo',authentication='genericCredentialType',genericAuthType='httpHeaderAuth',sendBody=True,specifyBody='json',jsonBody="={{ { motivo: String($json.error?.message || $json.error || ($json.guia ? 'la guía ' + $json.guia + ' no tiene camino en n8n' : 'sin detalle')).slice(0,300) } }}",options={}),credentials=dict(httpHeaderAuth=dict(id='canalservicio001',name='Servicio local del canal')))
for i,d in enumerate(['Escribir el guion','Corregir con las notas de Agus','Anotar que aprobó','Corregir la ortografía','Preparar el aviso']):une('¿Qué toca?',d,i)
for a in ['Escribir el guion','Corregir con las notas de Agus','Anotar que aprobó','Corregir solo (2 veces máximo)']:une(a,'Corregir la ortografía')
une('Corregir la ortografía','Control de escritura')
une('Control de escritura','¿Pasa las reglas?');une('¿Pasa las reglas?','Verificar cada dato');une('¿Pasa las reglas?','¿Puede corregirlo solo?',1)
une('Verificar cada dato','¿Todo con fuente?');une('¿Todo con fuente?','¿Agus ya lo aprobó?');une('¿Todo con fuente?','¿Puede corregirlo solo?',1)
une('¿Agus ya lo aprobó?','Marcar guion aprobado');une('¿Agus ya lo aprobó?','Preparar el aviso',1);une('Marcar guion aprobado','Preparar el aviso')
une('¿Puede corregirlo solo?','Corregir solo (2 veces máximo)');une('¿Puede corregirlo solo?','Preparar el aviso',1)
# 2. el video. Un nodo por guía de estilo: de ahí sale cada formato hacia sus destinos
G=[srv.lee_guia(os.path.basename(f)[:-3]) for f in sorted(glob.glob(os.path.join(srv.RAIZ,'fichas','lineas','[0-9]*.md')))]
def elige(n,campo,vals,a,b): return nodo(n,'switch',3.2,a,b,dict(rules=dict(values=[dict(conditions=cond('={{ $json.%s }}'%campo,v),renameOutput=True,outputKey=v) for v in vals]),options=dict(fallbackOutput='extra',renameFallbackOutput='sin camino')))
elige('¿Qué guía de estilo usa?','guia',[g['guia'] for g in G],x(5),B);une('¿Qué toca?','¿Qué guía de estilo usa?',5)
for i,g in enumerate(G):
    n='Guía '+g['guia'];nodo(n,'noOp',1,x(6),B+i*150,{},notes=g['orientada_a']+'. Sale: '+srv.sale(g['guia']),notesInFlow=True)
    une('¿Qué guía de estilo usa?',n,i);une(n,'Generar la voz')
nodo('Guía sin camino en n8n','noOp',1,x(6),B+max(1,len(G))*150+60,{});une('¿Qué guía de estilo usa?','Guía sin camino en n8n',len(G));une('Guía sin camino en n8n','Anotar la falla')
pide('Generar la voz','voz',x(7),B,V);si('¿Salió la voz?','={{ $json.pasa }}',x(8),B);une('Generar la voz','¿Salió la voz?');une('¿Salió la voz?','Preparar el aviso',1)
pide('Armar las escenas','escenas',x(9),B,V);une('¿Salió la voz?','Armar las escenas')
pide('Elegir la música','musica',x(10),B,V);une('Armar las escenas','Elegir la música')
pide('Buscar las imágenes','archivo',x(11),B,V,horas=4);N[-1].update(notes='Primero internet; lo ya bajado, solo si no aparece nada',notesInFlow=True);une('Elegir la música','Buscar las imágenes')
# nada le llega a Agus sin pasar el control (28/12/2026): lo malo se cambia o se reemplaza solo, y no se le pregunta (29/12/2026)
pide('Control de las imágenes','control',x(12),B,V,horas=4);N[-1].update(notes='Cambia o reemplaza lo malo. No pregunta',notesInFlow=True);une('Buscar las imágenes','Control de las imágenes')
si('¿Pasan las imágenes?','={{ $json.pasa }}',x(13),B);une('Control de las imágenes','¿Pasan las imágenes?');une('¿Pasan las imágenes?','Preparar el aviso',1)
pide('Armar el video','render',x(13),B+190,V,horas=10);une('¿Pasan las imágenes?','Armar el video')
pide('Poner la música','mezcla',x(14),B+190,V);une('Armar el video','Poner la música')
pide('Control final','control',x(15),B+190,V);une('Poner la música','Control final');une('Control final','Preparar el aviso')
# 3. después de aprobado, y el mantenimiento
pide('Escribir el texto del post','post',x(5),D,V);une('¿Qué toca?','Escribir el texto del post',6);une('Escribir el texto del post','Preparar el aviso')
pide('Copia de seguridad','copia',x(5),D+190,'={{ {} }}');N[-1].update(notes='Una por día, en D:. Guarda las últimas 5',notesInFlow=True);une('¿Qué toca?','Copia de seguridad',7)
# 4. lo que falta, dibujado en su lugar. No hace nada: no está unido al camino que trabaja
FALTA=[('Falta: clips','De 30 a 90 segundos, horizontal y vertical'),('Falta: agenda','Día y hora; nunca dos veces el mismo video')]
for k,(n,t) in enumerate(FALTA): nodo(n,'noOp',1,x(5+k),F,{},notes=t,notesInFlow=True)
une('Falta: clips','Falta: agenda')
nodo('Un camino por destino','splitOut',1,x(7),F,dict(fieldToSplitOut='salidas',include='selectedOtherFields',fieldsToInclude='video, canal, guia',options={}));une('Falta: agenda','Un camino por destino')
elige('¿A dónde sale?','salidas.destino',srv.DESTINOS,x(8),F);une('Un camino por destino','¿A dónde sale?')
for i,d in enumerate(srv.DESTINOS): nodo(d+' (sin conectar)','noOp',1,x(9),F-150+i*130,{});une('¿A dónde sale?',d+' (sin conectar)',i)
OTROS=[('Falta: medir y reporte semanal','Vistas y retención, los lunes por Telegram'),('Falta: mejora continua','Qué corrige Agus y qué regla propone; él decide'),('Falta: aviso de reclamos','Se prepara la respuesta; la envía Agus'),('Falta: limpiar el disco','Cada video pesa unos 6 GB'),('Falta: temas automáticos','Recién en el nivel 3')]
for k,(n,t) in enumerate(OTROS): nodo(n,'noOp',1,x(11+k),F,{},notes=t,notesInFlow=True)
cartel('## Fábrica de videos\nCada minuto pregunta si hay algo para hacer y lo hace. Si no hay nada, no gasta.\n\nSe decide por Telegram y se escribe en Obsidian.\n**Amarillo:** pasos que usan Claude.',x(0)-60,B-330,x(4)-20,560,7)
cartel('## 1. El guion\nLo escribe, lo corrige solo y busca una fuente para cada dato. Agus lo aprueba en Telegram.',x(5)-70,A-330,x(8)+40,720,5)
cartel('## 2. El video\nVoz, escenas, música, imágenes y armado. Si una imagen no sirve la cambia sola; si no hay, la reemplaza. Agus recibe el video ya controlado: lo aprueba, o dice el minuto y se rehace solo esa escena.',x(5)-70,B-190,x(11)-30,650,4)
cartel('## 3. Después de aprobado\nEl texto del post llega por Telegram, para copiar. No se publica nada.',x(5)-70,D-150,x(4),530,6)
cartel('## 4. Lo que falta\nNada de esto trabaja todavía.',x(5)-70,F-290,x(11)-30,700,3)
for n in list(N):
    if n['name'] in ('Escribir el guion','Corregir con las notas de Agus','Corregir la ortografía','Control de escritura','Verificar cada dato','Corregir solo (2 veces máximo)','Armar las escenas','Buscar las imágenes','Control de las imágenes','Armar el video','Escribir el texto del post'):n['notes']='Claude. '+n.get('notes','') if n.get('notes') else 'Claude';n['notesInFlow']=True;cartel('',n['position'][0]-35,n['position'][1]-25,170,165,1)
N.sort(key=lambda n:'sticky' not in n['type'])
json.dump([dict(id='canalobsidian001',name='Fábrica de videos',active=False,nodes=N,connections=C,settings=dict(executionOrder='v1',timezone='America/Argentina/Buenos_Aires',errorWorkflow='canalalarma00001',saveDataSuccessExecution='none',saveDataErrorExecution='all'))],open(AQ+'/2-obsidian.json','w',encoding='utf8'),ensure_ascii=False,indent=1);print(len(N),'nodos')
# la alarma: si el flujo se corta por algo que no previmos, avisa por Telegram
N=[];C={}
nodo('Se cortó un flujo','errorTrigger',1,0,0,{});pide('Avisar por Telegram','telegram',P,0,"={{ { mensaje: 'n8n se cortó en «' + $json.workflow.name + '»: ' + String($json.execution?.error?.message || $json.trigger?.error?.message || 'sin detalle').slice(0,300) } }}",False);une('Se cortó un flujo','Avisar por Telegram')
json.dump([dict(id='canalalarma00001',name='Alarma de la fábrica',active=False,nodes=N,connections=C,settings=dict(executionOrder='v1',timezone='America/Argentina/Buenos_Aires'))],open(AQ+'/3-alarma.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
