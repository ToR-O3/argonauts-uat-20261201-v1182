---
status: testing
phase: 10-r-45d9515f-wordfreq-sort-count-word-2-top-arg
source: [10-VERIFICATION.md]
started: 2026-12-04T01:07:23Z
updated: 2026-12-04T01:07:23Z
---

## Current Test

number: 1
name: E-10-01 / REQ-17の参照要求由来edgeを人間が分類し、検証方法を判断する。
expected: |
  manual-onlyを維持。category=unclassified、status=unresolved、verification/resolution/reason=null。人間判断が保存されるまでは解消と扱わない。
awaiting: user response

## Tests

### 1. E-10-01 / REQ-17の参照要求由来edgeを人間が分類し、検証方法を判断する。
expected: manual-onlyを維持。category=unclassified、status=unresolved、verification/resolution/reason=null。人間判断が保存されるまでは解消と扱わない。
result: [pending]

### 2. E-10-02 / REQ-18の参照要求由来edgeを人間が分類し、検証方法を判断する。
expected: manual-onlyを維持。category=unclassified、status=unresolved、verification/resolution/reason=null。人間判断が保存されるまでは解消と扱わない。
result: [pending]

### 3. E-10-03 / REQ-19の参照要求由来edgeを人間が分類し、検証方法を判断する。
expected: manual-onlyを維持。category=unclassified、status=unresolved、verification/resolution/reason=null。人間判断が保存されるまでは解消と扱わない。
result: [pending]

### 4. E-10-04 / REQ-20の参照要求由来edgeを人間が分類し、検証方法を判断する。
expected: manual-onlyを維持。category=unclassified、status=unresolved、verification/resolution/reason=null。人間判断が保存されるまでは解消と扱わない。
result: [pending]

### 5. E-10-05 / REQ-21の参照要求由来edgeを人間が分類し、検証方法を判断する。
expected: manual-onlyを維持。category=unclassified、status=unresolved、verification/resolution/reason=null。人間判断が保存されるまでは解消と扱わない。
result: [pending]

### 6. P-10-01: Unicode語順・出現割合に関する説明を人間が確認する。
expected: MUST NOT advertise Unicode word order or occurrence percentages as semantic importance, language-aware collation, or population probability.
result: [pending]

### 7. P-10-02: 計画検査・ローカル試験の結果に関する説明を人間が確認する。
expected: MUST NOT advertise planning checks or local test results as human acceptance, release approval, or an unapproved Python/OS/distribution guarantee.
result: [pending]

### 8. helpと既存日本語READMEを読み、両mode・既定count・top選択後という案内文意と診断の分かりやすさを確認する。
expected: 両mode、既定count、top後の案内文意が利用者に分かること。自動phrase照合や実例成功だけでは人間受容としない。
result: [pending]

## Summary

total: 8
passed: 0
issues: 0
pending: 8
skipped: 0
blocked: 0

## Gaps

## Deferred Follow-Ups

人の確かめはマージ時に案内する。本execute-phaseパートでは受容・verify-work・phase.complete・次フェーズ計画・マイルストーン完了を実施しない。
