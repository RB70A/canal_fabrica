"""Abre Hermes: prende su cerebro y la puerta con el único comando que tiene, y apaga todo al salir. En MODO DE PRUEBA no publica nada.
Uso: hermes.py             chat (es lo que abre el acceso directo del escritorio)
     hermes.py publicar    le pide que publique el que sigue, y comprueba qué hizo de verdad
     Con «local» al final usa el modelo de la placa aunque esté cargada la clave de Claude."""
import ctypes, glob, json, os, secrets, subprocess, sys, time, urllib.request
from ctypes import wintypes as w
AQ = os.path.dirname(os.path.abspath(__file__)); TALLER = os.path.dirname(AQ); RAIZ = os.path.dirname(TALLER); sys.path[:0] = [TALLER, AQ]
import claves, publicar as pub, puente
MODELO, NOMBRE, TEMPORAL = 'http://127.0.0.1:8081', 'canal-hermes-chat', r'D:\Canal temporal'
class Freno(Exception): pass

def vive():
    try:
        with urllib.request.urlopen(MODELO + '/health', timeout=2) as r: return r.status == 200
    except OSError: return False
def atado(proc):     # si se cierra la ventana con la X, Windows apaga también el modelo
    class Basico(ctypes.Structure): _fields_ = [('a', ctypes.c_int64), ('b', ctypes.c_int64), ('LimitFlags', w.DWORD), ('c', ctypes.c_size_t), ('d', ctypes.c_size_t), ('e', w.DWORD), ('f', ctypes.c_size_t), ('g', w.DWORD), ('h', w.DWORD)]
    class Limites(ctypes.Structure): _fields_ = [('basico', Basico), ('io', ctypes.c_uint64 * 6), ('m', ctypes.c_size_t * 4)]
    k = ctypes.WinDLL('kernel32', use_last_error=True); k.CreateJobObjectW.restype = w.HANDLE; k.SetInformationJobObject.argtypes = (w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD); k.AssignProcessToJobObject.argtypes = (w.HANDLE, w.HANDLE)
    j = k.CreateJobObjectW(None, None); x = Limites(); x.basico.LimitFlags = 0x2000     # apagar al cerrar
    if not k.SetInformationJobObject(j, 9, ctypes.byref(x), ctypes.sizeof(x)) or not k.AssignProcessToJobObject(j, int(proc._handle)): raise OSError('no pude atar el modelo a esta ventana')
    return j
def prende_modelo():
    if vive(): return None     # ya estaba prendido: no es nuestro y no se apaga
    exe = glob.glob(os.path.join(RAIZ, 'herramientas', 'llama-b12969', '**', 'llama-server.exe'), recursive=True); g = glob.glob(os.path.join(RAIZ, 'modelos', 'qwen3.5-4b-abliterated', '*.gguf'))
    if not exe or not g: raise Freno('Falta el modelo de Hermes o su motor.')
    os.makedirs(TEMPORAL, exist_ok=True)
    with open(os.path.join(TEMPORAL, 'hermes-modelo.log'), 'w') as l: p = subprocess.Popen([exe[0], '-m', g[0], '--alias', 'qwen3.5-4b-abliterated', '--host', '127.0.0.1', '--port', '8081', '-c', '64000', '-np', '1', '-ngl', '99', '--jinja', '--cache-type-k', 'q8_0', '--cache-type-v', 'q8_0', '-fa', 'on'], stdin=subprocess.DEVNULL, stdout=l, stderr=l, creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        p.atadura = atado(p); fin = time.time() + 120
        while not vive():
            if p.poll() is not None or time.time() > fin: raise Freno(r'El modelo no arrancó. Detalle en D:\Canal temporal\hermes-modelo.log')
            time.sleep(1)
    except BaseException: p.kill(); raise
    return p
def libre(placa):
    if placa:
        import servicio
        if servicio.jugando(): raise Freno('Hay un programa a pantalla completa. Hermes usa la placa de video: cerralo y probá de nuevo.')
        if servicio.curso()['clave']: raise Freno('La fábrica está trabajando y usa la placa. Probá cuando termine.')
    if subprocess.run(['docker', 'info'], capture_output=True).returncode: raise Freno('Docker está apagado. Abrilo, esperá un minuto y probá de nuevo.')
def cerebro(claude):
    return {'CANAL_PROVEEDOR': 'anthropic', 'CANAL_MODELO': puente.MODELO, 'CANAL_URL': f'http://host.docker.internal:{puente.PUERTO}/anthropic'} if claude else {'CANAL_PROVEEDOR': 'custom', 'CANAL_MODELO': 'qwen3.5-4b-abliterated', 'CANAL_URL': 'http://host.docker.internal:8081/v1'}
def contenedor(pedido, clave, claude):
    c = os.path.join(AQ, 'compose.yml'); subprocess.run(['docker', 'rm', '-f', NOMBRE], capture_output=True)     # el que haya quedado de una ventana cerrada de golpe
    fin = ['chat'] + (['-Q', '-q', pedido, '--max-turns', '4'] if pedido else [])
    return subprocess.run(['docker', 'compose', '-f', c, 'run', '--rm', '--name', NOMBRE, *(['-T'] if pedido else []), *(y for x in ('CANAL_CLAVE', *cerebro(claude)) for y in ('-e', x)), 'hermes', *fin], env={**os.environ, **cerebro(claude), 'CANAL_CLAVE': clave}, stdin=subprocess.DEVNULL if pedido else None, timeout=600 if pedido else None).returncode
def anotados(): return {v: x.get('fecha') for v in pub.estados() if (x := pub.ya(v))}
def abre(pedido='', local=False, conecta=None, llave=None):     # conecta y llave: solo para las pruebas
    llave = '' if local else llave or claves.clave('claude')
    clave = secrets.token_urlsafe(32)     # nueva cada vez y solo en memoria
    try: s = pub.puerta(clave)
    except OSError: raise Freno('Hermes ya está abierto en otra ventana.')
    m = z = None
    try:
        libre(not llave); print(f"Prendiendo Hermes con {'Claude' if llave else 'el modelo local'}. Tarda cerca de un minuto...", flush=True)
        if llave: z = puente.abre(llave, clave, conecta=conecta)
        else: m = prende_modelo()
        antes = anotados(); cod = contenedor(pedido, clave, bool(llave))
        nuevos = [v for v, f in anotados().items() if antes.get(v) != f]; print('\n---- Lo que pasó de verdad, según el sistema (Hermes a veces dice que hizo cosas que no hizo):')     # no se le cree a Hermes: se mira lo anotado
        for v in nuevos: x = pub.ya(v)['pedido']; print(f"Simulado: «{x['titulo']}». {' '.join(x['avisos'])}")
        print('Publicado en X: nada. Está en modo de prueba.' if nuevos else 'No se simuló ni se publicó nada.', flush=True)
        if z: print(f'Pedidos a Claude: {z.pedidos}.' + (f' Frenados: {len(z.rechazos)} ({z.rechazos[-1]}).' if z.rechazos else ''), flush=True)
        return cod, nuevos
    finally:
        s.shutdown(); s.server_close(); subprocess.run(['docker', 'rm', '-f', NOMBRE], capture_output=True)
        if z: z.shutdown(); z.server_close()
        if m: m.kill(); m.wait()
def main(a):
    local = a[-1:] == ['local']; a = a[:-1] if local else a
    if a not in ([], ['publicar']): print(__doc__); return 2
    try: cod, _ = abre('Usá la herramienta publicar_siguiente una sola vez y contame qué devolvió.' if a else '', local); return cod
    except Freno as x: print(x); return 1
    except subprocess.TimeoutExpired: print('Hermes no contestó en diez minutos.'); return 1
    except KeyboardInterrupt: return 130
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); r = main(sys.argv[1:])
    if r and sys.stdin.isatty() and not sys.argv[1:]: input('Apretá Enter para cerrar.')
    sys.exit(r)
