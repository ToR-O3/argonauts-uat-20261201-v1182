from pathlib import Path
import json
import re
phase = Path('.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg')
verification = (phase / '10-VERIFICATION.md').read_text()
uat = (phase / '10-UAT.md').read_text()
front = verification.split('---', 2)[1]
expected = [json.loads(value) for value in re.findall(r'^    expected: (".*")$', front, re.MULTILINE)]
actual = re.findall(r'^expected: (.+)$', uat.split('## Tests', 1)[1], re.MULTILINE)
assert len(expected) == 8 and expected == actual
assert uat.count('result: [pending]') == 8
assert 'passed: 0\nissues: 0\npending: 8' in uat
print('UAT8 entries: exact expected text preserved, all pending; no human acceptance')
