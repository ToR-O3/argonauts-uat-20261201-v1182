# Phase 05: wordfreq --exclude FILE - Context

**Gathered:** 2026-12-02
**Status:** Ready for planning
**Source:** PRD Express Path (.planning/argonauts/r-f410a419-prd.md)

<domain>
## Phase Boundary

wordfreqに任意の除外通常ファイルを指定する `--exclude FILE` を追加する。REQ-03=FR-101、REQ-04=FR-102、REQ-05=FR-103。確定済みの仕様と設計を実行可能な計画へ落とす。この工程は `.planning` 内の計画作成だけとし、コード・試験・READMEの変更、実装実行、公開は行わない。
</domain>

<decisions>
## Implementation Decisions

### 除外ファイルと照合
- D-01: REQ-03 / FR-101 / RULE-101。UTF-8厳密復号、先頭BOMを1つだけ除去する。LFだけで行分割しCRLFも同じ結果とする。単独CR・U+2028・U+0085は行内では分割しない。
- D-02: 各行にUnicodeのstr.strip()を適用し、空行と先頭#の行を無視する。残る行全体を1項目とし、分割・インラインコメント除去・正規表現解釈・警告を追加しない。途中BOMは保持する。don't、e-mail、two words、apple # memoを展開しない。
- D-03: 既存iter_tokensのUnicode \\w+抽出を変更しない。入力語と除外項目はtokenizerが所有する同じcasefold処理だけで正規化し、完全一致で除外する。lowerへの変更、NFC/NFD変換、部分一致を追加しない。重複項目は結果に影響しない。StraßeとSTRASSEは一致、NFC caféとNFD caféは一致しない。
- D-04: 除外後に計数と上位選択を行う。--top既定10・1以上、件数降順・同数は正規化語昇順、既存text/json形式を維持する。a a a b b c dからaを除き--top 2はb=2、c=1。全除外はtextが空、jsonが[]と末尾改行、終了0。空・コメントだけの除外は指定なしと同じ結果。

### CLI・取得・失敗
- D-05: --excludeは任意単一値。省略時の既存抽出・件数・順序・出力・終了を維持する。重複時は最後のFILEだけ使用し前のパスは検査も読込も併合もしない。
- D-06: FILE不足、--exclude=、--exclude ""は引数エラー2・stderr案内・stdoutなし、取得なし。-は通常ファイル名でstdinではない。ハイフン開始名は--exclude=-x.txtで指定可能。
- D-07: 引数解析、既存--topと空FILE妥当性確認、除外取得、入力取得の順。通常ファイルと通常ファイルへのsymlinkだけを許可し、FIFO・デバイス等は開いて待機・内容読取せず拒否する。
- D-08: REQ-03 / RULE-102。除外の不存在・非通常ファイル・権限不足・復号失敗は除外という役割・指定パス・原因をstderrへ示し終了2、stdout・tracebackなし。入力失敗は既存1を維持する。両方不存在・同一不存在パスも除外失敗2を先に示す。--top 0は除外不存在より優先。
- D-09: REQ-04 / FR-102。helpは用途、--exclude FILE、省略時除外なし・最後の指定優先に加えUTF-8、1行1項目、空行・コメント・前後空白・casefold完全一致を説明する。help表示に到達すればI/Oなしstdout案内・stderr空・終了0。--exclude missing.txt --helpは成功、--exclude --helpは先行FILE不足2・stdoutなし・I/Oなし。

### READMEと受入
- D-10: REQ-05 / FR-103。READMEの使い方に入力apple apple pear、除外APPLE、--excludeと--topのコマンド、pearが1件の再現例を載せる。UTF-8・1行1項目・空行コメント・Unicode前後空白・LF/CRLFだけの境界・BOM1つ・casefold完全一致・NFC/NFD変換なし・行非分割を説明する。
- D-11: READMEは省略・重複・除外後top・全除外時両出力・通常ファイル限定・特殊名-とハイフン開始名・空FILE・help不足優先・除外失敗2と入力失敗1の差も説明する。helpと矛盾させない。
- D-12: SM-101/102。取得、行解釈、集合除外の単体試験と実CLIの両形式・順序・失敗・help・README現物確認を計画する。除外なしの既存試験と親FR-1〜FR-4を退行なく維持する。文書検査と新機能合格を混同しない。

### 設計境界
- D-13: 親AD-1〜AD-4とfeature AD-101〜AD-106を拘束条件とする。CLIのみが合成・引数・stdout/stderr・終了を所有し、sources/tokenizer/aggregator/formattersの葉は相互importもCLI依存もしない。純粋段にI/Oを追加しない。
- D-14: sources.ExclusionFileSource(path: str).read_text() -> strを追加する。改行非変換、厳密UTF-8、先頭BOM1つ除去、OSError/UnicodeDecodeError/非通常拒否をInputErrorへ変換する。既存FileSourceを変更しない。
- D-15: tokenizer.iter_exclusion_words(text: str) -> frozenset[str]を追加する。aggregator.count_words(tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()) -> Counter[str]とし既存1引数互換を維持する。aggregatorは再正規化しない。top_words・formatters契約を維持、渡された集合・Counter・リストを非破壊としプロセス共有キャッシュを設けない。
- D-16: 新規実行依存・DB・API・サーバー・認証・設定保存を追加しない。既存標準ライブラリ構成を継続し対応Python/OSや性能上限を創作しない。

### Claude's Discretion
- 通常ファイル確認とオープンの具体的手段・競合対策、補助関数名、原因が分かる診断の正確な文言、試験fixture配置。確定外部動作と接続APIを変えない範囲で選ぶ。
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### 要求・確定外部動作
- `.planning/argonauts/r-f410a419-prd.md` — PRD・確定仕様・設計の集約入力。初期PRDのReview handoffは後続の確定仕様・設計で解消済み。
- `_bmad-output/initiative-r-f410a419/prd/prd-r-f410a419.md` — FR-101〜FR-103、RULE-101/102、SM-101/102。
- `openspec/changes/r-f410a419/specs/word-exclusion/spec.md` — 行解釈・Unicode・引数・失敗・案内の正本。
- `.planning/ROADMAP.md` — Phase 5のREQ-03〜REQ-05とPhase 4への依存。
- `.planning/REQUIREMENTS.md` — 要求ID対応。

### 設計
- `_bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md` — AD-101〜AD-106と追加API。
- `_bmad-output/product/architecture-product/architecture-product.md` — 親AD-1〜AD-4。
- `_bmad-output/product/prd/prd-product.md` — 親FR-1〜FR-4、RULE-1〜RULE-3。
</canonical_refs>

<specifics>
## Specific Ideas
- text: `2\tb\n1\tc\n`、json: `[{"word": "b", "count": 2}, {"word": "c", "count": 1}]` と末尾改行（a a b b cからa除外、--top 2）。
- 不在・権限・復号・FIFO/デバイス・symlink・BOM途中・Unicode空白と非LF境界をそれぞれ可観測な検証へ割り当てる。
</specifics>

<deferred>
## Deferred Ideas
- 複数除外ファイル併合、正規表現、GUI、外部連携、語抽出変更、ストリーミング化、配布・運用・対応環境の新規方針は対象外。
- この工程では計画まで。コード・試験・README実装と機能合格判定は後続工程。
</deferred>
