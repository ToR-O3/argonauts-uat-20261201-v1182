---
phase: "06"
slug: "r-6d12270f-wordfreq-2026"
status: verified
threats_open: 0
asvs_level: 1
register_authored_at_plan_time: true
created: "2026-12-03"
---

# Phase 06 — Security

## Trust Boundaries

| Boundary | Description | Data Crossing |
|---|---|---|
| argv → parser → acquisition | 解析エラー・help・完全一致versionの先行終端 | 未信頼引数、本文/FILEパス |
| UTF-8 → tokenizer → filter → Counter | 共通casefold後のコードポイント長選別 | ローカル本文、正規化済み語 |
| formatter → stdout/stderr | 成功出力と診断を分離 | 頻度、利用者向け診断 |
| packaging fixture → PyPI/local wheel | 既存承認範囲に限定した隔離コピー内build/install | setuptools backend、ローカルwheel |

## Threat Register

ASVS L1、block_on=high。3 PLANのparseable threat_modelを照合し、共有T-06-SCを一件に統合した。L1はコード/既存試験の読取りによる分類であり、Web認証や包括的安全性を主張しない。全登録脅威に緩和の実在を確認したため、公式secure-phase Step3 short-circuitに従い深いauditorを追加せずStep6へ進む。

| Threat ID | Category | Component | Severity | Disposition | Mitigation / Evidence | Status |
|---|---|---|---|---|---|---|
| T-06-01 | Tampering | 短語/FILE接続 | medium | mitigate | __main__.py:121-136でexcluded第二引数を維持。test_short_tracer_outputs/test_short_option_and_top_contractが両形式・FILE併用を検証 | closed |
| T-06-02 | Denial of service | filter_short_words | medium | mitigate | aggregator.py:7-11は純粋な単一for/yield。test_short_filter_lazy_once/test_short_filter_purity_and_isolationで部分消費・単一走査・非破壊。全ファイルstreamingや性能上限を保証しない | closed |
| T-06-03 | Tampering | Unicode/数字変換 | medium | mitigate | __main__.py:133-135でiter_tokens後に選別。len以外の再正規化なし。Unicode/numeric tracerとmatrixが表記を固定 | closed |
| T-06-04 | Information disclosure | stdout/stderr | medium | mitigate | formatterの既存経路保持。test_short_output_bytes_matrixの固定bytes oracleとstderr空assert | closed |
| T-06-05 | Information disclosure | argv/help取得禁止 | high | mitigate | parser.parse_args/top/FILE空文字検証がsource取得に先行。test_short_argument_and_input_matrix/help_and_alias_contract/version_compatibilityの対象限定spy | closed |
| T-06-06 | Denial of service | FILE通常性・非blocking | high | mitigate | sources.py:34-47でstat/O_NONBLOCK/open/fstat/finally close。tests/test_sources.py::test_exclusion_source_special_and_raceが競合とdescriptor閉鎖を検証。sourcesは今回無変更 | closed |
| T-06-07 | Tampering | alias/version分岐 | medium | mitigate | 完全一致version走査はparser前。--exclude FILEを保持し、曖昧--exはargparse終了2。一意短語prefixだけ成功。test_short_help_and_alias_contract/version_compatibility | closed |
| T-06-SC | Tampering | package installs | high | mitigate | 新package/依存追加なし。04-04-SUMMARY:66-74の保存済み応答と06-VALIDATIONの再利用範囲を照合。現物distribution fixtureは公式PyPI・隔離コピー・runtime download禁止・local wheel target/no-index/no-depsに限定 | closed |

## Accepted Risks Log

新たにacceptへ変更した脅威はない。T-06-SCは既存の限定承認を条件とする緩和であり、新たな人間承認やpackage安全認定ではない。setuptools **SUS / unknown-downloads**を保持する。公式https://pypi.org/project/setuptools/のSource=https://github.com/pypa/setuptoolsを今回再取得して照合済み。外部同名wordfreq、永続環境導入、別index、新package、用途拡大は禁止。該当すれば解決/導入前にblocking-humanで停止する。

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|---|---|---|---|---|
| 2026-12-03 | 8 | 8 | 0 | execute-phase orchestrator / ASVS L1 |

今回Quickの実行結果は532 passed in 28.94s、exit0。L1分類は現物コードと試験の存在/内容、直近の各SUMMARYの実行証拠を対応付けた。phase full/regression gateはこの後別に実行する。テスト合格を人の受容にはしない。

## Sign-Off

- [x] 全登録脅威にdispositionと現物緩和証拠がある。
- [x] 新規accepted riskなし、既存限定承認とSUSを保持。
- [x] blocking / total openとも0。
- [x] status: verified（ASVS L1脅威緩和監査に限定）。

**Approval:** 自動脅威緩和検証のみ。PRD A1・E-06-01/02・P-06-01/02およびPhase04/05の人間確認は未受容。
