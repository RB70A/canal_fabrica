# Con un Claude de mentira: no gasta ni sale a internet
import http.client,json,os,sys,threading,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hermes'));import puente as u
PASE,CLAVE='p'*30,'verdadera-de-mentira'
class Pruebas(unittest.TestCase):
    def setUp(self):
        vistos=self.vistos=[]
        class F(BaseHTTPRequestHandler):
            def do_POST(self):
                b=self.rfile.read(int(self.headers['Content-Length']));vistos.append((self.path,dict(self.headers),json.loads(b)));self.send_response(200);self.send_header('Content-Type','text/event-stream');self.end_headers();self.wfile.write(b'data: 1\n\n');self.wfile.write(b'data: 2\n\n')
            def log_message(self,*a):pass
        f=self.f=ThreadingHTTPServer(('127.0.0.1',0),F);threading.Thread(target=f.serve_forever,daemon=True).start()
        self.s=u.abre(CLAVE,PASE,0,lambda:http.client.HTTPConnection('127.0.0.1',f.server_port,timeout=5))
        for x in(f,self.s):self.addCleanup(x.server_close);self.addCleanup(x.shutdown)
    def pide(self,d=None,ruta='/anthropic/v1/messages?beta=true',cab=None,metodo='POST'):
        c=http.client.HTTPConnection('127.0.0.1',self.s.server_port,timeout=5);c.request(metodo,ruta,json.dumps(d or {'model':u.MODELO,'messages':[]}),{'x-api-key':PASE,'anthropic-version':'2023-06-01',**(cab or {})});r=c.getresponse();b=r.read();c.close();return r.status,b
    def test_pasa_y_cambia_la_clave(self):
        self.assertEqual(self.pide(cab={'Cookie':'x'}),(200,b'data: 1\n\ndata: 2\n\n'));p,h,_=self.vistos[0];h={k.lower():v for k,v in h.items()}
        self.assertEqual((h['x-api-key'],h['anthropic-version'],p),(CLAVE,'2023-06-01','/v1/messages?beta=true'));self.assertNotIn('cookie',h);self.assertNotIn(PASE,str(h))
    def test_autorizacion_bearer(self): self.assertEqual(self.pide(cab={'x-api-key':'','Authorization':'Bearer '+PASE})[0],200)
    def test_no_pasa(self):
        m=u.MODELO
        for n,k in((401,dict(cab={'x-api-key':'otra'})),(401,dict(cab={'Host':'malo.com'})),(403,dict(ruta='/v1/files')),(403,dict(d={'model':'claude-fable-5-2'})),(403,dict(d={'model':m,'tools':[{'type':'web_search_20260318','name':'web_search'}]})),(403,dict(d={'model':m,'mcp_servers':[{'url':'x'}]})),(404,dict(metodo='GET',ruta='/v1/models'))):
            with self.subTest(k):self.assertEqual(self.pide(**k)[0],n)
        self.assertEqual(self.vistos,[])
    def test_herramienta_comun_pasa(self): self.assertEqual(self.pide({'model':u.MODELO,'tools':[{'name':'a','input_schema':{}}]})[0],200)
    def test_salida_corta(self):
        for pide,sale in((63999,u.SALIDA),(100,100)):self.pide({'model':u.MODELO,'max_tokens':pide,'x':'ñ'});self.assertEqual((self.vistos[-1][2]['max_tokens'],self.vistos[-1][2]['x']),(sale,'ñ'))
    def test_tope(self):
        self.s.pedidos=u.TOPE;self.assertEqual(self.pide()[0],403);self.assertEqual(self.vistos,[])
    def test_sin_claude(self): self.f.shutdown();self.f.server_close();self.assertEqual(self.pide()[0],502)
if __name__=='__main__':unittest.main()
