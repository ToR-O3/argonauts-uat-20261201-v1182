# 割合表示・製品architecture入力突合レビュー

## 判定

**PASS（静的な入力突合の範囲）**。今回の製品spine更新に、修正を要する契約脱落・コードとの矛盾・新たな受容／対応保証の過剰主張は認めない。AD-1〜AD-8の既存方針を保持し、AD-9とFR-17〜FR-21への接続が追加されている。

これは機能試験の新規合格、Phase09の受入完了、verificationの現在のfreshnessの認定ではない。**入力記録にあるpassed/本文human_needed、およびUAT complete・7 pass/本文未受容の不整合は未解消であり、OQ-5の明示判断待ちを維持する。**

## 対象・方法

対象：`_bmad-output/product/architecture-product/architecture-product.md`。

指定の割合feature spine、公開OpenSpec、`wordfreq/__main__.py`、`wordfreq/formatters.py`、`wordfreq/aggregator.py`、`pyproject.toml`、Phase09のVERIFICATION/UAT、`.argonauts-line/framework-answers.json`を全文読解した。製品spineのHEAD対作業木差分を読み、既存契約の保持と追加契約を照合した。補助として製品PRDのOQ-5周辺とarchive版割合仕様も読解した。

契約に対する反証確認と境界経路の突合を行った。文書の書換え・文章校正は対象外。機能コードや試験は実行していない。以下の行番号は今回読解した作業木に対するもの。

## 契約の照合

| 観点 | 製品spine | 入力根拠と結果 |
| --- | --- | --- |
| 合成・所有境界 | AD-1:61–74、AD-2:76–95、AD-9:143–153 | feature AD-101:42–56、main:7–11,153–161。CLIのみが段を接続し、Counterとpairsを別に保持する。formatterへ渡すのはpairsと任意totalのみ。下位段間の新規import、本文／Counterのformatter渡しはない。 |
| 分母の位置と意味 | AD-2:92、AD-9:147 | main:153–158。正規化後に任意短語選別、除外集合付きcount_words、全Counterのsum、filter_counts、top_wordsの順。短語・FILE除外後かつmin-count/top前の全出現回数であり、種類数や表示件数合計ではない。feature AD-101:46、公開spec:41–50、VERIFICATION:81,89–90と整合する。 |
| 既存データと非破壊 | AD-2:89–93、AD-8:137、AD-9:147 | aggregator:14–28。count_wordsはCounter、filter_countsは新Counter、top_wordsはソート済みpairsを返す。割合はこれらの返り値へ追加されず、formatters:10–29もpairsの順序・語・件数を保持する。 |
| 共通丸め | AD-9:149 | feature AD-102:58–62、formatters:5–7,16–17,26–27、公開spec:41–67。同じ整数helperでhalf-upを確定する。float化はJSON用の確定後q/100のみで、丸め前float化や偶数丸めではない。各語の独立丸め、合計補正なし、微小値の文字列置換なしも維持する。 |
| text出力 | AD-2:93、AD-9:149 | formatters:10–18、公開spec:69–81。件数・固定2桁百分率%・語の順でタブ区切り、各行LF。見出し・合計行なし。無指定時は既存2列経路。 |
| JSON出力 | AD-2:93、AD-9:149 | formatters:21–29、公開spec:83–102。キー順はword/count/percentage、割合は百分率単位の数値。ensure_ascii=Trueと末尾LFを維持する。100.0や0.0を許容し、数値トークンの末尾ゼロ固定を要求していない。 |
| 空結果の両経路 | AD-2:93、AD-9:149 | formatterのfor／内包表記は空pairsでhelperを呼ばない。公開spec:104–112のN=0の空入力に加え、min-countで全表示語が落ちた正のN・空pairsも扱える。VERIFICATION:91,151の保存記録とも整合する。 |
| formatter APIと未指定互換 | AD-2:92、AD-9:147 | feature AD-101:46、formatters:10,21、main:157,159–160、公開spec:114–127。keyword-only totalの既定None、指定時だけtotal=N、未指定時は従来の1引数呼出し。既存bytesの維持を契約として引き継ぐ。ただし本レビューで変更前bytesとの実行比較をしたという意味ではない。 |
| percentのみの厳密名 | AD-9:151 | feature AD-103:64–68、main:73–78,108–112,133–134、公開spec:27–34。parser subclassは同じ単一parserの候補からpercent省略候補だけを除く。別parserによる二重解析や全体allow_abbrev=Falseは導入していない。完全一致は通常のargparse actionで処理し、値付き指定は値なしactionとして拒否する。 |
| 既存の優先と失敗 | AD-3:101、AD-6:119、AD-8:139、AD-9:151 | main:14–20,116–152。versionは最初の--より前の完全一致で先行終端。通常解析後はtop下限→min-count下限→空除外FILE→除外取得→入力取得。除外失敗2、入力失敗1、結果の出力は整形後。公開spec:23–39の契約を落としていない。 |
| 静的help | AD-9:151、FR-21:208 | main:108–112、公開spec:129–142、feature AD-103:68。store_trueで既定False、全計数語の出現回数分母・小数2桁・text/jsonを案内し、%%でargparseの書式展開に対応する。filename不要のhelpとpercent付きhelpは同じparserの終端actionに委ねる。 |
| 能力番号と委譲 | scope/binds:7,11、Capability Map:204–208、AD-9:153 | feature FR-101〜FR-105に対して製品FR-17〜FR-21を対応付け、下位番号を置換しない。詳細契約はfeature AD-101〜103と現行公開specへ明示委譲する。全scenarioを上位へ重複掲載しないこと自体は脱落ではない。 |
| 技術基盤・範囲 | Technology Baseline:172–182、Deferred:214–218 | pyproject:1–14の0.1.0、setuptools>=61、実行依存なし、未固定pytest、配布packages指定と一致。割合のための新依存、精度／分母切替、README追加要求、OS/Python対応・配布保証は追加していない。 |

## AD-1〜AD-8の保持

HEAD対作業木の差分では、AD-1〜AD-8の番号・既存の責務・採用状態を維持している。

- AD-1〜AD-4は主に新FRへのbind拡張であり、合成所有、非破壊、失敗のCLI所有、設計と受容の分離を弱めていない。
- AD-2の既存段間表は保持し、formatter向けtotalの別値境界と割合あり／なしの表現説明を追加している。既存のword/countデータ契約を置換していない。
- AD-5〜AD-8の本文に今回の割合更新による変更はない。版、FILE除外、短語選別、min-countの優先・責務を維持している。
- AD-7に新たな[ADOPTED]は付いていない。OQ-4、既存Phase04〜07の未受容記録を勝手に解除していない。
- AD-9の[ADOPTED]は設計上の契約採択の表示として読める。AD-4およびAD-9末尾・OQ-5が受入未了を明示しており、これを手動7件の受容済み宣言とは読まない。

## 記録不整合・人間判断の扱い

### 1. VERIFICATIONのpassedとhuman_needed

`09-VERIFICATION.md:4–7`はstatus: passed、10/10、behavior_unverified: 0を記録する。一方、同:46–67には手動確認7件が残り、同:72–73,273–296はhuman_needed・未受容・自動昇格禁止を明記する。

製品spine:248はこの両面を並記し、10/10と隔離回帰1425成功を既存報告の引用として扱う。1425は元報告:153–162の親工程実行であり、本レビューや製品spine更新工程の再実行結果としていない。**入力の不整合は存在するが、製品spineで隠蔽・解除してはいない。**

### 2. UATのcomplete・7 passと全件未受容

`09-UAT.md:2,11,17–66`はcomplete、各7件のpass、total 7／passed 7／pending 0を表示する。他方、同:70,74は7件全て未受容、human_neededで停止とする。同:15の「マージで確認」という案内だけでは、今回の入力から実際のマージと個別受容の完了を確認できない。

製品spine:248–254は両面を記録し、E-09-01〜05とP-09-01/02をOQ-5へ残す。検証報告とUATの二つの矛盾を一方の合格表示で打ち消していない。

### 3. 保存回答とOQ-5

`.argonauts-line/framework-answers.json:17–29`は旧未受容を残したPhase09着手許可と、過去の確認を今回の停止理由にしない補足。同:35–63はmanual-onlyで進め、動作成功と人の受容を分離する指示であり、Phase09の7件受容の明示回答ではない。

製品spine:252–256と製品PRD:150–152,177は同じOQ-5の対象・選択肢・保留方針を共有する。受容判断は依頼者へ残し、null、unclassified/unresolved、禁止事項のunverified等を機械判断で解除しない。母集団確率や意味的重要度としての誤宣伝、未承認の環境・配布・受容保証を認めない。回答済みの分母と2桁を再決定する問いに拡張していない。

**取扱い：OQ-5を維持。Phase09の受入／記録整合は未了。既存記録を編集せず、今回の設計記録更新の妨げとも混同しない。**

## 旧参照と境界条件の確認

- feature spine:15はarchive前のchangeパスを参照するが、製品spine:48,153は現行公開specと保存版を明示する。archive版も実在し、本文の要求・scenarioは公開版と対応する。旧参照は下位文書の保守課題として扱い、製品spineの現行依存先の欠落とはしない。
- feature AD-102:62の空pairs・N=0の例示だけに限定せず、製品AD-9は正のNでも表示なしとなるmin-count合成を明示する。これは現行formatterとVERIFICATIONの保存記録に一致し、矛盾する拡張ではない。
- prefix拒否の記述は通常のオプション解析文脈に適用する。version先行終端と--以後のfilename文脈は既存契約として保持されており、単なる文字列一致で全argvを事前拒否する契約へ変更していない。
- total=0で非空pairs等のCLIが生成しない不正formatter引数に、新しい検証要件を創作しない。非空pairsの正のNと0<c≤Nという呼出し側前提はAD-9:149に明記されている。

## 修正要求としての指摘

```json
[]
```

既存入力の受容記録不整合は上記のとおり存在するが、今回の製品spineは既にOQ-5へ正しく移管しているため、重複するspine修正要求は出さない。契約脱落を再点検しても、根拠のない指摘や件数合わせの改善要求は追加しない。

## 実施範囲・制約

- 実施した確認はファイル読解、カスタマイズ解決、git status／対象spineのgit diffによる静的確認のみ。pytest、CLI機能試験、line check、freshness照会、phase完了・受容・マージは実施していない。
- 技術節の過去のWeb確認日時や配信文書版の調査過程は今回追試していない。pyprojectと現行コードとの整合を確認したもので、過去のWeb取得そのものを新たに認証しない。
- 補助skill `verification-before-completion` の読込みは現在パートのスコープガードに拒否された。設定変更・迂回はしていない。入力読解と実際に成功したgit差分を確認根拠とし、未実施の検査を合格扱いしない。
- 作業開始時から複数の変更・未追跡ファイルが存在する。本レビューは本ファイルのみを新規作成し、製品spine、コード、公開仕様、feature文書、VERIFICATION/UAT、保存回答、既存作業木の変更には手を加えていない。
