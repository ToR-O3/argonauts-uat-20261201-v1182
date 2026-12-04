---
phase: "10"
slug: "r-45d9515f-wordfreq-sort-count-word-2-top-arg"
status: verified
threats_open: 0
asvs_level: 1
register_authored_at_plan_time: true
created: "2026-12-04"
---

# Phase 10 — Security

## Trust Boundaries

| Boundary | Description | Data Crossing |
|---|---|---|
| argv→parser | 未検証値をchoicesで検証、help/引数失敗は取得前に終端 | mode/整数/path |
| files→Counter | 既存UTF-8取得・除外・正規化を維持 | ローカル入力 |
| top→order→formatter | 選択後に表示順だけを変更、全Counter分母を維持 | pairs/count/total |
| README→test runner | 独立argv許可リスト、排他作成、shell=False | 文書由来argvと一時入力 |
| tree→snapshot | 毎wave新規copyの比較後のみfull試験 | 最新source/tests/config |

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation / evidence | Status |
|---|---|---|---|---|---|---|
| T-10-01 | Tampering | order_words | medium | mitigate | aggregator.py:31-35、新listと非破壊、test_order_words_contract/purity_isolation | closed |
| T-10-02 | Tampering | main composition | medium | mitigate | __main__.py:161-166、total→filter/top→order一回→formatter、test_sort_composition/consecutive_main | closed |
| T-10-03 | Information Disclosure | text/JSON | low | mitigate | formatter本体非変更、test_sort_selection_unicode/omitted_bytesで列・キー・LF | closed |
| T-10-04 | Information Disclosure | parse→acquisition | medium | mitigate | __main__.py:138-157、test_sort_help_tracer/help_orderの取得禁止spy | closed |
| T-10-05 | Tampering | choices/repetition | medium | mitigate | __main__.py:95-99,139、単一store/choices、test_sort_argument_contract/parser_contract | closed |
| T-10-06 | Information Disclosure | InputError | medium | mitigate | __main__.py:153-157、test_sort_input_failuresの実例外・空stdout/同stderr/tracebackなし | closed |
| T-10-07 | Tampering / Elevation | README runner | high | mitigate | tests/test_cli.py:143-168、固定argv検証後のみshell=False、test_sort_readme_runner_safetyのbad argv非実行 | closed |
| T-10-08 | Tampering | fixtures/README | medium | mitigate | tests/test_cli.py:151-168、lexists/xb/createdのみunlink、preservation全bytesとrunner既存file/link保護 | closed |
| T-10-09 | Repudiation / Tampering | regression evidence | medium | mitigate | 3 SUMMARYのfresh copy/cmp・全suite実績、10-03は1900 collected/passed、元tree manifest不変。今回の独立再検証も230 passed | closed |
| T-10-SC | Tampering | package installs | high | mitigate | git diff b6934bf -- pyproject.toml .gitignoreは空、新規installなし。既存配布試験の承認境界を拡大しない | closed |

## Accepted Risks Log

No accepted risks. 人が危険を受容したと推定しない。

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|---|---|---|---|---|
| 2026-12-04 | 10 | 10 | 0 | execute-phase orchestrator / ASVS L1 |

計画時STRIDEを重複SC一件へ統合し、実sourceと試験定義・実行へ照合した。今回 `PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 PYTHONIOENCODING=utf-8 env -u FORCE_COLOR python3 -m pytest tests/test_aggregator.py tests/test_cli.py -k 'sort or order_words' -q -p no:cacheprovider` は230 passed/13.09s、skip/xfailなし。公式secure-phase Step3のL1かつ計画registerあり・open0の短絡条件を満たすため、深掘りauditorは不要。ASVS全体認証や新性能保証ではない。

## Sign-Off

- [x] All threats have mitigation dispositions
- [x] No accepted risks invented
- [x] threats_open: 0 (block threshold high; all severities closed)
- [x] status: verified

**Approval:** mitigation verification only。E-10-01〜05/P-10-01/02/help・README文意、旧UAT/OQの人間受容は未実施のまま。
