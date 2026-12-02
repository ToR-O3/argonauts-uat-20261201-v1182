---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
plan: "03"
subsystem: cli
status: complete
tags: [python, pytest, tdd, stdout, shutdown, pipe, newline]
requires:
  - phase: 04-01
    provides: 版resolverとbinary出力helper
  - phase: 04-02
    provides: 版のargv優先・静的help・既存CLI回帰
provides:
  - 全write・flush障害と診断二次障害の自動試験
  - 実pipe終了までstatus 1・空stderrを保つstdout資源処理
  - CRLF変換の正の対照と実helper/mainのLF bytes試験
affects: [04-05]
actuals:
  tokens: 3231.0
  tasks: 2
  commits: 4
plan_head_before: c0b1ca2c215f9a76b3a316b14bc26c2f30ce4816
plan_head_after: e3c76ccf6e646fbf109f81bf750835f19048b133
tech-stack:
  added: []
  patterns: [binary writes with public-stream flush, redirect then discard failed stdout, bounded real-pipe shutdown tests]
key-files:
  created: [tests/test_version_output.py]
  modified: [wordfreq/__main__.py]
key-decisions:
  - binary write後に公開stdout自身のflushを完了し、bufferだけ成功しても終了0にしない。
  - devnullへのdup2成功後も失敗wrapperのshutdown参照を除き、二次flushによるstatus 120を防ぐ。
patterns-established:
  - pipeのread端は子起動前に閉じ、通常buffered/unbuffered CLIと制御flush harnessを別々に検証する。
requirements-completed: [REQ-01]
coverage:
  - id: D1
    description: bytes全書込みとwrite/flush/closed/buffer欠損/診断/cleanup障害を終了1へ写像
    requirement: REQ-01
    verification:
      - kind: integration
        ref: tests/test_version_output.py
        status: pass
    human_judgment: false
  - id: D2
    description: 実pipeの終了まで空stderrとstatus 1を維持
    requirement: REQ-01
    verification:
      - kind: e2e
        ref: tests/test_version_output.py#test_pipe_shutdown_real_cli
        status: pass
      - kind: integration
        ref: tests/test_version_output.py#test_pipe_shutdown_flush_failure_with_real_descriptor
        status: pass
    human_judgment: false
  - id: D3
    description: Windows改行変換stream再現（POSIX上）で実helper/mainがLF bytesを維持
    requirement: REQ-01
    verification:
      - kind: integration
        ref: tests/test_version_output.py#test_newline_text_wrapper_positive_control
        status: pass
      - kind: integration
        ref: tests/test_version_output.py#test_newline_real_version_bypasses_crlf_translation
        status: pass
    human_judgment: false
  - id: D4
    description: POSIX・stream再現をnative Windows実測と呼ばないprohibitionの証拠レビュー
    verification: []
    human_judgment: true
    rationale: 計画のdescriptor-less flagged-unverified禁止事項は人の証拠判断用flagとして未検証のまま保持する。
duration: 358.771675s
completed: 2026-12-02
---

# Phase 04 Plan 03: 版出力とshutdown境界 Summary

**版のpublic stdout flush失敗による偽成功と、devnull切替後も失敗するwrapperの終了status 120上書きを、実際のREDから修正した。**

## Performance

- Started: 2026-12-02T05:35:19Z
- Completed verification: 2026-12-02T05:41:17.771675+00:00
- Duration: 358.771675 seconds（検証完了まで）
- Tasks: 2/2
- Product/test files: 2（新規test 40ケース）
- Actual tokens: 開始HEADから終了HEADまでの対象2ファイルの実現diff 12,924文字 / 4 = 3,231.0 estimateTokens。ハーネスtoken数ではない。
- Commit count: ignored `.gsd/plan-evidence/04-03/ledger.json`に永続化したbaseを読み、`git rev-list --count base..HEAD`で4件。SUMMARYとtracking commitは計測区間外。

## Accomplishments

- 全write・短いwrite（1/3 bytes）・無進捗0/None/不正長/不正型、write/flushのBrokenPipeError/EPIPE/EIO/PermissionError/closed、bufferなし・stdoutなしをmainの版経路で検証。UTF-8 bytesを維持しtext fallbackを禁止。
- stdout wrapperのflushも成功してから終了0。EPIPEはstderr空、その他は固定の出力失敗1行。部分出力を巻き戻さず、二次close/open/fileno/dup2/stderr write/flush失敗で元の終了1を変更しない。
- 取得診断のstderr自身が壊れるD-08境界をunitと実子processの双方で検証。親pytestのfdは操作せず、fd cleanup障害は子へ隔離。
- 競合しない実OS pipeで通常・unbufferedの公開CLI、制御flush障害、catchだけの負対照を終了まで観測。CRLF変換対照と実_emit_version/mainを独立assert。

## Task Commits

| Task | Stage | Commit | Outcome |
|---|---|---|---|
| 04-03-01 | RED | `9feea3b12036c39f90d19d66a9bb6270d853df89` | wrapper flush失敗なのに終了0となる2ケースを再現 |
| 04-03-01 | GREEN | `e4dd4b7af6d2b5a9513bcda371f593f0b5404f5e` | public stdout flush完了を成功条件へ追加 |
| 04-03-02 | RED | `a43087f28df2148bc0c99db18c9b4ce3a5743e3c` | 実pipe終了のstatus 120上書きを再現、CRLF対照追加 |
| 04-03-02 | GREEN | `e3c76ccf6e646fbf109f81bf750835f19048b133` | dup2後も失敗wrapperのshutdown参照を破棄 |

各commitで供給rootとの実git toplevel一致、branch=`argonauts/line/r-99801ac1`、symbolic HEAD、protected branch=false、SEQUENTIAL=true、index空を確認。対象ファイルだけ個別stageし通常hookを実行。削除ファイルなし。push/PR/merge/branch切替/worktree作成なし。

## TDD Gate Compliance

### Task 1

- Tests first: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_version_output.py tests/test_cli.py -q -p no:cacheprovider --junitxml=.gsd/tdd-evidence/04-03/task1-red.xml`。
- 実RED: **2 failed, 206 passed in 7.03s**, exit1, wall7.266s。
- Target: `test_stdout_wrapper_flush_failure_is_not_success[error0-]`。main実行後、期待終了1に対し実際0のassertで失敗。binary bufferだけflushし、stdout wrapper自身の失敗を見ていなかった。もう1件は同じ欠陥のEIO境界。collection/import/fixture/syntax失敗ではない。
- 未変更の実JUnit、console、開始/更新時刻、実exitとsemanticAssessmentを保存。公式 `check tdd-red-evidence .gsd/tdd-evidence/04-03/task1-red.json --raw` は **RED_EVIDENCE_OK**（208 tests、206 pass、2 fail、report_errors=[]）。意味検査後にRED commit、その後だけ実装変更。
- GREEN: 対象208 passed in 7.31s、全294 passed in 7.43s。通常集計のtext出力とresolverは不変。
- REFACTOR: 最小変更を確認、独立のcleanup変更不要、空refactor commitなし。

### Task 2

- Tests first: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_version_output.py -k 'pipe_shutdown or newline' -q -p no:cacheprovider --junitxml=.gsd/tdd-evidence/04-03/task2-red.xml`。
- 実RED: **1 failed, 6 passed, 33 deselected in 0.20s**, exit1, wall0.400s。
- Target: `test_pipe_shutdown_flush_failure_with_real_descriptor`。子起動前にread端を閉じた実pipeに対し、buffer.writeは保留、public flushで実os.writeのEPIPEを起こす。devnull切替後もwrapper自身がflush失敗するため、期待終了1が実際120へ上書きされた。fixtureやload失敗ではなく、予定した終了契約assertの失敗。
- 同じ公式classifierは **RED_EVIDENCE_OK**（7 tests、6 pass、1 fail、report_errors=[]）。実報告を改変せずsemanticAssessmentを保存。RED commit後、_quiet_failed_stdoutのdup2成功時の早期returnだけを除き、既存の参照破棄・best-effort closeへ通した。
- GREEN: 7 passed, 33 deselected in 0.21s。対象215 passed in 7.35s、全301 passed in 7.86s後にGREEN commit。
- REFACTOR: 追加変更不要。SIGPIPEのSIG_DFL化なし。

## Final Plan Verification

すべてpinned root、PYTHONDONTWRITEBYTECODE=1、-p no:cacheprovider、継承TMPDIRで実行。pytest報告は自己ignore済み`.gsd/tdd-evidence/04-03/`。skip/xfailなし、0件を成功にしない。

| Command / check | Final observed result | Exit |
|---|---|---|
| `python3 -m pytest tests/test_version_output.py tests/test_cli.py -q -p no:cacheprovider`（実JUnitも保存） | 215 passed in 7.16s; wall7.377s | 0 |
| `python3 -m pytest tests/test_version_output.py -k 'pipe_shutdown or newline' -q -p no:cacheprovider` | 7 passed, 33 deselected in 0.20s; wall0.421s | 0 |
| `python3 -m pytest tests -q -p no:cacheprovider` | 301 passed in 7.46s; wall7.711s | 0 |
| 変更Python2ファイルのcompile | 構文正常 | 0 |
| `git diff --check` | whitespace違反なし | 0 |
| 保護対象と開始HEAD比較 | resolver、pyproject、既存test_cli、仕様/設計/PLAN変更なし | 0 |
| `check evaluation-scope --plan 04-03 --commits-only --raw` | 当branch上の4commit resolved | 0 |
| 4commit ancestry / stub scan | 全件HEADの祖先、TODO/FIXME/skip/xfailなし | 0 |

### 実pipeの三観測値

| Child | stdout capture | stderr | returncode |
|---|---|---|---|
| 公開CLI、通常buffered | None（実pipeへ直結、captureしていない） | `b''` | 1 |
| 公開CLI、`-u` unbuffered | None（同上） | `b''` | 1 |
| 制御flush、製品cleanupあり | None（同上） | `b''` | 1 |
| 制御flush、catchだけの負対照 | None（同上） | `Exception ignored while flushing sys.stdout` とBrokenPipeError traceback | 120 |

read端は子起動前にclose、親write端は起動直後にclose。communicate(timeout=5)、finallyで残fdをcloseし生存子をkill/communicate。負対照だけで観測される追加診断とstatus120が、試験装置の感度を示す。負対照は製品失敗の合格化ではない。

### 改行の独立対照と証拠種別

- 正の対照: BytesIO + TextIOWrapper(encoding='utf-8', newline='\r\n') のtext write/flush → **`b'wordfreq 0.1.0\r\n'`**。
- 同条件の実_emit_version、別ケースの実main → **`b'wordfreq 0.1.0\n'`**、CRなし、stderr空、main終了0。
- 証拠種別は **Windows改行変換stream再現（POSIX上）**。native Windows実機測定ではない。新OS対応範囲を宣言しない。
- 計画prohibition「MUST NOT present POSIX execution or CRLF stream simulation as native Windows measurement.」のdescriptor-less **flagged-unverified**は人の証拠レビュー用として残し、自動試験でgreenへ昇格しない。

## Files Created/Modified

- `tests/test_version_output.py`: 40追加ケース、小さなfake、実子process/pipe/CRLF再現。
- `wordfreq/__main__.py`: public stdout flushとdup2後のshutdown参照破棄だけ。
- 本SUMMARYと後続SDK tracking。ignored evidence/ledger/scriptsは実行記録であり製品成果物ではない。

## Decisions Made

D-09/AD-103の完了境界をpublic stdout flushまで具体化。fd repairだけでは任意wrapperのflushが治らないため、redirect後にも失敗streamを破棄する。新しいresolver・版・package policyや通常集計の再設計なし。

## Deviations from Plan

製品タスクの逸脱なし。許可root内に限る既存scope/04-04 precedentに合わせ、git-dirではなくignored `.gsd/plan-evidence/04-03/ledger.json`にbaseを保持し、同じgit rev-list計測を使用。RED evidence本体・実報告はcanonical `.gsd/tdd-evidence/04-03/`に限定した。実装範囲の拡張なし。

## Issues Encountered

最終audit補助scriptの初回はscript所在からのsys.pathにrootがなく、runpyによるtest読取でModuleNotFoundErrorとなった。pytestの実行自体は成功していたがauditを合格とせず、補助scriptにrootを明示して全コマンドを再実行し上記結果を取得した。製品のimportや要求を変更していない。補助skill verification-before-completionの読取はscope policyで拒否されたため迂回せず、installed execute-plan/tddの実行検証を使用。未解決の機能blockerなし。

## Security / Threats

T-04-05の偽成功/終了code改変をwrite/flush注入と実pipeで、T-04-06の詳細漏洩を固定診断・空EPIPE stderr・二次障害試験で検証。新network/auth/schema/入力取得surfaceなし。T-04-SCに対し、このplanはpackage解決・導入・build/installを一切実施していない。

## User Setup Required

なし。人間checkpoint・framework質問は本planで遭遇していない。04-04の承認を再生成・推定しない。

## Scope / Next Phase Readiness

04-03だけ完了。04-05とphase全体検証は未実行。実wheel成功の証拠ではない。requirements-completedはPLANの宣言を逐語複写したもので、共有REQ-01全体の完了を意味しない。公式requirements.ready-idsはready=[] / blocked=[REQ-01]のため完了markを呼ばない。既存dirty REQUIREMENTSと未追跡WIPはstageしない。SUMMARY commitの後だけROADMAP→STATEの順でSDK更新。kanban lifecycle遷移なし。

## Tracking Handoff

SUMMARYは`c2f8ea5adb28da13e2e217e4f59fea10186cdca6`でcommit後、SDKのroadmap.update-plan-progressがupdated=true、4/5、In Progress、complete=falseを返した。その後だけstate.advance-plan/update-progress/record-metric/add-decision/record-sessionを実行。SDK advance-planは既存の順不同完了を加味せずPlan 4と旧括弧書きを残したため、公式state.patchでPlan 5 of 5（04-01/02/03/04 complete、04-05 pending）と実行中statusへ整合し、updated=[Plan, Status], failed=[]を確認。SDK百分率は0を返したまま保存し、独自の割合に置換しない。REQ-01はblockedのまま、完了markなし。

SUMMARY直後の長い複合commit commandはcommand parser limitにより実行前拒否された。許可設定・hookを変更せず、同じroot/branch/protected/index guardと公式SDKを持つ既存ignored helperの短い呼出しへ分割してSUMMARY commitに成功。拒否されたpayloadを再実行していない。既存REQUIREMENTS dirtyとWIPは維持。

## Self-Check: PASSED

作成test/変更sourceの実在、全4commitの当branch上のHEAD ancestry、各task acceptanceとplan verifyの実合格、実pipeとCRLFの独立観測、実現diffのtokens/commit数計測、保護対象非変更、evidence ignore、stub/skip不在を実コマンドで確認。SUMMARYは全体Write直後にcommitを試み、上記実行前拒否の解消後にcommitし、その後だけ追跡更新した。
