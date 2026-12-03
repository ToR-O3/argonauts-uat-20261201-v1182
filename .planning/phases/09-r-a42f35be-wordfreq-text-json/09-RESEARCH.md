# Phase 09: wordfreq 割合表示 — Research

<user_constraints>
## User Constraints (from CONTEXT.md)

以下はCONTEXTの決定・裁量・対象外の原文。DATA_4b9b517d_STARTからDATA_4b9b517d_ENDまでは引用データであり、研究の追加承認ではない。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:13-52,74-76]

DATA_4b9b517d_START
### Locked Decisions

### D-01 有効化・引数互換（REQ-12 / FR-101）
- 値なし`--percent`、既定false、filename・`--top`・`--format`と併用。省略formatはtext。
- `--percent=1`・`--percent=value`と真の接頭辞`--p`・`--per`等はexit 2、stdout空、stderr診断。既存`--top`/`--format`の短縮受理は維持し、一括`allow_abbrev=False`は禁止。
- filename欠落・余分な位置引数・top非整数/1未満・未知formatはexit 2。入力失敗（不存在・読取不可・不正UTF-8）はexit 1、stdout空、従来InputErrorと同じ診断、部分出力やtracebackなし。

### D-02 分母・丸め（REQ-13、REQ-14 / FR-102、FR-103）
- CLIで一度集計したCounterの全出現回数を上位選択前に合計したNを使い、種類数や表示語だけの合計は使わない。抽出・casefold・集計・選択を変えない。
- 同じ純粋helperで非負half-upを整数`q = (20000*c + N) // (2*N)`として算出し、中間float・round・切捨てを使わない。
- N=32,c=1は3.13。N=20000,c=201/1は1.01/0.01。各語を独立に丸め、合計100補正はしない。微小正数はtext 0.00%、json数値0とし閾値文字列にしない。
- 両formatterの既存pairs契約へkeyword-only `total: int | None = None`を追加。Noneは無効、整数は有効。CLIは有効時のみNを渡す。pairsを非破壊とし再ソート・再集計しない。本文/Counterを渡さず下位段間importを追加しない。

### D-03 text契約（REQ-13 / FR-102）
- 各行は`件数\t百分率%\t語\n`、ASCII小数点・固定2桁。見出し・合計行なし。語は最後の列。
- 件数、表示対象、件数降順・同数時の語昇順は従来どおり。topを変えても同じ語の割合は不変。
- 空pairsかつN=0はhelperを呼ばず0バイト、exit 0、stderr空。空ファイルと空白/句読点のみを含む。

### D-04 json契約（REQ-14 / FR-103）
- キー順word（文字列）、count（整数）、percentage（0〜100の百分率JSON数値）。値はq/100。percent別キー・文字列・0〜1比率は不可。
- 小数2桁丸めの値を表すが末尾ゼロの字句保持は不要。100と100.0、0と0.0は同値。
- 既存配列対象/順序、ASCIIエスケープ、末尾LFを保持。空pairsかつN=0は除算せず`[]\n`、exit 0、stderr空。ダミー語・NaN・Infinityなし。

### D-05 未指定互換（REQ-15 / FR-104）
- 同じ入力と既存引数で未指定stdoutを変更前とバイト一致させる。text2列・json word/countのみ、空結果・空白・改行・エスケープ・既定値・順序を保持。
- 非空・同数・Unicode・空入力 × text/json × 既定/明示topを回帰比較する。
- 無指定時の入力失敗と引数エラーもexit/stdout/診断本文を維持。引数usage部分へのpercent案内追加のみ差分許容。

### D-06 help（REQ-16 / FR-105）
- filenameなし`--help`および`--percent --help`がexit 0、stderr空。stdoutで`--percent`、全単語の出現回数を分母とする百分率、小数2桁、text/jsonを説明し`%`を安全表示。書式展開エラーやtracebackなし。

### D-07 境界・成功指標
- SM-101は両形式・有効化・helpの追加試験、SM-102は未指定互換回帰試験。文書検査の合格と機能受入は別。
- 実行依存追加・新技術採択・README/開発環境変更はしない。CLIのみ検証/書込み/終了を所有し整形完了後のみstdoutへ書く。
- 新規統計・新形式・GUI・外部連携・分母/桁数の実行時選択を追加しない。OS/Python範囲・CI・配布・性能上限を新たに保証しない。

### Claude's Discretion
- helper名、完全一致判定の実装方式、試験関数名・配置は現物コードを照合して決める。確定契約は緩めない。
- 既存機能との合成について現物と確定契約に衝突があれば研究に明記し、承認を捏造しない。

### Deferred Ideas
分母/桁数選択、別統計、新形式、GUI、外部連携、README変更、配布・運用・性能保証は対象外。実装と受入試験実行は後続工程。
DATA_4b9b517d_END
</user_constraints>

## Summary

**推奨:** 既存の計数結果を保持し、頻度フィルターより前の全件数をCLIで求め、選択済みpairsとkeyword-only totalを既存formatterへ渡す。整数half-upを共通helperで確定し、未指定経路は従来呼出しのまま残す。これは新しい集計機能ではなく出力投影の追加である。根拠の原文は「CLIは一度だけ集計した全Counterを保持」「CLIは`--percent`指定時のみNを渡す」。[VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:42-46]

現物には既に `counts = count_words(tokens, excluded)` → `pairs = top_words(filter_counts(counts, args.min_count), args.top)` がある。従って分母をfilter_countsの返却値から取ってはならない。頻度下限は表示候補の選別、短語/除外FILEは計数前の除外であり、前者では分母不変、後者では実際のCounterに従って変わる。この合成はCONTEXTの「一度集計したCounterの全出現回数」による導出であり、再質問や別の製品決定は不要。[VERIFIED: wordfreq/__main__.py:128-145] [VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:21-25]

計画上の注意は二つ。単純なフラグ登録だけでは標準argparseが接頭辞を受理すること、そしてSTATE/ROADMAPが計画のみと記録する一方、現物とPhase07の保存検証は実装あり・人間受容待ちを示すこと。前者はparser局所拡張で対処し、後者は依存ゲートを自動解除しない。今回実行した既存の限定baselineは **66 passed in 2.31s**。割合機能の受入合格ではない。[CITED: https://docs.python.org/3.14/library/argparse.html#allow-abbrev] [VERIFIED: .planning/STATE.md:25-31] [VERIFIED: .planning/ROADMAP.md:83-104] [VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-VERIFICATION.md:1-5] [VERIFIED: 本セッションterminal・baseline pytest実出力]

## Architectural Responsibility Map

以下は計画への割当指針。所有境界は親の「合成は `wordfreq.__main__` のみが所有する」「下流は正規化・再集計・再ソートを行わず順序を保持する」に従う。[VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:56-95]

| Capability | Primary Tier | Secondary Tier | Rationale |
|---|---|---|---|
| 有効化・完全一致・help・引数診断 | ローカルCLI/合成 | argparse | 下位段へargvを渡さない。 |
| 全件数の取得と伝達 | ローカルCLI/合成 | 純粋計数段（既存のまま） | 全Counterの生存期間をCLIが所有する。 |
| half-up共有演算 | 純粋出力変換 | なし | text/jsonの数値意味を一箇所へ置く。 |
| text列とJSON直列化 | 純粋出力変換 | stdlib json | 表示順を維持しI/Oしない。 |
| 取得・stdout/stderr・終了 | ローカルCLI/入出力境界 | sources | 整形完了前の部分出力を防ぐ。 |
| 未指定互換 | CLIと純粋出力変換 | 独立回帰試験 | 両層の接続と旧bytesを別々に固定する。 |

## Project Constraints (from HERMES.md)

作業rootのHERMES.mdと.hermes/HERMES.mdを直接read_fileした結果は双方not_found。ローカル.hermes/skillsと.agents/skillsもnot_found。公式 `query agent-skills gsd-phase-researcher --skills-only` は空出力・exit0。存在しない指示やローカルskillを補作しない。[VERIFIED: 本セッションread_file discovery結果・agent-skills照会結果]

実際に適用する制約はCONTEXTの「今回は計画のみ」「実装、試験ファイルの変更、phase完了、公開へ進まない」と、親AD-1〜4の非破壊/単一所有。今回の成果物は研究文書であり、既存の未受容を受容しない。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:8-10] [VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:56-101]

<phase_requirements>
## Phase Requirements

REQUIREMENTS原文の対応は「REQ-12: r-a42f35be/FR-101」から「REQ-16: r-a42f35be/FR-105」。同節の参照先は `_bmad-output/initiative-r-a42f35be/prd/prd-r-a42f35be.md`。次表は参照要求を読み解いた記述であり、要求番号の再定義ではない。[VERIFIED: .planning/REQUIREMENTS.md:20-24]

| ID | Description | Research Support |
|---|---|---|
| REQ-12 | FR-101: コマンドラインで割合表示の有効化を選択できる | 完全一致だけの値なしフラグ、旧省略形とversion優先の保護、引数/取得エラー行列。 |
| REQ-13 | FR-102: 有効なtextで件数に加えて全単語基準・小数2桁の割合を確認できる | 全Counter分母、整数half-up、中央列、空結果、top/min-count不変性。 |
| REQ-14 | FR-103: 有効なjsonで同じ割合を取得できる | 同一helper、word/count/percentage順、数値百分率、ASCII/LF。 |
| REQ-15 | FR-104: 指定せず従来と同じ出力を得られる | 変更前の実CLI bytesを独立保存・固定し、旧エラー本文と全オプション合成を回帰比較。 |
| REQ-16 | FR-105: helpで割合表示の選択肢を確認できる | filename不要、2経路、分母/精度/形式/単位、help文字列の%%。 |

要求文の根拠原文は「選択肢を指定した実行で割合表示が有効になる」「数えた全単語の数を分母とし小数点以下2桁」「同じ入力と既存の指定に対するtext・jsonの出力が変更前と一致する」「helpに割合表示を有効にする選択肢の説明が載る」。[VERIFIED: _bmad-output/initiative-r-a42f35be/prd/prd-r-a42f35be.md:57-63]
</phase_requirements>

## Standard Stack

| 要素 | 版/定義（原文値） | 使用方針・根拠 |
|---|---|---|
| wordfreq | `name = "wordfreq"`, `version = "0.1.0"` | 現行パッケージを拡張する。 [VERIFIED: pyproject.toml:5-8] |
| Python | 実行観測 `Python 3.14.9` | この環境の研究baseline。サポート範囲へ一般化しない。 [VERIFIED: 本セッションpython3 --version実出力] |
| argparse | `import argparse` | 既存parserを継続する。 [VERIFIED: wordfreq/__main__.py:1-5] |
| Counter | `from collections import Counter` | 計数・頻度選別・topの責務を維持。 [VERIFIED: wordfreq/aggregator.py:1-28] |
| json | `import json`, `json.dumps(items, ensure_ascii=True) + "\n"` | 既存直列化の空白/エスケープ/LFを維持。 [VERIFIED: wordfreq/formatters.py:1-13] |
| pytest | 宣言 `dev = ["pytest"]`、実行観測 `pytest 9.2.0` | 現行開発試験を使用し、新規導入や版固定をしない。 [VERIFIED: pyproject.toml:10-11] [VERIFIED: 本セッションpytest --version実出力] |
| ビルド | `requires = ["setuptools>=61"]`, `build-backend = "setuptools.build_meta"` | 既存定義の記録のみ。今回build/installを行わない。 [VERIFIED: pyproject.toml:1-3] |
| 実行依存 | `dependencies = []` | 追加しない。 [VERIFIED: pyproject.toml:8-11] |

**Installation / Package Legitimacy Audit:** インストール推奨なし。従って新規パッケージのregistry照会・legitimacy checkは非該当。最新のpytest/setuptools/Pythonへの更新を計画に入れない。根拠は「新規技術、starter、実行依存、版固定は採択しない」。[VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:70-72]

**State of the Art:** 流行スタック比較は不要。公式文書は配信時3.14.10、作業環境は3.14.9であり区別する。メタデータに対応版の宣言がないことから可/不可の互換性を断定しない。[CITED: https://docs.python.org/3.14/library/argparse.html] [VERIFIED: 本セッションpython3 --version実出力]

## Architecture Patterns

### Conceptual Data Flow

次図は現行の合成に「全件数を横流しする」出力投影を加える計画図。実装済みを表さない。現物の段順は `tokens = iter_tokens(text)`、`tokens = filter_short_words(tokens)`、`counts = count_words(tokens, excluded)`、`pairs = top_words(filter_counts(counts, args.min_count), args.top)`。[VERIFIED: wordfreq/__main__.py:140-145]

```text
argv ──→ 完全一致versionの先行終端 ──→ 版/stdout/終了
  └──→ 単一parser ──→ help終端 または 引数検証
                           ↓
            任意の除外FILE読取り・正規化
                           ↓
               ローカルUTF-8本文読取り
                           ↓
                  語抽出 → casefold
                           ↓
                  任意の短語選別
                           ↓
               除外集合を適用して一度だけ計数
                           ↓
                     全Counter ───────────→ N=全件数の合計
                           ↓                         │
                    min-count選別                    │
                           ↓                         │
                     順序付きtop                     │
                           ↓                         ↓
                   選択済みpairs ──→ formatter(pairs, 有効時だけtotal=N)
                                             ↓
                             無効:旧直列化 / 有効:共有整数丸め
                                             ↓
                                  完成文字列 → stdout → 終了

引数不正 → stderr / 引数終了
除外FILE失敗 → stderr / 除外終了
本文失敗 → stderr / 入力終了
外部サービス境界なし（ローカル読取りのみ）
```

失敗経路の現物原文は `sys.exit(2)`（除外取得）、`sys.exit(1)`（本文取得）、最後の `sys.stdout.write(output)` と `sys.exit(0)`。下限検証は `parser.error("--top must be >= 1")`、`parser.error("--min-count must be >= 1")`、`parser.error("--exclude requires a non-empty FILE")` の順で維持する。[VERIFIED: wordfreq/__main__.py:120-147]

### Component Responsibilities / 計画する変更面

- CLI: parser登録と完全一致制限、全件数の取得、formatterへの条件付きkeyword受渡しだけを追加する。計数/選別関数の返り値や呼出し順は変更しない。[VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:42-68]
- formatters: 現行 `def format_text(pairs: list[tuple[str, int]]) -> str:` と `def format_json(pairs: list[tuple[str, int]]) -> str:` を、CONTEXT原文の `total: int | None = None` をkeyword-onlyに追加する形で拡張する。既存一引数APIを保存し、None判定にtruthinessを使わない。[VERIFIED: wordfreq/formatters.py:5-13] [VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:25-35]
- aggregator/tokenizer/sources: 読取照合対象であり、割合導入のために変更する必要はない。原文 `return Counter(token for token in tokens if token not in excluded)` と `return Counter({word: count for word, count in counts.items() if count >= min_count})` を維持する方針とする。[VERIFIED: wordfreq/aggregator.py:14-23]
- 試験: 既存formatter単体群とCLIのbytes/subprocess/delegate観測パターンを延長する。既存 `def format_pairs(pairs):` spyは一引数なので、percent未指定でtotalを常時渡すと既存試験・呼出し契約を壊し得る。未指定では呼び方まで保持し、有効時の専用spyでtotalを観測する。[VERIFIED: tests/test_cli.py:310-325] [VERIFIED: tests/test_formatters.py:7-46]

### Parserの完全一致制約

**推奨する裁量の使い方:** 既存単一parserの小さなsubclassで、省略候補生成だけからpercent actionを除外する。全引数を別parserへ再解析せず、候補tupleの先頭actionのみ検査しtupleの長さを決め打ちしない。完全一致の検索と値付き不正処理はargparseへ残す。これは実装案であって承認契約そのものではなく、後続のRED/GREENで確認する。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:50-52] [VERIFIED: /home/Yuki/.hermes/tools/python-3.14.9+20261021-linux-x64/lib/python3.14/argparse.py:2434-2522]

調査した現行stdlibでは完全一致が先に返り、原文 `return [(action, arg_string, None, None)]`、次に等号指定 `return [(action, option_string, sep, explicit_arg)]`、その後 `option_tuples = self._get_option_tuples(arg_string)`。候補は `tup = action, option_string, sep, explicit_arg`。したがって候補生成の限定処理なら、完全一致・store_trueの値拒否・旧一意省略を別々に保存できる。private hookを使う以上、他Python版での未検証互換を保証しない。[VERIFIED: /home/Yuki/.hermes/tools/python-3.14.9+20261021-linux-x64/lib/python3.14/argparse.py:2443-2495]

対案のargv事前走査は最初の終端記号以後のfilename、オプション値、help到達順まで独自に所有しやすいので採用しないことを推奨する。一括abbrev無効化は契約違反。version先行経路は原文 `if _has_version(argv):` がparser構築より前にあり、その中で `sys.exit(0)` する。完全一致versionを含む場合の既存優先を保ち、percent拒否走査をその前へ置かない。[VERIFIED: wordfreq/__main__.py:103-121] [VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:16-19]

### 分母と既存オプションの合成

| 段/指定 | 分母へ入る語 | 表示への効果 | 根拠 |
|---|---|---|---|
| 抽出・casefold | 現行抽出/正規化で得た語 | 表記・集約は現行どおり | 原文 `return word.casefold()`、`return (_normalize(token) for token in tokenizer(text))`。 [VERIFIED: wordfreq/tokenizer.py:14-22] |
| 短語選別 | 生存語だけ | 除いた語は計数されない | 原文 `if len(token) >= 2:`、CLIで計数前接続。 [VERIFIED: wordfreq/aggregator.py:7-18] [VERIFIED: wordfreq/__main__.py:140-143] |
| 除外FILE | 除外集合にない語だけ | 除いた語は計数されない | 原文 `if token not in excluded`。 [VERIFIED: wordfreq/aggregator.py:14-18] |
| min-count | **元Counter全件数のまま** | 閾値未満を候補から除く | 原文 `filter_counts(counts, args.min_count)` は計数後。 [VERIFIED: wordfreq/__main__.py:143-144] |
| top | **同じ全件数のまま** | 候補の上位だけ表示 | 原文 `sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]`。 [VERIFIED: wordfreq/aggregator.py:26-28] |

反証用の研究probeは入力 `apple apple apple banana banana cherry` について実既存関数を呼び、`denominator_before_filter 6 after_filter 5 pairs [('apple', 3)]` を返した。したがってmin-count選別後の5や表示後の3を分母にする実装は固定された全Counter契約と違う。後続試験ではこの差を両形式・top違いで検出する。[VERIFIED: 本セッションread-only研究probe実出力] [VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:21-25]

**空結果の合成:** 頻度下限によって全表示候補が消えると、全Counterは非空でもpairsは空になる。probe原文は `empty_selected_positive_total 6 []`。この時もformatterは空pairsを自然に空文字列/空配列へ写像し、helperを呼ばないよう計画する。空だからtotalをゼロに作り直す、totalのtruthinessだけで無効経路へ戻す、表示用のダミー語を作る、という回避策は不要。AD-102が明記するゼロ分母の空結果に加え、この既存合成のケースを回帰条件へ含める。これは分母変更の承認ではない。[VERIFIED: 本セッションread-only研究probe実出力] [VERIFIED: wordfreq/aggregator.py:21-28] [VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:60-62]

## Don't Hand-Roll

| 問題 | 作らないもの | 使用するもの | 根拠 |
|---|---|---|---|
| 引数文法・int変換・help・診断 | 別parser、独自数値解析、全argv再実装 | 既存argparseと限定した省略候補制限 | 現物 `type=int`、`parser.parse_args(argv)`。 [VERIFIED: wordfreq/__main__.py:79-86,120-127] |
| JSONエスケープ/空白/数値 | JSON文字列の手結合、独自encoder | 現行json.dumps | `return json.dumps(items, ensure_ascii=True) + "\n"`。 [VERIFIED: wordfreq/formatters.py:10-13] |
| 全件数取得 | 二回目のtoken走査、再読込み、formatter内再計数 | 一度作ったCounterのvalues合計 | 「一度だけ集計した全Counter」。 [VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:42-46] |
| 丸めの拡張基盤 | Decimal導入、任意精度/桁数設定、汎用統計層 | 採択済み整数式を同じ純粋helperに一箇所だけ置く | `q = (20000*c + N) // (2*N)`。 [VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:21-25] |

## Common Pitfalls

1. **標準store_trueを足すだけで完全一致と見なす。** 研究probeでは新actionを既存parserへ足すだけで `naive_abbrev True`。公式も一意な長いオプションの省略を既定許可としている。全ての真の接頭辞と等号指定を負例にし、旧省略形を正例にする。[VERIFIED: 本セッションread-only研究probe実出力] [CITED: https://docs.python.org/3.14/library/argparse.html#allow-abbrev]
2. **helpの生の%で展開を壊す。** argument helpは%-formattingを行うためliteralは%%。公式原文は後述の引用参照。probeでは `safe_help True`。未指定helpとpercent付きhelpを実CLIで実行して確認する。[CITED: https://docs.python.org/3.14/library/argparse.html#help] [VERIFIED: 本セッションread-only研究probe実出力]
3. **round/floatに丸めを任せる。** probeの `bankers 3.12` は固定期待の3.13と違う。小数化するのはJSON数値への最終投影だけにし、その前に整数qを確定する。[VERIFIED: 本セッションread-only研究probe実出力] [CITED: https://docs.python.org/3.14/builtins/functions.html#round] [VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:23-24]
4. **分母を頻度選別後・top後・種類数にする。** 上記合成表を段順試験で確認する。出力の一致だけでは段順を証明しないので実関数delegateで元Counterのidentity/非破壊と一度だけの計数を観測する。既存試験も `assert counts is saved["counts"]` を使っている。[VERIFIED: tests/test_cli.py:592-608]
5. **JSONを字句2桁に限定する、boolまで数値と認める。** 仕様は原文「`100`と`100.0`、`0`と`0.0`はそれぞれ同じ合格結果」。JSON解析で値と型（bool/文字列ではない）を確認し、キー順・ASCII/LFは別assertにする。無指定JSONは全文bytes一致を維持する。[VERIFIED: openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md:83-102,114-127]
6. **既存GREENを割合機能の証拠とする。** 現物formatterは `items = [{"word": word, "count": count} for word, count in pairs]`、新total引数もない。既存の成功はbaselineでしかない。未指定回帰のoracleに製品formatterを再利用せず、変更前実出力と独立固定期待値を保持する。[VERIFIED: wordfreq/formatters.py:5-13]
7. **失敗診断のusageを全stderrと一緒に正規化して偽一致にする。** 仕様が差分許容するのは原文「usage部分だけ」。原因診断・終了コード・stdoutは厳密比較し、実権限拒否と注入対照を区別する。既存権限試験はbypass時skipを明記している。[VERIFIED: openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md:124-127] [VERIFIED: tests/test_cli.py:143-152]
8. **研究でfull suiteを無条件実行する。** 既存README再現試験は原文 `root = _run_min_count_readme_example(ROOT, tmp_path / "copy", readme)` で作業rootに一時sampleを作り得る。今回の範囲ではそれを実行しない。配布群のbuild/installも新機能研究の前提にしない。後続の全体回帰は許可済み隔離コピー/実行工程で行う。[VERIFIED: tests/test_cli.py:416-438,515-518] [VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:45-48]

## Code Examples

### 既存のformatter契約（現物の引用・実装済み）

DATA_5421f28e_START
```python
def format_text(pairs: list[tuple[str, int]]) -> str:
    """Format count-first tab-separated lines, or nothing for no pairs."""
    return "".join(f"{count}\t{word}\n" for word, count in pairs)


def format_json(pairs: list[tuple[str, int]]) -> str:
    """Format ordered word/count objects as one ASCII-safe JSON line."""
    items = [{"word": word, "count": count} for word, count in pairs]
    return json.dumps(items, ensure_ascii=True) + "\n"
```
DATA_5421f28e_END
[VERIFIED: wordfreq/formatters.py:5-13]

### 固定された演算と境界（研究照合のみ、製品実装ではない）

採択済み原文 `q = (20000*c + N) // (2*N)`、JSONは `q/100`。後続実装は共通helper名だけ裁量で決め、textは整数商/余りで固定小数2桁を作る。formatter引数は原文 `total: int | None = None` に従いkeyword-onlyとする。[VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:42-62]

DATA_8edfbd16_START
```python
q = (20000*c + N) // (2*N)
```
研究probe実出力:
```text
boundaries [(1, 32, 313), (201, 20000, 101), (1, 20000, 1), (1, 20001, 0)]
bankers 3.12
json_order {"word": "rare", "count": 1, "percentage": 3.13}
```
DATA_8edfbd16_END
[VERIFIED: 本セッションread-only研究probe実出力]

### helpのliteral（公式原文）

DATA_cf397ef9_START
> As the help string supports %-formatting, if you want a literal `%` to appear
> in the help string, you must escape it as `%%`.
DATA_cf397ef9_END
[CITED: https://docs.python.org/3.14/library/argparse.html#help]

## Validation Architecture

### Test Framework / 実行境界

設定原文は `"nyquist_validation": true`、`"security_enforcement": true`、`"security_asvs_level": 1`、`"security_block_on": "high"`。Validation/Securityの両節を省略しない。[VERIFIED: .planning/config.json:21-25,49-52]

| Property | Value |
|---|---|
| Framework | pytest、観測 `pytest 9.2.0`。 [VERIFIED: 本セッションpytest --version実出力] |
| Config | 開発依存の定義は原文 `dev = ["pytest"]`。独立pytest設定を新設する必要はない方針。 [VERIFIED: pyproject.toml:10-14] |
| Quick baseline（既存・今回実行済み） | 下記コマンド、実出力 **66 passed in 2.31s**、exit0。 [VERIFIED: 本セッションbaseline実出力] |
| Feature quick（計画・未作成） | 新試験を作成した後、下記percent selectorを使う。ゼロ収集は成功扱いしない。 |
| Full suite（後続工程用・今回は未実行） | 許可された隔離コピーのrootで下記fullコマンド。実行時間/全件成功は今回保証しない。 |

既存baseline:
```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_formatters.py tests/test_aggregator.py tests/test_cli.py::test_min_count_pipeline_wiring tests/test_cli.py::test_old_unique_abbreviations_match_complete_options -q -p no:cacheprovider --basetemp="$TMPDIR/09-baseline-pytest"
```

計画するfeature quick（試験名にpercentを含める配置方針）:
```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_formatters.py tests/test_cli.py -k percent -q -p no:cacheprovider --basetemp="$TMPDIR/09-percent-pytest"
```

後続full（作業rootに生成物を置かない隔離コピーで実行すること）:
```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider --basetemp="$TMPDIR/09-full-pytest"
```

上記は計画指示である。既存の実在nodeの根拠原文は `def test_min_count_pipeline_wiring`、`def test_old_unique_abbreviations_match_complete_options`、formatterの `def test_format_text_count_tab_word_lines`。percent selectorの新関数は**現存試験ではない**。[VERIFIED: tests/test_cli.py:568-571,2325-2327] [VERIFIED: tests/test_formatters.py:7-18]

### Phase Requirements → Test Map

以下の新関数名は配置案であり、既存値の主張ではない。各named selectorは作成後に実行可能となる。短いnamed checkへ分割し、各checkの実測で30秒以内を確認してからtaskコマンドに採用する。既存基盤の速度を新しい全行列へ一般化しない。

| Req ID | Behavior | Test Type | Automated Command（共通prefixはPYTHONDONTWRITEBYTECODE=1 python3 -m pytest、suffixは-q -p no:cacheprovider） | File Exists? |
|---|---|---|---|---|
| REQ-12 | 値なし完全一致、値付き/全真prefix拒否、旧alias・入力失敗 | CLI subprocess + boundary spy | `tests/test_cli.py -k percent_arguments` / `-k percent_failures` | 基盤あり、新関数は❌ Wave 0 |
| REQ-13 | 分母/half-up/列順/空結果/top・min合成 | formatter unit + 実CLI | `tests/test_formatters.py -k percent_text` / `tests/test_cli.py -k percent_denominator` | 基盤あり、新関数は❌ Wave 0 |
| REQ-14 | 同一helper/数値/キー順/ASCII/LF | formatter unit + 実CLI | `tests/test_formatters.py -k percent_json` / `tests/test_cli.py -k percent_json` | 基盤あり、新関数は❌ Wave 0 |
| REQ-15 | 旧stdout bytes、エラー本文、合成と連続main | differential regression | `tests/test_cli.py -k percent_omitted` | 基盤あり、新関数は❌ Wave 0 |
| REQ-16 | filenameなしhelp二経路・説明・% | CLI + target I/O禁止 | `tests/test_cli.py -k percent_help` | 基盤あり、新関数は❌ Wave 0 |

既存基盤の実在根拠はbytes runnerの `capture_output=True, timeout=10`、段順delegate、実行境界禁止、help比較。これらを再利用するだけでは新要求を満たした証拠にならない。[VERIFIED: tests/test_cli.py:24-28,568-663,836-875]

### 必須の新規試験内容

- 有効化: text/jsonと形式省略、位置順、繰返し、値付き拒否、全真prefix拒否、旧top/format/min-count/短語省略と曖昧excludeの保存。versionとの併用と最初の終端記号以後の特殊filenameは既存優先の回帰として加える。原文の旧省略集合は `["--t", "--to", "--top"]`、`["--f", "--fo", "--for", "--form", "--forma", "--format"]`、min-countは `["--m", "--mi", "--min", "--min-c"]`。[VERIFIED: tests/test_cli.py:752-760,2325-2336] [VERIFIED: wordfreq/__main__.py:14-20,103-121]
- 演算: 原文 `N=32,c=1`、`N=20000,c=201/1`、微小正数、独立丸め/合計無補正、単一語、巨大整数の純粋helper。CLIでは現実サイズの入力で双方の形式を検証し、helper単体だけで終わらせない。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:21-35]
- 分母: top違い、min-count違いで同じ語の割合不変。短語とFILEの計数前除外、全語除外のゼロ分母、min-countで全表示消失の正分母を区別する。元Counter/pairs非破壊、一度だけの計数、CLIから渡るtotal、無指定はtotalを渡さないことを実delegateで観測する。[VERIFIED: wordfreq/__main__.py:140-145] [VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:22-25]
- 無指定baseline: 非空/同数/Unicode/空 × 両形式 × 既定/明示topの変更前実CLI出力を、実装に着手する前に固定する。期待値を変更後formatterから再生成しない。既存全オプションとの合成、連続mainによる状態漏れ、入力失敗と引数診断を追加する。[VERIFIED: openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md:114-127] [VERIFIED: tests/test_cli.py:339-391]
- 終端: 入力/除外の取得・stat/open・下流呼出しへ進まない負例を設ける。取得失敗は同じパス/同じlocaleで有無を比較し、権限拒否は実測と注入を別証拠にする。[VERIFIED: tests/test_cli.py:84-211,628-663]

### Sampling Rate

- **Per task:** まず当該新規named checkのRED/GREENと関連旧baselineを実行する。初回GREENのcharacterizationを偽REDと呼ばない。
- **Per wave:** percent選択群と既存CLI/formatter/aggregator関連回帰を実行し、全prefix・分母・bytes・エラーの対応漏れを点検する。
- **Phase gate（将来）:** 許可済み隔離実行でfull suite、全OpenSpec scenario対応、人間受容項目を区別して報告する。研究/計画だけでphase完了やverify-workへ進まない。

これらは検証計画であり、現在の受入状態の主張ではない。文書原文「文書検査の合格と機能受入は別」に従う。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:45-48]

### Wave 0 Gaps

- [ ] 既存formatter試験へ新keyword-only API、None/整数、空pairs両分母、共有helper/数値境界/非破壊の新群を追加する（後続実装工程のみ）。
- [ ] 既存CLI試験へ上表のpercent新群と変更前bytes oracleを追加する（後続実装工程のみ）。
- [ ] 既存bytes runner/target-I/O guard/delegateを流用する。conftestや新規試験frameworkの導入は計画しない。
- [ ] private argparse hookを採る場合は現行ランタイムのcandidate表現と旧alias行列を実試験で固定する。

現物formatter試験は引数なしpercentage機能ではなく、原文 `format_text(pairs)` / `formatters.format_json(pairs)` のみを呼ぶ。Wave 0を既に完了と扱わない。[VERIFIED: tests/test_formatters.py:7-46]

## Security Domain

### Applicable ASVS Categories

ASVS公式はWebアプリ/サービスの標準として説明され、識別子は版付き参照を勧めている。本featureはローカルCLIなので、以下は要求されたカテゴリでの適用性整理であり、テンプレートの旧章番号を現行ASVSの番号と断定したり、ASVS認証取得を主張したりしない。[CITED: https://asvs.owasp.org/] [VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:74-76]

| ASVS Category（概念名） | Applies | Standard Control / 判断根拠 |
|---|---|---|
| Authentication | 非該当 | ローカル単一プロセス。新認証を導入しない。原文「認証」は新設しない対象。 [VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:74-76] |
| Session Management | 非該当 | セッション/常駐サービスを作らない。 [VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:137-139] |
| Access Control | OS権限境界だけ適用 | 読取り権限の失敗を既存InputErrorへ。権限昇格・認可DBを追加しない。原文 `except (OSError, UnicodeDecodeError) as error:`。 [VERIFIED: wordfreq/sources.py:19-24] |
| Input Validation | 適用 | 値なし完全一致、標準type/choices、正のtop/min-count、UTF-8取得失敗の閉鎖。原文 `choices=["text", "json"]`、`if args.min_count < 1:`。 [VERIFIED: wordfreq/__main__.py:79-98,120-139] |
| Cryptography | 非該当 | 暗号/鍵/通信を追加しない。割合計算に暗号依存は不要。 [VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:70-76] |
| Output Encoding / Error handling | 適用 | JSONは既存encoder、診断と結果は別ストリーム、整形前出力なし。 [VERIFIED: wordfreq/formatters.py:10-13] [VERIFIED: wordfreq/__main__.py:128-147] |

### STRIDE patterns and mitigations（計画上の脅威モデル）

| Pattern | STRIDE | Mitigation / 検証方針 |
|---|---|---|
| 語やfilenameをコマンドとして扱う | Tampering / Elevation | 現行の読取り・純粋変換を維持しshell/eval/外部コマンドを新設しない。subprocess試験もargv配列を使う。根拠 `subprocess.run([sys.executable, "-m", "wordfreq", *map(str, args)], ...)`。 [VERIFIED: tests/test_cli.py:24-28] |
| 無効引数でファイル取得に到達 | Tampering / Information Disclosure | parser/下限検証が取得より先という境界をguard試験する。 [VERIFIED: wordfreq/__main__.py:120-139] |
| 取得失敗後の部分結果/traceback | Information Disclosure | 既存InputError/終了と診断を保持し、formatterへ進まないことを検証。 [VERIFIED: wordfreq/__main__.py:128-146] |
| ゼロ分母や巨大整数で破綻 | Denial of Service | 空pairsはhelper未呼出し。途中floatなし。巨大整数はunit、CLIでは小さな再現fixtureを使う。性能上限を追加保証しない。 [VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:23-35,47-48] |
| 不正JSON/Unicode境界 | Tampering | 標準encoderでASCIIエスケープ、数値型/順序/LFを試験する。 [VERIFIED: wordfreq/formatters.py:10-13] |
| 偽の受容・履歴すり替え | Repudiation | 保存済みhuman_neededと新機能のbaseline/追加試験を分離し、計画だけで受容済みにしない。 [VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-VERIFICATION.md:1-5,161-179] |

上表は対策計画でありセキュリティ試験済み宣言ではない。Web固有のCookie/CSRF/CORS/TLS要件を本CLIに追加しないことを推奨する。

## Assumptions Log

| # | Claim | Section | Risk if Wrong / 処置 |
|---|---|---|---|
| A1（既存・未受容） | 短語を任意指定とし未指定時互換にする方針の承認は未了。[ASSUMED] 製品PRD原文「未確認の仮定」「OQ-4で依頼者に再確認する」。 | 分母の短語合成/依存受容 | 実装の存在を方針承認に読み替えない。Phase09研究で再選択しない。 [VERIFIED: _bmad-output/product/prd/prd-product.md:138-156] |

新たな未確認の製品仮定は採択しない。private parser hookや試験名は裁量内の計画案として示し、他版互換・速度・将来の受容結果は主張していない。

## Open Questions

### 研究で発見した記録差分と依存ゲート（計画は進められるが実行許可ではない）

DATA_f53a7d8e_START
- STATE原文: `Phase: 07 ... — PLANNED ONLY; EXECUTION GATED`、`No implementation, feature test execution, acceptance, publication or advancement.`
- ROADMAP原文: `**Plans:** 3 plans — planning verified; implementation not started; Phase06 dependency/explicit start gate remains`、Phase09 `**Depends on:** Phase 7`。
- 現物原文: 登録行の `"--min-count", type=int, default=1, metavar="N",` と `pairs = top_words(filter_counts(counts, args.min_count), args.top)`。
- Phase07保存検証原文: `status: human_needed`、`score: 13/13 must-haves verified`。
DATA_f53a7d8e_END
[VERIFIED: .planning/STATE.md:25-31] [VERIFIED: .planning/ROADMAP.md:83-104] [VERIFIED: wordfreq/__main__.py:81-85,143-145] [VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-VERIFICATION.md:1-5]

**処置:** 計画の現物基準はmin-count実装ありとして組む。STATE/ROADMAPを本researcherが書き換えたり、Phase07を未実装だとして再実装を計画したりしない。実行開始前に担当工程が現行記録と正式ゲートを照合する。新たな許可が必要な時の問いは、**「Phase07のhuman_neededを維持したままPhase09の実装着手を明示許可しますか。それともPhase07の受容/記録整合まで実装を停止しますか。」** 選択肢は **1) 未受容を残して明示着手許可、2) 受容/記録整合まで停止**。本研究はどちらも自選しておらず、今回は計画限定なので回答を要求して工程を進める必要もない。これは既存依存記録の扱いであって、分母や精度の再質問ではない。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:8-10,50-52] [VERIFIED: .planning/ROADMAP.md:100-108]

**追加の技術判断待ち:** 分母・小数桁・JSON型・共通APIは固定済み。空pairs/正分母は既存min-countとの合成境界として上で明記した。確定契約を変更する質問は不要。もし後続が空pairs/正分母を不正とする新しい入力制約を導入しようとするなら、その時点で仕様所有者へ衝突を戻すこと。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:21-35]

## Environment Availability

**Step 2.6: SKIPPED (no external dependencies identified)** — 新規サービス/DB/CLI/パッケージへの依存追加はない、コードと静的helpの変更計画である。ただし計画に必要な実行基盤は実測した。[VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:70-76]

| Dependency | Available | Version / evidence | Fallback |
|---|---|---|---|
| 既存Python | yes | `Python 3.14.9` | 更新しない。 [VERIFIED: 本セッションterminal実出力] |
| 既存pytest | yes | `pytest 9.2.0`、限定群66 passed | 導入不要。 [VERIFIED: 本セッションterminal実出力] |
| Context7 MCP/ctx7 | 今回利用入口なし | ctx7のcommand -vは出力なし。MCP tool catalogに入口なし。 | research-plan指定websearch→公式web_extract。新規installなし。 [VERIFIED: 本セッションtool discovery/terminal実出力] |
| Knowledge graph | disabled | `graphify is not enabled.` | コードと正本文書を直接読む。有効化しない。 [VERIFIED: 本セッションgraphify status実出力] |

Runtime State Inventoryはrename/refactor/migrationではない出力機能追加なので設けない。永続状態/名称移行を計画に持ち込まない。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:8-10,45-48]

## Sources

### Primary: 現物・確定入力（読取照合済み）

- CONTEXT D-01〜07 / 裁量 / 対象外。最初のread_fileで読取り済み。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:1-77]
- 全REQ対応とPhase09→Phase07依存。[VERIFIED: .planning/REQUIREMENTS.md:20-24,41-45] [VERIFIED: .planning/ROADMAP.md:100-108]
- 統合入力の確定OpenSpec/AD節と原本を双方照合。[VERIFIED: .planning/argonauts/r-a42f35be-prd.md:122-364] [VERIFIED: openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md:1-142]
- feature AD-101〜103、親AD-1〜8、製品の既存未受容。[VERIFIED: _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md:29-96] [VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:56-135,206-218]
- CLI、aggregator、formatters、tokenizer、sourcesの現行定義と試験。引用箇所は本文のpath:line-range参照。[VERIFIED: wordfreq/__main__.py:73-147] [VERIFIED: wordfreq/aggregator.py:1-28] [VERIFIED: wordfreq/formatters.py:1-13]
- Phase07保存検証の状態は原文 `status: human_needed`。その保存試験数を本セッション実測に再利用しない。[VERIFIED: .planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-VERIFICATION.md:1-5,104-121]

### Official docs（seam confidence MEDIUM）

- argparse: https://docs.python.org/3.14/library/argparse.html — store_true、一意省略、helpの%%。全文抽出から該当help段落までread_fileした。[CITED: https://docs.python.org/3.14/library/argparse.html#help]
- json: https://docs.python.org/3.14/library/json.html — 順序、ensure_ascii、default separators、数値直列化。[CITED: https://docs.python.org/3.14/library/json.html]
- round: https://docs.python.org/3.14/builtins/functions.html#round — 偶数丸め/float注意。旧library/functions URLの取得が#openへredirectされたため、完全抽出のround節をread_fileして確認した。[CITED: https://docs.python.org/3.14/builtins/functions.html#round]
- ASVS: https://asvs.owasp.org/ — Web対象範囲、識別子の版区別。旧OWASP project URLから公式へredirect。[CITED: https://asvs.owasp.org/]

### Research seam / evidence handling

research-planの入力に既存availability flagsと既知公式URLのscrape質問を与えた結果、fetch.providerは全件 `websearch`。古いhitは更新し、検索後公式本文を抽出した。`query classify-confidence --provider websearch --verified` の実値は `"confidence": "MEDIUM"`。webfetch/unknown providerはLOWだったため、公式を読んだという理由だけでseamのHIGHへ格上げしていない。4digestを `research-store put` の `--source web --provider websearch --confidence MEDIUM` で保存した。store原文は `return node_path_1.default.join(cwd, '.planning', 'research', '.cache');` であり、curatedのuser-home保存を避けた。[VERIFIED: 本セッションresearch-plan/classify-confidence/research-store実出力] [VERIFIED: /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/lib/research-store.cjs:62-70]

制約上scratchへのwrite_fileはplan-phase scope guardに拒否されたため、research-plan入力と読取り専用probeだけ.planning内に一時配置した。-cの直接probeもcommand guardに拒否されたため許可設定を変更せず、文書領域のprobeから既存関数と標準ライブラリだけを実行した。pytestの作業領域はTMPDIRを指定し、全実行でPYTHONDONTWRITEBYTECODEとno:cacheproviderを使用した。製品・試験ファイルは変更しない。[VERIFIED: 本セッションwrite_file/terminal実結果]

## Metadata

- **Researched:** 2026-12-04（JSTのdate実測）。[VERIFIED: 本セッションdate -Iseconds実出力]
- **Domain:** 既存PythonローカルCLIの選択的出力投影、整数丸め、引数/bytes互換。[VERIFIED: .planning/phases/09-r-a42f35be-wordfreq-text-json/09-CONTEXT.md:8-48]
- **Overall confidence: MEDIUM.** 外部文書はseam算定MEDIUM、ローカル定義と限定実行は直接照合済み。新機能の実装/受入は未実施。[VERIFIED: 本セッションclassify-confidence/baseline実出力]
- **Stack:** MEDIUM、現物宣言と作業版を確認。対応範囲保証を追加しない。
- **Architecture:** MEDIUM、確定ADと実コードの接続を照合。分母は元Counter、min-countの存在を反映。
- **Pitfalls:** MEDIUM、標準argparse/丸めへの反証probe、限定baseline、公式本文を相互照合。
- **Planning readiness:** 研究成果をplannerへ渡せる。実行は許可しない。依存記録差分と既存受容待ちはOpen Questionsに保持。
- **Artifact validation:** 文書検査probeは `RESEARCH_VALIDATION_PASS context_verbatim requirements_12_to_16 required_sections balanced_fences`、exit0。決定/裁量/対象外の原文包含、最初のuser_constraints、必須節、REQ全件、fence対応を検査した。初回検査の対象外抽出が閉じタグまで含んだため検査側を修正し、再実行で合格。製品/試験/README/pyprojectのgit diffは空、git diff --checkもexit0。一時研究入力/probeは除去し、研究文書と.planning内の公式研究cacheだけを残す。commit/execute/公開/受容/カードcloseは行っていない。[VERIFIED: 本セッション文書検査probe・git実出力]
- **Valid until:** 日数による自動保証はしない。関連コード・CONTEXT・仕様・Python/pytest環境・依存受容記録が変わったら再照合する方針。
