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

計画作成後にtask IDとThreat Refを確定する。下記は落としてはいけない振舞いの割当であり、機能合格記録ではない。

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---|---|---|---|---|---|---|---|---|---|
| tracer（計画で確定） | 未確定 | 1 | REQ-03 | 計画で確定 | 通常除外から両出力へ | real CLI/unit | `python3 -m pytest tests/test_cli.py tests/test_sources.py tests/test_tokenizer.py tests/test_aggregator.py -q` | 既存ファイル、新case W0 | pending |
| 取得境界（計画で確定） | 未確定 | 後続 | REQ-03 | 計画で確定 | FIFO/deviceをopen前拒否、失敗2と入力1を分離、descriptor解放 | unit/bounded CLI | `python3 -m pytest tests/test_sources.py tests/test_cli.py -q` | 既存ファイル、新case W0 | pending |
| 意味境界（計画で確定） | 未確定 | 後続 | REQ-03 | 計画で確定 | casefold完全一致、非破壊、LF限定・BOM1つ・行非分割 | unit/CLI | `python3 -m pytest tests/test_tokenizer.py tests/test_aggregator.py tests/test_cli.py -q` | 既存ファイル、新case W0 | pending |
| 案内（計画で確定） | 未確定 | 後続 | REQ-04, REQ-05 | 計画で確定 | help時I/Oなし、正しい案内と再現例 | real CLI/docs | `python3 -m pytest tests/test_cli.py -q` | 既存ファイル、新case W0 | pending |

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
