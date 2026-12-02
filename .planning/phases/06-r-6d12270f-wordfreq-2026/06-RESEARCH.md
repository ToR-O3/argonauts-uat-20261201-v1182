# Phase 06: wordfreq 短い語の除外 - Research

**Researched:** 2026-12-03（JST、`date -I` 実測）
**Domain:** PythonローカルCLI、Unicodeトークン、純粋な選別パイプライン
**Confidence:** MEDIUM（外部資料のseam評価）。CLI衝突の存在はHIGH（現物読解・実行再現）。
**Disposition:** **RESEARCH BLOCKED — 人の仕様判断が必要。Ready for Planningではない。**

<user_constraints>
## User Constraints (from CONTEXT.md)

<!-- DATA_a5bddfac_START -->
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

### D-07 — 省略形（正本のまま保持、現行コードと要照合）
正本OpenSpecは、`--exclude` または `--ex` が `--exclude-short` と同じ除外を行い、既存と同じ一意な前方一致を受け付けることをMUSTとする。この要求を黙って変更しない。現行Phase05で`--exclude FILE`が追加されており、衝突の有無を研究で確認する。矛盾があれば採択済み仕様を勝手に緩めず人の回答へ戻す。

### D-08 — 所有・API・純粋性
AD-101: aggregatorに `filter_short_words(tokens: Iterable[str]) -> Iterator[str]` を新設予定。`len(token) >= 2` の語のみ値・順序・重複を維持し、単一走査・先行走査なし・入出力なし・共有状態なし。CLIのみがiter_tokens→有効時filter_short_words→count_words→top_words→formatterを合成。既存iter_tokens注入API、count_words/top_words契約を変更しない。既存の除外ファイル機能・version等を消さない。
AD-102: build_parserにaction="store_true", default=Falseの切替を追加しargs.exclude_shortで接続選択。独自事前走査・別parser・グローバル設定なし。既存のtop検査、取得、変換、整形、出力の所有を維持。親AD-1〜4（依存方向・段間型と意味・失敗所有・文書/動作承認境界）を守る。既存str/Iterable[str]/Counter[str]/list[tuple[str,int]]/str境界と入力非破壊を維持。

### D-09 — 成功指標と変更範囲
SM-101/102と全OpenSpecシナリオを計画で網羅し、親FR-1〜4および既存Phase04/05の回帰試験を維持。新技術・実行依存・版固定・対応OS/Python保証は追加しない。ローカル1プロセス、UTF-8読取とメモリ内変換、stdout/stderrで完結。文書検査の合格を実装合格や受入承認と混同しない。既存人間確認待ちは解除しない。

### Claude's Discretion
上記に反しないgenerator内部表現、試験分割、計画分割とwave。未確認仮定や正本と現行コードの矛盾の解消は裁量に含めない。

## Deferred Ideas
可変閾値、数字除外、辞書、形態素解析、GUI、外部連携、DB、常駐、認証、配布/CI版固定、性能上限と運用。将来を禁止する決定ではない。文書採用・索引更新は本計画工程では変更しない。
<!-- DATA_a5bddfac_END -->

出典: [VERIFIED: .planning/phases/06-r-6d12270f-wordfreq-2026/06-CONTEXT.md:12-45,66-68]。上記は原文を保持した制約であり、矛盾を解決済みとする記述ではない。
</user_constraints>

## Summary

固定長選別そのものは既存の標準ライブラリ構成を保った局所追加として設計されている。正本AD-101の `filter_short_words(tokens: Iterable[str]) -> Iterator[str]` と `len(token) >= 2` を採用し、正規化後・計数前へCLIだけが接続する。現行の計数は既に `count_words(tokens, excluded)` を受け取るため、除外集合の受渡しを落とさないことが重要である。[VERIFIED: _bmad-output/initiative-r-6d12270f/architecture-r-6d12270f/architecture-r-6d12270f.md:47-67; wordfreq/aggregator.py:7-16; wordfreq/__main__.py:115-128]

ただし、正本の省略形シナリオは現行の除外ファイル契約と衝突する。正本は `--exclude` / `--ex` を値なし短語除外として要求する一方、公開済み除外仕様は `--exclude FILE` を要求し、FILE欠落を終了2とする。実在parserへ新しい切替を**メモリ内だけ**で追加して反証実験した結果、完全一致の `--exclude` は依然FILEを要求し、`--ex` は曖昧として終了2になる。文書・コード・実行結果が一致して衝突を示す。[VERIFIED: openspec/changes/r-6d12270f/specs/short-word-filter/spec.md:27-29; openspec/specs/word-exclusion/spec.md:79-80; wordfreq/__main__.py:73-89; 本セッションparser実測（下記）] [CITED: https://docs.python.org/3.14/library/argparse.html#argument-abbreviations-prefix-matching]

**Primary recommendation:** 仕様の優先順位・変更許可を人へ戻す。新旧いずれの契約も勝手に削除・改称・緩和せず、実行可能なPLANの確定を止める。以下は判断後に利用できる技術調査であって、実装開始許可や成功-ready計画ではない。[VERIFIED: 06-CONTEXT.md:33-44; _bmad-output/product/prd/prd-product.md:84-86]

## Architectural Responsibility Map

| Capability | Primary tier | Secondary tier | Rationale / evidence |
|---|---|---|---|
| 引数、help、version優先、接続・終了 | ローカルCLI | 標準argparse | `build_parser()` / `main()` の単一所有。[VERIFIED: wordfreq/__main__.py:73-130] |
| 入力・除外ファイルの読取り | ローカル取得境界 | OSファイルI/O | `FileSource` / `ExclusionFileSource`、下位は終了しない。[VERIFIED: wordfreq/sources.py:15-49] |
| 抽出・casefold、除外行の正規化 | 純粋tokenizer | 標準re / str | `r"\w+"` と `word.casefold()` を維持。[VERIFIED: wordfreq/tokenizer.py:6-29] |
| 短語選別・完全一致除外・計数・上位 | 純粋aggregator | Counter / sorted | 新APIは設計契約、既存計数と上位APIを維持。[VERIFIED: feature architecture:47-51; wordfreq/aggregator.py:7-16] |
| text / JSON直列化 | 純粋formatter | 標準json | `ensure_ascii=True` と `+ "\n"`、出力はCLI。[VERIFIED: wordfreq/formatters.py:5-13] |

ブラウザ、SSR、API、DB、CDNへ責務を割り当てない。正本はローカル1プロセスを明記する。[VERIFIED: feature architecture:98; _bmad-output/product/architecture-product/architecture-product.md:101-113]

## Project Constraints (from HERMES.md)

- `HERMES.md`、`.hermes/HERMES.md`、`.hermes/skills`、`.agents/skills` は各Readがnot_foundを返した。追加のプロジェクト指示・skillsを読み込めているとは主張しない。`query agent-skills gsd-phase-researcher --skills-only` は成功・空出力だった。[VERIFIED: 本セッションdiscovery tool results]
- configの `"nyquist_validation": true`、`"security_enforcement": true`、`"security_asvs_level": 1` に従い検証・security節を含める。[VERIFIED: .planning/config.json:21-55]
- 依頼の制約: 書込みは研究成果などの `.planning` のみ、コード・試験変更なし、リモート書込みなし、branch `argonauts/line/r-6d12270f` 維持。既存dirty変更は触らず、この研究成果だけcommitする。（依頼文、および開始時git実測）
- 親AD-1〜4とAD-6を保持する。各純粋段の相互import、CLIへの逆依存、下位のI/O・exit、共有状態、既存除外集合の脱落を禁止する。[VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:44-99]
- STATEの `status: executing` と親文書の `human_needed` は同一鮮度ではない。どちらも受容済みへ書き換えない。今回の研究で既存人間待ちを解除しない。[VERIFIED: .planning/STATE.md:3-7,25-32,71-74; _bmad-output/product/architecture-product/architecture-product.md:152-154]

<phase_requirements>
## Phase Requirements

| ID | Description（REQUIREMENTS原文） | Research Support |
|---|---|---|
| REQ-06 | r-6d12270f/FR-101（_bmad-output/initiative-r-6d12270f/prd/prd-r-6d12270f.md） | 固定2文字、casefold後、任意切替、純粋API・CLI接続、全シナリオと回帰。省略形衝突で確定を保留。 |
| REQ-07 | r-6d12270f/FR-102（_bmad-output/initiative-r-6d12270f/prd/prd-r-6d12270f.md） | 数字を特別扱いせず抽出・表記・頻度維持。Unicode種類と断片を検証対象にする。 |

[VERIFIED: .planning/REQUIREMENTS.md:12-13,24-25; feature PRD:58-59,73-76]。以下の「feature PRD」「feature architecture」は本節のPRDとその兄弟architecture文書（Sources参照）を指す。
</phase_requirements>

## Blocking Conflict — 独立照合と反証実験

### 相反する正本

<!-- DATA_a6944d36_START -->
> 新正本: 「`--exclude` または `--ex`」「いずれも `--exclude-short` と同じ除外を行う」
>
> 既存正本: 「`--exclude FILE`」「FILEがない場合と空文字の場合は引数エラー」「終了コード2、標準出力なし」
<!-- DATA_a6944d36_END -->

[VERIFIED: openspec/changes/r-6d12270f/specs/short-word-filter/spec.md:27-29; openspec/specs/word-exclusion/spec.md:79-80]

現行parserの定義は `"--exclude", metavar="FILE", default=None`。現在のCLIは `args.exclude` を用いて除外取得し、`count_words(iter_tokens(text), excluded)` に渡している。[VERIFIED: wordfreq/__main__.py:82-88,113-127]

### 実行した対照（ファイル変更なし）

現行CLIで入力に既存CONTEXTを指定し、末尾に `--exclude` / `--ex` をそれぞれ付けると、双方stderrに `wordfreq: error: argument --exclude: expected one argument`。メモリ内probeでは現物 `build_parser()` に正本通りの `add_argument("--exclude-short", action="store_true", default=False)` だけを追加した。[VERIFIED: 本セッションterminal実測; feature architecture:67]

| argv（probe用の架空ファイル名。取得はしない） | 現行parser | メモリ内に新切替を追加後 |
|---|---|---|
| `input.txt --ex stop.txt` | `exclude='stop.txt'` | 終了2、曖昧 |
| `input.txt --exclude stop.txt` | 定義上既存除外FILE | `exclude='stop.txt', exclude_short=False` |
| `input.txt --exclude` | 終了2、FILE不足 | 終了2、FILE不足 |
| `input.txt --ex` | 終了2、FILE不足 | 終了2、曖昧 |
| `input.txt --exclude-short` | 新設前には未定義 | `exclude=None, exclude_short=True` |

probe実出力抜粋（架空名のファイルは作成・取得していない）:

<!-- DATA_87fa8aa5_START -->
```text
baseline {'filename': 'input.txt', 'top': 10, 'format': 'text', 'exclude': 'stop.txt'}
wordfreq: error: ambiguous option: --ex could match --exclude, --exclude-short
wordfreq: error: argument --exclude: expected one argument
['input.txt', '--exclude-short'] {'filename': 'input.txt', 'top': 10, 'format': 'text', 'exclude': None, 'exclude_short': True}
```
<!-- DATA_87fa8aa5_END -->

[VERIFIED: 本セッションPython 3.14.9メモリ内parser実験]。既存ソース定義と公式の一意な前方一致規則でも照合した。[CITED: https://docs.python.org/3.14/library/argparse.html#argument-abbreviations-prefix-matching]

### なぜ局所実装の裁量では解決できないか

同じ「入力ファイル + 値なし `--exclude`」に対し、旧契約はFILE不足・終了2、新契約は短語除外・成功を要求する。既存機能保存と新シナリオをそのまま両立させる採択済み規則がない。`allow_abbrev=False` は旧省略形を破り、`conflict_handler='resolve'` で置換すれば旧オプションを失い、任意値化・argv事前走査・改称はいずれも仕様変更またはAD-102違反になる。これらを解決案として採択しない。[VERIFIED: 新旧OpenSpec上記行; 06-CONTEXT.md:33-44; feature architecture:67] [CITED: https://docs.python.org/3.14/library/argparse.html#conflict-handler]

**人に返す問い:** 既存 `--exclude FILE` と省略形を維持するために新正本の省略形シナリオを改訂してよいか。それとも既存機能側のCLI変更を明示承認し、互換性・移行を別途要求化するか。前者を暗黙採択しない。第三案が必要なら、FILE欠落時・help・旧prefix・新切替併用の期待値まで承認してもらう。回答前にPLAN確定・実装へ進まない。

## Standard Stack

### Core

| Library / component | Version | Purpose | Reason / provenance |
|---|---|---|---|
| Python標準argparse | 作業Python 3.14.9内蔵 | parser、help、型/choices検証 | 現行採用を維持。`type=int, default=10`、`choices=["text", "json"], default="text"`。[VERIFIED: wordfreq/__main__.py:76-88; python3 --version実測] |
| re / str | 同上 | Unicode抽出とcasefold | `_WORD_RE = re.compile(r"\w+", re.UNICODE)`、`return word.casefold()`。[VERIFIED: wordfreq/tokenizer.py:6-15] |
| collections.Counter / sorted | 同上 | 全頻度と決定的top | `Counter(token for token in tokens if token not in excluded)`、`key=lambda wc: (-wc[1], wc[0])`。[VERIFIED: wordfreq/aggregator.py:7-16] |
| json | 同上 | ASCII-safe直列化 | `json.dumps(items, ensure_ascii=True) + "\n"` を再利用。[VERIFIED: wordfreq/formatters.py:10-13] |

### Supporting

| Component | Version | Purpose | When to use / provenance |
|---|---|---|---|
| 既存pytest | 実測9.2.0、固定要求にしない | 単体・CLI回帰 | `dev = ["pytest"]` の既存開発依存。新規導入不要。[VERIFIED: pyproject.toml:10-11; pytest --version実測] |
| 既存ビルド定義 | `setuptools>=61` | 配布の既存境界 | `build-backend = "setuptools.build_meta"`、今回はbuild/installをしない。[VERIFIED: pyproject.toml:1-3] |

### Alternatives Considered

| Instead of | Could use | Disposition |
|---|---|---|
| 既存Unicode抽出 + len | 書記素・追加正規化・数値変換 | 採択外。既存抽出後のコードポイント判定がlocked。[VERIFIED: OpenSpec:31-77] |
| 既存単一parser | 別parser、独自走査、オプション改称 | 自動採択禁止。衝突を人へ戻す。[VERIFIED: 06-CONTEXT.md:33-44] |
| 単一走査generator | list化・集合化・先行走査 | 値・順序・重複・遅延契約を壊すため採用しない。[VERIFIED: feature architecture:51] |

インストール手順・registry最新版・公開日は今回追加しない。`dependencies = []` と新規依存禁止が根拠であり、外部パッケージ推薦がないのでpackage-legitimacy gateと監査表は非該当。既存setuptoolsの過去の人間判断を再承認扱いしない。[VERIFIED: pyproject.toml:8; 06-CONTEXT.md:41; .planning/STATE.md:64]

## Architecture Patterns

### Conceptual Data Flow（衝突判断後の接続契約）

```text
argv → CLIの既存version完全一致分岐 → version終端
     → 単一parser → help終端 / 引数失敗(stderr, 2)
                  → top・空FILE検証
                  → [除外FILE指定?] → 除外ファイル取得 → 行正規化 → excluded集合
                  → 入力UTF-8ファイル取得 → Unicode語抽出 → casefold
                  → [短語切替有効?] ─ yes → 固定長選別 ─┐
                                    no ──────────────┤
                  → 完全一致excludedを除いて計数 ←───┘
                  → 上位選択 → text/JSON整形 → stdout, 0
取得失敗: 除外FILEはstderr/2、入力FILEはstderr/1（頻度結果なし）
外部境界: ローカルファイル読取りとstdout/stderrのみ。ネットワーク追加なし。
```

[VERIFIED: wordfreq/__main__.py:14-20,92-130; wordfreq/sources.py:19-49; feature architecture:51,67,98]。図の短語分岐は未実装の設計であり、メモリ内probeも製品追加ではない。

### Component Mapping / Recommended Structure

既存CLIとaggregatorを接続・新APIの所有箇所として維持し、新しいパッケージ階層やサービスは作らない。tokenizer、formatters、sourcesの契約はそのまま使う。試験追加箇所は既存aggregator/tokenizer/CLI試験への追記、または短語専用のテストモジュールという分割案に留め、未作成ファイルを存在済みとしない。[VERIFIED: feature architecture:98,104-107; tests/test_aggregator.py:28-54; tests/test_tokenizer.py:79-91; tests/test_cli.py:17-28]

### Pattern 1 — 正規化済みIterableに対する純粋な遅延選別

What/when: CLIから正規化済み語を受け、値・順序・重複を保存して固定長だけを選別する。テストでは生成時に未消費、最初のnextで必要分だけ消費、単一走査、空入力、連続呼出しの独立性、再casefoldしないことを直接検証する。[VERIFIED: feature architecture:51]。既存 `OnceIterable` 試験パターンを再利用できる。[VERIFIED: tests/test_aggregator.py:31-51]

### Pattern 2 — CLIが既存除外集合を接続し続ける

What/when: 新切替の有無に関係なく、既存の正規化済み除外集合を計数の第二引数に渡す。単なる旧一引数のサンプルへ置換しない。短語とFILE除外の両方を指定するケースを回帰対象にする。[VERIFIED: wordfreq/__main__.py:115-127; _bmad-output/product/architecture-product/architecture-product.md:95-99]

### Anti-Patterns

- casefold前の長さ判定、casefold後の再抽出、NFC/NFKC、`isdigit()`による分岐を追加しない。[VERIFIED: OpenSpec:31-77]
- top後の除外、setで重複を消す、形式別の選別をしない。[VERIFIED: feature architecture:51,75]
- parser失敗をファイル読込みで先回りしない。versionの既存完全一致選択も撤去しない。[VERIFIED: wordfreq/__main__.py:92-127]

## Don't Hand-Roll

| Problem | Don't build | Use instead | Why / evidence |
|---|---|---|---|
| Unicode語・casefold | 独自文字種分類・正規化器 | 既存iter_tokens | 注入APIと既存抽出を保持。[VERIFIED: wordfreq/tokenizer.py:18-22; OpenSpec:31-77] |
| parser/help/終了2 | argv前処理・独自alias解釈 | build_parserとargparse、人の衝突判断 | locked単一所有。[VERIFIED: feature architecture:67] |
| 件数・同数順 | 早期打切り・独自top | count_words / top_words | 既存Counter、全出現・同数順維持。[VERIFIED: wordfreq/aggregator.py:7-16] |
| 出力 | 手製JSON、形式別ロジック | 既存formatter | 非ASCII・空結果・改行を保持。[VERIFIED: wordfreq/formatters.py:5-13] |
| 除外FILE取得 | 新しいopen経路 | 既存ExclusionFileSource | 通常ファイル検証、非blockingとfd再検証を失わない。[VERIFIED: wordfreq/sources.py:27-49] |

## Common Pitfalls

| Pitfall | What / why | Avoidance | Warning sign / evidence |
|---|---|---|---|
| alias衝突の隠蔽 | 新切替を足すだけで新旧省略契約が崩れる | 人の回答を先行させる | `ambiguous option: --ex`、旧`--exclude`が値必須のまま。[VERIFIED: parser実測] |
| 見かけ1文字で判定 | casefoldで長さが増える | 正規化後だけ測る | `ß ﬁ SS FI` と `İ I` の仕様不一致。[VERIFIED: OpenSpec:37-43; tokenizer実測] |
| 数字をdecimal限定 | 全角・他字種・上付きの抽出を変える | 数値化・数字分岐なし | `²`も抽出されるが長さ1、`١٢`は長さ2。[VERIFIED: tokenizer実測; OpenSpec:67-77] |
| 結合文字を再抽出 | dotted-Iを短語化する | tokenizerの返値を再分解しない | `i\u0307`が消える。[VERIFIED: tokenizer実測; OpenSpec:41-51] |
| FILE除外の脱落 | 新配線で第二引数を忘れる | 併用と未指定の回帰 | 旧excluded語が復活。[VERIFIED: wordfreq/__main__.py:115-127] |
| help優先の過剰化 | あらゆる解析失敗をhelpが抑制 | 既存argparse実行順を守る | top abc等で終了0になる。[VERIFIED: OpenSpec:135-155] |
| 出力を構造だけ照合 | json.loadsでは空白・escape・改行差を見逃す | subprocessのbytes oracle | 非ASCIIが生出力、空textに改行追加。[VERIFIED: OpenSpec:89-103; tests/test_cli.py:24-28] |
| 文書合格を受容と誤認 | 新機能未実装を成功扱い | 既存baselineと新機能試験を分ける | Phase04/05人間待ちの解除。[VERIFIED: 06-CONTEXT.md:41] |

## Code Examples（研究用、製品実装ではない）

公式は `store_true` のon/off flagと明示argvによる `parse_args()` を提供する。[CITED: https://docs.python.org/3.14/library/argparse.html#action; https://docs.python.org/3.14/library/argparse.html#beyond-sys-argv]

今回実行した衝突検証の核は以下。新しい製品関数の実装は書いていない。`"--exclude-short"`、`action="store_true"`、`default=False`、`args.exclude_short` は正本の値そのもの。[VERIFIED: feature architecture:67]。probeの任意ファイル名 `input.txt` / `stop.txt` は実在要求ではなく、ファイル取得をしない実験値。

```python
from wordfreq.__main__ import build_parser
parser = build_parser()
parser.add_argument("--exclude-short", action="store_true", default=False)
# 以下はparseのみ。取得も本体のmain実行もしない。
parser.parse_args(["input.txt", "--ex", "stop.txt"])
# 実測: SystemExit(2)、--exclude と --exclude-short が曖昧。
```

単一走査の検証は既存試験の `OnceIterable`、消費回数 `self.iterations == 1`、投入順の `self.yielded == tokens` を参照する。実行CLI検証は既存の `capture_output=True, timeout=10` を使い、stdout/stderrを分離する。[VERIFIED: tests/test_aggregator.py:31-51; tests/test_cli.py:24-28]

## State of the Art

| Earlier / current | Change / timing | Impact |
|---|---|---|
| 現行FILE除外 / 新規短語切替 | 既存APIはFILE除外を含む。新設は未実装 | 前の設計の一引数計数例へ戻さない。[VERIFIED: wordfreq/__main__.py:127; feature architecture:84] |
| 作業Python / 公式文書 | 作業実測3.14.9、取得ページ表題3.14.10 | API照合に使い、最新ランタイム採用やOS保証へ転用しない。[VERIFIED: python3 --version; web_extract表題] |
| 研究テンプレートのASVS番号 / 公式現行分類 | 公式はASVS 5.0.0、2025-05-30公開。5.0.x索引は分類変更済み | 下記V2〜V6を現行番号と誤記しない。[CITED: https://asvs.owasp.org/; https://cheatsheetseries.owasp.org/IndexASVS.html] |

本phaseの依存更新・API非推奨化は提案しない。追加保証も行わない。[VERIFIED: 06-CONTEXT.md:41]

## Validation Architecture

### Test Framework / 実測baseline

| Property | Value / provenance |
|---|---|
| Framework | pytest 9.2.0（実測）。開発依存は未固定。[VERIFIED: pytest --version; pyproject.toml:10-11] |
| Config | pyprojectはbuild/project/setuptools定義。[VERIFIED: pyproject.toml:1-14]。今回は標準pytest起動を実際に使用。 |
| Quick | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_tokenizer.py tests/test_cli.py -q -p no:cacheprovider` |
| Full | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` |
| Quick result | **353 passed in 14.07s**（本セッション実測） |
| Full result | **609 passed in 29.50s**（本セッション実測）。新機能の合格ではない。 |

### Phase Requirements → Test Map

下記commandは既存baselineを実行済みで、将来の新試験追記後にも用いる推奨コマンド。REQ-06/07を既存coverageだけで満たすとはしない。[VERIFIED: 上記pytest実測; wordfreq/aggregator.py:1-16; wordfreq/__main__.py:73-89]

| Req | Behavior | Test type | Automated command（上記環境変数を付与） | Exists? |
|---|---|---|---|---|
| REQ-06 | 長さ境界、遅延、1回走査、順序・重複、入力非破壊、再正規化なし | unit | `python3 -m pytest tests/test_aggregator.py -q -p no:cacheprovider` | 既存ファイルあり、新API試験はWave0追加 |
| REQ-06/07 | Unicode抽出・casefold、数字種類・混在語 | unit | `python3 -m pytest tests/test_tokenizer.py tests/test_aggregator.py -q -p no:cacheprovider` | 既存あり、新シナリオの明示試験を追加 |
| REQ-06/07 | 両形式、空結果、top、任意・重複切替、引数、help、FILE除外併用 | integration / subprocess | `python3 -m pytest tests/test_cli.py -q -p no:cacheprovider` | 既存あり、短語CLI試験はWave0追加 |
| REQ-06 | 省略形と旧FILE契約 | specification decision → integration | 同CLIコマンド（人の回答後） | **BLOCKED、現状のまま整合するoracleは確定不可** |
| 両REQ / 親回帰 | version、既存FILE除外、取得・出力境界 | regression | `python3 -m pytest tests -q -p no:cacheprovider` | 全既存baseline合格、受入承認ではない |

### 全OpenSpecシナリオの試験設計入口

根拠は以下行範囲の原文。値・期待stdoutの正本を変更せず、各Scenarioごとに追跡できる試験IDを将来付ける。[VERIFIED: openspec/changes/r-6d12270f/specs/short-word-filter/spec.md:15-155]

| 正本Scenario（原文の名称） | Lines | 検証方針 |
|---|---|---|
| 固定値の境界と頻度 / 未指定時の互換性 / 重複した切替 | 15-25 | 有効・無効・反復、頻度・順序、両形式 |
| 一意な省略形 | 27-29 | 人の判断待ち。旧契約を消してGREENにしない |
| casefoldで長くなる語 / casefoldで結合文字が加わる語 | 37-43 | 正規化後の値とコードポイント長、CLI結果 |
| 合成済みと分解済みのアクセント / 語中の分解済みアクセント | 45-51 | 抽出段の分割、合成なし、保持語の区別 |
| 1文字の漢字と仮名 / アンダースコア | 53-59 | 全除外、underscore境界 |
| 数字の種類と境界 / 混在語と数表記の断片 / 未指定なら1文字の数字も算入 | 67-77 | 件数と表記を独立oracleで照合、未指定回帰 |
| 除外後の上位選択 | 85-87 | 除外語に表示枠を使わせない |
| 残った語の順序とtext形式 / JSON形式 / 非ASCII語のJSON形式 | 89-99 | stdout bytes・stderr・終了値を完全照合 |
| 全語除外または空入力 | 101-103 | 空・記号・全除外 × text/json |
| 値を付けた切替を拒否 / 空白で区切った数値と入力ファイル / 数値だけのファイル名 | 111-121 | explicit値の拒否と数値名の通常取得、余剰時取得禁止 |
| 既存の不正引数 / 引数エラーと入力失敗の重複 / 入力取得失敗 | 123-133 | 各不正条件、引数検査が先、失敗役割・パス・出力なし |
| ファイルなしでヘルプ確認 / 短縮ヘルプと入力失敗の回避 | 141-147 | help意味確認、ファイル取得禁止 |
| ヘルプと解析後の不正値 / ヘルプに到達する前の解析エラー | 149-155 | top正値検査とparse-time失敗の違いを固定 |

### Sampling / Wave 0

- **Per task:** 上記Quick。単体編集なら対応モジュールの選択実行も行う。
- **Per wave:** Full。今回29.50秒という実測は将来の30秒保証ではない。追加後に遅くなればquickを単体とCLI群に分ける。
- **Phase gate:** Full合格、新シナリオ対応表、衝突の承認証拠、独立検証。既存人間判断は残す。
- **Wave0 gaps:** 新APIの単体試験、新CLI/Unicode/数字/bytes/失敗・help試験、既存FILE除外との併用試験。既存テストファイルへ追加可能で、framework installや新共有fixtureを前提にしない。**実装・試験追加はいずれも本調査では行っていない。**

以上は検証設計の提案。既存の `OnceIterable`、subprocess helper、monkeypatchで取得禁止を確認するパターンが使用可能である。[VERIFIED: tests/test_aggregator.py:31-51; tests/test_cli.py:17-28,506-539]

## Security Domain

security有効・レベル1は設定値であり、ASVS認証済みや準拠保証ではない。[VERIFIED: .planning/config.json:50-52]。公式ASVSの対象はWebアプリ・サービスであるため、ここではローカルCLIの適用性整理として使う。[CITED: https://asvs.owasp.org/]

### Applicable ASVS Categories（指定テンプレートの概念名と現行番号を区別）

| 指定テンプレート概念 | Applies to this phase | Standard control / current 5.0.x index |
|---|---|---|
| V2 Authentication | いいえ、認証基盤追加なし | 追加しない。現行分類ではV6 Authentication。 |
| V3 Session Management | いいえ、session追加なし | 追加しない。現行V7 Session Management。 |
| V4 Access Control | アプリ認可追加はなし、既存OS読取り権限は保持 | パスの読取り権限エラーを既存InputErrorへ。現行V8 Authorization。 |
| V5 Input Validation | はい、引数・UTF-8・型/選択肢・固定長 | argparse / 既存取得境界。現行V2 Validation and Business Logic、V5 File Handlingも関連。 |
| V6 Cryptography | いいえ、暗号追加なし | 独自暗号・秘密管理を追加しない。現行V11 Cryptography。 |

適用判断の根拠: ローカル境界と新設禁止。[VERIFIED: feature architecture:98; wordfreq/sources.py:19-49; wordfreq/__main__.py:109-130]。現行の番号・名称は公式索引で照合。[CITED: https://cheatsheetseries.owasp.org/IndexASVS.html]。4.0系raw文書のURL照会は404で取得失敗し、4.0本文の完全照合済みとは扱わない。

### Threats / STRIDE（本phaseの設計レビュー対象）

| Threat | STRIDE lens | Mitigation / verification |
|---|---|---|
| CLI意味の置換・曖昧化 | Tampering（契約上の観点） | 新旧正本の人間判断を先行。暗黙のalias乗っ取りをしない。[VERIFIED: 上記衝突実測と新旧OpenSpec] |
| 不正argvでファイル取得 | Information disclosure / Tampering | 解析・top検証後だけ取得、取得禁止spy。[VERIFIED: wordfreq/__main__.py:109-123; tests/test_cli.py:506-539] |
| 除外FILEのFIFO/特殊ファイル待機・競合 | Denial of service | 既存regular-file検証・非blocking・fd再検証を保持。[VERIFIED: wordfreq/sources.py:34-47] |
| 診断と頻度の混入 | Information disclosure | 失敗はstderr、stdout頻度なし、両streamのbytes検証。[VERIFIED: wordfreq/__main__.py:119-129; tests/test_cli.py:31-46] |
| token先行消費・巨大入力で追加コピー | Denial of service | 選別は単一走査・先行走査なし。既存全件読取りを隠さず、性能上限保証を作らない。[VERIFIED: feature architecture:51; wordfreq/sources.py:19-22; 06-CONTEXT.md:41,68] |

既存OS権限を超えるアクセス制御、監査保存義務、暗号・保持期間の製品要件はここで捏造しない。[VERIFIED: _bmad-output/product/prd/prd-product.md:90-98]

## Assumptions Log

| ID | Claim | Section | Risk / required confirmation |
|---|---|---|---|
| A1 | [ASSUMED] 任意選択・未指定時互換性は元依頼の解釈であり、OQ-101/102回答だけで追加承認されたとはしない。 | User Constraints / planning gate | PRDの「仕様確定時に再確認」を保持。今回再承認済みとは記録しない。[VERIFIED: feature PRD:94; feature architecture:117] |
| A2 | [ASSUMED] 周辺機能の対象外整理は今回限りで、将来の追加禁止ではない。 | Deferred | 将来要求の際に再確認。本phaseの範囲はCONTEXTのまま。[VERIFIED: feature PRD:95; 06-CONTEXT.md:68] |

新たな技術的仮定をlockedへ昇格させていない。テスト分割とsamplingは提案であり既存実装の事実ではない。CLI衝突は仮定ではなく、明示的な停止理由である。

## Open Questions

1. **Blocking: 新旧オプション契約をどう整合させるか。** 分かっていることは、省略形MUSTと旧FILE必須・欠落終了2が衝突し、標準parserへの単純追加は満たさないこと。欠けているのは、どの正本をどう改訂するかという人の承認。推奨行動は回答取得までPLAN確定を停止し、仕様変更の選択自体は代行しない。[VERIFIED: 上記衝突節]
2. **A1の来歴の再確認。** lockedな任意切替を研究対象とする一方、PRDが要求する再確認を承認済みへすり替えない。OQの固定閾値・数字方針を聞き直す必要はない。[VERIFIED: feature PRD:94,101-102; 06-CONTEXT.md:15-16]
3. **依存phaseの人間待ちと文書鮮度。** Phase04/05の受容は親が管理する。STATEと親文書の時点差を本研究から変更しない。[VERIFIED: .planning/STATE.md:25-32,71-74; parent architecture:152-154]

## Research Execution / Environment

- `query init.phase-op 06` は `phase_number: "06"`, `commit_docs: true` と対象phase_dirを返した。`graphify status` は `disabled: true`。有効化・graph生成・推測のgraph関係は追加しなかった。[VERIFIED: 本セッションGSD tool結果]
- 新たな外部実行サービス・依存は採択しない。**Step 2.6: SKIPPED (no external dependencies identified)** は新設依存に限る。既存Python 3.14.9 / pytest 9.2.0は実測し、上記baselineを実行した。Python/OS対応保証ではない。[VERIFIED: feature architecture:80,98; terminal実測]
- seam入力をTMPDIRへwrite_fileしようとしたが、plan-phase hookから「出す場所：.planning」と拒否された。ファイルを別位置へ迂回作成せず、JSONをstdinで `query research-plan --input /dev/stdin` に渡した。probeもstdin経由、コード・試験ファイルは編集していない。[VERIFIED: tool拒否結果およびterminal実測]
- research-planは両質問でcontext7を指示したが、ctx7 CLIは検出できず、本環境のdeferred catalogにもContext7ツールの記載がない。無承認インストールせず、公式Python文書を直接取得するfallbackを実行した。検索の空結果を資料不存在と扱わず、公式ページ本文を読んだ。[VERIFIED: command -v結果、web_extract/read_file結果]
- `classify-confidence --provider webfetch` はLOW（`--verified`でもLOW）。seam実装をReadするとwebfetchはprovider分類に登録されていない。実際のfallback資料照合について `--provider websearch --verified` を呼ぶとMEDIUM。外部資料・cacheはMEDIUMとし、package監査OKやContext7実行を偽装してHIGHにしない。[VERIFIED: active gsd-core/bin/lib/research-provider.cjs:20-35,46-67; classify-confidence出力]
- cacheキー `60fa0bdf95210d783074615b69c92899575a53abfe4e3c21f4c8cb2f8e8d7a2b` / `459b52573a432bcd01c45a66f345ef97285b2a7a3c1dd79838fafbd56700e0ae` にdigestをresearch-store putで保存した（source web/provider websearch/confidence MEDIUM/kind docs）。fresh researchとしてこのセッションで原典・実コード・挙動を照合し直した。[VERIFIED: research-plan / research-store結果]

## Sources

### Primary — HIGH（ローカルの正本と直接実測）

- `.planning/phases/06-r-6d12270f-wordfreq-2026/06-CONTEXT.md` — locked決定・裁量・Deferred、全読解。
- `.planning/REQUIREMENTS.md:12-13,24-25`、`.planning/STATE.md`、`.planning/ROADMAP.md:64-72`、`.planning/config.json` — 対象・制約・依存、全読解。
- `.planning/argonauts/r-6d12270f-prd.md` — PRD/OpenSpec/architecture結合入力、全読解。
- `_bmad-output/initiative-r-6d12270f/prd/prd-r-6d12270f.md`（本書のfeature PRD）、`_bmad-output/initiative-r-6d12270f/architecture-r-6d12270f/architecture-r-6d12270f.md`（feature architecture） — 全読解。
- `openspec/changes/r-6d12270f/specs/short-word-filter/spec.md`（OpenSpecの省略表記） — 全読解、受入例の正本。
- `openspec/specs/word-exclusion/spec.md:79-90` — 現行FILE必須・繰返し契約を読解。
- `_bmad-output/product/prd/prd-product.md`、`_bmad-output/product/architecture-product/architecture-product.md`（parent architecture） — 全読解、既存能力・AD。
- `wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`sources.py`、`formatters.py`、`pyproject.toml`、`tests/test_cli.py`、`tests/test_tokenizer.py`、`tests/test_aggregator.py` — 全読解、現行値の根拠。
- terminal: 現物parserの対照実験、Unicode抽出・長さprobe、pytest quick/full — 本セッション直接実測。

### Secondary — MEDIUM（公式外部資料、provider seam評価）

- https://docs.python.org/3.14/library/argparse.html — `store_true`、一意prefix、明示argv、conflict-handler。該当prefix節まで本文読解。
- https://docs.python.org/3.14/library/stdtypes.html#str.casefold — casefoldとUnicode code points。取得本文はbuiltins/stdtypesへ案内、該当節読解。
- https://docs.python.org/3.14/library/re.html — Unicode word characters、isalnumとunderscore。現物tokenizerで照合。
- https://asvs.owasp.org/ — 公式現行ASVS 5.0.0と公開日。
- https://cheatsheetseries.owasp.org/IndexASVS.html — 公式5.0.x分類、テンプレートの旧番号と区別。

### Tertiary — LOW

A1/A2は元PRD由来の未確認解釈として上記ログに限定。新しい外部技術推薦のLOW知識は採用しない。公式ページの明示的公開日がないものについて更新日を捏造しない。

## Metadata

| Area | Confidence | Reason |
|---|---|---|
| Standard stack | HIGH（現行事実）/ MEDIUM（外部API資料） | pyproject・実測バージョン・既存ソース。新規packageなし。 |
| Architecture | HIGH（契約と衝突の観測） | 新旧正本をRead、実parserで反証。衝突解決の意思決定は未取得。 |
| Pitfalls | HIGH（局所再現）/ MEDIUM（一般API） | Unicode/prefix実測、既存baseline、公式資料の照合。 |
| Planning readiness | **BLOCKED** | 新旧CLI契約の人間判断が必要。 |

**Research date:** 2026-12-03 JST。
**Valid until:** 固定TTLではなく、正本・現行parser・対象branchが変更されるまでのスナップショット。人の回答取得後はalias部分を必ず再調査する。運用保証ではない。
**Scope:** 研究artifactのみ。実装・試験の編集、remote write、kanban lifecycle変更、受入解除はしない。
