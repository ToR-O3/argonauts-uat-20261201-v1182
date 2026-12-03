# Reviewer Gate — good-spine rubric walker（割合表示の製品spine更新）

## 判定

**PASS（現状設計記録のReviewer Gate rubric）。対象spineに修正を要求するCritical／High／Medium／Lowの所見はない。** 実際の独立実装の分岐点はAD-1〜AD-9で拘束され、受容待ちと範囲外は明示的に隔離されている。これは機能試験合格、Phase09完了、人間受容、現在のverification freshnessを認定する判定ではない。

### 上位所見

1. 分母を短語・FILE除外後かつmin-count/top前の全Counterから得る責務、別値totalによる伝達、共通整数丸め、形式別表現、無指定bytes維持をAD-2／AD-8／AD-9が固定する。割合機能の独立実装で最も割れやすい接続点を覆っている。
2. AD-1〜AD-9はいずれも所有境界・順序・型・禁止操作または判断主体を持ち、コード読解／契約照合で違反を特定できる。AD-7は条件付きで、OQ-4の採択を既成事実化していない。
3. Deferredは受入詳細化・新しい環境保証・追加機能を対象にする。現在の共有境界は保留せず、仕様差が生じた場合はSofiaによる横断整合と契約更新を要求するため、下位の独自判断による互換性分岐を許していない。
4. ローカル単一プロセス、読取り専用入力、一過性メモリ、永続DB／外部API／常駐サービスなしを記録し、配布・環境・インフラ・運用も明示的にDeferredへ分類している。運用環境dimensionの沈黙はない。
5. Phase09のpassed／本文human_needed、およびUAT complete・7 pass／本文全件未受容の不整合をOQ-5へ保持する。設計記録の採択と受容を分けており、この不整合自体を本spineの修正要求として重複計上しない。

## 対象と実施範囲

- 対象：`_bmad-output/product/architecture-product/architecture-product.md`（以下spine、全256行）。
- 公式rubric：`bmad-architecture/references/reviewer-gate.md` のgood-spine checklistを使用。担当はrubric walkerのみであり、他レンズを含むGate全体の集約判定は行わない。
- 入力：製品PRD、割合feature PRD、割合feature spineを全文読解。現行`wordfreq/__main__.py`、`sources.py`、`tokenizer.py`、`aggregator.py`、`formatters.py`、`versioning.py`、`pyproject.toml`を読解した。
- Phase09 UATを全文、VERIFICATIONのpassed・human_needed・手動pending・動作記録箇所を検索で照合。独立コード入力突合レビューも補助参照したが、本判定は対象本文・要求・現行コードの照合に基づく。
- 公式lint指摘0、独立入力突合2系統PASSは親からの提供済み前提。本レビューでlint／入力突合を再実行した結果とは呼ばない。
- 機能試験、CLIの実行、build/install、line check、freshness照会、受容操作は行っていない。変更はこのレビュー新規作成のみである。

## good-spine checklistの判定

| 公式観点 | 判定 | 根拠と反証確認 |
| --- | --- | --- |
| 下位の実際の分岐点を固定し、見落とさない | PASS | spine:61–153。合成、依存、型、正規化・計数・順序・直列化の所有、I/Oと終了、版分離、除外、短語、min-count、割合を分担。割合では分母の位置、Counter/pairs非拡張、共有丸め、両形式、厳密フラグ、旧省略受理、version優先、空結果、未指定互換まで固定。helper名等は互換性に影響しない実装詳細である。 |
| 各ADのRuleがenforceableでPreventsに効く | PASS | 下記AD別評価のとおり。個々の所有主体、関数境界、順序、禁止操作、判断待ちが明示され、単なる推奨文に留まらない。 |
| Deferredが二つの下位単位を互換性のない選択へ導かない | PASS | spine:95,211–218。FR-1〜4の受入条件は後続具体化対象だが、境界・型・所有は拘束済み。現状と異なる前提はSofiaの横断要求整合後に契約更新する。環境保証は追加しない。版のsource/wheel分類、短語接続、割合分母・精度は保留対象から除外されている。 |
| named techの現行性・適合を確認する | PASS（既存基盤の継続） | spine:172–182、pyproject:1–14は既存0.1.0、setuptools>=61、未固定pytest、実行依存なしを一致して記録。新規採択や最新版保証はない。本レビューでも公式Python 3.14のargparse/json文書を取得し、配信タイトル3.14.10を確認。作業版3.14.9との区別を維持する。過去のWeb確認実施そのものやPython対応範囲を新たに保証しない。 |
| brownfieldを追認し矛盾しない | PASS | main:7–11,116–162、aggregator:7–28、formatters:5–29が合成・計数・選別・total・共通丸め・無指定呼出しと一致。sources/tokenizer/versioningも独立した取得・正規化・版境界を維持。試験未実施のため、実行上の全ケース合格を意味しない。 |
| 入力ticketの要求を全て覆う | PASS | 製品PRDのFR-1〜21、RULE-1〜3をspine:184–209に全対応。割合feature FR-101〜105は製品FR-17〜21へ別番号のまま接続。目的・利用者・成功基準・対象外・OQ-4／5もAD-4、Deferred、Open Questionsに保持。下記要求対応表参照。 |
| 継承する親ADを弱めない | 非該当／整合PASS | このinitiative spineに上位spineはない（spine:57）。割合featureが継承する本書AD-1〜4に対しても、AD-9は下位同士のimport、Counter拡張、formatter再集計、受容代行を導入しない。下位の設計当時の旧changeパスは現行公開仕様・archiveを上位で案内し、現在の依存先と混同しない。 |
| 高度が所有するdimensionを全て分類する | PASS | ドメイン／分割／データ／状態／I/O／失敗はAD群、実行・永続性・外部接続はStructural Seed、技術はBaseline、配布・OS/Python・CIはDeferred。ホスティング、provider、環境分割、監視、可用性、性能、保持・規制もDeferredに明示。受入試験用ローカルCLIに不要なサービス運用契約を創作していない。 |

## AD別のenforceability

| AD | 検査できる拘束 | 防ぐ分岐と評価 |
| --- | --- | --- |
| AD-1 | CLIのみ合成、下位相互importとCLI依存禁止、変換段I/O禁止、版境界独立 | importと呼出し構造で判別可能。能力別の再実装やformatter再集計を防止。PASS。 |
| AD-2 | 段間型、正規化／計数／順序／直列化の単一所有、非破壊、プロセス共有状態禁止 | 明示表とAPIで検査可能。既存値の記録と規範の区別は:95に明記され、変更時の横断更新を必須とする。PASS。 |
| AD-3 | 引数検証・stream・終了のCLI所有、除外→入力→整形→stdout、失敗時stdoutなし | mainの順序・例外経路で追跡可能。一般の入力失敗1と除外失敗2はAD-6で役割別に具体化され、矛盾しない。PASS。 |
| AD-4 | 現工程で既存コード等を変更しない、詳細化・実試験前の完了扱い禁止、判断はSofia／依頼者へ残す | 工程境界と根拠の有無で判別可能な統治契約。自動的に人の受容を生成する仕組みではない。PASS。 |
| AD-5 | resolve_versionとVersionErrorのみを境界化、版分岐以外で取得しない、版を頻度データへ混入させない | main/versioningと参照feature契約に追跡可能。source/wheel分類を独自緩和できない。PASS。 |
| AD-6 | 専用取得と行正規化、共通casefold、正規化済み集合を別引数、計数前除外、除外失敗2 | sources/tokenizer/aggregator/mainを横断照合可能。入力語抽出の再利用による行意味の破壊やtop後除外を禁止。PASS。 |
| AD-7 | casefold後len>=2のみの遅延選別、count前接続、既存parser統合、数字も同条件 | aggregator/mainと照合可能。任意指定方針は未確認OQ-4に従うと限定し、ADOPTEDへ昇格させない。G2省略形回答をOQ-4承認と混同しない。PASS（条件付き契約）。 |
| AD-8 | 閾値以上の新Counter、filter→top、既定1、標準int/parser、検証順、help/READMEの共通契約 | aggregator/mainおよび参照featureへ追跡可能。filter後の候補補充、破壊的変更、独自整数変換を禁止。PASS。 |
| AD-9 | 全CounterのNを選別前に取得、pairsとkeyword-only total、共通整数helper、形式契約、厳密percent、無指定既存呼出し | main:153–160とformatters:5–29で直接照合可能。空pairs時helper未使用を明示し、正N・表示なしも覆う。下位AD-101〜103と整合。PASS。 |

## 要求の全網羅

| 製品要求 | 主な契約／引継ぎ |
| --- | --- |
| FR-1 入力取得 | AD-1〜4、Deferredの不存在・読取不可・UTF-8・件数指定の具体化 |
| FR-2 集計 | AD-1／2／4、Counter、空頻度結果 |
| FR-3 上位選択 | AD-1〜4、top境界、詳細受入条件の引継ぎ |
| FR-4 text/json | AD-1〜4、両formatter、空結果・形式の受入具体化 |
| FR-5〜6 版と案内 | AD-3〜5、独立版分岐と静的help、版feature参照 |
| FR-7〜9 FILE除外と案内 | AD-1〜4／6、専用取得、共通正規化、計数前適用、help/README |
| FR-10〜12 短語・数字・help | AD-1〜4／6／7、固定2、数字同条件、OQ-4維持 |
| FR-13〜16 min-count・top・案内 | AD-1〜4／8、新Counter、既定1、先行選別、help/README |
| FR-17 ↔ feature FR-101 | AD-9、値なし完全一致percent、既定無効 |
| FR-18 ↔ feature FR-102 | AD-2／9、全Counter基準、text固定2桁、共通half-up |
| FR-19 ↔ feature FR-103 | AD-2／9、同じ分母・精度、JSON数値percentage |
| FR-20 ↔ feature FR-104 | AD-2／3／9、未指定時の呼出し・bytes・既存失敗経路維持 |
| FR-21 ↔ feature FR-105 | AD-3／9、filename不要の静的help、%の安全表示 |
| RULE-1〜3 | AD-4、現状記録と承認の区分、Sofiaによる受入具体化、未決事項の引継ぎ |

feature PRD Developer experienceの空結果、丸め境界、合計補正、JSONキー・型・単位、text列順、微小値表現もAD-9:149と参照feature AD-102で具体化済み。不要とされた別桁数・実行時切替を要求へ復活させていない。SM-102に対応する無指定互換は規範として保持するが、本レビューで回帰試験を実行したとは主張しない。

## 受容・保留事項の扱い

### OQ-4 — 既存の未確認仮定（修正要求ではない）

製品PRD:162,176とspine:127,236,240が同じ任意指定／未指定互換の採用判断を保持する。固定2文字と数字算入は再決定しない。既存実装の存在や過去の試験結果から承認を推定しない。**取扱い：defer to existing open item。** 旧Phase04〜07の保存未受容を今回の設計記録更新の新たな停止理由にしない。

### OQ-5 — Phase09の状態表示と未受容本文の不整合（修正要求ではない）

実読した`09-UAT.md:2,21–57,61–64`はcomplete／7 pass／pending0である一方、:70,74は全件未受容・human_needed停止を記録する。`09-VERIFICATION.md:4–5`はpassed／10/10、:72–73はhuman_needed／手動7件pendingである。spine:248–256は両面を併記し、E-09-01〜05とP-09-01/02を依頼者判断へ残す。**取扱い：defer to existing OQ-5。** どちらかの表示を正として選び直したり、受容記録を修正したりしない。

AD-9のADOPTEDとspineのstatus: finalは設計契約の記録状態であり、AD-4およびOQ-5の明示的制限の下では人間受容済みを意味しない。機能の検証記録、文書Gate、本当の受容を別々に扱う現在の記述は妥当である。

### 技術・運用面の残余リスク

Percent parserは現行コードでargparseの非公開`_get_option_tuples`を拡張する。Python版間互換性は本レビューから保証しない。ただし現在の共有外部契約は固定され、Python対応範囲はDeferredであり、今回新しいサポート範囲を採択していない。このため現段階で新規spine修正を要求しない。対応版を要求化したときに互換性確認へ含める。

## 指摘と処置

- **Critical／High：なし。**
- **Medium／Low：なし。**
- Autofix：なし。対象の編集は行わない。
- Discuss：新規の設計判断は不要。OQ-4／OQ-5は既存の判断待ちとして維持。
- Defer：上記既存open itemsと既存Deferredを維持。
- Ignore：入力の合格表示だけによる受容推定、要件にないサービス運用・環境保証の追加要求は採用しない。

## 確認に用いた公式技術文書

- https://docs.python.org/3.14/library/argparse.html#allow-abbrev
- https://docs.python.org/3.14/library/json.html

いずれも本レビューで取得成功し、配信タイトルはPython 3.14.10 documentation。既存標準ライブラリの継続利用と文書上の版区分を確認する補助証拠であり、依存更新・最新版採用・対応範囲の決定ではない。

## 結論

**現状設計記録としてPASS。spine変更要求なし。** OQ-4未確認とOQ-5の受容記録不整合は意図通り残る。割合の技術契約を再決定せず、文書レビュー合格から機能試験・Phase完了・人間受容へ昇格させない。
