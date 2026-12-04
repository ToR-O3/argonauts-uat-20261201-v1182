const path = require('path');
const lib = path.join(process.env.HOME, '.hermes/profiles/argonauts-uat-builder/gsd-core/bin/lib');
const { parseCodeReviewFlags } = require(path.join(lib, 'code-review-flags.cjs'));
const { resolveCodeReviewDepth } = require(path.join(lib, 'code-review-depth.cjs'));
console.log(JSON.stringify(parseCodeReviewFlags(['10'])));
const result = resolveCodeReviewDepth({ flagDepth: '', configDepth: 'standard', overrides: [], files: ['README.md', 'tests/test_aggregator.py', 'tests/test_cli.py', 'wordfreq/__main__.py', 'wordfreq/aggregator.py'], repoRoot: process.cwd() });
console.log(JSON.stringify(result));
if (!result.ok) process.exit(1);
