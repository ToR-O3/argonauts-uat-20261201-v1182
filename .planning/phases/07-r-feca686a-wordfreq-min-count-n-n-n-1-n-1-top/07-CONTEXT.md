# Phase 07: wordfreq --min-count - Context

**Gathered:** 2026-12-03
**Status:** Ready for planning
**Source:** PRD Express Path (.planning/argonauts/r-feca686a-prd.md)

<domain>
## Phase Boundary

REQ-08〜REQ-11（feature FR-101〜FR-104）を一括して扱う。最小出現回数フィルタ、topとの併用、互換性、引数境界、help、READMEの再現例と対応試験を計画する。本工程は .planning 内の計画文書のみを作る。コード・試験・READMEの実装、push・PR・merge・次工程は行わない。
</domain>

<decisions>
## Implementation Decisions

### 頻度フィルタと互換性
- D-01: REQ-08 / FR-101 / RULE-101。`--min-count N` は出現回数が N 以上の語だけを残し、ちょうど N は包含する。既定値1、省略と明示1は従来の結果・終了状態をtext/JSON両形式で維持する。抽出・正規化・頻度・順序・直列化の意味は変えない。
- D-02: AD-101。`wordfreq.aggregator.filter_counts(counts: Counter[str], min_count: int) -> Counter[str]` を追加し、検証済み1以上の閾値を前提に新しいCounterを返す。元Counterを変更しない。空入力・全除外は空Counter。`count_words → filter_counts → top_words` をCLIで接続し、省略時も1を渡す。既存APIは維持する。
- D-03: REQ-09 / FR-102 / RULE-103。top指定有無にかかわらず絞り込み後に上位選択。既定top=10、件数降順・同数時語昇順、候補不足なら残った全件のみ、除外語の補充なし。text/JSONの既存形式を維持し、空結果は成功0・stderr空・text空・JSON `[]\n`。

### 引数・helpの実行境界
- D-04: AD-102。同一の `build_parser()` へ通常store引数 `--min-count` を `type=int`, `default=1`, `metavar="N"` で追加。一意な前方一致（`--m`, `--mi`, `--min`, `--min-c` を含む）、標準help action、出現順の整数変換、最後の指定値採用を維持。独自正整数変換・事前走査・二重解析は設けない。
- D-05: RULE-102。解析後はtop下限、min_count下限、入力取得の順。1未満は `parser.error("--min-count must be >= 1")`。引数エラーは2・stdout空・stderr診断。topと両方1未満ならtopのみ、整数変換エラーは下限より先・出現順の最初のみ。不存在入力より引数エラーを優先。有効引数の取得・デコード失敗は従来のInputError処理で1、対象パスを示しtracebackなし。
- D-06: 数値表記・欠落・重複の全シナリオを確定差分仕様どおり試験化。`abc`, `1.5`, 空文字、欠落、`-abc`分離/等号、値位置のfile.txt、5000桁（変換上限4300環境）を扱う。空白・符号・桁間アンダースコア・Unicode十進数字を既存int規則で受理し固定上限は追加しない。整数の反復は最後の値のみ下限検査し、先の変換エラーは上書きしない。
- D-07: REQ-10 / FR-103。helpは `--min-count N` と `minimum count (default: 1); exclude words with count < N, keep count >= N; N must be >= 1; applied before top selection` を表示。入力なし0・stderr空。ANSI除去後に連続空白を正規化して説明を照合。helpより前の変換エラーは2、help到達後は後続引数と解析後下限検査を実行しない。`--min-count 0 --help` は成功help。

### README再現契約
- D-08: REQ-11 / FR-104 / AD-103。READMEに英語 `Usage` 節を設け、同じ節に説明・入力・コマンド・期待出力を置く。必須句 `default: 1`, `exclude words with count < N`, `keep count >= N`, `N must be >= 1`, `applied before top selection`, `argument error` を含む。説明照合のみ連続空白を正規化する。
- D-09: 対応Pythonとリポジトリwordfreqをpython3で実行でき、ルートにsample.txtがない前提を記載。UTF-8入力 `apple apple apple banana banana cherry` をsample.txtに保存し、ルートで `python3 -m wordfreq sample.txt --min-count 2 --top 5` を実行。コマンドはプロンプトなし単独行。期待ブロックは実タブ・末尾改行込みの2行 `3\tapple\n2\tbanana\n`。検証はREADME原文のコマンドを実行し、0・stderr空・期待ブロックのUTF-8バイト完全一致を確認する。既存sample.txtは上書きせず別作業コピーを使い、作ったsample.txtは成否によらず削除する。前提と後始末もREADMEに記載。見本ファイル追加は不要。

### 依存方向・検証・範囲
- D-10: 親AD-1〜AD-4を継承。CLIのみ段を接続し、sources/tokenizer/aggregator/formattersは相互importもCLI依存もしない。取得以外はI/Oなし。共有可変状態・入力破壊なし。整形完了後stdout。成功0、取得失敗1、引数不正2。
- D-11: SM-101/102。確定差分仕様の全シナリオと既存回帰を試験で確認し、README実行検証も同工程に含める。計画完了を機能合格や人の受入とみなさない。Phase06の未受容・未解決事項を勝手に受容・解消しない。

### Claude's Discretion
- 既存試験の配置・fixture・具体的テスト名、計画の分割・wave・検証コマンドを現物確認後に決める。確定済みAPI・外部動作・優先順・README再現条件は裁量で変えない。
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements / behavior / architecture
- `.planning/argonauts/r-feca686a-prd.md` — 本工程の入力スナップショット（feature PRD・確定差分仕様・feature spine全文）。
- `_bmad-output/initiative-r-feca686a/prd/prd-r-feca686a.md` — FR-101〜104、RULE-101〜103、SM-101/102。
- `openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md` — 全外部動作・試験期待値の正本。
- `_bmad-output/initiative-r-feca686a/architecture-r-feca686a/architecture-r-feca686a.md` — AD-101〜103。
- `_bmad-output/product/architecture-product/architecture-product.md` — 親の段間責務・依存方向。
- `_bmad-output/product/prd/prd-product.md` — 親製品要求。
- `.planning/REQUIREMENTS.md` — REQ-08〜11の対応。
- `.planning/ROADMAP.md` — Phase07はPhase06依存。

### Existing implementation
- `wordfreq/__main__.py`, `wordfreq/aggregator.py`, `wordfreq/tokenizer.py`, `wordfreq/sources.py`, `wordfreq/formatters.py` — 現行動作。
- `tests/test_cli.py`, `tests/test_aggregator.py`, `pyproject.toml`, `README.md` — 回帰基盤と文書現物。
</canonical_refs>

<specifics>
## Specific Ideas

代表例は `apple apple apple banana banana cherry` にmin-count=2を適用しapple=3・banana=2のみを出す。詳細は確定差分仕様の各Scenarioを追跡する。集約スナップショットの中の過去レビュー案は確定差分仕様が具体化済みであり、未決事項を再創作しない。
</specifics>

<deferred>
## Deferred Ideas

GUI/Web、外部連携、別フィルタ、ストリーミング化、新スタック・依存・版固定、配布・運用保証、docs入口への採用は対象外。FR-104は後回しにしない。PRD作成工程だけの変更範囲制限を実装時README禁止とは解釈しない。
</deferred>

---
*Phase: 07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top*
*Context gathered: 2026-12-03 via PRD Express Path*
