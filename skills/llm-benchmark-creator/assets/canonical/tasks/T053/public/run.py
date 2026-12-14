import sys
import json
from pathlib import Path
from src.age import run

if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1])),ensure_ascii=False))
