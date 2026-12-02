'use strict';
// Planning-artifact validation only; does not execute product code or pytest.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const base = '.planning/phases/06-r-6d12270f-wordfreq-2026';
const audit = fs.readFileSync(`${base}/06-SOURCE-AUDIT.md`, 'utf8');
const validation = fs.readFileSync(`${base}/06-VALIDATION.md`, 'utf8');
const spec = fs.readFileSync('openspec/changes/r-6d12270f/specs/short-word-filter/spec.md', 'utf8');
const scenarios = [...spec.matchAll(/^#### Scenario: (.+)$/gm)].map(m => m[1]);
assert(scenarios.length > 0);
for (const scenario of scenarios) assert(audit.includes(`| ${scenario} |`), `Missing scenario: ${scenario}`);
const tracked = new Set(execFileSync('git', ['ls-files', 'wordfreq', 'tests', 'pyproject.toml'], {encoding:'utf8'}).trim().split('\n'));
const threatIds = [];
const taskIds = [];
const symbols = new Set();
const results = [];
const gsd = '/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/gsd-tools.cjs';
for (const n of ['01','02','03']) {
  const path = `${base}/06-${n}-PLAN.md`;
  const text = fs.readFileSync(path, 'utf8');
  assert(text.trimEnd().endsWith('</output>'));
  assert(!text.includes('<!-- gsd:write-continue -->'));
  const front = JSON.parse(execFileSync('node', [gsd, 'query', 'frontmatter.validate', path, '--schema', 'plan'], {encoding:'utf8'}));
  const structure = JSON.parse(execFileSync('node', [gsd, 'query', 'verify.plan-structure', path], {encoding:'utf8'}));
  assert(front.valid && structure.valid);
  assert(text.includes('requirements: [REQ-06, REQ-07]'));
  assert.equal(Number(text.match(/^wave: (\d+)$/m)[1]), Number(n));
  const tasks = [...text.matchAll(/<task\b([^>]*)>([\s\S]*?)<\/task>/g)];
  assert.equal(tasks.length, 2);
  assert(tasks[0][1].includes('type="tracer"'));
  for (const [,attrs,body] of tasks) {
    const id = attrs.match(/id="([^"]+)"/)[1];
    taskIds.push(id);
    assert(validation.includes(`| ${id} |`));
    assert(audit.includes(`| ${id} |`));
    for (const tag of ['name','files','read_first','action','acceptance_criteria','verify','done']) assert(body.includes(`<${tag}>`), `${id}: ${tag}`);
    assert(/<automated>[\s\S]*?<\/automated>\s*<fails_when>[\s\S]*?<\/fails_when>/.test(body));
    assert(!body.match(/<action>[\s\S]*?```/));
    for (const file of body.match(/<files>([\s\S]*?)<\/files>/)[1].split(',').map(s=>s.trim())) assert(tracked.has(file), `Untracked target ${file}`);
  }
  for (const m of text.matchAll(/^\| (T-06-\d+) \|/gm)) threatIds.push(m[1]);
  for (const m of text.matchAll(/\btest_short_[a-z_]+\b/g)) symbols.add(m[0]);
  results.push({path, valid: structure.valid, tasks: structure.task_count, warnings: structure.warnings, ending: text.trimEnd().split('\n').slice(-3)});
}
assert.equal(new Set(taskIds).size, taskIds.length);
assert.equal(new Set(threatIds).size, threatIds.length);
for (const sym of symbols) assert(!fs.readFileSync('tests/test_cli.py','utf8').includes(`def ${sym}(`) && !fs.readFileSync('tests/test_aggregator.py','utf8').includes(`def ${sym}(`), `${sym} incorrectly labelled new`);
for (const field of ['status: draft', 'nyquist_compliant: false', 'wave_0_complete: false']) assert(validation.includes(field));
for (const d of ['D-01','D-02','D-03','D-04','D-05','D-06','D-07','D-08','D-09']) assert(audit.includes(`| ${d} |`));
console.log(JSON.stringify({plans:results, counts:{plans:results.length,tasks:taskIds.length,waves:results.length,scenarios:scenarios.length,newTestSymbols:symbols.size,uniqueThreatIds:threatIds.length}, taskIds, threatIds, productTestsExecuted:false, conclusion:'planning artifact checks passed; one-way warning is settled D-07 exception'},null,2));
