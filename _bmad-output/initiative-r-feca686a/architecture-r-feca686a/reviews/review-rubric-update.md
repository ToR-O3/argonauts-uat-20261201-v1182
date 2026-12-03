# Reviewer Gate — 独立Rubric Walker（更新版）

## 判定

**PASS（本rubric walkerの範囲）。** feature直下の実装・文書・検証単位が接続不能になる未決契約、親ADの弱体化、FRの脱落、運用環境の黙示的な空白は認めなかった。修正要求となる指摘はない。

本判定はspineの設計契約に対するものであり、Reviewer Gate全体の完了、新機能の実装済み、機能試験の合格、対応Python/OSの保証を意味しない。

## 対象と方法

- 対象：`../architecture-r-feca686a.md` の全文。以下のspine行番号はレビュー時の対象を指す。
- 要求：`../../prd/prd-r-feca686a.md` のFR-101〜FR-104、RULE-101〜RULE-103、SM-101/SM-102。
- 親：`_bmad-output/product/architecture-product/architecture-product.md` のAD-1〜AD-4、現状値と拘束事項の区別、Deferred。
- 外部動作：`openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md` 全文。
- 現物：`wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`sources.py`、`formatters.py`、`tests/test_cli.py`、`tests/test_aggregator.py`、`README.md`、`pyproject.toml`。
- 公式手順：インストール済み`bmad-architecture/references/reviewer-gate.md`のgood-spine checklistを使用。設定解決を実行し、プロジェクト側の追加activation・persistent factsがないことを確認した。
- 独立性：既存reviewや他レンズの本文を根拠として使わず、spine・要求・親・差分仕様・現物から判定した。
- 公式lintを実行：`lint_spine.py --workspace _bmad-output/initiative-r-feca686a/architecture-r-feca686a` は終了0、`ok: true`、`total_findings: 0`。これは以下の意味的点検を代替しない。

変更は本レビュー文書のみに限定し、spine、memlog、親、要求、仕様、製品コード、試験、README、設定には書き込んでいない。

## 公式good-spine checklist

| 項目 | 判定 | 根拠 |
| --- | --- | --- |
| 直下単位の実際の乖離点を固定し、見落とさない | 適合 | 集計済みデータ・フィルタAPI・新Counter・段順はAD-101、引数解析・下限検査・helpはAD-102、README編集と検証の接続はAD-103。形式別フィルタや文書独自の実行経路を許していない。 |
| 全ADのRuleが検証可能でPreventsに対応する | 適合 | 型・関数名・所有モジュール・前提・返却所有・順序・エラー文・解析器設定・READMEコマンドとバイト照合が明示される。詳細は次節。 |
| Deferredに二単位を乖離させる判断を残さない | 適合 | 後続裁量は試験の配置・式・抽出コード等。機能の意味、優先順、READMEの再現条件はADと確定差分仕様に固定済み。FR-104は同一工程で実施すると明記。 |
| named techの存在・適合・最新性を確認する | 適合（新規採用なし） | 実行依存なし等をpyproject現物と照合。argparse/Counterの公式文書を独立取得し存在・用途を確認。表示版3.15.2を実行版・対応保証にしないspineの限定は妥当。依存更新や最新版の採用を承認する判定ではない。 |
| brownfieldを追認し矛盾しない | 適合 | 現CLIの単一ArgumentParser/type=int/解析後top検査、純粋aggregator、UTF-8取得とInputError、text/JSON整形を維持。filter_countsとREADME Usageは追加予定として記述し、現物に既に存在すると扱っていない。 |
| 入力の全要求を覆う | 適合 | FR-101〜104、RULE-101〜103を所有先とADへ対応付け。SMの新規試験と互換性確認、READMEの完全一致確認を後続に引き継ぐ。 |
| 親の継承決定を弱めない | 適合 | 親AD-1〜4を元IDのまま継承。追加フィルタはaggregator内の純粋段、合成/出力/終了はCLI、詳細外部動作は確定差分仕様に帰属。 |
| altitudeが所有する全構造次元を決定・延期・未決化する | 適合 | ローカル一プロセス・メモリ内・読取専用入力・結果と診断の分離を明記。配布、実行環境、インフラ、運用の非追加と再検討条件をDeferredに明記。 |

## 実装単位間の乖離点の点検

| 接続／別担当になり得る単位 | 異なる選択を防ぐ契約 | 判定 |
| --- | --- | --- |
| CLI ↔ aggregator実装 | `filter_counts(counts: Counter[str], min_count: int) -> Counter[str]`を同一モジュールに配置し、CLI検証済みの正整数を渡す（spine 46〜50）。 | 接続可能 |
| aggregator ↔ 単体試験 | 閾値以上を同じ語・件数のまま新Counterに格納、入力不変、空入力・全除外は空Counter（50、110）。 | 同じ意味を検証可能 |
| 集計 ↔ 絞り込み ↔ 上位選択 | `count_words → filter_counts → top_words`、省略時も1、既存呼出し契約維持。件数降順・同数語昇順はtop_wordsの責務（50）。 | 別段での再実装を抑止 |
| tokenizer/sources ↔ 新機能 | 抽出・casefold・集計は変更しない。取得は引数検査後。下位段同士のimportやI/O追加なし（39〜42、64、89〜91）。 | 既存境界維持 |
| CLI引数担当 ↔ CLI試験担当 | 同一parser、type=int、default=1、metavar=N、通常store、単一parse_args、top→min_count→入力の検査順（56）。数値表記・欠落・重複・help順序の期待値は差分仕様（110）。 | 二重解析等の差を抑止 |
| CLI ↔ text/JSON整形 | 同一top_words結果を両形式へ渡し、整形は順序保持。候補不足・空出力の意味を固定（50、89）。 | 形式別再ソート・再フィルタを抑止 |
| CLI ↔ help検証 | 正確な説明句とANSI除去後の空白正規化を共有。help actionを独自処理に置換しない（56）。 | 表示環境差と意味差を分離 |
| README編集 ↔ CLI実装 | Usageの説明・実行経路・正本をAD-103で統一。新ラッパーや依存を追加しない（58〜62）。 | 文書独自動作を抑止 |
| README編集 ↔ README検証 | 原文の単独コマンド、UTF-8期待出力ブロック、実タブと末尾改行を非正規化で照合。既存sample.txt保護、別作業コピー、成否によらない削除を共有（62）。 | 再現判定と後始末が一致 |

単一のfeatureのため、DBのスキーマ所有や分散状態の更新経路を新たに発明する必要はない。必要な共有状態の不変性は親AD-2と子AD-101で拘束される。

## AD enforceability

### AD-101（spine 46〜50）

- **拘束対象：** CLI接続、aggregator、単体試験。
- **実証可能な条件：** 公開する名前・型・配置、N以上の包含、新オブジェクト、入力不変、空結果、段の呼出し順、既存API維持。
- **Preventsとの対応：** 集計前の除外・top後の除外は順序規則に違反する。別形式のフィルタは単一filter_counts経路と同一top結果に違反する。元Counter破壊は新Counter規則と入力不変に違反する。
- **検査手段：** 単体試験で閾値未満/一致/超過・同一性と元値保持、コードレビューで合成順と形式共通経路を確認できる。出力だけでは段順を区別できない入力があることは、順序Ruleを無効にはしない。

### AD-102（spine 52〜56）

- **拘束対象：** parser/main、help、CLI試験。
- **実証可能な条件：** parserへの登録設定、独自事前走査の不在、解析後の下限検査順、正確な下限診断、既存InputError経路、終了コードとストリーム。
- **Preventsとの対応：** type=intと既存parserに委譲することで表記や重複処理を分岐させず、help actionの停止順を保つ。下限検査を取得より前に固定し、存在しないファイルによる引数エラーの隠蔽を防ぐ。
- **検査手段：** 差分仕様の整数表記、変換上限条件、値欠落、複数エラー、重複、help前後の各シナリオをsubprocessで確認し、parser設定をコードレビューする。Pythonの未宣言サポート範囲まで同じ挙動を保証するものではない。

### AD-103（spine 58〜62）

- **拘束対象：** README、CLI、README検証。
- **実証可能な条件：** 英語Usageの同一節、必須句、固定コマンド、リポジトリルート、期待ブロックのUTF-8バイト、終了0とstderr空、前提と削除の記載。
- **Preventsとの対応：** 文書独自の閾値意味は共通規則と差分仕様参照に違反する。代替ラッパーは実行経路に違反する。期待値のずれは原文抽出とバイト比較で検知でき、sample.txtの衝突は非上書き・別コピーの規則で防ぐ。
- **検査手段：** README点検とその原文からの実行・抽出照合で判定可能。試験抽出コードの配置は契約の意味を変えないため後続で決めてよい。

## 要求の網羅

| 要求 | spineの受け皿 | 仕様との照合 |
| --- | --- | --- |
| FR-101 / RULE-101 | AD-101、AD-102、map 101、Structural Seed 89 | 包含境界、casefold維持、既定1/明示1と従来互換性、空入力・全除外、text/JSONを覆う。 |
| RULE-102 | AD-102、親AD-3、map 102 | 下限エラー文、終了2・stdout空、標準int変換と欠落の扱い、解析→下限→取得の順序を覆う。 |
| FR-102 / RULE-103 | AD-101、AD-102、map 103 | top指定有無によらず先にfilter。既存top既定10は変更せず、候補不足時に除外語で補充しない。 |
| FR-103 | AD-102、map 104 | 既定・包含・下限・top前の正確な英語句、help action、ANSI/空白の検証規則を覆う。 |
| FR-104 | AD-103、map 105、Deferred 112 | 英語Usage新設、説明必須句、入力・コマンド・期待値、実タブ/末尾改行、前提・既存ファイル保護・後始末を差分仕様と共有する。 |
| SM-101 | map 106、Deferred 110/112 | 新規単体/CLIシナリオとREADME原文再現の実施を引き継ぐ。本工程で測定済みとはしていない。 |
| SM-102 | AD-101、Structural Seed 89、map 106、Deferred 110 | 省略時も1を通す経路、既存処理維持、差分仕様の両形式の省略/明示1比較と既存回帰を引き継ぐ。 |

FR-104を単なる後日文書採用へ追い出していない点を確認した。docs入口採用の延期と、今回必須のREADME実装・検証は明確に分離されている。

## Deferredの穴と親継承

- **試験構造・実装式：** 関数の書き方や試験配置を固定しなくても、公開API、非破壊性、段順、解析優先順、仕様の期待値は既に固定される。直下単位に外部動作の再決定を許していない。
- **配布・環境・運用：** 親の延期を維持し、featureが対応版やCIを勝手に保証しない。環境要求化・大規模入力時という再検討条件がある。
- **README：** 延期されるのは本工程外の実装作業および試験配置であり、要件や担当間契約ではない。AD-103が具体的な再現接続を担う。
- **拡張・文書採用：** 本featureの入力、出力、実行経路を変える拡張は対象外。必要時に親整合を判断し、README必須更新から分離する。
- **親AD-1：** CLIのみが接続し、filter_countsをaggregator内に置く。下位相互importと変換段I/Oの許可を増やさない。
- **親AD-2：** 件数と順序の所有はaggregator、正規化はtokenizer、直列化はformatters。元Counter不変・新Counterは継承契約の補強である。
- **親AD-3：** 引数、出力、終了、取得失敗は引き続きCLI所有。解析と下限の具体順序を子で固定しても、親の取得前検証と矛盾しない。
- **親AD-4：** 親の現状値は無承認の新規要求に化けていない。確定差分仕様に受入条件を帰属させ、文書検査と機能試験を区別する。

## 運用・環境の次元

| 次元 | 決定／延期の内容 | 評価 |
| --- | --- | --- |
| 実行とデータ寿命 | ローカル一プロセス、全件集計、メモリ内、プロセス横断状態なし。 | 明示済み |
| I/O・失敗 | 入力読取のみ、結果stdout、診断stderr、検査後取得・整形後出力。 | 明示済み |
| 配布とサポート | 新しい配布物・実行依存なし。Python/OS、CI、厳密版固定、配布先は親と同じ条件で延期。 | 沈黙でなく延期 |
| インフラ・プロバイダー・環境分割 | DB/API/認証/常駐プロセス/プロバイダー/環境別設定を追加しない。 | 適用範囲を限定 |
| 運用・性能・保持 | 監視・性能上限・保持義務は新規保証しない。要求化時に再検討。可用性・規制等も親Deferredを維持。 | featureに必要な範囲で明示 |
| README検証環境 | python3でリポジトリのwordfreqを実行できる前提、sample.txt不存在、衝突時の別コピー、無条件後始末。 | 実施単位の責務が明確 |

## 検証の範囲と留保

独立取得した公式資料：

- https://docs.python.org/3/library/argparse.html — ArgumentParserとparse_args、help/usage、allow_abbrev等のAPIの存在と用途を確認。
- https://docs.python.org/3/library/collections.html — Counterの存在とカウント用途を確認。

公式ページの表示版は今回も3.15.2だったが、これをこの作業環境やサポート対象の版として扱わない。現物のパッケージ版0.1.0、実行依存なし、setuptools>=61、開発pytestはpyprojectで確認した。新しい版の選定は行っていない。

製品の機能試験、README例の実行、境界シナリオの実走は行っていない。現物にfilter_counts/--min-count/Usageがまだないことは実装前工程と整合し、本設計レビューの不合格理由にはしない。ただし将来の実装合格には差分仕様と既存回帰の実行結果が必要である。

補助的な`verification-before-completion`スキルの読取りは工程の許可入口制限で拒否された。公式bmad-architecture Reviewer Gateの読取り、設定解決、lint、指定ファイルへのレビュー出力は実施できており、本rubricの判定を妨げていない。

## 指摘と処置

重大・高を含め、修正要求となる指摘はない。自動修正、依頼者への新たな判断依頼、Deferredへの追加、無視扱いの指摘もない。上記の未実行範囲は合格主張の限界であり、spineの欠落としては数えない。
