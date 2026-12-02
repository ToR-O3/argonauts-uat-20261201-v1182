# Phase 06: wordfreq 短い語の除外 - Research

**Researched:** 2026-12-03（`date -I` 実測）
**Domain:** Python標準ライブラリのローカルCLI、Unicode、pipes-and-filters
**Confidence:** MEDIUM（正本・現物・probeで局所契約を確認。外部fetchのseam評価はLOWとして別記）
**Disposition:** RESEARCH COMPLETE — 人のG2回答を反映して再調査。計画作成に進める。実装開始・依存phase受入の承認ではない。

<user_constraints>
## User Constraints (from CONTEXT.md)

<!-- DATA_e0f355ad_START -->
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

## Deferred Ideas
可変閾値、数字除外、辞書、形態素解析、GUI、外部連携、DB、常駐、認証、配布/CI版固定、性能上限と運用。将来を禁止する決定ではない。文書採用・索引更新は本計画工程では変更しない。
<!-- DATA_e0f355ad_END -->

上記は原文コピー。[VERIFIED: .planning/phases/06-r-6d12270f-wordfreq-2026/06-CONTEXT.md:13-47,69-71]。以下の「CONTEXT」はこのファイルを指す。
</user_constraints>

<!-- DATA_70c68404_START -->
## Summary

推奨は既存の正規化と計数の間へ、設計済みの `filter_short_words(tokens: Iterable[str]) -> Iterator[str]`、条件 `len(token) >= 2` を接続すること。CLIだけが有効時の接続を選び、**既存の `count_words(tokens, excluded)` 第二引数を保持する**。設計は新APIの予定であり、現行APIの実装済み能力ではない。[VERIFIED: _bmad-output/initiative-r-6d12270f/architecture-r-6d12270f/architecture-r-6d12270f.md:47-67,82-98; wordfreq/aggregator.py:7-16; wordfreq/__main__.py:115-128]

以前のBLOCKED原因は人の回答で解消した。G2の `"source_answer": "Provide context"` とnotes原文を本セッションで開き直した。元OpenSpecの `--exclude` / `--ex` を短語切替として成功させる期待値だけを上書きし、それ以外は維持する。標準parserへメモリ内で切替だけ追加すると、人の指定どおり完全一致の `--exclude FILE` はFILE機能、`--ex` は曖昧・終了2、一意な `--exclude-s` は短語切替となった。もう同じ問いを依頼者へ戻す必要はない。[VERIFIED: .argonauts-line/framework-answers.json:3-34; CONTEXT:33-37; openspec/changes/r-6d12270f/specs/short-word-filter/spec.md:27-29; 本セッションparser probe]

**Primary recommendation:** 単一parser＋純粋generatorの小さい縦断tracerを先頭に置き、Unicode・数字・CLI失敗/取得禁止・bytes互換の試験を拡張する計画にする。新しい依存・抽出方式・別alias機構は計画しない。これは計画分割の提案であって実装済みとの主張ではない。[VERIFIED: CONTEXT:39-47]

## Architectural Responsibility Map

| Capability | Primary tier | Secondary tier | Responsibility / evidence |
|---|---|---|---|
| 引数・help・version・接続・終了 | ローカルCLI | 標準argparse | `build_parser()` / `main()`。版の完全一致先行分岐はそのまま。[VERIFIED: wordfreq/__main__.py:14-20,73-130] |
| 本文・除外FILEの読取り | ローカル取得境界 | OSファイルI/O | `FileSource` / `ExclusionFileSource`。readのみ、失敗は `InputError`。[VERIFIED: wordfreq/sources.py:7-49] |
| 語抽出・正規化 | 純粋tokenizer | re / str | `re.compile(r"\w+", re.UNICODE)`、`word.casefold()`。[VERIFIED: wordfreq/tokenizer.py:6-22] |
| 短語選別・完全一致除外・頻度・top | 純粋aggregator | Counter / sorted | 新選別APIは予定、計数の `excluded` は既存値。[VERIFIED: feature architecture:47-51; wordfreq/aggregator.py:7-16] |
| text/JSON直列化 | 純粋formatter | json | `ensure_ascii=True`、末尾 `"\n"`。書込み・終了はCLI。[VERIFIED: wordfreq/formatters.py:5-13; wordfreq/__main__.py:128-130] |

ブラウザ、SSR、API、DB、CDN、外部サービスへ責務を割り当てない。「ローカルの1プロセス内で完結する」が親の明示契約。[VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:101-113]

## Project Constraints (from HERMES.md)

- 本セッションの存在確認は `HERMES.md`、`.hermes/HERMES.md`、`.hermes/skills`、`.agents/skills` がいずれも `ABSENT`。プロジェクト固有の追加指示を発見したとはしない。`query agent-skills gsd-phase-researcher --skills-only` は成功・空出力。[VERIFIED: 本セッションdiscovery結果]
- `"commit_docs": true`、`"branching_strategy": "none"`、`"nyquist_validation": true`、`"security_enforcement": true`、`"security_asvs_level": 1`、`"security_block_on": "high"` を維持する。[VERIFIED: .planning/config.json:3,13-20,21-55]
- 親の `AD-1`〜`AD-4` と既存除外機能の `AD-6` を維持。純粋段の相互import、CLI逆依存、共有状態、下位I/O/exit、第二引数の脱落は禁止。[VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:44-99]
- Phase04/05の `human_needed` を解除しない。STATEは `status: executing` と履歴のhuman待ちを保持し、親文書はPhase04の4件とPhase05の7件pendingを区別している。今回のbaselineで承認を代行しない。[VERIFIED: .planning/STATE.md:3-7,25-32,71-74; _bmad-output/product/prd/prd-product.md:106-108]
- 依頼の作業制約は `.planning` のみ書込み、branch `argonauts/line/r-6d12270f` 維持、remote writeなし、コード・試験の編集なし。既存dirtyはcallerのもの。[VERIFIED: 本タスク入力; 開始時git branch/status実測]

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|---|---|---|
| REQ-06 | `r-6d12270f/FR-101` — 固定2文字の任意短語除外 | `--exclude-short`、casefold後 `len(token) >= 2`、遅延API、CLI接続、SM-101。D-07の限定上書きで省略形oracleも確定。 |
| REQ-07 | `r-6d12270f/FR-102` — 数字も同じ長さ条件で保持 | `2026` の正しい頻度、数字の種類・混在・断片・未指定回帰、SM-102。数字判定や数値化は不要。 |

対応値 `REQ-06` / `REQ-07`、`Phase 06` / `Pending` はREQUIREMENTS定義。FR原文は「固定値2文字による短い語の除外を選んでファイルを集計できる」「数字だけであることを理由に語を除外せず集計できる」。[VERIFIED: .planning/REQUIREMENTS.md:12-13,24-25; _bmad-output/initiative-r-6d12270f/prd/prd-r-6d12270f.md:58-59,73-76]
</phase_requirements>

## Standard Stack

| Component | Version / exact current declaration | Use / evidence |
|---|---|---|
| Python標準argparse | 作業実測 `Python 3.14.9` | 既存単一parserを拡張。`type=int, default=10`、`choices=["text", "json"], default="text"` を維持。[VERIFIED: wordfreq/__main__.py:73-89; 本セッションversion実測] |
| re / str | 作業Python内蔵、追加依存なし | `r"\w+"` と `word.casefold()` を再利用。[VERIFIED: wordfreq/tokenizer.py:3-22] |
| collections / sorted | 作業Python内蔵 | `Counter(token for token in tokens if token not in excluded)`、`key=lambda wc: (-wc[1], wc[0])`。[VERIFIED: wordfreq/aggregator.py:2-16] |
| json | 作業Python内蔵 | `json.dumps(items, ensure_ascii=True) + "\n"`。[VERIFIED: wordfreq/formatters.py:10-13] |
| pytest（既存開発用） | 実測 `pytest 9.2.0`、宣言 `dev = ["pytest"]` | 単体・subprocess回帰。新しい版固定にしない。[VERIFIED: pyproject.toml:10-11; 本セッションversion実測] |
| 既存build backend | `requires = ["setuptools>=61"]`、`build-backend = "setuptools.build_meta"` | 今回はbuild/installも依存更新も要求しない。[VERIFIED: pyproject.toml:1-3; feature architecture:78-80] |

製品定義は `name = "wordfreq"`、`version = "0.1.0"`、`dependencies = []`。新規package推薦・導入がないので**Package Legitimacy Auditは非該当**。registry最新版・公開日を捏造せず、既存pytest等の実測版を保証範囲へ拡大しない。メタデータの欠落から特定Python版の非互換/互換は推定しない。[VERIFIED: pyproject.toml:5-11; feature architecture:78-80; CONTEXT:43-44]

固定決定の代替調査はしない。書記素ライブラリ、追加Unicode正規化、数値変換、別parser、可変閾値は採択範囲外。[VERIFIED: CONTEXT:15-22,37-47,69-71]

## Architecture Patterns

### Conceptual data flow（短語分岐は未実装の計画対象）

```text
argv → 既存version完全一致の先行選択 → version出力 / 失敗終端
     → 単一parser → help終端 / 引数エラー(stderr, 2)
                  → top正値・空の除外FILEを検証
                  → [--exclude FILE指定?] 除外取得 → 行正規化 → excluded
                  → 本文UTF-8取得 → 語抽出 → casefold
                  → [--exclude-short有効?] yes → 固定長選別 ─┐
                                            no ──────────┤
                  → count_words(tokens, excluded) ←───────┘
                  → top_words → text / JSON整形 → stdout, 0
取得失敗: 除外FILEはstderr/2、本文はstderr/1。結果stdoutなし。
外部境界: ローカルファイルとstdout/stderrだけ。新規サービスなし。
```

図の値 `0` / `1` / `2`、順序、`count_words(tokens, excluded)` は現行CLIと親AD-3/6、短語分岐はfeature AD-101/102による。[VERIFIED: wordfreq/__main__.py:92-130; _bmad-output/product/architecture-product/architecture-product.md:77-99; feature architecture:47-67,98]

### Component responsibilities / recommended structure

既存 `wordfreq.aggregator` に新関数、既存 `build_parser()` に切替、既存 `main()` に条件付き配線を置く。新しいモジュール階層・サービスは作らない。tokenizer、sources、formattersは現行契約の再利用先とし、短語処理を分散させない。[VERIFIED: feature architecture:51,67,98,104-107]

### Pattern 1 — normalized Iterableの純粋な遅延選別

正本APIは `filter_short_words(tokens: Iterable[str]) -> Iterator[str]`、条件は `len(token) >= 2`。既に正規化済みの語を受け、値・順序・重複を保存し、先行走査・再走査・共有状態・I/Oをしない。計画では生成時未消費、next時の必要分消費、単一走査、空、同一値重複、呼出し独立性、再casefoldなしを直接試験する。[VERIFIED: feature architecture:47-51]

既存 `OnceIterable` の `assert self.iterations == 1`、`source.yielded == tokens`、`excluded == original` は単一走査・非破壊の参考パターン。既存 `iter_tokens` 注入APIも維持する。[VERIFIED: tests/test_aggregator.py:31-54; tests/test_tokenizer.py:79-91]

### Pattern 2 — CLIだけが二つの除外を合成

短語切替の有無にかかわらず、正規化済み除外集合は既存 `count_words` 第二引数へ渡す。現行呼出し `count_words(iter_tokens(text), excluded)` を、短語化したtoken変数に置き換えるだけの接続として計画する。集合を新選別関数に渡したり、古い一引数のコード例へ戻したりしない。[VERIFIED: wordfreq/__main__.py:115-128; wordfreq/aggregator.py:7-11; parent architecture:95-99]

### Pattern 3 — standard parserを維持した限定契約更新

人のnotesは新機能全体の撤回ではない。`--exclude` / `--ex` が短語機能になる旧シナリオだけを不適用にする。既存 `--exclude FILE` は完全一致を優先し、欠落は `2`。曖昧なprefixは `2`、短語の一意なprefixは標準parserへ任せる。alias追加・独自走査・`allow_abbrev`無効化は禁止。[VERIFIED: .argonauts-line/framework-answers.json:24-34; CONTEXT:33-37; 本セッションprobe] [CITED: https://docs.python.org/3.14/library/argparse.html#argument-abbreviations-prefix-matching]

## Don't Hand-Roll

| Problem | Don't build | Use instead / evidence |
|---|---|---|
| 語と大小文字 | 自作Unicode分類、数字別抽出 | 現行 `iter_tokens`。`\w+` とcasefoldを再利用。[VERIFIED: wordfreq/tokenizer.py:6-22; OpenSpec:31-77] |
| 引数・help・曖昧prefix | argv事前書換え、alias分岐、別parser | 既存 `build_parser()` と `store_true`。[VERIFIED: feature architecture:63-67; CONTEXT:33-41] |
| 全件頻度と同数順 | early top、集合化、formatter内選別 | `count_words` → `top_words`。[VERIFIED: wordfreq/aggregator.py:7-16; OpenSpec:79-87] |
| JSON・空結果 | 手作りJSON、不要な末尾行 | 現行 `format_json` / `format_text`。[VERIFIED: wordfreq/formatters.py:5-13] |
| 除外FILE取得 | 短語用の別open経路 | 現行 `ExclusionFileSource` の通常性確認・非blocking・fd再確認を維持。[VERIFIED: wordfreq/sources.py:27-49] |

## Common Pitfalls

| Pitfall / warning sign | Avoidance / exact evidence |
|---|---|
| 旧BLOCKEDレポートを再利用し、解消済みの問いを繰り返す | G2 `Provide context` とnotesを上書き根拠としてPLANに残す。旧alias成功期待だけ除外。[VERIFIED: framework-answers.json:24-34; CONTEXT:33-37] |
| `--ex` がFILE機能の一意prefixだった既存観測を絶対互換と誤認 | 追加後は `ambiguous option: --ex could match --exclude, --exclude-short`、終了 `2` が承認済み。完全一致 `--exclude FILE` の意味は変えない。[VERIFIED: CONTEXT:35-37; parser probe] |
| 元の見た目・bytes・書記素で長さを測る | `ß`→`ss`、`ﬁ`→`fi`、`İ`→`i`+U+0307をcasefold後に測る。再抽出しない。[VERIFIED: OpenSpec:37-51; tokenizer.py:14-22; token probe] |
| 分解アクセントを勝手に合成 | `cafe`+U+0301+`s` は `cafe` と `s`。`cafés` と統合しない。[VERIFIED: OpenSpec:45-51; token probe] |
| `isdigit()` / decimal限定 / NFKCを追加 | `7 12 2026 2026 ２０２６ ١٢ ²` を既存抽出のまま扱い、数値化しない。[VERIFIED: OpenSpec:61-77] |
| top後除外・重複消去 | `a a a bb bb cc` の `--top 2` は `bb` 2、`cc` 1。選別は計数前。[VERIFIED: OpenSpec:79-87; feature architecture:51] |
| 第二引数を落とす | 短語とFILE除外の併用・未指定回帰を追加し、`excluded` 集合の接続を確認。[VERIFIED: wordfreq/__main__.py:115-127; parent architecture:95-99] |
| helpが全解析失敗を抑制するよう作る | `--top 0 --help` はhelp、先行 `--top abc` / `--format xml` / `--exclude-short=2` は `2`。既存parser順序を守る。[VERIFIED: OpenSpec:135-155; parser probe] |
| JSONをloadsだけで検査する | strict bytes、ASCII escape、空text、`[]\n` を照合。空白・改行・escapeも契約。[VERIFIED: OpenSpec:89-103; tests/test_cli.py:24-28] |
| baseline合格を新機能のGREENと呼ぶ | 現行parserは `--exclude-short` を未認識、新APIは予定。既存baselineと将来のRED→GREENを別記。[VERIFIED: wordfreq/__main__.py:73-89; feature architecture:82-84; parser probe] |

## Code Examples（研究probeと接続契約。製品実装ではない）

以下の値は正本に明記された `"--exclude-short"`、`action="store_true"`、`default=False`、`args.exclude_short`。`build_parser()` は現行公開定義。最後の行は実行したメモリ内parser追加の核で、コードファイルのparserは変えていない。[VERIFIED: feature architecture:67; wordfreq/__main__.py:73-89]

```python
from wordfreq.__main__ import build_parser
parser = build_parser()
parser.add_argument("--exclude-short", action="store_true", default=False)
```

明示argvの `parse_args()` は公式にある検証手段。[CITED: https://docs.python.org/3.14/library/argparse.html#beyond-sys-argv]

本セッションprobeで再現した期待値（架空名 `input.txt` / `stop.txt` は実験入力。ファイル取得なし）:

| argv | 追加後の実測（新機能本体の実行ではない） |
|---|---|
| `input.txt --exclude stop.txt` | `exclude='stop.txt'`, `exclude_short=False` |
| `input.txt --exclude` | `2`、`argument --exclude: expected one argument` |
| `input.txt --ex` または `input.txt --ex stop.txt` | `2`、`ambiguous option: --ex could match --exclude, --exclude-short` |
| `input.txt --exclude-short` / `input.txt --exclude-s` | `exclude=None`, `exclude_short=True` |
| `input.txt --exclude-short --exclude stop.txt` | `exclude='stop.txt'`, `exclude_short=True` |
| `input.txt --exclude-short --exclude-short` | `exclude_short=True` |
| `--exclude-short 2` | `filename='2'`, `exclude_short=True` |
| `--exclude-short 2 file.txt` | `2`、`unrecognized arguments: file.txt` |
| `input.txt --exclude-short=2` | `2`、`argument --exclude-short: ignored explicit argument '2'` |
| `missing.txt --exclude-short --top 0 --help` | help、stdoutあり、stderr空、`0` |
| `missing.txt --exclude-short --top abc --help` | stdout空、int解析失敗、`2` |
| `missing.txt --exclude-short --format xml --help` | stdout空、choices解析失敗、`2` |
| `missing.txt --exclude-short=2 --help` | stdout空、明示値解析失敗、`2` |

[VERIFIED: 本セッションterminal parser probe; 値の根拠は CONTEXT:27-41; wordfreq/__main__.py:79-88; OpenSpec:111-155]。`filename='2'` の成功はparseだけであり、ファイル `2` の存在・読取成功を主張しない。

tokenizerの実測も再実行した。`ß ﬁ SS FI` → `ss/fi/ss/fi`（各len `2`）、`İ I` → `i\u0307`（`2`）/`i`（`1`）、`é e\u0301` → `é` / `e`（各 `1`）、`cafe\u0301s cafés` → `cafe`（`4`）/`s`（`1`）/`cafés`（`5`）。数字入力は抽出後も `7` / `12` / `2026` / `2026` / `２０２６` / `١٢` / `²` のまま。これは新選別関数の合格ではない。[VERIFIED: wordfreq/tokenizer.py:6-22; 本セッションTOKEN_PROBE; OpenSpec:37-77]

## State of the Art

| Earlier / current | Present finding | Planning impact / evidence |
|---|---|---|
| 前回BLOCKED / 人の回答後 | G2 `Provide context` のnotesによりalias衝突を限定解決 | 短語aliasとしての `--exclude` / `--ex` の旧期待値だけ不適用。[VERIFIED: framework-answers.json:24-34; CONTEXT:33-37] |
| feature設計の予定 / 現行FILE除外 | 新APIは予定、既存CLIは第二引数付き計数 | 一引数に戻さない。[VERIFIED: feature architecture:51,84; wordfreq/__main__.py:127] |
| 作業Python / 取得公式ページ | `Python 3.14.9` 実測、版指定ページ表題は `Python 3.14.10 documentation` | `/3` は本セッションでは3.15の内容も返した。作業版と公式文書版を分離し更新・対応保証を作らない。[VERIFIED: 本セッションversion/web_extract結果] |
| ASVSテンプレートの旧番号 / 公式分類 | 現行公式は `ASVS 5.0.0`、`Published 30 May 2025` | security節は現行番号を使い、CLIのWeb認証を主張しない。[CITED: https://asvs.owasp.org/; https://cheatsheetseries.owasp.org/IndexASVS.html] |

## Validation Architecture

### Test framework / baseline

configの `"nyquist_validation": true` により本節を含める。[VERIFIED: .planning/config.json:21-26]

| Property | Value / observed evidence |
|---|---|
| Framework | `pytest 9.2.0` 実測、`dev = ["pytest"]` は既存未固定。[VERIFIED: pyproject.toml:10-11; terminal] |
| Config | `pyproject.toml` はbuild/project/setuptoolsの現行定義。今回の起動はCLI指定。[VERIFIED: pyproject.toml:1-14; terminal] |
| Pure baseline | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_tokenizer.py -q -p no:cacheprovider` → **`41 passed in 0.04s`**。[VERIFIED: 本セッションpytest結果] |
| Quick baseline | 下記Quick → **`353 passed in 14.99s`**。既存API/CLI回帰であり新機能の合格ではない。[VERIFIED: 本セッションpytest結果] |
| Full suite | 本セッション未実行。過去の `609` は親の報告であって今回の実測にしない。[VERIFIED: _bmad-output/product/prd/prd-product.md:108] |

以下は計画で使うコマンド提案。テストtemporary出力を `.planning` 配下に限定し、実際のQuickでもこの指定を使用した。将来の実行時は専用basetempであることを確認する（pytestがその配下を削除して再作成するため）。[VERIFIED: 本セッションQuick実行; tests/test_cli.py:33-46,53-62 のtmp_path利用] [ASSUMED: 将来のsamplingコマンド/分割は提案]

```bash
mkdir -p .planning/research/06-test-tmp
# Quick: このセッションで実行済み
TMPDIR="$PWD/.planning/research/06-test-tmp" PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_tokenizer.py tests/test_cli.py -q -p no:cacheprovider --basetemp="$PWD/.planning/research/06-test-tmp/pytest"
# Full: 将来の検証用。このセッションでは未実行
TMPDIR="$PWD/.planning/research/06-test-tmp" PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider --basetemp="$PWD/.planning/research/06-test-tmp/pytest-full"
```

### Phase Requirements → Test Map（新試験は今後作成）

| Req | Behavior | Type | Automated command（共通で上記env/temporary指定） | Exists? |
|---|---|---|---|---|
| REQ-06 | 固定境界、空、順序・重複、遅延、単一走査、非破壊、再正規化なし | unit | `python3 -m pytest tests/test_aggregator.py -q -p no:cacheprovider` | ファイルあり。新API試験はWave 0追加 |
| REQ-06/07 | casefold・結合文字・Unicode数字・混在・断片 | unit + integration | `python3 -m pytest tests/test_tokenizer.py tests/test_aggregator.py -q -p no:cacheprovider` | 既存ファイルあり。新シナリオは追加 |
| REQ-06/07 | 有効/無効/重複、top、両形式、空、help、失敗、取得禁止 | subprocess + boundary spy | `python3 -m pytest tests/test_cli.py -q -p no:cacheprovider` | 既存ファイルあり。短語ケースは追加 |
| REQ-06 | 完全一致FILE、FILE不足、曖昧prefix、短語一意prefix、両切替併用 | integration | 同CLIコマンド | D-07に従う新oracleを追加、BLOCKEDではない |
| 両REQ / 親 | version・FILE除外・既存取得/出力 | regression | `python3 -m pytest tests -q -p no:cacheprovider` | 既存あり。今回Full未実行 |

試験構造は既存の `OnceIterable`、`run_cli_bytes` の `capture_output=True, timeout=10`、monkeypatchによる取得禁止を再利用できる。[VERIFIED: tests/test_aggregator.py:31-54; tests/test_cli.py:17-28,506-539]。上記テストマップは将来の追加提案であり、既存coverageがREQ-06/07を満たすとの主張ではない。[ASSUMED: 試験分割案]

### 全OpenSpecシナリオの計画入口

以下の名称・値は正本を開き直して照合した。**27-29行の省略形だけ**G2で上書きし、それ以外は厳密stdoutを含めて維持する。[VERIFIED: openspec/changes/r-6d12270f/specs/short-word-filter/spec.md:15-155; framework-answers.json:34]

| 正本のScenario群 | Lines | 将来の検証 |
|---|---|---|
| 固定値の境界と頻度 / 未指定時の互換性 / 重複した切替 | 15-25 | 両形式、有効/無効/反復、頻度と順序 |
| 一意な省略形 | 27-29 | 人の上書き: `--exclude FILE` 保持、欠落/曖昧 `2`、短語完全形と一意prefix成功 |
| casefoldで長くなる語 / casefoldで結合文字が加わる語 | 37-43 | `ß ﬁ SS FI`、`İ I`、正規化後のみlen |
| 合成済みと分解済みのアクセント / 語中の分解済みアクセント | 45-51 | 再抽出・合成なし、分割境界 |
| 1文字の漢字と仮名 / アンダースコア | 53-59 | `猫、犬 あ` 全除外、`_ __ a_b` 境界 |
| 数字の種類と境界 / 混在語と数表記の断片 / 未指定なら1文字の数字も算入 | 67-77 | 表記別頻度、混在、`1,000` / `3.14` の断片、未指定 |
| 除外後の上位選択 | 85-87 | 表示枠が減らない |
| 残った語の順序とtext形式 / JSON形式 / 非ASCII語のJSON形式 | 89-99 | strict bytes・stderr・終了値、非ASCII escapeと改行 |
| 全語除外または空入力 | 101-103 | 空・記号・全除外 × text/json、`[]\n` |
| 値を付けた切替を拒否 / 空白で区切った数値と入力ファイル / 数値だけのファイル名 | 111-121 | 明示値拒否、余剰時取得禁止、ファイル名 `2` 成功/失敗 |
| 既存の不正引数 / 引数エラーと入力失敗の重複 / 入力取得失敗 | 123-133 | 引数検査先行、ファイル識別診断、stdoutなし |
| ファイルなしでヘルプ確認 / 短縮ヘルプと入力失敗の回避 | 141-147 | 意味説明と取得禁止 |
| ヘルプと解析後の不正値 / ヘルプに到達する前の解析エラー | 149-155 | helpとtop正値検査、parse失敗の優先差 |

strict oracleの例は `1\t12\n1\taa\n1\tbb\n`、`[{"word": "12", "count": 1}, {"word": "aa", "count": 1}, {"word": "bb", "count": 1}]\n`。JSON非ASCIIは `[{"word": "2026\u5e74", "count": 1}, {"word": "\uff12\uff10\uff12\uff16", "count": 1}]\n`。テストはproduction formatterから期待値を作らない。[VERIFIED: OpenSpec:89-103; tests/test_cli.py:115-120]

### Sampling / Wave 0 gaps

- **Per task:** 対象unit＋Quick。**Per wave:** Full。**Phase gate:** Fullと新シナリオ追跡・独立検証。これは計画上の提案であり、将来の所要時間保証ではない。[ASSUMED: sampling提案]
- **Wave 0:** 新関数試験と短語CLI試験、Unicode・数字・bytes・失敗/help・FILE併用・D-07上書きoracleを追加するタスクが必要。既存frameworkの再導入は不要（実測起動済み）。新試験・実装は本調査で変更していない。[VERIFIED: 本セッションpytestとgit差分; feature architecture:84,111; ASSUMED: 追加試験の分割提案]
- 先頭planは固定閾値・数字 `2026`・両形式・既存除外集合を通す縦断tracerとし、その後境界/回帰を拡張する分割を推奨。詳細waveとファイル分割はplanner裁量。[ASSUMED: 計画分割提案; VERIFIED: CONTEXT:46-47]

## Security Domain

設定は `"security_enforcement": true`、`"security_asvs_level": 1`、`"security_block_on": "high"`。これはレビュー方針でありASVS認証/準拠済みの証拠ではない。[VERIFIED: .planning/config.json:50-52]。公式ASVSの対象はWeb applications / Web services。本phaseはCLIの脅威に絞った適用性整理とし、Web準拠・認証を主張しない。[CITED: https://asvs.owasp.org/]

### Applicable ASVS categories（現行5.0.x概念）

| Category | Applies | Standard control / scope rationale |
|---|---|---|
| V2 Validation and Business Logic | はい、CLIへの適用として | argparseの型/choices、top正値、固定長条件。 |
| V5 File Handling | 既存読取境界の維持 | strict UTF-8、FILE役割別失敗、除外通常性確認を変更しない。 |
| V6 Authentication | 新設しない | ローカル1プロセス契約。 |
| V7 Session Management | 新設しない | session/API/常駐を追加しない。 |
| V8 Authorization | アプリ認可は追加なし | 既存OS読取り権限を迂回しない。 |
| V11 Cryptography | 新規暗号なし | 独自暗号や秘密管理を新設しない。 |

番号・名称は公式索引に照合した。テンプレートの旧 `V2 Authentication` / `V3 Session Management` / `V4 Access Control` / `V5 Input Validation` / `V6 Cryptography` を現行5.0の番号として流用しない。[CITED: https://cheatsheetseries.owasp.org/IndexASVS.html]。適用範囲はローカル契約と実コードに基づく。[VERIFIED: parent architecture:98-113; wordfreq/__main__.py:109-130; wordfreq/sources.py:19-49]

### Threat patterns / STRIDE lens（設計レビュー項目）

| Threat | Lens | Mitigation / future verification |
|---|---|---|
| alias意味の乗っ取り | Tampering | G2限定上書きを保持。完全一致FILE機能と新短語切替を別試験。[VERIFIED: CONTEXT:33-37] |
| 不正argvで不要ファイル取得 | Information disclosure | parse/top/空FILE検証後のみ取得。help・不正引数時の禁止spy。[VERIFIED: wordfreq/__main__.py:109-123; tests/test_cli.py:506-539] |
| 除外特殊ファイル待機・競合 | Denial of service | `stat.S_ISREG`、`os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)`、fd再確認を保持。[VERIFIED: wordfreq/sources.py:34-47] |
| 失敗診断に結果混入 | Information disclosure | stderr診断・結果stdoutなし・役割別終了値を照合。[VERIFIED: wordfreq/__main__.py:119-129] |
| 選別の先行消費・不要コピー | Denial of service | 単一走査・先行走査なし。既存の `source.read()` / `findall` による全件取得を完全streamingと称さず、性能上限も新設しない。[VERIFIED: feature architecture:51; wordfreq/sources.py:19-22; wordfreq/tokenizer.py:9-11; CONTEXT:69-71] |

追加の保持期間・規制・監査・公開保証を作らない。[VERIFIED: _bmad-output/product/prd/prd-product.md:90-98]

## Assumptions Log

| ID | Claim | Risk / disposition |
|---|---|---|
| A1 | [ASSUMED] 任意選択・未指定時互換性は元依頼の解釈であり、OQ-101/102の回答による追加承認とはしない。 | 来歴と「仕様確定時に再確認」を引き継ぐ。今回確認済みへ昇格させない。lockedな任意切替の技術調査を妨げる新しい問いではない。[VERIFIED: feature PRD:92-102; feature architecture:115-117; CONTEXT:15-16] |
| A2 | [ASSUMED] 周辺機能の対象外整理は今回限り。将来の追加禁止ではない。 | 追加要求時に再確認。[VERIFIED: feature PRD:95; CONTEXT:69-71] |
| A3 | [ASSUMED] 既存テストファイルへの追加、tracer先行、sampling/wave分割を推奨する。 | planner裁量。未作成試験を存在済みとしない。必要に応じ分割し、将来の時間保証をしない。[VERIFIED: CONTEXT:46-47] |

外部資料は下記seamの保守的LOW評価を明記し、未確認API知識をlockedへ昇格させない。局所挙動は現物とprobeで別途反証した。[VERIFIED: 本セッションprobe/classify-confidence結果]

## Open Questions

1. **計画を止める新規技術的未決はない。** 旧aliasの問いは `Provide context` / notes / D-07で解決済み。同じ質問を繰り返さず、PLANにも上書きの出典を入れる。[VERIFIED: framework-answers.json:24-34; CONTEXT:33-37]
2. **A1の採用判断の来歴は残る。** 任意選択を追加承認済みとせず、元PRDの再確認事項として後続へ渡す。閾値・数字・解消済みaliasを再質問しない。[VERIFIED: feature PRD:94,101-102; CONTEXT:15-16,33-37]
3. **既存phaseの受容と鮮度は別管理。** ROADMAPは `REQ-06, REQ-07`、`Depends on: Phase 5`。研究は計画可能性だけを報告し、Phase04/05人間待ち・実行遷移を変更しない。[VERIFIED: .planning/ROADMAP.md:64-72; .planning/STATE.md:25-32,71-74; parent architecture:152-154]

## Research Execution / Confidence

- 必須のroleと参照指示、CONTEXT、REQUIREMENTS、STATE、config、ROADMAP、結合PRD、個別PRD/OpenSpec/featureと親architecture、現行コードと既存試験を本セッションで開き直した。旧RESEARCHは履歴として読んだだけで、新セッションの証拠として流用していない。[VERIFIED: 本セッションread_file結果]
- `query init.phase-op 06` は `"phase_number": "06"`、`"commit_docs": true`。`graphify status` は `"disabled": true`。graph有効化・生成はしなかった。[VERIFIED: 本セッションGSD出力]
- research-plan入力はJSONを `--input /dev/stdin` で渡し、両質問ともprovider `"context7"` を得た。ツール探索に該当がなく、`command -v ctx7` も空。インストールせず、許可された公式Python文書のweb_extract fallbackを使用した。[VERIFIED: 本セッションresearch-plan/tool discovery/terminal/web_extract出力]
- 初回のversion/classificationとprobeをまとめたinline `python3 -c` / heredoc実行は安全guardで拒否された。設定を変更せず、許可範囲 `.planning` 内のresearch-only probeファイルに分けて実行した。製品parserへの追加はメモリ内だけで、mainやファイル取得は呼んでいない。[VERIFIED: 本セッションguard結果、research-probe実行]
- `classify-confidence --provider webfetch` は `LOW`。比較照会した `--provider websearch --verified` は `MEDIUM` だが、実際は検索providerで取得していないためcacheの最終providerは `webfetch`、confidenceは `LOW` に揃えた。seamは `context7`/`ref`、web系等を分類し、未知providerは `none` にする。[VERIFIED: active gsd-core/bin/lib/research-provider.cjs:15-35,46-67; 本セッションseam出力]
- cache key `4010096cbf14647ecdd59e1e678f5dc7b1f649c1e868cf32cbd46e6c594dc83f` と `ef23157ec7a43f572bebe9c9fde1c661e1c345b61ff3604e07aa47e96b0121c1` を `research-store put` で更新。最終値は `source=web`, `provider=webfetch`, `confidence=LOW`, `kind=docs`。Context7を実行したと偽らず、provider評価の制限と公式本文の出典を両方残す。[VERIFIED: 本セッションresearch-plan/research-store出力]
- **Step 2.6: SKIPPED (no external dependencies identified)** は新設依存について。既存Python/pytestは実測起動した。package install、サービス、対応版保証は追加しない。[VERIFIED: feature architecture:78-80,98; 本セッションversion/pytest結果]

## Sources

### Primary — opened anew / local direct evidence

- `.planning/phases/06-r-6d12270f-wordfreq-2026/06-CONTEXT.md:13-47,69-71` — locked決定・裁量・Deferred。略記「CONTEXT」。
- `.argonauts-line/framework-answers.json:3-34` — G2回答、`Provide context`、notes。略記「framework-answers.json」。
- `.planning/REQUIREMENTS.md:12-13,24-25`、`.planning/ROADMAP.md:64-72`、`.planning/STATE.md:25-32,71-74`、`.planning/config.json:21-55` — 対象・依存・未受容・設定。
- `.planning/argonauts/r-6d12270f-prd.md:1-391` — 結合入力。aliasの限定上書き以外は保持。
- `_bmad-output/initiative-r-6d12270f/prd/prd-r-6d12270f.md:52-107` — 略記「feature PRD」。FR、SM、仮定。
- `_bmad-output/initiative-r-6d12270f/architecture-r-6d12270f/architecture-r-6d12270f.md:34-119` — 略記「feature architecture」。API・所有・stdlib・予定と承認境界。
- `openspec/changes/r-6d12270f/specs/short-word-filter/spec.md:1-155` — 略記「OpenSpec」。受入例。27-29行だけ人の回答を優先。
- `openspec/specs/word-exclusion/spec.md:79-98` — 既存FILE指定・繰返し・欠落・空FILE。
- `_bmad-output/product/prd/prd-product.md:62-108`、`_bmad-output/product/architecture-product/architecture-product.md:44-120,152-156` — 後者の略記「parent architecture」。既存ADと人間待ち。
- `wordfreq/__main__.py:1-134`、`wordfreq/aggregator.py:1-16`、`wordfreq/tokenizer.py:1-29`、`wordfreq/formatters.py:1-13`、`wordfreq/sources.py:1-49`、`pyproject.toml:1-14` — 現物定義。
- `tests/test_aggregator.py:1-121`、`tests/test_tokenizer.py:1-91`、`tests/test_cli.py:1-1154` — 既存試験とhelpers。
- 本セッションterminal — parser対照、TOKEN_PROBE、Python/pytest版、純粋41件とQuick353件のbaseline。Full・新機能合格は未主張。

### Official documentation — CITED / actual fetch seam LOW

- https://docs.python.org/3.14/library/argparse.html#action — store_true、False既定。
- https://docs.python.org/3.14/library/argparse.html#argument-abbreviations-prefix-matching — 一意prefix、曖昧error。
- https://docs.python.org/3.14/library/argparse.html#beyond-sys-argv — 明示argvのparse。
- https://docs.python.org/3.14/builtins/stdtypes.html#text-sequence-type-str / #str.casefold — Unicode code points、casefoldの拡張。fallback本文の該当節も開いた。
- https://docs.python.org/3/library/re.html — Unicode `\w` とisalnum/underscore。版指定ページも開いたが短い抽出だったため、現物tokenizer probeで境界を検証した。
- https://asvs.owasp.org/ / https://cheatsheetseries.owasp.org/IndexASVS.html — Web対象、5.0.0、現行カテゴリ。

公式ページの明示的公開日がない箇所の更新日は主張しない。raw CPythonの旧 `Doc/library/stdtypes.rst` は404だったが、公式ページが示した移動先 `builtins/stdtypes` 本文でstr/casefoldを確認した。不在メタデータを互換性の否定材料にはしない。[VERIFIED: 本セッションweb_extract/read_file結果]

## Metadata

| Area | Confidence | Reason |
|---|---|---|
| Standard stack | HIGH（現物）/ LOW（fetch seam） | 現行定義・実測版、公式資料は実取得provider評価を保持。新packageなし。 |
| Architecture | HIGH（局所契約・直接照合） | 親/featureの実文書・現物API・G2限定変更を確認。 |
| Pitfalls | HIGH（probe範囲）/ LOW（外部fetch seam） | parserとUnicodeを再現。実装本体・新試験は今後。 |
| Overall planning readiness | MEDIUM / COMPLETE | 旧停止理由は人が解決。計画可能。A1来歴と既存受入保留は維持。 |

**Valid until:** この正本・人の限定上書き・現行parserが変わるまでのsnapshot。保証期間ではない。
**Scope:** 単一RESEARCH成果物。製品コード・試験の変更、remote write、ボード遷移、実行への移行、既存human-needed解除を含まない。
<!-- DATA_70c68404_END -->
