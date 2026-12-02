---
phase: "05"
slug: "r-f410a419-wordfreq-exclude-file-file-1-1-file"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-12-02"
---

# Phase 05 — Validation Strategy

> 実装後のNyquist自動検証監査。全4 PLAN/SUMMARY・実コード・試験・REQUIREMENTSを照合した。自動coverageの充足は人間の受容ではなく、Approvalと文意確認はpendingのまま。

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | 実測 pytest 9.2.0 / Python 3.14.9、既存pytest開発依存 |
| Config file | pyproject.toml、専用設定追加不要 |
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources.py tests/test_sources_boundary.py tests/test_tokenizer.py tests/test_aggregator.py tests/test_formatters.py tests/test_cli.py -q -p no:cacheprovider` |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` |
| Measured runtime | 今回quick 411 passed / 14.09秒、full 603 passed / 28.89秒。既存ベースラインquick 6.69秒 / full 19.07秒とは区別 |

## Sampling Rate

- 各task: 対象unit/CLIをRED→GREENで確認し、上記Quickを実行。
- 各wave: 上記Fullを実行。
- phase検証前: Full合格とhelp/README現物照合。失敗・skip・未実行を分離する。
- feedback目標: 30秒以内。追加後実測し長い場合は対象subsetへ分割、watch禁止。
- 全automatedには非ゼロ終了等の可観測なfails_whenを直後に記載する。

## Per-Task Verification Map

全8taskに自動コマンドあり。下記named nodeは実在・収集・GREENを確認した。必須15node群の直接実行は164 passed / 4.45秒、追加関連subsetは214 passed / 389 deselected / 6.81秒。fullは603 passed / 28.89秒、失敗・skip・timeoutなし。新caseが収集されない場合、既存ファイル全体がGREENでも失敗扱い。

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---|---|---|---|---|---|---|---|---|---|
| 05-01-01 | 05-01 | 1 | REQ-03, REQ-04 | T-05-01, T-05-SC | 実取得から両出力、役割分離、静的help | real CLI | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_exclude_tracer_outputs -q -p no:cacheprovider` | yes | green（自動部分） |
| 05-01-02 | 05-01 | 1 | REQ-05 | T-05-02 | README例を実行し文書と機能を分離 | real CLI/docs | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_readme_exclude_example -q -p no:cacheprovider` | yes | green（例実行、文意pending） |
| 05-02-01 | 05-02 | 2 | REQ-03 | T-05-03 | LF/行全体/casefold完全一致/除外後top | unit/CLI | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_tokenizer.py tests/test_aggregator.py tests/test_cli.py::test_exclude_semantic_matrix -q -p no:cacheprovider` | yes | green |
| 05-02-02 | 05-02 | 2 | REQ-03 | T-05-04 | 非取得/非破壊/連続呼出し独立 | unit/boundary | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources_boundary.py::test_exclusion_pipeline_purity tests/test_aggregator.py::test_excluded_count_isolation -q -p no:cacheprovider` | yes | green |
| 05-03-01 | 05-03 | 3 | REQ-03 | T-05-05, T-05-06 | 特殊対象open0、差替えread0、raw取得 | unit/bounded CLI | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources.py::test_exclusion_source_bytes tests/test_sources.py::test_exclusion_source_special_and_race tests/test_cli.py::test_exclude_acquisition_matrix -q -p no:cacheprovider` | yes | green（今回実環境、skip0） |
| 05-03-02 | 05-03 | 3 | REQ-03 | T-05-07, T-05-08 | 権限/復号/役割/失敗順、bytes不変 | unit/CLI | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources.py::test_exclusion_source_errors tests/test_cli.py::test_exclude_failure_order -q -p no:cacheprovider` | yes | green（実権限と注入を別検証） |
| 05-04-01 | 05-04 | 4 | REQ-03, REQ-04 | T-05-10, T-05-11 | 最後FILEだけ、help/空値I/O0、特殊名 | real CLI/spies | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider` | yes（追加3nodeも直接実行） | green（自動部分） |
| 05-04-02 | 05-04 | 4 | REQ-03, REQ-04, REQ-05 | T-05-02, T-05-09, T-05-12, T-05-SC | 案内保証限界/全新旧回帰/人間判断保持 | regression/docs | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` | yes（inventoryも直接実行） | green（自動部分、文意とflagsはpending） |

**fails_when（各automated共通）:** 非ゼロ終了、0件収集、新node未作成/未収集、必須行列欠落、assert不一致、timeoutは失敗。実権限/OS固有skipは理由と未検証範囲を記録し合格へ加算しない。

05-04-01が作成したnodeは `test_exclude_arguments_matrix`、`test_exclude_help_contract`、`test_exclude_version_compatibility`。既存ファイル全体コマンドに加え、この3nodeの収集を必須とする。各task内REDがWave0試験作成を所有し、別の架空scaffold工程は作らない。

## FLAGGED assumptions — spec-less fallback

| Requirement | Category | Status | Verification | Disposition |
|---|---|---|---|---|
| REQ-03 | unclassified | unresolved | null | FLAGGED、05-01〜04でcanonical仕様動作を計画するがprobe分類は解決しない |
| REQ-04 | unclassified | unresolved | null | FLAGGED、05-04-01/02へ引継ぎ |
| REQ-05 | unclassified | unresolved | null | FLAGGED、05-01-02/05-04-02へ引継ぎ |

probe coverage=applicable3/resolved0/unresolved3/unclassified3/explicit0/backstop0のまま。外部canonical specは存在するがphase SPECなし。prohibition2件は05-04 must_haves.prohibitionsへprojectProhibitionsでdescriptor-less投影し、dispositionはunverified/flagged=true。実行開始は承認bb311407b680cba47b97bac974a30b73672045eaを根拠とするが、分類・禁止事項と文意の人の判断はpending。詳細なrecall/precision監査は05-SOURCE-AUDIT.md。

## Execution dependency gate

Phase04のhuman_needed/4 flagsは未解決のまま。計画作成の完了を実装開始承認にしない。実行開始のみは承認bb311407b680cba47b97bac974a30b73672045eaと保存済み原回答で許可されている。これはPhase04受容でも、Nyquist Step4の選択でもない。各planのautonomousは許可済み実行内のtask進行のみを示す。

## Wave 0 Requirements

- [x] sources/tokenizer/aggregator/CLI既存試験へ除外caseを追加（REDと初回GREEN characterizationは各SUMMARYで区別）。
- [x] raw LF/CRLF/CR、単BOM/二重BOM/途中BOM、Unicode前後空白・非LF境界、非分割のfixture。
- [x] 通常/不在/dir/permission/decode/symlink/FIFO/deviceのfixture。既知特殊対象のopen禁止spy、差替え後read禁止・bounded timeout・finally cleanup。
- [x] help/引数不足/top不正/空値/重複前pathの取得未実行spyと実CLI証拠。
- [x] README再現例と17案内項目inventoryの独立した自動証跡。全文の文意照合は以下のmanual-onlyに残す。
- framework導入gapなし。OS固有skipは理由を記録し成功へ加算しない。

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|---|---|---|---|
| help/READMEの文意と全契約の一致 | REQ-04, REQ-05 | キーワード存在だけでは意味の正しさを証明できない | 確定仕様の案内節とD-09〜D-11を一対一照合し、再現例の実CLI結果を記録する |

## Validation Sign-Off

- [x] 全taskにautomatedとfails_when。
- [x] 3連続taskで自動検証が欠けない。
- [x] W0の必須node/fixtureが実在し、MISSING自動参照なし。
- [x] watchなし、追加後feedback実測（quick14.09秒/full28.89秒）。
- [x] 実装後監査でnyquist_compliant=true。自動coverageのみの判断であり、manual-onlyの受容とは区別。

**Approval:** pending

## 既存状態との区別

計画前調査の実測は既存197 passed / 389 passedで、その時点では除外機能未実装だった。今回は実装済みコードと新規試験を監査した別証拠である。Phase04の既存human_neededと4件未解決flagを解消した扱いにしない。Phase05受入・phase.completeへの自動遷移なし。

## Requirement Coverage Audit

監査対象HEAD: `a8ab70162a04f25840f9dc1799720fb4602066e3`。公式Step3のCOVEREDは「試験が存在し、対象動作をassertし、実行GREEN」の範囲で判定する。

| Requirement | 自動証拠 | 分類 | 自動coverage gap |
|---|---|---|---|
| REQ-03 | sourcesのbytes/special_and_race/errors、tokenizerのline_semantics、aggregatorのcontract/isolation、boundaryのpurity、CLIのtracer/semantic/acquisition/failure/arguments行列 | COVERED | なし |
| REQ-04 | CLIのhelp_contractで用途・FILE・省略/最後指定・各規則・無取得・不足優先をassert、version_compatibilityと旧回帰 | COVERED（自動部分） | なし。文意確認は既存manual-only |
| REQ-05 | README掲載shellの実行・両形式byte oracle・bytes不変、contract_inventoryの17項目欠落検知 | COVERED（自動部分） | なし。文意確認は既存manual-only |

PARTIAL/MISSINGの自動要求なしのため公式Step4のgap選択は不要、Step5の試験生成は実施せずStep6へ進んだ。既存manual-onlyを新たに選択・受容したものではない。fallback edge3件とdescriptor-less prohibition2件は分類/受容の別軸として全て未解決を維持し、REQUIREMENTSのPendingも変更しない。

実権限拒否・FIFO・device・競合も今回skipなしで実行したが、native Windows・任意device・network FS・全OSの競合排除/副作用ゼロを証明しない。通常ファイル全件メモリ利用の残留リスクと、未承認の対応版/性能/公開保証を追加しない境界を維持。

## Validation Audit 2026-12-02

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
