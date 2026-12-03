# Proposal

## Why

結果の並び順選択の目的と範囲は依頼PRDに従う。従来の上位選択を維持したまま、選択済みの結果を頻度順または単語の辞書順で確認できるようにする。

出典：r-45d9515f（_bmad-output/initiative-r-45d9515f/prd/prd-r-45d9515f.md）

## What Changes

- `--sort count|word` を追加する。省略時は `count` とし、同件数を含め従来の頻度順を維持する（FR-101）。
- `word` は、選択済みの語と件数を単語の辞書順に並べる（FR-102）。
- `--top` 指定時も省略時の既定10件でも、従来どおり上位を選んだ後で並べ替える。テキスト・JSONの両形式に適用する（FR-103）。
- helpに値、既定値、並びの意味を追加し、対応する追加試験・既存回帰試験を行う。不正な値はargparseの終了コード2とする（FR-104およびPRD Change boundary）。
- 集計、上位選択の方法、出力形式自体は変更しない。破壊的変更はない。

## Capabilities

### New Capabilities

- `result-ordering`: CLI結果の並び順選択、上位選択との順序関係、両出力形式、引数検証とhelpを定義する。

### Modified Capabilities

なし。`openspec list --specs` で既存の正本仕様がないことを確認した。

## Impact

- `wordfreq/__main__.py` の引数受付と出力前の並び順制御、および関連試験が対象となる。
- `aggregator.py` の既存上位選択、`tokenizer.py` の正規化、`formatters.py` の既存形式を維持する。
- 新しい依存関係、入力元、出力形式、GUI、外部サービスは追加しない。
- この工程はproposalとspecsのみを作成する。実装・動作検証は後工程とし、design.mdとtasks.mdは作成しない。
