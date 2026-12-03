# Phase10 research execution evidence

本セッションの実ツール出力の記録。新機能の合格・人間受容を意味しない。

## Environment / discovery
- `date --iso-8601=seconds`: `2026-12-04T07:44:52+09:00`
- `python3 --version`: `Python 3.14.9`
- `python3 -m pytest --version`: `pytest 9.2.0`
- `command -v python`: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/installs/a3f0e19b82632a3b/environments/f73320061f1f4f24a72f8c7cd927ddf8/venv/bin/python`
- `python --version`: `Python 3.14.9`
- `git branch --show-current`: `argonauts/line/r-45d9515f`
- `command -v ctx7 || true`: 出力なし。
- 存在probe `for p in HERMES.md .hermes/HERMES.md .hermes/skills .agents/skills; do test ! -e "$p" || printf 'EXISTS %s\n' "$p"; done`: 出力なし。
- `query agent-skills gsd-phase-researcher --skills-only`: 出力なし、成功。
- `graphify status`: `{"disabled":true,"message":"graphify is not enabled. Enable with: gsd-tools config-set graphify.enabled true"}`。設定変更なし。

## Proven current commands
### Quick
`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_aggregator.py tests/test_cli.py::test_percent_tracer_outputs tests/test_cli.py::test_min_count_tracer_outputs`
`37 passed in 0.52s` / exit 0

### Focused composition
`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_aggregator.py tests/test_cli.py::test_min_count_composition tests/test_cli.py::test_percent_composition tests/test_cli.py::test_percent_pipeline_wiring`
`176 passed in 11.84s` / exit 0

### Full baseline
`PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 env -u FORCE_COLOR python3 -m pytest -q -p no:cacheprovider`
`1425 passed in 84.79s (0:01:24)` / exit 0、skip/xfail表示なし。

## Direct current CLI observations
`PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 env -u FORCE_COLOR python3 -m wordfreq README.md --top 2 --percent --format json`
stdout: `[{"word": "exclude", "count": 14, "percentage": 3.08}, {"word": "apple", "count": 13, "percentage": 2.86}]` + LF

`PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 env -u FORCE_COLOR python3 -m wordfreq README.md --top 2 --exclude-short --min-count 2`
stdout: `14\texclude\n13\tapple\n`

`PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 env -u FORCE_COLOR python3 -m wordfreq README.md --sort word`
stderr末尾: `wordfreq: error: unrecognized arguments: --sort word`

`PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 env -u FORCE_COLOR python3 -m wordfreq --sort invalid --version`
stdout: `wordfreq 0.1.0` + LF
これらは同一terminal呼出しの観測で、各CLIの個別終了コードを記録していない。終了値の根拠にはソースとpytestを用いる。

## Research seam / restrictions
write_fileによる入力作成先: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch/phase10-research-plan.json`
入力予定: `{"ecosystem":"pypi","config":{"exa_search":false,"brave_search":false,"firecrawl":false,"tavily_search":false},"questions":[{"text":"Python argparse choices store default allow_abbrev help error processing","kind":"docs","library":"python","version":"3.14"},{"text":"https://docs.python.org/3.14/library/functions.html#sorted","kind":"scrape"},{"text":"https://docs.python.org/3.14/reference/expressions.html#value-comparisons","kind":"scrape"}]}`
write_file結果: `今のパートplan-phaseの定義から外れています。使う入口：gsd-plan-phase {phase} --prd {prd} --research。出す場所：.planning。この定義に従って進めてください。`
`query research-plan --input "$TMPDIR/phase10-research-plan.json"` の結果: `Error: research-plan: cannot read/parse --input file: /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch/phase10-research-plan.json`
従ってfetch plan/key/cacheは得られておらず、research-storeへの書込みは行っていない。範囲外書込みを別手段で回避せず公式URLへ直接fallbackした。
`query classify-confidence --provider webfetch`: `"confidence": "LOW"`
`query classify-confidence --provider webfetch --verified`: `"confidence": "LOW"`
`query classify-confidence --provider local --verified`: `"confidence": "LOW"`
`query classify-confidence --provider websearch --verified`: `"confidence": "MEDIUM"`
公式argparseをweb_searchで検索後、公式ページをweb_extractで照合。Context7専用ツールはこの呼出しの提供一覧に無く、ctx7も発見できなかった。専用ツール経由の取得はしていない。
追加のpython3 -cによるCLI行列probeとurllib全文取得は両方とも `BLOCKED: Command flagged as dangerous (script execution via -e/-c flag)` で未実行。迂回せず既存CLIとpytest、web_extractに切り替えた。

## Change boundary check
full suite後の `git status --short` には実行前からのplanning/argonauts文書差分とuntrackedレビュー文書が残り、wordfreq/・tests/・README.md・pyproject.tomlの差分表示はなかった。この証拠文書とRESEARCH以外の永続編集は行っていない。ブランチ変更、phase遷移、公開はしていない。
