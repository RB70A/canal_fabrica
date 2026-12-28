# Pruebas de taller/ritmo.py con una voz simulada: tonos en vez de palabras, así no dependen de la placa.
import sys, os, unittest, tempfile
import numpy as np
from scipy.io import wavfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import ritmo as R


def toma(partes):
    """partes: (palabra, dura, silencio que sigue). Devuelve el sonido y las marcas."""
    x, m, t = [np.zeros(R.SR // 5)], [], .2
    for w, d, s in partes:
        n = int(d * R.SR); x += [.2 * np.sin(2 * np.pi * 110 * np.arange(n) / R.SR), np.zeros(int(s * R.SR))]
        m.append((w, round(t, 2), round(t + d, 2))); t += d + s
    return np.concatenate(x + [np.zeros(R.SR // 5)]).astype(np.float32), m


class Ritmo(unittest.TestCase):
    def ajusta(self, partes, texto, factor=1.):
        x, m = toma(partes); d = tempfile.mkdtemp(); f = d + '/t.wav'; wavfile.write(f, R.SR, x)
        return R.ajusta(f, texto, m, factor)

    def test_lleva_cada_signo_a_la_tabla(self):
        y = self.ajusta([('Hola,', .5, .7), ('dijo:', .5, 1.2), ('vení.', .5, .3), ('Chau', .5, 0)], 'Hola, dijo: vení. Chau')
        s = [e - b for b, e in R.silencios(y)[2]]
        self.assertEqual(len(s), 3)
        for v, g in zip(s, ',:.'):
            mi, ma = R.SILENCIO[g]; self.assertTrue(mi - .04 <= v <= ma + .04, (g, v))

    def test_no_toca_lo_que_ya_cumple(self):
        y = self.ajusta([('Uno,', .5, .28), ('dos.', .5, .7), ('Tres', .5, 0)], 'Uno, dos. Tres')
        s = [e - b for b, e in R.silencios(y)[2]]
        self.assertAlmostEqual(s[0], .28, delta=.04); self.assertAlmostEqual(s[1], .7, delta=.04)

    def test_abre_silencio_en_punto_sin_pausa(self):
        y = self.ajusta([('Uno.', .5, .03), ('Dos', .5, 0)], 'Uno. Dos')
        s = [e - b for b, e in R.silencios(y)[2]]
        self.assertEqual(len(s), 1); self.assertGreaterEqual(s[0], .55)

    def test_saca_silencio_de_las_puntas(self):
        a, _, _ = R.silencios(self.ajusta([('Uno', .5, 0), ('dos', .5, 0)], 'Uno dos'))
        self.assertLess(a, .05)

    def test_cambia_la_velocidad(self):
        p = [('Uno', 1., 0), ('dos', 1., 0)]
        self.assertAlmostEqual(len(self.ajusta(p, 'Uno dos', .9)) / len(self.ajusta(p, 'Uno dos')), 1 / .9, delta=.04)

    def test_silabas(self):
        self.assertEqual(R.silabas('¿Quién te robó los juguetes?'), 8)


if __name__ == '__main__':
    unittest.main()
