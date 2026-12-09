"""Verify native WebView startup AND clean process exit, source or packaged app.
Usage: python tests/windows_smoke.py [path-to-exe]
Needs an interactive Windows desktop with WebView2 Runtime.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
command = [str(Path(sys.argv[1]).resolve())] if len(sys.argv) > 1 else [sys.executable, str(root / 'main.py')]
with tempfile.TemporaryDirectory() as temp:
    result = subprocess.run(command + ['--smoke-test', '--data-dir', temp], cwd=root,
                            capture_output=True, timeout=40)
    assert result.returncode == 0, result.stderr.decode(errors='replace')
    report = json.loads((Path(temp) / 'smoke-test.json').read_text())
    assert report == dict(ready=True, keys=67, extra=10), report
    assert len(list((Path(temp) / 'profiles').glob('*.json'))) == 1
    print('PASS: native WebView2 ready; 67 keys / 10 extra LEDs; clean process exit; profile saved.')
