---
phase: "04"
slug: "r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-02"
---

# Phase 04 — 検証戦略

計画時点の検証契約。追加試験はまだ存在せず、機能合格を表さない。

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | pytest 9.2.0（調査時の現環境） |
| Config file | 専用設定なし。既存pytestを使用 |
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider --basetemp=.planning/research-04-tmp/quick` |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider --basetemp=.planning/research-04-tmp/full` |
| Observed baseline | quick 21 passed / full 43 passed、各約1.2秒（04-RESEARCH.mdの実行記録） |
| Estimated runtime | 追加後は未測定。通常quick 30秒未満を目安、wheel群は別計測し全体gateから外さない |

## Sampling Rate

- 各task commit後: quickと変更対象のunit群。REDは狙った未実装による失敗を記録し、そのtaskのGREENまで確認。
- 各wave後: full suite、wheel/stream障害群を含める。
- 機能完了前: 全追加要求試験と既存suiteがgreen。新試験0件選択は合格としない。
- feedback latency目標: quick 30秒、wheelを含むfullは実測値を記録し、長い場合もtimeout/明示的上限を定める。

## Per-Task Verification Map

計画分割後のtask IDと脅威IDはplannerが確定する。下記は振り分けるべき全検証領域で、現在の実行結果ではない。

| 領域 | Requirement | Secure Behavior | Test Type | Automated Command（新対象は作成後） | File Exists | Status |
|---|---|---|---|---|---|---|
| CLI tracer・優先・境界・入力禁止 | REQ-01 | argv先行分岐、FIFO待機なし、bytes/LF/終了 | subprocess/unit | `python3 -m pytest tests/test_cli.py -k version -q` | file既存、ケースW0 | pending |
| source/配布resolver | REQ-01 | cwd/別配布混入拒否、所有曖昧/破損でfail-closed、制御文字拒否 | unit/source integration | `python3 -m pytest tests/test_versioning.py -q` | W0 | pending |
| 通常wheel | REQ-01 | 実wheelの所有一致、TOMLなし、正規化版を正しく表示 | packaging integration | `python3 -m pytest tests/test_version_distribution.py -q` | W0 | pending |
| 出力障害・終了時flush・Windows再現 | REQ-01 | EPIPE stderr空/終了1、他障害診断1行/終了1、CRなし | stream/unit/subprocess | `python3 -m pytest tests/test_version_output.py -q` | W0 | pending |
| helpと既存回帰 | REQ-02 / REQ-01 | 取得遅延、既存案内/省略形/集計/エラー維持 | subprocess/unit | `python3 -m pytest tests -q` | 既存43件のみ合格、新ケースW0 | pending |

## Wave 0 Requirements

- [ ] 版専用bytes subprocess helperと全引数優先/境界ケースを追加する。
- [ ] tests/test_versioning.py、tests/test_version_distribution.py、tests/test_version_output.pyを作成する（提案配置。plannerが最終確定）。
- [ ] 隔離ソース、偽同名配布、異cwd、壊れたmetadata、stream障害のfixtureを用意する。
- [ ] 通常wheelのbuild/backend準備。setuptoolsは既存build依存だが研究のlegitimacy seamがSUS（unknown-downloads）を返したため、導入前にcheckpoint:human-verifyを置く。現在承認済みとはしない。
- [ ] 新ケース収集件数とquick/full実測時間を記録する。

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|---|---|---|---|
| SUS既存build依存の導入前確認 | REQ-01のwheel検証の前提 | 研究規約のhuman gate。人の承認を代行しない | 公式PyPI/setuptools repoとunknown-downloads判定を提示し、導入承認後のみ環境を準備 |

公開動作はすべて自動化する。WindowsのLFは契約で許されたCRLF再現stream試験または実機結果で確認し、証拠種別を明記する。POSIXだけをWindows実測と呼ばない。

## Validation Sign-Off

- [ ] 全taskがautomated verifyまたは明示Wave 0依存を持つ
- [ ] automated verifyなしのtaskが3つ連続しない
- [ ] Wave 0が全新規参照を作成し、空stubのまま残さない
- [ ] watch modeなし
- [ ] 各commandに隣接するfails_whenで非0/0件収集等を定義
- [ ] quick latency実測とfullの上限を記録
- [ ] nyquist_compliantは実行監査で確認した後だけtrueにする

**Approval:** pending（計画用draft。機能検証は未実施）
