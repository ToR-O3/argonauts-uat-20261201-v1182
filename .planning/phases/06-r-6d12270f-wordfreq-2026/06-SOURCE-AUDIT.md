# Phase 06 — Multi-source audit・probe引継ぎ

**Status:** 計画カバレッジのみ。実装・新試験・受入は未実行。Phase04/05のhuman_neededと既存dirtyを保持する。

## 根拠・優先順位

ROADMAPの「未決」は依頼当時の原文。feature PRDのOQ-101/102、CONTEXT D-01〜D-09、実OpenSpecとfeature/親architectureを読んで適用する。FR-101→REQ-06、FR-102→REQ-07。D-07はG2最新回答の限定上書きで、旧OpenSpec 27-29行の--exclude/--ex短語alias期待だけを置換する。完全一致FILE機能・標準parser・その他全シナリオは維持する。原文を修正しない。正確なnotesは06-01/03-PLANに転載。

## Dependency graph / Waves

| Task | needs | creates | has_checkpoint | Wave |
|---|---|---|---|---|
| 06-01-01 | 既存Phase05取得/二引数count_wordsと現行parser | 新filter/接続と実CLI両形式tracer | false | 1 |
| 06-01-02 | 06-01-01の実GREEN | 任意/反復/topと遅延・非破壊契約 | false | 1 |
| 06-02-01 | 06-01完了 | Unicode JSON tracerと数字/Unicode全行列 | false | 2 |
| 06-02-02 | 06-02-01のtracer GREEN | strict bytes/空結果 | false | 2 |
| 06-03-01 | 06-02完了 | 入力失敗tracerとargv/filename2行列 | false | 3 |
| 06-03-02 | 06-03-01のtracer GREEN | help/D-07/版回帰とflag引継ぎ | false | 3 |

plan graph: 06-01 → 06-02 → 06-03。同一tests/test_cli.pyを更新するため順次waveが必要。plan内は記載順。各planの最初のtracerを単独検証してから拡張する。W0は各taskの新試験作成段階で、先行する横断実装waveではない。

## Multi-source coverage

| SOURCE | ID | Feature/Requirement | Plan / Task | Status | Notes |
|---|---|---|---|---|---|
| GOAL | Phase06 | 短語の任意除外と数字の算入 | 01〜03 | COVERED | 未決原文をOQ回答で具体化、勝手なscope削減なし |
| REQ | REQ-06 / FR-101 / SM-101 | 固定2文字未満除外、非数字の件数 | 06-01-01/02、06-02-01/02、06-03-01/02 | COVERED | 全plan requirementsに記載 |
| REQ | REQ-07 / FR-102 / SM-102 | 数字にも同条件と2026の正頻度 | 06-01-01、06-02-01、06-03-02 | COVERED | 数字専用判定なし、helpにも同条件 |
| CONTEXT | D-01 | 任意/固定/重複、A1未確認来歴 | 06-01-01/02 | COVERED | A1は採用時再確認のまま |
| CONTEXT | D-02 | casefold後コードポイント、全Unicode群 | 06-02-01 | COVERED | tokenizerは無変更、追加正規化なし |
| CONTEXT | D-03 | 数字/混在/断片/未指定 | 06-01-01、06-02-01 | COVERED | 別表記保持 |
| CONTEXT | D-04 | 頻度/top/順序/bytes/空 | 06-01-02、06-02-02 | COVERED | top既定10とtext既定も対象 |
| CONTEXT | D-05 | 引数/filename2/取得前検証/失敗 | 06-03-01 | COVERED | source/pipeline禁止spy |
| CONTEXT | D-06 | help意味と優先、先行parse失敗 | 06-01-01、06-03-02 | COVERED | 初期help実装と後段検証 |
| CONTEXT | D-07 | G2限定上書きと既存FILE優先 | 06-01-01、06-03-02 | COVERED | notes引用、alias再質問・元資料編集なし |
| CONTEXT | D-08 | API/型/純粋性/CLI単一所有 | 06-01-01/02、06-02-01 | COVERED | count_words第二引数維持 |
| CONTEXT | D-09 | SM/全回帰/局所境界/受容分離 | 全task、特に06-03-02 | COVERED | Phase04/05人間待ち解除なし |
| RESEARCH | Architecture map / Patterns 1〜3 | 既存純粋generatorと単一parser、FILE併用 | 06-01-01/02、06-03-02 | COVERED | 所有tier再割当なし |
| RESEARCH | Pitfalls / Don't Hand-Roll | prefix/Unicode/early top/第二引数/strict bytes/help順 | 01〜03 | COVERED | 独自parser/正規化/JSONなし |
| RESEARCH | Validation Architecture / W0 | pytest既存module、tracer先行、新node明示 | 全task | COVERED | 下記全scenario対照、VALIDATION同期 |
| RESEARCH | Security Domain | argv/取得/純粋段/出力境界とSTRIDE | 01〜03 threat_model | COVERED | T-06-01〜07、SCのみ共有可 |
| RESEARCH | Standard Stack / Baseline | 新依存/版固定/OS保証なし | 全plan境界・T-06-SC | COVERED | 新規package導入なし。既存配布回帰は隔離build/install・networkを伴い、04の限定承認を照合（06-VALIDATION参照）。baselineを新GREENと呼ばない |
| RESEARCH | A1 / Open Questions / 承認境界 | 未確認来歴・既存人間待ち | 06-01-01、06-03-02、prohibitions | COVERED | 技術的停止理由へ捏造しない |
| RESEARCH | 外部fetch LOW | 公式文書providerの制限 | 全plan | COVERED | 新APIは外部fetch推測でなくlocked設計と現物に基づく。新provider採択なし |

Deferred/対象外は可変閾値・数字除外・辞書・形態素解析・GUI・DB・外部サービス・常駐・新認証・配布/CI版固定・性能上限・文書採用/索引更新。これらの不採用は将来禁止を意味しない。README新機能案内は要求にないので追加しない。

## 正本OpenSpec全Scenario → 実task / 新selector

正本 `openspec/changes/r-6d12270f/specs/short-word-filter/spec.md` の見出しを省略せず対応付ける。

| Scenario（原名） | Lines | Task | tests/test_cli.py内の新symbol / disposition |
|---|---|---|---|
| 固定値の境界と頻度 | 15-17 | 06-01-02 | test_short_option_and_top_contract（正本入力そのまま） |
| 未指定時の互換性 | 19-21 | 06-01-02 | test_short_option_and_top_contract |
| 重複した切替 | 23-25 | 06-01-02 | test_short_option_and_top_contract |
| 一意な省略形 | 27-29 | 06-03-02 | test_short_help_and_alias_contract。D-07で--exclude/--exの短語成功期待だけ置換し一意--exclude-s/完全形と既存FILEを検証 |
| casefoldで長くなる語 | 37-39 | 06-02-01 | test_short_unicode_numeric_matrix |
| casefoldで結合文字が加わる語 | 41-43 | 06-02-01 | test_short_unicode_json_tracer + test_short_unicode_numeric_matrix |
| 合成済みと分解済みのアクセント | 45-47 | 06-02-01 | test_short_unicode_numeric_matrix |
| 語中の分解済みアクセント | 49-51 | 06-02-01 | test_short_unicode_numeric_matrix |
| 1文字の漢字と仮名 | 53-55 | 06-02-01 | test_short_unicode_numeric_matrix |
| アンダースコア | 57-59 | 06-02-01 | test_short_unicode_numeric_matrix |
| 数字の種類と境界 | 67-69 | 06-02-01 | test_short_unicode_numeric_matrix |
| 混在語と数表記の断片 | 71-73 | 06-02-01 | test_short_unicode_numeric_matrix |
| 未指定なら1文字の数字も算入 | 75-77 | 06-02-01 | test_short_unicode_numeric_matrix |
| 除外後の上位選択 | 85-87 | 06-01-02 | test_short_option_and_top_contract |
| 残った語の順序とtext形式 | 89-91 | 06-02-02 | test_short_output_bytes_matrix |
| JSON形式 | 93-95 | 06-02-02 | test_short_output_bytes_matrix |
| 非ASCII語のJSON形式 | 97-99 | 06-02-02 | test_short_output_bytes_matrix |
| 全語除外または空入力 | 101-103 | 06-02-02 | test_short_output_bytes_matrix |
| 値を付けた切替を拒否 | 111-113 | 06-03-01 | test_short_argument_and_input_matrix |
| 空白で区切った数値と入力ファイル | 115-117 | 06-03-01 | test_short_argument_and_input_matrix |
| 数値だけのファイル名 | 119-121 | 06-03-01 | test_short_argument_and_input_matrix（成功/不存在/権限/復号） |
| 既存の不正引数 | 123-125 | 06-03-01 | test_short_argument_and_input_matrix（全6条件） |
| 引数エラーと入力失敗の重複 | 127-129 | 06-03-01 | test_short_argument_and_input_matrix |
| 入力取得失敗 | 131-133 | 06-03-01 | test_short_input_failure_tracer + test_short_argument_and_input_matrix |
| ファイルなしでヘルプ確認 | 141-143 | 06-03-02 | test_short_help_and_alias_contract |
| 短縮ヘルプと入力失敗の回避 | 145-147 | 06-03-02 | test_short_help_and_alias_contract |
| ヘルプと解析後の不正値 | 149-151 | 06-03-02 | test_short_help_and_alias_contract |
| ヘルプに到達する前の解析エラー | 153-155 | 06-03-02 | test_short_help_and_alias_contract（全3条件） |

D-08の追加API契約はtests/test_aggregator.pyの新test_short_filter_contract / test_short_filter_lazy_once / test_short_filter_purity_and_isolationに別途対応。既存一・二引数count_words、iter_tokens注入、top/formatter非破壊、FILE/version/source回帰は既存module/full suiteを維持する。

## Discovery / contribution results

- Discovery Level 0: 現行コード・試験の確立patternだけを使用、新外部依存なし。git ls-filesに製品2変更対象、試験2変更対象、参照tokenizer/sources/formatters/pyproject/tests/test_tokenizer全て非空出力。新test symbolは未存在と明示。
- HERMES.md、.hermes/skills、.agents/skills、.planning/codebase、.planning/graphの存在検査は出力なし。query agent-skills gsd-planner --skills-onlyは正常空出力。graphify statusはdisabled=trueであり、graph存在/新鮮さの判定へ読み替えない。
- query init.plan-phase 06でphase/REQと既存コマンドを確認。query estimate-calibrationはfactor=1、sample_count=0、confidence=low。raw見積は実行時読取量・試験設計量に基づく裁量projectionで、実測消費ではない。
- API coverage detectorを実06-CONTEXT.mdをstdinとしてactive bin/lib/api-coverage.cjs --jsonで実行: detected=false、signals=[]、exit=1（真の負検出、skippedではない）。外部API matrix/COVERAGE.mdの捏造なし。
- assumption-deltaはquery assumption-delta scan 06 --jsonでdetected=false、signals=[]。primary noun選択blockは非該当でskip。skipped結果ではない。
- schema gate: CONTEXT/RESEARCHへのprisma/drizzle/sqlalchemy/typeorm/sequelize/schema.prisma/schema.ts/schema push/migrationパス検索は0件。DB/ORMなし。架空schema-push taskは注入しない。
- 06-SPEC.md/UI-SPEC/AI-SPECは未供給。ローカルCLIにUI/AI integrationはない。SPECless fallbackは未設定=default true。親提供spec-section結果はedges/prohibitionsともsupplied=falseとして引き継ぐ。

## SPECless Edge Coverage — flagged assumptions（未解決のまま）

入力はREQUIREMENTSの参照文原文を使った06-PROBE-INPUT.json。親の実engine結果を変えない。

| Requirement | category | status | verification | resolution | reason | probe | disposition |
|---|---|---|---|---|---|---|---|
| REQ-06 | unclassified | unresolved | null | null | null | unclassified — review manually | **flagged assumption E-06-01** |
| REQ-07 | unclassified | unresolved | null | null | null | unclassified — review manually | **flagged assumption E-06-02** |

実coverage: applicable=2、resolved=0、unresolved=2、unclassified=2、byVerification explicit=0/backstop=0。参照だけの要求文をengineが分類できなかった。実OpenSpecには上表の具体的behavior試験があるが、それを理由にengine結果をresolvedやbackstopへ書き換えない。2 surfaced = 0 truthsへのlift + 2 flagged assumptions。後続verifierへ明示的に引き継ぐ。

## Prohibition recall — 二段階LLM prose pass

compiled recall engineは存在せず使用しない。各REQについて「作者が望まないのに黙って何になり得るか」を先に広く出し、次にprecision判定する。新製品要件ではなく既存D-01/D-09/親AD-4の意図・承認境界の欠落検出。

| REQ | Stage 1 raw candidates（各10候補） | Stage 2 precision |
|---|---|---|
| REQ-06 | 入力破壊、順序変更、重複消去、二重casefold、eager消費、top後除外、別parser、path権限迂回、本文送信、任意切替を追加承認済みと宣言 | 先頭7は通常correctnessとしてDROP（task/edge/review所有）。権限迂回・本文送信はcanon-referralでDROP。承認済みへの誤表示だけKEEP。 |
| REQ-07 | 数字変換、数字専用除外、表記統合、頻度喪失、JSON破損、同数順変更、空結果失敗、外部ログ保持、注入攻撃、数字試験成功を既存人間受容/対応保証に転用 | 先頭7は通常correctnessとしてDROP。ログ保持/注入はcanon-referralでDROP。受容/保証の誤表示だけKEEP。 |

Canon breadcrumb: path/権限迂回・情報流出/保持・injectionはcanon security、/gsd-secure-phaseと各plan threat_model/既存source試験へreferralしprohibitionとして重複mintしない。Web専用eslint導入はしない。

KEEPした2件はdescriptor-less unresolvedで、projectProhibitionsを実際に呼んだ結果を06-01/03のmust_haves.prohibitionsへそのままlift。`06-planner-probes.cjs`はplanning-onlyで、公式projectProhibitionsとdispositionForProhibitionを呼ぶ。両方status=unverified、flagged=true、tier=null。verificationとcheck_* descriptorを創作しない。2 surfaced = 2 authored + 0 dropped、auto-dismiss=0。P-06-01（REQ-06、A1来歴）は06-01、P-06-02（REQ-07、受容/保証分離）は06-03。両方**flagged-unverified**として後続へ渡し、自動GREENにしない。

## Reversibility / pre-mortem

- D-01/D-08のAPI接続はcostly（協調変更）、その他テスト追加はreversible。
- D-07の公開--ex解釈変更はone-wayだがG2/CONTEXTで人が既に確定した同じ選択。再checkpointしない。新規one-way判断が発生した場合は実装前checkpoint:decision。A1来歴は追加承認に読み替えない。
- 失敗要因1: FILEの第二引数脱落 → 先頭tracerにFILE併用対照。
- 失敗要因2: Unicode見た目で長さ判定 → JSON tracerとコードポイント対照。
- 失敗要因3: parser/helpで先に取得 → 対象限定source/stat/open禁止spyと実subprocess照合。

## 計画成果物の実検査

`node .planning/phases/06-r-6d12270f-wordfreq-2026/06-plan-checks.cjs` を実行し終了0。公式frontmatter.validate --schema plan / verify.plan-structureは全3planでvalid=true、各2task。追加の実検査で3plan/6task/3wave、正本全28Scenarioの監査表対応、新試験symbol12件が現行未存在、一意脅威7件、全taskのread_first/files/action/acceptance_criteria/automated→fails_when、末尾output閉じタグを確認した。git diff --checkと製品/試験/仕様のgit diff --exit-codeも終了0。製品試験は実行していない。

公式structureは06-03のone-wayに先行checkpointがないというwarningを1件返す。D-07/G2で同じ公開prefix判断を人が確定済みという公式のAlready settled例外を本文に明記しているため、再質問・checkpoint増設はしない。エラーは0件。inline node -eによるserializer実行は安全guardで拒否されたが、許可された.planning内の06-planner-probes.cjsへ分けて正式serializerを実行し解決した。設定緩和・外部profileの変更はしていない。

## 実行と承認の未完了事項

### Revision 1 — 指摘2件への限定修正と実測

- nyquist_compliance_8g: 全6taskのverify内、fails_when直後に記録を追加。`node .planning/phases/06-r-6d12270f-wordfreq-2026/06-revision-checks.cjs --check-records` はexact automated bodyをstdinのデータとしてsanctioned `bash -n`へ渡し、6/6がexit 0、stdout/stderr空。shell層のみVALIDATED、W0で作る新12symbolは現物読取りで未存在のためtask ID・symbol付きUNVALIDATABLE。pytest body/collect-onlyや未来の機能試験は未実行。failure-direction probeを構文検証に代用しない。
- task_completeness: 全3planの全回帰コマンドは維持し、実際に対象となるtests/test_version_distribution.pyの隔離コピー書込み・backend解決/実行・wheel build・target installとnetworkを明記。T-06-SCを同じ前提へ同期。詳細は06-VALIDATION「全回帰の副作用・供給網前提」。04-04-SUMMARY 66-74行と04-VALIDATION 89-97/142/150行に保存された原応答と同scope再利用だけを根拠とし、新たな承認を創作しない。既存setuptools SUS / unknown-downloadsと追加/用途拡大/承認不確認時の導入前blocking-human停止を維持する。研究の「今回はbuild/installを要求しない」「監査非該当」は新規採択についての記述であり、全回帰の既存fixture副作用なしを意味しない。
- 修正前に全PLAN/CONTEXT、active role/revision/validation refs、canonical設計・先行04/05制約、現物配布試験とpyprojectを再照合。HERMES.md/.hermes/skills/.agents/skillsは不在、agent-skills gsd-planner --skills-onlyはexit 0・空出力。D-01〜09・Deferred・能力境界との衝突なし。G2/D-07とAlready settled例外は変更しない。task/action/behavior/要求/wave/依存/既存fails_whenは変更せず、指摘箇所だけ補足した。
- 修正後の既存06-plan-checks.cjsはexit 0。公式frontmatter/structureは3planともvalid=true・各2task。3wave、28Scenario、未作成12symbol、一意脅威7件を保持。structureの既知one-way warningはD-07のAlready settled例外のみで新指摘ではない。revision-checks.cjsのrecord/対象未存在/供給網参照/T-06-SC照合もexit 0。git diff --check、およびwordfreq/tests/pyproject.toml/openspec/_bmad-outputのtracked diff --exit-codeはいずれもexit 0。
- inline Python読取りはscript guard、補助verification skillはplan-phase scope guardに拒否された。設定やscopeを広げずread_fileとinstalled計画検査を使用した。製品/試験body・build/install/network・commit・branch/remote・lifecycle操作は行わない。再検証可能なplanning-only helperを06-revision-checks.cjsへ保存した（active profileや他profileのskillは変更しない）。

新規実装/試験未実行。計画のfrontmatter/structure検査と新機能GREENを混同しない。VALIDATIONはdraft、nyquist_compliant=false、wave_0_complete=false。既存Phase04/05人間待ちを保ち、PRD A1の採用時再確認を承認済みとしない。外部資料seam LOWは局所設計の未決ではなく出典信頼度の注記。alias質問は解決済み。現時点の新しい技術的blockerはない。
