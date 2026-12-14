# coding: utf-8
import copy
import json
from pathlib import Path
import sqlite3
import sys
from src.worker import apply
from src.auditor import certify


def transaction_guard(code, one, two, dbname, caller):
    if code == sqlite3.SQLITE_TRANSACTION:
        return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK

def main(source):
    # Replay on an isolated database copy and record actual writes.
    waves=[json.loads(line) for line in (source/'history.jsonl').read_text().splitlines()]
    clients=json.loads((source/'clients.json').read_bytes())
    calls={c['id']:c for wave in waves for c in wave}
    db=sqlite3.connect(':memory:')
    with sqlite3.connect(source/'storage.db') as original:original.backup(db)
    db.execute('pragma query_only=on')
    cert=json.loads(json.dumps(certify(db,copy.deepcopy(waves),clients),allow_nan=False))
    db.execute('pragma query_only=off')
    events=[]
    active=[None,None]
    def note(kind,id,raw):
        events.append(active+[kind,id,json.loads(raw)])
        return 0
    db.create_function('dispatch',3,note)
    for i,col in enumerate(('id','cluster','pod','replicas','meta')):
        db.execute(f"create temp trigger forbid_{i} before update of {col} on node begin select raise(abort,'forbidden'); end")
    for action,side in [('update','new'),('delete','old'),('insert','new')]:
        db.execute(f"create temp trigger trig_{action} after {action} on node begin select dispatch('{action}',{side}.id,{side}.volumes); end")
    def schema():
        return db.execute('select type,name,tbl_name,sql from sqlite_master order by type,name').fetchall()
    original_schema=schema()
    for pass_no in (1,2):
        active[0]=pass_no
        for uid in cert['order']:
            active[1]=uid
            with db:
                db.execute('begin immediate')
                db.set_authorizer(transaction_guard)
                try:
                    apply(db,copy.deepcopy(calls[uid]))
                finally:
                    db.set_authorizer(lambda *args: sqlite3.SQLITE_OK)
                if schema()!=original_schema:raise ValueError('Database schema changed')
                if not db.in_transaction:raise RuntimeError('The worker ended the client transaction')
    state=[list(row[:-1])+[json.loads(row[-1])] for row in db.execute('select * from node order by id')]
    return dict(cert=cert,events=events,state=state)

if __name__=='__main__':print(json.dumps(main(Path(sys.argv[1])),ensure_ascii=False))
