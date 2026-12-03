import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, unquote
from domain import Workspace, Fault

ROOT = Path(__file__).parent / 'public'

class Handler(BaseHTTPRequestHandler):
    def respond(self, status, data, content_type='application/json'):
        raw = json.dumps(data).encode() if content_type == 'application/json' else data
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(raw)

    def body(self):
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if not 0 < n <= 65536:
                raise ValueError()
            value = json.loads(self.rfile.read(n))
            if not isinstance(value, dict):
                raise ValueError()
            return value
        except (ValueError, UnicodeError):
            raise Fault(400, 'Invalid JSON body')

    def route(self, method):
        try:
            url = urlsplit(self.path)
            path = unquote(url.path)
            params = parse_qs(url.query, keep_blank_values=True)
            depot = params.get('depot', [''])[0]
            w = self.server.workspace
            if method == 'GET':
                if path == '/api/depots':
                    return self.respond(200, w.data['depots'])
                if path == '/api/workspace':
                    return self.respond(200, w.view(depot, params.get('q', [''])[0]))
                static = {'/': ('index.html','text/html; charset=utf-8'), '/app.mjs': ('app.mjs','text/javascript'), '/api.mjs': ('api.mjs','text/javascript'), '/style.css': ('style.css','text/css')}
                if path in static:
                    name, mime = static[path]
                    return self.respond(200, (ROOT / name).read_bytes(), mime)
            if method == 'PATCH':
                parts = path.strip('/').split('/')
                if len(parts) == 3 and parts[0] == 'api':
                    if parts[1] == 'stops':
                        return self.respond(200, w.note(depot, parts[2], self.body()))
                    if parts[1] == 'zones':
                        return self.respond(200, w.zone(depot, parts[2], self.body()))
            raise Fault(404, 'Not found')
        except Fault as exc:
            self.respond(exc.status, exc.payload)

    def do_GET(self): self.route('GET')
    def do_PATCH(self): self.route('PATCH')
    def do_POST(self): self.route('POST')


def make_server(port=8080):
    server = HTTPServer(('127.0.0.1', port), Handler)
    server.workspace = Workspace()
    return server

if __name__ == '__main__':
    with make_server(int(os.environ.get('PORT', '8080'))) as server:
        print(f'ParcelGrid on http://127.0.0.1:{server.server_port}', flush=True)
        server.serve_forever()
