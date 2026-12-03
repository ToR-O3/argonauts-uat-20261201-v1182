# Phase 09 — Multi-source Coverage / Execution Contract

## Verdict and scope

GOAL/REQ/RESEARCH/CONTEXT全項目を下表へ割当済み。3 plans / 6 tasks / 3 sequential waves、各plan先頭tracer。計画のみであり製品/試験を変更・実行していない。文書合格とSM-101/102の機能合格、人間受容を分離する。

ROADMAPの既存Goal原文は「wordfreq に、結果の各単語に割合も出す選択肢を足したい。割合を何に対する割合にするか（数えた全単語の数に対してか、表示した単語の回数の合計に対してか）と、小数点以下を何桁まで出すかは、まだ決めていない。text と json のどち」。この実在文言は変更しない。「未決」の当初文章より確定PRD OQ-101/102、OpenSpec、AD-101〜103が優先し、分母/桁数の再質問はしない。

## Multi-source coverage audit

|SOURCE|ID|Feature / constraint|Plan / task|Status|
|---|---|---|---|---|
|GOAL|Phase09|選択制の割合表示、text/json、未指定互換|09-01〜03全task|COVERED|
|REQ|REQ-12 / FR-101|有効化・完全一致・引数/入力失敗|09-01-01 / 09-02-01 / 09-03-01|COVERED|
|REQ|REQ-13 / FR-102|全Counter分母・half-up・text列・空結果|09-01-01/02|COVERED|
|REQ|REQ-14 / FR-103|共有意味・数値percentage・順序/ASCII/LF|09-01-01/02|COVERED|
|REQ|REQ-15 / FR-104|本番編集前stdout/失敗oracle・連続main|09-01-01 / 09-03-02|COVERED|
|REQ|REQ-16 / FR-105|入力不要help・分母/精度/両形式/%|09-02-02|COVERED|
|CONTEXT|D-01|値なし完全一致、旧abbr/取得エラーの保存|09-01-01 / 09-02-01 / 09-03-01|COVERED|
|CONTEXT|D-02|一回計数・min-count/top前N・整数共有helper・keyword total|09-01-01/02|COVERED|
|CONTEXT|D-03|text中央列・2桁・対象/順序・ゼロ空|09-01-01/02|COVERED|
|CONTEXT|D-04|JSON数値/キー順/単位・ASCII/LF・空|09-01-01/02|COVERED|
|CONTEXT|D-05|未指定bytes/診断の旧互換・16条件採取|09-01-01 / 09-03-02|COVERED|
|CONTEXT|D-06|両help経路と%安全表示|09-02-02|COVERED|
|CONTEXT|D-07|SM-101/102・所有境界・scope/保証境界|全task、全plan execution boundary|COVERED|
|RESEARCH|R-01|元Counterの6、filter後5、top後3を区別|09-01-01/02|COVERED|
|RESEARCH|R-02|局所parser候補除外、tuple長非固定、version/--/値文脈保持|09-01-01 / 09-02-01|COVERED|
|RESEARCH|R-03|同helperの整数境界3.13/1.01/0.01/微小/巨大・独立丸め|09-01-02|COVERED|
|RESEARCH|R-04|total Noneと0の区別、旧一引数spy、空pairs正分母|09-01-01/02|COVERED|
|RESEARCH|R-05|短語/FILEは計数前、min-countは表示だけ、元値非破壊|09-01-02 / 09-03-02|COVERED|
|RESEARCH|R-06|JSON bool除外・末尾ゼロ字句は非拘束|09-01-02|COVERED|
|RESEARCH|R-07|編集前独立oracle、helpだけANSI/折返し正規化、usageだけ差分許容|09-01-01 / 09-02-02 / 09-03-02|COVERED|
|RESEARCH|R-08|実取得/target guard/role終了/権限注入と実測の分離|09-02-01 / 09-03-01|COVERED|
|RESEARCH|R-09|旧試験のREADME sample生成と配布buildの隔離|09-03-02、下記具体手順|COVERED|
|RESEARCH|R-10|Phase07現物とSTATE差分、human_needed、A1/OQ-4維持|全plan precondition/boundary|COVERED|
|RESEARCH|R-11|無依存追加、純粋段相互importなし、完成文字列後write|09-01-01/02、全plan T-09-SC|COVERED|
|RESEARCH|R-12|ASVS L1/high blocking、境界別STRIDE|全plan threat_model、VALIDATION threat refs|COVERED|
|RESEARCH|R-13|新群未作成、named正収集・RED/初回GREEN分離・実測時間|全task verify/behavior|COVERED|

対象外はCONTEXT Deferredに従う。分母/桁数選択、別統計、新形式、GUI、外部連携、README/開発環境変更、OS/Python/CI/配布/性能保証追加はplanに入れない。これらをMISSING扱いしてscopeへ戻さない。

## All OpenSpec scenarios → exact planned test nodes

正本 `openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md` のScenario見出し21件。以下の新nodeは現在未作成、後続実行で作成/収集する。CLI nodeのfileはすべて`tests/test_cli.py`、unitは`tests/test_formatters.py`。

|Scenario（原文）|Task|Planned node(s)|
|---|---|---|
|両形式で有効化する|09-01-01|test_percent_tracer_outputs|
|既定の形式で有効化する|09-01-01|test_percent_tracer_outputs|
|既存の引数検証を維持する|09-02-01|test_percent_arguments|
|値付きの割合フラグを拒否する|09-02-01|test_percent_arguments|
|新しいフラグの短縮形を拒否する|09-02-01|test_percent_argument_tracer / test_percent_arguments / test_percent_aliases_and_context|
|割合付きでも入力失敗を維持する|09-03-01|test_percent_input_failure_tracer / test_percent_failures|
|上位選択で分母を縮めない|09-01-02|test_percent_denominator / test_percent_pipeline_wiring|
|丸めのちょうど半分|09-01-02|test_percent_rounding_cli / test_percent_rounding_helper|
|二進浮動小数点で誤差が生じる半分の境界|09-01-02|test_percent_rounding_cli / test_percent_rounding_helper|
|丸め後の合計を補正しない|09-01-02|test_percent_rounding_cli / test_percent_formatter_contract|
|微小な正の割合|09-01-02|test_percent_rounding_cli / test_percent_rounding_helper|
|列順と改行|09-01-02|test_percent_rounding_cli / test_percent_formatter_contract|
|選択と順序を維持する|09-01-02|test_percent_denominator / test_percent_composition|
|数値と単位|09-01-02|test_percent_formatter_contract / test_percent_rounding_cli|
|整数となる百分率の数値比較|09-01-02|test_percent_rounding_cli / test_percent_formatter_contract|
|対象と順序を維持する|09-01-02|test_percent_composition / test_percent_formatter_contract|
|空または語のないファイル|09-01-02|test_percent_empty_cli / test_percent_empty_without_helper|
|未指定の回帰比較|09-01-01 / 09-03-02|test_percent_omitted_bytes / test_percent_consecutive_main|
|既存の失敗の回帰比較|09-01-01 / 09-03-02|test_percent_omitted_failures|
|入力なしでhelpを確認する|09-02-02|test_percent_help|
|百分率記号を含むhelpが正常に表示される|09-02-02|test_percent_help|

補足の既存合成: min-count全表示消失/N>0、FILE/短語全除外/N=0、旧prefix/FILE値/終端後filename/版先行、単一parseと一回計数は対応するpipeline/composition/aliases_and_context/parser_contractで検査する。全21scenarioの機能対応はedge分類5件の解決ではない。

## Formal start precondition (not a planning checkpoint)

保存`07-VERIFICATION.md status: human_needed`と現物min-countの存在、STATE/ROADMAPのPLANNED ONLY記述はそのまま残す。Phase07の正式受容/記録整合または未受容を残した明示Phase09着手許可の原記録がなければ、実行担当は試験/本番編集前に停止する。計画だけならこの回答は不要。Phase07用の旧着手許可をPhase09へ流用しない。Phase04〜07 UAT・A1/OQ-4・既存Pendingを更新しない。

## Isolated focused/full regression — exact future procedure

09-VALIDATION.mdの30秒基準はtask固有の短周期checkのみを対象とする。以下の隔離focused（wave回帰を含む）と09-03-02のfocused/full最終回帰は別枠で必須実行し、各件数・終了値・skip/xfail・実測秒をSUMMARYへ報告する。履歴07-03-SUMMARYのfocused79.77秒/full132.14秒を30秒以内とは扱わず、30秒のためにコマンド・scenario・distribution群を削減しない。

以下は**後続実行用**のshell手順。planningでは実行しない。task固有の新試験はtmp_pathだけを使う。全`tests/test_cli.py`を含むwave回帰とfullはREADME sample生成があるためこのコピーから行う。新製品/試験fileは作らず、編集した既存追跡fileの現在bytesを複製する（HEAD archiveは不可）。

```bash
set -euo pipefail
ROOT=/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/plugin-data/agent-plugin-argonauts-55aeafc7/line/r-a42f35be/work
cd "$ROOT"
: "${TMPDIR:?scratch TMPDIR is required}"
BEFORE=$(git diff --binary -- wordfreq tests README.md pyproject.toml .gitignore docs; git status --porcelain --untracked-files=all -- wordfreq tests README.md pyproject.toml .gitignore docs)
COPY=$(mktemp -d "$TMPDIR/09-regression-XXXXXX")
git ls-files -z -- wordfreq tests README.md pyproject.toml .gitignore docs | tar --null -T - -cf - | tar -xf - -C "$COPY"
test -f "$COPY/wordfreq/__main__.py"
test -f "$COPY/tests/test_cli.py"
test -f "$COPY/pyproject.toml"
(
  cd "$COPY"
  unset PYTHONPATH
  export PYTHONDONTWRITEBYTECODE=1
  export TMPDIR="$COPY/tmp"
  mkdir -p "$TMPDIR"
  export PYTEST_ADDOPTS="--basetemp=$TMPDIR/pytest"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider
)
AFTER=$(git diff --binary -- wordfreq tests README.md pyproject.toml .gitignore docs; git status --porcelain --untracked-files=all -- wordfreq tests README.md pyproject.toml .gitignore docs)
test "$BEFORE" = "$AFTER"
```

fullは09-03-02のみ。wave1/2は同コピー準備でfocusedだけを実行する。関数/runnerを新設せず上の既存commandを再利用。各コピーは個別mktempでfresh、元rootとCOPYを出力記録し実行cwdを確認、timeout600秒以上をツールへ設定する。失敗時も元rootに戻す/生成物をcopy-backする操作はしない。コピーの削除はSUMMARY記録後、正確なmktemp先だけに限定（自動広域rmなし）。distribution試験の取得元/限定承認は09-03前に原記録照合し、未確認ならfullだけを勝手に省かず停止する。

## Fallback: edge no-silent-drop

SPEC section検出はedges/prohibitionsともpresent=false/dataRows=0/supplied=false、default ON。ユーザー供給09-EDGE-COVERAGE.jsonは全5件unclassified/unresolved、verification/resolution/reason=nullである。再分類・自動backstop・架空explicit・無言dismissはしない。

|ID|REQ|Plan flagged_assumptions|Status|
|---|---|---|---|
|E-09-01|REQ-12|09-02|unclassified/unresolved/null|
|E-09-02|REQ-13|09-01|unclassified/unresolved/null|
|E-09-03|REQ-14|09-01|unclassified/unresolved/null|
|E-09-04|REQ-15|09-03|unclassified/unresolved/null|
|E-09-05|REQ-16|09-02|unclassified/unresolved/null|

no-silent-drop equality: surfaced5 = authored flagged assumptions5 + resolved truths0。動作を具体化したことと分類受容は別。旧A1・旧phase edges/prohibitionsも保持する。

## Fallback: prohibition recall → precision → canon referral

各REQに「What could this feature silently become that the author would NOT want, but the spec does not forbid?」を適用した。以下は各10候補のrecall記録、採択済み要件を新規禁止へ二重発行しない。

|REQ|Raw recall candidates (10 each)|Precision/canon outcome|
|---|---|---|
|REQ-12|暗黙有効化、値付き誤受理、prefix誤受理、旧alias喪失、filename横取り、version横取り、二重parse、入力前検証喪失、shell注入、無断外部送信|最初8は既存明示契約/通常correctnessでDROP。shell注入と同意/外部送信canonはsecure-phaseへreferralしDROP。kept0|
|REQ-13|表示語分母、種類数分母、float丸め、補正、語列移動、元Counter破壊、空除算、割合を母集団確率/意味的重要度として宣伝、raw本文漏洩、合計行|割合の誤った意味付けだけtransparencyとしてKEEP P-09-01。通常correctness8候補はDROP、raw本文漏洩はsecurity/privacy canonへreferral/DROP|
|REQ-14|文字列値、比率単位、別キー、キー順変化、bool値、NaN、末尾LF欠落、非ASCIIエスケープ、JSON注入、不要な個人情報保存|最初8は明示契約/通常correctnessでDROP。JSON注入と個人情報保存はcanonへreferral/DROP。kept0|
|REQ-15|既定値変更、旧列増加、空白変更、改行変更、順序変更、旧診断改変、自己参照oracle、前回状態漏れ、非承認データ保持、汎用差別|最初8は通常correctness/試験衛生でDROP。後2はprivacy/fairness canonへreferral/DROP。kept0|
|REQ-16|flag欠落、分母欠落、桁数欠落、json案内欠落、%展開失敗、filename要求、help取得I/O、無断対応/配布/受容保証の宣伝、secret漏洩、同意なきtelemetry|最初7は明示契約/通常correctnessでDROP。保証の宣伝だけtransparencyとしてKEEP P-09-02。secret/telemetryはsecurity/privacy canonへreferral/DROP|

canon breadcrumb: injection/secret disclosure/privacy consent/data retention/generic fairnessは`/gsd-secure-phase`の領域、ここで独自禁止checkをmintしない。既存D-01〜07/AD-101〜103のmust-NOT（補正・float・再計数・再ソート・空ダミー・新依存など）は通常のbehavior/acceptance/actionで維持し、肯定truthへ偽変換しない。

kept2を09-plan-audit.cjsが実`projectProhibitions`へ渡し、flat projectionのstatement/statusだけをそれぞれ09-01/09-02のmust_haves.prohibitionsへ記載した。status=unresolved、verificationなし、check descriptorなし。実dispositionはいずれもstatus=unverified/flagged=true/tier=null。P-09-01/P-09-02はこの監査上のIDで、serializerにないfieldをprojectionへ捏造しない。後続の人間判断待ちであり新たな実装要求・承認ではない。no-silent-drop: kept2=authored prohibitions2、unresolved2、dismissed0。raw50は上の理由で48drop/2keep。個別のprecision/canon処置は上表を正本とする。

## Active plan:pre contribution outcomes

`loop render-hooks plan:pre --raw`のactive planner fragment.inlineをそのまま読込み、API coverage、assumption-delta、schema gate、securityの指示を実行した。研究/patternは親工程の既存成果を採用する。初回の未対応--phase flagは実エラー後、正しいrender-hooks呼出しへ修正。agent-skills gsd-planner --skills-onlyは空、追加ローカルskill/HERMESなし。graphify disabledで有効化しない。

09-plan-audit.cjsは実PLAN body全体+roadmap.get-phase sectionを実api-coverage.cjsへ渡し、skippedでないdetected=false/signals[]を取得した。SDK/外部サービス統合はなくAPI coverage checkpoint不要。assumption-delta scan09もskippedでないdetected=false、問い不要。schemaは指定ORMパスの決定的regexをPhase section+CONTEXT+RESEARCH+全PLANへ適用してdetected=false/matches[]、DB push task不要。新packageなしのgate n/aは既存distribution fixtureの限定取得承認と区別する。ASVS L1/highは全PLAN脅威表に反映した。

## Artifacts this phase produces — exhaustive inventory

### Production changes (future execution only)
- 変更file: `wordfreq/__main__.py`, `wordfreq/formatters.py`。新製品file0。
- `_PercentArgumentParser`、`_PercentArgumentParser._get_option_tuples`。
- `--percent`（値なし、default=False）、`argparse.Namespace.percent`、main内ローカル`total`。
- 既存`format_text`/`format_json`へkeyword-only `total: int | None = None`追加。
- `_percentage_hundredths(count: int, total: int) -> int`。
- JSON objectの`percentage`数値field。新endpoint/service/db/environment knobなし。

### Tests (future execution only, all in existing tracked files)
- `tests/test_cli.py`: `PERCENT_OMITTED_CASES`, `PERCENT_OMITTED_FAILURES`, `test_percent_omitted_bytes`, `test_percent_omitted_failures`, `test_percent_tracer_outputs`, `test_percent_denominator`, `test_percent_pipeline_wiring`, `test_percent_composition`, `test_percent_rounding_cli`, `test_percent_empty_cli`, `test_percent_argument_tracer`, `test_percent_arguments`, `test_percent_aliases_and_context`, `test_percent_parser_contract`, `test_percent_help`, `test_percent_input_failure_tracer`, `test_percent_failures`, `test_percent_consecutive_main`。
- `tests/test_formatters.py`: `test_percent_formatter_contract`, `test_percent_rounding_helper`, `test_percent_empty_without_helper`。
- 追加top-level helper/conftest/fixture fileなし。必要なspyは各test内ローカル、既存runner/guard/delegate patternを使う。

### Planning / evidence files
- 今回新規: `09-01-PLAN.md`, `09-02-PLAN.md`, `09-03-PLAN.md`, `09-SOURCE-AUDIT.md`, `09-plan-audit.cjs`（このphase dir）。
- 今回scoped patch: `.planning/ROADMAP.md`のPhase09 plan count/listだけ、`09-VALIDATION.md`のtask/wave/threat/実行境界だけ。
- 将来の実行完了時のみ: 同dirの`09-01-SUMMARY.md`, `09-02-SUMMARY.md`, `09-03-SUMMARY.md`。
- 既存CONTEXT/RESEARCH/PATTERNS/EDGE/STATE/要件/config/他工程dirtyは変更しない。

## Grounding / estimates / verification record

現物4変更fileと参照aggregator/pyprojectはgit ls-filesで追跡確認、runtime mirror採用なし。history-digestからPhase07-01/03とPhase06-03のfull SUMMARYを選択読取、親AD-1〜8と現物段順を照合した。旧phaseの成功数値は引用履歴であり今回再実行ではない。

estimate-calibration: factor1/applied=false/sample_count0/confidence low。raw projections 30000/22000/24000 tokensにfactorを掛け同値、自己確信値は使わない。files_modifiedが共有するため全plan逐次wave1→2→3、各2tasks、max変更4files/task、checkpointなし（外部開始前提不成立は停止）。

09-plan-audit.cjs/node --checkは実行exit0。自動verify11本の全shell bodyをbash -nへstdinで渡してすべてexit0、本文を実行していない。新node未作成はtarget検証不能として明記し、機能合格を捏造しない。先行focused/full command2本はverbatim継承。全3PLANのfrontmatter.validate --schema planとverify.plan-structureはvalid=true/errors[]/warnings[]、2tasksずつ。最終patch後にも同検査を再実行する。
