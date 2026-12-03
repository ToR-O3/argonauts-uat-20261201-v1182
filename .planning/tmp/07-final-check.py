from pathlib import Path
import json
import re
import subprocess

phase = Path('.planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top')
plans = sorted(phase.glob('*-PLAN.md'))
texts = [p.read_text() for p in plans]
required = {f'REQ-{n:02d}' for n in range(8, 12)}
claimed = set()
for text in texts:
    field = re.search(r'^requirements: (.+)$', text, re.M)
    assert field, 'missing requirements'
    claimed.update(re.findall(r'REQ-\d+', field.group(1)))
decisions = {f'D-{n:02d}' for n in range(1, 12)}
# Action-only citations, not a loose document-wide reference.
actions = '\n'.join(re.findall(r'<action>(.*?)</action>', '\n'.join(texts), re.S))
assert decisions <= set(re.findall(r'D-\d+', actions)), 'action decision citation gap'
assert required <= claimed, 'requirement gap'
assert len(plans) == 3
assert sum(len(re.findall(r'<task\s', t)) for t in texts) == 8
commands = re.findall(r'<automated>(.*?)</automated>\s*<fails_when>(.*?)</fails_when>', '\n'.join(texts), re.S)
assert len(commands) == 14
for command, direction in commands:
    assert direction.strip()
    subprocess.run(['bash', '-n', '-c', command], check=True)
scenarios = re.findall(r'^#### Scenario: (.+)$', Path('openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md').read_text(), re.M)
audit = (phase / '07-SOURCE-AUDIT.md').read_text()
missing = [s for s in scenarios if s not in audit]
assert not missing, missing
source_diff = subprocess.check_output(['git', 'diff', '--name-only', '047c3b66ebdfa5ba1b7861dd02aa7d3a13d02103', '--', 'wordfreq', 'tests', 'README.md'], text=True)
assert not source_diff, source_diff
assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'argonauts/line/r-feca686a'
subprocess.run(['git', 'diff', '--check'], check=True)
wave_matches = [re.search(r'^wave: (\d+)$', text, re.M) for text in texts]
assert all(wave_matches), 'missing wave'
waves = [int(match.group(1)) for match in wave_matches if match is not None]
print(json.dumps({'plans': len(plans), 'tasks': 8, 'waves': waves, 'requirements_covered': sorted(required & claimed), 'decision_action_citations': len(decisions), 'scenario_count': len(scenarios), 'scenario_audit_missing': missing, 'automated_with_failure_direction': len(commands), 'bash_n': '14 passed', 'source_test_readme_changes': [], 'branch': 'argonauts/line/r-feca686a'}, ensure_ascii=False, indent=2))
