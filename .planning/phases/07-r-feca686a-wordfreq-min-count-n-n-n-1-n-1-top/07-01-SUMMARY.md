---
phase: 07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top
plan: "01"
subsystem: cli
status: complete
tags: [python, argparse, counter, min-count, pytest, readme]
requires:
  - phase: 06-r-6d12270f-wordfreq-2026
    provides: 既存の短語選別と除外FILE接続。未受容を保持したPhase07着手の保存済みI1許可を確認。
provides:
  - 包含境界を保つ純粋filter_countsとCLIのcount-filter-top接続
  - README英語Usage原文の安全な実行と実タブLF照合
  - 非破壊性・省略互換・既定top10・実delegate配線試験
affects: [min-count, cli-regression]
tech-stack:
  added: []
  patterns: [pure-counter-transform, single-parser, raw-readme-bytes, delegate-identity-spy]
key-files:
  created: []
  modified: [wordfreq/aggregator.py, wordfreq/__main__.py, tests/test_aggregator.py, tests/test_cli.py, README.md]
key-decisions:
  - 固定済みD-01〜D-11を維持し、新規製品判断・依存・API検証義務を追加しない。
  - 07-01-02は初回GREENのtest-only characterization。偽REDを作らない。
requirements-completed: [REQ-08, REQ-09, REQ-10, REQ-11]
coverage:
  - id: D1
    description: 純粋な包含頻度フィルタと実CLI両形式
    requirement: REQ-08
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_min_count_tracer_outputs
        status: pass
      - kind: unit
        ref: tests/test_aggregator.py#test_min_count_filter_contract
        status: pass
    human_judgment: false
  - id: D2
    description: 既定互換・選別後top・非破壊Counter受渡し
    requirement: REQ-09
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_min_count_default_compatibility
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_pipeline_wiring
        status: pass
      - kind: unit
        ref: tests/test_aggregator.py#test_min_count_filter_purity_isolation
        status: pass
    human_judgment: false
  - id: D3
    description: READMEの英語Usageと原文コマンド・期待bytesの再現
    requirement: REQ-11
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_min_count_readme_example
        status: pass
    human_judgment: false
  - id: D4
    description: help固定文言の登録。全help終端境界は07-02の検証待ち
    requirement: REQ-10
    verification: []
    human_judgment: true
    rationale: このplanはhelp全境界の合格を主張しない。07-02で自動検証する。
actuals:
  tokens: 4065.25
  tasks: 2
  commits: 3
plan_head_before: b7c9cf8e9524c89a835082db9ebc719d53241fb3
plan_head_after: 3b93732ec0221ce2b0b6e86ac74b49de53329dc8
duration: 284s
completed: "2026-12-02"
---

# Phase 07 Plan 01: 包含頻度フィルタとREADME原文再現 Summary

**新Counterを返すfilter_countsと単一parserの--min-countを接続し、実CLI両形式・README原文・非破壊配線を40追加ケースで固定した。**

## Performance

- Started: 2026-12-02T20:47:45Z
- Completed: 2026-12-02T20:52:29Z
- Tasks: 2/2
- Files modified: 5（既存fileのみ）
- actuals.tokens: 実現diffの16261文字 / 4 = 4065.25。実行トークン数ではない。
- actuals.commits: ledger baseからHEADまでgit rev-listで実測3。SUMMARY commit前の値。

## Accomplishments

- D-01/D-02/D-03/D-10: filter_countsは検証済み正閾値以上を新Counterへコピーし、入力・件数・語を保持。CLIはexcluded第二引数と短語選別を維持してcount→filter→topを接続する。
- D-04/D-05/D-07: 同一parserに通常store/type=int/default=1/metavar=Nと固定説明を登録。top下限→min_count下限→空FILE→取得の順。version先行分岐・既存formatter/sources/tokenizerは未変更。
- D-08/D-09: 日本語節・最初のsh例・「空FILEの検証後」を維持し英語Usageを追加。READMEをread_bytes/decodeで読み、原文単独行をallowlist後shlex.split/shell=Falseで実行。期待ブロックの実タブと末尾LFを無変換で比較。排他作成、既存sample時の別コピー、finally削除を実装。保護/失敗対照の追加は07-03所有。
- 省略/明示1・既定10・正規化・候補不足・空・両形式・巨大Counter・純粋性・状態分離・実delegate順/identityを追加試験で確認。

## Task Commits

| Task | Commit | 内容 |
|---|---|---|
| 07-01-01 RED | c3dc4f4 | CLI/API/READMEの真正失敗試験 |
| 07-01-01 GREEN | 77b4097 | 包含頻度フィルタ・CLI・英語Usage |
| 07-01-02 | 3b93732 | 初回GREENの境界・互換・配線characterization |

## Verification / TDD Evidence

- Tracer原文commandにJUnit出力だけを追加して実行: **4 failed in 0.35s / exit1**。未実装optionを拒否するCLIが成功oracleとのassertionで失敗（text/json2件）、APIのcallable assertionで1件、READMEのUsage存在assertionで1件。収集/fixture/import障害ではない。
- `.gsd/tdd-evidence/07-01/red.json`は未加工の実JUnit XMLとcommand/exitCode/expected/actual/target/semanticAssessmentを保存。公式`check tdd-red-evidence`は **RED_EVIDENCE_OK / target_test_failed / junit / tests4 fail4 / report_errors=[]**。選択API testが予定assertionで失敗したことを目視確認後だけGREENへ進んだ。
- RED commit c3dc4f4はGREEN 77b4097の祖先。不要なrefactor commitなし。
- Tracer原文command: **4 passed in 0.29s**。GREEN commit後、拡張前の同command再実行も **4 passed in 0.29s**。
- 既存quick command（07-VALIDATION）: **8 passed, 504 deselected in 0.33s**。
- 07-01-02新規5 node原文command（V12）: **36 passed in 2.39s / exit0**。30秒目標内、skip/xfailなし。先行tracerですべて成立していたため初回GREEN、製品を壊してREDにしない。
- wave focused原文command `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider`: **548 passed in 25.94s / exit0**、skip/xfailなし。
- `git diff --check`: exit0。製品変更は2sourceとREADMEのみ。新規依存/導入なし。
- 全phase/full/独立verificationは未実行。本plan結果だけで後続2計画・36全シナリオ合格とは扱わない。

## Decisions Made

新しい製品判断なし。承認commit79338dfと保存済みI1による着手許可、同一sourceのPrevious Issues=Proceed anywayを適用し、既存未受容を保持した。

## Deviations from Plan

製品範囲の逸脱なし。公式use_worktrees=false / isolation=none、小計画inline threshold=3に従い逐次inlineで実行。保存済みI1 notesとPLANの境界に従いSTATE/ROADMAP/要件Pending/既存UATは自動更新していない。進捗はこのSUMMARYと07-EXECUTION-GATEに残す。

## Issues Encountered

実績diffの文字数算出用の`python3 -c`を含む複合read-only commandがsingle-query approval guardで実行前に拒否された。設定を変えず、`git diff ... | wc -m`とshell整数計算へ置換して実測16261文字/4065.25を得た。製品試験の失敗ではなく解消済みの実行制約である。mode=interactiveの公式execute-plan `issues_review_gate`はこの非None記録の提示とacknowledgmentを要求するため、その地点で停止する。承認を自作しない。

## Unresolved Handoff / Next Phase Readiness

- 07-01の全2task完了。07-02/03は未実行。初期plan-indexでnot-readyだった計画を未確認でdispatchしない。再開時はsafe-resumeとfresh plan-indexから確認する。
- 本SUMMARYのrequirements-completedは公式テンプレートに従うPLAN宣言のコピーであり、REQUIREMENTSのPending変更・phase受入ではない。
- E-07-01〜04はunclassified/unresolved、verification/resolution/reason=nullのまま。分類確認を機能試験で代替しない。Nyquist draft/false/falseを維持。
- Phase06六件pending、A1、E-06/P-06、Phase04/05 human_neededは未受容のまま。新OS/Python/配布保証を追加しない。
- human_neededは本phaseでは未判定。独立検証・phase.complete・次phase/工程・push/PR/mergeは実行していない。

## User Setup Required

外部サービス設定なし。上記issues_review_gateの確認待ちだけ。

## Self-Check: PASSED

5変更file存在、3 task commitは現作業枝HEADから到達可能、git diff --check exit0。4+36の新規ケースとfocused548件の実行結果を確認。Known Stubsなし。既存の未追跡/キャッシュ差分は当担当のcommitに混入させていない。
