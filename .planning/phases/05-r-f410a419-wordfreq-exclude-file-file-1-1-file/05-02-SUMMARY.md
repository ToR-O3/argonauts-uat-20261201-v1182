---
phase: 05-r-f410a419-wordfreq-exclude-file-file-1-1-file
plan: "02"
subsystem: testing
tags: [python, exclusion, unicode, purity, characterization]
requires:
  - phase: 05-01
    provides: 除外取得・行解釈・計数前除外から両形式までの実経路
provides:
  - LF限定行全体・Unicode完全一致・除外後topの単体と実CLI境界行列
  - 非取得・非破壊・連続利用独立性と葉import独立性の証拠
affects: [exclusion-acquisition-tests, exclusion-regression]
tech-stack:
  added: []
  patterns: [test-only characterization, forbidden acquisition spies, AST import checks]
key-files:
  created: []
  modified: [tests/test_tokenizer.py, tests/test_aggregator.py, tests/test_cli.py, tests/test_sources_boundary.py]
key-decisions:
  - 既存tracerで成立している境界は初回GREENのtest-onlyとして固定し、偽REDや不要な本体変更を行わない
patterns-established:
  - 実CLIの固定pair oracleをtext/jsonの正確なbytesと照合し、両ファイルのbytes不変を確認
requirements-completed: [REQ-03]
actuals:
  tokens: 3728
  tasks: 2
  commits: 2
  plan_head_before: 249d2e8896ef813464319fc1190bbcafd7aaee18
  plan_head_after: 04951695c8da79b5821ce0932a1cf5be0af7aabb
coverage:
  - id: D1
    description: LF/CRLF、Unicode strip、非分割行、BOM保持、casefold完全一致、NFC入力/NFD除外の意味
    requirement: REQ-03
    verification:
      - kind: unit
        ref: tests/test_tokenizer.py#test_exclusion_line_semantics
        status: pass
      - kind: unit
        ref: tests/test_aggregator.py#test_excluded_count_contract
        status: pass
      - kind: e2e
        ref: tests/test_cli.py#test_exclude_semantic_matrix
        status: pass
    human_judgment: false
  - id: D2
    description: 除外後top2・既定10・同数語順・全除外を両出力で保証
    requirement: REQ-03
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_exclude_semantic_matrix
        status: pass
    human_judgment: false
  - id: D3
    description: 取得0、集合/Counter/list非破壊、呼出し独立、一度消費、構造的TextSourceと各1回取得、葉独立性
    requirement: REQ-03
    verification:
      - kind: unit
        ref: tests/test_sources_boundary.py#test_exclusion_pipeline_purity
        status: pass
      - kind: unit
        ref: tests/test_aggregator.py#test_excluded_count_isolation
        status: pass
      - kind: integration
        ref: tests/test_sources_boundary.py#test_exclusion_sources_cross_each_value_boundary_once
        status: pass
      - kind: other
        ref: tests/test_sources_boundary.py#test_exclusion_leaf_import_independence
        status: pass
    human_judgment: false
duration: 281s
completed: 2026-12-02
status: complete
---

# Phase 05 Plan 02: 行全体・Unicodeと純粋段境界 Summary

**既存除外経路を82件の新試験で拘束し、行全体のcasefold完全一致、除外後top、両形式の空結果、非取得・非破壊・連続利用独立性を本体無変更で実証した。**

## Performance

- Started: 2026-12-02T14:33:47Z（必須読解中の時刻記録から）
- Completed measurement: 2026-12-02T14:38:28.198577+00:00
- Duration: 281s
- Tasks: 2/2
- Files modified: 4（試験のみ）、production変更0
- actuals.tokensは変更4ファイルのcommitted diff 14910文字÷4の切上げ3728。harness token数ではない。
- actuals.commitsはgit-dirのplan専用ledgerに保存したbaseからSUMMARY作成前HEADまでの実測2。SUMMARYと追跡metadataは測定後に別commit。

## Accomplishments

- Task1: tokenizer18件、aggregator11件、実CLI22ケース×text/json=44件、計73件を追加。LF/CRLF、空/コメントのみ、U+3000/U+00A0 strip、行内CR/U+2028/U+0085の非分割と端strip、途中BOM・残余BOM、don't/e-mail/two words/apple # memoの行全体保持を検証。
- Unicodeのcasefoldと重複、apple/p.*の完全一致、NFC café入力/NFD café除外の不一致、除外後top2、既定10と同数語順、全除外text空/json[]改行を確認。全実CLIケースで終了0・stderr空・両ファイルbytes不変をassert。空/コメントのみは省略時の実CLIと直接比較する。
- aggregatorは一引数互換・Counter返却・一度列挙を確認。非正規化済み大文字集合の対照と大文字tokenの対照により、再casefoldしないことを独立に検証。
- Task2: set/frozensetそれぞれの非取得・非破壊2件、連続呼出し独立性2件、FakeSource/実取得の各1回境界1件、AST葉独立性4件、計9件を追加。呼出し元の集合・Counter・formatter入力listを前後比較。可変集合を呼出し間に変更しても古いcacheを参照しないことを確認。

## Task Commits

1. **Task 1:** 05-02-01 — `cf58029e643d1ecec9177362b3d7a3aa4b6b9fb3` — test: whole-line Unicode exclusion and CLI outputs（3試験ファイル）
2. **Task 2:** 05-02-02 — `04951695c8da79b5821ce0932a1cf5be0af7aabb` — test: pipeline purity and call isolation（2試験ファイル、aggregatorは両taskで編集）

通常hookでtask別にcommit。branchはargonauts/line/r-f410a419を維持。削除なし。SUMMARYは直後にSDKでcommitし、その後sequential追跡を更新する。

## TDD Gate Compliance

- 両taskのtdd=trueを尊重して、まず仕様oracleを試験に追加し、実行して既存実装の成立範囲を調査した。
- **05-02-01初回GREEN:** 計画の正確なverifyコマンド `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_tokenizer.py tests/test_aggregator.py tests/test_cli.py::test_exclude_semantic_matrix -q -p no:cacheprovider` → **83 passed in 2.23s**。10件は既存単体、73件は追加境界。commit後再実行は **83 passed in 2.34s**。
- 初回GREENの理由は05-01の実コードがLF split/strip/共通casefold/frozenset/計数前完全一致を既に実装していること。試験が対象経路を実行し固定oracleをassertしていることを確認した。RED失敗・RED_EVIDENCE_OKは存在せず、捏造しない。
- **05-02-02初回GREEN:** 正確なverifyコマンド `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources_boundary.py::test_exclusion_pipeline_purity tests/test_aggregator.py::test_excluded_count_isolation -q -p no:cacheprovider` → **4 passed in 0.03s**。commit後再実行も **4 passed in 0.03s**。
- 調査結果、既存のgenerator/Counter/新規sorted list/formatterが共有値を変更せず、sourcesを呼ばないため成立。計画と明示指示の初回GREEN characterization例外に従いtest-onlyで保持した。失敗した新境界なし、GREEN用のproduction変更なし。
- REFACTOR: 本体変更・新抽象化とも不要。空refactor commitを作らない。NFD入力からの逆方向保証は追加しない。

## Verification / Acceptance Evidence

- Task1 verify: 83 passed in 2.23s、再実行2.34s、終了0。
- Task2 verify: 4 passed in 0.03s、再実行0.03s、終了0。
- Task2追加の境界/aggregator/formatter回帰: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_sources_boundary.py tests/test_aggregator.py tests/test_formatters.py -q -p no:cacheprovider` → **31 passed in 0.13s**。
- 全task commit後、計画の全体verify `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` → **475 passed in 20.71s**、終了0。既存393＋新82、skipなし。前planを再実行せず既存試験として回帰確認した。
- 明示的な純粋値合成ではFileSource/ExclusionFileSource両read_textを禁止spyとしcalls==[]。FakeSourceは継承なしのTextSource構造契約、実sourceは[除外,入力]の各1回取得。
- AST現物確認: sourcesはos/stat/typing.Protocol、tokenizerはre/collections.abc、aggregatorはcollections/collections.abc/typing.AbstractSet、formattersはjsonのみをimport。4葉の相互import/CLI依存なし。テスト側の合成はproductionの葉間依存許可ではない。
- `git diff --check`終了0。base..HEADのwordfreq/pyproject.toml差分なし。新ネットワーク・認証・schema・productionファイルアクセス面なし。T-05-03/04は追加行列/非破壊試験で検証、T-05-SCは新規installなしで維持。
- evaluation-scope --plan 05-02 --commits-onlyはresolved、現在branchの上記2commit、unreachable=[]。
- 変更4ファイルのstub/TODO/FIXME/skipマーカーなし。目標を妨げるstub・未実行verifyなし。

## Files Created/Modified

- tests/test_tokenizer.py: LF限定と行全体のfrozenset oracle。
- tests/test_aggregator.py: 完全一致・非再正規化・一度消費・連続独立。
- tests/test_cli.py: 両形式・bytes不変の意味行列。
- tests/test_sources_boundary.py: 取得禁止・構造契約・各1回境界・AST独立性。
- このSUMMARYを新規作成。ignored `.gsd/tdd-evidence/05-02/measure.py` は実測・AST確認用のみで製品成果物ではない。

## Decisions Made

確定仕様・設計は変更しない。成立済み境界は本体無変更のcharacterizationとして扱う。

## Deviations from Plan

機能範囲の逸脱なし。既存dirtyのSTATE.md・state.json・REQUIREMENTS.mdは親/前plan所有のためstageしない。SUMMARYをSDKで即時commit後、ROADMAPとSTATEの現在planだけをSDK更新し、ROADMAPだけをmetadata commitする。STATE系は既存dirtyを混ぜず親へ引継ぐ。

## Issues Encountered

- profile広域探索とverification-before-completion skillの読込みは工程scope guardで拒否。既知パスの必須role/reference読解と実試験・git/AST自己検証を実行した。
- 実測用python -cは承認制御により実行前に拒否。設定変更やbypassはせず、自己ignoreを確認した専用evidence配下の明示スクリプトで同じ実測を行った。

## Remaining Human Checks / Historical Flags

Phase04のhuman_neededと4件pending UATをそのまま保持。実装開始は明示承認bb311407b680cba47b97bac974a30b73672045ea（HEAD祖先を実確認）を前提とし、Phase04受容を意味しない。05-01のhelp/README文意pendingも変更しない。Phase05 edge3件unresolved/unclassifiedとprohibition2件flagged-unverifiedは本planで再分類しない。requirements.ready-idsはready=[]/blocked=[REQ-03]、frontmatterの要求ID転記は共有要求のphase全体完了を意味せずREQUIREMENTSを変更しない。

## User Setup Required

なし。依存追加・installなし。

## Next Phase Readiness

05-02の意味/純粋段証拠を提供。05-03/04は実行していない。phase.complete、push、PR、merge、公開、Kanban終了は行わない。

## Self-Check: PASSED

変更4ファイルの存在、2commitのHEAD祖先性、現在branchのevaluation-scope解決、全475試験、各taskのverify、新node実収集、AST import独立性、diff check、stub/skipなしを実ツール出力で確認。
