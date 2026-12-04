# Reviewer Gate — 並び順更新・adversarial

## Verdict

**PASS（文書上の横断整合性に限る）。** 全ADと保存済みG2回答C-01〜C-03を同時に満たしたまま、下位の2単位が非互換な成果物を作る具体的反例は成立しなかった。確定した修正指摘はない。以下は機能試験結果ではなく、独立実装の対を使った文書上の反証検査である。OQ-4・OQ-5・OQ-6および既存の人間受容待ちは変更・解除しない。

## 対象・方法

- 対象: `_bmad-output/product/architecture-product/architecture-product.md`（以下、親spine）。
- 適用: 公式 `bmad-architecture/references/reviewer-gate.md` の設定レンズとしてのadversarial。Gate全体のrubric判定・他レンズ判定はこの報告の範囲外。
- `bmad-review` のcustomizationを公式resolverで解決し、adversarial参照指示を確認した。少なくとも10件を疑うレンズの要求に対し、下記12件を攻撃候補として構成した。全ADにより排除される候補を欠陥として水増ししない。
- 参照: `wordfreq/` の全Pythonファイル、`README.md`、製品PRD、並び順feature spine、`openspec/specs/result-ordering/spec.md`、`.argonauts-line/framework-answers.json`。
- 方法: 単位A/Bが選びそうな相違を具体化し、全AD・限定読替えを適用して両方が適合し得るかを判定。現行コードは責務・接続の静的照合にのみ使用し、CLI、pytestその他の機能試験は実行していない。例示した出力は仕様からの期待値であり、実行結果ではない。
- 変更: このレポートのみ。親spine・下位文書・仕様原文・受容記録は編集していない。

## 確定回答の適用境界

| 回答 | 適用する限定読替え | 読み替えてはならない事項 |
| --- | --- | --- |
| C-01 | 2列／word・countのみという制約はpercent未指定時。指定時は件数・百分率・語、およびword/count/percentageを保存して並びだけを変更 | 分母、丸め、未指定bytes、割合の意味付けは変更しない |
| C-02 | 既存の頻度順はtop選択とsort省略/count表示の規範。word表示は同じ選択集合の語順 | 全候補の辞書順切取り、topの同数境界変更、件数変更は許可しない |
| C-03 | READMEは既存の日本語「使い方」内に説明と両例を追記。旧本文と空行を保存 | 同名見出し新設、旧節削除、英語Usageの置換は許可しない |

根拠は保存回答のG2 notes（framework-answers.json:34）と親AD-10（166〜172行）。下位feature AD-103、公開specの両形式要件・README要件に原文ずれが残る事実は維持する。原文だけなら衝突するが、親は読み替える範囲と残す規範を明示しているため、これを新たな設計未決事項にはしない。

## 反例候補の検査

以下の各候補は**確定findingではない**。`guard_snippet`は新規修正案ではなく、反例を既に排除している契約を示す。

### A-01 — 共有データの形を割合対応で拡張する

- **lens:** adversarial
- **location:** 親AD-2・AD-9・AD-10（95〜100、154、166行）
- **trigger_condition:** 割合単位Aが `(word, count, percentage)` を返し、並び順単位Bは2要素tupleを受け取る設計にする。
- **guard_snippet:** pairsは `list[tuple[str, int]]` のまま、割合のNはkeyword-only `total` で別渡し。割合は出力投影に限定する。
- **potential_consequence:** tuple展開の失敗、または段ごとの別データ型が生じる。
- **判定:** 不成立。AはAD-2/AD-9に違反する。現行aggregator.py:26〜35、formatters.py:10・21も同じ境界である。

### A-02 — 順序のownerをCLIとformatterへ分散する

- **lens:** adversarial
- **location:** 親AD-1・AD-2・AD-10（71、86、166行）
- **trigger_condition:** CLI単位Aがword順を作る一方、JSON単位Bが従来の頻度順へ戻し、text単位だけword順を保持する。
- **guard_snippet:** 合成はCLI、表示順はaggregator.order_words、直列化はformattersの単一所有。formatterによる再ソートは禁止する。
- **potential_consequence:** 同じ指定でもtextとJSONの語順が一致しない。
- **判定:** 不成立。AのCLI内ソートもBの再ソートも許可されない。現行__main__.py:163〜166は共通listを渡す。

### A-03 — in-place変更を非破壊実装と混在させる

- **lens:** adversarial
- **location:** 親AD-2・AD-8・AD-10（86、144、166行）
- **trigger_condition:** 単位Aが `pairs.sort()` で元listを変更し、単位Bが元の頻度順listを再利用する。別案ではfilter_countsが元Counterから項目を削除する。
- **guard_snippet:** order_wordsは両modeとも新list、filter_countsは新Counterを返し、呼出し元の値を変更しない。
- **potential_consequence:** 後続表示・比較・割合算定が呼出し順に依存する。
- **判定:** 不成立。破壊的実装が明示禁止される。新しい外側listで十分であり、要素はstr/intのtupleなので深いコピーの追加契約も不要。

### A-04 — 辞書順選択をtopより前へ移動する

- **lens:** adversarial
- **location:** 親AD-8・AD-10（144、166〜168行）
- **trigger_condition:** 入力 `a b b y y y z z z z`、top=2・word指定で、単位Aは辞書順のa/bを選び、単位Bは頻度で選んだy/zを表示する。
- **guard_snippet:** 頻度選別→既存top_words→order_words一回。C-02は表示規範だけを変更し、選択規範は保持する。
- **potential_consequence:** sort指定によって語と件数の集合が変わる。
- **判定:** 不成立。AはAD-10に違反。公開spec:47〜63も同じ選択順を要求する。

### A-05 — 同数境界を入力順で選ぶ

- **lens:** adversarial
- **location:** 親AD-2・AD-8・AD-10（97、144、168行）
- **trigger_condition:** 入力 `c b a`、top=2で、単位AはCounter.most_common由来のc/b、単位Bはa/bを採用する。
- **guard_snippet:** topの選択は件数降順・同数時語昇順のまま。C-02の限定読替えはこの選択規則を解除しない。
- **potential_consequence:** 同じ件数でも選ばれる語が実装ごとに異なる。
- **判定:** 不成立。AはAD-8/AD-10に違反。AD-2の現状値留保を利用しても、AD-8/AD-10の明示規範を回避できない。

### A-06 — 割合分母を表示対象から再計算する

- **lens:** adversarial
- **location:** 親AD-7〜AD-10（132、144、154、166行）
- **trigger_condition:** 短語/FILE除外後に `aa:3, bb:2, cc:1` が残り、min-count=2・top=1とする。単位Aは表示されたaaだけを分母にし、単位Bは全Counterを保持する。
- **guard_snippet:** Nは除外後・min-count/top前に一度だけ得た全Counterの出現回数合計。order_wordsはNに触れない。
- **potential_consequence:** aaの割合が表示選別の有無で変わる。
- **判定:** 不成立。表示後分母を使うAはAD-9に違反する。現行__main__.py:161〜166もNを選別前に取得している。

### A-07 — percent併用時に列・キーを削る

- **lens:** adversarial
- **location:** 親AD-9・AD-10（156、168〜172行）、下位AD-103、公開spec:75
- **trigger_condition:** 並び順単位Aが下位原文の「新規フィールドを追加しない」を優先してpercentageを落とし、割合単位Bは割合列・キーを残す。
- **guard_snippet:** C-01を適用し、percent指定時は既存の割合列・キーをそのまま保持する。
- **potential_consequence:** word指定だけで割合出力が欠落する。
- **判定:** 不成立。限定読替え込みではAは親AD-10に違反する。原文ずれは記録上残るが、本レビューで修正対象にしない。

### A-08 — 丸めと空結果を形式ごとに実装する

- **lens:** adversarial
- **location:** 親AD-2・AD-9（100、156行）
- **trigger_condition:** text単位Aがfloat丸め、JSON単位Bがhalf-upを選ぶ。あるいは空pairs・total=0でも一律に割合helperを呼ぶ。
- **guard_snippet:** 共通純粋helperの整数式で丸め確定後に投影。空pairsではhelperを呼ばず、text空文字列／JSON `[]`＋改行を維持する。
- **potential_consequence:** 両形式で割合が異なる、空結果でゼロ除算になる。
- **判定:** 不成立。AD-9が丸めowner・式・空経路を固定する。JSONの末尾ゼロの字句差は許容済みなので非互換findingに数えない。

### A-09 — Unicode比較や正規化を順序段で追加する

- **lens:** adversarial
- **location:** 親AD-2・AD-7・AD-10（86、136、166行）
- **trigger_condition:** 単位Aは数字10/2を自然順で比較し、単位Bは辞書順。別案ではAがNFCへ変換してから比較し、Bは受取語をそのまま比較する。
- **guard_snippet:** tokenizerのみが既存正規化を所有し、order_wordsは正規化済み語のUnicodeコードポイント辞書式昇順。自然順・locale・追加正規化は禁止する。
- **potential_consequence:** 数字・非ASCII・分解形で表示順または語そのものが分岐する。
- **判定:** 不成立。AはいずれもAD-2/AD-10に違反。公開spec:31〜45と現行aggregator.py:34も同じ比較に収束する。

### A-10 — parserを二重化し、失敗順序を変える

- **lens:** adversarial
- **location:** 親AD-3・AD-8〜AD-10（108、146、158、170行）、下位AD-102
- **trigger_condition:** sort単位Aが事前走査で最後の有効値だけを選び `--sort invalid --sort word` を成功扱いにする。別案では全体の省略名を無効化するか、入力取得後に値を検証する。
- **guard_snippet:** 単一parserのchoices/storeで各指定を検証。version先行、percentのみ厳密名、parse後top→min-count→空FILE→除外→入力の順を維持する。
- **potential_consequence:** 不正値の救済、--soの拒否、失敗優先やファイル取得の副作用が単位間で異なる。
- **判定:** 不成立。AD-10と参照AD-102に違反。下位AD-102の旧簡略経路を使っても、親が追加した検証・取得順は無効にできない。

### A-11 — READMEの同名見出し新設を許す

- **lens:** adversarial
- **location:** 親AD-10（168、172行）、下位AD-103、公開spec:163〜175
- **trigger_condition:** 文書単位Aは旧下位原文どおり `## 使い方` を新設し、単位Bは既存の日本語節へ追記する。
- **guard_snippet:** C-03に従って既存節へ追記し、旧本文・空行を保存する。両コマンド例・top後の説明は両方残す。
- **potential_consequence:** 案内の入口が重複し、古い本文が別節で無限定の規範として残る。
- **判定:** 不成立。Aは限定読替え後の親AD-10に違反。現行README:64〜94は既存日本語節内の小見出しであり、72〜73行も頻度順の適用範囲とpercent保持を説明している。

### A-12 — 呼出しをまたぐキャッシュや受容の自動昇格を入れる

- **lens:** adversarial
- **location:** 親AD-2〜AD-6・AD-9・AD-10、Open Questions（86、114、120、126、154、166、276〜294行）
- **trigger_condition:** 単位Aは前回のmode/N/除外集合/版を共有保存して次回へ流用し、単位Bは呼出しごとの値を使用する。別案では保存検証報告のpassedやI1回答を根拠に、単位Aだけが受容完了を宣言する。
- **guard_snippet:** 段間値のプロセス横断共有は禁止、集計・順序・割合は純粋値変換、版取得は独立した読取り境界。AD-4とOQ-5/OQ-6は動作確認・manual-onlyと人間受容を分離する。
- **potential_consequence:** 前回呼出しへの依存、版の混入、未受容の分類・禁止事項の誤解除が生じる。
- **判定:** 不成立。共有状態や受容昇格は明示契約に違反する。AD-5の詳細な版分類契約を再審査したという主張ではなく、今回の並び順接続からそのownerを侵せないことの確認である。

## 検査結果と引継ぎ

- **確定finding: なし。** 12件の攻撃候補はいずれも少なくとも一方が既存ADまたは確定回答に違反し、「全AD適合の2単位の非互換」という条件を満たさない。
- 共有データ・owner・mutationはAD-1/AD-2/AD-8〜AD-10で接続され、pipeline・format・percent・orderの相違はAD-7〜AD-10で排除されている。
- AD-2の現状記録という留保は、AD-8〜AD-10の具体的なRuleを任意化しない。Deferredにも今回のAPI・選択/表示分離・割合合成・README配置を再選択できる項目はない。
- 下位spineの旧change参照・未実装表現・percent/README原文ずれは親の参照規則で明示的に隔離されている。修正済みや新たな不具合として扱わない。
- 人間受容OQは残存するが、今回の設計記録のPASSとは別の判定である。機能試験合格、freshness、公開承認、対応OS/Python保証は本レビューから導出しない。

### 改善・処置の扱い

新規のautofix／discuss対象はない。原文ずれの保守は許可範囲外のため既存の引継ぎを維持し、OQは既存判断者へ残す。将来、C-01〜C-03を適用せず下位原文だけを切り出す運用へ変更する場合には、その切出しを別途レビュー対象とする。現時点で未指定の仕様変更や人間回答の再取得は要求しない。
