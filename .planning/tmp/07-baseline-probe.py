"""Research-only stdlib/current-source probes; no product modifications."""
import contextlib
import io
import json
import secrets
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from wordfreq.__main__ import build_parser
print('integer_conversion_limit', sys.get_int_max_str_digits())
for args in [['--top', value, 'missing.txt'] for value in [' 2','2 ','+2','２','٢','1_0']] + [['--top','0','--top','2','missing.txt'], ['--top','-abc','missing.txt'],['--top=-abc','missing.txt'], ['--top','abc','--help'], ['--help','--top','abc'], ['--top','0','--help'], ['--top','9'*5000,'missing.txt']]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            result=build_parser().parse_args(args)
            status=0
            value=result.top
        except SystemExit as e:
            status=e.code
            value=None
    shown=['<5000 digits>' if len(a)>100 else a for a in args]
    diagnostic=err.getvalue().splitlines()[-1:] if err.getvalue() else []
    print(json.dumps({'args':shown,'parse_exit':status,'top':value,'help':bool(out.getvalue()),'diagnostic':[d[:150] for d in diagnostic]},ensure_ascii=False))
print('new_filter_exists', hasattr(__import__('wordfreq.aggregator',fromlist=['filter_counts']),'filter_counts'))
for p in ['HERMES.md','.hermes/HERMES.md','.hermes/skills','.agents/skills','sample.txt']:
    print('exists',p,Path(p).exists())
print('quote_markers',*[secrets.token_hex(4) for _ in range(18)])
