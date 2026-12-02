# Adversarial review — product architecture update

## 判定

**PASS（この設定レンズの範囲）。全ADに適合したまま接続時に衝突する二つの下位unitの反例は確認できなかった。** 型・意味の所有・状態変更・取得順序・版／help／引数エラーの優先を攻撃したが、下記の候補はいずれも明文規則違反となり、適合する反例としては成立しない。設計穴としての追加指摘はない。

これはReviewer Gateの設定adversarialレンズ単体の判定であり、Gate全体の合格、機能試験合格、verificationのfreshness、人間受容を意味しない。Phase04の4件とPhase05の7件の`human_needed`は未受容のまま維持する。

## 実行契約と範囲

- 対象：`_bmad-output/product/architecture-product/architecture-product.md`（全文、AD-1〜AD-6）。
- 公式入口：`bmad-architecture`と`references/reviewer-gate.md`をロードし、`resolve_customization.py --key workflow`で現地設定を解決した。採用した設定レンズは`finalize_reviewers`の「全ADを逐語的に守った二つの下位unitの不互換反例を構成する」項目。他の設定レンズやrubric walkerの代行はしていない。
- 先に一般`bmad-review`もロードしたが、本成果物は上記の委譲された公式Reviewer Gateレンズに従う。一般adversarialの件数目標のために、棄却した攻撃を欠陥として水増ししない。
- 独立レビューとして報告のみを行い、対象spine、下位spine、memlog、コード、試験、受容状態は変更しない。
- 実際に実行した公式`lint_spine.py --workspace _bmad-output/product/architecture-product`は`ok: true`、`total_findings: 0`。これは構造検査であり、以下の意味的判定とは別の証拠である。

### 読み取った接続根拠

- 除外feature：`_bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md`全文。AD-101〜AD-106を参照。
- 版feature：`_bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md`全文。AD-101〜AD-104を参照。
- 親AD-5が取り込む`.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-AD-102-ADDENDUM.md`全文。元の分類規則に優先する範囲を確認。
- 除外の現行正本：`openspec/specs/word-exclusion/spec.md`全文。下位の旧changeパスではなく、親AD-6が指定する現行仕様を使用。
- 実コード：`wordfreq/__main__.py`、`sources.py`、`tokenizer.py`、`aggregator.py`、`formatters.py`、`versioning.py`全文。
- Phase04/05の`VERIFICATION.md`は該当箇所を検索し、両方の`status: human_needed`と未受容事項の分離を照合。既存報告の試験数を今回の実測として流用していない。

## 反例候補と適合性の検査

以下のA/Bは独立して作る下位unitまたはそれらの接続担当を表す。現物コードが同じ方式であることだけで反例を棄却せず、必ず拘束するADを挙げる。

### 1. 型：除外語の遅延Iteratorと不変集合の衝突

- **構成：** A（tokenizer）が名前の`iter_`から除外語をIteratorで返す。B（CLI／aggregator）が集合への所属検査を繰り返し、途中から除外が効かなくなる。
- **棄却：** 親AD-2表L68〜70と除外AD-103 L69が、除外入口の戻り値を`frozenset[str]`と明記する。入力語の`Iterable[str]`とは別境界である。受取側の`AbstractSet[str]`はIteratorを許す契約ではない。
- **現物照合：** tokenizer L25〜29はfrozensetを返し、CLI L115〜127が別引数として接続する。

### 2. 型：語と件数の位置／既存1引数計数の衝突

- **構成：** Aが`(count, word)`を返し、Bが`(word, count)`を消費する。別案ではAが除外引数を必須にし、除外なしの既存利用Bが呼べなくなる。
- **棄却：** 親AD-2 L71〜73が`Counter[str]`と`list[tuple[str, int]]`およびtuple順を固定する。親AD-6 L99と除外AD-104 L75は空集合既定と既存1引数呼出しを維持する。
- **現物照合：** aggregator L7〜16、formatters L5〜13の型・引数順と一致する。

### 3. 意味の所有：入力語と除外項目の正規化の分裂

- **構成：** A（入力tokenizer）はcasefold、B（除外側）はlowerやNFCを使い、`Straße`／`STRASSE`やNFC／NFDで不一致になる。別案ではBが`don't`を入力用tokenizerへ渡し、`don`と`t`を除外する。
- **棄却：** 親AD-6 L99が同じcasefold処理の共有と除外行の再トークン化禁止を規定する。除外AD-103 L69と現行spec L40〜57はcasefoldだけ、NFC/NFDなし、行全体という意味を固定する。aggregatorでの再正規化も除外AD-104が禁止する。
- **現物照合：** tokenizerの両入口はL14〜15の`_normalize`を共有する。

### 4. 所有：BOM・改行を取得側と解釈側の両方が加工する

- **構成：** A（sources）が汎用改行変換を行い、B（tokenizer）がLF分割を行うため、`apple\rpear`が二つの除外項目になる。別案では両unitがBOMを除き、先頭二つのBOMが双方とも消える。
- **棄却：** 親AD-2 L68、除外AD-102 L63が厳密UTF-8・先頭BOMを一つだけ除去・改行未変換をsourcesに固定する。除外AD-103 L69はLFだけの分割、途中BOMの非加工を固定する。通常FileSourceまで同じ処理に変える案も親AD-6と除外AD-102に反する。
- **現物照合：** sources L43〜45は`newline=""`と`.removeprefix("\ufeff")`、tokenizer L27は`split("\n")`。spec L9〜38と整合する。

### 5. 状態変更：集合・Counter・整形用リストの破壊

- **構成：** A（aggregator）が計数しながら共有除外集合を消費・削除する。Bが同じ集合で次の呼出しを行うと結果が変わる。別案ではtopがCounterを切り詰め、formatterが渡されたリストをin-place sortする。
- **棄却：** 親AD-2 L63、親AD-6 L99、除外AD-104 L75が集合・Counter・リストの非破壊とプロセス共有キャッシュの禁止を規定する。呼出し結果の共有状態への保存も許されない。
- **現物照合：** 計数は新Counter、topは`sorted`による新リスト、formatterは新文字列を返す。

### 6. 順序：topの後で除外し、出力形式別に不足を補う

- **構成：** Aが`a a a b b c d`を先にtop 2へ絞り、Bが`a`を除外して`b`だけを返す。別形式のBは再計数して`b,c`を返し、形式間で結果が割れる。
- **棄却：** 親AD-6 L99と除外AD-101/104は計数前の除外、除外後の共通top／formatterを規定する。親AD-2は下流の再集計・再ソートを禁止する。spec L59〜77は`b,c`の順序と全件除外時の両形式を明示する。
- **現物照合：** CLI L127〜128は除外付きcount→top→選択formatterの一経路。

### 7. 順序：AD-2表の入力行を先に読む

- **構成：** A（CLI）が表のFileSource行を実行順と読んで入力を先に取得し、B（除外取得側）は除外の失敗が先に報告されると期待する。入力も除外も不存在なら終了1／2が割れる。
- **棄却：** 現行の親AD-2 L63は表の行順を取得順ではないと明記し、AD-3 L81は引数検証→除外取得・正規化完了→入力取得を明記する。除外AD-105 L81とspec L105〜135も同じ順序である。旧レビューの表現上の曖昧さを現行の穴として再掲しない。
- **現物照合：** CLI L110〜127はこの順に取得する。

### 8. 所有と失敗：同じInputError・同じパスから役割を失う

- **構成：** A（除外source）とB（入力source）は同じInputErrorを返すため、CLIが一つのcatchで常に終了1とする。同じ不存在パスを両役割に指定すると誤診断になる。
- **棄却：** 親AD-6 L99と除外AD-105 L81は例外クラスではなく取得役割により診断・終了を分ける。除外は役割・指定パス・原因をstderrへ示し2、入力は1、いずれも失敗前の頻度stdoutなし。共通catchで役割を捨てる案は適合しない。
- **現物照合：** CLI L116〜126は別の取得try/catchを持つ。sourcesは出力・終了を行わない。

### 9. 優先：版表示と除外のFILE不足／helpが競合する

- **構成：** A（除外引数処理）が`--exclude --help --version`をFILE不足2にする。B（版処理）は版表示0を期待する。逆順ならBだけが先に実行されるという順序依存も試みた。
- **棄却：** 親AD-3/5/6と版AD-101 L45が、最初の単独`--`より前の完全一致`--version`を通常解析・検証より先に選ぶ。除外AD-105のFILE不足とhelpの関係は通常解析経路の中での規則であり、版分岐の上書きではない。`--exclude --help`だけなら2、版トークンを追加すれば他引数を検証せず版分岐となる。
- **現物照合：** `_has_version` L14〜20が先に走り、CLI L94〜108の後でのみparserを構築する。AD-3の版／除外の参照先も現在はfeature ID付きで区別されている。

### 10. 優先：`--`以降の版風ファイル名／重複除外の前の不正パス

- **構成：** Aが`--`以降の`--version`も版要求として扱い、Bは通常のファイル名として扱う。別案ではAが複数除外指定の前の不存在ファイルも検査し、Bは最後だけを有効とする。
- **棄却：** 版AD-101 L45は最初の単独`--`で走査終了とする。除外AD-105 L81とspec L79〜103は最後のFILEだけ使用し前のパスを検査しない。どちらも異なる選択を許す余地はない。
- **現物照合：** 版走査は`--`でbreakし、除外はparserが確定した一つの`args.exclude`だけを読む。

### 11. 所有：版・除外がそれぞれCLI合成を増設する

- **構成：** A（除外feature）が葉同士をimportして除外を組み立て、B（版feature）が別の版取得器をhelp初期化時に呼ぶ。あるいは除外featureの依存図にversioningがないため、既存版経路を削除する。
- **棄却：** 親AD-1は合成をCLIだけ、葉間importなしとし、AD-5は版境界と版分岐だけの呼出しを固定する。AD-6は版の先行選択・取得分離を維持する。除外AD-101の図だけを全製品の依存図と読んでversioningを削除する案は、親AD-5/6に適合せず、二つの適合unitの反例ではない。
- **現物照合：** CLIのimportと先行分岐は一か所。通常集計と静的helpでresolverを呼ばない。

### 12. 状態変更：版の出力失敗処理が通常集計を変える

- **構成：** A（版担当）がUTF-8/LFと再flush抑止を全stdoutへ適用し、B（通常集計担当）の既存出力方式を変える。逆案ではresolverが直接printしてCLIも版を出す。
- **棄却：** 版AD-103 L57は版経路のwrite／flush／終了時再flushをCLIに閉じ、既存集計経路の出力方式の便乗変更を禁止する。親AD-3/5はresolverの標準入出力と終了を禁止する。出力失敗後の部分バイトの巻戻しを要求しない点も版AD-103で共通化される。
- **現物照合：** `_quiet_failed_stdout`の呼出しは版出力の失敗分岐L102〜107に限られ、通常出力はL129に残る。

### 13. 優先：版所有候補とsource隣接egg-infoの分類

- **構成：** A（版resolver）がlocate一致のbuild残留egg-infoをwheelと扱い、B（利用側）はソース定義の未正規化表記を期待する。別案では正常TOMLを理由に壊れたwheel所有情報を無視する。
- **棄却：** 親AD-5 L93が限定追補を明示採用する。追補L25〜30は実source root直下の実directoryのegg-infoだけを除外し、それ以外の所有候補の破損はfail-closed、通常候補なしのときだけsourceへ進むと規定する。一般のegg-info除外や破損からのfallbackは認めない。版は親AD-2の集計データに混ぜないので、除外集合との所有競合もない。
- **現物照合：** versioning L21〜44、L48〜84、L107〜112はこの分類と取得境界に対応する。

### 14. 承認状態：lintやコード整合からhuman_neededを解除する

- **構成：** A（設計担当）がlintとコード整合をもって受入完了とし、B（検証担当）が文意・要求分類・禁止事項の明示判断を待つ。
- **棄却：** 親AD-4 L87とOpen Questions L152〜154は、文書検査／既存試験記録と受入完了を分離し、既存4件と除外7件を別に維持する。今回のレビューがこれらを自動受容することは全AD適合ではない。
- **確認：** 04/05のVERIFICATIONはいずれも`human_needed`。本レビューはそれらを編集・再判定していない。

## 上位所見

1. **新しい接続面は閉じている。** 除外本文`str`、正規化済み`frozenset[str]`、計数入口`AbstractSet[str]`が別境界として明記され、casefold・行解釈・計数・並び・直列化の所有が重複しない。
2. **横断する順序と優先が明文化されている。** 版の先行選択、通常引数検証、除外取得・正規化、入力取得、計数前除外、共通top・整形という接続が一意。AD-2表を実行順と誤読する候補も現行注記で防がれている。
3. **受容状態は変更しない。** このレンズに穴が見つからないことと、人の受容・実行保証は別。4件と7件の保留、および親更新後のfreshness再照会の留保は維持する。

## 変更・検証の境界

保存したのは本reviewファイルだけ。spine変更なし。公式lintの実行結果は上記のとおりで、機能試験・wheel build/install・公式freshness照会・line全体の検査は実行していない。既存の参照保守事項（下位のarchive前changeパス）は親AD-6とOpen Questionsで現行正本へ案内済みであり、新しい不互換反例として数えない。
