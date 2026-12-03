---
status: testing
phase: 07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top
source: [07-VERIFICATION.md]
started: 2026-12-03T02:44:41Z
updated: 2026-12-03T02:44:41Z
---

## Current Test

number: 1
name: E-07-01 / REQ-08: マージ時の案内で、参照先FR-101・RULE-101/102とSOURCE-AUDITの未分類edgeを人が照合する。UTF-8入力 apple apple apple banana banana cherry に --min-count 2 を指定し、続けて --min-count 0 と負値の案内を確認する。
expected: |
  2回のbananaと3回のappleだけが元の件数で残る。1未満では結果stdoutなし・終了2で下限が理解できる。未分類edgeについて人の確認記録を別途残すまでunclassified/unresolved/nullを維持する。
awaiting: user response

## Tests

### 1. E-07-01 / REQ-08: マージ時の案内で、参照先FR-101・RULE-101/102とSOURCE-AUDITの未分類edgeを人が照合する。UTF-8入力 apple apple apple banana banana cherry に --min-count 2 を指定し、続けて --min-count 0 と負値の案内を確認する。
expected: 2回のbananaと3回のappleだけが元の件数で残る。1未満では結果stdoutなし・終了2で下限が理解できる。未分類edgeについて人の確認記録を別途残すまでunclassified/unresolved/nullを維持する。
result: [pending]

### 2. E-07-02 / REQ-09: マージ時にFR-102・RULE-103と未分類edgeを照合し、同じ入力で --min-count 2 --top 1 と --top 5 をtext/jsonで確認する。省略と --min-count 1 の互換性も確認する。
expected: top1はapple3、top5はapple3/banana2のみ。省略と明示1は従来結果で一致し、除外語で補充しない。分類・受容は人の記録まで未解決のままとする。
result: [pending]

### 3. E-07-03 / REQ-10: マージ時にFR-103と未分類edgeを照合し、入力なしの python3 -m wordfreq --help を読み、既定1・未満除外・一致包含・下限エラー・top前適用を利用者として確認する。
expected: --min-count Nと確定した英語説明が表示され、入力なしで終了0・stderr空。意味と案内の明瞭さを人が判断するまで分類と受容は未解決のまま。
result: [pending]

### 4. E-07-04 / REQ-11: マージ時にFR-104と未分類edgeを照合する。README Usageの前提を確認し、既存sample.txtがあれば別コピーを用い、記載UTF-8入力を保存して原文の python3 -m wordfreq sample.txt --min-count 2 --top 5 を実行する。成否によらず自作sampleだけ削除する。
expected: 英語Usageの説明と例が理解でき、終了0・stderr空、README原文の実タブ/LF付き期待出力とbytes一致する。既存sampleは不変、自作sampleは残らない。人の確認まで分類・受容は未解決のまま。
result: [pending]

## Summary

total: 4
passed: 0
issues: 0
pending: 4
skipped: 0
blocked: 0

## Gaps

人の確認はマージ時に案内する。本パートではUATを実施せず、E-07-01〜04のunclassified/unresolved/nullを維持する。Phase06の六件pendingおよびPhase04/05の未受容はこのファイルの試験数へ混ぜず、従来の記録を変更しない。
