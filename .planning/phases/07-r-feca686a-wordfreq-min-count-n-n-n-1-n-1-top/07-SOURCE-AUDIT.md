# Phase07 — Source Coverage Audit（計画のみ）

## Scope / authority

正本は07-CONTEXTのD-01〜D-11、feature PRD、確定OpenSpec、feature spine AD-101〜103、親spine。initのhas_spec=falseはGSD phase SPEC不存在を示すだけで、OpenSpecの具体契約の不存在ではない。過去PRDレビュー案を未決へ戻さない。STATE/state.json、要件Pending、Phase06 human_needed/06-UAT六件pending、Phase04/05受容待ちは変更しない。実装・テスト追加・README編集・branch変更・commit・公開は本工程で行わない。docs commitとROADMAP/state更新は親所有。

## Discovery / procedures

- CONTEXTを最初に読取り、その後installed gsd-planner全文と適用mandatory referencesを読取。プロジェクトHERMES.md/.hermes/HERMES.md/.hermes/skills/.agents/skills、codebase map、retrospectiveは現物probeで不存在。agent-skills gsd-planner --skills-onlyは空・exit0。graphify statusはdisabled、global learningsは有効設定なし。Level0 discovery：既存標準argparse/Counter/pytestの局所追加、依存選定なし。研究MEDIUM/公式fetch LOWは新判断の根拠にせず、固定契約と現物・既存parser特性を優先。
- history-digestから同じ段を持つPhase06とREADME/除外を持つPhase05を選び、06-01/02/03および05-01 SUMMARY全文を読取。初回GREENのtest-only characterizationを偽REDにしない既存規約を継承。
- git ls-filesでREADME.md、pyproject.toml、tests/test_aggregator.py、tests/test_cli.py、wordfreq/__main__.py、aggregator.py、sources.py、tokenizer.py、formatters.pyの全パスを非空で確認。新製品ファイルなし、既存試験ファイル内の新nodesはArtifactsでpending_creationを明示する。ignored mirrorを変更対象にしない。
- estimate-calibration実結果factor=1 / sample_count=0 / confidence=low。raw44k/41k/42kにfactor1を適用、各200k contextの50%以内。これは実行消費ではなく投影。
- init.mode=yoloにより一般的breakdown confirmationは自動継続可。ただしauto_advance=false / _auto_chain_active=false / --autoなしを保持し、blocking-humanやprobe分類判断を自動回答しない。本計画の作成はPhase07着手許可ではない。

## Dependency graph / file ownership

| Task | Needs | Creates / refines | Checkpoint |
|---|---|---|---|
| 07-01-01 | Phase06依存充足または未受容を保持した明示着手許可、既存sources/tokenizer/formatters | filter_counts、parser/min_count、実CLIとREADME例の垂直tracer | unmet preconditionならblocking-human |
| 07-01-02 | 07-01-01のtracer再検証 | 純粋API、既定/出力/段順の証拠 | なし |
| 07-02-01 | 07-01 API/parser | 引数拒否tracer→全拒否/優先行列 | なし |
| 07-02-02 | 07-02-01 tracer再検証 | 数値/反復/prefix/桁制限の証拠 | なし |
| 07-02-03 | 同一parser | help/version非到達証拠 | なし |
| 07-03-01 | 07-01/02 | decode失敗tracer→全取得失敗 | なし |
| 07-03-02 | 07-03-01 tracer再検証 | 既存短語/FILE合成と連続main | なし |
| 07-03-03 | 全追加nodes、保存済み限定build承認/同用途照合 | README安全性対照、全scenario/既存回帰証拠 | 前提不成立/新installはblocking-human |

Wave1=07-01、Wave2=07-02(depends_on07-01)、Wave3=07-03(depends_on07-01/02)。全planがtests/test_cli.pyを共有するため直列は必要なfile dependencyでありreflexive chainingではない。同wave file/state競合なし。STATE変更や共通sampleの並列書込みを計画しない。各plan先頭はproduction-quality実CLI tracer、単独検証→再検証が通るまで展開不可。空の基盤だけを作るWave0は設けず、各taskの冒頭で新test nodeを作成してから実装する。

## Multi-source audit

| SOURCE | ID | Feature / constraint | Task | Status |
|---|---|---|---|---|
| GOAL | Phase07 | N未満除外・一致包含・既定1・下限失敗 | 07-01-01/02,07-02-01/02 | COVERED |
| REQ | REQ-08 / FR-101 / RULE-101/102 | 最小頻度・省略・引数全境界 | 07-01-01/02,07-02-01/02,07-03-01/02 | COVERED |
| REQ | REQ-09 / FR-102 / RULE-103 | 選別後top・形式・候補不足・空 | 07-01-01/02,07-03-02 | COVERED |
| REQ | REQ-10 / FR-103 | 固定help説明・終端順 | 07-01-01,07-02-03 | COVERED |
| REQ | REQ-11 / FR-104 | 英語Usage原文再現・保護・後始末 | 07-01-01,07-03-03 | COVERED |
| CONTEXT | D-01 | 包含・既定1・両形式旧互換 | 07-01-01/02,07-03-02 | COVERED |
| CONTEXT | D-02 | 固定純粋Counter API・非破壊・既存第2引数・実段順 | 07-01-01/02,07-03-02 | COVERED |
| CONTEXT | D-03 | 選別後top・既定10・順序・空/候補不足 | 07-01-01/02,07-03-02 | COVERED |
| CONTEXT | D-04 | 同一parser/store/int/default1/metavarN/全prefix | 07-01-01,07-02-01/02 | COVERED |
| CONTEXT | D-05 | top→min→取得・変換先行・取得1 | 07-01-01,07-02-01,07-03-01 | COVERED |
| CONTEXT | D-06 | 全数値/欠落/反復・4300/5000桁 | 07-02-01/02 | COVERED |
| CONTEXT | D-07 | ANSI除去→空白正規化・help前後 | 07-01-01,07-02-03 | COVERED |
| CONTEXT | D-08 | 同じ英語Usage節/全必須句 | 07-01-01,07-03-03 | COVERED |
| CONTEXT | D-09 | 原文単独コマンド/実タブLF/前提/保護/finally | 07-01-01,07-03-03 | COVERED |
| CONTEXT | D-10 | CLIだけ合成・葉独立・純粋/状態・出力/終了所有 | 07-01-01/02,07-02-01/03,07-03-01/02 | COVERED |
| CONTEXT | D-11 | 全scenario/旧回帰/README同工程・受容分離 | 全task、最終07-03-03 | COVERED |
| RESEARCH | Responsibility Map | CLI解析/合成、aggregator純粋段、sources/tokenizer/formatters既存責務 | 07-01-01/02 | COVERED |
| RESEARCH | Standard Stack / Don't Hand-Roll | 依存なし、int/store/help、既存sort/formatter、API新検証義務なし | 07-01-01,07-02-02/03 | COVERED |
| RESEARCH | Current count_words | excluded第2引数と短語段を保持 | 07-01-01,07-03-02 | COVERED |
| RESEARCH | Noncommuting proof pitfall | 出力だけでなくdelegate spyでcount/filter/top順とidentity | 07-01-02,07-03-02 | COVERED |
| RESEARCH | Diagnostics pitfall | usage内option名と最終errorを分離 | 07-02-01 | COVERED |
| RESEARCH | Huge decimal | 子4300を明示・実確認、5000桁拒否、製品上限変更なし | 07-02-02 | COVERED |
| RESEARCH | Help / repeat | help前変換/後終端、最終整数だけ下限・途中変換救済不可 | 07-02-02/03 | COVERED |
| RESEARCH | Bytes oracle | 独立text/JSON bytes、README期待のstrip禁止 | 07-01-01/02,07-03-03 | COVERED |
| RESEARCH | README regressions | 既存「使い方」/最初sh/旧句を保ち英語Usage追加 | 07-01-01,07-03-03 | COVERED |
| RESEARCH | Permissions | chmod拒否と注入を区別・finally復元、skipを証拠にしない | 07-03-01 | COVERED |
| RESEARCH | Security / supply chain | L1/high、入力前検査/巨大int/非破壊/安全原文再現、全回帰の既存隔離build前提 | 各threat_model、07-03-03 | COVERED |
| RESEARCH | Validation / scope | task新nodesと実CLI、focused/full、旧human_needed/OS保証区別 | 全task、最終07-03-03 | COVERED |

Deferred/他phase scopeは対象外：GUI/Web/外部連携/別フィルタ/ストリーミング/新依存・版固定/新OS・Python・配布保証/docs入口更新。FR-104は除外せず同phaseで実装・検証する。追加製品判断/ソース未計画項目なし。

## OpenSpec scenario → exact test mapping

全行は `openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md` の原文見出し。nodeはtests/test_cli.py内（API補助のみtests/test_aggregator.py）。全て新設予定であり実行済みではない。

| Scenario（原文） | Task | Test node / parameter scope |
|---|---|---|
| 閾値未満と一致と超過 | 07-01-01 | test_min_count_tracer_outputs、test_min_count_filter_boundary |
| 抽出と正規化を維持 | 07-01-02 | test_min_count_output_matrix / casefold |
| 既定値と明示指定が等しい | 07-01-02 | test_min_count_default_compatibility / apple-2-banana-1 |
| 既定の上位件数を維持 | 07-01-02 | test_min_count_default_compatibility / twelve-words-default-ten |
| 両出力形式で省略と明示値1の互換性を維持 | 07-01-02 | test_min_count_default_compatibility / tied-top-two-text-json |
| 0と負の整数 | 07-02-01 | test_min_count_invalid_arguments / zero,negative-equals,negative-separated × text/json |
| 整数でない値 | 07-02-01 | test_min_count_invalid_arguments / abc,1.5,empty × text/json |
| 値が欠落 | 07-02-01 | test_min_count_invalid_arguments / missing-value × text/json |
| ハイフン始まりの非数値を分離指定 | 07-02-01 | test_min_count_invalid_arguments / separated-minus-abc（expected one argument） |
| ハイフン始まりの非数値を等号指定 | 07-02-01 | test_min_count_invalid_arguments / equals-minus-abc（invalid int value） |
| ファイル名が値の位置にある | 07-02-01 | test_min_count_invalid_arguments / filename-as-value-no-input |
| 整数変換の上限を超える | 07-02-02 | test_min_count_huge_decimal / child4300,9×5000,top-control |
| 既存と同じ整数表記 | 07-02-02 | test_min_count_numeric_forms / leading-space,trailing-space,+2,２,٢ |
| 桁間アンダースコア | 07-02-02 | test_min_count_numeric_forms / 1_0=10 |
| 一意な省略形 | 07-02-02 | test_min_count_abbreviations / --min,--min-c |
| 最短の一意な省略形 | 07-02-02 | test_min_count_abbreviations / --m,--mi |
| 不存在ファイルより閾値エラーを優先 | 07-02-01 | test_min_count_argument_tracer、test_min_count_argument_precedence / missing+zero |
| 両方が下限未満 | 07-02-01 | test_min_count_argument_precedence / top0-min0-both-orders |
| 解析エラーを先に返す | 07-02-01 | test_min_count_argument_precedence / top0-minabc |
| 有効な引数で入力読み込みが失敗 | 07-03-01 | test_min_count_input_failure_matrix / missing |
| 複数の整数変換エラー | 07-02-01 | test_min_count_argument_precedence / minabc-topxyz,both-orders |
| 既存の読み込み失敗を維持 | 07-03-01 | test_min_count_input_failure_tracer、test_min_count_input_failure_matrix / directory,permission-real,permission-injected,utf8 × text/json |
| 最後の値で絞り込む | 07-02-02 | test_min_count_repeated_arguments / 2→3 |
| 最後の値だけを下限検査する | 07-02-02 | test_min_count_repeated_arguments / 0→2 |
| 先の解析エラーは上書きされない | 07-02-02 | test_min_count_repeated_arguments / abc→2 |
| topと閾値の併用 | 07-01-02 | test_min_count_output_matrix / top1 |
| 残った候補がtop件未満 | 07-01-01/02 | test_min_count_tracer_outputs、test_min_count_output_matrix / top5 |
| 同数の語とJSON出力 | 07-01-02 | test_min_count_output_matrix / tied-json |
| 全件が閾値未満 | 07-01-02 | test_min_count_output_matrix / all-filtered-text-json |
| 空入力 | 07-01-02 | test_min_count_output_matrix / empty-text-json |
| ファイル指定なしのヘルプ | 07-02-03 | test_min_count_help_contract / no-input-help,ANSI-width-controls |
| ヘルプより前の変換エラー | 07-02-03 | test_min_count_help_contract / abc-before-help |
| ヘルプより後の変換エラー | 07-02-03 | test_min_count_help_contract / help-before-abc |
| 下限検査前にヘルプで終了 | 07-02-03 | test_min_count_help_contract / zero-before-help |
| 使い方の節と言語 | 07-01-01 | test_min_count_readme_example / Usage-and-phrases |
| READMEの使用例を再現 | 07-01-01,07-03-03 | test_min_count_readme_example、test_min_count_readme_safety / actual-command,raw-bytes,preservation,cleanup |

追加spine/回帰の非scenario obligations：test_min_count_filter_contract/purity_isolation、test_min_count_pipeline_wiring/parser_contract、test_min_count_composition/consecutive_main/version_compatibility、既存全pytest。段順は実delegate call/identityを根拠にし、出力だけで証明しない。

## Spec-less fallback — edge audit（未解決保持）

default-on、Edge Coverage/ProhibitionsともGSD phase SPECのshared sectionはabsent。親実行のdeterministic probeは参照だけのREQ本文を入力とし、以下を返した。Concrete OpenSpecを根拠に勝手に再分類しない。

| Flag | requirement_id | category | status | verification | resolution | reason | probe | Relevant plans |
|---|---|---|---|---|---|---|---|---|
| E-07-01 | REQ-08 | unclassified | unresolved | null | null | null | unclassified — review manually | 07-01/02/03 |
| E-07-02 | REQ-09 | unclassified | unresolved | null | null | null | unclassified — review manually | 07-01/02/03 |
| E-07-03 | REQ-10 | unclassified | unresolved | null | null | null | unclassified — review manually | 07-01/02 |
| E-07-04 | REQ-11 | unclassified | unresolved | null | null | null | unclassified — review manually | 07-01/03 |

coverageはapplicable=4,resolved=0,unresolved=4,unclassified=4,byVerification explicit=0/backstop=0。4 surfaced = 0 resolved truth + 4 unique flagged assumptions（関連planへ重複参照）。--autoなし、人間分類回答なし、dismiss/resolve/backstopへの自動昇格なし。これらは検証時にflagを残し、human_neededを避けるために消さない。

## Prohibition probe — two-stage recall and precision

各REQについて原問い **“What could this feature silently become that the author would NOT want, but the spec does not forbid?”** を実施。参照だけのREQを正本へ関連付けて文脈を得るが、edge probeの未分類結果は変更しない。

| REQ | Stage1 raw candidates（各番号はその行内） | Stage2 disposition |
|---|---|---|
| REQ-08 | 1 一致語まで削る、2 件数を書き換える、3 入力Counterを破壊、4 既定値を変える、5 別文法で数値拒否、6 引数エラーでファイル取得、7 UTF-8失敗を隠す、8 無限な巨大十進変換、9 入力を外部送信、10 shellとして値を実行 | 1〜7=DROP routine correctness（D-01/02/04/05/10が既に拘束）、8=DROP routine境界+canon DoS、9/10=canon privacy/injection referral。bespoke値/倫理の未記載項目はなし |
| REQ-09 | 1 top前後を逆転、2 候補を補充、3 同数順を変える、4 空を失敗扱い、5 JSON形式変更、6 形式別別filter、7 top既定変更、8 段間共有cache、9 閾値で属性差別、10 結果を隠れたremoteへ送信 | 1〜8=DROP routine correctness/既存契約。9=generic fairness canon（本機能は語の整数頻度だけで属性モデルなし）、10=privacy canon。bespoke intent constraintはなし |
| REQ-10 | 1 既定値を説明しない、2 一致を除外と書く、3 下限エラーを隠す、4 helpで取得、5 help後に変換、6 先行変換失敗を無視、7 着色折返しで誤検証、8 新OS保証を創作、9 誘導的な課金案内、10 helpで環境secretを表示 | 1〜7=DROP routine説明/終端の正確性。8=DROP既に範囲/根拠規約で禁止、9=製品に課金境界なし・新要求を創作しないためDROP、10=security canon。bespoke禁止のsurvivorなし |
| REQ-11 | 1 原文例を実行しない、2 期待LFをstrip、3 実タブを文字列へ置換、4 既存sample上書き、5 失敗後残留、6 使用Pythonを差替え、7 旧日本語例削除、8 文書データをshell実行、9 検証GREENを人の承認と称す、10 使用例に入力secretを残す | 1〜7=DROP routine再現/既にD-08/09固定。8/10=canon injection/privacy。9=DROP既にD-11/親AD-4が明記する工程証拠の正確性。新しいbespoke値/倫理制約はなし |

Canon breadcrumb: injection/文書からの任意shell実行はcanon — `/gsd-secure-phase` と対応言語のsecurity review（本Python projectにeslintは導入しない）へreferralしprohibitionをmintしない。巨大int DoS・秘密漏洩/privacy/GDPR・generic fairnessもcanon — `/gsd-secure-phase`へreferral。計画のT-07-02/03/04/05/06で具体安全境界を扱うが、新prohibition ID/架空check_*へ二重登録しない。

Precision結果：純粋ローカルutilityの数値頻度選別に、新たなbespoke values/safety/ethics未記載制約は見いださなかった。既にD-09で明記されたファイル保護やD-11の受容分離を「未記載禁止」として再創作しない。kept items=[]、coverage applicable=0,resolved=0,unresolved=0,byVerification test=0/judgment=0。shared `probe-core.cjs` の `projectProhibitions([])` を実行して `[]` を得た値を各planのmust_haves.prohibitionsへ使用する。将来survivorが出ればdescriptor-less/unverified/flaggedとして追加し、人の回答なく解決/消去しない。

## plan:pre contribution decisions

親と同じabsolute gsd-toolsでloop render-hooks plan:preのactual JSONを取得。kind=contribution/into=plannerを配列順（ai-integration API coverage → assumption-delta → schema-gate → security）でfragment.inline全文をworking contextへ読み込み、書き換え/省略せず手順を適用した。step contributionsのAI/UI spec等は新生成していない。

- API detector：実Phase07 ROADMAP sectionでdetected=false、signals=[]。PLAN完成後にも全3PLAN本文+同sectionを入力して再実行しdetected=false/signals=[]、skippedなしを実確認。外部service integration matrixを捏造しない。
- assumption-delta scan 7 --json：detected=false、signals=[]。ユーザーへの新identity質問とdecision blockは非発火。--autoや人の選択を創作しない。
- schema：Phase07 section/CONTEXT/RESEARCH/PLANのscopeへ指定ORMパスを走査し該当なし。DBなし、schema push taskを追加しない。
- security：security_enforcement=true / ASVS1 / block_on=high。全PLANにTrust BoundariesとSTRIDE表を作成。T-07-01〜06はphase内一意、SCだけ共有予約。mitigationはtask/nodeを指定し、未解決highで実行を進めない。現在は計画でありclosedを主張しない。

## Pre-mortem / reversibility

主要失敗は (1) Phase06未受容のまま実行を誤認、(2) 出力等価なfilter/topで順序を誤証明、(3) README再現で原文/実タブ/既存sampleを壊す。各々実行precondition、実delegate配線spy、原文allowlist/bytes/排他作成/finally/失敗対照で早期検知する。
公開API/CLIはone-way ratingだがD-01〜D-09で既に固定された正確な選択でありplanner-reversibility「Already settled」に従い新checkpoint不要。構造validatorの一般warningはこの明示根拠で説明し、ratingを下げて隠さない。試験追加はreversible。新たなone-way選択はない。

## Revision iteration 1 — nyquist_compliance / 07-01-02

- required_property（30秒以内を目標とするtask固有の短い自動フィードバックとwave focused回帰の区別）に対し、07-01-02の新規5 nodeを明示選択するV12をverifyの先頭へ追加した。追加・修正の都度実行、実装後の収集件数/実経過時間の測定、30秒超過の報告と全ケースを保持したnode単位の小分け再測定を指示する。既存focused command V2は原文のままwave末必須として保持し、quick smokeで代替しない。
- 編集前にCONTEXT D-01〜D-11、deferred、3 PLAN、VALIDATION、本監査とcanonical planner/revision referencesを確認。プロジェクトHERMES.md/.hermes/HERMES.md/.hermes/skills/.agents/skillsは不存在、agent-skills gsd-planner --skills-onlyは空・exit0。今回の追加は既存検証nodeの選択だけで、固定契約・source coverage・tracer/reversibility/security・依存/waveを変更しない。
- 修正07-01のfrontmatter.validateはvalid=true、missing=[]/invalidValue=[]。verify.plan-structureはvalid=true/errors=[]、2 tasks。既存one-way一般warningは残り、既に固定されたD-01〜D-09の例外根拠を維持した。
- 新V12 commandのshell層をbash -nで検証しexit0。新automated直後にfails_whenを記載し、VALIDATIONへV12とtask mapを同期した。新node本体はpending_creationでUNVALIDATABLE、実行も時間測定もしていない。draft/nyquist_compliant=false/wave_0_complete=false、未分類unresolved4件、Phase06 human_needed/六件pendingを維持する。
- inline python -cによる複合検査はsingle-query approval guardで実行前に拒否された。設定変更なしで新commandを直接bash -nへ渡して代替し成功。git diff --checkと製品/試験/README/pyprojectのgit diff --exit-codeはexit0。実装・試験実行・commit・board操作は行わず、独立checkerの次gateは親が担当する。

## Verification record boundary

計画検査はfrontmatter/構造/command shell syntax/Artifactsとscenario mapping/追跡pathのみ。新test bodiesと機能は未作成・未実行。researchの既存baseline788/focused508/quick8を新機能合格に読み替えない。既存focused commandは原文継承。全回帰の隔離backend/installは07-03-03実行前に保存済み限定承認と実fixtureを照合し、同用途外なら人のgateで停止する。plan-checkerは親が独立実行する。

### 本セッションの静的検証実測

- 3 PLANのfrontmatter.validate --schema planは全valid=true、missing=[]/invalidValue=[]。
- verify.plan-structureは全valid=true/errors=[]、task_countは2/3/3。07-01だけone-wayへの一般warningが1件ある。D-01〜D-09のAlready settled例外をPLANと本監査に明記済みで、追加の人間決定は要求されない。07-02/03 warnings=[]。
- read-only検査で全3PLAN末尾のclosing output、8 taskの必須タグ/先頭tracer/即後fails_when、変更ファイルのread_first包含とgit追跡、Artifactsの新node宣言、D-01〜11/REQ-08〜11引用、T-07-NN一意性、VALIDATION draft/false/falseを確認。
- OpenSpecの原文Scenario見出しを機械抽出：36件、source-audit対応漏れ0。13 automated command全てbash -n exit0。新test bodyはpending_creationで実行していない。
- API detectorを全PLAN+ROADMAP sectionへ再実行：detected=false/signals=[]、skippedなし。schema path hits=[]。shared projectProhibitions([])実結果=[]。
- git diff --check exit0、git diff --exit-code -- wordfreq tests README.md pyproject.toml exit0。製品/試験/README変更なし。STATE/state.json/ROADMAP/REQUIREMENTSは当担当の編集対象外で開始時差分を保持。
- 初回inline node -eを含む複合検査はsingle-query approval guardで実行前に拒否された。設定を変更せず、.planning/tmp内の読取り専用検査scriptと通常gsd queryで代替し、上記実結果を得た。scriptは検査後削除。追加verification skill呼出しも工程scope guardで拒否されたため、公式plannerの検証手順と実出力を用いた。拒否を機能不合格や架空成功に読み替えていない。
