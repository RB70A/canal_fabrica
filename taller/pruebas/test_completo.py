import http.client,json,os,sys,unittest
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R,os.path.join(R,'hermes'),os.path.join(R,'hermes','completo')]
import completo as c, puente as u
AQ=os.path.join(R,'hermes','completo')
def lee(n):
    with open(os.path.join(AQ,n),encoding='utf8') as f:return f.read()
class Completo(unittest.TestCase):
    def test_solo_esta_pc_y_sin_carpetas(self):
        t=lee('compose.yml');self.assertIn('"127.0.0.1:9120:9121"',t);self.assertIn('@sha256:',t)
        v=[x.strip() for x in t.split('volumes:')[1].split('environment:')[0].splitlines() if x.strip()]
        self.assertTrue(all(x=='- datos:/opt/data' or (x.startswith('- ./') and x.endswith(':ro')) for x in v),v);self.assertNotIn('docker.sock',t)
    def test_del_canal_un_solo_comando(self):self.assertIn('include: [publicar_siguiente]',lee('config.yaml'))
    def test_puerto_ocupado_no_prende_nada(self):
        viejo=(c.pub.puerta,c.corre);llamadas=[]
        def ocupado(k):raise OSError
        c.pub.puerta,c.corre=ocupado,lambda *a,**k:llamadas.append(a)
        try:self.assertRaises(c.h.Freno,c.prende,True);self.assertEqual(llamadas,[])
        finally:c.pub.puerta,c.corre=viejo
    def test_tope_propio(self):
        s=u.abre('x'*30,'p'*30,puerto=0,conecta=lambda:(_ for _ in ()).throw(AssertionError()),tope=0)
        try:
            k=http.client.HTTPConnection('127.0.0.1',s.server_port,timeout=5);k.request('POST','/v1/messages',json.dumps({'model':u.MODELO,'messages':[]}),{'x-api-key':'p'*30});r=k.getresponse();self.assertEqual(r.status,403);self.assertIn('tope de 0',r.read().decode())
        finally:s.shutdown();s.server_close()
if __name__=='__main__':unittest.main()
