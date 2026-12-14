import json

DAY=86400

def elapsed(t):
    # Anchor the calculation at the first Monday of a full week after the Unix epoch.
    weeks,remainder=divmod(t+3*3600-4*DAY,7*DAY)
    return weeks*5*DAY+min(remainder,5*DAY)

def ancestors(graph,head):
    seen=set()
    stack=[head]
    while stack:
        sha=stack.pop()
        if sha in seen:continue
        if sha not in graph:raise KeyError(sha)
        seen.add(sha)
        stack.extend(graph[sha]['parents'])
    return seen

def run(root):
    info=json.loads((root/'pipeline.json').read_bytes())
    graph=json.loads((root/'graph.json').read_bytes())
    try:
        field={'detached':'commit','merge_train':'source','merged_result':'source'}[info['event']]
        changes=ancestors(graph,info['commit'])-ancestors(graph,info['fetched'])
    except KeyError:
        return {'status':'incomplete'}
    result=[]
    for sha in sorted(changes):
        over=elapsed(info['now'])-elapsed(graph[sha]['committer'])-14*DAY
        if over>0:result.append([sha,over])
    return dict(status='old' if result else 'ok',count=len(changes),overdue=result)
