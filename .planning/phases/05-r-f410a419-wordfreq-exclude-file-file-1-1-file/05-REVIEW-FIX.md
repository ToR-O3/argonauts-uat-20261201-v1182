---
phase: "05"
review: 05-REVIEW.md
status: fixed
findings_fixed: 1
---

# Phase 05 — Code Review Fix

## Fixed Issues

### CR-01: BOMの途中で終わる不正UTF-8を空の除外ファイルとして成功扱いする

- 正本の厳密UTF-8契約に対する実装不具合として確認。承認済みの要求・仕様・設計は変更していない。
- RED: 実ファイルEF／EF BBの取得2件と実subprocess CLI text/json4件が全て失敗。InputErrorなし、終了0を観測。`test(05-03)` commit `e048609`。
- GREEN: `utf-8`厳密復号の後に`.removeprefix("\ufeff")`で先頭BOMを1つだけ除去。改行非変換・stat/open/fstat/finallyの取得境界を維持。commit `aa9ab70`。
- 標的試験: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources.py::test_exclusion_rejects_incomplete_bom tests/test_cli.py::test_exclude_incomplete_bom_is_decode_error -q -p no:cacheprovider` → 6 passed in 0.32s。
- 全回帰: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` → 609 passed in 25.83s。
- `python3 -m py_compile wordfreq/*.py`、`git diff --check`終了0。
- 以前の603件の監査結果は修正前の実行履歴。現在の証拠は609件で、旧389件も同じ全回帰に含まれる。独立verifierへ修正と追加試験を引き継ぐ。

## Retained Human Judgments

README/help文意、Phase05のfallback 5件、Phase04のpending 4件、lowメモリ消費リスクは未受容のまま。phase.complete・次工程・push・PR・マージは行っていない。
