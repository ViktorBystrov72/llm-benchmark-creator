# coding: utf-8
import json
from pathlib import Path
import sys
from src.report import report


if __name__=="__main__":
    print(json.dumps(report(Path(sys.argv[1])),ensure_ascii=False,allow_nan=False))
