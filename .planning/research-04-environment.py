"""Bounded read-only environment and stdlib research probes; outputs only."""
import importlib.util
import importlib.metadata as metadata
import io
import os
from pathlib import Path
import subprocess
import sys
import time

role = Path('/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/agents/gsd-phase-researcher.md')
for number in (37, 121):
    line = role.read_text().splitlines()[number-1]
    print(f'ROLE full line {number}:')
    for start in range(0, len(line), 1000):
        print(line[start:start+1000])
print('executable', sys.executable, 'version', sys.version, 'platform', sys.platform)
for name in ('pytest', 'build', 'setuptools', 'pip', 'wheel', 'tomllib'):
    print('module', name, bool(importlib.util.find_spec(name)))
    if name != 'tomllib':
        try:
            print('installed-version', name, metadata.version(name))
        except metadata.PackageNotFoundError:
            print('installed-version', name, 'MISSING')
print('wordfreq-distributions', [(d.version, str(d.locate_file('wordfreq/__init__.py')), d.files is None) for d in metadata.distributions(name='wordfreq')])
env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', TMPDIR=str(Path('.planning/research-04-tmp').resolve()))
Path(env['TMPDIR']).mkdir(exist_ok=True)
for command in (
    [sys.executable, '-m', 'pip', '--version'],
    [sys.executable, '-m', 'pytest', '--version'],
    [sys.executable, '-m', 'build', '--version'],
    [sys.executable, '-m', 'pytest', 'tests/test_cli.py', '-q', '-p', 'no:cacheprovider', '--basetemp=.planning/research-04-tmp/quick'],
    [sys.executable, '-m', 'pytest', 'tests', '-q', '-p', 'no:cacheprovider', '--basetemp=.planning/research-04-tmp/full'],
    [sys.executable, '-m', 'wordfreq', '--version'],
    [sys.executable, '-m', 'wordfreq', '--help'],
):
    start=time.monotonic()
    result=subprocess.run(command, capture_output=True, env=env, timeout=25)
    print('COMMAND', command, 'seconds', round(time.monotonic()-start, 3), 'returncode', result.returncode, 'stdout', repr(result.stdout), 'stderr', repr(result.stderr))
raw = io.BytesIO()
text = io.TextIOWrapper(raw, encoding='utf-8', newline='\r\n')
text.write('wordfreq 0.1.0\n'); text.flush()
print('simulated-Windows-text', repr(raw.getvalue()))
raw2 = io.BytesIO()
text2 = io.TextIOWrapper(raw2, encoding='utf-8', newline='\r\n')
text2.buffer.write(b'wordfreq 0.1.0\n'); text2.buffer.flush()
print('simulated-Windows-binary', repr(raw2.getvalue()))
