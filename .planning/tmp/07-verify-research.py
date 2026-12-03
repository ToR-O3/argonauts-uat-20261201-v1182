"""Check research acceptance structure and verbatim locked constraints."""
from pathlib import Path
import subprocess
phase=Path('.planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top')
context=(phase/'07-CONTEXT.md').read_text()
research=(phase/'07-RESEARCH.md').read_text()
start=context.index('### 頻度フィルタと互換性')
end=context.index('</decisions>')
locked=context[start:end].rstrip()
assert locked in research, repr([line for line in locked.splitlines() if line and line not in research])
deferred=context.split('## Deferred Ideas\n\n',1)[1].split('\n</deferred>',1)[0]
assert deferred in research
required=['User Constraints','Phase Requirements','Summary','Architectural Responsibility Map','Standard Stack','Architecture Patterns',"Don't Hand-Roll",'Common Pitfalls','Code Examples','Assumptions Log','Open Questions','Environment Availability','Validation Architecture','Security Domain','Sources','Metadata']
for title in required:
    assert '\n## '+title in research,title
assert research.index('## User Constraints') < research.index('## Phase Requirements')
for req in ['REQ-08','REQ-09','REQ-10','REQ-11']:
    assert '| '+req+' |' in research
assert research.count('DATA_736eac40_START') == research.count('DATA_736eac40_END') == 1
assert '508 passed in 36.88s' in research
assert '788 passed in 68.13s' in research
assert '8 passed, 500 deselected in 1.00s' in research
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='argonauts/line/r-feca686a'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],text=True).strip(), 'preexisting index must remain empty'
print('PASS: required sections, REQ-08..11, verbatim locked/discretion/deferred, actual baseline results, branch and empty index')
print('output',phase/'07-RESEARCH.md')
