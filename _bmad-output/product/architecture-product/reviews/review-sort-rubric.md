# 並び順更新 — Reviewer Gate / good-spine rubric walker

## Verdict

**PASS（文書の整合性Gate。非阻害の明確化提案1件）**。

initiative以下で分岐し得る選択集合・表示順・割合投影・README配置は、AD-1〜AD-10と保存回答の限定適用により固定されている。今回のAD-10 / FR-22〜FR-26について、既存ADを弱める変更、共有境界のDeferredへの退避、現行コード・製品PRDとの阻害的な不一致は検出しなかった。これは機能試験合格・人間受容・リリース承認の判定ではない。OQ-4 / OQ-5 / OQ-6は未受容のままである。

## 対象・方法・制約

- 対象spine: `_bmad-output/product/architecture-product/architecture-product.md` 全294行。
- 基準: インストール済み `bmad-architecture/references/reviewer-gate.md` の **Good-spine checklist**。本報告は独立したrubric walkerの担当結果であり、他のレビュー担当の報告は参照していない。Gate全体の他レンズ完了を主張しない。
- 照合資料: `.argonauts-line/inputs.json`、`.argonauts-line/framework-answers.json`、製品PRD全文、並び順featureのPRD/spine全文、`openspec/specs/result-ordering/spec.md`、`wordfreq/__main__.py` / `aggregator.py` / `formatters.py` / `sources.py` / `tokenizer.py` / `versioning.py`、`pyproject.toml`、`README.md`。テストは該当記述の所在検索のみで、実行していない。
- 文書lint実行: `uv run <bmad-architecture skill-root>/scripts/lint_spine.py --workspace _bmad-output/product/architecture-product`。実出力は `ok: true`、`total_findings: 0`、終了コード0。これは機械的な文書検査であって動作検証ではない。
- 今回の追加Web照合: Python 3.14公式argparseページは取得でき、配信文書は3.14.10、既定 `allow_abbrev=True` を確認できた。文字列比較の公式Expressionsページは取得できたが、抽出本文から目的の比較規則を確認できなかった。Web取得成功だけでUnicode比較の照合完了とはしない。現行コードの `sorted(pairs, key=lambda pair: pair[0])` と既存仕様を現物根拠とするspineの限定記述を維持する。
- 変更は本報告のみ。spine、下位の古い原文、コード、README、試験、検証・受容記録は編集していない。保存検証報告の件数・freshnessを再検証したとの主張もしない。

## Top 3

1. **選択と表示の分離は十分に拘束されている。** AD-8の頻度選別→既存top選択→AD-10の単一 `order_words`→共通formatterという接続が、CLI内・形式別の再ソートや辞書順先行のtop選択を禁止する。countとwordで語・件数・集合が変わる余地を残していない。
2. **C-01〜C-03を既存ADへ狭く合成できている。** percent指定時の列・キーと分母を保持し、旧頻度順規範を省略/countに限定し、READMEは既存日本語使い方へ追記する。下位原文の矛盾を保存回答による限定読み替えとして明示し、原文を修正済み・人間受容済みとは扱っていない。
3. **非阻害注意: 現状記録と拘束規範の読み順をさらに明示できる。** AD-2末尾とDeferredには同数順序等を現状・後続要求化対象とする一般記述が残り、AD-8 / AD-10の明示規範との読み分けが必要である。現行全文には矛盾を解く規定があるためGate阻害とはしないが、部分抜粋利用に備えた優先規定があるとよい（R-01）。

## good-spine基準の全体評価

| 基準 | 判定 | 根拠と評価 |
| --- | --- | --- |
| 一段下の実装単位が不整合になり得る点を固定する | 適合 | AD-1の合成・依存方向、AD-2のデータ型と所有、AD-3のI/O・終了、AD-5の版境界、AD-6〜AD-10の共通パイプライン接続に分割されている。featureごとに集計や整形を別実装する逃げ道を塞ぐ。 |
| 各ADのRuleが強制可能でPreventsに対応する | 適合 | 所有モジュール、関数境界、型、引数、非破壊、順序、禁止副作用が具体的。import構造・関数の静的読解・後続の単体/CLI試験で違反を識別できる。自動チェック実装があるとの意味ではない。 |
| Deferredに共有境界が逃げていない | 適合・R-01注意 | 言語依存照合、新mode、公開内部API、環境保証などは再検討条件つき。固定すべき選択集合、表示順、分母、丸め、README配置はADへ残っている。FR-1〜FR-4の受入詳細化は製品RULE-3由来で、Sofiaの横断整合なく個別変更することはAD-2が禁じる。 |
| 技術が現物または公式資料で確認されている | 適合（既存技術の追認） | `pyproject.toml`の0.1.0、setuptools.build_meta、setuptools>=61、実行依存なし、pytest未固定を現物照合。argparse・Counter・re・json・tomllib・importlib.metadataは実コードで用途が確認できる。最新パッケージ版の導入・starter採用は行っていない。spineは作業Pythonと配信文書版を分離し、対応版保証を推定しない。文字列比較Web照合の不足も隠していない。 |
| brownfieldを追認し矛盾しない | 適合 | `__main__.py:158–167`の接続、`aggregator.py:21–35`の選別/top/order、`formatters.py:10–29`の順序保持と割合投影がAD-8〜AD-10に一致する。AD-1〜AD-7の依存、取得、casefold、非破壊境界も現物と一致する。 |
| 入力要求を網羅する | 適合 | 製品FR-1〜FR-26 / RULE-1〜RULE-3をCapability Mapで対応付け。今回のFR-22〜FR-26はAD-10と下位AD-101〜103へ追跡可能。能力の記録を要求承認や検証完了に昇格していない。 |
| 継承決定を弱めない | 適合 | 本spineに上位spineはなく、inputsのparent_spineは本書自身。下位featureが継承するAD-1〜AD-4と今回AD-10は整合する。段間順序所有をaggregatorの中で具体化するもので、CLIやformatterへ移していない。 |
| 高度が所有する構造・運用次元に沈黙がない | 適合 | ローカル1プロセス、メモリ内値、読取り専用入力、stdout/stderr、版メタデータ、外部API/DB/サーバー/認証の不導入が明示される。配布/実行環境、CI、厳密版固定、インフラ/環境分割、監視/可用性/性能、保持/規制義務もDeferredで明示する。サービス化・大規模入力・リリース要求化を再検討条件にしており、今回不要なクラウド設計を創作していない。 |

## 各ADの強制可能性と整合

| AD | 実際に判別できる拘束と今回の評価 |
| --- | --- |
| AD-1 | 合成所有はCLI、取得等の段は相互import禁止、純粋段のI/O禁止。コードのimportと副作用を見れば違反を判別可能。AD-10をCLI内ソートにしない拘束として機能する。 |
| AD-2 | 語/件数の組、Counterとlistの受渡し、totalの別引数、呼出し元非破壊、意味の単一所有。top→order→formatterの新境界を明記済み。一般的な現状値注記と明示規範の関係のみR-01の明確化余地がある。 |
| AD-3 | CLIの検証・ストリーム・終了所有、除外→入力の取得順、版先行経路を拘束。AD-6の除外失敗2と通常入力失敗1は役割別の区別として共存し、sortで上書きされない。 |
| AD-4 | 文書変更と承認・実試験の境界を固定。今回のレビューもこれに従う。 |
| AD-5 | resolve_version / VersionErrorの独立境界、実行対象に結び付く版所有、通常/helpでの不要取得禁止。AD-10は版先行を保持する。 |
| AD-6 | 除外取得・行解釈・casefold・完全一致・計数前適用・別引数の集合を拘束。sortを理由に除外や取得順を変更できない。 |
| AD-7 | 正規化後の固定長選別の所有と一回走査を拘束。任意指定・未指定互換はOQ-4条件付きと明記し、ADOPTEDへ昇格していない。sortを追加してもこの未承認状態を解除しない。 |
| AD-8 | Counterの頻度選別→top→orderを固定。省略閾値1、非破壊、検証順、help/READMEを拘束。旧頻度順の表示規範はAD-10の限定規定と併読する。 |
| AD-9 | 選別前全CounterのN、整数half-up helper、keyword-only total、指定時の投影、無指定互換を拘束。orderはNやフィールドを変更せず、formatterも再ソートしない。 |
| AD-10 | order_wordsだけが選択後表示順を所有。countはコピー、wordは語キー昇順、新list、集合/件数/元list不変。choices/store・反復・失敗・省略名・既存優先経路、C-01〜03、help/READMEを拘束。具体的に違反を判別でき、AD-1〜AD-9の所有と矛盾しない。 |

## FR-22〜FR-26の重点追跡

| 要求 | spine | 現物・回答との対応 |
| --- | --- | --- |
| FR-22 頻度順の維持 | AD-10、AD-2、Map | parserのdefault=count、order_wordsのcountコピー、topの件数降順/同件数語昇順と一致。C-02の限定を反映。 |
| FR-23 辞書順 | AD-10 | 正規化済み語をキーとしたsortedと一致。locale/自然順/追加正規化を禁止し、比較軸が分岐しない。 |
| FR-24 上位選択と併用 | AD-8 / AD-9 / AD-10 | filter_counts→top_words→order_wordsをコードと照合。totalは計数直後の値を別渡しし、選択・整列で再計算しない。C-01により割合出力も同じ選択集合・並びを使う。 |
| FR-25 help | AD-10、下位AD-102/103 | build_parserの両mode、既定count、意味、top後適用と一致。help/エラーの再現環境は下位AD-103へ実在する参照があり、環境Deferredへ逃がしていない。 |
| FR-26 README | AD-10、C-03 | READMEの既存 `## 使い方` 内の `### 結果の並び順` に説明と両コマンド例がある。新しい同名見出しを作る古い下位原文を限定読み替えする規定が明確。 |

## 指摘 R-01 — 一般的な現状値注記と採用済み規範の優先を一文で補強できる

- **重要度:** 低、非阻害。
- **場所:** spine AD-2（86・97〜102行）、AD-8（144行）、AD-10（166〜172行）、Deferred「各epicの受入条件」（239行）。
- **条件:** FR-3/FR-4担当がAD-2の「順序・表現・空結果は現状値」およびDeferredの「同数時順序は後続で要求化」を抜粋し、AD-8/AD-10で既に固定したtop選択・省略/count表示も自由に決め直せると読む。
- **影響:** その抜粋だけなら、同数の選択境界や出力規範の再判断範囲を広く見積もりやすい。
- **阻害にしない理由:** 全文ではAD-10がtopの選択と省略/countの表示規範を明示し、AD-8もtopの同数語昇順を保持し、AD-2末尾は異なる前提を個別実装せずSofiaの横断整合と契約更新へ送る。従って「全ADに従いつつ同数選択を自由変更する」二実装を正当化する穴とは認定しない。
- **処置:** **autofix候補（親の許可範囲でのみ）**。AD-2の現状値注記またはDeferredへ「ただしAD-5〜AD-10で明示して拘束する規範と保存回答の限定適用は保留・再判断の対象に含めない」といった優先関係を一文追加する。本担当はspine編集不可のため適用しない。下位の古い原文は上書きしない。

## 未受容・運用境界の扱い

- OQ-4の任意指定方針、OQ-5の割合受容と記録不整合、OQ-6の並び順受容と記録不整合は、本GateのPASSで解除しない。
- C-01〜C-03は回答済みの狭い仕様整合として適用する。I1のmanual-onlyは受容回答ではない。
- ローカルCLIに必要な環境・再現条件の記録と、将来のOS/Python/配布保証を分離している。native Windows実測の不存在をPOSIX再現から補わない。
- レポートは公式rubricに基づく文書評価のみ。機能試験・受入・phase完了・freshness確認を行っていない。

## 結論

今回のAD-10 / FR-22〜FR-26更新は、initiativeの共通契約として下位の選択・表示・割合・案内の分岐を防止している。R-01は読解上の明確化提案であり、現行全文の拘束力を失わせる欠落ではない。spineを変更せず、文書GateとしてPASSを返す。
