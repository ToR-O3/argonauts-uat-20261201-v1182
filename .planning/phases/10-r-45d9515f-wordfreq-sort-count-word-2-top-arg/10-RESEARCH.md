# Phase 10: wordfreq 結果の並び順選択 — Research

<user_constraints>
## User Constraints (from CONTEXT.md)

以下は最新CONTEXTの決定・裁量・対象外の原文転記。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:13-34,56-58]

DATA_340a97e4_START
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

## Deferred Ideas
新出力形式・新入力源・GUI・外部サービス・locale照合・自然順・追加Unicode正規化・性能上限・streaming・監視・認証・配布/対応環境固定・親文書の更新は対象外。READMEのFR-105はdeferしない。
DATA_340a97e4_END
</user_constraints>

## Summary

**Primary recommendation:** 選択と表示順を分離し、既存の上位選択の直後へ純粋な並び替え段を一度だけ接続する。割合・最小件数・除外・版先行分岐を置換しない。これは新しい設計選択ではなく固定契約の実装調査である。契約原文の抜粋を以下に集約する。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-61]

DATA_7181b029_START
- 公開追加API原文：`order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]`。原文「どちらも新しいリストを返し」「CLIは既存 `top_words(counts, n)` の結果に対して一度だけ呼ぶ」。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-49]
- 最新回答原文：「Q5・方針E（マージ済みの機能を優先し、ぶつかる場面だけを狭く改訂する。ほかの仕様は変えない）」。「--percent を指定した時は、マージ済みの割合の列とキー（件数・百分率・語、word・count・percentage）をそのまま保ち、その並びにだけ --sort を適用する」。「同じ見出しを新しく作らず、既存の「## 使い方」節に --sort count と --sort word の説明と例を書き足す。既存の本文は消さない。」。[VERIFIED: .argonauts-line/framework-answers.json:34]
DATA_7181b029_END

**C-01/C-02/C-03は解消済み。** 更新されたCONTEXTの出力規範とREADME配置を正として、古いPRD/spec/spineの衝突箇所だけを限定して読む。回答待ちや再質問を計画のブロッカーに戻さない。親文書そのものは変更しない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:22,29,31] [VERIFIED: .argonauts-line/framework-answers.json:34]

現行実装には割合と閾値が既に接続されている。最も見逃しやすい作業は、上位選択リストとformatter入力リストの同一性を要求する旧wiring試験を、新段の一回接続・非破壊・新リストを観測する形へ更新すること。外部bytes oracleを弱める理由にはしない。[VERIFIED: wordfreq/__main__.py:153-160] [VERIFIED: tests/test_cli.py:589-622,1127-1154]

## Architectural Responsibility Map

以下の責務割当はローカルCLIの段に適用する。Web/API/DB tierを新設する提案ではない。原文の所有規則は、親の「合成は `wordfreq.__main__` のみが所有する」「正規化はtokenizer、件数と並び順はaggregator、直列化はformattersに属する」。[VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:61-80]

| Capability | Primary Tier | Secondary Tier | Rationale |
|---|---|---|---|
| 引数・help・診断・終了・合成 | ローカルCLI entrypoint | sourcesは取得のみ | I/O・順序検証を唯一の境界へ集約する。 |
| 抽出・casefold | tokenizer純粋段 | — | 既存の語の定義をorderで再解釈しない。 |
| 短語選別・計数・最小件数・上位選択・表示順 | aggregator純粋段 | CLIは呼出し合成のみ | 選択と並びを同じ所有tier内で分離する。 |
| 全語分母の保持 | CLIの呼出しローカル値 | formatterは割合投影のみ | 表示順変更後に分母を取り直さない。 |
| text/JSON直列化 | formatters純粋段 | CLIはstdout書込みのみ | どちらも共通リストを順序保持して反復する。 |
| 利用説明 | READMEの既存日本語使い方節 | 実CLI/subprocess試験 | 既存本文・最初の除外例・英語Usageを保存する。 |

根拠：親AD-1〜4、AD-9および最新D-04/D-05/D-10。上表はそれらを満たす計画上の割当である。[VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:61-107,143-153] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:19-29]

<phase_requirements>
## Phase Requirements

識別子の原文は下表第2列。要求本文の所有元はfeature PRDである。READMEの「新設」だけは最新回答で既存節追記へ読み替える。[VERIFIED: .planning/REQUIREMENTS.md:26-30] [VERIFIED: _bmad-output/initiative-r-45d9515f/prd/prd-r-45d9515f.md:58-64] [VERIFIED: .argonauts-line/framework-answers.json:34]

DATA_e38b7670_START
| ID | Description | Research Support |
|---|---|---|
| REQ-17 | `r-45d9515f/FR-101`：受入試験の実施者は、`--sort count` を指定するか `--sort` を省略して、従来の頻度順で結果を受け取れる。 | countはコピーして順序保持。割合有無・両形式の省略/count bytes比較と入力失敗回帰。 |
| REQ-18 | `r-45d9515f/FR-102`：受入試験の実施者は、`--sort word` を指定して、結果を単語の辞書順で受け取れる。 | 正規化済み単語キーのsorted、新リスト、Unicode・空結果・割合を含む順序確認。 |
| REQ-19 | `r-45d9515f/FR-103`：受入試験の実施者は、`--top` と `--sort` を併用して、従来の方法で選ばれた上位結果を指定した並び順で受け取れる。 | 閾値→上位選択→order。一回接続、集合保存、既定・同数境界・過大・下限。 |
| REQ-20 | `r-45d9515f/FR-104`：受入試験の実施者は、`--help` で並び順の選択方法を確認できる。 | 同じparserへchoices/store追加。必要説明・help順序・取得非到達を照合する。 |
| REQ-21 | `r-45d9515f/FR-105`：受入試験の実施者は、README.mdの使い方で`--sort`の説明と使用例を確認できる。 | 既存日本語節へ追記。重複見出し禁止、本文保存、両コマンドの実行bytes比較。 |
DATA_e38b7670_END
</phase_requirements>

## Project Constraints (from HERMES.md)

ルートHERMESおよびconfig指定先の読取りはFile not found、両project skillsディレクトリの読取りもFile not foundだった。agent-skills queryは成功・出力空。追加のactionable directiveは発見されなかったという観測であり、未知の上位設定の不存在を保証するものではない。[VERIFIED: 本セッション read_file / query agent-skills の実出力]

DATA_5b3e892f_START
- config原文：`"agent_skills": {}`、`"claude_md_path": "./.hermes/HERMES.md"`、`"branching_strategy": "none"`、`"commit_docs": true`。[VERIFIED: .planning/config.json:3,13-19,65-66]
- Phase依存の原文：`**Depends on:** Phase 9`。この研究は依存を完了扱いへ書換えない。[VERIFIED: .planning/ROADMAP.md:118-126]
- 親PRD原文：「旧Phase04〜07の保存未受容記録を本依頼の停止理由にはしない」「本更新から旧記録や OQ-4 の採択を推定・書換えすることもしない」。過去受入を研究で解除せず、今回の計画をそれだけで停止もしない。[VERIFIED: _bmad-output/product/prd/prd-product.md:150-152]
DATA_5b3e892f_END

## Standard Stack

DATA_0ac282d0_START
| Component | Existing declaration / observed version | Plan usage / provenance |
|---|---|---|
| Python | 実測 `Python 3.14.9`、`python`と`python3`で同じ表示 | 今回動いた作業環境に限る。対応版の保証ではない。[VERIFIED: 本セッション terminal version出力] |
| wordfreq | `name = "wordfreq"`、`version = "0.1.0"`、`dependencies = []` | パッケージ定義・依存を変更しない。[VERIFIED: pyproject.toml:5-8] |
| build | `requires = ["setuptools>=61"]`、`build-backend = "setuptools.build_meta"` | 既存宣言の記録のみ。再導入・更新・版固定をしない。[VERIFIED: pyproject.toml:1-3] |
| pytest | `dev = ["pytest"]`、実測 `pytest 9.2.0` | 既存単体/CLI subprocess試験を継続。[VERIFIED: pyproject.toml:10-11] [VERIFIED: 本セッション terminal pytest --version出力] |
| argparse | `import argparse`、既存 `_PercentArgumentParser` | store/choicesを単一parserへ追加し、割合だけの厳密名処理を保持。[VERIFIED: wordfreq/__main__.py:2,73-94] |
| 組込みsorted/list | 公式原文 `sorted()` は「builds a new sorted list」、`list.sort()` は「modifies the list in-place」 | wordはkeyで新リスト、countはコピー。in-placeは使わない。[CITED: https://docs.python.org/3.14/howto/sorting.html] |
| 標準re/Counter/json | `_WORD_RE = re.compile(r"\w+", re.UNICODE)`、`return word.casefold()`、`from collections import Counter`、`import json` | 既存抽出・計数・直列化を再利用。[VERIFIED: wordfreq/tokenizer.py:3-22] [VERIFIED: wordfreq/aggregator.py:2-4] [VERIFIED: wordfreq/formatters.py:2] |
DATA_0ac282d0_END

**Installation / Package Legitimacy Audit:** 新規導入なし。新しいパッケージ・starter・最新版の推奨はしないため、インストール向けlegitimacy gateは非該当。既存ビルド/開発依存を今回採択した最新版と扱わない。メタデータの欠落をPythonの対応・非対応の証拠にしない。D-12の禁止と現物宣言を区別する。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:31] [VERIFIED: pyproject.toml:1-14]

**Alternatives:** 固定決定に対する別ライブラリ・locale・自然順・追加正規化の比較採択は行わない。選択肢は裁量である試験の配置とパラメータ化だけに限定する。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:17,33-34,58]

## Architecture Patterns

### Processing-flow diagram

現行の合成全体を保ち、上位選択とformatter分岐の間のorderだけを追加予定として示す。外部境界はローカルファイル、stdout、stderrである。既存版分岐はparseより前に残す。[VERIFIED: wordfreq/__main__.py:116-162] [VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-61,88]

```mermaid
flowchart TD
    A[argv] --> V{既存の完全一致版先行分岐}
    V -->|版| VO[版取得と出力 または診断]
    V -->|通常| P[単一parser 型とchoices]
    P -->|help到達| H[静的help stdoutで終了]
    P -->|不正| E[引数診断 stderrで終了]
    P --> L[既存top下限 最小件数下限 空FILE検証]
    L -->|不正| E
    L --> X[指定時の除外ファイル読取りと行正規化]
    XF[ローカル除外ファイル] --> X
    X --> R[入力読取り]
    IF[ローカルUTF-8入力] --> R
    X -->|取得失敗| E
    R -->|取得失敗| IE[入力診断 stderrで終了]
    R --> T[語抽出とcasefold]
    T --> S[指定時のみ短語選別]
    S --> C[除外集合で全語を計数]
    C --> N[割合指定時だけ全Counter分母を保存]
    N --> M[最小件数で候補選別]
    M --> TOP[既存頻度順で上位選択]
    TOP --> O[追加予定 選択済み内を一回order]
    O --> F{既存formatter選択}
    F --> FT[text 順序保持 割合は任意]
    F --> FJ[JSON 順序保持 割合は任意]
    FT --> OUT[CLI stdout 書込みと成功終了]
    FJ --> OUT
```

### Recommended layout and connection

本番の変更責務は既存aggregatorとCLI、利用説明はREADME、試験は既存単体/CLIファイルへ置くことを推奨する。新しい本番階層は要らない。配置の候補であり新しいファイルが既に存在するという主張ではない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:19,29,48]

DATA_7591102e_START
1. **選択API維持。** 原文 `return sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]` を変更しない。word順切取りや入力順同数解決に置換しない。[VERIFIED: wordfreq/aggregator.py:26-28]
2. **分母位置を固定。** 原文 `total = sum(counts.values()) if args.percent else None`、`pairs = top_words(filter_counts(counts, args.min_count), args.top)`、`formatter(pairs, total=total) if args.percent else formatter(pairs)`。order挿入後もmin-count/top前の全Counter分母を渡す。[VERIFIED: wordfreq/__main__.py:156-160]
3. **parser特殊化を保持。** 原文 `"--percent" not in candidate[0].option_strings` は割合prefix除外のみ。全体の省略を止めず、sortへ独自事前走査を足さない。[VERIFIED: wordfreq/__main__.py:73-86]
4. **検証・取得順維持。** 原文 `parser.error("--top must be >= 1")` → `parser.error("--min-count must be >= 1")` → `parser.error("--exclude requires a non-empty FILE")`、次に除外・入力を取得。sort choicesはparse内で検査する。[VERIFIED: wordfreq/__main__.py:133-152]
5. **直列化を流用。** 無割合は `f"{count}\t{word}\n"`、割合は `f"{count}\t{q // 100}.{q % 100:02d}%\t{word}\n"`。JSON原文は `{"word": word, "count": count}` と割合時の `"percentage"`、`json.dumps(items, ensure_ascii=True) + "\n"`。既存ループの順序を使い、formatterにソートを持ち込まない。[VERIFIED: wordfreq/formatters.py:10-29]
DATA_7591102e_END

### Resolved conflicts and remaining implementation pitfall

| ID | Disposition | Planning consequence / evidence |
|---|---|---|
| C-01 | **RESOLVED** | 二列/二キーは割合なしだけ。割合ありは既存三列/三キーと同じ丸め・分母を保持。D-05原文と回答を上記へ転記済み。[VERIFIED: .argonauts-line/framework-answers.json:34] [VERIFIED: wordfreq/formatters.py:10-29] |
| C-02 | **RESOLVED** | 旧割合・閾値の頻度順規範は省略/countに適用。wordは同じ選択集合の語順。原文の衝突箇所だけを読み替え、他の規範・シナリオを削減しない。[VERIFIED: .argonauts-line/framework-answers.json:34] [VERIFIED: openspec/specs/word-frequency-percentage/spec.md:69-102] [VERIFIED: openspec/specs/minimum-count-filter/spec.md:145-169] |
| C-03 | **RESOLVED** | 既存日本語節を拡張し同名節を新設しない。元の英語節と除外例も残す。見出し原文は `## 使い方` と `## Usage`。[VERIFIED: README.md:5,64] [VERIFIED: .argonauts-line/framework-answers.json:34] |
| T-01 | 試験観測の更新が必要（製品判断待ちではない） | 原文 `pairs is saved["pairs"]`、`calls[-1] == "top"` は直結を要求する。一方、追加APIは両modeで新リスト。旧spyをorderの一回呼出しと新しい出力の同一性へ拡張し、値/bytes/非破壊を維持する。[VERIFIED: tests/test_cli.py:589-622,1127-1154] |

READMEへの追記は既存日本語節の末尾、英語節の前に小見出し付きで追加する案を推奨する。先頭のshフェンスより前へsort例を挿入しない。旧除外試験は原文 `readme.split("```sh\n", 1)[1]` で最初の例を抽出し、英語min-count試験も節内フェンス数・単独コマンドを検証している。既存本文をprefixとするだけの検査は今回の節内挿入と合わないため、挿入箇所以外の全bytesを比較する検査を設計する。[VERIFIED: tests/test_cli.py:1219-1238,3338-3346] [VERIFIED: README.md:44-94]

## Don't Hand-Roll

| Problem | Don't build | Use instead / source |
|---|---|---|
| 値・重複・help順序の検証 | 最後の値だけを手作業で調べるscan | 既存parserのstore/choices。公式原文ではstoreがdefault、choicesはparse時に検査される。[CITED: https://docs.python.org/3.14/library/argparse.html#action] [CITED: https://docs.python.org/3.14/library/argparse.html#choices] |
| Unicodeの辞書順 | locale/natural sort/再正規化 | 文字列をそのままkeyへ。公式原文「Strings … compare lexicographically using the numerical Unicode code points」。[CITED: https://docs.python.org/3.14/reference/expressions.html#value-comparisons] |
| 頻度上位選択 | Counter別APIへの置換、先にwordで切取り | 上記の既存top_words。既存同数境界を変えない。[VERIFIED: wordfreq/aggregator.py:26-28] |
| 割合 | order後の分母計算・別丸め・新キー | 既存formatterと全Counter分母。算術原文 `(20000 * count + total) // (2 * total)` を維持。[VERIFIED: wordfreq/formatters.py:5-7] [VERIFIED: wordfreq/__main__.py:156-160] |
| 文書例試験 | 未検証のREADME本文をshellへ渡す新helper | argv比較、shellなし、隔離入力、成否共通cleanup。既存安全側の先例は `sample.open("xb")` / `shell=False`。[VERIFIED: tests/test_cli.py:1241-1263] |

## Common Pitfalls

- **countで元リストを返す／wordでin-place変更。** 値比較だけでは見落とす。新リスト同一性・元snapshot・結果変更後の入力不変を別々に試験する。根拠はD-04の原文「両方新リストを返し、入力リスト・件数を破壊しない」。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:19]
- **sortの型変換でcasefoldする。** 正規化は語だけの責務。値の大小区別・完全一致を変えてはいけない。反例はspec原文 `--sort WORD` / `--sort w` / 空文字。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:87-95]
- **sort不正を全argvの絶対優先にする。** 既存版先行分岐は別経路。原文 `if _has_version(argv):` がparseより前にあり、実測 `--sort invalid --version` は `wordfreq 0.1.0` とLF、終了0。版分岐を壊す新pre-scanは作らない。[VERIFIED: wordfreq/__main__.py:14-20,116-134] [VERIFIED: 本セッション terminal実行結果]
- **割合の語順を従来頻度順へ戻す。** C-02回答によりword時は共通選択集合の語順。percentageは並びとは独立で、古い規範を無条件適用しない。[VERIFIED: .argonauts-line/framework-answers.json:34]
- **READMEの原文を修正文へ置換／同名節を追加。** C-03は削除しない追記。既存記述の頻度順を説明する必要があれば追記で適用範囲を明確にし、原文の語句・空行を削らない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:29]
- **全回帰が速いと仮定。** 後述の今回full baselineは実測で短周期枠を超える。quickとfullを分け、将来試験の未存在やcollection errorを機能REDに数えない。[VERIFIED: 本セッション pytest実出力（Validation Architecture）]

## Code Examples

以下は計画用スケッチであり、本番へ書き込んでいない。APIと許可値の原文は上記およびD-04/D-06。helpの実文言は必要意味を満たすよう後続が作る。未知modeは公開契約外である。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:19,23,28,34]

DATA_a9de6517_START
原典の許可値原文：`choices=["count", "word"]`、`default="count"`。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:55]

```python
# 既存build_parserのparserへ追加する計画例（help説明は別途追加する）。
parser.add_argument("--sort", choices=["count", "word"], default="count")

# aggregatorへの計画例。新しいリスト、入力非破壊。
def order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]:
    if mode == "word":
        return sorted(pairs, key=lambda pair: pair[0])
    return list(pairs)

# 既存CLIの選択の直後へ一度だけ合成する計画例。
pairs = top_words(filter_counts(counts, args.min_count), args.top)
pairs = order_words(pairs, args.sort)
```
DATA_a9de6517_END

新リストとkeyの根拠は公式sorting HOWTO、挿入位置の原文は既存CLI。スケッチを実装済み・試験済みのAPIとは扱わない。[CITED: https://docs.python.org/3.14/howto/sorting.html#key-functions] [VERIFIED: wordfreq/__main__.py:157-160]

## State of the Art / Environment Availability

外部サービス・DB・配布環境の監査はSKIPPED（導入しない契約）。既存Python/pytestの実行は確認した。作業版と公式文書の配信版を区別し、最新版採用や対応Python範囲の推定はしない。argparse検索には別版文書も出たため、引用は明示版ページへ限定した。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:31,58] [VERIFIED: 本セッション terminal version出力] [CITED: https://docs.python.org/3.14/library/argparse.html]

Runtime State Inventoryは非該当。この工程は改称・移行やデータ置換ではなく、純粋段を追加する既存CLI拡張であり、DB/常駐サービス/OS登録/秘密鍵/配布更新を要求しない。既存資源の絶対不存在を調査結果として主張するものではない。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:30,88,105-110]

## Validation Architecture

有効設定の原文は `"nyquist_validation": true`。既存インフラを再利用し、新しいframework/config/dependencyを導入しない。下表の計画上の試験群は将来のWave 0追加であり、現在sort機能が合格したという意味ではない。[VERIFIED: .planning/config.json:21-26] [VERIFIED: pyproject.toml:10-14]

### Test Framework / commands actually exercised

既存CLI helperの原文は `[sys.executable, "-m", "wordfreq", *map(str, args)]`、`capture_output=True`、`timeout=10`。bytes helperへ環境を明示して使う。再現条件原文は `NO_COLOR=1`、`FORCE_COLOR`未設定、`PYTHONIOENCODING=utf-8`。[VERIFIED: tests/test_cli.py:17-28] [VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:9-17]

DATA_0e62b508_START
**Quick（リポジトリルートで実行済み）**

```sh
PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 PYTHONIOENCODING=utf-8 env -u FORCE_COLOR python3 -m pytest -q -p no:cacheprovider --basetemp=.planning/tmp/phase10-quick tests/test_aggregator.py tests/test_formatters.py tests/test_cli.py::test_percent_tracer_outputs tests/test_cli.py::test_min_count_tracer_outputs
```

実出力：`70 passed in 0.55s`、終了0。[VERIFIED: 本セッション terminal quick実出力]

**Full（書込みを.planning配下に閉じる隔離コピーで実行済み）**

```sh
mkdir -p .planning/tmp/phase10-baseline
cp -a wordfreq tests pyproject.toml README.md .gitignore .planning/tmp/phase10-baseline/
cd .planning/tmp/phase10-baseline
PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 PYTHONIOENCODING=utf-8 env -u FORCE_COLOR python3 -m pytest -q -p no:cacheprovider --basetemp=../phase10-full-temp
```

実出力：`1425 passed in 84.23s (0:01:24)`、終了0。[VERIFIED: 本セッション terminal full実出力]
DATA_0e62b508_END

これらは今回の既存baselineであり、新しいsort試験の証拠ではない。fullの隔離はREADME例がリポジトリ直下に見本を作る既存試験を含むため。再実行は空の専用コピーから始め、古いコピーで変更前コードを試験しない。quickもfullもbasetempはpytestが管理・削除するため、既存利用者ファイルを置かない。[VERIFIED: tests/test_cli.py:1241-1263,1340-1343] [ASSUMED: 再実行先の運用提案。利用者ファイルの有無は実行前に確認する]

### Phase Requirements → Test Map

既存ファイルと試験名の引用は以下の実読範囲に基づく。将来のsort試験名を既存nodeとして発明しない。自動コマンド欄は実行済みquickに含まれる既存selectorであり、同じファイルへWave 0の新群を追加した後でcollectして実行する。[VERIFIED: tests/test_aggregator.py:251-276] [VERIFIED: tests/test_formatters.py:10-62,99-138] [VERIFIED: tests/test_cli.py:519-622,1219-1343,3338-3361]

| Req ID | Behavior | Type | Current executable selector | Existing vs Wave 0 |
|---|---|---|---|---|
| REQ-17 | 省略/count一致・新リスト・割合有無・両形式 | unit/CLI | `tests/test_aggregator.py tests/test_formatters.py tests/test_cli.py::test_percent_tracer_outputs` | 既存基盤あり。count明示と新API非破壊の試験群はWave 0追加。 |
| REQ-18 | word・Unicode・空結果・両形式 | unit/CLI | `tests/test_aggregator.py tests/test_formatters.py` | 既存順序保持oracleあり。wordの実CLI/Unicode群はWave 0追加。 |
| REQ-19 | top後order・閾値/割合合成・一回接続 | unit/CLI/wiring | `tests/test_cli.py::test_min_count_tracer_outputs tests/test_cli.py::test_percent_tracer_outputs` | topの基盤あり。sort選択集合/境界群と旧spy更新はWave 0追加。 |
| REQ-20 | help説明・前後順・引数失敗・非取得 | CLI/境界spy | 上記quickでCLI読込み・subprocess実行を確認済み。詳細実行は既存 `tests/test_cli.py` へ追加後にcollection確認する。 | 旧help/エラー基盤あり。sort専用群はWave 0追加、現在の新機能合格なし。 |
| REQ-21 | README既存本文保存・同名節非増加・例実行 | documentation/CLI | full実行の `tests/test_cli.py` が旧README試験も含む | 旧README群あり。sort例の抽出/argv/bytes/保存検査はWave 0追加。 |

### Scenario inventory — fixed spec全文を引き継ぐ

下表は全シナリオ範囲のチェックリスト。値の原文をまとめて引用する。C-01〜03の限定修正は最新CONTEXTを適用し、それ以外は原典を削減しない。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:9-175] [VERIFIED: .argonauts-line/framework-answers.json:34]

DATA_a3d3b5df_START
| Spec lines | Required cases / exact values |
|---|---|
| 9-17 | 文言 `NO_COLOR=1`、`FORCE_COLOR`未設定。非ASCII textは `PYTHONIOENCODING=utf-8`。 |
| 19-27 | 入力 `z z z b b a a`。省略/countは `z:3, a:2, b:2`、両形式で同じbytes・終了0。 |
| 29-45 | 入力 `z z z b b A a` は `a:2, b:2, z:3`。NFC入力 `é 2 _a 10 Z` は `10`、`2`、`_a`、`z`、`\u00e9` のJSON順、ASCII escapeとLF。分解形 `e\u0301` は `e:1`。 |
| 47-71 | `a b b y y y z z z z` + `--top 2 --sort word` は `y:3, z:4`。`c b a` + top2は `a:1, b:1`。既定10は `b` から `k`、低頻度 `a` を含めない。`--top 20` は全2語。`--top 0` と負数は両sortで終了2。 |
| 73-85 | `z z a` のtext `1\ta\n2\tz\n`、JSON `[{"word": "a", "count": 1}, {"word": "z", "count": 2}]` + LF。空/語なし×両sort×両形式はtext空 / `[]\n`、終了0。ここは割合なしの列・キー規範。 |
| 87-111 | `invalid`、`WORD`、`w`、空文字、値欠落。`argument --sort` と `invalid choice` または `expected one argument`、stdout空・終了2。不正sortは不存在/`--top 0`より先。先行 `--top abc` は `argument --top` / `invalid int value`、先行 `--format xml` は `argument --format` / `invalid choice`。逆順 `--sort invalid --top abc` はsortを先に通知。 |
| 113-121 | 不存在/不正UTF-8×count/word/省略：InputError診断、stdout空、終了1。 |
| 123-139 | `--sort count --sort word` は最後。`--sort invalid --sort word` は先行不正を救済せず終了2。`--so word` は完全形と同じ。値省略形は受理しない。 |
| 141-161 | ファイルなしhelpは終了0、説明と入力非取得。`--sort invalid --help` は終了2。`--help --sort invalid` はhelp・stderr空・終了0。`--sort --help` は値欠落・stdout空・終了2。 |
| 163-175 + C-03 | 既存 `## 使い方` に追記、見出し増設なし。原文コマンド `python -m wordfreq <file> --sort count` / `python -m wordfreq <file> --sort word`。UTF-8 `z z a` でcount `2\tz\n1\ta\n`、word `1\ta\n2\tz\n`、両方stderr空・終了0。既存本文・空行保持。 |
| D-05 / C-01 / C-02 | 割合ありは件数・百分率・語、`word` / `count` / `percentage` を保持。count/省略とwordの選択集合・件数・分母・丸めを比較し、wordでは順序だけ変える。 |
DATA_a3d3b5df_END

### Sampling Rate

- **Per task commit:** 実行済みquick＋そのtaskで追加した群をcollect後に実行。新しいnode名を実在確認前に成功証拠へ使わない。短周期はunitと小さなCLI行列へ分割する。[ASSUMED: 推奨サンプリング設計]
- **Per wave:** 更新されたコピーで上記full suiteを実行する。旧内部wiringの観測更新も含め、全外部oracleを維持する。今回所要時間は上記実測で、将来の上限保証ではない。[ASSUMED: 推奨サンプリング設計] [VERIFIED: tests/test_cli.py:589-622,1127-1154]
- **Phase gate:** 全suite GREEN、全specシナリオと最新D-05/D-10の照合、README両例の実行、説明文意の人間受容を分離する。研究baseline合格を新機能合格・受入承認へ昇格しない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:29-31]

### Wave 0 Gaps

- [ ] 新APIのcount/word新リスト・非破壊・選択multiset保存・純粋性の単体群を追加する。既存top oracleを保持する。
- [ ] CLIのsort群を全シナリオに対応付け、割合有無・両形式を軸にする。min-count/短語/FILE除外/既定topと組み合わせる。
- [ ] 旧wiringのtop→formatter直結をorder一回接続のspyへ更新し、元pairs snapshotとorder出力の同一性を検証する。
- [ ] 引数/help/取得失敗の境界spyへ新段を含め、失敗後・help後に到達しないことを確認する。
- [ ] 実装前README全bytesを保存し、挿入部分以外の同一性と見出し数保存、両例の独立expected bytesを検証する。既存除外例と英語Usageの抽出を壊さない。

上記は計画推奨であって実在する追加試験ではない。根拠はD-11と新段契約、試験の現物。framework導入と新configはgapではない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:19,29-31] [VERIFIED: tests/test_cli.py:589-622,1219-1263,3338-3346] [ASSUMED: 試験群の配置・分割はplanner裁量]

## Security Domain

設定原文 `"security_enforcement": true`、`"security_asvs_level": 1`、`"security_block_on": "high"` を適用する。high問題は後続実装/検証でblockする。これはASVS認証や全項目適合の宣言ではない。[VERIFIED: .planning/config.json:50-52]

公式overviewはASVSをWeb applications/services向けと説明し、安定版の表示は5.0.0、公開日30 May 2025。今回はその版の一次定義へ照合しており、旧テンプレートのV2=認証/V5=入力検証という番号を流用しない。[CITED: https://owasp.org/www-project-application-security-verification-standard/]

### Applicable ASVS categories (5.0.0, scoped application)

| Category / control | Applies to this phase? | Standard pattern and check |
|---|---|---|
| V2 Validation and Business Logic、2.1.1 / 2.2.1（L1） | ローカルCLIへ対応付ける | 入力規則を文書化し許可値でpositive validation。既存単一parserのchoicesとparse-before-acquisition。Web trusted service layerを新設する要求へは変換しない。 |
| V1 Encoding and Sanitization、1.2.3 / 1.2.5（L1） | JSON出力と試験コマンドに対応 | json.dumpsを維持。新しいREADME例runnerはargvリスト・shellなしで実行し、入力をコードとして解釈しない。 |
| V6 Authentication | 今回は非該当 | ローカルread-only CLIへアカウント/パスワードを追加しない。 |
| V7 Session Management | 今回は非該当 | サーバーセッションやtokenを導入しない。連続mainの状態分離は純粋性の回帰でありWebセッションではない。 |
| V8 Authorization | 新たなアプリ認可は非該当 | 既存OSの読取り権限失敗とInputError処理は維持。API権限/roleを追加しない。 |
| 暗号・通信・秘密管理 | 新機能として非該当 | 追加ネットワーク/DB/秘密/暗号設計はスコープ外。 |

番号とL1の一次根拠：[CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x11-V2-Validation-and-Business-Logic.md] [CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x10-V1-Encoding-and-Sanitization.md]。認証・session・認可の名称：[CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x15-V6-Authentication.md] [CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x16-V7-Session-Management.md] [CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x17-V8-Authorization.md]。適用範囲の根拠はspine原文「DB、ネットワーク、サービス、認証、永続設定、新しい実行環境は導入しない」。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:88]

### Threat patterns / verification recommendations

| Pattern | STRIDE (design assessment) | Mitigation / test |
|---|---|---|
| 不正引数でもファイルへ触る | 情報露出 / Tampering | source read/stat/open非到達spy。parse終了後のみ既存取得順へ進む。 |
| README例を未検証shellへ渡す | Tampering / 権限濫用 | 独立expected argv・shellなし・隔離入力・後始末。既存ファイルを上書きしない。 |
| sort段で件数・集合・分母を書換える | Tampering | 非破壊・選択集合保存・既存percentage値/キー・bytes比較。 |
| 不正UTF-8等で部分結果やtracebackを返す | 情報露出 | InputError→既存診断・空stdoutを維持し、新段へ非到達。 |

分類と試験設計はリスク評価の提案で、検出済み脆弱性ではない。[ASSUMED: STRIDE分類] 制御の現物は `except (OSError, UnicodeDecodeError)` と `raise InputError`、入力側 `sys.exit(1)`、除外側 `sys.exit(2)`、安全なREADME helperの `shell=False`。[VERIFIED: wordfreq/sources.py:19-24,31-49] [VERIFIED: wordfreq/__main__.py:141-152] [VERIFIED: tests/test_cli.py:1241-1263]

## Research Method / Confidence and Provenance

公式seamを今回実行した。init.phase-opはcommit_docs有効、phase/context/researchあり・planなしを返した。agent-skillsは空。graphify statusはdisabledであり、graph存在gateを通らないのでgraph queryは行わない。graphを新規生成/有効化もしない。[VERIFIED: 本セッション gsd-tools query init.phase-op 10 / query agent-skills / graphify status 実出力]

research-planの入力は許可されたworkspace内.planning/tmpへwrite_fileで作成した。docs質問にはcontext7が指定されたが、このleafにContext7 MCPは提供されず、ctx7のcommand lookupも出力なし。依存導入禁止のため導入せず、実際に使えるweb_search→公式web_extractへfallbackした。scrape質問のcache hitはgetで取得したが、force refreshなので公式本文を再取得した。全digestをresearch-store putし、getで新しい内容・hit true/stale falseを再読確認した。[VERIFIED: 本セッション research-plan / research-store put,get / terminal command lookup 実出力]

DATA_2960211c_START
| Question | Seam key | Actual provider / confidence |
|---|---|---|
| argparse store/choices/abbreviation/help | `63f752b1159027373a1d07bb42d4526d1f5a9b9c224f381e75e90c14c9d27ff8` | websearchを公式3.14本文でcross-verify。`classify-confidence --provider websearch --verified` → `MEDIUM`。 |
| sorted/new list/Unicode comparison | `3dd742f54245e97e00ce4cb6e3a2d3d6c38b06607bdda02e6d50c8bc09173d0c` | 公式webfetch相当のweb_extract。`classify-confidence --provider webfetch --verified` → `LOW`。 |
| ASVS scope and categories | `f723635bdd5498da65631d1979cda9365614e573d0d65bfd8b6ec79369239784` | cached digestも読み、公式overview/tagged chaptersをforce refresh。webfetch分類は `LOW`。 |
DATA_2960211c_END

local --verifiedもLOWを返したため、独自のHIGH tierを発明しない。ローカルのVERIFIEDタグはこのセッションで開いた一次定義＋行範囲＋原文値のprovenanceを示すもので、provider confidenceを勝手にHIGHへ昇格させる意味ではない。外部文書はCITEDとしてURLを示す。全体のconfidenceはMEDIUM（argparse公式照合）を上限とし、直接fetchとローカルprovider評価のLOWを併記する。[VERIFIED: 本セッション classify-confidence実出力]

## Assumptions Log

| ID | Assumed proposal | Risk / disposition |
|---|---|---|
| A1 | 将来試験群の配置・分割・sampling、空の隔離コピー運用 | planner裁量。未作成nodeを実在と扱わず、collection確認後に実行。追加の製品判断待ちではない。 |
| A2 | STRIDEの脅威分類 | 設計上の評価であり、脆弱性実在・ASVS全項目適合を宣言しない。 |

C-01/C-02/C-03は仮定ではなく回答済みの限定改訂である。Python対応範囲・公開保証などの無根拠な互換性主張は置かない。[VERIFIED: .argonauts-line/framework-answers.json:34] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:31]

## Open Questions

**このPhaseを計画するための新しい技術/製品判断ブロッカーはない。** 前回C-01〜03は最新回答とCONTEXTへ反映済みで、research-plan入力先の問題も今回解消した。親PRDの既存受容記録の論点はそのまま保持し、本研究から受容・仕様全体の修正済みとは扱わない。[VERIFIED: .argonauts-line/framework-answers.json:34] [VERIFIED: _bmad-output/product/prd/prd-product.md:150-152,176-177]

後続の実装/検証で残るのは、新sort試験のRED→GREEN、旧spy更新、READMEの限定追記と実行照合、人間による案内文意の受容である。それらを調査未決として再質問しない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:19,29-31]

## Sources

### In-repo primary definitions opened in this session

- 最新CONTEXT全文、framework-answers全文、config/REQUIREMENTS/ROADMAP全文。
- 合成入力 `.planning/argonauts/r-45d9515f-prd.md` 全文と、そのfeature PRD / result-ordering spec / feature spine各原典の全文。合成中の古い規範を回答で限定して読む。
- 親製品PRD・親spine全文。既存percentage/minimum-countの公開spec全文。
- CLI/aggregator/tokenizer/formatters/sources、pyproject、README全文。aggregator/formatters試験全文、CLI試験は続頁を含む全文。

上記の値・APIの根拠は各節に行範囲付きで記載。既存研究は履歴の論点確認にだけ読み、旧実測・未決・失敗を今回の結果へ転記していない。

### Official documentation consulted

- [CITED: https://docs.python.org/3.14/library/argparse.html] — store/choices/type conversion/allow_abbrev/help。検索の別版を採用せず明示3.14へ照合。
- [CITED: https://docs.python.org/3.14/howto/sorting.html] — new listとin-placeの違い、key。
- [CITED: https://docs.python.org/3.14/reference/expressions.html#value-comparisons] — Unicode code point辞書式比較。省略された本文も保存ページの該当箇所を実読。
- [CITED: https://owasp.org/www-project-application-security-verification-standard/] — scope、安定版表示と公開日。
- [CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x11-V2-Validation-and-Business-Logic.md] — L1の入力規則・allowlist。
- [CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x10-V1-Encoding-and-Sanitization.md] — JSON/OS command injection controls。V6/V7/V8の章名も公式tagged原典で確認。

## Metadata / Completion Boundary

- 調査日：今回のdate実測 `2026-12-04T07:56:57+09:00`。作業Python `Python 3.14.9`、pytest `pytest 9.2.0`。[VERIFIED: 本セッション terminal実出力]
- Confidence：標準parser API MEDIUM（seam分類＋公式本文照合）。sorting/ASVS直接fetchとlocal providerはLOW（seam分類どおり）。architecture/衝突解消は一次定義を開いてprovenance検証済みだがHIGHを自称しない。
- 有効期限：日数の保証を発明せず、コード/spec/CONTEXT/回答が変われば再照合する。
- 成果物はこのcanonical RESEARCHのみ。実装・試験コード・README・親PRD/spine・phase state・branchは変更しない。既存baseline成功と新機能成功・受入を区別する。
