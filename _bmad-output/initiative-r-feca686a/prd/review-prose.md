# Editorial proseレビュー

この文書は、内部UAT用CLIの仕様・計画・実装・検証担当が、`wordfreq` の最小出現回数による絞り込みの追加範囲と引き継ぐ制約を共有するためのfeature PRDである。

## 評価の前提と保持する文体

- 対象：`prd-r-feca686a.md`。読者は人間（humans）。基準は Microsoft Writing Style Guide。追加guidanceなし。
- 公式 `editorial-common.md` と `lens-prose.md` に従い、理解を妨げる箇所だけを最小限に修正する。常体の簡潔な日本語、CLIの専門用語、要求ID、依頼条件と仮定・レビュー案を区別する表現を維持する。
- 構成レビューのモデルはStrategic/Context（Pyramid）。先行する `review-structure.md` のMOVE提案2件を受け、移動対象の本文も点検した。CUT・MERGE提案はない。構成変更そのものは本表に重複して提案しない。
- frontmatter、コードブロック、構造マークアップは文章点検の対象外。コマンド、パス、ID、数値は保持する。

## 所見

| Pass | Original Text | Revised Text | Changes |
|---|---|---|---|
| prose | §Rules / RULE-103：「省略時は親文書の FR-3 に記載された既定の上位件数を維持する。」 | 「`--top` を省略した場合は、親文書の FR-3 に記載された既定の上位件数を維持する。」 | 同じ段落に`--top`と最小出現回数が登場するため、何の省略かを明示する。既定件数を維持する条件・動作は変えない。 |

修正提案は1件。その他は好みだけの言い換えを避け、既存の表現を維持する。構成提案の採否にかかわらず適用でき、要求や仕様の追加は伴わない。

本ファイルは提案のみ。対象PRD自身は編集していない。
