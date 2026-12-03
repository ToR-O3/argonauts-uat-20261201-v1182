# 編集レビュー

本書は、受入試験の実施者と後続の仕様・実装・品質担当が、wordfreqの版表示の範囲と合格基準を共有するためのfeature PRDである。

- 対象: `prd-r-99801ac1.md`
- 読者: humans
- スタイル基準: Microsoft Writing Style Guide
- 構造モデル: Strategic/Context（Pyramid）
- 実施順: structureの結果を確定後、proseを実施。
- 制約: 構成と表現だけを確認し、要求内容は変更しない。境界条件や失敗挙動の詳細を次工程に委任する方針を維持する。対象PRDは編集していない。

## structure

目的とVisionが先に示され、要求、規則、対象外、受入判断へ進む構成はモデルに沿っている。要求IDの繰り返しは追跡を助けるため、削除すべき重複とは扱わない。次工程への引継ぎはChange boundaryにまとまっているが、確定済みの要求補足がその中に混在しているため、以下の移動を提案する。

| Pass | Original Text | Revised Text | Changes |
|---|---|---|---|
| structure | §Change boundary（614 words）、88行目の「`--version` 単独でも版を確認でき」から「説明文の完全一致や言語は要求しない。」までの2文 | MOVE: 2文をそのまま§Features and requirementsの表直後へ移す。FR-101とFR-102の補足として並べる。 | 入力ファイル不要とヘルプの合格条件は、次工程で決める事項ではなく確定済みの要求補足。要求表の近くに置き、受入担当が後半まで読んでから要求を補完する負担を減らす。文言は保持し、語数の増減なし。 |

## prose

指摘なし。

簡潔な常体、日本語の説明と英語の見出し、要求ID・ファイル名・コマンドの厳密な表記を意図的な選択として保持する。frontmatterと構造マークアップは対象外とした。structureにCUT・MERGE対象はなく、移動を提案した2文も確認した。

Microsoft Writing Style Guideの明確さ・簡潔さ・用語の一貫性を基準に、理解を妨げる表現上の問題は認めなかった。好みだけの言い換えは提案しない。

## 計測と集計

`uv run /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/skills/bmad-review/scripts/word_metrics.py <対象PRDの絶対パス>` を実行し、終了コード0を確認した。以下は同スクリプトの実測値であり、日本語の自然言語上の単語数とは区別する。旧レビューの計測値は、今回の対象PRDを計測した値に置き換えた。

| 節 | words |
|---|---:|
| (preamble) | 19 |
| wordfreqの版表示 | 0 |
| Table of Contents | 105 |
| Document purpose | 117 |
| Vision | 91 |
| Users and journeys | 105 |
| Glossary | 110 |
| Features and requirements | 166 |
| Rules | 196 |
| Non-goals | 112 |
| MVP scope | 71 |
| Success metrics | 218 |
| Change boundary | 614 |
| Open questions | 19 |
| **全文** | **1984** |

- 推奨変更: structure 1件、prose 0件。
- 推定削減: 0 words（原文1984 wordsの0%）。移動のみで文言は保持する。
- 長さ目標: 指定なしのため達否判定なし。
- 理解上のトレードオフ: 要求、具体例、理解を助ける説明を削除しないため、簡潔さと引き換えに失う要素はない。
