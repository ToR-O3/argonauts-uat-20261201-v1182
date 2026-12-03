// Execute installed official code-review scope/depth helpers; no production writes.
const fs = require('fs');
const path = require('path');
const cp = require('child_process');
const tools = process.env.GSD_TOOLS;
const lib = path.join(path.dirname(tools), 'lib');
const {parseCodeReviewFlags} = require(path.join(lib, 'code-review-flags.cjs'));
const {resolveCodeReviewDepth} = require(path.join(lib, 'code-review-depth.cjs'));
const flags = parseCodeReviewFlags(['07']);
const dir = '.planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top';
const scope = JSON.parse(cp.execFileSync('node', [tools, 'check', 'evaluation-scope', '--phase', '07', '--raw'], {encoding:'utf8'}));
if (scope.status === 'unresolvable') throw Error('unresolvable phase scope');
// Official Tier2 extractor expects block arrays; current summaries use flow arrays.
// Tier3 fallback explicitly supports this and returns the entire five-file phase range.
const files = scope.files;
const config = JSON.parse(fs.readFileSync('.planning/config.json', 'utf8'));
const depth = resolveCodeReviewDepth({flagDepth:flags.depth, configDepth:config.workflow.code_review_depth,
  overrides:config.workflow.code_review_depth_overrides || [], files, repoRoot:process.cwd()});
if (!depth.ok) throw Error(JSON.stringify(depth));
console.log(JSON.stringify({flags, scope, depth}, null, 2));
