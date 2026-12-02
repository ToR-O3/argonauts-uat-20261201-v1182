---
name: wordfreq 最小出現回数フィルタ
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipes-and-filters
scope: FR-101〜FR-103とRULE-101〜RULE-103の実装単位間契約
status: final
created: '2026-12-02'
updated: '2026-12-02'
binds: [FR-101, FR-102, FR-103, RULE-101, RULE-102, RULE-103]
sources:
  - ../prd/prd-r-feca686a.md
  - ../../product/architecture-product/architecture-product.md
  - ../../../openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md
  - ../../../wordfreq/__main__.py
  - ../../../wordfreq/aggregator.py
  - ../../../wordfreq/tokenizer.py
  - ../../../wordfreq/sources.py
  - ../../../wordfreq/formatters.py
  - ../../../tests/test_cli.py
  - ../../../tests/test_aggregator.py
  - ../../../pyproject.toml
---

# Architecture Spine — 最小出現回数フィルタ

## Design Paradigm

**Pipes-and-filters**を親から継承する。既存のローカルCLIに、集計済み頻度を受け取る純粋な絞り込み段を追加する。外部動作の正本は上記OpenSpec差分仕様、要求の正本はfeature PRDとする。この文書は実装単位間で一致させる責務と接続だけを固定する。

## Inherited Invariants

親: `_bmad-output/product/architecture-product/architecture-product.md`。親決定は読み取り専用で継承し、番号を変更しない。

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-1 [ADOPTED] | 合成と依存方向 | CLIのみが段を接続。sources/tokenizer/aggregator/formattersは相互importもCLIへの依存もしない。取得以外の段はI/Oしない。 |
| AD-2 [ADOPTED] | 段間データと意味の所有 | 正規化はtokenizer、頻度と順序はaggregator、直列化はformatters。入力Counter/リストを変更せず、プロセス横断状態を持たない。 |
| AD-3 [ADOPTED] | 入出力・失敗・終了の単一所有 | CLIが引数検査・出力・終了を所有。引数検査後に取得し整形完了後にstdoutへ書く。成功0、取得失敗1、引数不正2。 |
| AD-4 [ADOPTED] | 記録と承認・検証の境界 | 本工程は契約作成。親文書・製品コード・試験を変更せず、機能の合格と区別する。境界値の受入条件は確定差分仕様で具体化済み。 |

## Invariants & Rules

### AD-101 — 集計済み頻度の絞り込み境界

- **Binds:** FR-101、FR-102、RULE-101、RULE-103。CLI接続、aggregator実装、その単体試験。
- **Prevents:** 集計前の出現除外、上位選択後の除外、出力形式ごとの別フィルタ、異なるAPIや可変共有状態。
- **Rule:** `wordfreq.aggregator` に `filter_counts(counts: Counter[str], min_count: int) -> Counter[str]` を置く。CLIで検証済みの1以上の整数を前提とし、値がmin_count以上の項目だけを同じ語・件数のまま**新しいCounter**として返す。元Counterを変更しない。空入力と全件除外は空Counterを返す。CLIは `count_words → filter_counts → top_words` の順に接続し、省略時もmin_count=1を渡す。既存の `count_words(tokens)` と `top_words(counts, n)` の呼出し契約を維持する。top_wordsが件数降順・同数時語昇順に並べてn件以内を選び、formattersは受け取った順序を維持する。

### AD-102 — 引数解析と実行境界の共有

- **Binds:** FR-101〜FR-103、RULE-101、RULE-102。CLI、ヘルプ、CLI試験。
- **Prevents:** 独自整数パーサーによる数値表記の差、二重解析によるhelpや重複指定の順序差、読み込み後の引数エラー。
- **Rule:** 既存 `build_parser()` の同一ArgumentParserに `--min-count` を `type=int`、`default=1`、`metavar="N"` の通常store引数として追加する。既存の一意な長い選択肢省略、標準help action、parse_argsによる出現順の整数変換と最後の値の採用を維持する。独自の正整数変換や引数の事前走査を設けない。解析終了後は既存のtop下限検査、min_count下限検査、入力取得の順とし、min_countが1未満なら `parser.error("--min-count must be >= 1")` で終了する。整数変換・値欠落のエラーはargparseに任せる。help説明には `minimum count (default: 1); exclude words with count < N, keep count >= N` を使い、折返しは許容する。取得失敗は従来のInputError処理と終了1、引数不正は終了2・結果出力なしを維持する。

依存方向は親AD-1のまま。新しい絞り込みもaggregator内部にあり、下位段同士は依存しない。

```mermaid
flowchart TD
    CLI[__main__ 引数検査・合成・出力] --> S[sources]
    CLI --> T[tokenizer]
    CLI --> A[aggregator count_words / filter_counts / top_words]
    CLI --> F[formatters]
```

## Structural Seed

次図は実行時のデータ経路であり、import依存ではない。

```mermaid
flowchart LR
    FILE[ローカルUTF-8ファイル] --> READ[FileSource.read_text]
    READ --> TOK[iter_tokens]
    TOK --> COUNT[count_words]
    COUNT -->|Counter str to int| FILTER[filter_counts]
    FILTER -->|新しいCounter| TOP[top_words]
    TOP -->|list of word-count pairs| FORMAT[text / JSON]
    FORMAT --> OUT[CLI stdout]
```

全件集計後に閾値を適用する。抽出・casefold・件数・既存の並び順・text/JSON表現は変更しない。候補不足は残った全件だけ、空結果は正常終了0でtext空文字列、JSONは `[]` と末尾改行とする。両形式は同一のtop_words結果を使い、除外語で補充しない。

ローカル1プロセス・メモリ内の処理を維持する。入力は読み取りのみ、stdoutは結果、stderrは診断。DB、外部API、認証、常駐プロセス、プロバイダー、環境別設定は追加しない。

## Technology Baseline

新規スタック、starter、依存、版固定は採用しない。現物の `pyproject.toml` はwordfreq **0.1.0**、実行依存なし、`setuptools>=61`、開発用pytest（未固定）。既存標準ライブラリのargparseとCounterを継続する。公式の[argparse](https://docs.python.org/3/library/argparse.html)・[collections](https://docs.python.org/3/library/collections.html)文書を2026-12-02に取得し、存在と用途を確認した。取得ページの表示版3.15.2はプロジェクトの実行版・対応保証ではなく、更新の根拠にしない。実際の解析挙動は既存環境と差分仕様に対する後続試験で固定する。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-101、RULE-101 閾値・省略時1・包含境界 | CLI、aggregator.filter_counts | AD-101、AD-102、親AD-2 |
| RULE-102 不正値と案内 | CLI build_parser/main | AD-102、親AD-3 |
| FR-102、RULE-103 絞り込み後の上位選択 | CLI、aggregator.top_words | AD-101、親AD-1、親AD-2 |
| FR-103 ヘルプ | CLI build_parser | AD-102、親AD-3 |
| SM-101 新規境界とSM-102 既存互換性 | 後続のaggregator単体試験・CLI subprocess試験 | AD-101、AD-102、親AD-4、差分仕様 |

## Deferred

- **詳細試験の構造・実装式:** 後続計画で具体化する。API・非破壊・段順はAD-101、解析責務・優先順はAD-102で固定済み。単体試験で閾値未満/一致/超過・新Counter・元値保持、CLI試験で差分仕様全シナリオと既存回帰を確認する。整数表記、変換上限、値欠落、重複、複数エラー、helpの前後関係は差分仕様が正本であり、後続担当の裁量で変更しない。
- **配布・環境・運用:** 親Deferredを維持する。Python/OSサポート、CI、厳密な依存版、配布先、監視・性能上限・保持義務は本featureで追加保証しない。リリース環境や大規模入力を新たに要求化するときに再検討する。
- **拡張と文書採用:** 別の除外条件、ストリーミング化、GUI/Web、別の入出力源は対象外。要求化時に親との整合を判断する。docs入口やREADMEの更新は本工程の許可範囲外であり後続の採用時に扱う。

## Open Questions

依頼者向け未決事項、未確認の製品仮定、親決定との衝突はない。この文書の検査合格は新機能の実装・機能試験合格を意味しない。
