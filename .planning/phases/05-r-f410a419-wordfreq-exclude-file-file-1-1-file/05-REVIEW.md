---
phase: 05-r-f410a419-wordfreq-exclude-file-file-1-1-file
reviewed: 2026-12-02T15:15:39Z
depth: standard
files_reviewed: 10
files_reviewed_list:
  - README.md
  - tests/test_aggregator.py
  - tests/test_cli.py
  - tests/test_sources.py
  - tests/test_sources_boundary.py
  - tests/test_tokenizer.py
  - wordfreq/__main__.py
  - wordfreq/aggregator.py
  - wordfreq/sources.py
  - wordfreq/tokenizer.py
findings:
  critical: 1
  warning: 0
  info: 0
  total: 1
  necessity: 0
status: issues_found
---

# Phase 05: Code Review Report

**Reviewed:** 2026-12-02T15:15:39Z
**Depth:** standard
**Files Reviewed:** 10
**Status:** issues_found

## Summary

ブランチ `argonauts/line/r-f410a419`、diff_base `cc47be591747d0913d1490255cfd1eafe42e3833`、親が解決済みの task-commits スコープ10ファイルをすべて全文確認した。変更差分に加え、呼出し先の formatter/versioning、正本仕様、05-CONTEXT、AD-101〜AD-106の設計を読み、取得失敗の伝播、引数優先順、Unicode境界、集合除外、純粋段の非破壊性、試験の信頼性を検討した。セキュリティ・正確性・保守性・necessityを対象とし、性能要件は追加していない。

不正UTF-8の除外ファイルが正常終了として受理される具体例を1件確認した。これは正本の厳密UTF-8復号と失敗時終了2の契約に反するためBLOCKERとする。necessity参照は読了し、証明可能な不要実装の指摘はない。stat前検査とopen後fstatはファイルシステムという信頼境界と実在する置換競合を扱うため、重複という理由だけでは不要としない。

fallowは無効、外部レビューレーンの指定もないため、Structural Findings節は設けない。HERMES.md、ローカルの `.hermes/skills/`・`.agents/skills/`、`.claudeignore` は存在せず、agent-skillsの読取専用問い合わせは追加スキルを返さなかった。スコープ中にgitignore対象はなかった。

親が報告した603テスト合格、Nyquist gap 0、security L1 blocking 0は本レビューの正確性証明とはしない。全体試験は再実行せず、下記の境界再現だけを実行した。人間によるREADME/help意味レビュー、Phase05の5つのfallbackフラグ、Phase04のpending 4件は未受入のままとし、本レビューで承認済みに変更しない。承認の根拠は親指定の `bb31140` と `.argonauts-line/framework-answers.json` の人間保存回答であり、承認不足を新たなBLOCKERにはしていない。low-memoryの既存open risk、UI skippedの扱いも変更しない。

## Narrative Findings (AI reviewer)

## Critical Issues

### CR-01: BOMの途中で終わる不正UTF-8を空の除外ファイルとして成功扱いする

**Severity:** BLOCKER
**File:** `wordfreq/sources.py:43-45`
**Issue:** `encoding="utf-8-sig"` のTextIOWrapperは、ファイル全体が `EF` または `EF BB` の場合、UTF-8として不完全なバイト列でも `UnicodeDecodeError` を送出せず空文字列を返す。結果として48行目のエラー変換は働かず、CLIは空の除外集合で入力を集計し、標準出力あり・終了コード0となる（`wordfreq/__main__.py:118-121,127-130`）。正本 `openspec/changes/r-f410a419/specs/word-exclusion/spec.md:10,105-115` と設計AD-102の厳密復号・不正UTF-8時の標準出力なし／終了2に違反する。

**Evidence:** 現環境のPythonで、実際の `ExclusionFileSource.read_text()` と `cli.main()` を呼び出して再現した。ファイル境界だけをmockし、openの代わりに実物の `io.TextIOWrapper(io.BytesIO(data), encoding=指定値, newline=指定値)` を返した。stat/fstatは通常ファイル、入力本文は `apple` とし、復号・行解釈・計数・整形・終了処理は製品コードのまま実行した。実ファイルによるE2Eとは区別する。

```text
bytes=b'\xef' strict_utf8=UnicodeDecodeError source='' cli_exit=0 stdout='1\tapple\n' stderr=''
bytes=b'\xef\xbb' strict_utf8=UnicodeDecodeError source='' cli_exit=0 stdout='1\tapple\n' stderr=''
bytes=b'\xef\xbb\xbf' strict_utf8='\ufeff' source='' cli_exit=0 stdout='1\tapple\n' stderr=''
bytes=b'\xe3\x81' strict_utf8=UnicodeDecodeError source=InputError cli_exit=2 stdout='' stderr="wordfreq: exclusion file: exclude.txt: 'utf-8' codec can't decode bytes in position 0-1: unexpected end of data\n"
```

完全なBOMだけのファイルが空として成功すること自体は正しい。問題はBOM未完の2種類まで同様に成功する点である。既存の `tests/test_sources.py:319-323` のtruncated-utf8ケースは `E3 81` であり、このBOM接頭辞固有の失敗を検出しない。これは独立したテスト品質指摘ではなく、同一不具合の見逃し箇所である。

**Fix:** 同じ通常ファイル検査・fd所有・改行非変換を維持したまま、UTF-8を厳密に復号してから先頭のU+FEFFを1つだけ明示的に取り除く。例えば当該withブロックを次のように変更する。UTF-8の復号例外は既存のInputError変換へ流れる。

```python
with open(descriptor, "r", encoding="utf-8", newline="",
          closefd=False) as source:
    return source.read().removeprefix("\ufeff")
```

`EF`、`EF BB` の単体取得失敗と実CLIの終了2／stdout空／役割・パス・復号原因の診断を回帰試験へ追加する。完全BOMのみの空結果、二重BOMの2つ目保持、途中BOM保持も維持する。本レビューでは修正していない。

---

_Reviewed: 2026-12-02T15:15:39Z_
_Reviewer: Hermes (gsd-code-reviewer)_
_Depth: standard_
