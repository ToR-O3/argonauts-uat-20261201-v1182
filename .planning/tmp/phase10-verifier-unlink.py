from pathlib import Path
root = Path('.planning/tmp')
removed = []
for number in range(1, 5):
    directory = root / f'phase10-verifier-s{number}'
    assert directory.is_dir() and not directory.is_symlink(), directory
    for path in directory.rglob('*'):
        if path.is_symlink():
            removed.append(str(path))
            path.unlink()
print('Removed only verifier-owned symlinks:', len(removed))
for path in removed:
    print(path)
