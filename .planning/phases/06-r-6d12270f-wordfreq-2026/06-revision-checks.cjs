'use strict';
// Planning-only evidence: exact automated bodies are inert stdin to bash -n.
// Never invoke pytest, imports from product/tests, build, install, or network.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {spawnSync} = require('node:child_process');
const base = '.planning/phases/06-r-6d12270f-wordfreq-2026';
const missing = {
  '06-01-01': ['test_short_tracer_outputs'],
  '06-01-02': ['test_short_filter_contract', 'test_short_filter_lazy_once', 'test_short_filter_purity_and_isolation', 'test_short_option_and_top_contract'],
  '06-02-01': ['test_short_unicode_json_tracer', 'test_short_unicode_numeric_matrix'],
  '06-02-02': ['test_short_output_bytes_matrix'],
  '06-03-01': ['test_short_input_failure_tracer', 'test_short_argument_and_input_matrix'],
  '06-03-02': ['test_short_help_and_alias_contract', 'test_short_version_compatibility'],
};
const sources = ['tests/test_cli.py', 'tests/test_aggregator.py'].map(p => fs.readFileSync(p, 'utf8')).join('\n');
const results = [];
for (const number of ['01', '02', '03']) {
  const text = fs.readFileSync(`${base}/06-${number}-PLAN.md`, 'utf8');
  for (const [, id, body] of text.matchAll(/<task\b[^>]*id="([^"]+)"[^>]*>([\s\S]*?)<\/task>/g)) {
    const verify = body.match(/<verify>([\s\S]*?)<\/verify>/)[1];
    const command = verify.match(/<automated>([\s\S]*?)<\/automated>/)[1];
    assert(command.trim().length > 0);
    const run = spawnSync('bash', ['-n'], {input: command + '\n', encoding: 'utf8'});
    assert.equal(run.status, 0, `${id}: ${run.stderr}`);
    for (const symbol of missing[id]) assert(!sources.includes(`def ${symbol}(`), `${symbol} unexpectedly exists`);
    if (process.argv.includes('--check-records')) {
      assert(verify.includes('[VALIDATED: bash -n (exact automated body on stdin; shell layer only) exit 0]'));
      assert(verify.includes(`[UNVALIDATABLE: target tests created by task ${id} W0:`));
      for (const symbol of missing[id]) assert(verify.includes(symbol));
      assert(verify.indexOf('[VALIDATED:') > verify.indexOf('</fails_when>'));
      assert(text.includes('06-VALIDATION.md「全回帰の副作用・供給網前提」'));
      const sc = text.split('\n').find(line => line.startsWith('| T-06-SC |'));
      for (const token of ['既存配布回帰', 'SUS', 'blocking-human']) assert(sc.includes(token));
    }
    results.push({task:id, command, validator:'bash -n via stdin', exit:run.status, stdout:run.stdout, stderr:run.stderr, targetTestsAbsent:missing[id]});
  }
}
assert.equal(results.length, 6);
console.log(JSON.stringify({results, counts:{commands:results.length, shellValidated:results.length, futureTargetsAbsent:Object.values(missing).flat().length}, productTestsExecuted:false, buildInstallNetworkExecuted:false}, null, 2));
