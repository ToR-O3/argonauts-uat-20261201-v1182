# 割合表示更新 — Reviewer Gate / configured adversarial lens

## 判定

**PASS（本lensの範囲）：全ADを文字通り満たす下位2 unitが、今回の割合表示接続で非互換になる有効な反例は見つからなかった。実在する契約の穴として報告する所見はない。**

これは製品受入、機能試験合格、OQ-4の採択、OQ-5の人間受容、Reviewer Gate全体の合格を意味しない。spineは編集していない。

## 適用した公式手順と範囲

- `bmad-architecture` の `references/reviewer-gate.md` を読み、公式resolverで当該skillの `workflow.finalize_reviewers` を解決した。
- 本レビューはそのconfigured lensのうち、次のplain-text指示を担当する独立レビューである：
  > Attack the spine as an adversary: construct two units one level down that each obey every AD to the letter yet still build incompatibly — clashing shared-data shapes, two owners of one entity, conflicting state-mutation paths. Every pair you find is a hole to close with a new or tightened AD.
- 対象はinitiative高度の `_bmad-output/product/architecture-product/architecture-product.md`。下位unitは、割合featureと既存の短語・FILE除外・最小頻度feature、またはそれらのCLI側とformatter側の担当境界として構成した。
- 既存AD-1〜AD-8を無視してAD-9だけに従う実装や、参照された詳細契約に反する実装は、全AD準拠の反例に数えない。
- `bmad-review` の共通adversarial説明も確認したが、本件は上記のconfigured lensを実施する依頼であり、件数を埋めるために非問題を所見へ昇格しない。
- rubric、reality-check、全体lintの代行、spine修正、受容記録の更新は担当範囲外。

## 読み取った根拠

- 親spine：AD-1〜AD-9、段間表、Deferred、Open Questions。
- 参照feature spine：`_bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md`、AD-101〜AD-103。
- 公開仕様：`openspec/specs/word-frequency-percentage/spec.md`。
- 現行コード：`wordfreq/__main__.py`、`aggregator.py`、`formatters.py`、`sources.py`、`tokenizer.py`。
- 関連テストの定義：`tests/test_formatters.py:10-96`、`tests/test_cli.py:536-685,715-779`。これらは読解した定義であり、本レビューの試験実行結果ではない。

## 反例構築と棄却理由

下表は修正所見ではない。各行で2つの独立実装が衝突する候補を作り、その両方が全ADを守れるかを検査した結果を示す。

| 接続面 | unit A / unit Bとして試した非互換 | 全AD準拠にならない理由・根拠 |
| --- | --- | --- |
| 分母取得の時点 | 頻度選別unitがmin-count後のCounterを渡す／割合unitが全Counterとして合計する | 親AD-9（147行）がCLIによる一度の計数とmin-count/top前のN取得を指定。AD-8（137行）が元Counter非破壊・新Counterを指定する。後段Counterで代替する側が違反する。現行CLI156〜160行も同じ接続。 |
| 分母の母集団 | 短語unitが短語除外前を分母に含める／割合unitが除外後の件数を表示する | AD-7（125行）の接続とAD-9（147行）の「短語・FILE除外後の全出現回数」が一意に固定する。短語除外前の分母を使う側は準拠でない。 |
| FILE除外との責任重複 | 除外unitがformatter段で語だけ消す／割合unitは消す前のCounterでNを作る | AD-6（119行）が計数前の完全一致除外をaggregatorへ所有させ、AD-9がその全Counterを分母にする。formatter除外はAD-1/AD-2にも反する。 |
| データ形状と呼出し | CLI unitが3要素tupleまたは位置引数Nを送る／formatter unitが2要素tupleとkeyword-only totalを受ける | AD-2（91〜93行）とAD-9（147行）が `list[tuple[str,int]]` とkeyword-only `total: int | None = None` を明記。拡張tupleや位置引数を送る側が違反する。 |
| 有効状態の表現 | CLI unitが無指定を0で表す／formatter unitが整数を割合有効として扱う | AD-9が指定時だけ `total=N`、無指定は既存1引数呼出しとする。参照feature AD-101もNoneを無効、整数を有効としている。0を無効に流用するCLIは非準拠。 |
| 空表示と正の分母 | min-count unitが全表示候補を落とす／formatter unitが空pairsなら必ずN=0を要求する | 親AD-9（149行）は空pairsと正のNを明示的に許可し、helperを呼ばず従来の空結果とする。入力 `apple apple banana`、min-count 3で生じる空表示を拒否する側が違反する。`tests/test_cli.py:715-751` と `tests/test_formatters.py:81-96` に対応定義がある。 |
| 数値単位と丸め所有 | text unitは百分率、JSON unitは0〜1の比率／各自でroundを適用する | AD-9（149行）がformatters内の共通純粋helper、整数式、qの単位、JSONのq/100と0〜100を明記。別丸め・別単位の側が違反する。参照AD-102と公開仕様も同じ。 |
| 共有データの更新 | 選別unitが元Counterを書き換える／CLI unitが後でそのCounterをNへ利用する | AD-2（80行）とAD-8がCounter・リスト非破壊を拘束し、AD-9は選別前にNを得る。破壊更新する側は準拠でない。現行filter_countsは新Counterを返す。 |
| 形式別の選択と順序 | JSON unitが語順で再ソート／text unitがaggregator順を保つ | AD-2が下流再ソートを禁止し、AD-9が語・件数・順序を変えない。公開仕様の形式契約でも同じ。親表の現状説明だけに依存せず禁止が成立する。 |
| parserの接続 | 割合unitが全体allow_abbrev=Falseを採用／既存unitが一意省略を使う | AD-9（151行）が全体無効化と別parserを禁止し、既存省略規則の維持を要求する。AD-7/AD-8のparser境界も継承する。非互換な全体設定は準拠でない。 |
| 版分岐と取得順 | 割合unitが入力取得や割合引数検証を版選択より先に行う／版unitが先行終端を期待する | AD-3/AD-5の版境界とAD-9（151行）の先行終端維持に反する。現行CLI118〜134行は版選択を通常parserより先に置く。 |
| 失敗の所有と出力 | formatter unitが直接stdoutへ部分出力／CLI unitが整形後に書く | AD-1/AD-3が下位段のI/O・終了を禁止し、CLI単独の整形後出力を指定。AD-9も純粋投影とする。直接出力する側は全AD準拠でない。 |

いずれも「同じ規則に従う2 unit」ではなく「片方が明示規則を破る2 unit」にしかならなかったため、修正所見としては採用しない。

## 参照文書の差異を穴としなかった理由

- 下位feature spineに残る旧changeパスと新設予定表現は、親AD-9（153行）が設計時記録として扱い、現行公開仕様と保存版を指定している。旧パスを現行接続の正本として別実装することは、親契約に準拠しない。
- 下位AD-102の空pairs記述は、親AD-9が正のNを含む空pairsを明示しており、現行formatterと関連テスト定義も一致する。これを「空pairsなら常にN=0」と制限する新ADは不要で、むしろ正しい空表示を壊す。
- 公開割合specは既存抽出・集計とtop前分母を述べるが、親AD-9は既存の短語・FILE除外・min-countとの横断接続をより具体的に固定している。公開specに全組合せscenarioがないことだけでは、全AD準拠の非互換は構成できない。
- 下位Open Questionsの設計当時の「未決なし」を、現在の人間受容完了の証拠として扱わない。親spineのOQ-4/OQ-5と248〜256行は現時点の保留と記録不整合を明示している。

## 保持すべき未決・非保証

- **OQ-4：未決のまま。** 任意指定・未指定互換の採択を本レビューは判断しない。AD-7の条件付き契約を維持する。これ自体は既に明示された要求判断待ちであり、新たな隠れた接続の穴とはしない。
- **OQ-5：人間受容は未決のまま。** Phase09の7件について、保存された合格表示、manual-only指示、動作試験報告から受容を推定しない。分母と2桁の回答は再決定しない。
- 旧Phase04〜07の保存未受容記録を本依頼の停止理由に追加しない。新たな環境・配布保証、現在freshな検証、機能完了も宣言しない。

## 実行・変更の記録

- 公式customization resolverは正常終了し、configured adversarial指示を確認した。
- 補助的なメモリ内Pythonプローブを試みたが、`python3 -c` が実行ポリシーで拒否されたため未実行。プローブの成功や生成結果は根拠に含めない。設定変更や迂回用コードの追加はしていない。
- 今回の結論は文書と実装・関連テスト定義の静的な照合に基づく。機能試験を実行したとは主張しない。
- 書き込んだのは本レビューのみ。親・下位spine、公開spec、コード、受容記録は変更していない。

## 機械可読所見

```json
[]
```
