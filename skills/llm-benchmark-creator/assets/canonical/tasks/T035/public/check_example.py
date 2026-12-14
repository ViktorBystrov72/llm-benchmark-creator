# coding: utf-8
from pathlib import Path
import json
import subprocess
import sys

repo = Path(__file__).resolve().parent
actual = json.loads(subprocess.check_output(
    [sys.executable, "-B", str(repo / "run.py"), str(repo / "example")], cwd=repo
))
expected = json.loads((repo / "example-expected.json").read_text(encoding="utf-8"))
if json.dumps(actual, sort_keys=True, allow_nan=False) != json.dumps(expected, sort_keys=True):
    raise SystemExit("Example failed. Compare the output of run.py with example-expected.json.")
print("Example passed")
