"""Barra de avance del video en Telegram: un solo mensaje que se edita (pedido de Agus, 28/12/2026). Sale de lo que cada paso ya dejó en el disco; no gasta Claude.
Si Telegram falla, el video sigue igual: esto nunca corta un paso. Apagada por defecto, para que las pruebas no manden nada; la prende el servicio.
"""
import contextlib, glob, json, os, threading
import telegram as tg
PRENDIDA, CADA, LARGO = False, 10, 10
# paso: (qué se lee, desde qué porcentaje, hasta cuál). Los porcentajes siguen lo que tardó el video de Favaloro
PASOS = {'voz': ('Generando la voz', 0, 8), 'escenas': ('Pensando las escenas', 8, 12), 'musica': ('Eligiendo la música', 12, 13), 'archivo': ('Buscando el archivo', 13, 65), 'control': ('Revisando cada imagen', 65, 75), 'render': ('Armando el video', 75, 96), 'mezcla': ('Poniendo la música', 96, 98), 'final': ('Control final', 98, 100)}
FALTAN = ('escenas', 'música', 'archivo', 'revisar las imágenes', 'armar el video', 'poner la música', 'control final')     # lo que sigue a cada paso
_c = threading.RLock()
def lee(r):
    try:
        with open(r, encoding='utf8') as f: return json.load(f)
    except (OSError, ValueError): return {}
def parte(paso, c, dura=0):     # (cuánto va de este paso, detalle), contado en el disco
    if paso == 'archivo':
        n = sum(1 for x in lee(os.path.join(c, 'escenas.json')).get('escenas', []) if x['tipo'] in ('foto', 'filmacion', 'documento', 'collage')); k = sum(1 for i, x in lee(os.path.join(c, 'archivo-avance.json')).get('hecho', {}).items() if x and int(i) >= 0)
        return (min(1, k / n), f'{min(k, n)} de {n} imágenes') if n else (0, '')
    if paso == 'render' and dura:
        d = max(glob.glob(os.path.join(c, 'render', 'partes-*')), key=os.path.getmtime, default=''); n = max(1, round(dura / 12)); k = len([f for f in glob.glob(os.path.join(d, '[0-9]*.mp4')) if not f.endswith('.tmp.mp4')]) if d else 0
        return min(1, k / n), f'parte {min(k + 1, n)} de {n}'
    return 0, ''
def texto(titulo, paso, va=0., detalle='', cierre=''):
    n, a, b = PASOS[paso]; p = 100 if cierre == 'listo' else int(a + (b - a) * va); k = round(p * LARGO / 100); faltan = list(FALTAN)[list(PASOS).index(paso):]
    q = 'Listo. Te mando el video.' if cierre == 'listo' else cierre or n + (f': {detalle}' if detalle else '')
    return f"{titulo}\n{'▓' * k}{'░' * (LARGO - k)} {p} %\n{q}" + ('' if cierre or not faltan else f'\nFalta: {", ".join(faltan)}')
def muestra(guardado, video, t, fin=False):     # edita el mensaje de ese video; si no hay o lo borraron, manda uno sin sonido
    if not PRENDIDA: return
    with _c:
        try:
            if not tg.listo(): return
            d = lee(guardado); x = d.get(video) or {}; ch = tg.gente()[0][0]
            if x.get('texto') == t: return
            if x.get('fin'): x = {}     # terminó: si se rehace, empieza un mensaje nuevo
            if x.get('id'):
                try: tg.api('editMessageText', chat_id=ch, message_id=x['id'], text=t)
                except RuntimeError as e:
                    if 'not found' in str(e) or "can't be edited" in str(e): x = {}
                    elif 'not modified' not in str(e): return
            if not x.get('id'): x = {'id': tg.api('sendMessage', chat_id=ch, text=t, disable_notification=True)['message_id']}
            d[video] = {'id': x['id'], 'texto': t, 'fin': fin}
            with open(guardado + '.tmp', 'w', encoding='utf8') as f: json.dump(d, f, ensure_ascii=False)
            os.replace(guardado + '.tmp', guardado)
        except Exception as e: print('avance:', type(e).__name__, e if isinstance(e, RuntimeError) else '', flush=True)
@contextlib.contextmanager
def sigue(guardado, video, titulo, paso, c, dura=0):
    """Mientras dura el paso, actualiza la barra. El que llama deja en r['r'] lo que devolvió la acción."""
    r, para, tope = {}, threading.Event(), [0.]
    def va():
        k, t = parte(paso, c, dura); tope[0] = max(tope[0], k); return texto(titulo, paso, tope[0], t)
    def mira():
        while True:
            try: muestra(guardado, video, va())
            except Exception as e: print('avance:', type(e).__name__, flush=True)
            if para.wait(CADA): return
    h = threading.Thread(target=mira, daemon=True); h.start(); mal = ''
    try: yield r
    except BaseException: mal = 'Se cortó en este paso. Reintento solo en media hora.'; raise
    finally:
        para.set(); h.join(30); x = r.get('r') or {}
        if mal or x.get('pasa') is False: muestra(guardado, video, texto(titulo, paso, tope[0], cierre=mal or 'Frenado: ' + (x.get('motivo') or 'mirá el aviso')[:600]), fin=not mal)
        elif paso == 'final': muestra(guardado, video, texto(titulo, paso, 1, cierre='listo'), fin=True)
