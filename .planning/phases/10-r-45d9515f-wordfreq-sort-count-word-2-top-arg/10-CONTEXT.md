# Phase 10: wordfreq 結果の並び順選択 - Context

**Gathered:** 2026-12-04
**Status:** Ready for planning
**Source:** PRD Express Path (.planning/argonauts/r-45d9515f-prd.md)

<domain>
## Phase Boundary
既存wordfreqへ --sort count|word とhelp・READMEの説明を追加する。REQ-17〜REQ-21（FR-101〜FR-105）をすべて実装・試験するための計画を作る。本工程は計画のみで止まり、実装・受入承認・公開をしない。
</domain>

<decisions>
## Implementation Decisions

### 並び順と選択（REQ-17〜REQ-19）
- D-01: --sort省略と明示countは従来どおり件数降順・同件数単語昇順。語・件数・出力bytes・終了コードの互換性を維持する。
- D-02: wordは正規化済み単語のUnicodeコードポイント辞書式昇順。locale・自然順・追加Unicode正規化を導入せず、既存tokenize/casefoldを変更しない。NFCのéと分解形e+結合アクセントは既存抽出に従う。
- D-03: 従来のtop_words(counts,n)で上位を選び、その中だけを並べ替える。既定10・同件数境界・過大top・top下限エラーを維持。a b b y y y z z z z + --top 2 --sort word はy:3,z:4。c b a + top2はa:1,b:1。既定topで件数1のaと件数2のb〜kからはb〜kのみを返す。
- D-04: aggregatorに純粋関数order_words(pairs: list[tuple[str,int]], mode: str) -> list[tuple[str,int]]を追加。countは入力順を保持、wordは単語キーで昇順。両方新リストを返し、入力リスト・件数を破壊しない。CLIのみtop_words後に一度合成し、段相互import・CLI内ソート・形式別ソートを追加しない。

### 出力・引数・失敗
- D-05: textとJSONは同じ選択済みリストを既存formatterへ渡す。--percentなしではtextの件数\t単語\n、JSON word/count配列・ASCII escape・末尾改行を維持。空結果はtext空、JSON []\n。--percentありでは既存の件数・百分率・語の列とword・count・percentageキー、丸め・分母を保ち、選択済み集合の並びにだけ--sortを適用する。新フィールド・順序メタデータを追加しない。既存の割合・最小件数仕様の頻度順規範は省略時と--sort count時に適用し、--sort word時は同じ選択集合を語順へ並べる。既存能力を削除しない（回答C-01/C-02、方針E）。
- D-06: build_parserへchoices=["count","word"],default="count"の単一値storeを登録する。完全一致・大小区別、invalid/WORD/w/空文字/値欠落はstderr引数エラー・stdout空・終了2。argument --sortとinvalid choiceまたはexpected one argumentを含む。各指定を検証し、全部有効な重複指定のみ最後を使う。不正先行を有効後続で救済しない。既存の区別可能なオプション名省略--soを受理し、値省略は受理しない。
- D-07: parse時の型/choices違反は引数列の左から先を通知し、その後にtop>=1検査、その後のみ入力を読む。不正sortはtop0・不存在入力より優先するが、先行する--top abcや--format xmlに優先しない。有効sort/count/省略時の不存在・不正UTF-8はInputErrorとしてstderr・stdout空・終了1を維持する。
- D-08: helpと不正sortは左から先が終了。--sort invalid --helpは終了2、--help --sort invalidはhelp・stderr空・終了0、--sort --helpは値欠落・終了2。helpはファイル不要・入力読込なし。

### 利用説明と検証（REQ-20・REQ-21）
- D-09: helpには--sort、count/word、既定count、countは件数降順・同件数単語昇順、wordは単語辞書順、top選択後の並べ替えと明記する。
- D-10: README.mdの既存見出し・説明・間の空行をそのまま保持し、既存の## 使い方節へ追記する。同じ見出しを新設しない（回答C-03、方針E）。--sort count/wordの説明とpython -m wordfreq <file> --sort countおよびpython -m wordfreq <file> --sort wordを掲載。既定・意味・top選択後も明記し、UTF-8入力z z aでcountは2\tz\n1\ta\n、wordは1\ta\n2\tz\n、stderr空・終了0を実装後に照合する。
- D-11: 単体で非破壊・選択集合保存、subprocessで省略/count/word、両形式、top境界、空、Unicode、重複指定、エラー優先、help順序、入力失敗をspec全文のシナリオと照合する。help/エラー文言はNO_COLOR=1かつFORCE_COLOR未設定、非ASCII textはUTF-8 stdout。既存全試験の回帰を確認する。これは再現条件であり新機能ではない。
- D-12: 新規依存・実行環境固定・配布先・サービス・DB・性能目標を導入しない。親PRD/spineを変更せず、設計・計画の検査を機能試験合格・受入承認と混同しない。FR-101〜105とspecの全シナリオ、AD-101〜103を削減せず引き継ぐ。

### Claude's Discretion
試験配置・パラメータ化・小さな非公開ヘルパー、タスク分割とwave順序。内部order_wordsへの未検証mode入力は公開CLI契約外。既存実装と固定仕様の衝突は黙って変更せず報告する。
</decisions>

<canonical_refs>
## Canonical References
Downstream agents MUST read these before planning or implementing.
- `.planning/argonauts/r-45d9515f-prd.md` — この工程へ渡されたPRD・spec・spineの完全な合成入力。
- `_bmad-output/initiative-r-45d9515f/prd/prd-r-45d9515f.md` — FR-101〜105、成功指標、非目標。
- `openspec/changes/r-45d9515f/specs/result-ordering/spec.md` — すべてのSHALL/MUST NOTと具体的シナリオ期待値。
- `_bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md` — AD-101〜103、公開関数と責務。
- `_bmad-output/product/prd/prd-product.md` — 親要求（存在確認して参照）。
- `_bmad-output/product/architecture-product/architecture-product.md` — 継承AD-1〜4。
- `.planning/ROADMAP.md` — Phase10のREQ-17〜21、Phase9依存。
- `.planning/REQUIREMENTS.md` — phase requirement IDsの原文。
- `wordfreq/__main__.py`, `wordfreq/aggregator.py`, `wordfreq/tokenizer.py`, `wordfreq/formatters.py`, `tests/test_cli.py`, `tests/test_aggregator.py`, `pyproject.toml`, `README.md` — 現在の実装・試験・利用説明。
</canonical_refs>

<specifics>
## Specific Ideas
spec全文にtext/JSONのbytes、Unicode、argparseの各失敗・help優先・省略名・重複指定の期待値がある。短いROADMAPの切れたgoalだけから契約を再構築せず、合成入力と原典を読む。
</specifics>

<deferred>
## Deferred Ideas
新出力形式・新入力源・GUI・外部サービス・locale照合・自然順・追加Unicode正規化・性能上限・streaming・監視・認証・配布/対応環境固定・親文書の更新は対象外。READMEのFR-105はdeferしない。
</deferred>
