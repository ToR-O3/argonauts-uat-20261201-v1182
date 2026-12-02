# Reviewer Gate — good-spine rubric walker（製品spine更新）

## 判定

**PASS。今回の製品spine更新に、修正を要求するCritical / High / Medium / Lowの設計指摘はない。** FR-1〜FR-9とRULE-1〜RULE-3を覆い、除外を既存の値パイプラインへ接続する分岐点、版表示との優先関係、既存決定・人間判断待ちの境界を保持している。

これは独立rubric walkerの設計評価であり、Reviewer Gate全体、機能試験の新規合格、フェーズ受入完了、human_neededの解除を意味しない。

## 対象・方法

- 対象：`_bmad-output/product/architecture-product/architecture-product.md` 全文（156行）。行番号はこの読取り時点。
- 基準：公式 `bmad-architecture/references/reviewer-gate.md` のgood-spine checklist。initiative / build-substrateの下位feature・epicが異なる選択をして接続不能になるかで判断した。
- `bmad-architecture` とReviewer Gate参照を読み、`resolve_customization.py --key workflow` を実行。今回は委任されたrubric walkerだけを担当し、設定の他2レンズやgate統合を代行しない。
- 公式 `lint_spine.py --workspace _bmad-output/product/architecture-product` を実行：**exit 0、ok: true、total_findings: 0**。機械検査と下記の意味評価を区別した。
- `git diff -- _bmad-output/product/architecture-product/architecture-product.md` を読んで更新前のAD-1〜AD-5と変更点を照合した。作業環境は `python3 --version` によりPython 3.14.9を確認。
- 機能試験、build/install、`hermes argonauts line check`、verificationの公式freshness照会は実行していない。保存検証報告の実行値を今回の実測とは扱わない。

### 照合した根拠

全文読解：製品PRD、除外feature spine、版feature spine、製品spineの`.memlog.md`、版AD-102の限定追補、`wordfreq/__main__.py` / `sources.py` / `tokenizer.py` / `aggregator.py` / `formatters.py` / `versioning.py`、`README.md`、`pyproject.toml`、`docs/index.md`、現行`openspec/specs/word-exclusion/spec.md`、`05-VERIFICATION.md`、`05-UAT.md`。

`04-VERIFICATION.md`はfrontmatterと判定・観測truth・成果物の範囲（L1〜115）を読解し、人間確認4件と記録引用の整合を照合した。全試験ファイルや過去実行ログを再監査したとの主張はしない。既存の同名reviewは読んだうえで今回の対象・判定へ更新したが、その旧PASSを独立評価の証拠には使っていない。他レンズの報告は判定根拠に使っていない。

## good-spine checklist

| 観点 | 評価 | 根拠 |
|---|---|---|
| 実divergenceの全網羅 | PASS | CLI単一合成、葉の独立、段間型と意味所有、状態の呼出し内所有、I/Oと終了、版メタデータ、除外取得・行解釈・計数前除外・案内をAD-1〜AD-6で拘束。除外本文と通常本文、語抽出と行全体解釈を区別し、形式別・top後の除外を許さない。 |
| ADの拘束力・Preventsとの対応 | PASS | 各Ruleが担当境界、型、禁止する依存・副作用、実行順、参照する詳細契約を指定する。見出しや意図だけで禁止が成立した扱いにしていない。詳細は次節。 |
| Deferredの穴 | PASS | 型・意味の単一所有・出力責務は保留せず固定。現状と異なる前提はSofiaの横断整合後に契約更新する停止条件（L75）があり、下位epicが独断で空結果・ソートを変える許可ではない。 |
| named techの現物・現在の適合 | PASS（既存構成の追認の範囲） | pyprojectと実コードに一致。新規技術・starter・版固定を採択していない。Python公式のAPI本文も確認した。最新版への更新判断、pytest/setuptoolsの最新配布版の調査、全対応環境の保証を検証したという判定ではない。 |
| brownfieldとの整合 | PASS | 実CLIのimport・先行版分岐・除外先行取得・別catch、sourceの厳密UTF-8/BOM/改行保持、tokenizer共通casefold、aggregator完全一致除外、既存formatterと一致。設計当時のfeature記述と実装後の現状記録をL154で区別。 |
| PRD全要求 | PASS | FR-1〜FR-9、RULE-1〜RULE-3、用途・利用者・成功方針、対象外と変更境界を保持。能力対応表だけでなく本文で確認した。詳細は要求対応表。 |
| 既存決定保持 | PASS | AD-1〜AD-5のIDと中核制約を維持し、AD-6を追加。版AD-102の承認済み限定追補、通常wheel破損時fail-closed、版先行とhelp非取得を弱めない。製品の上位spineはなく、自己を指すparent指定から架空の継承を生成しない。 |
| 環境・運用次元 | PASS | ローカル単一プロセス、読取り専用、メモリ内、DB/API/サーバー/認証非新設を明示。配布、Python/OS、CI、版固定、環境分割、プロバイダー、監視、性能/可用性/保持/規制をDeferredに置き、要求追加時の再検討条件を持つ。次元全体の黙殺はない。 |

## ADの実効性と現物

| AD | Ruleが防ぐ分岐・静的照合 |
|---|---|
| AD-1 | CLIだけが葉を合成し、葉間importと純粋段I/Oを禁止。`__main__.py` L7〜11が各境界を直接importし、取得・正規化・計数・整形の各実装は他葉に依存しない。依存図を値の取得順と誤認しない注記もある。 |
| AD-2 | 除外本文str、除外集合frozenset/AbstractSet、入力Iterable、Counter、語・件数tuple列、整形strの接続を固定。tokenizerに正規化、aggregatorに件数・順序、formattersに直列化を単一所有させ、破壊や下流再解釈を禁止。L63とL75により表の行順と取得順、および現状値と受入承認を分離できる。 |
| AD-3 | CLIが引数・stream・exitを所有。`__main__.py` L94〜108の版分岐、L110〜126の引数検証→除外→入力、L127〜130の全段完了後出力と一致。入力失敗1と除外失敗2は別役割であり、総称的な取得エラーへの一律変換にはならない。 |
| AD-4 | 既存記録を要求承認や実行済み合格へ昇格させない工程制約。受入条件化・実試験なしに完了扱いしないこと、今回コードと保証範囲を変えないことを明示。 |
| AD-5 | `resolve_version() -> str` / `VersionError`、版分岐のみの呼出し、集計値への非混入を固定。版feature AD-101〜104と限定追補の適用を明示。resolver L21〜46、L101〜112の所有候補分類と例外伝達はこの境界に沿い、通常集計/helpのための版取得を追加していない。 |
| AD-6 | ExclusionFileSourceによる独立取得、tokenizerの共通casefold・行全体解釈、計数前の集合完全一致、既存1引数API、非破壊、top/formatter共用を固定。実source L27〜49、tokenizer L14〜29、aggregator L7〜16、CLI L115〜129と一致。引数・特殊ファイル・行規則・案内は除外feature AD-101〜106に拘束され、自由な再選定ではない。 |

AD-6からfeatureへ詳細を委ねることは、型や所有の未決化ではない。feature AD-102/103/104/105/106がそれぞれ取得・行解釈・計数・CLI失敗・案内を具体的に決めている。親と子に相互参照はあるが、共有境界とfeature詳細の役割、および現行仕様の参照先が指定されており、同じ決定を無所有のまま循環させていない。

## 製品PRD全要求・制約の対応

| 入力 | 対応・評価 |
|---|---|
| FR-1 | AD-1〜4で入力取得・UTF-8・失敗伝達・CLI所有。不在、読取不能、不正UTF-8、指定0/複数の後続要求化をDeferred L141に保持。 |
| FR-2 | AD-2で抽出・正規化と計数を分離。空集計を空結果として扱い、形態素解析などを追加しない。 |
| FR-3 | aggregatorによる上位選択、CLIの正n検証、順序保持。既定10、0以下、種類数超過、同数順の要求化を保持。 |
| FR-4 | formatterによるtext/JSON、CLIによる書込み。非対応形式と空結果の後続要求化を保持。 |
| FR-5 | AD-3/5と版feature参照で入力不要の先行版分岐、対象所有メタデータ、source/通常wheel・失敗契約を保持。 |
| FR-6 | build_parserの静的helpと版非取得。版feature AD-101/104への対応を保持。 |
| FR-7 | AD-2/3/6と除外feature AD-101〜105により、別ファイルの読取り・正規化集合・完全一致・計数前除外を接続。 |
| FR-8 | AD-6と除外feature AD-105/106により、静的helpが用途・FILE・省略/重複・ファイル規則を案内し、help到達時は対象取得しない。 |
| FR-9 | READMEを明示した能力対応、AD-6と除外feature AD-106で現行仕様・helpとの一貫性を拘束。例・行規則・引数/失敗は現READMEに存在するが、人の文意受容とは区別。 |
| RULE-1 | AD-4、Technology Baseline、現状値の注記で根拠と未承認の推測を分離。 |
| RULE-2 | AD-4とOpen Questionsで確定済み用途・利用者・成功方針を継承。新しい依頼者判断を創作せず、既存の人間確認待ちを維持。 |
| RULE-3 | DeferredとAD-4でFR-1〜4のepic受入条件化をSofiaへ引継ぎ。能力記録だけで該当epicの実装・検証完了としない。 |
| 用途・利用者・範囲・成功 | 受入試験実施者が既存能力を検証する目的を維持。GUI/Web/外部連携やリリース計画へ拡張しない。文書検査と動作検証を区別。 |
| Non-goals / Change boundary | 本工程は設計文書のみ。コード・試験・package・公開動作・未承認Python/OS対応・公開保証を変更しない。性能・保持・規制等の数値や義務を創作しない。 |
| 検証状態の継承 | Phase04の4件とPhase05の7件を別管理の未受容事項として明示し、記録された機能合格を人間受容に変換しない。 |

## Deferredに残したものの安全性

- **各epicの受入条件：** 現状の細部を新規承認扱いしないための保留。AD-2/3の接続とL75の横断整合手順は先に拘束されている。除外に関する確定済みのfeature詳細をこの保留で再度未決へ戻していない。
- **配布・実行環境：** 未定義のPython/OS表や固定版を保証しない。必要なsource/通常wheelの分類・所有・版表記・実試験はAD-5の参照契約に確定済みとして明示的に除外している。
- **運用・インフラ：** 要求外のサービス運用やSLOを作らない。実利用・サービス化・大規模入力を追加する前に要求判断する。全件メモリ読取りを各担当が独断で置換する許可ではない。
- **拡張：** 入出力形式・追加入力源等は要求追加と段間契約への影響検討が先。下位単位の無調整拡張を認めない。

## 技術確認の範囲

pyprojectのwordfreq 0.1.0、実行依存なし、setuptools>=61 / setuptools.build_meta、pytest未固定、packages=["wordfreq"]は現物と一致する。argparse/re/collections/json、tomllib/importlib.metadataは現コードに存在する。追加の第三者実行依存やstarterはない。

本レビューではPython公式ページを取得し、対象API本文まで確認した。

- [tomllib](https://docs.python.org/3.14/library/tomllib.html)：3.11導入と、loadの読取り可能なバイナリfile object。
- [importlib.metadata](https://docs.python.org/3.14/library/importlib.metadata.html)：配布メタデータへのアクセス、dist-info/egg-info、import名と配布名が必ずしも一対一でないこと。
- [Built-in Types](https://docs.python.org/3.14/library/stdtypes.html#str.casefold)：取得後のページ全体がキャッシュに保存されたため、対象部分を別途読取り。casefoldのcaseless matching（ß→ss）、splitの指定separator、stripの既定Unicode空白（isspace基準）を確認した。head/tailの抽出だけをAPI確認済みとは扱っていない。

取得文書は3.14.10、実作業Pythonは3.14.9であり、両者を同一視しない。これは現行APIの適合と既存採用構成の照合であり、全ツールの最新配布版調査や対応版の新規承認ではない。

## 参照保守・既存決定・人間確認待ち

- 旧reviewのRBU-01（archive前の仕様パス）は、製品spine L150とL156、およびAD-6の現行公開仕様への導線により、製品側の引継ぎ上は対処されている。下位feature本文の旧パス保守は対象外の後続作業として残る。archive本文の逐語比較は今回実施していない。
- 旧reviewのRBU-02（docs入口の既存リンクとの説明差）は、L148が既存リンクと今回更新に伴う採用・説明更新を明確に区別しており、現`docs/index.md` L6と整合する。
- AD-1〜5の再採番・廃止・緩和はない。除外featureが継承するAD-1〜4を保持し、版AD-102追補の限定的優先範囲も保持する。
- `04-VERIFICATION.md`のhuman_neededと人間確認4件は継続。`05-VERIFICATION.md`のhuman_neededと`05-UAT.md`の案内文意2件・要求分類3件・禁止事項2件のpendingは継続。人による受容は一切追加していない。
- 製品spineは両検証報告の数値を引用として区別し、親設計更新後のfreshnessは公式照会で再確認するよう明示している。本レビューも現在freshと認定しない。POSIX上のCRLF再現をnative Windows実測へ昇格させない。

## 結論・変更範囲

rubric観点の設計阻害はない。引き続き他レンズ・入力突合・人間確認待ちを分離して親担当がgate全体を判断する。

書込みはこの`reviews/review-rubric-update.md`のみ。spine、memlog、PRD、feature設計、コード、仕様、UAT、検証報告は変更していない。補助skill `verification-before-completion` の読込みは工程scope guardに拒否されたため、範囲変更や迂回をせず、許可された`bmad-architecture`と公式Reviewer Gateの手順で評価した。
