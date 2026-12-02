---
phase: 05-r-f410a419-wordfreq-exclude-file-file-1-1-file
plan: "01"
subsystem: cli
tags: [python, exclusion, argparse, tdd]
requires:
  - phase: 04
    provides: 既存version終端・集計CLI。歴史上のhuman_neededと4件のpending判断は保持
provides:
  - 通常除外ファイルから既存text/json出力までのproduction tracer
  - 静的helpの除外指定案内
  - READMEの全規則説明と実行可能な除外例
affects: [exclusion-boundary-tests]
tech-stack:
  added: []
  patterns: [CLI-only composition, whole-line casefold, regular-file acquisition]
key-files:
  created: []
  modified: [wordfreq/sources.py, wordfreq/tokenizer.py, wordfreq/aggregator.py, wordfreq/__main__.py, tests/test_cli.py, README.md]
key-decisions:
  - 確定AD-101〜106をそのまま実装し、新たな製品判断は追加しない
requirements-completed: [REQ-03, REQ-04, REQ-05]
actuals:
  tokens: 2711
  tasks: 2
  commits: 4
  plan_head_before: 953ced1be20febc542d94c53bc2ea2f2876e2aa1
  plan_head_after: 343ca05440ac62da55f96b49edd1c6bb2239484b
coverage:
  - id: D1
    description: 実ファイルから除外後top2を両形式の正確なbytesで返す
    requirement: REQ-03
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_exclude_tracer_outputs
        status: pass
    human_judgment: false
  - id: D2
    description: helpの除外指定と全ファイル規則の案内
    requirement: REQ-04
    verification:
      - kind: other
        ref: python3 -m wordfreq --help
        status: pass
    human_judgment: true
    rationale: helpの全説明の文意照合はphase終端。現物表示の成功だけでは人の受容を代替しない
  - id: D3
    description: README現物のコマンドでpearが1件になる例
    requirement: REQ-05
    verification:
      - kind: e2e
        ref: tests/test_cli.py#test_readme_exclude_example
        status: pass
    human_judgment: false
  - id: D4
    description: READMEのD-10/D-11全文とhelpの一対一の文意整合
    requirement: REQ-05
    verification: []
    human_judgment: true
    rationale: 05-01-02のhuman-checkはend-of-phaseにpending。文字列検査を文意確認と扱わない
duration: 371.810766s
completed: 2026-12-02
status: complete
---

# Phase 05 Plan 01: 除外ファイルのCLI接続 Summary

**通常ファイルの厳密UTF-8取得、LF行全体casefold集合、計数前の完全一致除外を既存text/jsonへ接続し、README例を実CLIで再現した。**

## Performance

- Started: 2026-12-02T14:23:08Z
- Completed measurement: 2026-12-02T14:29:19.810766Z
- Duration: 371.810766s（読解後の記録開始から最終検証・測定まで）
- Tasks: 2/2
- Files modified: 6、production/test新規ファイルなし
- actuals.tokens: 実現済み6ファイルのcommitted diff 10841文字を4で割り切上げた2711。harness token数ではない。
- actuals.commits: git ledgerのbaseからSUMMARY作成前HEADまで `git rev-list --count` 実測4。SUMMARY・追跡metadata commitはこの測定の後に作成する。

## Accomplishments

- `ExclusionFileSource`はopen前statとopen後fstatで通常性を確認し、利用可能ならO_NONBLOCKでFIFOへの差替え待機を避ける。descriptorはfinallyで解放。strict UTF-8-sigとnewline=""で先頭BOM1つだけ除去し改行を保持。既存FileSourceは不変。
- `iter_exclusion_words`はLF分割、Unicode strip、空行・先頭#除外、共通casefoldでfrozenset化。`count_words`は1引数互換を保ち、再正規化・共有cache・集合変更なしで計数前に完全一致除外。
- CLIはtop/空FILE検証→除外→入力→計数→top→既存formatterの順。除外InputErrorは役割・path・原因をstderrへ出して2、入力失敗は既存1。version先行分岐・allow_abbrev・formatterは再設計していない。
- READMEは既存見出しと製品説明を保持し、全規則と再現例を追記。試験はREADMEからshブロックを取り出して隔離tmp_pathで実行し、さらにtext/jsonをbytesで検証する。

## Task Commits

1. **Task 1 RED:** `f0b8d367fca05895f2260c0bc2c1769efe82c57e` — 05-01-01 test: real CLI exclusion tracer
2. **Task 1 GREEN:** `3b2274a244e862a8b7de1ec71b864605f098eb14` — 05-01-01 feat: exclusion取得から両形式へ接続
3. **Task 2 RED:** `2b30c1fe9bc2427f6ec65cbe3f29db37e6d911d1` — 05-01-02 test: README現物の実行例を要求
4. **Task 2 GREEN:** `343ca05440ac62da55f96b49edd1c6bb2239484b` — 05-01-02 docs: 全規則と再現例

各taskを別々にコミット。REDとGREENはcanonical TDD契約のため分離。hooksを無効化していない。意図しない削除なし。

## TDD Gate Compliance

### 05-01-01
- RED: 実CLIのtext/json 2件が実行され、終了2と空stdoutで期待成功0/除外後bytesとのassertionが失敗。新option未認識が原因であり、collection/import/fixture/syntax障害ではない。
- 保存: `.gsd/tdd-evidence/05-01/task1-red.json` と実pytest JUnit XML。同ディレクトリは自己ignore確認済み。classifierの実結果 `RED_EVIDENCE_OK`、tests=2/pass=0/fail=2、report_errors=[]。semanticAssessmentも保存。
- GREEN: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_exclude_tracer_outputs -q -p no:cacheprovider` → 2 passed in 0.27s。
- CLI回帰: 同設定の `tests/test_cli.py` → 177 passed in 6.72s。
- REFACTOR: 追加の構造変更不要と判断し、空refactor commitなし。tracer feedback gateとしてcommit後に同2コマンドを再実行 → 2 passed in 0.16s / 177 passed in 6.91s。end-of-phase＋automated-onlyなので人工checkpointなしでtask2へ進行。

### 05-01-02
- RED: README現物に使い方・例がないため2件がdocument assertionで失敗。実行基盤障害ではない。
- 保存: `.gsd/tdd-evidence/05-01/task2-red.json` と実JUnit XML。classifier実結果 `RED_EVIDENCE_OK`、tests=2/pass=0/fail=2、report_errors=[]。
- GREEN: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_readme_exclude_example -q -p no:cacheprovider` → 2 passed in 0.28s。
- REFACTOR: 例の実行場所と上書き注意の文章を整合させ、同試験を再実行 → 2 passed in 0.29s。CLI全体 → 179 passed in 7.12s。task2のdocs commitへ含めた。

## Verification / Acceptance Evidence

- 着手前全体: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` → 389 passed in 19.13s。
- 実装後全体: 同コマンド → 393 passed in 18.88s。
- 最終全体（全task commit後）: 同コマンド → **393 passed in 20.07s**、終了0。新4件と既存389件、skipなし。
- tracer oracle: text `2\tb\n1\tc\n`、json `[{"word": "b", "count": 2}, {"word": "c", "count": 1}]\n`、stderr空、exit0。入力と除外のbytes不変もassert。
- README oracle: 現物のファイル作成・集計コマンドを実行しtext `1\tpear\n`、json `[{"word": "pear", "count": 1}]\n`、stderr空、exit0。
- `python3 -m wordfreq --help` はUTF-8/1行/空行/コメント/Unicode前後空白/casefold完全一致/省略/最後指定を表示、exit0。
- `git diff --check` は終了0。formatters.pyとpyproject.tomlはbase対HEADのdiffなし。
- 葉間import検索: 相対importはCLIの合成5件のみ。productionのTODO/FIXME/placeholder等は検出なし。
- evaluation-scope --plan 05-01 --commits-only: resolved、現在branchの4commitを列挙、unreachable=[]。
- D-10/D-11照合位置: README「除外ファイルの例」「除外ファイルの書き方」「指定方法・結果・失敗」。各行規則・特殊名・空値・順序・終了値を配置済み。文意の人間確認は下記pendingと明確に分離。

## Decisions Made

None — 確定仕様と設計に従った。非通常対象の既知パスのopen前拒否とdescriptor再検査は全OS・任意device・network FSの競合排除保証を意味しない。

## Deviations from Plan

機能範囲の逸脱なし。metadataでは既存dirtyのSTATE.md・state.json・REQUIREMENTS.mdをstageしない制約を優先する。SUMMARYをSDKで即時commitし、その後ROADMAP更新をSDKでcommitする。STATEはsequential SDK追跡更新を行い、既存dirtyを混ぜないためworking treeに残して親へ引き継ぐ。

## Issues Encountered

- 初回の複合commitコマンドがsingle-query承認制御で実行前に拒否。root/branch/protected検証と通常commitに分けて正常実行し、設定変更・hook bypassなし。
- arithmetic用python -cが実行前に拒否されたため、ignored evidence配下の明示スクリプトで実測した。
- verification-before-completion skill呼出しとprofile広域ファイル探索は工程のscope guardが拒否。許可範囲内で実テスト・diff・祖先・ファイル存在を直接検証した。

## Remaining Human Checks / Historical Flags

- 05-01-02: phase終端でD-10/D-11全説明とhelpを一対一で文意照合する（pending）。自動の例再現は受容判断の代用ではない。
- Phase04: human_needed、4件のpending人間判断、既存UAT、manual-only/descriptor-lessの履歴を保持。明示回答により今回の実装開始を阻害しないだけで、Phase04 acceptedとはしない。親検証済み承認commit `bb311407b680cba47b97bac974a30b73672045ea` を前提に着手。
- Phase05のedge3件unresolved/unclassifiedとprohibition2件flagged-unverifiedは本planでは再分類・解除しない。
- requirements.ready-ids実結果: ready=[]、blocked=[REQ-03,REQ-04,REQ-05]。frontmatterはplanのID配列をそのまま記録したが、共有要求のphase全体完了を意味せず、REQUIREMENTSは変更しない。

## User Setup Required

なし。新規依存の導入、DB、外部API、サーバー、認証、設定保存なし。

## Next Phase Readiness

05-01の実経路を後続の境界検証へ提供。05-02以降は実行していない。phase.complete、phase前進、push、PR、merge、公開、親Kanban終了は行わない。

## Self-Check: PASSED

- 変更6ファイルの存在を確認。4commitは全て現在HEADの祖先であることを実コマンドで確認。
- SUMMARYはこのファイルとして作成し、直後にSDKでcommitする。
- 393件の最終全体回帰・両新node・diff check合格。目標を妨げるstubなし。
