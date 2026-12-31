"""Mail del canal y claves de las bibliotecas. Viven en el Administrador de credenciales de Windows, nunca en un archivo. Lo corre Agus.
Uso: claves.py mail         guarda el mail del canal: es la identificación que pide Wikimedia
     claves.py openverse    registra el canal en Openverse con ese mail y guarda lo que devuelve
     claves.py pexels       (o freesound, pixabay, unsplash, nara) guarda una clave ya copiada, sin mostrarla
     claves.py claude       lo mismo, con la clave de la API de Claude que usa Hermes
     claves.py ver          dice cuáles están cargadas, sin mostrarlas"""
import ctypes, getpass, json, re, sys, threading, time, urllib.error, urllib.parse as up, urllib.request as ur
from telegram import CRED
SITIOS = ('mail', 'openverse', 'pexels', 'freesound', 'pixabay', 'unsplash', 'nara', 'claude'); OV = 'https://api.openverse.org/v1/auth_tokens/'; AGENTE = 'archive-search/0.1 (generic client)'
def guarda(n, k):
    b = k.encode(); c = CRED(Type=1, TargetName='canal-' + n, Size=len(b), Blob=ctypes.cast(ctypes.create_string_buffer(b, len(b)), ctypes.POINTER(ctypes.c_char)), Persist=2, UserName='canal')
    if not ctypes.windll.advapi32.CredWriteW(ctypes.byref(c), 0): raise OSError('Windows no la guardó')
def clave(n):
    p = ctypes.POINTER(CRED)()
    try:
        if not ctypes.windll.advapi32.CredReadW('canal-' + n, 1, 0, ctypes.byref(p)): return ''
    except AttributeError: return ''     # fuera de Windows
    try: return ctypes.string_at(p.contents.Blob, p.contents.Size).decode()
    finally: ctypes.windll.advapi32.CredFree(p)
def pide(u, d, forma='json'):
    b = json.dumps(d).encode() if forma == 'json' else up.urlencode(d).encode()
    with ur.urlopen(ur.Request(u, b, {'User-Agent': AGENTE, 'Content-Type': 'application/json' if forma == 'json' else 'application/x-www-form-urlencoded'}), timeout=40) as r: return json.loads(r.read())
_pase, _cerrojo = {'hasta': 0, 'texto': ''}, threading.Lock()
def pase():     # el permiso de Openverse dura unas horas: se pide de nuevo solo
    k = clave('openverse')
    if not k: return ''
    with _cerrojo:
        if time.time() > _pase['hasta']:
            try: d = json.loads(k); r = pide(OV + 'token/', {'grant_type': 'client_credentials', 'client_id': d['client_id'], 'client_secret': d['client_secret']}, 'form'); _pase.update(texto=r['access_token'], hasta=time.time() + int(r['expires_in']) - 600)
            except (OSError, KeyError, ValueError): _pase.update(texto='', hasta=time.time() + 600)     # sin permiso sigue como antes, con el cupo chico
        return _pase['texto']
def cabeceras(host, base):     # el mail solo va a Wikimedia y el permiso solo a Openverse; los demás sitios no reciben nada
    if host.endswith('.wikimedia.org') and (m := clave('mail')): return {'User-Agent': f'CanalVideos/0.1 ({m})'}
    if host == 'api.openverse.org' and (t := pase()): return {**base, 'Authorization': 'Bearer ' + t}
    return base
def main(a):
    if a == 'ver': [print(f"{n}: {'cargada' if clave(n) else 'falta'}") for n in SITIOS]; return
    if a not in SITIOS: print(__doc__); return
    if a == 'mail':
        m = input('Mail del canal: ').strip()
        if not re.fullmatch(r'[^@\s()]+@[^@\s()]+\.[^@\s()]+', m): print('Eso no parece un mail.'); return
        guarda('mail', m); print('Guardado. Wikimedia lo recibe como contacto en cada búsqueda.'); return
    if a == 'openverse':
        m = clave('mail')
        if not m: print('Primero corré: claves.py mail'); return
        if clave('openverse') and input('Ya hay un registro guardado. ¿Hacer otro? (s/n): ').strip().lower() != 's': return
        if input(f'Voy a registrar el canal en Openverse con {m}. ¿Dale? (s/n): ').strip().lower() != 's': return
        n = input('Nombre para el registro (no puede estar usado por otro): ').strip()
        try: r = pide(OV + 'register/', {'name': n, 'description': 'Search for openly licensed photos to illustrate short history videos.', 'email': m})
        except urllib.error.HTTPError as x: print('Openverse no lo aceptó:', x.read().decode('utf8', 'replace')[:300]); return
        guarda('openverse', json.dumps({k: r[k] for k in ('client_id', 'client_secret')})); print('Guardado. Ahora abrí el mail de Openverse y tocá el enlace: hasta entonces sigue el cupo chico.'); return
    k = getpass.getpass(f'Pegá la clave de {a} (no se ve) y apretá Enter: ').strip()
    if len(k) < 10: print('Eso es muy corto para ser una clave. No guardé nada.'); return
    guarda(a, k); print('Guardada.')
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '')
