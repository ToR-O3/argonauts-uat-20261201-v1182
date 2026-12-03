# Reviewer Gate — Adversarial

## 判定

**PASS（本lensの範囲）**。親AD-1〜AD-4、子AD-101/AD-102、確定差分仕様をすべて守りながら、独立した実装単位が接続不能または外部動作不一致になる具体的な組合せは見つからなかった。追加・強化を要求するADの指摘はない。これはReviewer Gate全体の合格、実装済み、または機能試験合格を意味しない。

## 適用した設定と根拠

- 公式 `bmad-architecture/references/reviewer-gate.md` と、`resolve_customization.py --key workflow` が解決した `finalize_reviewers` の設定lensを使用した。
- 対象lens: “Attack the spine as an adversary: construct two units one level down that each obey every AD to the letter yet still build incompatibly — clashing shared-data shapes, two owners of one entity, conflicting state-mutation paths. Every pair you find is a hole to close with a new or tightened AD.”
- 対象: `_bmad-output/initiative-r-feca686a/architecture-r-feca686a/architecture-r-feca686a.md` 全文。新規決定はAD-101/AD-102。
- binding: `_bmad-output/product/architecture-product/architecture-product.md` のAD-1〜AD-4と、`openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md` 全文。子spineだけを単独で読んだ場合の自由度を穴とは数えない。
- 現物照合: `wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`sources.py`、`formatters.py`、`tests/test_cli.py`、`tests/test_aggregator.py`。他のreviewの所見は入力にしていない。

本レビューは設定された独立実装間の非互換性lensに限定する。一般的なadversarialレビューの件数目標を満たすために、明示済みの禁止事項や範囲外入力を新しい欠陥として数えない。

## 上位指摘

なし。以下は指摘ではなく、反例候補を棄却した理由の記録である。

## 反例攻撃と棄却理由

| 観点 | 独立単位A / Bに選ばせた実装 | 判定と拘束根拠 |
| --- | --- | --- |
| API配置・呼出し | AのCLIは `aggregator.filter_counts(counts, min_count)` を呼ぶ。Bは別モジュール・別名または必須の第三引数で提供する。 | 不成立。AD-101（子45〜49行）がモジュール、関数名、引数、返却型を固定する。Bは準拠しない。既存のcount_words/top_words契約も維持すると明記済み。 |
| 共有データの形 | AはCounterをtop_wordsへ渡す。Bはペアのリスト、辞書を包む独自結果、または `(count, word)` を返す。 | 不成立。AD-101の `Counter[str] -> Counter[str]` と親AD-2（49〜63行）のペア型・意味に違反する。 |
| 件数と包含境界 | Aは閾値一致を残し実件数を維持する。Bは `>` を使う、閾値を減算する、または再集計する。 | 不成立。AD-101は「以上」「同じ語・件数」を要求する。確定仕様9〜21行も外部意味を固定する。 |
| Counterの所有・破壊 | Aの呼出し元は元Counterを保持する。Bは元Counterから除外キーを削除する、または全件通過時だけ元オブジェクトを返す。 | 不成立。AD-101の新しいCounter・非変更と親AD-2の非破壊に違反する。全件通過時の同一オブジェクト返却も許されない。 |
| 集計とフィルタの時点 | Aは全入力を集計する。Bはtokenizerや入力チャンクごとに閾値未満を捨て、残りを集計する。 | 不成立。AD-101の `count_words → filter_counts → top_words`、子82行の全件集計後、および親AD-2の意味の単一所有に違反する。 |
| 上位選択・順序 | Aはフィルタ後にtop_wordsを呼ぶ。Bは先に上位選択する、Counterの挿入順で同数を選ぶ、またはformatterで並べ直す。 | 不成立。AD-101が段順・件数降順・同数時語昇順を固定する。親AD-2も下流の再ソートを禁止する。Counter生成時の挿入順に差があっても、準拠top_wordsで解消される。 |
| 正規化の所有 | Aは既存tokenizerのcasefold済みキーを渡す。Bのfilter_countsは独自にlower/casefoldや語分割を追加する。 | 不成立。親AD-2の正規化所有、AD-101の語をそのまま返す制約、子82行と確定仕様19〜21行に違反する。 |
| stateと依存方向 | Aは呼出しごとの値を接続する。BはCLI設定をaggregatorからimportする、sourcesを呼ぶ、永続共有キャッシュへ結果を保存する。 | 不成立。親AD-1は相互import・変換段I/Oを禁止し、親AD-2はプロセス横断共有状態を禁止する。子AD-101も集計値とmin_countを明示的に渡す純粋な境界を固定する。 |
| 整数表記・省略形 | Aは既存ArgumentParserに `type=int` で追加する。BはASCII数字だけの独自正整数parser、固定桁上限、または別parserで処理する。 | 不成立。AD-102（51〜55行）は同一parser・通常store・int・省略形維持・事前走査禁止を指定する。確定仕様59〜79行も環境の変換制限とUnicode等を拘束する。 |
| 重複指定の状態更新 | Aは最後に解析された整数を使う。Bは最初の値を使う、各出現直後に下限検査する、または後の有効値で先の変換エラーを消す。 | 不成立。AD-102は通常store、出現順の整数変換、最後の値、解析終了後の下限検査を固定する。確定仕様111〜127行により `0 → 2` は成功、`abc → 2` は解析エラーとなる。 |
| 複数エラー・取得順 | Aはparse_args完了後にtop下限、min_count下限、取得と進む。Bは取得を先行する、min_count下限を先に返す、またはtop下限で後続の整数変換を隠す。 | 不成立。AD-102と親AD-3が順序を固定する。確定仕様81〜109行により変換エラーの出現順、両下限エラー時のtop優先、取得失敗との優先関係も決まる。 |
| helpの早期終了 | Aは標準help actionを使う。Bは全引数を事前検査する、helpを最後に処理する、またはparse後の下限検査をhelpより優先する。 | 不成立。AD-102の標準action・事前走査禁止と確定仕様155〜175行が拘束する。help前の変換エラーとhelp後の未解析引数は自由に入替えられない。 |
| 空結果・形式別処理 | Aは共通top_words結果をtext/JSONへ渡す。BはJSONだけ再フィルタする、除外語でtop件を補充する、空で異常終了する、または空textへ改行を追加する。 | 不成立。AD-101の整形順序維持、子82行、親AD-2/AD-3、確定仕様129〜153行が共通候補、補充禁止、空出力と成功終了を固定する。 |
| 失敗の所有・結果出力 | AはInputErrorをCLIで処理する。Bのsourcesは直接exitする、変換段が診断をstdoutへ出す、または整形前に部分結果を出す。 | 不成立。親AD-1/AD-3と子AD-102がI/O・終了の単一所有、入力例外の伝達、終了1/2、結果出力前の整形完了を固定する。 |

## 真の未定義と誤認しなかったもの

- `min_count < 1` を直接filter_countsへ渡したときの防御的例外や、不正なCounter値への対応は、AD-101がCLI検証済みの整数と集計済み頻度を前提にしているため、この接続の反例にはならない。CLI試験と単体試験で異なる前提を混ぜない。
- Counterの構築方法や内部の挿入順の違いだけでは、指定された返却型、保存する語・件数、非破壊性とtop_wordsの整列を守る限り、下流非互換を作れない。
- Python/OSサポート、実行環境の整数変換上限、性能上限、CI構成をここで新たに固定しないことは親・子のDeferredと整合する。同一実行環境での既存int規則を使う拘束とは別問題である。
- 現在の製品コードにfilter_countsや `--min-count` がないことは、本工程が設計契約の作成である以上、このspineの契約不備ではない。親AD-4を弱めず、後続実装と試験を必要とする。

## 検証範囲・制約

全文読解、現物の静的照合、および上記反例の契約追跡を実施した。補助的なメモリ内Counter比較・ArgumentParser挙動確認を試みたが、`python3 -B -c` は実行承認ポリシーに拒否された。代替手段で制限を迂回していないため、動的試験結果は存在せず、成功を主張しない。製品コード・既存試験・spine・親・確定仕様は変更していない。書込みはこのreviewのみ。

## Findings

```json
[]
```
