# Reality review — wordfreq 除外単語ファイル

## 判定

**PASS（技術判断を妨げる根拠未確認の断言なし）**。

本レビューはfinalizeのreality確認に限定する。対象は `architecture-r-f410a419.md`、そのsourcesに列挙されたPRD・親spine・外部仕様・実コード・パッケージ定義・既存試験。文書本体は変更していない。新規フレームワーク・ライブラリ・starterの採用がないため、最新リリース調査やgreenfield starterの既定値照合は非該当。既存の構成・挙動は現物と実試験を根拠とした。

## 指摘

### R-1 — 過去のWeb取得を行ったという作業履歴は独立確認できない（技術判断の阻害なし）

- **場所:** 対象spine:110、Technology Baseline。
- **記述:** 「Python公式docsへのWeb取得は行ったが抽出に対象API本文が含まれず」。
- **根拠の不足:** sourcesには取得URL・取得結果・ログへの参照がなく、今回の入力だけでは当該取得の実施と抽出内容を再確認できない。公式API本文を確認済みである証拠としては扱えない。
- **影響:** 技術選定への影響はない。同じ段落がこの取得を最新性・新バージョン採用の根拠に使わないと明示し、版や互換性を創作していないため。
- **対応案:** 監査可能な作業履歴を残す必要がある場合のみ、既存の取得ログまたはURLと失敗記録への参照を添える。本レビューでは文書を変更しない。

## 決定別の現実照合

| 決定・記述 | 照合先 | 結果 |
| --- | --- | --- |
| Design Paradigm / AD-101: CLI合成と4葉の独立 | `wordfreq/__main__.py:5–8,24–31`、各葉のimportと関数本文 | 一致。CLIがsources/tokenizer/aggregator/formattersを結び、葉間importも葉からCLIへの依存もない。追加の呼出順は将来の接続契約として明示されている。 |
| AD-102: 除外取得入口を分離し、既存FileSourceを維持 | `wordfreq/sources.py:13–22`、spec:9–10,105–136 | 既存FileSourceはUTF-8で読込み、OSError/UnicodeDecodeErrorをInputError化する。通常のテキストopenを使用するため、改行非変換を要する除外取得を既存入口の挙動変更で済ませない判断と整合する。ExclusionFileSourceは新規契約であり、存在済みとは記述していない。 |
| AD-103: Unicode抽出とcasefoldの単一所有 | `wordfreq/tokenizer.py:6–18`、`tests/test_tokenizer.py`、spec:9–57 | 既存コードはUnicodeの `\w+` とcasefold。lowerやNFC/NFD変換への置換をしていない。LF分割・strip・コメント除去・集合化はspecを具体化した将来契約で、実装済みと混同されていない。 |
| AD-104: 集計前の完全一致除外、既存上位選択・整形維持 | `wordfreq/aggregator.py:6–13`、`wordfreq/formatters.py:5–13`、spec:40–77 | 既存count_wordsは1引数、Counterを返す。上位選択は件数降順・語昇順、空textは空文字列、空JSONは `[]` と改行。excluded引数は将来の後方互換な拡張契約。既存Counterやリストを変えない処理とも整合する。 |
| AD-105: CLIが終了・診断と検証順序を所有 | `wordfreq/__main__.py:19–32`、`wordfreq/sources.py:17–22`、spec:79–152 | 既存コードのtop検証→取得、入力取得失敗1、成功0、stdout/stderr分離と一致。除外失敗2・最後の指定優先・特殊名・ヘルプ優先関係はspecに明示された追加契約であり、既存CLIが既に対応するとは記述していない。 |
| AD-106: README/ヘルプ/後続試験 | PRD:61–68,80–85、spec:138–162 | 要求の案内・検証方針に対応。既存READMEや現行ヘルプに新機能が存在するという断言はない。lint合格と機能合格を分ける記述は適切。 |
| Structural Seed: ローカル単一プロセス、読取りと呼出し内の値 | `wordfreq/*.py` | 外部API、DB、サーバー、認証・永続設定への実装依存は見当たらない。新設しない判断は既存構成の維持であり、新技術への適合性を未確認で主張していない。 |
| Technology Baseline: wordfreq 0.1.0、実行依存なし、setuptools>=61、開発pytest | `pyproject.toml:1–14` | すべて現物と一致。`setuptools>=61` はビルド要件の下限であり、現在の最新版だとは主張していない。 |
| Python/pytest版固定・サポート範囲を創作しない | `pyproject.toml:1–14` | requires-pythonやpytest版指定はない。今回の実行環境で動いたことを将来の対応範囲の保証に広げていない。 |
| Deferred: 通常ファイル確認、競合対策、対応OS等を後続へ | spine:124–127、spec:105–136 | 非通常ファイルの待機・読取り禁止は拘束条件だが、具体的な安全な取得実装は未確定。競合も含めた保証の実証は後続実装・試験の責務として残る。検証済み実装だという誤った断言はない。 |

## 実行した照合

作業ルートで実行:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider tests/test_cli.py tests/test_tokenizer.py
```

実結果:

```text
platform linux -- Python 3.14.9, pytest-9.2.0, pluggy-1.7.0
collected 27 items
tests/test_cli.py ..................... [77%]
tests/test_tokenizer.py ...... [100%]
27 passed in 0.91s
```

既存のUnicode casefold、語抽出、集計順、空結果、引数エラー2、入力取得エラー1、依存宣言を現行試験で確認した。これは除外機能の合格ではない。現行コードに `--exclude`、ExclusionFileSource、iter_exclusion_words、excluded引数の実装はなく、spine自身が後続の追加APIと明記しているため、未実装を現状記録の誤りとは判定しない。

## 制約・未確認

- 本レビューではWeb取得を実施していない。最新版の採用・推奨を評価する案件ではなく、現物照合で判断できるため。
- 標準ライブラリ境界の追加実験を `python3 -c` で試みたが実行ポリシーに拒否された。scratchへの実験スクリプト作成も工程の書込範囲制約で拒否された。したがって追加実験の成功は主張しない。代替として許可された既存pytestを実行し、上記結果を得た。
- 非通常ファイル拒否の競合耐性、BOM・LF限定分割の新実装、除外引数とhelpの全組合せは、現行コードでは未実装のため動作保証していない。これらは明示された将来契約であり、標準ライブラリで実現済みと偽っている記述ではない。

## 結論

既存技術の実在・役割・版要件に誤記はなく、新規技術やstarterの既定値を学習知識だけで断定した決定は確認されなかった。唯一の証跡上の留保はR-1の過去Web取得履歴であり、採用判断の根拠として使用されていない。文書finalizeのreality観点はPASS。除外機能の実装・試験の合否は別工程で判断する。
