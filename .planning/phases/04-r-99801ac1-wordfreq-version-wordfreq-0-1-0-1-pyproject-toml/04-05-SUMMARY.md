---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
plan: "05"
subsystem: testing
status: complete
tags: [python, pytest, setuptools, wheel, metadata, ownership, tdd]
requires:
  - phase: 04-01
    provides: ソース版取得と配布所有resolver
  - phase: 04-02
    provides: argv境界と静的help
  - phase: 04-03
    provides: stream障害・実pipe・CRLF再現
  - phase: 04-04
    provides: setuptools隔離build/installの人間承認原記録
provides:
  - 実通常wheelの生成・隔離導入・所有API照合と公開CLI試験
  - 同一定義の未正規化sourceと正規化wheelの比較
  - 実導入METADATAとRECORDの破損・別配布・複数所有者のfail-closed試験
  - 重複Versionヘッダーと不正所有hashの拒否
affects: []
actuals:
  tokens: 3214.25
  tasks: 2
  commits: 3
plan_head_before: 2e3762c6c50d800e9bb76d75f281bc49d6a16a24
plan_head_after: 0d8f6743e90bc1d3f727cfc978422e21cd0e9fee
tech-stack:
  added: []
  patterns: [real local wheel oracle, isolated -I -S subprocess, classify before ownership validation]
key-files:
  created: [tests/test_version_distribution.py]
  modified: [wordfreq/versioning.py]
key-decisions:
  - 通常wheelは実ZIPのMETADATAをoracleとし、sourceはbackend実行前の同一定義から未正規化表示を観測する。
  - importlibの寛容な解析で失われる重複Versionと不正hashを、既存のfail-closed契約に従いresolver内で拒否する。
patterns-established:
  - -I -Sの子processに導入targetだけを加え、実initパスをassertしてsource混入を拒否する。
requirements-completed: [REQ-01, REQ-02]
requirements-addressed: [REQ-01, REQ-02]
coverage:
  - id: D1
    description: 実通常wheelの生成・導入・TOMLなし別cwd版表示と所有照合
    requirement: REQ-01
    verification:
      - kind: integration
        ref: tests/test_version_distribution.py#test_wheel_version
        status: pass
    human_judgment: false
  - id: D2
    description: source未正規化・wheel正規化と別配布・破損の境界
    requirement: REQ-01
    verification:
      - kind: integration
        ref: tests/test_version_distribution.py
        status: pass
    human_judgment: false
  - id: D3
    description: 長短help・版なし集計・全追加要求と既存試験の維持
    requirement: REQ-02
    verification:
      - kind: e2e
        ref: PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider
        status: pass
    human_judgment: false
  - id: D4
    description: spec-less unclassified仮定とdescriptor-less prohibitionの証拠判断
    verification: []
    human_judgment: true
    rationale: 先行計画からの未検証flagを保持。自動試験合格を新しいOS対応・公開配布保証・native Windows実測の承認へ昇格しない。
duration: 478s
completed: 2026-12-02
---

# Phase 04 Plan 05: 実通常wheelと配布破損境界 Summary

**setuptoolsで2種類の実wheelを生成・隔離導入し、source/wheelの版基準と所有破損を検証。全325試験が合格した。**

## Performance

- Started: 2026-12-02T05:46:15Z
- Verification cutoff: 2026-12-02T05:54:13Z
- Duration: 478秒（close-out追跡作業は区間外）
- Tasks: 2/2。製品/試験変更2ファイル、新規24ケース。
- 実現diff: `git diff plan_head_before plan_head_after -- wordfreq/versioning.py tests/test_version_distribution.py` の12,857文字 / 4 = 3,214.25 estimateTokens。ハーネスtoken数ではない。
- ignored `.gsd/plan-evidence/04-05/ledger.json` の開始HEADから `git rev-list --count base..HEAD` = 3。SUMMARYと後続tracking commitを含まない。

## Approval / Supply-chain Scope

- 原記録 `.argonauts-line/framework-answers.json` `[0].answers[0]`、04-VALIDATION.md、04-04-SUMMARY.mdを実読取りで照合。
- 質問原文: 「この取得元のsetuptoolsを隔離build環境へ解決/導入し、ローカルwheelを検証することを承認しますか。」
- **人の応答原文: 「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」**。
- 対象は既存 `setuptools>=61` / `setuptools.build_meta` の隔離build/installだけ。**SUS / unknown-downloadsを維持**。packageの安全性の自動認定ではない。
- uv現helpを確認。Python3.14.9をsys.executableで明示し、環境のPYTHON*/UV_*/PIP_*設定を除去。buildは公式 `https://pypi.org/simple`、`--no-config --no-cache` を指定し隔離を無効化しない。installは生成wheelの正確なローカル絶対パスを `--no-deps --no-index --target` へ渡す。外部registryのwordfreqは取得しない。
- verbose実buildの読戻し証拠 `.gsd/tdd-evidence/04-05/backend-provenance.console`: `Adding direct dependency: setuptools>=61`、`Selecting: setuptools==84.2.1`、`Installing build requirement: setuptools==84.2.1`、公式files.pythonhosted.orgのwheel URL、`get_requires_for_build_wheel()` を確認。追加packageの選択/導入はない。未承認packageへの代替・永続環境導入なし。
- A1はこの環境で実build/install成功により成立。承認済みRESEARCH/VALIDATIONの計画時記録は改変しない。

## Accomplishments / Real Artifact Evidence

最終wheel専用試験の共通root（`P`）:
`$TMPDIR/pytest-of-Yuki/pytest-40/`
（実TMPDIRは `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch`）。

| 定義 | 実wheel（P相対） | 導入先（P相対） | ZIP METADATA oracle |
|---|---|---|---|
| 0.1.0 | real-wheel0/wheels/wordfreq-0.1.0-py3-none-any.whl | real-wheel0/site | 0.1.0 |
| 01.02.003 | normalized-wheel0/wheels/wordfreq-1.2.3-py3-none-any.whl | normalized-wheel0/site | 1.2.3 |

- sourceは各root/source。backendがegg-infoを作る**前**に同一定義で実CLIを実行し、未正規化 `01.02.003` を含むsource bytesを確認。正規化を製品側へ再実装しない。
- wheel ZIPと導入targetにpyproject.tomlがないことをassert。無関係TOMLを持つ別cwdで `-I -S` の子processにsiteだけを加え、`runpy.run_module('wordfreq', run_name='__main__')` で公開CLIを実行。
- 実initは `P/real-wheel0/site/wordfreq/__init__.py`。source配下でないこと、実Distributionのlocateとfilesの解決実パスに一致すること、metadata所在 `P/real-wheel0/site/wordfreq-0.1.0.dist-info`、版0.1.0を実APIで確認。
- stdout=`b'wordfreq 0.1.0\n'`、stderr=`b''`、returncode=0を個別assert。正規化wheelもZIP oracleの `b'wordfreq 1.2.3\n'`、空stderr、0。
- 同名別版の**別の実wheel導入**をmetadata探索の前後へ置いても実行対象所有者の版だけを表示。同一metadataの重複探索は成功、同名同版でも別所在の所有者は失敗。
- 15破損ケースは実導入コピーのMETADATA/RECORDを変更する敵対fixture。版欠落/空/制御文字/折返し/重複、RECORD欠落/空/対象なし/不正列/hash/size、複数所有者を、正常TOMLが近くにあっても空stdout・固定診断1行・終了1へ写像。
- 導入版の長短help、text集計、JSONと旧省略形も維持。

## Task Commits / TDD Gate Compliance

1. **04-05-01** — `c56e981735e4b0aa0bae525aa01ae4aa5c0ca0a4` (test): 実wheel受入5ケース。初回 **5 passed in 1.53s**。既存resolverが正常配布を既に処理できたため不要な本体変更なし。真正REDと偽称しない。計画の許す強化境界REDをtask2で取得し、さらにTMPDIR内の導入コピーだけに `version = "MUTANT"` を局所注入して版oracleのassertが失敗する感度を確認した。元worktree/実wheelは改変しない。
2. **04-05-02 RED** — `1ddf5c87980f4c336eeb3b1ff469f9f3ce1dd486` (test): 正規化・別配布・所有破損を追加。初回 **3 failed, 21 passed in 3.59s**（exit1、wall3.806s）。重複Version2件と不正hash1件が期待空stdoutに対して `b'wordfreq 0.1.0\n'` を出した。
3. **04-05-02 GREEN** — `0d8f6743e90bc1d3f727cfc978422e21cd0e9fee` (fix): full metadataのVersionヘッダーが1個であることと、存在するhashのmode/valueが空でないことだけを追加。分類順・公開API・fallback禁止は維持。GREEN **88 passed in 3.99s**（distribution+versioning、exit0、wall4.187s）。全suiteも **325 passed in 11.05s**（wall11.279s）後にcommit。

### RED evidence / semantic assessment

- 実JUnitとconsoleを自己ignore済み `.gsd/tdd-evidence/04-05/` に保持。
- 初回classifierはrecord.commandを配列で保存したため `INVALID_RED / invalid_record`。これで実装を開始せず、runnerの証拠schemaをstringへ直し、**実際のREDを再実行**した。
- 再実行: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_version_distribution.py -k 'version-duplicate or record-bad-hash' -q -s -p no:cacheprovider --junitxml=.gsd/tdd-evidence/04-05/task2-red-confirm.xml`。
- **3 failed, 21 deselected in 1.34s**, exit1、wall1.538s。公式 `check tdd-red-evidence .gsd/tdd-evidence/04-05/task2-red-confirm.json --raw` は **RED_EVIDENCE_OK**、3 tests/0 pass/3 fail、format=junit、report_errors=[]。
- target=`test_wheel_ownership_failures[version-duplicate-conflicting]`。実導入CLIが実行され、計画したfail-closedのstdout assertionで失敗。setup/fixture/import/collection/syntax障害ではない。意味検査を記録後、初めて製品を変更。
- 原因は現CPythonのdistribution.versionが最初のVersionだけを選ぶことと、FileHashが `spec.partition('=')` で不正文字列も保持すること。標準APIの解析成功は本製品の所有/版妥当性証明ではなかった。
- REFACTOR: 追加cleanup不要、空commitなし。task1はtest-only characterization＋mutation感度、task2は真正RED→GREEN。履歴上のRED commitはclassifier schema修正前だが、製品変更は再実行の公式判定後だけ。

## Final Plan Verification

| コマンド/検査 | 実結果 | Exit |
|---|---|---|
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_version_distribution.py -q -s -p no:cacheprovider`（実JUnitも保存） | 24 passed in 3.49s、wall3.679s | 0 |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider`（GREEN commit後の最終再実行） | **325 passed in 10.94s** | 0 |
| full-green.xmlの実case集計 | cli175 / versioning64 / output40 / distribution24、全325、failure/error/skippedなし | 0 |
| 変更Python2ファイルのpy_compile | TMPDIRへpyc出力、成功 | 0 |
| 実init/files/locate・ZIP/TOML不在・版oracle | 全assert成功 | 0 |
| `check evaluation-scope --plan 04-05 --commits-only --raw` | 当branchの3commit resolved | 0 |
| `git diff --check`、stub/skip/xfail検索 | whitespace違反・stub・skip/xfailなし | 0 |
| 開始HEADとの保護対象diff | pyproject/init/main/既存3試験ファイルは不変 | 0 |

build/install各timeout120秒、CLI各10秒、full runner600秒。最終wheel専用実測: 0.1.0 build1.065s/install0.069s、1.2.3 build0.993s/install0.067s、すべて終了0。byte-compiling disabledのbackend警告は意図したPYTHONDONTWRITEBYTECODE環境のもので、試験skipではない。

## Requirement / Decision Coverage

- D-01/D-05/REQ-02: 先行help公開試験と本planの導入版長短help。
- D-02〜04: 先行bytes/両順序/終端/入力禁止/FIFO群を全suiteに含む。
- D-06〜08: source全異常群＋本planの実wheel正規化・別配布・所有破損・固定診断。
- D-09: 先行write/flush/二次障害/実pipe群を全suiteに含む。
- D-10〜13: 旧機能・省略形・全新旧試験、変更なしのbuild設定、TMPDIR隔離。
- OpenSpecの入力不要、版一致、取得失敗、出力失敗、優先、指定境界、help、回帰の全scenario領域を上記各群と照合。SM-101/102の機能試験結果は揃ったが、独立したphase検証・人の受入そのものは本executorの対象外。

## Windows / Unresolved Flags

04-03の証拠種別を継承: **Windows改行変換stream再現（POSIX上）**。対照text writeはCRLF、実helper/mainはLF。今回のfull suiteにも再現群と実pipe群が含まれる。native Windows実測とは呼ばない。

spec-less unclassified仮定とdescriptor-less prohibitionは**flagged-unverifiedのまま検証器へ引継ぐ**。新Python/OSサポート・公開配布保証へ拡張しない。SUS unknown-downloadsを解消済みとしない。

## Deviations from Plan / Issues Encountered

- 正常wheelは既存GREENだったためtask1はtest-only。計画が認める強化境界REDと局所mutationで感度を確認。実際に露呈した2検証不足だけをversioning.pyで修正した。
- 初回RED evidence schema不正は上記の実再実行で解消。初回の不正判定をGREEN許可に使わない。
- 長い複合commit commandはparser limitで実行前拒否された。既存ignored commit helperに分割し、root/branch/symbolic HEAD/protected=false/SEQUENTIAL=true/index空と通常hookを確認して成功。設定を変更しない。
- 補助verification-before-completion skill読取は工程scopeで拒否。installed execute-plan/tddの検証を遂行し、scopeを広げない。
- 新network/auth/schema surfaceは製品へ追加していない。buildネットワークは承認範囲内。未解決high以上の実欠陥、stub、未実行のplan automated verifyなし。

## Files / Tracking Handoff

- 新規 `tests/test_version_distribution.py`、変更 `wordfreq/versioning.py`、本SUMMARY。ignored evidence/ledger/auditは実行記録であり製品成果物ではない。
- 本SUMMARYを直後にcommitした後だけ、公式SDKでROADMAP→STATEの順に逐次追跡を更新する。
- requirements-completedはPLANの宣言を逐語複写した関連IDであり、承認済みREQUIREMENTS.mdのcheckbox変更ではない。既存dirty REQUIREMENTSは未stageで維持し、共有IDの完了反映はorchestratorへ委ねる。
- **04-05だけを完了**。phase検証/phase.complete/transition、次phase、kanban lifecycle、push/PR/merge/branch切替/worktree作成を実行しない。

## Post-summary Tracking Results

SUMMARYを `f633b69` で即時commitした後、公式summary-extractがfrontmatterのaffects行の余分なindentを検出した。製品変更せず1文字修正を `90b7c21` でcommitし、同SDKの再読取りで全metadataの正常解析を確認した。

その後だけ公式SDKを順番に実行: roadmap.update-plan-progressはupdated=true / 5 plans / 5 summaries / In Progress / complete=false。state.advance-planはlast_plan / ready_for_verification、state.update-progressはcompleted=5 / total=5 / percent=0。実metric478s・2tasks・2files、decision/sessionを記録。SDKが残した旧Plan括弧と「Phase complete」表示をstate.patchで実態の「全plan実行済み・phase検証未実行」へ整合し、updated=[Plan, Status] / failed=[]と実STATE読戻しを確認した。独自百分率の補正やphase.completeは行わない。

requirements.ready-idsはready=[REQ-01, REQ-02] / blocked=[]。明示指示を優先しrequirements.mark-completeは呼ばず、既存dirty REQUIREMENTSのcheckboxはorchestratorへ委ねる。STATE/ROADMAPの今回差分だけを個別commitし、既存WIPは保持する。find-phaseは5/5 summariesを確認したが、既存04-PLAN-CHECK.mdの命名warningも返した。これは計画外の既存文書であり改名しない。

## Self-Check: PASSED

成果物2ファイルの実在、先行SUMMARY/承認原応答、当branchの3task commit ancestry、plan verify2本と全325件の収集・合格、TMPDIR隔離、実wheel/files所有、mutation感度、保護対象不変、stub/skipなしを実コマンドで確認。SUMMARYは全体Write直後に公式commit helperでcommitし、その後だけtrackingへ進む。
