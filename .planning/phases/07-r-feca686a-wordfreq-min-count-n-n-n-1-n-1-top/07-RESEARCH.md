# Phase 07: wordfreq --min-count — Research

<user_constraints>
## User Constraints (from CONTEXT.md)

出典: [VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-CONTEXT.md:13-36,65-68]。以下はロック済み本文の逐語引用（データ境界 DATA_736eac40_START）。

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

## Deferred Ideas

GUI/Web、外部連携、別フィルタ、ストリーミング化、新スタック・依存・版固定、配布・運用保証、docs入口への採用は対象外。FR-104は後回しにしない。PRD作成工程だけの変更範囲制限を実装時README禁止とは解釈しない。

DATA_736eac40_END
</user_constraints>

<phase_requirements>
## Phase Requirements

以下の対応値は DATA_1eaa4080_START `REQ-08`, `r-feca686a/FR-101`; `REQ-09`, `r-feca686a/FR-102`; `REQ-10`, `r-feca686a/FR-103`; `REQ-11`, `r-feca686a/FR-104` DATA_1eaa4080_END の逐語転記。[VERIFIED: .planning/REQUIREMENTS.md:15-18]

| ID | Description | Research Support |
|---|---|---|
| REQ-08 | 最小出現回数による包含境界、省略互換、引数境界 | 純粋Counter段、標準整数変換、優先順、全数値シナリオを検証対象化。[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:9-143] |
| REQ-09 | 絞り込み後の上位結果 | 既存ソートを保ち、候補不足・同数・両形式・空結果を検証。[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:145-169] |
| REQ-10 | helpに意味を表示 | 標準help終端、ANSI除去と説明空白正規化、変換エラーの前後。[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:171-191] |
| REQ-11 | README説明と再現可能な例 | Usage原文のコマンドを実行し、期待ブロックのバイトを照合。[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:193-205] |
</phase_requirements>

## Summary

推奨は既存標準ライブラリだけの局所拡張である。新しい頻度フィルタを集計と上位選択の間へ置き、CLIでのみ合成する。外部動作の正本は確定OpenSpec、接続/APIの正本はfeature spineであり、PRD中の過去レビュー案から未決事項を再生成しない。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:102-118,387-405]

現行の集計経路は DATA_e770591c_START `pairs = top_words(count_words(tokens, excluded), args.top)` DATA_e770591c_END である。除外集合の第2引数と短語フィルタを保持して新段を挿入すること。現物には新APIがなく、今回の既存試験合格は新機能合格ではない。[VERIFIED: wordfreq/__main__.py:121-138] [VERIFIED: wordfreq/aggregator.py:1-23]

本セッションの既存回帰はfocused **508 passed in 36.88s**、full **788 passed in 68.13s (0:01:08)**。短いsmokeは **8 passed, 500 deselected in 1.00s**。取得・集計・READMEを変更せず実行した結果である（後述の実行証跡）。Phase06は DATA_8e00cd9e_START `status: verifying` / `stopped_at: Phase06 verification human_needed; six pending checks in 06-UAT; no advancement` DATA_8e00cd9e_END のままであり、研究完了で受容・完了へ進めない。[VERIFIED: .planning/STATE.md:3-6,25-31,83-85]

**Primary recommendation:** ロック済み契約を維持し、単体で非破壊性、CLIで実バイトと優先順、READMEで原文再現の三つの境界を別々に証拠化する。[VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-CONTEXT.md:17-33]

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|---|---|---|---|
| 解析・下限検査・終了 | ローカルCLI | 標準argparse | 単一parserと既存失敗境界を維持。[VERIFIED: wordfreq/__main__.py:73-139] |
| 頻度選別 | 純粋ドメイン処理 | CLI合成 | 新Counterだけを返しI/Oしない。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:387-391] |
| 語抽出・正規化 | tokenizer | — | 頻度段で再正規化しない。[VERIFIED: wordfreq/tokenizer.py:6-22] |
| UTF-8取得 | sources | CLI例外境界 | 取得例外をCLIへ渡す。[VERIFIED: wordfreq/sources.py:15-24,27-49] |
| 上位選択・直列化 | aggregator / formatters | CLI出力 | 既存順序・表現を再利用。[VERIFIED: wordfreq/aggregator.py:21-23] [VERIFIED: wordfreq/formatters.py:5-13] |
| 利用案内・再現契約 | README / CLI help | subprocess検証 | 同じ意味、別の照合規則。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:393-403] |

## Standard Stack

| Component | 現物/観測版 | 用途・制約 | Provenance / confidence |
|---|---|---|---|
| wordfreq | DATA_28d1bf7b_START `version = "0.1.0"`, `dependencies = []` DATA_28d1bf7b_END | 既存プロジェクトを直接実行。依存追加なし | [VERIFIED: pyproject.toml:5-8] |
| Python標準ライブラリ | 実行観測3.14.9 / 取得文書3.14.10 | argparse、Counter、既存jsonを継続。サポート範囲は推定しない | [CITED: https://docs.python.org/3.14/library/argparse.html] / MEDIUM（検索交差確認）、実行は後述証跡 |
| pytest | 実行観測9.2.0 | 現物指定は DATA_1b61dc18_START `dev = ["pytest"]` DATA_1b61dc18_END。固定・更新しない | [VERIFIED: pyproject.toml:10-11] |
| build backend | DATA_8dacc358_START `requires = ["setuptools>=61"]`, `build-backend = "setuptools.build_meta"` DATA_8dacc358_END | 既存配布回帰の前提。今回導入しない | [VERIFIED: pyproject.toml:1-3] |

Installation / Package Legitimacy Audit: **N/A、インストールなし**。新規依存や版固定は対象外なのでregistry最新版への更新やpackage legitimacy照会を実施しない。宣言の欠落からPython/OS互換性を主張しない。[VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-CONTEXT.md:68] [VERIFIED: pyproject.toml:1-14]

Alternatives: 独自正整数型・別CLIライブラリ・Counter.most_commonへの置換は調査選択肢にしない。前二者は固定決定外、後者は同数時が初出順となるため既存語昇順と一致しない。[VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-CONTEXT.md:18-24,68] [CITED: https://docs.python.org/3.14/library/collections.html#collections.Counter.most_common]（公式検索交差確認 MEDIUM）

## Architecture Patterns

### データフローと終端

```text
argv → 既存完全一致version分岐 ─該当→ 既存版出力・終了
       ↓ 非該当
同一parser（整数変換は出現順） ─help到達→ help出力・終了
       ├─解析失敗→ stderr・終了
       ↓
top下限 → min_count下限 → 既存空FILE検査
       ├─下限失敗→ stderr・終了、取得なし
       ↓
任意の除外ファイル取得/正規化 → 入力UTF-8取得
       ├─取得失敗→ 既存役割別診断・終了
       ↓
語抽出/casefold → 任意の短語選別 → 除外集合付き計数
       ↓
頻度Counter → 新しい頻度Counterへ閾値選別 → 既存上位選択
       ↓
共通text/JSON整形 → CLI stdout → 成功終了
```

図は現行境界とロック済み追加契約を合成した推奨で、実装済み図ではない。既存version走査を増やさず、新引数の事前走査も作らない。[VERIFIED: wordfreq/__main__.py:14-20,98-139] [VERIFIED: .planning/argonauts/r-feca686a-prd.md:391-397]

重要な差分は、現行計数APIが DATA_99286346_START `def count_words(` / `tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()` / `) -> Counter[str]:` DATA_99286346_END である点。spineの1引数維持という記載を理由に、第2引数付き既存利用を落とさない。[VERIFIED: wordfreq/aggregator.py:14-18]

推奨構造は既存モジュール内の追加だけとする。READMEの既存 DATA_d3266244_START `## 使い方` DATA_d3266244_END 節は除外機能の試験が参照している。英語Usageを新設する際、この節や既存最初のsh例を壊さず、別の独立した再現例として追加する。[VERIFIED: README.md:5-24] [VERIFIED: tests/test_cli.py:1617-1644] [VERIFIED: .planning/argonauts/r-feca686a-prd.md:399-403]

### 順序を出力だけで証明しない

頻度下限フィルタと頻度順topは、多くの入力で実施順を逆にしても同じ結果になり得る。したがって段順の証拠は出力例だけでなく、CLI内呼出し観測で計数結果→新Counter→topの受渡しを確認すること。これは固定接続を検証するための研究上の推奨であり、新たな外部仕様ではない。[VERIFIED: wordfreq/aggregator.py:21-23] [VERIFIED: .planning/argonauts/r-feca686a-prd.md:391]（演繹、MEDIUM）

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | 根拠 |
|---|---|---|---|
| 数値文法 | regex正整数、ASCII限定、固定桁上限 | 既存type=int | 符号・空白・Unicode十進数字・桁間underscoreはintの文法。[CITED: https://docs.python.org/3.14/builtins/functions.html#int] |
| help/重複/省略 | 全argvの再走査、二重parse、独自help | 標準store/helpと単一parse | helpは表示後終了、同じdestは最後の値が勝つ。[CITED: https://docs.python.org/3.14/library/argparse.html#action] [CITED: https://docs.python.org/3.14/library/argparse.html#dest] |
| ソート | 新しいランキング、形式別選別 | 既存top_words | 既存比較キーを保持。[VERIFIED: wordfreq/aggregator.py:21-23] |
| 新APIの引数エラー | 純粋段でparser.error/exit | CLIで検証済み入力 | ロック済み前提。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:391-397] |
| JSON/エラー処理 | 新serializer、sourcesの書換え | 既存formatter/InputError | 既存出力所有・取得境界を保持。[VERIFIED: wordfreq/formatters.py:5-13] [VERIFIED: wordfreq/sources.py:19-24] |

## Common Pitfalls

1. **usage中のオプション名を「両エラー表示」と誤認する。** argparseのusageには両方の名前が載り得る。最終診断の内容を区別し、下限メッセージや変換診断が一つであることを確認する。既存試験も診断句を個別に検査している。[VERIFIED: tests/test_cli.py:159-176] [CITED: https://docs.python.org/3.14/library/argparse.html#invalid-arguments]
2. **helpを常に最優先と実装する。** 数値変換エラーが先ならhelpに届かず、helpが先なら後続変換も下限検査も行わない。既存top parserの実測でもこの差が再現した（実行証跡）。min-count側の合格はまだ未測定。[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:171-191]
3. **反復時に各出現の下限を検査する。** 整数の最終値だけが対象であり、途中の変換失敗は救済されない。独自typeによる正整数検査はこの契約を壊す。[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:127-143]
4. **5000桁試験を環境依存のままにする。** 今回の変換上限実測は4300。将来の子プロセス試験では環境の整数変換上限を明示し、その子が実際に想定値であることも確認する。製品側の上限変更・無効化はしない。公式文書は変換制限のDoS対策を説明する。[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:71-77] [CITED: https://docs.python.org/3.14/builtins/stdtypes.html#int-max-str-digits]
5. **同じ期待値を製品formatterから作る。** 新機能試験は独立した期待バイトを使う。既存helperのtext=Trueは改行変換を伴うため、READMEの厳密照合にはbytes版を使う。[VERIFIED: tests/test_cli.py:17-28,501-510,532-537]
6. **README出力をstrip/splitで正規化する。** 説明だけを正規化し、出力ブロックはフェンスだけ外して生UTF-8バイトを比較する。成功失敗いずれも自分で作ったsampleを削除し既存ファイルは保護する。[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:199-205]
7. **実権限試験のskipを成功証拠にする。** 既存試験はchmod拒否を実効ユーザーが迂回する場合、理由付きskipと別のPermissionError注入を区別している。既存方針を踏襲し、本研究で新機能の権限境界を試験済みとはしない。[VERIFIED: tests/test_cli.py:178-200,232-238]

## Code Examples

ここには実装案を作らず、計画が参照すべき既存コードと固定APIを示す。

### 現行ソート（逐語引用）

DATA_cbf4ed3e_START
```python
def top_words(counts: Counter[str], n: int) -> list[tuple[str, int]]:
    """Return up to n pairs by descending count, then ascending word."""
    return sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]
```
DATA_cbf4ed3e_END
[VERIFIED: wordfreq/aggregator.py:21-23]

### 新段の固定署名・既存整数型指定（逐語引用）

DATA_10d91021_START
```text
filter_counts(counts: Counter[str], min_count: int) -> Counter[str]
type=int
default=1
metavar="N"
parser.error("--min-count must be >= 1")
```
DATA_10d91021_END
各トークンは固定契約からの引用であり、新しい実装ではない。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:391-397]

### 再現例の外部契約（逐語引用、実行未実施）

DATA_f5bd02c6_START
```text
python3 -m wordfreq sample.txt --min-count 2 --top 5
```
期待値のバイト表現: `3\tapple\n2\tbanana\n`
DATA_f5bd02c6_END
[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:203-205]。これはREADME本文から抽出して初めて検証対象になる。今回、仮のREADMEや新機能テストは作成・実行していない。

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|---|---|---|
| — | 新規の製品仮定なし。既存Phase06の未受容仮定は残す | Open Questions | 研究・回帰GREENを承認と取り違えない |

学習記憶のみを根拠にした[ASSUMED]の技術主張は採用していない。取得providerのLOW判定は、未確認の製品判断を意味しない。公式本文・既存ソース・実行証拠を分けて示している。[VERIFIED: .planning/STATE.md:25-31,83-85]

## Open Questions

- 新機能の仕様/APIについて新たな依頼者判断は要求しない。固定契約と確定仕様を使用する。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:456-458]
- 実行・受容ゲートは残る。Phase07の依存は DATA_dbb4ee3a_START `**Depends on:** Phase 6` DATA_dbb4ee3a_END であり、Phase06の DATA_56c7ceab_START `Status: human_needed` DATA_56c7ceab_END と既存未受容事項を解除しない。研究は計画準備だけで、実装着手承認ではない。[VERIFIED: .planning/ROADMAP.md:82-87] [VERIFIED: .planning/STATE.md:25-29,83-85]
- Python/OSの保証範囲は本featureで新設しない。実測した環境と将来の対応保証は別である。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:451-454]

## Environment Availability

| Dependency | Available / 観測 | Fallback / Scope |
|---|---|---|
| python3 | Python 3.14.9 | 既存ソース実行と全回帰で使用。対応範囲保証ではない |
| pytest | pytest 9.2.0 | 利用可能、追加導入なし |
| 整数変換上限 | 4300 | 現行top parserへ5000桁を渡し、変換エラーで終了を実測 |
| Context7 / ctx7 / Jina | MCP提供なし、command -v ctx7も未検出 | インストールせずweb_extract（webfetch）と公式web_searchを使用 |
| HERMES / project skills | HERMES.md、.hermes/HERMES.md、.hermes/skills、.agents/skillsはread/probeで未検出 | 追加のプロジェクト固有指示なし。agent-skills --skills-onlyは空出力・終了0 |
| Graph context | graphify statusがdisabled | 有効化せず現物ソースから調査 |

上表のavailabilityはこのセッションの実行/読取結果だけを表す。必須ランタイムと試験基盤は利用可能。製品に外部サービス依存は追加しない。[VERIFIED: wordfreq/__main__.py:1-11,121-138] [VERIFIED: .planning/argonauts/r-feca686a-prd.md:432-436]。初回の複合コマンドに含まれたpython3 -cは承認ゲートで実行前に拒否されたため、.planning/tmpの研究専用スクリプトへ切替えた。拒否を試験失敗・機能失敗と扱っていない。

## Validation Architecture

### Test Framework

設定は DATA_eb727f5b_START `"nyquist_validation": true`, `"security_enforcement": true`, `"security_asvs_level": 1`, `"security_block_on": "high"` DATA_eb727f5b_END。[VERIFIED: .planning/config.json:21-26,50-52]

| Property | Value |
|---|---|
| Framework | pytest、実測9.2.0。宣言は上記Standard Stack参照 |
| Config file | pyproject.tomlにはbuild/project/setuptools設定のみ。pytest専用設定・conftestは今回の探索で未検出。既存fixtureを使う [VERIFIED: pyproject.toml:1-14] [VERIFIED: tests/test_cli.py:31-56] |
| Quick command | 下記smoke（既存8件、実測1.00s）。新機能対象を追加する際も選択結果0件を合格にしない |
| Focused regression | 下記focused（実測36.88s、30秒未満とは主張しない） |
| Full suite | 下記full（実測68.13s） |

```sh
# Quick — 実行済み既存smoke
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -k 'test_count_words_counts_an_iterator or test_top_words or test_default_text_normalizes_sorts_and_limits_to_ten or test_top_zero_is_usage_error_before_input_read or test_empty_file_is_success' -q -p no:cacheprovider --basetemp="$TMPDIR/07-research-smoke"
# Focused regression — 実行済み
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider --basetemp="$TMPDIR/07-research-quick"
# Full suite — 実行済み
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider --basetemp="$TMPDIR/07-research-full"
```

これらは本研究で実行したコマンドの転記。将来の実行では専用のbasetempを使い、TMPDIRがworkspace/cache内であることを確認する。既存試験の入力作成パターンは DATA_f075a7e4_START `path = tmp_path / "input.txt"`, `path.write_bytes(data)` DATA_f075a7e4_END、実subprocess helperは DATA_afde5de1_START `[sys.executable, "-m", "wordfreq", *map(str, args)]` DATA_afde5de1_END。[VERIFIED: tests/test_cli.py:24-28,501-507]

### Phase Requirements → Test Map

下表の追加対象コマンドは**将来用セレクタの提案**。`min_count`という新規テスト名規約は未実装で、今回実行していない。配置先の既存ファイルは存在するが、機能試験はWave0ギャップである。[VERIFIED: tests/test_aggregator.py:1-208] [VERIFIED: tests/test_cli.py:1-1711]

| Req ID | Behavior | Test Type | Automated Command（将来） | File Exists? |
|---|---|---|---|---|
| REQ-08 | 新Counter・非破壊・空・包含境界・呼出し間分離 | unit | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py -k min_count -q -p no:cacheprovider` | 配置先あり、追加試験なし |
| REQ-08 | 数値文法・重複・診断・取得前検査・省略/1互換 | CLI subprocess + main境界観測 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -k min_count_arguments -q -p no:cacheprovider` | 配置先あり、追加試験なし |
| REQ-09 | 上位選択、同数、候補不足、空、両形式、段順 | CLI bytes + 呼出し受渡し観測 | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -k min_count_output -q -p no:cacheprovider` | 配置先あり、追加試験なし |
| REQ-10 | help静的説明と到達順 | CLI bytes + no-I/O guard | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -k min_count_help -q -p no:cacheprovider` | 配置先あり、追加試験なし |
| REQ-11 | Usage説明と原文実行、完全バイト一致、保護・後始末 | docs integration | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -k min_count_readme -q -p no:cacheprovider` | 配置先あり、追加試験なし |

上記各セレクタは小分けで30秒未満を目標に後続実測する。名前・実行時間はまだ確定していない研究上の提案であり、既存の合格実績ではない。テスト配置/具体名の裁量はCONTEXTが明示する。[VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-CONTEXT.md:35-36]

### シナリオ網羅の引継ぎ

| 要求群 | 後続が落としてはいけないシナリオ | 仕様根拠 |
|---|---|---|
| REQ-08 基本・互換 | 閾値未満/一致/超過、casefold、既定/明示1、12種類で既定top、text/JSONで旧結果比較 | [VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:15-39] |
| REQ-08 数値拒否 | 0/負値の両形式、abc/1.5/空、欠落、-abc分離と等号、file.txt値位置、4300環境の5000桁 | [VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:47-73] |
| REQ-08 数値受理・prefix | 前後空白、+符号、全角/Arabic-Indic、1_0、一意な4つの短縮 | [VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:81-95] |
| REQ-08/09 優先・取得 | 不存在より下限、両下限はtop、変換が下限より先、複数変換はargv順、存在しない/dir/権限/不正UTF-8 | [VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:103-125] |
| REQ-08 重複 | 最後の値、途中0を後の正常値で置換、途中の変換エラーは置換不可 | [VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:133-143] |
| REQ-09 結果 | top併用、候補不足、同数JSON、全件除外/空の両形式 | [VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:151-169] |
| REQ-10 案内 | 入力なしhelp、help前の変換、help後の変換、0の後にhelp | [VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:177-191] |
| REQ-11 README | 同じUsage節、必須英語句、原文コマンド、実タブ+LF、sample保護、finally後始末 | [VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:199-205] |

引数エラー/取得失敗時の非到達性は、実subprocessの出力・終了と、mainのguardによる取得/純粋段の呼出し禁止を組み合わせる。既存の除外・短語・完全一致version・連続main回帰を保持する。[VERIFIED: tests/test_cli.py:204-231,334-367,397-436]

### Sampling Rate

- 各task commit: quickと、そのtaskの新機能セレクタを実行し、選択0件を拒否する。
- 各wave統合: focusedとREADME再現を実行し、feature完成時はfullも実施する。
- Phase gate: 全新規シナリオとfullがGREENであることを要求するが、人の受容は別ゲートとして維持する。

上記は研究上の検証推奨でありwaveや実装計画そのものではない。必須全回帰・再現検証・受容分離は固定条件。[VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-CONTEXT.md:32-36]

### Wave 0 Gaps

- 新APIの包含/新Counter/非破壊/I-O禁止・複数呼出し分離の単体試験。
- 数値/優先/help/両形式/既存オプション併用のCLI試験と呼出し順観測。
- READMEのUsage追加後、説明正規化と出力非正規化を分ける原文抽出・再現検証。
- 新規frameworkや共通fixtureの必須追加は現物からは見出していない。既存tmp_path/monkeypatch/capsysbinary/subprocessを再利用する。

これらの不足は現行ソース/APIと試験の全読取に基づく。研究では穴埋めしない。[VERIFIED: wordfreq/aggregator.py:1-23] [VERIFIED: wordfreq/__main__.py:73-95,115-139] [VERIFIED: tests/test_cli.py:17-28,56-59,1617-1644]

### 実行証跡（このセッション）

以下は上記コマンドの実出力を短く保存したもの。新feature試験ではない。

```text
Python 3.14.9
pytest 9.2.0
Quick:   8 passed, 500 deselected in 1.00s
Focused: 508 passed in 36.88s
Full:    788 passed in 68.13s (0:01:08)
integer_conversion_limit 4300
new_filter_exists False
```

研究専用probeは既存build_parserのtopを対象とし、空白/符号/Unicode数字→2、1_0→10、反復0→2では最終2、分離-abc→expected one argument、等号-abc→invalid int value、変換エラー前置help→2、help前置→0、top=0の後help→0、5000桁→2を実測した。これは既存parserの特性確認であり、min-count実装の代替試験ではない。[VERIFIED: .planning/tmp/07-baseline-probe.py:1-29] [VERIFIED: wordfreq/__main__.py:73-95]

## Security Domain

### Enforcement / ASVS L1

設定のL1・high blockは上記引用どおり維持する。高重大度が未解決なら後続実装/検証を通過させない。ASVSはWebアプリケーション技術統制の標準であり、ローカルCLIへ適用できる観点のみを使う。ここでASVS適合・L1認証・完全監査完了を主張しない。[VERIFIED: .planning/config.json:50-52] [CITED: https://owasp.org/www-project-application-security-verification-standard/]

下表のV番号/名称はcanonical researcherテンプレートの**旧カテゴリ見出し**として示す。現行ASVSのversion付き統制番号と読み替えない。OWASPは番号変更の可能性とversion付き参照を明示している。[CITED: https://owasp.org/www-project-application-security-verification-standard/]

| ASVSカテゴリ見出し | Applies | 根拠と標準的統制 |
|---|---|---|
| V2 Authentication | N/A | 認証境界を追加しない。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:432] |
| V3 Session Management | N/A | 常駐/セッションを追加しない。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:432] |
| V4 Access Control | OS権限境界のみ | 許可拡張をせず、既存取得/権限失敗の診断を維持。[VERIFIED: wordfreq/sources.py:19-24,31-49] |
| V5 Input Validation | yes | 標準整数変換、解析後下限、取得前検査。独自文字列実行なし。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:393-397] |
| V6 Cryptography | N/A | 暗号処理を新設しない。ローカルメモリ内CLIの拡張だけ。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:432-436] |
| ファイル/エラー境界 | yes | README検証の既存ファイル保護、入力読取りのみ、診断にtracebackなし。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:403,432] |

### Known Threat Patterns / STRIDE

| Pattern | STRIDE | Mitigation / 後続証拠 |
|---|---|---|
| 巨大十進文字列による変換負荷 | Denial of Service | 実行環境のint制限を維持し、変換上限試験。固定上限追加や無効化なし。[CITED: https://docs.python.org/3.14/builtins/stdtypes.html#int-max-str-digits] |
| 引数エラー前のファイルアクセス | Information disclosure / Tampering | 引数優先とno-I/O guardで検証。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:397] |
| README再現時の上書き・残留 | Tampering | 不存在前提、既存時は別コピー、自分のsampleのみfinally削除。[VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:204-205] |
| 入力破壊・呼出し間可変状態 | Tampering | 新Counterと元値保持、連続mainを別途観測。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:380-382,391] |
| 文書コマンドの意図外実行 | Tampering | 検証対象をレビュー済みREADMEの固定単独行に限定し、入力データをshellコードへ補間しない。既存subprocessのargv方式を再利用する推奨。[VERIFIED: tests/test_cli.py:24-28] [VERIFIED: openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md:204] |

本研究では新featureの脅威をclosedにしていない。全件読込/無制限種類数等への新しい性能保証やストリーミング化は範囲外。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:451-454]

## Sources

### Primary — opened repository authority

- CONTEXT: D-01〜11、discretion、deferred（冒頭逐語引用）。
- REQUIREMENTS / ROADMAP / STATE: 対応と依存・受容待ち（各節の行参照）。
- 集約PRDと個別feature PRD / OpenSpec / spine、親PRDと親spineを全文読取。外部契約と実装済み現物を区別した。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:1-458]
- CLI / aggregator / tokenizer / sources / formatters / pyproject / README / test_cli / test_aggregatorを現物読取。詳細値は各節の逐語引用付き参照。

### Official documentation — actual providerを明示

- https://docs.python.org/3.14/library/argparse.html — store/type/help/last dest/prefix/エラー。web_extractで公式本文取得、既存parser probeで交差確認。
- https://docs.python.org/3.14/builtins/functions.html#int — 数値表記。公式検索と取得本文を交差確認（MEDIUM）。
- https://docs.python.org/3.14/library/collections.html#collections.Counter — mappingとmost_common同数時の初出順。公式検索と取得本文を交差確認（MEDIUM）。
- https://docs.python.org/3.14/builtins/stdtypes.html#int-max-str-digits — 変換制限・DoS。元library/stdtypes URLから公式builtinsへ移動する文書を取得、実上限をprobe。
- https://owasp.org/www-project-application-security-verification-standard/ — 適用範囲・version識別。認証の根拠にはしない。

上記は[CITED]根拠。Python取得ページの表示は3.14.10で作業3.14.9と区別し、ページの更新日/公開日は本研究で確定していない。/3汎用URLの検索結果は3.15.2に進む場合があったため、3.14本文と現物probeを優先した。学習記憶や検索だけの第三者記事を仕様の根拠にはしていない。

### Provider seams / confidence honesty

research-planは既存argparseキーにfresh cache hit、他の3問にJinaを返した。利用できるMCP/ctx7/Jinaがないため、許可済みfallbackのweb_extract（実provider分類webfetch）で公式ページを再取得した。Context7利用と偽記しない。classify-confidenceの実出力はwebfetch（verified有無とも）**LOW**、公式交差確認を付けたwebsearchは**MEDIUM**。同seam実装ではwebfetchが既知authorityに登録されていないためLOWとなる。これを勝手にHIGHへ引き上げず、取得digestは実provider=webfetch、LOWでresearch-storeへ保存した。[VERIFIED: /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/lib/research-provider.cjs:20-36,46-67]

research-storeはsource=webを明示してプロジェクト内へ保存した。保存先決定の原文は DATA_8d94525d_START `return node_path_1.default.join(cwd, '.planning', 'research', '.cache');` DATA_8d94525d_END。外部home側のcurated保存は使用していない。[VERIFIED: /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/lib/research-store.cjs:62-70,91-106]

## Metadata

- **Researched:** 2026-12-03（JST、date -I実測）。
- **Domain:** 既存Python CLIの頻度フィルタ、標準引数解析、README再現契約。[VERIFIED: .planning/argonauts/r-feca686a-prd.md:387-403]
- **Confidence:** 全体MEDIUM。公式検索交差確認はseam値MEDIUM。公式取得provider webfetchはseam値LOWのまま。ソース現物・既存試験実行は[VERIFIED]で別掲し、全体HIGHにしない。
- **Standard stack:** MEDIUM（現物宣言＋実ランタイム＋既存全回帰）。新規依存なし。
- **Architecture:** MEDIUM（固定spineと現物接続の照合、feature未実装）。
- **Pitfalls:** MEDIUM（公式本文/検索と現行top parserの独立probe、新引数側は後続確認）。
- **Validity:** 次のソース/仕様/CONTEXT/実行環境変更まで。固定の将来互換性・30日保証は与えない。
- **Scope:** RESEARCHのみ。CONTEXT/VALIDATION/PLAN/受容/board lifecycleは本研究の所有外。コミット対象はこの研究成果物だけ。
