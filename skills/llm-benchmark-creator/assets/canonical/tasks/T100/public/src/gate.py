from .gitrepo import load_pair
from .semantics import operations

def audit(before,after,forms,requests):
    deleted=sorted(operations(before)-operations(after))
    return dict(removed=deleted,breaking=[],single=[],count=0,size="0",variants=1,
                suites=[[] if int(n)==0 else None for n in requests],nodes=[])
