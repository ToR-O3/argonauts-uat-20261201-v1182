---
phase: 09-r-a42f35be-wordfreq-text-json
plan: "03"
subsystem: testing
tags: [python, percentage, characterization, regression, distribution]
requires:
  - phase: 09-01
    provides: 割合出力と本番編集前の固定bytes oracle
  - phase: 09-02
    provides: 厳密引数・旧文脈と安全な静的help
provides:
  - 不正UTF-8 tracer先行の役割別取得失敗・全stderr互換証拠
  - 同一mainの割合有無・形式・除外切替と非破壊の回帰証拠
  - 全21scenarioの正収集とdistribution込み隔離全回帰の実測

affects: [independent-checker, independent-verifier]
actuals:
  tokens: 3186.25
  diff_chars: 12745
  tasks: 2
  commits: 2
plan_head_before: c28bbd2e7011d4972bf68c4dcbc21000c9745080
plan_head_after: 6325a714ac951aff64893a3da94e37b7d6884267
tech-stack:
  added: []
  patterns: [real-source-delegation, permission-evidence-separation, isolated-current-bytes-regression]
key-files:
  created: []
  modified: [tests/test_cli.py]
key-decisions:
  - 既存実装に対する初回GREENのtest-only characterizationとし偽REDを作らない。
  - 実chmod拒否と対象openへの注入を別ケース・別証拠として記録する。
  - STATE/ROADMAP/REQUIREMENTSは親の単一管理に残し未受容を変更しない。
patterns-established:
  - 同じパス・localeの割合あり/なしを全stderr bytesで比較する。
requirements-completed: [REQ-12, REQ-13, REQ-14, REQ-15, REQ-16]
coverage:
  - id: D1
    description: 入力exit1・除外exit2、診断bytes一致、取得順と失敗後下流未到達
    verification:
      - {kind: integration, ref: "tests/test_cli.py#test_percent_input_failure_tracer", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_failures", status: pass}
    human_judgment: false
  - id: D2
    description: 編集前oracle不変と連続mainの状態非漏洩・非破壊
    verification:
      - {kind: integration, ref: "tests/test_cli.py#test_percent_consecutive_main", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_omitted_bytes", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_omitted_failures", status: pass}
    human_judgment: false
  - id: D3
    description: 全21scenarioの対応node正収集と隔離focused/full
    verification:
      - {kind: other, ref: ".gsd/tdd-evidence/09-03/scenario-map.json", status: pass}
      - {kind: integration, ref: "isolated python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider", status: pass}
      - {kind: integration, ref: "isolated python3 -m pytest -q -p no:cacheprovider", status: pass}
    human_judgment: false
duration: 604s
completed: "2026-12-03"
status: complete
---

# Phase 09 Plan 03: 取得失敗・旧互換・連続mainと隔離全回帰 Summary

**割合付き取得失敗と連続mainを追加24ケースで固定し、旧oracleを変えず全21scenarioの対応収集とdistribution込み1,425件の隔離回帰を確認した。**

## Performance / Measured Ledger

- Started: 2026-12-03T21:24:13Z。最終検証時点: 2026-12-03T21:34:17Z。差分604秒（SUMMARY作成・commit時間を除く）。
- Tasks: 2/2。製品変更0、変更試験fileは`tests/test_cli.py`だけ。追加はtracer2・失敗行列20・連続main2。
- 最初のtask commit前にgit-dirの`gsd-plan-head-before-09-03`へ元HEADをwrite toolで保存済み。ledger base/測定HEADはfrontmatter記載。
- `git rev-list --count before..after`実測2。SUMMARY自身のcommitはこの測定から除外。
- `git diff before after -- tests/test_cli.py`の実Unicode文字数12,745 / 4 = **3186.25 estimateTokens**。harness token数でなく、SUMMARY/evidence scriptは測定対象外。

## Start Gate / Preserved Acceptance

`.argonauts-line/framework-answers.json`を直接読み、09-RESEARCH原質問・optionsと照合した。

- question/source.question: 「Phase07のhuman_neededを維持したままPhase09の実装着手を明示許可しますか。それともPhase07の受容/記録整合まで実装を停止しますか。」
- options/source.options: `1) 未受容を残して明示着手許可`、`2) 受容/記録整合まで停止`。
- choice=`1`、answer/source_answer=`未受容を残して明示着手許可`。
- notes: 「前のフェーズの人が確かめる項目は、その PR のマージの時に依頼者が見た。この依頼を止める理由にしない。」

これは開始許可であって受容ではない。Phase07保存human_neededと現在stale記録差分、旧UAT、A1/OQ-4、E-09-01〜05全5件のunclassified/unresolved/null、P-09-01/02のdescriptor-less unresolved/unverified/flagged、既存要件Pendingを維持。frontmatterのrequirements-completedはPLAN必須配列の転記だけであり、要求全体の受容宣言ではない。STATE/ROADMAP/REQUIREMENTSは無変更。

## Accomplishments / Task Commits

1. **09-03-01** — `e76bf93dec9668173b276836a5638a6fd51a9fa4` (`test`): UTF-8 tracerだけを先に追加・実行・再実行してから、両role×両形式×5原因の行列へ拡張。実sourceへdelegateし、除外→入力の取得順、本文失敗1/除外失敗2、同パス・同localeの全stderr一致、空stdout、診断1行、tracebackなし、token/count/filter/top/formatter未到達を検査。除外directoryは`not a regular file`を維持。
2. **09-03-02** — `6325a714ac951aff64893a3da94e37b7d6884267` (`test`): 同じimport済みmainを各case6回実行。最初の3回は同じapple3/banana2/cherry1で有効top1→無指定既定top→有効min-count2。text/jsonを交互にし、開始形式も2通り。後半3回で短語/FILEの有無・内容を切替え、分母5/6と未指定旧出力を独立固定oracleで検査。各呼出しの実subprocessとも一致。Counter・filter結果・pairs・除外集合の24個の参照/snapshotを保持し、後続呼出し後も全て不変。

## TDD Gate Compliance / Execution Order

`TDD_APPLICABLE=false`。全新ケースは初回GREENのtest-only characterization。真正RED=0、偽RED=0、製品変更0。製品不一致はなく、所有planへの修正依頼・blocking checkpointは発生しなかった。

共通prefix `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、suffix `-q -p no:cacheprovider`。以下は実出力、全てexit0・skip0・xfail0。

|順序・対象|実結果|
|---|---|
|不正UTF-8 tracerのみ初回|2 passed in 0.40s|
|行列追加前のtracer再GREEN|2 passed in 0.39s|
|失敗行列の初回|20 passed in 2.05s|
|Task1 commit後feedback gate、tracer＋行列|22 passed in 2.20s|
|Task2 automated原文、omitted両node＋consecutive_main|36 passed in 2.43s|
|全percent集約、`tests/test_formatters.py tests/test_cli.py -k percent`|358 passed, 759 deselected in 30.36s|

percent集約は短周期checkでなく集約回帰。短周期named全群は下表どおり各30秒未満で、ケース削減なし。

### 実権限と注入の証拠分離

- `permission-real`: input/exclude×text/jsonの**4件**。chmod(0)後に実`open('rb')`がPermissionErrorになることを試験内で実測してから、子CLIとmainを割合有無の両方で実行。finallyで元modeへ復元。4件ともpass、bypass skip=0。
- `permission-injected`: 別の**4件**。指定inputの`sources.open`または指定excludeの`sources.os.open`だけにPermissionErrorを注入。子processとmain双方で対象境界への到達が`[role]`一回であることをassert。注入を実OS権限の証拠には数えない。
- 全role/原因で本文/除外bytesを比較し、missing/directoryの形態も保持。旧omitted failure oracle内の実権限2件と注入2件も無変更で再成功。

## Old Oracle Integrity

09-01-SUMMARYの本番編集前raw観測（16成功・18失敗）を読み、既存`PERCENT_OMITTED_CASES` / `PERCENT_OMITTED_FAILURES`と両omitted testを再生成・緩和せず再利用した。

- 保存元HEAD `c28bbd2e7011d4972bf68c4dcbc21000c9745080`と現在の4定義についてASTで位置を取得し、元source segmentの文字列自体を完全一致比較: `OLD_ORACLES_TEXT_UNCHANGED_PASS`。
- 16成功はstdout全bytes、18失敗は既存の全InputError stderr／引数原因本文を保持。help以外の正規化追加なし。

## Named Nodes — Positive Collection and GREEN

各行は独立`--collect-only`と独立実行。CLIは`tests/test_cli.py::`、星印は`tests/test_formatters.py::`。全行exit0、skip/xfail=0。collect stdoutの実node列を数え、実行のpassed件数と一致することをassertした。19 named nodes、計358ケース。

|node|収集件数|収集秒|GREEN件数|pytest秒|
|---|---:|---:|---:|---:|
|test_percent_aliases_and_context|92|0.22|92|17.89|
|test_percent_argument_tracer|2|0.21|2|0.42|
|test_percent_arguments|74|0.21|74|3.75|
|test_percent_composition|32|0.21|32|1.71|
|test_percent_consecutive_main|2|0.19|2|0.82|
|test_percent_denominator|24|0.22|24|1.37|
|test_percent_empty_cli|10|0.21|10|0.69|
|test_percent_empty_without_helper *|4|0.01|4|0.02|
|test_percent_failures|20|0.21|20|2.18|
|test_percent_formatter_contract *|14|0.02|14|0.03|
|test_percent_help|16|0.21|16|0.97|
|test_percent_input_failure_tracer|2|0.21|2|0.41|
|test_percent_omitted_bytes|16|0.21|16|0.95|
|test_percent_omitted_failures|18|0.20|18|1.06|
|test_percent_parser_contract|2|0.22|2|0.20|
|test_percent_pipeline_wiring|4|0.20|4|0.40|
|test_percent_rounding_cli|12|0.21|12|0.76|
|test_percent_rounding_helper *|11|0.01|11|0.02|
|test_percent_tracer_outputs|3|0.21|3|0.38|

## All 21 OpenSpec Scenarios → Collected Nodes

正本の`#### Scenario:`全21件とSOURCE-AUDIT対応表の全21行について順序・名称をプログラム照合し、対応nodeすべて正収集を確認: `SCENARIOS_21_POSITIVE_NODES_PASS`。以下のnode名は共通`test_percent_`を省略している。上表の実収集・GREENへ対応する。

|Scenario原文|named対応|
|---|---|
|両形式で有効化する|tracer_outputs|
|既定の形式で有効化する|tracer_outputs|
|既存の引数検証を維持する|arguments|
|値付きの割合フラグを拒否する|arguments|
|新しいフラグの短縮形を拒否する|argument_tracer / arguments / aliases_and_context|
|割合付きでも入力失敗を維持する|input_failure_tracer / failures|
|上位選択で分母を縮めない|denominator / pipeline_wiring|
|丸めのちょうど半分|rounding_cli / rounding_helper|
|二進浮動小数点で誤差が生じる半分の境界|rounding_cli / rounding_helper|
|丸め後の合計を補正しない|rounding_cli / formatter_contract|
|微小な正の割合|rounding_cli / rounding_helper|
|列順と改行|rounding_cli / formatter_contract|
|選択と順序を維持する|denominator / composition|
|数値と単位|formatter_contract / rounding_cli|
|整数となる百分率の数値比較|rounding_cli / formatter_contract|
|対象と順序を維持する|composition / formatter_contract|
|空または語のないファイル|empty_cli / empty_without_helper|
|未指定の回帰比較|omitted_bytes / consecutive_main|
|既存の失敗の回帰比較|omitted_failures|
|入力なしでhelpを確認する|help|
|百分率記号を含むhelpが正常に表示される|help|

SM-101は有効化/両形式割合/helpの実追加試験、SM-102は編集前oracle/連続mainの互換回帰として上記の機能証拠あり。これをedge分類・禁止事項・人間受容の解消には読み替えない。

## Distribution Approval Match / Isolated Regression

Task2開始前に04-04-SUMMARY・04-VALIDATIONと現`tests/test_version_distribution.py` / `pyproject.toml`を読んで照合した。

- 原応答: **「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」**。
- 現定義は同じ`setuptools>=61` / `setuptools.build_meta`。fixtureは既存uvによる隔離wheel build、`--default-index https://pypi.org/simple`・`--no-config --no-cache`。導入は作成したローカルwheelだけを`--no-deps --no-index --target`で隔離siteへ入れる同用途。
- clean_environmentはPIP_/UV_/PYTHON系の取得元overrideを除き、`UV_PYTHON_DOWNLOADS=never`。別package/別取得元/用途拡張なし。setuptools **SUS / unknown-downloads**を維持。新規install・代替package導入・永続環境導入・外部同名wordfreq取得・公開なし。
- TMPDIRは指定scratch配下・書込可能、mktemp実在を前確認。fresh copyを実際に作成し、HEAD archiveでなく`git ls-files -z ... | tar --null -T - -cf - | tar -xf - -C "$COPY"`で現作業bytesをコピー。未commitだったTask2追加もcopy内bytes一致を確認。

ROOT: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/plugin-data/agent-plugin-argonauts-55aeafc7/line/r-a42f35be/work`

COPY・実行cwd: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch/09-regression-47hyeru5`

コピー内でPYTHONPATHを解除、PYTHONDONTWRITEBYTECODE=1、TMPDIR=`$COPY/tmp`、PYTEST_ADDOPTS=`--basetemp=$COPY/tmp/pytest`。各runner timeout600秒、tool timeout600秒。作業rootから全test_cli/fullを走らせていない。

|対象・原文command（共通prefix/suffixは上記）|実結果|wall秒|exit|skip/xfail|
|---|---|---:|---:|---|
|distribution `tests/test_version_distribution.py --collect-only`|77 tests collected in 0.04s|0.350406|0|0/0|
|focused `tests/test_aggregator.py tests/test_cli.py`|1116 passed in 73.73s|74.044143|0|0/0|
|full（追加selectorなし）|1425 passed in 84.64s|84.967484|0|0/0|

fullはdistribution77件と実build/installを除外せず成功。長時間回帰を30秒未満と称しない。

元rootの**全binary diffと全untracked込みporcelain**を隔離実行の前後で比較し完全一致: `ROOT_UNCHANGED_PASS`。sample/build/bytecode/cacheをcopy-backしていない。既存config/research caches/.argonauts-line/_bmad-output dirtyを保持しstageしていない。隔離copyは証拠用に残した。

## Files Created/Modified

- 追跡変更: `tests/test_cli.py`のみ（257追加行、旧試験/定数変更なし）。
- 本SUMMARY。
- ignored evidence: `.gsd/tdd-evidence/09-03/run.py`、`named-runs.json`、`scenario-map.json`、`regression-runs.json`、`isolation.json`。測定scriptは製品/試験module・frameworkではなく、task成果の追跡commitには含めない。

## Deviations from Plan / Issues Encountered

製品・試験scope逸脱なし、checkpointなし。STATE/ROADMAP/REQUIREMENTS更新は親の単一管理という明示委譲に従い実行しない。

- 初回patch2回は同名decoratorの非一意matchで拒否、fileは無変更。固有function文脈を指定して適用した。
- 子processの文字列を簡素化する編集途中の余剰括弧をsyntax lintが検出。試験実行前に除去し、全群初回GREEN。これは製品不一致の真正REDではない。
- verification-before-completion skill追加読込はexecute-phase scope guardに拒否された。既読公式executorのself-checkと実pytest、公式evaluation-scope、元root差分照合で検証した。scopeやhooksを緩めていない。
- 新stub/TODO/FIXME・新security surfaceなし。既存skip分岐は権限迂回時の未確認を正しく表すため保持、今回到達0。

## User Setup Required / Handoff Boundary

新しいサービス・設定なし。09-03だけ2/2 tasks完了。独立checker/verifier・人間受容は親へ引き継ぐ。次phase・phase検証・phase完了・公開・kanban操作・push/PR/mergeを実行していない。

## Self-Check: PASSED

- 両task commitは現在branchのHEAD祖先。公式evaluation-scope 09-03はresolved/source=plan-subjects、対象2commitを返した。
- `git diff --name-only c28bbd2..HEAD`は`tests/test_cli.py`だけ。製品/試験working-tree diffなし、git diff --check成功。削除0。
- 全21scenarioの対応nodeに正収集、named358・percent集約358・隔離focused1116・隔離full1425の実GREEN。skip/xfail0、未実行verifyなし。
- ledgerを最初のtask commit前に保存しbefore/after/commits/diff_charsを実測。旧oracle4定義の文字列一致、ROOT_UNCHANGEDを確認。
- SUMMARYは本fileへwrite toolで保存し、この直後にmetadata SDK commitへ渡す。intentional skipならforce-addしない。
