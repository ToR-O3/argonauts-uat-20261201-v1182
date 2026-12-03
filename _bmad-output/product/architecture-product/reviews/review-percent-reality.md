# 割合表示更新 — configured reality-check レビュー

## 判定

**PASS（reality-checkレンズのみ）。修正を要する根拠不足の指摘なし。**

対象spineのAD-1〜AD-9の拘束は現行実装または明示された要求・記録に対応している。割合の追加を架空のAPI、新規技術、未確認の最新版・starter既定値に依存させた箇所は見つからなかった。この判定は機能試験合格、人間受容、他レンズ、総合Reviewer Gateの合格ではない。

## 適用した公式手順と範囲

- 対象：`_bmad-output/product/architecture-product/architecture-product.md`（256行）。同フォルダの`.memlog.md`、割合feature spine、現行`wordfreq`の全実装モジュールと`pyproject.toml`を照合した。
- `bmad-architecture`および`references/reviewer-gate.md`をロードし、公式`resolve_customization.py --key workflow`を終了0で実行した。解決された`workflow.finalize_reviewers`第1項、すなわち採用判断のWebまたは現物照合だけを担当した。rubric、adversarial、lintは親工程の別担当であり、本レビューでは実施・合格を代行しない。
- 「committed決定」はspineに拘束として記録された決定の意味で扱い、git commit済みかどうかを判定するレビューではない。
- 今回はbrownfield。新規スタック・starter採用なしなので、greenfield starterの最新既定値調査は非該当。
- 書込みは本報告だけ。spine、memlog、コード、試験、受容記録には変更を加えていない。

## 全決定の現物照合

パスは特記しない限りリポジトリroot相対。行番号は今回開いた現物に基づく。

| 決定 | 現物・記録 | 評価 |
|---|---|---|
| AD-1：CLIのみ合成、下位段の相互依存禁止 | `wordfreq/__main__.py:7–11,141–160`、`sources.py`、`tokenizer.py`、`aggregator.py`、`formatters.py`、`versioning.py`のimport・本体 | 現行の依存方向と一致。新しい合成・サービス基盤の仮定なし。 |
| AD-2：段間型・単一所有・非破壊 | `sources.py:19–49`、`tokenizer.py:18–29`、`aggregator.py:7–28`、`formatters.py:10–29` | 本文str、正規化語、frozenset、Counter、新Counter、pairs、出力strが実在。整形は再集計・再ソートせず、両total引数は実際にkeyword-only。 |
| AD-3：入出力・終了・失敗のCLI所有 | `__main__.py:14–70,116–162`、`sources.py:19–49` | 版の先行分岐、引数検証、除外先行取得、入力取得、整形後の書込みが存在。通常入力失敗1と除外失敗2を区別。 |
| AD-4：現状記録と受容の分離 | 対象spine:103–107,226–256、`.memlog.md:12,30,37,44`、製品PRD:28–58 | 機能の存在から未承認方針・人間受容を推定していない。これはコードで証明する動作でなく文書運用上の拘束であり、その区別が保たれる。 |
| AD-5：版取得の独立所有 | `versioning.py:10–112`、`__main__.py:14–20,116–133` | resolve_version/VersionError、実行対象の所有分類、ソースTOML読取りが現存。通常集計でresolverを呼ばない。 |
| AD-6：除外の値接続 | `sources.py:27–49`、`tokenizer.py:14–29`、`aggregator.py:14–18`、`__main__.py:139–156` | 厳密UTF-8・改行保持・BOM一つ除去、行全体casefold、完全一致の計数前除外、元集合非破壊を確認。 |
| AD-7：短語選別 | `aggregator.py:7–11`、`__main__.py:102–107,153–156`、対象spine:127–131 | casefold後len>=2の単一走査が現存。任意指定方針は条件付きのまま、ADOPTEDに昇格していない。G2の限定変更と旧仕様ずれも未解消と明記。 |
| AD-8：頻度選別 | `aggregator.py:21–28`、`__main__.py:88–93,135–140,156–160` | >=閾値の新Counter、top前適用、type=int/default=1、top→min_count→空FILEの下限検査が現存。独自整数変換を仮定していない。README手順の詳細は下位契約への参照であり、本レビューで実行成功を主張しない。 |
| AD-9：全Counterからの分母 | `__main__.py:153–160`、`.memlog.md:43` | count_wordsを一回呼び、指定時だけsum(counts.values())をfilter_counts/topより前に取得。短語・FILE除外後の全出現回数がNとなる。表示pairsから分母を再計算しない。 |
| AD-9：共有整数丸めと投影 | `formatters.py:5–29`、割合feature spine:42–68 | 両形式が同じhelper `(20000 * count + total) // (2 * total)`を使用。丸め確定までは整数演算。textは整数商・余りで固定2桁、jsonは確定済み整数を100で除して数値化。未指定の従来経路と空pairsでhelperを呼ばない構造が存在。 |
| AD-9：厳密名と既存省略の共存 | `__main__.py:73–78,84–112,133–140` | 単一parserのサブクラスがpercentだけを省略候補から除く。allow_abbrev=False化や別parserはない。help内は%%でエスケープしている。厳密名処理をargparse一般仕様だけで証明せず、実装を照合した。 |

## 技術・版・適合・starter

- `pyproject.toml:1–14`：wordfreq **0.1.0**、dependencies **[]**、build要件 **setuptools>=61**、backend **setuptools.build_meta**、dev **pytest（未固定）**、packages **["wordfreq"]**。Python対応版の宣言はない。要件下限をインストール済み版や最新推奨版と取り違えていない。
- 本レビューの`python3 --version`は終了0、実出力 **Python 3.14.9**。spineの作業版と一致する。
- 公式[argparse](https://docs.python.org/3.14/library/argparse.html)を本レビューでも取得。抽出全文の50・70行でallow_abbrev=Trueと一意な長いオプション省略、253行等でtype=intを確認した。
- 公式[json](https://docs.python.org/3.14/library/json.html)を本レビューでも取得。抽出全文141行の順序保持、164行のensure_ascii、173行のdumps→strを確認し、現行の数値直列化・キー順・ASCIIエスケープ用途に適合する。
- 公式[tomllib](https://docs.python.org/3.14/library/tomllib.html)を再取得し、3.11導入とbinary file objectを受けるloadを確認。現物`versioning.py:87–98`のrb読取りと一致。
- 公式[importlib.metadata](https://docs.python.org/3.14/library/importlib.metadata.html)を再取得し、配布メタデータ用途、dist-info/egg-info、import名と配布名が一対一とは限らない点を確認。現行の実行対象所有照合という用途に矛盾しない。
- re、collections.Counter、casefoldの使用は現物`tokenizer.py:3–22`、`aggregator.py:2–28`に存在。過去Web確認は`.memlog.md:20,31,38`に保存され、今回の割合更新はこれらの採用版・用途を変更していない。
- 配信文書**3.14.10**は依頼の提供済み取得情報とspine/memlogの記録として扱う。今回のclean text取得ではパッチ版表示を独立再確認していない。作業版3.14.9、3.14系API資料、文書の配信パッチ版、最新リリースの採用判断を区別するため、未確認の最新版保証にはならない。
- 新規依存・starter・フレームワークは採択していない。既存setuptools/pytestの最新版調査や新しい固定版の推奨は本判断に不要であり、未実施を採用根拠不足と扱わない。

## 古い記述・未確認主張の確認

1. **過去のWeb制限は解消履歴がある。** `.memlog.md:10`の初回未確認は同20行でAPI適合確認による補完が明示され、今回も関連公式ページを再取得できた。旧未確認状態を現在の最新版採用済み主張に変えていない。
2. **下位文書の旧changeパス・新設予定表現は残るが、製品spineが区別している。** feature spine:15の旧changeパスに対し、製品spine:153は現行公開specとarchiveを明示し、設計当時の記録として扱う。製品の現行判断を不存在の旧パスだけで根拠付けてはいない。
3. **短語方針と割合の人間受容は未確認のまま。** OQ-4/OQ-5を残し、保存報告のpassed/completeと未受容本文の不整合から受容完了を推定しない。古い試験数を今回の再実行結果と称する箇所はない。本レンズは保存報告の全件数監査や公式freshness再照会を担当しない。
4. **非公開argparse拡張への依存は現物確認できるが、将来保証はできない。** `_get_option_tuples`のoverrideが現存する。公式の公開API一般論だけではこのhookの将来互換を保証しないが、spineは新しいPython対応範囲を保証せず環境変更時の再検討をDeferredに置いている。現行実装に根拠のない主張ではなく、将来のPython変更時に再検証する注意点である。

## 制約・未実施

- 現物読解と公式資料確認による設計レビュー。機能試験、build/install、native Windows確認、人間受容、phase完了、公式freshness判定は実施していない。
- 追加の`python3 -B -c`によるシグネチャ・丸め等の読取専用確認はsingle-queryの実行承認ポリシーで拒否された。実行結果を捏造せず、該当事項は上記ソース行の読解で確認した。版確認は別コマンドで成功している。
- profile全体の探索も工程スコープで拒否されたため、公式skill_viewと正確な取得済みWebファイルの参照に切り替えた。レビュー本文作成を妨げる残存ブロッカーはない。

## 指摘の処置

修正要求なし。将来のPython更新時には非公開parser hookを含めて既存省略・厳密名・helpを再検証すること。これは現在の版・API実在の未確認や今回の新規採用判断ではなく、既存Deferredを弱めないための注意事項とする。
