# 既存コード入力照合レビュー

## 判定

**整合（修正指摘なし）。** 対象spineの現状記録は指定の既存コード・パッケージ設定・試験と一致する。新設予定の選別APIやCLI切替を実装済みと偽る記述、既存契約を変更する設計上の互換性違反は認めない。この判定は設計と既存入力の整合性に限り、短い語の除外機能の実装・受入完了ではない。

対象：`_bmad-output/initiative-r-6d12270f/architecture-r-6d12270f/architecture-r-6d12270f.md`。他のレビュー結果に依存せず、指定の5モジュール、`pyproject.toml`、`tests/test_cli.py`、`tests/test_tokenizer.py`を直接読解した。親architectureとOpenSpecの関連契約も参照した。

## 照合結果

| 対象記述 | コード・試験の根拠 | 結果 |
| --- | --- | --- |
| 合成はCLIのみ、下位段の相互importなし（spine L40–43、L53–61） | `wordfreq/__main__.py:5–8,19–32`が全段を接続。指定の下位4モジュールは標準ライブラリだけをimportする。 | 一致。aggregatorへの純粋な選別追加も依存方向を変えない。 |
| 正規化後の固定長選別と未指定時の従来経路（L47–51） | `tokenizer.py:6–18`はUnicode `\w+`の抽出後にcasefoldするIteratorを返す。`__main__.py:29`は現状、これを直接`count_words`へ渡す。 | 現状と変更予定を正しく区別。選別をtokenizer後・計数前に置けば既存正規化を変更しない。 |
| 注入API・集計APIを維持（L51） | `tokenizer.py:14–18`と`tests/test_tokenizer.py:48–60`は注入したtokenizerの結果を再抽出せずcasefoldする。`aggregator.py:6–13`はIterable入力の計数と非破壊のソート・上位選択。 | 一致。AD-101は再抽出・再正規化を禁止し、既存の注入APIも明示的に保持する。 |
| CLIの解析・検証・取得・出力順と終了値（L63–67、L76） | `__main__.py:11–32`は通常のArgumentParserで解析し、top正値検査後に取得、整形後にstdoutへ書く。取得失敗はstderrと終了1、argparseエラーは終了2。`sources.py:17–22`はOSErrorとUnicodeDecodeErrorをInputErrorに包む。 | 一致。標準argparseを保持する設計で、一意省略・位置引数・ヘルプ処理を独自の事前走査で変える指示はない。 |
| Unicode・数字の扱い（L73–74） | `tokenizer.py:6–18`は数字・アンダースコアを含むUnicode語の抽出とcasefoldだけを行う。`tests/test_tokenizer.py:24–38`は数字・アンダースコア・日本語を保持する。 | 抽出と正規化の記録は一致。casefold後の長さ判定、分解済みアクセントの非合成、数字の非数値化も既存処理と両立する。詳細な新機能境界は未実行。 |
| 順序・既定値・text/JSON・空結果（L75） | `aggregator.py:11–13`は件数降順・語昇順。`__main__.py:14–15`はtop=10、text既定。`formatters.py:5–13`は件数先頭のtext、word/countのJSON配列、ensure_ascii=True、末尾改行、空text/空配列を実装。`tests/test_cli.py:22–59,137–149`も対応する。 | 一致。全語除外を空結果に流す設計も既存formatter契約で処理可能。 |
| 技術基盤（L78–80） | `pyproject.toml:1–14`はwordfreq 0.1.0、実行依存なし、setuptools>=61、開発依存pytest未固定。対応Python/OSの宣言なし。 | 一致。新しいサポート保証・依存・版固定を創作していない。 |
| 新設と実装済みの区別（L84、L104、L111、L119） | 現状の`aggregator.py:1–13`には`filter_short_words`がなく、`__main__.py:11–16`にも`--exclude-short`がない。指定試験にも新切替の受入試験はない。 | L84が「新設予定」「現状の実装済み能力ではない」と明記。Capability Mapは後続の配置契約であり、実装済み能力一覧ではない。L111・L119も実装・受入合格を留保している。 |

## 指摘

コードと矛盾する現状記録、新設機能の実装済み偽装、既存契約を破る設計指示について、修正が必要な指摘はない。

`filter_short_words`および`--exclude-short`の不在は、予定設計との実装差分であって、本書の誤記ではない。将来の実装では、単回走査、未指定時回帰、注入API、Unicode・数字、除外後top、全語除外、引数・ヘルプの境界を実行検証する必要がある。既存試験の成功でこれらを検証済みとは扱わない。

## 実行確認と限界

- 実行：`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_cli.py tests/test_tokenizer.py`
- 結果：**27 passed in 0.87s**、終了コード0。これは既存CLI・tokenizer試験の結果に限る。
- 追加のUnicode・argparse境界を確認する`python3 -c`プローブは、実行承認ポリシーにより拒否された。実行結果はなく、これらの追加境界について動的検証済みとは主張しない。設計判定はソース・試験の読解を根拠とする。
- 製品コード・試験・設定・spine・親文書は変更していない。本レビューのみを作成した。
