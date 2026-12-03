---
phase: "07"
slug: "r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top"
status: validated
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-03"
---

# Phase 07 — Validation Strategy

> 実装後Nyquist監査。具体動作は自動試験で確認済みだが、未分類edge四件は保存済み回答に従いmanual-onlyとして保持する。人の受容は未実施。

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | pytest 9.2.0（調査時実測）、既存基盤を継続 |
| Config file | pyproject.toml（開発依存pytest、追加導入なし） |
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -k 'test_count_words_counts_an_iterator or test_top_words or test_default_text_normalizes_sorts_and_limits_to_ten or test_top_zero_is_usage_error_before_input_read or test_empty_file_is_success' -q -p no:cacheprovider` |
| Focused command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider` |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` |
| Measured baseline runtime | quick 1.00秒（8件）、focused 36.88秒（508件）、full 68.13秒（788件）。新規試験は未実測 |

作業中のtmp_path等は管理されたTMPDIRを使う。製品Python/OSの対応保証を追加しない。

## Sampling Rate

- 各task commit: quickと当該taskの新規対象試験を実行。セレクタ0件・非0終了は不合格。
- tracer試験が合格するまで同planの拡張taskへ進まない。
- 各wave: focusedを実行。最終waveとverify前: fullを実行。
- 最大フィードバック目標: taskの小分け試験30秒以内。fullは現状約68秒で、未測定の新規試験時間を保証しない。
- 07-01-02のtask固有フィードバックはV12（新規5 node）を追加・修正の都度先行実行し、wave末の必須focused回帰V2と区別する。V12の収集件数と実経過時間は実装後に測定し、30秒超過は目標未達として報告、全ケースを保持したnode単位の小分け実行も再測定する。既存quick smokeでmin_count契約を代替しない。

## Per-Task Verification Map

全8 taskの新nodeを現物へ照合し、2026-12-03のfull再実行で1067 passed in 72.33s、skipなし。各taskの当初RED/GREEN・実測は対応SUMMARYを参照する。

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---|---|---|---|---|---|---|---|---|---|
| 07-01-01 | 07-01 | 1 | REQ-08/09/10/11 | T-07-01/02 | 新Counter・実CLI・原文README | unit + CLI/docs | V1 | 作成済み・full実行確認 | COVERED |
| 07-01-02 | 07-01 | 1 | REQ-08/09 | T-07-01 | 純粋/非破壊・実delegate段順 | unit + CLI | V12（task固有）→V2（wave末必須） | 作成済み・full実行確認 | COVERED |
| 07-02-01 | 07-02 | 2 | REQ-08/09 | T-07-03 | 不正引数を取得前に終端・診断唯一性 | CLI + guards | V3→V4 | 作成済み・full実行確認 | COVERED |
| 07-02-02 | 07-02 | 2 | REQ-08 | T-07-04 | 標準intと子4300桁制限維持 | CLI + parser | V5 | 作成済み・full実行確認 | COVERED |
| 07-02-03 | 07-02 | 2 | REQ-08/10 | T-07-03 | help/version終端でnew filter未到達 | CLI + guards | V6→V2 | 作成済み・full実行確認 | COVERED |
| 07-03-01 | 07-03 | 3 | REQ-08 | T-07-05 | decode tracer→全取得失敗・permission対照 | CLI + source | V7→V8 | 作成済み・full実行確認 | COVERED |
| 07-03-02 | 07-03 | 3 | REQ-08/09 | T-07-06 | short/FILE合成・連続main分離 | CLI + spy | V9 | 作成済み・full実行確認 | COVERED |
| 07-03-03 | 07-03 | 3 | REQ-08/09/11 | T-07-02/06/SC | README保護/finally・承認済み隔離回帰 | docs + full | V10→V2→V11 | 作成済み・full実行確認 | COVERED |

### Exact verification IDs（計画時コマンドを保存、対応nodeは実装・実行済み）

各commandはリポジトリrootで実行。新nodeは指定task冒頭で作成し、選択0件/非0は不合格。task XMLには各automatedの直後にfails_whenを記載。V3/V7は行列を追加する前の単独tracerでありGREEN再実行後だけ展開する。

| ID | Automated command |
|---|---|
| V1 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_min_count_tracer_outputs tests/test_aggregator.py::test_min_count_filter_boundary tests/test_cli.py::test_min_count_readme_example -q -p no:cacheprovider` |
| V2 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider` |
| V3 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_min_count_argument_tracer -q -p no:cacheprovider` |
| V4 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_min_count_invalid_arguments tests/test_cli.py::test_min_count_argument_precedence -q -p no:cacheprovider` |
| V5 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_min_count_numeric_forms tests/test_cli.py::test_min_count_abbreviations tests/test_cli.py::test_min_count_repeated_arguments tests/test_cli.py::test_min_count_huge_decimal tests/test_cli.py::test_min_count_parser_contract -q -p no:cacheprovider` |
| V6 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_min_count_help_contract tests/test_cli.py::test_min_count_version_compatibility -q -p no:cacheprovider` |
| V7 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_min_count_input_failure_tracer -q -p no:cacheprovider` |
| V8 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_min_count_input_failure_matrix -q -p no:cacheprovider` |
| V9 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_min_count_composition tests/test_cli.py::test_min_count_consecutive_main -q -p no:cacheprovider` |
| V10 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_min_count_readme_example tests/test_cli.py::test_min_count_readme_safety -q -p no:cacheprovider` |
| V11 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` |
| V12 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py::test_min_count_filter_contract tests/test_aggregator.py::test_min_count_filter_purity_isolation tests/test_cli.py::test_min_count_output_matrix tests/test_cli.py::test_min_count_default_compatibility tests/test_cli.py::test_min_count_pipeline_wiring -q -p no:cacheprovider` |

V12の新5 nodeは07-01-02で作成済み。実装時の個別実測は07-01-SUMMARY、今回の実行証拠は配布群を含むfull1067件/72.33秒。全nodeを保持し、既存quickでmin_count契約を代替していない。

V11は実行runner timeout600秒、既存配布fixtureの120秒timeoutとCLI10秒を維持。全回帰は既存setuptools隔離backend解決/ローカルwheel target installを伴う。07-03-03のread_firstにある04-04-SUMMARY/04-VALIDATIONの保存済み人間限定承認、公式取得元、現物fixture/環境を実行前に照合する。同用途のみ、SUS/unknown-downloads維持。新package/用途拡大/前提不成立は導入前blocking-human停止し、配布群を除外してfull合格にしない。

## Wave 0 Requirements

- [ ] tests/test_aggregator.py: filter_countsの包含・新Counterを未実装から真正RED→GREENで追加。非破壊・空・呼出し分離も先に試験を書き、先行tracer実装で初回GREENならその事実を記録する。
- [ ] tests/test_cli.py: 段順観測、両形式、既定/明示1、全数値境界、重複、省略形、優先順、取得失敗、help順序を実装より先に追加。未実装契約は真正RED→GREEN、先行tracerで既に成立した境界は初回GREENのcharacterizationとして記録し偽REDにしない。
- [ ] tests/test_cli.py等の既存規約内: README原文のUsage・説明句・コマンド・期待バイト抽出と安全な再現を追加。
- framework導入不要。新しいtest nodeが作成予定であることをPLANのfiles_modified/Artifactsに明示する。

## Manual-Only Verifications

新機能動作は自動検証可能。Phase06のhuman_needed・未受容事項は別に残し、計画や自動試験の合格で受容済みに変えない。権限拒否の実環境skipは注入試験と区別し、skip自体を成功証拠にしない。

公式Step4の原文質問 `Call AskUserQuestion with gap table and options:` と選択肢 `Fix all gaps` / `Skip — mark manual-only` / `Cancel` が一致する最新I1回答、`Skip — mark manual-only` を適用。監査の不足4件をここへ記録し、分類・verification・resolution・reason自体は変更しない。

| Gap | Requirement | Automated behavior | Manual-onlyの確認対象 | Status |
|---|---|---|---|---|
| E-07-01 | REQ-08 | CLI頻度・引数・取得失敗はCOVERED | 参照のみの要求文から抽出された未分類edgeの妥当性 | unclassified / unresolved / verification=null |
| E-07-02 | REQ-09 | 省略/1・純粋API・合成はCOVERED | 同上 | unclassified / unresolved / verification=null |
| E-07-03 | REQ-10 | help/version終端はCOVERED | 同上 | unclassified / unresolved / verification=null |
| E-07-04 | REQ-11 | README原文・安全再現はCOVERED | 同上 | unclassified / unresolved / verification=null |

4 requirementの具体動作はGREEN、分類の検証はPARTIAL。手動確認を飛ばす選択は受容・分類済みへの昇格ではない。nyquist_compliant=false / wave_0_complete=falseを保守的に維持する。

## Validation Sign-Off

- [ ] 全taskにautomated verifyと即後のfails_whenがある。
- [ ] 連続3taskの検証空白なし。
- [ ] 新規test nodeはtaskで作成し0件選択を拒否する。
- [ ] watch-modeなし。
- [ ] 計画後にtask mapを確定し、実行後の実測で更新する。
- [ ] nyquist_compliantは独立validate-phaseが判断する（本工程ではfalse維持）。

**Approval:** automated audit validated (partial); human acceptance pending. 上の計画時チェックリストは履歴であり、動作合格を人の受容には読み替えない。

## Validation Audit 2026-12-03

| Metric | Count |
|---|---|
| Gaps found | 4 |
| Resolved | 0 |
| Escalated | 4 |
