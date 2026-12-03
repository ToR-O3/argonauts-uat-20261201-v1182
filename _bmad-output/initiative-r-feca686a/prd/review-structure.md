# Editorial structureレビュー

この文書は、内部UAT用CLIの仕様・計画・実装・検証担当が、`wordfreq` の最小出現回数による絞り込みの追加範囲と引き継ぐ制約を共有するためのfeature PRDである。

- 対象：`prd-r-feca686a.md`。読者は人間（humans）。基準は Microsoft Writing Style Guide。追加guidanceなし。
- 使用資料：公式 `editorial-common.md`、`lens-structure.md`、`structure-models.md`。
- 構成モデル：**Strategic/Context（Pyramid）**。結論・能力を先に示し、要求、制約、判定基準、補足記録へ進む形で評価した。
- `uv run …/scripts/word_metrics.py` の実測：全体 **3,542 words**。日本語を含むスクリプト固有の計数値であり、日本語の自然言語上の語数を意味しない。

## 構成の所見

要求と制約の分離、表による要求の参照、製品変更と文書更新工程の境界の区別は機能している。内容の削除や要求の統合は提案せず、冒頭の価値提示と末尾の補足情報の順序だけを整える。

| Pass | Original Text | Revised Text | Changes |
|---|---|---|---|
| structure | §Vision（87 words）。現状は§Document purpose（207 words）の後に配置。 | MOVE：§Visionを目次の直後、§Document purposeの前へ移動する。本文は維持する。 | 読者がまず追加能力と省略時の互換性を把握し、その後で文書の目的・根拠を確認できる順序にする。根拠の詳細が結論に先行する状態を解消する。語数影響：0 words。 |
| structure | §Review disposition（864 words）が§Assumptions（223 words）と§Open questions（19 words）より前に配置。 | MOVE：§Review dispositionを§Open questionsの後に移動する。本文・表・参照先は維持し、目次も同じ順序へ並べ替える。 | 今回の仮定と未決事項の確認を、過去の指摘・処置の長い記録より優先する。Rulesから参照するAssumptionsへ到達しやすくし、履歴は最後にまとめる。語数影響：0 words。 |

## 維持する構成

- FR、Rules、Success metricsの反復は、能力・制約・確認方法という役割の違いがある。READMEの説明と使用例についても各役割で追えるため、単純な重複として削除しない。
- §Review dispositionの記録は、依頼条件とレビュー案を区別するために残す。移動提案は削除や決定事項への格上げを意味しない。
- 目次、用語表、節間の余白を維持する。人間読者の参照・理解を支えている。
- 空の§Open questions表は未決事項の記入先として維持する。空欄から新たな判断事項を補わない。

## 集計

修正提案は2件（いずれもMOVE）。全件採用時の推定削減は **0 words（全体3,542 wordsの0%）**。長さの指定はないため、目標長への適合判定は対象外。削除による理解・参照性の犠牲はない。節を移動する場合は目次も追随させる必要がある。要求内容、ID、数値、制約、仮定、レビュー記録は変更しない。

本ファイルは提案のみ。対象PRD自身は編集していない。
