import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from domain import Desk, Error
from store import Store, ROOT


def make_server(port=8080):
    desk = Desk(Store())

    class Handler(BaseHTTPRequestHandler):
        def send(self, status, body, content_type='application/json'):
            data = json.dumps(body).encode() if content_type == 'application/json' else body
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def body(self):
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= 512_000:
                    raise ValueError()
                return json.loads(self.rfile.read(length), parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
            except (ValueError, UnicodeError):
                raise Error(400, 'Invalid JSON')

        def route(self):
            url = urlsplit(self.path)
            params = parse_qs(url.query, keep_blank_values=True)
            get = lambda key: params.get(key, [''])[0]
            site, id = get('site'), get('id')
            path = url.path
            try:
                if self.command == 'GET':
                    assets = {'/': ('index.html', 'text/html; charset=utf-8'), '/app.mjs': ('app.mjs', 'text/javascript'), '/api.mjs': ('api.mjs', 'text/javascript')}
                    if path in assets:
                        name, kind = assets[path]
                        return self.send(200, (ROOT / 'web' / name).read_bytes(), kind)
                    if path == '/api/sites':
                        return self.send(200, desk.sites())
                    if path == '/api/records':
                        return self.send(200, desk.list(site, get('q')))
                    if path == '/api/detail':
                        return self.send(200, desk.detail(site, id))
                if self.command == 'POST' and path == '/api/edit':
                    return self.send(200, desk.edit(site, id, self.body()))
                raise Error(404, 'Not found')
            except Error as err:
                self.send(err.status, {'error': err.message})

        do_GET = route
        do_POST = route

    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


if __name__ == '__main__':
    server = make_server(int(os.environ.get('PORT', '8080')))
    print(f'FieldFolio: http://127.0.0.1:{server.server_port}', flush=True)
    server.serve_forever()
