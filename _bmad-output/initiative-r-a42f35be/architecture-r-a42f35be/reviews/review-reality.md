# 最終化レビュー — 現物・技術根拠の照合

## 判定

**PASS（設計の現物整合性・技術根拠に関する本レンズ）**

上位指摘：なし。採択した技術の不存在、版の捏造、既存構成との未調整の衝突、丸め式の誤り、実装済みと設計の混同は確認しなかった。新規技術・版更新の推奨は行わない。

本判定は割合機能の実装完了・受入合格を意味しない。既存コードにはまだ`--percent`、`total`引数、共有割合helperがなく、それらは明示された後続実装である。

## 対象と監査基準

対象：`_bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md`。

指定された公式レンズに限定し、各決定が学習データ由来の断言でなく現物または公式資料で裏付けられるか、技術の存在・適合性、版の扱い、既存コードと設定への整合、数式とAPI契約を照合した。一般的な編集・構造レビューは範囲外。

実際に読んだ現物：

- `wordfreq/__main__.py`、`wordfreq/aggregator.py`、`wordfreq/formatters.py`、`wordfreq/tokenizer.py`、`wordfreq/sources.py`、`wordfreq/__init__.py`
- `pyproject.toml`
- `tests/test_cli.py`
- 親文書`_bmad-output/product/architecture-product/architecture-product.md`
- 確定仕様`openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md`

## 決定別の根拠と整合結果

| 決定・記述 | 現物または公式資料による根拠 | 照合結果 |
| --- | --- | --- |
| 段の合成・依存方向の継承（27〜38行、48〜56行） | `__main__.py:5〜8,25〜31`が各段を合成。他の各モジュールは標準ライブラリだけをimportし、段同士やCLIへ依存しない。親AD-1〜AD-4とも一致する。 | 確認済み。図の矢印を実行順でなく許可する依存と説明しており現物に適合。 |
| AD-101：全Counter保持、選択前の分母、pairsと任意total（42〜46行） | `aggregator.py:6〜13`はCounterを返し、ソート済みpairsを非破壊で返す。現CLIの29行ではCounterを一時値として渡すため、全Counterをローカル変数で保持する変更が必要になる。現formatterの入力は`list[tuple[str,int]]`。 | 既存責務・型を壊さず接続可能。Counter保持とtotal追加を現状と偽らず将来契約として記述している。 |
| AD-102：整数half-up（58〜62行） | 下記の式変形と、整数計算の実行結果で確認。OpenSpecの分母・精度・境界例と一致する。 | 正しい。floatによる事前丸めや偶数丸めは不要。 |
| AD-102：text/json契約・空結果 | `formatters.py:5〜13`、`tests/test_cli.py:22〜28,48〜60,137〜149`、公式json資料。既存JSONは`ensure_ascii=True`と末尾LFを明示。 | 語・件数・順序と空結果を維持する設計として整合。percentageはJSON数値であり、字句上の末尾ゼロは仕様上不要。 |
| AD-103：明示フラグ、短縮互換、help（64〜68行） | `__main__.py:11〜23`は既定のArgumentParserを使用。実際に`--t`、`--to`、`--f`を受理した。公式argparse資料は既定`allow_abbrev=True`と値なしフラグの`store_true`を確認できる。 | 一括`allow_abbrev=False`の禁止は実在する互換性を守る判断。新フラグだけの厳密名判定は後続実装で必要であり、既定動作だけで達成済みとは扱っていない。 |
| AD-103：入力・終了・出力の所有 | `__main__.py:21〜32`、`sources.py:17〜22`、既存CLI試験。 | 引数検証→入力取得→全体整形→stdoutの順序と、入力失敗1・引数不正2・成功0が一致する。 |
| Technology Baseline（70〜72行） | `pyproject.toml:1〜14`。nameはwordfreq、versionは0.1.0、dependenciesは空、build-systemはsetuptools>=61、開発依存は未固定pytest。 | 記載は正確。setuptools>=61を実際のインストール版や最新推奨版と取り違えていない。標準ライブラリ継続は各importとも一致する。 |
| Structural Seed・Deferred（74〜92行） | sourcesはローカルファイルを読取り、tokenizerは本文から抽出し、Counterと出力文字列をローカルに渡す。コードに外部API、DB、認証、常駐サービスはない。 | 現構成に適合。OS/Python対応範囲、版固定、CI、性能を新たに保証しない扱いも設定と整合する。 |

## 数式の確認

丸める前の百分率は`100*c/N`。これを小数2桁の単位に換算した値は`10000*c/N`である。非負値のhalf-upで整数化すると、

```text
q = floor(10000*c/N + 1/2)
  = floor((20000*c + N)/(2*N))
  = (20000*c + N) // (2*N)
```

となり、設計の式と一致する。前提`c >= 0`、`N > 0`の下で有効。各語を独立に扱い、総和の補正は入らない。textの整数部は`q // 100`、小数部は`q % 100`を2桁で表せばよい。

実際にシェルの整数演算`expr`で次の式を評価した。

| c | N | qの実行結果 | 契約上の百分率 |
| --- | --- | --- | --- |
| 1 | 32 | 313 | 3.13% |
| 201 | 20000 | 101 | 1.01% |
| 1 | 20000 | 1 | 0.01% |

`N=0`を式へ渡さず、空pairsの場合に既存の空結果へ分岐する規則も明示されている。topはCLIで1以上へ検証するため、通常のCLIでは非空Counterから空pairsを作る必要もない。

JSONの`q/100`は、丸めを完了した整数から直列化用の百分率へ変換する箇所である。これを丸め前の`100*c/N`のfloat計算へ置き換えることは契約違反になる。公式json資料ではint/floatをJSON numberへ直列化できることを確認した。今回の設計は計算前・途中のfloat変換を禁じ、確定済み値の出力表現と区別しており、矛盾とは判定しない。

## API契約の確認

- 現状の両formatterは`format_text(pairs)`、`format_json(pairs)`で、返り値は`str`。追加予定の共通契約は`(pairs: list[tuple[str, int]], *, total: int | None = None) -> str`と読める。既存の1引数呼出しを維持できる。
- `total=None`を無効、整数を有効とするので、`total=0`と無効を区別する必要がある。本文62行の空結果規則はこの区別を既に定義している。
- CLIが入力妥当性を保証する契約であり、formatterへ任意の不正データを渡した際の例外仕様までは要求していない。既存の純粋な内部関数として妥当な境界である。
- JSONのキー順はword、count、percentageとし、公式資料も入力順を維持する。未指定経路では現在の`json.dumps`の空白・エスケープ・LFを変更しないことが重要で、本文68行・90行がその回帰を要求している。
- argparseの既定短縮受理と新フラグだけの短縮拒否は別の責務。実装方法はDeferredだが、求める振る舞いは確定済みであり、APIに存在しない引数や機能の採用はない。
- help文字列の書式展開は公式資料で存在を確認した。本文は`%`を安全に表示する要求を固定し、具体的実装は未採択であるため、未検証の完成実装として扱っていない。

## 実行した検証と限界

実行環境の表示は`Python 3.14.9`、`pytest 9.2.0`。これらは監査環境の観測値であり、推奨版やサポート保証ではない。

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_cli.py
.....................                                                    [100%]
21 passed in 1.30s
```

また、現CLIで以下を実行した。

- `python3 -m wordfreq --help`：filenameなしで既存helpを表示。
- `python3 -m wordfreq README.md --t 1`：`2\targonauts`の1行を出力。
- `python3 -m wordfreq README.md --f json --to 1`：`[{"word": "argonauts", "count": 2}]`を出力。

これは既存の回帰基盤と短縮受理の確認であり、割合表示の受入試験ではない。割合機能の試験は本文90行のとおり後続工程で必要となる。

当初の複合Pythonプローブは実行ポリシーで拒否された。スクラッチへのプローブ保存も工程の書込み範囲制限で拒否されたため、そのプローブの網羅検査・実行結果は根拠にしていない。代わりに、許可された既存テスト、CLI、整数式評価、公式資料の確認を用いた。製品コード・設定・テストは変更していない。

## 公式資料の照合

- [Python 3.14 argparse](https://docs.python.org/3.14/library/argparse.html#help)：ArgumentParser、既定`allow_abbrev=True`、フラグの`store_true`、helpの書式展開を確認。
- [Python 3.14 json](https://docs.python.org/3.14/library/json.html#basic-usage)：`dumps`、`ensure_ascii`、順序維持、int/floatからJSON numberへの変換を確認。

版指定なしの公式URLも取得したが、別系列の文書を返したため、実環境と同系列の3.14資料を取り直した。取得された3.14ページは3.14.10という表示で、実行環境3.14.9とはパッチ版が異なる。ここで使用した根拠は既存の基本APIに限定し、版間の完全一致や最新性は主張しない。`#allow-abbrev`単独の取得は空だったが、同ページ全体の取得で既定値を確認し、既存CLIの実行でも短縮受理を確認した。

## 未確認事項と最終結論

未実装の厳密名判定、共有helper、percentage直列化、追加helpについて、実装品質や全scenarioの合格は未確認である。これらは設計で後続工程へ明示的に委譲されており、今回の現物照合の不合格事項ではない。

既存技術・パッケージ設定について現物と衝突する断言はなく、採択した数学的契約は式と境界計算で裏付けられた。技術の存在と基本APIの適合性も公式資料で補強できた。したがって本レンズの修正要求はなく、判定はPASSとする。
