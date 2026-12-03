---
phase: "07"
slug: "r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top"
status: verified
threats_open: 0
threats_total: 7
threats_closed: 7
asvs_level: 1
block_on: high
register_authored_at_plan_time: true
created: "2026-12-03"
---

# Phase 07 — Security

公式secure-phaseのState B、計画時STRIDE registerのL1現物照合。全3 PLANのT-07-SC共有予約を重複排除し、7件を監査した。安全認証や未分類edgeの受容ではない。

## Trust Boundaries

| Boundary | Description | Data Crossing |
|---|---|---|
| argv → parser → acquisition | 標準int解析・下限検査後のみファイルへ到達 | 利用者の数値・パス |
| input/exclusion → count → filter → top | 正規化済み語とCounterは呼出しごとに独立 | UTF-8本文・除外集合・件数 |
| README → test subprocess | 原文の固定allowlist以外は実行しない | command・sample・期待bytes |
| fixture → build backend/local target | 保存済み承認範囲の隔離buildと正確なlocal wheelのみ | setuptools backend、wheel |

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|---|---|---|---|---|---|---|
| T-07-01 | Tampering | filter_counts/main | medium | mitigate | aggregator.py:21–23は新Counter、__main__.py:140–145はcount→filter→top。test_min_count_filter_purity_isolation / pipeline_wiringのsnapshotと実delegateで確認 | closed |
| T-07-02 | Tampering | README再現 | high | mitigate | test_cli.py:394–438の固定command/入力/期待bytes検査、shlex.split・shell=False、lexists・xb・別コピー・finally。test_min_count_readme_safetyの18対照 | closed |
| T-07-03 | Information disclosure | main引数/help終端 | medium | mitigate | __main__.py:120–139のtop→min_count→空FILE→除外→入力。test_min_count_invalid_arguments / argument_precedence / help_contract / version_compatibilityが非到達と唯一診断を確認 | closed |
| T-07-04 | Denial of Service | int変換 | medium | mitigate | 標準type=intのまま独自上限解除なし。test_cli.py:788–802の子runtime4300確認、5000桁拒否・timeout10。parser_contractもGREEN | closed |
| T-07-05 | Information disclosure | FileSource/main診断 | medium | mitigate | test_min_count_input_failure_tracer / input_failure_matrixの実失敗・PermissionError注入・空stdout・対象/原因診断・下流非到達。全実権限ケースもskipなし | closed |
| T-07-06 | Tampering | 連続mainとREADME再現 | medium | mitigate | test_min_count_composition / consecutive_mainの入力snapshotとCounter分離、readme_safetyの既存sentinel保持/異常時cleanup | closed |
| T-07-SC | Tampering | npm/pip/cargo installs | high | mitigate | 新依存追加なし。07-03-SUMMARYの保存済み限定承認記録とtest_version_distribution.py:19–64のclean環境・download禁止・公式PyPI build・正確なlocal wheelのno-index/no-deps target installを照合 | closed |

## Execution Evidence

2026-12-03、`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` は **1067 passed in 72.33s**、skipなし。配布試験を除外していない。L1/high、計画時registerあり・全mitigation現物あり・open=0なので公式Step3のshort-circuitによりStep6へ進む。新脅威の探索やriskの人間代理受容は行わない。

## Accepted Risks Log

No accepted risks. setuptoolsのSUS / unknown-downloads分類は維持する。既存隔離build/installの限定承認はpackage安全性認定や用途拡大ではない。T-07-SCのclosedはここで要求された実行境界の充足だけを意味する。

E-07-01〜04、PRD A1、Phase06六件pendingとPhase04/05のhuman_neededは本security registerと別であり、未受容のまま。

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|---|---|---|---|---|
| 2026-12-03 | 7 | 7 | 0 | argonauts-uat-builder / official secure-phase L1 |

## Sign-Off

- [x] All threats have a disposition.
- [x] No newly accepted risks.
- [x] threats_open: 0 confirmed.
- [x] status: verified.

**Approval:** automated L1 mitigation verification only; human acceptance remains pending.
