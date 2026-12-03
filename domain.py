import copy
import json
from pathlib import Path

class Fault(Exception):
    def __init__(self, status, message, **details):
        self.status, self.payload = status, {"error": message, **details}

class Workspace:
    def __init__(self, data=None):
        self.data = copy.deepcopy(data) if data is not None else json.loads((Path(__file__).parent / 'fixtures/workspace.json').read_text())

    def depot(self, depot):
        return self._find('depots', depot)

    def _find(self, collection, ident, depot=None):
        for item in self.data[collection]:
            if item['id'] == ident and (depot is None or item['depot'] == depot):
                return item
        raise Fault(404, 'Not found')

    def view(self, depot, q=''):
        d = self.depot(depot)
        q = q.strip().lower()
        stops = [s for s in self.data['stops'] if s['depot'] == depot and q in (s['id'] + ' ' + s['name']).lower()]
        zones = [z for z in self.data['zones'] if z['depot'] == depot]
        return copy.deepcopy({'depot': d, 'stops': sorted(stops, key=lambda s:s['id']), 'zones': sorted(zones, key=lambda z:z['id'])})

    def note(self, depot, ident, body):
        self.depot(depot)
        stop = self._find('stops', ident, depot)
        revision, note = body.get('revision'), body.get('note')
        if type(revision) is not int or not isinstance(note, str) or len(note) > 500:
            raise Fault(400, 'Invalid revision or note')
        if revision != stop['revision']:
            raise Fault(409, 'Stop changed', current=copy.deepcopy(stop))
        if note.strip() != stop['note']:
            stop['note'] = note.strip()
            stop['revision'] += 1
        return copy.deepcopy(stop)

    def zone(self, depot, ident, body):
        d = self.depot(depot)
        z = self._find('zones', ident, depot)
        rev, active = body.get('policyRevision'), body.get('active')
        if type(rev) is not int or type(active) is not bool:
            raise Fault(400, 'Invalid policy revision or active flag')
        if rev != d['policyRevision']:
            raise Fault(409, 'Policy changed', policyRevision=d['policyRevision'])
        if z['active'] != active:
            z['active'] = active
            d['policyRevision'] += 1
        return copy.deepcopy({'zone': z, 'policyRevision': d['policyRevision']})
