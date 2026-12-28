# Pruebas del control de escritura, sin gastar Claude. Uso: python -m unittest discover -s taller/pruebas
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import control_escritura as c

BIEN = 'En 2005 el Gobierno creó un permiso para los juguetes importados, y Mattel tuvo que pedirlo. [1]'
def resp(*fallas): return {'preguntas': [{'numero': n, 'falla': False, 'motivo': ''} for n in range(1, 6)], 'fallas': list(fallas)}
def falla(frase, re_, regla=1): return {'regla': regla, 'frase': frase, 'motivo': 'prueba', 'reescritura': re_}

class Marcas(unittest.TestCase):
    def reglas(self, t): return {m['regla'] for m in c.marcas(t)}
    def test_limpio(self): self.assertEqual(c.marcas(BIEN), [])
    def test_antitesis(self):
        self.assertIn(1, self.reglas('El problema no era la plata, era el permiso que faltaba en la aduana.'))
        self.assertIn(1, self.reglas('No se trata de juguetes, sino de permisos que alguien tenía que firmar.'))
    def test_antitesis_en_varias_oraciones(self): self.assertIn(1, self.reglas('Lo que cambiaba no era el producto o la logística. Todo eso estaba. Lo único que cambiaba eran las trabas.'))
    def test_negar_un_dato_no_es_antitesis(self): self.assertNotIn(1, self.reglas('La Corte dijo que no había demostrado el daño.'))
    def test_rayas(self): self.assertIn(12, self.reglas('El permiso —ese papel— tardó más de un año en salir.'))
    def test_parrafo_suelto(self): self.assertIn(7, self.reglas(BIEN + '\n\nY sin embargo.\n\n' + BIEN))
    def test_enumeracion_con_punto(self): self.assertIn(10, self.reglas('Faltaban muchas cosas en el país. Autos. Muñecas. Trompos.'))
    def test_cortes(self): self.assertIn(3, self.reglas('Cerraron la aduana ese año. Nadie avisó nada. Los chicos esperaron igual.'))
    def test_anafora(self): self.assertIn(9, self.reglas('¿Te acordás del trompo que tenías? ¿Te acordás de la tele del comedor? ¿Te acordás de la vidriera de la esquina?'))
    def test_jerga(self): self.assertIn(6, self.reglas('Su infancia fue un error de diseño que nadie corrigió a tiempo.'))
    def test_saltos(self): self.assertIn(11, self.reglas('Esperó todo el día\nmirando la vidriera\nde la juguetería.'))

class Gancho(unittest.TestCase):
    def test_arranque_flojo(self):
        for t in ('Hola, hoy vamos a hablar de juguetes importados.', 'En este video vas a ver qué pasó.', 'En 2005 el Gobierno creó un permiso nuevo.', 'En agosto de 2005 el Gobierno creó un permiso.'):
            self.assertIn(14, {m['regla'] for m in c.marcas(t, 'guion')}, t); self.assertNotIn(14, {m['regla'] for m in c.marcas(t, 'post')})
    def test_arranque_bueno(self): self.assertEqual(c.marcas('¿Te acordás de Beyblade?  Un día dejó de conseguirse en todo el país.', 'guion'), [])
    def test_la_regla_llega_solo_a_los_guiones(self): self.assertIn('Gancho', c.reglas('guion')); self.assertNotIn('Gancho', c.reglas('post')); self.assertIn('Conclusiones', c.reglas('post'))

class Datos(unittest.TestCase):
    T = 'Mattel pidió 3 permisos en 2009. [2] Un gerente dijo: "Cierra de nuevo".'
    def test_igual(self): self.assertEqual(c.cambia_datos('Mattel pidió 3 permisos en 2009. [2]', 'En 2009, Mattel pidió 3 permisos. [2]', self.T), [])
    def test_numero(self): self.assertTrue(c.cambia_datos('pidió 3 permisos', 'pidió 4 permisos', self.T))
    def test_numero_en_palabras(self): self.assertTrue(c.cambia_datos('pidió permisos', 'pidió cuatro permisos', self.T))
    def test_fuente(self): self.assertTrue(c.cambia_datos('en 2009. [2]', 'en 2009.', self.T))
    def test_nombre_nuevo(self): self.assertTrue(c.cambia_datos('La empresa pidió permisos.', 'La empresa Hasbro pidió permisos.', self.T))
    def test_nombre_perdido(self): self.assertTrue(c.cambia_datos('A Mattel le negaron permisos.', 'A la empresa le negaron permisos.', self.T))
    def test_cita(self): self.assertTrue(c.cambia_datos('dijo: "Cierra de nuevo".', 'dijo: "Vuelve a cerrar".', self.T))

class Borrar(unittest.TestCase):
    def test_parrafo_hueco(self):
        f = falla('Y sin embargo.', '', 7); self.assertEqual(c.aplica('\nUno.\n\nY sin embargo.\n\nDos.\n', [f]), '\nUno.\n\nDos.\n'); self.assertEqual(f['aplicada'], 'sí, borrada')
    def test_frase_en_el_medio(self): self.assertEqual(c.aplica('Uno. Presencia. Dos.', [falla('Presencia.', '', 7)]), 'Uno. Dos.')
    def test_ultima_frase(self): self.assertEqual(c.aplica('\nUno. Eco.\n\n', [falla('Eco.', '', 13)]), '\nUno.\n\n')
    def test_primera_frase(self): self.assertEqual(c.aplica('\nEco.\n\nUno.\n', [falla('Eco.', '', 13)]), '\nUno.\n')
    def test_no_borra_un_dato(self):
        for t in ('Entraron 35 juguetes.', 'Todo empezó ahí. [1]', 'Lo dijo Mattel.', 'Dijo "cierra".'): self.assertEqual(c.aplica('Uno. ' + t, [falla(t, '')]), 'Uno. ' + t)
    def test_no_vacia_el_texto(self): self.assertEqual(c.aplica('Eco.', [falla('Eco.', '')]), 'Eco.')

class Control(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.g = os.path.join(self.d.name, 'g.md'); self.e = os.path.join(self.d.name, 'estado.json')
        self.pone('El problema no era la plata, era el permiso. [1]'); self.estado({'video': 'x', 'estado': 'guion'}); self.n = 0
    def tearDown(self): self.d.cleanup()
    def pone(self, t): open(self.g, 'w', encoding='utf8', newline='').write(f'# Título\n\n## Guion\n\n{t}\n\n## Fuentes\n\n1. No es esto, es aquello.\n')
    def lee(self): return open(self.g, encoding='utf8', newline='').read()
    def estado(self, x=None):
        if x is not None: json.dump(x, open(self.e, 'w', encoding='utf8'))
        return json.load(open(self.e, encoding='utf8'))
    def corre(self, *r, autor='sistema', **k):
        r = list(r)
        def claude(texto, marcas, tipo): self.n += 1; x = r.pop(0); (_ for _ in ()).throw(x) if isinstance(x, Exception) else None; return x
        return c.controla(self.g, 'guion', autor, self.e, claude=claude, **k)
    F = falla('El problema no era la plata, era el permiso. [1]', 'El problema era el permiso. [1]')
    def test_pasa(self):
        self.assertEqual(self.corre(resp())['resultado'], 'pasa'); self.assertEqual(self.estado()['estado'], 'guion')
    def test_no_repite_lo_que_ya_paso(self): self.corre(resp()); self.corre(); self.assertEqual(self.n, 1)
    def test_solo_las_reglas_cambian_la_huella(self):
        orig, a = c.REGLAS, os.path.join(self.d.name, 'r.md'); base = c.lee(orig); h = []
        try:
            c.REGLAS = a
            for s in (base, base + '\nnota de uso', base.replace('Patrones a evitar', 'Otra regla')): c.escribe(a, s); h.append(c.huella('x', 'guion'))
        finally: c.REGLAS = orig
        self.assertEqual(h[0], h[1]); self.assertNotEqual(h[0], h[2])
    def test_si_cambia_el_texto_controla_de_nuevo(self): self.corre(resp()); self.pone(BIEN); self.corre(resp()); self.assertEqual(self.n, 2)
    def test_reescribe_y_pasa(self):
        r = self.corre(resp(self.F), resp()); self.assertEqual(r['resultado'], 'pasa'); self.assertIn('El problema era el permiso. [1]', self.lee())
        self.assertIn('1. No es esto, es aquello.', self.lee()); self.assertTrue(any(x.startswith('antes-') for x in os.listdir(os.path.join(self.d.name, 'control'))))
    def test_frena_tras_dos_vueltas(self):
        a = falla('El problema era el permiso. [1]', 'El permiso era el problema. [1]'); b = falla('El permiso era el problema. [1]', 'x')
        r = self.corre(resp(self.F), resp(a), resp(b)); self.assertEqual(r['resultado'], 'frenado'); e = self.estado()
        self.assertEqual(e['estado'], 'frenado'); self.assertEqual(e['estado_anterior'], 'guion'); self.assertIn('regla 1', e['motivo']); self.assertIn('El permiso era el problema', e['motivo'])
        self.pone(BIEN); self.corre(resp()); e = self.estado(); self.assertEqual(e['estado'], 'guion'); self.assertNotIn('motivo', e)
    def test_no_aplica_si_cambia_un_dato(self):
        antes = self.lee(); m = falla('El problema no era la plata, era el permiso. [1]', 'El problema eran 40 permisos. [1]')
        self.assertEqual(self.corre(resp(m), resp(m), resp(m))['resultado'], 'frenado'); self.assertEqual(self.lee(), antes)
    def test_texto_de_agus_no_se_toca(self):
        antes = self.lee(); r = self.corre(resp(self.F), autor='agus'); self.assertEqual(r['resultado'], 'decide_agus'); self.assertEqual(self.lee(), antes); self.assertEqual(self.estado()['estado'], 'guion'); self.assertEqual(self.n, 1)
        self.assertEqual(self.corre(autor='agus', acepta=True)['resultado'], 'pasa'); self.assertEqual(self.corre(autor='agus')['resultado'], 'pasa')
        self.pone(BIEN); self.assertEqual(self.corre(resp(falla(BIEN, 'x')), autor='agus')['resultado'], 'decide_agus')
    def test_frena_si_corregir_vacia_el_texto(self):
        self.pone(BIEN + ' Los chicos esperaban sus trompos con ganas. Todo se desea y nada se olvida nunca jamás.'); antes = self.lee()
        r = self.corre(resp(falla('Los chicos esperaban sus trompos con ganas.', '', 4), falla('Todo se desea y nada se olvida nunca jamás.', '', 5)))
        self.assertEqual(r['resultado'], 'frenado'); self.assertIn('hay que escribirlo de nuevo', r['motivo']); self.assertTrue(r['vueltas'][0]['fallas'][0]['aplicada'].startswith('no')); self.assertEqual(self.lee(), antes)
    def test_error_de_claude_no_aprueba_ni_frena(self):
        with self.assertRaises(c.ErrorClaude): self.corre(c.ErrorClaude('sin cupo'))
        self.assertEqual(self.estado(), {'video': 'x', 'estado': 'guion'})
    def test_pregunta_que_falla_sin_frase_no_pasa(self):
        x = resp(); x['preguntas'][3]['falla'] = True; self.assertEqual(self.corre(x, x, x)['resultado'], 'frenado')
    def test_no_aceptar_sin_revision(self):
        with self.assertRaises(SystemExit): self.corre(autor='agus', acepta=True)
    def test_vacio(self):
        self.pone('')
        with self.assertRaises(SystemExit): self.corre()

if __name__ == '__main__': unittest.main()
