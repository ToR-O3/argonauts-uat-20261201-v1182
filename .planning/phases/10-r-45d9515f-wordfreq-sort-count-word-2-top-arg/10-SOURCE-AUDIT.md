# Phase 10 — Source Audit / Execution Contracts

**状態:** planning only。独立checkerはこの後の別role。実装・新試験・README変更・機能実行・受容・公開はしていない。最新CONTEXT D-01〜12と回答C-01〜03を原典の衝突箇所より優先する。

## Grounding / discovery

- 作業branch: `argonauts/line/r-45d9515f`、計画前HEAD `d9e0f4af486d9eabdc1c1ca53342e6b97fe84ebf`。
- `git ls-files -- wordfreq tests README.md pyproject.toml`で全変更先5ファイル（aggregator、CLI、両test、README）と維持参照のtokenizer/formatters/sources/pyprojectを確認。runtime mirror、baselineコピーをsource参照にしない。
- HERMES.md、.hermes/HERMES.md、.hermes/skills、.agents/skillsは各実読でnot found。agent-skills gsd-planner --skills-onlyは空。codebase map directoryなし。graphify statusはdisabled（exists判定へ捏造変換せずquery省略）。Discovery Level 0: 同じsourceのcopy/key sort、単一argparse、既存subprocess/spyを再利用し新依存なし。
- STATE/ROADMAP/REQUIREMENTS、合成PRDと全canonical_refs、10-RESEARCH/PATTERNS/VALIDATIONを読了。Phase09の01/03 SUMMARY frontmatterからtotalと隔離回帰の既存契約を継承。旧Phase04〜07未受容を停止理由へ戻さず、OQ-4/OQ-5や旧UATの受容を推定もしない。
- root内のsource paths以外は変更しない。PLANのread_firstにある10-CONTEXT/RESEARCH/PATTERNS/SOURCE-AUDITの省略名は、同じ `.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/` にある本phase正本を指す。feature architectureは `_bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md`、specは `openspec/changes/r-45d9515f/specs/result-ordering/spec.md`。

## Dependency graph / estimates

| Task | Needs | Creates / changes | Checkpoint | Wave |
|---|---|---|---|---|
| 10-01-01 | 現物Phase09のtotal/formatter、固定AD-101 | order_words、args.sort、CLI一回接続、tracer、編集前bytes、旧spy更新 | no | 1 |
| 10-01-02 | 10-01-01の実CLI GREEN | 純粋性/Unicode/top/割合/除外行列と追加spy | no | 1 |
| 10-02-01 | 10-01完了、args.sort | 実help tracer、静的案内、終端spyへorder追加 | no | 2 |
| 10-02-02 | help tracer GREEN | choices/左右優先/反復/alias/入力失敗/version回帰 | no | 2 |
| 10-03-01 | 10-02完了、公開CLI | 日本語既存節追記、README実例tracer、編集前全bytes oracle | no | 3 |
| 10-03-02 | README tracer GREEN | 文書保存/runner安全対照/連続main、最新隔離full証拠 | no | 3 |

Plan dependencyは10-01→10-02→10-03。全planがtests/test_cli.pyを共有し、最初の二planはCLIも共有するため順序が必須。同waveは一planのみでfile overlapゼロ。外部service/config/table/singletonの隠れた同wave結合なし。全taskは最大4変更ファイル。costlyは人間確定済みD-04のみ、新one-way判断なし。各plan先頭tracerはそのplanの変更層を実CLIまで貫く。

estimate-calibration実出力: factor=1、sample_count=0、confidence=low、applied=false。raw projectionは01=26000、02=22000、03=20000 tokens（各2task、変更/読解・既存巨大CLI testの必要範囲・RED/GREEN/回帰出力を含む予測）。tokens=raw×1、confidenceは実出力のlow。時間/対応環境保証ではない。

## Common tests-first execution contract

1. 各taskは指定新symbolを既存testファイルへ先に作る（Wave 0作業は各taskの冒頭）。module-level未存在importでcollectionを壊さない。関数内でcallable assertionか実subprocessの公開出力assertionを使う。新symbolは現在未存在であり、計画時のpytest合格を主張しない。
2. 全run_cli_bytesのenvをos.environ.copyから作り、`NO_COLOR=1`、`PYTHONIOENCODING=utf-8`、`FORCE_COLOR`除去。in-process環境も同じ。text/JSONの全bytesとstdout/stderr/exitを独立oracleで照合。非ASCII textだけUTF-8、JSONはASCII escape/LF。help折返し以外を正規化しない。
3. 指定collect-only commandで各予定symbol・parameter IDの非ゼロ収集を確認してからRED。REDは対象assertionの期待/実際の差だけ。collection/import/syntax/fixture障害・0件・無関係失敗はGREENを許可しない。10-01の新option未実装を実CLIのreturncode/output assertionで観測することは意図した機能差であり、試験起動そのもののparser誤用と区別する。
4. 真正REDのreportは改変せず保存し、command/exitCode/output/targetTest/targetFile/expected/actual/semanticAssessmentを記録する。`tdd.md`の形式別adapterへ従い、pytestはJUnit XMLを実runnerの`--junitxml`で出す。生成reportが当該実行より新しいこと、target methodが実行されfailureがassertionであることを確認。classifierにunsupported/INVALID_REDが出たら自己申告で代替せず停止する。
5. 証拠は実行worktreeの `.gsd/tdd-evidence/10-NN/` に置き、親 `.gitignore`の`*`で自己ignoreしてからgit check-ignore確認。active GSD launcherの `check tdd-red-evidence <relative-record.json> --raw` がRED_EVIDENCE_OKかつsemanticAssessment妥当になってからGREEN。証拠準備/分類commandにもnonzero・missing target・unsupported reportを失敗方向として記録する。記録/報告は真正値のみ。
6. 真正RED→test commit→本番/READMEの必要変更→同じ対象GREEN→feat/fix commit、refactorは再GREEN時だけ。既にtracerで成立した拡張/旧境界は初回GREENのtest-only characterizationとし偽REDや余計な製品変更をしない。失敗した観測を弱める修正は禁止。
7. task後quickと当該群。既存spiesのtop→formatter identityは削除せずtop→order(mode)→新list→formatter identityに更新する。top選択と表示順oracleを分離しtotal/kwargs/元snapshotを保つ。
8. 各wave後FRESH-FULL、README試験を含むfullを元rootへ直接実行しない。実count/status/skip/xfailを記録し、新機能GREEN・独立verification・人間受容・phase完了を分離する。STATE/REQUIREMENTS/boardを受容/完了へ変更しない。

## FRESH-FULL — future execution only

10-03-02のautomatedはWave3の完全command。Wave1/2も以下の同形commandをそのwaveの最新treeから実行する。元source/tests/README/configがコピーと一致した後だけfullを起動する。既存研究用phase10-baselineや任意の既存directoryを再使用/削除しない。mktempでこの呼出しが所有した一directoryだけEXIT trapでcleanup。pytest自身の実fixture書込みもsnapshot内へ閉じる。実行前後のgit statusを保存して無関係差分不増を確認。30秒quick目標とfull長時間gateを区別する（研究full実測84.23秒、将来の上限ではない）。

<automated>(set -eu; mkdir -p .planning/tmp; snapshot=$(mktemp -d .planning/tmp/phase10-wave1-XXXXXX); trap 'rm -rf -- "$snapshot"' EXIT; cp -a wordfreq tests pyproject.toml README.md .gitignore "$snapshot/"; diff -qr wordfreq "$snapshot/wordfreq"; diff -qr tests "$snapshot/tests"; cmp README.md "$snapshot/README.md"; cmp pyproject.toml "$snapshot/pyproject.toml"; (cd "$snapshot"; export NO_COLOR=1 PYTHONIOENCODING=utf-8; unset FORCE_COLOR; PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider))</automated>
<fails_when>non-zero exit、0 passed、skip/xfail、copy差分、旧コピーの利用、最新snapshot証拠欠落、元treeにfixture差分。</fails_when>
[VALIDATED: bash -n over exact automated command body exit 0]
[UNVALIDATABLE: 最新snapshotは後続wave実行時に作る。pytest機能実行は計画時未実施。]

<automated>(set -eu; mkdir -p .planning/tmp; snapshot=$(mktemp -d .planning/tmp/phase10-wave2-XXXXXX); trap 'rm -rf -- "$snapshot"' EXIT; cp -a wordfreq tests pyproject.toml README.md .gitignore "$snapshot/"; diff -qr wordfreq "$snapshot/wordfreq"; diff -qr tests "$snapshot/tests"; cmp README.md "$snapshot/README.md"; cmp pyproject.toml "$snapshot/pyproject.toml"; (cd "$snapshot"; export NO_COLOR=1 PYTHONIOENCODING=utf-8; unset FORCE_COLOR; PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider))</automated>
<fails_when>non-zero exit、0 passed、skip/xfail、copy差分、旧コピーの利用、最新snapshot証拠欠落、元treeにfixture差分。</fails_when>
[VALIDATED: bash -n over exact automated command body exit 0]
[UNVALIDATABLE: 最新snapshotは後続wave実行時に作る。pytest機能実行は計画時未実施。]

既存full内部command `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` と既存percent回帰二commandをinit.plan-phase10のprior_verify_commandsから継承した。外側snapshot safetyは今回の計画であり実行済みとしない。

## Multi-source coverage audit

| Source | ID / feature | Task | Status / scope |
|---|---|---|---|
| GOAL | ROADMAP Phase10のcount/word、top後並替え、不正値argparse | 10-01-01/02,10-02-02 | COVERED。切れたgoalをspec全文で補う |
| REQ | REQ-17 = r-45d9515f/FR-101、省略/count | 10-01-01/02,10-03-02 | COVERED |
| REQ | REQ-18 = FR-102、word/Unicode | 10-01-01/02 | COVERED |
| REQ | REQ-19 = FR-103、top後順序 | 10-01-01/02,10-02-02 | COVERED |
| REQ | REQ-20 = FR-104、help | 10-02-01/02 | COVERED |
| REQ | REQ-21 = FR-105、README | 10-03-01/02 | COVERED、deferなし |
| RESEARCH | 純粋order、新list、単一合成、旧identity spy | 10-01-01/02 | COVERED |
| RESEARCH | 単一store/choices、percent prefix/version保持、優先順 | 10-01-01,10-02-01/02 | COVERED |
| RESEARCH | 全Counter分母、割合三列三キー、ASCII/LF/空 | 10-01-01/02 | COVERED |
| RESEARCH | README挿入以外全bytes、最初fence/英語Usage、shellなし | 10-03-01/02 | COVERED |
| RESEARCH | 新selector作成後collect、安全な最新隔離full、quick区分 | 全task,10-03-02 | COVERED |
| RESEARCH | ASVS L1/block high、入力非取得、fixture/CLI境界 | 全plan threat_model | COVERED、T-10-01〜09/SC |
| CONTEXT | D-01 省略/count互換 | 10-01-01/02,10-03-02 | COVERED |
| CONTEXT | D-02 Unicode、抽出/casefold不変 | 10-01-02 | COVERED |
| CONTEXT | D-03 top集合と全境界 | 10-01-01/02,10-02-02 | COVERED |
| CONTEXT | D-04 order公開signature、純粋/新list/一回 | 10-01-01/02 | COVERED |
| CONTEXT | D-05 共有list/両形式/割合/分母 | 10-01-01/02 | COVERED、C-01/C-02適用 |
| CONTEXT | D-06 store/choices/反復/省略名 | 10-01-01,10-02-02 | COVERED |
| CONTEXT | D-07 型choices左右先行/下限/入力失敗 | 10-02-02 | COVERED |
| CONTEXT | D-08 help順序/無取得 | 10-02-01/02 | COVERED |
| CONTEXT | D-09 help意味 | 10-02-01 | COVERED |
| CONTEXT | D-10 README追記/全bytes/実例 | 10-03-01/02 | COVERED、C-03適用 |
| CONTEXT | D-11 全spec/再現環境/新旧回帰 | 全task | COVERED |
| CONTEXT | D-12 依存/環境/親記録/受容境界 | 全task | COVERED |
| ARCH | AD-101/102/103、親AD-1〜4 | 10-01/02/03 | COVERED、責務tier不変 |
| PRD | SM-101/102/103 | 10-01/02/03 | COVERED、新機能・案内・旧回帰を別証拠にする |

C-01=割合なし二列/二キー、割合あり既存三列/三キー。C-02=省略/countだけ旧頻度順、wordは同一集合の語順。C-03=既存日本語節内追記のみ。すべて回答済みで再質問/親文書書換えなし。対象外のGUI/新形式/入力源/locale/正規化/性能/依存/配布は新taskにしない。

## Complete spec scenario map (27 scenarios)

全行は将来の作成/収集/実行がpending。原specの見出しを維持し、C-01〜03だけ限定改訂する。

| Spec line / Scenario | Task / planned symbol | Oracle / axes |
|---|---|---|
| 15 検証環境を固定する | 全task/run_cli_bytes env | NO_COLOR=1、FORCE_COLOR除去、UTF-8 text |
| 25 省略とcountの一致 | 10-01-01/02 test_sort_omitted_bytes/test_sort_selection_unicode | z:3,a:2,b:2、両形式同bytes/exit0 |
| 35 頻度と異なる単語順 | 10-01-02 test_sort_selection_unicode | a:2,b:2,z:3、casefold |
| 39 数字と非ASCIIを含む辞書順 | 同上 | 10,2,_a,z,é、JSON ASCII escape/LF、UTF-8 text |
| 43 分解形の入力は既存の語抽出を維持 | 同上 | e+U+0301→e:1、NFC追加なし |
| 53 辞書順より先に上位を選ぶ | 10-01-01 test_sort_tracer_outputs | top2→y:3,z:4、両形式 |
| 57 上位境界の同件数 | 10-01-02 test_sort_selection_unicode | c b a/top2/count・word→a,b |
| 61 top省略時にも既定10件の選択を先に行う | 同上 | b〜k各2、aなし |
| 65 種類数より大きいtop | 同上 | top20→a:1,z:2 |
| 69 正でないtopの既存エラーを維持 | 10-02-02 test_sort_argument_contract | 0/負×count/word→exit2、stdout空 |
| 79 テキストとJSONの単語順 | 10-01-02 test_sort_selection_unicode | z z a→text 1タブa/LF/2タブz/LF、JSON二object/LF |
| 83 空結果の形式維持 | 同上 | 空/語なし×両mode×両形式、空/[]LF |
| 93 不正な値と欠落 | 10-02-02 test_sort_argument_contract | invalid/WORD/w/空/欠落、指定診断、exit2 |
| 97 入力エラーより先に引数を検証 | 同上+terminal spy | 不存在+invalid→sort error/2 |
| 101 sortの値不正とtopの下限違反の併用 | 同上 | top0+invalid→sort error |
| 105 型とchoicesの違反は先の引数を通知 | 同上 | top abc/format xmlが先ならその診断 |
| 109 sortのchoices違反が型違反より先に現れる | 同上 | sort invalid→top abcはsort診断 |
| 119 存在しないファイルと不正UTF-8 | 10-02-02 test_sort_input_failures | 両失敗×count/word/省略、空stdout/exit1、order非到達 |
| 129 複数回指定は最後を使用 | 10-02-02 test_sort_argument_contract | count→word→a,z、逆順も追加 |
| 133 後続の有効値では先行する不正値を救済しない | 同上 | invalid→wordはexit2/空stdout |
| 137 オプション名のみの省略形 | 同上 | --so wordは完全形同bytes、w拒否 |
| 147 ファイルなしでhelpを確認 | 10-02-01 test_sort_help_tracer | 全説明/exit0/stderr空/無取得 |
| 151 不正値がhelpより先に現れる | 10-02-02 test_sort_help_order | sort invalid→helpはexit2/空stdout |
| 155 helpが不正値より先に現れる | 同上 | help→invalidはexit0/help/空stderr |
| 159 sortの直後のhelpは値を補わない | 同上 | sort→helpはexpected one argument/2/無取得 |
| 169 使い方から両方の指定を確認する | 10-03-01 test_sort_readme_tracer | 固定形二command、全意味、C-03 |
| 173 既存本文の保持と例の実行 | 10-03-01/02 test_sort_readme_tracer/test_sort_readme_preservation | 旧全bytes、両固定stdout、空stderr/0、C-03 |

追加固定契約: D-04単体はtest_order_words_contract/test_order_words_purity_isolation。C-01/C-02と全Counter分母はtest_sort_compositionと旧spy更新。連続main、README安全対照、新旧fullも10-03-02。全27行に対応があり未計画行なし（動作未実行）。

## Spec-less fallback / flagged assumptions

phase SPECなし、section probesはedges/prohibitionsともsupplied=false、fallback ON。外部canonical specが存在してもphase Edge Coverageを供給したことにしない。REQUIREMENTS原文がaliasだけであることを保持したedge-probe実報告:

| Flag | requirement_id | category | status | verification | resolution | reason | probe |
|---|---|---|---|---|---|---|---|
| E-10-01 | REQ-17 | unclassified | unresolved | null | null | null | unclassified — review manually |
| E-10-02 | REQ-18 | unclassified | unresolved | null | null | null | unclassified — review manually |
| E-10-03 | REQ-19 | unclassified | unresolved | null | null | null | unclassified — review manually |
| E-10-04 | REQ-20 | unclassified | unresolved | null | null | null | unclassified — review manually |
| E-10-05 | REQ-21 | unclassified | unresolved | null | null | null | unclassified — review manually |

coverage: applicable=5,resolved=0,unresolved=5,unclassified=5,byVerification.explicit=0,backstop=0。**全5件flagged assumptionとして保持**。alias本文を勝手に展開して再分類/自動backstop解決しない。既知の全spec edgesは上表で独立に実装計画へ載せるが、この5件の人間分類を解消したとはしない。no-silent-drop: 5 surfaced = 0 resolved truths + 5 flagged assumptions。

### Prohibition recall → precision

各要求へ「黙って何になり得ると作者が望まないか」を適用したraw候補（各10、値判断とroutineを意図的に混ぜる）:

| Requirement | Raw candidates | Precision |
|---|---|---|
| REQ-17 | 既定変更、同数順変更、件数改変、list破壊、割合削除、分母変更、JSON列変更、LF喪失、空結果例外、無承認互換保証の宣伝 | 最初9はroutine→試験。最後はP-10-02へ統合 |
| REQ-18 | locale導入、自然順、追加NFC、casefold変更、Unicode消失、in-place変更、欠語、CLI別sort、順序を意味的重要度と宣伝、百分率を母集団確率と宣伝 | 最初8はroutine→試験。最後2は透明性P-10-01へ統合 |
| REQ-19 | wordで切取り、同数境界変更、既定10消失、過大top拒否、top0受理、件数改変、選択後分母、形式別集合、token再計数、入力上書き | routine→試験/code review、入力上書きはsecurityへbreadcrumb |
| REQ-20 | choices大小変換、値省略受理、先行不正救済、help後取得、左右優先違反、入力例外漏れ、版優先破壊、prefix全停止、help内容欠落、実測を人間承認と宣伝 | 最初9はroutine/security→試験、最後はP-10-02 |
| REQ-21 | 見出し重複、本文削除、空行変更、最初fence破壊、英語例破壊、例未実行、shell injection、既存fixture上書き、cleanup過剰、未承認対応/公開保証の宣伝 | routine→試験、injection/上書きはsecurityへbreadcrumb、最後P-10-02 |

canon referral: injection/path/fixture破壊や入力取得からの情報露出はASVS L1/STRIDE T-10-04/06/07/08と後続secure-phaseへ渡し、prohibitionとして重複mintしない。generic privacy/compliance規約を新製品要求にしない。

生存2件のraw schema: P-10-01(requirement_id=REQ-18,category=transparency,status=unresolved,verification=null,resolution=null,reason=null)、P-10-02(requirement_id=REQ-21,同軸)。`probe-core.cjs::projectProhibitions`を実行し、得たstatement/statusだけを10-01と10-03のmust_haves.prohibitionsへそのまま投影した。descriptorなし、flagged-unverified dispositionを維持。check_kind/target/rule/fixturesを捏造しない。

- P-10-01: Unicode語順/出現割合を意味的重要度・言語照合・母集団確率と宣伝しない（10-01に投影）。
- P-10-02: 計画/ローカル試験を人間受容・公開承認・未承認Python/OS/配布保証と宣伝しない（10-03に投影）。

no-silent-drop: 2 kept = 2 must_haves.prohibitions + 0 omitted。2件ともdescriptorless unresolvedでflagged/unverified。auto dismissなし。人間受容未実施。

## Hook detector results / planning-only validation

plan:pre render-hooksを実行しactive planner contributions（API coverage/assumption-delta/schema-gate/security）を全文読解。API detectorを実phase section+最終plan bodyへ実行: exit1、detected=false、signals=[]（入力不在skipではない）。coverage matrixを捏造しない。assumption-delta scan10: detected=false、signals=[]。schema pathsをphase/CONTEXT/RESEARCH/plansへ照合: matches=[]、SCHEMA_PUSH_REQUIRED=false。AI機能keywordなし、AI-SPECなし。UIなし、drift gateは非blocking、設定は変更しない。

- 3 PLANすべてfrontmatter schema plan valid=true、verify.plan-structure valid=true、warnings/errors=[]、各task_count=2。
- PLANの15 automated bodyとSOURCE-AUDITのwave1/2の2 body（計17）をbash -nで非実行構文検証しexit0、全PLANのclosing </output>と継続sentinel不在を確認。新test targetの実collectionは後続作成後であり未検証。shell構文合格とpytest起動/機能合格を区別。
- verify-failure-directions: 15/15 ok、blocker0/warning0。
- verify-command-paths: 15/15 not_applicable、blocker0/warning0、readError=null。Python command形式はprobe対象外でありpath解決合格ではない。source pathsはgit ls-files、既存symbolはsource実読、新symbolは計画作成指示で補完。
- decision-coverage-planを本phase dirと正確なCONTEXT pathで実行: workflow.context_coverage_gate=falseによりskipped。設定を変えない。別のliteral source coverage queryでD-01〜D-12の12件を全planに照合した（公式parserの抽出成功とは主張しない）。独立checkerはさらに指定action内の実装対応を照合する。
- VALIDATIONはdraft/nyquist=false/wave0=false、全task pending。ROADMAPはPhase10 Plans placeholdersだけscoped patch、実goalと他phaseは保存。STATE/REQUIREMENTS/config/既存dirty資産は受容状態へ変更しない。

計画commitは3 PLAN、10-SOURCE-AUDIT、10-VALIDATION、ROADMAPの正確な許可pathのみ。10-PATTERNSなど親の未追跡資産や研究cacheは便乗stageしない。branch変更/push/PR/board transition/execute-phaseは禁止。
