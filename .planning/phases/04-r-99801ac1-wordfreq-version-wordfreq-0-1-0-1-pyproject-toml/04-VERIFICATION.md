---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
verified: 2026-12-02T06:19:51Z
status: gaps_found
score: 14/17 must-haves verified
covered_files: [".gsd/tdd-evidence/verify04_probe.py", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-01-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-01-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-02-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-02-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-03-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-03-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-04-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-04-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-05-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-05-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-REVIEW-DISPOSITION.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-REVIEW.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VALIDATION.md", "pyproject.toml", "tests/test_cli.py", "tests/test_version_distribution.py", "tests/test_version_output.py", "tests/test_versioning.py", "wordfreq/__main__.py", "wordfreq/versioning.py"]
covered_digest: "v4:sha256:2673e6bcddea7780412530da2722e14248baedd1d90126c333c99c4f44fa0a0e"
behavior_unverified: 0
overrides_applied: 0
gaps:
  - truth: "ソースはビルド生成物の有無によらずTOMLの未正規化版を表示し、ソース定義の取得失敗を配布メタデータで隠さない。"
    status: failed
    reason: "WR-01を独立再現。setuptools由来のwordfreq.egg-infoを通常wheel所有者と誤分類し、TOML=01.02.003からwordfreq 1.2.3を終了0で表示する。同じビルド済みソースの隔離コピーでTOMLを構文不正にしても1.2.3/空stderr/終了0となる。01-T2、01-T3、05-T2に反する。"
    artifacts:
      - path: wordfreq/versioning.py
        issue: "24-30行のlocate一致だけの分類がegg-infoにも成立し、35-70行で配布版を返すため94-96行のソース取得に到達しない。"
      - path: tests/test_version_distribution.py
        issue: "44-46行はbackend実行前だけsourceを検証し、161-166行はbuild後のwheel導入先だけを検証する。build後の同一sourceの回帰確認がない。"
    missing:
      - "ソースビルド生成物と通常wheel所有候補を区別し、ソースの未正規化TOML版および取得失敗契約を維持する分類。"
      - "同一ソースのビルド後も01.02.003を表示し、同定義のwheelは1.2.3を表示する回帰試験。"
      - "ビルド済みソースのTOML欠落・不正・dynamic等をegg-infoで隠さない回帰試験。真のwheelの所有破損時fail-closedは維持する。"
---

# Phase 04: wordfreq --version 検証報告

**Phase Goal:** wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定

**Status:** gaps_found / **Score:** 14/17 / **Re-verification:** No — 初回。既存VERIFICATIONなし、overrideなし。

## 判定根拠と範囲

全5 PLAN/SUMMARY、REQUIREMENTS、承認済みOpenSpec、統合PRD、現物6ファイル、VALIDATION、SECURITY、REVIEW/DISPOSITIONを読んだ。SUMMARYの完了宣言は証拠にせず、実行・データフローで照合した。

公式CLIを `G = node /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/gsd-tools.cjs` と表記する。`G query roadmap.get-phase 04 --raw` は当phaseの完全節を返した。構造確認のため同じqueryをrawなしでも実行し、`found=true, mode=null, success_criteria=[]` を確認。ROADMAPの独立SCは空なので、PLANの17 truthを採用した。ソース単独とsource/wheel比較、ソースと導入版の正常系は追加拘束が異なるため一方へ縮退しない。要件の範囲は削減していない。

`HERMES.md`、`.hermes/HERMES.md`、`.hermes/skills`、`.agents/skills` は不在。`query agent-skills gsd-verifier --skills-only` は成功・空。関連skillの読込は工程scope guardに拒否されたため、許可設定を変更せずinstalled verifier全文と必須referencesに従った。inline scriptとprofile scratchへのツール書込みも拒否されたため、許可済みignored `.gsd/tdd-evidence/verify04_probe.py` を使用した。

## Goal Achievement

### Observable Truths

| ID | Truth（PLAN出典） | Status | Evidence |
|---|---|---|---|
| 01-T1 | 入力なしのpython3 -m wordfreq --versionはstdout `b'wordfreq 0.1.0\n'`、stderr空、終了0 | ✓ VERIFIED | 独立bytes probeの三値一致。`test_version_source_tracer` は全suiteでも合格。 |
| 01-T2 | 隔離ソースは実行モジュールに結び付いた静的TOML版を未正規化のまま表示し、別cwdや同名別配布の版を使わない | ✗ FAILED (BLOCKER) | ビルド済みソースの実TOML=01.02.003に対しstdout `b'wordfreq 1.2.3\n'`。WR-01独立再現。 |
| 01-T3 | ソース定義または所有分類の取得失敗はstdout空、stderr診断1行、終了1 | ✗ FAILED (BLOCKER) | ビルド済みソースをTMPDIRへ複製しTOMLを`[project`に変更したprobeでもstdout `b'wordfreq 1.2.3\n'` / stderr `b''` / 終了0。 |
| 02-T1 | 最初の単独--前の完全一致--versionは、長短help・通常/不正/欠落/未知引数・過剰位置引数より順序によらず優先し、版1行だけを出す | ✓ VERIFIED | `test_version_precedes_all_other_arguments`、`test_version_bypasses_parser_input_and_pipeline`、FIFO両順序が合格。main:87がparse:103より先。 |
| 02-T2 | --versionなしの--help/-hは入力なしで従来案内と版表示して終了する用途をstdoutに出し、stderr空・終了0 | ✓ VERIFIED | probeの--helpと全suiteの長短help。静的epilog:77。 |
| 02-T3 | -- --versionは同名入力ファイルを集計し、版の省略形/値付き/短縮形の単独指定は引数エラー・終了2 | ✓ VERIFIED | `test_version_after_first_terminator_is_filename`、`test_version_nonexact_is_usage_error`合格。 |
| 02-T4 | --to/--foを含む旧一意省略形と既存集計/エラー動作が維持される | ✓ VERIFIED | 旧省略形全組合せの独立期待JSONと完全形比較、既存CLI/各段の試験が合格。 |
| 03-T1 | 版書込みまたはflush失敗は終了1、パイプ切断ならstderr空、他の失敗なら書込み可能stderrへ診断1行 | ✓ VERIFIED | `test_binary_write_and_flush_failures`、`test_stdout_wrapper_flush_failure_is_not_success`、closed/bufferless等を独立実行し合格。 |
| 03-T2 | 実processの閉じたpipeでも終了時追加診断・traceback・終了status上書きが起こらない | ✓ VERIFIED | `test_pipe_shutdown_real_cli`両mode、`test_pipe_shutdown_flush_failure_with_real_descriptor`合格。負対照は意図通り120と追加診断を観測。 |
| 03-T3 | CRLF変換TextIOWrapperを実CLI出力helperへ渡してもstdout bytesはLFのみ | ✓ VERIFIED | `test_newline_real_version_bypasses_crlf_translation`のhelper/main両方合格。正の対照はCRLF。POSIX上のstream再現でありnative Windows実測ではない。 |
| 04-T1 | 必要な既存setuptoolsのSUS判定と公式取得元を人が導入前に確認できる | ✓ VERIFIED | VALIDATION:79-97にPyPI/PyPA/guide、SUS unknown-downloadsと範囲。保存済み質問・原応答を直接照合。 |
| 04-T2 | 人の明示承認がない実行はbackend解決/導入より前に停止する | ✓ VERIFIED | 今回の計画実行のcheckpoint契約として確認。04-04-02のblocking-human、05のprecondition、導入前監査→承認→wheel試験のgit記録順、原応答照合probeが合格。任意にpytestを直実行する際の汎用承認制御が実装されたという意味ではない。 |
| 04-T3 | 承認記録と機能試験合格は別々に記録される | ✓ VERIFIED | VALIDATION/04-SUMMARYは承認時wheel pending、05-SUMMARYは実wheel結果を別記。現試験の成功とも区別。 |
| 05-T1 | TOMLを含まない実通常wheel導入から所有メタデータ版のwordfreq 0.1.0 LFのみ、stderr空・終了0 | ✓ VERIFIED | 全suite内の`test_wheel_version`が実build/install、ZIP/TOML不在、実init/files/locateとbytes三値を検証し合格。 |
| 05-T2 | ソース未正規化版はそのまま、同定義のwheelはbackend正規化METADATA版を表示 | ✗ FAILED (BLOCKER) | wheel側1.2.3は合格するが、同一定義のbuild後ソースも1.2.3となり前半違反。`test_wheel_normalization`の合格だけではこのtruth全体を証明しない。 |
| 05-T3 | 別cwd/同名別配布でも実行対象所有者の版だけを使い、所有/版破損は診断1行・終了1 | ✓ VERIFIED | 通常wheel対象として、`test_wheel_ignores_different_same_name_distribution`、実導入METADATA/RECORD破損・複数所有者群合格。ソース分類失敗は01-T2/T3へ別計上。 |
| 05-T4 | 全追加要求試験と既存試験がすべて合格し、版なし集計と長短helpを維持 | ✓ VERIFIED | 当検証で全325件を一度実行し325 passed in 11.18s。これは存在する試験の合格を示すが、未収載のbuild後ソース契約まで合格したことにはしない。 |

**Score: 14/17 truths verified、FAILED 3、PRESENT_BEHAVIOR_UNVERIFIED 0。** 同根の失敗はgap 1件に集約する。未分類flagとprohibitionはtruthの成功数に混ぜず、後述の人間判断事項として保持する。

### Required Artifacts — 三段階

`G query verify.artifacts <各04-01〜05-PLAN.md>` を全件実行。exitは順に0/0/0/0/0、結果は4/4、2/2、2/2、1/1、2/2。機械的存在・内容判定に加え、以下を手で確認した。

| Artifact | L1存在 | L2実質 | L3接続 | 最終評価 |
|---|---|---|---|---|
| wordfreq/__main__.py | あり | 先行走査、全bytes write/flush、診断、shutdown制御 | module entry→main→resolver/emit、通常段も接続 | ✓ VERIFIED（出力・配線） |
| wordfreq/versioning.py | あり | TOML静的検査、候補列挙、所有一覧/版/重複照合 | main:11/89から呼出、実TOML/metadataへ到達 | 実装・配線あり、**分類の機能不適合**。stub/孤立ではない |
| tests/test_cli.py | あり | bytes subprocess、入力禁止spy/FIFO、help、既存回帰 | pytest収集と実CLI呼出 | ✓ VERIFIED（build後ソースの不足は別gap） |
| tests/test_versioning.py | あり | ソース隔離・障害注入・所有fake | pytest収集、実resolver/実CLI | ✓ VERIFIED（fakeをwheel成功証拠にしていない） |
| tests/test_version_output.py | あり | stream障害、実fd/pipe、改行対照 | main/helper、実子process終了へ接続 | ✓ VERIFIED |
| tests/test_version_distribution.py | あり | 実wheel生成・ローカル導入・ZIP oracle・破損 | uv→setuptools→site→隔離CLI | 実質・配線あり、build後source assert欠落 |
| 04-VALIDATION.md | あり | 導入前根拠、原承認、manual-only判断 | 04/05の前提・保存済み応答と照合 | ✓ VERIFIED（文書と信頼gateの証拠。機能合格の代用ではない） |

### Key Link Verification

`G query verify.key-links <各PLAN>` のexitは1/1/1/0/1。JSONは順に2/3、0/2、0/2、1/1、2/3。negative JSONを無視せず全経路を手動照合した。`Target not referenced in source` はPythonの相対import、runpyによる間接呼出をパス文字列で検出できないものだった。未接続と即断していない。

| PLAN | From → To / Via | 手動判定・証拠 |
|---|---|---|
| 01/02/03 | main→versioning / resolve_version, VersionError | WIRED。main:11で相対import、87-101で呼出・エラー変換。 |
| 01 | versioning→pyproject.toml | WIRED。94-96→73-84、実モジュールに固定したroot、rb/tomllib.load、project.version。分類ミスでこの経路が迂回されるケースがgap。 |
| 01/05 | versioning→wordfreq/__init__.py | WIRED。94で実行パス、27-30でlocate、45-48でfiles一覧実パス照合。 |
| 02 | test_cli→main | WIRED。22-26の`-m wordfreq`、143以降のcli.mainと禁止spy。 |
| 03 | test_version_output→main/helper/cleanup | WIRED。11、61-68、228-311、326-344。実fdと終了後三値も観測。 |
| 04 | 04-04-PLAN→04-05-PLAN | WIRED。blocking-human原応答と05 precondition照合。保存済み承認あり、再承認は実施しない。 |
| 05 | test_version_distribution→pyproject.toml→実build | WIRED。37-66でコピーした定義をuv buildへ、ZIP METADATA oracleとno-index/no-depsローカルwheel導入。 |
| 05 | test_version_distribution→resolver | WIRED。74-95の-I -S/runpy→製品main→resolve_version。直接importでなくても実経路へ到達する。 |

### Data-Flow Trace — Level 4

| 出力値 | 実際のsource→変換→sink | 判定 |
|---|---|---|
| 通常ソース版 | 固定rootのpyproject.toml→tomllib.load→project.version検査→resolve_version→main version→UTF-8 memoryview→stdout.buffer.write→stdout.flush→exit0 | FLOWING。0.1.0をproductionに固定していない。 |
| 通常wheel版 | metadata.distributions→locate一致→files所有照合→metadata Version→検査→同じbytes出力/終了 | FLOWING。実wheel試験で実データを検証。 |
| build後ソース版 | source隣接egg-info→locate一致/SOURCES.txt所有→PKG-INFO Version=1.2.3→stdout | **誤ったsource選択（FAILED）**。実TOML=01.02.003が読まれず、構文不正も隠れる。static/mock問題ではない。 |
| help説明 | build_parserの静的epilog→argparse stdout→exit0 | 許可された静的説明。版の動的取得は実施しない。 |
| 失敗終了 | VersionError→固定取得診断/1、出力例外→quiet cleanup→EPIPE無診断または固定出力診断/1 | 名前付き障害/実pipe試験が合格。source誤分類時は取得失敗自体を検出しない。 |

## Behavioral Spot-Checks

以下の`P`は `PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest`、`S`は `-q -p no:cacheprovider`。各spotcheckは10秒未満で終了した。全suiteは独立した一度だけの回帰gateとして実行した。

| 対象 | 実コマンド | 実結果 | 判定 |
|---|---|---|---|
| 既定版・help・混在優先・build後source反証 | `PYTHONDONTWRITEBYTECODE=1 python3 .gsd/tdd-evidence/verify04_probe.py` | 既定版/静的help/`--top abc --help --version`は空stderr/0。build後sourceは1.2.3、期待01.02.003と不一致。構文不正TOMLの隔離コピーでも1.2.3/空stderr/0 | **FAIL**。probe process自身はexit0で全観測を印字する方式。成功表示を契約合格と読み替えない |
| 入力/parser/集計順序、FIFO、非版取得遅延、所有分類順序 | `P tests/test_cli.py::test_version_bypasses_parser_input_and_pipeline tests/test_cli.py::test_version_fifo_never_waits_for_writer tests/test_cli.py::test_help_and_normal_pipeline_do_not_acquire_version tests/test_versioning.py::test_owner_classification_precedes_source S` | 45 passed in 0.19s / exit0 | PASS |
| write/flush/shutdown/CRLF、名前付き実pipe不変条件 | `P tests/test_version_output.py S` | 40 passed in 0.37s / exit0。`test_pipe_shutdown_real_cli`、`test_pipe_shutdown_flush_failure_with_real_descriptor`とCRLF正負対照を含む | PASS |
| 試験収集のみ | `P tests --collect-only S` | 325 tests collected in 0.09s / exit0 | 存在確認。body実行の代用にはしない |
| 全要求関連群と既存回帰（全suiteは一度のみ） | `P tests S` | **325 passed in 11.18s / exit0** | 既存試験はPASS。ただしgoal全体はFAIL |

### WR-01の独立再現

対象source:
`/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch/pytest-of-Yuki/pytest-45/normalized-wheel0/source`

read_fileで実TOML:7=`01.02.003`、PKG-INFO:3=`1.2.3`、SOURCES.txt:2=`wordfreq/__init__.py`を確認。同sourceのmain/versioningが現worktreeの両ファイルとbytes同一であることをprobeで確認した。そこで実 `PYTHONDONTWRITEBYTECODE=1 python3 -m wordfreq --version` を実行して1.2.3/終了0を観測し、別のbytes subprocess観測でstdout=`b'wordfreq 1.2.3\n'`、stderr=`b''`、終了0を確定した。

さらにTMPDIR内のTemporaryDirectoryへsourceを複製し、コピーのTOMLだけを構文不正にした。結果も1.2.3/空stderr/0。元source・worktree・仕様は変更していない。コピーは終了時削除した。

承認済みOpenSpec:35は「ソース実行の表示版は…文字列と一致」「導入…正規化で変えてはならない」、54-57は未正規化文字列維持、71/79-81はソース定義の解析不能時の失敗を要求する。AD-102のlocate先行方式を実装済みでも、この上位の公開契約違反を免除しない。レビューのWarningラベルに依存せず、実際の失敗としてBLOCKERに分類した。

### Probe Execution

scriptsディレクトリなし。全PLANに`probe-*.sh`の明示宣言なし、MISSING_PROBEなし。SUMMARYで実行証拠として宣言された読取り専用probeも内容を読んで実行した。

| Probe | 実コマンド | 結果 |
|---|---|---|
| 承認記録照合 | `node .gsd/plan-evidence/04-04/verify.cjs` | exit0、root/branch、原質問・原応答、SUS/範囲、文書限定監査ancestor、製品非変更、SUMMARY整合のPASSを出力。後続の現在HEADまでのcommit/token集計は承認安全性や機能合格の証拠に使わない。 |
| 計画の文書衛生verify | `git diff --check -- .planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VALIDATION.md` | exit0、無出力。人の判断や機能合格は証明しない。 |

## Requirements Coverage

| Requirement | Source Plan | 正式要求 | Status | 根拠 |
|---|---|---|---|---|
| REQ-01 | 01/02/03/04/05 | REQUIREMENTS参照先FR-101、PRD RULE-101/102、SM-101 | **BLOCKED** | 版表示/優先/失敗/実wheelの多くは合格するが、sourceのTOML一致と取得失敗がbuild後に破れる。 |
| REQ-02 | 02/05 | FR-102、版表示のhelp案内、SM-102 | 機能SATISFIED／分類判断NEEDS HUMAN | 長短help/既存案内と回帰は合格。E-04-02と保証範囲prohibitionの人間判断は未完了。 |

REQUIREMENTSのPhase04割当はREQ-01/REQ-02だけで両方PLANに存在。追加のORPHANED IDなし。checkboxは変更しない。E-04-01/02はunclassified/unresolved/insufficient_specとして保持し、通常機能試験をbackstopや分類解決証拠に転用しない。

### Decision Coverage

`query config-get workflow.context_coverage_gate` はfalse。設定に従いwarning-only decision-coverage queryはSKIPPED。独自のhonored件数は創作しない。機能の設計整合は上記データフロー/公開仕様照合で別途評価した。

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
|---|---|---|---|---|---|---|
| tests/test_cli.py | 01/02 | 175 | 0 | なし | bytes/診断/終了値、実CLI、禁止spy、FIFO | 正常/境界/回帰の証拠あり |
| tests/test_versioning.py | 01 | 64 | 0 | なし | 不正定義例外・原因、隔離source bytes、呼出順 | 既存群は有効、egg-info状態の不足 |
| tests/test_version_output.py | 01 | 40 | 0 | なし | write/flush状態、実pipe終了、正負対照 | cleanup/orderingを実挙動で検証 |
| tests/test_version_distribution.py | 01/02 | 24 | 0 | なし | 実wheel ZIP由来Version oracle、所有、bytes三値 | **source/wheel比較のsource側がbuild前だけ** |

固定期待値や試験入力、wheel ZIPから読んだ独立oracleを製品出力から生成していない。試験のファイル書込みはtmp入力/敵対fixture構築でありcircularではない。値・behavior水準のassertは存在するが、`test_wheel_normalization`の成功はbuild後sourceを保証しない。0件/skip/xfailでのgreenなし。内訳は全325のうちphase関連4ファイルの収集と整合する。

## Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---|---|---|---|
| wordfreq/versioning.py | 24-30,35-70,94-96 | 通常wheelとsource egg-infoを同じ所有分類へ入れる | BLOCKER | 実TOML未正規化版と取得失敗を迂回。gapと同根で二重件数計上しない。 |
| tests/test_version_distribution.py | 44-46,161-166 | source検証をbackend実行前に限定 | WARNING（上記gapの欠落試験） | 通常ビルドの生成物でsource状態が変わる経路が未検出。 |

変更6ファイルのTBD/FIXME/XXX（同一行issue参照なしのdebt）、TODO/HACK/PLACEHOLDER、skip/xfailを検索し該当なし。productionの空dict owners、候補配列は実列挙で埋まる内部状態で、user出力stubではない。except後のpassはbest-effort cleanupで、実障害試験と接続している。判断不能なuneaseだけのcoincidental-reliance項目は追加しない。観測済みの失敗はadvisoryへ降格しない。

## Human Verification Required — 未解決flagを保持

保存済み人の回答 **「Skip — mark manual-only」** は自動検証を見送る指定であり、合格・受容・overrideではない。以下4件は未検証のまま。statusがgaps_foundなのでfrontmatterのhuman_verificationキーは出さず、本節に残す。runtimeのPRESENT_BEHAVIOR_UNVERIFIEDは0で、これらは分類/禁止事項の判断不足である。

1. **E-04-01 / REQ-01** — UNCERTAIN (WARNING), reason=insufficient_spec。
   - Test: 既存要求とOpenSpecの対応を人が照合し、分類根拠を確認する。
   - Expected: unclassified/unresolvedの分類判断と根拠を人が明示する。モデルは自動解決しない。
   - Why human: phase SPECのEdge Coverage分類根拠がなく、機能試験のgreenでは補えない。
2. **E-04-02 / REQ-02** — UNCERTAIN (WARNING), reason=insufficient_spec。
   - Test: help要求と承認済み範囲を人が照合する。
   - Expected: 分類根拠を人が明示する。現時点はunclassified/unresolvedを維持。
   - Why human: 同上。新しいbackstop descriptorを創作しない。
3. **02のdescriptor-less prohibition** — UNCERTAIN (WARNING), unverified-prohibition。
   - Statement: MUST NOT turn version help into new Python/OS support guarantees or public distribution promises.
   - Test: helpと記録が新OS/Python対応・公開配布保証へ拡張されていないことを人がレビュー。
   - Expected: 保証範囲を広げていないとの明示判断、または懸念点。未回答の間はflagged-unverified。
   - Why human: status=unresolved、verification/check descriptorなし。LLMがhelpを読めたことを人間承認に置換しない。
4. **03のdescriptor-less prohibition** — UNCERTAIN (WARNING), unverified-prohibition。
   - Statement: MUST NOT present POSIX execution or CRLF stream simulation as native Windows measurement.
   - Test: SUMMARYのPOSIX上のstream再現という限定と実試験を人が照合。
   - Expected: 証拠種別の明示判断。native Windows実測と認定しない。
   - Why human: 同じくdescriptorなし・未解決で、人の証拠判断が必要。

全PLANのauto-taskの`<verify><human-check>`を走査し、該当は0。唯一のhuman-checkは04-04-02 checkpointで、その本文は「人による導入前正当性の明示承認が必要。これは機能の目視確認ではなくpackage-legitimacy信頼gate。」。`<expected>`子要素はないため創作しない。原応答「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」を直接読取り済みで、この既存承認を新しい未完了human項目にはしない。SUS unknown-downloadsの安全性認定に昇格させない。

人間への確認選択肢は、上記4件それぞれについて **根拠付きで判断を明示する／manual-onlyの未検証を維持する**。検証器はどちらも選ばず、回答を代行しない。コードの契約違反はこの判断とは別に修正が必要。

## Gates / Gaps Summary

- **実契約違反1件、truth失敗3件**。同根のegg-info誤分類を独立確認し、source版一致・source失敗診断を満たさない。全325試験greenと5/5 task完了はgoal達成の十分条件ではない。
- `query roadmap.analyze --raw` はphase 4だけ、next_phase=null。後続phaseにこの修正を約束した根拠はなくdeferしない。
- 判定順序は「FAILEDあり→gaps_found」を最優先。4 human flagだけならhuman_neededだが、今回それで観測済み失敗を弱めない。overrideは存在せず適用0。
- SECURITYはL1、計画registerあり、threats_open=0という既存記録。今回のsource表示不具合を、未実施のL2/L3監査や新しいsecurity受容として扱わない。
- CLI-only、frontend/UI-SPECなし。verify:post UIは非適用skip。視覚採点・captureを実施済みとしない。
- 提供されたexecute:post code-review、空gate hooks/TDD_MODE=false、section_manifestのexcluded=partial-wave,gap-closure-artifacts,regression-gateは非適用。検証のためにそれらを新設しない。
- source・承認済み要求/仕様/設計は変更せず、report以外の永続成果物は作成しない。補助probeだけignored領域に置いた。commit/push/PR/merge、board、phase.complete/transition、次phase/次stageを実行していない。

_Verifier: gsd-verifier / goal-backward / 2026-12-02T06:19:51Z_
