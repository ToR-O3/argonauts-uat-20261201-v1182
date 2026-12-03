# AD-102 addendum — WR-01 の分類規則限定改訂

## Status / authority

人の明示承認済み。対象は D-07 / AD-102 のソースビルド由来 egg-info と通常wheel候補の分類だけ。公開仕様・依存・配布形式・保証範囲は変更しない。元の `_bmad-output/initiative-r-99801ac1/architecture-r-99801ac1/architecture-r-99801ac1.md` AD-102 と04-01〜05 PLAN/SUMMARYは実行当時の歴史として保存する。本追補は元AD-102の「locate一致候補があれば常に通常導入」という分類部分だけに優先する。他のAD-102規則とAD-101/103/104、親AD-1〜4は引き続き有効。canonical文書を上書きしたことにはしない。

## Exact human provenance

読取り元 `.argonauts-line/framework-answers.json` の `[1].answers[0]`。このファイルは実行ごとに入れ替わる未追跡の配送記録であり、将来executorの恒久参照先にはしない。以下は今回実読取りした逐語転記。原記録には応答日時がなく推定しない。

**質問原文:** ソース由来egg-infoと通常wheelの所有候補を区別するため、D-07／AD-102の分類規則の改訂を承認しますか？

**選択肢1:** 改訂を承認する — ソースビルド由来egg-infoを通常wheel所有候補から区別する規則を明示する。真のwheelの所有情報破損・一覧欠落・複数所有者では、従来どおりfail-closedを維持する。その決定を正式に反映後、04-06-PLAN.md以降を作成する。

**選択肢2:** 現行規則を維持する — D-07を変更せず公開契約も満たす別の分類規則・解釈を、人が具体的に指定する。指定までは計画を保留する。

**選択肢3:** 判断を保留する — WR-01を未解決のまま保持し、計画作成を停止する。受容・override・完了とは扱わない。

**応答原文:** 改訂を承認する — ソースビルド由来egg-infoを通常wheel所有候補から区別する規則を明示する。真のwheelの所有情報破損・一覧欠落・複数所有者では、従来どおりfail-closedを維持する。その決定を正式に反映後、04-06-PLAN.md以降を作成する。

同じ配送記録 `[0].answers[0]` の質問「第04フェーズには既存の計画があります。どのように進めますか。」に対する応答は `Add more plans`。既存実行履歴を作り直さない。

## Executable classification contract

1. `executing` は実行中versioningモジュールから固定した解決済み `wordfreq/__init__.py`、`root` はその親の親。`metadata.distributions(name="wordfreq")` を全列挙し、各候補の `locate_file('wordfreq/__init__.py')` の実パスを照合する。列挙途中・locate・resolveの例外は VersionError。失敗を「候補なし」にしない。
2. 一致した候補についてのみ、metadata所在 `_path` が得られる場合はPathとしてresolveする。所在が `root / 'wordfreq.egg-info'` に完全一致し、その所在が実directoryであるものだけを、この既存setuptools構成のソース隣接build metadataとしてwheel候補から除外する。パス比較は実パス。単なる名前の末尾判定、任意のegg-info、別cwd、別root、symlinkでroot外を指すegg-infoは除外条件にしない。これは対応形式の分類であり、ファイルの真正性の認証ではない。
3. `_path` がないproviderは除外せず通常候補として既存files/METADATA由来identity検証へ送る。所在解決失敗もfail-closed。無関係な候補のfilesは読まない。ソース分類のためにTOMLの存在・内容、SOURCES.txt/RECORDの成否、版値の取得成功を調べない。ソース隣接egg-infoの版は返さない。
4. 除外後も一致する通常候補があれば全候補のfiles所有検証を実施する。既存の一覧欠落/空/対象なし/破損、hash/size異常、METADATA版欠落/重複/不正、異なる所在の複数所有者はすべてVersionError。同一metadata所在の同値重複だけ許す。正常TOMLやソース隣接egg-infoが共存しても、この失敗からソースへ戻さない。
5. 通常候補がないときだけ既存 `_source_version(root)` を呼ぶ。ソースはbuild前後とも `[project].version` 未正規化文字列を返す。TOML欠落・解析/読取失敗・name/type/空/dynamic等の不正は既存のVersionError。egg-infoの正規化版で隠さない。
6. 両経路とも既存 `_validate_version`、`resolve_version() -> str / VersionError`、CLIのUTF-8/LFと取得失敗診断/終了契約を維持。公開版やbuild設定は変更しない。

## Acceptance and scope

実際に同じ隔離sourceを `01.02.003` でビルドし、build前・build後のsourceは `b'wordfreq 01.02.003\n'`、そのwheelはZIP METADATA由来 `b'wordfreq 1.2.3\n'`。build済みsourceをコピーして定義を壊した全ケースはstdout空/取得失敗1行/終了1。実wheelの破損は正常TOMLとegg-infoがそばにあっても失敗のまま。

追加packageを承認したものではない。既存setuptoolsの隔離build/install限定承認は04-04-SUMMARY.mdおよび04-VALIDATION.mdの逐語記録を同一scopeで再利用する。SUS / unknown-downloadsを維持。新package/用途なら実行前にblocking-humanで停止。

この文書は計画上の決定記録。WR-01修正・機能合格・phase完了ではない。04-VERIFICATION.mdのgaps_foundと4 manual-only/unclassified flagは未解決のまま。
