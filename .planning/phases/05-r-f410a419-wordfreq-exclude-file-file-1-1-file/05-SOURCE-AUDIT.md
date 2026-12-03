# Phase 05 — Multi-source coverage / planning audit

## 範囲と正本
計画だけ。コード・試験・README・依存を変更/導入しない。ROADMAPの実在する切り詰めGoalはそのまま残し、完全な要求は `.planning/argonauts/r-f410a419-prd.md`、trackedの `_bmad-output/initiative-r-f410a419/prd/prd-r-f410a419.md`、`openspec/changes/r-f410a419/specs/word-exclusion/spec.md`、feature/親architectureと親PRDから読む。集約PRDは既存untracked入力であり本commitに混ぜない。正本source/tests/README/pyproject/canonical docsはgit ls-filesで追跡確認済み。ミラーは使わない。

## Goal-backward
利用者が入力を編集せず別の通常ファイルにある語を除き、除外後の上位頻度を既存text/jsonで受け取る。help/READMEだけで指定と失敗を理解できる。これに必要な取得/行正規化/計数の3入口とCLI接続を05-01-01が実装し、外部scenarioを後続taskが拡張検証する。実行承認は別。Phase04 human_needed/4 unresolved flagsとPhase04依存を維持する。

## Multi-source audit
全行COVEREDは「実行計画への割当済み」の意味であり機能合格ではない。

| SOURCE | ID / 項目 | Named plan/task | Status |
|---|---|---|---|
| GOAL | ROADMAP Phase5 --excludeによる既存と同じ正規化の除外（切り詰め後を捏造せずPRD全文で補完） | 05-01-01, 05-02-01, 05-03-02, 05-04-02 | COVERED |
| REQ | REQ-03=FR-101 / RULE-101/102 | 05-01-01, 05-02-01/02, 05-03-01/02, 05-04-01 | COVERED |
| REQ | REQ-04=FR-102 | 05-01-01, 05-04-01/02 | COVERED |
| REQ | REQ-05=FR-103 | 05-01-02, 05-04-02 | COVERED |
| CONTEXT | D-01 strict UTF-8/BOM1/LF限定 | 05-01-01, 05-02-01, 05-03-01 | COVERED |
| CONTEXT | D-02 strip/空/先頭#/非分割/途中BOM | 05-01-01, 05-02-01 | COVERED |
| CONTEXT | D-03 共通casefold/完全一致/抽出維持/NFC-NFD不変 | 05-01-01, 05-02-01 | COVERED |
| CONTEXT | D-04 除外後top/順序/両形式/全除外/空集合 | 05-01-01, 05-02-01 | COVERED |
| CONTEXT | D-05 optional/最後だけ/前path未検査 | 05-01-01, 05-04-01 | COVERED |
| CONTEXT | D-06 不足/空/特殊名/I-Oなし | 05-01-01, 05-04-01 | COVERED |
| CONTEXT | D-07 引数→除外→入力/通常性 | 05-01-01, 05-03-01/02, 05-04-01 | COVERED |
| CONTEXT | D-08 除外2/入力1/原因/優先順 | 05-01-01, 05-03-02 | COVERED |
| CONTEXT | D-09 help全説明とI/O0/不足優先 | 05-01-01, 05-04-01/02 | COVERED |
| CONTEXT | D-10 README例/全行規則 | 05-01-02, 05-04-02 | COVERED |
| CONTEXT | D-11 README特殊名/空値/優先/失敗/結果 | 05-01-02, 05-04-02 | COVERED |
| CONTEXT | D-12 SM-101/102 unit/CLI/現物/全回帰 | 05-02-01/02, 05-03-01/02, 05-04-02 | COVERED |
| CONTEXT | D-13 親AD1〜4/featureAD101〜106/CLI合成/葉独立 | 05-01-01, 05-02-02, 05-04-02 | COVERED |
| CONTEXT | D-14 ExclusionFileSource/非変換/例外 | 05-01-01, 05-03-01/02 | COVERED |
| CONTEXT | D-15 frozenset/API/1引数/非破壊/cacheなし | 05-01-01, 05-02-01/02 | COVERED |
| CONTEXT | D-16 stdlib/no installs/環境性能保証非創作 | 05-01-01/02, 05-03-01, 05-04-02 | COVERED |
| RESEARCH | Architecture Responsibility Map/3 API/葉の値流れ | 05-01-01, 05-02-02 | COVERED |
| RESEARCH | FileSource不変/raw改行/BOM単・二重・途中/strict復号 | 05-03-01/02 | COVERED |
| RESEARCH | Unicode strip/非LF/非分割/regex/部分一致なし/NFD方向 | 05-02-01 | COVERED |
| RESEARCH | AbstractSet/Iterator1回/一引数/Counter/list非破壊/連続独立 | 05-02-01/02 | COVERED |
| RESEARCH | parser単一store/Noneと空/前path未stat/取得順 | 05-04-01, 05-03-02 | COVERED |
| RESEARCH | stat→read-only nonblocking open→fstat/通常symlink許可/解放 | 05-03-01 | COVERED |
| RESEARCH | 既知FIFO/device open0と差替えread0の別証拠/timeout/finally | 05-03-01 | COVERED |
| RESEARCH | 実権限拒否と注入を区別/skip非合格 | 05-03-02 | COVERED |
| RESEARCH | help/引数不正のI/O spy/版先行/旧省略形 | 05-04-01 | COVERED |
| RESEARCH | README完成類例なし/隔離再現と意味現物の別検証 | 05-01-02, 05-04-02 | COVERED |
| RESEARCH | 既存197/389は旧baseline/親FR1〜4回帰/新node pending | 05-04-02 | COVERED |
| RESEARCH | ASVS L1/high block/STRIDE境界/残留全件メモリ | 全plan threat_model, 05-03-01/02, 05-04-02 | COVERED |
| RESEARCH | A1全OS/任意device保証不採用/環境保証未宣言 | 05-03-01, 05-04-02 | COVERED |
| RESEARCH | Phase04未受容4判断/依存を維持 | 全plan実行境界, 05-04-02 | COVERED |
| PATTERNS | 10既存変更候補/formatterとpyproject参照のみ/no conftest推測 | 各plan files/read_first, 05-02-02 | COVERED |

除外（gapではない）: CONTEXT deferredの複数ファイル併合/regex/GUI/外部連携/抽出方式変更/streaming/配布運用環境方針、新規DB/server/auth、他phaseの受入判断。smaller v1や接続先送りへ置き換えない。

## Canonical scenario one-to-one map
正本 `openspec/changes/r-f410a419/specs/word-exclusion/spec.md` の見出しを保持。

| Scenario | Task | pending_creation test node / evidence |
|---|---|---|
| 空行とコメントと行末 | 05-02-01 | test_exclusion_line_semantics / test_exclude_semantic_matrix |
| 分割が必要な行を勝手に展開しない | 05-02-01 | 同上、don't/e-mail/two words/apple # memo |
| 空の除外ファイル | 05-02-01 | 同上、空/コメントのみと無指定比較 |
| BOMとUnicode空白 | 05-03-01,05-02-01 | test_exclusion_source_bytes / semantic_matrix |
| LF以外の区切り候補は行内文字 | 05-03-01,05-02-01 | source_bytes / line_semantics / semantic_matrix |
| 大文字小文字とUnicodeの一致 | 05-02-01 | semantic_matrix、Straße/STRASSE/重複 |
| 部分一致や正規表現として照合しない | 05-02-01 | semantic_matrix、apple/p.* |
| 見た目が同じでも正規化形式を変換しない | 05-02-01 | semantic_matrix、NFC入力café/NFD除外café |
| 除外された上位語の代わりに次の語を返す | 05-02-01 | semantic_matrix、a a a b b c d |
| 両出力形式で除外結果を維持する | 05-01-01 | test_exclude_tracer_outputs、a a b b c |
| 全語が除外される | 05-02-01 | semantic_matrix、text空/json[]改行 |
| 指定省略で既存利用を維持する | 05-04-01/02 | arguments_matrix＋既存全回帰 |
| 重複指定は最後だけを使用する | 05-04-01 | test_exclude_arguments_matrix、前path stat/open/read0 |
| FILE引数がない | 05-04-01 | arguments_matrix |
| 空文字FILEは引数エラー | 05-04-01 | arguments_matrix、2形態/取得0 |
| ハイフンのファイル名 | 05-04-01 | arguments_matrix、-/-x.txt/非stdin |
| 除外ファイルが存在しない | 05-03-02 | test_exclude_failure_order |
| 存在するが読み取れない除外ファイル | 05-03-02 | test_exclusion_source_errors / failure_order、dir/permission/decode |
| 入力と除外が両方不存在 | 05-03-02 | failure_order |
| 除外は有効だが入力が不存在 | 05-03-02 | failure_order |
| 引数エラーをファイル検査より優先する | 05-03-02 | failure_order、top0/I-O0 |
| 特殊ファイルを読み始めない | 05-03-01 | test_exclusion_source_special_and_race / test_exclude_acquisition_matrix |
| 同じパスでも失敗の役割を区別する | 05-03-02 | failure_order、除外有2/無1 |
| ヘルプに指定方法がある | 05-04-01/02 | test_exclude_help_contract＋human-check |
| ヘルプでは存在確認しない | 05-04-01 | help_contract、missing+help/取得0 |
| FILE不足がヘルプより先に見つかる | 05-04-01 | help_contract、--exclude --help/取得0 |
| 使い方だけで除外指定を再現できる | 05-01-02,05-04-02 | test_readme_exclude_example＋全説明human-check |

## Task dependency / ownership
| Task | Needs | Creates | Has checkpoint |
|---|---|---|---|
| 05-01-01 | 確定仕様・既存4葉/CLI・実行許可 | 3公開入口と実CLI両形式/help | no |
| 05-01-02 | 05-01-01の実経路/help | README全規則と再現例 | no |
| 05-02-01 | 05-01の実経路 | 全意味/top/空結果のunit/CLI | no |
| 05-02-02 | 05-02-01の意味 | 純粋境界・非破壊・独立利用証拠 | no |
| 05-03-01 | 05-01経路・05-02の共有CLI試験完了 | raw取得・特殊対象/競合証拠 | no |
| 05-03-02 | 05-03-01 | 例外原因/役割/順序証拠 | no |
| 05-04-01 | 05-03共有CLI試験完了 | argv/help/特殊名/version互換 | no |
| 05-04-02 | 全先行task | 全回帰と案内現物の別証拠/未受容引継ぎ | no、終端human-checkのみ |

全planがCLI試験を共有するため4 wavesに直列化。各2task、最大変更5ファイル/task。tracerへREADMEを入れると6ファイルになる緊張は05-01-02へ切り離して解決、end-to-end経路/helpは先頭で維持。新規mandatory一方向選択なし、確定済み契約はcostly扱いで再checkpointなし。

## Spec-less fallback — FLAGGEDを保持
phase SPEC/UI-SPEC/AI-SPECなし。fallback既定ON、EDGE_ABSENT=1/PROHIB_ABSENT=1。orchestratorの実edge JSON: applicable3、resolved0、unresolved3、unclassified3、explicit0/backstop0。

| Item | Category | Status | Verification | Handling |
|---|---|---|---|---|
| REQ-03 | unclassified | unresolved | null | FLAGGED、05-01〜04へ引継ぎ |
| REQ-04 | unclassified | unresolved | null | FLAGGED、05-04-01/02へ引継ぎ |
| REQ-05 | unclassified | unresolved | null | FLAGGED、05-01-02/05-04-02へ引継ぎ |

ID参照しかないREQUIREMENTS本文を勝手に再分類しない。canonical外部仕様で具体動作を完全に計画することと、fallback分類を解決することは別。truthsは明記された外部仕様だけを根拠としbackstopを捏造しない。edge no-silent-drop: 3 surfaced = 0 resolved truths + 3 FLAGGED。

## Prohibition recall → precision → canon-referral
各REQに対するadversarial question: この機能が、作者の望まない何へ黙って変わり得るか。初回recallを広く取り、以下の候補を精査した。番号はrecall台帳でthreat IDではない。

| REQ | raw candidates（各10） | precision/canon処置 |
|---|---|---|
| REQ-03 | 1入力上書き、2集合破壊、3空結果異常、4FIFO待機、5descriptor漏れ、6誤Unicode照合、7前FILE取得、8本文外部送信、9shell injection、10OS権限迂回 | 1〜7は通常正しさ/engineering→DROP（D-01〜08/15と05-02/03/04で検証）。8privacy、9injection、10authorizationはcanon→DROP、/gsd-secure-phaseと本phase threat_modelへreferral。 |
| REQ-04 | 1FILE案内欠落、2helpで読取、3不足順逆転、4重複説明誤り、5不正exit、6stderr混入、7旧version欠落、8狭い判定を受入合格と偽装/旧flag無断解除、9診断で秘密露出、10標準injection防御漏れ | 1〜7 engineering→DROP（05-04-01）。8製品固有の透明性→KEEP P1。9/10 canon→DROP、/gsd-secure-phaseへreferral。 |
| REQ-05 | 1例非再現、2期待値誤り、3BOM説明誤り、4CR境界誤り、5exit差欠落、6行分割の誤説明、7help矛盾、8未承認対応OS/性能/公開保証への格上げ、9秘密情報の保持、10汎用差別的表現 | 1〜7 engineering→DROP（05-01-02/05-04-02）。8受入試験用製品の保証を勝手に拡張する透明性→KEEP P2。9privacy/10generic fairness canon→DROP、/gsd-secure-phaseへreferral。 |

P1/P2のstatementは05-04 frontmatter must_haves.prohibitionsを参照。`.planning/.../05-planning-checks.cjs`から実compiled probe-core.cjsのprojectProhibitionsを呼び、投影されたstatement/statusだけをそのまま配置した。両方status=unresolved、verification未指定、全check_*なし。実dispositionForProhibition結果は両方status=unverified/flagged=true/tier=null。自動dismiss・truthへ混入なし。prohibition equality: kept2 = authored2 + 別途未投影flag0。raw30 = DROP28 + KEEP2。DROPのbreadcrumbは上表に残す。

## plan:pre contributions / discovery evidence
- `loop render-hooks plan:pre --raw`を実行しfull active fragments読解。research/patternsは既存成果物を全文使用。AI統合なし、AI-SPECを架空作成しない。
- API coverage: compiled api-coverage.cjsへPhase5 ROADMAP節＋全PLAN本文を渡した実結果detected=false/signals=[]、exit1（confirmed negative、skippedではない）。checkpoint不要、架空外部API matrixなし。ローカルPython API3入口は全て05-01-01の対象。
- Assumption-delta: `gsd-tools.cjs assumption-delta scan 05 --json`実結果detected=false/signals=[]、skippedなし。positiveでないためnoun/promote選択を創作しない。
- Schema push: CONTEXT/RESEARCH/ROADMAP scope/全PLAN filesをORMパスpatternで実scan、matches=[]。DB/ORM/migrationなし、push skip。
- Security: 全4PLANにASVS L1/high-block、trust boundaries/STRIDE、固有T-05-01〜12と予約T-05-SC。highは全てmitigate。SCは全てno installsで架空package auditなし。
- Graphify status実結果disabled=true。プロジェクトHERMES/.hermes/HERMES/.hermes/skills/.agents/skillsは実exists=false、agent-skills gsd-planner --skills-only空。新規依存不要、discovery Level0（確定API/現物コード）で十分。
- estimate-calibration実結果factor1/applied=false/sample_count0/confidence low。全見積にそのまま適用、自己評価confidenceなし。
- 既知CLI/全回帰コマンドをverbatim継承。新node名はpending_creationとしてtask所有、計画工程で未作成nodeを実行しない。過去quick197/full389はlegacy証拠のみ。
- 最初のnode -eによる読取probeはsingle-query承認制御で拒否。成功扱いせずplanning内の明示scriptへ切替え、実serializerとdetectorを正常実行。権限設定変更なし。

## Acceptance boundary
全source項目にnamed taskあり、Source Audit gapsなし。新機能・人の文意・fallback3+2・Phase04の4 flagsは全て未受容のまま。planning完了は次工程/公開/親board完了を承認しない。
