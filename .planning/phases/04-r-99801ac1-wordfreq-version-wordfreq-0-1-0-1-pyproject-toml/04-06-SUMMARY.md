---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
plan: "06"
subsystem: testing
status: complete
tags: [python, pytest, setuptools, egg-info, ownership, tdd]
requires:
  - phase: 04-05
    provides: 実wheel fixtureと既存所有検証resolver
  - phase: 04-04
    provides: setuptools隔離build/install限定の人の承認記録
provides:
  - 同一sourceのbuild前後の未正規化版と実wheel正規化版の比較
  - ソース隣接の実egg-info directoryだけを除外する限定所有分類
  - build済みsourceの不正定義32ケースと読取障害の公開CLI回帰
  - 通常所有者のfail-closedとmetadata所在境界の回帰
affects: [04-07]
actuals:
  tokens: 3002.5
  tasks: 2
  commits: 3
plan_head_before: 93fd5af9cb771c4518c332aafb28e1a48d04c198
plan_head_after: 2681325a53df5afad4dbe8e855f9221a0f7ea3a0
tech-stack:
  added: []
  patterns: [locate all candidates before limited metadata classification, real built-source and wheel byte oracles]
key-files:
  created: [.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-06-SUMMARY.md]
  modified: [wordfreq/versioning.py, tests/test_version_distribution.py, tests/test_versioning.py]
key-decisions:
  - 承認済み追補の6手順に従い、TOML存在やfiles成功では分類しない。
  - task2はtask1の修正で既にGREENとなったtest-only拡張として記録し、REDを捏造しない。
patterns-established:
  - 実build後の観測値をfixtureに保存し、公開bytes期待値はtest本体でassertする。
requirements-completed: [REQ-01]
requirements-addressed: [REQ-01]
coverage:
  - id: D1
    description: 同一sourceのbuild前後01.02.003と実wheel1.2.3
    requirement: REQ-01
    verification:
      - kind: integration
        ref: tests/test_version_distribution.py#test_built_source_version_tracer
        status: pass
      - kind: integration
        ref: tests/test_version_distribution.py#test_wheel_normalization
        status: pass
    human_judgment: false
  - id: D2
    description: 限定egg-info分類、所在例外と通常所有検証
    requirement: REQ-01
    verification:
      - kind: unit
        ref: tests/test_versioning.py
        status: pass
    human_judgment: false
  - id: D3
    description: build済みsource不正32ケースとPermissionErrorの診断・終了
    requirement: REQ-01
    verification:
      - kind: integration
        ref: tests/test_version_distribution.py#test_built_source_invalid_definition
        status: pass
      - kind: integration
        ref: tests/test_version_distribution.py#test_built_source_unreadable_definition
        status: pass
    human_judgment: false
  - id: D4
    description: 引継ぎの分類・保証範囲に関する4 manual-only flag
    verification: []
    human_judgment: true
    rationale: E-04-01/02とdescriptor-less禁止事項2件は未検証のまま。機能試験を人の分類判断に転用しない。
duration: 437.534158s
completed: 2026-12-02
---

# Phase 04 Plan 06: build済みsource版と限定所有分類 Summary

**build生成egg-infoがソース版と取得失敗を隠すWR-01を限定分類で修正し、同一build前後source・実wheel・不正定義を133試験で検証した。**

## Performance / Measured Actuals

- Started: 2026-12-02T07:53:11Z。検証・計測区切り: 2026-12-02T08:00:28.534158Z。437.534158秒（SUMMARYと後続trackingは区間外）。
- Tasks: 2/2。製品/試験の変更3ファイル。初期HEADは指定値と一致。
- 永続ledger: ignored `.gsd/tdd-evidence/04-06/ledger.json`。既存計画と同じworkspace内ledger方式で開始HEADを保存し、git管理領域への直接書込みを避けた。
- `audit.py`の実測: `git diff plan_head_before plan_head_after -- wordfreq/versioning.py tests/test_version_distribution.py tests/test_versioning.py` はUnicode 12,010文字 / 4 = **3,002.5 estimateTokens**。ハーネスtoken数ではない。
- ledger開始HEADからplan_head_afterまで`git rev-list --count` = **3**。SUMMARYと後続tracking commitは計測に含めない。

## Approval / Preconditions

- 04-04-SUMMARY.mdと04-VALIDATION.mdを全文読取り。質問原文: 「この取得元のsetuptoolsを隔離build環境へ解決/導入し、ローカルwheelを検証することを承認しますか。」
- **人の応答原文: 「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」**。
- 対象は既存`setuptools>=61` / `setuptools.build_meta`の隔離コピー内ローカルwheel build/installだけ。04-VALIDATION末尾と04-AD-102-ADDENDUM.mdが同一scopeの再利用を明示する。task2でも同じ対象を維持。**SUS / unknown-downloadsは維持**し、安全性認定に昇格しない。
- python3/pytest/uv/timeoutの実在、pytest 9.2.0を読取り専用で確認。追加package・用途拡大なし。必要になれば導入前にblocking-humanで停止する契約を維持。
- 既存fixtureの公式PyPI build、隔離有効、sys.executable、no-config/no-cache、生成ローカルwheelへのno-index/no-deps/target installを保持。外部同名wordfreqや永続環境へ導入していない。
- D-07分類変更の逐語承認は04-AD-102-ADDENDUM.md全文で確認。旧AD-102の分類部分だけを追補が優先し、承認済み要求・仕様・設計・PLANは変更しなかった。

## Accomplishments

- 全候補をlocate実パス照合した後だけ`_is_source_build_metadata`を適用。`_path`があり、解決先が固定root直下の`wordfreq.egg-info`に完全一致する実directoryのみ除外する。例外を上位VersionErrorのcauseへ伝播し、通常候補のfiles・identity・版・複数所有者検証は従来どおり。
- 同じ定義01.02.003の実source_before/source_after、別cwdからのbuild後source CLI、wheel ZIP oracleと導入CLIを独立assert。期待三値はsource前後ともstdout=`b'wordfreq 01.02.003\n'` / stderr=`b''` / status0、wheelはstdout=`b'wordfreq 1.2.3\n'` / stderr=`b''` / status0。
- 実egg-info directory・実Distribution所在・locate一致・metadata版1.2.3を各対象で確認。source分類にTOML存在・版値・SOURCES.txt/RECORD成否を用いない。
- build済みsourceをケースごとにコピーし、既存INVALID_SOURCEの全30意味ケースにfile欠落と不正UTF-8を加えた32ケースを実CLIで確認。project表/配列/型、name欠落/別名、version欠落/空/非str、dynamic共存/不正型、制御文字、構文/重複キーを含む。すべてstdout空、stderr=`b'wordfreq: unable to obtain version\n'`、status1。元共有fixtureと各コピー定義の非破壊をassertし、正常wheel1.2.3も各ケースで再確認。
- PermissionErrorは隔離子processの対象TOMLの`Path.open('rb')`だけに注入。実mainを実行し、注入1回の到達markerを親が読む。unitもegg-infoあり/なし両方でVersionError cause=PermissionErrorとrb呼出1回を確認。chmodや実行権限の偶然には依存しない。

## Task Commits / TDD Gate Compliance

1. **04-06-01 RED** — `65fd71deaa961f3a24b30fdc98fd78dfe9632ff2` (test)。実REDは**3 failed, 72 passed in 2.17s**、exit1、wall2.336747949秒。
2. **04-06-01 GREEN** — `ff8a1bb9ce06e5e78198179a75b0dcddd6321ff6` (fix)。内部helperと分類の最小変更。FakeDistributionの敵対version値にobject型注釈を付け、追加testの型診断を解消。**75 passed in 1.97s**、exit0、wall2.156021992秒。局所REFACTORは追加不要、空commitなし。
3. **04-06-02 test-only expansion** — `2681325a53df5afad4dbe8e855f9221a0f7ea3a0` (test)。新不正/読取群は本体変更前の初回で**133 passed in 8.65s**、exit0、wall8.816957471秒。task1の修正ですでに満たされているため、偽REDや不要な本体変更なし。

### RED evidence / semantic assessment

- 実行: `timeout 55s env PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest tests/test_version_distribution.py::test_built_source_version_tracer tests/test_versioning.py -q -p no:cacheprovider --junitxml=.gsd/tdd-evidence/04-06/task1-red.xml`。
- unchanged JUnit/consoleとrecordは自己ignore済み`.gsd/tdd-evidence/04-06/`に保存。公式`check tdd-red-evidence .gsd/tdd-evidence/04-06/task1-red.json --raw`は**RED_EVIDENCE_OK**、75 tests / 72 pass / 3 fail、format=junit、report_errors=[]。
- target=`test_built_source_version_tracer`は実build/install・metadata probe・wheel1.2.3・source_before01.02.003を通過後、source_afterの公開stdout assertionで`b'wordfreq 1.2.3\n' != b'wordfreq 01.02.003\n'`として失敗。fixture/setup/collection/import/syntax障害ではない。意味検査をrecordへ保存後、RED commitを行い、その後に初めて製品を変更。
- 残り2失敗はソース隣接metadataのfilesを読んでしまう点と所在resolveより前にfilesを読む点。正常wheelの既存GREENをREDと呼んでいない。

## Final Plan Verification

共通prefix `P = timeout 55s env PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest`、suffix `S = -q -p no:cacheprovider`。

| Command | Result | Exit |
|---|---|---|
| `P tests/test_version_distribution.py::test_built_source_version_tracer tests/test_versioning.py S` | GREEN後75 passed in 1.91s | 0 |
| 同上（GREEN commit後tracer feedback gate） | 75 passed in 1.84s | 0 |
| `P tests/test_version_distribution.py::test_wheel_normalization tests/test_cli.py S` | 176 passed in 8.18s | 0 |
| `P tests/test_versioning.py tests/test_version_distribution.py S` | task2初回後の正確なplan command: 133 passed in 8.42s | 0 |
| 同上＋`--junitxml=.gsd/tdd-evidence/04-06/final.xml`（全task commit後） | **133 passed in 8.50s**、wall8.648534901秒 | 0 |
| final JUnit parse / audit.py | versioning75 + distribution58、failure/error/skipped=0、新tracer1/invalid32/unreadable1 | 0 |
| `check evaluation-scope --plan 04-06 --commits-only --raw` | 当branchのtask3commit resolved、unreachableなし | 0 |
| `git diff --check`、stub/skip/xfail検索 | whitespace違反・stub・skip/xfailなし | 0 |
| 開始HEADとのpyproject/init/main比較 | 変更なし | 0 |

通常wheelの既存15破損（METADATA欠落、版欠落/空/制御文字/折返し/重複、RECORD欠落/空/対象なし/破損/hash/size、異所在の複数所有者）と`test_owner_corruption_never_falls_back`は同時gateで合格。通常dist-info、別/入れ子egg-info、file/欠落/outside symlink、_pathなしprovider、所在resolve失敗、無関係候補の所在非参照を含む。新製品network/auth/schema surfaceなし。T-04-10/11の本plan割当は実試験で確認し、T-04-SCの承認範囲を維持。

## Files Created/Modified

- `wordfreq/versioning.py`: 内部限定分類helperとlocate後の除外だけ。
- `tests/test_version_distribution.py`: source前後観測、tracer、build済みsource異常群と到達付き権限注入。
- `tests/test_versioning.py`: 分類境界・原因連鎖と既存失敗契約。
- 本SUMMARY。ignored evidence/ledger/runner/audit/commit helperは実行補助であり製品成果物ではない。

## Deviations from Plan / Issues Encountered

機能scopeとTDD順序に逸脱なし。最初の複数file patchは曖昧contextで全体不適用となり、contextを限定して成功。長い複合commit shellはparser limitで実行前拒否されたため、root/branch/symbolic HEAD/protected=false/SEQUENTIAL=true/index空を検証するignored helperへ分けた。通常hookを有効にして個別パスだけstageし、設定や権限を拡張していない。補助verification-before-completion skillの読込みは工程scope guardに拒否されたため、正式execute-plan/tddの実検証を遂行した。

## Tracking / Next Phase Readiness

requirements-completedはtemplate指定のPLAN割当コピーであり、REQ-01の人間受入完了ではない。REQUIREMENTS.mdは未変更・未stage、requirements.mark-completeを呼ばない。4 manual-only flagは未検証のまま維持。旧VERIFICATIONのgaps_found/14/17を改変せず、本planの試験合格と独立phase再検証を分離する。

SUMMARYを直後にcommitした後だけ、公式trackingでROADMAP→STATEを更新する。既存dirty STATEは親のcontextを含むため全体stageせず、親へ引継ぐ。ROADMAPの本plan進捗のみ別commitする。04-07の混在破損追加・全suite・phase verifierは未実行で、親が扱う。phase.complete/次工程/board/push/PR/mergeは行わない。

## Windows / Human Flags / User Setup

E-04-01/02はunclassified/unresolved、descriptor-less禁止事項2件はmanual-only/flagged-unverifiedを保持。既存Windows証拠は**POSIX上のCRLF stream再現**であり、native Windows実測とは呼ばない。新Python/OSサポートや公開配布保証は追加しない。新しいuser setupなし。

## Self-Check: PASSED

変更3ファイルの実在と上記3task commitの現在branch ancestryをaudit.pyで実検証。final JUnit全133件と必須新群の収集・合格、公開bytes/診断/status、非破壊、通常所有fail-closed、保護対象不変を確認済み。本SUMMARYはwrite toolのverified結果と直後のcommit時実在確認で保存を確認し、その後のみtrackingへ進む。
