# Busca en Wikimedia Commons. Uso: buscar_commons.py "consulta" "consulta 2"...  Pausa entre pedidos para no chocar con el límite del sitio.
import json,urllib.parse,urllib.request,re,time,sys
UA={'User-Agent':'archive-search/0.1 (generic client)'}
for q in sys.argv[1:]:
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=7,prop='imageinfo',iiprop='extmetadata|size|mime'))
    d=None
    for k in range(4):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25));break
        except Exception as e: err=e;time.sleep(5*(k+1))
    print('##',q,'' if d is not None else f'ERROR {err}')
    for p in sorted((d or {}).get('query',{}).get('pages',{}).values(),key=lambda x:x['index']):
        i=p['imageinfo'][0];m=i.get('extmetadata',{});g=lambda k:re.sub('<[^>]+>','',m.get(k,{}).get('value','')).strip().replace('\n',' ')[:22]
        print(f"  {p['title'][5:105]} | {i['width']}x{i['height']} {i['mime'][6:]} | {g('LicenseShortName')} | {g('DateTimeOriginal')}")
    time.sleep(1.5)
