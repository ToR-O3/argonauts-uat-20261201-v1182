# 更新版 Architecture Spine — 独立 Rubric Walker レビュー

## 判定

**PASS — 後続実装を止める設計上の欠落・矛盾は認めない。**

Critical / High / Medium / Low の要修正所見はいずれもなし。これは設計文書の意味的レビューの判定であり、機能実装・実試験・受入の合格ではない。

## 対象と方法

- 対象: `_bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md`（以下「spine」）。
- 公式基準: `bmad-architecture/references/reviewer-gate.md` の Good-spine checklist。
- 入力照合: 同initiativeの `prd/prd-r-45d9515f.md`、`openspec/changes/r-45d9515f/specs/result-ordering/spec.md`、親 `_bmad-output/product/architecture-product/architecture-product.md`。
- Brownfield照合: `wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`formatters.py`、`sources.py`、`tests/test_cli.py`、`tests/test_aggregator.py`、`pyproject.toml`、`README.md` を全文読解。
- 公式lintの findings 0 は依頼時の前提として扱い、本担当は機械検査の再演ではなく独立した意味的レビューを担当した。
- コード、試験、親文書、PRD、spec、spine本文は変更していない。指定された本レビューのみを作成した。

## 1. 一段下での実装分岐を止められるか

feature altitudeに対する下位実装単位は、CLI引数受付・合成、集計側の並び替え、整形、利用説明、試験である。次の分岐が明示的に閉じている。

| 独立実装で分岐し得る点 | 拘束 | 判定 |
| --- | --- | --- |
| 辞書順で全語を切り取るか、上位選択後だけ並べ替えるか | AD-101: `top_words` の後に `order_words` を一度呼ぶ | 選択集合の相違を防止 |
| 並べ替えをCLI・formatter・aggregatorのどこが持つか | AD-101、親AD-1/AD-2: aggregatorが純粋関数として所有 | 二重実装・形式別差異を防止 |
| 段間の型、引数名、戻り値、非破壊性 | AD-101: 関数シグネチャと新規リスト返却を固定 | 接続の非互換を防止 |
| countの同数時順序とwordの比較規則 | AD-101: 従来topを維持、コードポイント辞書式比較、locale・自然順・追加正規化なし | 比較規則の食い違いを防止 |
| 値検証、繰返し、略記、helpとの競合 | AD-102: choices/storeと解析順・例外を固定 | CLI担当と試験担当の期待差を防止 |
| 入力取得、top下限、型・choices失敗の優先順位 | AD-102、親AD-3: parse→top下限→入力取得 | 不適切な先行I/Oとエラー差を防止 |
| text/JSON、空結果、既定時互換 | AD-103と既存formatter継続 | 語・件数・順序・直列化の差を防止 |
| help/README、既存READMEの保持と例の確認 | AD-103、FR-104/FR-105 | 実装のみで説明が残る抜けを防止 |

共有契約として必要な分岐点の見落としは認めない。試験パラメータ化等の内部構造を固定しないのは適切である。

## 2. Binds / Prevents / Rule の対応と強制可能性

### AD-101 — 選択後の並び替えの単一所有

- BindsはFR-101〜FR-103とaggregator/CLIの接続を指しており、Ruleが拘束する主体と一致する。
- Preventsに対し、所有モジュール、呼出し順序、比較方法、非破壊性がそれぞれ具体化されている。
- 強制方法: import・呼出し位置のコードレビュー、`top_words` APIの維持確認、新規リストであること・元リスト不変・語と件数の保存を確認する単体試験、top境界を含むCLI照合。
- `count`で再ソートせず入力順を維持しても、入力が既存topの結果に限定されるため頻度順契約は成立する。未検証modeを内部APIの非公開領域として扱うDeferredも、この前提を壊さない。

### AD-102 — 引数の意味と失敗順序はCLIで確定

- BindsはCLIの解析・実行境界に限定され、純粋段へ検証責務を漏らしていない。
- choices、default、storeの指定と、不正値、欠落、重複、help、先行型違反、top下限、InputErrorの関係が具体的であり、観測可能な終了コード・ストリーム・診断断片まである。
- 強制方法: `build_parser` の設定確認とsubprocess試験。不正sortを入力不存在と組み合わせれば、入力取得前の失敗も観測できる。
- 「sort不正が常に優先」と誤読しやすい箇所は、先行型・choices違反を上書きしない旨で閉じられている。specの該当シナリオと一致する。

### AD-103 — 出力互換性と検証の接続

- BindsはFR-101〜FR-105、CLI/formatter/README/試験に及び、Preventsの形式差・既定時変更・説明乖離・環境差に対応する。
- 同じ選択・並び替え結果をformatterへ渡すこと、再ソート禁止、新規フィールド禁止、README既存本文保持はレビューと試験で確認可能。
- help/READMEの必須説明と二つの具体例、例の入力・期待出力・stderr・終了値まで定義され、FR-105を単なる「文書追加済み」で済ませない。
- 環境条件はNO_COLOR、FORCE_COLOR、UTF-8 stdoutとして観測・設定可能。実行機能追加ではなく試験条件に限定している。

いずれのADも願望だけのRuleではない。全てを自動静的検査する仕組みは要求されておらず、既存構造のレビューと明示された単体・subprocess・文書比較で強制可能である。

## 3. Deferredに必須決定が隠れていないか

- **詳細実装・試験配置:** 共有API・順序・所有権は決定済みで、具体的境界値もspecを参照して再判断しない。下位担当の自由度は内部配置等に限定される。
- **内部関数への未知mode:** 公開CLIはchoices検証済み値しか渡さない。外部公開時という再検討条件があり、今回の複数実装が異なる公開結果を作る逃げ道ではない。
- **配布・環境:** Python/OS/CI/厳密版固定は親からの既存Deferredで、新規依存・環境導入がない。今回必須の試験再現条件を明示的に除外しており、試験担当に必要な決定を隠していない。
- **運用・インフラ・性能:** ローカル実行を維持し、サービス化・大規模入力を要求化する前を再検討条件とする。今回の要求にないホスティングや監視を決めないのは妥当。
- **拡張・文書採用:** 新形式等は対象外。README更新はFR-105として実装対象に残し、親spine・製品PRD・docs入口の採用作業だけを切り分けている。

結論: 今回必須の要求・接続判断をDeferredへ追い出していない。

## 4. 親spineとの整合

| 継承決定 | 照合結果 |
| --- | --- |
| 親AD-1 合成と依存方向 | CLIのみ合成し、各段の相互importを追加しない。依存図も一致 |
| 親AD-2 データと意味の所有 | aggregatorが件数と並び順を所有。tuple型、非破壊性、formatterの順序保持を維持 |
| 親AD-3 I/O・終了の所有 | 検証・入力取得・出力・終了はCLI、InputErrorは既存経路を維持 |
| 親AD-4 記録と承認・検証の境界 | 文書工程と実装・実試験を明確に区別し、将来サポートを創作しない |

親AD-2の表はtopからformatterへの既存接続を示すが、順序等の現状値を変更不可の新規受入保証としていない。今回の要求・specを根拠に、同一aggregator内の純粋な並べ替えを間へ挿入するのは、型・意味所有・依存方向を弱める変更ではない。親が残した受入条件の具体化を子のspecから引き取っており、無根拠な局所overrideはない。

## 5. PRD / specのカバレッジ

| 要求 | 判定と根拠 |
| --- | --- |
| FR-101 省略/count互換 | AD-101で既存topとcount順を維持、AD-102で既定count、AD-103で出力互換 |
| FR-102 word順 | 正規化済み語のコードポイント辞書式昇順、正規化追加なし |
| FR-103 top維持 | topの後に限定し、既定10・同数境界・過大・不正topの試験を要求 |
| FR-104 help | 選択肢・既定・両順序の意味・top後を明記、helpの優先順もspecと一致 |
| FR-105 README | 使い方節、既存本文保持、二つのコマンド例と実行照合を要求 |
| 既存回帰・成功指標 | 既存試験維持、両形式・空・Unicode・入力失敗・引数競合をspecと照合 |

specの環境条件、NFC追加禁止、JSONのASCIIエスケープ、空結果、重複指定、不正先行値、オプション名略記、値完全一致、型・choices競合、helpとの順序、InputError、README例実行まで対応する。spineは全シナリオの転記ではなく、共有契約とspec参照で検証先を固定している。要件の欠落・矛盾は認めない。

## 6. Brownfield・技術の照合

- 実コードはCLIがparse→top下限検査→FileSource→tokenizer→count/top→formatter→stdoutを合成する構成。追加の接続先と所有権はこれに沿う。
- `top_words` は `(-count, word)` をキーとした非破壊ソート、tokenizerは `\w+` とcasefold、formatterは入力順のtext/ASCII JSONであり、spineの現状記述と一致する。
- FileSourceはUTF-8読込みとOSError/UnicodeDecodeErrorのInputError化を持ち、AD-102の維持対象と一致する。
- `pyproject.toml` の0.1.0、実行依存なし、setuptools下限、pytest未固定、Python対応版未指定は現物と一致する。READMEも既存見出し・説明から成り、新規「使い方」節の設計と矛盾しない。
- Python公式のargparse・組込み型ページを独立取得できた。取得時のページタイトルはPython 3.15.2 documentationだったが、これは当該プロジェクトの実行版・サポート版・採択版の証拠ではない。spineもその区別を明記している。
- 新規技術採用や「最新版への更新」という判断はないため、既存依存の非厳密固定を理由に今回の設計を止める必要はない。

## 7. 運用・環境の網羅性

運用領域は黙殺されていない。ローカル単一プロセス、メモリ内値、入力読取りのみ、結果stdout・診断stderr、DB/ネットワーク/サービス/認証/永続設定の非導入がStructural Seedにある。配布・対応環境・CI、ホスティング・プロバイダー・環境分割・監視・性能は、親のDeferredを継承し再検討条件を記す。今回の色と文字出力の試験条件はAD-103で決定済みである。feature altitudeの要求に対して必要十分で、不要な運用基盤を追加していない。

## 実施限界と後続確認

argparseの境界順序を独立したインメモリ実験で追加照合しようとしたが、`python3 -c` は実行ポリシーにより承認不可として拒否された。回避のための設定変更やコード生成は行っていない。したがって境界挙動の実行確認を本レビューの成果として主張しない。判定は文書・コードの読解と契約整合に基づく。

既存コードにはまだ`--sort`と`order_words`が存在しないが、文書工程であるため所見にはしない。後続工程ではAD-103とspecの条件下で実装・単体試験・subprocess試験・README例実行を行い、その実測に基づいて受入を判断する。今回のレビューPASSで代替してはならない。

## 所見の処置

要修正所見なし。autofix / discuss / defer / ignoreとして処置すべき指摘はない。spine本文の修正は不要である。
