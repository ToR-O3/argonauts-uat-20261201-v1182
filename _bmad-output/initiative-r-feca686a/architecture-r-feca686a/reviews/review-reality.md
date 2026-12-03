# Reviewer Gate — Reality Check

## 判定

**PASS（設計文書の本lensについて）**。対象は `architecture-r-feca686a.md`。lensは「every committed decision web-researched or reality-checked rather than training assertions」。独立に現物・親契約・確定差分仕様・公式資料を照合し、未検証の現行性断言、存在しない既存APIへの依存、型・接続の不適合は見つからなかった。新機能の実装済み判定、機能試験合格、全環境での互換性保証ではない。

## 上位指摘

**該当なし。** 次の事項は既存事実と将来契約が区別されており、不適合には当たらない。

- `filter_counts` と `--min-count` は現物にまだ存在しないが、AD-101・AD-102は追加する契約として明記している。実装済みとは主張していない。
- 公式ページの表示版3.15.2は採用版でもサポート保証でもないと本文88行で明示されている。「最新」「推奨版」「更新が必要」といった根拠のない主張はない。
- 整数変換上限やhelp・重複指定の詳細は確定差分仕様を正本とし、実環境での後続試験を明記している。静的照合だけで実行保証へ昇格させていない。

## 独立照合の記録

| 決定・記述 | 確認した根拠 | 結果 |
| --- | --- | --- |
| 親AD-1〜AD-4の継承（本文36〜41行） | 親 `architecture-product.md` 35〜75行、各モジュールのimportとI/O・終了処理 | CLIのみが接続し、下位段同士のimportはない。取得・集計・整形の責務と終了所有は一致。 |
| 既存API・型（AD-101） | `wordfreq/aggregator.py` 2〜13行、`tokenizer.py` 14〜18行、`formatters.py` 5〜13行 | `count_words(tokens: Iterable[str]) -> Counter[str]`、`top_words(counts: Counter[str], n: int) -> list[tuple[str, int]]` が実在。新フィルタの入出力型は両者の間に接続できる。 |
| 頻度降順・同数時語昇順・非破壊（AD-101） | `aggregator.py` 13行、`tests/test_aggregator.py` 17〜42行 | `sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]` と一致。単体試験にも順序・元値保持・空・候補不足・巨大整数の検査が存在する。試験実行結果を意味しない。 |
| 全件集計後の絞り込み、新Counter、閾値以上を包含（AD-101） | 差分仕様11〜35行、129〜153行、親AD-2 | `count_words → filter_counts → top_words` は既存段を保ち、仕様の包含境界・既定値1・絞り込み後選択に適合する設計。新Counterの契約は親の非破壊原則と整合する。 |
| 同じArgumentParserへの通常store追加（AD-102） | `wordfreq/__main__.py` 11〜23行、差分仕様37〜127行・155〜175行、公式argparse | 既存は `ArgumentParser(prog="wordfreq")`、`--top` は `type=int`、一度だけ `parse_args`。独自変換・事前走査を加えず既存解析へ委譲する契約であり、実在APIを使用する。 |
| 解析後のtop下限→min_count下限→取得（AD-102） | `__main__.py` 19〜28行、差分仕様81〜109行 | 現行のtop検査→取得を保持する位置に新検査を挿入する。`parser.error`、`InputError`、終了1/2は現物の構造と整合する。 |
| 正規化・UTF-8・出力・空結果（本文73〜84行） | `sources.py` 17〜22行、`tokenizer.py` 6〜18行、`formatters.py` 5〜13行、`__main__.py` 24〜32行、`tests/test_cli.py` 22〜149行 | UTF-8読取、Unicodeの語抽出とcasefold、結果順維持、text空文字列、JSON `[]`＋改行、診断と結果の別ストリームを現物から確認した。 |
| スタック・依存・版（本文88行） | `pyproject.toml` 1〜14行 | wordfreq 0.1.0、実行依存なし、ビルドsetuptools>=61、dev pytest未固定は完全一致。Python対応範囲や具体版を新設していない。 |
| ローカルCLI・メモリ内、新インフラなし（本文84行、Deferred） | `wordfreq/*.py`、`pyproject.toml`、親Structural Seed・Deferred | DB・外部API・認証・常駐プロセスへの依存追加はない。配布・性能・対応環境を今回保証しない判断は親契約と一致。 |

## 公式資料の独立確認

レビュー時に以下の公式ページを再取得できた。

- https://docs.python.org/3/library/argparse.html — `ArgumentParser`、`add_argument`、`parse_args`、自動help・引数エラー案内の存在と用途を確認。ページには版ごとの変更説明があり、可変の `/3/` URLを実行環境の版指定や挙動保証として扱っていない。
- https://docs.python.org/3/library/collections.html — `Counter` がハッシュ可能な要素を数えるdictサブクラスであることを確認。現物も `from collections import Counter` と `Counter(tokens)` を使用している。

公式資料を「全ての細部の実行検証済み」の根拠にはしていない。setuptoolsとpytestは新規採用・版更新ではなく、既存設定の直接照合を根拠とした。

## 検証範囲と制約

- BMadのカスタマイズ解決は成功した。追加の独自lens設定はなく、依頼されたReality Checkだけを実施した。
- 現物、既存試験の内容、親spine、確定差分仕様は静的に独立照合した。
- ファイル変更を避けるインメモリのparser挙動確認を試みたが、`python3 -B -c` の実行は承認ポリシーに拒否された。回避は行っていない。したがってparserプローブ・機能試験・既存回帰試験の実行成功は主張しない。本文88・102・108行が区別している後続実行検証は未完了のままである。
- 完了確認用の補助skill読込も工程ポリシーに拒否されたため適用していない。本レビュー以外の製品コード・試験・設定・設計本文は変更していない。

## Findings

```json
[]
```
