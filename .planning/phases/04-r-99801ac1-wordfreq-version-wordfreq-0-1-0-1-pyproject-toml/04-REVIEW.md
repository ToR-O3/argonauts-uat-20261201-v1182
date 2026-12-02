---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
reviewed: 2026-12-02T08:26:42Z
depth: standard
files_reviewed: 3
files_reviewed_list:
  - tests/test_version_distribution.py
  - tests/test_versioning.py
  - wordfreq/versioning.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
  necessity: 0
status: clean
---

# Phase 04: 独立コードレビュー

## Summary

**結果: 指摘0件。** 明示された3ファイルを全文、standard深度でレビューした。今回の範囲で再現・立証できる不具合、セキュリティ欠陥、試験信頼性の欠陥は見つからなかった。これはPhase全体の受入・完了判定ではない。

判定根拠として承認済み `04-CONTEXT.md` と `04-AD-102-ADDENDUM.md` を読み、`wordfreq/__main__.py` の呼出・診断・終了境界、`wordfreq/__init__.py` と `pyproject.toml` も参照した。旧WR-01は旧報告の宣言ではなく、現在の分類実装と実build/installを用いる回帰の観測で再評価した。

### スコープと来歴

- 権威ある対象は指定された上記3ファイル。04-06/07の新SUMMARYのkey-filesと照合した。
- 提供された公式resolverの来歴は **degraded / no-task-commit-rows / phase-range**。先行レビュー以後のphase-rangeで裏付けられた明示スコープとして使用した。resolverを今回独立再実行したとは主張しない。
- 指定された `diff_base=251e285ef53e67f0bb391b5069e4889ff45399b0` と現在の対象ファイルとの差分を確認した。独自の基点推測・スコープ拡張は行っていない。
- ルートの `HERMES.md`、`.claudeignore`、`.hermes/skills/`、`.agents/skills/` は不在。公式 `query agent-skills gsd-code-reviewer --skills-only` は成功し、出力は空。対象3ファイルにgitignore該当なし。
- 構造解析pre-passおよび外部レビュアー証拠は提供されていない。

### 実装・境界の確認

1. **旧WR-01のbuild後source誤分類:** `wordfreq/versioning.py:31-44` は列挙・locate実パス照合を完了してから限定除外を適用する。`21-28` の除外条件は所在の解決先が固定root直下の `wordfreq.egg-info` に完全一致する実directoryであること。TOMLの存在・版値、files取得成功を分類に使わない。これは追補の分類契約と一致する。真正性認証とは扱わない。
2. **限定除外の境界:** `tests/test_versioning.py:299-377` は別名・入れ子・通常dist-info、欠落・file・root外symlink、所在なしprovider、所在resolve失敗、無関係候補を確認する。所在なしproviderは既存files由来identity経路へ進み、所在解決失敗はVersionErrorのcauseに残る。
3. **sourceの版・失敗:** `tests/test_version_distribution.py:160-252` は同一定義のbuild前後sourceを未正規化 `01.02.003`、wheelをZIP METADATA由来 `1.2.3` と別々にassertする。実build由来egg-infoの存在・locate・正規化版を確認したうえで、不正/欠落TOMLと到達確認付きPermissionErrorを公開CLIのstdout/stderr/終了値で検証する。共有source定義の非破壊もassertしている。
4. **実wheel混在のfail-closed:** `wordfreq/versioning.py:43-84,107-112` はegg-info除外後の通常候補に従来のfiles・版・identity検証を適用し、失敗からsourceへ戻らない。`tests/test_version_distribution.py:341-405` は正常TOMLと実source egg-infoが同居する実wheelに対して15種の破損を作り、自然列挙とegg-info先頭/末尾の全結果を個別assertする。正常混在と同一metadata重複の対照もある。順序操作は実Distributionの列挙順のみで、resolverやCLI出力を置換していない。
5. **呼出境界:** `wordfreq/__main__.py:85-101` はresolverからのVersionErrorを取得失敗診断・終了1に変換し、成功時だけbytes出力へ進む。resolver自体は標準入出力・終了を所有せず、今回の変更でその境界は変わっていない。

### 独立実行証拠

本レビューで以下を実行した。親の全389件結果を独立正当性証明に流用していない。

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider tests/test_versioning.py tests/test_version_distribution.py -q --basetemp "$TMPDIR/phase04-independent-review"
152 passed in 11.84s
exit: 0
```

実wheel build/install、build前後source、不正定義・読取障害、混在破損・正常対照を含む対象2試験モジュールの実行結果である。全suiteの再実行結果ではない。試験合格だけでcleanにせず、上記の分類順序・所有検証・例外伝播・assertの境界も全文読解した。`git diff --check -- tests/test_version_distribution.py tests/test_versioning.py wordfreq/versioning.py` も終了0。

build/installは承認済み追補が再利用を認めた既存setuptoolsによる隔離ローカルwheel検証の範囲。新package・実行依存・公開配布の保証は追加していない。SUS / unknown-downloadsの既存判断を安全性認定に昇格させない。

### Necessityと未解決事項

`necessity-review.md` を読んで評価した。TOML・配布メタデータは外部ファイルの信頼境界であり、失敗契約の検査やproviderのテストシームについて、不要であると立証できる指摘はない。necessityは0件で、totalへの加算はしていない。

**E-04-01/02はunclassified/unresolvedのまま保持する。descriptor-less禁止事項2件もmanual-only / flagged-unverifiedのまま。** 本レビューは新たなdescriptor、backstop、override、人の受容を作成しない。Windows native実測は行っておらず、既存Windows改行証拠はPOSIX上のCRLF stream再現という限定を維持する。既存 `04-VERIFICATION.md` のgaps_foundを本報告で書き換えたことにはせず、独立phase再検証と人間判断は別に残る。

## Narrative Findings (AI reviewer)

### Critical Issues

該当なし。

### Warnings

該当なし。旧WR-01の実装上の問題は、承認済み限定分類と本レビューの実build回帰で再現せず、新規指摘として残す根拠はなかった。

### Info

該当なし。

---

Reviewer: gsd-code-reviewer / standard

永続成果物の書込みは本04-REVIEW.mdのみ。source・tests・承認済み文書・STATE・ROADMAPは変更していない。試験一時生成物はprofile scratch配下。commit・公開・merge・board遷移は行っていない。
