---
phase: 07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top
verified: 2026-12-03T02:41:58Z
status: human_needed
score: 13/13 must-haves verified
behavior_unverified: 0
overrides_applied: 0
covered_files: [".planning/argonauts/r-feca686a-prd.md", ".planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-01-PLAN.md", ".planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-01-SUMMARY.md", ".planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-02-PLAN.md", ".planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-02-SUMMARY.md", ".planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-03-PLAN.md", ".planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-03-SUMMARY.md", ".planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-CONTEXT.md", ".planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-SOURCE-AUDIT.md", "README.md", "openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md", "pyproject.toml", "tests/test_aggregator.py", "tests/test_cli.py", "wordfreq/__main__.py", "wordfreq/aggregator.py", "wordfreq/formatters.py", "wordfreq/sources.py", "wordfreq/tokenizer.py"]
covered_digest: "v4:sha256:026856785bbd4f395d5ae7b910f89839647609047d02a9c07dc7783059a00bae"
decision_coverage:
  honored: 0
  total: 0
  not_honored: []
flagged_assumptions:
  - {id: E-07-01, requirement_id: REQ-08, category: unclassified, status: unresolved, verification: null, resolution: null, reason: null}
  - {id: E-07-02, requirement_id: REQ-09, category: unclassified, status: unresolved, verification: null, resolution: null, reason: null}
  - {id: E-07-03, requirement_id: REQ-10, category: unclassified, status: unresolved, verification: null, resolution: null, reason: null}
  - {id: E-07-04, requirement_id: REQ-11, category: unclassified, status: unresolved, verification: null, resolution: null, reason: null}
human_verification:
  - test: "E-07-01 / REQ-08: マージ時の案内で、参照先FR-101・RULE-101/102とSOURCE-AUDITの未分類edgeを人が照合する。UTF-8入力 apple apple apple banana banana cherry に --min-count 2 を指定し、続けて --min-count 0 と負値の案内を確認する。"
    expected: "2回のbananaと3回のappleだけが元の件数で残る。1未満では結果stdoutなし・終了2で下限が理解できる。未分類edgeについて人の確認記録を別途残すまでunclassified/unresolved/nullを維持する。"
    why_human: "保存済みSkip — mark manual-onlyの対象。参照のみの要求文による分類の妥当性と利用者向け診断の明瞭さは、自動試験の成功では受容できない。"
  - test: "E-07-02 / REQ-09: マージ時にFR-102・RULE-103と未分類edgeを照合し、同じ入力で --min-count 2 --top 1 と --top 5 をtext/jsonで確認する。省略と --min-count 1 の互換性も確認する。"
    expected: "top1はapple3、top5はapple3/banana2のみ。省略と明示1は従来結果で一致し、除外語で補充しない。分類・受容は人の記録まで未解決のままとする。"
    why_human: "動作は実証済みだがE-07-02自体はmanual-only/unclassified。機械的な出力一致を人間受容に昇格させない。"
  - test: "E-07-03 / REQ-10: マージ時にFR-103と未分類edgeを照合し、入力なしの python3 -m wordfreq --help を読み、既定1・未満除外・一致包含・下限エラー・top前適用を利用者として確認する。"
    expected: "--min-count Nと確定した英語説明が表示され、入力なしで終了0・stderr空。意味と案内の明瞭さを人が判断するまで分類と受容は未解決のまま。"
    why_human: "自動照合は文言と終端順を証明するが、manual-only分類判断と説明の理解しやすさを代行しない。"
  - test: "E-07-04 / REQ-11: マージ時にFR-104と未分類edgeを照合する。README Usageの前提を確認し、既存sample.txtがあれば別コピーを用い、記載UTF-8入力を保存して原文の python3 -m wordfreq sample.txt --min-count 2 --top 5 を実行する。成否によらず自作sampleだけ削除する。"
    expected: "英語Usageの説明と例が理解でき、終了0・stderr空、README原文の実タブ/LF付き期待出力とbytes一致する。既存sampleは不変、自作sampleは残らない。人の確認まで分類・受容は未解決のまま。"
    why_human: "原文再現と安全性の自動試験は合格しているが、manual-onlyのE-07-04と利用者による文書導線の受容は別に残る。"
---

# Phase 07: 最小出現回数フィルタ Verification Report

**Phase Goal（公式roadmap.get-phase原文）:** wordfreq に --min-count N の選択肢を足す。出現回数が N 回より少ない単語を結果から外す（ちょうど N 回の単語は残す）。既定は 1 で、指定しない時の結果は今と同じ。N が 1 より小さい時は、--top と同じく

**Verified:** 2026-12-03T02:41:58Z  
**Status:** human_needed  
**Re-verification:** No — 初回。既存VERIFICATIONは04/05/06の三件のみで07にはなかった。

ROADMAPのgoalは上記の位置で途切れているため勝手に補正しない。公式queryはmode=null、success_criteria=[]。下限時の分かる案内と終了2、help、READMEを含む完全な契約は承認済みPRD・OpenSpecと三つのPLANで照合した。SUMMARYの完了宣言を動作証拠とはしない。

## Goal Achievement

### Observable Truths

ROADMAPに独立SCがないため、三PLANのmust_haves.truths全13行を監査単位とした。重なる説明は出典を残して同じ実証に対応させた。以下のVERIFIEDは実装と工程境界の証拠であり、人間受容を意味しない。

| # / Source | Truth | Status | Evidence |
|---|---|---|---|
| 1 / 07-01 T1 | D-01/D-03: N未満だけ除外、一致以上・頻度・両形式保持、選別後top既定10/指定値 | ✓ VERIFIED | aggregator.py:21–28、main:143–145。tracer/output_matrix/default_compatibilityを独立再実行。固定bytes oracle、12語の既定10、空結果も検査。 |
| 2 / 07-01 T2 | D-02/D-10: 新Counter・非破壊、CLIのみcount→filter→top、省略時1 | ✓ VERIFIED | aggregator.py:21–23、main:7,143–145。purity_isolation 1件とpipeline_wiring 12件が独立合格。delegate spyで順序・閾値・identityを観測。 |
| 3 / 07-01 T3 | D-04/05/07: 単一parserの通常int/store/help、top→min→取得と固定説明 | ✓ VERIFIED | main:73–100,120–139。parser_contract、argument_precedence、help_contractが合格。整数解析を独自実装していない。 |
| 4 / 07-01 T4 | D-08/09: 日本語既存例維持、英語Usageの原文コマンドと実tab/LF期待bytes一致 | ✓ VERIFIED | README:5–62,64–94、test_cli.py:394–438,515–518。readme_exampleを独立実行し、stripや改行変換なしで一致。 |
| 5 / 07-01 T5 | D-11: Phase06ゲートの許可確認、試験で旧pendingを受容しない | ✓ VERIFIED | framework-answers.jsonの79338dfを指す明示着手許可とPrevious Issues=Proceed anywayを読取確認。要件は全Pending。本報告も旧phaseを変更しない。 |
| 6 / 07-02 T1 | D-04/05: 解析後top→min→取得、変換エラーは出現順の最初が先行 | ✓ VERIFIED | main:121–127。argument_precedence 14件・invalid_argumentsの独立実行で最終診断の唯一性、終了2、取得/下流非到達。 |
| 7 / 07-02 T2 | D-06: 標準intの全表記・欠落・反復・4prefix・runtime上限維持 | ✓ VERIFIED | main:80–85。numeric_forms/abbreviations/repeated_arguments/huge_decimal/parser_contractが合格。子4300桁probe後5000桁拒否、既存top対照あり。 |
| 8 / 07-02 T3 | D-07: 入力なしhelpと固定説明、help到達後に解析/下限へ進まない | ✓ VERIFIED | help_contractを独立再実行。幅40/120、ANSI除去→空白正規化、先行abc/後続abc/先行0を検証。 |
| 9 / 07-02 T4 | D-10/11: 引数/help/version終端で取得・新filter未到達、完全一致versionと旧選択肢保持 | ✓ VERIFIED | main:14–20,103–139、terminal_main guard。version_compatibility/terminal testsが合格。最初の--以後、非完全形も対照。 |
| 10 / 07-03 T1 | D-05/10: 有効閾値の不存在/dir/実権限/UTF-8失敗は既存InputError・1・空stdout・対象原因・tracebackなし | ✓ VERIFIED | sources.py:19–24、main:135–139。input_failure_tracer/matrixが合格、今回も実権限を含めskipなし。除外FILE失敗2との区別・下流禁止あり。 |
| 11 / 07-03 T2 | D-01/02/03: 短語/除外併用も正規化→選別→excluded付き計数→頻度→top→共通format、非破壊 | ✓ VERIFIED | main:128–146、composition/consecutive_mainの独立合格。固定pair oracleと実delegate順序・identity・snapshotを使用。 |
| 12 / 07-03 T3 | D-08/09: README成功/失敗の自作sample cleanup、既存sample保護、raw bytes保持 | ✓ VERIFIED | helper:416–438、readme_safety:446–512。18件を独立実行。実CLI後不一致・例外・timeout・shell風改変・tab/CRLF改変対照。 |
| 13 / 07-03 T4 | D-11: 全OpenSpecと新旧回帰の証拠、人の受容・旧pending・未分類4件を分離 | ✓ VERIFIED | 独立collection auditで36scenario対応漏れ0、23関数279ケース。全279ケースを独立合格。新旧fullは親の実run-with-timeout600結果1067 passed/125.25sを引継ぎ、本verifier自身のfullとは区別。manual-only4件を本報告へ保持。 |

**Score:** 13/13 truths verified、behavior_unverified=0。分類未解決4件は別の人間確認事項であり、満点でもstatusをpassedにはしない。依存前提は保存済み明示許可、段順はコードの逐次合成、入力は現実の利用者も与えるファイルであり、特定できるcoincidental-relianceは見つからなかった。

### Required Artifacts

| Artifact | Expected | Status | L1/L2/L3 evidence |
|---|---|---|---|
| wordfreq/aggregator.py | 純粋filter_counts、既存API保持 | ✓ VERIFIED | 現物21–28行。>=による新Counter、CLIがimportして実呼出し。 |
| wordfreq/__main__.py | min-count/parser/下限/合成 | ✓ VERIFIED | 81–85,120–147。実module subprocessから到達。 |
| tests/test_aggregator.py | 3つの新API試験関数 | ✓ VERIFIED | 173–238。値・identity・I/O禁止・状態分離のassert、収集・実行済み。 |
| tests/test_cli.py | 三PLANの新CLI試験群 | ✓ VERIFIED | 31–920。実subprocess/実main/delegate/禁止guard、全min_count収集・実行。 |
| README.md | 英語Usage、入力/原文コマンド/raw期待出力/前提/後始末 | ✓ VERIFIED | 64–94、実READMEから抽出してCLI実行。 |

公式verify.artifactsは07-01=5/5、07-02=1/1、07-03=1/1 all_passed=true。重複するtests/test_cli.pyは上表で一度だけ掲載した。

### Key Link Verification

| From | To | Via | Status / independent evidence |
|---|---|---|---|
| main | aggregator | count→filter→top | ✓ WIRED — main:7,143–144、pipeline_wiringの実delegate順とidentity。 |
| tests/07-01 | README | 原文抽出→実CLI→bytes照合 | ✓ WIRED — test_cli:394–438,515–518、独立合格。 |
| tests/07-02 | main | 同argvのsubprocessとmain終端照合 | ✓ WIRED — test_cli:628–738,805–920、独立合格。 |
| tests/07-03 | sources | 実read_textと失敗後禁止 | ✓ WIRED — test_cli:45–211、sources実境界へdelegate、独立合格。 |
| tests/07-03 | main | option合成と連続main | ✓ WIRED — test_cli:219–391、実順序・snapshot、独立合格。 |
| tests/07-03 | README | 既存sample/失敗cleanup対照 | ✓ WIRED — test_cli:416–512、18対照の独立合格。 |

公式verify.key-linksの文字列heuristicはREADME二行だけtrue、それ以外四行は「Target not referenced in source」でfalseだった。Pythonの`.aggregator`、`from wordfreq import __main__ as cli, sources`、`python -m wordfreq`を実パス名文字列と結び付けない制限である。出力を隠さず、上記の直接import/呼出し読取と実delegate試験で各リンクを追跡した。実際のNOT_WIREDはなく、overrideによる受容も行っていない。

### Data-Flow Trace (Level 4)

| Value | Real source / path | Status |
|---|---|---|
| text / tokens | FileSource UTF-8 read→iter_tokensの\w+抽出/casefold→任意short | ✓ FLOWING |
| excluded / counts | 除外FILEの正規化frozenset→count_words(tokens, excluded)の実Counter | ✓ FLOWING |
| filtered / pairs | counts→新Counterの>=条件→件数降順/語昇順top | ✓ FLOWING |
| stdout | 同一pairs→既存text/json formatter→main stdout.write | ✓ FLOWING |

固定の返却値やmockで製品出力を置換していない。delegateは実処理へ渡し、期待値は独立の固定bytes/pairから得る。

### Behavioral Spot-Checks（今回の独立実行）

すべて `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest <node> -q -p no:cacheprovider`。各named checkは10秒未満、終了0。

| Node | Result | Status |
|---|---|---|
| tests/test_aggregator.py::test_min_count_filter_purity_isolation | 1 passed in 0.06s | PASS |
| tests/test_cli.py::test_min_count_pipeline_wiring | 12 passed in 1.56s | PASS |
| tests/test_cli.py::test_min_count_argument_precedence | 14 passed in 1.32s | PASS |
| tests/test_cli.py::test_min_count_readme_safety | 18 passed in 1.67s | PASS |

補足の選択実行は次の一回。上記と重複しない残り全min_countケースを検証した。

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -k 'min_count and not pipeline_wiring and not argument_precedence and not readme_safety and not filter_purity_isolation' -q -p no:cacheprovider
```

**234 passed, 553 deselected in 36.32s / exit0。** 上のnamed checksと合わせて全279 min_countケース、失敗・skip・xfailなし。これはfullではなく、配布群も再実行していない。新規install/buildなし。親から渡された配布群込みfullの実出力1067 passed/125.25s（timeout600、skipなし）は別の回帰証拠であり、SUMMARYの数字を独立再実行として流用しない。

### Probe Execution / Scenario Audit

- conventional scriptsディレクトリは存在せず、PLANにprobe-*.shの宣言もない。実行必須shell probeの欠落はない。
- 本verifier作成の読取り用 `.planning/tmp/07-goal-verifier.py` を実行、exit0。OpenSpec原文36見出しをSOURCE-AUDIT表へ照合し、対応node名16、存在するmin_count関数23、実pytest collection279ケース、scenario漏れ/node欠落/未収集node/debt markerすべて0。
- edge四件はSOURCE-AUDITのdeterministic結果を維持する。新しい分類probeや分類判断でmanual-only回答を迂回していない。三PLANのprohibitions=[]、追加survivorなし。架空のtest-tier enforcementを作らない。

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|---|---|---|---|---|
| REQ-08 | 01/02/03 | r-feca686a/FR-101参照。包含・既定1・不正値・標準解析・取得失敗 | 動作SATISFIED / 人間確認待ち | truth1–3,6–7,9–11、E-07-01未解決。 |
| REQ-09 | 01/02/03 | r-feca686a/FR-102参照。選別後top・既存形式/順序 | 動作SATISFIED / 人間確認待ち | truth1–2,11、E-07-02未解決。 |
| REQ-10 | 01/02 | r-feca686a/FR-103参照。help説明と終端 | 動作SATISFIED / 人間確認待ち | truth3,8–9、E-07-03未解決。 |
| REQ-11 | 01/03 | r-feca686a/FR-104参照。英語Usage/安全な原文再現 | 動作SATISFIED / 人間確認待ち | truth4,12、E-07-04未解決。 |

REQUIREMENTSのPhase07割当とPLAN配列の和集合は同じREQ-08〜11で、ORPHANEDなし。REQUIREMENTS.mdのcheckboxとTraceabilityは全てPendingのまま変更していない。

### Decision Coverage

Decision coverage gate disabled by config.

公式queryはskipped=true、reason=`workflow.context_coverage_gate is false`、honored=0/total=0を返した。0/0を「全決定を機械認定」と解釈しない。D-01〜11は上のtruth対応と現物で別途照合した。

### Anti-Patterns Found

対象はgit実差分の5ファイル（README、二試験、二製品source）。TBD/FIXME/XXX/TODO/HACK/PLACEHOLDERは検索と独立scriptの両方で0。新規空実装・固定結果・console-only・入力破壊・相互import・shell実行sinkは見つからなかった。既存versionのException処理を新しいstubと誤判定しない。git diff --checkと製品/試験/README/pyprojectのHEAD対作業木差分検査はexit0。

反証点として、境界で一致語まで除外する誤り、出力同値に隠れるfilter/top逆順、README期待値の正規化による偽合格を確認した。それぞれ>=の現物/固定bytes、delegate呼出順、tab/CRLF改変拒否の実行で否定された。要求の受容は未完了という実在する制約を保持。検査した新規試験に循環oracleや未検査の必須エラー経路は見つからなかった。

### Test Quality Audit

| Test file | Linked Req | Active evidence | Disabled / skipped | Circular | Assertion level | Verdict |
|---|---|---|---|---|---|---|
| tests/test_aggregator.py | 08/09 | 新関数3群を収集・実行 | 新群の恒久skip/xfailなし、今回skip0 | なし | 値・identity・非破壊・I/O禁止・状態分離 | PASS |
| tests/test_cli.py | 08–11 | 全min_count群を収集・実行 | 実権限bypass時の条件skipあり、今回は実権限も実行しskip0 | なし | 固定bytes/pair、実delegate、終端禁止、cleanup | PASS |

実入力を書き込むfixtureは期待値を製品出力から生成するものではない。JSONの標準直列化をoracleに使用する場合もpairは固定され、製品formatterは呼ばない。READMEは原文期待ブロックと固定仕様bytesの両方を照合する。全279ケースが実行され、disabledだけで証明している要件・insufficient assertionのblockerはない。

### Human Verification Required

**4件。frontmatterのhuman_verificationが正確な引継ぎ項目である。** E-07-01/REQ-08、E-07-02/REQ-09、E-07-03/REQ-10、E-07-04/REQ-11をマージ時の案内に引き継ぐ。保存済みの最新回答は `Skip — mark manual-only` であり、分類・受容の許可ではない。各項目はcategory=unclassified、status=unresolved、verification/resolution/reason=nullを維持する。

ユーザー向けCLIの診断・help・READMEの理解しやすさも該当する人間確認へ含めた。人工的なGUI/画面確認は追加しない。PLANのhuman-checkブロックはない。behavior-unverified truth、backstop truth、未解決prohibitionから追加した項目もない。

### Gaps Summary / Stop Boundary

実装のFAILED truth、MISSING/STUB artifact、実NOT_WIRED、blocker anti-patternは確認されなかった。一方でmanual-only四件が非空なので、公式Step9の順序により**human_needed**。未分類項目を自動試験の成功で消さず、Nyquistはvalidated PARTIAL / nyquist_compliant=false / wave_0_complete=falseを維持する。将来phaseへ勝手にdeferしたgapはない。

Phase06六件pending、PRD A1、Phase04/05 human_neededなどの旧未受容は本検証で受容・再審査しない。securityは既存L1/high・7 unique closed/0 open、UIはCLI-only N/A、standard reviewはcleanという別工程の記録であり、人間受容の代わりにはしない。

## Verification Metadata / Scope

- installed agents/gsd-verifier.md全968行を二分して読了。required references、bootstrap/discovery、thinking/few-shot、wiring、canonical templateも読取り、明示ロードの公式roleとして実施した。
- HERMES.md、.hermes/skills、.agents/skillsは存在しない。公式agent-skills gsd-verifier --skills-onlyは空・exit0。追加verification-before-completion skill読込みは工程scope guardが拒否し、許可設定を変更せず公式roleの証拠要件で検証した。
- fingerprintは公式query verification.fingerprintのcovered_files/covered_digestをコピー。PLAN/SUMMARYはCLIが追加。自報告、UAT、STATE、更新予定の自己報告gate artifactsは入力に含めていない。
- 本報告と読取り検査scriptだけ作成。承認済み要求/仕様/計画/設計、製品、試験、STATE/ROADMAP/REQUIREMENTS、既存UAT、既存dirty cache/.argonauts-line/他initiativeは編集しない。
- commit、UAT、phase.complete、次phase、push、PR、merge、kanban lifecycleは未実施。人間確認を実行せず、ここで親へ返す。

_Verifier: Hermes / installed gsd-verifier role (explicit full load)_
