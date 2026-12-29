"""De un guion aprobado a la narración con la voz B grave (fichas/voces/voz-b-grave.md). Programa fijo: no usa Claude.
Uso: voz.py guion.md carpeta_audio      retoma donde quedó; deja voz.wav, voz.mp3 y voz.json (bloques y tiempo de cada palabra)
La toma va tal cual sale: solo se saca el silencio de las puntas y se empareja el volumen. Si una toma dice mal una palabra o sube el final sin ser pregunta, prueba otra semilla.
"""
import time, json, os, re, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); RAIZ = os.path.dirname(AQ)
FICHA = os.path.join(RAIZ, 'fichas', 'voces', 'voz-b-grave.md'); REF = os.path.join(RAIZ, 'voz', 'voz_B_grave_referencia.wav')
SEMILLAS = (31, 32, 33); PALABRAS = 45

# ---- texto: lo que se escribe y lo que lee la voz
U = 'cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve'.split()
D = dict(zip(range(3, 10), 'treinta cuarenta cincuenta sesenta setenta ochenta noventa'.split())); C = ' ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos'.split(' ')
def numero(n, corto=False, fem=False):     # corto: «un», «veintiún» delante de algo masculino
    if n < 30: s = U[n]
    elif n < 100: s = D[n // 10] + (' y ' + U[n % 10] if n % 10 else '')
    elif n == 100: return 'cien'
    elif n < 1000:
        s = C[n // 100]; s = s.replace('ientos', 'ientas') if fem else s
        return s + (' ' + numero(n % 100, corto, fem) if n % 100 else '')
    elif n < 10**6: m = n // 1000; return ('' if m == 1 else numero(m, True, fem) + ' ') + 'mil' + (' ' + numero(n % 1000, corto, fem) if n % 1000 else '')
    else: m = n // 10**6; return ('un millón' if m == 1 else numero(m, True) + ' millones') + (' ' + numero(n % 10**6, corto, fem) if n % 10**6 else '')
    if n % 10 == 1 and n != 11: s = s[:-1] + 'a' if fem else s.replace('veintiuno', 'veintiún') if corto and n == 21 else s[:-1] if corto else s
    return s
ROMANO = dict(I=1, V=5, X=10, L=50, C=100)
def romano(r): v = [ROMANO[c] for c in r]; return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))
def en_palabras(t):
    t = re.sub(r'\b(siglos?) ([IVXLC]+)\b', lambda m: m[1] + ' ' + numero(romano(m[2])), t); t = re.sub(r'(?<=\d)\s*%', ' por ciento', t); t = re.sub(r'\$\s*(\d[\d.,]*\d|\d)(?! *(?:millones|mil) de)', r'\1 pesos', t)
    def f(m):
        e = int(m[1].replace('.', '')); sig = (re.match(r'\s+([a-záéíóúñü]+)', t[m.end():], re.I) or [None, ''])[1].lower(); fem = bool(re.search('[^i]as$', sig)) and sig not in ('mapas', 'problemas', 'programas', 'sistemas', 'temas') or sig in ('veces', 'mujeres')
        if m[2]: return numero(e) + ' coma ' + ' '.join([U[0]] * (len(m[2]) - len(m[2].lstrip('0'))) + ([numero(int(m[2]))] if int(m[2]) else []))
        s = numero(e, bool(sig) and sig not in ('de', 'y', 'o', 'por', 'a', 'al', 'en', 'el', 'la', 'que', 'hasta', 'con'), fem)
        return s + (' de' if e >= 10**6 and e % 10**6 == 0 and sig and sig not in ('de', 'y', 'o') else '')
    return re.sub(r'(?<![\w.,])(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(?!\w)', f, t)
def marcas():     # la tabla de la ficha: cómo se escribe cada marca para que suene bien
    return [(a.strip(), b.strip()) for a, b in re.findall(r'^\|([^|]+)\|([^|]+)\|[^|]*\|\s*$', open(FICHA, encoding='utf8').read(), re.M) if a.strip() not in ('Marca', '---') and set(a.strip()) != {'-'}]
def limpia(t): return re.sub(r'\s+', ' ', re.sub(r'\s*\[\d+\](?:\s*\[\d+\])*', '', t).replace('**', '')).strip()     # sin números de fuente
def hablado(t):
    t = re.sub(r'["«»“”]', '', t); t = re.sub(r'\.\.\.|…', '', t) if re.search(r'(\.\.\.|…)[?!]', t) else t; t = en_palabras(t)
    for a, b in marcas(): t = re.sub(rf'(?<!\w){re.escape(a)}(?!\w)', b, t)
    return t
def bloques(guion):     # [(texto, fin de párrafo)]
    o = []
    for p in re.split(r'\n\s*\n', guion.replace('\r', '')):
        p = limpia(p); junto = ''
        if not p or p.startswith('#'): continue
        for x in re.split(r'(?<=[.?!…])["»”]?\s+(?=[¿¡"«“A-ZÁÉÍÓÚÑ])', p):
            if junto and len((junto + ' ' + x).split()) > PALABRAS: o.append((junto, False)); junto = x
            else: junto = (junto + ' ' + x).strip()
        o.append((junto, True))
    return o
def dudosas(b): return sorted({w for t, _ in b for w in re.findall(r'\S*[\d/&@+=ºª°]\S*', hablado(t))})     # lo que el programa no sabe leer

# ---- tomas
def dice(texto, f, semilla):
    exe = os.path.join(RAIZ, 'herramientas', 'audiocpp-0.9.9', 'audiocpp_cli.exe'); tmp = f[:-4] + '.tmp.wav'
    for k in range(8):     # otro programa puede estar usando la memoria de la placa: espera y repite, hasta 5 minutos
        r = subprocess.run([exe, '--config-file', os.path.join(AQ, 'voz-prueba.yaml'), '--backend', 'vulkan', '--voice-ref', REF, '--text', texto, '--seed', str(semilla), '--max-tokens', '450', '--out', tmp], cwd=RAIZ, stdin=subprocess.DEVNULL, capture_output=True, encoding='utf8', errors='replace', timeout=600, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if not r.returncode or 'OutOfDeviceMemory' not in (r.stderr or '') + (r.stdout or ''): break
        if k < 7: time.sleep(10 * (k + 1))
    if r.returncode or not os.path.exists(tmp): raise RuntimeError('la voz falló: ' + (r.stderr or r.stdout).strip()[-200:])
    os.replace(tmp, f)
def transcribe(fs, d):
    if not fs: return {}
    s = os.path.join(d, '_tr.json'); subprocess.run([sys.executable.replace('pythonw', 'python'), os.path.join(AQ, 'transcribir.py'), s, *fs], check=True, capture_output=True, env={**os.environ, 'PYTHONIOENCODING': 'utf8'}, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)); o = json.load(open(s, encoding='utf8')); os.remove(s); return o
def revisa(f, texto, m):     # (puntaje, avisos)
    import numpy as np, parselmouth as P, ritmo as R
    if not m: return 0, ['no se entendió nada']
    x = R.lee(f); t = en_palabras(re.sub(r'["«»“”]', '', texto)); W, T, igual = R.tiempos(t, [(en_palabras(w), a, b) for w, a, b in m]); av = []
    p = P.Sound(x.astype(float), R.SR).to_pitch(.01, 45, 300); ts = p.xs(); h = p.selected_array['frequency']; i = 0
    for k, w in enumerate(W):
        if R.signo(w) in ('.', '?') or k == len(W) - 1:
            y = h[(ts >= T[i][0]) & (ts <= T[k][1] + .1)]; y = y[y > 0]; i = k + 1
            if len(y) >= 25 and R.signo(w) != '?' and 12 * np.log2(np.median(y[-10:]) / np.median(y)) > 1: av.append(f'sube al final en «{w}»')
    if igual < .93: av.insert(0, 'se oyó: ' + ' '.join(w for w, _, _ in m))
    return igual - .1 * sum('sube' in a for a in av), av
def narra(guion, d, vivo=lambda: None):
    import numpy as np, ritmo as R
    from scipy.io import wavfile
    B = bloques(guion); raras = dudosas(B)
    if raras: raise ValueError('no sé cómo se leen en voz alta: ' + ', '.join(raras) + '. Escribilos en palabras.')
    os.makedirs(os.path.join(d, 'tomas'), exist_ok=True); rt = os.path.join(d, 'tomas', 'tomas.json'); hechas = json.load(open(rt, encoding='utf8')) if os.path.exists(rt) else {}
    guarda = lambda: json.dump(hechas, open(rt, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    import hashlib; ficha = lambda t, s: hashlib.sha256(f'{hablado(t)}|{s}'.encode()).hexdigest()[:12]; mejor = {}
    for s in SEMILLAS:     # la segunda y la tercera, solo para los bloques que salieron mal
        faltan = [t for t, _ in B if t not in mejor or mejor[t]['avisos']]; faltan = list(dict.fromkeys(faltan))
        for t in faltan:
            f = os.path.join(d, 'tomas', ficha(t, s) + '.wav'); vivo()
            if not os.path.exists(f): dice(hablado(t), f, s)
        nuevas = [t for t in faltan if ficha(t, s) not in hechas]; M = transcribe([os.path.join(d, 'tomas', ficha(t, s) + '.wav') for t in nuevas], d); vivo()
        for t in nuevas: k = ficha(t, s); p, av = revisa(os.path.join(d, 'tomas', k + '.wav'), t, M[k + '.wav']); hechas[k] = {'puntaje': round(float(p), 3), 'avisos': av, 'marcas': M[k + '.wav'], 'texto': t, 'semilla': s}
        guarda()
        for t in faltan:
            x = {**hechas[ficha(t, s)], 'toma': ficha(t, s) + '.wav'}
            if t not in mejor or x['puntaje'] > mejor[t]['puntaje']: mejor[t] = x
    partes, o, ahora = [np.zeros(int(.05 * R.SR), np.float32)], [], .05
    for k, (t, fin) in enumerate(B):
        x = mejor[t]; y = R.lee(os.path.join(d, 'tomas', x['toma'])); a, b, _ = R.silencios(y); a = max(0, a - .03); y = y[int(a * R.SR):int((b + .08) * R.SR)].copy(); q = int(.04 * R.SR); y[-q:] *= np.linspace(1, 0, q); y *= .09 / np.sqrt(np.mean(y[np.abs(y) > .02] ** 2)); y *= min(1, .97 / np.abs(y).max())
        W, T, _ = R.tiempos(t, x['marcas']) if en_palabras(t) == t else R.tiempos(en_palabras(t), [(en_palabras(w), i, j) for w, i, j in x['marcas']])
        if len(W) != len(t.split()): W, T = reparte(t, W, T)
        y, T = pausa_citas(y, W, [(max(0, i - a), max(0, j - a)) for i, j in T], R.SR); a = 0
        o.append({'n': k, 'texto': t, 'desde': round(ahora, 3), 'hasta': round(ahora + len(y) / R.SR, 3), 'fin_parrafo': fin, 'toma': x['toma'], 'avisos': x['avisos'], 'palabras': [[w, round(ahora + max(0, i - a), 3), round(ahora + max(0, j - a), 3)] for w, (i, j) in zip(W, T)]})
        s = 0 if k == len(B) - 1 else .5 if t.endswith(':') else .7 if not fin else 1.6 if len(t.split()) <= 10 and k else 1.1     # tabla de ritmo de la guía 1
        partes += [y, np.zeros(int(s * R.SR), np.float32)]; ahora += len(y) / R.SR + int(s * R.SR) / R.SR
    z = np.concatenate(partes); w = os.path.join(d, 'voz.wav'); wavfile.write(w, R.SR, z.astype(np.float32)); subprocess.run([R.FF, '-v', 'error', '-y', '-i', w, '-b:a', '128k', w[:-3] + 'mp3'], check=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    r = {'dura': round(len(z) / R.SR, 2), 'bloques': o, 'escuchar': [{'n': x['n'], 'desde': x['desde'], 'texto': x['texto'], 'avisos': x['avisos']} for x in o if x['avisos']]}; json.dump(r, open(os.path.join(d, 'voz.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1); return r
ANTES_DE_CITA = .45     # segundos de silencio antes de una cita textual (Agus, 28/12/2026)
def pausa_citas(y, W, T, SR):     # abre un silencio justo antes de la comilla; la voz no se toca
    import numpy as np
    T = [tuple(x) for x in T]; i = 1
    while i < len(W):
        if re.match('["«“]', W[i]):
            fin = next((j for j in range(i, len(W)) if re.search('["»”]', W[j][1:] if j == i else W[j])), len(W) - 1); falta = ANTES_DE_CITA - (T[i][0] - T[i - 1][1])
            if fin - i >= 2 and falta > .08:     # tres palabras o más: una palabra suelta entre comillas no es una cita
                a, b = max(0, int((T[i - 1][1] - .03) * SR)), min(len(y), int((T[i][0] + .03) * SR)); n = int(.008 * SR); e = np.convolve(np.square(y[a:b]), np.ones(n) / n, 'same') if b - a > n else np.array([0.]); c = a + int(np.argmin(e)); q = min(int(.006 * SR), c, len(y) - c); u, v = y[:c].copy(), y[c:].copy()
                if q: u[-q:] *= np.linspace(1, 0, q); v[:q] *= np.linspace(0, 1, q)
                y = np.concatenate([u, np.zeros(int(falta * SR), y.dtype), v]); T = T[:i] + [(p + falta, r + falta) for p, r in T[i:]]
            i = fin
        i += 1
    return y, T
def reparte(t, W, T):     # «2005» se dice en tres palabras: vuelve a los tiempos del texto escrito
    o = []; i = 0
    for w in t.split():
        n = max(1, len(en_palabras(w).split())); i2 = min(i + n, len(W)); i = min(i, len(W) - 1); o.append((T[i][0], T[max(i, i2 - 1)][1])); i = i2
    return t.split(), o
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); import control_escritura as ce, time
    s = ce.lee(sys.argv[1]); a, b = ce.limites(s); t = time.time(); r = narra(s[a:b], sys.argv[2], lambda: print('.', end='', flush=True)); print('\n', r['dura'], 's de voz en', round(time.time() - t), 's;', len(r['bloques']), 'bloques'); [print(x) for x in r['escuchar']]
