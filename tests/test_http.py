import json
import threading
import unittest
from http.server import HTTPServer
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from server import Handler
from store import open_store

class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.s=HTTPServer(('127.0.0.1',0),Handler)
        def run():
            self.s.db=open_store()
            try: self.s.serve_forever()
            finally: self.s.db.close()
        self.t=threading.Thread(target=run,daemon=True);self.t.start()
        self.base=f'http://127.0.0.1:{self.s.server_port}'
    def tearDown(self): self.s.shutdown();self.t.join();self.s.server_close()
    def test_assets(self):
        for path in ['/','/api.mjs','/app.mjs','/style.css']:
            with urlopen(self.base+path) as r: self.assertEqual(r.status,200);self.assertTrue(r.read())
    def test_correction(self):
        req=Request(self.base+'/api/correct?workspace=north',data=json.dumps({'id':'d01','revision':4,'active':False}).encode(),headers={'Content-Type':'application/json'})
        with urlopen(req) as r: self.assertEqual(json.load(r)['revision'],5)
        with self.assertRaises(HTTPError) as cm: urlopen(req)
        self.assertEqual(cm.exception.code,409)
        cm.exception.close()
        with urlopen(self.base+'/api/events?workspace=north&q=acme') as r: self.assertEqual(len(json.load(r)['rows']),3)
