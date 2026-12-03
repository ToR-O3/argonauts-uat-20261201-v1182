# Reviewer Gate — configured lens1 / 更新後の現実照合

## Verdict

**PASS（設計文書の現実照合）**。対象spineの全決定を現物・親契約・承認済みspec・公式資料に照合した。修正を要求する所見なし。機能実装・機能試験の合格判定ではない。

対象: `_bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md`

依頼で指定されたlens1（Web調査または現物照合、技術版・適合性、現状と計画の区別）のみを実施。新規技術・依存・対応版の選定やコード変更は行っていない。

## 決定と根拠の照合

| 対象 | 照合根拠 | 判定 |
| --- | --- | --- |
| Design Paradigm、親AD-1〜AD-4の継承、依存図 | 親spineのAD-1〜AD-4、`wordfreq/__main__.py:5-8,19-32`、各下位モジュールのimportと関数本体。CLIが段を合成し、下位段の相互依存はない。sourcesが読取り、CLIが診断・終了を所有する。 | 整合。既存pipes-and-filtersへ並べ替え段を加える計画として記載。 |
| AD-101: 上位選択後の純粋な並べ替え | `aggregator.py:11-13` は件数降順・同数時単語昇順で非破壊の上位選択。`tokenizer.py:6-18` は既存の語抽出・casefold。specの「正規化済みの単語の辞書順」「上位選択の後でのみ並べ替える」と一致。公式組込み型・比較仕様はUnicodeコードポイントによる文字列比較を裏付ける。 | 整合。`order_words` は現物にはなく、「設ける」とする新規設計。既存APIや正規化を変更したとの主張はない。 |
| AD-102: argparseと検証・失敗順序 | `__main__.py:11-28` の既存parser、parse後のtop下限検証、検証後の入力取得とInputError処理。公式argparse資料の単一値store、choices、既定値、help、長いオプション名の省略受付と適合。重複・help・型/choices違反の詳細な順序と文言はspecの明示契約に対応する。 | 整合。新しいsort登録は計画であり、現在のCLIに存在するとは記載していない。詳細挙動の実行合格も主張していない。 |
| AD-103: 両形式の順序・表現維持 | `formatters.py:5-13` は受け取った順序のままtextまたはword/count配列を整形。`ensure_ascii=True`、末尾改行、空text/JSONの説明は現物と一致。`tests/test_cli.py` と `tests/test_aggregator.py` は既存の選択・出力・非破壊契約の根拠として読解した。 | 整合。sortの試験追加と既存試験維持は後続実装の義務。既存試験がsortを検証済みとはしていない。 |
| AD-103: help・README・試験条件 | README現物は見出し・空行・説明文のみで「使い方」は未設置。specは本文保持・使い方新設・両コマンド例・実行期待値を規定。NO_COLOR/FORCE_COLORとUTF-8 stdoutの条件もspecに明記される。 | 整合。README更新・例の実行は計画であり、実施済みではない。試験条件を新しい実行機能と混同していない。 |
| Structural Seed、ローカル実行・新インフラなし | `sources.py:17-22` のUTF-8読取り、`__main__.py:19-32` の単一実行経路、他の各段の純粋変換。現物にDB・サービス・認証・永続設定の導入はない。 | 整合。追加するorder段を含む図は目標構造として解釈できる。 |
| Technology Baseline | `pyproject.toml:1-14` はwordfreq 0.1.0、`dependencies = []`、`setuptools>=61`、devのpytest未固定。`requires-python` による対応版宣言はない。公式argparse・組込み型ページをレビューでも取得。 | 整合。Webページ版と採用版・実行版・対応版を明確に区別。新しい版固定・サポート保証はない。 |
| Capability Map、Deferred、Open Questions | FR-101〜FR-105の対応はspecと上記ADへ追跡可能。親の環境・運用Deferredを継承し、README更新と今回の試験再現条件は今回の実装義務から除外していない。 | 整合。詳細配置・未検証内部modeの扱い・新形式等の対象外範囲が明示されている。 |

## 公式資料と技術版の扱い

- https://docs.python.org/3/library/argparse.html — 既存標準ライブラリを継続する設計との適合性を確認。取得結果の見出しは Python 3.15.2 documentation だったが、これは参照先の表示であり、プロジェクトがその版へ移行・対応したという根拠にはしていない。
- https://docs.python.org/3/library/stdtypes.html — 文字列がUnicodeコードポイント列であること、casefold等の既存処理との整合を確認。
- 補助照合: https://docs.python.org/3.12/reference/expressions.html の公式検索結果には、文字列を数値Unicodeコードポイントで辞書式比較する旨が明記されている。このURLの版も対応版の採択には使用していない。

spineの「公式ページを取得した」という記載はレビュー時の再取得でも確認できた。取得時の最新ページ表示を根拠に新規技術・依存・Pythonサポート範囲を追加する必要はない。

## 検証の境界・制約

- 本レビューは文書、コード、既存試験の読解と公式資料照合による。`--sort`、`order_words`、README使い方節は未実装であり、これを欠陥とは判定しない。spine末尾の未実装・未実試験の宣言と一致する。
- argparseの詳細挙動について、メモリ内で提案登録を追加する補助プローブを試みたが、`python3 -c` が実行ポリシーに拒否されたため実行結果は得ていない。実測済みとは扱わず、AD-103の後続subprocess試験を代替しない。
- 対応Python/OSやCIの保証は本レビュー対象外。AD-102の厳密な順序・文言は、実装時のプロジェクト実行環境でspecどおりに検証する必要があるが、spine自身がその義務と再現条件を既に記録しており、設計の修正要求には当たらない。

## 所見

修正要求なし。技術版の創作、未照合の新規採用、既存コードと計画の取り違え、文書検査を機能試験合格とする記述は認められなかった。
