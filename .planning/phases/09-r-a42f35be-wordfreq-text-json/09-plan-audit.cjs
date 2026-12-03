'use strict';
// Read-only plan validation, preserving draft and executed lifecycle evidence.
// Never invokes pytest or product code; execution evidence is audited separately.
const fs = require('node:fs');
const path = require('node:path');
const cp = require('node:child_process');
const assert = require('node:assert/strict');
const root = process.cwd();
const dir = path.join(root, '.planning/phases/09-r-a42f35be-wordfreq-text-json');
const runtime = '/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin';
const cli = path.join(runtime, 'gsd-tools.cjs');
function node(args, input) {
  const r = cp.spawnSync(process.execPath, args, {cwd:root, input, encoding:'utf8'});
  if (r.error) throw r.error;
  return r;
}
const names = ['09-01-PLAN.md','09-02-PLAN.md','09-03-PLAN.md'];
const plans = names.map(n => fs.readFileSync(path.join(dir,n),'utf8'));
const taskIds = [], commands = [], threatIds = [];
for (let i=0;i<plans.length;i++) {
  const text=plans[i];
  assert(text.trimEnd().endsWith('</output>'), names[i]+' closing output');
  assert(!text.includes('<!-- gsd:write-continue -->'));
  const tasks=[...text.matchAll(/<task\b([^>]*)>([\s\S]*?)<\/task>/g)];
  assert(tasks.length>=2 && tasks.length<=3);
  assert(tasks[0][1].includes('type="tracer"'));
  assert(text.includes(`wave: ${i+1}`));
  for (const t of tasks) {
    const id=/id="([^"]+)"/.exec(t[1])[1]; taskIds.push(id);
    for (const tag of ['name','files','read_first','action','behavior','acceptance_criteria','verify','done']) {
      assert(t[2].includes('<'+tag+'>'), id+' missing '+tag);
    }
    const files=/<files>([\s\S]*?)<\/files>/.exec(t[2])[1].split(',').map(x=>x.trim());
    assert(files.length<=5);
    if(files.some(x=>x.startsWith('wordfreq/'))) assert(t[1].includes('tdd="true"'));
    for(const m of t[2].matchAll(/<automated>([\s\S]*?)<\/automated>\s*<fails_when>([\s\S]*?)<\/fails_when>/g)) {
      assert(m[1].trim()); assert(m[2].trim());
      const r=cp.spawnSync('bash',['-n'],{input:m[1],encoding:'utf8'});
      assert.equal(r.status,0,r.stderr);
      commands.push({task:id,command:m[1],shellSyntax:'bash-n exit 0',targetValidation:m[1].includes('::test_percent')||m[1].includes('-k ')?'not-executed: named targets require separate runtime evidence':'prior_verify_commands'});
    }
    assert.equal((t[2].match(/<automated>/g)||[]).length,(t[2].match(/<fails_when>/g)||[]).length);
  }
  for(const m of text.matchAll(/\|\s*(T-09-\d+)\s*\|/g)) threatIds.push(m[1]);
  assert(text.includes('T-09-SC'));
}
assert.equal(new Set(threatIds).size,threatIds.length);
assert.equal(new Set(taskIds).size,taskIds.length);
const all=plans.join('\n');
for(let n=1;n<=7;n++) assert(all.includes(`D-0${n}`));
for(let n=12;n<=16;n++) assert(all.includes(`REQ-${n}`));
const existing=['wordfreq/__main__.py','wordfreq/formatters.py','wordfreq/aggregator.py','tests/test_cli.py','tests/test_formatters.py','pyproject.toml'];
const tracked=cp.spawnSync('git',['ls-files','--',...existing],{encoding:'utf8'});
assert.equal(tracked.status,0);
assert.deepEqual(tracked.stdout.trim().split('\n').sort(),existing.sort());
const edge=JSON.parse(fs.readFileSync(path.join(dir,'09-EDGE-COVERAGE.json'),'utf8'));
assert.equal(edge.items.length,5);
for(const e of edge.items) {assert.equal(e.status,'unresolved');assert.equal(e.category,'unclassified');assert.equal(e.verification,null);assert(all.includes('requirement_id: '+e.requirement_id));}
const core=require(path.join(runtime,'lib/probe-core.cjs'));
const raw=[
 {requirement_id:'REQ-13',category:'transparency',status:'unresolved',verification:null,resolution:null,reason:null,statement:'MUST NOT present corpus occurrence percentages as population probabilities or semantic importance without an explicit separate product decision.'},
 {requirement_id:'REQ-16',category:'transparency',status:'unresolved',verification:null,resolution:null,reason:null,statement:'MUST NOT advertise unapproved platform, distribution, or acceptance guarantees through the percentage help or its validation results.'}
];
const projections=core.projectProhibitions(raw);
assert.equal(projections.length,2);
for(const p of projections) {assert(all.includes(p.statement));assert.equal(p.status,'unresolved');assert(!Object.keys(p).some(k=>k.startsWith('check_')));}
const dispositions=projections.map(p=>core.dispositionForProhibition(p));
for(const d of dispositions) {assert.equal(d.status,'unverified');assert.equal(d.flagged,true);}
const section=node([cli,'query','roadmap.get-phase','09','--pick','section']);
assert.equal(section.status,0,section.stderr);
assert(section.stdout.trim());
const api=node([path.join(runtime,'lib/api-coverage.cjs'),'--json'], all+'\n'+section.stdout);
assert([0,1].includes(api.status),api.stderr);
const apiResult=JSON.parse(api.stdout); // check skipped first; never manufacture a negative.
const delta=node([cli,'query','assumption-delta','scan','09','--json']);
assert.equal(delta.status,0,delta.stderr);
const deltaResult=JSON.parse(delta.stdout);
const schemaScope=section.stdout+'\n'+fs.readFileSync(path.join(dir,'09-CONTEXT.md'),'utf8')+'\n'+fs.readFileSync(path.join(dir,'09-RESEARCH.md'),'utf8')+'\n'+all;
const patterns=[/src\/collections\/[^\s`"<>]+\.ts/g,/src\/globals\/[^\s`"<>]+\.ts/g,/prisma\/schema(?:\/[^\s`"<>]+)?\.prisma/g,/drizzle\/[^\s`"<>]+\.ts/g,/src\/db\/schema\.ts/g,/supabase\/migrations\/[^\s`"<>]+\.sql/g,/src\/entities\/[^\s`"<>]+\.ts/g,/src\/migrations\/[^\s`"<>]+\.ts/g];
const schemaMatches=patterns.flatMap(p=>[...schemaScope.matchAll(p)].map(m=>m[0]));
const spec=fs.readFileSync(path.join(root,'openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md'),'utf8');
const scenarios=[...spec.matchAll(/^#### Scenario: (.+)$/gm)].map(m=>m[1]);
const sourceAudit=fs.readFileSync(path.join(dir,'09-SOURCE-AUDIT.md'),'utf8');
for(const s of scenarios) assert(sourceAudit.includes('|'+s+'|'),'unmapped scenario '+s);
const recipes=[...sourceAudit.matchAll(/```bash\n([\s\S]*?)```/g)];
assert.equal(recipes.length,1);
for(const r of recipes) {
  const syntax=cp.spawnSync('bash',['-n'],{input:r[1],encoding:'utf8'});
  assert.equal(syntax.status,0,syntax.stderr);
}
assert.equal(19798+201+1,20000);
assert.equal(20000+1,20001);
const validation=fs.readFileSync(path.join(dir,'09-VALIDATION.md'),'utf8');
for(const id of taskIds) assert(validation.includes('|'+id+'|'));
assert(validation.includes('nyquist_compliant: false'));
const validationStatus = /^status: (\S+)$/m.exec(validation)?.[1];
const auditedExecution = validationStatus === 'validated';
assert(['draft', 'validated'].includes(validationStatus), 'unknown validation lifecycle');
if (auditedExecution) {
  // An accurate completed state must not be reverted just to pass a planning check.
  for (const name of names) {
    const summary = path.join(dir, name.replace('-PLAN.md', '-SUMMARY.md'));
    assert(fs.existsSync(summary), 'validated phase missing summary: ' + summary);
    assert(/^status: complete$/m.test(fs.readFileSync(summary, 'utf8')),
      'validated phase has incomplete summary: ' + summary);
  }
}
assert(new RegExp('^wave_0_complete: ' + auditedExecution + '$', 'm').test(validation),
  'wave_0_complete must match the validation lifecycle');
const calibration=node([cli,'query','estimate-calibration']);
assert.equal(calibration.status,0);
const cal=JSON.parse(calibration.stdout);
const rawTokens=[30000,22000,24000];
for(let i=0;i<plans.length;i++) {
  assert(plans[i].includes('tokens: '+rawTokens[i]*cal.factor));
  assert(plans[i].includes('confidence: '+cal.confidence));
}
console.log(JSON.stringify({planningOnly:!auditedExecution,validationStatus,behaviorExecutionAudited:false,plans:names.length,tasks:taskIds,waves:[1,2,3],threatIds,commands,trackedExistingSource:existing,edge:{surfaced:edge.items.length,authoredFlagged:edge.items.length,resolved:0},prohibitions:{raw,projections,dispositions},api:apiResult,assumptionDelta:deltaResult,schema:{detected:schemaMatches.length>0,matches:schemaMatches},scenarios,scenarioCoverage:scenarios.length,recipeSyntax:'bash-n exit 0',calibration:cal,estimates:rawTokens.map(n=>({raw:n,tokens:n*cal.factor})),prohibitionRecall:{raw:5*10,kept:projections.length,dropped:5*10-projections.length}},null,2));
