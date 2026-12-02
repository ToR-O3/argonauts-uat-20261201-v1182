---
phase: 06-r-6d12270f-wordfreq-2026
plan: "02"
subsystem: testing
status: complete
tags: [python, unicode, numeric, cli, characterization, strict-bytes]
requires:
  - phase: 06-01
    provides: 実CLIの任意固定長選別と既存FILE除外の接続
provides:
  - Unicode6群・数字3群を両形式で固定する実CLIの19試験
  - 通常形式・非ASCII JSON・空結果の厳密bytesを固定する10試験
affects: []
actuals:
  tokens: 1301.5
  tasks: 2
  commits: 2
plan_head_before: be8d2dc4bb270392e0e39b96f1c8ee9e5f23d445
plan_head_after: d0f38885ee46f1b228a73ffefef1dc5650858923
tech-stack:
  added: []
  patterns: [standalone GREEN tracer before matrix expansion, literal independent bytes oracles]
key-files:
  created: [.planning/phases/06-r-6d12270f-wordfreq-2026/06-02-SUMMARY.md]
  modified: [tests/test_cli.py]
key-decisions:
  - 既存経路のtest-only characterizationは初回GREENを記録し、偽REDや製品破壊をしない。
patterns-established:
  - Unicode正規化境界と数表記を固定bytesで観測し、製品formatterをoracle生成に使わない。
requirements-completed: []
requirements-addressed: [REQ-06, REQ-07]
coverage:
  - id: D1
    description: casefold後コードポイント長・抽出境界・数字の別表記と全頻度を両形式で維持
    requirement: REQ-07
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_short_unicode_json_tracer
        status: pass
      - kind: e2e
        ref: tests/test_cli.py#test_short_unicode_numeric_matrix
        status: pass
    human_judgment: false
  - id: D2
    description: 既定/明示text・JSON順序空白escape末尾LFと空結果を厳密bytesで固定
    requirement: REQ-06
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_short_output_bytes_matrix
        status: pass
    human_judgment: false
duration: 265s
completed: "2026-12-02"
---

# Phase 06 Plan 02: Unicode・数字・厳密出力 Summary

**casefoldで伸びる語、結合文字と抽出境界、Unicode数字・数断片の頻度を既存CLIで固定し、text/JSONの厳密bytes・空結果を29追加試験で確認した。製品コードは変更していない。**

## Performance / Measured Actuals Ledger

- 開始: 2026-12-02T18:02:29Z。検証区切り: 2026-12-02T18:06:54Z。265秒（close-out追跡作業は計測区間外）。Tasks 2/2、変更試験1ファイル。
- git-dir `gsd-plan-head-before-06-02`を最初のcommit前に保存。完全SHAはfrontmatter。
- `.gsd/tdd-evidence/06-02/measure.py`による実測: ledger base→task2 HEADの`git diff -- tests/test_cli.py`はUnicode文字数5,206 / 4 = **1301.5 estimateTokens**。ハーネス消費量でなく、SUMMARY/追跡差分は区間外。
- 同区間`git rev-list --count`は**2**。後続SUMMARY/tracking commitは含めない。2 task SHAとbaseのancestor、試験実在、変更対象限定をhelperでassertした。

## Accomplishments

- `test_short_unicode_json_tracer`: 実UTF-8入力U+0130とIから、i+U+0307だけをリテラルASCII escape付きJSONとして1件取得。再抽出してplain iへ変質しない。
- `test_short_unicode_numeric_matrix`: Unicode6群と数字3群×text/json=18件。ß/ﬁの展開、分解アクセント、CJK、underscore、数字表記の非統合、2026=2、混在/数断片、未指定1文字数字を固定。
- `test_short_output_bytes_matrix`: 既定text・明示text・jsonの3通常ケース、非ASCII JSON1、空/記号/全短語×両形式6の計10件。全新試験でstderr空・終了0・入力bytes不変をassert。
- D-02/03/04/08/09を維持。既存tokenizer注入API、count_words、formatter、取得・正規化、依存、READMEは変更なし。

## Task Commits

1. **06-02-01 Unicode JSON tracerと数字/Unicode行列** — `9a23894f7207e661bb8c20c3cb4542c70af775db` (test)
2. **06-02-02 厳密bytesと空結果** — `d0f38885ee46f1b228a73ffefef1dc5650858923` (test)

SUMMARYは直後にSDK commitし、その後ROADMAP→STATEを逐次更新し、別SDK metadata commitに分離する。全commitは指定branchとroot/protected-default guard、通常hooksを使用。task commitに削除なし。

## TDD Gate Compliance / Verification

初回GREENは計画どおり。06-01の実装が存在し、新試験が実subprocessの固定期待bytesを検査することを読取と実行で確認した。RED report/RED commitを捏造せず、製品破壊・不要なGREEN実装・refactorなし。TDD_MODE=false、test-onlyでbehavior-adding gateは非該当。

共通prefix `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、suffix `-q -p no:cacheprovider`。TMPDIRのみworkspace内のignored `.gsd/tdd-evidence/06-02/tmp`へ設定し、prescribed command bodyを変更せず実行した。

| 検証 | target / extra | 実出力 | exit |
|---|---|---|---|
| 先頭tracer単独（行列作成前） | tests/test_cli.py::test_short_unicode_json_tracer | 1 passed in 0.18s | 0 |
| task1初回 | tracer + test_short_unicode_numeric_matrix | 19 passed in 1.48s | 0 |
| task1 collection | 同上 --collect-only | 19 tests collected in 0.15s、9群×両形式とtracerを列挙 | 0 |
| commit後tracer feedback gate | task1対象 | 19 passed in 1.48s | 0 |
| task1 commit後Quick | tests/test_aggregator.py tests/test_tokenizer.py tests/test_cli.py | 420 passed in 22.56s | 0 |
| task2初回 | tests/test_cli.py::test_short_output_bytes_matrix tests/test_tokenizer.py | 34 passed in 0.64s | 0 |
| task2 collection | matrix --collect-only | 10 tests collected in 0.10s、全10 ID列挙 | 0 |
| task2 commit後Quick | Quick対象3ファイル | 430 passed in 24.82s | 0 |
| Full（配布群を除外しない） | tests | **686 passed in 36.76s** | 0 |
| 最終task1 verify | tracer + Unicode/数字matrix | 19 passed in 1.14s | 0 |
| 最終task2 verify | output matrix + tokenizer | 34 passed in 0.62s | 0 |

- skip/xfailなし。全686件は既存657件と追加29件。Quickは30秒目標内。
- `check evaluation-scope --plan 06-02 --commits-only --raw`: resolved、このbranchの2 task SHAを列挙。`git diff --check`: exit0。
- 新stub/TODO/FIXME、製品の追加network/auth/schema/file access surfaceなし。empty bytes oracleは意図した受入値でありstubではない。

## Supply-chain Preconditions

Full前に06-VALIDATION、04-04-SUMMARY 66〜74、04-VALIDATIONの保存済み原応答と同scope再利用、現物distribution fixtureとpyprojectを照合した。

- 人の保存済み原応答: 「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」。新たな承認を得たとはしない。**setuptools SUS / unknown-downloadsを維持**。
- 対象は既存setuptools>=61/setuptools.build_meta。公式 `https://pypi.org/simple/setuptools/`の読取り取得成功、files.pythonhosted.orgリンクを確認。uvは既存commandを利用。
- Fullは既存distribution fixtureを通常実行。clean env/UV_PYTHON_DOWNLOADS=never、公式PyPIのみ、隔離コピーのwheel build、正確な生成ローカルwheelの--target/--no-deps/--no-index install。TMPDIRはworkspace内専用ignored領域。repo本体・永続環境install、外部同名wordfreq取得、新package/用途拡大、公開配布なし。

## Files Created/Modified

- `tests/test_cli.py`: 新3 symbol、追加81行、29試験。
- 本SUMMARY、close-out追跡対象ROADMAP/STATE。計測helperとtmpはignored task artifacts。
- caller dirty REQUIREMENTS.md/state.jsonと既存untracked、.argonauts-line、承認済みPRD/spec/designはcommit対象外。

## Decisions Made

計画どおり既存GREENのtest-only拡張。production formatterやjson.loads等価でoracleを代替せず、語順・頻度・表記・空白・escape・LFを固定bytesで照合する。

## Deviations from Plan

製品・試験scopeの逸脱なし。共通templateのrequirements-completed全IDコピーとrequirements.mark-completeは明示指示を優先して保留し、requirements-addressedへREQ-06/07を保持。追加verification skillは工程scope guardに拒否されたため、scopeを広げず公式executor検証と実pytest/SDK/helperで確認した。

## Issues Encountered / Unresolved Handoff

- PRD A1の採用時再確認、E-06-01/02 unclassified/unresolved/verification=null、P-06-01/02 descriptor-less unverified/flagged=trueを維持。試験合格は受容・分類・禁止事項確認を代替しない。
- Phase04 human_needed・4 pendingとPhase05 human_needed・7 pending、Windows証拠種別の限定を維持。requirements checkbox/Pending変更なし。
- 06-03、独立phase検証、phase.complete、別workflow/次工程、kanban遷移、push/PR/mergeは実行しない。

## User Setup Required

なし。既存限定承認の範囲内で全回帰を実行し、新checkpointなし。

## Next Phase Readiness

06-02だけ2/2完了して親へ返す。06-03は未実行。Phase06全体の受容・完了は主張しない。

## Self-Check: PASSED

試験ファイル実在、2 task SHAがこのbranchのancestor、ledger実測2 commits/5,206 charsをhelperで確認。collectionの全IDと各verify/Quick/FullがPASS。SUMMARYはwrite verifiedで保存し、存在確認とSDK commitの後だけ追跡を更新する。
