# 最小出現回数統合 — adversarial review

## Verdict

**PASS（公式設定adversarialレンズの範囲）。重要指摘なし。** 親spine AD-1〜AD-8と明示参照先の拘束契約をすべて守りながら、共有data shape・所有・変更経路・実行順で非互換になる下位featureの具体対は構成できなかった。以下の攻撃候補は、いずれかの明文制約に反するため、有効な反例として数えない。

これはGate全体・機能試験・人間受容の合格ではない。OQ-4は未承認、AD-7は条件付きのまま、Phase04〜07はそれぞれ `human_needed` を維持する。

## 適用契約・証拠

- 対象：`_bmad-output/product/architecture-product/architecture-product.md` 全文、特にAD-2 L71〜89、AD-7 L115〜125、AD-8 L127〜135。
- 公式 `bmad-architecture/references/reviewer-gate.md` を読み、作業rootで `uv run _bmad/scripts/resolve_customization.py --skill /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/skills/bmad-architecture --project-root "$PWD" --key workflow` を実行。終了0で解決した `workflow.finalize_reviewers` 第2項（全ADに逐語適合する二つの下位unitの不互換反例を構成）だけを担当した。
- 一般 `bmad-review` も入口でロードしたが、委任された公式設定レンズが今回の実行契約である。一般adversarialの件数目標のために欠陥を創作しない。
- bindingとして全文読解：版feature `initiative-r-99801ac1` AD-101〜104、除外feature `initiative-r-f410a419` AD-101〜106、短語feature `initiative-r-6d12270f` AD-101/102・規約、最小回数feature `initiative-r-feca686a` AD-101〜103。各パスは対象spineのsources記載のarchitecture文書。
- 現行公開正本 `openspec/specs/{cli-version,word-exclusion,short-word-filter,minimum-count-filter}/spec.md` を全文読解。旧changeパスの不存在を接続穴として扱わない。
- 優先する限定変更として、Phase04 `04-AD-102-ADDENDUM.md` 全文とPhase06 `06-CONTEXT.md` D-07の回答原文を読んだ。G2は省略形だけの変更で、OQ-4の採用承認ではない。
- 補助照合として `wordfreq/__main__.py`、`aggregator.py`、`tokenizer.py`、`sources.py`、`formatters.py` を全文読解。コードが同じだからではなく、拘束契約により反例を棄却した。
- `*-VERIFICATION.md` に絞った検索で、Phase04/05/06/07すべてのL4に `status: human_needed` を実確認した。保存済み試験数は本レビューの実行結果に流用しない。

## 具体対の構成と棄却

下表A/Bはinitiative直下のfeature担当を表す。共有モジュールの局所実装だけでなく、それらをCLIへ接続したときに全ADへ適合するかで判定した。

| 攻撃面・具体対 | 非互換を起こす構成 | 全AD適合性の検査 |
| --- | --- | --- |
| data shape：最小回数A／上位出力B | Aは閾値通過語のIteratorまたはdictを返し、BはCounterを要求する。別案ではAが組を `(count, word)` に変える。 | **不成立。** 親AD-2 L84〜87、AD-8 L131、最小回数AD-101 L50が新 `Counter[str]` と既存top APIを固定する。formatter境界も `list[tuple[str, int]]` の `(word,count)` と明記済み。 |
| 変更経路：最小回数A／除外・上位B | Aが渡されたCounterから閾値未満のキーを削除し、Bの同じ値を使う後続呼出しに影響する。あるいは通過語の件数を閾値で割る。 | **不成立。** 親AD-2 L75、AD-8 L131と最小回数AD-101 L50は元Counter非破壊・新Counter・元の語と件数の維持を要求する。新wrapperで同じ可変値を共有する逃げも呼出し結果の共有状態保存禁止に反する。 |
| 所有：最小回数A／正規化・短語B | AがcasefoldまたはNFCを行って頻度を再統合する。Bはtokenizerのみの正規化を前提に `İ` やNFC/NFDを別語として扱う。 | **不成立。** 親AD-1/2が純粋段と意味の単一所有を定め、AD-8は再正規化を禁止する。短語規約と除外AD-103も追加Unicode正規化を禁止する。Counterのキーは既に正規化済みであり、閾値段が意味を再決定できない。 |
| 順序：短語A／最小回数B | Aは入力tokenを選別して全出現を数えるが、Bは先に低頻度tokenを捨てる、または `top_words` の後に `filter_counts` を呼ぶ。 | **不成立。** 親AD-7 L119とAD-8 L131は、正規化→有効時短語選別→除外付きcount→filter_counts→top→formatterの同一順を明記する。短語AD-101の「続けてtop」は当時の段を述べた記録であり、親AD-8の新段を削除する権限ではない。 |
| 接続：除外A／短語・最小回数B | Bが古い1引数 `count_words(tokens)` へ戻して正規化済み除外集合を落とす。別案ではAが除外語をtop後に消し、Bが候補不足を除外語で補う。 | **不成立。** 親AD-6 L113、AD-7 L119、AD-8 L131が `count_words(tokens, excluded)` を共通経路へ接続し、既存1引数APIの存続とCLIの2引数接続を区別する。最小回数spec L145〜169は候補不足・空結果・共通形式を拘束する。 |
| 既定値：最小回数A／短語B | Aは「省略時もfilter_counts」を理由に短語まで常時有効化し、Bは任意指定を維持する。逆にBがOQ-4未決を理由にmin_countの既定も未決とする。 | **不成立。** 親AD-8 L131は最小回数の既定1を明示要求として短語の未確認方針から分離する。AD-7 L121とOQ-4 L210は短語だけの条件付き契約。現行条件の下では短語未指定は直接計数、min_count省略でも閾値1を渡す。採用変更なら要求と契約の整合が先であり、局所変更できない。 |
| 引数優先：除外A／最小回数B | `missing.txt --top 0 --min-count 0 --exclude=` に対してAは空FILE、Bはmin_countのエラーを先に返す。 | **不成立。** 親AD-8 L133が解析後のtop下限→min_count下限→空FILE→除外取得・正規化→入力取得を固定する。この例はtop下限が先。topだけ有効ならmin_count、両下限が有効なら空FILEが先となり、担当裁量は残らない。 |
| 数値解析：最小回数A／既存CLI・help B | Aが独自の正整数変換で `+2`・Unicode数字を拒否、重複の途中0を直ちに拒否、またはhelpを事前走査する。Bは標準argparseの型変換順と最後の値を採用する。 | **不成立。** 親AD-8 L133と最小回数AD-102 L56が同一parser、type=int/default=1/通常store、解析後下限検査、事前走査なしを拘束する。同spec L75〜143、L171〜191で表記・重複・help前後を具体化済み。 |
| 版とhelp：版A／最小回数B | `--min-count abc --help --version` をBが整数変換エラーにし、Aは版だけを出す。あるいはBが版resolverをhelp構築で呼ぶ。 | **不成立。** 親AD-3/5/8と版AD-101 L45が完全一致versionを通常解析より先に選ぶ。版なしではmin_countの先行変換エラーがhelpより先、help先行なら正常終端。同一parser内の順序規則と版先行分岐は別階層である。静的helpでresolverは呼べない。 |
| 省略形：除外A／短語・最小回数B | Bが公開短語specの古い期待どおり `--ex` を短語aliasにし、Aは除外FILEと競合させる。別案では新オプション追加のためallow_abbrevを一括無効化する。 | **不成立。** 親AD-7 L125とPhase06 D-07 L33〜37が、完全一致excludeはFILE、曖昧prefixは標準argparseの2、一意exclude-sは短語という限定変更を明示する。親AD-8と最小回数AD-102は一意なmin-count省略を維持する。公開原文のずれは認識済みで、新たな未規定穴ではない。 |
| 案内所有：除外A／最小回数B | Bが英語Usage新設を理由にAの除外例を消す、異なるmin_countの意味で例を作る、検証時に既存sampleを上書きする。 | **不成立。** 親AD-6と除外AD-106は除外案内を依然拘束する。親AD-8 L133〜135、最小回数AD-103 L62とspec L193〜205が英語句・原文コマンド・入力・実タブ/LFの期待bytes・既存sample保護・成否によらない自作sample削除を固定する。下位の「Usage新設対象」は当時の記録という親の指定がある。 |
| 版の所有：版A／通常集計B | Aがbuild残留egg-infoをwheelの所有者として採用する一方、Bはsourceの未正規化版を期待する。あるいは新しい頻度結果へ版を付加する。 | **不成立。** 親AD-5が取り込む限定追補L25〜30で分類・実パス・唯一の所有と破損時fail-closedが固定済み。親AD-2/5は版を集計データに混ぜず、AD-8も版先行分岐と出力形式の変更を禁じる。 |

## 残す境界

- 追加・強化ADの提案はない。破損入力への新しい内部API検査、追加Unicode方針、OS保証、可変閾値等を要求として作っていない。
- 公開短語specの省略形の原文ずれと下位文書のarchive前パスは残るが、現行親に限定読み替え・現行正本・履歴として読む指示がある。これらを二つの適合実装を許す新規穴として再掲しない。
- OQ-4の推奨は承認ではない。G2、manual-only処置、既存試験結果、本PASSのいずれもPhase04〜07の受容を代行しない。受入時のfreshness再照会は必要なまま。
- 本担当は公式lint・入力突合の既存PASSを再実行結果と称さない。機能試験、build/install、freshness照会、状態変更は実施していない。作成対象はこのreviewファイルのみで、spine・下位文書・コード・試験・受容状態を編集していない。
