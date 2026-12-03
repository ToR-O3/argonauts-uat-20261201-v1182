---
phase: "09"
slug: "r-a42f35be-wordfreq-text-json"
status: validated
nyquist_compliant: false
wave_0_complete: true
created: "2026-12-04"
---

# Phase 09 — Validation Strategy

実行後Nyquist監査（partial）。全6 taskに実在する自動試験とGREENの記録を照合した。I1最新回答「Skip — mark manual-only」に従いedge5・prohibition2を未受容の手動確認へ残す。status=validatedは監査完了を表し、nyquist_compliant=falseを維持する。動作試験成功と人間受容は別。

## Execution Preconditions / Preserved Flags

Phase07の正式受容/記録整合または未受容を保持した明示Phase09着手許可を原記録で確認するまで実行しない。07-VERIFICATIONのhuman_neededとSTATE/ROADMAPの計画のみ記述の差分、A1/OQ-4と旧UATは解除しない。
全CLI file回帰とfullは09-SOURCE-AUDIT.mdの具体的mktemp/tar手順による許可済隔離コピーrootから実行する。focusedの先行コマンドは`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider`。fullは既存distribution群も含み、04-04-SUMMARY/04-VALIDATIONの限定build/install承認と現fixtureを前照合する。新規依存はなく新規package gate n/a、setuptools SUS/unknown-downloadsは保持する。
E-09-01〜05は全5件unclassified/unresolved/nullのまま各PLAN flagged_assumptionsへ保持、P-09-01/02はprojectProhibitionsによるdescriptor-less unresolved、実disposition unverified/flagged=true/tier=null。behavior試験GREENや文書検査でこれらを解決しない。Threat T-09-01〜06は各PLANで固有、T-09-SCは全PLANに予約、ASVS L1/high blocking。

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | 既存pytest、研究観測9.2.0 |
| Config file | pyproject.tomlのdev依存pytest、追加導入なし |
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_formatters.py tests/test_cli.py -k percent -q -p no:cacheprovider`（percent群の集約回帰。短周期checkは下記task固有node/ケースに分割） |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`（後続実行工程の許可済み隔離コピーrootのみ） |
| Runtime | 新群は未測定。30秒基準はtask固有の短周期checkに適用。隔離focused/fullは別枠の回帰として実測時間を報告。既存研究baselineのみ66 passed / 2.31s |

## Sampling Rate

- 各taskで新挙動のRED→GREENと関連既存回帰。characterizationの初回GREENをREDと呼ばない。
- 各waveでpercent群とCLI/formatter/aggregator回帰、最終waveで隔離全回帰。
- 新規selectorの0収集、非0終了は失敗。権限試験skipは受入成功としない。
- 計画段階では機能試験の実装・実行・verify-work・phase完了へ進まない。

### Feedback latency と回帰の区分

30秒以下の基準は各taskの変更直後に繰り返すtask固有の短周期自動checkにのみ適用する。下表のnamed群が30秒を超える場合はnode/パラメータケース単位に分割し、全ケースを省略せず実行して、各selector・正の収集件数・終了値・実測秒をSUMMARYへ記録する。全群を一括実行した時間を短周期checkの時間と混同せず、未測定や超過のまま30秒基準を満たしたとはしない。

percent集約回帰、各waveの隔離focused、および09-03-02で必須の隔離focused/full最終回帰は短周期checkとは別枠であり、30秒以下を要求しない。07-03-SUMMARYのfocused 79.77秒/full 132.14秒は履歴であって今回の実測でも30秒以内の証拠でもない。既存コマンド・全scenario・distribution群・隔離/承認条件は削減せず、focused/fullそれぞれの件数・終了値・skip/xfail・実測秒を別記録する。fullのtimeout600秒以上を保持し、30秒超過だけを回帰失敗とはしないが、assertion/collection/build/install失敗や未確認flagの扱いは緩和しない。

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---|---|---|---|---|---|---|---|---|---|
|09-01-01|09-01|1|REQ-12/13/14/15|T-09-01/02|編集前oracleを先に固定、全Counter分母の両形式実CLI|CLI/unit|`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_percent_omitted_bytes tests/test_cli.py::test_percent_omitted_failures tests/test_cli.py::test_percent_tracer_outputs -q -p no:cacheprovider`|実在named node、09-01〜03 SUMMARY照合済み|COVERED / GREEN|
|09-01-02|09-01|1|REQ-13/14/15|T-09-01/02|共有half-up、空pairs除算0、非破壊、min-count/top前N|unit/CLI|`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_formatters.py tests/test_cli.py -k 'percent_formatter_contract or percent_rounding_helper or percent_empty_without_helper or percent_denominator or percent_pipeline_wiring or percent_composition or percent_rounding_cli or percent_empty_cli or percent_omitted_bytes' -q -p no:cacheprovider`|実在named node、09-01〜03 SUMMARY照合済み|COVERED / GREEN|
|09-02-01|09-02|2|REQ-12/15|T-09-03|新prefix拒否・旧alias/版/--/FILE値文脈保持、取得前終了|CLI|`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_percent_argument_tracer tests/test_cli.py::test_percent_arguments tests/test_cli.py::test_percent_aliases_and_context tests/test_cli.py::test_percent_parser_contract -q -p no:cacheprovider`|実在named node、09-01〜03 SUMMARY照合済み|COVERED / GREEN|
|09-02-02|09-02|2|REQ-16|T-09-04|静的help、入力/版/下流取得0、%展開安全|CLI|`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_percent_help -q -p no:cacheprovider`|実在named node、09-01〜03 SUMMARY照合済み|COVERED / GREEN|
|09-03-01|09-03|3|REQ-12/15|T-09-05|入力1/除外2・旧診断bytes・失敗後下流0|CLI|`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_percent_input_failure_tracer tests/test_cli.py::test_percent_failures -q -p no:cacheprovider`|実在named node、09-01〜03 SUMMARY照合済み|COVERED / GREEN|
|09-03-02|09-03|3|REQ-12〜16|T-09-06/SC|旧oracle/連続main/隔離全回帰、既存限定build承認照合|regression|`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_percent_omitted_bytes tests/test_cli.py::test_percent_omitted_failures tests/test_cli.py::test_percent_consecutive_main -q -p no:cacheprovider`、隔離focused/fullはPLAN原文|実在named node、09-01〜03 SUMMARY照合済み|COVERED / GREEN|

## Wave 0 Requirements

- [ ] tests/test_cli.pyへpercent named checks追加。実装変更前のstdout bytes oracleを採取し固定。
- [ ] tests/test_formatters.pyへtotal keyword-only/共通helper/half-up/非破壊/空結果群追加。
- [ ] 既存bytes runner、I/O guard、実関数delegateを再利用し、framework/conftest導入不要。
- [ ] PLANと同期したtask ID、threat ID、waveを実行結果で再照合する（計画でWave0完了とはしない）。

## Manual-Only Verifications

公式 Step4の source.question=`Present Gap Plan`、source.options=`[Fix all gaps, Skip — mark manual-only, Cancel]` とframework_answersの最新原記録が一致。choice=2、source_answer=`Skip — mark manual-only`。指示Q2（方針A）に従い以下7項目をmanual-onlyへ移し、分類・解消・受容とは扱わない。

|ID|対象|維持する状態|手動確認|
|---|---|---|---|
|E-09-01|REQ-12参照のみの要求文|unclassified/unresolved/null|原要求のedge解釈・分類を人が確認|
|E-09-02|REQ-13参照のみの要求文|unclassified/unresolved/null|同上|
|E-09-03|REQ-14参照のみの要求文|unclassified/unresolved/null|同上|
|E-09-04|REQ-15参照のみの要求文|unclassified/unresolved/null|同上|
|E-09-05|REQ-16参照のみの要求文|unclassified/unresolved/null|同上|
|P-09-01|割合の意味付けについての文言上の禁止|descriptor-less / unverified / flagged / tier=null|誤った確率・意味的重要度の宣伝がないか人が確認|
|P-09-02|保証の宣伝についての文言上の禁止|descriptor-less / unverified / flagged / tier=null|未承認の対応・配布・受容保証を宣伝していないか人が確認|

動作の自動試験成功は人の受容ではない。Phase07のhuman_needed/現在stale差分、旧UAT/A1/OQ-4は解除しない。実読取不可の権限試験と注入対照は区別し、skipを成功にしない。最新回答の進行許可は手動項目の受容ではない。

## Validation Sign-Off

- [ ] 全taskのautomated/fails_when確認
- [ ] 3 task連続の無検証なし
- [ ] Wave 0が全missing参照を作成
- [ ] watch modeなし、ゼロ収集を失敗とする
- [ ] 各task固有の短周期自動checkでfeedback latency実測30秒以下（分割時も全ケース実行・selector/件数/終了値/秒を記録）
- [ ] 隔離focused/full最終回帰は短周期30秒基準と分離し、必須範囲を維持して各実測時間・件数・終了値・skip/xfailを報告
- [ ] nyquist_compliantは実行/監査後のみtrue

**Approval:** manual-onlyの受容はpending。自動検証の監査のみvalidated（partial）。

### Execution sign-off addendum

09-01〜03 SUMMARY・現物named tests・今回percent358成功・隔離先行9file1425成功（84.49秒/exit0/skip0/xfail0）を照合。Wave0の全missing named node/共有helperは実装済み、旧oracleは編集前採取で新生成していない。watch modeなし。全task固有feedbackはSUMMARY実測30秒未満、集約percent31.01秒と隔離regression84.49秒は別枠。上の未チェック表は計画時の履歴であり、実task自動検証/Wave0/latency/回帰の実行は今回このaddendumで確認済み。nyquist_compliantだけはmanual-only7項目があるためfalseを維持。新規試験は追加せず、Step4 choice2の指定範囲を越えない。

## Validation Audit 2026-12-03

| Metric | Count |
|---|---|
| Gaps found | 7 |
| Resolved | 0 |
| Escalated | 7 |
