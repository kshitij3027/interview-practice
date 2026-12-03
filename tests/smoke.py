import json
import sys
import threading
import urllib.request
import urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server import make_server

with make_server(0) as server:
    t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    base=f'http://127.0.0.1:{server.server_port}'
    def call(path, method='GET', body=None):
        r=urllib.request.Request(base+path,method=method,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(r,timeout=3) as response: return response.status,response.read()
        except urllib.error.HTTPError as e: return e.code,e.read()
    try:
        assert call('/')[0]==200 and b'ParcelGrid' in call('/')[1]
        assert call('/app.mjs')[0]==200 and call('/api.mjs')[0]==200 and call('/style.css')[0]==200
        assert len(json.loads(call('/api/depots')[1]))==2
        assert len(json.loads(call('/api/workspace?depot=west')[1])['stops'])==9
        path='/api/stops/S01?depot=west'
        assert call(path,'PATCH',{'revision':0,'note':'hello'})[0]==200
        assert call(path,'PATCH',{'revision':0,'note':'stale'})[0]==409
        assert call('/api/stops/E02?depot=west','PATCH',{'revision':0,'note':'x'})[0]==404
        assert call('/api/zones/z-core?depot=west','PATCH',{'policyRevision':3,'active':False})[0]==200
        print('HTTP smoke passed')
    finally:
        server.shutdown();t.join()
