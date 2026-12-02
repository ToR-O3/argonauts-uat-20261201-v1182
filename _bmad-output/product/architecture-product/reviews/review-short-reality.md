# 独立レビュー — 技術・版・既存プロジェクト適合

## Verdict

**PASS（公式gateレンズ1の範囲）**。全決定について、既存プロジェクトとの現物照合、または提供された公式Web確認記録に根拠がある。重要な未確認断定は見つからなかった。新技術・新しい版・starterの採択、対応環境の追加保証はない。

対象は `architecture-product.md`、`wordfreq/`、`pyproject.toml`。本判定は技術根拠の充足に限り、機能試験合格、受入、OQ-4の承認、保存verificationの現在のfreshnessを意味しない。

## 重要指摘

なし（0件）。

## 決定別の照合

| 決定・主張 | 独立照合の根拠と判定 |
| --- | --- |
| AD-1：合成・依存方向 | `wordfreq/__main__.py:7–11,121–138` が各段を接続。sources/tokenizer/aggregator/formatters/versioningの実ファイルに相互のプロジェクト内importはなく、下位からCLIへの依存もない。記述と一致。 |
| AD-2：型・意味・非破壊・順序 | sourcesのUTF-8本文取得、tokenizerのIteratorとfrozenset、aggregatorのCounter生成・sortedによる新規list、formattersの新規文字列生成を照合。Unicode `\w+` → casefold、件数降順・同数語順、text/JSONの空結果・ASCIIエスケープ・末尾改行は実装と一致。 |
| AD-3：入出力・失敗の所有 | FileSourceの例外包装とCLIの取得順・引数検査・終了1/2を照合。`_has_version`による先行分岐、版取得・出力失敗処理も現存。下位段にはprint/exitがない。通常集計の出力失敗一般に版経路と同じ保証があるとは記載していない。 |
| AD-4：記録と承認の境界 | 本文は現状照合と実行合格を明示的に区別。OQ-4、人間受容待ち、既存報告の引用とfreshness再確認を未解決のまま残しており、未確認事項を合格済みと断定していない。 |
| AD-5：版境界 | `versioning.resolve_version`とVersionError、実行対象のパスに基づく配布所有判定、rbでのtomllib読取り、source直下egg-infoの限定除外、失敗のVersionError化を現物照合。版はCLIの版分岐のみで取得し、集計値や静的helpに混ぜない。 |
| AD-6：除外接続 | ExclusionFileSourceは通常ファイル確認・厳密UTF-8・改行未変換・先頭BOM一つ除去。iter_exclusion_wordsはLF分割後のstrip、空/コメント行除外、共通casefoldによる集合化。CLIは除外取得を入力取得前に行い、count_wordsが完全一致を計数前に除く。現物と一致。 |
| AD-7：短語選別・引数統合 | `aggregator.py:7–18`の遅延単一走査と`len(token) >= 2`、CLIの正規化後・計数前の接続、store_true/default=False、標準単一parserを照合。`tests/test_cli.py`には一意prefix、曖昧prefix、casefold展開の既存検査がある（読解のみ）。`06-CONTEXT.md:33–41`のG2限定変更と一致。公開OpenSpecの旧省略形期待は残るが、本文119行・190行で未修正と明示済み。任意指定方針は条件付きであり、採択済みへ昇格させていない。 |
| Structural Seed・Technology Baseline | 全7 Pythonファイルとpyprojectを読解。外部サービス・DB・常駐基盤はなく、依存[]、wordfreq 0.1.0、setuptools>=61/build_meta、pytest未固定、packages=["wordfreq"]と一致。`python3 --version`の実出力はPython 3.14.9。requires-pythonの定義はなく、本文も対応版を推定していない。 |

## Web根拠の扱い

- argparseのallow_abbrev既定Trueと一意prefix、casefoldのß→ssについては、親から提供された公式Python 3.14本文取得済みという確認を使用した。今回このレビュアー自身による再取得はしていない。
- tomllib/importlib.metadataについては、`_bmad-output/product/architecture-product/.memlog.md:20`の公式Web取得記録と、versioningの現物利用を照合した。
- 本文142–144行は配信文書3.14.10と作業版3.14.9を区別し、最新版採用・対応版保証とはしていない。したがってバージョン根拠を過大評価する断定はない。

## 実施範囲

ソース・設定・関連仕様・保存根拠の読解とPython版照会のみ。機能試験、ビルド、CLI動作試験、kanban操作、レビュー以外のファイル変更はしていない。本レビュー文書のみ新規作成した。
