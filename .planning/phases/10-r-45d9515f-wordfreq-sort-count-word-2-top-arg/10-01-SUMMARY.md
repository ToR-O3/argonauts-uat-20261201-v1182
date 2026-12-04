---
phase: 10-r-45d9515f-wordfreq-sort-count-word-2-top-arg
plan: "01"
subsystem: cli
tags: [python, argparse, sorting, unicode, tdd]
status: complete
requires:
  - phase: 09
    provides: 全Counter分母とkeyword-only totalを持つ既存formatter
provides:
  - 選択済みpairsを非破壊で並べるorder_wordsと共通CLI接続
  - 省略bytes互換、Unicode/top選択、割合・除外合成の自動試験
affects: [10-02, 10-03]
tech-stack:
  added: []
  patterns: [top選択と表示順の分離, 純粋段と単一CLI合成]
key-files:
  created: [.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-01-SUMMARY.md]
  modified: [wordfreq/aggregator.py, wordfreq/__main__.py, tests/test_aggregator.py, tests/test_cli.py]
key-decisions:
  - 既定countは再sortせずlistコピー、wordだけ単語キーsortedとする承認済みD-04を適用。
  - 拡張群の初回GREENはcharacterizationとして記録し、偽REDを作らない。
requirements-covered: [REQ-17, REQ-18, REQ-19]
requirements-completed: []
actuals:
  tokens: 5859
  tasks: 2
  commits: 3
plan_head_before: b6934bf8f7fb2d820f7ffdc289b59dd4a665253d
plan_head_after: 783e050e057b2ef864e3020f46a6274c224f9747
coverage:
  - id: D1
    description: count順コピーとUnicode単語順の新list・非破壊API
    requirement: REQ-18
    verification:
      - kind: unit
        ref: tests/test_aggregator.py#test_order_words_contract
        status: pass
      - kind: unit
        ref: tests/test_aggregator.py#test_order_words_purity_isolation
        status: pass
    human_judgment: false
  - id: D2
    description: 従来上位選択後に一回orderし両形式・割合・除外の値を保つ
    requirement: REQ-19
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_sort_tracer_outputs
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_sort_composition
        status: pass
      - kind: e2e
        ref: tests/test_cli.py#test_sort_selection_unicode
        status: pass
    human_judgment: false
  - id: D3
    description: sort省略時の編集前bytes互換
    requirement: REQ-17
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_sort_omitted_bytes
        status: pass
    human_judgment: false
duration: 852s
completed: 2026-12-04
---

# Phase 10 Plan 01: 上位選択後の並び順と非破壊契約 Summary

**既存top選択を維持し、その後の共通経路でcountの新listコピー／wordのUnicode単語順を一度だけ適用した。**

## Performance

- Started: 2026-12-03T23:49:48Z
- Measured completion: 2026-12-04T00:04:00.294713Z
- Duration: 852秒（actuals採取時点）
- Tasks: 2/2、製品・試験変更4ファイル。
- actuals.tokensは実現したwordfreq/testsのgit diff 23,433文字を4で割り切上げた5,859。harness token数ではない。
- git-dir/gsd-plan-head-before-10-01からbaseを再読し、base..HEADの3コミットを実測。上記after SHAはSUMMARY作成直前のtask HEADであり、後続SUMMARYコミットはこの測定に含めない。

## Accomplishments

- aggregator.order_wordsのcount/word両modeを完成。空・単一・未整列・重複pairs・Unicode・巨大整数で新list、multiset保存、返却後変更の非波及、連続呼出し、I/O禁止を確認。
- CLIの単一parserへ通常storeのchoices/count defaultを追加。filter_counts→top_words→order_words→共通formatter、全Counter分母、percent限定keyword、version先行・percent限定prefix処理を維持。
- text/JSONの独立bytes oracleと旧3 wiring spyを拡張。上位選択入力と表示順の期待値を分離し、top元snapshot、order一回・mode・別list、formatter同一identityを確認。

## Task Commits

1. 10-01-01 RED: `0dd2730a2433e97ddbc5907a70be8a7d632ae430` — failing tracer/APIと本番編集前bytes oracle。
2. 10-01-01 GREEN: `598543e5273ed2e9310ce06e8b47f3469b03f1e8` — 両mode実装と共通CLI接続、旧2 spy更新。
3. 10-01-02: `783e050e057b2ef864e3020f46a6274c224f9747` — test-only characterizationと旧spyの省略/count/word拡張。

REFACTORは不要で実施せず。各コミット前にsupplied-root pinと指定branchを確認し、個別pathのみstage、hook迂回なし。全3コミットの祖先存在と意図しない削除なしを確認。

## TDD Evidence / Verification

全runはPYTHONDONTWRITEBYTECODE=1、NO_COLOR=1、PYTHONIOENCODING=utf-8、FORCE_COLOR未設定。新実CLI群はos.environ.copy由来の明示envも渡す。

| 実行 | 実結果 |
|---|---|
| 本番編集前 `python3 -m pytest tests/test_cli.py::test_sort_omitted_bytes -q -p no:cacheprovider` | **16 passed / 1.39s**、初回GREEN characterization |
| task1 PLAN collect-only（contract/tracer/omitted） | **20 collected / 0.50s** |
| CLI tracer＋API contractの真正RED | **4 failed / 1.41s、exit1**、全て対象assertion、collection/import/fixture errorなし |
| JUnit証拠の実再取得 | **4 failed / 0.50s、exit1**、report freshness=True |
| `node "$GSD_TOOLS" check tdd-red-evidence .gsd/tdd-evidence/10-01/red.json --raw` | **RED_EVIDENCE_OK、target_test_failed、junit、4 tests/4 failures、report_errors=[]** |
| task1 PLAN実行（新3群＋percent wiring＋min-count composition） | **132 passed / 11.11s** |
| task1後10-VALIDATION quick | **72 passed / 0.52s** |
| tracer commit後、拡張前のPLAN collect/run再実行 | **20 collected / 0.28s、132 passed / 11.61s**、end-of-phase自動gate通過 |
| task2 PLAN collect-only（purity/unicode/composition） | **88 collected / 0.31s** |
| task2 PLAN実行（上記＋min-count wiring） | **124 passed / 13.61s**、新群は初回GREEN characterization |
| task2後10-VALIDATION quick | **82 passed / 1.62s** |
| 拡張したpercent wiring＋min-count composition | **336 passed / 45.00s** |
| wave1 FRESH-FULL（下記の最新隔離snapshot） | **1781 passed / 110.75s、exit0、skip0、xfail0** |
| 最終task1 PLAN実行（拡張済matrixを含む） | **356 passed / 68.71s** |

REDのsemantic assessment: 実CLI target `test_sort_tracer_outputs[text-3\\ty\\n4\\tz\\n]` がsubprocessを起動し、期待exit0・y:3,z:4のstdout・空stderrに対し、未実装--sortによるexit2・空stdout・unrecognized argumentsをresult tuple assertionで検出した。API側2件もgetattr後callable assertionで不在を検出し、import失敗ではない。新APIをmodule-level importせずcollection成功を先に確認した。未改変JUnit、consoleOutput、command、exitCode、expected/actual、freshness時刻とsemanticAssessmentはignored `.gsd/tdd-evidence/10-01/red.json` に保存。

### Scenario / acceptance mapping

- spec15-17: 明示環境とUTF-8/ASCIIの実bytes比較。
- spec19-27: omitted編集前literal16件、およびselectionの省略/count一致。
- spec29-45: casefold、10/2/_a/z/é、分解e+U+0301の既存抽出をselection群で照合。
- spec47-67: tracerのtop2 y,z、同数境界a,b、既定10 b〜k、過大top20をselection群で照合。
- spec69-71の引数下限専用matrixは承認済み10-02-02の担当。既存top下限試験も今回fullで回帰成功。本planから10-02の完了を宣言しない。
- spec73-85: 両形式、z z a、空/語なし×省略/count/word、JSON ASCII escape/LF。
- D-04: contract/purity＋旧3 spyとcomposition。選択元/表示listのidentityを分離。
- C-01/C-02: 非percent二列二キー、percent三列三キー、全6分母の50.00/33.33。短語/FILE除外/min-count/top合成でも語・件数・割合・元ファイル不変。

### Snapshot freshness / regression

SOURCE-AUDIT wave1 FRESH-FULLのcopy/compare/pytest本体を実行した。新規mktemp先は `.planning/tmp/phase10-wave1-LHoDIn/`。最新wordfreq/tests/pyproject.toml/README.md/.gitignoreをcopyし、両directoryのdiff -qrとREADME/pyprojectのcmpが全てexit0の後だけsnapshot内pytestを起動。研究baselineや旧tmpは再利用しない。元rootへfullを直接実行していない。実行前後git statusの既存WIP/untrackedは保持され、追加はこの所有snapshotだけ。tokenizer/formatters/pyproject/READMEのbase..HEAD差分は空、git diff --checkも成功。

## Files Created/Modified

- `wordfreq/aggregator.py`: 型注釈付きorder_words追加。top_wordsは無変更。
- `wordfreq/__main__.py`: order import、sort parser登録、top直後一回order。
- `tests/test_aggregator.py`: contract/purity/isolation。
- `tests/test_cli.py`: 4新sort群、編集前bytes、既存3 wiring拡張。
- 本SUMMARY。証拠・capture/guard/actuals補助はignored `.gsd/tdd-evidence/10-01/` 内だけ。

## Decisions Made

新しい製品/設計判断なし。承認済みD-01〜05/11/12、AD-101/103、回答C-01/C-02をそのまま適用。

## Deviations from Plan

**[Rule 3 - 実行環境制約] snapshot cleanupのみ保留。** SOURCE-AUDITの完全commandはEXIT trapの`rm -rf`がsingle-query approval制約で実行前に拒否された（この拒否callではcommit/pytestとも未実行）。承認設定の変更や削除の迂回は行わず、trapだけを省いた同じ新規snapshot/copy/cmp/fullを実行して1781件成功を得た。snapshotは未追跡のまま残し、後始末には親/人間の承認が必要。テストscope・oracle・製品動作は削減していない。SOURCE-AUDITや承認済PLANを書換えていない。

## Issues Encountered

- 上記cleanup制約。残存先 `.planning/tmp/phase10-wave1-LHoDIn/` を旧baselineと混同しない。
- actuals計算を含めたnode -e commandもsingle-query制約で実行前拒否。ignored補助scriptから標準Python/subprocess gitで実測し解決した。架空の出力で代替していない。
- 拡張した旧composition全行列は45秒、最終再実行は68.71秒で短周期30秒目標を超える。named新群124件は13.61秒、quick82件は1.62秒。長い全行列/fullと区別する。

## Remaining Flags / Next Plan Readiness

- REQ-17/18/19は実装・自動照合の対象であり、REQUIREMENTSの受容状態は変更していない。requirements-completedを空とするのはdispatchの受容禁止に従うため。
- E-10-01/02/03を含む全E-10-01〜05のunclassified/unresolved/null、P-10-01/02のdescriptorless unresolved/flagged-unverifiedを保持。自動backstopで解消しない。
- Unicodeコードポイント順は言語照合/意味的重要度ではなく、出現割合は母集団確率ではない。人間受容・公開承認・Python/OS対応保証は宣言しない。
- help文意と引数/失敗専用群は10-02、READMEは10-03に残る。本実行は10-01のみ。
- STATE/ROADMAP/REQUIREMENTS、旧human_needed/UAT/OQとpreexisting WIPは変更・便乗stageしていない。tracking同期は親の単一writerへ返す。phase.complete/phase advance/board/push/PR/mergeなし。

## Known Stubs

なし。製品変更は両mode完成実装のみ。TODO/FIXME/placeholder検索0件、新しいnetwork/auth/file-access/schema境界なし。

## User Setup Required

外部サービス設定・新規依存導入なし。

## Self-Check: PASSED

4対象ファイル存在、3コミットのHEAD祖先存在、evaluation-scopeの3コミット解決、指定collect/run/quickと最新隔離fullの実行成功を確認。未承認cleanupだけは明記して保留。SUMMARYのcompleteはこのplanの2task実行完了だけを指し、phase完了/人間受容を意味しない。
