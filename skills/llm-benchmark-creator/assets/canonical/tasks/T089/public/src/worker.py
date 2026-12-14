import json

def apply(db,call):
    if call['op']=='manual':
        stale=call['old']
        for name,storage in call['changes'].items():
            stale.setdefault(name,{})['storage']=storage
        db.execute('update node set volumes=? where id=?',(json.dumps(stale),call['node']))
