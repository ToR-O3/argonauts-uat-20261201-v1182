# Reality-check 更新レビュー

## 判定

**PASS（非阻害の低重要度指摘1件）**。対象を全読し、AD-1〜AD-5の決定、Technology Baseline、実装・検証状況の記述を現物と照合した。新規stackの採択はなく、記憶だけに基づいた技術版・API適合性・対応環境の断言は見当たらない。前回のWeb未確認は、今回の公式Python文書取得と版の区別により、この更新のAPI適合確認に必要な範囲で補完されている。

これは設定レンズ `reality-check` のみの判定であり、製品の機能試験合格、人間の受容、他レンズや総合gateの合格を意味しない。

## 対象・境界

- 対象: `_bmad-output/product/architecture-product/architecture-product.md` 全134行。
- 観点: 各決定に実物・要求・承認記録または公式Webの根拠があるか、brownfield実装を誤記していないか、技術版・適合・保証を推測で断言していないか。
- 実施: 読取りと公式文書取得、および `python3 --version` のみ。機能試験、build/install、文書検査CLIは再実行していない。
- 書込み: 本レビューのみ。spine、memlog、製品コード、テスト、kanbanは変更していない。

## 指摘

### RC-U-01 — 文書入口の採用に関する記述が現状とずれる（Low / 非阻害）

- **位置:** 対象132行。
- **記述:** `docs/index.md` への「採用・リンク更新」を後続の文書採用時に扱うとしている。
- **実物:** `docs/index.md:6` に `product-architecture` として当該spineへのリンクが既にある。
- **影響:** 接続契約や技術選択には影響しないが、読み手が「入口への採用がまだない」と理解し得る。採用済みリンクの存在と、今回その説明文・リンクを変更しないことを分けた方が現状記録として正確。
- **推奨処置:** 親の許可範囲内で「入口へのリンクは既存。今回の変更に伴う入口の更新は本工程では行わない」程度に明確化する。リンクそのものはこのレンズで変更しない。

Critical / High / Medium の指摘はない。

## 全決定の根拠照合

| 対象 | 照合した根拠 | 結果 |
| --- | --- | --- |
| Paradigm / AD-1 合成・依存方向 | `wordfreq/__main__.py:7-11,85-114` と `sources.py`、`tokenizer.py`、`aggregator.py`、`formatters.py`、`versioning.py` の全文 | CLIだけが各末端をimportして合成し、末端間の相互importはない。入力取得・変換・集計・整形と独立メタデータ境界という分類は実装に即している。 |
| AD-2 段間型・意味の所有 | `sources.py:17-22`、`tokenizer.py:6-18`、`aggregator.py:6-13`、`formatters.py:5-13`、`__main__.py:104-113` | UTF-8本文、入力順casefold Iterator、Counter、件数降順・語昇順のtuple列、text/JSON文字列という記録に一致。Counterのitemsをsortedで新規list化し、formatterも入力を書き換えない。JSONのASCIIエスケープ、末尾改行、空結果もコードに根拠がある。 |
| AD-3 I/O・失敗・終了 | `sources.py:17-22`、`__main__.py:14-20,23-70,85-114`、feature AD-101/AD-103 | FileSourceがOSError/UnicodeDecodeErrorをInputErrorへ包み、CLIが検証・ストリーム・終了を所有。版分岐はparserより先。通常集計の入力失敗1・引数不正2、版の取得/出力失敗1という記述は現行コードに沿う。版の詳細をfeatureへ委ねる記述も一致。通常集計の出力失敗一般まで保証しているとは読まない。 |
| AD-4 記録・承認・検証 | 製品PRD全文、とくにRULE-1〜RULE-3、Change boundary、Success metrics | 受入試験用途、依頼者回答の継承、FR-1〜FR-4の境界受入条件を後続epicへ渡すこと、記録と実行合格を区別することに直接の根拠がある。新規利用者像・サポート保証は創作されていない。 |
| AD-5 版メタデータ所有 | `versioning.py` 全文、`__main__.py:73-114`、feature AD-101〜AD-104、`04-AD-102-ADDENDUM.md` 全文 | `resolve_version() -> str` / `VersionError` の唯一境界、版分岐のみ呼出し、実行モジュール由来root、配布のlocate/files所有確認、通常候補破損時のfail-closedが確認できる。実source直下の実egg-infoだけの除外も承認済み限定追補に一致。ソース未正規化版とwheel metadata版の区別を製品文書が独自変更していない。 |

### その他の現状記述

- `README.md:3` は Argonauts v1.10、`pyproject.toml:7` は wordfreq 0.1.0。両者を別物とする記述は正確。
- `.argonauts-line/inputs.json:16` の `parent_spine` は対象自身のパス。feature spineのInherited Invariantsもこの製品spineのAD-1〜AD-4を参照している。製品spineに別の上位spineがあるとはしていない。
- 現行各モジュールの実装はローカルファイル取得・メモリ内変換・標準ストリーム出力であり、永続DB、外部API、常駐サーバー、認証の新設は確認されない。
- `tests/test_cli.py`、`tests/test_tokenizer.py`、`tests/test_aggregator.py` を読解し、上記現状記録をassertするテストがあることを確認した。テストの存在を今回の実行合格とはしていない。

## 技術・版・適合性の確認

| 主張 | 今回の直接確認 | 評価 |
| --- | --- | --- |
| wordfreq 0.1.0、実行依存なし | `pyproject.toml:5-8` | 一致。外部の同名配布情報で代用していない。 |
| setuptools.build_meta / setuptools>=61 / packages=["wordfreq"] | `pyproject.toml:1-3,13-14` | 一致。`>=61` は下限制約であって導入済み厳密版ではない。spineもそれを厳密版や最新版とはしていない。 |
| pytest未固定 | `pyproject.toml:10-11` | 一致。導入済み版や最新pytestの適合を主張していない。 |
| 作業Python 3.14.9 | 作業rootで `python3 --version` → `Python 3.14.9`、exit 0 | 一致。 |
| Pythonのサポート範囲は未定義 | `pyproject.toml` 全文に `requires-python` 等の範囲宣言なし | 実行版から対応保証を推定しない記述は適切。tomllibが3.11導入というAPI事実から、新しい製品サポート表を創作していない。 |
| tomllibによる読取り | [Python公式tomllib](https://docs.python.org/3.14/library/tomllib.html) をweb_extractで取得。Added in version 3.11、loadはreadable binary file objectを要求 | `versioning.py:87-98` の `open("rb")` と `tomllib.load` に適合。書込み機能は採用していない。 |
| importlib.metadataによる配布メタデータ取得 | [Python公式importlib.metadata](https://docs.python.org/3.14/library/importlib.metadata.html) をweb_extractで取得。dist-info/egg-info、Distributionと版取得、拡張providerの説明を確認 | 実装の配布候補・所有確認と用途が合う。配布名だけで実行import packageの版が決まるという誤った短絡をしていない。 |
| Web配信版と作業版の区別 | 取得したtomllibページのタイトルが `Python 3.14.10 documentation`。ローカルCLI結果は3.14.9 | 対象109行の区別は正確。3.14.10を導入済み、または最新採択済みとはしていない。 |

argparse / re / collections / json は実ソースのimportと使用箇所を直接確認した。今回、新規選定やAPI移行の判断はないため、これらの最新リリースを採択したかのようなWeb根拠の追加は不要。setuptools/pytestも現物設定の継承であり、今回の全版・全環境での互換性検証は主張されていない。

### API適合の射程

`versioning.py:23,65` は配布metadata所在の取得に `_path` を用いている。公式公開APIだけであらゆるprovider・将来版まで保証されるという根拠にはならない。ただし、本更新はこの実装を新たに選定したものではなく、限定追補が `_path` の有無・所在・実directoryを明記し、製品spineもソース/通常wheelの既存契約のみを参照している。一般provider・zip実行・将来Python対応へ保証を広げていないため、本レンズでは新規blockerとしない。将来の対応版拡張時は既存の配布・実行環境Deferredに従い再検証する。

## 検証記録と未受容事項

`04-VERIFICATION.md` を全文読了した。

- frontmatterと本文は `status: human_needed`、26/26 must-haves、389 passedの実行記録を持つ。対象134行は「参照先がそう記録する」としており、今回の再実行結果を装っていない。
- 同報告は要求分類2件、保証範囲とPOSIX/CRLF証拠の扱い2件を人間判断待ちとして保持する。製品spineの4件未受容という説明は一致する。
- POSIX上のCRLF stream再現をnative Windows実測と認定していない点も一致する。
- 同報告には旧補助承認probeの失敗も記録されているが、対象は「全probe成功」とは書いていない。機能試験の記録を工程全体の無条件合格へ拡張していない。

このレビューは保存済み実行記録と現物の整合を評価したもので、389試験や26項目を独立再実行・再認証したものではない。人間判断4件の状態は変更しない。

## 総括と処置

全ADの根拠は現行コード・PRD・feature契約・承認済み追補に追跡できる。技術baselineはpyprojectと実行環境に一致し、必要な標準APIの公式Web確認も再取得できた。新stack、未確認の厳密ツール版、最新版採用、Python/OSの追加対応保証、Windows実測の創作はない。

親への処置提案はRC-U-01の文言明確化のみ（非阻害）。spine編集・文書入口更新・kanban操作は実施していない。
