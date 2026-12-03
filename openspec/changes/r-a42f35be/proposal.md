# Proposal

## Why

割合表示の目的と選択制の根拠は依頼要求文書のVisionを参照する。確定した全単語基準・小数2桁を、両出力形式と未指定時の互換性を検証できる仕様にする。

出典：r-a42f35be（_bmad-output/initiative-r-a42f35be/prd/prd-r-a42f35be.md）

## What Changes

- `--percent` を値なしの有効化フラグとして追加する。既定は無効とする。
- 有効時のtextは件数・百分率・語の順のタブ区切りとし、jsonは既存のword/countにpercentageを追加する。
- 分母は上位選択前の全単語の出現回数の合計、単位は百分率とする。小数点以下2桁に四捨五入し、textは固定2桁、jsonは2桁へ丸めた数値を出す。
- 空結果、丸め境界、上位選択後も変わらない分母、未指定時のバイト互換性、helpの受入条件を定める。
- 半分の丸め境界`1.005`・`0.005`、jsonのキー順と整数値の数値比較、値付きフラグと新フラグの短縮形の拒否、割合有効時の入力失敗、`%`を含むhelpを受入条件に含める。
- 抽出・正規化・集計・上位選択・既存オプションの短縮形・引数エラーの扱いは変更しない。引数エラーのusageには新フラグの案内追加のみを許容し、原因の診断本文を維持する。

## Capabilities

### New Capabilities

- `word-frequency-percentage`: 選択制の割合表示、全単語基準の計算、text/json出力契約、互換性とhelpを扱う。

### Modified Capabilities

なし（`openspec list --specs` で既存仕様なしを確認）。

## Impact

- 後続実装の対象はCLIの引数とhelp、集計総数の出力処理への受渡し、両フォーマッタ、対応試験となる。内部APIや実装方式はこの文書で固定しない。
- 根拠として `wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`formatters.py` を照合した。既存textは件数・語のタブ区切り、jsonはword/countの配列である。
- 新依存、新形式、桁数・分母の実行時指定、README変更は追加しない。今回作成するのは提案と仕様のみで、コードの実装・動作検証の完了を意味しない。
