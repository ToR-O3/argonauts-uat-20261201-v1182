# Phase 09: wordfreq 割合表示 - Context

**Gathered:** 2026-12-04
**Status:** Ready for planning
**Source:** PRD Express Path (.planning/argonauts/r-a42f35be-prd.md)

<domain>
## Phase Boundary
REQ-12〜REQ-16（FR-101〜FR-105）を対象に、値なし完全一致の`--percent`でtext/jsonへ百分率を追加する。今回は計画のみ。実装、試験ファイルの変更、phase完了、公開へ進まない。
PRD内の初期要求文より、その後の確定OpenSpecとAD-101〜103を具体的契約の根拠にする。分母・桁数は回答済みで再質問しない。
</domain>

<decisions>
## Implementation Decisions

### D-01 有効化・引数互換（REQ-12 / FR-101）
- 値なし`--percent`、既定false、filename・`--top`・`--format`と併用。省略formatはtext。
- `--percent=1`・`--percent=value`と真の接頭辞`--p`・`--per`等はexit 2、stdout空、stderr診断。既存`--top`/`--format`の短縮受理は維持し、一括`allow_abbrev=False`は禁止。
- filename欠落・余分な位置引数・top非整数/1未満・未知formatはexit 2。入力失敗（不存在・読取不可・不正UTF-8）はexit 1、stdout空、従来InputErrorと同じ診断、部分出力やtracebackなし。

### D-02 分母・丸め（REQ-13、REQ-14 / FR-102、FR-103）
- CLIで一度集計したCounterの全出現回数を上位選択前に合計したNを使い、種類数や表示語だけの合計は使わない。抽出・casefold・集計・選択を変えない。
- 同じ純粋helperで非負half-upを整数`q = (20000*c + N) // (2*N)`として算出し、中間float・round・切捨てを使わない。
- N=32,c=1は3.13。N=20000,c=201/1は1.01/0.01。各語を独立に丸め、合計100補正はしない。微小正数はtext 0.00%、json数値0とし閾値文字列にしない。
- 両formatterの既存pairs契約へkeyword-only `total: int | None = None`を追加。Noneは無効、整数は有効。CLIは有効時のみNを渡す。pairsを非破壊とし再ソート・再集計しない。本文/Counterを渡さず下位段間importを追加しない。

### D-03 text契約（REQ-13 / FR-102）
- 各行は`件数\t百分率%\t語\n`、ASCII小数点・固定2桁。見出し・合計行なし。語は最後の列。
- 件数、表示対象、件数降順・同数時の語昇順は従来どおり。topを変えても同じ語の割合は不変。
- 空pairsかつN=0はhelperを呼ばず0バイト、exit 0、stderr空。空ファイルと空白/句読点のみを含む。

### D-04 json契約（REQ-14 / FR-103）
- キー順word（文字列）、count（整数）、percentage（0〜100の百分率JSON数値）。値はq/100。percent別キー・文字列・0〜1比率は不可。
- 小数2桁丸めの値を表すが末尾ゼロの字句保持は不要。100と100.0、0と0.0は同値。
- 既存配列対象/順序、ASCIIエスケープ、末尾LFを保持。空pairsかつN=0は除算せず`[]\n`、exit 0、stderr空。ダミー語・NaN・Infinityなし。

### D-05 未指定互換（REQ-15 / FR-104）
- 同じ入力と既存引数で未指定stdoutを変更前とバイト一致させる。text2列・json word/countのみ、空結果・空白・改行・エスケープ・既定値・順序を保持。
- 非空・同数・Unicode・空入力 × text/json × 既定/明示topを回帰比較する。
- 無指定時の入力失敗と引数エラーもexit/stdout/診断本文を維持。引数usage部分へのpercent案内追加のみ差分許容。

### D-06 help（REQ-16 / FR-105）
- filenameなし`--help`および`--percent --help`がexit 0、stderr空。stdoutで`--percent`、全単語の出現回数を分母とする百分率、小数2桁、text/jsonを説明し`%`を安全表示。書式展開エラーやtracebackなし。

### D-07 境界・成功指標
- SM-101は両形式・有効化・helpの追加試験、SM-102は未指定互換回帰試験。文書検査の合格と機能受入は別。
- 実行依存追加・新技術採択・README/開発環境変更はしない。CLIのみ検証/書込み/終了を所有し整形完了後のみstdoutへ書く。
- 新規統計・新形式・GUI・外部連携・分母/桁数の実行時選択を追加しない。OS/Python範囲・CI・配布・性能上限を新たに保証しない。

### Claude's Discretion
- helper名、完全一致判定の実装方式、試験関数名・配置は現物コードを照合して決める。確定契約は緩めない。
- 既存機能との合成について現物と確定契約に衝突があれば研究に明記し、承認を捏造しない。
</decisions>

<canonical_refs>
## Canonical References
**Downstream agents MUST read these before planning or implementing.**
- `.planning/argonauts/r-a42f35be-prd.md` — feature PRD、確定OpenSpec、確定architectureの統合入力。
- `.planning/REQUIREMENTS.md` — REQ-12〜REQ-16。
- `.planning/ROADMAP.md` — Phase 9、依存Phase 7。
- `_bmad-output/initiative-r-a42f35be/prd/prd-r-a42f35be.md` — FR-101〜105と分母/精度の回答。
- `openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md` — 全受入scenario。
- `_bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md` — AD-101〜103。
- `_bmad-output/product/architecture-product/architecture-product.md` — 親AD-1〜4。
- `_bmad-output/product/prd/prd-product.md` — 親要求。
- `wordfreq/__main__.py`, `wordfreq/aggregator.py`, `wordfreq/formatters.py`, `tests/test_cli.py`, `pyproject.toml` — 現物を先に確認。
</canonical_refs>

<specifics>
## Specific Ideas
`1\t3.13%\trare\n`とJSON数値3.13を両形式の境界例とする。N=20000の境界は整数計算の精度を証明する。既存入力エラー・usageのみ差分許容を区別し、変更前の実行証拠を試験設計へ含める。
</specifics>

<deferred>
## Deferred Ideas
分母/桁数選択、別統計、新形式、GUI、外部連携、README変更、配布・運用・性能保証は対象外。実装と受入試験実行は後続工程。
</deferred>
