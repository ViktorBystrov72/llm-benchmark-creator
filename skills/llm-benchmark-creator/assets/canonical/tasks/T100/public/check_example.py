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

expected = json.loads((root / 'example-contract-expected.json').read_bytes())
test = subprocess.run([sys.executable, '-B', str(root / 'run.py'), str(root / 'example-contract')],
                      cwd=root, text=True, capture_output=True)
if test.returncode:
    raise SystemExit(test.stderr[-900:])
got = json.loads(test.stdout)
if json.dumps(got, sort_keys=True, allow_nan=False) != json.dumps(expected, sort_keys=True):
    raise SystemExit('Check the call sequences in example-contract-expected.json')
print('SDK diagnostics example passed')
