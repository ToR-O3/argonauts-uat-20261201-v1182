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
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider` |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` |
| Observed baseline | quick 21 passed / full 43 passed、各約1.2秒（04-RESEARCH.mdの実行記録） |
| Estimated runtime | 追加後は未測定。通常quick 30秒未満を目安、wheel群は別計測し全体gateから外さない |

## Sampling Rate

- 各task commit後: quickと変更対象のunit群。REDは狙った未実装による失敗を記録し、そのtaskのGREENまで確認。
- 各wave後: full suite、wheel/stream障害群を含める。
- 機能完了前: 全追加要求試験と既存suiteがgreen。新試験0件選択は合格としない。
- feedback latency目標: quick 30秒、wheelを含むfullは実測値を記録し、長い場合もtimeout/明示的上限を定める。

## Per-Task Verification Map

task/脅威の割当を以下に確定。すべて将来実行の対象であり、計画のschema検査を機能合格と扱わない。新対象は各task冒頭で作成してREDを確認してからGREENへ進む（別の空stub Wave 0を作らない）。共通prefixは `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、共通suffixは `-q -p no:cacheprovider`。一時出力は実行環境TMPDIR配下、build/installは承認後だけ。

| Task ID | Requirement | Secure Behavior | Test Type | Automated Target（上記prefix/suffix） | File Exists | Threat Ref | Status |
|---|---|---|---|---|---|---|---|
| 04-01-01 | REQ-01 | 実source CLI→resolver→bytes/LF→終了、所有分類先行 | subprocess/unit | `tests/test_cli.py::test_version_source_tracer tests/test_versioning.py` | CLI既存、新test/versioningはtask内作成 | T-04-01/02 | pending |
| 04-01-02 | REQ-01 | TOML/別cwd/別配布/所有全破損をfail-closed、診断1行 | unit/source subprocess | `tests/test_versioning.py tests/test_cli.py` | W0/既存 | T-04-01/02/03 | pending |
| 04-02-01 | REQ-01 | 全argv優先/終端/非対応、入力禁止子process・実FIFO timeout | subprocess/unit | `tests/test_cli.py -k version` | file既存、新ケースtask内作成 | T-04-04 | pending |
| 04-02-02 | REQ-02 / REQ-01 | 長短help/取得遅延/旧一意省略形/既存回帰 | subprocess/unit | `tests/test_cli.py` | file既存、新ケースtask内作成 | T-04-04 | pending |
| 04-03-01 | REQ-01 | write/flush/closed/short/None/stderr/cleanup障害 | stream/unit/subprocess | `tests/test_version_output.py tests/test_cli.py` | outputはtask内作成 | T-04-05/06 | pending |
| 04-03-02 | REQ-01 | 実pipe shutdownとCRLF再現対照、証拠種別区別 | real pipe/stream | `tests/test_version_output.py -k 'pipe_shutdown or newline'` | 前taskで作成 | T-04-05/06 | pending |
| 04-04-01 | REQ-01 | 導入前監査根拠の追記、build/installなし | docs | `git diff --check -- .planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VALIDATION.md`（pytest対象ではない） | 既存 | T-04-07/SC | pending |
| 04-04-02 | REQ-01 | SUS setuptoolsを人が明示承認するまで解決/導入前停止 | blocking-human | 同docs diff検査＋人の原応答が必須、automated 0だけでは未通過 | 既存 | T-04-07/SC | pending |
| 04-05-01 | REQ-01 | 実wheel build/install/所有照合、TOMLなし/異cwd | packaging/subprocess | `tests/test_version_distribution.py` | task内作成、04-04承認必須 | T-04-08/09/SC | pending |
| 04-05-02 | REQ-01 / REQ-02 | source未正規化/wheel正規化/別配布/所有破損、追加全要求＋既存全suite | full integration | `tests` | 全新対象は先行taskで作成 | T-04-01〜09/SC | pending |

各command直後のPLAN内fails_whenに非0/0件収集/契約違反を定義。必須群のskip/xfailと未承認build/installは合格にしない。timeoutはCLI 10秒、FIFO 3秒、pipe 5秒、build/install各120秒、full runner上限600秒。実測件数/時間は実行SUMMARYに残す。01/02のone-wayはD-02〜04とAD-101/103で人が既に固定した公開契約のため新規decision checkpoint不要（構造検査warningはこの根拠で説明）。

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
