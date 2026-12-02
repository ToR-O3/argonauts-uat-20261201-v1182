---
phase: 06-r-6d12270f-wordfreq-2026
plan: "03"
subsystem: testing
status: complete
tags: [pytest, cli, argparse, acquisition, help, version]
requires:
  - phase: 06-02
    provides: Unicode・数字・厳密bytesの既存GREEN
provides:
  - 短語切替付き入力失敗tracerと引数・取得禁止行列
  - help・G2限定省略形・version優先と終端・連続main互換のcharacterization
affects: [phase-06-independent-verification]
actuals:
  tokens: 5353.0
  tasks: 2
  commits: 2
plan_head_before: c99f55b3cffde1677d49930eed4b15ad78a486f5
plan_head_after: a408693e1f9dba16e3d45b21b721d3fc2e6ad910
tech-stack:
  added: []
  patterns: [real subprocess plus target-scoped acquisition spies, initial-GREEN test-only characterization]
key-files:
  created: [.planning/phases/06-r-6d12270f-wordfreq-2026/06-03-SUMMARY.md]
  modified: [tests/test_cli.py]
key-decisions:
  - 既存実装で新102ケースが初回GREEN。test-only characterizationとして偽REDや製品変更を作らず、G2の限定上書きと未受容flagを保持する。
patterns-established:
  - 本文失敗1・除外FILE失敗2・引数失敗2を実CLIとmain spyで分離し、locale探索は許す対象限定stat/open禁止を使う。
requirements-completed: []
requirements-addressed: [REQ-06, REQ-07]
coverage:
  - id: D1
    description: 入力失敗・引数検証先行・ファイル名2・除外取得順の動作
    requirement: REQ-06
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_short_input_failure_tracer
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_short_argument_and_input_matrix
        status: pass
    human_judgment: false
  - id: D2
    description: helpの4意味・G2限定省略形・既存FILE・版先行と終端の動作
    verification:
      - kind: integration
        ref: tests/test_cli.py#test_short_help_and_alias_contract
        status: pass
      - kind: integration
        ref: tests/test_cli.py#test_short_version_compatibility
        status: pass
    human_judgment: false
  - id: D3
    description: A1採用時再確認・edgeとprohibition・Phase04/05の人間受容
    verification: []
    human_judgment: true
    rationale: 動作試験は分類・来歴・保証範囲・既存人間受容を代替しない。未受容flagを引き継ぐだけで解決しない。
duration: 458.307974s
completed: 2026-12-02
---

# Phase 06 Plan 03: 入力失敗・help・限定alias・版互換 Summary

**実CLIとmainの取得禁止spyで102ケースを追加し、引数失敗2・本文失敗1・除外FILE失敗2、helpと解析の優先、G2の限定alias、版の完全一致先行を固定した。製品変更なし、配布群込み788件合格。**

## Performance / Measured Actuals Ledger

- 計測開始（init時）: 2026-12-02T18:11:31Z。検証区切り: 2026-12-02T18:19:09.307974Z。実測458.307974秒。初期資料読取と後続close-outはこの区間外。
- Tasks: 2/2。task変更は`tests/test_cli.py`の1ファイル、409行追加。追加成果物は本SUMMARY、後続trackingはROADMAP/STATEのみ。
- 計測コマンド: git diff c99f55b3cffde1677d49930eed4b15ad78a486f5 a408693e1f9dba16e3d45b21b721d3fc2e6ad910 -- tests/test_cli.py。Unicode文字数21,412 / 4 = **5,353.0 estimateTokens**。ハーネスtoken数ではない。SUMMARYと後続trackingは計測区間外。
- canonical ledger: `git-dir/gsd-plan-head-before-06-03`に初回commit前のHEADを保存し、read_fileで照合。区間内`git rev-list --count`は**2**。before/afterはfrontmatterに全文記録。これからのSUMMARY・tracking commitを先取り加算しない。
- 再現可能な読取り専用measurement helper: ignore済み`.gsd/plan-evidence/06-03/measure.py`。証拠補助であり製品・依存ではない。

## Accomplishments

- Task 1: 実不正UTF-8の両形式tracerを先に作成し単独2件GREEN。その後23条件×両形式46件を追加。単独不正6条件、明示値、余剰数値、missing+top 0、ファイル名2の成功/不在/実権限/注入権限/復号、通常名の不在/権限/復号、除外FILE失敗と成功順を実CLI・mainで照合した。
- 引数失敗時は両source、指定対象stat/os.open/text open、pure pipeline未到達をassert。locale探索は妨げない。取得失敗では対象・原因・空stdout・Tracebackなしと下流未到達、成功では除外→本文を観測。既存入力・FILE bytes不変も確認。
- Task 2: help成功4群と先行parse失敗3群、4意味句、完全一致FILE・欠落・曖昧prefix全6種と--ex FILE・一意--exclude-s・完全形・併用・旧top/format prefixを両形式で確認。同一moduleで短語切替を交互に連続main実行し状態漏れなし。
- versionは6 companion×前後12件。明示値不正・曖昧prefix・FILE不足等より先行し、parser/source/filter/pipeline呼出しなし。各case内で`--`以降の--versionが通常ファイル名となる成功と余剰位置引数2も実CLI/mainで確認。

## Task Commits

1. **06-03-01 入力失敗と引数・取得境界** — `e047b5dbf75a378be3c0b985cc214ee6693dcd35`（test、210行追加）。
2. **06-03-02 help・alias・version互換** — `a408693e1f9dba16e3d45b21b721d3fc2e6ad910`（test、199行追加）。

本SUMMARYは直後のSDK docs commitに保存し、その後だけROADMAP→STATEを更新する。task commit削除なし。

## Test Results

共通prefixは`PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、suffixは`-q -p no:cacheprovider`。すべてrepo rootから実行、標準TMPDIRの専用scratch配下を利用。

| 実行 | 対象 | 実結果 | exit |
|---|---|---|---|
| standalone tracer（行列作成前） | `tests/test_cli.py::test_short_input_failure_tracer` | 2 passed in 0.49s | 0 |
| Task 1 初回 | tracer + `test_short_argument_and_input_matrix` | 48 passed in 2.89s | 0 |
| Task 1 annotation整備後 | 同上 | 48 passed in 2.87s | 0 |
| tracer feedback（commit後、Task 2前） | 同上 | 48 passed in 2.77s | 0 |
| Task 1 Quick（commit後） | `tests/test_aggregator.py tests/test_tokenizer.py tests/test_cli.py` | 478 passed in 23.05s | 0 |
| Task 2 初回新node | help/alias + version | 54 passed in 4.52s | 0 |
| Task 2 prescribed | `tests/test_cli.py` | 483 passed in 25.26s | 0 |
| Task 2 Quick（commit後） | aggregator + tokenizer + CLI | 532 passed in 25.21s | 0 |
| Full（commit後） | `tests`（除外なし） | 788 passed in 44.19s | 0 |
| 新node収集信号 | 4新node、`--collect-only` | 102 tests collected in 0.20s | 0 |

- 新規102件=tracer2+引数/入力46+help/alias42+version12。すべて初回GREEN。全suiteのskip/xfailなし。実権限不足はファイル名2・通常入力・除外FILEの両形式すべて実行され、注入PermissionErrorも別対照で通過。権限caseをskipだけで合格扱いしていない。
- T-06-05: 新argv/helpのtarget限定取得禁止と下流禁止spyで実証。T-06-06: sources無変更で既存特殊ファイル・競合・非blocking/fstat群を含む全tests合格。T-06-07: G2の完全一致FILE/曖昧終了2/一意短語prefix/版先行を分離して実証。ASVS認証や人間受容の意味ではない。
- T-06-SC: Full前に06-VALIDATION供給網前提、04-04-SUMMARY 66–74、04-VALIDATIONの原応答と同scope再利用、現物`tests/test_version_distribution.py`のfixtureを照合。人の保存済み原応答は「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」。既存`setuptools>=61`/`setuptools.build_meta`、公式https://pypi.org/simpleからのbackend解決・隔離コピー内wheel buildとローカルwheel target installだけ。同fixtureのnetwork/build/installを実行したFullが合格し、別index・外部wordfreq・runtime download・新package・用途拡大なし。**setuptools SUS / unknown-downloadsを維持**し、安全性の無条件認定や新規承認としない。
- `git diff --check` exit0。base..HEADのwordfreq/pyproject.toml/openspec/_bmad-output差分なし。スタブ語検索なし、空listはtest-local呼出し観測用で製品stubではない。新endpoint・auth・本番file-access surfaceなし。
- SDK `check evaluation-scope --plan 06-03 --commits-only --raw`: resolved、現在branchにtask commit2件。両hashのancestor照合PASS。

## TDD Gate Compliance

`type: execute`、TDD_APPLICABLE=true、TDD_MODE=false、test-only。単独tracerの初回GREENを現行source/CLIと照合し、既存実装のcharacterizationと確認した。RED不在を未実装機能のREDとして偽装せず、製品コードを壊す操作・架空RED・不要なfeat/fix/refactor commitはない。全新node初回GREEN後にtask別test commitを作成した。

## Decisions Made

新たな製品・設計判断なし。G2のProvide context/notesに従い、旧短語aliasとしての--exclude/--ex成功期待だけを不適用とし、既存FILE機能とその他scenarioは維持。allow_abbrev=Trueのまま、独自走査・alias追加・既存名変更なし。

## Human Acceptance / Unresolved Flags

- **PRD A1**: 任意指定・未指定互換の来歴と採用時再確認を保持。動作試験で追加承認へ昇格しない。
- **E-06-01/02**: REQ-06/07はcategory=unclassified、status=unresolved、verification/resolution/reason=null。behavior試験で分類済み/backstopへ書き換えない。
- **P-06-01/02**: descriptor-less unresolved、unverified、flagged=true、tier=nullのまま。wired check等を創作しない。
- **Phase04**: human_needed、要求分類2件・禁止事項2件の4人間flagを維持。Windows証拠はPOSIX上のCRLF stream再現でnative Windows実測ではない。
- **Phase05**: human_needed、help/README文意2件・要求分類3件・禁止事項2件の7 pendingを維持。
- REQ-01〜07はPending/未完了のまま。ユーザー指示によりrequirements.mark-completeを呼ばず、templateのrequirements-completedは空、割当IDはrequirements-addressedに保存する。既存dirty REQUIREMENTS.mdは編集もstageもしない。
- 06-VALIDATIONのdraft/nyquist_compliant=falseと独立検証待ちは保持。新OS/Python対応・配布保証を追加しない。

## Deviations from Plan

製品範囲・試験契約の逸脱なし。実行基盤上の調整のみ:
- inline Python measurementはscript guardに拒否されたため実行せず、ignore済みworkspace helperで同じGit差分計測を実行した。scratchへのhelper writeも工程scope guardが拒否したため、許可されたworkspace内へ配置。設定緩和・依存導入なし。
- completion補助skill loadは工程scope guardに拒否。公式executor/execute-planの検証・self-checkをそのまま使用する。
- annotationのLSP指摘はtest-local guarded_openのstr型で解消し、再検証48件合格。製品変更や新要件なし。
- 要求完了のtemplate指示は明示ユーザー境界を優先し、完了IDを付与しない。

## Issues Encountered

機能blockerなし。上記guard制限は許可範囲内で処理。既存dirty/untrackedは保持し、生成物の新untrackedなし。新checkpoint・認証gateなし。

## User Setup Required

なし。保存済み承認の同scope利用だけで、新しいpackage承認を求めていない。

## Next Phase Readiness

06-03のみ2/2 tasksを完了。次工程・phase.complete・phase検証・他workflow・kanban遷移・push/PR/mergeは未実行。独立verifierは親が所有する。既存人間受容・A1/edge/prohibitionは未完了のまま引き継ぐ。

## Self-Check: PASSED

- SUMMARYとtests/test_cli.pyの実在を作成後に確認した。
- task commit e047b5dbf75a378be3c0b985cc214ee6693dcd35 / a408693e1f9dba16e3d45b21b721d3fc2e6ad910 が現在branchのancestorであることを確認した。
- 新4nodeの102件収集、Quick532件、配布群込みFull788件の実出力を照合した。
- ledgerのbefore/after・commit数2・diff文字数/4の計測が一致する。
- SDKの初回文書検査はコマンド文字列をpathと誤認し、Test Results内の試験名も判定語として読んだため、記録内容を維持したまま見出しとコード表記だけを整理した。

