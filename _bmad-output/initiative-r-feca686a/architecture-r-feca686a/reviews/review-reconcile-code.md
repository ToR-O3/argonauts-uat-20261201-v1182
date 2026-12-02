# Brownfieldコード照合レビュー

## 判定

**合格（feature spineと現行コードの整合性について）。修正を要する矛盾は検出しなかった。**

新機能の実装完了・受入試験合格の判定ではない。現行コードは最小出現回数フィルタ導入前であり、`filter_counts`、`--min-count`、対応試験が存在しないことは、draftの設計契約が規定する予定変更と整合する。未実装を現状説明の誤りや回帰として扱わない。

## 対象と検査方法

- 設計対象: `architecture-r-feca686a.md` 全文。
- 現物: `wordfreq/__init__.py`、`__main__.py`、`aggregator.py`、`tokenizer.py`、`sources.py`、`formatters.py`。
- 試験・構成: `tests/test_cli.py`、`tests/test_aggregator.py`、`pyproject.toml`。
- コードと設計の逆方向照合、引数解析・空結果・失敗経路の追跡、APIの引数と戻り値、責務・依存方向を検査した。試験ディレクトリ全体を `filter_counts|min.count|build_parser|count_words|top_words` で検索し、新機能の既存試験があるとは認定しなかった。
- 文書の編集品質ではなく、brownfieldの事実関係と変更契約を対象とした。反証検討、境界経路、検証の境界を確認したが、指摘数を満たすための推測的な指摘は追加していない。

## 上位指摘

**なし。** 以下は後続作業の条件と既知の未実装範囲であり、設計の欠陥ではない。

1. `filter_counts` と `--min-count` は予定変更である。現状のCLIが `--min-count` を拒否することは実行でも確認した。実装後にはspine AD-101/AD-102の契約に従う単体・CLI試験が別途必要。
2. 現行試験の読解・CLIの限定実行をもって、新機能の境界値、重複指定、help優先順などが検証済みとは扱わない。spine 98、102、108行もその境界を明示している。

## 現状と予定変更の照合

| 論点 | 現行の根拠 | spineの扱い | 結論 |
| --- | --- | --- | --- |
| 現行の段順 | `wordfreq/__main__.py:25-31`: 取得→正規化→集計→上位選択→整形→出力 | 30、49、73-79行で集計と上位選択の間に新段を追加 | 現状説明と追加設計を区別しており整合 |
| 新API | `wordfreq/aggregator.py:6-13` は `count_words` と `top_words` のみ | 49行で `filter_counts(counts: Counter[str], min_count: int) -> Counter[str]` を追加すると規定 | 未実装は予定通り。既存APIの置換ではない |
| CLI引数 | `wordfreq/__main__.py:11-23`: 通常のArgumentParser、`--top` はint・既定10、`--format` はtext/json | 55行で同一parserへの通常store引数追加と、top下限→min_count下限→取得を規定 | 既存の解析責務・失敗順序を拡張する設計 |
| 終了責務 | `wordfreq/__main__.py:22-32`: argparseエラー2、InputErrorはstderrと終了1、成功0 | 40、55、84行 | 整合 |
| 空出力 | `wordfreq/formatters.py:5-13`: textは空文字列、JSONは `[]\n` | 82行で空のフィルタ結果にも同じ表現を要求 | 既存整形APIで実現可能 |
| 技術基盤 | `pyproject.toml:1-14`: 0.1.0、実行依存なし、setuptools>=61、devのpytestは未固定 | 88行 | 現物と一致。Python対応版や導入済みバージョンを断定していない |

## API互換性

- `count_words(tokens: Iterable[str]) -> Counter[str]`（`aggregator.py:6-8`）は入力取得や正規化を行わない。spine 49行は既存の呼出し契約を維持し、正規化済みトークンを渡す現在の構成と矛盾しない。
- `top_words(counts: Counter[str], n: int) -> list[tuple[str, int]]`（同11-13行）は件数降順、同数時語昇順、最大n件を新しいリストで返し、入力Counterを変更しない。spine 49行の順序と所有関係に一致する。`tests/test_aggregator.py:17-42` は同数順序、非破壊、上限、空入力、大整数を確認する既存試験である。
- `format_text` / `format_json`（`formatters.py:5-13`）は受け取ったペアの順序を維持する。新フィルタを両形式より前に置くため、整形API変更や形式別フィルタは不要。
- `build_parser()` と `main(argv=None)`（`__main__.py:11-21`）の入口を変更せず拡張できる。既存parserは独自の事前走査や整数パーサーを持たず、spineの標準argparse維持方針と一致する。実装後の微細な解析挙動の互換性は未検証。
- `filter_counts` に渡すmin_countはCLI検証済みの1以上という新APIの前提であり、spineは任意の不正型・不正値の直接呼出し対応を追加保証していない。現行 `top_words` も下限検査をCLIに置いているため、責務の分担は一貫している。

## 責務と依存方向

- `__main__` が4段をimportして接続し、引数検査・標準出力・標準エラー・終了を所有する。
- `sources.py:13-22` はUTF-8取得と例外のInputError化を行い、終了判断はしない。`TextSource` ProtocolもCLIに依存しない。
- `tokenizer.py:6-18` がUnicode単語抽出とcasefoldを所有し、`aggregator.py` は頻度と順序、`formatters.py` は直列化を所有する。
- 各下位段のimportは標準ライブラリのみであり、相互import・CLIへの逆依存・取得以外のI/Oは見当たらない。新フィルタをaggregator内の純粋処理に限定するspine 38-39、49、57行はこの境界を維持する。
- `__init__.py` はdocstringのみ。新機能のために公開再export、外部依存、設定、状態保管を追加する契約はない。

## 既存試験との関係

- `tests/test_cli.py:22-59,72-92,137-149` は既定text、順位と上限、JSON、top不正値、空結果を対象にしており、既定min_count=1で保存すべき回帰基準になる。
- 同40-45行は存在しない入力よりtop下限エラーが先になることを確認し、同63-69、119-134行は取得失敗の終了1・結果なし・tracebackなしを確認する。spineはこの責務を維持する。
- 同152-189行は入力・作業ツリーの非変更と実行依存なしを確認する。新フィルタを純粋関数に限定し、依存を追加しない設計と矛盾しない。
- 新機能試験の未追加を設計審査の不合格理由にはしない。spine自身が後続の単体試験・subprocess試験として明示している。静的な契約文書への変更であるため、verification-gapの意味での変更済み実装に対する検証欠落は指摘しない。

## 実行確認と制約

`PYTHONDONTWRITEBYTECODE=1` を指定し、次を実行した。

| コマンド | 実出力・終了状態 | 解釈 |
| --- | --- | --- |
| `python3 -m wordfreq --help` | 終了0。usageは `[-h] [--top TOP] [--format {text,json}] filename` | 現行helpに新引数はない |
| `python3 -m wordfreq __review_nonexistent_input__ --top 0` | 終了2、`wordfreq: error: --top must be >= 1` | 現行top検査が入力取得より前 |
| `python3 -m wordfreq README.md --min-count 2` | 終了2、`wordfreq: error: unrecognized arguments: --min-count 2` | 新機能は未実装 |

複合的な `python3 -c` 確認は実行ポリシーでブロックされたため、その結果を根拠にしていない。代わりに上記CLI実行とファイル読解で確認した。pytest全件は実行していないため、既存試験の今回の合格数や新機能の合格は報告しない。製品コード・試験・構成・spineは変更していない。
