---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
plan: "02"
subsystem: cli
tags: [python, argparse, pytest, subprocess, tdd]
requires:
  - phase: 04-01
    provides: 完全一致版走査・resolver・実CLI bytes helper
provides:
  - 全argv優先・入力非取得・終端境界の公開/spy回帰試験
  - 入力不要の長短helpで静的な版表示用途を案内
  - resolver遅延取得と全旧一意省略形の回帰試験
affects: [04-03, 04-05]
actuals:
  tokens: 3363.25
  tasks: 2
  commits: 3
plan_head_before: c7b305667b4b5d9947849626e07d4caae1c75c9f
plan_head_after: 5e33e5b6502e66485732275dad6c1b26cf98e3b9
tech-stack:
  added: []
  patterns: [static argparse epilog, exact-token selection before parser, bounded subprocess input prohibition]
key-files:
  created: []
  modified: [wordfreq/__main__.py, tests/test_cli.py]
key-decisions:
  - 版の説明は静的epilogに登録し、argparse候補へ版actionを追加しないことで版省略形だけを拒否したまま旧省略形を維持する。
  - 04-01で成立済みのargv契約は再実装せず、既存GREENを調査してtest-onlyで固定する。実際の変更は未実装helpのREDが許可した範囲だけ。
patterns-established:
  - 公開bytes subprocessと入力/parser/pipeline禁止spyを併用し、FIFOは3秒で観測・kill/wait回収する。
requirements-completed: [REQ-01, REQ-02]
coverage:
  - id: D1
    description: 版優先・非完全形拒否・終端・入力非取得
    requirement: REQ-01
    verification:
      - kind: e2e
        ref: PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -k version -q -p no:cacheprovider
        status: pass
    human_judgment: false
  - id: D2
    description: 長短helpの静的版案内とresolver遅延取得・旧省略形維持
    requirement: REQ-02
    verification:
      - kind: integration
        ref: PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider
        status: pass
    human_judgment: false
  - id: D3
    description: サポート保証・公開配布保証へ拡張しないprohibitionのレビュー
    verification: []
    human_judgment: true
    rationale: 計画のdescriptor-less flagged-unverified prohibitionは未検証の人間レビュー対象のまま。自動試験合格で承認済みにしない。
duration: 386.679889s
completed: 2026-12-02
status: complete
---

# Phase 04 Plan 02: argv境界と静的help Summary

**版の完全一致先行分岐を144追加ケースで固定し、旧解析を変えずにhelpへ「--version: show the version and exit.」を追加した。**

## Performance

- Started: 2026-12-02T04:43:14Z
- Completed verification: 2026-12-02T04:49:40.679889Z
- Duration: 386.679889 seconds（検証完了まで）
- Tasks: 2/2、product/test files: 2
- Actuals: 実現差分13,453文字 / 4 = 3,363.25 estimateTokens。ハーネスtokenではない。
- Commit ledger: 自己ignore済み`.gsd/tdd-evidence/04-02/ledger.json`のbaseを読み、`git rev-list --count base..HEAD`で3件を測定。SUMMARY/trackingの後続commitはこの区間外。

## Accomplishments

- help長短、正常集計、不正top/format、欠落値、未知引数、過剰位置引数、全不完全版前方一致/値付き/短縮形との両順序でも、版bytes・空stderr・終了0を確認。重複1行、最初の`--`以降の同名ファイル実集計、2個目の終端では再開しない境界、argv=[]の非置換も確認。
- 不存在・chmod読取不可・directoryと版の両順序を実行。権限依存を避けるPermissionError注入、FileSource構築/read_text・parser・tokenizer・集計・整形の呼出禁止、別子process禁止ハーネスを併用した。FIFOは実os.mkfifoで両順序ともtimeout=3内、終了0。finallyでkill/wait/unlink。
- build_parser、長短help、通常text/JSONのresolver呼出し0を検証。不正または欠落TOMLの隔離ソースでもhelpと集計は成功。旧--t/--to/--topと--f/--fo/--for/--form/--forma/--formatの全18組を完全形と比較。
- 既存の全test/helper関数ASTは開始HEADと同一で、削除・期待値緩和なし。pyproject/init/resolver/下位集計段は不変。

## Task Commits

1. **04-02-01 全argv優先と入力非取得** — `ec3d867f8a5c7532f896ce34ed575fc81fef9b6a` (test-only characterization)
2. **04-02-02 helpと遅延取得/旧省略形**
   - RED: `d6692c4fc5eaa4984edf89c9f7819c1e9414b6c2`
   - GREEN: `5e33e5b6502e66485732275dad6c1b26cf98e3b9`

各commit前に供給root/branch pin・protected branch検査、SEQUENTIAL=trueを適用。通常hook付き、個別stage、削除なし。push/PR/merge/branch切替なし。

## TDD Gate Compliance

### Task 1: 既存GREENを調査し、実装変更しない

- 実装前実行: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -k version -q -p no:cacheprovider --junitxml=.gsd/tdd-evidence/04-02/task1-characterization.xml`
- 観測: **121 passed, 21 deselected in 6.70s**, exit0、wall7.704s。再実行も121 passed in 5.62s。
- canonicalのunexpected GREENに従い、実装作業を止めて開始HEADの`__main__.py`をgit showで調査。04-01の`_has_version`とmainのparser前分岐が全契約を既に実装していた。新試験は正しい契約を観測していた。
- 指示にあるtest-only extensionとして記録し、RED_EVIDENCE_OKと偽称しない。Task 1にRED/GREEN実装commitはない。意図的な失敗作成・旧実装破壊・期待値緩和は行わない。以後の実装変更をこのGREENで許可していない。

### Task 2: 実際に欠けているhelpでRED → GREEN

- RED command: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider --junitxml=.gsd/tdd-evidence/04-02/task2-red.xml`
- **9 failed, 166 passed in 6.70s**, actual exit1、wall7.321s。
- target: `test_help_documents_version_and_existing_options[--help]`。
- reportPath/runStartedAt/reportModifiedAtを含む実記録を作成。JUnit原文は未変更、consoleも別途保存。classifier `check tdd-red-evidence .gsd/tdd-evidence/04-02/task2-red.json --raw`は **RED_EVIDENCE_OK**、format=junit、175 tests/166 pass/9 fail、report_errors=[]。
- Semantic assessment: 対象は実CLIの--helpを実行し、stderr空・終了0を通過した後、計画したstdout内`--version`のassertで失敗。残る8失敗もparser・長短help・不正ソースhelpの説明欠落であり、collection/import/fixture異常ではない。GREEN前にsemanticAssessmentとして記録した。
- RED commit後、静的epilogだけを追加。版actionを登録しないため、限定省略抑止にprivate `_get_option_tuples`もallow_abbrev=Falseも不要。版選択は既存走査だけが所有する。
- GREEN: **175 passed in 6.79s**, exit0、wall7.472s。全回帰261 passed in 7.27s後にGREEN commit。
- REFACTOR: 変更範囲を確認し、追加cleanupは不要。不要なrefactor commitは作らない。
- 証拠・採取script・ledgerは`.gsd/tdd-evidence/04-02/`のみ。`.gsd/tdd-evidence/.gitignore`は既存`*`、全証拠のgit check-ignoreを確認。

## Final Plan Verification

全コマンドはpinned rootで実行。pytestはPYTHONDONTWRITEBYTECODE=1、-p no:cacheprovider、一時先は継承TMPDIR。以下は04-02の回帰確認であり、phase全体の最終検証ではない。

| Command | Observed result | Exit |
|---|---|---|
| `python3 -m pytest tests/test_cli.py --collect-only -q -p no:cacheprovider` | 175 collected in 0.04s、新全群あり | 0 |
| `python3 -m pytest tests/test_cli.py -k version -q -p no:cacheprovider` | 136 passed, 39 deselected in 4.06s; wall4.706s | 0 |
| `python3 -m pytest tests/test_cli.py -q -p no:cacheprovider` | 175 passed in 6.85s; wall7.461s | 0 |
| `python3 -m pytest tests -q -p no:cacheprovider` | 261 passed in 7.11s; wall7.729s | 0 |
| acceptance audit: 最終JUnitの各追加関数・全群件数確認 | 144追加ケース、全15関数群pass、skip/error/failureなし | 0 |
| 開始HEADとの既存test/helper AST比較 | 全既存関数同一 | 0 |
| 実CLI --version / --help / -h | 三値独立観測、版bytes完全一致・help説明あり | 0 |
| 変更2ファイルのcompile・stub/skip検索 | 構文正常、TODO/FIXME/placeholder/skip/xfailなし | 0 |
| 保護対象のgit diff・git diff --check | 変更なし・whitespace違反なし | 0 |
| `check evaluation-scope --plan 04-02 --commits-only --raw` | 当branch上の3commit resolved | 0 |

## Files Created/Modified

- `wordfreq/__main__.py`: 静的epilogと責務説明のみ。通常出力方式不変。
- `tests/test_cli.py`: 144追加ケース。既存試験とhelperは不変。
- 本SUMMARY: canonical実行記録。ignored evidenceは配布成果物ではない。

## Decisions Made

argparse公式epilog API（https://docs.python.org/3.14/library/argparse.html#epilog）で静的案内する最小方式を選択。版フラグの解析登録を追加しないため、候補除外overrideという新private API依存を作らず公開結果を維持できる。新規製品保証・版・ビルド設定・依存を変更しない。

## Deviations from Plan

- Task 1は04-01で既に成立済みだったためtest-only characterization。REDを捏造せず、欠けていたTask 2 helpの真正REDだけが実装変更を許可した（上記TDD Gate Compliance）。
- git-dirの標準ledgerへのWriteは実行scope policyに拒否された。制限を迂回せず、許可root内の自己ignore済みplan別ledgerを永続化し、同じbase..HEADの実測方法を使用した。runtime/skills/configは変更していない。

## Issues Encountered

長い複合shell呼出し1件がcommand parser limitとして実行前拒否された。個別のpytestと、root pin/Step0を含む自己ignore済み短いcommit helper呼出しに分けて成功。hookの無効化や許可設定変更なし。未解決の機能blockerなし。

## Security / Unverified Prohibition

T-04-04のFIFO入力DoSは有限timeoutと実process/禁止spyで検証。T-04-SCについてpackage解決/導入を一切していない。新network/auth/schema/入力取得surfaceなし。新たなPython/OSサポート保証・公開配布保証への拡張禁止は計画どおり**descriptor-less flagged-unverified**の人間レビュー対象として保持し、合格済みへ書換えない。

## User Setup Required

なし。このplanではpackage install/buildを行っていない。

## Scope / Tracking Handoff

04-02のみ完了。04-03/04-04/04-05、実wheel、Windows証拠、全phaseの受入は本結果で完了としない。frontmatterのrequirements-completedは計画の宣言を逐語複写したもので、共有REQ-01/02の全体完了ではない。SUMMARY commitの後だけSDKでROADMAP→STATEを更新し、requirements.ready-idsの共有gateがreadyとしたIDだけを対象にする。既存REQUIREMENTS dirty・承認済み仕様/設計・未追跡文書には触れず、kanban lifecycleは親の所有を維持。

## Self-Check: PASSED

変更2ファイルの実在、当branchの3commit ancestry、各task acceptanceとplan verify、既存test非変更、保護対象非変更、evidence ignore、stub/skipなしを実行確認した。SUMMARYはWrite後直ちに通常commitし、その後だけ追跡更新する。
