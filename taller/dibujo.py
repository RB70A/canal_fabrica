# Dibujo a mano y archivo en blanco y negro. Sale de prueba3/r2.py y r3.py, sin el mapa que se parte, los ladrillos ni el sonido de lápiz.
import cv2, numpy as np, subprocess, os
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d as gf
cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 30
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = os.path.join(RAIZ, 'herramientas/ffmpeg-9.1/ffmpeg-9.1-essentials_build/bin/ffmpeg.exe')
CREMA, ROJO, ACENTO = (232, 222, 202), (66, 14, 18), (205, 36, 32)
R = np.random.default_rng(11)
suave = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1))
_D, _L = np.array((9, 10, 13)), np.array((222, 214, 197)); _t = np.arange(256)[:, None] / 255
DUO = (_D * (1 - _t) + _L * _t).astype(np.uint8)
_w = np.cumsum(R.normal(0, .5, (3000, 2)), 0); _w -= np.array([np.convolve(_w[:, k], np.ones(25) / 25, 'same') for k in (0, 1)]).T

def tono(g, gama=1.15, lo=2, hi=99.3, mx=225):
    l, h = np.percentile(g[::4, ::4], [lo, hi]); x = np.arange(256)
    return cv2.LUT(g, (np.clip((x - l) / max(h - l, 1), 0, 1) ** gama * mx).astype(np.uint8))

def foto(ruta, caja=None, **k):
    g = cv2.imdecode(np.fromfile(ruta, np.uint8), 0)
    if caja: x0, y0, x1, y1 = caja; g = g[y0:y1, x0:x1]
    return tono(g, **k)

def clip(ruta, ss, seg, caja, vel=1., **k):
    x0, y0, x1, y1 = caja; n = int(seg * FPS) + 2
    vf = f'crop={x1-x0}:{y1-y0}:{x0}:{y0},setpts=PTS/{vel},fps={FPS},hqdn3d=2:2:5:5,scale={W+160}:{H+90}:flags=lanczos,format=gray'
    r = subprocess.run([FF, '-v', 'error', '-ss', str(ss), '-i', ruta, '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-'], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, H + 90, W + 160)
    l, h = np.percentile(a[::8, ::8, ::8], [2, 99.3]); x = np.arange(256)
    lut = (np.clip((x - l) / (h - l), 0, 1) ** k.get('gama', 1.15) * k.get('mx', 215)).astype(np.uint8)
    return [cv2.LUT(i, lut) for i in a]

def encuadre(h, w, z=1., cx=.5, cy=.5, n=0, wob=1.):  # cómo pasa la imagen a la pantalla; lo usan la foto y el calco que la sigue
    s = z * max(W / w, H / h); dx, dy = _w[n % 3000] * wob
    ox = np.clip(W / 2, W - (w * (1 - cx)) * s, cx * w * s); oy = np.clip(H / 2, H - (h * (1 - cy)) * s, cy * h * s)
    return np.float32([[s, 0, ox - cx * w * s + dx], [0, s, oy - cy * h * s + dy]])
def cam(img, **k):
    M = encuadre(*img.shape[:2], **k); s = M[0, 0]
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

arch = lambda img, **k: DUO[cam(img, **k)]
mezcla = lambda a, b, k: cv2.addWeighted(a, 1 - k, b, k, 0)
baja = lambda a, k: cv2.convertScaleAbs(a, alpha=float(k))
def sobre(bg, rgb, al):
    a = cv2.merge([al] * 3); return cv2.add(cv2.multiply(bg, 255 - a, scale=1 / 255), cv2.multiply(np.full_like(bg, rgb), a, scale=1 / 255))

def ruido(s): n = cv2.GaussianBlur(R.normal(0, 1, (H, W)).astype(np.float32), (0, 0), s); return n / n.std()
GT = [np.clip(222 + ruido(.8) * 20 + ruido(2.6) * 30 + ruido(14) * 16, 0, 255).astype(np.uint8) for _ in range(3)]
PAPEL = np.clip(np.array(ROJO)[None, None] * .85 + ruido(1.2)[..., None] * 2.2 + ruido(40)[..., None] * 2.6, 0, 255).astype(np.uint8)
GRANO = [cv2.merge([np.clip(ruido(.9) * 7 + 24, 0, 52).astype(np.uint8)] * 3) for _ in range(8)]
_y, _x = np.mgrid[0:H, 0:W].astype(np.float32); _r = np.hypot((_x - W / 2) / (W / 2), (_y - H / 2) / (H / 2))
VIN = cv2.merge([(np.clip(1 - .5 * np.clip(_r - .35, 0, None) ** 1.5, 0, 1) * 255).astype(np.uint8)] * 3)
def final(f, n): return cv2.subtract(cv2.add(cv2.multiply(f, VIN, scale=1 / 255), GRANO[(n // 2) % 8]), (24, 24, 24, 0))

def denso(p, st=3.):
    p = np.asarray(p, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, d[-1], max(3, int(d[-1] / st)))
    return np.c_[np.interp(q, d, p[:, 0]), np.interp(q, d, p[:, 1])]

class Trazo:  # un trazo a mano, con 3 versiones que se alternan para que tiemble apenas
    def __init__(s, p, t0, t1, w=9, pulso=4, tiembla=1.2, sm=5):
        p = denso(p); n = len(p); m = lambda k: (lambda a: (a - a.mean()) / max(a.std(), .12) + np.clip(a.mean() / max(a.std(), .12), -1.2, 1.2))(gf(R.normal(0, 1, n), k, mode='nearest'))     # un trazo corto tiembla, pero no se corre de lugar: si no, la H se lee «TI»
        p = np.c_[gf(p[:, 0], sm, mode='nearest'), gf(p[:, 1], sm, mode='nearest')] + np.c_[m(22), m(22)] * pulso
        e = np.minimum(np.arange(n), n - 1 - np.arange(n)) / 8; s.t0, s.t1, s.v = t0, t1, []
        for _ in range(3): s.v.append((p + np.c_[m(7), m(7)] * tiembla, np.clip(np.clip(w * (1 + .24 * m(12)), w * .6, w * 1.4) * np.clip(.55 + .45 * e, 0, 1), 2, None)))
        v = np.clip(1 + .35 * m(15), .35, 2); s.c = np.cumsum(v) / v.sum()
    def pinta(s, m, t, k):
        u = (t - s.t0) / (s.t1 - s.t0)
        if u <= 0: return
        p, w = s.v[k]; n = len(p) if u >= 1 else int(np.searchsorted(s.c, u)); q = np.int32(p * 8)
        for i in range(1, n): cv2.line(m, tuple(map(int, q[i - 1])), tuple(map(int, q[i])), 255, max(1, int(round(w[i]))), cv2.LINE_AA, 3)

def tinta(f, trazos, t, color=CREMA, op=.95):
    t = np.floor(t * 12) / 12; k = int(t * 6) % 3; m = np.zeros((H, W), np.uint8)
    for x in trazos: x.pinta(m, t, k)
    return sobre(f, color, cv2.multiply(cv2.GaussianBlur(m, (0, 0), .8), GT[k], scale=op / 255)) if m.any() else f

arco = lambda cx, cy, rx, ry, a, b, n=16: [(cx + rx * np.cos(x), cy + ry * np.sin(x)) for x in np.linspace(np.radians(a), np.radians(b), n)]
LET = {'A': [[(.05, 1), (.48, .02), (.93, 1)], [(.2, .66), (.8, .63)]], 'B': [[(.16, .02), (.14, 1)], [(.14, .04), (.7, .08), (.72, .4), (.2, .48), (.82, .56), (.8, .94), (.14, .98)]],
 'D': [[(.16, .02), (.14, 1)], [(.12, .03), (.66, .1), (.88, .5), (.64, .92), (.12, .98)]], 'E': [[(.82, .05), (.16, .04), (.14, .98), (.84, .95)], [(.16, .5), (.68, .48)]],
 'H': [[(.14, .02), (.12, 1)], [(.84, .02), (.86, 1)], [(.13, .52), (.85, .48)]], 'I': [[(.5, .03), (.48, .98)]], 'L': [[(.16, .02), (.14, .98), (.8, .95)]], 'O': [arco(.5, .5, .41, .48, -80, -455, 26)],
 'P': [[(.16, .02), (.14, 1)], [(.13, .04), (.74, .06), (.8, .42), (.15, .54)]], 'Q': [arco(.5, .48, .41, .47, -80, -455, 26), [(.56, .7), (.95, 1.08)]], 'S': [[(.82, .14), (.5, .01), (.18, .2), (.4, .46), (.74, .62), (.72, .9), (.4, 1), (.12, .86)]],
 'T': [[(.04, .05), (.96, .03)], [(.5, .04), (.48, 1)]], 'U': [[(.12, .02), (.14, .72), (.48, 1), (.84, .72), (.86, .02)]], 'Í': [[(.5, .03), (.48, .98)], [(.42, -.12), (.72, -.32)]],
 '2': [[(.12, .24), (.3, .03), (.68, .05), (.78, .3), (.5, .62), (.1, .98), (.9, .95)]], '0': [arco(.5, .5, .38, .48, -70, -445, 24)], '5': [[(.24, .05), (.2, .46)] + arco(.42, .7, .4, .29, -115, 135), [(.22, .05), (.82, .02)]]}
def escribe(s, x, y, h, t0, dt, w=9, ancho=.62, aire=.22, pulso=2.5):
    T = []; t = t0; n = sum(len(LET[c]) for c in s if c != ' ')
    for c in s:
        if c == ' ': x += h * .45; continue
        cw = h * (ancho * .4 if c in 'IÍ' else ancho); dy = R.normal(0, h * .04); a = np.radians(R.normal(-2, 3))
        for st in LET[c]:
            p = np.array(st, float) * [cw, h]; p = np.c_[p[:, 0] * np.cos(a) - p[:, 1] * np.sin(a), p[:, 0] * np.sin(a) + p[:, 1] * np.cos(a)] + [x, y + dy]
            T.append(Trazo(p, t, t + dt / n * .85, w, pulso, 1.2, sm=max(2, h / 90))); t += dt / n
        x += cw + h * aire * R.uniform(.8, 1.2)
    return T

def figura(lineas, x, y, esc, t0, dt, w=8, pulso=4, **k):  # dibujo en coordenadas 0-100, un trazo atrás del otro
    L = [np.ptp(np.asarray(l, float), axis=0).sum() + 8 for l in lineas]; T = []; t = t0
    for l, c in zip(lineas, L):
        d = dt * c / sum(L); T.append(Trazo(np.asarray(l, float) * esc + [x, y], t, t + d * .92, w, pulso, **k)); t += d
    return T

CABALLITO = [[(27, 45), (16, 49), (13, 62), (15, 88), (28, 90), (32, 74), (57, 75), (60, 90), (73, 89), (74, 68), (79, 54), (81, 41), (92, 41), (98, 33), (93, 23), (83, 15)],
 [(83, 15), (79, 3), (74, 14), (66, 22), (61, 39), (45, 48), (24, 45)], [(72, 14), (66, 5), (68, 20)], arco(85, 24, 1.6, 2, 0, 330, 10), [(94, 34), (87, 35)], [(14, 50), (5, 56), (8, 70)], [(66, 24), (60, 27), (64, 31), (57, 35), (61, 39)], [(36, 48), (39, 56), (52, 56), (54, 46)]]
TROMPO = [arco(50, 18, 11, 5, 10, 385), [(39, 18), (40, 25), (60, 26), (61, 18)], arco(50, 45, 40, 11, -20, 350, 30), [(10, 46), (13, 54), (50, 64), (87, 54), (90, 45)], [(22, 42), (32, 47)], [(70, 48), (80, 42)], arco(50, 77, 17, 5, 0, 370), [(33, 78), (47, 95), (50, 99), (53, 95), (67, 78)]]
TELE = [[(4, 14), (50, 11), (97, 14), (98, 50), (96, 84), (50, 86), (3, 84), (2, 48), (5, 12)], [(50, 11), (36, -6)], [(51, 11), (70, -8)], [(20, 85), (15, 95)], [(80, 85), (86, 95)], arco(91, 32, 2.4, 2.6, 0, 390, 12), arco(91, 45, 2.4, 2.6, 0, 390, 12)]
ARBOL = [[(50, 4), (36, 28), (44, 27), (26, 52), (38, 51), (16, 80), (84, 81), (63, 51), (74, 52), (57, 27), (65, 28), (51, 5)], [(45, 81), (45, 93), (56, 93), (55, 81)], [(34, 60), (50, 66), (68, 58)], [(40, 38), (50, 43), (60, 37)], [(74, 98), (74, 82), (98, 82), (98, 98), (73, 98)], [(86, 82), (86, 98)], [(86, 82), (79, 73), (86, 81), (94, 73), (86, 82)]]
CHICO = [arco(50, 17, 13, 14, -80, 290, 24), [(50, 31), (49, 64)], [(49, 40), (30, 34), (24, 18)], [(50, 40), (69, 35), (76, 20)], [(49, 63), (39, 97), (32, 98)], [(49, 63), (60, 97), (68, 98)], [(40, 7), (46, 0), (50, 5), (57, -1), (60, 7)]]

_f = {}
def letra(s, tam, x, y, ancla='mm', negrita=False):  # máscara de texto
    k = (s, tam, x, y, ancla)
    if k not in _f:
        im = Image.new('L', (W, H)); ImageDraw.Draw(im).text((x, y), s, font=ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf' if negrita else 'C:/Windows/Fonts/georgia.ttf', tam), fill=255, anchor=ancla); _f[k] = np.array(im)
    return _f[k]
_so = {}
def subtitulo(f, s):     # la sombra se calcula una vez por frase, y solo se toca la franja donde va el texto
    if s not in _so: m = letra(s, 54, W // 2, 965); _so[s] = m[880:], cv2.convertScaleAbs(cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)), (0, 0), 9), alpha=.8)[880:]
    m, som = _so[s]; f = f.copy(); f[880:] = sobre(sobre(f[880:], (0, 0, 0), som), (240, 232, 214), m); return f

# Letras agregadas después
LET.update({'R': [[(.16, .02), (.14, 1)], [(.13, .04), (.72, .07), (.76, .42), (.16, .52), (.86, 1)]], 'N': [[(.14, 1), (.14, .03), (.84, .97), (.86, .02)]], 'M': [[(.08, 1), (.14, .03), (.5, .62), (.86, .03), (.93, 1)]],
 'J': [[(.35, .04), (.92, .03)], [(.68, .04), (.68, .78), (.42, 1), (.12, .8)]], '1': [[(.25, .24), (.55, .02), (.53, 1)]], '9': [arco(.48, .3, .34, .28, 10, -370, 20), [(.82, .3), (.74, .7), (.5, 1)]],
 '4': [[(.62, .02), (.1, .66), (.92, .64)], [(.68, .4), (.66, 1)]], '6': [[(.7, .03), (.28, .4), (.14, .72)] + arco(.48, .72, .34, .27, 180, -190, 20)]})

# Calco: la foto recortada va detrás y el dibujo rastrea su silueta, sin ser exacto
def recorte(ruta, esc, ox, oy, mascara=None, fondo=22, **k):  # foto en pantalla: (gris, máscara). Sin máscara, separa el objeto del fondo blanco
    c = cv2.imdecode(np.fromfile(ruta, np.uint8), 1)
    if mascara is None:
        m = (np.abs(255 - c.astype(int)).max(2) > fondo).astype(np.uint8) * 255; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15)))
        b = max(cv2.findContours(m, 0, 2)[0], key=cv2.contourArea); m = cv2.drawContours(np.zeros_like(m), [b], -1, 255, -1); m = cv2.erode(m, np.ones((5, 5)))
    else: m = mascara; b = None
    M = np.float32([[esc, 0, ox], [0, esc, oy]]); v = lambda x: cv2.warpAffine(x, M, (W, H), flags=cv2.INTER_AREA if esc < 1 else cv2.INTER_CUBIC)
    return v(tono(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), **k)), cv2.GaussianBlur(v(m), (0, 0), 1.2), b
def pega(f, r, k=1.):
    g, m = r[:2]; a = cv2.merge([cv2.convertScaleAbs(m, alpha=float(k))] * 3); return cv2.add(cv2.multiply(f, 255 - a, scale=1 / 255), cv2.multiply(DUO[g], a, scale=1 / 255))
def rastreo(b, partes, t0, dt, esc, ox, oy, w=9, pulso=4, desde=0, flojo=14):  # silueta en pocos trazos que no cierran del todo
    p = denso(np.r_[b[:, 0], b[:1, 0]], 3); p = np.c_[gf(p[:, 0], flojo, mode='wrap'), gf(p[:, 1], flojo, mode='wrap')]; p = np.roll(p, -int(desde * len(p)), 0); n = len(p)
    c = [0, .36, .7, .985]; return figura([p[int(c[i] * n):int((c[i + 1] + (.012 if i < 2 else 0)) * n):4] for i in range(3)] + partes, ox, oy, esc, t0, dt, w, pulso)

# Letras para preguntas
LET.update({'¿': [[(.52, .2), (.5, .26)], [(.5, .42), (.46, .62), (.16, .78), (.2, 1.04), (.56, 1.08), (.8, .94)]], '?': [[(.16, .2), (.42, .0), (.8, .12), (.78, .38), (.5, .52), (.47, .72)], [(.47, .93), (.46, .99)]],
 'É': LET['E'] + [[(.4, -.1), (.68, -.3)]], 'Ó': LET['O'] + [[(.42, -.12), (.7, -.32)]], 'F': [[(.84, .05), (.16, .04), (.14, 1)], [(.15, .5), (.68, .47)]],
 'C': [[(.86, .18), (.55, .0), (.16, .26), (.1, .62), (.4, .99), (.86, .86)]], 'G': [[(.86, .18), (.52, .0), (.14, .28), (.1, .66), (.42, 1), (.84, .84), (.85, .56), (.55, .57)]]})

# Calco sobre filmaciones: sigue al objeto oscuro cuadro por cuadro y el dibujo se mueve con él
def sigue(q, x, y, rx, ry, corte=105, hasta=None, suaviza=3.):  # q: cuadros de clip(). x, y, rx, ry: dónde está en el primero. Devuelve una elipse por cuadro
    e = .25; o = []; c = np.array([x, y, rx, ry, 0.]) * [e, e, e, e, 1]; n = len(q) if hasta is None else min(hasta, len(q))
    for g in q[:n]:
        g = cv2.GaussianBlur(cv2.resize(g, None, fx=e, fy=e, interpolation=cv2.INTER_AREA), (0, 0), 1.5)
        for _ in range(3):  # se recentra unas veces por si se movió mucho
            z = np.zeros_like(g); cv2.ellipse(z, (tuple(map(float, c[:2])), (float(2.5 * c[2]), float(2.5 * c[3])), float(c[4])), 255, -1)
            m = cv2.morphologyEx(((g < corte) & (z > 0)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5)))
            k, lab, st, cen = cv2.connectedComponentsWithStats(m)
            if k < 2: break
            j = 1 + int(np.argmax(st[1:, 4])); h = cv2.convexHull(cv2.findContours((lab == j).astype(np.uint8), 0, 2)[0][0])
            if len(h) < 6: break
            (a, b), (d1, d2), an = cv2.fitEllipse(h)
            if d1 < d2: d1, d2, an = d2, d1, an + 90
            an = (an + 90) % 180 - 90; r = np.clip([d1 / 2, d2 / 2], c[2:4] * .93, c[2:4] * 1.07); c = np.array([a, b, *r, an])
        o.append(c / [e, e, e, e, 1])
    return gf(np.array(o), suaviza, axis=0, mode='nearest')

def rastro(el, t0, dt, w=9, internos=((.62, .0, -.02),), sale=None, cual=0):  # trazos en coordenadas de la elipse: afuera casi cierra, adentro un aro flojo
    base = [arco(0, 0, 1, 1, -150, 35, 40), arco(0, 0, 1.02, 1.01, 28, 196, 40)] + [arco(dx, dy, k, k * .9, -100, 215, 36) for k, dx, dy in internos]
    esc = 260.; T = [(x, x.v) for x in figura(base, 0, 0, esc, t0, dt, w, 5)]
    def f(fr, t, i, M):  # i: cuadro del clip; M: encuadre de la toma (2x3)
        if sale and t > sale + .3: return fr
        e = el[cual]; a, b, rx, ry, an = e[min(max(i, 0), len(e) - 1)]; A = np.radians(an); s = M[0, 0]
        R2 = np.array([[np.cos(A), -np.sin(A)], [np.sin(A), np.cos(A)]]) * [rx * 1.03 * s / esc, ry * 1.03 * s / esc]; c = M[:, :2] @ [a, b] + M[:, 2]
        for x, v in T: x.v = [(p @ R2.T + c, g) for p, g in v]
        return tinta(fr, [x for x, _ in T], t, op=.95 * (1 - float(suave((t - sale) / .3)) if sale else 1))
    return f

# Letras que faltaban: con estas se escribe a mano cualquier gancho en mayúsculas
LET.update({'K': [[(.16, .02), (.14, 1)], [(.8, .04), (.18, .55)], [(.32, .46), (.86, 1)]], 'V': [[(.06, .03), (.48, .99), (.92, .02)]], 'W': [[(.03, .03), (.26, .98), (.5, .3), (.74, .98), (.97, .02)]],
 'X': [[(.1, .03), (.88, .99)], [(.88, .02), (.1, 1)]], 'Y': [[(.08, .03), (.48, .5)], [(.9, .02), (.48, .5), (.46, 1)]], 'Z': [[(.1, .05), (.86, .04), (.12, .96), (.9, .95)]],
 '3': [[(.16, .1), (.5, .0), (.76, .2), (.42, .45), (.82, .66), (.62, .97), (.14, .9)]], '7': [[(.1, .05), (.86, .04), (.42, 1)]], '8': [arco(.5, .25, .28, .23, -80, 270, 18), arco(.5, .73, .36, .27, -90, 265, 20)],
 '.': [[(.12, .95), (.18, 1.), (.13, .99)]], ',': [[(.2, .92), (.18, 1.04), (.06, 1.16)]], ':': [[(.14, .4), (.18, .45)], [(.14, .92), (.18, .97)]], '%': [[(.86, .03), (.12, .99)], arco(.24, .2, .17, .16, 0, 350, 12), arco(.76, .8, .17, .16, 0, 350, 12)],
 '$': [[(.82, .2), (.5, .1), (.18, .28), (.5, .5), (.8, .7), (.5, .92), (.14, .82)], [(.5, -.04), (.48, 1.08)]], '-': [[(.16, .54), (.8, .52)]], '/': [[(.84, .02), (.14, 1)]], '¡': [[(.3, .14), (.3, .2)], [(.3, .38), (.28, 1.14)]], '!': [[(.3, .0), (.29, .7)], [(.28, .93), (.29, .99)]],
 "'": [[(.3, .0), (.26, .2)]], '(': [[(.6, -.05), (.3, .5), (.6, 1.08)]], ')': [[(.3, -.05), (.6, .5), (.3, 1.08)]]})
LET.update({'Á': LET['A'] + [[(.44, -.1), (.7, -.3)]], 'Ú': LET['U'] + [[(.42, -.1), (.7, -.3)]], 'Ü': LET['U'] + [[(.3, -.16), (.33, -.12)], [(.66, -.16), (.69, -.12)]], 'Ñ': LET['N'] + [[(.2, -.14), (.4, -.24), (.58, -.12), (.8, -.22)]]})
FINAS = {'.': .3, ',': .3, ':': .3, "'": .4, '!': .4, '¡': .4, '(': .6, ')': .6, 'I': .4, 'Í': .4}
def a_mano(s, x, y, h, t0, dt, w=9, centro=True, tope=None, pulso=2.5):  # un renglón escrito a mano; centro: x es el medio. Si no entra en «tope», se achica
    s = ''.join(c for c in s.upper() if c in LET and c != "'" or c == ' ').strip()
    if not s: return []
    an = lambda: sum(h * .45 if c == ' ' else h * (.62 * FINAS.get(c, 1) + .22) for c in s)
    if tope and an() > tope: h *= tope / an()
    T, t, n = [], t0, sum(len(LET[c]) for c in s if c != ' '); x = x - an() / 2 if centro else x
    for c in s:
        if c == ' ': x += h * .45; continue
        cw = h * .62 * FINAS.get(c, 1); dy = R.normal(0, h * .035); a = np.radians(R.normal(-2, 3))
        for st in LET[c]:
            p = np.array(st, float) * [cw, h]; p = np.c_[p[:, 0] * np.cos(a) - p[:, 1] * np.sin(a), p[:, 0] * np.sin(a) + p[:, 1] * np.cos(a)] + [x, y + dy]
            T.append(Trazo(p, t, t + dt / n * .85, w, pulso, 1.2, sm=max(2, h / 90))); t += dt / n
        x += cw + h * .22 * R.uniform(.85, 1.15)
    return T
def ancho_a_mano(s, h): return sum(h * .45 if c == ' ' else h * (.62 * FINAS.get(c, 1) + .22) for c in s.upper() if c in LET or c == ' ')
