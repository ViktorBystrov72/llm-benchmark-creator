# coding: utf-8
from pathlib import Path
import json
import sys
from src.table import canonical


def run(root):
    data=json.loads((root/'tables.json').read_bytes())
    return [canonical(x.get("table-uuid")) for x in data]


if __name__=="__main__":
    print(json.dumps(run(Path(sys.argv[1])),ensure_ascii=False,allow_nan=False))
