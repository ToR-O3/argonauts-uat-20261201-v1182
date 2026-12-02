# Phase 04: wordfreq 版表示 - Context

**Gathered:** 2026-12-02
**Status:** Ready for planning
**Source:** PRD Express Path (.planning/argonauts/r-99801ac1-prd.md)

<domain>
## Phase Boundary

wordfreq に `--version` を追加し、入力なしで版を確認でき、ヘルプから用途を知れるようにする。REQ-01、REQ-02を対象とし、採用済みPRD・OpenSpec・feature spineを計画へ翻訳する。この工程は `.planning` の文書だけを変更し、実装・試験追加・公開へ進まない。
</domain>

<decisions>
## Implementation Decisions

### 利用者・公開動作（UJ-101、FR-101、FR-102、RULE-101、RULE-102）
- D-01: 受入試験の実施者が `--help` から版確認を知り、`--version` 単独で、入力ファイルなしに版を確認できる。
- D-02: 成功時はUTF-8の `wordfreq` + 半角空白1個 + 版 + LF（0x0Aのみ）の1行をstdoutへ出す。現在の版なら厳密に `b'wordfreq 0.1.0\n'`、stderr空、終了0。OSによらずCRを含めない。
- D-03: 最初の単独 `--` より前の完全一致トークン `--version` だけが有効。重複しても1回。`--version=xyz`、`--ver`、`-V` は単独では既存引数エラー・終了2。有効トークン併用なら有効指定を優先。`-- --version` はファイル名として扱う。
- D-04: 有効指定は順序によらず `--help`・`-h`、通常オプション、不正値・欠落値・未知オプション、入力の有無・過剰より優先する。成功時は版だけを出す。入力読取・集計・help・引数エラーを発生させない。存在しない/読取不可パス・ディレクトリ・FIFOでも入力を開かず待機しない。
- D-05: 有効な版指定なしの `--help`・`-h` は入力不要、stdoutに従来案内と `--version` および版表示して終了する旨を含め、stderr空、終了0。説明の言語・完全一致文言は拘束しない。help構築や通常集計で版取得しない。

### 版取得・失敗・出力所有（AD-101〜AD-103）
- D-06: ソース版は実行モジュール位置で固定したプロジェクト直下の `pyproject.toml` の `[project].version` の未正規化文字列。`[project].name` は `wordfreq`。cwd、別の同名配布、固定値へ代替しない。欠落・空・型不正・dynamic指定・読取/解析失敗は取得失敗とする。
- D-07（2026-12-02、人の明示承認によるAD-102分類規則の限定改訂）: `wordfreq.versioning` が `resolve_version() -> str` と `VersionError` を所有し、標準入出力・終了・入力ファイル・永続キャッシュに触れない。ソースビルド由来egg-infoと通常wheelの所有候補を区別する。ソース隣接のegg-infoが存在してもソースはD-06のTOML未正規化版を使い、TOMLの欠落・不正・dynamic等をegg-infoで隠さない。通常wheelは配布メタデータの正規化済み版を使い、配布候補の `locate_file('wordfreq/__init__.py')` と実行ファイルの解決済み実パスの一致、および当該候補のファイル一覧の実行ファイル所有を検証する。真のwheelの列挙/照合失敗、一覧欠落、所有情報破損、複数の異なる所有者、版取得失敗では従来どおりfail-closedとし、ソースへ切り替えない。いずれの経路でも非空・単一行・制御文字なしの版を返す。改訂はWR-01修正の分類規則だけに限定し、公開契約・依存・配布形式・保証範囲は変更しない。
- D-08: 取得失敗はstdout空・stderrに取得失敗の診断1行・終了1。推測版・空版・tracebackを出さない。ソース欠陥を別配布で隠さない。
- D-09: CLIがUTF-8バイト列の出力とflush完了を所有する。書込み/flush失敗は終了1。パイプ切断はstderr空、その他は書込み可能なstderrに出力失敗診断1行。部分出力の巻戻し不要。終了時再flush由来の追加診断・traceback・終了コード上書きを防ぐ。既存集計の出力方式は変えない。

### 回帰・検証・非対象（SM-101、SM-102、AD-104、親AD-1〜AD-4）
- D-10: 有効指定なしの入力・語抽出・集計・上位選択・text/JSON・エラー動作を維持し、既存 `--top` / `--format` の一意な省略形（`--to` / `--fo` 等）を維持する。新設版オプションの省略形だけを拒否する。CLIだけが合成し版を段間データへ混ぜない。
- D-11: 公開CLIは既存 `tests/test_cli.py` のsubprocess方式でstdout/stderr/終了コードを別々に観測する。版とLFはbytes比較。ソース隔離・通常wheel・別cwd・同名別配布・正規化される版・欠落/不正/dynamicを網羅する。優先は両順序・終端・未対応表記・既存省略形を網羅する。入力取得の呼出禁止とtimeout付きFIFO、権限/stream障害注入、実プロセスのパイプ切断も含める。
- D-12: WindowsのLFは実機結果または改行変換を再現するstream試験とし証拠種別を記録する。POSIX実行だけをWindows実測と呼ばない。追加全要求試験と既存試験すべての合格が実装完了条件であり、文書検査を機能合格としない。
- D-13: 既存setuptools通常wheelと `python -m wordfreq` を維持する。実行依存を追加せず標準ライブラリ `tomllib` と `importlib.metadata` を使う。現在のPython環境への適合であり新たなサポート範囲を宣言しない。版0.1.0、ビルド設定、公開配布の仕組み、既存FR-1〜FR-4、GUI・サービス・DB・認証・外部API・キャッシュは変更しない。

### Claude's Discretion
- 採用済みAD-101〜AD-104の境界内で、先行走査/parser拡張の具体手段、診断の完全一致文言、終了時再flush防止の資源処理、試験配置・fixture・小さな内部helperを選ぶ。公開契約や所有分類を変更する裁量はない。
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### 要求・仕様・設計
- `.planning/argonauts/r-99801ac1-prd.md` — このコンテキストの元PRD、仕様、設計の統合入力。
- `.planning/REQUIREMENTS.md` — REQ-01、REQ-02の割当。
- `.planning/ROADMAP.md` — Phase 04の目標・依存。
- `_bmad-output/initiative-r-99801ac1/prd/prd-r-99801ac1.md` — UJ-101、FR-101〜102、RULE-101〜102、SM-101〜102。
- `openspec/changes/r-99801ac1/specs/cli-version/spec.md` — 公開動作・失敗・境界・回帰の全シナリオ。
- `_bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md` — AD-101〜104、版取得とCLIの所有。
- `_bmad-output/product/architecture-product/architecture-product.md` — 親AD-1〜4。
- `_bmad-output/product/prd/prd-product.md` — 継承する製品要求。

### 既存実装・試験の読取り元
- `pyproject.toml` — パッケージ版とbuild設定。
- `wordfreq/__main__.py` — CLI、parser、既存合成と終了。
- `wordfreq/__init__.py` — 実行対象の所有照合基準。
- `tests/test_cli.py` — 公開CLI回帰方式。
</canonical_refs>

<specifics>
## Specific Ideas

`--help --version` / `--version --help` / `-h --version` / `--version -h`、不正 `--top abc` / `--top 0` / `--format xml` の両順序、欠落値・未知引数、`a b --version` / `--version a b` を対象とする。`--version -- --help` は版表示、`-- --version` はファイル集計。ソース版の非正規化とwheel版の正規化済み表記を区別する。
</specifics>

<deferred>
## Deferred Ideas

Python/OSの新しいサポート表、ツール版固定、CI設置、zip等追加配布形式、公開・配布方式変更、GUI・サービス・インフラ新設は対象外。今回必要な通常wheelとソース実行、追加全要求試験を先送りしない。診断文言や資源処理の具体化は実装へ委ねるが公開結果は拘束済み。
</deferred>

---
*Phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml*
*Context gathered: 2026-12-02 via PRD Express Path*
