"""Remove only symlink entries produced by this run's pytest probes.

Never remove a directory or regular file, and never follow a link target.
The probe data directories remain for operator-approved recursive cleanup.
"""
import os
from pathlib import Path

roots = [Path('.planning/tmp/phase10-baseline'), Path('.planning/tmp/phase10-full-temp'), Path('.planning/tmp/phase10-quick')]
removed = []
for root in roots:
    if root.is_symlink():
        raise RuntimeError(f'Unexpected root symlink: {root}')
    for directory, directories, files in os.walk(root, followlinks=False):
        for name in directories + files:
            entry = Path(directory) / name
            if entry.is_symlink():
                entry.unlink()
                removed.append(str(entry))
input_file = Path('.planning/tmp/phase10-edge-requirements.json')
if input_file.is_file() and not input_file.is_symlink():
    input_file.unlink()
print(f'Removed {len(removed)} probe symlink entries; no targets, directories or regular probe files removed.')
