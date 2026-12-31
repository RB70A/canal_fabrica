"""Puente entre Hermes y Claude. La clave de la API se queda en esta PC: Hermes recibe una de un solo uso y nunca ve la verdadera.
Deja pasar solo mensajes para el modelo elegido, sin herramientas de internet, y corta a los TOPE pedidos por apertura."""
import hmac, http.client, json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PUERTO, MODELO, TOPE, LARGO, SALIDA = 8767, 'claude-haiku-5-5', 30, 400_000, 8000
# Hermes solo acepta direcciones que terminen en /anthropic; acá se le saca
PASAN = ('anthropic-version', 'anthropic-beta', 'content-type', 'accept')
def traba(ruta, d):     # por qué no pasa; vacío = pasa
    if ruta not in ('/v1/messages', '/v1/messages/count_tokens'): return 'eso no está permitido'
    if not isinstance(d, dict) or d.get('model') != MODELO: return f'solo se permite {MODELO}'
    if d.get('mcp_servers') or d.get('container') or any(not isinstance(t, dict) or t.get('type', 'custom') != 'custom' for t in d.get('tools') or []): return 'Claude no puede usar internet ni programas desde acá'
    return ''
class Puente(BaseHTTPRequestHandler):
    def falla(self, n, t):
        b = json.dumps({'type': 'error', 'error': {'type': 'permission_error' if n == 403 else 'invalid_request_error', 'message': t}}, ensure_ascii=False).encode()
        self.send_response(n); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self): self.close_connection = True; self.falla(404, 'eso no está permitido')
    def do_POST(self):
        self.close_connection = True; s = self.server; trae = (self.headers.get('x-api-key') or (self.headers.get('Authorization') or '').removeprefix('Bearer ')).encode()
        if (self.headers.get('Host') or '').split(':')[0] not in ('127.0.0.1', 'localhost', 'host.docker.internal') or not hmac.compare_digest(trae, s.pase.encode()): return self.falla(401, 'clave')
        try:
            n = int(self.headers.get('Content-Length') or 0)
            if not 0 < n <= s.largo: raise ValueError
            b = self.rfile.read(n); d = json.loads(b)
        except ValueError: return self.falla(400, 'pedido mal armado')
        camino = self.path.removeprefix('/anthropic'); ruta = camino.split('?')[0]; mal = traba(ruta, d)
        if mal: s.rechazos.append(mal); return self.falla(403, mal)
        if ruta == '/v1/messages' and not (isinstance(d.get('max_tokens'), int) and d['max_tokens'] <= SALIDA): b = json.dumps({**d, 'max_tokens': SALIDA}, ensure_ascii=False).encode()     # lo que se paga más caro es lo que escribe
        with s.cerrojo:
            if s.pedidos >= s.tope: return self.falla(403, f'llegó al tope de {s.tope} pedidos: cerrá Hermes y abrilo de nuevo')
            s.pedidos += 1
        c = s.conecta()
        try:
            c.request('POST', camino, b, {**{k: self.headers[k] for k in PASAN if self.headers.get(k)}, 'x-api-key': s.clave}); r = c.getresponse(); empezo = False
            self.send_response(r.status); empezo = True
            for k in ('content-type', 'request-id', 'retry-after'):
                if r.getheader(k): self.send_header(k, r.getheader(k))
            self.end_headers()
            while x := r.read1(65536): self.wfile.write(x); self.wfile.flush()
        except (OSError, http.client.HTTPException):
            if not locals().get('empezo'): self.falla(502, 'no pude llegar a Claude')
        finally: c.close()
    def log_message(self, *a): pass
class Servidor(ThreadingHTTPServer): allow_reuse_address = False; daemon_threads = True
def abre(clave, pase, puerto=PUERTO, conecta=None, tope=TOPE, largo=LARGO):     # Hermes completo usa topes más altos
    if len(pase) < 20 or not clave: raise ValueError('falta la clave')
    s = Servidor(('127.0.0.1', puerto), Puente); s.clave, s.pase, s.pedidos, s.rechazos, s.cerrojo = clave, pase, 0, [], threading.Lock(); s.tope, s.largo = tope, largo
    s.conecta = conecta or (lambda: http.client.HTTPSConnection('api.anthropic.com', timeout=300)); threading.Thread(target=s.serve_forever, daemon=True).start(); return s
