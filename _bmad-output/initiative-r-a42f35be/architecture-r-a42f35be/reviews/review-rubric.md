# Architecture rubric walker / 要求 reconciliation

## Verdict

**PASS（文書設計として）**。小featureの分岐点である分母の所有・伝達、formatter共通契約、丸め・直列化、CLIの新旧オプション互換性が固定されている。PRDとOpenSpecの要求について、設計に未反映の要求、親決定との衝突、後続単位の接続不一致を生む未決は認めない。修正必須の指摘はない。これは実装完了・機能試験合格・製品受入の判定ではない。

## 対象と方法

- 対象: `_bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md`（以下「対象」、行番号はレビュー時点）。
- 入力: feature PRD、`openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md`（以下「仕様」）、親`_bmad-output/product/architecture-product/architecture-product.md`。
- 現物照合: `wordfreq/__main__.py`、`sources.py`、`tokenizer.py`、`aggregator.py`、`formatters.py`、`tests/test_cli.py`、`pyproject.toml`。
- 評価軸: bmad-architectureのReviewer GateにあるGood-spine checklist。独立rubric walkerとしてのレビューに限定し、別担当の全reviewer gateの完了は主張しない。
- 正式lint: `uv run /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/skills/bmad-architecture/scripts/lint_spine.py --workspace _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be`。実出力は`ok: true`、`total_findings: 0`、終了コード0。

## Good-spine checklist

| 観点 | 判定 | 根拠・評価 |
| --- | --- | --- |
| 真の分岐点を漏れなく固定 | PASS | AD-101が全Counterから上位選択前のNをCLIで取得し、選択済みpairsと任意totalだけを渡す。AD-102が単位・丸め・各形式の表現を固定し、AD-103が有効化と旧引数互換を固定する（対象42–68行）。CLI担当とformatter担当が別でも分母・引数・単位が食い違わない。 |
| 各ADのRuleがenforceable | PASS | AD-101はkeyword-onlyの`total: int | None = None`、無効値None、整数で有効、非破壊・依存制約まで具体的。AD-102は整数式・入力領域・キー順・空結果を固定。AD-103は終了コード、短縮形、入力取得と書込み順、helpを観測可能な規則にする。Binds/Prevents/Ruleはすべて存在する。 |
| RuleがPreventsを実際に防止 | PASS | 上位pairsからの分母再計算、形式別計算、偶数丸め・二進浮動小数点による境界ずれ、全体の短縮受理無効化という実在の分岐を個別に禁止。丸め後にのみJSON数値へ変換することと、丸め前・途中のfloat禁止を区別できる。 |
| Deferredに接続分岐を残さない | PASS | helper名・parserの厳密名判定手段・試験名は局所実装。共有シグネチャ、totalの意味、精度、責務、CLIの外部挙動は確定済み（対象88–92行）。環境・配布・性能の保留は親の範囲を継承し、このfeatureの段間接続を変えない。 |
| 技術の根拠・最新性 | PASS（新規採用なし） | Python標準ライブラリを用いる既存構成を継続。wordfreq 0.1.0、実行依存なし、setuptools>=61、開発用pytest未固定は現物と一致する。新しい版の採択や「最新」の主張がないため、新規採用のためのWeb版確認を必要としない。Python対応範囲を創作していない。 |
| brownfieldとの整合 | PASS | 現行CLIは集計後にtop_words、formatterを合成し、下位段は相互importしない。集計をローカル変数に保持する変更は合成点だけに閉じる。既存pairsの型、既存formatter呼出しの互換、純粋性・非破壊性が保たれる。 |
| 全要求の被覆 | PASS | FR-101〜FR-105を対象78–86行で明示的に対応付け、仕様の詳細契約もAD-101〜103とDeferredの受入引継ぎに収容。下記reconciliation参照。 |
| 親決定を弱めない | PASS | 親AD-1〜4をID維持でInheritedに記載（対象29–38行）。新ADはCLIの合成、既存データ形、下位純粋性、単一I/O所有、文書と受入の区別を維持する。 |
| 運用・環境の包絡 | PASS | 対象74–76行にローカル1プロセス、読取り専用入力、別ストリーム、一過性メモリ、外部サービス・DB・認証なしを記載。OS/Python対応、CI、配布、監視等は対象91行と親Deferredで範囲外を明示している。沈黙ではない。 |
| 新規ADの番号 | PASS | 継承AD-1〜4は変更せず、新規はAD-101、AD-102、AD-103。 |
| 小featureに対する適切な高度 | PASS | featureの接続契約を中心にし、実装手順・テスト関数名・インフラの新設へ拡大しない。丸め式とCLI互換性の具体性は、本件の受入契約を形式間で一致させるために必要な範囲。 |

## PRDとのreconciliation

| 入力要求 | 対象での受け先 | 結果 |
| --- | --- | --- |
| FR-101: CLIから選択制で有効化 | AD-101 / AD-103（46、68行） | 既定無効の値なし--percent、指定時だけtotalを伝達。反映済み。 |
| FR-102: textの件数に全出現回数基準・小数2桁の割合を併記 | AD-101 / AD-102（46、62行） | 上位選択前N、固定小数2桁、中央の割合列。反映済み。 |
| FR-103: jsonでも同じ分母・精度 | AD-101 / AD-102（46、62行） | 共通helper、percentage数値、既存word/count保持。反映済み。 |
| FR-104: 未指定の両形式互換 | AD-101 / AD-103、Deferred（46、68、90行） | Noneによる既存経路、stdoutバイト維持、既存エラーの維持、回帰試験引継ぎ。反映済み。 |
| FR-105: helpの選択肢説明 | AD-103（68行） | 入力なしのhelp、分母・百分率・2桁・両形式、%の安全表示。反映済み。 |
| Glossary: 分母は種類数でも表示対象の合計でもない | AD-101（46行） | 全Counterの全件数合計、上位選択前を固定。反映済み。 |
| Non-goals: 別統計、新形式、GUI、外部連携、実行時の分母・精度選択を追加しない | Deferred（92行） | 対象外を列挙。反映済み。 |
| MVP: 両形式を同時に対象、追加試験、配布時期等を約束しない | AD-101〜103、Deferred（90–91行） | 両形式に同一契約と試験を要求。新たな配布保証なし。反映済み。 |
| SM-101: 有効化・両形式・helpを追加試験で確認 | Deferred（90行） | 確定OpenSpec全scenarioを受入条件として実試験を引継ぐ。実行済みとはしていない。反映済み。 |
| SM-102: 未指定の回帰比較 | AD-103 / Deferred（68、90行） | 出力バイト回帰を明示。反映済み。 |
| 変更境界: 抽出・正規化・集計・選択を変更しない | AD-101、Deferred（46、92行） | 責務・返り値維持、抽出・casefold・選択・順序は変更しない。反映済み。 |
| Developer experience: README・開発環境変更を追加しない | AD-103、Technology Baseline、Structural Seed、Deferred | helpを入口とし、README変更・新環境・新依存を要求しない。反映済み。 |
| Developer experience: 空入力、丸め方式・境界、丸め後合計、JSON型と単位、text列、微小割合 | AD-102、Deferred（62、90行） | 空時は除算しない、非負half-up、補正・閾値文字列禁止、JSON数値とキー順、text固定表現を確定。反映済み。 |
| 承認・検証の境界: 未確認仮定を承認扱いせず、文書検査と機能合格を区別 | Inherited AD-4、Open Questions（38、96行） | 新たな依頼者判断の創作なし。機能実行合格を主張しない。反映済み。 |

PRDの「このカードはPRD配下の文書のみ」という記載はPRD工程自身の変更権限であり、今回のarchitecture文書作成を禁止する製品要件とは解釈しない。今回もコード変更を要求・実施しない。

## OpenSpec全Requirement / Scenarioとのreconciliation

各行の対象ADは親決定も含めて読む。仕様は対象27行で受入契約に位置付けられ、90行で全scenarioの実試験を要求している。そのため、各試験の全マトリクスをspineに重複転記しないことを欠落とは扱わない。

| 仕様のRequirement / Scenario | 対象の接続・規則 | 判定 |
| --- | --- | --- |
| 明示的な有効化: 値なし--percent、既定無効、filename/top/format併用 | AD-101、AD-103、既存引数維持 | 反映済み |
| 両形式で有効化、成功0・stderr空 | AD-101〜103、親AD-3、既存成功経路維持、全scenario受入 | 反映済み |
| format省略で割合付きtext | AD-103の既存既定値維持、現行parserのdefault=text | 反映済み |
| filename欠落、余分な位置引数、不正top、不正formatで引数エラー | AD-103の既存検証・診断本文・stdout空・終了2維持 | 反映済み |
| --percent=1 / --percent=value拒否 | AD-103の値付き指定拒否、引数エラー2 | 反映済み |
| 新フラグの真の接頭辞拒否、既存top/format短縮受理維持 | AD-103で直接固定、allow_abbrev=False一括適用禁止 | 反映済み |
| 不存在・読取不可・不正UTF-8、両形式で入力失敗1・既存診断・部分出力なし | AD-103、親AD-3のInputError境界と書込み順 | 反映済み |
| 全単語基準、非負half-up、小数2桁、独立丸め、補正・閾値表記禁止 | AD-101 / AD-102 | 反映済み |
| top変更で分母を縮めず、casefold後の全出現回数を使用 | AD-101、対象92行の既存casefold維持 | 反映済み |
| N=32,c=1の半分境界 | AD-102の整数丸め式、対象90行の明示試験 | 反映済み |
| N=20000,c=201/1の二進誤差境界 | AD-102のfloat使用禁止と整数式、対象90行の明示試験 | 反映済み |
| 丸め後の合計を補正しない | AD-102の合計補正禁止 | 反映済み |
| 微小な正の割合をtext 0.00%、JSON数値0とし閾値文字列にしない | AD-102の固定小数表現・JSON数値・閾値文字列禁止 | 反映済み |
| text契約: 件数TAB百分率%TAB語LF、ASCII小数点、見出し・合計行なし | AD-102の行形式、固定小数2桁と整数商・余りによる構成 | 反映済み |
| text列順と正確な改行 | AD-102の出力文字列契約 | 反映済み |
| text選択・順序維持 | AD-101の非破壊・再ソート禁止、AD-102の語・件数・順序保持 | 反映済み |
| JSON契約: word/count/percentageのキー順、百分率数値、末尾ゼロ任意、ASCIIエスケープ・LF維持 | AD-102 | 反映済み |
| JSON数値と単位、別キーpercentを追加しない | AD-102のキー列とq/100の数値契約 | 反映済み |
| JSON整数割合100/0の数値比較、100.0/0.0も許容 | AD-102のJSON数値・末尾ゼロ字句保持不要 | 反映済み |
| JSON対象と配列順序維持、percentageのみ追加 | AD-101 / AD-102、旧pairs形維持 | 反映済み |
| 語なし入力: 除算せずtext 0バイト / JSON []LF、成功0・stderr空、異常数値等なし | AD-102の空pairs/N=0分岐、AD-103と親AD-3の成功経路 | 反映済み |
| 空ファイル、空白と句読点のみ、両形式 | 同上、対象90行の全scenario受入条件化 | 反映済み |
| 未指定互換: バイト、既定値、列/キー、空結果、選択順序、エラー維持 | AD-101 / AD-103、対象90行のstdoutバイト回帰 | 反映済み |
| 非空・同数・Unicode・空、両形式、既定top/明示topの回帰比較 | AD-103、対象90行の全scenario採用とUnicode・回帰試験 | 反映済み |
| 既存失敗の回帰比較、usageへのフラグ案内追加のみ差分許容 | AD-103が診断本文・終了コード・空stdout維持とusage例外を直接固定 | 反映済み |
| helpに有効化、全出現回数分母、百分率、小数2桁、text/json対応を表示 | AD-103 | 反映済み |
| filenameなしhelp: 成功0・stderr空、stdoutの説明 | AD-103、親AD-3、全scenario受入 | 反映済み |
| --help / --percent --helpで%を表示、展開エラー・トレースバックなし | AD-103が両呼出しと%の安全表示を直接固定 | 反映済み |

## 親・既存コードとの照合補足

- 親AD-1: helperはformatters内に置き、下位モジュール間の新規importを生じさせない。
- 親AD-2: Counterと(word,count)リストを維持する。totalはCLI→formatterの追加引数であり、既存pairsを別データモデルへ置き換えない。formatter戻り値はstrのまま。
- 親AD-3: parser検証→入力→集計・選択→整形→一括stdoutの流れを維持する。入力失敗は現行sourcesのInputError伝達とCLIの終了1に依拠する。
- 親AD-4: 設計の拘束と実装・試験の証拠を分離している。対象はdraftの設計文書であり、status final化は本レビューの変更対象ではない。
- 現行formatterは単引数の純粋関数であり、既定Noneのkeyword-only引数追加は既存呼出しを維持できる。厳密名判定のアルゴリズムは未指定でも、観測可能なCLI契約は確定しており、別担当間の共有データ不一致にはならない。

## 指摘と後続条件

**Critical / High / Medium / Lowとも確定指摘なし。** 文書修正や新AD追加を求めない。

後続実装・品質工程では対象90行どおり、仕様全scenarioの実試験と無指定のバイト回帰が必要。このレビューは、その実装が既に存在することや、試験の合格を保証しない。

## 実行上の制約

- 追加の整数丸め式の数値スポットチェックを`python3 -c`で試みたが、実行承認ポリシーに拒否された。数値実行結果は得られておらず、本レビューの検証根拠に含めていない。公式lintは上記のとおり実行成功している。
- 補助skill `verification-before-completion` の読み込みは工程ガードに拒否された。承認設定や工程定義の変更は行っていない。
- ソースコード・試験・対象spine・PRD・OpenSpec・親文書は変更していない。保存物は本レビューのみ。
