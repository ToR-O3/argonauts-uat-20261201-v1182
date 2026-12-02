# Reviewer Gate — 設定レンズ1：Reality check

## Verdict

**PASS（本レンズの阻害所見なし。参照版の固定に任意改善あり）**。

対象は `architecture-r-99801ac1.md`。現物・公式Webとの独立照合を行った。spineは編集していない。技術の現存、記載された現物版、現環境に必要なAPIの適合に、根拠のない保証は認めなかった。本判定は設計文書の根拠についてのみであり、版表示機能の実装、wheel導入試験、Windows試験の合格ではない。

## 主要所見

### R-01 — 現物ベースラインは一致している

- 場所：Technology Baseline、84行。
- 根拠：`pyproject.toml:1–14` は `wordfreq`、`version = "0.1.0"`、実行依存 `[]`、`setuptools>=61`、`setuptools.build_meta`、未固定の開発用 `pytest` を定義している。`requires-python` の指定はない。
- 実測：本レビューで `python3 --version` は終了0、`Python 3.14.9` を返した。
- 判断：現物の宣言と環境実測を、最新リリースやサポート下限の保証にすり替えていない。親spineの最新性未検証という留保とも衝突しない。

### R-02 — AD-101〜AD-104の技術的な境界は現物・公式APIと整合する

- AD-101：`wordfreq/__main__.py:11–25` に既存argparse、必須filename、`--top`、`--format`、解析後の入力取得が存在する。先行走査はこの現物に対する新しい設計であり、既に動くという主張ではない。OpenSpecの「他の引数に対する版表示の優先」「版表示指定の境界」「既存動作の維持」に根拠がある。
- AD-102：Python 3.14公式 `tomllib` は3.11追加、TOML文字列をPythonの `str` として読むAPIと `TOMLDecodeError` を記載する。同版 `importlib.metadata` は配布とimport名が1対1ではない点、配布ファイル一覧、`PackagePath.locate()`、ファイル一覧欠落時の `None` を記載している。名前だけで版を選ばず実行パスを照合する設計はこれらに整合する。ファイル所有照合・複数配布の扱いの完成は未実証だが、spineは完成を主張していない。
- AD-103：Python 3.14公式 `sys.exit()` は終了時の標準ストリームflush失敗で終了状態が120へ変更され得ると明記する。再flushの制御をCLIの責務にした根拠がある。UTF-8/LF・出力失敗契約もOpenSpecの該当要求に対応する。具体的な資源処理は未実装としてDeferredに分離されている。
- AD-104：`tests/test_cli.py:15–19` は実サブプロセス、別々のstdout/stderr、タイムアウトを使う一方、現行は `text=True`。バイト列の検証を新規に要求する設計は現物の不足を認識している。`tests/test_cli.py:8,183–189` のtomllib使用も記載どおり。
- 判断：APIの存在確認と将来の実装合格を区別できている。新規 `wordfreq.versioning` は現物にはまだなく、構築予定の境界である。

### R-03 — 可変の公式URLは参照版を固定すると追跡性が上がる（任意改善）

- 場所：Technology Baseline、86行。
- 条件：spineの `/3/` URLを再取得したところ、今回の取得結果はPython 3.15.2の文書だった。そこには3.15追加の `MetadataNotFound` やTOML 1.1.0対応も含まれる。一方、対象環境は3.14.9である。
- 対応：実装担当が新しい版だけの例外や挙動を取り込まないよう、採用時に `/3.14/` URLまたは確認対象版を付記するとよい。
- 影響：現行spineは3.15限定APIを指定しておらず、今回3.14公式文書でも必要なAPIを照合できたため、適合性の誤主張やGate阻害には当たらない。取得ページの版をPythonの最新性保証としても扱わない。

## 決定ごとの根拠カバレッジ

| 決定・節 | 照合対象 | 結果・限界 |
|---|---|---|
| Paradigm / 継承AD-1〜AD-4 / Structural Seed | 親spine AD-1〜AD-4、現物CLIの合成、pyprojectの配布対象 | 既存境界の継承と新規末端の追加。既存版機能として誤記していない。 |
| AD-101 | 現物parserとOpenSpecの優先・境界・省略形要求 | 現物に対する変更契約として根拠あり。新しいparser動作は未試験。 |
| AD-102 | 現物pyproject、現物 `wordfreq/__init__.py`、Python 3.14公式tomllib/importlib.metadata、OpenSpecの版一致・取得失敗 | 必要なAPIは存在。wheel所有照合と破損ケースの具体的アルゴリズムの合格は主張しない。 |
| AD-103 | OpenSpecの出力・出力失敗、Python 3.14公式sys.exit | flush・終了状態の懸念は実在。Windows LF・実パイプの成功は未実測。 |
| AD-104 | 現物tests/test_cli.py、OpenSpec全要求 | 既存試験方式と追加すべきバイト・障害・隔離試験を分離。文書検査を機能合格としない。 |
| Technology Baseline | pyproject、CLI、tests、Python実測、公式版別文書 | 記載値は一致。新しい対応Python範囲、厳密ツール版、最新性は保証していない。 |
| Deferred / Open Questions | 親spine、PRD、OpenSpec | 配布・OS・CIの追加保証をしない。要求済みソース／通常wheel試験は先送りしていない。 |

## 確認資料

### 現物

- `_bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md` 全文
- `_bmad-output/product/architecture-product/architecture-product.md` 全文
- `_bmad-output/initiative-r-99801ac1/prd/prd-r-99801ac1.md` 全文
- `openspec/changes/r-99801ac1/specs/cli-version/spec.md` 全文
- `pyproject.toml`、`wordfreq/__main__.py`、`wordfreq/__init__.py`、`tests/test_cli.py` 全文、およびwordfreqのディレクトリ一覧

### 公式Web（独立再取得）

- https://docs.python.org/3/library/tomllib.html
- https://docs.python.org/3/library/importlib.metadata.html
- https://docs.python.org/3.14/library/tomllib.html
- https://docs.python.org/3.14/library/importlib.metadata.html
- https://docs.python.org/3.14/library/sys.html#sys.exit

## 実行上の限界

- API importと省略形を一括確認する `python3 -c` の補助コマンドは実行ポリシーに拒否された。成功扱いにしていない。Python版は別の `python3 --version` で確認し、APIの存在・適合は版別公式文書、既存parserは現物読解で確認した。
- 本レビューで機能試験、wheelビルド／導入、Windows実機試験は実行していない。設計の根拠確認には不要だが、実装完了にはAD-104の実行証拠が別途必要である。
- 作成した成果物は本レビュー文書のみ。spineとコード・試験は変更していない。
