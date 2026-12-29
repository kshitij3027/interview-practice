import json
import threading
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from server import make_server

class HttpTest(unittest.TestCase):
    def setUp(self):
        self.server = make_server(0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def call(self, path, body=None):
        req = Request(self.base+path, data=None if body is None else json.dumps(body).encode(), headers={'Content-Type':'application/json'})
        try:
            with urlopen(req, timeout=3) as r:
                return r.status, json.load(r)
        except HTTPError as e:
            return e.code, json.load(e)

    def test_assets_and_sites(self):
        for path in ['/', '/app.mjs', '/api.mjs']:
            with urlopen(self.base+path, timeout=3) as r:
                self.assertEqual(r.status,200)
                self.assertTrue(r.read())
        self.assertEqual(len(self.call('/api/sites')[1]),2)

    def test_edit_roundtrip(self):
        path = '?site=north&id=A-01'
        status, data = self.call('/api/edit'+path, {'revision':3,'changes':{'clearanceMm':None}})
        self.assertEqual(status,200)
        self.assertEqual(data['history'][-1]['revision'],4)
        self.assertEqual(self.call('/api/detail'+path)[1],data)
        self.assertEqual(self.call('/api/edit'+path, {'revision':3,'changes':{'note':'lost'}})[0],409)
        self.assertEqual(self.call('/api/detail?site=north&id=S-07')[0],404)
