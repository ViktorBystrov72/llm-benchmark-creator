# coding: utf-8
from pathlib import Path
import json
import sys
from src.panels import panels


def run(root):
    data=json.loads((root/'snapshot.json').read_bytes())
    return panels(data)


if __name__=="__main__":
    print(json.dumps(run(Path(sys.argv[1])),ensure_ascii=False,allow_nan=False))
