# 並び順更新 — Reviewer Gate reality-check 独立レビュー

## 判定

**PASS（本レンズのみ）。修正を要する根拠不足・架空の技術採用・過大な最新性主張は見つからなかった。**

AD-1〜AD-10の決定は現行コードまたは保存済み判断に対応する。AD-7は既存実装の存在と任意指定方針の承認を区別し、条件付きのままである。新しい技術・依存・starterを採用するbrownfield変更ではない。本判定は機能試験、人間受容、総合Reviewer Gate、配布・対応環境保証を意味しない。

## 手順・対象

- `bmad-architecture` の `references/reviewer-gate.md` を読み、公式 `resolve_customization.py --key workflow` を実行して終了0を確認した。解決された `workflow.finalize_reviewers` 第1項（全決定のWebまたは現物根拠、技術の存在・版・適合・採用の確認）だけを担当する。
- 対象は `architecture-product.md`、同フォルダ `.memlog.md`。全実装モジュール、`pyproject.toml`、README、既存テストの関連箇所、並び順feature spine、公開spec・archive、`.argonauts-line/framework-answers.json` を独立に読解した。
- committed decisionは文書に拘束として記録された決定を意味し、Gitへのcommit有無は対象外。
- 書込みは本報告だけ。spine・memlog・コード・試験・受容記録は編集しない。機能試験も実施しない。

## 全決定の根拠照合

パスはroot相対。`sources.py` 等の省略名は `wordfreq/` 配下。

| 決定 | 独立に確認した現物 | 評価 |
|---|---|---|
| AD-1 合成と依存方向 | `__main__.py:7–11,138–167` と全下位モジュールのimport・本体 | CLIがsources/tokenizer/aggregator/formatters/versioningを合成し、下位段間の相互importがない。純粋段にI/Oを持ち込む構成ではない。 |
| AD-2 段間型・意味・非破壊 | `sources.py:19–49`、`tokenizer.py:18–29`、`aggregator.py:7–35`、`formatters.py:10–29` | str、Iterator、frozenset、Counter、新Counter、選択済みpairs、新list、strが実在。順序変更は専用order関数に限定され、formattersは再集計・再ソートしない。totalは実際にkeyword-only。 |
| AD-3 I/O・失敗・終了所有 | `__main__.py:14–70,121–168`、`sources.py:19–49` | version先行分岐、parse後検証、除外先行取得、入力取得、整形後出力が存在。通常入力失敗1、除外取得失敗2を実装で区別する。 |
| AD-4 記録と承認・検証の分離 | spine:110–114,254–294、memlog:12,30,37,44,51、保存回答I1 | 動作・実装の存在を人の受容や新しい保証へ昇格していない。これは技術APIの性質ではなく記録運用の拘束であり、根拠を取り違えていない。 |
| AD-5 独立した版取得境界 | `versioning.py:10–112`、`__main__.py:14–20,123–137` | resolve_version/VersionErrorが存在。実行対象に対応する配布メタデータまたはソースTOMLから取得し、通常集計とhelpではresolverを呼ばない。 |
| AD-6 除外の値接続 | `sources.py:27–49`、`tokenizer.py:14–29`、`aggregator.py:14–18`、`__main__.py:146–161` | strict UTF-8、改行未変換、先頭BOM一つ除去、行全体casefold、集合完全一致による計数前除外が存在。集合・入力への書込みや永続キャッシュを導入しない。 |
| AD-7 短語選別 | `aggregator.py:7–11`、`__main__.py:107–112,158–161`、spine:128–138 | len>=2の遅延選別が正規化後・計数前にある。数字だけの別経路や追加正規化はない。既存実装と未承認の任意指定方針を区別し、ADOPTEDにしていない。 |
| AD-8 頻度選別 | `aggregator.py:21–28`、`__main__.py:88–93,138–145,163`、README:96–126 | 閾値以上の新Counter、top前選別、type=int/default=1、top→min-count→空FILE検証が存在。READMEの説明も同じ。既存APIを新設予定と誤認していない。 |
| AD-9 分母・投影・整数丸め | `__main__.py:161–166`、`formatters.py:5–29` | 全Counterから選別前に指定時だけNを取得。共通整数helperで丸め確定後にtextまたはJSONへ投影する。未指定の1引数呼出しと空pairsの構造も記載と一致。 |
| AD-9 percentのみ厳密名 | `__main__.py:73–78,113–117` | 現存する単一parserサブクラスのhookでpercentだけ省略候補から外している。全体allow_abbrev=False化や別parserの採用ではない。helpの%も%%で保存されている。 |
| AD-10 選択後表示順 | `aggregator.py:26–35`、`__main__.py:95–99,161–166`、`tests/test_aggregator.py:270–330` | top_wordsの選択後にorder_wordsを一回だけ呼ぶ。countはlistコピー、wordは語キーのsorted。元list・件数・集合・分母を変更しない構造と、数字・非ASCII・分解形・非破壊を確認する既存テストが現存する。テストは読解だけ。 |
| AD-10 引数と案内 | `__main__.py:95–99`、`tests/test_cli.py:421–513,516–523`、README:64–94 | choices=count/word、既定count、通常storeが存在。反復・不正値非救済・--so・help優先の既存テストがあり、READMEは既存日本語使い方内に両例を配置している。 |

## 保存判断と下位文書の鮮度

1. **C-01〜03の限定読み替えは実在する。** `framework-answers.json:34` に、percent指定時の既存列・キー保持、sort省略/count時だけの頻度順規範、既存「使い方」への追記を明示する。spine:168–172はこの範囲だけを反映し、無関係な仕様を変更していない。
2. **下位の古い記述を現状扱いしていない。** 並び順feature spine:61には新設見出し・新規フィールド禁止、同114には未実装表現、同15/107には旧changeパスが残る。製品spineは保存回答による限定読み替えと設計当時の記録を明示する。現行公開 `openspec/specs/result-ordering/spec.md` と `openspec/changes/archive/2026-12-04-r-45d9515f/specs/result-ordering/spec.md` は実在する。下位原文を修正済みとする主張はない。
3. **受容判断は作っていない。** 保存回答I1:55–68はmanual-onlyと動作合格・人の受容の分離を指示する。製品spineのOQ-4/5/6維持はそれを破らない。保存報告の全件数監査・freshness照会は本レンズの作業ではなく、本レビュー結果から現在の受入合格を推定しない。

## 技術・版・存在・適合・採用

| 項目 | 根拠と結論 |
|---|---|
| wordfreq | `pyproject.toml:5–8` の0.1.0、依存[]と一致。README冒頭のArgonauts v1.10とは別製品の版として区別済み。 |
| ビルド・開発要件 | 同1–3,10–14にsetuptools>=61、setuptools.build_meta、pytest未固定、packages=["wordfreq"]が実在する。インストール済み最新版や厳密固定版の主張ではない。 |
| 作業Python | 本レビューの単独 `python3 --version` が終了0、実出力 `Python 3.14.9`。Python対応範囲を定義していないpyprojectから将来保証を導出していない。 |
| argparse | 提供された公式Web抽出キャッシュ `docs.python.org-b91cef551a.md` の50/70行でallow_abbrev=Trueと一意省略、547行でstoreが既定、750行で通常単一値、874–893行でparse時choices検証を確認。現行CLIの採用方法と適合する。 |
| sorted・文字列順 | `aggregator.py:31–35` と既存Unicode/非破壊テストを現物照合した。spine:203は文字列比較Web本文の抽出不足を明示しており、公式Web照合済みとはしていない。ロケール・自然順のAPIを仮定していない。 |
| re・Counter・json | tokenizerのreとcasefold、aggregatorのCounter、formattersのjsonが現存し、記載した用途・境界と一致。今回採用版やスタックを変更していない。過去のWeb確認履歴と今回の現物確認を区別する。 |
| tomllib・importlib.metadata | `versioning.py:2–7,31–112` に現存し、配布所有照合とrbによるソースTOML読取りの用途が確認できる。旧Web取得の実施はmemlogの履歴として扱い、今回再取得したと称しない。 |
| 配信文書3.14.10 | spine/memlogに保存された配信情報であり、提供キャッシュの確認箇所だけからパッチ版を独立再認証はしていない。spineはこれを作業版・最新リリース採用・対応保証と明確に分けているため、過大な最新性主張ではない。 |
| starter・新規採用 | なし。greenfield starterのlive defaults確認は非該当。既存要件下限を新しい推奨・最新の版固定と読み替えていない。 |

## 指摘・注意事項

**修正要求なし。** 次の既存制約は維持する。

- `_PercentArgumentParser._get_option_tuples` およびversioningの配布 `_path` 参照は現存する非公開実装依存である。現物による存在確認は将来互換保証ではない。Python/配布環境を変更またはサポート範囲を要求化する際に再検証する。今回新規導入された依存ではなく、現spineも将来保証を与えていないため阻害指摘にはしない。
- 文字列比較のWeb抽出不足を「確認済み」に昇格しない。今回はコード・既存テスト現物を根拠とするbrownfield追認であり、テスト成功の独立証明ではない。
- OQ-4/5/6と下位原文ずれは残る。本レンズPASSで採択・受容・原記録修正を代行しない。

## 実施境界・問題

- 機能試験、受入試験、build/install、native Windows確認、phase完了、公式freshness再照会は未実施。
- 新たなWeb取得はせず、指定された公式argparse抽出本文と現物を照合した。過去のWeb照合履歴は履歴として明記する。
- Python版とargparse所在の取得をまとめた初回コマンドは `-c` 実行承認ポリシーで拒否された。迂回せず所在確認を止め、単独の版表示のみを実行して成功した。APIを実行したような結果は報告していない。
- 本レビューは公式Gate内の独立した一レンズであり、親担当のlint/rubric/adversarialの実施・合格を主張しない。
