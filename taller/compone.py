"""Música propia del video, tocada con instrumentos reales grabados (CC0). Es el método de juguetes, el que le gustó a Agus, hecho programa: base de piano de punta a punta, una melodía propia y el instrumento del tema.
Lee la misma ficha de música que escribe Claude con las escenas. No usa IA para componer: la melodía sale de reglas fijas y del título, así que un video siempre da la misma música y dos videos dan distinta.
Uso: compone.py <carpeta del video> <salida.wav>"""
import functools, glob, hashlib, json, os, random, re, sys, numpy as np
import musica as M
SR = M.SR; S = os.path.join(M.RAIZ, 'herramientas', 'samples-cc0'); NOTA = dict(zip(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'], range(12)))
CAJAS = {'Piano': ('VCSL/Chordophones/Zithers/Grand Piano, Kawai/Sustains', '*_v2_rr1_Player.wav'), 'Harp': ('VCSL/Chordophones/Composite Chordophones/Concert Harp', '*_mf*.wav'), 'Marimba': ('VCSL/Idiophones/Struck Idiophones/Marimba', '*_med_01.wav'),
         'Vibraphone': ('VCSL/Idiophones/Struck Idiophones/Vibraphone/Soft Mallets', '*_v2_*.wav'), 'Pizz': ('VSCO-2-CE/Strings/Cello Section/pizzT', '*_v1_RR1.wav'), 'Bajo': ('VSCO-2-CE/Strings/Solo Contrabass/Pizz', '*_v1_rr1.wav'), 'Music Box': ('musicbox', '*.flac'),
         'Celesta': ('VCSL/Idiophones/Struck Idiophones/Glockenspiel', 'glock_soft_*.wav'), 'Flauta': ('VSCO-2-CE/Woodwinds/Flute/susNV', '*_v1_1.wav'), 'Chelo': ('VSCO-2-CE/Strings/Cello Section/susvib', '*_v1_1.wav')}
QUIEN = {'Music Box': 'Music Box', 'Glockenspiel': 'Music Box', 'Celesta': 'Music Box', 'Kalimba': 'Marimba', 'Marimba': 'Marimba', 'Vibraphone': 'Vibraphone', 'Harp': 'Harp', 'Guitar': 'Harp', 'Dulcimer': 'Harp', 'Strings': 'Pizz', 'Cello': 'Pizz', 'Violin': 'Pizz'}     # qué instrumento grabado hace cada timbre de la ficha
OCTAVA = {'Harp': 0}     # medido el 29/12/2026: salvo el arpa, todas suenan una octava arriba de lo que dice el nombre del archivo
def pico(a): w = a[1500:1500 + SR]; k = np.abs(np.fft.rfft(w * np.hanning(len(w)), SR * 4))[1000:].argmax() + 1000; return 69 + 12 * np.log2(k / 4 / 440)     # la cajita no trae la nota en el nombre
@functools.lru_cache(None)
def muestras(q):
    d, p = CAJAS[q]; o = {}
    for f in sorted(glob.glob(os.path.join(glob.escape(os.path.join(S, d)), p))):
        a = M.lee(f).mean(1); i = int(np.argmax(np.abs(a) > .05 * np.abs(a).max())); a = a[max(0, i - 200):i + 6 * SR]; x = re.search(r'_([A-G]#?)(-?\d)_', os.path.basename(f)); m = 12 * (int(x[2]) + 1) + NOTA[x[1]] + OCTAVA.get(q, 12) if x else pico(a); o[m] = a / np.abs(a).max()
    if not o: raise ValueError(f'faltan las muestras de {q}')
    return o
@functools.lru_cache(4000)
def tecla(q, m, dura):
    T = muestras(q); b = min(T, key=lambda x: abs(x - m)); r = 2 ** ((m - b) / 12); a = T[b]; n = min(int(dura * SR), int((len(a) - 2) / r)); a = np.interp(np.arange(n) * r, np.arange(len(a)), a); k = max(1, int(.45 * n)); a[-k:] *= np.linspace(1, 0, k) ** 2; return a / (np.sqrt(np.mean(a[:SR // 3] ** 2)) + 1e-9) * .16
MENOR = [[(45, 0), (41, 1), (38, 0), (40, 0)], [(45, 0), (43, 1), (41, 1), (40, 0)], [(45, 0), (38, 0), (41, 1), (43, 1)], [(45, 0), (48, 1), (38, 0), (40, 0)]]; MAYOR = [(48, 1), (43, 1), (45, 0), (41, 1)]; ESCALA = [0, 2, 3, 5, 7, 8, 10]
def melodia(r):     # frase de 4 compases y su respuesta: pasos cortos, un salto, y termina en la nota de base
    def frase(ini, fin):
        g, o = ini, [ini]
        for k in range(4): g += r.choice([-1, 1, -1, 1, 2, -2, 3] if k != 2 else [2, 3, -2]); g = max(-1, min(8, g)); o.append(g)
        return o + [fin]
    a, b = frase(r.choice([0, 2, 4]), 4), frase(r.choice([4, 5, 7]), 0); return a, b
def grado(g): return 12 * (g // 7) + ESCALA[g % 7]
RITMOS = [(0, 3, 6, 8, 11, 14), (0, 2, 4, 8, 10, 12), (0, 3, 4, 8, 11, 12)]
def con_piano(ts, dura, titulo):     # la receta de juguetes y Favaloro. No se toca: a Agus le gustó así (29/12/2026)
    """Los tramos de la ficha, ya con sus segundos. Devuelve la pista en estéreo, sin nivelar."""
    r = random.Random(int(hashlib.sha256(titulo.encode()).hexdigest()[:12], 16)); N = int(dura * SR); o = np.zeros((N + 8 * SR, 2)); peso = {p: sum(t['hasta'] - t['desde'] for t in ts if t['pulso'] == p and t['nivel'] != 'silencio') for p in ('lento', 'medio', 'rapido')}
    paso = {'lento': .42, 'medio': .375, 'rapido': .33}[max(peso, key=peso.get)]; tono = r.choice([0, 0, -2, 2, 3]); AC = r.choice(MENOR); A, B = melodia(r); RI = r.choice(RITMOS); fin = dura - 2.6
    def pon(q, t, m, g, d=1.6, lado=0.):
        t += r.uniform(-.006, .006); i = max(0, int(t * SR)); a = tecla(q, m + tono, d) * g * r.uniform(.92, 1.06); n = min(len(a), len(o) - i); o[i:i + n, 0] += a[:n] * (1 - max(0, lado)); o[i:i + n, 1] += a[:n] * (1 + min(0, lado))
    bombo = [M.lee(f).mean(1)[:SR] for f in sorted(glob.glob(os.path.join(S, 'VCSL', 'Membranophones', 'Struck Membranophones', 'Bass Drum 1', '*_v2_*')))]; bombo = [b[int(np.argmax(np.abs(b) > .05 * np.abs(b).max())):] / np.abs(b).max() for b in bombo]; todos = list(dict.fromkeys(QUIEN[x] for t in ts for x in t['timbres'] if x in QUIEN)) or ['Marimba']
    k = 0; AL = r.choice([(0, 2, 1, 2, 3, 2, 1, 2), (0, 1, 2, 3, 2, 1, 2, 1), (0, 2, 3, 2, 1, 2, 3, 1)])
    while k * paso < fin:
        t = .05 + k * paso; n = next((j for j, x in enumerate(ts) if x['desde'] <= t < x['hasta']), len(ts) - 1); x = ts[n]; co, p = divmod(k, 16); k += 1
        if x['nivel'] == 'silencio': continue
        bajo = x['nivel'] == 'bajo'; claro = any(a in ('Bright', 'Uplifting') for a in x['animos']) and not bajo; raiz, may = (MAYOR if claro else AC)[co % 4]; iv = (0, 7, 12, 16 if may else 15); mio = [QUIEN[z] for z in x['timbres'] if z in QUIEN]; voz = mio[0] if mio else todos[n % len(todos)]; ultimo = n == len(ts) - 1; sube = min(1, .35 + (t - x['desde']) / 5) if n == 0 or ts[n - 1]['nivel'] == 'silencio' else 1.
        ciclo = (co // 4) % 4     # cada cuatro compases cambia algo, para que no canse
        if bajo:
            if p in (0, 6, 8, 14): pon('Piano', t, raiz + 12 + iv[(0, 2, 1, 3)[p % 4 if p % 4 else p // 8]], .5 * sube, 2.6)
            if p == 0: pon('Piano', t, raiz, .5 * sube, 3.8)
            continue
        pon('Piano', t, raiz + 12 + iv[AL[p % 8]], (.62 if p % 4 == 0 else .42) * sube, 1.5, -.15)
        if p in (0, 8): pon('Piano', t, raiz, .5 * sube, 2.8)
        if n and p in (0, 6, 10) and ciclo != 3: pon('Bajo', t, raiz if raiz >= 40 else raiz + 12, .55 * sube, .9)
        if p in (0, 6, 8) and not (ciclo == 3 and co % 4 > 1): b = bombo[k % len(bombo)]; i = int(t * SR); o[i:i + len(b)] += b[:, None] * .10 * sube
        if n and not ultimo and p % 2 == 0 and ciclo in (1, 2): pon('Pizz', t, raiz + 12 + iv[(0, 1, 2, 1)[(p // 2) % 4]], .34 * sube, .5, .3)     # el trámite que se repite
        canta = ciclo in (0, 2) if n == 0 or ultimo else ciclo in (1, 3)
        if canta and p in RI: fr = A if co % 4 < 2 else B; g = fr[RI.index(p)] if co % 2 == 0 or p < 8 else fr[-1]; m = 69 + grado(g); pon(voz, t, m if voz != 'Pizz' else m - 12, .5 * sube, 2.2, .2) if co % 2 == 0 or p in RI[:3] else None
    for j, g in enumerate((A + [0])[:4] + [0]): pon(todos[0], fin + .1 + j * .5 * (1 + .1 * j), 69 + grado(g) if todos[0] != 'Pizz' else 57 + grado(g), .5, 2.4)     # el cierre: la melodía, sola y más lenta
    pon('Piano', fin + .1, 45, .5, 4); o = o[:N]; e = np.ones(N)
    for x in ts:
        if x['nivel'] == 'silencio':     # la voz queda sola en el hecho: lo que venía sonando se apaga en un segundo
            i, j = int(x['desde'] * SR), min(N, int(x['hasta'] * SR)); f = min(SR, j - i); e[i:i + f] = np.linspace(1, 0, f); e[i + f:j] = 0
    f = int(.6 * SR); e[-f:] *= np.linspace(1, 0, f); return (o * e[:, None]).astype(np.float32)
# ---- las otras recetas. Cada capa: (instrumento, pasos en que toca, notas del acorde que va dando, fuerza, cuánto dura, en qué ciclos suena, desde qué tramo, si sigue cuando la música va baja)
T4 = (0, 1, 2, 3)
RECETAS = {
    'piano': dict(que='piano que no para, bombo suave y melodía', pulsos=('medio',), animos=('Mysterious', 'Relaxed', 'Bright')),
    'vals': dict(que='tres tiempos, arpa que acompaña y flauta', pulsos=('lento', 'medio'), animos=('Relaxed', 'Calming', 'Bright', 'Uplifting'), compas=6, paso=(.36, .32, .29), canta=('Flauta', 'Vibraphone', 'Music Box'), larga=2.2,
        capas=[('Piano', (0,), (0,), .5, 2.2, T4, 0, True), ('Harp', (2, 4), (5, 6), .5, 1.6, T4, 0, True), ('Harp', (3, 5), (4, 5), .28, 1.4, (1, 3), 0, False), ('Bajo', (0,), (0,), .5, 1.1, (0, 1, 2), 1, False), ('Chelo', (0,), (2,), .2, 2.3, (2, 3), 1, False)], ritmos=[(0, 3, 4, 6, 9, 10), (0, 2, 4, 6, 8, 10), (0, 4, 5, 6, 8, 9)]),
    'tramite': dict(que='cuerdas pulsadas que se repiten, contrabajo y marimba', pulsos=('medio', 'rapido'), animos=('Mysterious', 'Driving', 'Suspenseful', 'Bouncy'), compas=8, paso=(.36, .32, .28), canta=('Marimba', 'Harp', 'Vibraphone'), larga=1.4,
        capas=[('Pizz', (0, 3, 6), (4, 5, 6), .5, .6, T4, 0, True), ('Pizz', (1, 4, 7), (2, 4, 5), .27, .4, (1, 2, 3), 0, False), ('Bajo', (0, 5), (0, 2), .55, .8, T4, 0, False), ('Piano', (0,), (5, 6, 7), .3, 2.6, (0, 2), 1, False), ('Bombo', (0, 5), (), .1, 0, (1, 2), 1, False)], ritmos=[(0, 3, 6, 8, 11, 12), (2, 3, 4, 8, 10, 12), (0, 1, 3, 8, 9, 11)]),
    'espera': dict(que='acordes espaciados de piano, chelo de fondo y vibráfono', pulsos=('lento',), animos=('Somber', 'Calming', 'Dark', 'Mystical'), compas=8, paso=(.46, .42, .38), canta=('Vibraphone', 'Flauta', 'Harp'), larga=3.2,
        capas=[('Piano', (0,), (0, 4, 5, 6), .44, 3.8, T4, 0, True), ('Piano', (4,), (5, 6, 7), .27, 2.8, (1, 2, 3), 0, False), ('Chelo', (0,), (2,), .26, 4., T4, 0, True), ('Chelo', (0,), (4,), .17, 4., (2, 3), 1, False), ('Harp', (2, 3, 5, 6), (4, 5, 6, 5), .27, 1.6, (1, 3), 1, False)], ritmos=[(0, 4, 6, 8, 12, 13), (2, 4, 6, 8, 11, 12), (0, 3, 4, 8, 10, 12)]),
    'mecanismo': dict(que='marimba y piano que se contestan, como un engranaje', pulsos=('medio', 'rapido'), animos=('Mysterious', 'Driving', 'Grooving', 'Somber'), compas=16, paso=(.21, .19, .17), canta=('Harp', 'Celesta', 'Flauta'), larga=2.6,
        capas=[('Marimba', (0, 2, 3, 5, 6, 8, 10, 11, 13, 14), (4, 6, 5, 4, 6, 5, 4, 6, 5, 6), .42, .5, T4, 0, True), ('Piano', (1, 4, 7, 9, 12, 15), (7, 8, 7, 6, 8, 7), .27, .9, (1, 2, 3), 0, False), ('Piano', (0,), (0,), .5, 3., T4, 0, True), ('Bajo', (0, 6, 11), (0, 0, 2), .5, .8, (1, 2), 1, False)], ritmos=[(0, 6, 11, 16, 22, 28), (0, 4, 12, 16, 20, 28), (4, 8, 14, 16, 24, 28)]),
    'caminata': dict(que='contrabajo que camina, vibráfono a contratiempo y piano', pulsos=('medio', 'rapido'), animos=('Grooving', 'Relaxed', 'Bouncy', 'Mysterious'), compas=8, paso=(.36, .32, .28), canta=('Piano', 'Harp', 'Vibraphone'), larga=1.5, columpio=.18,
        capas=[('Bajo', (0, 2, 4, 6), (0, 1, 2, 3), .4, .75, T4, 0, True), ('Pizz', (0, 2, 4, 6), (4, 5, 6, 5), .3, .5, T4, 0, True), ('Vibraphone', (3,), (5, 6, 7), .24, 1.2, T4, 0, True), ('Vibraphone', (7,), (4, 5, 6), .2, .8, (1, 3), 0, False), ('Bombo', (0, 4), (), .07, 0, (1, 2, 3), 1, False), ('Harp', (0,), (5,), .3, 2., (2,), 1, False)], ritmos=[(1, 2, 4, 8, 9, 11), (0, 2, 3, 8, 11, 12), (2, 4, 5, 8, 10, 11)])}
VUELTAS = [[(45, 0), (41, 1), (38, 0), (40, 0)], [(45, 0), (43, 1), (41, 1), (40, 0)], [(45, 0), (38, 0), (41, 1), (43, 1)], [(45, 0), (48, 1), (43, 1), (38, 0)], [(45, 0), (40, 0), (41, 1), (48, 1)], [(38, 0), (45, 0), (41, 1), (40, 0)], [(41, 1), (43, 1), (45, 0), (45, 0)]]
def semilla(t): return random.Random(int(hashlib.sha256(t.encode()).hexdigest()[:12], 16))
def elige(ts, titulo, usadas=()):     # la que mejor va con la ficha entre las que no sonaron en los últimos tres videos; el título solo desempata
    su = [t for t in ts if t['nivel'] != 'silencio'] or ts; tot = sum(t['hasta'] - t['desde'] for t in su) or 1; q = [r for r in RECETAS if r not in list(usadas)[:3]]; r = semilla('receta ' + titulo); az = {k: r.random() * .5 for k in RECETAS}
    return max(q, key=lambda k: az[k] + sum((t['hasta'] - t['desde']) / tot * ((t['pulso'] in RECETAS[k]['pulsos']) + 1.5 * sum(a in RECETAS[k]['animos'] for a in t['animos']) / max(1, len(t['animos']))) for t in su))
def acorde(raiz, may): tr = 4 if may else 3; return [raiz, raiz + tr, raiz + 7, raiz + 10 if not may else raiz + 9, raiz + 12, raiz + 12 + tr, raiz + 19, raiz + 24, raiz + 24 + tr]     # del más grave al más agudo
def con_receta(R, ts, dura, titulo):
    r = semilla(titulo + R['que']); N = int(dura * SR); o = np.zeros((N + 8 * SR, 2)); C = R['compas']; peso = {p: sum(t['hasta'] - t['desde'] for t in ts if t['pulso'] == p and t['nivel'] != 'silencio') for p in ('lento', 'medio', 'rapido')}
    paso = R['paso'][('lento', 'medio', 'rapido').index(max(peso, key=peso.get))]; tono = r.choice([0, -2, 2, 3, -3]); AC = r.choice(VUELTAS) + r.choice(VUELTAS); A, B = melodia(r); A2, _ = melodia(r); RI = r.choice(R['ritmos']); fin = dura - 2.6; lados = {}
    pide = [QUIEN[x] for t in ts for x in t['timbres'] if x in QUIEN]; canta = next((x for x in pide if x in R['canta']), R['canta'][0]); otra = next(x for x in R['canta'] if x != canta)     # canta el instrumento que pide la ficha, si esta receta lo usa
    bombo = [M.lee(f).mean(1)[:SR] for f in sorted(glob.glob(os.path.join(S, 'VCSL', 'Membranophones', 'Struck Membranophones', 'Bass Drum 1', '*_v2_*')))]; bombo = [b[int(np.argmax(np.abs(b) > .05 * np.abs(b).max())):] / np.abs(b).max() for b in bombo]
    def pon(q, t, m, g, d):
        i = max(0, int((t + r.uniform(-.006, .006)) * SR)); a = (bombo[r.randrange(len(bombo))] if q == 'Bombo' else tecla(q, m + tono, d)) * g * r.uniform(.92, 1.06)
        if q in ('Chelo', 'Flauta'): k = min(len(a), int((.3 if q == 'Chelo' else .05) * SR)); a = a.copy(); a[:k] *= np.linspace(0, 1, k)     # los que se frotan o se soplan no arrancan de golpe
        n = min(len(a), len(o) - i); la = lados.setdefault(q, 0. if q in ('Bajo', 'Bombo', 'Piano', 'Chelo') else (-.2, .2)[len(lados) % 2]); o[i:i + n, 0] += a[:n] * (1 - max(0, la)); o[i:i + n, 1] += a[:n] * (1 + min(0, la))
    k = 0
    while .05 + k * paso < fin:
        co, p = divmod(k, C); t = .05 + (k + (R.get('columpio', 0) if p % 2 else 0)) * paso; k += 1; n = next((j for j, x in enumerate(ts) if x['desde'] <= t < x['hasta']), len(ts) - 1); x = ts[n]
        if x['nivel'] == 'silencio': continue
        bajo = x['nivel'] == 'bajo'; claro = any(a in ('Bright', 'Uplifting') for a in x['animos']) and not bajo; raiz, may = MAYOR[co % 4] if claro else AC[co % 8]; ch = acorde(raiz, may); ultimo = n == len(ts) - 1; ciclo = (co // 4) % 4; sube = min(1, .35 + (t - x['desde']) / 5) if n == 0 or ts[n - 1]['nivel'] == 'silencio' else 1.
        for q, ps, no, g, d, ci, des, calmo in R['capas']:
            if p not in ps or ciclo not in ci or n < des or bajo and not calmo: continue
            g *= sube * (.75 if bajo else 1)
            if q == 'Bombo': pon(q, t, 0, g, 0); continue
            for m in ([ch[z] for z in no] if len(ps) == 1 and len(no) > 1 else [ch[no[ps.index(p) % len(no)]]]): pon(q, t, m if q != 'Bajo' or m >= 40 else m + 12, g / (len(no) ** .5 if len(ps) == 1 else 1), d)
        lugar = (co % 2) * C + p
        if bajo or lugar not in RI or not (ciclo in (0, 2) if n == 0 or ultimo else ciclo in (1, 3)): continue
        j = RI.index(lugar); g = ((A, B, A2, B)[(co // 2) % 4])[j]; m = 69 + grado(g); sig = (RI[j + 1] if j + 1 < len(RI) else 2 * C) - lugar
        if sig * paso > .6 or p == 0: m = min((z + 12 * h for z in ch[:3] for h in range(1, 5)), key=lambda z: abs(z - m))     # las notas largas caen en el acorde
        q = canta if (co // 16) % 2 == 0 else otra; pon(q, t, m, .42, min(R['larga'], sig * paso + .8))
    for j, g in enumerate((A + [0])[:4] + [0]): pon(canta, fin + .1 + j * .5 * (1 + .1 * j), 69 + grado(g), .42, 2.4)
    pon('Piano', fin + .1, 45, .5, 4); o = o[:N]; e = np.ones(N)
    for x in ts:
        if x['nivel'] == 'silencio': i, j = int(x['desde'] * SR), min(N, int(x['hasta'] * SR)); f = min(SR, j - i); e[i:i + f] = np.linspace(1, 0, f); e[i + f:j] = 0
    f = int(.6 * SR); e[-f:] *= np.linspace(1, 0, f); return (o * e[:, None]).astype(np.float32)
def compone(ts, dura, titulo, receta='piano'): return con_piano(ts, dura, titulo) if receta == 'piano' else con_receta(RECETAS[receta], ts, dura, titulo)
if __name__ == '__main__':
    from scipy.io import wavfile     # compone.py <carpeta del video> <salida.wav> [receta]
    c = sys.argv[1]; J = lambda *p: json.load(open(os.path.join(c, *p), encoding='utf8')); vz = J('audio', 'voz.json'); ts = M.tramos(J('escenas.json')['musica'], vz); ti = os.path.basename(os.path.normpath(c)); re_ = sys.argv[3] if len(sys.argv) > 3 else elige(ts, ti); x = compone(ts, vz['dura'] + 1.6, ti, re_); wavfile.write(sys.argv[2], SR, x * .5 / np.abs(x).max()); print(re_, round(len(x) / SR, 1), 's')
