# Reality review — 技術実在性・版・適合性とbrownfield照合

## Verdict

**PASS（設計の現実性について。実装・機能受入の合格ではない）**。

対象は `architecture-r-45d9515f.md`。指定された configured reviewer の問い「every committed decision web-researched or reality-checked」に限定して確認した。新規の依存・スタック・具体的な技術版の採択はない。AD-101〜AD-103、継承AD-1〜AD-4、Technology Baselineの決定について、公式資料または既存コード・パッケージ定義との対応を確認できる。是正を必須とする技術不存在・版の捏造・既存構成との矛盾は検出しなかった。

## 上位指摘・留意点

### R-1 — 参照資料の版と実行環境の版は引き続き分離する

- **位置:** spine「Technology Baseline」（91行）、「Deferred」（106行）。
- **確認事実:** 取得した公式argparse・組込み型ページの表題はPython 3.15.2。今回 `python3 --version` で確認したレビュー環境は **Python 3.14.9**。`pyproject.toml` はPython対応範囲も実行版も宣言していない。
- **評価:** spineは資料の表題を対応版・実行版・更新採択と明確に区別しており、現状は問題なし。資料の版を理由にPython 3.15.2への更新や対応保証を追加してはならない。argparseの新しい版には診断候補表示等の既定値変更の記載もあるが、本設計はそれらを新規採択しておらず、診断全文の版横断同一性も要求していない。
- **提案:** 後続の試験記録には実際のPython版を添え、今回の資料取得と環境保証を混同しない。現spineの修正は必須ではない。

### R-2 — 既存試験の合格は、新設するsort契約の実試験証拠ではない

- **位置:** spine AD-102（54行）、AD-103（60行）、Open Questions（112行）。
- **確認事実:** `wordfreq/__main__.py:11–16` に `--sort` はなく、`wordfreq/aggregator.py` に `order_words` はまだない。既存 `tests/test_cli.py` と `tests/test_aggregator.py` の実行結果は **25 passed in 0.88s**。これは現行の入力検証・頻度選択・形式・依存宣言等のbrownfield証拠であり、helpとの順序や新しい重複指定契約の実行合格ではない。
- **評価:** spineは未実装・未実試験であることを明示し、必要な後続試験も指定しているため、設計判定の阻害要因ではない。特にhelp／不正sortの左右順序と「先行不正値を後続有効値で救済しない」は、単なる最終Namespaceの確認では足りない。
- **提案:** 実装時はspecの両help順序・重複指定・欠落・空文字・不存在入力との優先順をsubprocessで確認する。今回の25件を新機能の受入合格として引用しない。

## 決定別の現実照合

| 決定 | 参照・現物根拠 | 判定 |
| --- | --- | --- |
| Pipes-and-filters、CLIのみ合成、段間相互importなし | 親spine AD-1、`wordfreq/__main__.py:5–8,19–32`、各段のimportと関数本体 | 既存構成を踏襲。新規フレームワーク不要 |
| AD-101: 頻度でtop選択してからword順、選択集合を保存 | `aggregator.py:11–13` が既に `(-count, word)` のsorted結果をslice。`__main__.py:29–30` の選択と整形の間が追加段の接続点 | 既存APIと責務を壊さず追加可能。order関数は設計対象であり既存実装と誤認しない |
| AD-101: 単語のUnicode辞書順、追加正規化・localeなし | 公式組込み型の文字列・シーケンス比較、`tokenizer.py:6,9–18` のUnicode語抽出とcasefold | Python標準の文字列比較と既存正規化に適合。外部照合ライブラリ不要 |
| AD-101: Counter／入力リスト非破壊、新規リストを返す | 既存 `top_words` はsorted使用、`tests/test_aggregator.py:17–23` がCounter非破壊を検査。新しいorder関数の契約はAD-103で単体試験に接続 | 既存データ所有権と整合。新規関数の非破壊試験は後続 |
| AD-102: choices、既定count、単一値store、省略名受付 | 公式argparseのaction／default／choices／allow_abbrev。既存 `build_parser` が同じargparseとformatのchoicesを使用 | 技術は実在し、現行CLIへの局所追加で成立 |
| AD-102: parseを先、top下限検証を次、入力取得を最後 | `__main__.py:20–25` の既存順序、公式argparseの引数エラー処理、specの引数検証要件 | 現行順序を継承。topの型変換不正との全面的な優先保証には拡張していない |
| AD-102: 全指定を検証し最後の有効指定を採用、helpと不正値の順序 | argparseのstore／choices／helpの処理モデルとspecの明示シナリオ | 選択技術との矛盾は見当たらない。ただし新しい組合せの実行検証は本レビューで完了していない（R-2） |
| AD-103: 同じ結果リストを両formatterへ渡し、再ソートしない | `__main__.py:29–31`、`formatters.py:5–13` | 既存の配列順・text順を保つ実装に適合 |
| AD-103: 文字列表現、JSONのword/count、ASCIIエスケープ、末尾改行、空結果を維持 | `formatters.py:5–13`、`tests/test_cli.py:48–60,137–142` | 既存表現と一致。追加のシリアライズ技術不要 |
| 継承AD-3: I/O・終了はCLI、取得失敗はInputErrorで返す | `sources.py:17–22`、`__main__.py:20–32` | 所有権の記述はbrownfieldと一致。「CLIのみ読取り所有」は取得実装そのものではなく起動・合成境界の所有として読む |
| 継承AD-4: 文書設計と実装・実試験を分離 | 親spine AD-4、対象spine 40・60・112行 | 未実装を偽っておらず適切 |
| ローカル単一プロセス、新たなDB・ネットワーク・永続設定なし | `wordfreq/` 全実装、`pyproject.toml` | 現行コードに該当基盤なし。追加不要という判断は機能の狭い範囲に適合 |
| 既存ビルドと開発依存を維持 | `pyproject.toml:1–14` | wordfreq 0.1.0、実行依存 `[]`、setuptools>=61、pytest未固定、packages=[wordfreq] と一致 |
| Python／OS／CI／版固定、性能・サービス化をDeferredに置く | `pyproject.toml` にrequires-pythonや厳密版指定なし、親spine Deferred、対象範囲 | 本機能で新規の環境採択をしない方針として整合。未定義を対応保証と解釈しない |

## 公式資料

レビューで以下を再取得して確認した。取得ページの表題はいずれもPython 3.15.2であり、採用版の根拠には使用していない。

- https://docs.python.org/3/library/argparse.html — ArgumentParser、allow_abbrev、action、default、choices、help、exiting methods。既存CLIと新しい選択肢追加の技術実在性・適合性の確認に使用。
- https://docs.python.org/3/library/stdtypes.html — 文字列とシーケンスの比較、文字列のcasefold等。取得結果は組込み型のページへ誘導された。文字列比較を既存正規化済み単語に適用する方針の確認に使用。

既存setuptools／pytestの最新リリース調査は行っていない。今回は新規導入・更新・特定版の採択を行わず、宣言の現物確認が判定に必要な根拠であるため。

## 実行証拠と限界

- `python3 --version` → `Python 3.14.9`。
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_cli.py tests/test_aggregator.py` → `25 passed in 0.88s`、終了0。
- 新しいsort登録をメモリ上で追加する補助 `python3 -c` プローブは実行ポリシーに拒否され、結果を得ていない。これを成功した検証として扱っていない。代替として公式資料・現物コードの照合と既存試験実行で評価した。
- 本レビューの成果物はこのレビュー文書のみ。spine・コード・pyproject・親文書は変更していない。
