---
phase: 05-r-f410a419-wordfreq-exclude-file-file-1-1-file
plan: "03"
subsystem: testing
tags: [python, exclusion, filesystem, race, diagnostics]
requires:
  - phase: 05-02
    provides: 除外行意味・純粋段・両形式の既存回帰
provides:
  - strict UTF-8/BOM/raw改行と既存FileSource不変の証拠
  - 特殊対象open禁止・差替え後read禁止・descriptor解放の独立証拠
  - 役割別診断・取得順・失敗後下流禁止の実CLIとspy証拠
affects: [exclusion-final-regression]
tech-stack:
  added: []
  patterns: [test-only characterization, bounded race child, path-scoped I/O spies]
key-files:
  created: []
  modified: [tests/test_sources.py, tests/test_cli.py]
key-decisions:
  - 既存tracerが取得・失敗契約を満たすため本体無変更のcharacterizationとし、製品REDを捏造しない
patterns-established:
  - 既知対象のopen前拒否とstat後差替えのread前拒否を別々にassertする
requirements-completed: [REQ-03]
actuals:
  tokens: 5889
  tasks: 2
  commits: 2
  plan_head_before: d92bad6f573e81a7f90e385d30b45b1fcfe136ce
  plan_head_after: a0e2c9aae6d7f3ccffd2e90f55b3fab3b2470929
coverage:
  - id: D1
    description: 先頭BOM1つだけ除去・途中/二重BOM保持・LF/CRLF/CR/LS/NELのraw戻り値
    requirement: REQ-03
    verification:
      - kind: unit
        ref: tests/test_sources.py#test_exclusion_source_bytes
        status: pass
      - kind: unit
        ref: tests/test_sources.py#test_file_source_keeps_legacy_bom_and_universal_newlines
        status: pass
    human_judgment: false
  - id: D2
    description: 通常/symlink成功、既知特殊対象open禁止、差替えread禁止とdescriptor解放
    requirement: REQ-03
    verification:
      - kind: unit
        ref: tests/test_sources.py#test_exclusion_source_special_and_race
        status: pass
      - kind: e2e
        ref: tests/test_cli.py#test_exclude_acquisition_matrix
        status: pass
    human_judgment: false
  - id: D3
    description: 除外のpath/原因付きInputError連鎖と厳密復号・実権限/注入権限拒否
    requirement: REQ-03
    verification:
      - kind: unit
        ref: tests/test_sources.py#test_exclusion_source_errors
        status: pass
    human_judgment: false
  - id: D4
    description: 引数→除外→入力順、除外2/入力1、同一不存在path対照、失敗後下流禁止
    requirement: REQ-03
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_exclude_failure_order
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_exclude_acquisition_matrix
        status: pass
    human_judgment: false
duration: 366.296s
completed: 2026-12-02
status: complete
---

# Phase 05 Plan 03: raw取得・特殊対象と役割別失敗 Summary

**既存の除外取得を本体無変更で検証し、既知FIFO/device/socketのopen禁止、差替え後のread禁止、descriptor解放、除外2/入力1と取得順を実証した。**

## Performance

- Started: 2026-12-02T14:42:37+00:00（必須読解中の記録開始）
- Completed measurement: 2026-12-02T14:48:43.296244+00:00
- Duration: 366.296s、Tasks: 2/2、変更ファイル: 2（試験のみ）
- actuals.tokensはcommitted diffの23553文字÷4切上げ5889。harness token数ではない。
- actuals.commitsはgit-dirの05-03専用ledgerのbaseからSUMMARY作成前HEADまでのgit rev-list実測2。SUMMARY/追跡commitは測定後に作る。

## Accomplishments

- raw bytesを戻り値と直接比較する10件。無/単/二重/途中BOM、LF/CRLF/単独CR/U+2028/U+0085、日本語を確認。別の既存FileSource対照1件でBOM保持とuniversal newline動作の不変を確認。
- 通常性/競合/解放19件。通常・通常symlink成功、broken link/dir/FIFO/device/socket拒否、char/block/FIFO/socketの模擬stat対照。既知特殊対象はos.openとtext openの禁止spyが0回。
- stat後の通常→FIFO/device/dir差替え3件は各3秒のbounded childで非待機read-only open、fstat後text open/read0、所有fdのcloseを確認。finally kill/wait/unlink/rmdirを実装。成功/復号/fstat/wrapper/read例外の5経路でもfd閉鎖を独立確認。
- 実CLI通常/symlink/非通常7種をtext/jsonで14件検証。失敗時は役割/path/原因・exit2・stdout空・tracebackなし。入力/除外bytes不変、失敗後input/行解釈/計数/整形未呼出しをspyで確認。
- sources失敗13件は不存在/dir/実chmod拒否/注入PermissionError(stat/open)/OSError(stat/open/read)/不正UTF-8各形の原因連鎖とbytes不変を確認。
- CLI失敗順11件は実CLIと実sourceを包む観測spyを併用。両方不存在、同一不存在path、除外なし同pathの入力1、有効除外後入力1、top0優先、成功時の除外→入力順を独立検証。top0は両取得入口と指定pathのstat/openが0回。

## Task Commits

1. **Task 1:** 05-03-01 — `05c3013b9cc14dbe66c69935dcfa95fbe8a3fde2` — test: raw acquisition and special-file safety。
2. **Task 2:** 05-03-02 — `a0e2c9aae6d7f3ccffd2e90f55b3fab3b2470929` — test: diagnostics and acquisition order。特殊対象失敗後の下流禁止spyも追加。
3. **Task 1 review correction RED:** `e048609` — CR-01: 実ファイルの未完BOM2種と両形式CLI、6 failed。
4. **Task 1 review correction GREEN:** `aa9ab70` — CR-01: 厳密UTF-8後にBOMを1つ除去、標的6 passed／全609 passed。元のactualsは初回plan実行時の実測を保持し、追補の詳細は05-REVIEW-FIX.md。

各taskを通常hookで別commit。branchはargonauts/line/r-f410a419のまま、意図しない削除なし。

## TDD Gate Compliance

- Task1の正確なverifyコマンド `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources.py::test_exclusion_source_bytes tests/test_sources.py::test_exclusion_source_special_and_race tests/test_cli.py::test_exclude_acquisition_matrix -q -p no:cacheprovider` は初回 **43 passed in 0.81s**。追加のlegacy対照を含むsources全体＋CLI取得行列は **49 passed in 0.94s**。
- Task1は05-01のstat/O_NONBLOCK/fstat/finallyとutf-8-sig/newline=""で既に成立。初回GREENを調査しtest-onlyとして固定。REDもGREEN用本体修正も捏造しない。
- Task2初回は **1 failed, 23 passed in 0.73s**。top-zeroの試験spyがgettextのlocale探索statまで禁止したことが原因。対象外stdlib I/Oの試験障害であり、製品の計画動作REDではない。RED_EVIDENCE_OKを申告しない。
- spyを指定入力/除外pathだけへ限定した後、正確なverifyコマンド `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources.py::test_exclusion_source_errors tests/test_cli.py::test_exclude_failure_order -q -p no:cacheprovider` は **24 passed in 0.62s**。有効な試験では既存実装がGREENなので本体変更なし。
- 最終両task再実行: **43 passed in 0.85s / 24 passed in 0.62s**。REFACTORは試験spyの境界修正のみ。不要な本体変更・空refactor commitなし。

## Verification / Acceptance Evidence

- 全task commit後の計画全体verify `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` → **543 passed in 22.10s**、終了0、実skip0。
- 実chmod PermissionErrorと注入PermissionErrorは別caseで実行し両方合格。FIFO/device/socket/競合の環境条件付きskip分岐は存在するが今回発動なし。skipを成功件数に含めていない。
- git diff --check終了0、AST parse成功、変更2ファイル存在、TODO/FIXME/placeholderなし。base..HEADのwordfreq/pyproject.toml差分0。
- evaluation-scope --plan 05-03 --commits-onlyはresolved、現在branchの上記2commit、unreachable=[]。両commitのHEAD祖先性を実確認。
- T-05-05は既知特殊対象のopen0＋bounded FIFO CLI、T-05-06は差替え3childのread0＋fd解放、T-05-07は診断/stream/traceback不在、T-05-08はread-only flags/実権限拒否/bytes不変で検証。T-05-SCはinstallなし。
- A1の全OS・任意攻撃者制御device・network FSに対するopen副作用ゼロ/競合排除は保証しない。通常ファイル全件メモリ使用のT-05-09は既存残留リスク。通常→別通常ファイルの同一性保証も新設しない。

## Files Created/Modified

- tests/test_sources.py: raw bytes、legacy入力対照、特殊対象・差替え・fd解放、原因連鎖。
- tests/test_cli.py: 実FS取得行列、役割別失敗・順序・下流禁止。
- このSUMMARYを作成。ignored .gsd/tdd-evidence/05-03/measure.pyは実測専用で製品成果物ではない。

## Decisions Made

確定仕様・設計を変更せず、既存GREENはtest-onlyとして拘束する。A1限界を拡張しない。

## Deviations from Plan

機能範囲の逸脱なし。既存dirty STATE/state.json/REQUIREMENTSは親と前plan所有のためstageしない。SUMMARYをSDKで即時commit後、ROADMAP/STATEの現在plan追跡だけ更新する。ROADMAPだけmetadata commitし、STATE系のdirtyを親へ引き継ぐ。

## Issues Encountered

- top0 spyの対象外gettext stat禁止を試験側で修正（上記TDD記録）。本体バグ扱いにしない。
- verification-before-completion skill読込みは工程scope guardが拒否。実pytest・diff・AST・祖先・evaluation-scopeで自己検証した。

## Remaining Human Checks / Historical Flags

Phase04のhuman_needed、4件pending UAT、人間未受容状態は変更しない。実装承認bb311407b680cba47b97bac974a30b73672045eaのHEAD祖先性を確認したがPhase04受容ではない。05-01のhelp/README文意pending、Phase05 edge3件unresolved/unclassifiedとprohibition2件flagged-unverifiedも本planでは解除しない。requirements.ready-idsはready=[]/blocked=[REQ-03]。frontmatterのID転記は共有要求の全体完了を意味せずREQUIREMENTSは変更しない。

## User Setup Required

なし。新依存・install・外部systemなし。

## Next Phase Readiness

05-03の取得境界証拠を提供。05-04、phase.complete、push/PR/merge/公開、Kanban終了は実行しない。

## Self-Check: PASSED

変更2ファイルの存在/AST、現在branchとroot、task2commitのHEAD祖先性、evaluation-scopeの現在branch2commit、全543試験、両taskの正確なverifyとlegacy対照、diff checkを実ツールで確認。goalを妨げるstubと未実行verifyなし。SUMMARYは直後にSDKでcommitする。
