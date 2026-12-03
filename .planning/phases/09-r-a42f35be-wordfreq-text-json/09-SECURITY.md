---
phase: "09"
slug: r-a42f35be-wordfreq-text-json
status: verified
threats_open: 0
asvs_level: 1
register_authored_at_plan_time: true
created: "2026-12-04"
---

# Phase 09 — Security

## Trust Boundaries

|Boundary|Description|Data Crossing|
|---|---|---|
|argv → parser|完全percent名だけ追加、旧aliasとversion優先を保持|CLI tokens|
|files → sources → main|除外と本文の取得失敗をstdoutへ流さない|UTF-8 file / errors|
|Counter → selection → formatter|全Counter分母を選別前に取得、共有整数half-up|count / total / pairs|
|distribution → isolated build|既存限定承認と同じbackend/取得元/ローカルwheel|既存fixtureのみ|

## Threat Register

|Threat ID|Category|Component|Severity|Disposition|Mitigation / evidence|Status|
|---|---|---|---|---|---|---|
|T-09-01|Tampering|main/formatters|high|mitigate|main:156〜160は一度だけcount、filter/top前sum、percent時だけtotal keyword。formatter:5〜7の整数half-upを両形式が利用。test_percent_pipeline_wiring/denominator/formatter_contractと非破壊spyが実在。今回percent集約358 passed。|closed|
|T-09-02|Denial of Service|formatters|medium|mitigate|空pairsでは両loopがhelperへ到達しない。test_percent_empty_without_helperがtotal0/6で未呼出し、rounding_helperは巨大整数、実CLI runner timeout10秒。今回集約GREEN。無制限性能保証ではない。|closed|
|T-09-03|Tampering|parser/main|high|mitigate|_PercentArgumentParser._get_option_tuplesはpercentの候補だけ除外、allow_abbrev維持。正規actionは完全形で登録。test_percent_arguments/aliases_and_context/parser_contractが値/終端/版優先/parse回数をassert。今回集約GREEN。|closed|
|T-09-04|Information Disclosure|help/parser|medium|mitigate|helpは静的literal、%%をargparse展開。test_percent_helpが入力/除外/版/下流をguardし、空stderrと意味/幅違いを検査。今回集約GREEN。|closed|
|T-09-05|Information Disclosure|sources/main|high|mitigate|main:145〜152の旧診断/終了を維持、formatterは取得成功後だけ。test_percent_failuresはinput1/exclude2と全stderr bytes、下流未到達、実chmod/注入を分離。今回集約skip0。|closed|
|T-09-06|Repudiation|old oracle/main/evidence|high|mitigate|09-01編集前oracleとRED/GREEN commitをSUMMARYが保持。test_percent_omitted_bytes/failuresは固定literal、consecutive_mainは6回呼出し/24snapshot不変。09-03-SUMMARYの全21scenario表と隔離fullログ参照、今回percent358再確認。受容はmanual-onlyと分離。|closed|
|T-09-SC|Tampering|distribution build/install|high|mitigate|新依存なし。phase-rangeのpyproject.toml diff空、製品はstdlibのみ。09-03-SUMMARYに04-04の限定承認との照合と実full1425記録。今回後続regressionも同承認範囲を照合して隔離実行する。SUS/unknown-downloadsは保持。|closed|

共通T-09-SCは3 PLANの同一脅威を1件へ重複排除。固有6 + 共通1の7件。L1の対策実在確認で全件closed、受容による閉鎖なし。L2/L3深度・他Python版保証は主張しない。

## Accepted Risks Log

No accepted risks. 新たなリスクを自己受容していない。既存setuptools SUS / unknown-downloads、Phase07 human_needed/現在stale差分、旧UAT/A1/OQ-4、edge5とprohibition2の未受容は解除しない。

## Security Audit Trail

|Audit Date|Threats Total|Closed|Open|Run By|
|---|---:|---:|---:|---|
|2026-12-04|7|7|0|execute-phase orchestrator / ASVS L1|

今回実行: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_formatters.py tests/test_cli.py -k percent -q -p no:cacheprovider` → 358 passed, 759 deselected in 31.01s、exit0、skip/xfail0。これは集約回帰であり短周期30秒基準ではない。

## Sign-Off

- [x] 全脅威のdispositionと実在対策を照合
- [x] Accepted risksを新規追加しない
- [x] threats_open: 0（high以上、mediumもopen0）
- [x] status: verified / ASVS L1

**Approval:** 自動対策確認のみ。人の受容・phase完了ではない。
