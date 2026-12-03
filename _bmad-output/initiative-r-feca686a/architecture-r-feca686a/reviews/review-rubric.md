# Reviewer Gate — Rubric Walker

## 判定

**PASS（文書契約として合格、修正を要する指摘なし）。** feature直下の実装単位が別々に作業しても一致すべきAPI、段順、所有責務、解析と実行の境界が固定されている。親決定の弱体化、要求の欠落、安全でないDeferredは認めない。これは新機能の実装済み・試験合格という判定ではない。

## 対象と根拠

- 対象: `../architecture-r-feca686a.md` 全文。
- 要求: `_bmad-output/initiative-r-feca686a/prd/prd-r-feca686a.md` 全文。
- 継承元: `_bmad-output/product/architecture-product/architecture-product.md` 全文。
- 外部契約: `openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md` 全文。
- 決定記録: 同spineフォルダの `.memlog.md`。
- 現物照合: `wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`sources.py`、`formatters.py`、`pyproject.toml`、`tests/test_cli.py`、`tests/test_aggregator.py`。
- 公式Reviewer Gateのgood-spine checklistに基づく独立レビュー。公式lint findings=0は委任元の実施済み情報であり、本レビューでは再実行していない。

## 主要な確認結果

1. **実装境界の発散を抑止する。** spine L45–55でCLIとaggregatorの関数名・引数順・返却型・前提・非破壊性・段順を固定している。新関数の所属、空結果、既存APIの維持も確定しており、CLI担当と集計担当が互換性のない接続を選べない。
2. **引数解析の細則を別実装へ逃がしていない。** AD-102は同じArgumentParserへの通常store引数追加、type=int、既定値、metavar、help action、parse_argsを指定する。独自パーサーと事前走査を禁じ、整数変換と下限検査を分離するため、重複指定、変換エラー、helpとの前後関係を別担当が独自解釈する余地を抑えている。
3. **親の責務分割を維持する。** AD-1〜AD-4を同じIDで継承し、合成はCLI、頻度と順序はaggregator、正規化はtokenizer、直列化はformatters、取得失敗の伝達はsourcesという所有が変わらない。親が現状値としていた境界の受入条件化は確定OpenSpecに帰属させており、親の承認・検証境界も保つ。
4. **Deferredは実装間契約を先送りしない。** 試験の構造・実装式だけを後続へ残し、API・段順・非破壊・解析優先順・外部期待値は拘束済み。配布・環境・運用は追加保証しないことと再検討条件を明記し、隠れたインフラ選定やサポート範囲を発生させていない。

## 全発散点の点検

| 実装単位間の境界 | 発散し得る選択 | 固定する契約・判定 |
| --- | --- | --- |
| CLI ↔ aggregator | 新関数の名称・配置・引数・型 | AD-101の `filter_counts(counts: Counter[str], min_count: int) -> Counter[str]`。問題なし。 |
| 集計 ↔ 絞り込み | 集計前除外、境界の不一致、件数変更 | 全件集計後、count >= min_count、語と件数を保持。問題なし。 |
| 絞り込み ↔ 呼出し元・上位選択 | 元Counter破壊、同一オブジェクト返却、除外順 | 新Counter、元値不変、count_words → filter_counts → top_words。問題なし。 |
| 上位選択 ↔ 整形 | 同数順、候補不足、形式別再ソート・再除外 | aggregatorが件数降順・語昇順、n件以内、両形式が同一結果を消費、formattersは順序維持。問題なし。 |
| CLI解析 ↔ CLI下限検査 | 独自整数規則、重複値の検査時点、複数エラー順 | 単一parse_args完了後にtop、min_countの順で下限検査。問題なし。 |
| CLI解析 ↔ help | 二重解析、必須filename検査や下限検査の先行 | 標準help actionを維持し事前走査を禁止。具体的期待値はOpenSpec。問題なし。 |
| CLI検査 ↔ sources | 入力取得を先行、失敗優先順位の逆転 | 親AD-3とAD-102で検査後の取得を固定。問題なし。 |
| sources ↔ CLI出力・終了 | 下位段のexit、診断混入、部分結果 | 親AD-3を継承。InputError処理、成功0・取得失敗1・引数不正2。問題なし。 |
| 実装 ↔ 試験 | 内部APIの裁量変更、外部仕様の一部だけ確認 | AD-101/102、SM対応表、Deferredで単体試験と差分仕様全シナリオ・既存回帰を要求。詳細試験構造の先送りは安全。 |

## Binds / Prevents / Rule の有効性

### AD-101

- BindsはFR-101/102とRULE-101/103、およびCLI接続・aggregator実装・単体試験を指し、拘束対象が明確。
- Preventsの集計前除外、上位選択後除外、形式別フィルタ、異なるAPI、可変共有状態に対して、Ruleが処理順、単一関数境界、新Counter、元値保持を指定している。
- 非破壊・別オブジェクト・包含境界は単体試験、接続順はコード確認、外部結果はCLI試験で確認できる。閾値と上位選択は出力だけでは順序違反を検出しにくい場合もあるが、規則自体は明確であり、後続試験の構造をここで決めないことは契約の欠陥ではない。

### AD-102

- BindsはFR-101〜103、RULE-101/102とCLI・ヘルプ・CLI試験を指す。
- Preventsの独自変換、二重解析、取得後の引数エラーに対し、既存build_parserの単一パーサー、type=int、通常store、標準help、解析後の下限検査と取得順が直接対応する。
- ヘルプ文言、エラー文言、終了値、既定値が具体的で、実装・試験双方から適合を判断できる。RULE-103の段順はAD-101が所有するため、AD-102で重複して再定義する必要はない。

## 要求網羅

| 要求・仕様領域 | 対応箇所 | 判定 |
| --- | --- | --- |
| FR-101 / RULE-101: 閾値の包含境界、既定1、従来互換 | AD-101、AD-102、Structural Seed | 網羅 |
| FR-102 / RULE-103: 絞り込み後にtop、top省略時も同順 | AD-101、既存top契約維持、親AD-2 | 網羅 |
| FR-103: helpで指定方法・既定値・包含境界 | AD-102のmetavarと確定説明文 | 網羅 |
| RULE-102: 1未満、終了2、分かる案内 | AD-102のparser.errorと既存topとの検査順 | 網羅 |
| OpenSpec: 非整数・欠落・変換上限、数値表記、省略形 | type=int、既存ArgumentParser、独自解析禁止、Deferredの仕様参照 | 網羅 |
| OpenSpec: 重複指定、複数変換エラー、help優先順 | 単一parse_args、通常store、標準help、検査順 | 網羅 |
| OpenSpec: 読取り失敗、候補不足、同数順、text/JSON、空結果 | 親AD-2/3、AD-101/102、Structural Seed | 網羅 |
| SM-101/102: 新規試験と既存回帰 | Capability → Architecture Map、Deferred | 後続の実施責務として網羅。現時点の合格とは記載していない。 |
| Non-goals / Change boundary | 既存抽出・正規化・集計・表現維持、環境非拡張、AD-4継承 | 網羅 |

## コード整合と技術の確認

- `__main__.py` L11–31は既にbuild_parser、type=intのtop、解析後のtop下限検査、InputError処理、整形完了後のstdout書込みを所有する。AD-102はこの構成の拡張であり、別の実行モデルを持ち込まない。
- `aggregator.py` L6–13のcount_wordsとtop_wordsの既存シグネチャ、Counter集計、非破壊ソートにAD-101は整合する。現状filter_countsが存在せずCLIもmin-count未対応なのは予定された追加分であり、brownfieldの現状を誤記したものではない。
- tokenizerのcasefold、sourcesのUTF-8取得とInputError、formattersの順序保持と空結果はspineおよび継承内容と一致する。
- `pyproject.toml` の0.1.0、実行依存なし、setuptools>=61、開発pytest未固定の記載は現物に一致する。新規技術・新バージョンの採択はないため、新規採用版の最新性判定を必要としない。
- 独立に公式Web検索で https://docs.python.org/3/library/argparse.html のtype変換・例外処理・一意省略形、および https://docs.python.org/3/library/collections.html のCounterの用途を確認した。argparse検索結果の表示版3.15.2をプロジェクトの実行版や保証版と混同していない。

## 運用・環境とDeferredの安全性

- ローカル単一プロセス、メモリ内処理、入力読取りのみ、stdout/stderr分離をStructural Seedが明示する。
- DB・外部API・認証・常駐・プロバイダー・環境別設定を追加しないため、今回の下位単位が配備やインフラを別々に選ぶ余地はない。
- Python/OSサポート、CI、配布先、厳密な依存固定、監視・性能上限・保持義務は親Deferredを継承し、リリース環境・大規模入力の要求化を再検討条件としている。この小規模な純粋変換追加で、未決事項を隠した保証にはなっていない。
- ストリーミング、追加絞り込み、GUI/Web、追加入出力は対象外。docs入口の採用も工程外として明記され、実装間契約をDeferredへ追い出していない。

## 検証の制約・処置

- 補助確認として既存build_parserにメモリ上だけで予定引数を追加する解析プローブを試みたが、実行ポリシーが `python3 -c` を拒否したため未実行。設定変更や別経路での迂回は行っていない。
- したがって本判定は文書・コード・既存試験の読解と公式資料照合に基づく。新機能試験や実行環境ごとのargparse挙動の合格は主張しない。実試験はspine自身が定める後続責務であり、今回の文書ゲートを止める欠陥とはしない。
- autofix / discussが必要な指摘はない。spine、コード、親文書、設定への変更は行わず、このレビューだけを作成した。
