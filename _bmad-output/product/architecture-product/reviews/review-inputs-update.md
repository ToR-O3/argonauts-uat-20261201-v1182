# 製品spine更新 — 入力照合レビュー

対象：`_bmad-output/product/architecture-product/architecture-product.md`。製品PRD、変更PRD、除外feature spine、`wordfreq/*.py`全体、README、pyproject.toml、05-VERIFICATION、現行公開`openspec/specs/word-exclusion/spec.md`を独立に読解。補助として05-UATと対象のHEAD差分を確認した。

## 所見

FR-7〜FR-9の脱落、既存ADの削除、`human_needed`の解除は見当たらない。入力照合上、次の表現を明確にすると誤読を防げる。対象文書自体は変更していない。

| lens | location | trigger_condition | guard_snippet | potential_consequence |
|---|---|---|---|---|
| edge-case-hunter | 対象L63〜72（AD-2）、L81（AD-3） | AD-2は表を「次の順」と述べるが入力取得行が除外取得行より先。AD-3も通常経路を引数検証→入力とだけ説明する。 | 表を「接続境界の一覧（実行順ではない）」とし、AD-3に「除外指定時は検証→除外取得・正規化→入力取得」を補足する。 | feature AD-101/105、main L110〜127、README L57〜61、公開spec L106の除外先行を親契約から読み違える。AD-6の詳細委譲はあるため、実装の衝突ではなく親内の順序表現の曖昧さ。 |
| adversarial | 対象L81（AD-3） | 「feature AD-101/AD-103」が版featureと除外featureのどちらか無修飾。今回追加した除外featureも同じ番号を持つ。 | 「版表示feature spineのAD-101/AD-103」と文書を特定する。除外の優先順はAD-6／除外feature AD-105へ明示的に分ける。 | 除外feature AD-103は行解釈であり、版出力・終了時処理の参照先としては誤る。AD-5をたどれば回復できるが、AD-3単独では参照が一意でない。 |

## 照合結果

- **製品要求との対応：** 製品PRD L74〜80のFR-7=除外集計、FR-8=help、FR-9=READMEが、対象のbinds・AD-6・能力表に揃う。変更PRDのFR-101〜103を置換せず、別名前空間として保持している。
- **既存AD：** HEAD差分ではAD-1〜4はbinds拡張とAD-2の除外境界追加が中心。既存の依存方向・型と意味の単一所有・CLIの入出力所有・承認境界は残り、AD-5本文は変更されていない。AD-6の追加は共通casefold、完全一致で計数前除外、除外後top、非破壊、取得役割分離というfeature AD-101〜106と整合する。
- **コード／案内：** sourcesの厳密UTF-8・先頭BOM1つ除去・改行維持、tokenizerのLF分割／strip／コメント除外／共通casefold、aggregatorの既存1引数維持、CLIの除外失敗2／入力失敗1、静的helpとREADMEの案内に、対象からの脱落・矛盾は見当たらない。細部をfeature／公開specへ委譲する構成であり、親への全仕様の複写は不要。
- **技術基盤：** pyproject.tomlの0.1.0、実行依存なし、setuptools>=61、開発用pytest、packages=["wordfreq"]と一致。対応Python/OS・配布保証を新たに約束していない。
- **検証状態：** 対象L154の609試験合格・13/15・human_neededは05報告L104、L138、L192と一致。案内文意2件・要求分類3件・禁止事項2件のpendingは05-UATの各結果と一致し、Phase04の既存4件と分離している。再実行結果や人間受容へ昇格していない。freshnessの再照会が必要との留保も適切。
- **仕様正本：** 対象L99/L156は現行公開specとarchive保存版を区別し、feature側の旧change参照を既知の保守事項として扱っている。参照切れを見落とした追加指摘にはしない。

## 実施範囲・制約

これは入力・コードの静的照合であり、機能試験、公式freshness照会、line check、人間受容は実施していない。git statusには既存の他変更があるため、それらは本レビューの変更と扱わない。補助のPython集計コマンドは実行ポリシーで拒否され、集計結果を証拠には用いなかった。変更は本reviewファイルの新規作成のみ。
