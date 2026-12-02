---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
plan: "04"
subsystem: security
status: complete
tags: [setuptools, package-legitimacy, blocking-human, documentation]
requires:
  - phase: 04-01
    provides: 既存backend設定を保持したソース版実装
provides:
  - 公式取得元・SUS理由を維持した導入前監査根拠
  - 保存済みの人の原応答に基づく隔離build/install限定承認記録
affects: [04-05]
actuals:
  tokens: 915.75
  tasks: 2
  commits: 3
plan_head_before: 9472b32b8544e740fe0b24349e77d065857440db
plan_head_after: 500b673a231f9e53d27d79ddd09562ce9a12e606
tech-stack:
  added: []
  patterns: [explicit human trust gate before backend resolution, approval separate from functional success]
key-files:
  created: [.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-04-SUMMARY.md]
  modified: [.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VALIDATION.md]
key-decisions:
  - 人の明示承認は既存setuptoolsの隔離build/installだけに限定し、SUS unknown-downloadsおよびwheel未検証状態を維持する。
patterns-established:
  - 原記録のquestionとanswerを併記し、承認対象・除外対象を固定する。
requirements-completed: []
requirements-addressed: [REQ-01]
coverage:
  - id: D1
    description: 導入前監査と原応答の保存・照合
    verification:
      - kind: other
        ref: node .gsd/plan-evidence/04-04/verify.cjs
        status: pass
      - kind: other
        ref: git diff --check -- .planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VALIDATION.md
        status: pass
    human_judgment: true
    rationale: packageの信頼判断は人が行った。自動照合は記録の整合性だけを証明し、packageの安全性や機能合格を証明しない。
duration: 166s continuation (verification cutoff; human waiting excluded)
completed: 2026-12-02
---

# Phase 04 Plan 04: setuptools導入前監査と限定承認 Summary

**公式取得元とSUS理由を監査済みのsetuptoolsについて、人の原応答を記録し、隔離したローカルwheel検証用途に限る導入前gateを通過した。build/installは実行していない。**

## Performance / Measured Actuals Ledger

- 継続開始: 2026-12-02T05:28:44Z。検証区切り: 2026-12-02T05:31:30Z。実時計差166秒（前executorの稼働時間・人の応答待ちを推定加算しない）。
- Tasks: 2/2。task成果物は04-VALIDATION.mdの1ファイル、追加close-out成果物は本SUMMARY。後続tracking更新はSTATE/ROADMAPのみ。
- 実測diff: `git diff 9472b32b8544e740fe0b24349e77d065857440db 500b673a231f9e53d27d79ddd09562ce9a12e606 -- <phase_dir>/04-VALIDATION.md` のUnicode文字数3,663 / 4 = **915.75 estimateTokens**。ハーネスtoken数ではない。SUMMARYと後続tracking差分は計測区間外。
- 継続時に前taskの親commitからledgerを再構成し、`.gsd/plan-evidence/04-04/ledger.json` に永続保存（git ignore対象）。canonical git-dir ledgerへのwriteは工程scope guardに拒否されたため、許可されたworkspace内へ保存した。
- ledger baseから上記plan_head_afterまで `git rev-list --count` は **3**。task commit2件＋既存checkpoint tracking commit `f9a535a2a40dea090feab714c80cbd0ab0b2adc5` 1件。SUMMARY commitと後続状態commitは含めない。task commit数と区間内総commit数を混同しない。

## Accomplishments

- 04-04-01の監査commitが現在branchのancestorで、変更対象が04-VALIDATION.mdだけであることを確認。完了taskを再実行せず、04-04-02から継続した。
- 人の原応答と質問を実ファイルから読み取り、承認対象・除外対象・公式取得元とともにVALIDATIONへ記録した。
- SUS（unknown-downloads）、A1のASSUMED、wheel機能合格pending、REQ-01未完了を維持した。自動承認・外部wordfreq取得・backend解決・build/install・次plan実行を行わなかった。

## Human Approval / Original Response Evidence

- 原記録: `.argonauts-line/framework-answers.json` の `[0].answers[0]`（質問は同objectの`question`、応答は`answer`）。原記録に時刻はなく応答時刻を創作しない。
- 質問原文: 「この取得元のsetuptoolsを隔離build環境へ解決/導入し、ローカルwheelを検証することを承認しますか。」
- **人の応答原文: 「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」**
- 対象: `setuptools>=61` / `setuptools.build_meta`。取得元 https://pypi.org/project/setuptools/ 、repo https://github.com/pypa/setuptools 、guide https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html 。04-05の隔離コピーでローカルwordfreqの実通常wheel検証に使うbackendの解決/導入だけ。
- 対象外: 外部同名wordfreq、未承認の追加package、公開配布、永続環境への導入。新たな未承認packageは別のblocking-human gateが必要。
- **setuptools [WARNING: flagged as suspicious — verify before using.] / Verdict=SUS / reason=unknown-downloads を維持。** 人の信頼判断はpackage判定OKへの自動昇格ではなく、wheel機能試験のpassでもない。
- 04-04-02の既存blocking-human gateは実応答により通過。再質問しない。新たなcheckpointなし。

## Task Commits

1. **04-04-01 導入前監査** — `ecc05ea73bcf3d3572d28d06f6aa61a29c704cfd`（docs、前executor実行、VALIDATIONのみ）。
2. **04-04-02 人の原応答・承認範囲記録** — `500b673a231f9e53d27d79ddd09562ce9a12e606`（docs、VALIDATIONのみ）。

既存checkpoint tracking: `f9a535a2a40dea090feab714c80cbd0ab0b2adc5`。本SUMMARYは直後の独立docs commitに保存する。

## Verification

- `node .gsd/plan-evidence/04-04/verify.cjs`: PASS。指定root/branch、原応答完全一致、質問原文の保存、承認範囲、SUS・pending、前監査commitのancestor/文書限定をassert。
- planのautomated verify `git diff --check -- <phase_dir>/04-VALIDATION.md`: exit 0（文書衛生のみ）。
- `git diff --exit-code -- pyproject.toml wordfreq tests`: exit 0。build設定・製品・試験を本継続では変更していない。
- `requirements.ready-ids <04-04-PLAN.md> REQ-01`: `ready: []`, `blocked: [REQ-01]`。04-03/04-05未完了のためrequirements更新を実行せず、既存dirty REQUIREMENTS.mdをstageしない。frontmatterのrequirements-completedも空とし、plan割当はrequirements-addressedに記録。
- task commitの削除検査: 削除なし。新stub・endpoint・認証経路・実行surfaceなし。文書中のpendingは正確な未実行状況であり実装stubではない。
- pytest・実wheel・Windows実機/stream機能検証は本planの実行対象外で、未実行を合格としない。A1はASSUMEDのまま。

## Deviations from Plan

製品・監査・人間gateの内容には逸脱なし。実行基盤上の調整のみ:
- canonical git-dir ledger writeと追加verification skill loadは工程scope guardに拒否された。scopeを拡大せず、ledgerをignore済みworkspace内へ保存した。
- inline `node -e` の記録照合はscript execution guardにより全体が実行前に拒否された。設定を変更せず、同じ読取り専用assertをworkspace内`verify.cjs`として実行しPASSを確認した。
- 共通SUMMARY templateのrequirements-completedへのIDコピーは共有IDを完了扱いしない明示指示を優先して行わず、requirements-addressedで関係を保持した。

## Issues Encountered

上記scope/script guardの制約は許可範囲で解消。新たな人間判断や未実行の04-04 verifyはない。未追跡の既存WIPは保持した。

## User Setup Required

なし。既存承認に再回答は不要。

## Next Phase Readiness

04-05が必要とする承認原記録はVALIDATIONと本SUMMARYから照合できる。ただし04-03と04-05は未実行で、wheel/stream/全要求の機能完了はまだ主張しない。04-04だけを完了し、次plan・phase/workflow・kanban遷移・push/PRを開始しない。

## Self-Check: PASSED

- VALIDATION実在、前監査commitと新承認commitがこのbranchに存在しancestorであることを検証済み。
- 原記録・承認対象・SUS・A1/wheel未検証の整合性assertがPASS。
- SUMMARY作成はwrite toolのverified結果で確認し、直後の検証/commitで実在・原応答・status・diff衛生を再確認する。state更新はSUMMARY commit後のみ。
