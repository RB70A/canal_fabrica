# Arma 1-idea-a-guion.json: el primer tramo real del proceso. Cada paso le pide una acción a taller/servicio.py.
import json,os
AQ=os.path.dirname(os.path.abspath(__file__));N=[];C={}
def nodo(n,tipo,v,x,y,p,**mas): N.append(dict(id='c1-%02d'%len(N),name=n,type='n8n-nodes-base.'+tipo,typeVersion=v,position=[x,y],parameters=p,**mas));return n
def une(a,b,s=0):
    m=C.setdefault(a,{'main':[]})['main']
    while len(m)<=s:m.append([])
    m[s].append(dict(node=b,type='main',index=0))
def pide(n,accion,x,y,cuerpo): return nodo(n,'httpRequest',4.2,x,y,dict(method='POST',url='http://host.docker.internal:8765/accion/'+accion,authentication='genericCredentialType',genericAuthType='httpHeaderAuth',sendBody=True,specifyBody='json',jsonBody=cuerpo,options=dict(timeout=5400000)),credentials=dict(httpHeaderAuth=dict(id='canalservicio001',name='Servicio local del canal')),retryOnFail=True,maxTries=2,waitBetweenTries=5000)
def pagina(n,x,y,campos,titulo,boton='Enviar'): return nodo(n,'form',2.3,x,y,dict(operation='page',defineForm='json',jsonOutput=campos,options=dict(formTitle=titulo,buttonLabel=boton)),webhookId='canal-'+str(len(N)))
def fin(n,x,y,t,m): return nodo(n,'form',2.3,x,y,dict(operation='completion',respondWith='text',completionTitle=t,completionMessage=m,options={}),webhookId='canal-'+str(len(N)))
def si(n,izq,x,y): return nodo(n,'if',2.2,x,y,dict(conditions=dict(options=dict(caseSensitive=True,leftValue='',typeValidation='strict',version=2),combinator='and',conditions=[dict(id='a',leftValue=izq,rightValue='',operator=dict(type='boolean',operation='true',singleValue=True))]),options={}))
def cartel(t,x,y,w,h,c): N.append(dict(id='c1-%02d'%len(N),name='Cartel %d'%len(N),type='n8n-nodes-base.stickyNote',typeVersion=1,position=[x,y],parameters=dict(content=t,width=w,height=h,color=c)))
P=230;V="={{ { video: $json.video } }}"
cartel('## De la idea al guion\nAbrilo en http://localhost:5678/form/canal-ideas\n**Rojo:** decidís vos. Si cerrás la página a mitad de camino, abrila de nuevo y elegí la misma idea: sigue donde quedó.',-60,-260,2300,820,7)
nodo('Abrir','formTrigger',2.2,0,0,dict(formTitle='Canal: de la idea al guion',formDescription='Trae las ideas de tu bóveda para que elijas una.',formFields=dict(values=[]),options=dict(path='canal-ideas',buttonLabel='Ver ideas',appendAttribution=False)),webhookId='canal-ideas')
pide('Traer ideas de la bóveda','ideas',P,0,'={{ {} }}')
pagina('VOS: ¿qué idea va?',2*P,0,"""={{ JSON.stringify([
 { fieldType: 'html', elementName: 'lista', html: $json.elegibles.map(i => '<b>' + i.titulo.replace(/</g,'&lt;') + '</b> (' + i.estado + ')<br>' + i.texto.slice(0,250).replace(/</g,'&lt;')).join('<br><br>') },
 { fieldLabel: 'Idea', fieldType: 'dropdown', fieldOptions: { values: $json.elegibles.map(i => ({ option: i.idea })) }, requiredField: true },
 { fieldLabel: 'Aclaracion', fieldType: 'textarea', placeholder: 'Opcional: qué te interesa contar', requiredField: false }
]) }}""",'¿Qué idea va?','Que Claude escriba el guion')
pide('Escribir guion y fuentes','guion',3*P,0,"={{ { idea: $json.Idea, aclaracion: $json.Aclaracion || '' } }}")
pide('Control de escritura','control_guion',4*P,0,V)
si('¿Pasa las reglas?','={{ $json.pasa }}',5*P,0)
pide('Verificar cada dato','verificar',6*P,0,V)
si('¿Todo con fuente?','={{ $json.pasa }}',7*P,0)
pagina('VOS: ¿aprobás el guion?',8*P,0,"""={{ JSON.stringify([
 { fieldType: 'html', elementName: 'guion', html: '<b>' + $json.titulo + '</b> · ' + $json.palabras + ' palabras · dura unos ' + $json.dura + '<br><br>' + $json.guion_html + '<br><br><b>Dudas de Claude</b><br>' + $json.dudas_html + '<br><br>También está en tu bóveda: ' + $json.nota },
 { fieldLabel: 'Respuesta', fieldType: 'dropdown', fieldOptions: { values: [{ option: 'Lo apruebo' }, { option: 'Corregir con mis notas' }] }, requiredField: true },
 { fieldLabel: 'Notas', fieldType: 'textarea', placeholder: 'Qué cambiar', requiredField: false }
]) }}""",'¿Aprobás el guion?')
si('¿Aprobado?',"={{ $json.Respuesta === 'Lo apruebo' }}",9*P,0)
pide('Marcar guion aprobado','aprobar_guion',9*P,-190,"={{ { video: $('Verificar cada dato').last().json.video } }}")
fin('Fin: aprobado',9*P+200,-190,'Guion aprobado','Queda guardado y listo para fabricar el video.')
pagina('VOS: frenado, ¿qué hacemos?',6*P,260,"""={{ JSON.stringify([
 { fieldType: 'html', elementName: 'freno', html: '<b>' + $json.titulo + '</b> quedó frenado.<br>' + String($json.motivo).replace(/</g,'&lt;') + '<br><br>' + $json.sin_confirmar_html + '<br><br><b>El guion</b><br>' + $json.guion_html },
 { fieldLabel: 'Respuesta', fieldType: 'dropdown', fieldOptions: { values: [{ option: 'Que Claude lo corrija' }, { option: 'Dejarlo frenado' }] }, requiredField: true },
 { fieldLabel: 'Notas', fieldType: 'textarea', placeholder: 'Opcional', requiredField: false }
]) }}""",'El guion quedó frenado')
si('¿Lo corrige?',"={{ $json.Respuesta === 'Que Claude lo corrija' }}",7*P,260)
fin('Fin: frenado',8*P,400,'Queda frenado','No avanza hasta que elijas la misma idea de nuevo.')
pide('Corregir con las notas','corregir',8*P,220,"={{ { video: $('Control de escritura').last().json.video, notas: $json.Notas || '' } }}")
L=[n['name'] for n in N if 'sticky' not in n['type']]
for a,b in zip(L[:10],L[1:10]):une(a,b)
une('¿Aprobado?','Marcar guion aprobado');une('Marcar guion aprobado','Fin: aprobado');une('¿Aprobado?','Corregir con las notas',1);une('¿Pasa las reglas?','VOS: frenado, ¿qué hacemos?',1);une('¿Todo con fuente?','VOS: frenado, ¿qué hacemos?',1);une('VOS: frenado, ¿qué hacemos?','¿Lo corrige?');une('¿Lo corrige?','Corregir con las notas');une('¿Lo corrige?','Fin: frenado',1);une('Corregir con las notas','Control de escritura')
for n in list(N):
    if n['name'].startswith('VOS'):cartel('**ACÁ DECIDÍS VOS**',n['position'][0]-50,n['position'][1]-60,200,210,3)
N.sort(key=lambda n:'sticky' not in n['type'])
json.dump([dict(id='canalguion000001',name='Canal 1: de la idea al guion',active=False,nodes=N,connections=C,settings=dict(executionOrder='v1',timezone='America/Argentina/Buenos_Aires'))],open(AQ+'/1-idea-a-guion.json','w',encoding='utf8'),ensure_ascii=False,indent=1);print(len(N),'nodos')
