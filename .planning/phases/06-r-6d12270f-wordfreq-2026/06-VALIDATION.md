---
phase: "06"
slug: "r-6d12270f-wordfreq-2026"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-03"
---

# Phase 06 — Validation Strategy

計画段階の検証契約。新機能の実装・試験実行済みを意味しない。

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | pytest 9.2.0（研究時実測、版固定の要求なし） |
| Config file | pyproject.toml（既存。pytestはCLI指定） |
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_tokenizer.py tests/test_cli.py -q -p no:cacheprovider` |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` |
| Observed runtime | Quick既存353件は14.99秒。新試験追加後の所要時間は未計測 |

この工程内で既存試験を再実行する場合のみ `.planning/research/06-test-tmp` を専用TMPDIR/basetempとして使い、製品コード・試験を編集しない。将来の実装工程の試験はその工程の許可範囲を使う。

## Sampling Rate

- 各タスク：対象のunit/CLI試験、タスクcommit後にQuick。
- 各wave：Full。
- 独立検証前：新しい受入試験とFullの合格が必要。
- フィードバック目標：Quick30秒以内（追加後に再計測し、超えるならunit/CLIで分割）。性能保証ではない。
- 実行コマンドごとに直後の `<fails_when>` へ非ゼロ終了・未収集等の観測可能な失敗条件を記す。

## Per-Task Verification Map

計画確定時にplannerが実際のTask ID、Threat Ref、具体的なtest nodeへ同期する。

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---|---|---|---|---|---|---|---|---|---|
| tracer（仮） | 01 | 1 | REQ-06, REQ-07 | 確定時採番 | CLIだけが正規化後選別を合成、FILE除外維持 | unit/integration | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider` | 既存ファイル、新ケースはW0 | pending |
| Unicode/出力（仮） | 確定時採番 | tracer後 | REQ-06, REQ-07 | 確定時採番 | 数字分岐・再正規化なし、bytes契約 | unit/integration | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_tokenizer.py tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider` | 新ケースはW0 | pending |
| CLI境界（仮） | 確定時採番 | tracer後 | REQ-06 | 確定時採番 | 引数/help時無取得、stdout結果混入なし | integration/spy | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider` | 新ケースはW0 | pending |

## Wave 0 Requirements

- [ ] 新filter APIの境界・空・順序・重複・遅延・単一走査・非破壊・独立性・再正規化なしの試験。
- [ ] CLI両形式、任意/反復、Unicode/数字、top、strict bytes、空、引数・help・取得禁止の試験。
- [ ] G2回答による限定上書き：完全一致 `--exclude FILE` 維持、FILE欠落終了2、曖昧 `--ex` 終了2、一意な短語prefix成功、FILE除外併用。
- frameworkの新規導入は不要。W0は各実装タスクのRED段階に含め、tracerの前に横断的な実装をしない。

## Manual-Only Verifications

新機能の動作契約は自動検証可能。PRDの任意選択に関する未確認仮定の来歴と、Phase04/05の既存人間確認待ちは別管理し、試験合格で受容済みに変えない。

## Validation Sign-Off

- [ ] 全taskにautomated検証またはW0依存。
- [ ] 3連続taskで検証欠落しない。
- [ ] W0で未作成test参照を用意。
- [ ] watchフラグなし。
- [ ] 新試験のフィードバック時間を計測。
- [ ] 独立validate-phase前にnyquist_compliantをtrueにしない。

**Approval:** pending（計画のみ）
