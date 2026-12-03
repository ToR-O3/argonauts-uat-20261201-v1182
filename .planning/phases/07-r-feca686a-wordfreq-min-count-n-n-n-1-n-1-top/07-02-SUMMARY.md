---
phase: 07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top
plan: "02"
subsystem: testing
status: complete
tags: [python, argparse, min-count, pytest, terminal-guards]
requires:
  - phase: 07-01
    provides: 純粋filter_countsと同一parserのmin_count接続。保存済みI1で解消済み実行制限のacknowledgment確認済み。
provides:
  - 不正引数の診断唯一性・優先順と取得前終端
  - 標準整数文法・4prefix・反復・子4300桁制限・単一parseの試験
  - help到達順・説明正規化・完全一致version先行終端の試験
affects: [07-03, min-count, cli-regression]
tech-stack:
  added: []
  patterns: [real-subprocess-bytes, target-only-io-guards, real-parser-delegation]
key-files:
  created: []
  modified: [tests/test_cli.py]
key-decisions:
  - 既存07-01の製品動作をtest-only characterizationで固定し、偽REDや不要なfeat/fixを作らない。
  - STATE/ROADMAP/REQUIREMENTS Pending/既存UATは保存済み回答notesに従い維持する。
requirements-completed: [REQ-08, REQ-09, REQ-10]
coverage:
  - id: D1
    description: 引数拒否・診断唯一性・変換と下限の優先順・取得前終端
    requirement: REQ-08
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_min_count_argument_tracer
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_invalid_arguments
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_argument_precedence
        status: pass
    human_judgment: false
  - id: D2
    description: 数値文法・prefix・反復・runtime上限・通常storeと単一parse
    requirement: REQ-08
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_min_count_numeric_forms
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_abbreviations
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_repeated_arguments
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_huge_decimal
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_parser_contract
        status: pass
    human_judgment: false
  - id: D3
    description: help説明と到達順・version先行終端
    requirement: REQ-10
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_min_count_help_contract
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_version_compatibility
        status: pass
    human_judgment: false
actuals:
  tokens: 3901.00
  tasks: 3
  commits: 3
plan_head_before: 8336cbd99bf3dfe74209cabd43b53b6ed820f1d7
plan_head_after: 2c9eaef4312672b976b4426bba08e031e8e8b027
duration: 359s
completed: "2026-12-03"
---

# Phase 07 Plan 02: 引数・help・version終端 Summary

**標準整数解析・優先順・help/version非到達性を89追加ケースで固定し、製品変更なしでfocused637件が合格した。**

## Performance

- Started: 2026-12-03T01:43:24Z
- Tasks: 3/3
- Files modified: 1
- Diff: 295追加行。実現diff15604文字/4=3901.00（実行トークン数ではない）。
- actuals.commits: baseからHEADまでgit rev-listで実測3。SUMMARY commitを含まない。

## Accomplishments

- 07-02-01: 不存在+0の単独tracerを両形式で先に実行・再実行。無効10形と優先7形を両形式で展開し、最後のerror行と唯一性、空stdout、終了2、対象stat/os.open/text open・両source・filter_countsを含む下流未到達を観測。既存空FILEとの優先対照も追加。
- 07-02-02: 前後空白/+2/全角２/Arabic-Indic٢/1_0、4prefixと旧--to/--fo、反復2→3/0→2/abc→2/2→0を固定。実子env PYTHONINTMAXSTRDIGITS=4300のprobeを確認後、5000桁をmin-count/topへ渡してtimeout10で拒否を確認。通常store/type=int/default1/metavarN/allow_abbrevを検査し、実parserへdelegateしてmainのparse1回を確認。
- 07-02-03: 入力なし長短help・変換前後・0後helpをCOLUMNS40/120で照合。UTF-8 decode→ANSI除去→空白正規化を明示し、語の途中へANSIを入れた対照で順序を確認。完全一致versionを不正閾値/欠落/help/取得/旧選択肢の前後で確認し、parser/source/filter未到達。最初の--以後と非完全形--v/--version=xyzは通常解析のまま。

## Task Commits

| Task | Commit | 内容 |
|---|---|---|
| 07-02-01 | be74e7d | tracerと全拒否/優先境界（test-only） |
| 07-02-02 | 5f087b8 | 数値文法・反復・runtime制限（test-only） |
| 07-02-03 | 2c9eaef | help/version終端（test-only） |

## Files Created/Modified / Artifact Map

- tests/test_cli.py: PLAN宣言の10新test node（argument_tracer、invalid_arguments、argument_precedence、numeric_forms、abbreviations、repeated_arguments、huge_decimal、parser_contract、help_contract、version_compatibility、全てtest_min_count_接頭辞）を作成。
- 同fileに内部helper `_min_count_terminal_main` を追加。上記terminal testから使用する対象限定guardであり、新製品API・新file・新frameworkではない。helperのversion=Trueはbuild_parser禁止、通常はresolve_version禁止。locale探索は許容。
- 承認済みPLAN・要求・仕様・設計は変更せず、この実現artifact mapで追加helperとの対応を記録する。

## Verification / TDD Evidence

- V3単独: **2 passed in 0.29s**、行列作成前の再実行 **2 passed in 0.25s**。
- V4初回: **14 failed, 20 passed in 2.85s**。全失敗は試験側の診断prefix期待から`argument `が欠落したassertion。実CLIとmainの出力一致、終了2、空stdoutは先に合格していた。製品挙動の欠陥でも真正REDでもない。試験期待のみ補正し再実行 **34 passed in 2.25s**。
- V5: **31 passed in 2.37s**（初回GREEN）。子4300上限probeは実試験内assertで検証。製品側制限を変更しない。
- V6: **22 passed in 5.10s**（初回GREEN）。
- V2 focused原文command: **637 passed in 57.18s / exit0**。skip/xfailなし。先行548から89追加。全phase fullの代替としない。
- Quick原文command: task1 **8 passed, 576 deselected in 0.47s**、task2 **8 passed, 607 deselected in 0.45s**、task3 **8 passed, 629 deselected in 0.49s**。
- git diff --check exit0。task対象フィードバックは全て30秒以内。focused57.18秒は30秒以内とは主張しない。
- 既存07-01で動作が成立することを現物とtracerで確認。task2/3は初回GREEN、task1の期待記述ミスを製品REDに数えない。製品変更・feat/fix・不要refactorなし。

## Decisions Made

新しい製品判断なし。保存済みI1の着手許可、Previous Issues=Proceed anyway、07-01の解消済み実行制限acknowledgmentを適用。既存未受容は保持する。

## Deviations from Plan

- use_worktrees=false/isolation=none、inline_plan_threshold=3に従い逐次inlineで実行。
- 保存済み回答notesに従いSTATE/ROADMAP/REQUIREMENTSと既存UATは更新しない。進捗はSUMMARYと07-EXECUTION-GATEへ記録。
- plan commit ledgerを最初のcommit前に書くべきところ、task1 commit直後になった。事前toolで記録したHEAD8336cbdとgit rev-parse HEAD^の一致を確認し、そのbaseをledgerへ保存。値・commit数は実測であり0や推定値へ置換しない。

## Issues Encountered

V4の試験期待で標準argparseの`argument `prefixを落とし14件失敗した。試験だけ修正して34件再実行・focused637件が合格。これは07-01で承認された「解消済み実行制限」と異なる試験オラクル修正であり、保存済みacknowledgmentを流用しない。上記ledger記録タイミングの逸脱も開示する。製品コードは変更していない。公式execute-plan issues_review_gateはmode=interactiveで非None issuesの提示とacknowledgmentを求めるため、ここで確認待ちとする。

## User Setup Required

外部サービス設定なし。issues_review_gateの確認応答のみ。

## Next Phase Readiness / Unresolved Handoff

- 07-02の全3task完了・SUMMARY commit。07-03は今回の初期plan-indexでready=false（07-02未完了）のため実行していない。確認応答後、fresh plan-indexから再開する。
- requirements-completedはテンプレート規定でPLAN配列をコピーしただけで、要件Pending・phase受容を変更しない。
- E-07-01〜04のunclassified/unresolved/null、Nyquist draft/false/false、Phase06六件pending/A1/E-06/P-06、Phase04/05 human_neededを保持。
- 全phase full・post-wave build/test・独立phase gates/verifier・human_needed判定は未実行。issues_review_gateを先に解決する。phase.complete・次phase/工程・push/PR/mergeは実行しない。

## Self-Check: PASSED

変更file存在、3 task commitは現作業枝HEADの祖先。全新89ケースを含むfocused637件合格、git diff --check exit0。stub検索0件。新しい製品脅威面・依存なし。開始時の未追跡/研究cache差分はcommitに含めていない。
