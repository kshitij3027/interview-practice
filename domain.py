from copy import deepcopy

FIELDS = ('condition', 'note', 'clearanceMm')

class Error(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


def validate(fields):
    if not isinstance(fields, dict) or not fields or set(fields) - set(FIELDS):
        raise Error(400, 'Invalid fields')
    for key, value in fields.items():
        if key == 'condition':
            valid = value in ('ok', 'watch', 'repair')
        elif key == 'note':
            valid = isinstance(value, str) and len(value) <= 240
        else:
            valid = value is None or type(value) is int and 0 <= value <= 500
        if not valid:
            raise Error(400, 'Invalid ' + key)


class Desk:
    def __init__(self, store):
        self.store = store

    def sites(self):
        return [{'id': key, 'name': value['name']} for key, value in self.store.sites.items()]

    def site(self, site):
        if site not in self.store.sites:
            raise Error(404, 'Site not found')
        return self.store.sites[site]

    def record(self, site, id):
        for record in self.site(site)['records']:
            if record['id'] == id:
                return record
        raise Error(404, 'Inspection not found')

    def list(self, site, q=''):
        with self.store.lock:
            q = q.strip().casefold()
            return [dict(id=r['id'], asset=r['asset'], **r['history'][-1])
                    for r in self.site(site)['records']
                    if q in (r['id'] + ' ' + r['asset']).casefold()]

    def detail(self, site, id):
        with self.store.lock:
            return deepcopy(self.record(site, id))

    def edit(self, site, id, body):
        with self.store.lock:
            r = self.record(site, id)
            if not isinstance(body, dict) or set(body) != {'revision', 'changes'}:
                raise Error(400, 'Invalid edit')
            revision, changes = body['revision'], body['changes']
            if type(revision) is not int or revision < 1:
                raise Error(400, 'Invalid revision')
            validate(changes)
            current = r['history'][-1]
            if revision != current['revision']:
                raise Error(409, 'Stale revision')
            if any(current[k] != v for k, v in changes.items()):
                r['history'].append(dict(current, **changes, revision=revision + 1))
            return deepcopy(r)
