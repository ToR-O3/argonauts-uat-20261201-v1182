# Rubric walker・入力整合性レビュー

## Verdict

**PASS — 設計の引継ぎを妨げる欠落・矛盾は認めない。**

対象は `architecture-r-45d9515f.md`。公式 `bmad-architecture/references/reviewer-gate.md` の good-spine checklist に基づく独立チェックと、指定PRD・spec・親spineの入力整合性レビューを行った。編集提案や実装レビューではない。機能実装・実試験の合格は判定していない。

上位指摘：なし。架空の懸念や、承認済みの仕様を再決定させる提案は追加しない。

## 対象と根拠

以下の行番号は各入力ファイルの行番号。

- Spine: `_bmad-output/initiative-r-45d9515f/architecture-r-45d9515f/architecture-r-45d9515f.md`（全体）
- PRD: `_bmad-output/initiative-r-45d9515f/prd/prd-r-45d9515f.md`（全体）
- Spec: `openspec/changes/r-45d9515f/specs/result-ordering/spec.md`（全体）
- 親: `_bmad-output/product/architecture-product/architecture-product.md`（全体）
- 現物: `wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`formatters.py`、`sources.py`、`pyproject.toml`
- 既存試験の読解: `tests/test_cli.py`、`tests/test_aggregator.py`、`tests/test_formatters.py`
- 技術参照の取得: Python公式 argparse / Built-in Types。新しいスタック・対応版を採択するレビューではない。

## 1. 良い骨格チェックリスト

| チェック | 判定 | 根拠・判断 |
| --- | --- | --- |
| 下位単位が独立実装した際の本当の分岐点を固定している | 適合 | AD-101（44–48行）が選択と表示順の分離、関数境界、非破壊、比較規則を固定。AD-102（50–54行）がCLI受付・失敗順序を固定。AD-103（56–60行）が形式間の同一結果と説明・検証を接続。CLI側ソートや形式別ソートへ分岐しない。 |
| 各ADのRuleが実施・検証可能で、Preventsに対応する | 適合 | AD-101は `top_words → order_words` の呼出し順・返却型・新規リストを明示。AD-102は choices/default/store、parse後のtop下限検証と入力取得順を指定。AD-103は同じリストを既存formatterへ渡す制約とspec照合を指定。いずれもコード読解・単体試験・CLI subprocess試験で判別可能。 |
| 全FRと静かな制約を落としていない | 適合 | FR-101〜104の対応表（93–101行）があり、PRDの不正値、両形式、非目標、実装前という制約もAD・Deferred・末尾に反映。詳細は次節。 |
| 所有責務・依存・共有値が一意 | 適合 | 35–40行、48行、54行、60行および依存図でCLI・tokenizer・aggregator・formattersを分離。Counter/list非破壊、純粋段のI/O禁止、プロセス横断状態なしを明記。order段もaggregator内であり新しい相互importを要求しない。 |
| 親の決定を弱めない | 適合 | AD-1〜4のIDを維持し継承表に記載。既存top_words API・件数選択、CLI単独I/O、formattersの順序保持、文書と受入の区別を維持。親が後続要求へ委ねた順序等を今回のPRD/specで具体化しており、現状記録だけを根拠に新規承認を創作していない。 |
| Brownfieldの現物を追認し、矛盾しない | 適合 | 現物はCLI合成、Counter、`(-count, word)` 選択、casefold、順序保持formatter、UTF-8読取り。新しいorder関数の追加位置がこれらの意味と責務を維持する。既存コードにまだsortがない点は追加設計として正しく記述。 |
| 技術の最新性・版の扱いが適切 | 適合 | 91行は現物のwordfreq 0.1.0、依存なし、setuptools下限、pytest未固定と一致。標準ライブラリ継続で新規版を拘束しない。公式文書を本レビューでも取得できた。可変URLの表示版を対応・実行版としない断りがあり、支持していない版保証を作らない。 |
| 高度に応じた全構造次元が決定・Deferred・未決のいずれか | 適合 | データ流れ・依存・入力・出力・失敗・状態・比較・試験接続は決定済み。87行でローカル単一プロセス・読取りのみ・stdout/stderr分離・サービス等なしを明示。配布/環境、運用/性能、拡張もDeferred（106–108行）にあり、運用面全体の無言の欠落はない。 |
| Deferredに独立実装を分岐させる穴がない | 適合 | 105行は内部ヘルパー・試験配置だけを委譲し、共有API/順序/非破壊契約は固定。境界期待値はspecに従うと明示。公開CLIから到達しない未検証modeを将来のAPI公開時へ送ることは今回の契約の欠落ではない。各環境・運用・拡張項目にも再検討の契機がある。 |
| 骨格と実装詳細の境界が妥当 | 適合 | 小さなCLI機能としてAPI・接続順・比較・失敗は共有契約に必要。新しい階層や過剰なスタックを導入せず、配置の細部はコードへ委譲している。 |

## 2. PRD全要件との照合

| PRDの要求・制約 | Spineの受け皿 | 判定 |
| --- | --- | --- |
| FR-101（60行）省略/countは従来頻度順、同数時も互換 | AD-101のcount保持と既存top_words不変、AD-102のdefault count、AD-103の出力互換 | 適合 |
| FR-102（61行）wordで単語辞書順 | AD-101の正規化済み語・Unicodeコードポイント辞書式昇順 | 適合 |
| FR-103（62行）上位の語・件数を変えず並びのみ変更 | AD-101の選択後一度だけorder、top_words既存API不変 | 適合 |
| FR-104（63行）helpに選択肢・既定・各意味 | AD-102のbuild_parser、AD-103のhelp説明 | 適合 |
| Glossary（48–52行）抽出・正規化・集計不変、既定上位10件、既存同数順維持 | 継承AD-2、AD-101、AD-103のtop既定10試験、spec参照 | 適合 |
| Non-goals / MVP（65–75行）機能削減なし、他入力/形式/GUI/サービスや集計変更を追加しない | scope、29行、87行、Deferred。FR-101〜104すべてを設計対象に保持 | 適合 |
| SM-101（79行）追加試験で省略/count/word/topを確認 | AD-103の単体・subprocess試験計画 | 適合 |
| SM-102（80行）helpと不正sort契約の試験 | AD-102のエラー契約、AD-103の不正値・help順序の試験 | 適合 |
| SM-103（81行）既存試験維持を対抗指標とする | AD-103「既存試験も維持する」、未指定互換 | 適合 |
| Change boundary（87行）text/JSON同じ集合と順序、形式不変 | AD-103の共通結果リストと既存表現維持 | 適合 |
| Change boundary（89行）不正値はargparse終了2、細部を次工程へ | AD-102と指定specの具体化。大文字・空文字・値省略展開禁止、重複、失敗優先を保持 | 適合 |
| 承認・検証・作業段階の境界（30–32、83、91、95行） | 継承AD-4、108行の親/製品PRD/docs不変更、112行の未実装・未実試験 | 適合 |

PRDの「この作業で変更するファイルはPRD内のみ」はPRD作成工程の範囲指定であり、後続設計文書の作成禁止とは読まない。spineはPRDを変更せず参照している。未決事項なしというPRDの状態とspineのOpen Questionsにも衝突はない。

## 3. Spec全Requirement・Scenarioとの照合

| SpecのRequirement / Scenario | Spineの拘束 | 判定 |
| --- | --- | --- |
| 既定と明示した頻度順の互換性（9–17行）／省略とcountの一致 | AD-101で既存top_wordsの件数降順・同数単語昇順を維持しcountはそのまま。AD-102 default、AD-103既存出力維持 | 適合 |
| 正規化済み単語の辞書順（19–35行）／頻度と異なる順、数字・非ASCII、分解形 | AD-101で正規化済み語のコードポイント比較、locale/自然順/追加正規化禁止。tokenizer継承。AD-103 Unicode試験と105行のspec期待値参照により分解形も落ちない | 適合 |
| 上位選択後のみ並べ替え（37–61行）／選択先行、同件数境界、top省略10、過大top、非正top | AD-101で既存top_wordsの後だけorder。AD-102でtop >= 1を維持。AD-103が既定10・同数境界・過大・不正の試験を明示 | 適合 |
| 両形式で結果と順序維持（63–75行）／text/JSONの単語順、空結果 | AD-103で同じリスト、再ソート禁止、既存文字列表現・word/count配列・末尾改行・空結果・追加フィールド禁止 | 適合 |
| 並び順引数検証（77–93行）／invalid・WORD・w・空文字・値欠落、入力エラーより先、top下限より先 | AD-102のchoices完全一致、変換・補完禁止、parse時検証、top下限はparse後、入力はさらに後、stderr/終了2/stdoutなし | 適合 |
| 既存の引数受付慣習（95–111行）／最後の有効指定、先行不正の救済禁止、--so受付 | AD-102が単一値store、各指定parse時検証、全有効なら最後、既存省略名受付維持、値自体の省略展開禁止を明記 | 適合 |
| help（113–129行）／ファイルなし、invalidが先、helpが先 | AD-102の既存argparse help維持と左から先の終了、AD-103の選択肢・既定・意味・上位選択後の説明 | 適合 |

Scenarioの入力例をspineに複写しないことは欠落ではない。105行がspecの具体的期待値を判断済み契約として取り込んでおり、AD-103が実装後の照合先を指定するため、異なる期待値を実装者が再発明する余地を作っていない。

## 4. 親整合・現物との補助照合

- 親AD-1（35–47行）：CLIだけが各段をimport・合成する。新order段はaggregatorの責務内に収まり、依存図にも他段への横向き依存がない。
- 親AD-2（49–63行）：`list[tuple[str, int]]` の型、正規化/件数/順序/直列化の所有、非破壊を継承。親表の `top_words → formatter` にorderを挟むのは、同じ型と所有を保った機能追加であり、型契約の破壊ではない。親が現状値とした頻度順の変更可能性は今回のPRD/specが明示的に要求している。
- 親AD-3（65–69行）：引数→入力→全段→整形→stdoutの順序、入力失敗1/引数失敗2、下位段はexit/printしない構造を維持。sort失敗は入力前に確定する。
- 親AD-4（71–75行）：設計の記載を受入完了とせず、既存コードの現状値と新要求の承認を区別している。
- 現物CLI（11–31行）はargparse、top下限検証後の入力、既存formatterへの単一リスト受渡し。設計の接続変更はこの局所境界に限定できる。
- aggregator（11–13行）は非破壊sortedによる選択。tokenizer（6–18行）はUnicodeの語抽出とcasefoldのみ。formatters（5–13行）は入力順保持・ASCII-safe JSONと末尾改行。sources（17–22行）はUTF-8読取りとInputError伝達。設計による責務の逆転はない。

## 5. 確認結果・限界

公式の機械検査を実行した。

```text
uv run <bmad-architecture skill>/scripts/lint_spine.py --workspace _bmad-output/initiative-r-45d9515f/architecture-r-45d9515f
exit_code: 0
ok: true
total_findings: 0
findings: []
```

この結果は機械的な骨格検査であり、上記の要件照合とは別の根拠である。既存試験は根拠として読解したが実行していない。現物に `--sort` と `order_words` は未実装であり、この設計レビューのPASSを機能の合格やリリース可能性へ転用しない。

今回作成した成果物は本レビュー文書のみ。spine、PRD、spec、親文書、コード、試験、依存定義は変更していない。
