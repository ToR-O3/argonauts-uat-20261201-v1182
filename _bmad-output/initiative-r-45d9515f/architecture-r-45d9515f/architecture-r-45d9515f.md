---
name: wordfreq 結果の並び順選択
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipes-and-filters
scope: FR-101〜FR-105の並び順選択・利用説明と既存段への接続
status: final
created: '2026-12-03'
updated: '2026-12-03'
binds: [FR-101, FR-102, FR-103, FR-104, FR-105, AD-1, AD-2, AD-3, AD-4]
sources:
  - ../prd/prd-r-45d9515f.md
  - ../../product/architecture-product/architecture-product.md
  - ../../../openspec/changes/r-45d9515f/specs/result-ordering/spec.md
  - ../../../wordfreq/__main__.py
  - ../../../wordfreq/aggregator.py
  - ../../../wordfreq/tokenizer.py
  - ../../../wordfreq/formatters.py
  - ../../../tests/test_cli.py
  - ../../../tests/test_aggregator.py
  - ../../../pyproject.toml
  - ../../../README.md
---

# Architecture Spine — 結果の並び順選択

## Design Paradigm

**Pipes-and-filters** を継承する。上位選択と整形の間に、aggregator所有の純粋な並べ替え段を加える。新しい入力源・出力形式・共有状態は追加しない。

## Inherited Invariants

親: `_bmad-output/product/architecture-product/architecture-product.md`。親の決定は読取り専用であり、以下は今回の適用範囲。

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-1 | 合成と依存方向 | CLIのみ段を合成。段間の相互import禁止、純粋段にI/Oを持ち込まない |
| AD-2 | 段間データと意味の所有 | 正規化はtokenizer、件数・順序はaggregator、直列化はformatters。Counter/list非破壊、下流は順序保持 |
| AD-3 | 入出力・失敗・終了の単一所有 | CLIのみ検証・読取り・stdout/stderr・終了を所有 |
| AD-4 | 記録と承認・検証の境界 | 本工程は文書のみ。設計検査を機能実装・実試験の合格と扱わない |

## Invariants & Rules

### AD-101 — 選択後の並び替えの単一所有

- **Binds:** FR-101、FR-102、FR-103、aggregatorとCLIの接続。
- **Prevents:** 辞書順で切り取る実装、CLI内ソート、形式別ソート、呼出し元データの破壊。
- **Rule:** `aggregator` に純粋関数 `order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]` を設ける。CLIは既存 `top_words(counts, n)` の結果に対して一度だけ呼ぶ。modeはCLIで検証済みの `count` または `word`。`count` は受け取った頻度順を維持し、`word` は正規化済み単語をキーとしてUnicodeコードポイントの辞書式昇順にする。どちらも新しいリストを返し、元のリストと件数を変更しない。`top_words` の既存APIと件数降順・同数時単語昇順の選択は変更しない。ロケール・自然順・追加Unicode正規化は導入しない。

### AD-102 — 引数の意味と失敗順序はCLIで確定

- **Binds:** FR-101〜FR-104、`build_parser`、`main`。
- **Prevents:** 最後の有効値による先行不正値の救済、下位段の引数検証、入力取得後の失敗、helpとの優先順の相違。
- **Rule:** `build_parser` は `--sort` を `choices=["count", "word"]`、`default="count"` の単一値storeオプションとして登録する。既存argparseの省略名受付・help処理を維持し、各指定の値をparse時に検証する。値の大文字小文字変換・省略展開・空文字補完はしない。全指定が有効なら最後の値を採用。helpと不正なsort値は左から先に処理されたものが終了する。ただし `--sort --help` はsortの値欠落として終了2とする。parse中の型・choices違反同士は引数列で先の違反を通知する。parse完了後に既存の `top >= 1` 検証を行い、その後だけ入力を取得する。不正sort値・値欠落はstderrに `argument --sort` とそれぞれ `invalid choice` / `expected one argument` を含め、終了2、結果stdoutなし。sort値不正が優先するのはparse後のtop下限検査に対してであり、先行する型・choices違反を上書きしない。有効sortまたは省略時の入力取得失敗は既存InputError処理（stderr、stdout空、終了1）を維持する。

### AD-103 — 出力互換性と検証の接続

- **Binds:** FR-101〜FR-105、CLI、formatters、README.md、試験。
- **Prevents:** text/JSON間の集合・順序の差、未指定時の出力変更、help・READMEと処理の乖離、環境由来の検証差。
- **Rule:** CLIはAD-101の同じ結果リストを既存のtextまたはJSON formatterへ渡し、formatterは再ソートしない。既存の文字列表現、JSONのword/count配列・ASCIIエスケープ・末尾改行、空結果を維持し、新規フィールドを追加しない。helpとREADMEは同じCLI/spec契約を説明し、count/word、既定count、件数降順・同件数なら単語昇順のcount、選択済み単語の辞書順のword、上位選択後の並べ替えを明記する。READMEの既存見出し・説明文・空行を保持し、その後に `## 使い方` を新設して `python -m wordfreq <file> --sort count` と `python -m wordfreq <file> --sort word` のコマンド例を掲載する。実装工程ではaggregatorの非破壊・選択集合保存を単体試験し、CLI subprocess試験で省略/count/word、両形式、top既定10・同数境界・過大・不正、空結果、Unicode、重複指定・不正値・help順序・入力失敗をspecの期待値と照合する。help・引数エラーの文言検証は `NO_COLOR=1`、`FORCE_COLOR` 未設定、非ASCII text出力はUTF-8 stdoutで行う。これは試験条件であり新しい実行機能ではない。README既存本文の保持を比較し、UTF-8入力 `z z a` を用意して各例を実行し、countは `2\tz\n1\ta\n`、wordは `1\ta\n2\tz\n`、stderr空・終了0を確認する。既存試験も維持する。

許可するプロジェクト内依存（実行順ではない）:

```mermaid
flowchart TD
    CLI[__main__ 合成とI/O] --> S[sources]
    CLI --> T[tokenizer]
    CLI --> A[aggregator count/top/order]
    CLI --> F[formatters]
```

## Structural Seed

実行時の値の流れ。取得以降の各段は渡された値を変換し、プロセス横断状態を持たない。

```mermaid
flowchart LR
    I[UTF-8入力] --> R[CLI経由の取得]
    R --> T[語抽出とcasefold]
    T --> C[Counter]
    C --> TOP[top_words 頻度で選択]
    TOP --> ORDER[order_words 選択内の並び]
    ORDER --> F[textまたはJSON整形]
    F --> O[CLI stdout]
```

ローカル単一プロセス、入力読取りのみ、結果stdout・診断stderrを維持。DB、ネットワーク、サービス、認証、永続設定、新しい実行環境は導入しない。詳細配置の所有元はコードとする。

## Technology Baseline

新規スタック・starter・依存は採用しない。現物 `pyproject.toml` はwordfreq **0.1.0**、実行依存なし、ビルド `setuptools>=61`、開発用pytest未固定。Python対応版・ツール版固定を本機能で追加しない。既存の標準ライブラリargparseと文字列比較を使用する。公式 [argparse](https://docs.python.org/3/library/argparse.html) と [組込み型](https://docs.python.org/3/library/stdtypes.html) を2026-12-03の更新時にも取得確認した。公式ページの版表示はプロジェクトの対応版・実行版を意味せず、更新の採択ではない。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-101 省略/count互換 | CLI、aggregator | AD-101、AD-102、AD-103 |
| FR-102 word順 | aggregator.order_words、tokenizerは維持 | AD-101、AD-103 |
| FR-103 top選択の維持 | top_words → order_words | AD-101、AD-103 |
| FR-104 help | build_parser | AD-102、AD-103 |
| FR-105 使い方・コマンド例 | README.md、CLI実行照合 | AD-103 |
| 両形式・空結果・エラー順序 | CLI、formatters、試験 | AD-102、AD-103、親AD-2、親AD-3 |

## Deferred

- **詳細実装と試験配置:** ヘルパーや試験パラメータ化の細部は実装工程へ。共有API、順序・所有権・非破壊契約は上記で固定済み。具体的な境界の期待値は `openspec/changes/r-45d9515f/specs/result-ordering/spec.md` に従い、再判断しない。内部関数への未検証mode入力は公開CLI契約の対象外で、外部公開する時に契約化する。
- **配布・環境:** 親の配布/実行環境Deferredを継承。対応Python/OS、CI・厳密版固定・配布先は環境またはリリースを要求化するとき再検討する。AD-103の再現条件は今回の試験に適用し、このDeferredの対象外とする。
- **運用・インフラ・性能:** 親のローカル実行を維持。ホスティング、環境分割、監視、認証、性能上限、ストリーミング化はサービス化・大規模入力を要求化する前に判断する。
- **拡張と文書採用:** 新形式、新入力源、GUI、locale照合は対象外。追加要求時に再検討する。親spine・製品PRD・docs入口は本工程で変更しない。README更新はFR-105として後続実装に含み、文書採用のDeferredへ送らない。

## Open Questions

依頼者判断が必要な未決事項、未確認の仮定、先行決定との衝突はない。本成果物は設計であり、機能はまだ実装・実試験していない。
