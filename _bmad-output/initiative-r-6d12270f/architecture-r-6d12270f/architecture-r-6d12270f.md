---
name: wordfreq 短い語の除外
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipes-and-filters
scope: FR-101・FR-102の選別・集計・CLI接続契約
status: final
created: '2026-12-02'
updated: '2026-12-02'
binds: [FR-101, FR-102, AD-1, AD-2, AD-3, AD-4]
sources:
  - ../prd/prd-r-6d12270f.md
  - ../../product/architecture-product/architecture-product.md
  - ../../product/prd/prd-product.md
  - ../../../openspec/changes/r-6d12270f/proposal.md
  - ../../../openspec/changes/r-6d12270f/specs/short-word-filter/spec.md
  - ../../../wordfreq/__main__.py
  - ../../../wordfreq/tokenizer.py
  - ../../../wordfreq/aggregator.py
  - ../../../wordfreq/formatters.py
  - ../../../wordfreq/sources.py
  - ../../../pyproject.toml
  - ../../../tests/test_cli.py
  - ../../../tests/test_tokenizer.py
---

# Architecture Spine — wordfreq 短い語の除外

## Design Paradigm

**Pipes-and-filters**を継承する。既存の正規化済み語と計数の間に、固定長による純粋な選別を接続する。合成・設定・入出力はCLIだけが所有する。本書は後続の実装単位の接続契約であり、製品コード・試験・親文書は変更しない。

## Inherited Invariants

親は `_bmad-output/product/architecture-product/architecture-product.md`。以下は読取り専用の制約であり、番号・規則を変更しない。

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-1 | 合成と依存方向 | `__main__`のみが合成し、sources/tokenizer/aggregator/formatters間の相互importとCLIへの逆依存は禁止。取得以外の段は純粋な値変換。 |
| AD-2 | 段間データと意味の所有 | 正規化はtokenizer、件数と順序はaggregator、直列化はformatters。既存のstr・Iterable[str]・Counter[str]・list[tuple[str,int]]・str境界、入力非破壊、共有状態なしを維持。 |
| AD-3 | 入出力・失敗・終了 | 引数検証・stdout/stderr・終了はCLIが所有。取得失敗はInputError。引数検証後に取得し、整形成功後だけ結果を出力。 |
| AD-4 | 記録と承認・検証の境界 | 要求・現状記録・動作試験合格を区別。文書検査だけで実装・受入完了としない。 |

## Invariants & Rules

### AD-101 — 正規化済み語の純粋な固定長選別

- **Binds:** FR-101・FR-102、CLIとaggregatorの選別接続。
- **Prevents:** 正規化前や上位選択後の除外、数字の別扱い、tokenizerと集計側による二重正規化、内部APIの食い違い。
- **Rule:** `wordfreq.aggregator`が新しい `filter_short_words(tokens: Iterable[str]) -> Iterator[str]` を所有する。入力は既に正規化された語であり、`len(token) >= 2` の語だけを値・順序・重複を変えずに返す。閾値引数は持たず、数字判定、再抽出、casefold、追加Unicode正規化、数値変換は行わない。入力を一度だけ走査し、先行走査・再走査・共有状態・入出力は行わない。CLIは除外有効時だけ `iter_tokens` の返値をこの関数に渡し、その返値を `count_words`、続けて `top_words` に渡す。未指定時は従来どおり `iter_tokens` の返値を直接 `count_words` に渡す。既存の `iter_tokens` の注入API、`count_words` と `top_words` の契約は変更しない。

許可するプロジェクト内依存は親AD-1のまま。次図の矢印はimportの許可方向であり、段同士の呼出しは許可しない。

```mermaid
flowchart TD
    CLI[__main__ 合成] --> S[sources 入力取得]
    CLI --> T[tokenizer 正規化]
    CLI --> A[aggregator 選別・計数・上位選択]
    CLI --> F[formatters 直列化]
```

### AD-102 — 切替と既存CLI経路の単一所有

- **Binds:** FR-101・FR-102、引数解析・ヘルプ・失敗・結果出力。
- **Prevents:** 別パーサーや下位モジュールの設定解釈による差、引数失敗前のファイル取得、形式ごとの除外、未指定時の新しい除外。
- **Rule:** 既存 `build_parser()` に `--exclude-short` を `action="store_true"`、`default=False` で追加し、CLIが `args.exclude_short` だけでAD-101の接続を選ぶ。別の閾値・数字用切替やグローバル設定は追加しない。既存argparseの一意な長いオプションの省略、位置引数の扱い、解析・ヘルプ処理を維持し、独自の事前走査は挿入しない。解析後に既存 `--top` 正値検査、入力取得、変換、整形、出力の順を維持する。ヘルプは任意選択、正規化後2文字未満の除外、数字への同条件適用を説明する。成功0、入力取得・復号失敗1、引数エラー2とstdout/stderrの分離を維持する。

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| 語と文字数 | OpenSpecの「既存の語の単位と正規化後の文字数」に従う。既存Unicode `\w+` で抽出、casefold後のstrのコードポイント数で判定し、再抽出しない。`ß`→`ss`、`ﬁ`→`fi`、`İ`→`i`+U+0307はいずれも長さ2。分解済みアクセントを合成せず、1文字のCJKと `_` は除外対象、`__` は保持。 |
| 数字と件数 | 数字だけでも同じ長さ条件を適用する。表記を統合せず、残った語の全出現を数える。抽出時に分かれた数表記を再結合しない。 |
| 順序と表現 | 選別は上位選択前。既存の件数降順・同件数時strの辞書式昇順（ロケール非依存）、top既定10、text既定を維持。formattersに渡す組は(word,count)。JSONはword/countオブジェクト配列・非ASCIIエスケープ・末尾改行。全語除外は空入力と同じくtext空文字列・JSON `[]\n`、stderr空、終了0。 |
| CLI境界 | `--exclude-short=2` は引数エラー。空白区切りの `2` は閾値でなくファイル名。重複指定は一度と同じ。ヘルプは必須ファイル不足・解析後のtop正値検査・取得に優先するが、先行する変換・選択肢・明示値の解析エラーを抑制しない。詳細な入出力例はOpenSpecを正本とする。 |

## Technology Baseline

新規技術・starter・依存・版固定は採択しない。既存コードと `pyproject.toml` を照合し、wordfreq 0.1.0、実行依存なし、`setuptools>=61`、開発用pytest未固定を確認した。Python標準のargparse/re/collections/jsonを継続し、対応Python版・OSの保証を新設しない。公式Pythonのstdtypes・argparse資料を参照したが、可変の `/3` 文書の版を実行環境の保証や更新推奨には使わない。

## Structural Seed

選別APIは新設予定であり、現状の実装済み能力ではない。以下はCLIが接続する実行順。段間の矢印はデータであって相互importではない。

```mermaid
flowchart LR
    FILE[ローカルUTF-8ファイル] --> S[FileSource.read_text]
    S -->|str| T[iter_tokens]
    T -->|有効時 Iterable str| X[filter_short_words]
    T -->|未指定時 Iterable str| C[count_words]
    X -->|Iterator str| C
    C -->|Counter str| TOP[top_words]
    TOP -->|list of word-count pairs| F[text / JSON formatter]
    F -->|str| OUT[CLI stdout]
```

配置は既存の `__main__.py` と `aggregator.py` を最小の接続先とする。実行は親と同じローカル1プロセス、入力読取りとメモリ内変換、結果stdout・診断stderrで完結し、DB・外部API・常駐処理・認証・ホスティングは新設しない。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-101・SM-101 任意の固定2文字選別 | __main__、aggregator.filter_short_words、既存tokenizer | AD-101、AD-102、親AD-1〜AD-4 |
| FR-102・SM-102 数字の算入 | tokenizer→選別→count_words | AD-101、語と文字数・数字と件数の規約 |
| 上位結果・text/JSON・空結果の互換性 | aggregator.top_words、formatters | 親AD-2・AD-3、順序と表現の規約 |
| 引数・失敗・ヘルプの互換性 | build_parser、main、FileSource | AD-102、親AD-3、CLI境界の規約 |

## Deferred

- **実装と試験:** generatorの内部表現とテスト分割は後続で決める。接続API・所有・順序は本書で固定し、受入例はOpenSpecを使う。SM-101/102、未指定回帰、Unicode・数字・全語除外・top・形式・引数とヘルプの境界を実行して初めて動作合格とする。
- **配布・実行環境・運用:** Python/OS対応、ビルドとCIの版固定、配布先、性能上限、監視やプロバイダーは親のDeferredを継承する。今回実行モデルを変えないため局所接続を妨げない。サービス化・大規模入力・配布要求が出る前に再検討する。
- **周辺拡張:** 可変閾値、数字除外、辞書、形態素解析、GUI、外部連携は今回対象外。追加要求時に親契約と横断影響を再評価する。文書採用・索引更新は許可範囲外なので後続の採用工程で扱う。

## Assumptions & Open Questions

PRDとProposalの未確認仮定を継承する。(1) 任意選択・未指定時の従来動作は依頼の解釈であり、個別回答での追加承認とは扱わない。(2) 周辺機能の対象外整理は今回限りで、将来を禁止しない。前者はPRDが指定する「仕様確定時に再確認」の対象として保持し、再確認済み・承認済みとは扱わない。範囲・受入条件の変更がなくても、この引継ぎを後続の採用判断へ渡す。後者は追加要求時に再確認する。仕様に沿った接続を設計する上で新たな依頼者判断は不要。新しい未決事項・親決定との衝突はない。

検証は公式Reviewer Gateと `hermes argonauts line check` による文書検査。コード・試験は変更せず、本機能の実装済み・試験合格は主張しない。
