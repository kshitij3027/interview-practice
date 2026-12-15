import json


class DomainError(Exception):
    def __init__(self, status, message, **extra):
        self.status = status
        self.body = {'error': message, **extra}


def revision(db, workspace):
    row = db.execute('SELECT revision FROM workspace WHERE id=?', (workspace,)).fetchone()
    if row is None:
        raise DomainError(404, 'Unknown workspace')
    return row['revision']


def workspaces(db):
    return [dict(r) for r in db.execute('SELECT * FROM workspace ORDER BY id')]


def events(db, workspace, q=''):
    rev = revision(db, workspace)
    exps = {r['id']: json.loads(r['arms']) for r in db.execute(
        'SELECT * FROM experiment WHERE workspace=? ORDER BY id', (workspace,))}
    needle = q.strip().casefold()
    rows = []
    for r in db.execute('SELECT * FROM delivery WHERE workspace=? ORDER BY at DESC,id', (workspace,)):
        d = dict(r)
        if needle not in ' '.join(str(v) for v in d.values()).casefold():
            continue
        d['active'] = bool(d['active'])
        rows.append(d)
    return {'revision': rev, 'experiments': exps, 'rows': rows}


def correct(db, workspace, body):
    if not isinstance(body, dict) or type(body.get('active')) is not bool or type(body.get('revision')) is not int or not isinstance(body.get('id'), str):
        raise DomainError(400, 'Invalid correction')
    with db:
        rev = revision(db, workspace)
        row = db.execute('SELECT active FROM delivery WHERE workspace=? AND id=?', (workspace,body['id'])).fetchone()
        if row is None:
            raise DomainError(404, 'Unknown delivery')
        if body['revision'] != rev:
            raise DomainError(409, 'Workspace changed', revision=rev)
        if bool(row['active']) != body['active']:
            db.execute('UPDATE delivery SET active=? WHERE workspace=? AND id=?', (body['active'],workspace,body['id']))
            db.execute('UPDATE workspace SET revision=revision+1 WHERE id=?', (workspace,))
            rev += 1
    return {'revision': rev, 'id': body['id'], 'active': body['active']}
