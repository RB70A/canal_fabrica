"""Hermes completo: prende su cerebro, el contenedor y el panel en el navegador, y apaga todo al cerrar esta ventana.
Uso: completo.py           con Claude si está cargada su clave; si no, con el modelo de la placa
     completo.py local     siempre con el modelo de la placa"""
import ctypes, os, re, secrets, subprocess, sys, time, webbrowser
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQ), os.path.dirname(os.path.dirname(AQ))]
import hermes as h, claves, publicar as pub, puente
NOMBRE, TOPE, LARGO = 'canal-hermes-completo', 300, 4_000_000
def corre(*a, **k): return subprocess.run(['docker', *a], capture_output=True, encoding='utf8', errors='replace', stdin=subprocess.DEVNULL, **k)
def enlace(espera=180):     # sirve una sola vez y vence al minuto
    fin = time.time() + espera
    while time.time() < fin:
        r = corre('exec', '-u', 'hermes', NOMBRE, 'hermes', 'webapp', '--no-open'); m = re.search(r'http://127\.0\.0\.1:9120/\S+', r.stdout)
        if m: return m[0]
        time.sleep(3)
    raise h.Freno('El panel no arrancó. Detalle: docker logs ' + NOMBRE)
def apaga(): corre('stop', '-t', '8', NOMBRE); corre('rm', '-f', NOMBRE)     # lo guardado queda en el volumen
def prende(local=False, conecta=None, llave=None):     # devuelve cómo apagar; conecta y llave: solo para las pruebas
    llave = '' if local else llave or claves.clave('claude'); clave = secrets.token_urlsafe(32); cosas = []
    def cierra():
        if cosas: apaga()
        while cosas: cosas.pop()()
    try: s = pub.puerta(clave)
    except OSError: raise h.Freno('Hermes ya está abierto en otra ventana.')
    cosas.append(lambda: (s.shutdown(), s.server_close()))
    try:
        h.libre(not llave); print(f"Prendiendo Hermes completo con {'Claude' if llave else 'el modelo local'}. Tarda uno o dos minutos...", flush=True)
        if llave: z = puente.abre(llave, clave, conecta=conecta, tope=TOPE, largo=LARGO); cosas.append(lambda: (print(f'Pedidos a Claude: {z.pedidos}.', flush=True), z.shutdown(), z.server_close()))
        elif m := h.prende_modelo(): cosas.append(lambda: (m.kill(), m.wait()))
        r = corre('compose', '-f', os.path.join(AQ, 'compose.yml'), 'up', '-d', '--force-recreate', env={**os.environ, **h.cerebro(bool(llave)), 'CANAL_CONTEXTO': '100000' if llave else '64000', 'CANAL_CLAVE': clave})
        if r.returncode: raise h.Freno('Docker no pudo prender Hermes: ' + r.stderr[-400:])
        r = corre('exec', '-d', '-u', 'hermes', NOMBRE, '/opt/hermes/.venv/bin/python', '/pasamanos.py')
        if r.returncode: raise h.Freno('No pude abrir el panel: ' + r.stderr[-400:])
        return cierra
    except BaseException: cierra(); raise
def main(a):
    if a not in ([], ['local']): print(__doc__); return 2
    try: cierra = prende(a == ['local'])
    except h.Freno as x: print(x); return 1
    aviso = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_uint)(lambda n: (corre('kill', NOMBRE), 0)[1] if n >= 2 else 0); ctypes.windll.kernel32.SetConsoleCtrlHandler(aviso, 1)     # si cierran la ventana con la X
    try:
        webbrowser.open(enlace())
        while True: input('Hermes está en el navegador. Enter: volver a abrir el panel. Para apagarlo, cerrá esta ventana o apretá Ctrl+C.\n'); webbrowser.open(enlace(30))
    except h.Freno as x: print(x); return 1
    except (KeyboardInterrupt, EOFError): return 0
    finally: print('Apagando Hermes...', flush=True); cierra()
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); r = main(sys.argv[1:])
    if r and sys.stdin.isatty(): input('Apretá Enter para cerrar.')
    sys.exit(r)
