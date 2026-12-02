---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
plan: "07"
subsystem: testing
status: complete
tags: [python, pytest, wheel, egg-info, fail-closed]
requires:
  - phase: 04-06
    provides: 限定egg-info分類とbuild前後sourceの実wheel fixture
  - phase: 04-04
    provides: setuptools隔離build/install限定の人の逐語承認
provides:
  - 実wheel破損15種と正常TOML・実source egg-info共存の公開CLI回帰
  - 正常混在・列挙前後・同一metadata重複の対照
  - 全389試験の実行記録と未解決人間flagを分離したVALIDATION追記
affects: [phase-04-independent-verification]
actuals:
  tokens: 2233.0
  tasks: 2
  commits: 2
plan_head_before: 732575402dbeae46b60364c125bd0dc18d0c8cfc
plan_head_after: 7b8e96378c061fe98509c3fc935d509579ab707b
tech-stack:
  added: []
  patterns: [real mixed metadata fixtures, public CLI byte oracles, ordered real Distribution discovery]
key-files:
  created: [.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-07-SUMMARY.md]
  modified: [tests/test_version_distribution.py, .planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VALIDATION.md]
key-decisions:
  - 新混在群は初回GREENのtest-only characterizationとして記録し本体変更や偽REDを行わない。
  - 機能試験のGREENと4 manual-only flagの人間判断および独立phase再検証を分離する。
patterns-established:
  - 実wheel0.1.0と実build由来egg-info1.2.3の版差で誤選択を検出する。
requirements-completed: [REQ-01, REQ-02]
requirements-addressed: [REQ-01, REQ-02]
coverage:
  - id: D1
    description: 実wheel破損15種の混在fail-closedと列挙順境界
    requirement: REQ-01
    verification:
      - kind: integration
        ref: tests/test_version_distribution.py#test_wheel_corruption_with_source_egg_info
        status: pass
    human_judgment: false
  - id: D2
    description: 正常wheelの混在対照と同一metadata重複
    requirement: REQ-01
    verification:
      - kind: integration
        ref: tests/test_version_distribution.py#test_wheel_with_source_egg_info_control
        status: pass
    human_judgment: false
  - id: D3
    description: helpと版なし集計を含む全新旧回帰と実測追記
    requirement: REQ-02
    verification:
      - kind: e2e
        ref: timeout 55s env PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest tests -q -p no:cacheprovider
        status: pass
    human_judgment: false
  - id: D4
    description: E-04-01/02とdescriptor-less禁止事項2件の未解決判断
    verification: []
    human_judgment: true
    rationale: 4 manual-only flagは未検証を維持。機能試験を分類の受容やoverrideへ転用しない。
duration: 283.077991s
completed: 2026-12-02
---

# Phase 04 Plan 07: 実wheelとsource egg-infoの混在回帰 Summary

**正常TOML・実egg-infoが共存しても実wheelの15破損はfail-closedを維持し、全389試験が合格。本体・依存・公開契約は変更していない。**

## Performance / Measured Actuals

- Started: 2026-12-02T08:07:19Z。検証・計測区切り: 2026-12-02T08:12:02.077991Z。実時計283.077991秒。SUMMARYと後続trackingは区間外。
- Tasks: 2/2。task変更2ファイル、close-outの新規SUMMARY1ファイル。
- fresh ignored ledger `.gsd/plan-evidence/04-07/ledger.json` が開始HEADを永続保存。前plan ledgerを流用しない。canonical git-dirへの直接writeを避けた既存workspace方式。
- `audit.py`実測: `git diff plan_head_before plan_head_after -- tests/test_version_distribution.py <phase_dir>/04-VALIDATION.md` のUnicode **8,932文字 / 4 = 2,233.0 estimateTokens**。ハーネスtoken数ではない。
- ledger開始HEADから上記plan_head_afterまで`git rev-list --count` = **2**。task commit2件。SUMMARYと後続tracking commitは計測区間外。

## Accomplishments

- `test_wheel_corruption_with_source_egg_info`をFAILURES全15種でparametrize。通常wheel導入コピーに正常TOMLと実build由来wordfreq.egg-infoを配置。双方のlocateが同じsite内initを指すことと版0.1.0/1.2.3を実Distributionで確認してから通常dist-infoだけを破損する。
- 自然列挙・egg-info先頭・末尾の3通りで実公開CLIを実行。stdout=`b''`、stderr=`b'wordfreq: unable to obtain version\n'`、status1を各々独立assert。実Distributionの順序だけを変え、resolverや出力をmockしない。
- 正常混在は固定期待stdout=`b'wordfreq 0.1.0\n'`、stderr空、status0。egg-info前後×同一metadata所在重複の有無4対照を追加。別所在の複数所有者は同版/異版とも拒否。既存TOMLのみ15破損群は残し、damage helperを共有した。
- 同じsourceのbuild前後は`01.02.003`、その実wheel ZIP METADATA oracleと導入CLIは`1.2.3`。source異常32ケースと読取障害1を全suiteで再実行し、egg-infoによる偽成功なし。
- 全suiteにはhelp長短・argv両順序/終端/未対応・入力禁止spy/実FIFO・旧省略形・版なし集計・出力/flush/二次障害・実pipe・CRLF正対照が含まれる。試験除外なし。

## Preconditions / Approval

04-04-SUMMARYとVALIDATIONを逐語読取り。質問原文「この取得元のsetuptoolsを隔離build環境へ解決/導入し、ローカルwheelを検証することを承認しますか。」に対する人の原応答は**「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」**。AD-102追補とVALIDATIONが同一scope再利用を明示する。

対象は既存`setuptools>=61` / `setuptools.build_meta`による隔離コピー内ローカルwheel検証だけ。新package・用途拡大なし。SUS / unknown-downloadsを維持し安全性の自動認定に昇格しない。python3/pytest/uv/timeoutはread-onlyで実在確認。既存module共有fixtureの公式PyPI・隔離build・sys.executable・no-config/no-cache、生成wheelへのno-deps/no-index/target installを維持。未承認packageが必要なら導入前blocking-human停止の契約を保持した。

## Task Commits / TDD Applicability

1. **04-07-01** — `e86a5f6eea35352dfa94d11ba7aaf946c62e7b42` (test)。新混在群・対照・共有damage helper。
2. **04-07-02** — `7b8e96378c061fe98509c3fc935d509579ab707b` (docs)。全新旧試験と04-06/07実行結果・未解決flagをVALIDATIONへ追記。

TDD_APPLICABLE=false、global TDD_MODE=false。**初回77件合格のtest-only characterization**でありREDとは呼ばない。04-06の修正を消費し、本体破壊・本体変更・不要なRED/GREEN commitは行わなかった。

## Verification

共通prefix `P = timeout 55s env PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest`、suffix `S = -q -p no:cacheprovider`。

| Command | Result | wall秒 | exit |
|---|---|---|---|
| `P tests/test_version_distribution.py S` 初回 | 77 passed in 11.12s | 11.294260425 | 0 |
| 同上commit後tracer feedback gate | 77 passed in 11.32s | 11.473101931 | 0 |
| `P tests S --collect-only` | 389 tests collected in 0.11s | 0.274627062 | 0 |
| `P tests S` 正確なtask2 command | 389 passed in 18.33s | 18.498654824 | 0 |
| `P tests S --junitxml=.gsd/plan-evidence/04-07/full.xml` | 389 passed in 18.98s | 19.182611541 | 0 |
| audit.py / JUnit照合 | 389 cases、failure/error/skipped=0、必須群15/4/15/32一致 | — | 0 |
| evaluation-scope --plan 04-07 --commits-only --raw | task2commit resolved、unreachable=[] | — | 0 |
| git diff --check / 保護対象diff / stub検索 | 違反・本体変更・skip/xfail・stubなし | — | 0 |

JUnit内訳: aggregator4、cli175、formatters4、sources5、sources_boundary3、tokenizer6、distribution77、output40、versioning75。全389件とcollection実件数をプログラム照合。ignored evidence runnerは55秒timeoutを実際に付与し、各console/JSONとJUnitを`.gsd/plan-evidence/04-07/`に保存した。

## Files Created/Modified

- `tests/test_version_distribution.py`: 新混在回帰19ケースとtest helper。
- `04-VALIDATION.md`: 実行実測の追記のみ。旧履歴・nyquist false・manual-onlyは保持。
- 本SUMMARY。ignored ledger/runner/commit helper/audit/証拠は実行補助で製品成果物ではない。

## Deviations from Plan / Issues Encountered

機能scopeの逸脱なし。長い複合commit shellがscript parser limitで実行前拒否されたため、既存計画と同じignored helperへ分割した。root/branch/symbolic HEAD/protected=false/index空と個別許可パスをassertし、通常hookでcommit。設定・承認を変更せず、拒否を成功証拠にしない。新production network/auth/schema surface、未解決high以上の実欠陥、stub、未実行verifyなし。

## Tracking / Human Flags / Next Readiness

requirements-completedはtemplate指定のPLAN割当コピーであり、要件checkboxや人間受入の完了ではない。REQUIREMENTSは未変更・未stage、requirements.mark-completeを呼ばない。E-04-01/02はunclassified/unresolved/null、descriptor-less禁止事項2件はmanual-only/flagged-unverifiedを維持。新backstop/wired-checkを創作しない。

Windows証拠は**Windows改行変換stream再現（POSIX上）**であり、native Windows実測なし。nyquist_compliant=false、原VERIFICATIONのgaps_found / 14/17を保持。独立phase再検証・code-review gate・line checkは親の所有。phase.complete・phase進行・board遷移・push/PR/merge・次phaseは行わない。

本SUMMARYはwrite直後にcommitし、その後だけ公式ROADMAP→STATE trackingを行う。既存dirty STATEは親の内容を含むので全体stageせず引継ぐ。ROADMAPのplan進捗だけ別commitする。新user setupなし。

## Self-Check: PASSED

audit.pyで変更2ファイル実在、両task commitの現在branch ancestry、JUnit389件とcollection整合、必須群と保護対象不変を検証済み。公式evaluation-scopeも当branchの2commitを解決。SUMMARY自体はwriteのverified結果と直後commitで保存し、commit後の実在/ancestor確認を行ってからtrackingへ進む。
