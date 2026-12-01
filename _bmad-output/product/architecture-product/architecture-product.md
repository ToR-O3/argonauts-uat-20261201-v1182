---
name: wordfreq 既存能力のアーキテクチャ
type: architecture-spine
purpose: build-substrate
altitude: initiative
paradigm: pipes-and-filters
scope: 受入試験用wordfreqのFR-1〜FR-4を横断する一貫性契約
status: final
created: '2026-12-01'
updated: '2026-12-01'
binds: [FR-1, FR-2, FR-3, FR-4, RULE-1, RULE-2, RULE-3]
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
---

# Architecture Spine — wordfreq

## Design Paradigm

**Pipes-and-filters**。ローカルCLIが、入力取得、語抽出・正規化、集計・上位選択、整形を合成する。既存コードに採用済みの境界を維持し、各能力を個別に要求化する際の接続契約とする。親spineの指定はない。READMEが示すArgonauts v1.10は受入試験リポジトリの位置付けであり、wordfreqのパッケージ版とは別である。

## Invariants & Rules

### AD-1 — 合成と依存方向 [ADOPTED]

- **Binds:** FR-1〜FR-4の全モジュール。
- **Prevents:** 能力ごとのCLI実装、取得処理に依存する集計、整形からの再集計。
- **Rule:** 合成は `wordfreq.__main__` のみが所有する。`sources`、`tokenizer`、`aggregator`、`formatters` は相互にimportせず、CLIにも依存しない。取得を除く段は渡された値を変換するだけで、ファイルや標準入出力にアクセスしない。次図は実行順ではなく許可するプロジェクト内依存を示す。

```mermaid
flowchart TD
    CLI[__main__ 合成・実行境界] --> S[sources 入力取得]
    CLI --> T[tokenizer 語抽出・正規化]
    CLI --> A[aggregator 集計・上位選択]
    CLI --> F[formatters 整形]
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

- **Binds:** FR-1、FR-3、FR-4と全段の失敗伝達。
- **Prevents:** 下位モジュールの終了処理、JSONへの診断混入、失敗前の部分結果出力。
- **Rule:** CLIのみが引数検証、stdout/stderrへの書込み、プロセス終了を決める。FileSourceは入力を読み取るだけで、`OSError` / `UnicodeDecodeError` を `InputError` に包んでCLIへ返す。CLIは引数検証後に入力を読み、全段の結果を整形してからstdoutに書く。既存の扱いは成功0、入力取得エラー1、引数不正2であり、取得・引数の失敗時に頻度結果をstdoutへ出さない。下位の変換・整形は文字列や値を返し、printやexitをしない。

### AD-4 — 記録と承認・検証の境界 [ADOPTED]

- **Binds:** RULE-1〜RULE-3、FR-1〜FR-4の後続epic。
- **Prevents:** 現状のコード記録を新規要求や実行済み合格と誤認すること、無承認の互換性保証。
- **Rule:** 本契約はPRD確定の受入試験用途・実施者・既存能力検証方針の下でのみ用いる。既存コード、テスト、パッケージ定義、公開動作は本工程で変更しない。境界条件は後続要求整理担当Sofiaが対応epicでコードと照合して受入条件化し、その具体化と実試験なしに実装・検証完了と扱わない。既存の細部を変える提案は新たな要求判断として分離する。将来のサポート保証は与えない。

## Structural Seed

実行時はローカルの1プロセス内で完結する。取得した本文と集計結果はメモリ内の値であり、既存構成に永続DB、外部API、常駐サーバー、認証基盤はない。新設しない。入力ファイルは読取りのみ、結果と診断は別ストリームに渡す。

```mermaid
flowchart LR
    U[受入試験実施者] -->|引数| CLI[python -m wordfreq]
    FILE[ローカルUTF-8ファイル] -->|読取り| CLI
    CLI -->|頻度結果| OUT[stdout]
    CLI -->|診断| ERR[stderr]
    CLI -->|終了コード| U
```

ソースと型・既存テストの読解で照合した構成であり、本工程では機能テストの実行合格を主張しない。配置・詳細実装の所有元はコードとする。

## Technology Baseline

新規スタックやstarterは採択しない。ビルドバックエンドは `setuptools.build_meta`、配布対象の明示指定は `packages = ["wordfreq"]` であり、詳細の所有元は `pyproject.toml` とする。`pyproject.toml` のwordfreq **0.1.0**、実行依存なし、ビルドの `setuptools>=61`、開発用 `pytest` を現物確認した。Pythonとpytestの版固定、Pythonのサポート範囲は定義されていない。標準ライブラリのargparse、re、collections、jsonによる既存実装を継続し、ここで具体版を創作しない。Web参照は実行ポリシーに拒否されたため最新性は未検証であり、最新バージョンの推奨や更新判断は行わない。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-1 ファイル読込み | __main__、sources | AD-1、AD-2、AD-3、AD-4 |
| FR-2 語の頻度集計 | tokenizer、aggregator.count_words | AD-1、AD-2、AD-4 |
| FR-3 上位結果 | __main__、aggregator.top_words | AD-1、AD-2、AD-3、AD-4 |
| FR-4 text/JSON出力 | formatters、__main__ | AD-1、AD-2、AD-3、AD-4 |
| RULE-1〜RULE-3 根拠・判断・詳細化 | PRD、後続epic、検証記録 | AD-4 |

## Deferred

- **各epicの受入条件:** FR-1は不存在・読取不可・不正UTF-8・ファイル指定0件/複数件、FR-2は空入力、FR-3は0以下・種類数超過・同数時順序、FR-4は非対応形式と空結果を引き継ぐ。接続に必要な型と責務はAD-2/AD-3で共有するが、記載した現状の境界動作を承認済み受入条件とは扱わず、詳細なエラー文や境界試験はSofiaのepic具体化時に既存コード・テストと照合する。既定のtop=10とtext形式も現状であり、新しい方針ではない。
- **配布・実行環境:** 現状はローカルCLI。対応Python版、OS、ビルドツールの厳密な版固定、配布先、CI環境はリリースまたは実行環境を要求化するとき再検討する。既存設定が未固定なものを本工程で保証しない。
- **運用・インフラ:** ホスティング、プロバイダー、環境分割、監視、可用性、性能上限、保持・規制義務は今回の要求にない。実利用・サービス化・大規模入力を範囲に加える前に要求判断を行う。現状の全件読込みをストリーミングに置換する判断はしない。
- **拡張:** GUI、Web、外部連携、形態素解析、追加入力源や出力形式は今回対象外。必要が生じた時点で要求を追加し、段間契約への影響を検討する。

## Open Questions

文書検査は作業場所で `hermes argonauts line check` を実行し、`.argonauts-line/conditions.txt` の条件で判断する。機能の実試験合格とは区別する。文書入口 `docs/index.md` への採用・リンク更新は本工程の許可範囲外であり、後続の文書採用時に扱う。

依頼者判断を必要とする未決事項、未確認の製品仮定、先行決定との衝突はない。技術最新性の未検証は上記に明記し、新規採用の判断には使わない。
