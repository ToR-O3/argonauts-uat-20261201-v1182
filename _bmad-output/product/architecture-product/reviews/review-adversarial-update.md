# Adversarial review — product architecture update

## 判定

**PASS（非阻害の低重要度指摘あり）。** 対象spineのAD-1〜AD-5に、明示参照されたfeature AD-101〜AD-104と承認済みAD-102追補を合わせて適用した場合、全規則を守った二つの下位単位が接続不能になる具体的反例は見つからなかった。重大・高・中の設計穴は報告しない。低重要度の参照保守事項を末尾に記す。

これは設定レンズ2の意味的レビューの判定であり、Reviewer Gate全体の判定、実装の新規実行合格、人の受入完了ではない。

## 範囲・根拠

対象全文：`_bmad-output/product/architecture-product/architecture-product.md`（1〜134行）。公式 `bmad-architecture` の `references/reviewer-gate.md` と設定レンズ2「全ADに適合する二つの下位単位の不互換反例」を使用した。

全文を読んだ主要参照：

- 製品PRD：`_bmad-output/product/prd/prd-product.md`。
- feature PRD：`_bmad-output/initiative-r-99801ac1/prd/prd-r-99801ac1.md`。
- feature spine：`_bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md`。特にAD-101（45行）、AD-102（51行）、AD-103（57行）、AD-104（63行）。
- 承認済み限定追補：`.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-AD-102-ADDENDUM.md`。優先範囲は5行、分類の実行契約は25〜30行。
- 同フォルダ `04-VERIFICATION.md`。現在の判定と人間判断の残存を確認。
- 現行仕様 `openspec/specs/cli-version/spec.md` および履歴 `openspec/changes/archive/2026-12-02-r-99801ac1/specs/cli-version/spec.md`。
- `wordfreq/__main__.py`、`versioning.py`、`sources.py`、`tokenizer.py`、`aggregator.py`、`formatters.py`、`pyproject.toml`、`tests/test_cli.py`、`tests/test_tokenizer.py`、`tests/test_aggregator.py`。
- 対象フォルダの `.memlog.md` と既存 `review-lint.json`。

コードとテストは契約解釈の照合材料であり、テストを読んだことを実行合格とは扱わない。既存lint記録は `ok: true` / findingsなしであるが、本レンズが再実行した結果ではない。

## 反例の探索と棄却理由

### 1. 共有データの形と意味

**試みた対：** 集計担当Aが `(count, word)` や辞書を返し、整形担当Bが `(word, count)` のリストを消費する。別案として、tokenizerが生の大文字語を返し、集計側が独自に正規化する。

**結果：不成立。** 製品AD-2（59〜69行）が `str → Iterable[str] → Counter[str] → list[tuple[str, int]] → str` を固定し、tupleの位置も明記する。正規化はtokenizer、件数と順序はaggregator、直列化はformattersの単一所有である。形の変更や下流の再正規化は明文違反になる。一度消費するIterableという契約もあり、CLIが同じIteratorを二度走査して結果を失う案は適合実装とは言えない。

**試みた対：** 上位選択担当が同数時の別順序を選び、formatterが辞書順に再ソートして帳尻を合わせる。

**結果：不成立。** 下流の再ソートはAD-2違反。表中の現状値を受入条件そのものとはしない注記はあるが、異なる前提が出た場合は個別実装せずSofiaが横断要求を整合し契約更新する規則（69行）がある。現状列を無視して各epicが勝手に別仕様を完成できる余地とは読めない。未具体化の受入条件を本レンズが新規決定する必要はない。

### 2. 所有の競合と状態変更

**試みた対：** formatterが集計結果を破壊的にソートし、別formatterが同じリストの元順序を期待する。集計担当が入力Counterを切り詰めて再利用側を壊す。各能力が独自版取得器を持つ。

**結果：不成立。** AD-2は呼出し元のCounter・リストを変更しない。AD-1は合成をCLIだけに置き、各段の相互importとI/Oを禁じる。AD-5とfeature AD-102は版取得を `wordfreq.versioning.resolve_version() -> str` / `VersionError` に単一化し、CLI版分岐以外からの利用、永続キャッシュ、入力ファイルへの接触を禁じる。ローカル変換結果以外に共有DBや常駐サービスを新設する案もStructural Seedに反する。

現物でもaggregatorは新Counter・sorted結果を返し、formatterは結果文字列を返す構成であり、この責務分割と衝突しない。

### 3. 版指定の分類と通常経路

**試みた対：** CLI担当Aがargparseのversion actionでhelpとの先着順を採り、担当Bが先行走査で版優先を期待する。`--version=xyz` や `--ver` を版表示扱いする担当と、拒否する担当を組み合わせる。

**結果：不成立。** 製品AD-3/AD-5の参照先feature AD-101が、最初の単独 `--` より前の完全一致トークンだけを通常解析前に選ぶと固定する。他引数の検証を先行させず、重複も一度だけ。版の短縮・値付き・省略は拒否する一方、既存 `--top` / `--format` の一意省略は維持する。action順序へ委ねる案は明文違反。

**試みた対：** help担当が動的な版を埋め込み、通常集計が版メタデータを初期化する。壊れたTOMLにより版を指定しない実行まで失敗させる。

**結果：不成立。** AD-5とfeature AD-101はhelpを静的案内とし、通常集計・helpで版取得しない。feature AD-103も既存集計の出力方式の便乗変更を禁じる。現行CLIも先行分岐後に通常parserを構築しており、通常経路と版経路の合成責任は二重化されていない。

### 4. ソース／wheelと所有者の分類

**試みた対：** resolver担当AがTOMLの有無でソースを判定し、担当Bがlocate一致でwheelと判定する。あるいは、同名の最初の配布を採る／所有一覧が壊れていればソースへfallbackする。

**結果：不成立。** feature AD-102は実行中 `wordfreq/__init__.py` の解決済み実パスと各候補のlocateを先に照合する。列挙・照合失敗は候補なしへ変換できず、通常所有候補がある場合はfiles検証を要求する。複数の異なる所有者や所有・版破損はエラーであり、正常TOMLが隣接してもfallbackは許されない。

**試みた対：** build後のソース隣接egg-infoを、一方がwheel所有者、他方がソース残留物と解釈する。任意の `.egg-info` をすべて除外する。

**結果：不成立。** 製品AD-5（87行）が承認済みAD-102追補を明示的に取り込み、追補5行が元AD-102のlocate一致分類部分にだけ優先する。追補25〜30行により、locate一致後、実source root直下の解決済み `wordfreq.egg-info` かつ実directoryだけを限定除外する。別root・外向きsymlink・単なる末尾一致は除外できない。`_path` がないproviderは通常候補に残し、所在解決失敗はfail-closed。除外後も真の通常候補があれば所有検証し、失敗からソースへ戻さない。

旧AD-102だけを適用する実装は、参照追補を含む「全ADに従う実装」ではない。承認済み例外を未承認の緩和として再指摘する根拠はない。

### 5. 版表記と終了の所有

**試みた対：** ソース担当が `01.02.003` を `1.2.3` へ正規化し、CLI担当が元文字列を期待する。別案として版を頻度JSONへ混ぜる。

**結果：不成立。** feature AD-102と追補はソースの未正規化文字列とwheelの配布メタデータ表記を別基準として固定する。製品AD-5は版をAD-2の段間データに混ぜない。resolverの戻り値は非空の単一行であり、注入制御も参照先にある。

**試みた対：** resolverがprintして終了し、CLIも出力する。CLIがwrite成功だけで0とし、flushや終了時再flushで異なるコード・診断が出る。Windowsでテキスト改行変換を使う。

**結果：不成立。** 製品AD-3とfeature AD-103は出力・終了をCLIだけに置き、UTF-8バイト列とLF、flush成功後の0、取得失敗のstdout空／診断1行／1、パイプ切断のstderr空／1、その他出力失敗の診断／1を固定する。終了時の再flushも管理対象である。部分出力の巻戻しを不要とする点まで共通なので、失敗後の部分stdoutを異なる仕様として誤認しない。

### 6. 検証・承認を別の状態変更にしない

**試みた対：** 試験担当AがPOSIX上のLF再現をnative Windows合格と扱い、担当BがWindows実測を要求する。文書担当が試験記録から自動的に人間flagを受容済みにする。

**結果：不成立。** feature AD-104が実ソース／通常wheelの証拠と内部障害注入を区別し、Windows証拠の種別を明示する。製品AD-4およびOpen Questions（134行）は、機能記録と受入完了を分離し、`04-VERIFICATION.md` の `human_needed` と4件の未受容判断を保持する。記録の26/26・389件を今回の独立試験結果へ転用したり、受入状態を変更したりすることはできない。

## 非阻害指摘

### ADV-U-01 — Low：参照先feature spineにarchive前のOpenSpecパスが残る

- **場所：** feature spine frontmatter sources 15行の `../../../openspec/changes/r-99801ac1/specs/cli-version/spec.md`。
- **観測：** 当該パスの読取りはFile not found。探索により現行 `openspec/specs/cli-version/spec.md` と履歴 `openspec/changes/archive/2026-12-02-r-99801ac1/specs/cli-version/spec.md` を発見し、両方を全文確認した。
- **影響：** 下位担当が参照を機械的に辿る場合に中断・探索追加が必要。今回の製品AD-5からfeature AD-101〜AD-104と承認済み追補への直接参照は有効で、本文に必要な接続契約も残っている。このため全AD適合の不互換反例や、製品spine更新を止める設計穴には数えない。
- **扱い：** **defer**。feature文書の参照保守を許可された工程で現行specと必要な履歴参照を整理する。本レンズは対象外文書を修正しない。新AD追加・人の新規設計判断は不要。

## 完了境界

- このレビューだけを `reviews/review-adversarial-update.md` に保存した。spine、memlog、コード、試験、kanban、承認・受入状態は変更しない。
- 動作試験・build/install・文書検査コマンドは実行していない。既存検証報告を参照しただけで、再検証合格を主張しない。
- 補助スキルの直接ファイル読取りは工程scope guardに拒否されたため迂回せず、許可されたbmad-architecture入口とレビュー範囲で完了した。
- 指摘のために根拠のない新要件・サポート保証・共有基盤を追加しない。今回の判定によって既存の人間判断待ちを解除しない。
