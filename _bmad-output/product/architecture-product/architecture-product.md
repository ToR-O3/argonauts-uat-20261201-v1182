---
name: wordfreq 既存能力のアーキテクチャ
type: architecture-spine
purpose: build-substrate
altitude: initiative
paradigm: pipes-and-filters
scope: 受入試験用wordfreqのFR-1〜FR-26を横断する一貫性契約
status: final
created: '2026-12-01'
updated: '2026-12-04'
binds: [FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8, FR-9, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21, FR-22, FR-23, FR-24, FR-25, FR-26, RULE-1, RULE-2, RULE-3]
sources:
  - ../prd/prd-product.md
  - ../../../README.md
  - ../../../docs/index.md
  - ../../../pyproject.toml
  - ../../../wordfreq/__main__.py
  - ../../../wordfreq/sources.py
  - ../../../wordfreq/tokenizer.py
  - ../../../wordfreq/aggregator.py
  - ../../../wordfreq/formatters.py
  - ../../../tests/test_cli.py
  - ../../../tests/test_tokenizer.py
  - ../../../tests/test_aggregator.py
  - ../../../wordfreq/versioning.py
  - ../../initiative-r-99801ac1/prd/prd-r-99801ac1.md
  - ../../initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md
  - ../../../.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-AD-102-ADDENDUM.md
  - ../../../.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VERIFICATION.md
  - ../../initiative-r-f410a419/prd/prd-r-f410a419.md
  - ../../initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md
  - ../../../openspec/specs/word-exclusion/spec.md
  - ../../../.planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-VERIFICATION.md
  - ../../initiative-r-6d12270f/prd/prd-r-6d12270f.md
  - ../../initiative-r-6d12270f/architecture-r-6d12270f/architecture-r-6d12270f.md
  - ../../../openspec/specs/short-word-filter/spec.md
  - ../../../.planning/phases/06-r-6d12270f-wordfreq-2026/06-CONTEXT.md
  - ../../../.planning/phases/06-r-6d12270f-wordfreq-2026/06-SOURCE-AUDIT.md
  - ../../../.planning/phases/06-r-6d12270f-wordfreq-2026/06-VERIFICATION.md
  - ../../../.planning/phases/06-r-6d12270f-wordfreq-2026/06-UAT.md
  - ../../initiative-r-feca686a/prd/prd-r-feca686a.md
  - ../../initiative-r-feca686a/architecture-r-feca686a/architecture-r-feca686a.md
  - ../../../openspec/specs/minimum-count-filter/spec.md
  - ../../../.planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-VERIFICATION.md
  - ../../../.planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-UAT.md
  - ../../initiative-r-a42f35be/prd/prd-r-a42f35be.md
  - ../../initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md
  - ../../../openspec/specs/word-frequency-percentage/spec.md
  - ../../../.planning/phases/09-r-a42f35be-wordfreq-text-json/09-VERIFICATION.md
  - ../../../.planning/phases/09-r-a42f35be-wordfreq-text-json/09-UAT.md
  - ../../initiative-r-45d9515f/prd/prd-r-45d9515f.md
  - ../../initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md
  - ../../../openspec/specs/result-ordering/spec.md
  - ../../../.argonauts-line/framework-answers.json
  - ../../../.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-VERIFICATION.md
  - ../../../.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-UAT.md
---

# Architecture Spine — wordfreq

## Design Paradigm

**Pipes-and-filters**。ローカルCLIが、入力取得、語抽出・正規化、集計・上位選択、整形を合成する。版表示は集計に入らないCLIの終端分岐、ヘルプは静的な案内とする。既存境界を維持し、製品能力を横断する接続契約とする。上位spineはない。inputs.jsonのparent_spineは本書自身を指し、変更featureが本書のAD-1〜AD-4を継承する関係を維持する。READMEのArgonauts v1.10とwordfreqのパッケージ版は別である。

## Invariants & Rules

### AD-1 — 合成と依存方向 [ADOPTED]

- **Binds:** FR-1〜FR-26の全モジュールと案内。
- **Prevents:** 能力ごとのCLI実装、取得処理に依存する集計、整形からの再集計。
- **Rule:** 合成は `wordfreq.__main__` のみが所有する。`sources`、`tokenizer`、`aggregator`、`formatters` は相互にimportせず、CLIにも依存しない。取得を除く集計段は渡された値を変換するだけで、ファイルや標準入出力にアクセスしない。版取得はAD-5の独立した読取り境界であり、既存段との相互importを許さない。次図は実行順ではなく許可するプロジェクト内依存を示す。

```mermaid
flowchart TD
    CLI[__main__ 合成・実行境界] --> S[sources 入力取得]
    CLI --> T[tokenizer 語抽出・正規化]
    CLI --> A[aggregator 集計・上位選択]
    CLI --> F[formatters 整形]
    CLI --> V[versioning 版取得]
```

### AD-2 — 段間データと意味の所有 [ADOPTED]

- **Binds:** FR-1〜FR-4、FR-7、FR-10・FR-11、FR-13・FR-14、FR-17〜FR-20、FR-22〜FR-24のデータ受け渡し。
- **Prevents:** 正規化の重複、語と件数の逆転、形式別の再ソート、共有データの破壊。
- **Rule:** 次表の型と責務を既存段間契約として扱い、正規化はtokenizer、件数と並び順はaggregator、直列化はformattersに属する。各呼出しの結果は呼出し元に返し、プロセス横断の共有状態に保存しない。集計・上位選択・整形は呼出し元のCounterやリストを変更しない。専用の `order_words` 以外の下流は正規化・再集計・再ソートを行わず順序を保持する。CLIが取得済みの値を次表の境界で接続する。表の行順はファイル取得順を示さず、除外指定時の実行順はAD-6の参照契約に従う。表のソート・空結果などの値は現状記録であり、後続epicの受入判断を先取りしない。

| 境界 | 渡す値 | 所有する既存の意味 |
| --- | --- | --- |
| FileSource → tokenizer | `str` | sourcesがUTF-8で取得した本文 |
| ExclusionFileSource → tokenizer.iter_exclusion_words | `str` | sourcesが厳密UTF-8で取得し先頭BOMを1つだけ除いた本文。改行は未変換 |
| iter_exclusion_words → count_words | `frozenset[str]`（受取型は `AbstractSet[str]`） | tokenizerが行全体を共通casefoldで正規化した集合。CLIが別引数として渡す |
| tokenizer → count_words | `Iterable[str]`（実装はIterator） | 既定はUnicodeの `\w+` を抽出し、入力順にcasefold。一度消費する |
| tokenizer → filter_short_words → count_words（短語除外有効時） | `Iterable[str]` → `Iterator[str]` | 正規化済みの語に固定長条件のみ適用。生存語の値・順序・重複を保持し、除外集合は別引数のまま |
| count_words → filter_counts | `Counter[str]` | 正規化済みの語をキー、出現件数を整数値とする |
| filter_counts → top_words | 新しい `Counter[str]` | 検証済み閾値以上の項目のみを元の語・件数で保持する。元Counterは変更しない |
| top_words → order_words | `list[tuple[str, int]]` | `(word, count)`、件数降順・同数時は語の昇順で選択済み、CLIで検証済みの正のn件以内 |
| order_words → formatter | 新しい `list[tuple[str, int]]` | 同じ選択集合の表示順。countは受取順、wordは正規化済み語のUnicode辞書式昇順。元listと件数を変更しない |
| CLI → formatter（割合指定時のみ） | keyword-only `total: int` | 短語・FILE除外後の全Counterからmin-count/top前に得るN。pairsとは別の値。未指定は既存呼出しのまま `total=None` |
| formatter → CLI | `str` | total=Noneではtextは件数・タブ・語・改行、JSONはword/count。割合指定時はAD-9の列・キーを追加。両経路ともJSONのASCIIエスケープ＋末尾改行を維持。空はtextが空文字列、JSONが `[]` ＋改行 |

契約として拘束するのは表の境界・型、および各段の意味の単一所有である。AD-8〜AD-10と回答済みC-01〜03で明示した選択・表示・合成規範は拘束され、本表の現状値注記やDeferredを理由に保留・別解釈しない。「所有する既存の意味」列の抽出規則、順序、表現、空結果は、コードとの照合用の現状値であり、変更の承認や受入条件の確定を代替しない。後続epic間でこれらの現状値と異なる前提が出た場合は、個別に実装せず、Sofiaが横断影響を含め要求を整合させてから本契約を更新する。

### AD-3 — 入出力・失敗・終了の単一所有 [ADOPTED]

- **Binds:** FR-1、FR-3〜FR-26と全段の失敗伝達。
- **Prevents:** 下位モジュールの終了処理、JSONへの診断混入、失敗前の部分結果出力。
- **Rule:** CLIのみが引数検証、stdout/stderrへの書込み、プロセス終了を決める。FileSourceは入力を読み取るだけで、`OSError` / `UnicodeDecodeError` を `InputError` に包んでCLIへ返す。通常集計では引数検証後、除外指定があれば除外取得・正規化を先に完了し、その後に入力を読み、全段の結果を整形してからstdoutに書く。既存の扱いは成功0、入力取得エラー1、引数不正2であり、取得・引数の失敗時に頻度結果をstdoutへ出さない。版表示は通常解析・検証・入力取得より先に選択する別経路で、成功0、版取得・出力失敗1。版表示の詳細な優先・ストリーム・終了時処理は版feature（r-99801ac1）のAD-101/AD-103、除外の優先・失敗は除外feature（r-f410a419）のAD-105に従う。下位の取得・変換・整形は文字列や値、例外を返し、printやexitをしない。

### AD-4 — 記録と承認・検証の境界 [ADOPTED]

- **Binds:** RULE-1〜RULE-3、FR-1〜FR-26の後続作業。
- **Prevents:** 現状のコード記録を新規要求や実行済み合格と誤認すること、無承認の互換性保証。
- **Rule:** 本契約はPRD確定の受入試験用途・実施者・既存能力検証方針の下でのみ用いる。既存コード、テスト、パッケージ定義、公開動作は本工程で変更しない。境界条件は後続要求整理担当Sofiaが対応epicでコードと照合して受入条件化し、その具体化と実試験なしに実装・検証完了と扱わない。既存の細部を変える提案は新たな要求判断として分離する。将来のサポート保証は与えない。

### AD-5 — 版メタデータの独立所有 [ADOPTED]

- **Binds:** FR-5、FR-6、CLIと版取得境界。
- **Prevents:** 各能力による版取得の重複、別配布やcwdからの版混入、頻度結果への版の混入、通常集計やhelpでの不要な版取得。
- **Rule:** `wordfreq.versioning` の `resolve_version() -> str` と `VersionError` を版取得の唯一の境界とし、CLIの版分岐のみが呼ぶ。resolverは実行対象に結び付いた読取り専用メタデータを返し、標準入出力・終了・永続キャッシュ・集計入力には触れない。版はAD-2の段間データに混ぜず、helpは版取得を要しない静的案内とする。引数・取得・出力・検証の詳細契約は `_bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md` のAD-101〜AD-104へ委ねる。AD-102の分類には `.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-AD-102-ADDENDUM.md` の承認済み限定追補を適用する。ソースと通常wheelの表記基準、実source直下のbuild残留egg-infoの限定除外、通常導入破損時のfail-closedを独自に緩和しない。FR-5/FR-6は製品能力番号であり、参照先のFR-101/FR-102を置き換えない。

### AD-6 — 除外を既存パイプラインの値として接続する [ADOPTED]

- **Binds:** FR-7〜FR-9、取得・正規化・集計・CLI・利用案内。
- **Prevents:** 入力取得と除外取得の混同、正規化の分散、top後の除外、形式別の除外、案内と実動作の乖離。
- **Rule:** `sources.ExclusionFileSource` が除外本文の独立した読取り入口、`tokenizer.iter_exclusion_words` が除外行解釈の唯一の入口となる。入力語抽出と除外項目はtokenizer内の同じcasefold処理を共有し、除外行を入力用の語抽出へ再投入しない。CLIがAD-2の正規化済み集合を `count_words(tokens, excluded)` へ渡し、aggregatorが完全一致する語を計数前に除く。省略時は空集合、既存1引数計数も維持する。除外後に既存top選択・整形を共通利用し、呼出し元の集合を変更せず、プロセス共有キャッシュを作らない。通常入力のFileSourceは変更しない。取得・行規則・引数・役割別失敗・案内の詳細は除外feature spineのAD-101〜AD-106を参照する。そこで旧changeパスを指す外部仕様の現行正本は `openspec/specs/word-exclusion/spec.md`。除外取得の失敗はCLIが役割・パス・原因をstderrへ示して2、入力取得失敗は1と区別し、失敗前に頻度結果を出さない。静的helpとREADMEは同じ外部契約を案内し、版表示の先行選択・取得分離はAD-3/AD-5のまま維持する。FR-7〜FR-9は製品能力番号であり、下位FR-101〜FR-103を置き換えない。

### AD-7 — 短語選別を正規化と計数の間へ接続する

- **Binds:** FR-10〜FR-12、正規化・選別・除外集合計数・上位選択・ヘルプ。
- **Prevents:** 正規化前やtop後の選別、数字だけの別経路、二重正規化、除外ファイルとの接続喪失、形式別フィルター、独自parserによる既存引数の横取り。
- **Rule:** `aggregator.filter_short_words(tokens: Iterable[str]) -> Iterator[str]` が正規化済み語の固定長選別を所有し、`len(token) >= 2` だけを条件に遅延・単一走査で返す。閾値引数、再抽出、casefold、追加Unicode正規化、数字判定・数値変換、入出力、共有状態を持たない。CLIが `iter_tokens` →有効時のみ `filter_short_words` → `count_words(tokens, excluded)` → AD-8の `filter_counts` → `top_words` →AD-10の `order_words` →共通formatterを合成する。生存語の値・入力順・全出現を保持し、未指定時は従来の直接計数経路とする。AD-6の正規化済み除外集合と既存1引数・2引数計数API、AD-5の版分岐は維持する。

既存接続と選別APIは現行コードで確認済みである。ただし本ADの任意指定・未指定互換は製品PRD OQ-4 / feature PRD Assumptions節（06-UATでA1と呼ぶ）の未確認仮定に従う条件付き契約であり、方針の追加承認を意味しない。`[ADOPTED]`へ昇格しない。採用判断が変わる場合は要求と本契約を整合させてから下位を変更する。固定値2文字と数字算入の個別回答は変更しない。

詳細は短語feature（r-6d12270f）のAD-101/AD-102と規約を参照する。長さはcasefold後のUnicodeコードポイント数、既存の語の単位・表記を維持する。切替は既存単一parserの `--exclude-short`（値なし、`store_true`、既定False）で、helpは任意指定・正規化後2文字未満・数字も同条件を静的に案内する。新しい事前走査、alias、別parser、グローバル設定を作らない。版選択の既存先行走査は変更しない。

引数統合には保存済みG2回答（`06-CONTEXT.md` D-07、`06-VERIFICATION.md`）の限定変更を適用する。完全一致の `--exclude FILE` は除外ファイル機能であり短語aliasではない。`--ex` 等の曖昧prefixは標準argparseで終了2、一意な `--exclude-s` は短語切替となる。`allow_abbrev`を無効化せず、既存オプションを改称しない。公開OpenSpecの「一意な省略形」シナリオには古い期待が残るため、その箇所だけを回答通り読み替え、残る仕様を弱めない。原文のずれを解消済みとは扱わない。FR-10〜FR-12は製品能力番号であり、下位FR-101/FR-102を置き換えない。

### AD-8 — 集計済み頻度の選別と案内を共通経路へ接続する [ADOPTED]

- **Binds:** FR-13〜FR-16、集計・頻度選別・上位選択・CLI・ヘルプ・README。
- **Prevents:** 集計前やtop後の頻度選別、形式別フィルター、元Counterの破壊、独自数値parser、案内と実行経路の分岐。
- **Rule:** `aggregator.filter_counts(counts: Counter[str], min_count: int) -> Counter[str]` が集計済み頻度の選別を単独所有する。CLIで検証済みの1以上の整数を受け、件数が閾値以上の項目だけを元の語・件数のまま新Counterへ返す。空入力・全件除外も新しい空Counterとし、呼出し元の値を変更せず、I/O・共有状態・再正規化を持たない。CLIのみが `iter_tokens` →有効時の短語選別→ `count_words(tokens, excluded)` → `filter_counts` → `top_words` →AD-10の `order_words` →共通formatterを合成する。省略時も閾値1を渡し、明示1と省略の既存結果をtext/JSONとも維持する。既存1引数・2引数計数API、topの件数降順・同数時語昇順、出力形式・空結果、版先行分岐は変更しない。候補不足を除外語で補充しない。短語の方針未確定はAD-7/OQ-4のままであり、最小出現回数の既定1・省略互換は明示要求として区別する。

引数は既存単一parserの `--min-count`（`type=int`、`default=1`、`metavar="N"`、通常store）へ統合し、新たな事前走査や独自整数変換を作らない。解析完了後はtop下限→min_count下限→空の除外FILE→除外取得・正規化→入力取得の順とし、整数変換・欠落・help終端は標準argparseに委ねる。min_countが1未満なら `parser.error("--min-count must be >= 1")`、終了2・結果stdoutなしとする。静的helpとREADMEの英語Usageは同じ閾値・包含・既定・top前適用を案内する。

詳細な数値表記・重複・優先・help照合は最小出現回数feature（r-feca686a）のAD-101/AD-102、READMEの原文コマンド・入力・実タブ/LF期待bytes・既存sample保護と成否によらない自作sample削除は同AD-103に従う。現行公開正本は `openspec/specs/minimum-count-filter/spec.md`、保存版は `openspec/changes/archive/2026-12-03-r-feca686a/specs/minimum-count-filter/spec.md`。下位spineの旧change参照や「新設対象」は設計当時の記録として読み、本書から旧パスへ依存しない。FR-13〜FR-16は製品能力番号であり、下位FR-101〜FR-104を置き換えない。

### AD-9 — 全Counterの分母と割合投影の単一所有 [ADOPTED]

- **Binds:** FR-17〜FR-21、CLI・全Counter・選別・両formatter・静的help。
- **Prevents:** min-count/top後の分母再計算、形式別丸め、件数データの拡張、無指定bytes変更、既存引数の省略拒否。
- **Rule:** CLIが一度だけ得た `count_words(tokens, excluded)` の全Counterを保持し、割合指定時のみ `N = sum(counts.values())` をmin-count/topより前に取得する。Nは短語・FILE除外後の全出現回数であり、表示件数合計や種類数ではない。AD-8の頻度選別とtopは表示pairsだけを選び、Nを変えない。割合は出力投影であり、集計・選別の返り値、語・件数・順序を変えない。両formatterの共通境界は `pairs: list[tuple[str, int]]` とkeyword-only `total: int | None = None`。CLIは指定時だけ `total=N` を渡し、未指定は既存の1引数呼出し・stdout bytesを維持する。本文やCounterはformatterに渡さず、再計数・再ソート・共有状態を作らない。

formatters内の共通純粋helperが非負整数cと正整数Nから `q = (20000*c + N) // (2*N)` を求める。qは百分率の百分の一単位、丸め確定までfloatを使わない。textは `件数\t百分率%\t語\n` の固定2桁、jsonはword/count/percentageのキー順でq/100の数値（0〜100、末尾ゼロの字句保持不要）。語ごとのhalf-upで、合計補正・閾値文字列・見出し・合計行を加えない。空pairsではhelperを呼ばず従来の空結果とし、N=0と正のNでも表示語がない場合の両方を許す。非空pairsではCLIが正のNと0<c≤Nを保証する。

値なし `--percent` は既定無効、完全一致のみ受理し、値付きと真のprefixは入力取得前に引数エラー2。既存オプションの省略規則、version先行終端、AD-3/AD-6/AD-8の検証・取得順と役割別失敗を維持し、全体の `allow_abbrev=False` 化や別parserを導入しない。filenameなしの静的helpと `--percent --help` は全出現回数分母・小数2桁・両形式を `%` とともに安全に案内する。

詳細契約は割合feature（r-a42f35be）のAD-101〜AD-103と現行公開 `openspec/specs/word-frequency-percentage/spec.md` を参照する。下位spineの旧changeパスと新設予定表現は設計当時の記録であり、保存版は `openspec/changes/archive/2026-12-04-r-a42f35be/specs/word-frequency-percentage/spec.md`。FR-17〜FR-21は下位FR-101〜FR-105を置き換えない。分母と2桁の回答を再決定せず、動作確認をOQ-5の人間受容に昇格させない。

### AD-10 — 選択済み結果の表示順を単独所有する [ADOPTED]

- **Binds:** FR-22〜FR-26、CLI・aggregator・共通formatter・help・README。
- **Prevents:** 辞書順で全体を切り取る実装、CLI内や形式別の再ソート、元list破壊、割合の分母・既存フィールド変更。
- **Rule:** `aggregator.order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]` が選択後の表示順を単独所有する。CLIのみが短語/FILE除外付き計数→AD-8の頻度選別→既存 `top_words` → `order_words` 一回→共通formatterを合成する。CLIで検証した `count` は受取順を保つコピー、`word` は正規化済み語をキーとするUnicodeコードポイントの辞書式昇順。両方とも新listを返し、語・件数・選択集合・元listを変えず、ロケール照合・自然順・追加正規化・I/O・共有状態を持たない。formatterは同じ結果listをそのまま直列化する。割合のNはAD-9の全Counterから得た値のまま変えない。

保存済みG2回答C-01〜03（`.argonauts-line/framework-answers.json`）の限定変更を適用する。AD-8/AD-9と既存仕様の「件数降順・同数時語昇順」はtopの選択、およびsort省略/countの表示規範とする。wordは同じ集合の並びだけを変更する。「2列/word・countのみ」はpercent未指定に限り、指定時は既存の件数・百分率・語、word/count/percentageを保持する。READMEは新しい同名見出しを作らず既存の日本語「使い方」へ説明と両例を追記し、旧本文・空行を保存する。これらは回答済みであり再決定しない。

引数は既存単一parserの `--sort`（choices=count/word、default=count、単一値store）。各値をparse時に検証し、有効な反復は最後を採用、不正値を後続値で救済しない。値は完全一致、省略名 `--so` は標準argparseのまま。新しい事前走査を作らず、version先行、percentのみ厳密名、parse後のtop→min-count→空FILE検証→除外取得→入力取得を維持する。help/不正値の左先行・欠落、終了と診断の詳細は並び順featureのAD-102を参照する。

詳細は並び順feature（r-45d9515f）のAD-101〜AD-103と現行公開 `openspec/specs/result-ordering/spec.md`、保存版 `openspec/changes/archive/2026-12-04-r-45d9515f/specs/result-ordering/spec.md` を参照する。下位spine/PRD/specのpercent・README節新設に関する原文ずれは上記保存回答の箇所だけ読み替え、整合修正済みとは扱わない。下位spineの未実装表現は設計当時の記録。helpとREADMEは両mode・既定count・top後の同じ契約を案内し、実例・保存・再現条件は同AD-103を上記限定変更と併読する。FR-22〜FR-26は下位FR-101〜FR-105を置き換えず、受容判断はOQ-6へ残す。

## Structural Seed

実行時はローカルの1プロセス内で完結する。取得した本文と集計結果はメモリ内の値であり、既存構成に永続DB、外部API、常駐サーバー、認証基盤はない。新設しない。入力ファイルは読取りのみ、結果と診断は別ストリームに渡す。

```mermaid
flowchart LR
    U[受入試験実施者] -->|引数| CLI[python -m wordfreq]
    FILE[ローカルUTF-8ファイル] -->|読取り| CLI
    EXCLUDE[任意の除外通常ファイル] -->|読取り専用| CLI
    CLI -->|頻度結果 または版 またはhelp| OUT[stdout]
    META[実行対象の版メタデータ] -->|版分岐のみ読取り| CLI
    CLI -->|診断| ERR[stderr]
    CLI -->|終了コード| U
```

ソースと型・既存テストの読解で照合した構成であり、本工程では機能テストの実行合格を主張しない。配置・詳細実装の所有元はコードとする。

## Technology Baseline

新規スタックやstarterは採択しない。ビルドバックエンドは `setuptools.build_meta`、配布対象の明示指定は `packages = ["wordfreq"]` であり、詳細の所有元は `pyproject.toml` とする。wordfreq **0.1.0**、実行依存なし、ビルドの `setuptools>=61`、開発用 `pytest`（未固定）を現物確認した。作業Pythonは **3.14.9**。Pythonのサポート範囲は定義されておらず、作業版から保証を推定しない。標準ライブラリのargparse、re、collections、jsonを継続し、版取得には現行コードのtomllibとimportlib.metadataを使う。

2026-12-02に公式の [tomllib](https://docs.python.org/3.14/library/tomllib.html)（3.11から、バイナリファイル読取り）と [importlib.metadata](https://docs.python.org/3.14/library/importlib.metadata.html)（配布メタデータ、import名と配布名は必ずしも一対一でない）をWeb確認した。配信文書は3.14.10であり、作業版とは区別する。既存APIの適合確認であり、最新版採用・更新・新しい対応版保証の判断ではない。

2026-12-03に公式Python 3.14文書の [argparse](https://docs.python.org/3.14/library/argparse.html#allow-abbrev) と [str.casefold](https://docs.python.org/3.14/builtins/stdtypes.html#str.casefold) をWeb確認した。一意な長いオプションの省略を既定で認めることと、casefoldによる `ß` → `ss` の変換を本文で照合した。配信文書は3.14.10、作業版3.14.9とは区別する。選別・parserの使用箇所は現行コードで照合し、新しい技術・版・サポート範囲を採択しない。

2026-12-03の本更新では公式Python 3.14の [argparse](https://docs.python.org/3.14/library/argparse.html) と [collections.Counter](https://docs.python.org/3.14/library/collections.html#collections.Counter) をWeb取得し、標準parserの型変換・一意省略と計数用dict派生型の用途を確認した。現行の `type=int/default=1` と新Counter生成はコードでも照合した。新技術・新しい版固定・対応保証は採択しない。

2026-12-04に公式Python 3.14の [argparse](https://docs.python.org/3.14/library/argparse.html) と [json](https://docs.python.org/3.14/library/json.html) をWeb取得し、既定allow_abbrev=True、JSONのstr返却と既存数値直列化の用途を確認した（配信文書3.14.10、作業版3.14.9）。割合専用の厳密名処理・整数helper・keyword-only境界は現行コードで照合した。既存技術の適合確認であり、新規技術・版固定・starter・対応保証は採択しない。

2026-12-04の並び順更新では公式Python 3.14の [argparse](https://docs.python.org/3.14/library/argparse.html) をWeb取得し、choices・単一値store・既定allow_abbrev=Trueを確認した。文字列比較の公式ページは取得したが目的箇所の抽出が不十分であり、Web照合済みとは主張しない。Unicode辞書式比較の採用は現行 `sorted(..., key=pair[0])` と既存の数字・非ASCII・分解形・非破壊テストの現物照合に基づく。作業Python3.14.9と配信文書3.14.10を区別し、新技術・starter・版固定・対応保証を追加しない。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-1 ファイル読込み | __main__、sources | AD-1、AD-2、AD-3、AD-4 |
| FR-2 語の頻度集計 | tokenizer、aggregator.count_words | AD-1、AD-2、AD-4 |
| FR-3 上位結果 | __main__、aggregator.top_words | AD-1、AD-2、AD-3、AD-4 |
| FR-4 text/JSON出力 | formatters、__main__ | AD-1、AD-2、AD-3、AD-4 |
| FR-5 版の確認 | __main__、versioning | AD-1、AD-3、AD-4、AD-5、feature AD-101〜AD-104とAD-102追補 |
| FR-6 版確認方法の案内 | __main__.build_parser | AD-1、AD-3、AD-4、AD-5、feature AD-101/AD-104 |
| FR-7 除外ファイルによる集計 | sources、tokenizer、aggregator、__main__ | AD-1〜AD-4、AD-6、除外feature AD-101〜AD-105 |
| FR-8 除外指定のヘルプ | __main__.build_parser | AD-3、AD-4、AD-6、除外feature AD-105/AD-106 |
| FR-9 除外機能の使い方案内 | README.md | AD-4、AD-6、除外feature AD-106 |
| FR-10 短い語の除外 | __main__、aggregator.filter_short_words | AD-1〜AD-4、AD-6、AD-7、短語feature AD-101/AD-102、製品PRD OQ-4 |
| FR-11 数字だけの語の算入 | tokenizer、aggregator、__main__ | AD-2、AD-4、AD-7、短語feature AD-101と語・数字の規約 |
| FR-12 短語除外のヘルプ | __main__.build_parser | AD-3、AD-4、AD-7、短語feature AD-102、製品PRD OQ-4 |
| FR-13 最小出現回数の絞り込み | aggregator.filter_counts、__main__ | AD-1〜AD-4、AD-8、最小出現回数feature AD-101/AD-102 |
| FR-14 絞り込み後の上位選択 | aggregator.top_words、__main__ | AD-2、AD-4、AD-8、最小出現回数feature AD-101 |
| FR-15 最小出現回数のヘルプ | __main__.build_parser | AD-3、AD-4、AD-8、最小出現回数feature AD-102 |
| FR-16 最小出現回数の使い方案内 | README.md Usage | AD-4、AD-8、最小出現回数feature AD-103 |
| FR-17 割合表示の選択 | __main__ parser・合成 | AD-1〜AD-4、AD-9、割合feature AD-101/AD-103 |
| FR-18 textでの割合確認 | __main__全Counter、formatters | AD-2、AD-4、AD-9、割合feature AD-101/AD-102 |
| FR-19 jsonでの割合取得 | __main__全Counter、formatters | AD-2、AD-4、AD-9、割合feature AD-101/AD-102 |
| FR-20 割合未指定の既存出力維持 | __main__、両formatter | AD-2、AD-3、AD-4、AD-9、割合feature AD-103 |
| FR-21 割合表示のヘルプ | __main__.build_parser | AD-3、AD-4、AD-9、割合feature AD-103 |
| FR-22 頻度順の維持 | __main__、aggregator.order_words | AD-1〜AD-4、AD-10、並び順feature AD-101〜AD-103 |
| FR-23 辞書順の表示 | aggregator.order_words | AD-2、AD-4、AD-10、並び順feature AD-101 |
| FR-24 上位選択との併用 | top_words → order_words、__main__ | AD-2、AD-8、AD-9、AD-10、並び順feature AD-101 |
| FR-25 並び順のhelp | __main__.build_parser | AD-3、AD-4、AD-10、並び順feature AD-102/AD-103 |
| FR-26 並び順の使い方 | README.md既存日本語使い方 | AD-4、AD-10、並び順feature AD-103とC-03 |
| RULE-1〜RULE-3 根拠・判断・詳細化 | PRD、後続epic、検証記録 | AD-4 |

## Deferred

- **各epicの受入条件:** FR-1は不存在・読取不可・不正UTF-8・ファイル指定0件/複数件、FR-2は空入力、FR-3は0以下・種類数超過・同数時順序、FR-4は非対応形式と空結果を引き継ぐ。接続に必要な型と責務はAD-2/AD-3で共有するが、記載した現状の境界動作を承認済み受入条件とは扱わず、詳細なエラー文や境界試験はSofiaのepic具体化時に既存コード・テストと照合する。既定のtop=10とtext形式も現状であり、新しい方針ではない。
- **配布・実行環境:** 現状はローカルCLI。対応Python版、OS、ビルドツールの厳密な版固定、配布先、CI環境はリリースまたは実行環境を要求化するとき再検討する。既存設定が未固定なものを本工程で保証しない。FR-5のソース実行と通常wheelの分類・所有・版表記・実試験はAD-5の参照契約で具体化済みであり、この保留に含めない。
- **運用・インフラ:** ホスティング、プロバイダー、環境分割、監視、可用性、性能上限、保持・規制義務は今回の要求にない。実利用・サービス化・大規模入力を範囲に加える前に要求判断を行う。現状の全件読込みをストリーミングに置換する判断はしない。
- **拡張:** GUI、Web、外部連携、形態素解析、追加入力源や出力形式は今回対象外。必要が生じた時点で要求を追加し、段間契約への影響を検討する。
- **短語周辺:** 可変の最小文字数、数字除外切替、ストップワード辞書、文字種全般のフィルターは今回追加しない。短語のREADME案内追加も要求しない。将来要求が出たとき再検討する。固定長・所有・接続・G2の引数統合はAD-7に定め、保留しない。
- **割合周辺:** 分母・精度の実行時選択、別統計・新形式、READMEの割合案内は今回要求しない。追加要求時に再検討する。分母の選別前取得、共有丸め、明示的有効化はAD-9で固定し保留しない。

- **並び順周辺:** 新mode、locale照合、自然順、全体を辞書順にしてからtopを選ぶ機能は対象外。追加要求時に再検討する。共有API・選択と表示の分離・割合との合成・README配置はAD-10で固定し保留しない。未検証modeを受ける内部APIを外部公開する際は別途契約化する。

## Open Questions

文書検査は作業場所で `hermes argonauts line check` を実行し、`.argonauts-line/conditions.txt` の条件で判断する。機能の実試験合格とは区別する。文書入口 `docs/index.md` には本書への既存リンクがある。今回の変更内容に伴う説明・採用情報の更新は許可範囲外であり、後続の文書採用時に扱う。

feature spineのsourcesにはarchive前のOpenSpec changeパスが残る。現在の公開仕様は `openspec/specs/cli-version/spec.md`、実行当時の保存版は `openspec/changes/archive/2026-12-02-r-99801ac1/specs/cli-version/spec.md` を参照する。feature文書そのものの参照保守は本工程の許可範囲外とし、本書から旧パスに依存しない。

今回新たに作った依頼者判断や先行決定との衝突はないが、既存の未確認仮定は下記OQ-4として引き継ぐ。受入完了とは別である。参照した `04-VERIFICATION.md` は26/26項目・389試験合格を記録する一方、最終判定は `human_needed`。要求分類2件、保証範囲とWindows証拠の扱い2件の計4件は未受容のまま維持する。本書は人の明示判断を代行せず、POSIX上のCRLF再現をnative Windows実測と扱わない。本工程では機能試験を再実行していない。

除外feature spineは設計当時の後続実装契約として読む。本更新では現行コードでAD-6の接続を照合したが、人間受容は代替しない。参照した `05-VERIFICATION.md` は独立全609試験合格・13/15項目確認を報告し、最終判定は `human_needed`。`05-UAT.md` の案内文意2件、要求分類3件、禁止事項2件の全7件pendingはPhase04の4件と別に維持する。件数は報告の引用であって本工程の再実行結果ではない。親spine更新で既存verificationのfreshnessが変わり得るため、受入時には公式照会で再確認し、保存報告の合格を現在のfresh判定と読み替えない。

除外仕様の実行当時の保存版は `openspec/changes/archive/2026-12-03-r-f410a419/specs/word-exclusion/spec.md`。下位spineの旧change参照保守とdocs入口の説明更新は本工程の許可外であり、ここからは現行公開仕様を参照する。

### 短語除外の未確認仮定と既存受容待ち

| ID | 問い | 選択肢 | 推奨 | 止まる物 |
| --- | --- | --- | --- | --- |
| OQ-4（製品PRDと同じ問い） | 短い語の除外を任意指定とし、指定しない場合は従来の動作を維持する方針を採用するか。 | 1) 採用する 2) 採用せず方針を見直す | 1) 依頼の「選択肢を足したい」と整合し既存利用も維持するため。ただし未承認。 | FR-10・FR-12の方針確定と受入。現状記録は妨げない。 |

短語feature spineの「新設予定」は設計当時の記録として読む。現行APIと接続はAD-7へ反映したが、コード・試験・下位文書は本工程で変更しない。公開仕様は `openspec/specs/short-word-filter/spec.md`、保存版は `openspec/changes/archive/2026-12-03-r-6d12270f/specs/short-word-filter/spec.md`。省略形の原文ずれにはAD-7の限定読み替えを適用し、整合修正済みとは扱わない。

`06-VERIFICATION.md` は動作10/10の確認を報告する一方、最終判定は `human_needed`。`06-UAT.md` の6件（A1任意指定・未指定互換の再確認、要求分類E-06-01/E-06-02、禁止事項P-06-01/P-06-02、help・診断の明瞭さ）は全てpendingのまま維持する。G2の引数統合回答はA1の承認ではなく、I1のmanual-only処置も分類・禁止事項確認・受容完了ではない。OQ-4はそのA1と同じ採用判断で、別の決定を増やさない。既存Phase04/05の人間待ちと別に残し、新しいOS/Python対応保証へ読み替えない。本工程では機能試験を再実行せず、数値は保存報告の引用である。受入時は公式照会でfreshnessを再確認する。

### 最小出現回数の既存受容待ち

`07-VERIFICATION.md` は13/13項目と独立新機能279ケースの合格を報告し、配布群込み全1067試験は親工程の実行結果として区別する。最終判定は `human_needed`。`07-UAT.md` のE-07-01〜E-07-04（REQ-08〜REQ-11に対応する分類・診断・help・README案内の受容）は全4件pending、unclassified/unresolved/nullのままとする。保存済みmanual-only処置も自動試験合格も人間受容へ昇格させない。旧Phase04〜06の未受容は別に維持し、本工程では試験再実行・分類変更・phase完了・新たな対応保証を行わない。受入時には公式照会でfreshnessを再確認する。最小出現回数について新規の技術判断待ちはない。既存OQ-4は同じ問いとして引き継ぐ。割合表示の受容記録は次節のOQ-5で別に扱う。

### 割合表示の受容記録と不整合

`09-VERIFICATION.md` は動作truth10/10と親工程の隔離回帰1425成功を報告するが、frontmatterは `passed`、本文の最終判定は `human_needed` で手動7件pending。`09-UAT.md` も `complete`・7件pass・pending0の表示と、7件全て未受容・停止の本文が併存する。本工程の再実行結果ではなく、どちらかだけを選んで受容完了としない。保存回答 `.argonauts-line/framework-answers.json` のmanual-only指示は動作成功と人の受容を分ける方針であり、受容の明示回答ではない。修正・受容は本工程の変更許可外として、製品PRDと同じOQ-5を引き継ぐ。

| ID | 問い | 選択肢 | 推奨 | 止まる物 |
| --- | --- | --- | --- | --- |
| OQ-5（製品PRDと同じ問い） | Phase09の割合表示に関する手動確認7件（要求解釈・分類5件と意味付け・保証の宣伝2件）を受容するか。検証報告・UATの合格表示と未受容本文の不整合に対し明示判断を残す。 | 1) 7件を確認して受容する 2) 未受容のまま保留する 3) 修正が必要な項目を補足する | 2) 明示判断まで合格表示だけで受容を推定しないため。 | FR-17〜FR-21の受入と記録整合。判断者は依頼者、個別回答またはマージ時に再確認。現状の設計記録は妨げない。 |

対象はE-09-01〜05（REQ-12〜16のedge解釈・分類）とP-09-01/02（母集団確率・意味的重要度という誤宣伝、および未承認の対応・配布・受容保証の宣伝をしないこと）。未分類edgeのnullや禁止事項のunresolved/unverifiedを機械判断で解除せず、百分率を母集団確率や意味的重要度と解釈しない。分母と小数2桁は回答済みであり、この問いで再決定しない。

過去の人間確認は前のPRのマージ時に見たという依頼者補足に従い、旧Phase04〜07の保存未受容記録を本依頼の停止理由にしない。一方、本更新から旧記録やOQ-4の採択を推定・書換えしない。親spine更新でverificationのfreshnessが変わり得るため、受入時に公式照会で再確認し、保存のpassed表示を現在freshな受容と読み替えない。機能試験再実行・phase完了・新たな環境保証は行わない。

### 並び順選択の受容記録と不整合

`10-VERIFICATION.md` は11/11項目と親工程の最新隔離回帰1900件成功を記録するが、frontmatterは `passed`、本文は `human_needed`・手動8項目未受容。`10-UAT.md` も `complete`・8件pass・pending0と、受容せずマージ時に案内する記述が併存する。数値は保存報告の引用であり本工程の再実行結果ではない。保存済みI1回答のmanual-onlyは動作成功と人の受容を分離する指示で、受容そのものではない。合格表示だけを選んで未解消の分類や禁止事項を解除せず、原記録の修正・受容は本工程で行わない。

| ID | 問い | 選択肢 | 推奨 | 止まる物 |
| --- | --- | --- | --- | --- |
| OQ-6（製品PRDと同じ問い） | Phase10の並び順選択に関する手動確認8項目（未分類edge5件、禁止事項2件、help/README文意1群）を受容するか。検証報告・UATの合格表示と未受容記述が併存している。 | 1) 8項目を確認して受容する 2) 未受容のまま保留する 3) 修正が必要な項目を補足する | 2) manual-onlyの回答を受容と推定しないため。 | FR-22〜FR-26の受入と記録整合。判断者は依頼者、個別回答またはマージ時に再確認。現状の設計更新は妨げない。 |

対象はE-10-01〜05（REQ-17〜21の参照要求由来edge）、P-10-01/02、help/README文意である。Unicode語順や出現割合を意味的重要度・言語依存照合・母集団確率と宣伝しない。計画検査やローカル試験を人間受容・公開承認・未承認のPython/OS/配布保証へ昇格させない。既存OQ-4/OQ-5を解除せず、新規の技術的仮定・先行決定衝突は追加しない。受入時は公式照会でfreshnessを再確認する。
