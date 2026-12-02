---
status: testing
phase: 06-r-6d12270f-wordfreq-2026
source: [06-VERIFICATION.md]
started: "2026-12-03T04:02:10+09:00"
updated: "2026-12-03T04:02:10+09:00"
---

## Current Test

number: 1
name: A1: 任意の --exclude-short と未指定時の従来動作を、採用時に依頼者が再確認する。
expected: |
  固定2文字・数字も同条件という決定と区別して、任意選択・未指定互換の未確認仮定について明示的な判断が残る。現時点では追加承認済みにしない。
awaiting: user response

## Tests

### 1. A1: 任意の --exclude-short と未指定時の従来動作を、採用時に依頼者が再確認する。
expected: 固定2文字・数字も同条件という決定と区別して、任意選択・未指定互換の未確認仮定について明示的な判断が残る。現時点では追加承認済みにしない。
result: [pending]

### 2. E-06-01: REQ-06 の参照だけの要求文と FR-101/OpenSpec の具体的条件を、人が照合して未分類edgeを判断する。
expected: unclassified/unresolved、verification=nullを維持し、手動確認の結論が明示されるまで機械分類済み・受容済みにしない。
result: [pending]

### 3. E-06-02: REQ-07 の参照だけの要求文と FR-102/OpenSpec の数字条件を、人が照合して未分類edgeを判断する。
expected: unclassified/unresolved、verification=nullを維持し、数字の試験合格をedge分類・受容の代わりにしない。
result: [pending]

### 4. P-06-01: A1の未確認来歴について、承認済みへの誤表示がないかを人が最終確認する。
expected: 任意選択と未指定互換について、PRD A1の再確認を追加承認済みと表示してはならない。
result: [pending]

### 5. P-06-02: 数字試験の結果・既存Phase04/05の受容・OS/Python保証の区別を人が最終確認する。
expected: 数字算入の試験や文書検査の成功を、Phase04/05の人間受容完了や未承認のOS・Python対応保証に読み替えてはならない。
result: [pending]

### 6. 実CLIの --help と、不正引数・本文不正UTF-8・除外FILE失敗の診断を読み、利用者が任意指定・長さ基準・数字条件と失敗理由を理解できるか確認する。
expected: 説明から正規化後2コードポイント未満だけを除外すると理解でき、本文失敗1・除外FILE/引数失敗2の診断が対象を識別でき、誤解を招かない。
result: [pending]

## Summary

total: 6
passed: 0
issues: 0
pending: 6
skipped: 0
blocked: 0

## Gaps

## Deferred Follow-Ups

人の確認はマージ時に案内する。ここでは確認・受容を代行しない。I1最新回答のmanual-only処置と、これら6項目の受容完了は別である。Phase04/05の既存human_neededも保持する。phase.complete、verify-work、次フェーズ・次工程、push・PR・mergeは実行しない。
