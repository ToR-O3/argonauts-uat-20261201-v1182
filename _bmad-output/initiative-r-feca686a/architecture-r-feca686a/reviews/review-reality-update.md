# Reviewer Gate — Reality update

## 判定

**PASS：指定の現実整合レンズで修正を要する指摘なし。** 確定判断は、取得した公式文書、既存コード、既存試験、確定差分仕様に裏付けられている。学習済み知識だけを根拠とした新技術・版・互換性保証の採用は認められない。

対象：`../architecture-r-feca686a.md`。対象区分は設計文書。本レビューは依頼で指定された「committed decisionsの技術的根拠と既存fit」のみを検査し、構造・文章・網羅的な機能受入のレビューを代替しない。

## 取得根拠と版の境界

本レビューでも次のURLをweb_extractで取得した。

- https://docs.python.org/3/library/argparse.html — ArgumentParser、add_argument、parse_args、標準help、引数エラー、一意な長い選択肢の省略を確認できる。取得結果の表示版はPython 3.15.2。
- https://docs.python.org/3/library/collections.html — Counterは語などのハッシュ可能な要素をキー、件数を値とするdict派生型であり、mappingから初期化できる。取得結果の表示版はPython 3.15.2。

実環境の `python3 --version` は `Python 3.14.9`。公式ページの表示版と実行版は一致しないが、spineのTechnology Baseline（95行）はこの違いを明示し、表示版を実行版・対応保証・更新理由にしないと限定している。したがって、この差は採用判断の誤りではない。Python、pytest、setuptoolsの「最新推奨版」については判断しない。

## 確定判断と現物の照合

| 対象 | 現実の根拠 | 判定 |
| --- | --- | --- |
| AD-101：aggregator内にCounter入出力の純粋なfilter_countsを置く | `wordfreq/aggregator.py:2-13` はCounterによるcount_wordsと、Counterを受けるtop_wordsを既に所有する。新しいCounterを返す境界は公式Counterのmapping初期化と適合する。filter_counts自体は追加予定の契約であり、既存実装済みとは記述されていない。 | 既存責務に局所追加できる。新しいライブラリや共有状態は不要。 |
| AD-101：count_words → filter_counts → top_words、既存順序の維持 | `wordfreq/__main__.py:29-30` に既存の集計→上位選択→整形の接続がある。`aggregator.py:11-13` のキーは `(-件数, 語)`。`tests/test_aggregator.py:17-42` は同数時順序・件数上限・非破壊・大整数を検査する。 | 実装現物に沿う。Counter.most_commonの同数時挿入順を語昇順と誤認していない。 |
| AD-102：同一ArgumentParserにtype=int/default=1のstore引数を追加 | `wordfreq/__main__.py:11-23` は既に通常のArgumentParser、type=intのtop、単一parse_args、解析後のtop下限検査を使用する。公式argparseの利用形態と一致する。 | 独自パーサーや二重解析を要しない。下限検査の追加位置も既存境界に適合。 |
| AD-102：取得前の引数エラー、取得失敗1、引数不正2 | `__main__.py:19-32` と `sources.py:17-22` が責務と順序の根拠。`tests/test_cli.py:40-45,63-69,86-142` は既存の下限、解析、取得、空入力を検査する。 | 現実の制御境界を維持する設計。 |
| AD-102：重複、整数表記、helpとの順序 | 確定差分仕様の「数値表記と選択肢の省略形」「引数検査の優先順」「重複した閾値指定」「ヘルプで閾値の意味を確認」が要求根拠。既存parserの標準動作に責務を委ねる。spineのDeferredは環境依存細部を後続試験で確認すると明記。 | 全環境で実証済みとの過剰な断言なし。新機能の挙動は後続検証対象。 |
| AD-103：README Usage新設とpython3 -m経路 | `README.md:1-3` にUsageはなく、spineの112行と一致。`__main__.py:35-36` にモジュール実行入口、`tests/test_cli.py:15-19,192-196` にインストール不要の実行確認がある。例の入力・コマンド・実タブ・末尾改行・後始末は確定差分仕様193-205行に明記。 | 架空の既存README節や別ラッパーを前提にしていない。READMEの追加と再現検証は未実施として分離されている。 |
| 出力・入力・依存方向 | `tokenizer.py:6-18` はUnicode語抽出とcasefold、`formatters.py:5-13` は順序を保つtext/JSON整形と空結果、`sources.py:17-22` はUTF-8読取り。下位段に相互importやCLI依存はない。 | 親AD-1〜AD-3の継承およびspineの実行時経路と整合。 |
| Technology Baseline | `pyproject.toml:1-14` はwordfreq 0.1.0、dependencies=[]、setuptools>=61、開発用pytest（未固定）、setuptools.build_metaを宣言する。 | 現物どおり。新規依存・starter・版固定なし。 |

親spineのTechnology Baselineには以前のWeb未検証という記録があるが、本featureは今回取得した公式URLと取得の用途を自分のTechnology Baselineに明記している。親の過去記録を書き換えたり、その過去時点の検査合格を主張したりしていないため、継承の衝突とはしない。

## 実行による既存fitの裏付け

実行コマンド：

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py tests/test_aggregator.py -q -p no:cacheprovider --basetemp "$TMPDIR/reality-update-pytest"
```

実結果：

```text
.........................                                                [100%]
25 passed in 0.86s
```

これは現行コードのCLI・aggregator回帰の確認であり、未実装の `--min-count`、filter_counts、README例が受入試験を通過したことを意味しない。新しいAPIの非破壊・包含境界、解析の複合条件、README原文のバイト一致を後続で検証するというspineの分離は妥当。

## 指摘一覧

```json
[]
```

## 変更範囲と制約

- 作成した成果物はこのレビュー文書のみ。spine、親文書、製品コード、試験、README、pyproject.tomlは変更していない。
- 開始時に存在した他担当の作業ツリー変更は本レビューの変更に含めない。
- 対応Python/OS全域、配布・CI、性能上限はこの検査の保証外であり、spineにも追加保証はない。
- 検証用skillの追加ロードは工程ガードに拒否された。製品検査は上記の読解・公式取得・実際のpytest実行結果に基づき完了しており、この拒否による未実施試験を合格扱いしていない。
