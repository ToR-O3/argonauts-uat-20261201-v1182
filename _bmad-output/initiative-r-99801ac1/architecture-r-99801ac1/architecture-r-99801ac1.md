---
name: wordfreq 版表示
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipes-and-filters
scope: 版表示・ヘルプ・版の出所・終了の整合契約
status: final
created: '2026-12-02'
updated: '2026-12-02'
binds: [FR-101, FR-102, RULE-101, RULE-102, AD-1, AD-2, AD-3, AD-4]
sources:
  - ../prd/prd-r-99801ac1.md
  - ../../product/architecture-product/architecture-product.md
  - ../../../openspec/changes/r-99801ac1/specs/cli-version/spec.md
  - ../../../pyproject.toml
  - ../../../wordfreq/__main__.py
  - ../../../wordfreq/__init__.py
  - ../../../tests/test_cli.py
---

# Architecture Spine — wordfreq 版表示

## Design Paradigm

**Pipes-and-filters**を継承する。既存の取得→語抽出→集計→整形に、CLIが所有する終端分岐として版表示を加える。版は集計データではなく実行対象の読取り専用メタデータとする。本契約はfeatureの下位作業間の整合を固定し、公開動作の詳細は採用済みOpenSpec仕様を参照する。

## Inherited Invariants

親は `_bmad-output/product/architecture-product/architecture-product.md`。次の番号と規則は読取り専用で継承する。

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-1 | 合成と依存方向 | CLIだけが合成。版取得も既存の各段から参照しない。 |
| AD-2 | 段間データと意味の所有 | 既存段間の型・所有・非破壊を維持し、版をそのデータに混ぜない。 |
| AD-3 | 入出力・失敗・終了の単一所有 | 引数判定、ストリーム、終了はCLIだけが所有する。 |
| AD-4 | 記録と承認・検証の境界 | 本文は設計であり、コード変更や動作試験合格の記録ではない。 |

## Invariants & Rules

### AD-101 — 通常解析の前に版表示を選択する

- **Binds:** FR-101、FR-102、RULE-102、引数処理とヘルプ。
- **Prevents:** helpとの順序依存、filename必須エラーの先行、既存省略形の一括無効化。
- **Rule:** CLIは `argv`（未指定なら `sys.argv[1:]`）を最初の単独 `--` まで走査し、完全一致する `--version` が1つでもあれば通常の引数解析・検証・入力取得より前に版表示分岐を選ぶ。重複しても1回のみ実行し、他トークンの内容・位置引数数を検証しない。指定がなければ既存parserの経路とエラーを維持する。ヘルプには `--version` と版表示して終了する説明を登録するが、版取得はヘルプ構築時や通常集計時には行わない。新設版オプションだけは省略・値付き・短縮を拒否し、`--top` / `--format` の一意な前方一致省略形は維持する。版指定の有無はこの走査だけで決め、parserの省略一致やactionの処理順に委ねない。

### AD-102 — 実行対象に結び付いた版取得を単一所有する

- **Binds:** FR-101、RULE-101、ソース実行・通常導入・版取得試験。
- **Prevents:** cwdや別の同名配布からの版混入、ソースとwheelでの定数二重管理、取得失敗の黙殺。
- **Rule:** 読取り専用の `wordfreq.versioning` が `resolve_version() -> str` と取得失敗の `VersionError` を所有する。CLI以外の既存段は呼ばず、resolverは標準入出力・終了・入力ファイル・永続キャッシュに触れない。通常wheelは、同名配布のファイル一覧と解決済み実パスが実行中の `wordfreq/__init__.py` を所有することを照合してから、その配布の版を返す。通常wheelの表示基準は配布時に正規化済みのメタデータ表記、ソースの表示基準は定義の未正規化文字列とし、両者を同一表記に変換しない（採用済みOpenSpec「パッケージ定義との版の一致」）。名前だけで最初に得た配布情報を採用しない。分類はファイル一覧の成否ではなく、同名配布候補の `locate_file('wordfreq/__init__.py')` と実行中ファイルの解決済み実パスの一致で先に固定する。一致候補があれば通常導入経路とし、その候補のファイル一覧にも実行ファイルが含まれることを検証する。一覧欠落・所有情報破損・版取得失敗はエラーであり、ソース経路へ切り替えない。一致候補が存在しない場合だけソース経路とし、実行モジュール位置で固定したプロジェクト直下の `pyproject.toml`（`[project].name` が `wordfreq`）から `[project].version` を文字列のまま返す。候補列挙や所有照合自体が失敗した場合もエラーとし、「候補なし」に読み替えない。cwd探索・上位への任意探索・正規化・固定値への代替は禁止する。ソース定義が欠落・空・型不正・dynamic指定・読取不能・解析不能なら `VersionError` とし、別配布へfallbackしない。通常導入の所有・版情報が壊れて取得不能な場合もエラーとする。複数の異なる配布が同じ実行ファイルを所有すると主張した場合は選ばずエラーにする。ソースと配布のどちらでも返す値は非空の単一行で、改行や制御文字による出力注入を許さない。

### AD-103 — 版出力の完了と失敗をCLIが所有する [ADOPTED]

- **Binds:** FR-101、RULE-102、版表示・取得失敗・出力失敗仕様。
- **Prevents:** 集計結果や診断の混入、OSによるCRLF化、flush後の異なる終了コードやトレースバック。
- **Rule:** CLIはresolver成功後、`wordfreq` + 半角空白 + 版 + LFをUTF-8バイト列としてstdoutへ1回分出力し、flush成功まで確認してから終了0を決める。テキストモードの改行変換を介さない。取得失敗はstdout空、stderrに版取得失敗の診断1行、終了1。書込みまたはflushのパイプ切断はstderr空で終了1、その他の出力失敗は書込み可能なstderrに出力失敗の診断1行で終了1とする。出力済みバイトの巻戻しは要求しない。CLIの版経路が終了時の再flushも管理し、閉じたストリームやパイプによる追加診断・トレースバック・終了コード上書きを防ぐ。resolver・既存各段はprintやexitをしない。既存集計経路の出力方式を本変更に便乗して変えない。

### AD-104 — 公開動作と内部障害を分けて検証する

- **Binds:** SM-101、SM-102、版表示・ヘルプ・既存動作維持の全仕様。
- **Prevents:** ソースだけの成功を配布版の成功とすること、モックだけの出力保証、文書検査と機能合格の混同。
- **Rule:** 実装完了にはOpenSpec全要求の追加試験と既存試験の合格を要する。公開CLIは既存 `tests/test_cli.py` のサブプロセス方式を継続し、stdout/stderr/終了コードを別々に観測する。版の完全一致とLFはテキスト正規化をしないバイト列で判定する。版取得は隔離したソースと通常wheel導入の両方で確認し、cwd・同名別配布・正規化される定義・欠落/不正/dynamicを含める。CLI優先は両順序、`--`、未対応表記、既存省略形を含める。入力禁止はファイル取得境界の呼出し禁止とFIFO等のタイムアウト付き試験で確認する。読取権限や書込み/flush失敗はresolver・ストリーム境界への障害注入でも検証し、パイプ切断の終了時挙動は実プロセスでも確認する。POSIXの実行だけでWindowsのLFを実測済みとしない。Windows実機結果または改行変換を再現するストリーム試験として証拠の種別を記録する。

## Structural Seed

許可するプロジェクト内依存は次図。既存段間の相互依存禁止は親のまま。新しい版取得境界はCLIが呼ぶ末端で、既存の集計段を呼ばない。

```mermaid
flowchart TD
    CLI[__main__ 合成・引数・出力・終了] --> V[versioning 版取得]
    CLI --> S[sources]
    CLI --> T[tokenizer]
    CLI --> A[aggregator]
    CLI --> F[formatters]
    V --> SRC[実行対象のpyproject.toml 読取り]
    V --> DIST[所有照合済み配布メタデータ 読取り]
```

実行はローカルの1プロセス。共有DB・サービス・認証・外部API・ネットワーク取得を追加しない。版情報以外の入力ファイルを版表示で開かず、ファイルの変更やキャッシュ生成を機能として追加しない。配布は既存setuptoolsの通常wheel、ソース実行は既存の `python -m wordfreq` を維持する。ビルド設定や版自体の変更はしない。

## Technology Baseline

新しいフレームワークやstarterは採択しない。現物はwordfreq **0.1.0**、実行依存 `[]`、ビルド `setuptools>=61` と `setuptools.build_meta`、開発用pytest（未固定）。作業環境はPython **3.14.9**。既存のargparseを維持し、版取得は標準ライブラリの `tomllib` と `importlib.metadata` で構成する。既存試験もtomllibを使用している。これは現在の実行環境への適合であり、Pythonの新しいサポート範囲の宣言ではない。既存の対応版・ツール版が未固定である状態は変えない。

2026-12-02にPython公式文書の [tomllib](https://docs.python.org/3.14/library/tomllib.html)（3.11から利用可能）と [importlib.metadata](https://docs.python.org/3.14/library/importlib.metadata.html)（配布メタデータ・ファイルの取得）を確認した。最新版への更新判断ではなく、上記境界に必要なAPIの適合確認である。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-101 単独版表示、入力を開かない | CLIの先行分岐 | AD-101、AD-103、AD-104 |
| FR-102 ヘルプ案内 | build_parser、CLI | AD-101、AD-104 |
| RULE-101 ソース/通常導入の版一致 | versioning | AD-102、AD-104 |
| RULE-102 他の引数より優先 | CLI | AD-101、AD-103、AD-104 |
| 取得/出力失敗、UTF-8/LF | versioning、CLI | AD-102、AD-103、AD-104 |
| SM-101、SM-102、新旧試験 | CLI試験、resolver/stream境界試験 | AD-104、親AD-4 |
| 既存FR-1〜FR-4の非変更 | 既存集計段と通常CLI経路 | 親AD-1〜AD-4、AD-101 |

## Deferred

- **内部実装:** 先行走査やparser拡張の具体手段、診断の完全一致文言、再flush防止の具体的な資源処理は下位実装に委ねる。公開境界・単一所有・失敗結果はAD-101〜AD-104で拘束済みなので別方式でも接続は変わらない。
- **配布・実行環境:** Python/OSのサポート表、ツールの厳密固定、CI設置、追加の配布形式やzip実行は本変更で新規保証しない。要求化時に親spineとともに再検討する。今回要求されたソース実行と通常wheelの試験を先送りする意味ではない。
- **運用・環境・インフラ:** デプロイ先、環境分割、プロバイダー、監視、性能/可用性目標、認証と保存規制は新設しない。ローカルCLIの範囲を変える要求が出た時点で再検討する。
- **文書採用:** docsのリンク、PRDへのcompanion登録や後続作業分割は本工程の変更許可外。後続の採用工程で行い、番号を維持する。

## Open Questions

依頼者判断を必要とする未決事項、未確認の製品仮定、親決定との衝突はない。本工程は文書のみを変更し、動作試験の実行合格は主張しない。
