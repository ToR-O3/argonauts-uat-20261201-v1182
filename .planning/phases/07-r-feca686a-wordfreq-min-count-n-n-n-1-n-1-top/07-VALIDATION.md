---
phase: "07"
slug: "r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-03"
---

# Phase 07 — Validation Strategy

> 計画工程で作成した実行時フィードバック契約。新機能の実装・検証合格はまだ記録しない。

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

## Per-Task Verification Map

計画担当がPLANの具体task名・検証コマンドと整合させる。以下は未実装試験の予定でありGREENではない。

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---|---|---|---|---|---|---|---|---|---|
| planで確定 | basic vertical slice | planで確定 | REQ-08, REQ-09 | planで一意化 | 元Counter非破壊、計数→選別→top | unit + CLI bytes | aggregator/CLIのmin_count試験（PLANで具体化） | 配置先あり・新規試験W0 | pending |
| planで確定 | arguments/help slice | planで確定 | REQ-08, REQ-10 | planで一意化 | 引数失敗時I/Oなし・整数制限維持 | subprocess + guards | 引数・helpのmin_count試験（PLANで具体化） | 配置先あり・新規試験W0 | pending |
| planで確定 | README slice | planで確定 | REQ-11 | planで一意化 | 既存sample保護・必ず後始末 | docs integration | README原文再現試験（PLANで具体化） | 配置先あり・新規試験W0 | pending |

## Wave 0 Requirements

- [ ] tests/test_aggregator.py: filter_countsの包含・新Counter・非破壊・空・呼出し分離をREDから追加。
- [ ] tests/test_cli.py: 段順観測、両形式、既定/明示1、全数値境界、重複、省略形、優先順、取得失敗、help順序をREDから追加。
- [ ] tests/test_cli.py等の既存規約内: README原文のUsage・説明句・コマンド・期待バイト抽出と安全な再現を追加。
- framework導入不要。新しいtest nodeが作成予定であることをPLANのfiles_modified/Artifactsに明示する。

## Manual-Only Verifications

新機能動作は自動検証可能。Phase06のhuman_needed・未受容事項は別に残し、計画や自動試験の合格で受容済みに変えない。権限拒否の実環境skipは注入試験と区別し、skip自体を成功証拠にしない。

## Validation Sign-Off

- [ ] 全taskにautomated verifyと即後のfails_whenがある。
- [ ] 連続3taskの検証空白なし。
- [ ] 新規test nodeはtaskで作成し0件選択を拒否する。
- [ ] watch-modeなし。
- [ ] 計画後にtask mapを確定し、実行後の実測で更新する。
- [ ] nyquist_compliantは独立validate-phaseが判断する（本工程ではfalse維持）。

**Approval:** pending
