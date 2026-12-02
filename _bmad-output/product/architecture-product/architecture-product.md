---
name: wordfreq 既存能力のアーキテクチャ
type: architecture-spine
purpose: build-substrate
altitude: initiative
paradigm: pipes-and-filters
scope: 受入試験用wordfreqのFR-1〜FR-6を横断する一貫性契約
status: final
created: '2026-12-01'
updated: '2026-12-02'
binds: [FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, RULE-1, RULE-2, RULE-3]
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
---

# Architecture Spine — wordfreq

## Design Paradigm

**Pipes-and-filters**。ローカルCLIが、入力取得、語抽出・正規化、集計・上位選択、整形を合成する。版表示は集計に入らないCLIの終端分岐、ヘルプは静的な案内とする。既存境界を維持し、製品能力を横断する接続契約とする。上位spineはない。inputs.jsonのparent_spineは本書自身を指し、変更featureが本書のAD-1〜AD-4を継承する関係を維持する。READMEのArgonauts v1.10とwordfreqのパッケージ版は別である。

## Invariants & Rules

### AD-1 — 合成と依存方向 [ADOPTED]

- **Binds:** FR-1〜FR-6の全モジュール。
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

- **Binds:** FR-1〜FR-4のデータ受け渡し。
- **Prevents:** 正規化の重複、語と件数の逆転、形式別の再ソート、共有データの破壊。
- **Rule:** 次表の型と責務を既存段間契約として扱い、正規化はtokenizer、件数と並び順はaggregator、直列化はformattersに属する。各呼出しの結果は呼出し元に返し、プロセス横断の共有状態に保存しない。集計・上位選択・整形は呼出し元のCounterやリストを変更しない。下流は正規化・再集計・再ソートを行わず順序を保持する。CLIが段を次の順に接続する。表のソート・空結果などの値は現状記録であり、後続epicの受入判断を先取りしない。

| 境界 | 渡す値 | 所有する既存の意味 |
| --- | --- | --- |
| FileSource → tokenizer | `str` | sourcesがUTF-8で取得した本文 |
| tokenizer → count_words | `Iterable[str]`（実装はIterator） | 既定はUnicodeの `\w+` を抽出し、入力順にcasefold。一度消費する |
| count_words → top_words | `Counter[str]` | 正規化済みの語をキー、出現件数を整数値とする |
| top_words → formatter | `list[tuple[str, int]]` | `(word, count)`、件数降順・同数時は語の昇順、CLIで検証済みの正のn件以内 |
| formatter → CLI | `str` | textは件数・タブ・語・改行。JSONは順序付き配列の各要素をword/countとしASCIIエスケープ＋末尾改行。空はtextが空文字列、JSONが `[]` ＋改行 |

契約として拘束するのは表の境界・型、および各段の意味の単一所有である。「所有する既存の意味」列の抽出規則、順序、表現、空結果は、コードとの照合用の現状値であり、変更の承認や受入条件の確定を代替しない。後続epic間でこれらの現状値と異なる前提が出た場合は、個別に実装せず、Sofiaが横断影響を含め要求を整合させてから本契約を更新する。

### AD-3 — 入出力・失敗・終了の単一所有 [ADOPTED]

- **Binds:** FR-1、FR-3〜FR-6と全段の失敗伝達。
- **Prevents:** 下位モジュールの終了処理、JSONへの診断混入、失敗前の部分結果出力。
- **Rule:** CLIのみが引数検証、stdout/stderrへの書込み、プロセス終了を決める。FileSourceは入力を読み取るだけで、`OSError` / `UnicodeDecodeError` を `InputError` に包んでCLIへ返す。通常集計では引数検証後に入力を読み、全段の結果を整形してからstdoutに書く。既存の扱いは成功0、入力取得エラー1、引数不正2であり、取得・引数の失敗時に頻度結果をstdoutへ出さない。版表示は通常解析・検証・入力取得より先に選択する別経路で、成功0、版取得・出力失敗1。詳細な優先・ストリーム・終了時処理はfeature AD-101/AD-103に従う。下位の取得・変換・整形は文字列や値、例外を返し、printやexitをしない。

### AD-4 — 記録と承認・検証の境界 [ADOPTED]

- **Binds:** RULE-1〜RULE-3、FR-1〜FR-6の後続作業。
- **Prevents:** 現状のコード記録を新規要求や実行済み合格と誤認すること、無承認の互換性保証。
- **Rule:** 本契約はPRD確定の受入試験用途・実施者・既存能力検証方針の下でのみ用いる。既存コード、テスト、パッケージ定義、公開動作は本工程で変更しない。境界条件は後続要求整理担当Sofiaが対応epicでコードと照合して受入条件化し、その具体化と実試験なしに実装・検証完了と扱わない。既存の細部を変える提案は新たな要求判断として分離する。将来のサポート保証は与えない。

### AD-5 — 版メタデータの独立所有 [ADOPTED]

- **Binds:** FR-5、FR-6、CLIと版取得境界。
- **Prevents:** 各能力による版取得の重複、別配布やcwdからの版混入、頻度結果への版の混入、通常集計やhelpでの不要な版取得。
- **Rule:** `wordfreq.versioning` の `resolve_version() -> str` と `VersionError` を版取得の唯一の境界とし、CLIの版分岐のみが呼ぶ。resolverは実行対象に結び付いた読取り専用メタデータを返し、標準入出力・終了・永続キャッシュ・集計入力には触れない。版はAD-2の段間データに混ぜず、helpは版取得を要しない静的案内とする。引数・取得・出力・検証の詳細契約は `_bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md` のAD-101〜AD-104へ委ねる。AD-102の分類には `.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-AD-102-ADDENDUM.md` の承認済み限定追補を適用する。ソースと通常wheelの表記基準、実source直下のbuild残留egg-infoの限定除外、通常導入破損時のfail-closedを独自に緩和しない。FR-5/FR-6は製品能力番号であり、参照先のFR-101/FR-102を置き換えない。

## Structural Seed

実行時はローカルの1プロセス内で完結する。取得した本文と集計結果はメモリ内の値であり、既存構成に永続DB、外部API、常駐サーバー、認証基盤はない。新設しない。入力ファイルは読取りのみ、結果と診断は別ストリームに渡す。

```mermaid
flowchart LR
    U[受入試験実施者] -->|引数| CLI[python -m wordfreq]
    FILE[ローカルUTF-8ファイル] -->|読取り| CLI
    CLI -->|頻度結果 または版 またはhelp| OUT[stdout]
    META[実行対象の版メタデータ] -->|版分岐のみ読取り| CLI
    CLI -->|診断| ERR[stderr]
    CLI -->|終了コード| U
```

ソースと型・既存テストの読解で照合した構成であり、本工程では機能テストの実行合格を主張しない。配置・詳細実装の所有元はコードとする。

## Technology Baseline

新規スタックやstarterは採択しない。ビルドバックエンドは `setuptools.build_meta`、配布対象の明示指定は `packages = ["wordfreq"]` であり、詳細の所有元は `pyproject.toml` とする。wordfreq **0.1.0**、実行依存なし、ビルドの `setuptools>=61`、開発用 `pytest`（未固定）を現物確認した。作業Pythonは **3.14.9**。Pythonのサポート範囲は定義されておらず、作業版から保証を推定しない。標準ライブラリのargparse、re、collections、jsonを継続し、版取得には現行コードのtomllibとimportlib.metadataを使う。

2026-12-02に公式の [tomllib](https://docs.python.org/3.14/library/tomllib.html)（3.11から、バイナリファイル読取り）と [importlib.metadata](https://docs.python.org/3.14/library/importlib.metadata.html)（配布メタデータ、import名と配布名は必ずしも一対一でない）をWeb確認した。配信文書は3.14.10であり、作業版とは区別する。既存APIの適合確認であり、最新版採用・更新・新しい対応版保証の判断ではない。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-1 ファイル読込み | __main__、sources | AD-1、AD-2、AD-3、AD-4 |
| FR-2 語の頻度集計 | tokenizer、aggregator.count_words | AD-1、AD-2、AD-4 |
| FR-3 上位結果 | __main__、aggregator.top_words | AD-1、AD-2、AD-3、AD-4 |
| FR-4 text/JSON出力 | formatters、__main__ | AD-1、AD-2、AD-3、AD-4 |
| FR-5 版の確認 | __main__、versioning | AD-1、AD-3、AD-4、AD-5、feature AD-101〜AD-104とAD-102追補 |
| FR-6 版確認方法の案内 | __main__.build_parser | AD-1、AD-3、AD-4、AD-5、feature AD-101/AD-104 |
| RULE-1〜RULE-3 根拠・判断・詳細化 | PRD、後続epic、検証記録 | AD-4 |

## Deferred

- **各epicの受入条件:** FR-1は不存在・読取不可・不正UTF-8・ファイル指定0件/複数件、FR-2は空入力、FR-3は0以下・種類数超過・同数時順序、FR-4は非対応形式と空結果を引き継ぐ。接続に必要な型と責務はAD-2/AD-3で共有するが、記載した現状の境界動作を承認済み受入条件とは扱わず、詳細なエラー文や境界試験はSofiaのepic具体化時に既存コード・テストと照合する。既定のtop=10とtext形式も現状であり、新しい方針ではない。
- **配布・実行環境:** 現状はローカルCLI。対応Python版、OS、ビルドツールの厳密な版固定、配布先、CI環境はリリースまたは実行環境を要求化するとき再検討する。既存設定が未固定なものを本工程で保証しない。FR-5のソース実行と通常wheelの分類・所有・版表記・実試験はAD-5の参照契約で具体化済みであり、この保留に含めない。
- **運用・インフラ:** ホスティング、プロバイダー、環境分割、監視、可用性、性能上限、保持・規制義務は今回の要求にない。実利用・サービス化・大規模入力を範囲に加える前に要求判断を行う。現状の全件読込みをストリーミングに置換する判断はしない。
- **拡張:** GUI、Web、外部連携、形態素解析、追加入力源や出力形式は今回対象外。必要が生じた時点で要求を追加し、段間契約への影響を検討する。

## Open Questions

文書検査は作業場所で `hermes argonauts line check` を実行し、`.argonauts-line/conditions.txt` の条件で判断する。機能の実試験合格とは区別する。文書入口 `docs/index.md` には本書への既存リンクがある。今回の変更内容に伴う説明・採用情報の更新は許可範囲外であり、後続の文書採用時に扱う。

feature spineのsourcesにはarchive前のOpenSpec changeパスが残る。現在の公開仕様は `openspec/specs/cli-version/spec.md`、実行当時の保存版は `openspec/changes/archive/2026-12-02-r-99801ac1/specs/cli-version/spec.md` を参照する。feature文書そのものの参照保守は本工程の許可範囲外とし、本書から旧パスに依存しない。

今回の設計更新に新しい依頼者判断、未確認の製品仮定、先行決定との衝突はない。ただし受入完了とは別である。参照した `04-VERIFICATION.md` は26/26項目・389試験合格を記録する一方、最終判定は `human_needed`。要求分類2件、保証範囲とWindows証拠の扱い2件の計4件は未受容のまま維持する。本書は人の明示判断を代行せず、POSIX上のCRLF再現をnative Windows実測と扱わない。本工程では機能試験を再実行していない。
