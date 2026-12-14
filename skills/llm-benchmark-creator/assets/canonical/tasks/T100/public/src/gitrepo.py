import json

def load_pair(root,job):
    # The old exporter expected two documents that had already been extracted.
    return tuple(json.loads((root/path).read_bytes()) for path in ('base.json','head.json'))
