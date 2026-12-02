# Rubric walker — 製品architecture更新レビュー

## Verdict

**PASS WITH NOTES（非阻害の軽微指摘あり）。** initiativeから下位feature/epicへ渡す一貫性契約は成立しており、Critical / High / Mediumの指摘はない。FR-1〜FR-6とRULE-1〜RULE-3を覆い、版確認を既存集計の段間データに混ぜずに取り込めている。参照導線・現状説明にLowを2件挙げる。これは設計レビューの判定であり、製品の受入完了・機能再試験の合格・人間判断の受容ではない。

## 対象・方法・制約

- 対象：`_bmad-output/product/architecture-product/architecture-product.md`（全134行を通読）。
- 基準：公式 `bmad-architecture` の `references/reviewer-gate.md` にあるgood-spine checklist。
- 役割：独立rubric walker。spine・memlog・コード・kanbanを変更せず、本レビューのみ保存する。
- deterministic lint：`uv run /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/skills/bmad-architecture/scripts/lint_spine.py --workspace _bmad-output/product/architecture-product` を実行。exit 0、`ok: true`、`total_findings: 0`。
- 機能試験、build/install、`hermes argonauts line check` は実行していない。lintの合格を動作合格へ読み替えない。

## 読んだ根拠

以下は対象に加えて全読した資料。

- 製品PRD：`_bmad-output/product/prd/prd-product.md`
- feature PRD：`_bmad-output/initiative-r-99801ac1/prd/prd-r-99801ac1.md`
- feature spine：`_bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md`
- 製品spineの `.memlog.md`
- `.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-AD-102-ADDENDUM.md`
- 同フォルダの `04-VERIFICATION.md`
- `README.md`、`docs/index.md`、`pyproject.toml`
- `wordfreq/__main__.py`、`sources.py`、`tokenizer.py`、`aggregator.py`、`formatters.py`、`versioning.py`
- `tests/test_cli.py`、`tests/test_tokenizer.py`、`tests/test_aggregator.py`
- `.argonauts-line/inputs.json`
- 現行仕様 `openspec/specs/cli-version/spec.md`

feature spineからの旧仕様パス `openspec/changes/r-99801ac1/specs/cli-version/spec.md` は不在だった。検索で現行仕様とarchive内の仕様を発見し、現行仕様を全読した。archive本文との逐語同一性までは検証していない。

技術適合の記載はPython公式の次のページをWeb確認した。取得ページの版は3.14.10。tomllibの3.11導入・バイナリ読取り、importlib.metadataの配布メタデータとimport名が一対一でない点は本文の記述と一致する。

- https://docs.python.org/3.14/library/tomllib.html
- https://docs.python.org/3.14/library/importlib.metadata.html

## 指摘

### RBU-01 — Low：詳細仕様への下位参照がアーカイブ前のパスを指す

- **根拠：** 製品spine L75・L87は詳細契約をfeature AD-101〜AD-104に委ねる。そのfeature spineのsources L15は `openspec/changes/r-99801ac1/specs/cli-version/spec.md` を指すが、実読取りはFile not found。現在は `openspec/specs/cli-version/spec.md` が存在する。
- **影響：** 製品の主要な接続契約とfeature AD自体は読めるため設計gateの阻害ではない。ただし後続担当が「採用済みOpenSpec」の根拠へ進む導線が切れ、古いchangeパスを前提に作業する危険がある。
- **対応分類：** defer（文書採用・参照保守工程）。今回のspineを自動編集しない。現行仕様を正式な参照先として採用する際に、feature sourcesを修正するか、製品側から現行仕様への補助導線を追加する。
- **受入確認：** 公開動作の参照を現存する仕様まで辿れ、履歴契約と現行仕様の役割が区別できること。

### RBU-02 — Low：文書入口への「採用・リンク更新は後続」の説明が現状と区別しにくい

- **根拠：** 製品spine L132は `docs/index.md` への採用・リンク更新を後続とする。一方、現行 `docs/index.md` L6には同spineへのproduct-architectureリンクが既にある。
- **影響：** 接続契約には影響しないが、既存リンクの存在と今回の更新版の正式採用・メタデータ更新が別であることが伝わりにくい。「入口にまだリンクがない」と誤読され得る。
- **対応分類：** defer（次の文書保守）。既存リンクは存在し、今回更新に伴う採用確認・必要な更新のみ後続、と区別する。リンク先を本レビューで変更する必要はない。
- **受入確認：** 現在の入口の存在と、未実施の採用作業の内容が矛盾なく説明されること。

## ADごとのBinds / Prevents / Ruleの実効性

| AD | 評価 | 実効性・照合 |
|---|---|---|
| AD-1 | PASS | Bindsが全能力を包含し、合成の所有者・相互import禁止・I/O境界を明示。CLI以外が別パイプラインを構築する分岐を禁止できる。実コードもCLIから各末端へ依存し、versioningは独立。依存図が実行順ではないことも明記されている。 |
| AD-2 | PASS | str / Iterable[str] / Counter[str] / list[tuple[str,int]] / strの境界、意味の単一所有、非破壊、下流の順序保持が検査可能。tokenizerのcasefold、aggregatorの件数・並び、formattersの直列化に一致する。現状値と受入承認を明確に分離しつつ、異なる前提は個別実装せず横断整合後に契約更新するというL69の停止条件がある。 |
| AD-3 | PASS | 引数・ストリーム・終了をCLIに単一化し、InputErrorへのラップ、通常経路の先検証・後出力、版経路の先行分岐を拘束する。versioningの失敗を下位でprint/exitしない。成功前flush・部分出力等は参照先AD-103で明確になり、既存集計経路に版出力の保証を拡大しない。 |
| AD-4 | PASS | 実装構造というより工程横断の制約だが、受入試験用途とコード不変更、後続epicでの受入具体化、実試験なしに完了扱いしないという判断基準が明確。PRD RULE-1〜3を支え、記録を新規保証に変える分岐を防止する。 |
| AD-5 | PASS | 唯一のresolve_version/VersionError境界、CLI版分岐のみの利用、help/通常集計での非取得、メタデータ非混入を固定。sourceとwheelの基準および限定追補の優先を明示し、旧AD-102だけを読んだ分類誤実装を抑止する。実resolverも対応する境界を持つ。 |

Binds/Preventsだけを宣言してRuleで実現していない不変条件は見つからなかった。個別Ruleの遵守は静的読解で照合したものであり、自動化された全違反検出を保証するものではない。

## initiative高度と能力網羅

- **高度：PASS。** 製品全体の合成・データ所有・I/O・版メタデータ境界を固定し、版トークン走査、wheel候補判定、終了時再flushの実装を上位へ複製していない。内部型は下位の接続に必要な既存共有境界として適量。
- **FR-1：PASS。** sourcesのUTF-8取得、CLIでの検証・終了、InputErrorの返却をAD-1〜4で整理。PRDが引き継ぐ不存在・読取不能・不正UTF-8・0/複数入力をDeferredが保持する。
- **FR-2：PASS。** 語抽出・正規化と集計を分離し、空集計の現状を記録。形態素解析等を勝手に要求化しない。
- **FR-3：PASS。** 上位選択をaggregator、正のn検証をCLIが所有。同数順・種類数超過・既定10の受入詳細を既存要求の高度に合わせて引き継ぐ。
- **FR-4：PASS。** text/JSONの直列化はformatters、書込みはCLI。空出力と非対応形式の詳細は後続具体化に残るが、型・責務・順序保持は固定される。
- **FR-5：PASS。** 入力ファイル不要の版分岐、対象に結び付いた版情報、通常集計との分離、source/wheel、取得・出力失敗と試験の詳細参照を包含。
- **FR-6：PASS。** 静的helpの所有がbuild_parserに明示され、版取得に依存しない。feature AD-101/104の案内・試験と整合。
- **RULE-1〜3：PASS。** 根拠、未承認事項の扱い、後続詳細化をAD-4で拘束。文書合格と実機能合格を区別している。

## 下位featureとの整合・承認履歴

1. featureが継承するAD-1〜4の番号は維持され、親の更新が相互import・非破壊・CLI所有を弱めていない。
2. 親AD-5はfeature AD-102の独立版取得境界を製品全体へ追認するもの。下位固有の全アルゴリズムをinitiativeの新規判断として再定義していない。
3. featureの旧AD-102と現在コードにはsource隣接egg-info分類の差があるが、承認済み追補が旧分類部分だけに優先することを明示している。製品AD-5もその限定追補を明示参照するため、無承認の衝突ではない。
4. source未正規化表記とwheel正規化メタデータ表記、真のwheel破損時fail-closedは、現行OpenSpecの版一致・失敗要求と両立する。
5. feature Open Questionsの「未決なし」を製品の受入完了へ流用せず、製品末尾は後発の04-VERIFICATIONのhuman_neededと人間判断4件を保持している。26/26・389試験は外部記録として引用され、今回再実行したとは述べていない。
6. 親とfeatureの相互参照はあるが、親の共有境界、feature詳細、限定追補の優先範囲が指定されているため、循環参照だけで同一判断の所有者が不明になる状態ではない。

## 環境・運用次元

**PASS。** Structural SeedとDeferredを合わせると、ローカル1プロセス、メモリ内処理、入力読取り、stdout/stderr分離、永続DB/常駐サービス/外部API/認証を新設しないという現在の包絡が読み取れる。

配布・Python/OS対応・CI・ツール固定、ホスティング/プロバイダー/環境分割/監視、可用性/性能/保持/規制を黙殺せず、それぞれ対象外または再検討条件付きで扱う。小規模受入試験用CLIにクラウド構成やSLOを創作していない。FR-5のsource/通常wheel契約と試験は環境保留の対象から明示的に除かれている。POSIXのCRLF再現をnative Windows測定としない記述も検証報告と一致する。

## Deferredが独立実装の分岐を許さないか

| 保留 | 判定 | 理由 |
|---|---|---|
| 各epicの受入条件 | PASS | 公開境界動作の承認を先取りしないPRD方針に従う。一方、接続型・所有・非破壊はAD-2/3で固定し、現状と異なる前提が出れば横断整合後に契約更新するため、「各epicが自由に並び順や形式を決めてよい」にはならない。 |
| 配布・実行環境 | PASS | 未定義サポート表を保証しない保留。現在必要なsource/wheelの分類・所有・表示・実試験は除外されており、今回必要な接続を先送りしない。 |
| 運用・インフラ | PASS | 今回要求外の次元を可視化し、範囲拡大前の要求判断をトリガーにしている。現行全件読込みを各担当が独断で別方式に変更する許可ではない。 |
| 拡張 | PASS | 新しい入力源・形式・GUI/Web等は要求追加と段間契約の影響検討が先。下位単位ごとの無調整拡張を認めていない。 |

## 結論と引継ぎ

設計の阻害指摘はなく、rubric観点では次工程へ進める。修正候補は参照導線と既存採用状態の説明に限るため、今回のレビューでspineや下位文書を編集しない。公式gate全体の最終判定は、他レンズと入力突合の結果を統合する親担当が所有する。人間判断4件の受容は本レビューの権限外であり、human_neededを維持する。
