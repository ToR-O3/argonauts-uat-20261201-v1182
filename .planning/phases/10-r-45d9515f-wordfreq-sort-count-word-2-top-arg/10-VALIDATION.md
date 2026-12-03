---
phase: "10"
slug: "r-45d9515f-wordfreq-sort-count-word-2-top-arg"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-04"
---

# Phase 10 — Validation Strategy

計画段階の契約。新機能の試験実装・機能合格・人間受容は未実施。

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

最終task番号・新selector・Threat Refはplannerが計画と同時に具体化し、未作成試験はWave 0依存と明記する。

| Scope | Requirements | Secure behavior | Type | Existing command target | State |
|---|---|---|---|---|---|
| count/word純粋段とCLI tracer | REQ-17, REQ-18, REQ-19 | 新リスト・元リスト不変・上位集合保存 | unit/CLI | tests/test_aggregator.py、tests/test_cli.py | 新sort群はW0、pending |
| 段順・割合・閾値・Unicode | REQ-17, REQ-18, REQ-19 | 分母/丸め/選択集合とbytes維持、一回order合成 | CLI/wiring | tests/test_cli.py、tests/test_formatters.py | 新群とspy更新はW0、pending |
| 引数/help・入力失敗 | REQ-17, REQ-20 | 不正値/値欠落の終了2、入力非取得、InputError終了1 | CLI/spy | tests/test_cli.py | 新sort群はW0、pending |
| README既存節追記・両例 | REQ-21 | shellなし、安全なfixture、既存本文/空行保持 | docs/CLI | tests/test_cli.py | 新群はW0、pending |

## Wave 0 Requirements

- [ ] order_words count/wordの非破壊・新リスト・Unicode単体群。
- [ ] 両形式・割合有無・上位境界・空・除外・最小件数のCLI群。
- [ ] top→order→formatterの一回呼出しspyと旧同一性試験更新。
- [ ] parser/help順序と取得非到達・入力失敗の群。
- [ ] README挿入部分以外の元bytes保存、見出し数不変、count/word例の独立expected bytes照合。
- framework/dependencyの新規導入なし。

## Manual-Only Verifications

機械で検証できる動作はすべて自動化する。help/READMEの案内が利用者に分かるかの人間受容は自動試験や計画checkerで代行しない。

## Validation Sign-Off

- [ ] 全taskにautomatedまたはWave0依存
- [ ] 新selectorのcollect成功・機能差RED・GREEN
- [ ] 全specシナリオとD-01〜12、回答C-01〜03を照合
- [ ] 全wave最新版full GREEN
- [ ] security ASVS L1 / block high の各threatへ試験を対応付け
- [ ] no watch mode、短周期群の実測確認
- [ ] nyquist_compliantは後続の実検証でのみtrueへ更新

**Approval:** pending（計画のみ）
