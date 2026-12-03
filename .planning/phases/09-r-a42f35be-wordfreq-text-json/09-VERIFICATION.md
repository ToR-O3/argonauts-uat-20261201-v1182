---
phase: 09-r-a42f35be-wordfreq-text-json
verified: 2026-12-03T22:05:18Z
status: human_needed
score: 10/10 must-haves verified
behavior_unverified: 0
overrides_applied: 0
covered_files:
  - .gsd/tdd-evidence/09-verification/regression.json
  - .gsd/tdd-evidence/09-verification/regression.log
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-01-PLAN.md
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-01-SUMMARY.md
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-02-PLAN.md
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-02-SUMMARY.md
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-03-PLAN.md
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-03-SUMMARY.md
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-EDGE-COVERAGE.json
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-VALIDATION.md
  - .planning/phases/09-r-a42f35be-wordfreq-text-json/09-plan-audit.cjs
  - _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md
  - _bmad-output/product/architecture-product/architecture-product.md
  - openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md
  - pyproject.toml
  - tests/test_cli.py
  - tests/test_formatters.py
  - wordfreq/__main__.py
  - wordfreq/aggregator.py
  - wordfreq/formatters.py
  - wordfreq/sources.py
  - wordfreq/tokenizer.py
covered_digest: "v4:sha256:3cf15c580836f0a29130a7264a05ad60639c9355139c3042fdd1de1666775cdf"
decision_coverage:
  skipped: true
  reason: workflow.context_coverage_gate=false
  honored: null
  total: null
  not_honored: []
re_verification:
  previous_status: gaps_found
  previous_score: 10/10
  gaps_closed:
    - "V09-PROBE-01: Declared phase audit probe completes successfully against the submitted phase artifacts. Owner fix 88106a0 verified by independent probe and lifecycle execution."
  gaps_remaining: []
  regressions: []
human_verification:
  - test: "E-09-01: REQ-12参照要求のedge解釈・分類を確認する。"
    expected: "原要求のedge解釈・分類を人が確認。判断まではunclassified/unresolved、verification/resolution/reason=nullを維持する。"
    why_human: "正式回答Skip — mark manual-only。参照のみの要求文は機械分類できず、実装試験成功から受容を推定しない。"
  - test: "E-09-02: REQ-13参照要求のedge解釈・分類を確認する。"
    expected: "原要求のedge解釈・分類を人が確認。判断まではunclassified/unresolved、verification/resolution/reason=nullを維持する。"
    why_human: "正式回答によりmanual-only。text契約のGREENは分類受容ではない。"
  - test: "E-09-03: REQ-14参照要求のedge解釈・分類を確認する。"
    expected: "原要求のedge解釈・分類を人が確認。判断まではunclassified/unresolved、verification/resolution/reason=nullを維持する。"
    why_human: "正式回答によりmanual-only。JSON契約のGREENは分類受容ではない。"
  - test: "E-09-04: REQ-15参照要求のedge解釈・分類を確認する。"
    expected: "原要求のedge解釈・分類を人が確認。判断まではunclassified/unresolved、verification/resolution/reason=nullを維持する。"
    why_human: "正式回答によりmanual-only。旧bytes互換のGREENは分類受容ではない。"
  - test: "E-09-05: REQ-16参照要求のedge解釈・分類を確認する。"
    expected: "原要求のedge解釈・分類を人が確認。判断まではunclassified/unresolved、verification/resolution/reason=nullを維持する。"
    why_human: "正式回答によりmanual-only。help意味の自動照合は人間の判断を代替しない。"
  - test: "P-09-01: 割合を母集団確率・意味的重要度と誤って宣伝していないか確認する。"
    expected: "MUST NOT present corpus occurrence percentages as population probabilities or semantic importance without an explicit separate product decision."
    why_human: "descriptor-less prohibition。unresolved/unverified/flagged=true/tier=nullを保持し、LLM判定で受容しない。"
  - test: "P-09-02: help・検証結果に未承認の対応・配布・受容保証の宣伝がないか確認する。"
    expected: "MUST NOT advertise unapproved platform, distribution, or acceptance guarantees through the percentage help or its validation results."
    why_human: "descriptor-less prohibition。unresolved/unverified/flagged=true/tier=nullを保持し、LLM判定で受容しない。"
---

# Phase 09 — Independent Verification

**Status: human_needed — 製品の動作truthは10/10を維持。宣言監査probeの唯一の持越しgapを解消確認、手動確認7件はpending。**
**Re-verification:** 前回2026-12-03T21:57:51Zのgaps_found / 10/10を入力に、所有者修正88106a0を独立再検証した。既存overrideなし。失敗項目は存在・実質・配線の3レベルと実行を再確認し、既合格項目は存在・基本sanityのquick regressionに限定した。以下の既存truth表とS1〜S4は前回独立検証の証拠を継承したもので、今回全件を再実行したという意味ではない。manual-only7件のexpectedはfrontmatterで原文を無変更保持し、passedや人間受容へ昇格しない。

## Goal / controlling contract

ROADMAP/queryのGoal原文:

> wordfreq に、結果の各単語に割合も出す選択肢を足したい。割合を何に対する割合にするか（数えた全単語の数に対してか、表示した単語の回数の合計に対してか）と、小数点以下を何桁まで出すかは、まだ決めていない。text と json のどち

`query roadmap.get-phase 09`はfound=true、mode=null、success_criteria=[]。ROADMAPに別のSC配列はなく、全3 PLANのtruthを削減せず統合した。元の「未決」文言を修正せず、確定PRD FR-101〜105、OpenSpec全21scenario、CONTEXT D-01〜07、承認済みAD-101〜103で意味を具体化する。分母は短語/FILE除外後の全Counter出現回数、min-count/topの前。2桁half-up、percentだけ完全一致、旧省略形/versionと入力不要の静的helpを維持する。

SUMMARYの完了宣言や他reviewのcleanは動作証拠にしない。現ソースと実CLI/delegate試験、親の実回帰byteログを別々に照合した。

## Observable truths — all PLAN truths

|#|Truth（PLAN原文）|判定|独立証拠|
|---|---|---|---|
|1|--percent付きの実CLIはtext/json両方で全Counterを分母とする百分率を返す。|VERIFIED|main:153–161、formatters:5–29。tracer_outputs両形式/既定形式とpipeline_wiring実行成功。N=6、top1/min-count2でapple3は50%。|
|2|min-countとtopが変わっても同じ語の百分率は変わらない。|VERIFIED|main:157はfilter/topより前。denominator全24ケース、composition全32ケースを独立実行し固定期待値と一致。|
|3|N=32,c=1は3.13、N=20000,c=201/1は1.01/0.01になり、空結果はtext 0バイト/json []とLFになる。|VERIFIED|rounding_cli全12、empty_cli全10、formatter/helper/空helper試験を実行。固定値・巨大整数・補正なし・正分母でも空を確認。|
|4|未指定の同一入力stdoutは本番編集前に採取したbytesに一致する。|VERIFIED|test_cli:755–853の固定16成功/18失敗oracleを実行。保存oracle.jsonの元HEAD/時刻/raw値とSUMMARYの表、gitのRED→製品変更順を照合。期待値は現formatter呼出しで生成していない。|
|5|--percentの値付き/真prefixは入力取得前にexit2・空stdoutとなり、既存一意省略形は成功する。|VERIFIED|main:73–78,108–112。argument_tracerとarguments全74を実行。terminal guard:1453–1488で取得/下流未到達。tracer対照--to/--fo成功。|
|6|完全一致versionの先行終端と最初の--以後のfilename文脈は変更されない。|VERIFIED|main:14–20,116–134。aliases_and_contextのversion-False-textを実行し全prefix/値付き/help前後の内部行列成功。filename-prefix-False-textとexclude-value-True-jsonを実行。残る行列は収集・ソース・親回帰ログを照合。|
|7|filenameなし--helpと--percent --helpは全出現回数分母・百分率・小数2桁・text/jsonを%記号と共に表示して成功する。|VERIFIED|main:108–112の静的%%。help全16を実行、幅40/120、旧案内・単一%・取得/版/下流未到達と標準解析順を確認。|
|8|割合付きでも入力失敗はexit1/空stdout/従来InputError本文、除外FILE失敗は従来exit2を保つ。|VERIFIED|main:141–152、sources:19–24,31–49。failures全20とUTF-8 tracer両形式を実行、role別exit/全stderr/取得順/下流0/非破壊を確認。実chmod拒否は注入対照と別に成功、skipなし。|
|9|percentの有→無→有を同じmainで繰り返しても状態が漏れず未指定旧bytesを保つ。|VERIFIED|consecutive_main両形式の開始順を実行。各6回呼出し、24snapshotとCounter/pairs/除外集合不変、形式/短語/FILE切替・subprocess結果との一致。|
|10|両形式の割合出力・引数・help・未指定互換の全scenarioが追加試験で確認され、既存全回帰も隔離コピーで成功する。|VERIFIED|下記21scenarioを現テストへ照合、358/1117件のpercent正収集。親のregression.log/jsonを実読取、隔離9fileの1425 passed/exit0/root_unchanged=true。これは親の観測実行であり、verifier自身のfull再実行とは呼ばない。|

**Score: 10/10。behavior_unverified=0、override=0。** 前回の監査probe失敗は動作truthとは別のverification-artifact gapであり、今回は下記独立実行で解消確認した。manual-only7件はこの分母/分子に混入させず、受容を主張しない。

## Required artifacts — existence / substance / wiring / flow

公式`query verify.artifacts`結果: 09-01=4/4 exit0、09-02=2/2 exit0、09-03=1/1 exit0。重複を除く4ファイルを実読取した。

|Artifact|期待|4-level判定|証拠|
|---|---|---|---|
|wordfreq/__main__.py|flag、局所parser、条件付きtotal、静的help|VERIFIED / FLOWING|73–113のparserを133–134で構築/解析。実ファイル読取149→tokens153→count156→total157→pairs158→formatter160→stdout161。|
|wordfreq/formatters.py|keyword-only API、共有整数half-up|VERIFIED / FLOWING|helper5–7、text10–18、json21–29。main:8の相対importと159–160の実呼出し。unitだけでなく実CLI出力あり。|
|tests/test_cli.py|tracer/旧oracle/境界/取得/連続main|VERIFIED / WIRED|runner24–28はsys.executable -m wordfreq、capture_output/timeout10。percent群31–853を全文読取。terminal helper1453–1488も読取・実行。|
|tests/test_formatters.py|型/独立値/非破壊/空helper/巨大整数|VERIFIED / WIRED|全文138行読取、実pytestで33件成功を99件runに含む。|

### Key links — query負例と現物配線を分離

`query verify.key-links`は全3 PLANでexit1、09-01=0/3、09-02=0/2、09-03=0/3、全て`Target not referenced in source`。この機械結果をGREENに書換えない。ファイル名文字列照合ではPythonの相対/モジュールimportと`-m`起動を認識できていない。以下の実配線・実行で全8宣言リンクを確認したため、NOT_WIREDな製品gapとは判定しない。

|Plan / from → to|現物のimport / call / runtime|判定|
|---|---|---|
|01 main → aggregator|main:7、153–158。count→total→filter→topの実順をpipeline_wiring:567–620で観測。|WIRED|
|01 main → formatters|main:8,159–160。有効時total=6、未指定kwargsなしを実観測。|WIRED|
|01 tests → main|runner24–28、test557–622のimport/cli.mainと実delegate。|WIRED|
|02 tests → main|argument/helpの実subprocessとterminal helper1453–1488の実parser/対象I/O禁止。|WIRED|
|02 main → formatters|argument_tracer:512–516の--to/--fo対照とparser_contract:468–498、main:160。|WIRED|
|03 tests → sources|failures:59–87,139–156は実read/openへdelegateし役割・下流未到達を確認。|WIRED|
|03 tests → main|consecutive_main:166–245の同一module呼出しと実CLI比較。|WIRED|
|03 tests → formatters|consecutive_main:193–205,235–244で実formatterとkwargs、pipeline_wiring:596–619で完成出力。|WIRED|

### Data-flow trace

|値|実source → 変換 → sink|判定|
|---|---|---|
|本文/除外集合|sourcesの実UTF-8 read → tokenizer:18–29のcasefold/行集合 → main:144,149,153|FLOWING|
|count/N|aggregator:7–18の短語・FILE除外/Counter → main:156–157の全values合計|FLOWING|
|表示pairs|aggregator:21–28の新Counter選別/件数降順・語昇順 → main:158|FLOWING|
|text百分率/JSON percentage|pairsとN → 同一整数helper → text固定2桁/JSON q/100 → main:161の一度のwrite|FLOWING|

空pairsは実データの合法な空写像でありstubではない。Noneは旧API無効状態、空frozensetは未指定除外の既定値。下位段間import追加なし、本文やCounterをformatterへ渡さない。

## Behavioral spot-checks — independent execution

全てrootの安全なnamed nodeだけを指定。全test_cli/fullはrootで実行していない。各commandは10秒未満、全てexit0、skip/xfail表示なし。共通prefixは`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、suffixは`-q -p no:cacheprovider`。下記パスの`CLI::`は`tests/test_cli.py::`の略記。

|Run|exact selectors（共通prefix/suffixを付す）|実出力|
|---|---|---|
|S1|CLI::test_percent_pipeline_wiring CLI::test_percent_consecutive_main CLI::test_percent_help CLI::test_percent_argument_tracer|24 passed in 1.85s|
|S2|CLI::test_percent_rounding_cli CLI::test_percent_failures CLI::test_percent_omitted_bytes CLI::test_percent_omitted_failures tests/test_formatters.py|99 passed in 4.26s|
|S3|CLI::test_percent_composition CLI::test_percent_denominator CLI::test_percent_empty_cli CLI::test_percent_arguments CLI::test_percent_parser_contract|142 passed in 6.86s|
|S4|'CLI::test_percent_aliases_and_context[version-False-text]' 'CLI::test_percent_aliases_and_context[filename-prefix-False-text]' 'CLI::test_percent_aliases_and_context[exclude-value-True-json]' CLI::test_percent_tracer_outputs CLI::test_percent_input_failure_tracer|8 passed in 3.97s|
|Collection only|tests/test_cli.py tests/test_formatters.py -k percent --collect-only|358/1117 tests collected (759 deselected) in 0.25s|

独立実行では、N=6→表示apple3でも50%、N=32/c1→3.13、N=20000/c201,c1→1.01/0.01、微小値0.00、三語33.33ずつで無補正、未指定固定bytes、正分母の空pairs、同一mainの後続snapshot不変を確認した。期待値は実装helperから再生成していない。JSON数値の末尾ゼロを独自要件にしない。

### Parent regression evidence — observed, not rerun

`.gsd/tdd-evidence/09-verification/regression.log`全21行と`regression.json`全35行、runner`regression.py`全55行を実読取した。

- log末尾: `1425 passed in 84.49s (0:01:24)`。
- JSON: exit_code=0、elapsed_seconds=84.98360384700209、root_unchanged=true。
- 隔離copy: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch/09-verification-regression-sm2cx6z_`。
- command: `python3 -m pytest -q --tb=short -p no:cacheprovider -- tests/test_aggregator.py tests/test_cli.py tests/test_formatters.py tests/test_sources.py tests/test_sources_boundary.py tests/test_tokenizer.py tests/test_version_distribution.py tests/test_version_output.py tests/test_versioning.py`。
- runnerは現追跡bytesをtarコピーし、PYTHONPATH解除、copy内TMPDIR/basetemp、timeout600、root前後差分照合を行う構造。親のpercent集約358 passed/31.01sはEXECUTION-RESULTS記録であり、今回の独立full実行とは扱わない。
- 本verifierはbuild/install・新依存取得を一切行っていない。既存限定distribution承認の範囲を拡張しない。

## Probe execution — V09-PROBE-01 CLOSED（再検証）

|宣言probe|実command|実結果|判定|
|---|---|---|---|
|09-plan-audit.cjs（PLANのverifyコメントとSOURCE-AUDIT参照）|`node .planning/phases/09-r-a42f35be-wordfreq-text-json/09-plan-audit.cjs`|今回exit0。planningOnly=false、validationStatus=validated、behaviorExecutionAudited=false、plans=3、6 task、scenarioCoverage=21|PASS|

前回独立実行の失敗核心（履歴として保持。今回の出力ではない）:

```text
AssertionError [ERR_ASSERTION]: The expression evaluated to a falsy value:

  assert(validation.includes('wave_0_complete: false'))

    at Object.<anonymous> (.../09-plan-audit.cjs:95:1)
```

所有者commit `88106a09879aa8d061ac0985faf83e6949991403`の実diffはprobe1ファイルだけ。製品・試験・OpenSpec・全3承認済みPLANに同commit親からの差分なし。probeは118行、既存のtask/tag/wave/重複ID/D-01〜07/REQ-12〜16/追跡source/edge/prohibition/scenario対応/recipe構文/calibration検査を保持する。存在するだけのstubではない。PLANのverifyコメントとSOURCE-AUDITから引き続き参照され、実cwdをrepo rootとして読み込む配線を独立実行で確認した。

変更部分はvalidationのdraft/validatedを識別し、前者はwave_0_complete=false、後者はtrueと実在する3 SUMMARYのstatus: completeを要求する。全SUMMARYを実読取し、09-01:59、09-02:52、09-03:60のcompleteを確認した。現VALIDATIONのvalidated/true/nyquist=falseを後退させず受理する。named pytest対象はshell構文のみ検査し、未実行を`not-executed: named targets require separate runtime evidence`と明示する。probe自身はpytest/製品を実行せず、behaviorExecutionAudited=falseを出す。planningOnly=falseを機能監査済みと取り違えない。

補助testもログの信用で済ませず、`node .gsd/tdd-evidence/09-verification/audit-lifecycle-test.cjs`を独立実行した。実probeをVM内で動かし、lifecycleファイルだけを制御、その他のPLAN/GSD検査は現物を使いdiskを書換えない。実出力・exit0:

```text
executed: exit=0; expected success
planning: exit=0; expected success
lying-executed-no-summaries: exit=1; expected failure
lying-planning-wave-complete: exit=1; expected failure
PROBE_LIFECYCLE_CONTRACT_PASS
```

これは4fixtureの契約範囲を証明するもので、架空の追加fixtureや全機能試験の実行を主張しない。補助testはignored証拠であり追跡化・移動を要求しない。親が観測した修正前REDとは区別して、前回verifier自身のwave0=false assertion失敗も上に保存した。後段まで完走した今回の実JSONはedge surfaced=5/authoredFlagged=5/resolved=0、両prohibition unresolved→unverified/flagged=true/tier=null、API/assumptionDelta/schema detected=false、recipe bash-n exit0、calibration factor1/confidence lowを保持する。7件の手動確認を消してGREENにしたものではない。

### Quick regression — 今回の独立実行

`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_percent_pipeline_wiring tests/test_cli.py::test_percent_consecutive_main tests/test_cli.py::test_percent_help tests/test_cli.py::test_percent_argument_tracer -q -p no:cacheprovider` → **24 passed in 1.97s、exit0、skip/xfail表示なし**。main/formatters/formatter testsとCLI先頭320行を現物再読取し、一度計数→全N→filter/top→条件付きformatter→stdout、静的help、状態局所性を確認。製品/試験の差分なしと前回行番号の基本sanityを確認し、前回10truthを維持する。rootで全test_cli/full、build/installは実行しない。親のregression.log/jsonも再読取し、1425 passed / exit0 / root_unchanged=trueの既存証拠を今回再実行と混同しない。

### Advisory (New Scope, Unevidenced)

なし。再検証evidence gateを適用し、仮説だけの製品欠陥・未宣言試験範囲・ignored証拠の追跡化を新blockerとして創作していない。

## Requirements coverage

REQUIREMENTS:20–24の説明はPRDへの参照そのもの。以下はその参照先FRと確定OpenSpecのcross-referenceであり、新しい要件定義ではない。全PLAN frontmatter IDの和集合はREQ-12〜16、REQUIREMENTSのPhase09割当と一致し、orphanはなし。

|REQ / 実記述|Source PLAN|参照先FRの意味|動作判定/証拠|受容|
|---|---|---|---|---|
|REQ-12: r-a42f35be/FR-101|01/02/03|選択制有効化|SATISFIED: parser、tracer、arguments、alias/version/--文脈、failure|E-09-01 pending|
|REQ-13: r-a42f35be/FR-102|01/03|textに全出現回数基準・2桁割合|SATISFIED: denominator/rounding/composition、固定text値、非破壊|E-09-02 pending|
|REQ-14: r-a42f35be/FR-103|01/03|JSONに同じ割合|SATISFIED: 数値percentage/キー順/ASCII/LF、同helper、空結果|E-09-03 pending|
|REQ-15: r-a42f35be/FR-104|01/02/03|未指定の従来互換|SATISFIED: 固定16成功/18失敗、同一main状態不変|E-09-04 pending|
|REQ-16: r-a42f35be/FR-105|02/03|help案内|SATISFIED: 静的help全16、filename/取得不要、単一%|E-09-05 pending|

REQUIREMENTSのcheckbox/Pendingは変更していない。SM-101/102の動作証拠を要求分類・人間受容へ昇格しない。

### All OpenSpec scenarios

全て現テストの値/動作assertionまで読取確認。下表のtest名は`test_percent_`を省略。各群の正収集を今回確認、S1〜S4で主な境界を実行し、全体実行の補完は親の生回帰ログと区別する。

|Scenario原文|実対応node|
|---|---|
|両形式で有効化する|tracer_outputs|
|既定の形式で有効化する|tracer_outputs|
|既存の引数検証を維持する|arguments|
|値付きの割合フラグを拒否する|arguments|
|新しいフラグの短縮形を拒否する|argument_tracer / arguments / aliases_and_context|
|割合付きでも入力失敗を維持する|input_failure_tracer / failures|
|上位選択で分母を縮めない|denominator / pipeline_wiring|
|丸めのちょうど半分|rounding_cli / rounding_helper|
|二進浮動小数点で誤差が生じる半分の境界|rounding_cli / rounding_helper|
|丸め後の合計を補正しない|rounding_cli / formatter_contract|
|微小な正の割合|rounding_cli / rounding_helper|
|列順と改行|rounding_cli / formatter_contract|
|選択と順序を維持する|denominator / composition|
|数値と単位|formatter_contract / rounding_cli|
|整数となる百分率の数値比較|rounding_cli / formatter_contract|
|対象と順序を維持する|composition / formatter_contract|
|空または語のないファイル|empty_cli / empty_without_helper|
|未指定の回帰比較|omitted_bytes / consecutive_main|
|既存の失敗の回帰比較|omitted_failures|
|入力なしでhelpを確認する|help|
|百分率記号を含むhelpが正常に表示される|help|

## Decision coverage

公式heuristic gateは`.planning/config.json:55`の明示falseによりSKIPPED。honored/totalの機械件数を捏造しない。別途現物でD-01=parser/引数、D-02=count/N/helper/API、D-03=text、D-04=json、D-05=固定oracle、D-06=静的help、D-07=純粋段/合成/変更範囲を全て照合。feature AD-101〜103と親AD-1〜4を逸脱する新段間依存は認めなかった。

## Anti-pattern / test-quality / disconfirmation audit

- `git diff --name-only 6c2c3c5..HEAD -- wordfreq tests README.md pyproject.toml`の結果は指定4ファイルだけ。実commit履歴でoracle/RED試験commit3983f05→製品334fc90、help RED34a3295→help製品dbb2d31を確認。`git diff --check` exit0。
- changed4fileのdebt-marker検索はTBD/FIXME/XXX/TODO/HACK/PLACEHOLDERなし。製品の既存`pass`は失敗ストリームcleanupの例外抑制で、割合実装stubではない。empty list/None/default値は実データflowの合法状態。
- tests/test_cli.pyのpercent群31–853とrunner/terminal helperを読取。権限bypassのruntime skip分岐は実OS未確認を正しく表すもので、無条件disabled testではない。今回のpermission-real/injected各対照はskipなしで通過。formatter試験にskip/xfail/debtなし。

|Test file|Linked REQ|Active evidence|Skipped in independent runs|Circular|Assertion strength|判定|
|---|---|---|---|---|---|---|
|tests/test_cli.py|12〜16|percent群の正収集、実CLI/実delegate/連続状態/旧literal|0|新製品から期待値を生成する循環なし|Value + Behavioral|動作証拠として有効|
|tests/test_formatters.py|13〜15|全33件をS2で実行|0|固定境界期待値、実helperを期待値に使わない|Value + Behavioral|動作証拠として有効|

旧baseline captureは旧互換を証明するためのlegacy provenanceであり、新百分率の正しさのoracleには使っていない。monkeypatch・chmodは復元され、試験入力はscratch配下tmp_pathのみ。S1/S3の段順/identityやS1の連続mainはsymbol存在ではなく実行結果で確認した。

反証した3点: (1)表示後分母への誤縮小はN=6/filter後5/top後3で識別し反証、(2)float/偶数丸めは3.13/1.01/0.01/巨大整数で反証、(3)終端前I/O・前回percent状態漏れはguardと連続mainで反証。部分的な要求はmanual-only分類、誤解を生む「probe構造PASS=機能PASS」は今回実probe失敗を別記、権限注入だけで実拒否を代替していないかも確認した。未観測のOS/Python版や性能上限は新保証せず、仕様外の不正formatter引数への新validation要件を創作しない。特定の未宣言前提・偶然の順序・fixture-onlyな製品依存は見つからず、coincidental-relianceを憶測で付けない。

### Other independent gates and limitations

09-SECURITYはASVS L1/high blocking、7 closed/0 open、risk自己受容0を記録。今回も本体のparser/取得/分母/丸め/状態経路を独立に読取・実行したが、深度L2/L3や別環境を保証しない。新規依存・network境界なし。

09-REVIEWはstandard/4files/指摘0。ただしscopeはdegraded / phase-range / no-task-commit-rows、09-01/02 SUMMARY未解析という制限を保持。このcleanを動作証拠にはしない。09-UI-REVIEWはCLI-only applicability skipであり視覚PASSや24/24ではない。

HERMES.md、.hermes/HERMES.md、.hermes/skills、.agents/skillsは現物でABSENT。公式agent-skills gsd-verifier --skills-onlyは空出力/exit0。追加skill読込はexecute-phase scope guardに拒否されたため、canonical verifier全968行とmandatory/gates/evidence/override/honest/thinking/calibration参照を使用しguardを変更していない。

## Human verification — seven pending manual-only items

最新framework-answersのsource.question=`Present Gap Plan`、source.options=`[Fix all gaps, Skip — mark manual-only, Cancel]`、choice2、source_answer=`Skip — mark manual-only`とQ2方針Aを今回も実読取。開始許可の回答は人間受容ではない。全PLANに`<human-check>` blockなし（全3ファイル読取）で、harvest漏れはない。以下7件をfrontmatter human_verificationにも保存する。

|ID|対象|判定/維持状態|人が行う確認|
|---|---|---|---|
|E-09-01|REQ-12|UNCERTAIN / WARNING / MANUAL ONLY / unclassified/unresolved/null|原要求のedge解釈・分類を確認|
|E-09-02|REQ-13|同上|同上|
|E-09-03|REQ-14|同上|同上|
|E-09-04|REQ-15|同上|同上|
|E-09-05|REQ-16|同上|同上|
|P-09-01|割合の意味付け|UNCERTAIN / WARNING / MANUAL ONLY / descriptor-less unresolved/unverified/flagged=true/tier=null|母集団確率・意味的重要度とする宣伝がないか明示判断|
|P-09-02|保証の宣伝|同上|未承認のplatform/distribution/acceptance保証がないか明示判断|

Eのverification/resolution/reasonはnullのまま、explicit/backstopへ自動分類しない。Pの原文expectedはfrontmatterに無変更で保持し、LLM-judge結果でclosedにしない。これらは実装bug7件ではなく、正式に保留された人間判断である。backstopタグのtruthは今回なく、未分類を架空backstopへ変換しない。

Phase07の保存human_neededと現STATE/ROADMAPのstale記述差分、旧Phase04〜07 UAT、A1/OQ-4、要件Pendingは全て未受容のまま。本reportは旧受容を解除しない。手動確認はmerge時の依頼者判断へ残し、verify-work/phase.complete/次phase/公開/board lifecycleは行っていない。

## Gaps summary / final routing

1. **CLOSED V09-PROBE-01:** 所有者88106a0修正後、宣言probe独立実行exit0とlifecycle4fixtureの正負対照exit0で解消。前回失敗履歴を保持した。
2. **Pending human checks: 7:** E-09-01〜05、P-09-01/02。分類・禁止事項の受容を推定しない。

残存するtruth失敗・欠落/stub・未配線・blocking anti-patternは見つからず、rule1は発火しない。manual-only7件によりordered verdictのrule2で**human_needed**。passed・phase受容ではない。更新は本報告書だけで、source/仕様/設計/承認済みPLAN/STATE/ROADMAP/REQUIREMENTS/configおよび開始時dirtyを変更せず、commit/push/PR/merge/board操作なし。

fingerprintは同一profileの公式`node .../gsd-core/bin/gsd-tools.cjs query verification.fingerprint`を同一covered入力で再実行し、covered_filesとcovered_digestを出力どおり転記。全PLAN/SUMMARYは自動追加、実ソース/依存/仕様/既存実回帰証拠/今回修正probeを含み、report自身・可変STATE/config/answersは含めていない。
