---
phase: 05-r-f410a419-wordfreq-exclude-file-file-1-1-file
verified: 2026-12-02T15:24:19Z
status: human_needed
score: 13/15 must-haves verified
covered_files: [
    ".argonauts-line/framework-answers.json",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-01-PLAN.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-01-SUMMARY.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-02-PLAN.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-02-SUMMARY.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-03-PLAN.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-03-SUMMARY.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-04-PLAN.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-04-SUMMARY.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-CONTEXT.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-REVIEW-DISPOSITION.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-REVIEW-FIX.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-REVIEW.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-SECURITY.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-UI-REVIEW.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-VALIDATION.md",
    ".planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-probe-requirements.json",
    "README.md",
    "_bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md",
    "_bmad-output/initiative-r-f410a419/prd/prd-r-f410a419.md",
    "_bmad-output/product/architecture-product/architecture-product.md",
    "openspec/changes/r-f410a419/specs/word-exclusion/spec.md",
    "pyproject.toml",
    "tests/test_aggregator.py",
    "tests/test_cli.py",
    "tests/test_formatters.py",
    "tests/test_sources.py",
    "tests/test_sources_boundary.py",
    "tests/test_tokenizer.py",
    "tests/test_version_distribution.py",
    "tests/test_version_output.py",
    "tests/test_versioning.py",
    "wordfreq/__init__.py",
    "wordfreq/__main__.py",
    "wordfreq/aggregator.py",
    "wordfreq/formatters.py",
    "wordfreq/sources.py",
    "wordfreq/tokenizer.py",
    "wordfreq/versioning.py"
  ]
covered_digest: "v4:sha256:c3b6e0621240bc51ee0321b25cc6b5ff41029572ad6e144fd3468db32ea2f680"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  skipped: true
  reason: workflow.context_coverage_gate=false
unverified_requirements:
  - id: REQ-03
    category: unclassified
    status: unresolved
    verification: null
    flagged: true
  - id: REQ-04
    category: unclassified
    status: unresolved
    verification: null
    flagged: true
  - id: REQ-05
    category: unclassified
    status: unresolved
    verification: null
    flagged: true
prohibitions:
  - statement: "MUST NOT present planning or documentation checks as implementation acceptance, or silently clear Phase 04 human flags."
    status: unverified
    flagged: true
    reason: descriptor-less
  - statement: "MUST NOT imply unapproved Python/OS support, native Windows evidence, performance limits or release guarantees in the usage guidance."
    status: unverified
    flagged: true
    reason: descriptor-less
human_verification:
  - test: "H-05-01 / 05-01-02のhuman-check：D-10/D-11の全説明とhelpを一対一照合する。README例の実CLI証拠も参照する。"
    expected: "phase終端でD-10/D-11全説明とhelpを一対一照合する。文意確認は自動文字列検査と分離し未実施ならpending。"
    why_human: "案内文意の受容は人間専用。例の実行成功や17項目の存在検査は人の読解・受容を証明しない。01-T3/04-T4はUNCERTAIN。"
  - test: "H-05-02 / 05-04-02のhuman-check：canonical spec案内節とD-09〜D-11をREADME/help現物に一対一照合し、未受容事項の引継ぎも確認する。"
    expected: "phase終端でcanonical spec案内節とD-09〜D-11をREADME/help現物に一対一照合し、例実CLI結果を添付する。人の明示判断前はpending。Phase04既存4件と当phase fallback5件を独立した未受容事項として引き継ぐ。"
    why_human: "別PLANに明示されたhuman-checkを省略しない。キーワード検査、help表示、モデルの意味判断では明示的な人間受容を代替できない。"
  - test: "H-05-03 / REQ-03（r-f410a419/FR-101）のfallback要求分類と検証根拠を人が確認する。"
    expected: "明示判断まではcategory=unclassified、status=unresolved、verification=null、FLAGGEDを保持する。実動作の合格を分類の解決へ読み替えない。"
    why_human: "insufficient_spec。phase SPECの分類descriptorがなく、canonical外部仕様の存在や自動試験をexplicit/backstopへの変換根拠にしない。"
  - test: "H-05-04 / REQ-04（r-f410a419/FR-102）のfallback要求分類とhelpの承認範囲を人が確認する。"
    expected: "明示判断まではcategory=unclassified、status=unresolved、verification=null、FLAGGEDを保持する。"
    why_human: "insufficient_spec。helpの機能試験合格だけでは分類・受容を決められない。"
  - test: "H-05-05 / REQ-05（r-f410a419/FR-103）のfallback要求分類とREADMEの承認範囲を人が確認する。"
    expected: "明示判断まではcategory=unclassified、status=unresolved、verification=null、FLAGGEDを保持する。"
    why_human: "insufficient_spec。README例の成功は分類根拠や文意受容の代用ではない。"
  - test: "H-05-06 / MUST NOT present planning or documentation checks as implementation acceptance, or silently clear Phase 04 human flags. を人がレビューする。"
    expected: "計画・文書検査と実装の実行証拠を区別し、Phase04のhuman_needed/4 pending UATを変更しない。descriptor-less prohibitionは明示判断までunverified/flagged=trueを保持する。"
    why_human: "unverified-prohibition — human review recommended。verification/check descriptorなし。モデル判断は非権威的であり、受容を代行しない。"
  - test: "H-05-07 / MUST NOT imply unapproved Python/OS support, native Windows evidence, performance limits or release guarantees in the usage guidance. を人がレビューする。"
    expected: "今回のローカル実測を対応版/全OS/native Windows/性能上限/公開保証へ広げない。descriptor-less prohibitionは明示判断までunverified/flagged=trueを保持する。"
    why_human: "unverified-prohibition — human review recommended。descriptorなしの保証範囲判断は、自動試験合格で解決できない。"
---

# フェーズ05：wordfreq --exclude FILE 独立検証報告

**判定：human_needed。実装上のFAILED/BLOCKERなし。13/15 truthをVERIFIED、文意を含む2 truthをUNCERTAIN (WARNING) とする。** 自動で観測可能な機能・順序・解放の検査は合格したが、D-09〜D-11の意味受容、fallback要求3件、descriptor-less禁止事項2件は未受容。人間が試験済みとは主張しない。

**検証時刻：** 2026-12-02T15:24:19Z（JSTでは2026-12-03）。初回検証。既存05-VERIFICATIONなし、overrideなし。

## 目標・権威と範囲

ROADMAPのGoalは「wordfreq に --exclude FILE の選択肢を足す。FILE には集計から外す単語を1行に1語で書く（空行と # で始まる行は読み飛ばす）。大文字と小文字は区別しない（今の集計と同じく小文字にそろえて比べる）。FILE が無」で途切れている。`query roadmap.get-phase 05`も同じ文字列を返し、success_criteria=[]、mode=null。この切断を仕様縮小や推測補完の根拠にしない。全文の正本05-CONTEXT D-01〜D-16、OpenSpec word-exclusion、親AD-1〜4/feature AD-101〜106に基づき、行規則・共通casefold完全一致・計数前除外・除外後top・役割別失敗・静的help・README例を検証した。ROADMAP分析にPhase05より後のphaseはなく、未達事項の後続延期はない。

全4 PLANを全文読み、全truth、19 artifact宣言（重複含む）、11 key-link宣言、2 prohibitionを抽出した。全4 SUMMARY、VALIDATION、SECURITY、UI-REVIEW、REVIEW、REVIEW-FIX、REVIEW-DISPOSITIONも全文読解したが、完了宣言を自己証拠にしていない。ソースと除外関連試験を直接読解し、独立processのpytest結果で照合した。

作業rootは依頼指定のwork、branchは`argonauts/line/r-f410a419`。解決先gsd-verifier全文・必須4参照・初期読解・wiring/思考/校正参照を読んだ。HERMES.md、.hermes/HERMES.md、project .hermes/skills/.agents/skillsは不在。agent-skillsのskills-onlyは成功・空。関連skill読込みは工程scope guardに拒否されたため、設定変更・迂回せずroleの実検証を行った。

## 観測可能な真実

スコアはPLANの15 truthを削らず計数する。文意を含む複合truthを自動部分だけで丸ごとVERIFIEDにしない。`behavior_unverified: 0`は順序・cleanup等の実行証拠不足がない意味であり、文意の人間受容済みを意味しない。

| ID | PLANのtruth | 判定 | 現物と実挙動の証拠 |
|---|---|---|---|
| 01-T1 | 通常除外ファイルから実CLIのtext/jsonまで接続され、a a b b cからaを除くtop2はb=2,c=1となる。 | VERIFIED | main:115–129→sources/tokenizer/aggregator/既存formatter。`test_exclude_tracer_outputs`の固定bytes oracle、全suiteで両形式合格。 |
| 01-T2 | 省略時の既存集計を維持し、除外取得失敗2と入力取得失敗1を区別する。 | VERIFIED | main:115の空集合既定と119–126の別catch。`test_exclude_failure_order`のsame-path対照、旧CLI試験が合格。 |
| 01-T3 | helpから指定方法を知り、READMEのapple apple pear / APPLEの例を再現できる。 | UNCERTAIN (WARNING) | 例実行とhelp表示は合格（`test_readme_exclude_example`、`test_exclude_help_contract`）。「指定方法を知る」という文意受容はD-09〜D-11の人間確認待ち。H-05-01/02。 |
| 02-T1 | LFとCRLFだけを行境界にし、Unicode strip後の行全体をcasefold完全一致で照合する。 | VERIFIED | tokenizer:14–15,25–29、aggregator:11。line_semanticsとsemantic_matrixは非LF行内文字と端stripを対照検証。 |
| 02-T2 | 非分割行、途中BOM、NFC入力/NFD除外は勝手に展開・変換しない。 | VERIFIED | split("\n")後は行全体を保持。unitとCLIのwhole-lines/interior-bom/nfc-input-nfd-exclusion固定oracleが合格。逆方向のUnicode保証へ一般化しない。 |
| 02-T3 | 除外後にtopを適用し全除外はtext空/json[]改行で成功する。 | VERIFIED | main:127のcount→top、formatter:7/13。semantic_matrixのtop-after-exclusion、all-excluded両形式で実出力・終了を確認。 |
| 02-T4 | 省略時と既存1引数計数を保ち、渡した集合/Counter/listを破壊せず純粋段は取得しない。 | VERIFIED | aggregatorの既定frozenset、新Counter/sorted list、formatter非破壊。contract/isolation/pipeline_purityの禁止取得・前後比較・連続呼出しに実証あり。 |
| 03-T1 | 除外のstrict UTF-8復号は先頭BOMを1つだけ除き改行を変換しない。既存入力取得は変えない。 | VERIFIED | sources:43–45はstrict utf-8→removeprefix1つ、newline=""。raw bytes試験とlegacy FileSource対照、未完BOM標的6件が合格。修正前SUMMARYのutf-8-sig説明は過去状態。 |
| 03-T2 | 通常ファイルと通常symlinkを許可し、既知FIFO/deviceはopenも本文readもせず拒否する。 | VERIFIED | sources:34–35の事前stat、38–47のnonblocking/fstat/finally。special_and_raceは既知対象open0、差替えread0、fd解放を別assert。実CLIのFIFO/デバイス拒否・symlink成功も合格。 |
| 03-T3 | 除外読取失敗は役割/path/原因をstderrに示して2、stdout/tracebackなし。入力失敗は1。 | VERIFIED | InputError原因連鎖→main:119–126。source_errors、failure_order、incomplete_bomの実subprocessで診断要素・stream・終了を検証。実chmodと注入は別case。 |
| 03-T4 | 引数不正が除外検査より先、除外失敗が入力失敗より先であり、同一不存在pathも役割が明白。 | VERIFIED | main:110–126の明示順序。failure_orderの取得ログ、top-zeroの対象stat/open禁止、same-pathの2/1対照が名前付き再実行でも合格。 |
| 04-T1 | 重複時は最後FILEのみ使い、前FILEはstat/open/readしない。-とハイフン開始名を通常ファイルとして扱う。 | VERIFIED | argparse単一store→main:116–118。arguments_matrixの前missing/FIFO/decode/valid/empty、path別spy、最後実読取と非併合、開いたstdinを保持するbounded childが合格。 |
| 04-T2 | 不足/空FILEは引数エラー2で取得なし。help到達はI/Oなし0だが--exclude --helpは不足2。 | VERIFIED | 通常argparse、不正空値のparser.error、help先行全走査なし。arguments_matrix/help_contractは取得0をspyで、stdout/stderr/exitを子processでも確認。 |
| 04-T3 | 省略時の親FR-1〜FR-4、既存version優先・help・省略形を退行させない。 | VERIFIED | main:14–20,94–108を維持。version_compatibility、旧一意省略形、terminator、通常集計・両形式・取得失敗・版配布/出力回帰を含む全609件が合格。 |
| 04-T4 | READMEとhelpの全規則は外部仕様と一致し、再現例と両形式の新機能結果を別に確認する。 | UNCERTAIN (WARNING) | README:13–62とhelp現物に全項目あり、例の実行とinventory/機能試験を分離済み。ただし「全規則の文意一致」の人間受容は未実施。H-05-01/02。 |

**スコア：13/15。FAILED 0、UNCERTAIN 2、PRESENT_BEHAVIOR_UNVERIFIED 0。** fallback5 flagは真実の分母へ混ぜず別軸で全件記録する。overrideで文意や分類を自動受容しない。

## 必須成果物 — 存在・実質・接続

`G = node /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/gsd-tools.cjs`。

`G query verify.artifacts <各PLAN>`は01=6/6、02=6/6、03=4/4、04=3/3、各exit0/all_passed=true。加えて以下の実装と接続を読解・実行した。

| 成果物（宣言PLAN） | 実質・接続証拠 | 判定 |
|---|---|---|
| wordfreq/sources.py (01/03) | TextSource/FileSourceを保持。ExclusionFileSourceはstat→read-only open→fstat→strict復号→BOM1つ除去→finally close→InputError。CLIから実利用。 | VERIFIED |
| wordfreq/tokenizer.py (01/02) | 共通_normalizeを入力と除外の両入口で使用。LF split/Unicode strip/コメント処理/frozensetを実装しCLIから使用。 | VERIFIED |
| wordfreq/aggregator.py (01/02) | Iterable/AbstractSet→新Counter、完全一致除外、top_wordsで新sorted list。CLIに接続。 | VERIFIED |
| wordfreq/__main__.py (01/03/04) | 単一値option、静的help、top/空値→除外→入力、role別catch、count→top→formatter→stdout。 | VERIFIED |
| tests/test_cli.py (01/02/03/04) | 実ファイル・実subprocess・固定bytes oracleと独立spy。README掲載shell実行、未完BOM2×両形式。pytestで実行済み。 | VERIFIED |
| README.md (01/04) | 全規則とapple/APPLE例を記載。実際のshブロックを試験が読み出して実行。成果物は実在・実質・接続済みだが文意受容は別途pending。 | VERIFIED（成果物として） |
| tests/test_tokenizer.py (02) | Unicode/行境界/非分割の独立固定集合oracle。実入口を直接実行。 | VERIFIED |
| tests/test_aggregator.py (02) | 1引数、再正規化禁止、一度消費、非破壊・連続独立を値でassert。 | VERIFIED |
| tests/test_sources_boundary.py (02) | 両取得禁止、構造的TextSource、各1回取得、葉import独立性を検証。 | VERIFIED |
| tests/test_sources.py (03) | raw bytes/legacy対照、既知特殊対象・競合・解放、実/注入権限と原因連鎖、未完BOM。 | VERIFIED |

## 重要接続 — 全11宣言

汎用`G query verify.key-links <各PLAN>`は01=0/4、02=0/3、03=0/2、04=1/2、すべてexit1。未検出理由は全て`Target not referenced in source`。この負の機械出力を成功と読み替えない。Python相対importや例外伝播をファイルパス文字列のheuristicが拾わないため、下表で全宣言を独立に照合した。これは人間受容overrideではなくコードと実行の直接証拠である。

| 宣言 | From → To / via | 現物と実行による最終判定 |
|---|---|---|
| 01-L1 | main→sources / 除外を入力より先に取得 | main:9,118,123。failure_orderの実sourceログが[exclude,input]、失敗時入力なし。WIRED。 |
| 01-L2 | main→tokenizer / 別本文に両入口 | main:10,118,127。除外ファイル本文→iter_exclusion_words、入力本文→iter_tokens。tracer/semantic_matrixで実証。WIRED。 |
| 01-L3 | main→aggregator / count後top | main:7,127の入れ子呼出しとtop-after-exclusion oracle。WIRED。 |
| 01-L4 | main→formatters / 既存結果だけstdout | main:8,128–129。実両形式の厳密bytes・stderr空。WIRED。 |
| 02-L1 | main→tokenizer / frozensetとIterable | tokenizer:20–29、main:118/127、line_semantics/contract。WIRED。 |
| 02-L2 | main→aggregator / 除外付きcount→top | 上記01-L3と全除外両形式。WIRED。 |
| 02-L3 | sources_boundary→sources / 両取得spy | test_sources_boundary:16,25–26,40、名前付きpipeline_purity合格。WIRED。 |
| 03-L1 | sources→main / InputErrorの役割変換 | sources:48–49で原因付き送出、main:119–121で捕捉。逆importは不要・禁止。実decode/権限/同一path対照で伝播確認。WIRED。 |
| 03-L2 | test_cli→sources / 実FSと禁止spy | test_cli:141–226、234–382、390–495。-mと相対import経由で本物のsourceを実行。WIRED。 |
| 04-L1 | main→sources / 最後のFILEだけ | main:83と110–118、arguments_matrixの前path未stat/open/read＋最後実読取。WIRED。 |
| 04-L2 | test_cli→README / 例と現物照合 | test_cli:1064–1116の実README読取→sh実行と17項目検査。機械もverified=true。WIRED。文意承認とは区別。 |

## データフロー — レベル4

| 利用者に届く値 | 実source→変換→sink | 判定 |
|---|---|---|
| 除外付き頻度 | argv最後FILE→os.stat/open/fstat→実本文strict UTF-8/BOM処理→LF行全体strip/casefold集合→実入力FileSource→Unicode w+と同じcasefold→集合完全一致で除外したCounter→top→既存format→stdout | FLOWING。tracer/semantic_matrixの固定値と実ファイルbytes不変で確認。空集合を常時返すstubなし。 |
| 除外失敗 | path/OS/復号エラー→原因連鎖付きInputError→mainの除外catch→stderr役割/path/原因・exit2 | FLOWING。失敗時は入力・純粋段・formatterへ到達せずstdout空。 |
| 入力失敗 | 有効除外を取得後→FileSource失敗→別catch→stderr・exit1 | FLOWING。同一不在pathの除外あり/なし対照。 |
| help | 静的option説明→argparse stdout/exit0 | 静的であることが仕様。対象取得/版取得なし。FILE不足は通常parseエラー2。 |

## 実行証拠 — SUMMARYから流用しない

全コマンドは指定root/branchで今回独立実行。共通`P = PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、`S = -q -p no:cacheprovider`。全suiteは一度だけ実行した。

| 対象 | 実コマンド | 実出力・終了 |
|---|---|---|
| 全新旧要求・回帰 | `P tests S` | **609 passed in 27.27s / exit0**。失敗/skip/xfail/timeoutなし。 |
| CR-01の実ファイル/CLI | `P tests/test_sources.py::test_exclusion_rejects_incomplete_bom tests/test_cli.py::test_exclude_incomplete_bom_is_decode_error S` | **6 passed in 0.36s / exit0**。source2件＋CLI text/json4件。 |
| 順序・cleanup・無取得・非破壊 | `P tests/test_sources.py::test_exclusion_source_special_and_race tests/test_cli.py::test_exclude_failure_order tests/test_cli.py::test_exclude_arguments_matrix tests/test_cli.py::test_exclude_help_contract tests/test_sources_boundary.py::test_exclusion_pipeline_purity tests/test_aggregator.py::test_excluded_count_isolation S` | **63 passed in 2.60s / exit0**。各bounded childのtimeout未発動。 |
| 公開help | `PYTHONDONTWRITEBYTECODE=1 python3 -m wordfreq --help` | exit0、--exclude FILE、UTF-8/1項目/空行/コメント/Unicode空白/casefold完全一致、省略/最後指定、既存--version用途を表示。 |
| 文書衛生 | `git diff --check` | exit0。機能や人間受容の代用ではない。 |
| 実装開始承認の祖先性 | `git merge-base --is-ancestor bb31140 HEAD` | exit0。保存済みframework-answersの人の原回答と一致。 |

後2回のpytestは全suite反復ではなく、runtime順序・cleanupと修正境界に限定した名前付き検査。テスト用一時ファイル・隔離wheel fixtureは既存試験がscratch内で所有し、製品/試験の改変やサーバ起動はない。親報告の初回603、修正後609/25.83秒、前phase回帰504/25.20秒、py_compile合格は背景情報であり、今回の独立合格値とは分離する。

### プローブ実行

scriptsディレクトリ不在、phase全PLAN/SUMMARYに必須probe-*.sh宣言なし。新たなshell probeは要求されておらずN/A。`05-probe-requirements.json`は要求ID入力で、実行スクリプトや分類済み証拠ではない。

## 要求対応 — 全IDを計上

REQUIREMENTS.mdのPhase05割当はREQ-03/04/05だけで、全てPLANが宣言している。孤立IDなし。REQ-01/02はPhase04所有であり今回完了扱いにしない。

| ID | 宣言PLAN | REQUIREMENTS→PRDの意味 | 自動部分 | 最終受容状態 |
|---|---|---|---|---|
| REQ-03 | 01/02/03/04 | r-f410a419/FR-101：除外FILEを指定して頻度結果から除く | SATISFIED（技術動作）。取得・行規則・casefold・計数前完全一致・top・両形式・失敗/順序・互換の実証あり。 | NEEDS HUMAN：fallback分類unclassified/unresolved/nullは未解決。H-05-03。 |
| REQ-04 | 01/04 | r-f410a419/FR-102：helpで用途と指定方法を確認 | SATISFIED（表示/引数/無取得の自動部分）。静的説明と不足優先、既存version互換を実証。 | NEEDS HUMAN：D-09文意とfallback分類。H-05-01/02/04。 |
| REQ-05 | 01/04 | r-f410a419/FR-103：READMEから利用方法を確認 | SATISFIED（例再現/項目欠落検知）。掲載例を実行しpear=1、両形式の固定bytesを確認。 | NEEDS HUMAN：D-10/11全文文意とfallback分類。H-05-01/02/05。 |

REQUIREMENTSのPendingを更新しない。SUMMARYのrequirements-completedは実行者の主張であり、分類・受容を決定しない。

### Decision Coverage

設定`workflow.context_coverage_gate=false`により公式heuristic gateは明示skip。honored数を捏造しない。独立実読解ではD-01〜04は行/Unicode/計数/top、D-05〜08はargv/取得/失敗順、D-09〜11は案内と人間確認、D-12〜15は実試験・CLI合成・公開型・非破壊、D-16は依存なし/保証拡張禁止として上記に対応させた。

## 試験品質・反証確認

| 試験ファイル | 対応要求 | 活動状態 / skip | 循環oracle | 最強assert / 判定 |
|---|---|---|---|---|
| test_sources.py | REQ-03 | 実行済み。条件付きskip分岐は存在するが今回0 | 検出なし | raw値、cause、open/read0、fd解放、実権限。十分。 |
| test_tokenizer.py | REQ-03 | 実行済み、無効化なし | 固定集合で独立 | 値一致、非分割・Unicode境界。十分。 |
| test_aggregator.py | REQ-03 | 実行済み、無効化なし | 固定Counterとcaller snapshots | 一度消費、完全一致、非破壊・連続独立。十分。 |
| test_sources_boundary.py | REQ-03 | 実行済み、無効化なし | 固定入力/期待値 | 純粋合成でI/O禁止、AST依存方向、各1回。十分。 |
| test_cli.py | REQ-03/04/05 | 実行済み。条件付きskip分岐あり、今回0 | 固定pair/bytes oracle。製品formatterを期待値生成に呼ばない | 実subprocessと独立spy、終了・stream・bytes不変。十分（文意除く）。 |
| test_formatters.py | 親FR-4/維持 | 実行済み、無効化なし | 固定値・stdlib JSON読取 | 空結果/順序/Unicode/非破壊。十分。 |

要求を唯一検証するdisabled test、循環fixture、存在/型だけに留まる機能assertは検出しなかった。期待値は製品出力をfixtureに書き戻しておらず、入力用ファイル作成と循環oracleを混同しない。READMEを単にJSON集計する`test_readme_runs_as_json_from_repository_without_installation`は除外例の証拠にならないため、REQ-05の根拠には使わない。inventory17項目は文意を証明しないため、H-05-01/02へ分離した。

反証観点は(1)不正UTF-8が黙って空として成功、(2)top前に除外されず上位補充欠落、(3)help/前FILE/FIFOが不要I/Oや待機を起こす、の3点。コードと標的試験でいずれも否定できた。部分充足の要求はREQ-04/05の文意受容で、合格inventoryを過大評価しない。未カバーの全OS競合・任意device/network FS・通常→別通常の同一性保証は契約外であり、要求を増やして失敗としない。coincidental-relianceの具体的な未宣言前提は検出なし。実コードが順序を明示し、fixtureは実利用者も渡す入力を供給している。

## CR-01とゲートの処置

元REVIEWのcritical1件/issues_foundを削除・上書きしない。現在のsources:43–45は`encoding="utf-8"`の厳密復号後に`.removeprefix("\ufeff")`を実行する。実ファイルEF/EF BBのsource試験はUnicodeDecodeError原因付きInputErrorを要求し、CLI試験は両形式で終了2/stdout空/役割・path・decode診断/tracebackなしをassertして今回6件合格。修正処置`fixed`を独立に支持でき、open blockerはない。RED commit e048609とGREEN aa9ab70はgit履歴で確認したが、この検証では過去REDを再実行していない。新たにREDを観測したとは主張しない。

NyquistはVALIDATIONの自動gap0/nyquist_compliant=trueを読解し、今回全609件と名前付き実行で現状を補強した。修正前603の監査記録は過去履歴で、Approval pendingは維持。Securityは13一意脅威/12closed/1low open、blocking-open0のL1限定記録。sourcesの事前拒否・read-only/fstat/解放と失敗伝播を直接確認した。T-05-09の全件メモリ使用は未受容・非blockingのまま、新たな人間リスク受容を創作しない。UIはPython CLIのみでskipped/N/Aが妥当、画面試験を作らない。

## 禁止事項・anti-pattern

変更product/testのTBD/FIXME/XXX/TODO/HACK/PLACEHOLDER検索は0。空Counter/listや既定frozensetは実入力で充填される正常な値でstubではない。4葉に相互import/CLI依存、純粋段の取得、共有cache、新依存/DB/API/サーバ/認証/設定保存を検出しない。新実行依存はpyproject上も空のまま。

2 prohibitionはPLANのdescriptor-lessを維持し、どちらも**unverified-prohibition — human review recommended**。非権威的なコード/文書読解では禁止された拡張や歴史flag解除は見当たらないが、それを受容済みへ昇格させない。T-05-09のlow openも「accept」提案から受容成立へ読み替えない。

## 人間による確認 — 全項目未実施

frontmatterの構造化7件が親UAT用の原記録。H-05-01とH-05-02は各PLANのhuman-checkを両方収穫し、expected本文を保持した。これ以外に架空の選択メニュー・受容・human testedを生成しない。

1. **H-05-01：05-01-02の文意照合** — D-10/D-11全文とhelpを一対一照合する。期待：例の自動成功から意味受容を分離し、未実施はpending。理由：人の読解・受容は機械検査で決められない。
2. **H-05-02：05-04-02の終端human-check** — canonical案内節/D-09〜D-11/README/helpを一対一照合し、実例結果を添付する。期待：明示判断までpending、Phase04の4件とPhase05 fallback5件を独立維持。理由：別PLANの明示human-checkであり省略不可。
3. **H-05-03：REQ-03分類** — unclassified/unresolved/verification=null/FLAGGEDを人の判断まで保持。理由：insufficient_spec。
4. **H-05-04：REQ-04分類** — 同上。help合格を分類の解決にしない。理由：insufficient_spec。
5. **H-05-05：REQ-05分類** — 同上。README例合格を分類の解決にしない。理由：insufficient_spec。
6. **H-05-06：記録と受容・Phase04 flag保持の禁止事項** — 計画/文書検査と実装証拠を区別し、歴史flagを黙示解除しない。期待：descriptor-less unverified/flagged=trueを維持。理由：unverified-prohibition。
7. **H-05-07：未承認保証の禁止事項** — Python/OS/native Windows/性能/公開保証を創作していないか人が確認。期待：descriptor-less unverified/flagged=trueを維持。理由：unverified-prohibition。

### Phase04の境界（今回の7件とは別の既存4件）

04-VERIFICATIONのhuman_neededとhuman_verification4件を読解し、未変更で引き継ぐ：(1)E-04-01/REQ-01分類、(2)E-04-02/REQ-02 help要求と承認範囲、(3)未承認Python/OS/公開配布保証の禁止事項、(4)POSIXのCRLF再現をnative Windows実測と認定しない証拠種別判断。既存04-UATは今回変更しない。

`.argonauts-line/framework-answers.json`の明示回答はbb31140による実装開始承認を提示している。祖先性もexit0で確認した。従って「新たに承認がない」というblockerを再導入しない。ただしその回答を歴史4flagの分類解決や自動受容に変換しない。

## 結論・freshness

実装欠落・stub・未接続・再現する契約違反・未解決criticalは検出なし。文意を含む2 truthと未受容5flagの明示人間確認が残るため、判定は**human_needed**。機能GREENをpassed/phase受入完了に変換しない。

fingerprintは上記Gの`query verification.fingerprint`に実装10変更ファイル、実行した回帰入口/依存、正本、phase内監査記録と保存承認を渡して取得し、返却covered_files/covered_digestを転記した。PLAN/SUMMARYはownerが自動追加、報告自体は除外される。手計算hashは使用しない。ROADMAP/REQUIREMENTS等planning-root docsはownerのinert範囲であり、実読解・要求対応は本文に記録した。

書込みは本05-VERIFICATION.mdのみ。commit、要求/STATE/ROADMAP/UAT/製品/試験/仕様/設計の変更、phase.complete、次workflow、push/PR/merge、公開、Kanban closeは実行していない。

_Verifier: Hermes / gsd-verifier_
