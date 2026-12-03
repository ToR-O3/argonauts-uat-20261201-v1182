# 入力照合レビュー — 更新後Architecture Spine

## Verdict

**PASS（入力照合）**。指定されたspec・親spine・現物コード・README・pyproject・testsとの間に、設計を差し戻す脱落・矛盾は見つからなかった。これは文書と現物の静的照合の判定であり、機能実装・受入試験の合格ではない。

対象は `_bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md` 全体。確認観点は要求の取り込み、既存APIと責務境界の維持、既存動作と追加予定動作の区別である。機能実装とコード変更は実施していない。

## 照合結果

| 入力・根拠 | Spineの対応箇所 | 結果 |
| --- | --- | --- |
| spec:19–27 省略/count互換 | AD-101:49、AD-102:55、AD-103:61 | `count`既定、既存の件数降順・同件数単語昇順、未指定時の出力互換を維持する。 |
| spec:29–45 Unicode辞書順と正規化維持 | AD-101:49、AD-103:61、Deferred:107 | 正規化済み語のコードポイント辞書順、locale・自然順・追加Unicode正規化なし。具体的な合成形・分解形の期待値はspecに委譲しており、再判断しない。 |
| spec:47–71 top選択と境界 | AD-101:49、AD-102:55、AD-103:61、Structural Seed:81–84 | 頻度による選択後だけ並べ替え、既定10・同数境界・過大top・非正topの維持と検証を含む。 |
| spec:73–85 両形式・空結果 | AD-103:61 | 共通の結果リストを既存formatterへ渡す。text/JSON表現、ASCIIエスケープ、末尾改行、空結果、新規フィールド禁止を保持する。 |
| spec:87–111 引数検証・優先順 | AD-102:55 | 完全一致choices、値欠落、stderr断片、stdout空、終了2、入力読込み前、型/choicesは先行違反、top下限はparse後という区別が一致する。 |
| spec:113–121 入力失敗 | AD-102:55、AD-103:61 | 有効値・省略時ともInputErrorのstderr・終了1・stdout空を維持。不存在・不正UTF-8の具体例はspecへ接続する。 |
| spec:123–139 反復指定・省略名 | AD-102:55 | storeの各指定検証、全有効時は最後、後続有効値で先行不正値を救済しない。オプション名の省略受付と値省略拒否を区別する。 |
| spec:141–161 help内容と終了順序 | AD-102:55、AD-103:61 | 値・既定・両順序・上位選択後の説明を指定。help先行、値不正先行、`--sort --help`の値欠落を区別する。 |
| spec:9–17 検証環境 | AD-103:61、Deferred:108 | `NO_COLOR=1`、`FORCE_COLOR`未設定、非ASCII textのUTF-8 stdoutを試験条件として取り込み、機能追加や環境保証とは扱わない。 |
| spec:163–175 README | AD-103:61、Deferred:110 | 元の見出し・説明文・空行保持、後置の「使い方」、両コマンド、並べ替えの意味と実行期待値を取り込み、文書採用Deferredに送っていない。 |
| 親AD-1:35–47 | Inherited Invariants:38、AD-101、依存図:65–71 | CLIのみが合成し、各段の相互importを増やさず、aggregatorに純粋な順序段を置く。 |
| 親AD-2:49–63 | Inherited Invariants:39、AD-101、AD-103 | `(word, count)`リストを維持し、意味の所有・非破壊・formatterの順序保持を継承する。 |
| 親AD-3:65–69 | Inherited Invariants:40、AD-102 | 引数検証・取得・出力・終了をCLIに集約する。 |
| 親AD-4:71–75 | Inherited Invariants:41、Open Questions:114 | 今回は文書工程と明記し、設計検査を実装済み・実試験済みと誤認させない。 |

## 現物との整合

- **既存APIと接続位置:** `wordfreq/aggregator.py:6–13` は `count_words(tokens)` と `top_words(counts, n)` を持ち、後者は `(-count, word)` による非破壊ソート後にスライスする。`wordfreq/__main__.py:29–30` のtop選択と整形の間へ `order_words` を追加する設計は、この既存APIを変更せず成立する。countモードが入力順を維持する設計も、入力が必ず既存top結果であるため矛盾しない。
- **引数と失敗境界:** `wordfreq/__main__.py:11–28` は標準argparse、top既定10、format既定text、parse後のtop下限検査、InputErrorの終了1を持つ。AD-102はこの構造を維持した追加設計であり、CLIから下位段への検証移動を要求していない。
- **正規化:** `wordfreq/tokenizer.py:6–18` はUnicodeの `\w+` とcasefoldで、NFC変換はない。specの数字・アンダースコア・非ASCII・分解形の扱いと、既存tokenizerを変更しない設計は一致する。
- **直列化:** `wordfreq/formatters.py:5–13` は受け取った順序でtextとJSONを作り、JSONは `ensure_ascii=True` と末尾改行を持つ。ソートをaggregatorに置きformatterを変更しない設計と整合する。
- **入力:** `wordfreq/sources.py:17–22` はUTF-8読込み、OSError/UnicodeDecodeErrorをInputErrorに包む。新しいsort指定でも既存処理を維持する方針と一致する。`wordfreq/__init__.py` に今回変更を要するAPI公開処理はない。
- **README:** 現物 `README.md:1–3` は `# argonauts-uat public`、空行、`Argonauts v1.10 acceptance test repository.` のみ。既存本文を残して使い方を後置する要求は適用可能。v1.10をwordfreqのパッケージ版と混同していない。
- **依存・版:** `pyproject.toml:1–14` はwordfreq 0.1.0、実行依存なし、setuptools>=61、開発用pytest未固定、packages指定あり。Spine:92の記述と一致し、Python対応版や新規依存の創作はない。
- **既存試験:** `tests/test_cli.py:22–196` は既定順・10件制限・top境界・JSON・入力失敗・空結果・入力非破壊・パッケージ構成等を検査する。`tests/test_aggregator.py:7–42` は既存API、同数順、Counter非破壊、空・過大件数・大整数を検査する。これらを維持し、新sortの単体試験とsubprocess試験を後続で追加するAD-103の方針に矛盾しない。

## 重要所見

差し戻し所見なし。`--sort`、`order_words`、README使い方、新機能の試験が現物にまだ存在しないことは、今回の設計対象と現状の正当な差分であり、脱落として扱わない。内部未検証modeの挙動はDeferred:107で公開CLI契約外と明示されており、CLIのchoices検証と接続条件により今回の要求経路は閉じている。

## 検証範囲と制約

指定入力は全文を読み、要求・分岐・データ境界を静的に照合した。追加のargparse/Unicode実行プローブを試みたが、実行ポリシーが `python3 -c` を拒否したため実行結果は得ていない。機能試験・既存pytestの実行合格、外部公式ページ取得履歴の真正性は本レビューでは確認していない。Spineの公式ページ取得済み記述は、コード・依存の現状確認や対応版保証の根拠として採用していない。

変更対象はこのレビュー文書のみ。既存のspine・親spine・spec・コード・README・pyproject・testsには手を加えていない。
