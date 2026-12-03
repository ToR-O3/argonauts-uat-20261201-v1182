"""Validate researcher artifact contract without touching implementation."""
from pathlib import Path
import subprocess
root=Path('.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml')
context=(root/'04-CONTEXT.md').read_text()
research=(root/'04-RESEARCH.md').read_text()
locked=context.split('## Implementation Decisions\n',1)[1].split('</decisions>',1)[0].strip()
assert locked in research, 'locked/discretion text differs'
deferred=context.split('## Deferred Ideas\n',1)[1].split('</deferred>',1)[0].strip()
assert deferred in research, 'deferred differs'
first_section=next(line for line in research.splitlines() if line.startswith('## '))
assert first_section=='## User Constraints (from CONTEXT.md)'
for heading in ['Phase Requirements','Summary','Architectural Responsibility Map','Standard Stack','Package Legitimacy Audit','Architecture Patterns',"Don’t Hand-Roll",'Common Pitfalls','Code Examples','Assumptions Log','Open Questions','Environment Availability','Validation Architecture','Security Domain','Sources','Metadata']:
    if heading=='Don’t Hand-Roll': heading="Don't Hand-Roll"
    assert '## '+heading in research, heading
assert '<phase_requirements>' in research and '</phase_requirements>' in research
assert all(req in research for req in ('REQ-01','REQ-02'))
assert 'gsd:write-continue' not in research
assert 'checkpoint:human-verify' in research and '未実行' in research
import re
starts=re.findall(r'<!-- DATA_([0-9a-f]{8})_START -->',research)
ends=re.findall(r'<!-- DATA_([0-9a-f]{8})_END -->',research)
assert starts==ends and len(starts)==len(set(starts))
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='argonauts/line/r-99801ac1'
print('PASS: verbatim locked/discretion/deferred; first User Constraints; requirements; all sections; no sentinel; SUS gate; unique paired quote wrappers; correct branch')
print('research bytes',len(research.encode()),'lines',len(research.splitlines()))
