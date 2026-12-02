# 入力突合レビュー — 更新製品spineとfeature・追補・現行コード

## 結論

指摘なし。指定された各入力を全文読解して更新製品spineと突合した範囲では、製品横断契約の脱落、参照先との衝突、現行コードと異なる記述は確認できなかった。

製品spineのaltitudeはinitiativeのままでよい。featureの引数・版取得・出力・検証の詳細を製品側に再掲せず、AD-5と能力対応表からAD-101〜AD-104および承認済みAD-102追補へ委ねる構成を有効な継承・参照として評価した。詳細の非再掲自体を脱落とは扱っていない。

## 対象と方法

- レビュー対象: `_bmad-output/product/architecture-product/architecture-product.md`（以下「製品spine」）。
- 指定されたfeature spine、AD-102追補、04-VERIFICATION、`wordfreq/*.py`の全ファイル、`pyproject.toml`をそれぞれ突合した。
- 比較軸: 依存方向、責務・データ所有、引数分岐、取得分類、失敗と終了、版表記、検証・人間判断の境界。
- 文書とコードの静的照合であり、機能試験・wheelビルド・インストールは再実行していない。389試験合格は04-VERIFICATIONに記録された結果であって、本レビューの実測ではない。
- レビューのみ。製品spine、入力文書、実装、試験、設定を変更していない。

## 各入力の突合

| 入力 | 照合根拠 | 製品spineとの対応・判定 |
| --- | --- | --- |
| `_bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md` | 継承AD-1〜AD-4（28〜37行）、AD-101〜AD-104（41〜63行）、構成・基盤・保留（65〜109行） | 製品AD-1/AD-2でCLI合成・段の独立・版データ分離、AD-3で通常解析前の版分岐と終了、AD-5でresolver唯一境界・helpの静的案内を維持。詳細はAD-101〜AD-104参照。製品FR-5/FR-6とfeature FR-101/FR-102も明示的に区別。親のinitiativeと子のfeatureは整合する。 |
| `.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-AD-102-ADDENDUM.md` | 限定優先と歴史保存（5行）、分類契約（25〜30行）、受入・保証境界（34〜38行） | 製品AD-5（87行）が承認済み追補を明示適用し、実source直下のbuild残留egg-infoだけの限定除外、source/wheel表記差、通常導入破損時fail-closedを維持する。元AD-102のlocate一致分類を無条件に再採用していない。`_path`なし・所在解決失敗・所有一覧異常・複数所有者などの詳細も追補参照で到達できる。 |
| `.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VERIFICATION.md` | 最終human_needed（4・39行）、26/26（89行）、389 passed（150行）、人間判断4件（216〜251行） | 製品Open Questions（134行）が26/26・389試験の記録とhuman_neededを分離し、要求分類2件、保証範囲・Windows証拠2件を未受容で維持。POSIX/CRLF再現をnative Windows実測とせず、本工程未再実行も明記。製品Deferred（126行）も今回のsource/wheel検証を将来へ先送りしていない。 |
| `wordfreq/__init__.py` | モジュール説明のみ（1行） | 版定数や取得副作用がなく、製品AD-5の唯一境界・二重管理防止と衝突しない。実行ファイル所有照合の基準としての役割は参照先AD-102に保持。 |
| `wordfreq/__main__.py` | importと合成（7〜11・111〜113行）、先行走査（14〜20・85〜103行）、版出力・失敗処理（23〜70・87〜101行）、静的help（73〜82行） | 製品AD-1の依存図とAD-2の段接続に一致。AD-3の成功0・入力失敗1・引数不正2、通常解析前の版分岐、版取得/出力失敗1とも一致。完全一致・最初の`--`・省略形・UTF-8/LF・flush/終了時処理の細部は参照先AD-101/AD-103に保持される。通常集計・helpはresolverを呼ばない。 |
| `wordfreq/versioning.py` | 制御文字検証（14〜18行）、限定egg-info除外（21〜28行）、全候補分類と所有照合（31〜84行）、source読取り（87〜98行）、公開境界と例外変換（101〜112行） | 製品AD-5の`resolve_version() -> str` / `VersionError`、実行対象に固定した読取り専用境界と一致。他の集計段への依存や標準入出力、終了、永続キャッシュはない。実root直下の実directoryだけを除外し、通常候補ありの検証失敗からsourceへ戻らない。未正規化source文字列と配布メタデータ版を別基準で返す点も一致。 |
| `wordfreq/sources.py` | UTF-8全件読取り、取得例外のInputError化（13〜22行） | 製品AD-2の`str`境界、AD-3の読取りのみ・例外伝達と一致。下位でprint/exitせず、他段をimportしない。 |
| `wordfreq/tokenizer.py` | Unicode `\w+`（6〜11行）、入力順casefold Iterator（14〜18行） | 製品AD-2の抽出・正規化・一度消費するIteratorの記録に一致。他段・入出力への依存なし。 |
| `wordfreq/aggregator.py` | IterableからCounter（6〜8行）、件数降順・同数時語昇順の新規list（11〜13行） | 製品AD-2の型・所有・非破壊と一致。正のnの検証はCLI側（`__main__.py`104〜105行）であり、製品表もCLI検証済みと限定している。 |
| `wordfreq/formatters.py` | textの件数/タブ/語/LF（5〜7行）、順序保持JSON・ASCIIエスケープ・LF（10〜13行） | 製品AD-2の表現・空結果に一致。再集計・再ソート・入力変更・出力書込みを行わない。 |
| `pyproject.toml` | backendとビルド依存（1〜3行）、name/version/依存（5〜8行）、pytest（10〜11行）、packages明示（13〜14行） | 製品Technology Baseline（107行）のwordfreq 0.1.0、実行依存なし、setuptools>=61 / setuptools.build_meta、未固定pytest、packages指定と一致。Python対応範囲は定義されておらず、製品側も作業版から保証を推定しない。 |

## 衝突と誤判定の確認

- feature元AD-102の「locate一致なら通常導入」と追補の限定除外は、承認済み追補の優先で解消されている。製品AD-5がその参照順を保持しているため、製品spineの衝突とは判定しない。
- 追補末尾にある旧`gaps_found`は追補作成時点の記録。後続04-VERIFICATIONは旧WR-01閉鎖と`human_needed`を明示し、製品spineは後者を採用している。旧gapを再開したり、人間flagを受容済みにしたりしていない。
- feature文書の「未決事項なし」はその設計工程の記述。製品spineは後続検証の4件を別途保持しており、設計文書の確定を受入完了へ読み替えていない。
- 将来環境の保証を保留することと、今回必要なsource/通常wheelの分類・所有・版表記・検証を先送りすることは区別されている。

## 指摘

なし。
