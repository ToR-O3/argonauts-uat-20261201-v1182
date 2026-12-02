---
phase: "05"
slug: "r-f410a419-wordfreq-exclude-file-file-1-1-file"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-02"
---

# Phase 05 — Validation Strategy

> 実装時の検証契約。計画工程では新機能の試験を作成・実行しない。実装結果による承認はpending。

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | 実測 pytest 9.2.0 / Python 3.14.9、既存pytest開発依存 |
| Config file | pyproject.toml、専用設定追加不要 |
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources.py tests/test_sources_boundary.py tests/test_tokenizer.py tests/test_aggregator.py tests/test_formatters.py tests/test_cli.py -q -p no:cacheprovider` |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` |
| Estimated runtime | 既存ベースライン quick 6.69秒 / full 19.07秒。追加後未測定 |

## Sampling Rate

- 各task: 対象unit/CLIをRED→GREENで確認し、上記Quickを実行。
- 各wave: 上記Fullを実行。
- phase検証前: Full合格とhelp/README現物照合。失敗・skip・未実行を分離する。
- feedback目標: 30秒以内。追加後実測し長い場合は対象subsetへ分割、watch禁止。
- 全automatedには非ゼロ終了等の可観測なfails_whenを直後に記載する。

## Per-Task Verification Map

各taskの既存試験ファイルに新caseを作成する。下記nodeは全てpending_creationであり、計画工程では存在/合格を主張しない。新caseが収集されない場合、既存ファイル全体がGREENでも失敗扱い。

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---|---|---|---|---|---|---|---|---|---|
| 05-01-01 | 05-01 | 1 | REQ-03, REQ-04 | T-05-01, T-05-SC | 実取得から両出力、役割分離、静的help | real CLI | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_exclude_tracer_outputs -q -p no:cacheprovider` | tests/test_cli.py既存、node pending_creation | pending |
| 05-01-02 | 05-01 | 1 | REQ-05 | T-05-02 | README例を実行し文書と機能を分離 | real CLI/docs | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_readme_exclude_example -q -p no:cacheprovider` | 既存、node pending_creation | pending |
| 05-02-01 | 05-02 | 2 | REQ-03 | T-05-03 | LF/行全体/casefold完全一致/除外後top | unit/CLI | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_tokenizer.py tests/test_aggregator.py tests/test_cli.py::test_exclude_semantic_matrix -q -p no:cacheprovider` | 既存、node pending_creation | pending |
| 05-02-02 | 05-02 | 2 | REQ-03 | T-05-04 | 非取得/非破壊/連続呼出し独立 | unit/boundary | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources_boundary.py::test_exclusion_pipeline_purity tests/test_aggregator.py::test_excluded_count_isolation -q -p no:cacheprovider` | 既存、node pending_creation | pending |
| 05-03-01 | 05-03 | 3 | REQ-03 | T-05-05, T-05-06 | 特殊対象open0、差替えread0、raw取得 | unit/bounded CLI | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources.py::test_exclusion_source_bytes tests/test_sources.py::test_exclusion_source_special_and_race tests/test_cli.py::test_exclude_acquisition_matrix -q -p no:cacheprovider` | 既存、node pending_creation | pending |
| 05-03-02 | 05-03 | 3 | REQ-03 | T-05-07, T-05-08 | 権限/復号/役割/失敗順、bytes不変 | unit/CLI | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources.py::test_exclusion_source_errors tests/test_cli.py::test_exclude_failure_order -q -p no:cacheprovider` | 既存、node pending_creation | pending |
| 05-04-01 | 05-04 | 4 | REQ-03, REQ-04 | T-05-10, T-05-11 | 最後FILEだけ、help/空値I/O0、特殊名 | real CLI/spies | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider` | 既存、新3node pending_creation | pending |
| 05-04-02 | 05-04 | 4 | REQ-03, REQ-04, REQ-05 | T-05-02, T-05-09, T-05-12, T-05-SC | 案内保証限界/全新旧回帰/人間判断保持 | regression/docs | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` | 既存、新機能未実行 | pending |

**fails_when（各automated共通）:** 非ゼロ終了、0件収集、新node未作成/未収集、必須行列欠落、assert不一致、timeoutは失敗。実権限/OS固有skipは理由と未検証範囲を記録し合格へ加算しない。

05-04-01が作るnodeは `test_exclude_arguments_matrix`、`test_exclude_help_contract`、`test_exclude_version_compatibility`。既存ファイル全体コマンドに加え、この3nodeの収集を必須とする。各task内REDがWave0試験作成を所有し、別の架空scaffold工程は作らない。

## FLAGGED assumptions — spec-less fallback

| Requirement | Category | Status | Verification | Disposition |
|---|---|---|---|---|
| REQ-03 | unclassified | unresolved | null | FLAGGED、05-01〜04でcanonical仕様動作を計画するがprobe分類は解決しない |
| REQ-04 | unclassified | unresolved | null | FLAGGED、05-04-01/02へ引継ぎ |
| REQ-05 | unclassified | unresolved | null | FLAGGED、05-01-02/05-04-02へ引継ぎ |

probe coverage=applicable3/resolved0/unresolved3/unclassified3/explicit0/backstop0のまま。外部canonical specは存在するがphase SPECなし。prohibition2件は05-04 must_haves.prohibitionsへprojectProhibitionsでdescriptor-less投影し、dispositionはunverified/flagged=true。実行承認と人の判断はpending。詳細なrecall/precision監査は05-SOURCE-AUDIT.md。

## Execution dependency gate

Phase04依存とhuman_needed/4 flagsは未解決のまま。計画作成の完了を実装開始承認にしない。依存解除の明示原記録がなければ実行担当は親へ返す。各planのautonomousは許可済み実行内のtask進行のみを示す。

## Wave 0 Requirements

- [ ] sources/tokenizer/aggregator/CLI既存試験へ除外caseを追加（各tracer/拡張taskのREDが所有）。
- [ ] raw LF/CRLF/CR、単BOM/二重BOM/途中BOM、Unicode前後空白・非LF境界、非分割のfixture。
- [ ] 通常/不在/dir/permission/decode/symlink/FIFO/deviceのfixture。既知特殊対象のopen禁止spy、差替え後read禁止・bounded timeout・finally cleanup。
- [ ] help/引数不足/top不正/空値/重複前pathの取得未実行spyと実CLI証拠。
- [ ] README再現例と全説明対照の独立した証跡。
- framework導入gapなし。OS固有skipは理由を記録し成功へ加算しない。

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|---|---|---|---|
| help/READMEの文意と全契約の一致 | REQ-04, REQ-05 | キーワード存在だけでは意味の正しさを証明できない | 確定仕様の案内節とD-09〜D-11を一対一照合し、再現例の実CLI結果を記録する |

## Validation Sign-Off

- [ ] 全taskにautomatedまたはW0依存とfails_when。
- [ ] 3連続taskで自動検証が欠けない。
- [ ] W0が全MISSING参照を包含。
- [ ] watchなし、追加後feedback実測。
- [ ] 実装後にnyquist_compliantを判断する。計画時はfalseを維持。

**Approval:** pending

## 既存状態との区別

調査担当の実測は既存197 passed / 389 passed。除外機能は未実装。Phase 4の既存human_neededと4件未解決flagを本計画で解消した扱いにしない。Phase 05計画完了後に実装へ自動遷移しない。
