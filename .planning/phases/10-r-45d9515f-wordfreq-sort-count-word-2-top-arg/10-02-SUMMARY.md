---
phase: 10-r-45d9515f-wordfreq-sort-count-word-2-top-arg
plan: "02"
subsystem: cli
tags: [python, argparse, help, input-error, tdd]
status: complete
requires:
  - phase: 10-01
    provides: 単一sort choices/storeとtop後order接続
provides:
  - 入力不要の静的sort helpと全意味の実CLI照合
  - 引数左右優先・反復・省略名・取得失敗・version先行の回帰試験
affects: [10-03]
tech-stack:
  added: []
  patterns: [実subprocessと終端spyの一致, 実InputErrorと下流非到達の同時検証]
key-files:
  created: [.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-02-SUMMARY.md]
  modified: [wordfreq/__main__.py, tests/test_cli.py]
key-decisions:
  - sort helpだけを本番変更し、既存choices/store・version preparseを維持。
  - 境界拡張は初回GREENのtest-only characterizationとし、偽REDを作らない。
patterns-established:
  - 本物の取得例外をwrapperで観測し、例外差替えなしでInputError causeと下流非到達を検証。
requirements-covered: [REQ-17, REQ-18, REQ-19, REQ-20]
requirements-completed: []
actuals:
  tokens: 4286
  tasks: 2
  commits: 3
plan_head_before: 2fbd027e6c4a3e7cc3d007a46a31a1536c672bed
plan_head_after: 85cab3c36c29d44b0849c36e07474a3124661bd0
coverage:
  - id: D1
    description: ファイルなしhelpがcount既定・両mode・top後適用を示し入力を取得しない
    requirement: REQ-20
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_sort_help_tracer
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_sort_help_order
        status: pass
    human_judgment: false
  - id: D2
    description: sortのchoices・左右優先・反復・省略名と既存取得失敗/versionを保持
    requirement: REQ-17
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_sort_argument_contract
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_sort_parser_contract
        status: pass
      - kind: e2e
        ref: tests/test_cli.py#test_sort_input_failures
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_sort_exclusion_failures
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_sort_version_precedence
        status: pass
      - kind: e2e
        ref: tests/test_cli.py#test_sort_version_after_separator_is_filename
        status: pass
    human_judgment: false
  - id: D3
    description: help説明の文意の人間受容
    requirement: REQ-20
    verification: []
    human_judgment: true
    rationale: 自動phrase assertionは人間受容ではない。E-10-04分類と案内文意は未受容のまま保持する。
duration: 672s
completed: 2026-12-04
---

# Phase 10 Plan 02: sort helpと引数・取得境界 Summary

**既存のsort登録に静的説明を加え、help/引数での無取得、左右優先、取得失敗、先行versionを実CLIと同じmainで固定した。**

## Performance

- Started: 2026-12-04T00:08:33Z
- Measured completion: 2026-12-04T00:19:45.170157Z
- Duration: 672秒（actuals採取時点）。Tasks: 2/2。製品・試験変更: 2ファイル。
- actuals.tokensは実現したwordfreq/tests差分17,142文字のchars/4切上げ4,286。harness token数ではない。
- git-dir/gsd-plan-head-before-10-02からbaseを再読しbase..HEADの3コミットを実測。afterはSUMMARY直前task HEAD。SUMMARYコミット自体はこの測定に含めない。

## Accomplishments

- helpへ `default: count`、`count: descending count then ascending word`、`word: lexicographic order`、`applied after top selection` を追加。40/120列の折返しだけ空白正規化して照合し、exit0・空stderr・ANSIなしを確認。
- `_min_count_terminal_main`へorder_words禁止を追加。FileSource/ExclusionFileSource read、対象path stat/open、tokenizer/aggregator/order/formatter、通常helpでのresolve_versionに非到達。
- 四つの指定群を全parameter IDで収集。invalid/WORD/Word/w/空/欠落、top0/負数×両mode、型/choicesの左右優先、後続有効値で先行不正を救済しないこと、最後の有効値と--soの固定text/JSON bytesを確認。
- 本物の不存在/不正UTF-8×省略/count/word×両形式でexit1・空stdout・省略時と同一stderr。実InputError causeを観測し、order/formatterを含む下流に非到達。除外失敗exit2・入力より先の失敗、version先行と--後filename文脈も維持。

## Task Commits

1. 10-02-01 RED: `52331470d10343873188805feccb7731e193cfcd` — failing help tracerと終端order禁止。
2. 10-02-01 GREEN: `fb066cb5c2b97e0bce9d969b2532bb9df1092abd` — 同じsort登録の静的help説明。
3. 10-02-02: `85cab3c36c29d44b0849c36e07474a3124661bd0` — 初回GREENの境界characterization。

REFACTOR不要。個別pathだけstage、各commit前supplied-root pin・指定branch・非protected確認、hook迂回なし。各commitの削除検査は空、HEAD祖先存在を確認。

## TDD Evidence / Verification

全機能runはPYTHONDONTWRITEBYTECODE=1、NO_COLOR=1、PYTHONIOENCODING=utf-8、FORCE_COLOR未設定。新subprocess群はos.environ.copy由来の明示envも渡す。

| 実行command / 対象 | 実結果 |
|---|---|
| PLAN task1 `python3 -m pytest tests/test_cli.py::test_sort_help_tracer --collect-only -q -p no:cacheprovider` | 2 collected / 0.58s |
| 同対象run + `--junitxml=.gsd/tdd-evidence/10-02/red.xml` | 真正RED 2 failed / 0.92s、exit1、report_fresh=True |
| `node GSD_TOOLS check tdd-red-evidence .gsd/tdd-evidence/10-02/red.json --raw` | RED_EVIDENCE_OK、target_test_failed、junit、2 tests/2 failures、report_errors=[] |
| PLAN task1 run `python3 -m pytest tests/test_cli.py::test_sort_help_tracer -q -p no:cacheprovider` | GREEN 2 passed / 0.99s |
| task1後quick（下記） | 84 passed / 1.26s |
| tracer commit後のPLAN collect/run再実行 | 2 collected / 0.46s、2 passed / 0.76s、end-of-phase gate通過 |
| PLAN task2四群のcollect-only | 71 collected / 0.56s、四群と全指定parameter IDあり |
| PLAN task2四群のrun | 初回GREEN 71 passed / 7.66s |
| 追加exclusion/version/separator三群 | 初回GREEN 7 passed / 0.90s |
| PLAN既存 `tests/test_cli.py::test_percent_argument_tracer` | 2 passed / 0.45s |
| task2後quick | 84 passed / 0.71s |
| wave2 FRESH-FULL（最新隔離snapshot） | 1861 passed / 118.18s、exit0、skip0、xfail0 |
| 最終task1 collect-only | 2 collected / 0.34s |
| 最終全新群＋percent_argument_tracer | 82 passed / 5.25s |

各pytestは `-q -p no:cacheprovider`。四群は `test_sort_argument_contract test_sort_parser_contract test_sort_help_order test_sort_input_failures` の完全node selectorを使用。追加三群は `test_sort_exclusion_failures test_sort_version_precedence test_sort_version_after_separator_is_filename`。quickは `tests/test_aggregator.py tests/test_formatters.py tests/test_cli.py::test_percent_tracer_outputs tests/test_cli.py::test_min_count_tracer_outputs tests/test_cli.py::test_sort_tracer_outputs`。

RED semantic assessment: `test_sort_help_tracer[40]` と `[120]` が実CLIとin-process main/終端spyを実行し、終了0・空stderr・無取得を確認後、必要説明 `default: count` がstdoutにないという予定assertionだけで失敗した。collection/import/syntax/fixture障害なし。未改変JUnit、consoleOutput、command、exitCode、expected/actual、report freshness時刻、semanticAssessmentはignored `.gsd/tdd-evidence/10-02/red.json` に保存。機械分類後に意味を確認してからRED commit→本番help変更→同じ試験GREEN commitとした。

Task2は10-01とtask1で既に成立していた契約を試験で固定し、初回GREENを正直にcharacterizationとして記録。偽REDや製品の意図的破壊なし。

### Scenario / acceptance mapping

- spec9-17: 明示再現環境、helpのANSIなし、独立bytes。
- spec69-71: top0/負数×count/word×両形式、入力取得より前にexit2。
- spec87-111: 全invalid/欠落、sortとtop下限、不存在入力、先行top型/format choices、逆順sort先行をargument群で固定。
- spec113-121: 実InputError行列12ケース、path/原因/空stdout/exit1/同stderrと新段非到達。
- spec123-139: count→word/word→count/同値反復、有効後続で不正先行を救済しない、--soの完全形bytes一致、値w拒否。
- spec141-161: filenameなしhelp/-h、helpとinvalidの左右順、--sort --helpの値欠落、40/120列と非取得。
- AD-102: 単一StoreAction、choices/count default、通常nargs/type、allow_abbrev=True、mainのparse_args一回。
- 互換追加: min-count下限/top先行、除外失敗exit2と入力先行禁止、完全一致versionの前後両argvとparser非到達、--以降の--versionファイル、percent厳密名の既存oracle。

### Snapshot freshness / regression

SOURCE-AUDIT wave2の最新mktemp/copy/diff/cmp/pytest本体を実行。snapshotは `.planning/tmp/phase10-wave2-SXeJno/`。wordfreq/tests/pyproject.toml/README.md/.gitignoreを最新treeからcopyし、directory二つのdiff -qr、README/pyproject/.gitignoreのcmp成功後だけsnapshot内fullを実行。研究baseline/既存copyは再利用せず、root fullも実行していない。git status前後の増分は所有snapshot一つだけ、既存status行の消失なし。実command・全出力・前後statusはignored `full.json` に保存。

## Files Created/Modified

- `wordfreq/__main__.py`: 既存sort登録のhelpのみ。scan/parse回数/filename/version/percent処理は無変更。
- `tests/test_cli.py`: 新8群、固定bytes helper、既存終端helperのorder禁止。
- 本SUMMARY。証拠とcapture/full/actuals補助はignored `.gsd/tdd-evidence/10-02/` 内のみ。
- aggregator/tokenizer/sources/formatters/pyproject/READMEのbase..HEAD差分は空。

## Decisions Made

新たな製品/設計判断なし。D-06〜09/11/12、AD-102/103をそのまま適用。

## Deviations from Plan

**[Rule 3 - 実行環境制約] snapshot cleanup保留。** 前executorでSOURCE-AUDITのEXIT trap内rm -rfが安全制約により拒否済みというdispatchを尊重。再帰削除を再試行・迂回せず、trapを省いた同じ新規snapshot/copy/compare/fullを実施した。snapshotは上記pathに保持し、承認済PLAN/SOURCE-AUDIT自体は無変更。試験scope/oracleは削減していない。

## Issues Encountered

- cleanupのみ保留。旧wave1 snapshotも触らない。
- verification-before-completion skillの追加loadはパート制約で拒否された。制約を迂回せず、必須GSDの実行・self-check・公式verify-summaryで検証する。
- packages導入なし。high未解決脅威、新network/auth/schema/file-access surfaceなし。T-10-04（無取得）、T-10-05（choices/左右優先）、T-10-06（InputError診断）、T-10-SC（依存非追加）を上記自動試験/差分で照合。ASVS全体認証を主張しない。

## Remaining Flags / Next Plan Readiness

- requirements-completedはdispatchの受容禁止に従い空。REQ-17〜20の自動試験対象化は要求の人間受容/完了更新ではない。
- E-10-04を含むE-10-01〜05のunclassified/unresolved/null、およびP-10-01/02のdescriptorless unresolved/flagged-unverifiedを保持。自動backstop解消なし。
- helpの文意の人間受容はpending。旧human_needed/UAT/OQと既存dirty/untracked資産を変更しない。
- STATE/ROADMAP/REQUIREMENTS同期とKanbanは親だけが所有。本実行は10-02で停止。READMEは10-03の担当で未変更。phase完了/人間受容/公開承認/push/PR/mergeなし。

## Known Stubs

なし。静的helpは完成し、追加試験もskip/xfailなし。製品TODO/FIXME/placeholder検索0件。

## User Setup Required

新規依存・外部サービス設定なし。残存snapshot削除だけは承認方針に従う。

## Self-Check: PASSED

指定2変更ファイルの存在、3 taskコミットのHEAD祖先存在、公式evaluation-scopeの3コミット解決、各PLAN collect/run、quick、最新隔離full成功を確認。意図しないtracked削除なし、git diff --check成功。completeはこのplanの2task実行完了だけを意味し、phase完了や人間受容ではない。
