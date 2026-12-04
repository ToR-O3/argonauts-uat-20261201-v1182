---
phase: "10"
slug: "r-45d9515f-wordfreq-sort-count-word-2-top-arg"
status: validated
nyquist_compliant: false
wave_0_complete: true
created: "2026-12-04"
---

# Phase 10 — Validation Strategy

実装後のNyquist監査（partial）。以下の計画時command/制約は維持し、実行証拠と未受容の手動項目を区別する。旧draftではwave_0_complete=falseだったが、3 complete SUMMARYと実collection・GREENを確認したためtrue。人間受容は未実施。

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | pytest 9.2.0（研究時の実測、対応版固定ではない） |
| Config | pyproject.toml、既存tests/ |
| Quick | `PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 PYTHONIOENCODING=utf-8 env -u FORCE_COLOR python3 -m pytest -q -p no:cacheprovider --basetemp=.planning/tmp/phase10-quick tests/test_aggregator.py tests/test_formatters.py tests/test_cli.py::test_percent_tracer_outputs tests/test_cli.py::test_min_count_tracer_outputs` |
| Full | 最新wordfreq/tests/pyproject.toml/README.md/.gitignoreを空の専用.planning/tmp配下コピーへ複写し、そのコピーで `PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 PYTHONIOENCODING=utf-8 env -u FORCE_COLOR python3 -m pytest -q -p no:cacheprovider` |
| Runtime | 研究時quick 0.55秒、full 84.23秒。将来の上限保証ではない |

## Sampling Rate

- 各taskでRED→GREEN。まず新試験を追加しcollect成功を確認してから期待動作差でREDを観測する。未作成nodeのcollection errorをREDに数えない。
- taskごとにquickと当該新群、waveごとに最新版の隔離full。古いコピーを再利用して変更前コードを検証しない。
- 各automatedには直後にfails_whenを置き、非ゼロ・0件収集・想定テスト未実行を失敗とする。
- 30秒以内の短周期群を目標に分割する。fullの実測は30秒を超えるため短周期と同一視しない。
- Phase終了検証前に全suite GREENと全specシナリオ照合が必要。

## Per-Task Verification Map

全新symbolの実装・collection・GREENは各SUMMARYに記録済み。各行は計画commandを保持し、State欄に実績を付す。今回はsort/order_words群を再実行し230 passed / 13.09s（skip/xfailなし）。全commandの直後のfails_whenはPLANに定義済み。環境は全taskでNO_COLOR=1、FORCE_COLOR除去、PYTHONIOENCODING=utf-8。

| Task ID | Wave | Requirements | Planned run command | Threat Ref | State |
|---|---|---|---|---|---|
| 10-01-01 | 1 | REQ-17/18/19 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py::test_order_words_contract tests/test_cli.py::test_sort_tracer_outputs tests/test_cli.py::test_sort_omitted_bytes tests/test_cli.py::test_percent_pipeline_wiring tests/test_cli.py::test_min_count_composition -q -p no:cacheprovider` | T-10-01/02/03/SC | PASS — implemented/collected; SUMMARY実行証拠＋今回sort/order群230 passed |
| 10-01-02 | 1 | REQ-17/18/19 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py::test_order_words_purity_isolation tests/test_cli.py::test_sort_selection_unicode tests/test_cli.py::test_sort_composition tests/test_cli.py::test_min_count_pipeline_wiring -q -p no:cacheprovider` | T-10-01/02/03/SC | PASS — implemented/collected; SUMMARY実行証拠＋今回sort/order群230 passed |
| 10-02-01 | 2 | REQ-20 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_sort_help_tracer -q -p no:cacheprovider` | T-10-04/SC | PASS — implemented/collected; SUMMARY実行証拠＋今回sort/order群230 passed |
| 10-02-02 | 2 | REQ-17/18/19/20 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_sort_argument_contract tests/test_cli.py::test_sort_parser_contract tests/test_cli.py::test_sort_help_order tests/test_cli.py::test_sort_input_failures -q -p no:cacheprovider` | T-10-04/05/06/SC | PASS — implemented/collected; SUMMARY実行証拠＋今回sort/order群230 passed |
| 10-03-01 | 3 | REQ-21 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_sort_readme_tracer tests/test_cli.py::test_readme_exclude_example -q -p no:cacheprovider` | T-10-07/08/SC | PASS — implemented/collected; SUMMARY実行証拠＋今回sort/order群230 passed |
| 10-03-02 | 3 | REQ-17/18/19/20/21 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_sort_readme_preservation tests/test_cli.py::test_sort_readme_runner_safety tests/test_cli.py::test_sort_consecutive_main -q -p no:cacheprovider` | T-10-07/08/09/SC | PASS — implemented/collected; SUMMARY実行証拠＋今回sort/order群230 passed |

追加回帰commandは10-02-02の既存test_percent_argument_tracer、10-03-02の既存percent omitted/failures/consecutiveをprior_verify_commandsから同文継承。最新隔離fullの完全commandは10-03-02、Wave1/2版は10-SOURCE-AUDIT.mdのFRESH-FULLに定義。新mktemp snapshotへ最新source/tests/README/configをcopy/cmpしてからfullを実行し、自作snapshotだけをcleanupする。旧baseline再利用は失敗。fullは長時間gateで、quickの30秒目標とは別。

全27spec scenarioの予定symbol/期待値は10-SOURCE-AUDIT.mdに対応付け済み。E-10-01〜05はすべてunclassified/unresolved/nullのflagged assumption、P-10-01/02はdescriptorless unresolved/flagged-unverified。どれも実試験合格や自動backstop解決へ昇格しない。独立checker/人間受容は後続。

## Wave 0 Requirements

- [x] order_words count/wordの非破壊・新リスト・Unicode単体群。
- [x] 両形式・割合有無・上位境界・空・除外・最小件数のCLI群。
- [x] top→order→formatterの一回呼出しspyと旧同一性試験更新。
- [x] parser/help順序と取得非到達・入力失敗の群。
- [x] README挿入部分以外の元bytes保存、見出し数不変、count/word例の独立expected bytes照合。
- framework/dependencyの新規導入なし。

## Manual-Only Verifications

機械で検証できる動作はすべて自動化する。help/READMEの案内が利用者に分かるかの人間受容は自動試験や計画checkerで代行しない。

保存済みI1最新回答は公式Step4と問い・選択肢原文が一致し、`Skip — mark manual-only`を適用した。自選ではない。

| 項目 | 手動確認内容 | 状態 |
|---|---|---|
| E-10-01〜05 | 参照のみのREQ-17〜21由来edgeの分類・検証方法を判断 | manual-only / unclassified / unresolved、verification/resolution/reason=nullを保持 |
| P-10-01 | Unicode順や出現割合を意味的重要度・言語照合・母集団確率と宣伝しないこと | manual-only / descriptorless / flagged-unverified |
| P-10-02 | 計画検査・試験合格を人間受容・公開承認・未承認のPython/OS/配布保証と宣伝しないこと | manual-only / descriptorless / flagged-unverified |
| help / README | 両mode、既定count、top後の案内文意が利用者に分かること | manual-only / pending human acceptance |

動作要求5件はCOVERED。edge5件・禁止2件・文意1群は未受容の8項目として残す。承認済み要求・仕様・設計・PLANと旧UAT/OQは変更しない。

## Validation Sign-Off

- [ ] 全taskにautomatedまたはWave0依存
- [ ] 新selectorのcollect成功・機能差RED・GREEN
- [ ] 全specシナリオとD-01〜12、回答C-01〜03を照合
- [ ] 全wave最新版full GREEN
- [ ] security ASVS L1 / block high の各threatへ試験を対応付け
- [ ] no watch mode、短周期群の実測確認
- [ ] nyquist_compliantは後続の実検証でのみtrueへ更新

**Approval:** automated validation partial; human acceptance pending。SIGN-OFFの未チェック項目は承認の代用にしない。SUMMARYに各tracerの真正RED→GREEN、全27 scenario対応、最新隔離full1900 passed/150.72sあり。Nyquist完全適合とはしない。

## Validation Audit 2026-12-04

| Metric | Count |
|---|---|
| Gaps found | 8 |
| Resolved | 0 |
| Escalated | 8 |
