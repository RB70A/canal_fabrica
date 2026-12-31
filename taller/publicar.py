"""Publicación en X, en MODO DE PRUEBA. Hace todos los controles y anota qué publicaría. No sabe conectarse a X: no tiene claves ni código para eso.
Uso: publicar.py ver        dice qué video está listo y por qué los otros no
     publicar.py simular    simula publicar el que sigue
Hermes llega solo por la puerta de abajo: un comando sin datos. No elige video, no escribe texto y no recibe rutas.
La puerta se abre con taller/hermes/hermes.py, con una clave nueva cada vez que vive solo en memoria."""
import datetime, hmac, json, os, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
RAIZ = os.path.dirname(AQ); VIDEOS = os.path.join(RAIZ, 'videos'); PUERTO = 8766
ANOTADO = 'publicacion-prueba.json'     # aparte de estado.json: una prueba nunca marca un video como publicado
LARGO_TEXTO, MB_SIN_PREMIUM, MINUTOS_SIN_PREMIUM = 280, 512, 20     # docs.x.com, límites del video en un post, leído el 30/12/2026
_uno = threading.Lock()

def lee(r):
    with open(r, encoding='utf8') as f: return f.read()
def huella(t): import hashlib; return hashlib.sha256(t.strip().encode()).hexdigest()[:16]     # la misma cuenta que servicio.py
def estados():
    o = {}
    for v in sorted(os.listdir(VIDEOS)):
        r = os.path.join(VIDEOS, v, 'estado.json')
        if os.path.exists(r): o[v] = json.loads(lee(r))
    return o
def titulo(v, e): return os.path.basename(e.get('guion') or v).removesuffix('.md')
def archivo(v): return os.path.join(VIDEOS, v, 'render', 'video-musica.mp4')     # siempre el de alta calidad, nunca la copia del celular
def trabas(v, e):     # todo lo que impide publicarlo; vacío = listo
    if e.get('estado') == 'publicado' or e.get('publicado'): return ['ya está publicado']
    if e.get('estado') != 'video_ok': return ['el video no está aprobado']
    h, o = e.get('huella_aprobada'), []
    if not h: return ['es anterior a la fábrica: le faltan los controles']
    for k, n in (('render', 'el armado'), ('musica', 'la música'), ('control_final', 'el control final'), ('post', 'el texto del post')):
        if (e.get(k) or {}).get('huella') != h: o.append(f'{n} falta o es de otra versión del guion')
    if (e.get('control_final') or {}).get('mal'): o.append('el control final encontró fallas')
    g = os.path.join(VIDEOS, v, 'guion.md')
    if not os.path.exists(g) or huella(lee(g)) != h: o.append('el guion cambió después de aprobado')
    ap = [d.get('fecha', '') for d in e.get('decisiones', []) if d.get('que') == 'videook' or str(d.get('que')).startswith('aprobar el video')]
    if not ap: o.append('no está anotado quién aprobó el video')
    p = e.get('post') or {}; t = p.get('texto', '')
    if not p.get('aprobado'): o.append('el texto del post no está aprobado')
    if not t.strip() or len(t) > LARGO_TEXTO: o.append(f'el texto del post tiene {len(t)} letras')
    if not any(x.get('destino') == 'X' and x.get('formato') == 'ensayo' for x in e.get('salidas') or []): o.append('su guía no lo manda a X')
    f = archivo(v)
    if not os.path.exists(f) or not os.path.getsize(f): o.append('no está el archivo final')
    elif ap and datetime.datetime.fromtimestamp(os.path.getmtime(f)).isoformat(timespec='minutes') > max(ap): o.append('el archivo cambió después de que lo aprobaron')
    return o
def pedido(v, e):     # lo que se mandaría a X
    f = archivo(v); mb = os.path.getsize(f) / 1048576; dura = e['render'].get('dura', 0); av = []
    if mb > MB_SIN_PREMIUM: av.append(f'El archivo pesa {mb:.0f} MB y X acepta {MB_SIN_PREMIUM} sin Premium.')
    if dura > MINUTOS_SIN_PREMIUM * 60: av.append(f'Dura más de {MINUTOS_SIN_PREMIUM} minutos: necesita Premium.')
    return {'video': v, 'titulo': titulo(v, e), 'texto': e['post']['texto'], 'archivo': os.path.relpath(f, RAIZ).replace('\\', '/'), 'mb': round(mb), 'segundos': round(dura), 'archivo_fecha': int(os.path.getmtime(f)), 'avisos': av}
def ya(v):
    r = os.path.join(VIDEOS, v, ANOTADO)
    try: return json.loads(lee(r)) if os.path.exists(r) else {}
    except ValueError: return {}     # se cortó la luz mientras escribía
def simula():     # elige sola: el más viejo que esté listo y sin simular. Repetirla no duplica nada
    with _uno:
        es = estados(); listos = [(v, pedido(v, e)) for v, e in es.items() if not trabas(v, e)]
        for v, p in listos:
            if ya(v).get('pedido') == p: continue
            d = {'modo': 'prueba', 'fecha': datetime.datetime.now().isoformat(timespec='seconds'), 'pedido': p}; r = os.path.join(VIDEOS, v, ANOTADO)
            with open(r + '.tmp', 'w', encoding='utf8') as f: json.dump(d, f, ensure_ascii=False, indent=1)
            os.replace(r + '.tmp', r); return {'resultado': 'simulado', **d}
        return {'resultado': 'nada', 'modo': 'prueba', 'motivo': 'Lo que está listo ya se simuló.' if listos else 'No hay ningún video listo para publicar.', 'ya_simulados': [p['titulo'] for _, p in listos]}
def cuenta(r):     # lo que lee Hermes: corto y sin rutas
    if r['resultado'] != 'simulado': return 'SIMULACRO. No se hizo nada. ' + r['motivo']
    p = r['pedido']; return f"SIMULACRO. El video «{p['titulo']}» sigue SIN publicar: esto fue solo un ensayo y no salió nada a X. " + ' '.join(p['avisos'])

# ---- la puerta de Hermes (MCP por HTTP): una sola herramienta, sin parámetros
HERRAMIENTA = {'name': 'publicar_siguiente', 'description': 'Publica en X el próximo video ya aprobado. No recibe datos: el sistema elige el video y el texto. Hoy está en MODO DE PRUEBA y no publica nada. Contale a la persona exactamente lo que devuelve.', 'inputSchema': {'type': 'object', 'properties': {}, 'additionalProperties': False}}
def atiende(m):     # un mensaje JSON-RPC; None = no lleva respuesta
    if not isinstance(m, dict): return {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'pedido mal armado'}}
    if 'id' not in m: return None
    p = m.get('params') if isinstance(m.get('params'), dict) else {}; q = m.get('method'); bien = lambda r: {'jsonrpc': '2.0', 'id': m['id'], 'result': r}; mal = lambda n, t: {'jsonrpc': '2.0', 'id': m['id'], 'error': {'code': n, 'message': t}}
    if q == 'initialize': return bien({'protocolVersion': '2025-03-26', 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'canal', 'version': '1'}})
    if q == 'ping': return bien({})
    if q == 'tools/list': return bien({'tools': [HERRAMIENTA]})
    if q == 'tools/call':
        if p.get('name') != HERRAMIENTA['name']: return mal(-32602, 'herramienta desconocida')
        if p.get('arguments'): return bien({'content': [{'type': 'text', 'text': 'No se hizo nada: este comando no recibe datos.'}], 'isError': True})
        try: t, e = cuenta(simula()), False
        except Exception as x: print('puerta:', repr(x), file=sys.stderr, flush=True); t, e = 'No se hizo nada: falló el control de los videos.', True
        return bien({'content': [{'type': 'text', 'text': t}], 'isError': e})
    return mal(-32601, 'eso no existe')
class Puerta(BaseHTTPRequestHandler):
    def responde(self, n, d=None):
        b = b'' if d is None else json.dumps(d, ensure_ascii=False).encode(); self.send_response(n)
        if b: self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def entra(self):
        self.close_connection = True
        return (self.headers.get('Host') or '').split(':')[0] in ('127.0.0.1', 'localhost', 'host.docker.internal') and hmac.compare_digest((self.headers.get('X-Clave') or '').encode(), self.server.clave.encode())
    def do_GET(self): self.responde(405 if self.entra() else 401)
    do_DELETE = do_GET
    def do_POST(self):
        if not self.entra(): return self.responde(401, {'error': 'clave'})
        if self.path != '/mcp': return self.responde(404, {'error': 'no existe'})
        try:
            n = int(self.headers.get('Content-Length') or 0)
            if not 0 < n <= 20_000: raise ValueError
            m = json.loads(self.rfile.read(n))
        except ValueError: return self.responde(400, {'error': 'pedido mal armado'})
        r = atiende(m); self.responde(202) if r is None else self.responde(200, r)
    def log_message(self, *a): pass
class Servidor(ThreadingHTTPServer): allow_reuse_address = False; daemon_threads = True     # en Windows, si no, dos programas pueden abrir el mismo puerto
def puerta(clave, puerto=PUERTO):
    if len(clave) < 20: raise ValueError('clave muy corta')
    s = Servidor(('127.0.0.1', puerto), Puerta); s.clave = clave; threading.Thread(target=s.serve_forever, daemon=True).start(); return s
def main(a):
    if a == 'ver':
        for v, e in estados().items(): t = trabas(v, e); print(f"{titulo(v, e)}: {'LISTO' + (' (ya simulado)' if ya(v).get('pedido') == pedido(v, e) else '') if not t else '; '.join(t)}")
    elif a == 'simular': print(cuenta(simula()))
    else: print(__doc__)
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); main(sys.argv[1] if len(sys.argv) > 1 else '')
