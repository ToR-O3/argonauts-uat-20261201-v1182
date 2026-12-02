"""Print stdlib API signatures and inspect installed, not hypothetical, ownership."""
import argparse
import importlib.metadata as m
import inspect
from pathlib import Path
import tomllib
import io

print('argparse-file',argparse.__file__)
print('parser-hook-signature',inspect.signature(argparse.ArgumentParser._get_option_tuples))
print('distributions-signature',inspect.signature(m.distributions))
print('locate-file-signature',inspect.signature(m.Distribution.locate_file))
d=m.distribution('pytest')
files=d.files
print('installed-pytest-owner', d.version, str(d.locate_file('pytest/__init__.py')), [(str(p),str(p.locate())) for p in files or [] if str(p)=='pytest/__init__.py'])
print('real-file-entry-count',len(files or []))
# Explicit local synthetic metadata fixture, not a built/installed wheel.
fixture=Path('.planning/research-04-tmp/metadata-fixture/wordfreq-0.1.0.dist-info')
fixture.mkdir(parents=True,exist_ok=True)
fixture.joinpath('METADATA').write_text('Metadata-Version: 2.1\nName: wordfreq\nVersion: 0.1.0\n')
synthetic=m.Distribution.at(fixture)
print('SYNTHETIC missing-record', synthetic.files, 'locate-still-returns',synthetic.locate_file('wordfreq/__init__.py'))
