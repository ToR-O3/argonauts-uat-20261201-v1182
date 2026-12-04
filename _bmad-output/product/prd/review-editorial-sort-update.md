# 製品PRD 並び順更新：構成レビュー

この文書は、依頼者と後続担当が内部受入試験用wordfreqの既存能力と未決判断を区別するための能力台帳である。読者は人間、構成モデルはStrategic/Context（Pyramid）、能力表にはReferenceモデルを補助的に適用した。

## Structure

目的・今回差分・受容留保を冒頭で示し、用語→能力一覧→共通規則→対象外→成功判定→変更境界→未決事項の順で参照できる。過去フェーズの情報は長いが、既存判断と動作証拠・人間受容の区別を維持するため、今回の能力追加だけを理由に削除しない。比較規則や引数契約の詳細は下位参照へ委譲されている。構成変更の必須提案なし。

`word_metrics.py` 実行値は総8482（日本語分割方式）、Document purpose 428、Features and requirements 2798、Success metrics 1616。テンプレートの長さ確認に指定された `wc -w` は全文764語であり、本文はその部分集合として約3000 words以内。両者は分割方式が異なるため同じ指標として比較しない。

| Pass | Original Text | Revised Text | Changes |
|---|---|---|---|

構成の変更提案0件、削減0語。理解のための情報を削る提案はない。

## Prose

事実・保存回答・未決判断を区別する記録調、コード識別子、既存FR/RULE/OQ表記を維持する。構成レビューのCUT/MERGE対象はない。本文の理解を妨げる修正を次の1件に絞る。

| Pass | Original Text | Revised Text | Changes |
|---|---|---|---|
| prose | 前回更新では `_bmad-output/initiative-r-feca686a/prd/prd-r-feca686a.md` | 過去の更新では `_bmad-output/initiative-r-feca686a/prd/prd-r-feca686a.md` | 直後に割合表示の前回更新があるため、最小出現回数の時点を誤解させない表現にする。 |

上記以外に文章の修正提案なし。新たな事実・決定・範囲の変更は提案しない。
