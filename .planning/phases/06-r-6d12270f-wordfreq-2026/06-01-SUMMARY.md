---
phase: 06-r-6d12270f-wordfreq-2026
plan: "01"
subsystem: cli
status: complete
tags: [python, argparse, iterator, short-word-filter, tdd]
requires:
  - phase: 05-r-f410a419-wordfreq-exclude-file-file-1-1-file
    provides: 追跡済みFileSource・ExclusionFileSourceと二引数count_words（人間受容は別）
provides:
  - 任意の正規化後2コードポイント選別と既存FILE除外を接続した両形式CLI
  - 遅延・単一走査・値保存と未指定・反復・topの48追加試験
affects: []
actuals:
  tokens: 2452.75
  tasks: 2
  commits: 3
plan_head_before: d0d0eae488909942379a6bdb48c0ce10115cce52
plan_head_after: 032f2bfae356c6d2562f1ac35e9cd079e26cf3f1
tech-stack:
  added: []
  patterns: [pure lazy generator, CLI-only conditional composition, fixed byte tracer]
key-files:
  created:
    - .planning/phases/06-r-6d12270f-wordfreq-2026/06-01-SUMMARY.md
  modified: [wordfreq/aggregator.py, wordfreq/__main__.py, tests/test_aggregator.py, tests/test_cli.py]
key-decisions:
  - 固定len条件の純粋generatorをCLIのみで条件接続し、count_wordsのexcluded第二引数を保持する。
  - task2は初回GREENのtest-only characterizationとし、偽REDや追加製品変更をしない。
patterns-established:
  - 実CLIの固定bytes tracerをRED commitからGREEN commitへ進め、commit後再検証してから拡張する。
requirements-completed: []
requirements-addressed: [REQ-06, REQ-07]
coverage:
  - id: D1
    description: 短語選別と2026の全頻度を両形式・FILE併用で取得する
    requirement: REQ-07
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_short_tracer_outputs
        status: pass
    human_judgment: false
  - id: D2
    description: 任意・反復・top選択前選別と既定10/textを維持する
    requirement: REQ-06
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_short_option_and_top_contract
        status: pass
    human_judgment: false
  - id: D3
    description: 純粋Iteratorの固定長・値順序重複・遅延単一走査・非破壊独立性
    requirement: REQ-06
    verification:
      - kind: unit
        ref: tests/test_aggregator.py#test_short_filter_contract
        status: pass
      - kind: unit
        ref: tests/test_aggregator.py#test_short_filter_lazy_once
        status: pass
      - kind: unit
        ref: tests/test_aggregator.py#test_short_filter_purity_and_isolation
        status: pass
    human_judgment: false
duration: 476.177064s
completed: "2026-12-02"
---

# Phase 06 Plan 01: 任意の固定長選別・数字頻度・純粋Iterator Summary

**正規化済み語をlen >= 2で遅延選別するAPIと任意CLI切替を接続し、2026・catの全頻度、既存FILE除外、text/JSON、topと未指定互換を実試験で確認した。**

## Performance / Measured Actuals Ledger

- 計測開始: 2026-12-02T17:48:14Z。検証区切り: 2026-12-02T17:56:10.177064Z。476.177064秒。最初の参照読取時間は計測開始前のため含めない。
- Tasks: 2/2。製品・試験変更: 4ファイル。close-outは本SUMMARY、ROADMAP、STATEを別途扱う。
- git-dirの`gsd-plan-head-before-06-01`を最初のcommit前に保存しread-backした。base/afterはfrontmatterの完全SHA。
- 実測`git rev-list --count d0d0eae488909942379a6bdb48c0ce10115cce52..032f2bfae356c6d2562f1ac35e9cd079e26cf3f1` = **3**。task commitのみの区切りであり、後続SUMMARY/tracking commitを含めない。
- 上記base→afterの4変更ファイルに対する`git diff`のUnicode文字数は**9,811 / 4 = 2452.75 estimateTokens**。ハーネス消費ではない。SUMMARY・tracking差分はこの計測区間外。

## Accomplishments

- 新API `filter_short_words(tokens: Iterable[str]) -> Iterator[str]`。長さ条件だけを使い、入力の値・順序・重複を保持。生成時に入力走査せず、nextに必要な分だけ進む。
- 単一parserの`--exclude-short`はstore_true/default=False。CLIのみでiter_tokens→有効時filter→count_words(tokens, excluded)→top→既存formatterを合成。取得順、役割別失敗、version先行分岐、標準prefix解析を変更しない。
- 新48ケース: tracer4、直接API8、任意/反復/FILE/top/既定10/textの行列36。既存API試験は削除していない。
- SM-101/102: `a I an cat cat 7 2026 2026`から2026=2、cat=2、an=1。CATのFILE除外併用時は2026=2、an=1。両形式の固定bytes、stderr空、終了0、両入力ファイルbytes不変をassert。

## Task Commits

1. **06-01-01 RED** — `806d3fe4a80f3e7277f55e9c605307490d38ca33` — test: 実CLI両形式×FILE有無の失敗tracer。
2. **06-01-01 GREEN** — `2d5097d531e5819b7d29cd829f8ec0f249b6f7c1` — feat: 純粋選別、任意parser切替、条件配線。
3. **06-01-02 characterization** — `032f2bfae356c6d2562f1ac35e9cd079e26cf3f1` — test: Iterator直接契約とCLI行列。追加製品変更なし。

SUMMARY commitは直後にSDKで行い、その後だけROADMAP→STATEを更新する。すべて指定branch、SEQUENTIAL=true、bound root guard、protected/default branch照会、通常hooks付きでcommitし、各commitの削除検査は削除なし。

## TDD Gate Compliance / Verification

共通prefix `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、suffix `-q -p no:cacheprovider`。コマンドは計画のまま実行した。JUnitは追加の証拠用再実行でありexact実行を置換しない。

| 実行 | target / extra flags | 実結果 | exit |
|---|---|---|---|
| tracer exact RED | tests/test_cli.py::test_short_tracer_outputs | 4 failed in 0.41s | 1 |
| RED reporter rerun | 同target + --junitxml=.gsd/tdd-evidence/06-01/red.xml | 4 failed in 0.51s | 1 |
| tracer GREEN | 同target | 4 passed in 0.77s | 0 |
| task1 Quick | tests/test_aggregator.py tests/test_tokenizer.py tests/test_cli.py | 357 passed in 16.28s | 0 |
| tracer feedback（GREEN commit後、task2前） | tracer target | 4 passed in 0.48s | 0 |
| task1 commit後Quick | Quick対象3ファイル | 357 passed in 15.52s | 0 |
| task2初回 | tests/test_aggregator.py tests/test_cli.py | 377 passed in 17.78s | 0 |
| task2 commit後Quick | Quick対象3ファイル | 401 passed in 17.82s | 0 |
| 最終task1 verify | tracer target | 4 passed in 0.75s | 0 |
| 最終task2 verify | tests/test_aggregator.py tests/test_cli.py | 377 passed in 18.65s | 0 |
| 新node収集確認 | 同2ファイル + --collect-only -k 'short_filter or short_tracer or short_option' | 48/377 collected, 329 deselected in 0.14s | 0 |
| Full exact | tests | **657 passed in 32.33s** | 0 |
| Full追加JUnit | tests + --junitxml=.gsd/tdd-evidence/06-01/full.xml | **657 passed in 34.33s** | 0 |

- REDは実tracerが結果tuple assertionで失敗したもの。期待は終了0/固定頻度bytes/stderr空、実際は切替未実装による終了2/stdout空/未認識診断。pytestの収集・fixture・import・構文失敗ではない。公式`check tdd-red-evidence .gsd/tdd-evidence/06-01/red.json --raw`は **RED_EVIDENCE_OK / target_test_failed / tests4 fail4**。意味的な理由も一致する。
- task2は初回からGREEN。既存tracer実装を消費するtest-only characterizationとして記録し、偽RED・期待値弱体化・不要な製品修正なし。REFACTORは不要でcommitなし。
- ignored `.gsd/tdd-evidence/06-01/`にRED record/未改変JUnit/console、Full JUnitと計測helperを保存。git check-ignoreで確認し、新しい未追跡生成物を残さない。
- `.gsd/tdd-evidence/06-01/measure.py`は完全SHAのancestor、4ファイル実在、657 testcase・failure/error/skippedなし、新API署名・既存count_words二引数、parserのFalse/True/allow_abbrev=TrueをassertしPASS。
- `check evaluation-scope --plan 06-01 --commits-only --raw`はこのbranchの上記3commitをresolvedとして列挙。git diff --checkはexit0。新stub・未接続API・追加trust surfaceなし。新しいfile access、network、認証、schemaを製品へ導入していない。

## Supply-chain Preconditions

- Fullの前に06-VALIDATION「全回帰の副作用・供給網前提」、04-04-SUMMARY 66〜74行、04-VALIDATIONの保存済み限定承認と再利用範囲、pyprojectと現物distribution fixtureを照合した。
- 保存済み原応答は「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」。Phase06の新たな承認とはしない。**setuptools SUS / unknown-downloadsを維持**。
- 公式https://pypi.org/project/setuptools/からSource=https://github.com/pypa/setuptoolsを再照合。uv 0.12.5、Python 3.14.9、TMPDIRはactive builder profileの専用scratchであることを実測。network取得は成功した。
- Fullは既存tests/test_version_distribution.pyを除外せず、公式index/clean env/UV_PYTHON_DOWNLOADS=neverによる既存backendの隔離build、生成したローカルwheelの--target/--no-deps/--no-index installを実行した。repo本体・永続環境へのinstall、新package/用途追加、外部同名wordfreq取得、公開配布なし。全657件にskip/xfailなし。

## Files Created/Modified

- `wordfreq/aggregator.py`: 新しい固定長遅延選別。既存count_words/top_wordsは署名・動作を維持。
- `wordfreq/__main__.py`: 相対import、静的help、任意切替、excludedを保った条件合成。
- `tests/test_cli.py`: 固定bytes tracerと任意/反復/FILE/top/既定10/textの行列。
- `tests/test_aggregator.py`: 長さ・再正規化なし・遅延/単一走査・入力非破壊・独立性・限定I/O禁止spy。
- 本SUMMARY、close-out対象ROADMAP/STATE。既存dirty REQUIREMENTS.mdとstate.jsonはcommit対象外。

## Decisions Made

計画のD-01/D-03/D-04/D-06/D-07/D-08をそのまま実装。G2の限定上書きにより完全一致--exclude FILEを保持し、旧--exclude/--ex短語alias期待を復活させない。独自argv走査・alias追加・parser分離なし。

## Deviations from Plan

製品・試験範囲の逸脱なし。実行基盤・記録上の調整:

1. 共通templateのrequirements-completedへの全IDコピーとrequirements.mark-completeは、要求の意味・受容を変更しない明示指示を優先し保留。requirements-addressedへREQ-06/07を記載し、requirements-completedは空。既存requirements checkbox・Pendingを変更しない。
2. 追加verification skillのロードは工程scope guardで拒否。公式executor/workflowの検証手順と実pytest/SDK/計測helperで確認した。
3. Full JUnitと計測をまとめたinline Python -cコマンドはscript guardにより実行前に拒否。設定・scopeを変更せず、ignoredのmeasure.pyへ分離し、Full JUnitと実測を正常実行した。拒否されたコマンドの実行結果を捏造していない。

## Issues Encountered / Unresolved Handoff

- **PRD A1**: 任意選択・未指定時互換性の解釈について「仕様確定時に再確認」の来歴を保持。今回の実装/試験で追加承認済みとはしない。
- **E-06-01/02**: unclassified/unresolved、verification=nullのまま。正本behavior試験を分類済みへ読み替えない。
- **P-06-01/02**: descriptor-less、unverified/flagged=trueのまま。06-01のA1禁止事項も未検証として引継ぎ、架空check descriptorなし。
- Phase04のhuman_needed・4 pending判断、Phase05のhuman_needed・7 pending判断、旧manual-only/未分類/禁止事項flagは解除しない。Windowsの証拠をnative Windows実測へ昇格させない。
- helpの全意味/優先、Unicode・数字の全CLIシナリオ、引数失敗の新切替併用など後続planの証拠は本planだけで完了としない。独立phase検証、phase完了、次工程、公開、kanban遷移は行わない。

## User Setup Required

新たなsetup・checkpointなし。既存限定承認の範囲内で実回帰を完了した。

## Next Phase Readiness

06-01のみ2/2完了。後続planは未実行のまま停止し、進行は親へ返す。Phase06全体の受容・要求完了は主張しない。

## Self-Check: PASSED

- 4製品/試験ファイル実在、全task SHAがこのbranchのancestor、SDK evaluation-scope resolvedを実確認。
- 計測helperの署名・parser・657 testcase/skipなしassertがPASS、各task最終verifyとFull exactがPASS。
- SUMMARYはwrite toolのverifiedで保存し、直後の存在/commit自己検査を経てSDK commitする。ROADMAP/STATE更新はSUMMARY commit後だけ行う。
