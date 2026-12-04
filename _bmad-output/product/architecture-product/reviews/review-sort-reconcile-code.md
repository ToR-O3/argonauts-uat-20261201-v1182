# 並び順選択 — 製品architectureの入力照合レビュー

## 結論と範囲

製品spineの今回差分（AD-10、AD-2の段間境界、AD-7/AD-8の接続、FR-22〜26の対応表、Deferred、OQ-6）を、指定された全入力の本文・コード・試験定義に照合した。**今回の設計契約を欠落させる転記漏れ、現行コードとの動作契約の衝突、C-01〜03の適用漏れは検出しなかった。** 詳細を下位ADへ委譲している箇所は、その参照先まで確認した。

ただし、公開spec・feature spineの原文ずれ、およびPhase10の合格表示と未受容本文の不整合は現存する。製品spineはこれらを限定読み替え・OQ-6として保持しており、解消・受容済みとはしていない。本レビューも受容しない。

- 作業root: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/plugin-data/agent-plugin-argonauts-55aeafc7/line/r-45d9515f/work`
- 対象spine: `_bmad-output/product/architecture-product/architecture-product.md`（以下「製品spine」）。現行本文と`git diff`で今回変更を特定した。
- 手法: 文書とコードの静的な入力照合、分岐・境界・参照先の追跡。一般的な文章校正や件数を満たすための指摘追加は行わない。
- 実行境界: 機能試験・全回帰・公式freshness照会は再実行していない。以下の成功件数は保存検証の引用であり、本レビューの実行結果ではない。
- 変更境界: 本レポートのみを作成。spine、コード、README、spec、回答、検証/UAT原文は変更しない。

## 全入力ごとの反映・欠落確認

行番号はレビュー時の現物に基づく。feature spineは `_bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md`、公開specは `openspec/specs/result-ordering/spec.md`、Phase10文書は `.planning/phases/10-r-45d9515f-wordfreq-sort-count-word-2-top-arg/` 配下を指す。

| 入力 | 照合した内容・現物根拠 | 製品spineへの接続 | 欠落・差異の判断 |
| --- | --- | --- | --- |
| feature spine AD-101、継承規則（L32–49） | CLI単独合成、純粋な`order_words`、top後一回、countはコピー、wordはUnicode辞書式、非破壊、top API維持 | AD-1/AD-2、AD-10 L164–166 | 必須契約の欠落なし。 |
| feature spine AD-102（L51–55） | choices/store/default、完全一致値、有効反復の最後、不正値救済禁止、help左右優先、値欠落、parse違反とtop下限、入力失敗1 | AD-10 L170の直接記述とAD-102への委譲、AD-3 | 診断の部分文字列・終了値は製品に重複転記せず下位参照で保持。欠落扱いにしない。 |
| feature spine AD-103・Deferred・OQ（L57–61、L105–114） | 共通リスト、既存形式、help/README、旧本文保存、両例bytes、NO_COLOR/FORCE_COLOR/UTF-8、内部未検証modeの範囲外 | AD-10 L168–172、AD-2、Deferred L244 | 必須詳細は参照で保持。「割合なしのみ」「README既存節へ追記」はC-01/C-03で限定読み替え。未実装記述は設計当時の記録として扱う。 |
| 公開spec（L9–175） | 再現条件、既定/count互換、Unicode・数字・分解形、top先行・同数境界・既定10・過大/不正、両形式/空結果、引数・入力失敗・反復/省略名、help、README | AD-2、AD-10とfeature AD-101〜103参照、AD-3、Deferred | 全Requirementの経路を確認。原文の新規フィールド禁止L75と節新設L165/175はそのまま残り、製品L168/172が回答の範囲だけ読み替える。原文整合済みとはしない。 |
| `.argonauts-line/framework-answers.json` G2（L34） | C-01既存割合列/キー、C-02省略/countの頻度順と同じ集合のword順、C-03既存日本語使い方へ追記・旧本文保持 | AD-10 L168、L172、FR-26対応表L232 | 三回答とも明示反映。研究用一時JSONの配置/削除指示は作業手続であり、製品実行アーキテクチャへの未転記を欠落としない。 |
| 同回答 I1（L40–68） | E-10-01〜05、P-10-01/02、help/README文意をmanual-onlyとし、動作成功と人の受容を分離 | OQ-6 L284–292 | 対象も非受容の意味も保持。受容指示には読み替えていない。 |
| `wordfreq/__main__.py`（L73–118、L121–168） | 既存percent専用parser、sort store/choices/count既定、版先行、parse→top→min-count→空FILE→除外→入力、全Counter分母→filter→top→order→同じformatter | AD-1〜3、AD-7/8、AD-9/10 | 新parser・新事前走査を増やさない記述と一致。L164でorder一回、L166でpercent時のみtotal keyword。欠落なし。 |
| `wordfreq/aggregator.py`（L21–35） | filterの新Counter、topの`(-count, word)`選択、wordのみsorted、countは`list(pairs)` | AD-2、AD-8、AD-10 | 型・所有・非破壊・選択と表示の分離が一致。未知modeもコピーへ落ちるが、CLIで検証済みmodeという前提とDeferredの範囲外指定があるため、新しいエラー契約は要求しない。 |
| `wordfreq/formatters.py`（L5–29） | 入力順走査、非percent二列/二キー、percent三列/三キー、整数half-up、ASCII JSONと末尾改行、空結果 | AD-2、AD-9、AD-10/C-01 | 再ソートなし、割合の列・キーと分母を変えない契約に一致。sortメタデータ追加なし。 |
| `README.md`（L5–94、L96–126） | 既存日本語使い方内の結果順小見出し、既定count/両mode/top後、旧頻度順の適用限定、割合保持、両原文コマンドと期待bytes、新規fixture保護・自作のみ削除 | AD-10 L168/172、FR-26対応表 | 既存節への追記と説明・両例を確認。保護/cleanupの細部は製品spineに逐語転記されていないが、現READMEと試験に存在し、今回のsort段契約の欠落ではない。旧本文保存の根拠は下記試験の独立literal比較。 |
| `pyproject.toml`（L1–14） | setuptools backend、wordfreq 0.1.0、実行依存なし、dev pytest未固定、明示package | Technology Baseline L191–201、AD-10の既存構成維持 | 新技術・依存・版固定・対応保証を追加していない。欠落なし。作業Python版の実測は本レビューでは行っていない。 |
| `tests/test_aggregator.py` sort群（L251–339） | top既存契約、countの受取順コピー、word順、空/単語/重複/Unicode/巨大整数、I/O禁止・別list・状態分離 | AD-2、AD-10、feature AD-103参照 | API契約の試験定義あり。巨大整数・重複の試験細目を製品に列挙しないことは欠落でない。試験は未実行。 |
| `tests/test_cli.py` sort群（L17–830、L840–844） | README旧literal/保持の正負対照、両例実行・安全対照、連続main、選択/Unicode/省略bytes、help・引数・parser・入力/除外失敗・版優先、割合込み合成 | AD-10とfeature AD-103、AD-3、AD-9 | 省略/count/word、両形式、percent有無、同じ選択集合・同じorder結果identity・一回呼出し・全Counter分母のassertionを確認。欠落なし。 |
| `tests/test_cli.py` 既存機能とのsort接続（L1371–1459付近、L2245–2329、L2332–2367、L4043–4058） | percentのtotal取得順とorder、min-count/filter→top→order、終端時の取得・下流禁止、既存頻度順/topの固定期待値 | AD-7/8の今回接続変更、AD-9/10、AD-3 | 新sort群だけでなく既存合成への接続も確認。選択例が同順になる試験は、逆順になるsort合成例L747–830で補完される。 |
| `10-VERIFICATION.md`（L39–63、L68–99、L139–156、L219–227） | 11/11、親隔離1900件と独立named227件の区別、手動8項目、passed/human_needed不一致、C回答適用 | OQ-6 L286–292、AD-10 L168 | 必須の受容境界は保持。独立227件、旧Phase09 probe失敗、公式key-links未検出など補助証拠の細目は製品には省略される（下記参照）。 |
| `10-UAT.md`（L2、L15–62） | complete、各result pass、total/passed 8・pending0と、マージ時案内/このパートで受容しない旨の併存 | OQ-6 L286–292 | 表示の片側だけを採用せず不整合を正確に保持。欠落なし。手動8項目を本レビューでpassにはしない。 |

## 差分を横断した確認

1. **選択と表示の責務は切れていない。** 製品AD-2の旧`top_words → formatter`を`top_words → order_words → formatter`へ分割し、AD-7/AD-8にもorderを挿入している。現main L161–166と一致する。countモードは内部API自体で頻度順へ再ソートせず受取順を保つため、topの責務と混同していない。
2. **割合は単なる後処理の合成として保持される。** AD-9の全Counter由来N、AD-2のkeyword-only total、AD-10の同じ集合/件数/順序のみ変更が接続する。C-01を反映したREADME L73、formatter L10–29、合成試験L747–830が同じ契約を示す。
3. **旧頻度順規範の読み替えは限定的。** C-02はtop選択をword順にする許可ではない。製品L168はtopの頻度選択を維持し、省略/countの表示だけを旧規範へ結び、wordは同じ集合の表示順としている。
4. **エラーと終端をsortが横取りしない。** AD-10は新規事前走査を禁止し、version先行・percentのみ厳密名・既存下限/取得順を保持する。値不正とhelp、欠落、型/choicesの左先行、入力失敗1はfeature AD-102と公開specに残り、現parserおよび試験定義とも一致する。
5. **能力番号と保留の境界は保たれる。** FR-22〜26の対応表がFR-101〜105を置換しない旨、内部未知modeを外部公開しない範囲、OQ-4/OQ-5を解除しない旨がある。AD-10の`[ADOPTED]`をPhase10人間受容の完了とは読まない。

## 残存差異・省略された証拠の扱い

### R-01 — 原文のpercent/README契約は未整合のまま

- **場所:** feature AD-103 L61、公開spec L75/L165/L175、製品AD-10 L168/L172。
- **条件:** 下位原文だけを読むと、percent時の既存percentageも禁止する、または日本語使い方見出しを重複新設する、と解釈し得る。
- **現存するガード:** 製品spineがC-01/C-03の限定読み替えと未修正原文であることを明記。現code/READMEは回答側と一致する。
- **影響/処置:** 下位単独消費時の誤読余地は残るが、今回の製品spineへの入力反映漏れではない。回答と併読し、原文は修正しない。

### R-02 — 検証/UATの合格表示は人間受容の根拠にできない

- **場所:** VERIFICATION L4とL68/L225、UAT L2/L19–54とL62、製品OQ-6。
- **条件:** metadataや各resultだけを機械的に採用すると、manual-onlyが受容済みに見える。
- **現存するガード:** 保存I1回答と製品OQ-6が、edge5件・禁止事項2件・文意1群を未受容として維持する。
- **影響/処置:** 受入・公開承認・対応保証を推定しない。本レビューは分類nullや禁止事項unresolvedを解除せず、原記録を変更しない。

### R-03 — 独立named試験と補助診断の細目は製品spineでは要約される

- **場所:** VERIFICATION L115–126/L139–173/L210–215、製品L286。
- **省略内容:** 親回帰1900件とは別の独立named227件、公式key-linksの文字列検出失敗と実配線による補完、Phase09旧probeの旧OpenSpecパスによるENOENT、evaluation-scopeのdegraded、Nyquist部分状態。
- **判断:** 製品は11/11と親1900件を保存報告の引用として記録し、再実行や全面的な検証ツール成功を主張していない。補助診断を製品に全転記する必須要件はなく、設計契約の欠落とはしない。ただし検証証拠を再利用する担当は原報告を確認し、1900件を本レビューの成功件数やfreshness証明へ転用しない。これらの補助結果自体は本レビューで再検証していない。

### R-04 — 下位spineの旧change参照と未実装表現は履歴のまま

- **場所:** feature sources L15、Deferred L107、OQ L114、製品L172。
- **条件:** 下位spineの旧参照や「まだ実装・実試験していない」を現状そのものと読むと、公開specや現行APIと食い違う。
- **現存するガード:** 製品は公開正本を直接参照し、未実装表現を設計当時の記録として扱う。現物codeと試験定義は実装済みAPIを示す。
- **影響/処置:** 履歴記述と現状を区別する。下位原文保守やarchive内容の同一性確認は本レポートの変更/検証範囲ではない。

## 最終判定

**入力照合として、製品spineの今回変更に必須情報の追加修正は要求しない。** 指定入力を未読のまま省略した項目はない。詳細参照による保持と、製品アーキテクチャへ転記しない補助証拠を区別して上記へ記録した。

これは設計記録の整合性レビューであり、機能試験合格・人間受容・原文不整合の解消・freshness・マージ承認・Python/OS/配布保証を認定するものではない。OQ-6と既存OQ-4/OQ-5は維持する。
