"""Experiments with stock APIs, not phase implementation."""
import argparse
import contextlib
import importlib.metadata as m
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import tomllib
import urllib.request
import json
import zipfile

scratch=Path('.planning/research-04-tmp').resolve()
scratch.mkdir(exist_ok=True)
print('random-delimiters', [__import__('secrets').token_hex(4) for _ in range(12)])
p=argparse.ArgumentParser(prog='probe')
p.add_argument('filename'); p.add_argument('--top',type=int); p.add_argument('--format')
p.add_argument('--version',action='version',version='probe')
for args in [['--help','--version'],['--top','abc','--version'],['--ver'],['input','--to','2','--fo','json']]:
    out=io.StringIO(); err=io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            value=p.parse_args(args); code=0
        except SystemExit as exc: code=exc.code
    print('argparse',args,code,repr(out.getvalue()),repr(err.getvalue()))
print('tomllib raw-version',repr(tomllib.loads('[project]\nversion="01.02.003"')['project']['version']))
for name in ['metadata','signal','sys','argparse']:
    pass
for package in ['setuptools']:
    try:
        with urllib.request.urlopen(f'https://pypi.org/pypi/{package}/json',timeout=15) as response: data=json.load(response)
        print('pypi',package,data['info']['version'],data['info']['project_urls'],data['urls'][0].get('upload_time_iso_8601'))
    except Exception as exc: print('pypi-error',type(exc).__name__,str(exc))
base=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(scratch),UV_CACHE_DIR=str(scratch/'uv-cache'),UV_PYTHON_DOWNLOADS='never')
source=scratch/'build-source'; source.mkdir(exist_ok=True)
shutil.copy2('pyproject.toml',source/'pyproject.toml')
shutil.copytree('wordfreq',source/'wordfreq',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
commands=[
 ['uv','build','--wheel',str(source),'--out-dir',str(scratch/'dist'),'--no-create-gitignore','--python',sys.executable],
]
# Setuptools legitimacy returned SUS (unknown-downloads): do not install it.
commands=[]
print('WHEEL BUILD NOT EXECUTED: setuptools SUS requires human verification before install')
for command in commands:
    start=time.monotonic()
    try:
        r=subprocess.run(command,env=base,capture_output=True,timeout=25)
        print('BUILD',command,'seconds',round(time.monotonic()-start,3),'rc',r.returncode,'stdout',repr(r.stdout),'stderr',repr(r.stderr))
    except subprocess.TimeoutExpired: print('BUILD timed out 25s')
wheels=list((scratch/'dist').glob('*.whl'))
if wheels:
    wheel=wheels[0]
    with zipfile.ZipFile(wheel) as z:
        print('wheel-members',z.namelist())
    target=scratch/'installed'
    r=subprocess.run(['uv','pip','install','--no-deps','--target',str(target),'--python',sys.executable,str(wheel)],env=base,capture_output=True,timeout=25)
    print('INSTALL',r.returncode,repr(r.stdout),repr(r.stderr))
    dist=list(m.distributions(path=[str(target)],name='wordfreq'))
    for d in dist:
        anchor=(target/'wordfreq/__init__.py').resolve()
        print('ownership',d.version,str(d.locate_file('wordfreq/__init__.py').resolve()),anchor,[(str(f),str(f.locate().resolve())) for f in d.files if str(f)=='wordfreq/__init__.py'])
# The child is an API failure/shutdown probe, never wordfreq implementation.
child=scratch/'broken-pipe-probe.py'
# This script's source is supplied by the research tool-created fixture below.
if child.exists():
    for mode in ['unsafe','safe']:
        read_fd,write_fd=os.pipe(); os.close(read_fd)
        r=subprocess.run([sys.executable,str(child),mode],stdout=write_fd,stderr=subprocess.PIPE,env=base,timeout=5)
        os.close(write_fd)
        print('pipe-shutdown',mode,r.returncode,repr(r.stderr))
