from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time

root = Path.cwd()
phase = root / '.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg'
refs = {}
for report in (root / '.planning/phases').glob('*/*-VERIFICATION.md'):
    if report.parent == phase:
        continue
    for name in re.findall(r'tests/[A-Za-z0-9_./-]+\.py', report.read_text()):
        if (root / name).is_file():
            refs.setdefault(name, []).append(str(report.relative_to(root)))
assert refs, 'No prior-phase test paths discovered'
files = sorted(refs)
print(json.dumps({'prior_files': refs}, ensure_ascii=False), flush=True)
snapshot = Path(tempfile.mkdtemp(prefix='phase10-regression-', dir=root / '.planning/tmp'))
inputs = ['wordfreq', 'tests', 'pyproject.toml', 'README.md', '.gitignore']
def manifest(base):
    result = {}
    for item in inputs:
        entry = base / item
        paths = entry.rglob('*') if entry.is_dir() else [entry]
        for path in paths:
            if path.is_file() and '__pycache__' not in path.parts:
                result[str(path.relative_to(base))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result
before = manifest(root)
for item in inputs:
    source = root / item
    if source.is_dir():
        shutil.copytree(source, snapshot / item, symlinks=True)
    else:
        shutil.copy2(source, snapshot / item)
assert manifest(snapshot) == before, 'Snapshot differs from current inputs'
command = ['python', '-m', 'pytest', '-q', '--tb=short', '-p', 'no:cacheprovider', '--', *files]
print('fresh snapshot:', snapshot, flush=True)
print('command:', command, flush=True)
env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', NO_COLOR='1', PYTHONIOENCODING='utf-8')
env.pop('FORCE_COLOR', None)
start = time.monotonic()
try:
    result = subprocess.run(command, cwd=snapshot, env=env, text=True, capture_output=True, timeout=600)
    exit_code = result.returncode
    output = result.stdout + result.stderr
except subprocess.TimeoutExpired as error:
    exit_code = 124
    output = str(error)
print(output, flush=True)
assert manifest(root) == before, 'Original source/test inputs changed'
evidence = {'snapshot': str(snapshot.relative_to(root)), 'command': command, 'exit_code': exit_code, 'duration_seconds': time.monotonic() - start, 'prior_files': refs, 'output': output, 'fresh_copy_equal': True, 'original_manifest_unchanged': True}
(phase / '10-REGRESSION-EVIDENCE.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n')
raise SystemExit(exit_code)
