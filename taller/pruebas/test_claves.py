"""Pruebas de las claves: a dónde va cada dato. Sin internet y sin tocar las claves de verdad. Uso: test_claves.py"""
import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import claves as c
B={'User-Agent':'x'}
class Pruebas(unittest.TestCase):
    def setUp(self): self.a=(c.clave,c.pide);self.k={};c.clave=lambda n:self.k.get(n,'');c._pase.update(hasta=0,texto='')
    def tearDown(self): c.clave,c.pide=self.a
    def test_sin_nada_todo_sigue_igual(self):
        for h in('commons.wikimedia.org','api.openverse.org','archive.org'):self.assertEqual(c.cabeceras(h,B),B)
    def test_el_mail_solo_va_a_wikimedia(self):
        self.k={'mail':'canal@ejemplo.org'};self.assertIn('canal@ejemplo.org',c.cabeceras('commons.wikimedia.org',B)['User-Agent']);self.assertIn('canal@ejemplo.org',c.cabeceras('upload.wikimedia.org',B)['User-Agent'])
        for h in('archive.org','api.openverse.org','wikimedia.org.malo.com','malowikimedia.org'):self.assertEqual(c.cabeceras(h,B),B)
    def test_openverse(self):
        n=[];self.k={'openverse':'{"client_id":"a","client_secret":"b"}'};c.pide=lambda *a:n.append(a) or {'access_token':'t','expires_in':36000}
        for _ in range(3):self.assertEqual(c.cabeceras('api.openverse.org',B)['Authorization'],'Bearer t')
        self.assertEqual(len(n),1);self.assertNotIn('Authorization',c.cabeceras('archive.org',B))
    def test_openverse_caido_no_frena(self):
        self.k={'openverse':'{"client_id":"a","client_secret":"b"}'}
        def cae(*a): raise OSError('x')
        c.pide=cae;self.assertEqual(c.cabeceras('api.openverse.org',B),B)
if __name__=='__main__':unittest.main()
