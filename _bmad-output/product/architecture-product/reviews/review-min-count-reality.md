# 最小出現回数更新 — reality-check

## 判定

**PASS（本レンズのみ）。重要指摘なし。** 新規AD-8とFR-13〜FR-16の判断は現行コード・確定要求・公式資料・既存memlogに根拠があり、学習記憶だけの技術断言、存在しないAPI、未確認の最新版採用や対応保証は見つからなかった。既存AD-1〜AD-7も現物と記録の根拠を確認した。機能試験合格、人間受容、他レンズや総合Reviewer Gateの合格を宣言するものではない。

## 適用範囲・方法

- 対象：`_bmad-output/product/architecture-product/architecture-product.md`。headless initiative updateとして、追加AD-8と能力範囲の拡張を中心に確認した。親は対象自身であり、別の上位判断は導入しない。
- `bmad-architecture/references/reviewer-gate.md`をロードし、作業rootで `uv run _bmad/scripts/resolve_customization.py --skill /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/skills/bmad-architecture --project-root . --key workflow` を実行、終了0。解決された `workflow.finalize_reviewers` 第1項（全採用判断のWeb調査または現物確認）だけを実施した。
- 本レビューで行ったのは資料・コードの読解と `python3 --version`（実出力 `Python 3.14.9`）。機能試験、build/install、freshnessの公式再判定、UATは実施していない。

## 根拠の照合

パスは、特記しない限りリポジトリroot相対。

| 判断 | 確認した根拠 | 本レンズの評価 |
| --- | --- | --- |
| AD-1：CLI単一合成・依存方向 | `wordfreq/__main__.py:7–11,140–146`、`sources.py`、`tokenizer.py`、`aggregator.py`、`formatters.py`、`versioning.py` のimportと責務、製品 `.memlog.md:11,19,24,28,36` | CLIが段を合成し、下位段の相互importなし。新しい合成基盤を仮定していない。 |
| AD-2：段間型・意味・非破壊 | `tokenizer.py:18–29`、`aggregator.py:7–28`、`formatters.py:5–13`、`sources.py:19–49` | str、正規化済み語、除外集合、Counter、新Counter、pair list、strの境界と所有が現物に対応する。現状値と受入条件の区別も明示されている。 |
| AD-3：検証・取得・出力・終了 | `__main__.py:103–147`、`sources.py:19–49` | 版先行分岐、top→min_count→空FILEの検証、除外先行取得、共通整形後のstdoutが現物に対応する。 |
| AD-4：記録と承認の分離 | 製品PRD Rules / Change boundary / Open Questions、製品 `.memlog.md:12,30,35,37`、対象文書Open Questions | コードの存在から要求採用・人間受容・将来互換性を推定していない。 |
| AD-5：版取得の独立所有 | `versioning.py:10,21–112`、`__main__.py:14–20,103–119`、製品 `.memlog.md:19–21` | 既存resolverと失敗境界が存在する。tomllib / importlib.metadataの公式照合は既存memlogに保存済みであり、本レビューがWeb再取得したとは扱わない。 |
| AD-6：除外の取得・正規化・計数 | `sources.py:27–49`、`tokenizer.py:14–29`、`aggregator.py:14–18`、`__main__.py:128–144` | 独立取得、共通casefold、完全一致の計数前除外、集合非破壊を現物で確認した。 |
| AD-7：短語選別と条件付き方針 | `aggregator.py:7–11`、`__main__.py:94–99,140–144`、製品PRD OQ-4、製品 `.memlog.md:28–31` | 固定len>=2・casefold後の選別が実在する。任意指定方針は未承認のまま、ADOPTEDへの昇格なし。G2の限定変更と公開仕様の原文ずれも解消扱いにしていない。 |
| AD-8 / FR-13・FR-14：閾値包含・新Counter・top前適用 | `aggregator.py:21–28`、`__main__.py:140–146`、製品PRD FR-13/14、`openspec/specs/minimum-count-filter/spec.md`、feature spine AD-101、製品 `.memlog.md:35–38` | 辞書内包表記から新Counterを作り、件数>=閾値を保持。除外・短語選別後の計数→頻度選別→top→共通formatterが現物と一致する。省略時1も明示要求と実装の双方に存在する。 |
| AD-8 / FR-15：既存parserへの統合 | `__main__.py:73–100,120–139`、feature spine AD-102、公式argparse文書 | type=int/default=1/metavar=N、通常store、下限検査、固定診断が現物に存在する。独自数値parserや新規事前走査を導入していない。 |
| AD-8 / FR-16：README再現契約 | `README.md:64–94`、feature spine AD-103、公開minimum-count-filter仕様 | 英語Usage、包含・既定・top前適用、原文コマンド、実タブ/LFの期待出力、既存sample保護と自作sample削除が記載済み。「新設対象」という下位文書の古い記述を現状の不存在と誤認していない。本レビューでは例を再実行していない。 |

## 技術の存在・用途・版の区別

- `pyproject.toml:1–14` を現物確認：wordfreq `0.1.0`、実行依存 `[]`、ビルド要件 `setuptools>=61`、backend `setuptools.build_meta`、dev `pytest` 未固定、`packages = ["wordfreq"]`。`setuptools>=61`を導入済み厳密版と解釈せず、pytestの最新版も断言しない。Python対応範囲の宣言はない。
- 作業Python `3.14.9` はコマンドで確認。本文が挙げる公式配信文書版と作業版、最新採用判断を区別しており、作業版からOS/Pythonサポートを保証していない。
- 公式Python 3.14 [argparse](https://docs.python.org/3.14/library/argparse.html) の取得済み本文を確認：profile配下 `cache/web/docs.python.org-b91cef551a.md`。CLI用途・自動help/引数エラー（17行）、ArgumentParserとadd_argument、`allow_abbrev=True`と一意な長い選択肢省略（50・70行）、`type=int`の使用例（253行ほか）を確認した。現物の設定と用途が整合する。
- 公式Python 3.14 [collections](https://docs.python.org/3.14/library/collections.html#collections.Counter) の取得済み本文を確認：profile配下 `cache/web/docs.python.org-d49e80d5f2.md:7–18`。Counterがhashableな対象を計数するdict派生型であることを確認。選別と非破壊の具体的意味は公式一般論から推測せず、`aggregator.py:21–23` の実装で照合した。
- re / json / tomllib / importlib.metadata / casefoldの使用箇所は現行コードに存在する。既存公式照合履歴は製品 `.memlog.md:20,31,38` にあり、新規スタック・starterの採用はない。greenfield starterの最新既定値調査は非該当。

## 受容・検証記録の扱い

`07-VERIFICATION.md:1–31,48–64` と `07-UAT.md:19–46` を直接確認した。13/13項目、独立新機能279ケース、親工程全1067試験という出典の区別は対象文書と一致する。これは保存報告の引用であり、本レビューの再実行結果ではない。最終 `human_needed`、E-07-01〜04のunclassified/unresolved/nullと全件pendingは維持されている。既存Phase04〜06の未受容、OQ-4、native Windows実測とPOSIX再現の区別を取り消す記述もない。受入時の公式freshness再照会を要求しており、保存報告を現在のfresh判定にすり替えていない。

## 指摘・作業上の制約

採用判断の根拠不足として修正を要する指摘はない。profile全体のキャッシュ探索は工程のアクセス制限で拒否されたため、提供済みの当該profile内の正確な2パスを直接開いて確認した。資料確認を妨げる残存ブロッカーはない。永続書込みは本レビューだけで、対象spine・memlog・コード・試験・既存受容記録は変更していない。
