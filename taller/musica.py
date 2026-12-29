"""Música del video: elige temas del catálogo propio, los acomoda debajo de la voz y suma los sonidos del tema. Reglas: fichas/musica.md
Uso: musica.py catalogo [cuántos]     baja temas nuevos de Incompetech (CC BY 4.0) y los anota en biblioteca/musica/indice.csv
"""
import csv, json, os, re, subprocess, sys, tempfile, time, datetime, urllib.request, numpy as np
from scipy.io import wavfile
AQ = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQ); BIB = os.path.join(RAIZ, 'biblioteca'); FF = os.path.join(RAIZ, 'herramientas', 'ffmpeg-9.1', 'ffmpeg-9.1-essentials_build', 'bin', 'ffmpeg.exe'); SR = 48000
SUAVE = getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0) | getattr(subprocess, 'CREATE_NO_WINDOW', 0)
CAMPOS = ['nombre', 'ruta', 'autor', 'enlace', 'licencia', 'mirado', 'credito', 'animo', 'instrumentos', 'pulso', 'dura', 'volumen']
ANIMOS = {'Dark': 'oscuro', 'Relaxed': 'tranquilo', 'Calming': 'calmo', 'Bright': 'claro', 'Mysterious': 'curioso, de misterio', 'Somber': 'sobrio, serio', 'Driving': 'con empuje', 'Grooving': 'con ritmo', 'Uplifting': 'esperanzado', 'Bouncy': 'liviano, saltarín', 'Mystical': 'etéreo', 'Suspenseful': 'en suspenso'}
TIMBRES = ['Piano', 'Guitar', 'Strings', 'Cello', 'Violin', 'Bass', 'Harp', 'Clarinet', 'Flute', 'Oboe', 'Bassoon', 'Marimba', 'Vibraphone', 'Glockenspiel', 'Celesta', 'Music Box', 'Kalimba', 'Accordion', 'Percussion', 'Dulcimer']
FUERA = r'Synth|Choir|Voice|Vocal|Drum Kit|Electric Guitar|Orchestra|Theremin|Organ|Banjo|Ukulele|Tuba|Whistle|Kazoo|Lute|Recorder|Pipes|Waterphone|Koto|Lyre|Sitar|Taiko|Ethnic|Didgeridoo|Gamelan|Sax|Trombone|Timpani|Steel Drum|Sarod|Santur|Tanpura|Metals'     # no parecen de documental sobrio
SIN = {'Epic', 'Action', 'Aggressive', 'Unnerving', 'Eerie', 'Humorous', 'Intense'}     # ni épica, ni miedo, ni burla
partes = lambda s: [x.strip() for x in (s or '').split(',') if x.strip()]
CONOCIDO = r'christmas|noel|adeste|carol|holiday|halloween|ghost|canon in|waltz|rag\b|musette|march|jingle|medieval|celtic|fantasy|horror|irish|pirate|polka|tango|circus|clown|snow|santa|wedding|bach|beethoven|satie|chopin|mozart|tchaikovsky|grieg|entertainer|angels|eastern|SCP-|pollo|celebration|enchanted'     # de fiesta, de fantasía o clásicos muy oídos
tiene = lambda t, i: any(t.lower().rstrip('s') in x.lower() for x in i)
def corre(*a): return subprocess.run([FF, '-hide_banner', '-nostats', *a], capture_output=True, creationflags=SUAVE)
def bien(*a):
    r = corre('-v', 'error', '-y', *a)
    if r.returncode: raise OSError('el sonido no salió: ' + r.stderr.decode('utf8', 'replace').strip()[-250:])
def lee(f): return np.frombuffer(corre('-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-').stdout, np.float32).reshape(-1, 2).copy()
def volumen(f):     # (volumen parejo, cuánto varía)
    s = corre('-i', f, '-af', 'ebur128', '-f', 'null', '-').stderr.decode('utf8', 'replace'); a, b = re.findall(r'I:\s+(-?[\d.]+) LUFS', s), re.findall(r'LRA:\s+(-?[\d.]+) LU', s); return (float(a[-1]), float(b[-1])) if a and b else (-70., 0.)
def indice(que='musica'):
    f = os.path.join(BIB, que, 'indice.csv')
    if not os.path.exists(f): return []
    r = list(csv.DictReader(open(f, encoding='utf-8-sig', newline=''))); return [x for x in r if all(x.get(k) for k in ('nombre', 'ruta', 'autor', 'enlace', 'licencia', 'mirado')) and os.path.exists(os.path.join(BIB, x['ruta']))]     # sin licencia anotada no se usa
def sonidos(): return '\n'.join(f"- {x['nombre']}: {x.get('descripcion', '')}" for x in indice('efectos'))
# ---- catálogo
def red(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'video-archive-research/1.0'}), timeout=90) as r: return r.read()
def candidatos(d, n, ya=()):     # los más variados entre sí, para que cada tema tenga de dónde elegir
    c = []
    for x in d:
        i, a = partes(x['instruments']), set(partes(x['feel'])); m = [int(k) for k in x['length'].split(':')]; s = m[0] * 3600 + m[1] * 60 + m[2]
        if x['license'].endswith('/by/4.0/') and x['title'] not in ya and 110 <= s <= 480 and i and a and not a & SIN and not re.search(FUERA, x['instruments'], re.I) and not re.search(CONOCIDO, x['title'] + ' ' + (x['description'] or ''), re.I) and any(tiene(t, i) for t in TIMBRES[:-2]) and any(tiene(t, i) for t in TIMBRES): c.append((x, [(p, t) for p in a for t in TIMBRES if tiene(t, i)] + [(p, int(x['bpm'] or 0) // 40) for p in a], s))
    v, o = {}, []
    while c and len(o) < n:
        k = max(range(len(c)), key=lambda k: (sum(1 / (1 + v.get(p, 0)) ** 2 for p in c[k][1]) / len(c[k][1]) ** .5, c[k][2])); x = c.pop(k); o.append(x)
        for p in x[1]: v[p] = v.get(p, 0) + 1
    return o
def catalogo(n=40):
    d = json.loads(red('https://incompetech.com/music/royalty-free/pieces.json')); d = d if isinstance(d, list) else list(d.values()); b = os.path.join(BIB, 'musica'); os.makedirs(os.path.join(b, 'temas'), exist_ok=True); os.makedirs(os.path.join(b, 'licencias'), exist_ok=True); f = os.path.join(b, 'indice.csv')
    ya = list(csv.DictReader(open(f, encoding='utf-8-sig', newline=''))) if os.path.exists(f) else []; li = os.path.join(b, 'licencias', 'incompetech.html')
    if not os.path.exists(li): open(li, 'wb').write(red('https://incompetech.com/music/royalty-free/licenses/'))
    for x, _, s in candidatos(d, max(0, n - len(ya)), {y['nombre'] for y in ya}):
        r = 'musica/temas/' + re.sub(r'[^A-Za-z0-9]+', '-', x['title']).strip('-') + '.mp3'; p = os.path.join(BIB, r); time.sleep(2)
        try: q = red(x['url']); open(p, 'wb').write(q)
        except OSError as e: print('no bajó', x['title'], e, flush=True); continue
        v, l = volumen(p)
        if v < -40 or l > 16: print('muy despareja', x['title'], v, l, flush=True); os.remove(p); continue     # pasa de casi nada a fuerte: debajo de una voz molesta
        ya.append(dict(nombre=x['title'], ruta=r, autor='Kevin MacLeod', enlace=x['url'], licencia='CC BY 4.0', mirado=str(datetime.date.today()), credito=' '.join(x['credit'].split()), animo=', '.join(partes(x['feel'])), instrumentos=', '.join(partes(x['instruments'])), pulso=x['bpm'], dura=s, volumen=v))
        with open(f + '.tmp', 'w', encoding='utf-8-sig', newline='') as h: w = csv.DictWriter(h, CAMPOS); w.writeheader(); w.writerows(ya)
        os.replace(f + '.tmp', f)
    print(len(ya), 'temas en el catálogo')
# ---- elegir
def tramos(m, voz):     # los tramos de la ficha, con sus segundos
    b = {x['n']: x['desde'] for x in voz['bloques']}; t = sorted((x for x in m['tramos'] if x['desde_bloque'] in b), key=lambda x: x['desde_bloque']); o = []
    for x in t: o.append({**x, 'desde': b[x['desde_bloque']]})
    if not o: raise ValueError('la ficha de música no tiene tramos')
    o[0]['desde'] = 0.
    for k, x in enumerate(o): x['hasta'] = o[k + 1]['desde'] if k + 1 < len(o) else voz['dura']
    return o
def puntos(x, t):
    a, i = partes(x['animo']), partes(x['instrumentos']); p = float(x['pulso'] or 0); q = {'lento': 75, 'medio': 105, 'rapido': 135}[t['pulso']]
    return 2 * sum(z in a for z in t['animos']) / max(1, len(t['animos'])) + 1.5 * sum(tiene(z, i) for z in t['timbres']) / max(1, len(t['timbres'])) + (.6 * max(0, 1 - abs(p - q) / 60) if p else 0)
def propone(m, voz, usados=(), n=3):
    """Hasta n opciones. Cada una: un tema principal y, si hay un giro que lo pide, otro para esos tramos."""
    ts = tramos(m, voz); T = indice(); T = [x for x in T if x['nombre'] not in usados] if sum(x['nombre'] not in usados for x in T) >= 2 * n else T
    if not T: raise ValueError('el catálogo de música está vacío')
    su = [x for x in ts if x['nivel'] != 'silencio'] or ts; du = lambda x: x['hasta'] - x['desde']; P = {x['nombre']: [puntos(x, t) for t in su] for x in T}; to = lambda a: sum(p * du(t) for p, t in zip(P[a], su)); o, van = [], set()
    for a in sorted(P, key=lambda a: -to(a)):
        if len(o) == n: break
        if a in van: continue
        gana = lambda b: sum(max(0, q - p - .5) * du(t) for p, q, t in zip(P[a], P[b], su))     # solo cambia de tema si el otro va bastante mejor
        b = max((x for x in P if x != a and x not in van), key=gana, default=None); b = b if b and gana(b) > .1 * sum(map(du, su)) else None; k = iter(range(len(su))); te = []
        for t in ts:
            if t not in su: te.append(None); continue
            j = next(k); te.append(b if b and P[b][j] - P[a][j] > .5 else a)
        van |= {x for x in te if x}; o.append({'temas': te})
    return o
# ---- mezclar
def empalme(x, desde, hasta):     # el lugar anterior que más se parece a «hasta», para repetir el tema sin que se note
    h = 2400; w = 4800; c = x[:, 0] + x[:, 1]; n = (len(c) - w) // h; e = np.log1p(40 * np.abs(np.fft.rfft(np.stack([c[k * h:k * h + w] * np.hanning(w) for k in range(n)]), axis=1))[:, 2:600]); e = np.add.reduceat(e, np.unique(np.geomspace(1, 590, 28).astype(int)) - 1, axis=1); e -= e.mean(1, keepdims=True); e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-6
    L = 80; f = min(hasta // h, n) - L; q = e[f:f + L]; ini, fin = desde // h, max(desde // h + 1, int(f - .35 * (hasta - desde) / h)); k = max(range(ini, fin), key=lambda k: float((e[k:k + L] * q).sum())); return k * h, f * h
def largo(x, n):     # lleva el tema a n muestras
    a = np.where(np.abs(x).max(1) > .02 * np.abs(x).max())[0]; x = x[a[0]:a[-1] + 1]
    if len(x) >= n: return x[:n]
    r = np.sqrt(np.convolve((x ** 2).mean(1)[::480], np.ones(200) / 200, 'same')); firme = np.where(r > .45 * np.median(r))[0]; fin = min(len(x), int(firme[-1]) * 480); v, h = empalme(x, int(.05 * len(x)), fin); c = SR // 2; o = x[:h + c].copy(); s = np.sqrt(np.linspace(0, 1, c))[:, None]
    while len(o) < n: o[-c:] = o[-c:] * s[::-1] + x[v:v + c] * s; o = np.concatenate((o, x[v + c:h + c]))
    return o[:n]
PROPIA = 'Música propia'; VOL_PROPIA = -21.5     # cerca de lo que tenía juguetes contra la voz. Los temas del catálogo van a -28, bastante más atrás (medido el 29/12/2026)
def propia(op, ts, dura):
    import compone
    x = compone.compone(ts, dura, op['propia'], op.get('receta', 'piano')); t = os.path.join(tempfile.gettempdir(), f'propia-{os.getpid()}.wav'); wavfile.write(t, SR, x / max(1., np.abs(x).max())); v = volumen(t)[0] + 20 * np.log10(max(1., np.abs(x).max())); os.remove(t); return x * 10 ** ((VOL_PROPIA - v) / 20)
def pista(op, ts, dura, vol=-28.):     # la música sola, con sus cambios. «bajo» acompaña desde lejos y «silencio» corta
    if op.get('propia'): return propia(op, ts, dura)
    N = int(dura * SR); o = np.zeros((N, 2), np.float32); T = {x['nombre']: x for x in indice()}; g = []
    for t, a in zip(ts, op['temas']):
        if g and g[-1]['tema'] == a: g[-1]['hasta'] = t['hasta']; g[-1]['ts'].append(t)
        else: g.append({'tema': a, 'desde': t['desde'], 'hasta': t['hasta'], 'ts': [t]})
    g[-1]['hasta'] = dura; F = SR; dado = {}
    for k, x in enumerate(g):
        if not x['tema']: continue
        if x['tema'] not in T: raise ValueError(f"«{x['tema']}» ya no está en el catálogo")
        y = T[x['tema']]; i, j = int(max(0, x['desde'] - .8) * SR), min(N, int((x['hasta'] + .8) * SR)); n = j - i; de = dado.get(x['tema'], 0); s = largo(lee(os.path.join(BIB, y['ruta'])), de + n)[de:]; dado[x['tema']] = de + n; s = s * 10 ** ((vol - float(y['volumen'])) / 20); e = np.ones(n)
        for t in x['ts']:
            if t['nivel'] == 'bajo': e[max(0, int(t['desde'] * SR) - i):max(0, int(t['hasta'] * SR) - i)] = .5
        e = np.convolve(np.pad(e, F // 2, 'edge')[::48], np.ones(F // 48) / (F // 48), 'valid'); e = np.interp(np.arange(n), np.linspace(0, n, len(e)), e)
        if i: e[:F] *= np.sqrt(np.linspace(0, 1, F))
        if j < N: e[-F:] *= np.sqrt(np.linspace(1, 0, F))
        o[i:j] += (s * e[:, None]).astype(np.float32)
    f = int(min(3, dura / 4) * SR); o[-f:] *= np.linspace(1, 0, f)[:, None]; return o
def pone_sonidos(o, m, voz):     # en la pausa antes de cada bloque, para no pisar la voz
    E = {x['nombre']: x for x in indice('efectos')}; b = voz['bloques']; puestos = []
    for s in m.get('sonidos', []):
        k = next((k for k, x in enumerate(b) if x['n'] == s['bloque']), None)
        q = s['nombre'].split(':')[0].strip()     # a veces Claude copia también la descripción
        if not k or q not in E: continue     # el bloque 0 arranca con la voz
        x = lee(os.path.join(BIB, E[q]['ruta'])); a = np.where(np.abs(x).max(1) > .05 * np.abs(x).max())[0]; x = x[max(0, a[0] - 200):a[-1]]; i = int((b[k - 1]['hasta'] + .08) * SR); n = min(len(x), int((b[k]['desde'] - b[k - 1]['hasta'] + .35) * SR), len(o) - i); x = x[:n] * (.09 / np.sqrt(np.mean(x[:n] ** 2) + 1e-9)); x = np.clip(x, -.5, .5); f = min(n // 2, int(.3 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]; o[i:i + n] += x * .55; puestos.append(q)
    return puestos
def mezcla(voz_wav, voz, m, op, salida, dura, desde=0., hasta=None):
    """Voz al frente a -16 LUFS; la música baja sola cuando hay voz. La voz no se toca: solo se le da volumen."""
    v = lee(voz_wav); N = int(dura * SR); v = np.pad(v, ((0, max(0, N - len(v))), (0, 0)))[:N]; v *= 10 ** ((-17 - volumen(voz_wav)[0]) / 20); mu = pista(op, tramos(m, voz), dura); ab = np.abs(v).max(1)[::48]; en = np.interp(np.arange(N), np.arange(len(ab)) * 48, np.convolve(ab, np.ones(400) / 400, 'same')); mu *= (1 - .35 * np.clip(en / .05, 0, 1))[:, None].astype(np.float32); pu = pone_sonidos(mu, m, voz); x = v + mu
    if desde or hasta: x = x[int(desde * SR):int((hasta or dura) * SR)].copy(); f = SR // 2; x[-f:] *= np.linspace(1, 0, f)[:, None]
    t = salida + '.tmp.wav'; wavfile.write(t, SR, x.astype(np.float32)); g = -16 - volumen(t)[0]
    bien('-i', t, '-af', f'volume={g:.1f}dB,aresample=192000,alimiter=limit=0.84:attack=5:release=120:level=0,aresample=48000', *(['-c:a', 'libmp3lame', '-b:a', '160k'] if salida.endswith('.mp3') else ['-c:a', 'pcm_s16le']), salida); os.remove(t); return pu
def muestra(voz):     # 20 segundos de voz corrida, después del gancho y sin cortar una idea al empezar
    b = voz['bloques']; k = next((x['desde'] for x in b[1:] if x['desde'] >= 8), 0.); return max(0, min(k - .3, voz['dura'] - 20)), min(voz['dura'], max(20, k + 19.7))
def creditos(op, m=None):
    T = {x['nombre']: x for x in indice()}; return ['Música propia, con instrumentos grabados de libre uso (CC0): no necesita crédito'] if op.get('propia') else [T[a]['credito'] for a in dict.fromkeys(x for x in op['temas'] if x)]
def pega(video, audio, salida):     # la imagen no se vuelve a comprimir
    t = salida[:-4] + '-tmp.mp4'; bien('-i', video, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', t); os.replace(t, salida)
if __name__ == '__main__' and sys.argv[1:2] == ['catalogo']: catalogo(int(sys.argv[2]) if len(sys.argv) > 2 else 40)
