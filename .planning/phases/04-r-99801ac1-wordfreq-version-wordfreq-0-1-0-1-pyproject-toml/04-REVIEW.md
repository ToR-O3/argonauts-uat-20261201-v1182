---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
reviewed: 2026-12-02T06:13:21Z
depth: standard
files_reviewed: 6
files_reviewed_list:
  - tests/test_cli.py
  - tests/test_version_distribution.py
  - tests/test_version_output.py
  - tests/test_versioning.py
  - wordfreq/__main__.py
  - wordfreq/versioning.py
findings:
  critical: 0
  warning: 1
  info: 0
  total: 1
  necessity: 0
status: issues_found
---

# Phase 04 Code Review Report

## Summary

指定された6ファイルを全文レビューし、CLIから呼ぶ集計・整形・入力・語抽出モジュール、および実環境の `importlib.metadata` の所有一覧・版・実パス処理も確認した。承認済みOpenSpec、統合PRD、04-CONTEXT、04-01〜05-PLANを判定根拠とした。

**結果:** Warning 1件（分類 **BLOCKER**）。通常のsetuptoolsビルドがソース側に残す `wordfreq.egg-info` によって、ソース版の未正規化表記が配布版の正規化済み表記へ切り替わる。セキュリティ欠陥・クラッシュとしてのCriticalは確認していないが、この公開動作違反は出荷前の修正が必要。

**スコープの制約:** 公式evaluation-scopeの提供結果は **degraded / no-task-commit-rows / phase-range**。SUMMARY inline YAMLの抽出不足をphase-rangeで補完したもので、`missingOnDisk=[]`。本レビューは明示された非空の6件を権威ある対象として使用し、独自のコミット範囲推測はしていない。`diff_base=7330b3abeeb775cd7621a061bd299aaaad3f1740` の差分を参照した。対象にgitignore該当なし。ルートのHERMES.md、.claudeignore、.hermes/skills、.agents/skillsは不在で、公式 `query agent-skills gsd-code-reviewer --skills-only` の出力は空だった。

**実行証拠:** このレビューで次を実行した。

```text
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest tests/test_version_distribution.py tests/test_version_output.py tests/test_versioning.py tests/test_cli.py -q -p no:cacheprovider
303 passed in 10.81s
```

これは対象4試験モジュールの結果であり、親が報告した全体325件の再実行結果ではない。合格を正しさの根拠に置き換えず、その実行で生成された隔離ソースを追加で実行し、下記不具合を確認した。wheel試験は承認済みsetuptoolsのbuild/installに限定し、追加packageは導入していない。Windows native実測は行っておらず、改行証拠はPOSIX上のCRLFストリーム再現である。

**Necessity:** 必須referenceを読み、外部TOML・配布メタデータの検証、短いwrite、shutdownの防御、試験用境界を評価した。信頼境界・承認済み失敗契約・テストシームに根拠があるため、証明できるnecessity指摘は0件。

E-04-01/02のunclassified/unresolved、およびdescriptor-lessのflagged-unverified prohibitionは **manual-onlyのまま**。本レビューはそれらの自動解決・承認・新たな人間判断の選択を行わない。構造解析・外部レビュアー証拠は提供されていない。

## Narrative Findings (AI reviewer)

### Warnings

#### WR-01: ソースビルド後のegg-infoを通常導入の所有者と誤認し、表示版が変わる

**Classification:** BLOCKER

**File:** `wordfreq/versioning.py:24-30,35-38,61-70,94-96`

**関連する試験:** `tests/test_version_distribution.py:44-49,156-166`

**Issue:** `metadata.distributions(name="wordfreq")` はwheelの `.dist-info` だけでなく、ソース直下に生成された `.egg-info` も返す。現在の分類は `locate_file("wordfreq/__init__.py")` が実行ファイルと一致するだけでこの候補を通常導入とみなし、その `files` に実行ファイルがあればメタデータの版を採用する。setuptoolsがソースビルド時に生成する `wordfreq.egg-info/SOURCES.txt` にも `wordfreq/__init__.py` があるため、この照合は通過する。結果として、同じソースのCLIがビルド前は `01.02.003`、ビルド後は `1.2.3` を表示する。ソースのTOML自体は変わっていない。

これはOpenSpec「パッケージ定義との版の一致」（`openspec/changes/r-99801ac1/specs/cli-version/spec.md:33-35,54-57`）および04-CONTEXT D-06の、ソースでは未正規化文字列を保つ契約に反する。AD-102のlocate先行分類は実装されているが、その分類条件が通常wheel以外のビルド生成物にも成立することを見落としている。

**Evidence / 再現:** 本レビューの303件実行に含まれる `normalized_install` が、承認済みの実setuptoolsビルドで次のソースを生成した。

```text
/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch/pytest-of-Yuki/pytest-45/normalized-wheel0/source
```

read_fileで確認した値:

- 同ディレクトリの `pyproject.toml:7`: `version = "01.02.003"`
- `wordfreq.egg-info/PKG-INFO:3`: `Version: 1.2.3`
- `wordfreq.egg-info/SOURCES.txt:2`: `wordfreq/__init__.py`

このソースディレクトリをcwdとして、ソースを変更せず実行:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m wordfreq --version
stdout: wordfreq 1.2.3\n
exit: 0
```

別実行の `od -An -tx1` でもstdoutは `77 6f 72 64 66 72 65 71 20 31 2e 32 2e 33 0a` と確認した。期待値は `wordfreq 01.02.003\n` である。標準ライブラリの `Distribution.files` はSOURCES.txtも読み、`PathDistribution.locate_file` はメタデータディレクトリの親から解決するため、実際のcalleeの挙動とも一致する。

既存試験は `build_wheel` のビルド**前**にだけソース版をassertし、正規化テストではビルド**後の導入先**だけをassertしている。このため全303件が合格しても、このソース状態の誤分類は検出されない。

**Fix:** ソースビルド由来の `.egg-info` を通常wheelの `.dist-info` 所有候補と区別し、ビルド生成物だけでソース経路から配布版へ切り替えないよう分類を修正する。真のwheel所有候補に対するlocate先行・RECORD破損時fail-closed・異なる複数所有者拒否は維持する。単に「近くにTOMLがあれば常に優先」へ変更すると、既存のwheel破損試験が要求するfallback禁止を壊すため不可。`build_wheel` / 正規化試験に、同一ソースをビルド後にも実行して `01.02.003` を維持するassertを追加し、同時に導入先は `1.2.3` を表示することを確認する。

### Critical Issues

該当なし。

### Info

該当なし。

---

Reviewer: gsd-code-reviewer / standard

書込みは本04-REVIEW.mdのみ。製品ソース・承認済み仕様・計画は変更せず、commit・push・PR・merge・kanban操作は行っていない。
