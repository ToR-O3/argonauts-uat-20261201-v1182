# Reviewer Gate — lens2 adversary（更新後）

## Verdict

**PASS — 設計上の接続阻害所見なし。**

レビュー対象は機能アーキテクチャ文書であり、実装の合格判定ではない。すべての適用ADと参照specに従う二つの実装を想定しても、今回の範囲で型・意味・所有権・CLI接続が不一致になる具体的な反例は見つからなかった。未実装の機能や未追加の試験を、この設計の欠陥として数えていない。

## 対象・方法

- 対象：`_bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md`（以下「子spine」）。
- 拘束元：`openspec/changes/r-45d9515f/specs/result-ordering/spec.md`、`_bmad-output/product/architecture-product/architecture-product.md`（以下「親spine」）。
- 現物照合：`wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`formatters.py`、`tests/test_cli.py`、`tests/test_aggregator.py`、`README.md`、`pyproject.toml`。
- `bmad-review` のカスタマイズ解決を実行し、指定されたadversarial lensだけを適用した。他lensの結論は入力として使用していない。
- 判定基準：ADに違反する実装例ではなく、ADを守った実装同士でも接続が壊れるかを検討した。以下は攻撃仮説とその棄却理由であり、実在しない欠陥の水増しではない。

## 接続不能を狙った照合

### 1. 共有型とタプル順の不一致

**攻撃仮説：** aggregatorが `(count, word)` を返し、formatterが `(word, count)` として受け取る。

**照合：** 子spine AD-101（49行）は `order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]` を固定する。親AD-2（55〜61行）はタプルの意味を `(word, count)` と固定する。現物 `top_words` と両formatterも一致している。

**結果：** 逆順の組は親AD-2に違反するため、全AD準拠の反例にならない。独自DTO・generator・辞書へ境界を変更する余地もない。

### 2. 呼出し位置・名前・引数の不一致

**攻撃仮説：** CLI担当とaggregator担当が別の関数名・モジュール・入力型を採用する。

**照合：** 子AD-101は `aggregator.order_words` の名前、引数順、戻り値型を定義し、CLIが既存 `top_words(counts, n)` の結果へ一度だけ呼ぶと指定する。構造図も `TOP → ORDER → formatter` と一致する。

**結果：** 接続に必要な共有APIは未決ではない。import行やローカル変数名の詳細を実装工程に残しても接続は壊れない。

### 3. count時のaliasとword時の破壊的変更

**攻撃仮説：** countだけ入力リストをそのまま返す、またはwordだけ `list.sort()` で元リストを変更する。

**照合：** 子AD-101は両modeで新しいリストを返し、元のリストと件数を変えないと明記する。親AD-2にもCounter/list非破壊がある。要素はstr/intのtupleであり、深い可変要素の所有契約を追加する必要はない。

**結果：** 両実装とも明示違反。非破壊・別リスト生成の義務に穴は認めない。

### 4. 状態変更経路と依存方向

**攻撃仮説：** order段が直前のmodeや結果を共有状態に保持し、formatterやCLIへ逆依存する。

**照合：** 親AD-1は段間相互importと純粋段のI/Oを禁止し、親AD-2は結果のプロセス横断保存を禁止する。子spineは純粋関数・新しい共有状態なし・CLIだけの合成を再掲する。

**結果：** グローバルmode・format別の整列経路・下位段のprint/exitを正当化できない。指定された値の受渡しだけで完結する。

### 5. 上位選択より先に辞書順で切り取る

**攻撃仮説：** `word` では全語を辞書順にしてからtop件数へ制限する。

**照合：** 子AD-101は `top_words` の既存API・頻度降順と同件数語順の選択を維持し、その結果だけを並べ替える。specの `a b b y y y z z z z` / top=2は `y:3, z:4` を要求する。

**結果：** 選択集合・件数は共通に固定される。top既定10、同件数境界、種類数を超えるtopにもspecの期待値があり、選択責任の分裂はない。

### 6. 正規化と辞書順の二重所有

**攻撃仮説：** order段が再casefold、NFC変換、locale照合、数値の自然順を独自に追加する。

**照合：** 正規化は親AD-2でtokenizer所有。子AD-101は正規化済み単語のUnicodeコードポイント辞書式昇順を指定し、locale・自然順・追加Unicode正規化を禁止する。specは数字、underscore、非ASCII、分解形の具体例を持つ。

**結果：** Python文字列比較に従う同じ順序になる。合成形と分解形を勝手に同一視する余地はない。

### 7. mode検証の二重化と重複指定

**攻撃仮説：** aggregatorがmodeを補正する、CLIが最後の値だけを検証して先行不正値を救済する。

**照合：** 子AD-102はchoices、default、単一値storeを固定し、各指定をparse時検証する。完全一致と最後の有効値の採用条件をspecと共有する。内部関数へ未検証modeを渡す場合はDeferredで公開CLI契約外と明示されている。

**結果：** CLIが渡せる値は `count` / `word` に閉じている。内部の非公開な不正mode処理の差は、今回の準拠した接続では到達しない。

### 8. help・引数エラー・入力取得の競合

**攻撃仮説：** sort不正を常に最優先する実装と、helpを常に最優先する実装が分かれる。

**照合：** 子AD-102は左から処理されたhelp/不正値、`--sort --help` の値欠落、parse中の型/choices違反同士の順序、parse後top下限検査、最後に入力取得という順序を区別する。specの対応シナリオと一致する。既存コードもparse後にtop下限を検査してからFileSourceへ進む。

**結果：** `--help --sort invalid`、逆順、先行top型違反、top=0との併用で担当者が異なる優先順位を採る余地はない。

### 9. formatterでの再整列と表現差

**攻撃仮説：** JSONだけ頻度順へ戻す、word/countの新規メタデータを付ける、空結果の改行を変える。

**照合：** 子AD-103は同じorder結果を既存formatterへ渡し再ソートを禁止する。text、JSON配列、ASCIIエスケープ、末尾改行、空結果を維持し、新規フィールドを禁止する。specおよび現物formatterも一致する。

**結果：** 両形式で集合・件数・順序・既存表現が一致する契約がある。親表の `top_words → formatter` は既存段の記録であり、子が明示したorder段追加と意味所有が衝突するとは読まない。

### 10. helpとREADMEが別の意味を説明する

**攻撃仮説：** helpは全語の辞書順、READMEは頻度で選択した結果の辞書順と説明する。

**照合：** 子AD-103は両文書にcount/word、既定count、countの同数時順序、wordの選択済み単語の辞書順、上位選択後の並べ替えを要求する。READMEの既存本文保持、追加節名、二つのコマンド例、入力 `z z a` とstdout/stderr/終了コードも固定する。

**結果：** 意味の分岐とREADME担当への要求漏れはない。`<file>` はspecで実パスへ置換する表記とされ、文字列をそのままshellのリダイレクト構文として実行する契約ではない。

### 11. 試験環境と実行環境の混同

**攻撃仮説：** Python版を固定しないDeferredを理由に、文言試験の色や非ASCII出力の環境条件を省略する。

**照合：** 子AD-103は文言照合の `NO_COLOR=1` / `FORCE_COLOR` 未設定と非ASCII textのUTF-8 stdoutを指定する。Deferredはこの再現条件を対象外と明記する。specも同じ区別をしている。

**結果：** 環境条件はサポート版固定とは独立に拘束される。既存 `run_cli` は親環境を継承するため、後続実装では試験環境の実際の設定が必要だが、現時点で未変更の試験を設計の接続欠陥とは扱わない。`capture_output=True, text=True` を使う場合は、UTF-8出力を親プロセスが正しくdecodeすることも実装時に確認する。

### 12. 設計検査を実装試験の代用にする

**攻撃仮説：** 設計のGate通過や既存試験の存在を、新機能の実装済み合格として扱う。

**照合：** 親AD-4、子のInherited AD-4、Open Questionsは文書工程と実装・実試験を分離している。AD-103は後続の単体試験・subprocess試験・README例実行を明示する。

**結果：** このレビューで機能完成・互換性の実測合格は主張できない。文書Gateと実試験の境界は明確である。

## 所見

接続阻害に該当する所見はなし。上記の攻撃仮説は、既存の明示契約により排除されるか、今回の公開CLI経路に到達しない。採番のためだけに修正要求を創作しない。

## 検証範囲と制約

- 文書・既存コードの読解と対応照合、およびreviewカスタマイズ解決を実施した。
- 既存parserへ設計のsort登録のみをメモリ内追加して順序を確認する補助プローブを試みたが、`python3 -c` が実行ポリシーで拒否された。プローブの実行結果は得られておらず、動作確認済みとは扱わない。
- 機能実装・試験実行・README例実行は行っていない。本判定は静的な設計レビューである。
- コード・spec・親子spine・README・試験の変更なし。このレビュー文書だけを作成した。
