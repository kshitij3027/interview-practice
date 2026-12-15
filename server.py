import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from store import open_store
import domain

ROOT = Path(__file__).parent / 'web'
ASSETS = {'/': ('index.html','text/html'), '/app.mjs': ('app.mjs','text/javascript'), '/api.mjs': ('api.mjs','text/javascript'), '/style.css': ('style.css','text/css')}

class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, content_type='application/json'):
        if content_type == 'application/json':
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def handle_request(self):
        url = urlsplit(self.path)
        query = parse_qs(url.query, keep_blank_values=True)
        w = query.get('workspace', [''])[0]
        db = self.server.db
        try:
            if self.command == 'GET' and url.path in ASSETS:
                name, mime = ASSETS[url.path]
                return self.send(200, (ROOT / name).read_bytes(), mime)
            if self.command == 'GET' and url.path == '/api/workspaces':
                return self.send(200, domain.workspaces(db))
            if self.command == 'GET' and url.path == '/api/events':
                return self.send(200, domain.events(db,w,query.get('q',[''])[0]))
            if self.command == 'POST' and url.path == '/api/correct':
                try:
                    n = int(self.headers.get('Content-Length','0'))
                    if not 0 < n <= 65536:
                        raise ValueError()
                    body = json.loads(self.rfile.read(n))
                except (ValueError, UnicodeError):
                    raise domain.DomainError(400,'Invalid JSON body')
                return self.send(200,domain.correct(db,w,body))
            self.send(404, {'error':'Not found'})
        except domain.DomainError as e:
            self.send(e.status,e.body)

    do_GET = do_POST = handle_request


def serve(port=8080):
    with HTTPServer(('127.0.0.1',port),Handler) as server:
        server.db = open_store()
        try:
            print(f'Listening on {server.server_port}',flush=True)
            server.serve_forever()
        finally:
            server.db.close()

if __name__ == '__main__':
    serve()
