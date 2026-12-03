---
phase: 07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top
plan: "03"
subsystem: testing
status: complete
tags: [python, min-count, pytest, permissions, readme, regression]
requires:
  - phase: 07-01
    provides: filter_countsとCLI接続、原文README抽出・安全実行helper
  - phase: 07-02
    provides: 引数/help/version終端。最新framework-answersで確認応答済み。
provides:
  - 入力失敗1と除外失敗2・取得順・下流未到達の実CLI証拠
  - 短語/FILE/閾値/top/両形式の合成と連続main非破壊試験
  - README既存sample保護・異常後cleanupと全回帰の実証
affects: [min-count, cli-regression]
tech-stack:
  added: []
  patterns: [real-source-delegation, target-only-permission-injection, fixed-pair-oracle, raw-readme-bytes]
key-files:
  created: [.planning/phases/07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top/07-03-SUMMARY.md]
  modified: [tests/test_cli.py]
key-decisions:
  - 既存07-01で成立する契約をtest-only characterizationとして固定し、製品を壊してREDを作らない。
  - 既存限定承認の同用途だけでdistributionを含むfullを実行し、SUS unknown-downloadsを維持する。
  - 保存済み回答に従いSTATE/ROADMAP/REQUIREMENTS Pending/既存UATは更新しない。
requirements-completed: [REQ-08, REQ-09, REQ-11]
coverage:
  - id: D1
    description: 取得失敗・役割別終了コード・取得順・下流禁止
    requirement: REQ-08
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_min_count_input_failure_tracer
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_input_failure_matrix
        status: pass
    human_judgment: false
  - id: D2
    description: 短語とFILEとの合成・選別後top・連続main状態分離
    requirement: REQ-09
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_min_count_composition
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_consecutive_main
        status: pass
    human_judgment: false
  - id: D3
    description: README原文再現・既存sample保護・失敗後cleanup
    requirement: REQ-11
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_min_count_readme_example
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_min_count_readme_safety
        status: pass
    human_judgment: false
  - id: D4
    description: 全36シナリオの収集照合と配布群込み新旧回帰
    verification:
      - kind: other
        ref: PYTHONDONTWRITEBYTECODE=1 python3 .gsd/plan-evidence/07-03/audit.py
        status: pass
      - kind: integration
        ref: PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider
        status: pass
    human_judgment: false
actuals:
  tokens: 5179.25
  tasks: 3
  commits: 3
plan_head_before: 6de32935d923d42660d3235feddc886f23165137
plan_head_after: 634469ada31056a0359b579b41094e9be4a4b7dd
duration: 667s
completed: "2026-12-03"
---

# Phase 07 Plan 03: 入力失敗・旧選択肢合成・README保護 Summary

**150追加ケースで入力失敗と合成・README保護を固定し、focused787件と配布77件を含むfull1067件が合格した。製品変更なし。**

## Performance

- Started: 2026-12-03T01:56:17Z（実行初期の記録時刻）
- Verification cutoff: 2026-12-03T02:07:24Z
- Tasks: 3/3。変更対象は既存tests/test_cli.pyのみ、close-outに本SUMMARYを追加。
- 実現diff20717文字 / 4 = 5179.25 estimateTokens。ハーネス消費ではない。
- actuals.commitsはgit-dirのplan専用ledgerから上記HEADまでgit rev-listで実測3。SUMMARY commitは含まない。

## Accomplishments

- D-05/D-10/T-07-05: b"hello\xff"を有効min-count=2で実CLIへ渡す両形式tracerを単独実行・再実行してから行列を作成。不在/ディレクトリ/実chmod読取拒否/不正UTF-8/対象限定PermissionError注入を入力・除外それぞれ両形式で検証。実read_textへdelegateし、入力失敗1・除外失敗2、空stdout、対象と原因の一行診断、Tracebackなし、下流filter_counts等未到達、除外→入力順を確認した。
- 実権限拒否は対象の実openで拒否を確認してからCLIを実行し、finallyでmode復元。今回は4権限ケースも合格し、skipなし。注入対照は別4ケースで実sourceのopen/os.open境界へ置き、子processとmain双方で到達をassertした。注入を実権限の代替成功と数えていない。
- D-01/02/03/10/T-07-06: 固定入力a3/apple2/banana2/7の2/2026の2/cherry1とAPPLE LFを用い、短語なし/完全形/--exclude-s、FILEなし/あり、閾値省略/1/2、top省略/1/5、両形式の108ケース。独立固定pair oracleと実delegate spyで除外取得→除外正規化→入力→token→有効時short→excluded付きcount→filter→top→format、各identityとsnapshotを確認。--exの曖昧拒否も保持した。
- 同一import済みmoduleのmainを省略→2→1→3→省略で呼び、短語/FILE/両形式を交互に切替。毎回実subprocessと独立oracleに一致し、保持した全Counter/除外集合snapshotが後続呼出しでも不変。Counter同一性の再利用なし。入力/除外bytes不変。
- D-08/09/T-07-06: 既存07-01の同じ2helperをそのまま共有。README現物の原文コマンドをallowlist/shlex.split/shell=Falseで実行し、実タブLFを無変換比較。sampleなし/既存sentinelの両方で正常・実CLI後の比較不一致・実行例外・timeout・不正コマンド2種・期待タブ/CRLF改変・shell風入力データの18対照を追加。別コピー選択、sentinel不変、finally後の自作sample不存在、文書本体不変、PWNED未生成を確認した。
- D-11: OpenSpec原文36見出しをSOURCE-AUDITの対応表へ照合し、全対応nodeのcollectionを確認。fullはdistributionを除外せず成功。人の受容や分類は別に保持する。

## Task Commits

| Task | Commit | 内容 |
|---|---|---|
| 07-03-01 | 3de18a1 | decode tracer、取得失敗行列、役割別終端 |
| 07-03-02 | 0e46528 | 合成108ケースと連続main2ケース |
| 07-03-03 | 634469a | README保護・cleanup18対照、全回帰確認 |

## Files Created/Modified / Artifact Map

- tests/test_cli.pyにPLAN宣言の5nodeを追加: input_failure_tracer=2、input_failure_matrix=20、composition=108、consecutive_main=2、readme_safety=18（全てtest_min_count_接頭辞）。合計150ケース。
- 新top-level helperなし。07-01由来の_min_count_readme_partsと_run_min_count_readme_exampleを安全性対照でも共有し、製品・README・承認済みPLAN/要求/仕様/設計は未変更。
- ignored .gsd/plan-evidence/07-03/audit.pyは読取り専用の実行補助。36scenario/collection/新旧件数/stubを検査する。追跡成果物には含めず、結果は本書に保存。

## Verification / TDD Evidence

| 検証 | 実結果 | exit |
|---|---|---|
| V7単独tracer | 2 passed in 0.76s | 0 |
| V7行列展開前の再実行 | 2 passed in 0.73s | 0 |
| V8初回 | 2 failed, 18 passed in 3.23s（下記の試験期待修正） | 1 |
| V8修正後 | 20 passed in 3.23s | 0 |
| task1 commit後tracer+matrix再実行 | 22 passed in 2.51s | 0 |
| V9合成・連続main | 110 passed in 16.51s | 0 |
| V10 README原文+安全性 | 19 passed in 1.01s | 0 |
| V2 focused原文command | 787 passed in 79.77s | 0 |
| V11 full原文command（runner timeout600秒） | 1067 passed in 132.14s | 0 |
| 最終quick原文command | 8 passed, 779 deselected in 1.12s | 0 |
| scenario/collection audit | 36scenario、対応漏れ0、未収集node0、full1067、distribution77、新150、stub0 | 0 |

- 全合格実行でskip/xfailなし。先行focused637件から150追加で787件。全体1067件は配布77件を含む。失敗/skip/必須群の欠落を隠して合格にしていない。
- task固有V7/V8/V9/V10は30秒目標内。focused79.77秒/full132.14秒を30秒以内とは扱わない。
- task1 quick: 8 passed, 651 deselected in 0.94s。task2 quick: 8 passed, 761 deselected in 0.40s。
- 全taskは既存07-01の製品経路で動作するtest-only characterization。tracer/V9/V10は初回GREEN。V8の試験側期待誤りを真正REDと数えず、製品の偽RED・feat/fix・不要refactorを作っていない。
- git diff --check成功。各task commitの削除なし・現枝から到達可能。STATE/ROADMAP/REQUIREMENTS、wordfreq、README、pyprojectのbase→HEAD差分0。

## Distribution Precondition / T-07-SC

- 04-04-SUMMARYと04-VALIDATIONを全文読取り、保存済み原応答 **「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」**、公式取得元https://pypi.org/project/setuptools/、repo https://github.com/pypa/setuptools、guide https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html を照合した。
- 現物pyprojectはsetuptools>=61/setuptools.build_meta、実行依存なし。tests/test_version_distribution.pyのclean_environmentはPYTHON/UV_/PIP_設定を除去、Python download禁止。uv buildは隔離コピー・--no-config/--no-cache・公式https://pypi.org/simple限定。生成した正確なローカルwheelだけを--target/--no-deps/--no-indexで導入する。同じ既存用途と確認してからfullを実行した。
- 実環境python3=3.14.9、uv=0.12.5。各build/install timeout120秒・CLI10秒、full runner600秒を維持。新package、外部同名wordfreq取得、永続環境導入、公開配布、用途拡大なし。
- **setuptools SUS / unknown-downloadsは維持。** 限定承認もfull成功もpackage安全性認定・新OS/Python対応保証ではない。

## Decisions Made

新しい製品判断なし。最新.argonauts-line/framework-answers.jsonで07-02の確認応答と、07-03もパート内解消済み事項は記録して進める許可を確認した。Phase06未受容を残した着手許可・Previous Issues=Proceed anywayを使用し、承認を自作していない。

## Deviations from Plan

- 保存済み回答notesと今回の委譲条件を優先し、STATE/ROADMAP/REQUIREMENTS Pending/既存VERIFICATION/UATは更新しない。phase.complete・push/PR/merge・次工程・kanban lifecycleは未実行。
- 07-01で既に共有helperが実現済みだったため、同じhelperを使用するだけとし不要な再整理は行わなかった。PLAN/Artifact map自体を改訂せず実現対応を本書に記録。
- 製品範囲の逸脱・新依存・新脅威面なし。公式roleの追加skill読込みは工程scope guardが拒否したため、指定公式executor/execute-planと取得済み参照に従って進めた。設定・許可範囲を変更しない。

## Issues Encountered

- V8初回の2失敗は除外ディレクトリ診断を入力と同じdirectory句とした試験期待の誤り。現物ExclusionFileSourceはnot a regular fileで拒否する。役割別の既存契約に合わせ試験だけを修正し、全20件再実行・fullで解消。真正RED/製品欠陥には数えない。
- 一度patch呼出しのpath引数が抜けて工程scope guardに実行前拒否された。root/branchを再確認し、明示path付きで再実行した。追加verification skillもscope拒否され、公式検証手順を使用した。いずれも範囲拡大・設定変更なし。
- これらはパート内で解消済み。保存済みTA3/最新07-02 notesの「07-03で同じ種類の事柄が出た時も記録して進める」に従い、新たな判断待ちを作らず記録する。

## User Setup Required

なし。新しい必須問い・導入承認要求なし。

## Unresolved Handoff / Next Phase Readiness

- 本plan全3taskとSUMMARYをcommit。これは独立verifier/ASVS/validate-phase/受容/phase完了の代行ではない。次工程へ進めず親へ結果だけ返す。
- requirements-completedは公式テンプレートに従うPLAN配列のコピーであり、要件Pendingを変更しない。
- E-07-01〜04はunclassified/unresolved、verification/resolution/reason=nullのまま。Nyquist draft/nyquist_compliant=false/wave_0_complete=falseを維持。36scenarioの動作証拠で分類を解決しない。
- Phase06 human_needed/06-UAT六件pending、A1/E-06/P-06、Phase04/05のhuman_neededは未受容のまま。新試験GREENで人間受容へ昇格させない。
- 既存dirty research cache、未追跡.argonauts-lineその他の開始時差分は触れずcommitに含めていない。

## Self-Check: PASSED

変更試験file実在、3 task commitは現枝HEADの祖先、予定5node150ケースと原文36scenario対応のcollectionを実測。focused787/full1067に失敗・skip・xfailなし。Known Stubsなし、新製品脅威面なし。本SUMMARYはwrite toolで作成確認後、直ちに独立docs commitへ保存する。
