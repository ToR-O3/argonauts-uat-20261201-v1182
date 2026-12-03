# Phase 06: wordfreq 短い語の除外 - Context

**Gathered:** 2026-12-03
**Status:** Ready for planning
**Source:** PRD Express Path (.planning/argonauts/r-6d12270f-prd.md)

<domain>
## Phase Boundary
REQ-06 = r-6d12270f/FR-101（任意の固定2文字選別）、REQ-07 = r-6d12270f/FR-102（数字も同じ条件で算入）。計画のみ作成し、コード・試験の変更や実装への移行はしない。
</domain>

<decisions>
## Implementation Decisions

### D-01 — 固定値と任意選択
値を取らない `--exclude-short` を追加し、指定時だけ正規化後の `len(token) < 2` を除外。未指定時は従来動作。重複は1回と同じ。閾値指定・数字除外の切替は追加しない。PRDのOQ-101・OQ-102はそれぞれ選択肢1で確定済み。任意選択・未指定時互換性にはPRDの未確認仮定の来歴を保持し、追加承認済みとは記録しない。

### D-02 — 語と長さ
既存Unicode `\w+` 抽出とcasefoldを維持し、casefold後のUnicodeコードポイント数を数える。再抽出、NFC/NFKC、数値化、書記素・バイト数での判定は追加しない。`ß ﬁ SS FI` はss/fi各2件、`İ I` はi+U+0307のみ1件。合成済みéとe+U+0301はいずれも除外。cafe+U+0301+sはcafeのみ保持、cafésとは統合しない。`猫、犬 あ` は全除外。`_ __ a_b` は__とa_bだけ保持。

### D-03 — 数字と表記
数字だけという理由で除外しない。`7 12 2026 2026 ２０２６ ١٢ ²` は2026が2件、12/١٢/２０２６が各1件で残る。混在語2026年/covid19/1_000および1,000・3.14からの000/14は保持、1/3は除外。未指定時は7/²/2026をすべて算入。

### D-04 — 集計・出力
除外はtop選択より前。全出現を数え、件数降順・同件数ならPython str順、top既定10、text既定を維持。`a I an cat cat` は有効時cat 2/an 1、無効時cat 2/a 1/an 1/i 1。`a a a bb bb cc` のtop2はbb 2/cc 1。text・JSONのバイト表現、非ASCIIのASCIIエスケープ、末尾改行は正本OpenSpecの全シナリオに一致させる。空入力・記号のみ・全語除外のtextは空、JSONは`[]\n`、stderr空、終了0。

### D-05 — 引数・失敗・取得順
既存必須ファイル1件、正整数top、text/jsonを維持。引数エラーはstdout空・stderr診断・終了2、入力読取/UTF-8復号失敗はファイルを識別する診断・stdout空・終了1。`--exclude-short=2` は拒否。`--exclude-short 2 file.txt` は余剰位置引数エラーで取得なし。`--exclude-short 2` はファイル名2を通常取得。ファイル不足/余剰、top 0/-1/abc、format xmlを拒否。missing.txtとtop 0併用は取得前の引数エラー。

### D-06 — ヘルプ
--help/-hは任意指定、正規化後2文字未満、数字にも同条件と説明する。必須ファイル不足、解析後top正値検査、入力取得より優先し、stdoutにヘルプ・stderr空・終了0。先行するtop abc/format xml/--exclude-short=2解析エラーは抑制しない。折返しや文章の完全一致は要求しない。

### D-07 — 省略形（人の回答による正本への限定変更）
`.argonauts-line/framework-answers.json` のG2最新回答（Provide context）を優先する。回答原文：
> --exclude FILE（依頼 r-f410a419、マージ済み）を優先する。--exclude と --ex を --exclude-short の省略形とする場面は仕様から外す。省略形が既存の --exclude と曖昧になる時は、argparse のとおり終了コード 2 のままでよい。その他の仕様（--exclude-short、2文字未満、数字も同じ条件など）は変えない。

したがって、結合PRDと元OpenSpecの「一意な省略形」のうち `--exclude` / `--ex` を短語除外にする期待値だけを適用しない。完全一致の `--exclude FILE` は既存除外ファイル機能、FILE欠落は終了2。`--ex` 等が両オプションに前方一致する場合は標準argparseの曖昧エラー・終了2を受け入れる。`--exclude-short` と一意な省略形を標準parserで扱い、alias追加・独自走査・allow_abbrev無効化・既存オプション改称を行わない。元文書は本工程の許可範囲外なので変更せず、この回答を計画の上書き根拠として必ず引き継ぐ。

### D-08 — 所有・API・純粋性
AD-101: aggregatorに `filter_short_words(tokens: Iterable[str]) -> Iterator[str]` を新設予定。`len(token) >= 2` の語のみ値・順序・重複を維持し、単一走査・先行走査なし・入出力なし・共有状態なし。CLIのみがiter_tokens→有効時filter_short_words→count_words→top_words→formatterを合成。既存iter_tokens注入API、count_words/top_words契約を変更しない。既存の除外ファイル機能・version等を消さない。
AD-102: build_parserにaction="store_true", default=Falseの切替を追加しargs.exclude_shortで接続選択。独自事前走査・別parser・グローバル設定なし。既存のtop検査、取得、変換、整形、出力の所有を維持。親AD-1〜4（依存方向・段間型と意味・失敗所有・文書/動作承認境界）を守る。既存str/Iterable[str]/Counter[str]/list[tuple[str,int]]/str境界と入力非破壊を維持。

### D-09 — 成功指標と変更範囲
SM-101/102と全OpenSpecシナリオを計画で網羅し、親FR-1〜4および既存Phase04/05の回帰試験を維持。新技術・実行依存・版固定・対応OS/Python保証は追加しない。ローカル1プロセス、UTF-8読取とメモリ内変換、stdout/stderrで完結。文書検査の合格を実装合格や受入承認と混同しない。既存人間確認待ちは解除しない。

### Claude's Discretion
上記に反しないgenerator内部表現、試験分割、計画分割とwave。未確認仮定や正本と現行コードの矛盾の解消は裁量に含めない。
</decisions>

<canonical_refs>
## Canonical References
Downstream agents MUST read these before planning or implementing.
- `.planning/argonauts/r-6d12270f-prd.md` — PRD・OpenSpec・architectureの結合入力。全要求・全シナリオの正本入力。
- `_bmad-output/initiative-r-6d12270f/prd/prd-r-6d12270f.md` — FR-101/102、SM-101/102、回答の来歴と未確認仮定。
- `openspec/changes/r-6d12270f/specs/short-word-filter/spec.md` — 全受入シナリオ、厳密stdout、CLI境界。
- `_bmad-output/initiative-r-6d12270f/architecture-r-6d12270f/architecture-r-6d12270f.md` — AD-101/102と既存API維持。
- `_bmad-output/product/prd/prd-product.md` — 親FR/RULE。
- `_bmad-output/product/architecture-product/architecture-product.md` — 親ADと既存除外機能。
- `.planning/ROADMAP.md` — Phase06、Phase05依存。
- `.planning/REQUIREMENTS.md` — REQ-06/07対応。
- `wordfreq/__main__.py`, `wordfreq/aggregator.py`, `wordfreq/tokenizer.py`, `wordfreq/formatters.py`, `wordfreq/sources.py`, `pyproject.toml`, `tests/test_cli.py`, `tests/test_tokenizer.py` — 現行コード・試験との照合。
</canonical_refs>

<specifics>
## Specific Ideas
各シナリオの具体的な入出力とUnicodeコードポイントは正本OpenSpecから保持する。PRD内の古いレビュー候補を、後段の確定OpenSpecやADより優先しない。ROADMAPの「未決」の依頼原文は過去の依頼であり、OQの回答を取り消さない。
</specifics>

<deferred>
## Deferred Ideas
可変閾値、数字除外、辞書、形態素解析、GUI、外部連携、DB、常駐、認証、配布/CI版固定、性能上限と運用。将来を禁止する決定ではない。文書採用・索引更新は本計画工程では変更しない。
</deferred>

*Phase: 06-r-6d12270f-wordfreq-2026*
*Context gathered: 2026-12-03 via PRD Express Path*
