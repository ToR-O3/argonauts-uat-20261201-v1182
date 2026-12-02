---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
plan: "01"
subsystem: cli
tags: [python, argparse, tomllib, importlib-metadata, pytest, tdd]
requires: []
provides:
  - 実CLIから固定ソース定義の未正規化版をUTF-8/LFで表示
  - 配布分類先行・所有照合・取得失敗のfail-closed境界
affects: [04-02, 04-03, 04-04, 04-05]
actuals:
  tokens: 5332.25
  tasks: 2
  commits: 5
plan_head_before: 9149347c4687210fdd4634a38b14123b60440edf
plan_head_after: 958b1335f13782f50ee5dbf40f4aec542406e33a
tech-stack:
  added: []
  patterns: [read-only resolver, metadata ownership before source fallback, binary complete writes]
key-files:
  created: [wordfreq/versioning.py, tests/test_versioning.py]
  modified: [wordfreq/__main__.py, tests/test_cli.py]
key-decisions:
  - 配布候補はlocate実パスで分類してから候補自身のfilesで所有を検証し、分類後の欠損をソースで隠さない。
  - 同一メタデータ所在のみ重複排除し、同名同版の異所有者は拒否する。
patterns-established:
  - resolve_versionは値または原因連鎖付きVersionErrorのみ返し、取得I/Oは呼出時だけ行う。
  - CLIはparserより先に完全一致版指定を選択し、UTF-8バイトの全書込みとflushを完了して成功終了する。
requirements-completed: [REQ-01]
coverage:
  - id: D1
    description: 実ソースCLIの版表示と未正規化文字列保持
    requirement: REQ-01
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_version_source_tracer
        status: pass
      - kind: integration
        ref: tests/test_versioning.py#test_source_preserves_unnormalized_version
        status: pass
    human_judgment: false
  - id: D2
    description: 不正ソース・所有破損を代替で隠さない取得境界
    requirement: REQ-01
    verification:
      - kind: unit
        ref: PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_versioning.py tests/test_cli.py -q -p no:cacheprovider
        status: pass
    human_judgment: false
duration: 397.805762s
completed: 2026-12-02
status: complete
---

# Phase 04 Plan 01: ソース版表示と所有照合 Summary

**実CLIで固定TOML由来の版をUTF-8/LFとして出力し、取得・所有情報の異常を固定診断と終了1へ変換する。**

## Performance

- Started: 2026-12-02T04:31:57Z
- Completed verification: 2026-12-02T04:38:34.805749Z
- Duration: 397.805762 seconds（上記検証完了まで）
- Tasks: 2/2
- Product/test files changed: 4
- Actuals: 実現差分21,329文字 / 4 = 5,332.25 estimateTokens。ハーネス消費token数ではない。
- Commit ledger: git-dir/gsd-plan-head-before-04-01を読み、記録baseからplan_head_afterまでgit rev-list --countを実行して5件。SUMMARYおよび後続状態文書のcommitはこの計測区間外。

## Accomplishments

- 入力なしの実 `python3 -m wordfreq --version` を直接観測し、stdout=`b'wordfreq 0.1.0\n'`、stderr=`b''`、終了0を確認。隔離ソースの`01.02.003`も未正規化のまま表示し、定義bytes不変を確認。
- `resolve_version() -> str / VersionError`を新設。候補全列挙、locateによる通常導入分類、files所有検証、異なる所有者拒否、メタデータ所在に基づく重複排除、固定rootのbinary TOML読取を実装。
- project/name/versionの欠落・不正型、dynamicの共存・不正形、TOML構文/欠落、PermissionError、制御文字/Unicode改行、列挙/locate/resolve/files/版取得の障害を検証。別cwdと別所在の同名配布はソース版を置換しない。
- CLI版経路に全bytes書込み・短いwrite処理・明示flush・失敗時診断/shutdown処理を配置。通常集計経路、下位段、pyproject、initは変更しない。

## Task Commits

1. **04-01-01 実ソース版のtracer**
   - RED: `3c96465af548c1b3383362cfee96d248219ae609` — test(04-01): add failing source version tracer
   - GREEN: `3ee3c4879acd318134a3ce3bc89f1c8968b71af8` — feat(04-01): resolve owned versions and emit complete CLI bytes
2. **04-01-02 ソース異常と配布所有境界**
   - RED: `1afd6936bdfc10dcfc9ffba01c6fdd69c7f2cf51` — test(04-01): cover invalid sources and fail-closed distribution ownership
   - GREEN: `81d1f0718cfe930b68d2b57b9a355f62f2e7c940` — fix(04-01): reject malformed static definitions and Unicode line separators
   - REFACTOR: `958b1335f13782f50ee5dbf40f4aec542406e33a` — refactor(04-01): clarify local filesystem metadata path types

各commit前に供給root・branch pinとprotected branch検査、SEQUENTIAL=trueを適用。通常hookを使用し、task対象を個別stage。削除commitなし。

## TDD Gate Compliance

### Task 1 RED → GREEN → REFACTOR

- 新規tracerとresolver試験を先に作成。
- 実行: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_version_source_tracer tests/test_versioning.py -q -p no:cacheprovider --junitxml=.gsd/tdd-evidence/04-01/task1.xml`
- RED: 3 failed in 0.35s、実終了1。tracerは期待stdoutに対し空bytes、未正規化版のケースも空bytes、resolver存在assertも失敗。
- 未変更の実JUnitを記録し `check tdd-red-evidence .gsd/tdd-evidence/04-01/task1.json --raw` が **RED_EVIDENCE_OK**、tests=3/pass=0/fail=3、format=junitを返した。
- Semantic assessment: 対象tracerは実CLIを実行して意図したstdout比較で失敗。resolverは存在assertを先行させ、import/collection/fixture/syntax失敗はない。GREEN前に意味検査を記録。
- GREEN: 計画の自動検証3 passed in 0.35s、全suite46 passed in 3.47s。commit後のtracer gateも3 passed in 0.37s。end-of-phase/automated-onlyのため人間checkpointを新設せずtask 2へ進行。
- REFACTOR: 境界分離とimport時I/Oなしを確認し、task 1には独立のcleanup変更なし。

### Task 2 RED → GREEN → REFACTOR

- 上記2ファイルへ表駆動・障害注入・公開失敗試験を先に追加。
- 実行: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_versioning.py tests/test_cli.py -q -p no:cacheprovider --junitxml=.gsd/tdd-evidence/04-01/task2.xml`
- RED: **9 failed, 86 passed in 2.04s**、実終了1。
- 未変更のJUnitによるclassifier結果は **RED_EVIDENCE_OK**、tests=95/pass=86/fail=9。target=`test_invalid_dynamic_container_is_not_static`。
- Semantic assessment: 対象がmalformed `dynamic="other"`でresolve_versionを実行し、意図した`pytest.raises(VersionError)`がDID NOT RAISEで失敗。他の失敗は不正dynamic形および末尾Unicode改行の検証不足。CLIもstdout空の期待に対して`b'wordfreq 1\n'`を出して失敗。setup/load/collection障害ではない。GREEN前に意味検査を記録。
- GREEN: dynamicを文字列配列として検証し、末尾U+2028/U+2029も拒否。95 passed in 1.89s、全suite117 passed in 1.87s。
- REFACTOR: local filesystemの`locate_file`型をcastで明示し、値のstr変換や版の修復はしない。95 passed in 1.92s後にcommitし、下記全検証を再実行。
- 証拠は自己ignore済み`.gsd/tdd-evidence/04-01/`内。console、実JUnit、run/report時刻、実exit、意味検査を保持。pytest console自体をclassifier証拠には使っていない。

## Final Verification

全コマンドはpinned rootで実行。`PYTHONDONTWRITEBYTECODE=1`、`-p no:cacheprovider`、一時先は継承TMPDIR。skip/xfail/0件合格なし。

| Command | Final observed result | Exit |
|---|---|---|
| `python3 -m pytest tests/test_cli.py::test_version_source_tracer tests/test_versioning.py -q -p no:cacheprovider` | 65 passed in 0.50s; wall 0.702s | 0 |
| `python3 -m pytest tests/test_versioning.py tests/test_cli.py -q -p no:cacheprovider` | 95 passed in 1.84s; wall 2.046s | 0 |
| `python3 -m pytest tests -q -p no:cacheprovider` | 117 passed in 1.92s; wall 2.126s | 0 |
| 実CLI bytes直接観測 | stdout `b'wordfreq 0.1.0\n'`; stderr `b''`; status 0 | 0 |
| `git diff --check` | whitespace errorsなし | 0 |
| 保護対象ファイルのbaseとの差分検査 | pyproject/init/既存下位段に変更なし | 0 |
| `check evaluation-scope --plan 04-01 --commits-only --raw` | resolved; 当branch上の5実commit | 0 |

## Files Created/Modified

- `wordfreq/versioning.py` — 読取り専用の版取得・分類・検証。
- `wordfreq/__main__.py` — parser前の版分岐とバイト出力・診断・終了。
- `tests/test_versioning.py` — 隔離ソース、所有fake、障害注入、import時取得禁止。
- `tests/test_cli.py` — bytes helper、tracer、公開取得失敗、所有一覧欠落。

## Decisions Made

採用済みD-06/D-07/AD-102の所在に基づく重複排除を具体化。PathDistributionのmetadata所在を使い、それがないproviderではlisted METADATAから所在を導く。object idや同名同版による所有者合併はしない。新規製品判断なし。

## Deviations from Plan

None - plan executed within the specified two-task scope. Task 2で発見したdynamic形とUnicode改行の検証不足は、計画内の異常境界を閉じるTDDで修正した。

## Issues Encountered

補助参照`verification-before-completion`のskill読取は実行scope policyに拒否されたため、設定やruntimeを変更せず、installed execute-plan/tddの完了検証を実行した。SDKの`query help`は未対応であり、推測した更新コマンドの代替には用いない。機能検証を妨げる未解決障害なし。

## User Setup Required

なし。追加packageの解決・導入、setuptools導入、build/installを実行していない。

## Next Phase Readiness

- **04-01だけ完了**。04-02（argv/help）、04-03（stream障害・実pipe・改行再現）、04-04（明示的人間承認）、04-05（実wheel・全phase gate）は未実行。
- 所有fakeとsynthetic dist-infoは敵対境界試験であり、通常wheelの成功証拠ではない。出力/shutdown helperの全障害確認も04-03に残る。
- Windows実機・CRLF再現streamの製品試験はこのplanで行っていない。POSIX結果をWindows実測とは呼ばない。
- `requirements.ready-ids`はready=[] / blocked=[REQ-01]を返した。frontmatterのrequirements-completedは計画の宣言をそのまま複写したもので、共有REQ-01の全体完了ではない。REQUIREMENTSを完了へ変更しない。
- Phase全体、承認、kanban lifecycleの完了は宣言しない。既存dirty/untracked文書をsweep-stageせず維持。

## Post-summary SDK State Handoff

SUMMARYを`01a83afa5a66a278c1b92c36ae23ba56ccadac3b`でcommitした後だけ、SDKでroadmap→stateの順に更新した。ROADMAPは1/5・In Progress・complete=false、STATEはPlan 2 of 5・completed_plans=1。metric/session/decisionもSDKで記録。`requirements.ready-ids`は再確認でもready=[]のため完了markを呼ばない。

STATEは開始時から親の未commit変更を含むため、その変更を取り込んでstage/commitしない。SDK更新済みSTATEと既存state.jsonは親へ作業ツリーで引き継ぐ。開始時cleanだったROADMAPだけは本planの更新として個別commitする。SDKのprogress percentは0のまま返ったので、独自の百分率へ書換えず、実数1/5を進捗の根拠とする。

## Self-Check: PASSED

4成果物の実在、全5commitのHEAD ancestry、計画の自動検証2本、全suite、直接CLIの三観測値、保護対象非変更、evidence ignoreを実コマンドで確認。TODO/FIXME/placeholder/skip/xfailの検索結果なし。計画外のnetwork/auth/schema surfaceなし。
