# Phase 10: wordfreq 結果の並び順選択 — Research

<user_constraints>
## User Constraints (from CONTEXT.md)

以下は原文転記。出典 [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:13-34,56-58]。

DATA_21456cb3_START

### Locked Decisions

### 並び順と選択（REQ-17〜REQ-19）
- D-01: --sort省略と明示countは従来どおり件数降順・同件数単語昇順。語・件数・出力bytes・終了コードの互換性を維持する。
- D-02: wordは正規化済み単語のUnicodeコードポイント辞書式昇順。locale・自然順・追加Unicode正規化を導入せず、既存tokenize/casefoldを変更しない。NFCのéと分解形e+結合アクセントは既存抽出に従う。
- D-03: 従来のtop_words(counts,n)で上位を選び、その中だけを並べ替える。既定10・同件数境界・過大top・top下限エラーを維持。a b b y y y z z z z + --top 2 --sort word はy:3,z:4。c b a + top2はa:1,b:1。既定topで件数1のaと件数2のb〜kからはb〜kのみを返す。
- D-04: aggregatorに純粋関数order_words(pairs: list[tuple[str,int]], mode: str) -> list[tuple[str,int]]を追加。countは入力順を保持、wordは単語キーで昇順。両方新リストを返し、入力リスト・件数を破壊しない。CLIのみtop_words後に一度合成し、段相互import・CLI内ソート・形式別ソートを追加しない。

### 出力・引数・失敗
- D-05: textとJSONは同じ選択済みリストを既存formatterへ渡す。textの件数\t単語\n、JSON word/count配列・ASCII escape・末尾改行を維持。空結果はtext空、JSON []\n。新フィールド・順序メタデータを追加しない。既存の他機能も回帰対象とし、従来能力を削除しない。
- D-06: build_parserへchoices=["count","word"],default="count"の単一値storeを登録する。完全一致・大小区別、invalid/WORD/w/空文字/値欠落はstderr引数エラー・stdout空・終了2。argument --sortとinvalid choiceまたはexpected one argumentを含む。各指定を検証し、全部有効な重複指定のみ最後を使う。不正先行を有効後続で救済しない。既存の区別可能なオプション名省略--soを受理し、値省略は受理しない。
- D-07: parse時の型/choices違反は引数列の左から先を通知し、その後にtop>=1検査、その後のみ入力を読む。不正sortはtop0・不存在入力より優先するが、先行する--top abcや--format xmlに優先しない。有効sort/count/省略時の不存在・不正UTF-8はInputErrorとしてstderr・stdout空・終了1を維持する。
- D-08: helpと不正sortは左から先が終了。--sort invalid --helpは終了2、--help --sort invalidはhelp・stderr空・終了0、--sort --helpは値欠落・終了2。helpはファイル不要・入力読込なし。

### 利用説明と検証（REQ-20・REQ-21）
- D-09: helpには--sort、count/word、既定count、countは件数降順・同件数単語昇順、wordは単語辞書順、top選択後の並べ替えと明記する。
- D-10: README.mdの既存見出し・説明・間の空行をそのまま保持し、その後に## 使い方を新設。--sort count/wordの説明とpython -m wordfreq <file> --sort countおよびpython -m wordfreq <file> --sort wordを掲載。既定・意味・top選択後も明記し、UTF-8入力z z aでcountは2\tz\n1\ta\n、wordは1\ta\n2\tz\n、stderr空・終了0を実装後に照合する。
- D-11: 単体で非破壊・選択集合保存、subprocessで省略/count/word、両形式、top境界、空、Unicode、重複指定、エラー優先、help順序、入力失敗をspec全文のシナリオと照合する。help/エラー文言はNO_COLOR=1かつFORCE_COLOR未設定、非ASCII textはUTF-8 stdout。既存全試験の回帰を確認する。これは再現条件であり新機能ではない。
- D-12: 新規依存・実行環境固定・配布先・サービス・DB・性能目標を導入しない。親PRD/spineを変更せず、設計・計画の検査を機能試験合格・受入承認と混同しない。FR-101〜105とspecの全シナリオ、AD-101〜103を削減せず引き継ぐ。

### Claude's Discretion
試験配置・パラメータ化・小さな非公開ヘルパー、タスク分割とwave順序。内部order_wordsへの未検証mode入力は公開CLI契約外。既存実装と固定仕様の衝突は黙って変更せず報告する。

### Deferred Ideas (OUT OF SCOPE)
新出力形式・新入力源・GUI・外部サービス・locale照合・自然順・追加Unicode正規化・性能上限・streaming・監視・認証・配布/対応環境固定・親文書の更新は対象外。READMEのFR-105はdeferしない。

DATA_21456cb3_END
</user_constraints>

## Summary

推奨する計画の中心は、既存の上位選択と直列化の間に純粋な並び替え段を一度だけ接続すること。仕様の公開APIは原文 `order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]`、入力modeは `count` / `word`、既存選択APIは `top_words(counts, n)`。これらを変えず、count経路も新しいリストを返す。CLIの現物は既に短語・FILE除外、最小件数、割合表示を合成しているため、古い単純なcount→top→formatter図だけを実装対象とみなさない。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-61] [VERIFIED: wordfreq/__main__.py:141-160]

**契約を自動確定してはいけない。** 新仕様の「新しいフィールドを追加してはならない」と既存percentの必須追加キー・列、既存の常時頻度順の規範、新設指定されたREADME節の現存、さらに既存wiring試験のリスト同一性と新しい非同一性要求を区別して扱う。後述OQ-10-01〜03は親へ返し、人の回答を代行しない。API変更に伴う試験観測の更新案は、既存外部能力の削減とは別に計画へ明記する。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:73-85,163-175] [VERIFIED: openspec/specs/word-frequency-percentage/spec.md:69-102] [VERIFIED: README.md:1-8] [VERIFIED: tests/test_cli.py:596-620,1135-1152]

現物baselineは `1425 passed in 84.79s (0:01:24)`。これはsort機能の合格ではない。現行CLIの直接観測は `wordfreq: error: unrecognized arguments: --sort word`。research-plan入力のTMPDIR書込みが工程hookで拒否されたため、provider plan/key/cacheは未取得。公式文書へ直接fallbackした事実と制約を残す。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:26-28,37-49]

**Primary recommendation:** 未解決契約をdecision gateとして残したうえで、純粋段＋CLI tracer、境界/引数行列、説明と旧機能回帰を計画する。ここでは実装・VALIDATION作成・phase進行はしない（依頼の制約）。

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale / evidence |
|---|---|---|---|
| 引数・help・終了・取得順 | ローカルCLI | sources | 原文「CLIのみ検証・読取り・stdout/stderr・終了を所有」。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:38-41,51-55] |
| 語抽出・正規化 | tokenizer純粋段 | — | 原文 `_WORD_RE = re.compile(r"\w+", re.UNICODE)`、`return word.casefold()`。変更しない。[VERIFIED: wordfreq/tokenizer.py:6-22] |
| 短語選別・計数・閾値・上位・順序 | aggregator純粋段 | CLIは合成だけ | 原文 `filter_short_words` / `count_words` / `filter_counts` / `top_words` と、追加契約 `order_words`。[VERIFIED: wordfreq/aggregator.py:7-28] [VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-49] |
| text/JSON直列化・既存割合投影 | formatters純粋段 | CLIは全Counterの分母を保持 | 原文 `total: int | None = None`、`total = sum(counts.values()) if args.percent else None`。[VERIFIED: wordfreq/formatters.py:10-29] [VERIFIED: wordfreq/__main__.py:156-160] |
| 使い方の説明 | README | 実CLIによる照合 | 原文 `python -m wordfreq <file> --sort count` / `python -m wordfreq <file> --sort word`。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:163-175] |

<phase_requirements>
## Phase Requirements

REQの参照値は原文 `r-45d9515f/FR-101` 〜 `r-45d9515f/FR-105`。[VERIFIED: .planning/REQUIREMENTS.md:26-30] 要求内容はPRDの原文を転記する。[VERIFIED: _bmad-output/initiative-r-45d9515f/prd/prd-r-45d9515f.md:58-64]

| ID | Description | Research Support |
|---|---|---|
| REQ-17 | r-45d9515f/FR-101: 受入試験の実施者は、`--sort count` を指定するか `--sort` を省略して、従来の頻度順で結果を受け取れる。 | 新リストでも順序/bytesを維持。既存割合・min-count経路を削除しない。 |
| REQ-18 | r-45d9515f/FR-102: 受入試験の実施者は、`--sort word` を指定して、結果を単語の辞書順で受け取れる。 | Python文字列キー、既存casefold維持、Unicodeと空結果行列。 |
| REQ-19 | r-45d9515f/FR-103: 受入試験の実施者は、`--top` と `--sort` を併用して、従来の方法で選ばれた上位結果を指定した並び順で受け取れる。 | 閾値→top→orderの責務、集合保存と境界反例。 |
| REQ-20 | r-45d9515f/FR-104: 受入試験の実施者は、`--help` で並び順の選択方法を確認できる。 | 単一parser、choices、既定明記、help/失敗順序のWave0行列。 |
| REQ-21 | r-45d9515f/FR-105: 受入試験の実施者は、README.mdの使い方で`--sort`の説明と使用例を確認できる。 | 既存節の存在を返す。本文保存と原文コマンドの実行比較を計画。 |
</phase_requirements>

## Project Constraints (from HERMES.md)

ローカル探索で `HERMES.md` / `.hermes/HERMES.md` / `.hermes/skills` / `.agents/skills` の存在probeは出力なし、agent-skills queryも空で成功。従って追加のプロジェクト指示・技能は発見されなかった（不存在から互換性は推定しない）。configには原文 `"claude_md_path": "./.hermes/HERMES.md"`、`"agent_skills": {}` がある。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:12-15] [VERIFIED: .planning/config.json:65-66]

継承する制約は、CLIだけの合成、段相互import禁止、取得以外の段のI/O禁止、Counter/list非破壊、標準出力と診断分離。原文「既存の細部を変える提案は新たな要求判断として分離する」。親の割合・閾値・version経路を置換しない。[VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:61-107,133-153]

Phase依存は原文 `**Depends on:** Phase 9`。STATEには `status: completed` と、本文の `verification.status=human_needed` が併存する。親PRDのOQ-5は受入と記録整合を人へ残している。研究から受容済み・全履歴解消済みとはしない。旧人間確認を今回の一律停止理由にも読み替えない。[VERIFIED: .planning/ROADMAP.md:118-126] [VERIFIED: .planning/STATE.md:3-5,49-51] [VERIFIED: _bmad-output/product/prd/prd-product.md:150-152,176-177]

## Standard Stack

| Component | Version / declaration | Use | Source |
|---|---|---|---|
| 現行Python | 作業実測 `Python 3.14.9`（対応保証ではない） | 既存CLI、標準文字列比較 | [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:7-10] |
| argparse | 標準ライブラリ。現物 `import argparse` | 単一parserへstore/choices追加 | [VERIFIED: wordfreq/__main__.py:2-5,73-94] |
| sorted / listコピー | Python組込み | wordはキー指定の新リスト、countは順序を保持するコピー | [CITED: https://docs.python.org/3.14/howto/sorting.html#sorting-basics] [CITED: https://docs.python.org/3.14/builtins/stdtypes.html#list.copy] |
| 既存パッケージ | `name = "wordfreq"`、`version = "0.1.0"`、`dependencies = []` | 更新しない | [VERIFIED: pyproject.toml:5-8] |
| 開発試験 | `dev = ["pytest"]`、実測 `pytest 9.2.0` | 既存pytest/subprocessを継続 | [VERIFIED: pyproject.toml:10-11] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:8-8] |
| ビルド | `requires = ["setuptools>=61"]` / `build-backend = "setuptools.build_meta"` | 本機能で採択・更新しない | [VERIFIED: pyproject.toml:1-3] |

**Installation / Package Legitimacy Audit:** 新規導入なし。registryの最新版・公開日を本機能の依存として推奨しないのでインストールもlegitimacy checkも不要。版の宣言欠落から作業Pythonの対応可否を主張しない。これは現物試験が動いたことと別問題。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:90-92] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:26-28]

**Alternatives:** locale、自然順、追加正規化、外部sorting/parserライブラリを比較採択しない。固定仕様の原文「ロケール依存の照合や数値としての自然順は適用せず」。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:29-45]

## Architecture Patterns

### System Architecture Diagram

以下は現物の段を保った計画用データフロー。追加order段だけは将来契約であって現状実装の表示ではない。[VERIFIED: wordfreq/__main__.py:116-162] [VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-61]

```mermaid
flowchart TD
    U[CLI argv] --> V{既存exact version分岐}
    V -->|選択| VO[版の読取りとstdout または診断]
    V -->|通常| P[既存単一parser 型とchoices]
    P -->|help| H[静的help stdout 終了]
    P -->|不正| E[stderr 引数失敗]
    P --> B[既存下限と空FILE検査]
    B --> X[指定時のみ除外取得と正規化]
    X --> R[ローカルUTF-8入力取得]
    R --> T[語抽出とcasefold]
    T --> S[指定時のみ短語選別]
    S --> C[除外集合を使った全語計数]
    C --> N[割合指定時のみ全Counterの分母保存]
    N --> M[最小件数選別]
    M --> TOP[従来の頻度上位選択]
    TOP --> ORDER[将来: 選択内order 一回]
    ORDER --> F{既存formatter選択}
    F --> TEXT[text直列化]
    F --> JSON[JSON直列化]
    TEXT --> O[CLI stdout]
    JSON --> O
    X -->|取得失敗| E
    R -->|取得失敗| IE[stderr 入力失敗]
```

### Component responsibilities / recommended layout

変更候補は既存の `wordfreq/__main__.py` / `wordfreq/aggregator.py` / `tests/test_cli.py` / `tests/test_aggregator.py` / `README.md` の範囲で組む。これらはCONTEXTのcanonical_refs原文に列挙済み。追加の本番ディレクトリは不要という計画推奨であり、新しい存在保証ではない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:48-48]

1. **選択と順序を分離する。** 現物topのキーは原文 `(-wc[1], wc[0])`、切取りは `[:n]`。この処理をword順に置換しない。countのorderは入力順保存であって再選択・再ソートではない。[VERIFIED: wordfreq/aggregator.py:26-28] [VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-49]
2. **既存下限・取得順の維持。** 現物はparse→top下限→min-count下限→空FILE→除外取得→入力取得。原文 `parser.error("--top must be >= 1")`、`parser.error("--min-count must be >= 1")`、`parser.error("--exclude requires a non-empty FILE")`。sortのchoicesをparse後の独自ifにしない。[VERIFIED: wordfreq/__main__.py:133-152]
3. **割合の分母は順序と独立。** 原文 `total = sum(counts.values()) if args.percent else None` は `filter_counts` / `top_words` より前。orderを足しても計算位置、`formatter(pairs, total=total) if args.percent else formatter(pairs)` の呼出し契約を壊さない。ただし出力規範の衝突は回答待ち。[VERIFIED: wordfreq/__main__.py:156-160]
4. **既存parserの特殊化を保持。** 原文 `_PercentArgumentParser` は `"--percent" not in candidate[0].option_strings` の候補だけを通す。sortのためにこのクラスを通常parserに戻したり全体 `allow_abbrev=False` にしない。一意な省略はargparseの既定動作。[VERIFIED: wordfreq/__main__.py:73-86] [CITED: https://docs.python.org/3.14/library/argparse.html#allow-abbrev]

## Current Behavior vs Fixed Spec / Contract Conflicts

| Finding | Evidence and consequence |
|---|---|
| sort未実装 | parser列挙は `"--top"` / `"--min-count"` / `"--format"` / `"--exclude"` / `"--exclude-short"` / `"--percent"`。直接観測も `unrecognized arguments: --sort word`。新機能試験はまだない。[VERIFIED: wordfreq/__main__.py:87-113] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:37-38] |
| **C-01: percentと出力の無条件規範** | 新spec原文「テキストの `件数\t単語\n` とJSONの `word`・`count` オブジェクト配列」「新しいフィールドを追加してはならない」。既存percent原文は `件数\t百分率%\t語\n`、`word、count、percentage`。現formatterも `"percentage"` を追加する。percentを消せば既存能力維持に違反し、新specを無条件適用しても衝突する。「新しい」はsort起因だけ、「2列」はpercent未指定だけ、という限定は妥当な候補でも未承認。人の確認なしに決定しない。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:73-81] [VERIFIED: openspec/specs/word-frequency-percentage/spec.md:69-102] [VERIFIED: wordfreq/formatters.py:10-29] |
| **C-02: 旧仕様の固定頻度順とword指定** | 既存percentの原文「件数降順・同数時の語昇順を維持」、既存min-count原文「件数の降順・同数時の語の昇順を保ち」。新specは `--sort word` で選択結果を単語順とする。旧規範をsort省略/countに限定する横断的読替えの承認が必要。sortをpercent時だけ無効にするなどの契約は作らない。[VERIFIED: openspec/specs/word-frequency-percentage/spec.md:69-81] [VERIFIED: openspec/specs/minimum-count-filter/spec.md:145-161] [VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:29-37] |
| **C-03: README新設と現存** | 原文 `## 使い方` は現READMEの5行目に既にある。さらに `## Usage` が64行目にあり、旧試験はその最初の節と最初のshフェンスを抽出する。新spec原文「その後に `## 使い方` 節を新設」は、既存節へ追記することと同義ではない。全既存本文をprefixで保持して末尾に同名節を追加すれば字義上は可能だが重複見出しを生む。既存節拡張への読替えも選択しない。親が配置契約を確認する。[VERIFIED: README.md:1-21,64-94] [VERIFIED: tests/test_cli.py:1219-1238,3338-3346] [VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:163-175] |
| **T-01: 旧内部観測と新しい段の衝突（人の製品判断とは別）** | 旧percent wiringは `pairs is saved["pairs"]` と `calls == ["count", *(["total"] if enabled else []), "filter", "top", "format"]` を要求。旧min-count compositionも同一オブジェクト直結。AD-101は「どちらも新しいリストを返し」。新段の非同一性と両立しない旧観測は、orderをspyして新しい呼出し順/新リストの同一性へ更新するタスクを明記する。出力oracleや既存引数の回帰を弱める理由にはしない。[VERIFIED: tests/test_cli.py:589-622,1127-1154] [VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-49] |
| **既存version例外（新たな衝突と断定しない）** | 現物は原文 `if _has_version(argv):` がparser以前。直接観測 `--sort invalid --version` は `wordfreq 0.1.0`。新specの引数優先は通常parse経路の契約であり、既存version先行を上書きする明示要求はない。計画ではversion維持を回帰対象として注記し、不正sort最優先を全argvへ拡大しない。[VERIFIED: wordfreq/__main__.py:14-20,116-134] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:40-42] [VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:97-101] |

## Don't Hand-Roll

| Problem | Don't Build | Use Instead / provenance |
|---|---|---|
| sort値検証 | 最後の値だけ検査する独自走査、casefold補完 | 原文 `choices=["count", "word"]`、`default="count"` を既存build_parserに登録。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:51-55] |
| 単語比較 | locale比較器・数値変換・Unicode正規化 | 正規化済み文字列をそのままキーへ。PythonはUnicodeコードポイントの辞書式比較。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:29-45] [CITED: https://docs.python.org/3.14/reference/expressions.html#value-comparisons] |
| 上位選択 | Counter.most_commonやword順切取りで再実装 | 既存 `return sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]` を維持。[VERIFIED: wordfreq/aggregator.py:26-28] |
| 形式別順序 | formatter内でソート | 共通order結果を渡す。現formatterの反復順は `for word, count in pairs`。[VERIFIED: wordfreq/formatters.py:10-29] |
| README試験実行 | READMEのシェルを無検証で流用、既存sample上書き | argv化、shell=False、tmp_path、既存データ保護を使う計画推奨。現min-count helperは `shell=False` と `sample.open("xb")`。[VERIFIED: tests/test_cli.py:1241-1263] |

## Common Pitfalls

- **word順に全体を切ってからtopにする。** 固定反例は原文 `a b b y y y z z z z` → `--top 2 --sort word` → `y:3, z:4`。既定topにも選択が要る。検出は選択集合をcount/wordで照合する。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:47-67]
- **countで入力リストをそのまま返す。** 値だけ等しい試験では検出できない。原文「どちらも新しいリスト」を `is not`、入力snapshot、結果の後続変更で検証する計画にする。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-49]
- **helpを文字列全体一致で固定する。** 追加usageと折返しは本文意味と別。新helpの必要語を空白正規化して確認し、エラーは必要fragment・stdout空・終了値を固定する。原文再現条件 `NO_COLOR=1` / `FORCE_COLOR` 未設定 / `PYTHONIOENCODING=utf-8` を使う。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:9-17,87-111,141-161] [CITED: https://docs.python.org/3.14/library/argparse.html#color]
- **min-countや除外後にpercent分母を作る。** 新order後にsumを取り直さない。原文 `N = sum(counts.values())` はmin-count/top前。[VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:143-149]
- **Unicode再抽出・正規化を足す。** 原文 `e\u0301` → `e:1` の既存抽出を維持。casefoldで伸びた文字をorderで再解釈しない。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:39-45] [VERIFIED: wordfreq/tokenizer.py:6-22]
- **baseline GREENを新機能GREENと呼ぶ。** 現行sortは未認識で、既存全体は `1425 passed`。将来試験のRED原因は不在機能のassertionとし、collection errorや存在しないnode選択をREDに数えない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:26-28,37-38]

## Code Examples

以下は**将来実装の計画用スケッチ**で、現物に追加・実行していない。契約の値は原文 `choices=["count", "word"]` / `default="count"` / `order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]`。原文「count は受け取った頻度順を維持」「どちらも新しいリストを返し」。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-55]

```python
# build_parserの既存parserに追加する計画例。helpの説明は別途必要。
parser.add_argument("--sort", choices=["count", "word"], default="count")

# aggregator内の計画例。未知modeの振る舞いは公開契約外。
def order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]:
    if mode == "word":
        return sorted(pairs, key=lambda pair: pair[0])
    return list(pairs)
```

`sorted` は新しいリスト、keyは要素ごとに比較キーを取る。`list.sort()` はin-placeなので採用しない。[CITED: https://docs.python.org/3.14/howto/sorting.html#sorting-basics] [CITED: https://docs.python.org/3.14/howto/sorting.html#key-functions]

CLIでの接続位置だけの計画例。原文 `pairs = top_words(filter_counts(counts, args.min_count), args.top)` の直後にorderを置き、後続の `formatter(pairs, total=total) if args.percent else formatter(pairs)` は維持する案。percentの外部仕様解釈は未確定のまま。[VERIFIED: wordfreq/__main__.py:157-160]

```python
pairs = top_words(filter_counts(counts, args.min_count), args.top)
pairs = order_words(pairs, args.sort)
```

## State of the Art

既存APIの適合確認であって新しい版採択はしない。公式Python文書の取得版はページにより `3.14.10` と `3.14.7` の表示があり、作業版 `Python 3.14.9` と区別する。仕様を支えるのはchoices/store/文字列比較/非破壊sortedのAPIであり、配信文書の版をプロジェクトの対応版にはしない。[CITED: https://docs.python.org/3.14/library/argparse.html] [CITED: https://docs.python.org/3.14/library/functions.html#sorted] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:7-10]

argparseの現在の公式文書には `color=True`、`suggest_on_error=False`、`allow_abbrev=True` が載る。このphaseでconstructorを変える提案ではない。必要な説明・エラーの再現条件を試験環境側に限定する。[CITED: https://docs.python.org/3.14/library/argparse.html#argparse.ArgumentParser] [VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:9-17]

## Environment Availability

外部サービス・DB・新規依存の監査はSKIPPED（追加しない契約）。試験に必要な既存Python/pytestは実行確認済み。原文 `Python 3.14.9` / `pytest 9.2.0`。README指定の `python` もこのshellでは同じ版だが、他環境の保証にはしない。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:88-92] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:7-10]

研究ツールには制限あり：TMPDIRのJSON作成は `出す場所：.planning` と拒否され、seamは `cannot read/parse --input file`。Context7 CLI探索は空。`python3 -c` probeも承認不能で停止。これらを成功・互換性の否定とは扱わない。fetch planは取得できないまま公式URLへ直接fallbackし、research-storeのキーやdigest保存結果は捏造していない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:44-55]

## Validation Architecture

有効設定の原文は `"nyquist_validation": true`。以下は親がVALIDATIONを書くための材料で、VALIDATION自体は作成しない。[VERIFIED: .planning/config.json:21-26]

### Test Framework / proven runnable commands

現状は原文 `import pytest` と実測 `pytest 9.2.0`。CLI helperは `[sys.executable, "-m", "wordfreq", *map(str, args)]`、`capture_output=True`、`timeout=10` を使う。[VERIFIED: tests/test_cli.py:12-28] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:8-8]

| Property | Value |
|---|---|
| Config | 既存 `pyproject.toml` にpytest設定節はない。新規設定・framework導入は不要という提案（対応版保証ではない）。[VERIFIED: pyproject.toml:1-14] |
| Quick baseline | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_aggregator.py tests/test_cli.py::test_percent_tracer_outputs tests/test_cli.py::test_min_count_tracer_outputs` → `37 passed in 0.52s`。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:18-20] |
| Focused baseline | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_aggregator.py tests/test_cli.py::test_min_count_composition tests/test_cli.py::test_percent_composition tests/test_cli.py::test_percent_pipeline_wiring` → `176 passed in 11.84s`。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:22-24] |
| Full baseline | `PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 env -u FORCE_COLOR python3 -m pytest -q -p no:cacheprovider` → `1425 passed in 84.79s (0:01:24)`。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:26-28] |

全体回帰は短周期枠へ押し込めない。per taskはQuick＋そのtaskで作成するnode、per waveはfocused＋sort行列、phase gateはfull成功と全spec照合、契約回答と受容確認を別にする。上記時間は今回の実測であり将来30秒以内の保証ではない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:18-28] [VERIFIED: _bmad-output/initiative-r-45d9515f/prd/prd-r-45d9515f.md:78-84]

### Phase Requirements → Test Map

**下表の新しいtest symbolはすべて未来のWave0案 [ASSUMED]。現在存在・収集・実行済みとは主張しない。** 現在実行できるnodeは上のbaselineだけ。新設ファイルではなく既存試験ファイルへ配置する案とし、親plannerが正式に採用する。

| Req ID | Behavior | Type | Future Automated Command suffix | Exists? |
|---|---|---|---|---|
| REQ-17 | 省略/countのstrict bytes・両形式・非破壊 | unit/CLI | `tests/test_cli.py::test_sort_count_compatibility` / `tests/test_aggregator.py::test_order_words_contract` | ❌ Wave0 [ASSUMED] |
| REQ-18 | word、Unicode、空結果 | unit/CLI | `tests/test_cli.py::test_sort_word_matrix` | ❌ Wave0 [ASSUMED] |
| REQ-19 | top後の順序・既定/境界/過大/下限 | CLI/wiring | `tests/test_cli.py::test_sort_top_selection` / `tests/test_cli.py::test_sort_pipeline_wiring` | ❌ Wave0 [ASSUMED] |
| REQ-17/18/19 | parse・重複・優先・入力失敗・既存合成 | CLI | `tests/test_cli.py::test_sort_arguments` / `tests/test_cli.py::test_sort_input_failures` / `tests/test_cli.py::test_sort_composition` | ❌ Wave0 [ASSUMED] |
| REQ-20 | help内容、順序、入力非取得 | CLI | `tests/test_cli.py::test_sort_help` | ❌ Wave0 [ASSUMED] |
| REQ-21 | 本文保持・各README例実行 | documentation/CLI | `tests/test_cli.py::test_sort_readme_examples` | ❌ Wave0・配置回答後 [ASSUMED] |

将来コマンドは `PYTHONDONTWRITEBYTECODE=1 NO_COLOR=1 PYTHONIOENCODING=utf-8 env -u FORCE_COLOR python3 -m pytest -q -p no:cacheprovider` に上記suffixを付ける提案 [ASSUMED]。現時点でそれを実行して存在しないnodeを合格扱いしない。

### Scenario inventory — 全文を削減しない

| 固定spec範囲 | Wave0で引き継ぐ検証内容 / verbatim discrete values |
|---|---|
| 9-17,19-45 | `NO_COLOR=1`、`FORCE_COLOR` 未設定、`PYTHONIOENCODING=utf-8`。省略/countの `z:3, a:2, b:2`。wordの `a:2, b:2, z:3`。`é 2 _a 10 Z` のJSON順 `10` / `2` / `_a` / `z` / `\u00e9`。分解形 `e\u0301` は `e:1`。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:9-45] |
| 47-71 | `y:3, z:4`、同数境界 `a:1, b:1`、既定 `b` から `k`、過大 `--top 20`、`--top 0` と負数の終了 `2`。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:47-71] |
| 73-85 | text `1\ta\n2\tz\n`、JSON `[{"word": "a", "count": 1}, {"word": "z", "count": 2}]` + LF、空textと `[]\n`。percent併用はC-01回答を別途反映。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:73-85] |
| 87-111 | `invalid` / `WORD` / `w` / 空文字 / 値欠落。`argument --sort` と `invalid choice` または `expected one argument`、終了 `2`・stdout空。不正sort→top下限/入力より先。先行 `--top abc` / `--format xml` はその型/choicesを先に通知。逆順も照合。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:87-111] |
| 113-139 | `--sort count` / `--sort word` / 省略×不存在/不正UTF-8の終了 `1`。有効重複は最後、`--sort invalid --sort word` は終了 `2`、`--so word` は完全形と同じ。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:113-139] |
| 141-161 | ファイルなしhelpは終了 `0`、`--sort invalid --help` は `2`、`--help --sort invalid` は `0`、`--sort --help` は `2`。取得境界spyも追加する計画。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:141-161] |
| 163-175 | `## 使い方`、両 `python -m wordfreq <file> --sort ...`、入力 `z z a`、count `2\tz\n1\ta\n` / word `1\ta\n2\tz\n`、stderr空・終了 `0`、旧本文/空行の保持。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:163-175] |

### Wave 0 Gaps

- [ ] 上記future symbolを正式に採用・収集し、import不在ではなく対象動作の失敗を確認する。[ASSUMED: 試験配置案]
- [ ] 全specシナリオをparameter IDへ対応付け、原文期待値を独立oracleとして保持する。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:30-31]
- [ ] count/word両方の新リスト、入力非破壊、選択multiset保存、I/Oなし、一回接続、連続main分離を検証する。旧wiringの同一性観測はT-01のように更新し外部oracleは維持。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:49-61] [VERIFIED: tests/test_cli.py:166-245,596-622]
- [ ] percent・exclude-short・FILE除外・min-count・version・旧aliasをsortと組み合わせる。新たな契約範囲はOQ回答後に固定し、現行回帰を無断削除しない。[VERIFIED: wordfreq/__main__.py:73-160] [VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-CONTEXT.md:22-31]
- [ ] README本文snapshotを実装前に記録し、選択された配置契約と照合。既存ファイルを上書きせず例を実行。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:173-175] [VERIFIED: tests/test_cli.py:1241-1263]

## Security Domain

設定原文 `"security_enforcement": true` / `"security_asvs_level": 1` / `"security_block_on": "high"`。以下はこのCLIの適用領域の整理であり、ASVS全項目への適合宣言ではない。[VERIFIED: .planning/config.json:50-52]

| Domain | Applicability / standard control | Evidence |
|---|---|---|
| 認証・session・access control | 今回の追加に新設しない。ローカルCLIの実行権限をWeb認証設計に拡張しない。 | 原文「DB、ネットワーク、サービス、認証、永続設定、新しい実行環境は導入しない」。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:88-88] |
| Input validation | 適用。choicesで許可値だけ、値補完/コード実行なし。入力取得より前で終了。 | 原文 `choices=["count", "word"]` / `default="count"`。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:51-55] [CITED: https://docs.python.org/3.14/library/argparse.html#choices] |
| 暗号 | 追加なし。順序比較に暗号処理は計画しない。 | 新規機能範囲はFR-101〜105のみ。[VERIFIED: _bmad-output/initiative-r-45d9515f/prd/prd-r-45d9515f.md:60-78] |
| エラー/出力境界 | 不正入力の部分結果出力と未捕捉取得例外を避け、既存InputErrorを維持。 | 原文 `except (OSError, UnicodeDecodeError)` / `raise InputError`、CLI `sys.exit(1)`。[VERIFIED: wordfreq/sources.py:19-24] [VERIFIED: wordfreq/__main__.py:148-152] |

ASVSのカテゴリ番号・版をこの調査では公式原典と照合していないため、上の領域名を特定版の「V番号」に対応済みとは主張しない。[ASSUMED: ASVS版番号の対応付けは親security工程で要確認]

脅威の検証提案：不正sortを読む前にファイルへ触れること（情報漏えい/不正な副作用）、README例のシェル注入・既存ファイル破壊（tampering）、sortが新フィールドを増やして消費側を壊すこと（integrity）を避ける。対策は既存parse/取得境界のspy、shell=False、exclusive/temp入力、固定bytes比較。脅威分類は設計上の評価 [ASSUMED]、制御の先例は現物。[VERIFIED: tests/test_cli.py:1241-1263,1453-1488]

## Assumptions Log

| ID | Claim / proposal | Risk if wrong | Disposition |
|---|---|---|---|
| A-10-01 | [ASSUMED] 将来Wave0のtest symbol・配置・コマンドsuffix | 未採用名を既存testとして実行してしまう | plannerが採用後にcollection確認。現在の成功証拠ではない。 |
| A-10-02 | [ASSUMED] ASVS版と領域番号の対応 | 古いテンプレート番号を現行規格と誤認 | 親security工程で原典照合。適合宣言しない。 |
| A-10-03 | [ASSUMED] STRIDE等の脅威分類 | リスク評価の過不足 | 技術提案として明示し製品要求にはしない。 |

C-01〜03は仮定を採用したものではなく、**実在する原文・現物の差分と未決の解釈**。製品PRDにある原文 `OQ-4` / `OQ-5` も未受容のまま継承する。新しいsortの仮定として再決定しない。[VERIFIED: _bmad-output/product/prd/prd-product.md:176-177]

## Open Questions

1. **OQ-10-01 — percent出力との適用範囲（C-01）**：2列/word-countのみの規範をpercent未指定に限定し、percent指定は既存列/keyを維持する読替えでよいか。選択肢を人へ返す。percentを削除・拒否する回答はここでは選ばない。[VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:73-81] [VERIFIED: openspec/specs/word-frequency-percentage/spec.md:69-102]
2. **OQ-10-02 — 旧頻度順規範との合成（C-02）**：既存percent/min-count規範の頻度順はsort省略/countだけに適用し、word時は選択集合を保ってword順にする読替えを承認するか。従来specを黙って上書きしない。[VERIFIED: openspec/specs/word-frequency-percentage/spec.md:69-81] [VERIFIED: openspec/specs/minimum-count-filter/spec.md:145-161]
3. **OQ-10-03 — README節の新設（C-03）**：全既存本文後に同名見出しを追加する字義どおりの配置か、既存節を拡張する契約変更か。前者は重複見出し、後者は新設/保持条件の読替え。planner自身では決定しない。[VERIFIED: README.md:1-8,64-94] [VERIFIED: openspec/changes/r-45d9515f/specs/result-ordering/spec.md:163-175]
4. **研究seamの未完部分**：TMPDIR JSON作成権限を持つ親がresearch-planを再実行するか、今回の公式URL fallbackを明示的に許容するか。権限・設定の変更はこのleafでは行わない。入力予定JSONと実エラーは証拠ファイルに残した。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:44-55]

## Sources

### In-repo primary sources — opened this session

- CONTEXT全文、REQUIREMENTS全文、ROADMAP全文、STATE全文、config全文、合成PRD全文を読み、原典のfeature PRD / result-ordering spec / feature spineと照合。具体的な要求値の出典は各節の行範囲を参照。
- 親PRD / 親spine全文、現行 `wordfreq/__main__.py` / `aggregator.py` / `tokenizer.py` / `formatters.py` / `sources.py`、`tests/test_cli.py`（続頁を含む全文）/ `tests/test_aggregator.py`、`pyproject.toml` / `README.md` を読解。
- 合成入力の原文は `## openspec/changes/r-45d9515f/specs/result-ordering/spec.md` とfeature spineを含む。合成だけで古い現状記述を正当化せず現物を優先して差分を記録。[VERIFIED: .planning/argonauts/r-45d9515f-prd.md:112-114,290-405]
- 追加で現行percentage/minimum-count OpenSpecを読み、横断的な順序/出力の規範差を確認。[VERIFIED: openspec/specs/word-frequency-percentage/spec.md:69-116] [VERIFIED: openspec/specs/minimum-count-filter/spec.md:145-175]

### Official documentation / fetched this session

- [CITED: https://docs.python.org/3.14/library/argparse.html#action] — storeは既定action。
- [CITED: https://docs.python.org/3.14/library/argparse.html#choices] — parse時にchoices検査、型変換後に照合。
- [CITED: https://docs.python.org/3.14/library/argparse.html#allow-abbrev] — 一意なオプション名省略。
- [CITED: https://docs.python.org/3.14/library/argparse.html#argparse.ArgumentParser.error] — stderrへusage、終了2。
- [CITED: https://docs.python.org/3.14/howto/sorting.html] — sortedの新リストとkey、in-placeとの差。
- [CITED: https://docs.python.org/3.14/reference/expressions.html#value-comparisons] — Unicodeコードポイント辞書式比較。初回extractで省略されたため再取得のキャッシュ該当箇所をread_fileで読んだ。

### Execution evidence

`.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md` は本セッションの出力記録。現在の実行可否とbaselineだけを裏付け、新機能の完了を意味しない。

## Metadata

- **Research date:** `2026-12-04T07:44:52+09:00`（実測）。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:6-6]
- **Domain:** 既存Python CLIの選択後ordering、parse契約、純粋段と直列化互換。[VERIFIED: _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md:45-61]
- **Confidence:** provider seamの結果を改変しない。`webfetch` / `local` は `LOW`、公式検索を公式本文で照合した `websearch --verified` は `MEDIUM`。HIGHは今回取得していない。localのLOWはseamがunknown providerを扱う結果で、実測やソースのprovenanceを推測へ変える意味ではない。[VERIFIED: .planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/10-RESEARCH-EVIDENCE.md:50-54]
- **Breakdown:** 標準APIはMEDIUM（公式検索/本文照合）、architecture/現物差分は出典検証済みだがprovider分類ではLOW、将来試験symbolと脅威分類はLOW/ASSUMED。契約衝突の解消・人間受容は未確定。
- **Validity:** 数値的有効期限は設定しない。コード・spec・CONTEXT・人の回答が変わった時点で再照合する計画指示。
- **Completion boundary:** 研究成果物の作成まで。research-plan seamは入力書込み拒否により未完、契約判断は親へ返す。実装・依存変更・branch変更・phase遷移・公開・Kanban操作なし。
