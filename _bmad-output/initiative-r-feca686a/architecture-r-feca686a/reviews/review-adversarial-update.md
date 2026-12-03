# Reviewer Gate — Adversarial（更新後）

## 判定

**PASS（configured adversarial lensのみ）**。親AD-1〜AD-4、子AD-101〜AD-103、および外部動作の正本である確定OpenSpecをすべて守る二つの下位単位が、共有型・責務・状態・README/CLI再現契約で非互換になる反例は確認できなかった。追加・強化が必要なADの指摘はない。

これはReviewer Gate全体の判定でも、機能の実装完了・受入試験合格でもない。

## 上位指摘

なし。以下の攻撃案はいずれも、片方が既存の拘束を破るか、実装方法だけの差で接続結果が同じになるため、欠陥として採用しない。

## 適用した公式手順と対象

- `bmad-architecture/references/reviewer-gate.md` を読み、`resolve_customization.py --skill …/bmad-architecture --project-root …/work --key workflow` を実行して設定を解決した。
- 今回の委任範囲は、解決済み `workflow.finalize_reviewers` の次のlensだけである。
  > Attack the spine as an adversary: construct two units one level down that each obey every AD to the letter yet still build incompatibly — clashing shared-data shapes, two owners of one entity, conflicting state-mutation paths. Every pair you find is a hole to close with a new or tightened AD.
- 対象spine: `_bmad-output/initiative-r-feca686a/architecture-r-feca686a/architecture-r-feca686a.md`（117行）。
- 読取り専用の親: `_bmad-output/product/architecture-product/architecture-product.md`（117行）。
- 外部細則の正本: `openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md`（205行）。
- 現物照合: `wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`sources.py`、`formatters.py`。
- 既存の旧adversarialレビューと入力照合レビューも参照したが、現行のAD-103と確定仕様を再読し、下記の反例候補を個別に再判定した。

一般的な `bmad-review` adversarial lensの件数目標ではなく、依頼で指定された公式Reviewer Gateの設定文を採用する。拘束違反の案を、件数を満たすために「両者準拠の穴」とは数えない。

## 下位単位の切り分け

独立担当が持つ単位を、A: CLIの解析・合成、B: aggregatorの集計／絞り込み／上位選択、C: formatter、D: README編集、E: README例の検証と置いた。次の組合せで、各担当の局所試験が通っても接続が破綻する余地を探した。新規の公開APIや仕様外入力を勝手に追加して反例にしない。

## 反例攻撃

| ID | 二つの下位単位と衝突させた選択 | 全AD・正本への適合判定と結論 |
| --- | --- | --- |
| A01 | Aは `wordfreq.aggregator.filter_counts(counts, min_count)` を呼ぶ。Bは別名、別モジュール、必須第三引数で提供する。 | **不成立。** 子AD-101（46〜50行）が配置・名前・二引数・返却型を固定し、既存count_words/top_wordsの呼出し契約も維持する。Bが非準拠。 |
| A02 | Aは新Counterをtop_wordsへ渡す。Bはペアのlist、generator、独自結果型、あるいは語と件数を逆転した値を返す。 | **不成立。** 子AD-101の `Counter[str] -> Counter[str]` と「同じ語・件数」、親AD-2（49〜63行）の `list[tuple[str, int]]`／`(word, count)` が境界を固定する。Bが非準拠。 |
| A03 | Aは元Counterを後続の比較に保持する。Bは渡されたCounterからキーを削除するか、全件通過時だけ入力そのものを返す。 | **不成立。** 子AD-101が新しいCounterと入力非変更を例外なく要求する。親AD-2も集計・上位選択・整形の非破壊を要求する。全件通過は同一オブジェクト返却の免除ではない。 |
| A04 | Aは正規化・全件集計を終えた値を渡す。Bは再casefold、部分入力ごとの除外、閾値減算、`count > min_count` による選別を行う。 | **不成立。** 親AD-2が正規化と件数の所有を分離し、子AD-101と89行が全件集計後・以上・語と件数不変を要求する。仕様9〜21行も包含境界と既存正規化を固定する。 |
| A05 | Aはfilter後にtopを選ぶ。Bは入力Counter挿入順で同数を選ぶ。Cは独自順に再ソートする。 | **不成立。** 子AD-101は段順、件数降順／同数時語昇順、formatterの受領順維持を固定する。親AD-2も下流の再ソートを禁止する。Counter内部の挿入順差だけでは準拠top_wordsの結果に差が出ない。 |
| A06 | Aは明示引数だけを渡す。Bは直前呼出しの閾値・結果をモジュール変数に保存して次の呼出しに流用するか、CLIをimportして設定を読む。 | **不成立。** CLIへの逆依存は親AD-1違反。プロセス内キャッシュの存在だけを親の「プロセス横断状態禁止」と混同しないが、入力が変わっても直前値を流用して結果を変える実装は、子31行の純粋段とAD-101の引数に基づく包含境界に違反する。結果を変えない内部最適化だけなら接続非互換の反例ではない。 |
| A07 | Aは同一ArgumentParserの通常store／type=intを使う。別担当は独自正整数型、ASCII専用制限、二段解析、固定桁数制限を追加する。 | **不成立。** 子AD-102（52〜56行）が同一parser・type=int・事前走査禁止を固定する。仕様41〜95行の値欠落、ハイフン始まり、環境依存の変換上限、Unicode数字・空白・符号・アンダースコア・省略形も正本として拘束される。 |
| A08 | Aは最後の整数値で下限検査する。別担当は最初の値を採用し、`0 → 2` を途中で拒否し、または `abc → 2` の先の変換失敗を消す。 | **不成立。** 子AD-102が出現順変換、通常store、最後の値、解析後検査を固定する。仕様127〜143行が各ケースの成否を固定する。 |
| A09 | Aはparse完了→top下限→min_count下限→取得と進む。取得担当が先読みし、別CLI実装が下限検査を整数変換より先に行う。 | **不成立。** 親AD-3と子AD-102の所有・順序違反。仕様97〜125行が複数変換エラー、両下限不正、取得失敗との優先関係まで拘束する。 |
| A10 | Aは標準help actionで解析を停止する。別担当は全引数検査後にhelpを表示し、help後の変換失敗やhelp前の下限値をエラーにする。 | **不成立。** 子AD-102の標準action・単一解析と仕様171〜191行に反する。help説明の照合だけはANSI除去後に連続空白を正規化することも一致している。 |
| A11 | Aは空pairsも正常経路に渡す。Cはtextに改行を足す、JSONから末尾改行を落とす、全件除外を例外にする、または除外語を補充する。 | **不成立。** 子89行、AD-101、親AD-2/AD-3、および仕様145〜169行が、共通候補・補充禁止・空text・JSON `[]\n`・終了0を固定する。 |
| A12 | Aは整形完了後だけstdoutへ書く。取得担当は自分でexitし、B/Cは診断・途中結果を直接stdoutへ書く。 | **不成立。** 親AD-1/AD-3が取得以外のI/Oを禁じ、InputError伝達、CLIによる出力・終了、整形後の一括出力を要求する。子AD-102も終了1／2を維持する。 |
| A13 | DはREADMEを「Nより多い語」「上位選択後に適用」と説明し、AはCLIを包含境界・top前適用として実装する。Dが各必須英語句だけを別の意味で置く。 | **不成立。** 子AD-103（58〜62行）は説明・意味・必須句をCLIおよび正本へ束ねる。仕様193〜201行は語句の存在だけでなく同じUsage節での意味の伝達も要求する。文書の説明を別仕様にする自由はない。 |
| A14 | DはREADMEにラッパー、別のカレントディレクトリ、インストール済み別wordfreq向けの例を書く。Eは自作の等価コマンドだけを実行する。 | **不成立。** 子AD-103と仕様203〜205行が、ルート・リポジトリのwordfreq・`python3 -m wordfreq sample.txt --min-count 2 --top 5`・プロンプトなし単独行・README原文実行を固定する。追加実行依存も許可されない。 |
| A15 | Dは出力を実タブでなく `\t` の文字列、空白整列、末尾改行なしで記載する。Eは空白正規化してCLI結果と一致とする。 | **不成立。** 子AD-103と仕様205行が、フェンスを除いたREADME原文ブロックのUTF-8バイト比較、実タブ、末尾改行を固定する。help／説明文に認められた正規化を期待出力へ流用できない。 |
| A16 | Dはsample.txtの作成・削除をCLIに任せる。Eは既存sample.txtを上書きし、失敗時に残すか、既存ファイルを削除する。 | **不成立。** 子AD-103は前提確認・後始末を検証担当へ割り当て、既存ファイル非上書き・別作業コピー・自分で作成したファイルの成否不問削除・READMEへの明記を要求する。親AD-3と子91行はCLI入力を読取りのまま維持する。 |

## 両者が準拠する実装差の確認

禁止された選択だけでなく、自由な実装差が接続に漏れるかも確認した。

- BがCounterの辞書内包で新Counterを構築する場合と、新しい空Counterへ条件を満たすキーを追加する場合では、挿入順が違っても語・件数・新規性・非破壊を守り、準拠top_wordsが最終順序を確定する。A/Cとの非互換にはならない。
- Dが前提・後始末を英語の文章で説明する場合と、補助的な作業手順も併記する場合で、Eの試験コード配置や抽出方法は異なり得る。ただし、正本で固定された入力・単独コマンド原文・期待出力原文・バイト比較・後始末を守れば再現結果は同じである。抽出アルゴリズムやコードフェンスの言語タグを新ADで固定する理由はない。
- Eの検証用sample.txtの作成・削除は製品実行とは別の検証処理である。検証処理にI/Oがあることを親AD-1の製品変換段I/O禁止と混同しない。

## 穴と数えなかった範囲

- 検証前の値、非整数、負の件数、任意の異常Counterを直接内部APIへ渡す挙動は、CLI検証済み整数と集計済み頻度というAD-101の前提外。新しい防御的例外を要求しない。
- `filter_counts`、CLIオプション、README Usage節が現物にまだないことは、今回の設計対象が未実装である事実であって、契約が両立不能である証拠ではない。親AD-4の工程境界を維持する。
- 対応Python/OS、CI、環境版固定、性能限界の追加保証は親・子Deferredの範囲外。環境が違えば標準argparseの装飾等が変わることと、同一環境での仕様準拠単位間の非互換を区別した。
- 正本の全細則をspineへ複製しないこと自体は穴ではない。子31・62・110・112行が参照先と後続裁量の境界を指定している。

## 実施・検証の記録

- 対象・親・確定仕様の全文を読み、現行の段間APIと責務を上記5ファイルで静的照合した。
- 公式の機械検査を実行した。
  - コマンド: `uv run …/bmad-architecture/scripts/lint_spine.py --workspace _bmad-output/initiative-r-feca686a/architecture-r-feca686a`
  - 実結果: 終了コード0、`ok: true`、`total_findings: 0`、`findings: []`。
  - これは形式検査であり、反例不在や機能合格を自動証明するものではない。
- 製品コードの実行、機能試験、README例の実行は行っていない。本レビュー中に準拠実装を製品ファイルへ作成したわけではなく、表は契約に対する反例構成と棄却の記録である。
- 書込みはこのレビューのみ。既に作業木にあったspine、memlog、他レビュー等の変更は引き継いだ状態として扱い、変更していない。

## Findings

```json
[]
```
