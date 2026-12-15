import json
import sqlite3
from pathlib import Path


def open_store():
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.executescript('''
    CREATE TABLE workspace (id TEXT PRIMARY KEY, revision INTEGER NOT NULL);
    CREATE TABLE experiment (workspace TEXT, id TEXT, arms TEXT, PRIMARY KEY(workspace,id));
    CREATE TABLE delivery (workspace TEXT, id TEXT, eventId TEXT, account TEXT, at TEXT,
      kind TEXT, experiment TEXT, arm TEXT, active INTEGER, PRIMARY KEY(workspace,id));
    CREATE INDEX delivery_workspace ON delivery(workspace,at,id);
    ''')
    data = json.loads((Path(__file__).parent / 'fixtures/data.json').read_text())
    with db:
        for w in data['workspaces']:
            db.execute('INSERT INTO workspace VALUES (?,?)', (w['id'], w['revision']))
            for key, arms in w['experiments'].items():
                db.execute('INSERT INTO experiment VALUES (?,?,?)', (w['id'], key, json.dumps(arms)))
            for d in w['deliveries']:
                db.execute('''INSERT INTO delivery VALUES (?,?,?,?,?,?,?,?,?)''',
                           (w['id'], *(d[k] for k in ('id','eventId','account','at','kind','experiment','arm','active'))))
    return db
