import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
expected = json.loads((root / 'example-expected.json').read_bytes())
p = subprocess.run([sys.executable, '-B', str(root / 'run.py'), str(root / 'example')],
                   cwd=root, text=True, capture_output=True)
if p.returncode:
    raise SystemExit(p.stderr[-900:])
actual = json.loads(p.stdout)
if json.dumps(actual, sort_keys=True, allow_nan=False) != json.dumps(expected, sort_keys=True):
    print(json.dumps(actual, ensure_ascii=False, indent=2))
    raise SystemExit('Result differs from example-expected.json')
print('Public example passed')

expected = json.loads((root / 'example-queue-expected.json').read_bytes())
p = subprocess.run([sys.executable, '-B', str(root / 'run.py'), str(root / 'example-queue')],
                   cwd=root, text=True, capture_output=True)
if p.returncode:
    raise SystemExit(p.stderr[-900:])
actual = json.loads(p.stdout)
if json.dumps(actual, sort_keys=True, allow_nan=False) != json.dumps(expected, sort_keys=True):
    print(json.dumps(actual, ensure_ascii=False, indent=2))
    raise SystemExit('Result differs from example-queue-expected.json')
print('Queue example passed')
