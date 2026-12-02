---
phase: 05-r-f410a419-wordfreq-exclude-file-file-1-1-file
plan: "04"
subsystem: testing
tags: [python, argparse, exclusion, help, readme, compatibility]
requires:
  - phase: 05-03
    provides: 除外取得・失敗順・特殊対象の検証済み境界
provides:
  - 最後FILEのみ・空値拒否・特殊名とstdin非待機の実CLI/spy証拠
  - help無取得・不足優先・版先行の互換証拠
  - README例と案内項目検査・新機能と旧機能の分離実測
  - 文意確認と未受容flagの人間判断引継ぎ
affects: [independent-phase-verification, human-acceptance]
tech-stack:
  added: []
  patterns: [test-only characterization, path-scoped acquisition spies, open-stdin bounded child]
key-files:
  created: []
  modified: [tests/test_cli.py]
key-decisions:
  - 既存実装が契約を満たすため本体とREADMEを変更せずtest-only証拠を追加する
  - 文書項目の文字列検査は文意の人間承認を代替しない
patterns-established:
  - argparse/gettextのlocale探索statと指定入力/除外pathの取得禁止を区別する
requirements-completed: [REQ-03, REQ-04, REQ-05]
actuals:
  tokens: 3026
  tasks: 2
  commits: 2
  plan_head_before: 266844ecb6aafc26f7cd860a5ad3e42542326371
  plan_head_after: f4786b24874b985ffd9bf1c5f17c7bbbbd8fa30a
coverage:
  - id: D1
    description: 重複前path未stat/open/read・最後FILE実取得・特殊名・不足/空FILE拒否
    requirement: REQ-03
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_exclude_arguments_matrix
        status: pass
    human_judgment: false
  - id: D2
    description: 静的helpの全項目・対象ファイル無取得・不足優先・version先行互換
    requirement: REQ-04
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_exclude_help_contract
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_exclude_version_compatibility
        status: pass
    human_judgment: false
  - id: D3
    description: README例の実行・両形式結果・bytes不変・17案内項目の欠落検知
    requirement: REQ-05
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_readme_exclude_example
        status: pass
      - kind: other
        ref: tests/test_cli.py#test_readme_exclude_contract_inventory
        status: pass
    human_judgment: false
  - id: D4
    description: 除外新機能と除外なし既存利用の全回帰
    verification:
      - kind: integration
        ref: PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider
        status: pass
    human_judgment: false
  - id: D5
    description: README/helpの文意・外部仕様との一対一整合の人間確認
    requirement: REQ-05
    verification: []
    human_judgment: true
    rationale: キーワード存在と例実行だけでは説明の文意と視認性の受容を証明できず、人の明示判断は未実施
  - id: D6
    description: Phase05 fallback edge3件とdescriptor-less prohibition2件の未受容引継ぎ
    verification: []
    human_judgment: true
    rationale: 自動テストの合格は要求分類や禁止事項の人間受容を意味しない
duration: 335.049s
completed: 2026-12-02
status: complete
---

# Phase 05 Plan 04: 引数・help・特殊名・旧互換と受入引継ぎ Summary

**最後の除外FILEだけを取得し、help/不足/空値の優先とversion互換を本体無変更で実証。README再現例・項目検査・新旧回帰を文意の人間受容から分離した。**

## Performance

- Started: 2026-12-02T14:53:04Z（必須読解中の記録開始）
- Completed measurement: 2026-12-02T14:58:39.049Z
- Duration: 335.049s、Tasks: 2/2、変更ファイル: 1（tests/test_cli.py）
- actuals.tokensはSDK estimateTokensにcommitted diffの12103文字を渡した実値3026（文字数/4切上げ）。harness token数ではない。
- actuals.commitsはgit-dirの05-04専用ledgerのbaseからSUMMARY直前HEADまでのgit rev-list実測2。SUMMARY/追跡commitはこの測定後。

## Accomplishments

- D1: 新引数行列22件。missing/FIFO/不正UTF-8/有効な前FILE/空の前指定を最後の有効FILEが置換。前の有効FILEにpearを置き、非併合をpear=1で確認。path別stat/os.open/text openとread_textのspyで前path取得0、最後FILEと入力の実読取り順を確認。失敗と成功の両形式・bytes不変を検証。
- D1: 通常ファイル名「-」「-x.txt」は実CLIのstdin pipeを開いたままwait(timeout=3)で終了。in-processのstdin.read/readline/readlinesも禁止。末尾不足・次option・空値2形態は終了2/stdout空/stderr案内、両取得入口と指定pathのstat/openが0。
- D2: help7件を実CLIとspyで対に検証。--exclude missing.txt --helpと入力も不存在のhelpは0、--exclude --helpは2。helpの用途/FILE/省略/最後/UTF-8/行/空白/コメント/casefold完全一致を確認。版先行14件は空/不足/不存在等との前後併用で0、parser・両source構築/読取り・純粋段を呼ばない。
- D3: README例2件で掲載shellを実行しtext=1\\tpear\\n、JSON=[{"word": "pear", "count": 1}]＋改行を確認。集計後も入力/除外bytes不変。17案内項目の欠落検知を追加し、文意の承認とは明示的に区別。
- D4: 全603件合格。新除外関連214件と旧389件を別実行し、過去のquick197/full389という歴史的GREENと今回の追加機能証拠を混同しない。
- D5/D6: 文意確認とfallback5件はpendingのまま引継ぎ。Phase04のhuman_needed/4 pending UATは変更しない。

## Task Commits

1. **Task 1:** 05-04-01 — `aa2ede49a0af2a4af33c801c712387255b429fea` — test: argv/help/version境界。
2. **Task 2:** 05-04-02 — `f4786b24874b985ffd9bf1c5f17c7bbbbd8fa30a` — test: 文書項目と人間受容の分離。

通常hookでtask別にcommit。branch維持、意図しない削除なし。

## TDD Gate Compliance

- 初回の試験実行は15 failed / 28 passed in 3.06s。失敗原因は試験のos.stat禁止がargparse/gettextのlocale探索まで捕捉したこと。計画した製品動作のREDではなくINVALID_RED相当の試験障害であり、RED_EVIDENCE_OKは申告しない。
- 指定input/exclusion pathだけにstat禁止を限定。最初の有効な新3node実行は43 passed in 2.57s。既存05-01実装が契約を満たすと調査できたためtest-only characterizationとしてcommit。本体を壊してREDを作らず、feat/fixを捏造しない。
- task1の正確なverifyは291 passed in 12.41s。REFACTORは試験spy境界の修正のみ、製品変更/空refactor commitなし。

## Verification / Acceptance Evidence

すべてroot内の相対path、実終了0。skip/timeoutは今回0。代替timeoutコマンドは不要で未使用。

| 実コマンド（共通prefix: PYTHONDONTWRITEBYTECODE=1 python3 -m pytest） | 結果 |
|---|---|
| tests/test_cli.py::test_exclude_arguments_matrix tests/test_cli.py::test_exclude_help_contract tests/test_cli.py::test_exclude_version_compatibility -q -p no:cacheprovider | 43 passed in 2.57s |
| tests/test_cli.py -q -p no:cacheprovider（task1） | 291 passed in 12.41s |
| tests -q -p no:cacheprovider | 603 passed in 24.77s |
| tests/test_cli.py -q -p no:cacheprovider --collect-only | 308 tests collected in 0.08s、必須3nodeと17項目を全収集 |
| tests/test_cli.py -q -p no:cacheprovider（最終plan verify） | 308 passed in 12.47s |
| tests -q -p no:cacheprovider -k 'exclude or exclusion' | 214 passed, 389 deselected in 6.38s |
| tests -q -p no:cacheprovider -k 'not exclude and not exclusion' | 389 passed, 214 deselected in 18.25s |
| tests/test_cli.py::test_readme_exclude_example tests/test_cli.py::test_readme_exclude_contract_inventory -q -p no:cacheprovider | 19 passed in 0.32s |

SM-101自動部分: 取得test_exclusion_source_bytes/test_exclusion_source_special_and_race/test_exclusion_source_errors、行test_exclusion_line_semantics、集合test_excluded_count_isolation、純粋段test_exclusion_pipeline_purity、実CLI test_exclude_tracer_outputs/test_exclude_semantic_matrix/test_exclude_acquisition_matrix/test_exclude_failure_orderと今回3nodeを全回帰で実行。SM-101のhelp/README文意は別のpending。
SM-102: 旧389件を独立に再実行、FR-1〜4、版先行、旧--t/--to/--f等18組、allow_abbrev、最初の--停止を保持。

T-05-10: 前path取得0＋最後実取得/非併合。T-05-11: 無取得spy＋開いたstdin付きbounded子process。T-05-12: 自動文書検査と人間判断を分離。T-05-SC: install/依存変更なし。新しいnetwork/auth/schema/取得表面なし。全件メモリ利用と全OS/任意device/network FSの競合保証を新設しない。

## Documentation Checklist — human meaning pending

以下は現物の対応先を整理したもの。自動項目検査合格を、人の文意確認の合格にしない。

| 規則 | README行 / help対応 | 人の確認 |
|---|---|---|
| UTF-8/通常ファイル/symlink/特殊対象 | 28–29 / UTF-8 | pending |
| 1行1項目/LF・CRLFのみ/非LF行内保持 | 30–31 / one entry per line | pending |
| Unicode strip/空行/コメント | 32–34 / trimming Unicode/blank/comments | pending |
| 先頭BOM1つ/二重・途中保持 | 35 | pending |
| casefold完全一致/重複/NFC-NFD変換なし | 36–38 / casefold exact match | pending |
| 行非分割/inline・部分・regexなし/警告なし | 39–42 | pending |
| 省略/空・コメントのみ/最後FILEのみ | 46–48 / Omitted/Repeated | pending |
| 除外後top/順序/全除外両形式 | 49–50 | pending |
| -とハイフン開始名 | 51–52 | pending |
| FILE不足/空値2形式/無取得 | 53–54 | pending |
| help成功/不足優先 | 55–56 / 実helpと不足の別証拠 | pending |
| 引数→除外→入力/exit2と1/同一不存在path | 57–62 | pending |
| apple apple pear/APPLE/両形式の再現例 | 13–24 / 実CLI例2件合格 | 文意はpending |

## Files Created/Modified

- tests/test_cli.py: 43引数/help/version cases、17文書inventory cases、README例のbytes不変assert。
- 本SUMMARYを作成。本体/READMEは既に必要項目を備えているため変更なし。
- ignored .gsd/tdd-evidence/05-04/measure.cjsは実測用。製品・試験のstubではない。

## Decisions Made

仕様と設計は変更なし。既存GREENはtest-onlyとし、文書の意味確認は独立した人間判断へ残す。

## Deviations from Plan

機能範囲の逸脱なし。初回無効試験spyだけを修正。本体/READMEの不要な修正はしない。既存dirty REQUIREMENTS/state.jsonとuntracked入力を変更/stageしない。STATEは親と先行planの同一run変更なので現在planの追跡のみ更新する。

## Issues Encountered

- argparse/gettextのlocale statを捕捉した試験障害をpath-scoped spyへ修正。製品RED扱いにしない。
- node -eの計測は承認guardに拒否。scratchへのscript書込みも工程scope guardに拒否。権限変更せず、既存self-ignoring .gsd/tdd-evidence内scriptの実行でSDK計測を完了。

## Remaining Human Checks / Historical Flags

- Phase04: human_needed、4件pending UAT、履歴と未受容事項をそのまま保持。承認bb311407b680cba47b97bac974a30b73672045eaはPhase05実行の許可でありPhase04受容ではない。
- Phase05: REQ-03/04/05のfallback edge3件はFLAGGED/unresolved/unclassified、verification=nullのまま。
- descriptor-less prohibition2件はunverified/flagged=trueのまま: 「MUST NOT present planning or documentation checks as implementation acceptance, or silently clear Phase 04 human flags.」「MUST NOT imply unapproved Python/OS support, native Windows evidence, performance limits or release guarantees in the usage guidance.」
- help/README現物の文意・視認性の人間判断は未実施/pending。native Windows実測や対応版/性能/公開保証を創作しない。
- frontmatterのrequirements-completedはplanの要求ID転記であって、要求分類・人間受容の完了宣言ではない。REQUIREMENTSのpendingを変更しない。

## User Setup Required

なし。新依存・install・外部systemなし。

## Next Phase Readiness

05-04の両task自動証拠を独立verifierの親へ返す。phase検証/review、phase.complete、push/PR/merge、公開、Kanban closeは実行しない。phase終端のhuman_needed判断は親の独立verifierが所有する。

## Self-Check: PASSED

task両commitのHEAD祖先性、変更file存在、evaluation-scopeの現在branch2commit/unreachable=[]、全603試験・必須3nodeの収集・最終CLI308試験・README例とinventory19試験を実確認。git diff --check終了0。wordfreq/README/pyprojectはbase..HEAD差分0。goalを妨げるstubと未実行automated verifyなし。SUMMARYは直後にSDKでcommitする。
