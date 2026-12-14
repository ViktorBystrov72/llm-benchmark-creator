import copy
import json
from pathlib import Path
import sys
from src.gate import audit, load_pair

def run(data):
    def read(name):return json.loads((data/name).read_bytes())
    before,after=load_pair(data,read('job.json'))
    forms=read('wire.json')
    result=audit(before,after,forms,read('ranks.json'))
    if (data/'clients.json').exists():
        from src.clients import assess
        result['clients']=assess(before,after,forms,copy.deepcopy(result['breaking']),read('clients.json'))
    if (data/'contract.json').exists():
        from src.contract import diagnose
        result['contract']=diagnose(before,after,forms,copy.deepcopy(result['breaking']),
                                    read('clients.json'),read('contract.json'))
    return result

if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1])),ensure_ascii=False))
