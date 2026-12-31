"""Bot de Telegram del canal. La clave vive en el Administrador de credenciales de Windows, nunca en un archivo.
Uso (lo corre Agus): telegram.py clave     pide la clave del bot sin mostrarla y lo une a su chat con un código
No abre puertos: el servicio le pregunta a Telegram si hay algo nuevo. Solo escucha a Agus y a quien Agus invite.
"""
import ctypes, json, os, secrets, sys, time, urllib.error, urllib.request, uuid, re, subprocess
from ctypes import wintypes as w
AQ = os.path.dirname(os.path.abspath(__file__)); CHAT = os.path.join(os.path.dirname(AQ), 'herramientas', 'servicio', 'telegram.json'); NOMBRE = 'canal-telegram'
class CRED(ctypes.Structure): _fields_ = [('Flags', w.DWORD), ('Type', w.DWORD), ('TargetName', w.LPWSTR), ('Comment', w.LPWSTR), ('LastWritten', w.FILETIME), ('Size', w.DWORD), ('Blob', ctypes.POINTER(ctypes.c_char)), ('Persist', w.DWORD), ('AttributeCount', w.DWORD), ('Attributes', ctypes.c_void_p), ('TargetAlias', w.LPWSTR), ('UserName', w.LPWSTR)]
def guarda_clave(k):
    b = k.encode(); c = CRED(Type=1, TargetName=NOMBRE, Size=len(b), Blob=ctypes.cast(ctypes.create_string_buffer(b, len(b)), ctypes.POINTER(ctypes.c_char)), Persist=2, UserName='bot')
    if not ctypes.windll.advapi32.CredWriteW(ctypes.byref(c), 0): raise OSError('Windows no guardó la clave')
def clave():
    p = ctypes.POINTER(CRED)()
    if not ctypes.windll.advapi32.CredReadW(NOMBRE, 1, 0, ctypes.byref(p)): return ''
    try: return ctypes.string_at(p.contents.Blob, p.contents.Size).decode()
    finally: ctypes.windll.advapi32.CredFree(p)
def api(metodo, k=None, archivo=None, espera=20, campo='audio', **p):
    k = k or clave(); p = {a: b if isinstance(b, str) else json.dumps(b, ensure_ascii=False) for a, b in p.items() if b is not None}
    if archivo:
        li = uuid.uuid4().hex; cu = b''.join(f'--{li}\r\nContent-Disposition: form-data; name="{a}"\r\n\r\n{b}\r\n'.encode() for a, b in p.items()) + f'--{li}\r\nContent-Disposition: form-data; name="{campo}"; filename="{'voz.mp3' if campo == 'audio' else 'video.mp4'}"\r\nContent-Type: {'audio/mpeg' if campo == 'audio' else 'video/mp4'}\r\n\r\n'.encode() + open(archivo, 'rb').read() + f'\r\n--{li}--\r\n'.encode(); tipo = 'multipart/form-data; boundary=' + li
    else: cu = json.dumps(p).encode(); tipo = 'application/json'
    try:
        with urllib.request.urlopen(urllib.request.Request(f'https://api.telegram.org/bot{k}/{metodo}', cu, {'Content-Type': tipo}), timeout=espera) as r: return json.load(r)['result']
    except urllib.error.HTTPError as x:
        try: d = json.load(x).get('description', '')
        except ValueError: d = ''
        raise RuntimeError(f'Telegram respondió {x.code}: {d}') from None     # nunca la dirección: lleva la clave
    except (OSError, ValueError) as x: raise RuntimeError(f'no llego a Telegram: {type(x).__name__}') from None
def datos(): return json.load(open(CHAT, encoding='utf8')) if os.path.exists(CHAT) else {}
def anota(**p): d = {**datos(), **p}; json.dump(d, open(CHAT + '.tmp', 'w', encoding='utf8'), ensure_ascii=False); os.replace(CHAT + '.tmp', CHAT)
def listo(): return bool(datos().get('chat')) and bool(clave())
def gente():     # [(chat, nombre)]; Agus va primero
    d = datos(); return ([(d['chat'], 'Agus')] if d.get('chat') else []) + [(x['chat'], x['nombre']) for x in d.get('otros', [])]
def manda(texto, botones=None, audio=None, responde=False, a=None, video=None):
    """botones: [(texto, dato)]. a: a qué chat; sin eso, a Agus."""
    if not listo(): return False
    q = {'inline_keyboard': [[{'text': t, 'callback_data': b}] for t, b in botones]} if botones else {'force_reply': True} if responde else None; c = a or datos()['chat']
    if video: api('sendVideo', archivo=video, espera=300, campo='video', chat_id=c, caption=texto[:1000], width=960, height=540, supports_streaming=True, reply_markup=q)
    elif audio: api('sendAudio', archivo=audio, espera=120, chat_id=c, caption=texto[:1000], reply_markup=q)
    else: api('sendMessage', chat_id=c, text=texto[:4000], reply_markup=q)
    return True
def escribiendo(a):     # el cartelito «escribiendo…» mientras piensa. Si falla, no importa
    try: api('sendChatAction', espera=5, chat_id=a, action='typing')
    except RuntimeError: pass
def invita():     # lo pide Agus en el chat: código de un solo uso, 10 minutos, 5 intentos
    c = f'{secrets.randbelow(10**6):06d}'; anota(alta={'codigo': c, 'vence': time.time() + 600, 'intentos': 0}); return c
def alta(m):     # un desconocido escribió: solo entra con el código vigente
    x = datos().get('alta') or {}; t = (m.get('text') or '').strip(); ch = m.get('chat') or {}
    if not x or time.time() > x['vence'] or ch.get('type') != 'private' or not (t.isdigit() and len(t) == 6): return
    if not secrets.compare_digest(t, x['codigo']): anota(alta={**x, 'intentos': x['intentos'] + 1} if x['intentos'] < 4 else None); return
    n = ((m.get('from') or {}).get('first_name') or 'Invitado')[:40]; anota(alta=None, otros=[*datos().get('otros', []), {'chat': ch['id'], 'nombre': n}])
    manda('Listo, quedaste conectado. Acá te llegan los guiones para aprobar o pedir cambios. Escribí «estado» para ver cómo va todo, o pedime lo que necesites con tus palabras.', a=ch['id']); manda(f'{n} ya entró al bot y puede aprobar. Para sacar a alguien, escribí «sacar» y su nombre.')
def una_vuelta(boton, texto, espera=25):
    """Atiende lo nuevo. boton(dato, chat, nombre) y texto(mensaje, chat, nombre) devuelven la respuesta, o None."""
    for u in api('getUpdates', offset=datos().get('sigue', 0), timeout=espera, espera=espera + 15, allowed_updates=['message', 'callback_query']):
        anota(sigue=u['update_id'] + 1); q = u.get('callback_query'); m = u.get('message') or (q or {}).get('message') or {}; c = (m.get('chat') or {}).get('id'); n = dict(gente()).get(c)
        if not n or ((q or m).get('from') or {}).get('id') != c:     # a un desconocido no se le contesta
            if not n and not q: alta(m)
            continue
        if q:
            try: api('answerCallbackQuery', callback_query_id=q['id'])
            except RuntimeError: pass     # el botón venció: igual se atiende
        try: r = boton(q.get('data', ''), c, n) if q else texto(m.get('text') or '', c, n)
        except Exception as x: r = 'No pude: ' + str(x)[:300]
        if isinstance(r, str): manda(r, a=c)
def copiada():     # la clave sale de lo copiado (sirve el mensaje entero de BotFather); nunca se muestra
    t = subprocess.run(['powershell', '-NoProfile', '-Command', 'Get-Clipboard -Raw'], capture_output=True, text=True, errors='replace').stdout or ''
    m = re.search(r'(?<!\d)\d{6,12}:[A-Za-z0-9_-]{30,}', t); return m[0] if m else ''
def une():
    k = copiada()
    while not k:
        input('No encuentro la clave entre lo copiado. Copiala del mensaje de BotFather y apretá Enter acá, sin pegarla: '); k = copiada()
    print('Encontré la clave. La pruebo...'); yo = api('getMe', k=k); c = f'{secrets.randbelow(10**6):06d}'
    print(f'\nLa clave anda. Ahora abrí Telegram, buscá @{yo["username"]}, apretá Iniciar y mandale este número: {c}\nEspero 5 minutos...'); fin = time.time() + 300; sigue = 0
    while time.time() < fin:
        for u in api('getUpdates', k=k, offset=sigue, timeout=20, espera=35):
            sigue = u['update_id'] + 1; m = u.get('message') or {}
            if (m.get('text') or '').strip() == c and m['chat'].get('type') == 'private':
                guarda_clave(k); subprocess.run(['powershell', '-NoProfile', '-Command', 'Set-Clipboard -Value $null']); anota(chat=m['chat']['id'], sigue=sigue); manda('Listo, quedamos conectados. Acá te aviso cuando un guion te espere. Escribí «estado» cuando quieras ver cómo va todo, o pedime lo que necesites con tus palabras.'); print('Conectado. Ya podés cerrar esta ventana.'); return
    print('No llegó el número. Volvé a correr el comando.')
if __name__ == '__main__' and sys.argv[1:] == ['clave']: une()
