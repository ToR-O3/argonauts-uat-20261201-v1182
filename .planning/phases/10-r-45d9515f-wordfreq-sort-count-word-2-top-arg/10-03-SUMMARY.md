---
phase: 10-r-45d9515f-wordfreq-sort-count-word-2-top-arg
plan: "03"
subsystem: cli
status: complete
tags: [python, readme, sorting, tdd, regression]
requires:
  - phase: 10-02
    provides: sort選択と静的help・引数境界の既存実装
provides:
  - 既存日本語使い方節へのsort説明とshellなし実CLI両例照合
  - README旧全bytes保存・安全runner正負対照・連続main独立性試験
  - 最新隔離snapshotの全1900試験回帰と全spec scenario対応
affects: []
tech-stack:
  added: []
  patterns: [編集前独立literal oracle, argv許可リストと排他作成, 最新隔離全回帰]
key-files:
  created: [.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-03-SUMMARY.md]
  modified: [README.md, tests/test_cli.py]
key-decisions:
  - C-03どおり既存日本語節末尾だけへ挿入し、旧全bytesと英語Usageを保持。
  - 拡張群は初回GREENのcharacterization。偽REDや本番変更なし。
patterns-established:
  - README由来argvは独立固定形と照合してからtmp_path入力へ置換しshell=Falseで実行。
requirements-covered: [REQ-17, REQ-18, REQ-19, REQ-20, REQ-21]
requirements-completed: []
actuals:
  tokens: 4595
  tasks: 2
  commits: 3
plan_head_before: 1689744016923269643e5161e7a2c6fb82488ce9
plan_head_after: c86c160a951831ee3771b441012f91cc0b38f9e0
coverage:
  - id: D1
    description: 既存節内の両sort例が固定stdout bytes・空stderr・exit0と一致
    requirement: REQ-21
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_sort_readme_tracer
        status: pass
    human_judgment: false
  - id: D2
    description: 旧全bytes保存とrunnerのargv・既存file/link保護・自作のみcleanup
    requirement: REQ-21
    verification:
      - kind: unit
        ref: tests/test_cli.py#test_sort_readme_preservation
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_sort_readme_runner_safety
        status: pass
    human_judgment: false
  - id: D3
    description: 連続mainの状態独立性と最新隔離全回帰
    requirement: REQ-17
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_sort_consecutive_main
        status: pass
      - kind: other
        ref: 最新snapshot内 PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider
        status: pass
    human_judgment: false
  - id: D4
    description: helpとREADMEの案内文意の人間受容
    requirement: REQ-21
    verification: []
    human_judgment: true
    rationale: 自動phrase照合・実例成功は人間受容ではない。edge分類・禁止事項と既存未受容記録は保持。
duration: 626s
completed: 2026-12-04
---

# Phase 10 Plan 03: README両sort例と保存・安全回帰 Summary

**既存日本語節へcount/word・既定・top後適用を追記し、元README全bytes保存と実例・安全対照・連続mainを最新1900試験で確認した。**

## Performance

- 測定開始: 2026-12-04T00:25:56Z（初回guard時点）。完了実測: 2026-12-04T00:36:22.715091+00:00。
- Duration: 626秒、Tasks: 2/2、変更2ファイル＋本SUMMARY。
- actuals.tokens: README/tests実現diffの18,377文字をchars/4で切上げ4,595。harness token数ではない。
- git-dir/gsd-plan-head-before-10-03からbaseを再読しbase..HEADの3 taskコミットを実測。afterはSUMMARY直前task HEAD。SUMMARYコミット自体をこの測定へ含めない。

## Accomplishments

- READMEの既存「## 使い方」末尾、英語Usage直前だけに32行追記。元の見出し・本文・空行・最初の除外sh fence・英語Usage全bytesを保持。既存頻度順説明は省略/countへ適用する補足を追記。
- 固定形 `python -m wordfreq <file> --sort count/word` の各例を独立argvと照合。この環境のpythonがsys.executableと同一ファイルであることを確認し、tmp_pathのUTF-8 `z z a` へ置換してshell=Falseで実行。countは `2\tz\n1\ta\n`、wordは `1\ta\n2\tz\n`、両方空stderr・exit0。
- 保存9対照、安全runner26対照、連続main2方向を追加。後者は各方向7ケースを2周し、省略/count/word・text/JSON・percent・FILE除外/短語除外・min-count/top・空を交互に実行。sourceごとの内容、Counter/pairs/orderの別identity・全過去snapshot不変、分母kwargs・固定bytesを確認。
- 最新snapshotで全1900試験を実収集後、同じsnapshotの全suiteを実行。skip/xfail0。元repositoryのsource/tests/README/config manifestと既存statusは変わらず、増分は所有snapshotだけ。

## Task Commits

1. 10-03-01 RED: `ea5659bb808f591a1f48cfacc646b871c6ccbf89` — 編集前README独立literalと未掲載説明を検出するtracer。
2. 10-03-01 GREEN: `e40076565a35814ca01c55575139fc441d550b21` — 既存日本語節へsort説明・安全な両例を追記。
3. 10-03-02: `c86c160a951831ee3771b441012f91cc0b38f9e0` — 初回GREEN characterizationによる保存・runner・連続main。

各commit前にsupplied-root pin・指定branch・非detachedを確認。個別pathだけstage、hook迂回なし。全3件の祖先存在と意図しない削除なしを確認。REFACTOR commitは不要。

## TDD Evidence / Verification

全機能runは `PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 PYTHONIOENCODING=utf-8`、FORCE_COLOR未設定。新subprocessはos.environ.copy由来の明示env。下記のpytestはすべて `-q -p no:cacheprovider`。

| 実command / gate | 実結果 |
|---|---|
| task1 `tests/test_cli.py::test_sort_readme_tracer --collect-only` | 2 collected / 0.29s |
| README編集前literalと実README全bytes比較 | 一致（6,152 bytesの原文由来。更新後本文から生成していない） |
| tracer JUnit RED再取得 | 2 failed / 0.86s、exit1、report freshness確認 |
| `node GSD_TOOLS check tdd-red-evidence .gsd/tdd-evidence/10-03/red.json --raw` | RED_EVIDENCE_OK、target_test_failed、junit、2 tests/2 failures、report_errors=[] |
| task1 tracer＋test_readme_exclude_example | GREEN 4 passed / 1.98s |
| task1後quick | 84 passed / 2.22s |
| commit後・拡張前tracer collect/run再実行 | 2 collected / 0.85s、4 passed / 2.01s、end-of-phase gate通過 |
| task2三群 `--collect-only` | 37 collected / 0.41s |
| task2三群の初回実行 | 37 passed / 0.49s、characterization |
| 既存percent省略bytes/失敗/連続main三群 | 36 passed / 3.73s |
| task2後quick | 84 passed / 0.87s |
| 小さな試験可読性・型注釈調整後三群 | 37 passed / 0.37s |
| 最新snapshot実collection/full | 1900 collected、1900 passed / 150.72s、exit0、skip0、xfail0 |
| 最終task1 collect/run | 2 collected / 0.28s、4 passed / 0.61s |
| 最終task2 collect/run | 37 collected / 0.30s、37 passed / 0.37s |
| 最終既存percent三群 | 36 passed / 2.66s |
| 全scenario selector fragmentの実collection照合 | 27/27、missing0 |
| 公式evaluation-scope --plan 10-03 --commits-only --raw | resolved、3 taskコミット |
| git diff --check / 変更範囲 | 成功、README.mdとtests/test_cli.pyだけ。wordfreq/pyproject差分空 |

quick対象: `tests/test_aggregator.py tests/test_formatters.py tests/test_cli.py::test_percent_tracer_outputs tests/test_cli.py::test_min_count_tracer_outputs tests/test_cli.py::test_sort_tracer_outputs`。

task2指定三群: `test_sort_readme_preservation test_sort_readme_runner_safety test_sort_consecutive_main`。既存percent三群: `test_percent_omitted_bytes test_percent_omitted_failures test_percent_consecutive_main`。

RED semantic assessment: 実収集済み `test_sort_readme_tracer[count]` と `[word]` がREADMEを実読し、日本語節に必要な既定count説明が存在しないという予定assertionだけで失敗した。collection/import/syntax/fixture障害なし。新内容がないため例抽出にはまだ進まないという正しい失敗。初回classifierはrecord.commandを配列にした補助記録の型誤りによりINVALID_RED/invalid_record。これをRED合格と扱わず、commandを文字列へ修正して本物のpytest/JUnitを再実行し、RED_EVIDENCE_OK確認後だけREADMEへ進んだ。reportは各runの実JUnitそのもので捏造・編集なし。

ignored `.gsd/tdd-evidence/10-03/` にred.json/red.xml（consoleOutput・command・exitCode・expected/actual・freshness・semanticAssessment）、full.json（全出力/前後status/hash）、collection.txt、actuals.jsonを保持。親.gitignoreの`*`とgit check-ignoreを確認済み。

## Complete Spec Scenario Map — 実収集・実行対応

下表のIDは最新snapshotの実collectionに存在し、その全1900件は同snapshotで実行成功した。`…` は同じ実収集prefixのparameter軸を省略表示する記法であり、未実行を補う記号ではない。単なる群名だけではなく実parameter IDへ照合した。C-01/02/03の限定改訂だけを適用し、原specは変更しない。

| spec行 / scenario | 実nodeまたはparameter fragment（tests/test_cli.py） |
|---|---|
| 15 検証環境を固定する | test_sort_help_tracer[40]＋全新runnerの明示env |
| 25 省略とcountの一致 | test_sort_omitted_bytes[z z z b b a a-options0-…]、selectionのcount/None両軸 |
| 35 頻度と異なる単語順 | test_sort_selection_unicode[z z z b b A a-options0-…-word-text/json] |
| 39 数字と非ASCIIを含む辞書順 | test_sort_selection_unicode[\xe9 2 _a 10 Z-options1-…-word-json] |
| 43 分解形の入力は既存の語抽出を維持 | test_sort_selection_unicode[e\u0301-options2-…-word-text] |
| 53 辞書順より先に上位を選ぶ | test_sort_tracer_outputs[text-3\ty\n4\tz\n]、json対応件 |
| 57 上位境界の同件数 | test_sort_selection_unicode[c b a-options3-…-count/word-text/json] |
| 61 top省略時にも既定10件の選択を先に行う | test_sort_selection_unicode[a b b c c d d e e f f g g h h i i j j k k-options4-…] |
| 65 種類数より大きいtop | test_sort_selection_unicode[z z a-options5-…] |
| 69 正でないtopの既存エラーを維持 | test_sort_argument_contract[top-0-count-text]、top--1/count/word/text/json軸 |
| 79 テキストとJSONの単語順 | test_sort_selection_unicode[z z a-options6-…-word-text/json] |
| 83 空結果の形式維持 | test_sort_selection_unicode[-options7-…]、[!? \u2014 \u0301-options8-…]全mode/形式 |
| 93 不正な値と欠落 | test_sort_argument_contract[invalid/WORD/value-w/empty/missing-value-text/json] |
| 97 入力エラーより先に引数を検証 | test_sort_argument_contract[nonexistent-input-invalid-text/json] |
| 101 sortの値不正とtopの下限違反の併用 | test_sort_argument_contract[top0-before-invalid-text/json] |
| 105 型とchoicesの違反は先の引数を通知 | test_sort_argument_contract[top-type-first-text/json]、[format-first-text/json] |
| 109 sortのchoices違反が型違反より先に現れる | test_sort_argument_contract[sort-before-top-type-text/json] |
| 119 存在しないファイルと不正UTF-8 | test_sort_input_failures[nonexistent/invalid-utf8-omitted/count/word-text/json] |
| 129 複数回指定は最後を使用 | test_sort_argument_contract[count-word-text/json]、[word-count-text/json] |
| 133 後続の有効値では先行する不正値を救済しない | test_sort_argument_contract[invalid-not-rescued-text/json] |
| 137 オプション名のみの省略形 | test_sort_argument_contract[option-so-text/json]、[value-w-text/json]拒否対照 |
| 147 ファイルなしでhelpを確認 | test_sort_help_tracer[40/120]、test_sort_help_order[help-no-filename-40/120] |
| 151 不正値がhelpより先に現れる | test_sort_help_order[invalid-before-help-40/120] |
| 155 helpが不正値より先に現れる | test_sort_help_order[help-before-invalid-40/120] |
| 159 sortの直後のhelpは値を補わない | test_sort_help_order[help-not-a-value-40/120] |
| 169 使い方から両方の指定を確認する | test_sort_readme_tracer[count/word] |
| 173 既存本文の保持と例の実行 | test_sort_readme_preservation[actual/synthetic-good/old-character/old-blank-line/english-byte/duplicate-japanese/duplicate-english/duplicate-insertion/missing-end]、tracer[count/word] |

追加固定契約: D-04は既存 `tests/test_aggregator.py::test_order_words_contract` / `test_order_words_purity_isolation` と `test_sort_composition`。C-01/C-02・全Counter分母はcompositionと新 `test_sort_consecutive_main[forward/reverse]`。AD-101/102は先行実装・parser/wiring全回帰、AD-103とD-10は本README保存/実例。runner26対照のIDはsuccess/nonzero/wrong-stdout/exception/existing-file/symlink/dangling-symlink/bad-executable/bad-module/bad-path/bad-option/bad-mode/extra-shell × count/word。

## Snapshot Freshness / Regression

PLANの完全FRESH-FULL commandを実際に要求したが、EXIT trap内の再帰削除が安全制約で実行前に拒否された。この拒否callではsnapshot生成やpytestは実行されていない。承認設定の変更・削除迂回なし。

その後、cleanupだけ省き同じ新規mktemp相当・cp -a・diff -qr・cmp・snapshot内fullを実行。所有snapshotは `.planning/tmp/phase10-wave3-8y7extjf/`。最新wordfreq/tests/README/pyproject/.gitignoreの5比較が成功した後だけ収集とfullを起動。実内部commandは `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`、NO_COLOR/UTF-8/FORCE_COLOR条件も維持。研究baselineやwave1/2コピーは再利用していない。

fullの前後に元repositoryの全source/testファイル・README/pyproject/.gitignoreのSHA256 manifestを比較し同一。git statusの旧行はすべて残り、追加は上記snapshot一つだけ。元rootへfullは直接実行していない。snapshotは削除せず保持する。

## Files Created/Modified

- `README.md`: 日本語既存節末尾へ説明・固定両例・安全な新規作成と自作のみ削除の案内。
- `tests/test_cli.py`: 編集前全bytes literal、実例tracer、保存検査と正負対照、安全runner対照、連続main。
- 本SUMMARY。補助証拠はignored runtimeディレクトリのみ。

## Decisions Made

新たな製品・設計判断なし。C-03とD-01/04/05/10/11/12、AD-103を適用。pythonがない場合にコマンドを勝手に書換えたりパッケージを導入したりしない。

## Deviations from Plan

**[Rule 3 - 実行環境制約] snapshot cleanupのみ保留。** 完全commandの安全拒否を確認し、再帰削除を省いた同じ最新snapshotの全回帰で代替した。承認済PLAN/SOURCE-AUDITは変更せず、検証範囲・oracle・実行件数は削減していない。後始末には親/人間の承認が必要。

## Issues Encountered

- 上記cleanup保留。旧snapshot/既存WIPは触らない。
- 補助RED recordのcommand型を修正し実再取得・公式分類で解消。INVALID_REDのままGREENへ進んでいない。
- 初期の`python -c`を含む複合照会は安全制約で全体が実行前拒否。コマンド書換えや依存導入なしで、tracer自身のsamefile照合によりpython同一性を実検証した。
- verification-before-completion追加skill loadはパート制約で拒否。迂回せず、必須GSDの実検証・self-check・公式verify-summaryを用いる。
- T-10-07は固定argv・shell=False・bad argv非実行、T-10-08は全bytes・lexists/xb・既存file/link非上書き・自作のみfinally cleanup、T-10-09は最新copy照合/全件収集/full/status/hash、T-10-SCは依存非追加で照合。新network/auth/schema境界や本番I/Oは追加なし。ASVS全体認証を宣言しない。

## Remaining Flags / Handoff

- requirements-completedは明示dispatchの受容禁止に従い空。REQ-17〜21の自動照合は要求の完了更新・人間受容ではない。
- E-10-01〜05はunclassified/unresolved、verification/resolution/reason=nullのまま。P-10-01/02はdescriptorless unresolved/flagged-unverifiedのまま。自動backstop解消・人間受容への昇格なし。
- help/README文意の人間確認はpending。親OQ、旧UAT/human_needed、A1等は採択・書換えしていない。ローカル試験成功を公開承認・Python/OS/配布保証として宣伝しない。
- STATE/ROADMAP/REQUIREMENTS/configとKanbanは親の所有。既存dirty/untrackedを便乗stageせず保持。本executorは10-03で停止し、phase.complete/次phase/push/PR/mergeは実施しない。

## Known Stubs

なし。`<file>` は要求されたREADME入力パス表記であり、実例runnerでtmp_pathへ置換済み。テスト負対照の固定データは製品の仮実装ではない。skip/xfail・未接続本番処理なし。

## User Setup Required

新規依存・外部サービス設定なし。残存snapshot削除だけは承認方針に従う。

## Self-Check: PASSED

対象ファイル存在、3 taskコミットのHEAD祖先存在、公式evaluation-scope解決、全指定collect/run、quick、最新隔離1900件成功と全27 scenario fragmentを実照合。意図しない削除なし、git diff --check成功。本completeは2task実行の完了のみで、phase完了/人間受容ではない。
