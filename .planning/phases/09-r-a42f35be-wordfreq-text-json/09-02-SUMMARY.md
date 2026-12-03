---
phase: 09-r-a42f35be-wordfreq-text-json
plan: "02"
subsystem: cli
tags: [python, argparse, percentage, tdd, help]
requires:
  - phase: 09-01
    provides: 全Counter分母の割合出力とpercent限定の省略候補制限
provides:
  - percent厳密名と旧alias・version・filename文脈の回帰証拠
  - 入力不要で分母・精度・両形式・百分率単位を説明する静的help
affects: [09-03]
actuals:
  tokens: 3264
  diff_chars: 13056
  tasks: 2
  commits: 3
plan_head_before: 20fbf79357ef0ae0690ccdc091291d1b869b8ce3
plan_head_after: dbb2d31dbdc449ad4f40e5925e23c2bea7138ba8
tech-stack:
  added: []
  patterns: [static-argparse-help, target-scoped-io-guards]
key-files:
  created: []
  modified: [wordfreq/__main__.py, tests/test_cli.py]
key-decisions:
  - 既に成立するprefix拒否は初回GREENのtest-only characterizationとし偽REDを作らない。
  - help説明不足だけを真正REDとして保存・機械判定後に静的文言を追加する。
patterns-established:
  - helpだけANSI・折返しを正規化し、旧bytes・診断本文は厳密比較する。
requirements-completed: [REQ-12, REQ-15, REQ-16]
coverage:
  - id: D1
    description: percentの真prefix・値付き拒否と既存引数診断の取得前終端
    verification:
      - {kind: integration, ref: "tests/test_cli.py#test_percent_argument_tracer", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_arguments", status: pass}
    human_judgment: false
  - id: D2
    description: 旧alias・version先行・終端後filename・単一parserを保持
    verification:
      - {kind: integration, ref: "tests/test_cli.py#test_percent_aliases_and_context", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_parser_contract", status: pass}
    human_judgment: false
  - id: D3
    description: filenameなしの静的百分率helpと標準help解析順
    verification:
      - {kind: integration, ref: "tests/test_cli.py#test_percent_help", status: pass}
    human_judgment: false
duration: 469.562696s
completed: "2026-12-03"
status: complete
---

# Phase 09 Plan 02: 厳密名・旧文脈と安全な静的help Summary

**既存percent拒否経路をtest-onlyで固定し、全出現回数分母・小数2桁・text/json・単一%を静的helpへ追加した。**

## Performance

- Started: 2026-12-03T21:11:57Z
- Measured completion: 2026-12-03T21:19:46.562696Z（SUMMARY作成前の測定）
- Tasks: 2/2。製品・試験変更は指定2ファイルのみ。
- Actual tokens: committed product/test diffの13,056文字÷4 = 3,264。harness token数ではない。SUMMARY自身は測定対象外。
- Commits: 最初のtask commit前にgit-dirの`gsd-plan-head-before-09-02`へ元HEADを保存済み。before/afterはfrontmatter記載、`git rev-list --count before..after`実測3。SUMMARY commitを含めない。

## Start Gate / Preserved Acceptance

`.argonauts-line/framework-answers.json`を自分で読み、09-RESEARCHの公式開始質問・選択肢と照合した。

- question/source.question: 「Phase07のhuman_neededを維持したままPhase09の実装着手を明示許可しますか。それともPhase07の受容/記録整合まで実装を停止しますか。」
- options/source.options: `1) 未受容を残して明示着手許可`、`2) 受容/記録整合まで停止`
- choice=`1`、answer/source_answer=`未受容を残して明示着手許可`
- notes原文: 「前のフェーズの人が確かめる項目は、その PR のマージの時に依頼者が見た。この依頼を止める理由にしない。」

これは開始許可だけであり人間受容ではない。Phase07保存`human_needed`と現在のstale記録差分、旧UAT、A1/OQ-4、既存edge/prohibition/Pendingを保持する。E-09-01/E-09-05はunclassified/unresolved、verification/resolution/reason=null。P-09-02はdescriptor-less unresolved/unverified/flaggedのまま。P-09-01を含む既存未受容も変更しない。requirements-completedはPLAN必須配列の転記であり要求全体の受容宣言ではない。STATE/ROADMAP/REQUIREMENTSは親の単一管理対象として無変更。

## Accomplishments

- 6真prefixと各`=1`/`=value`、完全形への値付き指定、filename欠落/余剰、独立数値、top/min-count/format/exclude不正と既存優先診断を実CLIと実mainのtarget I/O guardで確認。
- 旧top/format/min-count/短語aliasと完全なexclude FILEは成功、`--ex`は従来どおり曖昧拒否。flag前後/反復、最初の`--`以後の特殊filename、exclude等号値と欠落扱いを区別。完全一致versionは不正形やhelpに先行し、parser/取得/pipeline未到達。通常経路はbuild一回/parse一回、allow_abbrev=True、percent既定False/完全形True。
- helpへ承認済み英語文言を登録。`%%`は表示で単一`%`となり、filenameなしの両必須経路、-h、help後の不正引数、`--per --help`の標準到達順を保持。先行する`--top abc --help`は従来の変換エラー。COLUMNS40/120、入力/除外/版取得/下流未到達を確認。

## Task Commits

1. Task 09-02-01 test-only: `c03277938787361814d60bbd4300d17dad6a051b` — test(09-02): preserve exact percent arguments and legacy parser contexts
2. Task 09-02-02 RED: `34a32952fb9de2f688746aaaa6341d130f5158f2` — test(09-02): add failing percentage help contract
3. Task 09-02-02 GREEN: `dbb2d31dbdc449ad4f40e5925e23c2bea7138ba8` — feat(09-02): document safe percentage help and preserve terminal contexts

GREEN commitにはhelpの明示flag照合と、versionのprefix等号value対照・無指定JSON固定bytes照合の補強も含む。parser挙動の本番変更は不要で、静的help以外の本番変更なし。refactor不要。

## Files Created/Modified

- `wordfreq/__main__.py`: percent actionの静的helpのみ。
- `tests/test_cli.py`: tracer2、arguments74、aliases/context92、parser2、help16の計186収集ケース。version行列には各ケース内部の前後・help併用subcaseもあり、それをpytest件数へ加算しない。
- このSUMMARY。
- ignored `.gsd/tdd-evidence/09-02/`: 実JUnit、未加工consoleを含むRED JSON、採取/測定補助script。新製品/試験moduleや依存は追加しない。

## TDD Gate Compliance / Actual Runs

共通prefix `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、suffix `-q -p no:cacheprovider`。全GREENはexit0、skip/xfail=0。短周期群は実測30秒未満。

|順序・named対象|実結果|
|---|---|
|tracer単独初回|2 passed in 0.38s — 初回GREEN characterization|
|tracer拡張前再実行|2 passed in 0.36s|
|arguments + aliases/context + parser初回|168 passed in 17.23s — 初回GREEN characterization|
|task1 commit後tracer|2 passed in 0.37s|
|help RED初回、JUnit付き|exit1、14 failed, 2 passed in 1.54s|
|help RED証拠採取再実行、JUnit付き|exit1、14 failed, 2 passed in 1.58s|
|help本番追加後初回|16 passed in 0.94s|
|tracer + arguments + aliases/context + parser|170 passed in 17.61s|
|最終5 named nodes（186件）|186 passed in 22.69s|
|既存09-01 oracle/出力群を含むpercent集約|334 passed, 759 deselected in 28.26s|

最終5 named nodesは`test_percent_help`、`test_percent_argument_tracer`、`test_percent_arguments`、`test_percent_aliases_and_context`、`test_percent_parser_contract`。収集だけの独立再確認も各2/74/92/2/16件、exit0（0.19/0.19/0.19/0.20/0.20秒）。percent集約コマンドは`tests/test_formatters.py tests/test_cli.py -k percent`であり、09-01の編集前oracle34件と割合出力・純粋formatter群を含む。

### REDの意味と機械判定

- targetFile=`tests/test_cli.py`、targetTest=`test_percent_help[args0-0-40]`。
- expected: helpがpercentage (%)・all counted word occurrences・2 decimal places・text and jsonを説明する。
- actual: 実CLIとguarded mainがともにexit0/空stderrで終わった後、説明全文の包含assertion（tests/test_cli.py:50）が失敗。既存helpには`--percent`名だけがあり説明がない。
- 14失敗すべてが説明不足、2成功は先行top変換エラー対照。収集・import・fixture障害ではない。
- `.gsd/tdd-evidence/09-02/red.json`にcommand/exitCode/未加工JUnit全文/target/expected/actual/semanticAssessment/未加工console/実時刻を保存。
- 公式`check tdd-red-evidence .gsd/tdd-evidence/09-02/red.json --raw`実結果: `passed=true, block=false, verdict=RED_EVIDENCE_OK, reason=target_test_failed, tests=16, pass=2, fail=14, format=junit, report_errors=[]`。
- 意味検査・機械判定後にRED commitを作り、その祖先の後にGREEN commitを作成した。prefixの既存GREENをREDと偽称せず、挙動を壊す変更も作らなかった。

## Isolated Focused Regression

09-SOURCE-AUDITのmktemp/tar手順で、HEAD archiveでなく現在bytesをfresh copyへ複製した。作業rootで全test_cliを実行していない。

- ROOT: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/plugin-data/agent-plugin-argonauts-55aeafc7/line/r-a42f35be/work`
- COPY/実行cwd: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch/09-regression-LAE2Bi`
- PYTHONPATH解除、PYTHONDONTWRITEBYTECODE=1、copy内TMPDIRとpytest basetemp指定。
- 原文focused: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider`
- 実結果: **1092 passed in 69.71s、exit0、skip/xfail=0**。
- 元rootの対象pathのbinary diff＋untracked込みstatusがbefore/afterで完全一致し、`ROOT_UNCHANGED_PASS`。
- full/distributionは09-03の範囲なので実行しない。新依存・install・配布保証追加なし。

## Decisions Made

確定D-01/D-05/D-06/D-07、AD-103を維持。新製品判断なし。静的helpのliteral %を%%登録する標準argparseの規則を使用し、新しいargv走査/別parser/aliasは作らない。

## Deviations from Plan

製品・試験scope逸脱なし。STATE/ROADMAP/REQUIREMENTS更新は親へ委譲する明示契約を優先して行わない。task1初回GREENとtask2真正REDはPLANに明記された分岐どおり。checkpointなし。

## Issues Encountered

- scratchへのRED採取補助scriptのwriteはexecute-phase scope guardに拒否された。許可範囲のignored evidence dirへ保存し、実pytest/JUnitで採取した。証拠の捏造や設定変更なし。
- `node -e`のdiff計算はcommand guardに拒否された。evidence dirの測定scriptで同じ実git diffの文字数/ledger/祖先を算出した。
- 完了前verification-before-completion skill読込はscope guardに拒否。既読の公式executor self-checkと実試験・公式evaluation-scopeで確認した。

## User Setup Required

None — 新しいサービス・設定・導入なし。

## Next Phase Readiness

09-02だけ2/2 tasks完了。09-03、phase検証、phase完了、kanban lifecycle、push/PR/mergeは実行しない。全要求受容は主張せず、未受容は親へ引き継ぐ。

## Self-Check: PASSED

- ledger before/afterとcommits=3を独立読取・git実行で照合、3commit全て現在HEADの祖先。
- 公式evaluation-scope 09-02はresolved/source=plan-subjects、3commitを返した。実diff対象はtests/test_cli.pyとwordfreq/__main__.pyだけ。
- 最終named186、percent334、fresh隔離focused1092件GREEN。新stub/TODO/FIXME・新security surface・依存追加なし。git diff --check成功。
- schema driftはblock=false/drift_detected=false、codebase driftはskipped=true/reason=no-structure-md。
- 承認済み要求/仕様/設計/PLAN、STATE/ROADMAP/REQUIREMENTS無変更。既存config/cache/.argonauts-line/_bmad-output dirtyはstageせず保持。
- SUMMARYはこのfileへ保存済み。この後metadata SDK commitを行い、intentional skipならforce-addしない。
