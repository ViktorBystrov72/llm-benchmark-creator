# coding: utf-8
import json
from pathlib import Path
import subprocess
import sys

repo = Path(__file__).resolve().parent
expected = json.loads((repo / "example-expected.json").read_bytes())
actual = json.loads(subprocess.check_output(
    [sys.executable, "-B", str(repo / "run.py"), str(repo / "example")], cwd=repo))
if json.dumps(actual, sort_keys=True, allow_nan=False) != json.dumps(expected, sort_keys=True):
    print("Received", json.dumps(actual, ensure_ascii=False)[:1600])
    raise SystemExit("Result differs from example-expected.json")
print("Example passed")
