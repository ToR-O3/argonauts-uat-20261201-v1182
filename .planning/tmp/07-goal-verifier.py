"""Read-only verifier: map official scenarios to active collected test nodes."""
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys

root = Path.cwd()
phase = root / '.planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top'
spec = (root / 'openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md').read_text()
audit = (phase / '07-SOURCE-AUDIT.md').read_text()
scenarios = re.findall(r'^#### Scenario: (.+)$', spec, re.M)
rows = [line for line in audit.splitlines() if line.startswith('| ') and 'test_min_count_' in line]
missing_scenarios = [name for name in scenarios if not any(line.startswith('| ' + name + ' |') for line in rows)]
nodes = sorted(set(re.findall(r'\btest_min_count_\w+', '\n'.join(rows))))
files = ['tests/test_aggregator.py', 'tests/test_cli.py']
active = {}
for file in files:
    tree = ast.parse((root / file).read_text())
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith('test_min_count_'):
            active[node.name] = file
missing_nodes = sorted(set(nodes) - active.keys())
env = os.environ.copy()
env['PYTHONDONTWRITEBYTECODE'] = '1'
result = subprocess.run([sys.executable, '-m', 'pytest', *files, '-k', 'min_count', '--collect-only', '-q', '-p', 'no:cacheprovider'], env=env, capture_output=True, text=True, timeout=30)
assert result.returncode == 0, result.stdout + result.stderr
collected = [line for line in result.stdout.splitlines() if '::test_min_count_' in line]
uncollected = [name for name in nodes if not any(('::' + name + '[' in line or line.endswith('::' + name)) for line in collected)]
markers = []
for file in ['README.md', *files, 'wordfreq/__main__.py', 'wordfreq/aggregator.py']:
    for number, line in enumerate((root / file).read_text().splitlines(), 1):
        if re.search(r'\b(?:TBD|FIXME|XXX|TODO|HACK|PLACEHOLDER)\b', line):
            markers.append([file, number, line])
print(json.dumps({'scenarios': len(scenarios), 'mapped_node_names': len(nodes), 'active_min_count_functions': len(active), 'collected_min_count_cases': len(collected), 'missing_scenarios': missing_scenarios, 'missing_nodes': missing_nodes, 'uncollected_nodes': uncollected, 'debt_markers': markers}, ensure_ascii=False, indent=2))
assert not (missing_scenarios or missing_nodes or uncollected or markers)
