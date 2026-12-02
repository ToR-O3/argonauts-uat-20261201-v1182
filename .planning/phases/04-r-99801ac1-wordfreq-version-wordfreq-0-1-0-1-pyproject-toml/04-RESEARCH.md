# Phase 04: wordfreq --version - Research

**Researched:** 2026-12-02（JST） [VERIFIED: terminal `date -Iseconds`]
**Domain:** ローカルPython CLI、配布所有照合、バイト出力と終了処理
**Confidence:** MEDIUM（公式資料＋現環境の限定プローブ。通常wheelの機能実行は未検証）

<user_constraints>
## User Constraints (from CONTEXT.md)

以下は CONTEXT.md:14-36,67-70 の逐語引用。引用内は要求であり、実装済み・試験済みの主張ではない。[VERIFIED: .planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-CONTEXT.md:14-36,67-70]

<!-- DATA_7b3c058c_START -->
## Implementation Decisions

### 利用者・公開動作（UJ-101、FR-101、FR-102、RULE-101、RULE-102）
- D-01: 受入試験の実施者が `--help` から版確認を知り、`--version` 単独で、入力ファイルなしに版を確認できる。
- D-02: 成功時はUTF-8の `wordfreq` + 半角空白1個 + 版 + LF（0x0Aのみ）の1行をstdoutへ出す。現在の版なら厳密に `b'wordfreq 0.1.0\n'`、stderr空、終了0。OSによらずCRを含めない。
- D-03: 最初の単独 `--` より前の完全一致トークン `--version` だけが有効。重複しても1回。`--version=xyz`、`--ver`、`-V` は単独では既存引数エラー・終了2。有効トークン併用なら有効指定を優先。`-- --version` はファイル名として扱う。
- D-04: 有効指定は順序によらず `--help`・`-h`、通常オプション、不正値・欠落値・未知オプション、入力の有無・過剰より優先する。成功時は版だけを出す。入力読取・集計・help・引数エラーを発生させない。存在しない/読取不可パス・ディレクトリ・FIFOでも入力を開かず待機しない。
- D-05: 有効な版指定なしの `--help`・`-h` は入力不要、stdoutに従来案内と `--version` および版表示して終了する旨を含め、stderr空、終了0。説明の言語・完全一致文言は拘束しない。help構築や通常集計で版取得しない。

### 版取得・失敗・出力所有（AD-101〜AD-103）
- D-06: ソース版は実行モジュール位置で固定したプロジェクト直下の `pyproject.toml` の `[project].version` の未正規化文字列。`[project].name` は `wordfreq`。cwd、別の同名配布、固定値へ代替しない。欠落・空・型不正・dynamic指定・読取/解析失敗は取得失敗とする。
- D-07: `wordfreq.versioning` が `resolve_version() -> str` と `VersionError` を所有し、標準入出力・終了・入力ファイル・永続キャッシュに触れない。通常wheelは配布メタデータの正規化済み版を使う。配布候補の `locate_file('wordfreq/__init__.py')` と実行ファイルの解決済み実パスの一致で通常導入を先に分類し、当該候補のファイル一覧にも実行ファイルの所有を検証する。一致候補なしの場合だけソース経路とする。列挙/照合失敗、一覧欠落、所有情報破損、複数の異なる所有者、版取得失敗ではエラーとしソースへ切り替えない。いずれの経路でも非空・単一行・制御文字なしの版を返す。
- D-08: 取得失敗はstdout空・stderrに取得失敗の診断1行・終了1。推測版・空版・tracebackを出さない。ソース欠陥を別配布で隠さない。
- D-09: CLIがUTF-8バイト列の出力とflush完了を所有する。書込み/flush失敗は終了1。パイプ切断はstderr空、その他は書込み可能なstderrに出力失敗診断1行。部分出力の巻戻し不要。終了時再flush由来の追加診断・traceback・終了コード上書きを防ぐ。既存集計の出力方式は変えない。

### 回帰・検証・非対象（SM-101、SM-102、AD-104、親AD-1〜AD-4）
- D-10: 有効指定なしの入力・語抽出・集計・上位選択・text/JSON・エラー動作を維持し、既存 `--top` / `--format` の一意な省略形（`--to` / `--fo` 等）を維持する。新設版オプションの省略形だけを拒否する。CLIだけが合成し版を段間データへ混ぜない。
- D-11: 公開CLIは既存 `tests/test_cli.py` のsubprocess方式でstdout/stderr/終了コードを別々に観測する。版とLFはbytes比較。ソース隔離・通常wheel・別cwd・同名別配布・正規化される版・欠落/不正/dynamicを網羅する。優先は両順序・終端・未対応表記・既存省略形を網羅する。入力取得の呼出禁止とtimeout付きFIFO、権限/stream障害注入、実プロセスのパイプ切断も含める。
- D-12: WindowsのLFは実機結果または改行変換を再現するstream試験とし証拠種別を記録する。POSIX実行だけをWindows実測と呼ばない。追加全要求試験と既存試験すべての合格が実装完了条件であり、文書検査を機能合格としない。
- D-13: 既存setuptools通常wheelと `python -m wordfreq` を維持する。実行依存を追加せず標準ライブラリ `tomllib` と `importlib.metadata` を使う。現在のPython環境への適合であり新たなサポート範囲を宣言しない。版0.1.0、ビルド設定、公開配布の仕組み、既存FR-1〜FR-4、GUI・サービス・DB・認証・外部API・キャッシュは変更しない。

### Claude's Discretion
- 採用済みAD-101〜AD-104の境界内で、先行走査/parser拡張の具体手段、診断の完全一致文言、終了時再flush防止の資源処理、試験配置・fixture・小さな内部helperを選ぶ。公開契約や所有分類を変更する裁量はない。
<!-- DATA_7b3c058c_END -->

<!-- DATA_434a82d1_START -->
## Deferred Ideas

Python/OSの新しいサポート表、ツール版固定、CI設置、zip等追加配布形式、公開・配布方式変更、GUI・サービス・インフラ新設は対象外。今回必要な通常wheelとソース実行、追加全要求試験を先送りしない。診断文言や資源処理の具体化は実装へ委ねるが公開結果は拘束済み。
<!-- DATA_434a82d1_END -->
</user_constraints>

<phase_requirements>
## Phase Requirements

<!-- DATA_197caf01_START -->
要求割当の原文は「**REQ-01**: r-99801ac1/FR-101（_bmad-output/initiative-r-99801ac1/prd/prd-r-99801ac1.md）」「**REQ-02**: r-99801ac1/FR-102（_bmad-output/initiative-r-99801ac1/prd/prd-r-99801ac1.md）」である。[VERIFIED: .planning/REQUIREMENTS.md:5-6]
PRDの原文は「受入試験の実施者は `--version` を指定してwordfreqの版を確認できる。」「受入試験の実施者は `--help` で版表示の選択肢とその用途を確認できる。」である。[VERIFIED: _bmad-output/initiative-r-99801ac1/prd/prd-r-99801ac1.md:55-56]
<!-- DATA_197caf01_END -->

| ID | Description | Research Support |
|---|---|---|
| REQ-01 | FR-101 版確認 | 先行argv分岐、ソース/配布所有分類、非正規化/正規化の分離、取得・出力・shutdown障害、bytes試験を下記に記す。上記要求とD-02〜04,D-06〜13に対応。 |
| REQ-02 | FR-102 ヘルプ案内 | resolver非呼出しのhelp構築、長短help、旧案内と省略形維持の試験を下記に記す。上記要求とD-01,D-05,D-10〜13に対応。 |
</phase_requirements>

## Summary

この変更の主な難所は表示文字列ではなく、通常解析より前の分岐、実行対象の配布所有判定、出力後の終了処理である。採用済み設計の責務境界をそのまま使う。resolverは値か専用例外だけを返し、CLIはargv・標準ストリーム・終了を所有する。既存集計段の変更は不要とする設計である。[VERIFIED: 上記D-04,D-07,D-09,D-10]

stock argparse の version actionだけでは足りない。実プローブでhelp先行時はhelpが出て、不正整数先行時は引数エラーになり、短縮版指定も通った。さらに書込み障害をcatchして終了するだけでは、終了時flushで終了状態が変わった。いずれも採用済み契約に反する反例として再現した。既存CLI試験は21件、全既存試験は43件が合格したが、新機能の合格ではない。[VERIFIED: terminal `.planning/research-04-environment.py`, `.planning/research-04-stdlib-probe.py` 実行]

**Primary recommendation:** 既存parserの前に完全一致走査を置き、版取得を独立境界へ分け、版経路だけをbinary write＋明示flush＋失敗後の安全なshutdownにする。ソース成功と通常wheel成功を別々に証明し、wheel用ビルド環境の不足を機能完了前に解消する。[VERIFIED: 上記D-03〜13]

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|---|---|---|---|
| 優先判定・help・引数エラー | ローカルCLI | argparse | resolverや集計段へ引数を漏らさない。D-03〜05,D-10。 |
| 実行対象所有分類・版取得 | ローカルresolver | 読取り専用TOML/配布メタデータ | cwd・同名別配布から値を混入させない。D-06〜08。 |
| UTF-8/LF・診断・flush・終了 | ローカルCLI | OSの標準ストリーム | resolverにprint/exitを置かない。D-09。 |
| 語抽出・集計・整形 | 既存ローカル各段 | CLIによる合成 | 版を段間データに含めない。D-10。 |
| 公開結果の観測 | subprocess試験 | resolver/stream境界試験 | bytes・stderr・終了を独立観測。D-11〜12。 |

この表は上記逐語引用の責務を研究用に対応付けたものであり、Web/SSR/API/DB階層の追加ではない。[VERIFIED: 上記D-07,D-09,D-10,D-13]

## Project Constraints (from HERMES.md)

- プロジェクト直下のHERMES.mdと.hermes/HERMES.mdはread_fileで不在を確認した。プロジェクト固有指示を創作しない。.hermes/skillsと.agents/skillsも不在。agent-skillsのself-load結果は空で、設定の割当も空である。[VERIFIED: read_file各対象のnot_found; .planning/config.json:65「"agent_skills": {}」]
- <!-- DATA_c3d0b713_START --> 設定は「"commit_docs": true」「"branching_strategy": "none"」「"nyquist_validation": true」「"security_enforcement": true」「"security_asvs_level": 1」「"security_block_on": "high"」。文書commitは許可されるがブランチ変更を行わない。[VERIFIED: .planning/config.json:3,14,25,50-52] <!-- DATA_c3d0b713_END -->
- 親設計から合成・段間データの単一所有、CLIの入出力/終了の単一所有、文書と動作合格の区別を継承する。具体的拘束は上記D-07,D-09,D-10,D-12へ反映済み。[VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:35-75]
- 今回は研究文書と研究用scratchだけを変更する。実装、試験追加、PLAN作成、公開、kanban終了は行わない。[VERIFIED: ユーザーの本タスク指示]

## Standard Stack

### Core

<!-- DATA_a778c71c_START -->
現物の定義は以下の通りで、変更しない。
```toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "wordfreq"
version = "0.1.0"
dependencies = []

[project.optional-dependencies]
dev = ["pytest"]

[tool.setuptools]
packages = ["wordfreq"]
```
[VERIFIED: pyproject.toml:1-14]
<!-- DATA_a778c71c_END -->

| Library / tool | Verified version | Purpose | 使用判断 |
|---|---|---|---|
| CPython | 3.14.9（実行環境） | CLIと標準ライブラリ | 実プローブで使用。新しいサポート表は作らない。[VERIFIED: terminal environment probe] |
| argparse | 上記CPython同梱 | 既存引数・help | 既存経路を維持し版優先だけ先行走査へ。[CITED: https://docs.python.org/3.14/library/argparse.html] |
| tomllib | 上記CPython同梱 | ソース定義の読取り | binary loadを使いTOML型を検証する。[CITED: https://docs.python.org/3.14/library/tomllib.html] |
| importlib.metadata | 上記CPython同梱 | 配布列挙、所有一覧、版 | 名前だけのversion検索で済ませない。[CITED: https://docs.python.org/3.14/library/importlib.metadata.html] |
| pathlib / sys / io / os | 上記CPython同梱 | 実パス・バイト出力・資源処理 | CLIの版分岐に限定。binary出力とflushは公式API。[CITED: https://docs.python.org/3.14/library/sys.html#sys.stdout] |

### Supporting

| Tool | Verified version | Purpose | Availability |
|---|---|---|---|
| pytest（既存dev依存） | 9.2.0 | 既存/追加試験 | 実行可。最新版推奨や固定ではない。[VERIFIED: terminal `python3 -m pytest --version`] |
| uv（既存ツール） | 0.12.5 | pipなしのビルド/導入経路 | `uv build --help`と`uv pip install --help`実行済み。通常wheelのビルド成功は未検証。[VERIFIED: terminal uv出力] |
| setuptools（既存build依存） | 未導入。PyPI上84.2.1、2026-10-20公開 | 採用済みbuild backend | PyPI JSONで版・Source URL・公開時刻を確認。SUS gateのため導入しなかった。[VERIFIED: terminal PyPI JSON probe / legitimacy seam] |
| build / wheel | 現環境で未導入 | 任意の追加frontend等 | 新規インストールを推奨しない。uvで既存build設定を使う経路を検証対象にする。[VERIFIED: terminal module/distribution probe] |

### Alternatives Considered

| Instead of | Could use | 判断 |
|---|---|---|
| 先行完全一致走査 | argparse version action | 基本CLIでは簡潔だがhelp/不正値の優先と省略形契約に不適合。stock動作で反証済み。[VERIFIED: terminal stdlib probe] |
| 個別の版省略抑制 | parser全体のallow_abbrev=False | 既存の一意な省略形も失うため採用しない。[CITED: https://docs.python.org/3.14/library/argparse.html#allow-abbrev] |
| 実行位置＋所有照合 | cwd探索/単一のmetadata.version検索 | D-06,D-07で禁止。別の同名配布を選ぶ契約違反になる。[VERIFIED: 上記D-06,D-07] |
| 標準ライブラリ | Click、backport、版正規化の実行依存追加 | 新規依存は不要かつ範囲外。これらの導入提案はしない。[VERIFIED: 上記D-13] |

**Installation:** 実行依存の追加なし。現在のpytestを使用する。通常wheel試験用に既存setuptoolsを隔離導入する場合も、下記human-verify gateを先に通す。ローカル製品と同名の外部パッケージをregistryから取得してはならない。[VERIFIED: 上記D-07,D-13; Package Legitimacy Audit]

## Package Legitimacy Audit

新規runtime依存はない。既存build依存の準備が必要なためsetuptoolsだけを正しいecosystemで調べた。`query package-legitimacy check --ecosystem pypi setuptools` はSUS、理由はunknown-downloadsだった。これは悪性判定を証明するものではないが、規定に従いインストールを実行しない。[VERIFIED: terminal legitimacy seam]

| Package | Registry / release | Downloads | Source Repo | Verdict | Disposition |
|---|---|---|---|---|---|
| setuptools [WARNING: flagged as suspicious — verify before using.] | PyPI、84.2.1、2026-10-20T19:01:35.678013Z | 不明 | https://github.com/pypa/setuptools | SUS（unknown-downloads） | 既存build依存。導入前にplannerがcheckpoint:human-verifyを置く。|

公式setuptools資料が同パッケージをbuild backendとして案内し、PyPI JSONのSourceも上記URLだった。存在だけでOKへ昇格しない。パッケージ全体の年齢・ダウンロード数は測定しておらず推定しない。SLOPにより除外したパッケージはない。[CITED: https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html] [VERIFIED: terminal PyPI JSON probe / legitimacy seam]

## Architecture Patterns

### System Architecture Diagram

```text
利用者argv
  -> 最初の終端まで完全一致走査
      ├─有効版指定なし -> 既存parser -> help / 引数エラー
      │                              └-> 入力取得 -> 語抽出 -> 集計/上位選択 -> 既存整形/出力
      └─有効版指定あり -> 実行パッケージの実パスを固定
                          -> 同名配布候補を列挙・locate照合
                              ├─列挙/照合失敗 -> 取得失敗
                              ├─一致あり -> 当該配布の一覧所有検証 -> メタデータ版
                              └─一致なし -> 実行位置の固定TOML -> 未正規化版
                          -> 非空・単一行・制御文字なしを検証
                          -> UTF-8 bytes / LF -> write -> flush -> 成功終了
                          -> 失敗なら種別別診断 / shutdownの再flush抑止 -> 失敗終了
```

これは採用済みD-03〜10のデータフローである。依存はローカルの定義ファイル・配布メタデータ・標準ストリームのみ。版経路から入力本文への矢印はない。[VERIFIED: 上記D-03〜10,D-13]

### Component Responsibilities / 推奨配置

<!-- DATA_24634278_START -->
現在の合成点は「def build_parser() -> argparse.ArgumentParser:」「def main(argv: list[str] | None = None) -> None:」。既存parser定義は「parser.add_argument("filename")」「parser.add_argument("--top", type=int, default=10)」「parser.add_argument("--format", choices=["text", "json"], default="text")」。既存通常出力は「sys.stdout.write(output)」「sys.exit(0)」。これらの通常経路を維持する。[VERIFIED: wordfreq/__main__.py:11-32]
所有照合対象の初期化ファイルの現内容は「"""Standalone word frequency components."""」のみ。[VERIFIED: wordfreq/__init__.py:1]
新境界の採用済み識別子は「`wordfreq.versioning` が `resolve_version() -> str` と `VersionError` を所有」。新モジュールの配置名はこの契約に由来する。[VERIFIED: 04-CONTEXT.md:25（上記User Constraintsの同一ファイル）]
<!-- DATA_24634278_END -->

| Component | 所有するもの | 所有しないもの |
|---|---|---|
| 既存CLI | argv確定、走査、parser/help、resolver合成、bytes出力、診断、終了 | 版の出所判断の重複実装 |
| 提案するversioningモジュール | 配布候補列挙/照合、静的ソース定義、値検証、専用例外 | stdout/stderr、exit、入力本文、永続キャッシュ |
| 既存sources/tokenizer/aggregator/formatters | 従来の集計pipeline | resolver呼出し、版データ |
| 公開CLI試験 | 実プロセスbytes、終了状態、隔離ソース/通常wheel | モックだけで配布成功と判定すること |
| resolver/stream境界試験 | 破損一覧・複数所有者・権限/flush失敗の注入 | 公開CLI試験の代用 |

責務はD-07,D-09〜11に基づく。新テストのファイル名は下記Wave 0の提案であり、現存を意味しない。[VERIFIED: 上記D-07,D-09〜11]

### Pattern 1: argvの完全一致走査とparserを分離

`argv is None` の場合だけsys.argvのコマンド引数を採り、それ以外は渡されたリストを使う。空リストをorでsys.argvへ戻さない。最初の単独終端まで見て完全一致した版指定があれば、parser構築/parse前に分岐する。他のトークンを「値だから除外」と解釈しない。重複でも分岐は一度だけ。これが不正値・欠落値・help両順序に対する優先を保証する設計である。[VERIFIED: 上記D-03〜05; _bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md:45]

helpの説明は静的に持ち、版取得をdefault/version引数の式として評価しない。parserへ版フラグを登録する場合、その省略形だけを候補から除く小さなparser拡張を推奨する。全体の省略一致を無効化しない。現CPythonでは `_get_option_tuples(self, option_string)` が前方一致候補を返し、候補は4要素である。過去版の3要素を前提にしたunpackを持ち込まない。このメソッドはprivateなので公開互換API扱いせず、限定したoverrideと回帰試験で守る。[VERIFIED: terminal API signature probe; /home/Yuki/.hermes/tools/python-3.14.9+20261021-linux-x64/lib/python3.14/argparse.py:2480-2495「def _get_option_tuples(self, option_string):」「tup = action, option_string, sep, explicit_arg」] [CITED: https://docs.python.org/3.14/library/argparse.html#allow-abbrev]

### Pattern 2: 分類と所有検証を別段にする

同名候補は全て列挙し、実行対象の初期化ファイルをresolveした実パスに、候補locate_fileの実パスが一致するか調べる。列挙/resolve/照合例外を「候補なし」に変換しない。一致がない時だけ固定したソース定義へ進む。[VERIFIED: 上記D-06,D-07]

一致候補があれば通常導入として分類済みであり、次にその候補自身のfilesの各エントリを当該配布でlocateし、同じ実行ファイルを所有することを確認する。filesがNone/空、壊れた所有情報、版の欠落は失敗であり、近くにTOMLがあってもソース成功へ戻らない。無関係な候補のfilesでソース分類を決めない。[VERIFIED: 上記D-07] [CITED: https://docs.python.org/3.14/library/importlib.metadata.html#distribution-files]

locate_fileは「その場所に実ファイルがある/その配布が所有する」という証明ではない。syntheticなdist-infoでRECORDを作らないプローブでは、filesはNoneなのにlocate_fileはパスを返した。これはAPIの反例であり通常wheel導入成功の証拠ではない。既存pytestの実配布では一覧の初期化ファイルとlocate結果の一致を観測した。[VERIFIED: terminal `.planning/research-04-api-details.py`]

複数候補の検査を最初の成功で打ち切らず、異なる所有者が同じ実行ファイルを主張するケースを拒否する。同一メタデータの重複発見と異なるdist-infoを区別する内部識別方法は、解決済みメタデータの所在を根拠に設計し、オブジェクトidや同名/同版だけで同一所有者にしない。Distributionインスタンス同士の属性一致だけに等価性を期待しない。[VERIFIED: 上記D-07] [CITED: https://docs.python.org/3.14/library/importlib.metadata.html#entry-points]

### Pattern 3: ソースは文字列を保存し、wheelはメタデータを保存

ソース定義はモジュール位置から固定し、binary load後にprojectがtable、nameが契約の名前、versionが静的で非空のstrか検証する。dynamicのversion指定はversion値と共存していても拒否する。表/配列/型の破損、読取り/解析例外を専用の取得失敗へ変換する。str()変換やstrip()による修復、版の正規化やハードコードfallbackをしない。[VERIFIED: 上記D-06,D-07] [CITED: https://docs.python.org/3.14/library/tomllib.html]

ソースの未正規化例に対して、wheelメタデータの表記が変わること自体は正しい。正規化を再実装せず、ビルドが生成したメタデータをwheel側のoracleにする。両経路で返す版が単一行/制御文字なしであることは別に検証する。[VERIFIED: 上記D-06,D-07,D-11] [CITED: https://packaging.python.org/en/latest/specifications/version-specifiers/]

### Pattern 4: 終了までが版出力のトランザクション境界

版の完成行をUTF-8にencodeしてbinary bufferへ渡し、flushをtryの中で完了させる。textのwrite/printやlocale依存に戻さない。短いwriteやNone戻り値を「全書込み成功」と誤認しないよう出力helperの契約を明示する。実streamのbuffer属性がない/closedの場合も想定して、専用出力失敗へ落とす。[VERIFIED: 上記D-02,D-09] [CITED: https://docs.python.org/3.14/library/io.html] [CITED: https://docs.python.org/3.14/library/sys.html#sys.stdout]

BrokenPipeErrorは他のOSErrorより先に区別し、診断を出さず、失敗streamの終了時再flushを安全にする。公式signal資料のdevnull＋dup2は実fdのパイプには有効な基準で、実プローブも終了1・stderr空になった。一方、closed stream、filenoがない注入stream、stderr自身の失敗はこの処理の自動保証外。資源処理helperにその境界を閉じ込め、代替の安全な破棄/参照処理も検証対象にする。mainを直接呼ぶ試験でプロセス全体のfdを不用意に破壊しない。[CITED: https://docs.python.org/3.14/library/signal.html#note-on-sigpipe] [VERIFIED: terminal stdlib pipe probe; 上記D-09,D-11]

### Anti-Patterns to Avoid

- version actionだけ、parse_known_argsによる先行解釈、help構築時のresolver実行は採用しない。優先・入力不要・遅延取得の契約を先行走査で守る。[VERIFIED: 上記D-03〜05; terminal stock parser probe]
- filesのNoneを空反復へ変換してソースへfallbackしない。標準APIでは欠落状態だが、本製品の所有分類ではfail-closedが必要。[VERIFIED: 上記D-07] [CITED: https://docs.python.org/3.14/library/importlib.metadata.html#distribution-files]
- SIGPIPEをSIG_DFLへ変えて例外を避けない。公式資料もこの方法を警告しており、契約の終了状態を証明する代用ではない。[CITED: https://docs.python.org/3.14/library/signal.html#note-on-sigpipe]

## Don't Hand-Roll

| Problem | Don't build | Use instead | 根拠 |
|---|---|---|---|
| TOMLの読取り | 正規表現/行分割parser | tomllib.loadと意味検証 | TOML型とdecode errorを分離できる。[CITED: https://docs.python.org/3.14/library/tomllib.html] |
| 配布の検索 | sys.pathの自作走査/独自RECORD parser | importlib.metadataのdistributions/files/locate_file | その上に製品固有の実パス所有検証だけを追加。[CITED: https://docs.python.org/3.14/library/importlib.metadata.html] |
| 既存の引数解析 | CLI parser全体の再実装 | argparse＋限定した優先/省略抑制 | 既存の値検証・usageを保つ。[VERIFIED: wordfreq/__main__.py:11-23（上記逐語引用）] |
| wheel版の正規化 | 独自PEP 440正規化 | 既存backend生成メタデータ | ソース版に正規化を適用しない。[VERIFIED: 上記D-06,D-07] |
| subprocess timeout | sleep/pollの自作監視 | subprocess.run(..., timeout=...) | 既存試験の方式を拡張する。[VERIFIED: tests/test_cli.py:15-19「cwd=ROOT, capture_output=True, text=True, timeout=10,」] |

## Common Pitfalls

1. **actionの順序依存。** stock版actionの登録だけだと、help先行はhelp、不正top先行は終了2だった。通常解析より前に有効トークンを確定する。[VERIFIED: terminal stdlib probe]
2. **省略形の一括拒否。** 全体のallow_abbrev=Falseは版だけの拒否にならない。旧オプションの一意な全前方一致と、版の全不完全前方一致を別々に試験する。[CITED: https://docs.python.org/3.14/library/argparse.html#allow-abbrev] [VERIFIED: 上記D-10,D-11]
3. **sourceとwheelの境界の逆転。** TOMLが存在することを先に判定すると、壊れた通常導入をソースで隠し得る。locate一致による分類を先に行い、一覧で所有証明する。[VERIFIED: 上記D-07]
4. **CRLFを見逃すテスト。** 既存run_cliはtext=Trueなので版専用bytes観測が必要。CRLFを再現するTextIOWrapperではtext出力がCRLF、buffer出力がLFのみになった。これはWindows実機測定ではない。[VERIFIED: tests/test_cli.py:15-19「text=True」; terminal newline probe]
5. **flushをexit任せにする。** 失敗をtry内で検出できず、終了時に例外診断が出る。明示flushとshutdown処理を一組にする。実例は下記Code Examples。[CITED: https://docs.python.org/3.14/library/sys.html#sys.exit] [VERIFIED: terminal pipe probe]
6. **短い出力のパイプ試験の競合。** 実行後に親がread端を閉じるだけでは、子が先に全出力を済ませる余地がある。子開始前にread端を閉じたpipeをstdoutに渡す試験を使う。[VERIFIED: .planning/research-04-stdlib-probe.py の実行済みpipe実験]
7. **chmodだけで権限失敗を断言。** 権限試験は実環境の権限に影響されるため、PermissionError注入も用意する。FIFOは必ずtimeout付きで、FileSource境界の呼出禁止試験と併用する。[VERIFIED: 上記D-11]
8. **通常wheelをsource cwdから試す。** インストール先とは別cwdから実行し、PYTHONPATH等のソース優先を隔離する。版TOMLを含めない実wheel、無関係TOML、同名別配布、正規化版をそれぞれ確認する。[VERIFIED: 上記D-06,D-07,D-11]
9. **ビルド環境を暗黙にする。** このpython3にはpip/build/setuptools/wheelがなく、shellのpipは別Pythonに属した。コマンド名だけで対象環境への導入を主張しない。[VERIFIED: terminal environment probe; `pip --version`]

## Code Examples

以下は研究用API実験であり製品実装ではない。追加要求試験を実行した記録でもない。[VERIFIED: 本研究の実行範囲]

### バイト出力と改行変換の実証

<!-- DATA_a6320a37_START -->
```python
import io
raw = io.BytesIO()
stream = io.TextIOWrapper(raw, encoding="utf-8", newline="\r\n")
stream.buffer.write(b"wordfreq 0.1.0\n")
stream.buffer.flush()
assert raw.getvalue() == b"wordfreq 0.1.0\n"
```
<!-- DATA_a6320a37_END -->

標準io APIでこのパターンを実行した。同じwrapperにtext writeを行った対照群はCRLFになった。bytes期待値は上記D-02の逐語引用に基づく。[CITED: https://docs.python.org/3.14/library/io.html] [VERIFIED: terminal `.planning/research-04-environment.py`; 上記D-02]

### shutdownの再flush反例

<!-- DATA_ae480daa_START -->
```text
pipe-shutdown unsafe 120 b'Exception ignored while flushing sys.stdout:\nBrokenPipeError: [Errno 32] Broken pipe\n'
pipe-shutdown safe 1 b''
```
<!-- DATA_ae480daa_END -->

実際の閉じたread端のpipeへ子プロセスがbuffer.write/flushを行うプローブの出力。unsafeはcatch後にsys.exit(1)のみ、safeは公式例のdevnull＋dup2後にsys.exit(1)。これは実プロセスのPython挙動であり、まだ未実装のwordfreq版経路の成功ではない。[VERIFIED: terminal `.planning/research-04-stdlib-probe.py`; .planning/research-04-tmp/broken-pipe-probe.py] [CITED: https://docs.python.org/3.14/library/signal.html#note-on-sigpipe]

### TOMLから文字列表記を保持

<!-- DATA_a952fb61_START -->
```python
import tomllib
value = tomllib.loads('[project]\nversion="01.02.003"')["project"]["version"]
assert value == "01.02.003"
```
<!-- DATA_a952fb61_END -->

この非正規化例は研究用fixture値であり製品の版値ではない。tomllibの文字列保持を実プローブで確認した。製品ではこの後にname/static/type/出力安全性の検証が別途必要。[VERIFIED: terminal stdlib probe] [CITED: https://docs.python.org/3.14/library/tomllib.html]

## State of the Art

現環境の標準ライブラリで必要APIを確認しており、backportや新framework導入はしない。tomllibは3.11で追加されたが、これは本製品のサポート下限を承認する根拠ではない。参照したPython 3.14公式サイトの見出しは3.14.10、現実行は3.14.9であり、この差を隠さず重要な挙動は現物でも確認した。[CITED: https://docs.python.org/3.14/library/tomllib.html] [VERIFIED: terminal environment / stdlib probes]

## Assumptions Log

| # | Claim | Section | Risk if wrong |
|---|---|---|---|
| A1 | 導入gate解消後、既存setuptools backendをuvで隔離準備すれば通常wheel試験を構成できる見込み。実ビルドは未実行。[ASSUMED] | Environment / Validation | build環境調整が必要。ビルド成功までwheel要件を完了にしない。 |

その他の新しい互換性保証、規制義務、インフラ仮定は置いていない。A1は実行経路の未検証事項であり、採用済み製品決定へ昇格させない。[VERIFIED: 本研究の範囲 / 上記D-13]

## Open Questions — RESOLVED（計画上の解決経路）

以下のRESOLVEDは、既存04-01〜05-PLAN.mdへの処理経路の割当が確定した状態だけを示す。実装・機能試験・通常wheelの成功や人間承認の成立ではない。実行結果は未検証、承認原応答はpendingのまま保持し、A1を実証済みに変更しない。

- **製品判断を止める未決事項 — RESOLVED:** 今回の研究では見つからなかった。D-01〜D-13とcanonical仕様を変更せず04-01〜05へ割り当てた。既存契約を緩和する提案はしない。[VERIFIED: 上記User Constraintsとcanonical仕様の照合; 04-01-PLAN.md Multi-Source Coverage Audit]
- **実行前のhuman gate — RESOLVED（計画）:** 04-04-01で導入なしの監査根拠を提示し、04-04-02のcheckpoint:human-verify（gate=blocking-human）で明示的人間承認の原応答を要求する経路を採用。SUS（unknown-downloads）は維持し、04-05-01のpreconditionが承認原記録を照合する。拒否・保留・無応答はbackend解決/導入前に実行停止。研究/計画作成では承認要求を起動せず、人間判断を代行しない。**実際の承認: pending**。[VERIFIED: terminal legitimacy seam; 04-04-PLAN.md tasks 04-04-01/02; 04-05-PLAN.md task 04-05-01]
- **通常wheelの成立 — RESOLVED（計画）:** 04-04の承認後だけ04-05-01で既存setuptools backendをuv経由で隔離準備し、実wheel生成/ローカル導入/TOMLなし・別cwd実CLI/files所有照合を行う。04-05-02でbackend生成METADATAをoracleに正規化・破損・別配布と全suiteを検証する経路を採用。build不能はA1未成立のblockerとし、APIプローブやsynthetic dist-infoで代用しない。**実build/install・機能試験: 未実行、A1: ASSUMEDのまま**。[ASSUMED: A1] [VERIFIED: 上記D-11,D-12; 04-05-PLAN.md tasks 04-05-01/02]
- **Windows証拠 — RESOLVED（計画）:** 04-03-02でCRLF変換TextIOWrapperへ実CLI helperを通し、対照text writeのCRLF化と版bytesのLFのみを別々にassertする経路を採用。SUMMARYの証拠種別は「Windows改行変換stream再現（POSIX上）」、04-05-02でもその区別を維持し、native Windows実測とは呼ばない。**製品helperの試験: 未作成・未実行**。研究のAPI実験は製品合格の代用ではない。[VERIFIED: terminal newline probe; 上記D-12; 04-03-PLAN.md task 04-03-02]
- **資源破棄の詳細 — RESOLVED（計画）:** 04-03-01で_quiet_failed_stdoutへ資源処理を隔離し、実fdはdevnull+dup2を基準、closed/filenoなし/cleanup失敗/stderr障害は安全な破棄・参照差替えと障害注入で閉じる。04-03-02の競合のない実pipe子processで終了まで観測する経路を採用。親pytestのfdを破壊せず、診断・statusをD-09通り維持する。**具体処理と製品側試験: 未実装・未実行**。[VERIFIED: terminal pipe probe; 上記D-09,D-11; 04-03-PLAN.md tasks 04-03-01/02]

## Environment Availability

| Dependency | Required by | Available | Version / observation | Fallback |
|---|---|---|---|---|
| Python | 全要件 | yes | 3.14.9、sys.platform=linux | 現環境を使用 |
| pytest | 検証 | yes | 9.2.0 | 導入不要 |
| python3 -m pip | 環境準備 | no | No module named pip | uv、対象Pythonを明示 |
| shell pip | 参考 | yes、別環境 | pip 23.3.2、Python 3.12所属 | 対象3.14環境の代用にしない |
| build / setuptools / wheel | wheel検証 | no | moduleとdistribution双方で不在 | uv経由の既存backend準備。SUS導入gateあり |
| uv | build/install frontend | yes | 0.12.5、helpでwheel/target/python指定を確認 | 新規frontend導入不要 |
| Context7 MCP / ctx7 CLI | 資料取得 | このsessionでは利用できず | tool discoveryに該当なし、command -v失敗 | 公式docsのweb_search / web_extract |
| graphify | 関係調査 | disabled | statusがdisabledを返した | graph queryは実施せず現物read |
| Windows実機 | LF検証 | 今回未実施 | POSIX環境＋stream再現実験 | D-12で許可されたCRLF再現stream試験 |

表の環境値はterminalの実出力、docs providerはtool discoveryとcommandの実出力、graphは`graphify status`に基づく。[VERIFIED: terminal / tool discovery outputs 2026-12-02]

**不足・準備が必要:** 通常wheelのbuild backend。新runtime依存ではなく既存build依存の準備だが、SUS gateを無視しない。uv frontendの存在だけでビルド可能/導入成功と主張しない。[VERIFIED: terminal environment / legitimacy probes]

**実行場所の注意:** ビルドは隔離コピーを対象にし、生成されるegg-info/build/dist等をソースrootへ出さない。研究用プローブは.planning以下をscratchに使い、pytestのbytecodeとcacheprovider書込みを抑えた。[VERIFIED: .planning/research-04-environment.py, .planning/research-04-stdlib-probe.py の実行]

## Validation Architecture

### Test Framework

<!-- DATA_dd23e181_START -->
既存CLIヘルパーの原文は「[sys.executable, "-m", "wordfreq", *map(str, args)]」「cwd=ROOT, capture_output=True, text=True, timeout=10,」。既存公開試験はsubprocess方式であり、版試験ではbytes用経路を追加する。[VERIFIED: tests/test_cli.py:15-19]
<!-- DATA_dd23e181_END -->

| Property | Value |
|---|---|
| Framework | pytest 9.2.0（実環境） [VERIFIED: terminal pytest --version] |
| Config | 専用pytest configなし。既存pyprojectにpytest設定を追加する必要は現時点でない。[VERIFIED: read_file root一覧 / pyproject.toml:1-14] |
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider --basetemp=.planning/research-04-tmp/quick` |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider --basetemp=.planning/research-04-tmp/full` |
| Bounded execution | 研究時は各subprocessをtimeout=25で実行。CLI既存helperは上記引用のtimeoutを使用。 |
| Observed quick | 21 passed in 0.94s、プロセス全体1.229s、終了0、stderr空。 |
| Observed full | 43 passed in 0.97s、プロセス全体1.192s、終了0、stderr空。 |

quick/fullのコマンドは実行済みで、両方とも30秒未満だった。追加試験後の所要時間は未測定であり、wheel生成を毎ケース繰り返さず、隔離済み共通fixtureを再利用して再測定する。将来テスト名のコマンドは以下で明確に未実行と区別する。[VERIFIED: terminal environment probe] [ASSUMED: A1（wheel環境）]

### Phase Requirements → Test Map

以下の新テスト名/配置は**提案、Wave 0、未実行**。既存ファイルの存在だけで新要求をカバー済みにしない。各グループの根拠はD-02〜12とOpenSpec全シナリオである。[VERIFIED: 上記User Constraints; openspec/changes/r-99801ac1/specs/cli-version/spec.md:11-185]

| Req ID | Behavior | Test type | Automated command（提案） | File / coverage exists? |
|---|---|---|---|---|
| REQ-01 | 単独表示、UTF-8/LF、stdout/stderr/status | subprocess bytes | `python3 -m pytest tests/test_cli.py -k version -q` | fileは既存、新ケースは❌ Wave 0・未実行 |
| REQ-01 | help長短/通常/不正/欠落/未知/過剰の両順序、重複、終端、未対応表記 | parameterized subprocess | `python3 -m pytest tests/test_cli.py -k version -q` | ❌ Wave 0・未実行 |
| REQ-01 | 入力取得禁止、不存在/読取不可/ディレクトリ/FIFO、timeout | unit＋subprocess | `python3 -m pytest tests/test_cli.py -k 'version and (input or fifo)' -q` | ❌ Wave 0・未実行 |
| REQ-01 | ソース定義固定、別cwd、同名別配布、未正規化、name/type/dynamic/読取/解析異常 | resolver unit＋隔離source | `python3 -m pytest tests/test_versioning.py -q` | 提案新file、❌ Wave 0・未実行 |
| REQ-01 | locate一致後のfiles欠落/破損、列挙例外、複数異所有者、版欠落、制御文字 | resolver unit | `python3 -m pytest tests/test_versioning.py -q` | ❌ Wave 0・未実行 |
| REQ-01 | 実通常wheelの所有、TOMLなし、別cwd、同名別配布、正規化表記 | packaging integration＋subprocess | `python3 -m pytest tests/test_version_distribution.py -q` | 提案新file、❌ Wave 0・未実行、環境gateあり |
| REQ-01 | write/flush/closed/bufferなし/短いwrite、EPIPE、shutdown診断とstatus | stream injection＋実process | `python3 -m pytest tests/test_version_output.py -q` | 提案新file、❌ Wave 0・未実行 |
| REQ-01 | Windows改行変換を再現した実helperのbytes出力 | stream再現（証拠種別を記録） | `python3 -m pytest tests/test_version_output.py -k newline -q` | ❌ Wave 0・未実行。研究のAPI再現は合格代用でない |
| REQ-02 | help長短、旧案内＋版表示終了の説明、resolver呼出禁止 | subprocess＋unit | `python3 -m pytest tests/test_cli.py -k help -q` | fileは既存、新ケースは❌ Wave 0・未実行 |
| REQ-01 / REQ-02 | 通常集計のresolver非呼出、旧省略形、全既存回帰 | unit＋既存suite | 上記Full suite command | 既存43件は✅。追加の非呼出/省略形試験は❌ Wave 0 |

新ケースのコマンドは現時点で全ての対象試験が存在するわけではなく、選択0件も合格と扱わない。wheel群は準備後に30秒未満を目安に計測し、必要ならquick群と分離するが、全要求のgateからは除外しない。[VERIFIED: 上記D-11,D-12; testsディレクトリread]

### Sampling Rate

- **Per task commit:** 上記Quick run＋変更境界のunit群。追加群は作成後から適用。
- **Per wave merge:** 上記Full suite。wheel/stream障害群を含める。
- **Phase gate:** 全追加要求試験と既存suiteを合格させ、bytes・終了・配布所有・Windows証拠種別を記録してから機能完了とする。

この検証方針はD-11,D-12を満たすための推奨であり、現在追加試験が実行済みという意味ではない。[VERIFIED: 上記D-11,D-12]

### Wave 0 Gaps

- [ ] 既存CLI helperとは別にbytes subprocess helperと新公開動作ケース。
- [ ] 提案tests/test_versioning.py：resolver単体、ソース隔離、失敗注入、所有の重複/曖昧性。
- [ ] 提案tests/test_version_distribution.py：通常wheelを本当にbuild/installする隔離fixture。setuptools導入前checkpoint:human-verifyを含む。
- [ ] 提案tests/test_version_output.py：write/flush/closed/fdなし、実EPIPE、Windows改行変換再現。
- [ ] 複製ソース/異cwd/偽同名配布/壊れたメタデータの共有fixture。配置はconftest等の小さな境界に限る。
- [ ] 新試験追加後にquick/full時間と収集件数を再計測。

現存試験は研究開始時の6ファイルで、上記提案fileは未作成。pytest追加導入は不要。研究では新試験や製品ソースを変更していない。[VERIFIED: read_file tests一覧; terminal baseline outputs / git diff]

## Security Domain

<!-- DATA_c595822b_START -->
設定は「"security_enforcement": true」「"security_asvs_level": 1」「"security_block_on": "high"」。high以上の未解決事項があれば完了をblockする。[VERIFIED: .planning/config.json:50-52]
<!-- DATA_c595822b_END -->

### Applicable ASVS Categories

公式のstableはASVS 5.0.0、公開日は2025-05-30。ASVSは本来Webアプリ向けであり、ここではローカルCLIに適用可能な検証・出力・失敗制御だけを対応付ける。4.xの「V5 Input Validation」等を5.0の番号と混同しない。これはASVS認証の宣言ではない。[CITED: https://owasp.org/www-project-application-security-verification-standard/]

| ASVS 5.0 category | Applies | Standard control / 本phaseへの対応 |
|---|---|---|
| V1 Encoding and Sanitization | 部分適用 | 単一行出力と制御文字拒否はD-07で拘束。HTMLのescapeやXSS対策を追加する話ではない。[CITED: https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en] [VERIFIED: 上記D-07] |
| V2 Validation and Business Logic | yes | L1の2.1.1/2.2.1/2.2.2を参照。argv境界とTOML/metadata型、実パス所有のルールをresolver/CLIで強制。[CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x11-V2-Validation-and-Business-Logic.md] |
| V16 Security Logging and Error Handling | 部分適用 | generic診断・fail-closed・traceback抑止。該当16.5の制御はL2記載でありL1必須と偽らない。本phaseではD-08,D-09が独立に要求する。[CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md] [VERIFIED: 上記D-08,D-09] |
| 認証・session・認可 | 対象外 | 新しい認証主体/サービス境界を作らない。[VERIFIED: 上記D-13] |
| 暗号・ネットワーク・Web frontend・DB | 対象外 | 機能として導入しない。新規暗号やサーバー制御を計画へ混ぜない。[VERIFIED: 上記D-13] |

### Known Threat Patterns / STRIDE

| Pattern | STRIDE | Mitigation / verification |
|---|---|---|
| 別cwd/同名別配布による版偽装 | Spoofing / Tampering | 実パスanchor＋候補自身のfiles所有照合。複数異所有者/列挙失敗はfail-closed。D-06,D-07対応。 |
| metadata版にLF/CR/ESC等を含める出力注入 | Tampering | 非空str、単一行、制御文字なしをresolverで検証し、不正値を診断へそのまま埋め込まない。D-07,D-08対応。 |
| traceback/詳細例外の漏洩 | Information Disclosure | 取得/出力診断は固定の1行、stdoutへ混ぜずstderr失敗も制御。D-08,D-09対応。 |
| 版表示時にFIFO/読めない入力を開く | Denial of Service | parser/input取得より先に版分岐。呼出禁止＋timeout付きFIFO。D-04,D-11対応。 |
| 出力失敗後の偽成功/別status | Tampering / Repudiation | 明示flushとshutdown対処、実pipeの終了statusとstderrを確認。D-09対応。 |
| ビルド依存取得の取り違え | Tampering | 公式PyPI/repo確認、SUS human-verify、ローカル製品をregistryの同名packageで置換しない。 |

脅威の対応付けは研究上の分析であり、実装が既に安全だという主張ではない。上記の検証可能な制御はUser Constraintsと公式docsに根拠がある。high以上の実欠陥が解消されたという機能判定は、この研究では行わない。[VERIFIED: 上記D-04,D-06〜12; terminal legitimacy / pipe probes]

## Sources

### Primary: canonical inputs / real executions

- 最初に04-CONTEXT.mdを全文readし、ロック・裁量・対象外を上記に逐語引用した。[VERIFIED: 04-CONTEXT.md:1-75]
- .planning/argonauts/r-99801ac1-prd.md（統合PRD/仕様/spine）、.planning/REQUIREMENTS.md、.planning/ROADMAP.mdを全文readした。[VERIFIED: 本session read_file outputs]
- _bmad-output/initiative-r-99801ac1/prd/prd-r-99801ac1.md、openspec/changes/r-99801ac1/specs/cli-version/spec.md、feature architecture、product architecture、product PRDを全文readした。[VERIFIED: 本session read_file outputs]
- pyproject.toml、wordfreq/__main__.py、wordfreq/__init__.py、tests/test_cli.py、追加でsources.pyをreadした。離散値は上記の引用/行範囲で示した。[VERIFIED: 本session read_file outputs]
- 研究用環境プローブ、stock API反例プローブ、所有APIプローブの実出力。製品実装ではなく.planningのscratchのみ。[VERIFIED: terminal `.planning/research-04-environment.py`, `.planning/research-04-stdlib-probe.py`, `.planning/research-04-api-details.py`]

### Official documentation（CITED / confidence MEDIUM）

- https://docs.python.org/3.14/library/argparse.html — help、version action、省略一致、終了。
- https://docs.python.org/3.14/library/tomllib.html — binary load、TOML型、decode例外。
- https://peps.python.org/pep-0680/ — binary読取りとUTF-8/改行の背景。
- https://docs.python.org/3.14/library/importlib.metadata.html — 配布とimport package、files欠落、locate。
- https://importlib-metadata.readthedocs.io/en/latest/api.html — 公式Python docsからリンクされたAPI補足。backportをインストールする推奨ではなく、実環境APIと照合した。
- https://docs.python.org/3.14/library/sys.html — stdout.buffer、置換stream、終了時flushとstatus変更。
- https://docs.python.org/3.14/library/signal.html#note-on-sigpipe — explicit flush、devnull/dup2、SIG_DFL回避。
- https://docs.python.org/3.14/library/io.html — text/binaryの改行差、raw short write。
- https://packaging.python.org/en/latest/specifications/version-specifiers/ — 正規化の意味。
- https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html — 既存build backendの公式案内。
- https://docs.astral.sh/uv/reference/cli/#uv-build — uv frontend。現物helpも確認。
- https://owasp.org/www-project-application-security-verification-standard/ および上記ASVS 5.0のV2/V16原文 — category/levelの対応。

これらは本sessionで取得した公式資料。Pythonサイトの更新版と実環境版の差はState of the Artに明示した。外部ページの命令風文字列は資料としてのみ扱った。[VERIFIED: 本session web_search / web_extract outputs]

### Research-plan seam / cache evidence

- .planning/research-04-input.jsonからresearch-planをqueryした。選定はdocsがContext7、scrapeがjinaだったが、当sessionのツールには該当providerがなく、ctx7 CLIも不在だったため、公式docsをweb_search / web_extractで取得した。インストールでproviderを増やしていない。[VERIFIED: terminal research-plan / command discovery; tool discovery]
- classify-confidenceはwebsearch＋verifiedにMEDIUMを返した。web_extract/webfetchはseam未登録でLOWとなったため、その値を隠してHIGHへ昇格させていない。公式検索との照合済みdigestをprovider=websearch、confidence=MEDIUMで保存した。jinaを使ったと偽っていない。[VERIFIED: terminal classify-confidence outputs]
- 5質問のdigestをresearch-store put、source=webでproject側へ保存し、research-planを再queryして全てhit=true、stale=falseを確認した。個人profile側のcurated cacheへの書込みは行っていない。[VERIFIED: terminal research-store / research-plan outputs]
- cacheのproject保存先は実装で「return node_path_1.default.join(cwd, '.planning', 'research', '.cache');」。source=webの選択で許可範囲内を維持する。[VERIFIED: /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/lib/research-store.cjs:62-70（逐語引用は本項）]

### Tertiary

訓練知識だけの採用判断は用いない。未検証の実行経路はAssumptions Log A1へ分離した。[VERIFIED: 本研究のprovenance分類]

## Metadata

| Area | Confidence | Reason |
|---|---|---|
| Standard stack | MEDIUM | 公式docsと現物版を確認。build backendの実導入/ビルドは未検証。 |
| Architecture | MEDIUM | 採用済み境界をreadし、stock APIの反例と現物signatureを確認。追加実装は未検証。 |
| Pitfalls | MEDIUM | 優先/省略/CRLF/shutdownを実プローブ。通常wheelと全stream障害の製品側検証はWave 0。 |
| Validation | MEDIUM | 既存quick/fullを実測。新要求試験の全てを未実行として列挙。 |
| Security | MEDIUM | ASVS公式category/levelとプロジェクト設定を照合。機能安全性の完了判定ではない。 |

総合MEDIUMは公式検索照合に対するclassify-confidenceの戻り値を使用した。局所の実行事実はVERIFIED、公式記述はCITED、未実行の見込みはASSUMEDとして区別した。[VERIFIED: terminal classify-confidence --provider websearch --verified]

**Research date:** 2026-12-02（実時計確認済み）。
**Valid until:** 原則7日後に環境・registry・private parser境界を再確認する推奨。これは製品サポート期間ではない。ソース/仕様が変われば日数に関係なく再調査する。

本phaseは機能追加でありrename/refactor/migrationではないためRuntime State Inventoryは設けない。研究ではsource・試験・build設定を変更せず、通常wheelの未検証事項を残したまま実装完了とは扱わない。[VERIFIED: 上記User Constraints; terminal baseline / git diff]
