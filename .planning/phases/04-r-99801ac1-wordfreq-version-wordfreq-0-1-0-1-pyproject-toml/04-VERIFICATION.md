---
phase: 04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml
verified: 2026-12-02T08:31:37Z
status: human_needed
score: 26/26 must-haves verified
covered_files: [".gsd/plan-evidence/04-04/verify.cjs", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-01-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-01-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-02-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-02-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-03-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-03-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-04-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-04-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-05-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-05-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-06-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-06-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-07-PLAN.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-07-SUMMARY.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-AD-102-ADDENDUM.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-CONTEXT.md", ".planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VALIDATION.md", "pyproject.toml", "tests/test_cli.py", "tests/test_version_distribution.py", "tests/test_version_output.py", "tests/test_versioning.py", "wordfreq/__main__.py", "wordfreq/versioning.py"]
covered_digest: "v4:sha256:e67a1b603582f10f21d6d16ff3cdbeaa7e391bfeb6edba1e5ea10eb1a3522ce4"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: gaps_found
  previous_score: 14/17
  previous_verified: 2026-12-02T06:19:51Z
  gaps_closed:
    - "WR-01: source直下の実wordfreq.egg-infoだけを限定除外し、build後もTOML未正規化版を返す。01-T2/05-T2を独立実buildと公開CLIで確認。"
    - "WR-01: build済みsourceの不正定義32ケースと到達付きPermissionErrorで、stdout空・固定診断1行・終了1を確認。01-T3を修復。"
    - "WR-01: 正常TOMLと実source egg-info共存時にも、実wheel全15破損のfail-closedを維持。"
  gaps_remaining: []
  regressions: []
human_verification:
  - test: "E-04-01 / REQ-01の分類根拠を人が確認する。"
    expected: "category=unclassified、status=unresolved、verification/resolution/reason=nullを、人の明示判断まで保持する。"
    why_human: "insufficient_spec。通常の機能試験は分類の受容・backstop証拠の代用にならない。"
  - test: "E-04-02 / REQ-02のhelp要求と承認済み範囲を人が照合する。"
    expected: "category=unclassified、status=unresolved、verification/resolution/reason=nullを、人の明示判断まで保持する。"
    why_human: "insufficient_spec。分類descriptorを創作せず、単体試験で未分類を解決しない。"
  - test: "helpを未承認Python/OS対応・公開配布保証へ広げていないことを人がレビューする。"
    expected: "descriptor-less prohibitionは明示判断までunresolved / flagged-unverifiedのまま。"
    why_human: "unverified-prohibition。verification/check descriptorなし。モデル判断は非権威的で受容ではない。"
  - test: "POSIX上のCRLF stream再現という証拠種別とSUMMARY記録を人が照合する。"
    expected: "native Windows実測と認定せず、禁止事項の受容は人が明示する。"
    why_human: "unverified-prohibition。descriptorなしの証拠判断は自動試験合格では解決できない。"
---

# フェーズ04：wordfreq --version 再検証報告

**目標:** wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定

**判定:** human_needed。旧WR-01は閉鎖、実装上の未解決blockerなし。元の17 truthは17/17、追加04-06/07の9 truthも照合し合計26/26。これは4件の人間判断の受容を意味しない。

**再検証:** あり。前回2026-12-02T06:19:51Zのgaps_found / 14/17を履歴として保持する。旧失敗01-T2、01-T3、05-T2は存在・実質・接続・データフローの全4段階を再検証。旧合格はsanity回帰、新規truthも現物で検証した。overrideなし。

## 検証範囲と根拠

最初に全7 PLAN、全7 SUMMARY、REQUIREMENTSをread_fileで読んだ。installed gsd-verifier全文、必須verification-overrides/gates/verifier-phase-gates/verifier-evidence-gate、関連参照、既存報告、CONTEXT、AD-102追補、VALIDATION、正式OpenSpec/PRD、製品・関連試験を実読取りした。SUMMARYの件数・完了宣言および親の389/152件結果は自己証拠に使っていない。

以下の `G` は `node /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/gsd-tools.cjs`。`G query roadmap.get-phase 04` はfound=true、mode=null、success_criteria=[]、全目標を返した。独立SCがないため元17 truthを減らさず保持し、追加9 truthを加えた。承認済みCONTEXT D-07とAD-102追補の限定分類が旧分類記述に優先する。

HERMES.md/AGENTS.mdの探索は0件、project .hermes/skillsと.agents/skillsは不在。`G query agent-skills gsd-verifier --skills-only`は成功・空。関連skill_viewは工程scope guardに拒否されたため迂回せずinstalled role/referencesで遂行した。

## Observable Truths — 観測可能な真実

各行のVERIFIEDは機能または明記された工程記録についての判定であり、人間flagの解決とは別である。テスト名は今回の独立full実行に含まれる。ordering/cleanupはさらに名前付き対象を独立実行した。

| ID | Truth（元の17件を保持） | 状態 | 現物・実行証拠 |
|---|---|---|---|
| 01-T1 | 入力なしのpython3 -m wordfreq --versionはstdout `b'wordfreq 0.1.0\n'`、stderr空、終了0 | VERIFIED | `test_version_source_tracer`のbytes三値assert、実CLI直接実行も0.1.0/終了0。main:85-101。 |
| 01-T2 | 隔離ソースは実行モジュールに結び付いた静的TOML版を未正規化のまま表示し、別cwdや同名別配布の版を使わない | VERIFIED | versioning:21-46,87-110。`test_built_source_version_tracer`独立実buildで前後01.02.003、wheel1.2.3。`test_source_ignores_foreign_cwd_and_same_name_distribution`も合格。旧FAIL閉鎖。 |
| 01-T3 | ソース定義または所有分類の取得失敗はstdout空、stderr診断1行、終了1 | VERIFIED | `test_built_source_invalid_definition`全32ケース、`test_built_source_unreadable_definition`到達marker付き実子process、所有例外unit。旧FAIL閉鎖。 |
| 02-T1 | 最初の単独--前の完全一致--versionは、長短help・通常/不正/欠落/未知引数・過剰位置引数より順序によらず優先し、版1行だけを出す | VERIFIED | `_has_version`:14-20、main:87はparser:102より先。`test_version_precedes_all_other_arguments`、名前付き禁止spyと実FIFOが合格。 |
| 02-T2 | --versionなしの--help/-hは入力なしで従来案内と版表示して終了する用途をstdoutに出し、stderr空・終了0 | VERIFIED | main:73-82の静的epilog。`test_help_documents_version_and_existing_options`長短と`test_installed_help`が合格。直接--helpにも用途あり。 |
| 02-T3 | -- --versionは同名入力ファイルを集計し、版の省略形/値付き/短縮形の単独指定は引数エラー・終了2 | VERIFIED | `test_version_after_first_terminator_is_filename`、`test_version_nonexact_is_usage_error`。版actionをargparseへ登録していない。 |
| 02-T4 | --to/--foを含む旧一意省略形と既存集計/エラー動作が維持される | VERIFIED | `test_old_unique_abbreviations_match_complete_options`全組合せ、通常text/JSON/エラー回帰が合格。 |
| 03-T1 | 版書込みまたはflush失敗は終了1、パイプ切断ならstderr空、他の失敗なら書込み可能stderrへ診断1行 | VERIFIED | main:23-33,93-100。`test_binary_write_and_flush_failures`、`test_stdout_wrapper_flush_failure_is_not_success`、短いwrite/無進捗/closed群が合格。 |
| 03-T2 | 実processの閉じたpipeでも終了時追加診断・traceback・終了status上書きが起こらない | VERIFIED | `test_pipe_shutdown_real_cli`両modeと`test_pipe_shutdown_flush_failure_with_real_descriptor`を独立実行。終了1/空stderr。main:36-54の参照破棄まで実証。 |
| 03-T3 | CRLF変換TextIOWrapperを実CLI出力helperへ渡してもstdout bytesはLFのみ | VERIFIED | `test_newline_text_wrapper_positive_control`はCRLF、`test_newline_real_version_bypasses_crlf_translation`helper/mainはLF。名前付き独立実行。POSIX上の再現でnative Windows測定ではない。 |
| 04-T1 | 必要な既存setuptoolsのSUS判定と公式取得元を人が導入前に確認できる | VERIFIED | VALIDATION:79-97、04-04-SUMMARY:66-74の公式PyPI/PyPA/guide、SUS unknown-downloads、逐語承認。安全性認定はしていない。 |
| 04-T2 | 人の明示承認がない実行はbackend解決/導入より前に停止する | VERIFIED | 04-04-02 blocking-human、04-05/06/07のprecondition、保存済み逐語承認と追補:36を今回build前に照合。この計画実行のgateとして確認し、pytest自体に汎用承認制御があるとは主張しない。 |
| 04-T3 | 承認記録と機能試験合格は別々に記録される | VERIFIED | VALIDATION:89-97の承認時wheel pendingと146以降の実測を分離。今回の機能試験も承認とは別に記録。 |
| 05-T1 | TOMLを含まない実通常wheel導入から所有メタデータ版のwordfreq 0.1.0 LFのみ、stderr空・終了0 | VERIFIED | `test_wheel_version`がZIPとsiteのTOML不在、実init/files/locate、版三値を検証。今回の全suiteで実build/installして合格。 |
| 05-T2 | ソース未正規化版はそのまま、同定義のwheelはbackend正規化METADATA版を表示 | VERIFIED | `test_wheel_normalization`はbuild前だけでなく後もassert（distribution:165-172）。独立tracerもsource前後01.02.003/wheel1.2.3。旧FAIL閉鎖。 |
| 05-T3 | 別cwd/同名別配布でも実行対象所有者の版だけを使い、所有/版破損は診断1行・終了1 | VERIFIED | `test_wheel_ignores_different_same_name_distribution`前後、`test_wheel_ownership_failures`15種と混在15種が合格。正常TOMLからfallbackしない。 |
| 05-T4 | 全追加要求試験と既存試験がすべて合格し、版なし集計と長短helpを維持 | VERIFIED | 独立fullを一度だけ実行、389 passed in 19.47s、exit0、skip/xfailなし。 |

### Gap追加truth — 04-06/07

| ID | Truth | 状態 | 証拠 |
|---|---|---|---|
| 06-T1 | 同一sourceの01.02.003は実build前後とも未正規化で表示され、そのwheelだけが1.2.3を表示する | VERIFIED | 独立`test_built_source_version_tracer`、1 passed in 1.49s、source_before/source_afterを別assert。実egg-infoとZIP oracleも確認。 |
| 06-T2 | build後source定義の欠落・不正・dynamic・空・型・name・読取失敗はegg-infoに隠されず診断1行/終了1 | VERIFIED | 全suiteのinvalid32＋unreadable1。unreadableはさらに独立再実行し到達markerを確認。 |
| 06-T3 | 真のwheelの列挙/照合・一覧・所有・版・複数所有者の失敗は正常TOML隣接でもfail-closed | VERIFIED | versioning全75ケースの例外/cause/所有分類と、実wheel15破損。通常候補ありなら_source_versionに戻らない実装。 |
| 06-T4 | 既存setuptoolsの隔離build/install限定承認範囲だけで実wheel試験、新package/用途なら導入前停止 | VERIFIED | 保存済み承認と追補:36を照合。fixture:49-64は承認済みbackendと正確なローカルwheelだけ。新package/用途拡大なし。 |
| 07-T1 | 正常TOMLとソース隣接egg-info共存時も実wheel所有/版破損はstdout空・取得失敗1行・終了1 | VERIFIED | 混在15種×自然/egg先頭/末尾を全suiteで実実行。record-missingは名前付き再実行でも合格。 |
| 07-T2 | source build前後01.02.003とwheel1.2.3の区別を含む全追加/既存試験合格 | VERIFIED | 独立full389件と独立tracer。親の実測値は流用していない。 |
| 07-T3 | help、argv優先、入力非取得、旧省略形、出力失敗、実pipe、LFの公開契約が回帰しない | VERIFIED | fullと名前付き52件のordering/cleanup/改行再実行が合格。 |
| 07-T4 | 実wheel検証は既存setuptools限定承認scope内、新packageは導入前停止 | VERIFIED | 06-T4と同じ承認契約、buildは隔離copy、installはno-index/no-deps/target。永続環境導入なし。 |
| 07-T5 | Windows証拠はPOSIX上のCRLF再現と正確に記録し、4 manual-only/unclassified flagを未解決で保持 | VERIFIED | VALIDATION:168-176と本報告。記録状態を検証したのであり、禁止事項の人間受容をVERIFIEDにしたのではない。 |

**機能・記録truth: 26/26。FAILED 0、PRESENT_BEHAVIOR_UNVERIFIED 0。別枠の人間flag: UNCERTAIN (WARNING) 4件。**

## Required Artifacts — 必須成果物

`G query verify.artifacts <各PLAN>`を7件すべて実行。01〜07の結果は4/4、2/2、2/2、1/1、2/2、3/3、2/2、各exit0。これは機械判定だけであり、下表のL2〜L4と実挙動を追加確認した。66=N/A、69=未評価として扱う規則を適用したが、今回はどちらもない。

| 成果物 | 存在・実質 | 接続・データフロー | 状態 |
|---|---|---|---|
| wordfreq/__main__.py | 実argv走査、bytes全write/flush、固定診断、shutdown処理 | module entry→main→resolver→stdout、通常集計と分岐 | VERIFIED |
| wordfreq/versioning.py | 限定egg-info分類、静的TOML、全所有候補検証 | main:11/89から使用、実TOML/Distributionへ到達 | VERIFIED、旧分類欠陥解消 |
| tests/test_cli.py | bytes subprocess、spy、FIFO、help/既存回帰 | pytest収集→実CLI、main禁止spy | VERIFIED |
| tests/test_versioning.py | ソース/所有例外、限定所在/実directory/symlink/provider境界 | 実resolver/隔離CLIへ接続 | VERIFIED。fakeをwheel成功証拠にしない |
| tests/test_version_output.py | stream障害、実pipe、CRLF正対照 | main/helperと子process終了まで接続 | VERIFIED |
| tests/test_version_distribution.py | 実wheel生成/導入、前後source、異常/混在 | uv→setuptools→実site→-I -S/runpy→main | VERIFIED。旧build後assert欠落は解消 |
| 04-VALIDATION.md | 監査/逐語承認/追加実測/manual-onlyの実質記録 | 04〜07の事前契約と追補へ接続 | VERIFIED、nyquist_compliant=falseを維持 |

## Key Links — 重要接続

公式 `G query verify.key-links <各PLAN>` の01〜07は順に2/3、0/2、0/2、1/1、2/3、3/3、0/3、exit=1/1/1/0/1/0/1。negative JSONをgreenと読み替えない。未検出項目はすべて`Target not referenced in source`であり、Python相対import/`-m`/runpy経由をパス文字列heuristicで検出できないもの。各項目を次の実接続と名前付き実行で手動検証した。

| PLAN | From → To / via | 実証・判定 |
|---|---|---|
| 01/02/03 | main→versioning | main:11の相対import、87-101でresolve_version/VersionErrorを使用。WIRED。 |
| 01/06 | versioning→pyproject.toml | resolve_version:108-110→_source_version:87-98、root固定rb/tomllib。実build後sourceにも到達。WIRED。 |
| 01/05/06 | versioning→wordfreq/__init__.py | :108の実init、:34-40のlocate、:50-62のfiles所有一致。WIRED。 |
| 02/07 | test_cli→main | :22-26の-m公開CLI、:141-170のmain/禁止spy、pytest実行。WIRED。 |
| 03/07 | test_version_output→main/helper/cleanup | :11のimport、:61-68、:228-312の実pipe終了、:326-346の実helper/main。WIRED。 |
| 04 | 04-04-PLAN→04-05-PLAN | blocking-humanと05前提、保存済み承認。追補は同一scope再利用を明記。WIRED。 |
| 05 | test_version_distribution→pyproject.toml/build | :39-70の隔離定義→uv build、実wheel ZIP oracleとlocal install。WIRED。 |
| 05/07 | test_version_distribution→resolver | :78-99の実initassert/-I -S/runpy→製品main:89→resolver。直接importがなくても実データ到達。WIRED。 |
| 06 | build済みsource/wheel→main | :191-198の前後観測/別cwd実CLI、:201-252のsource異常。WIRED。 |

## Data Flow — レベル4

| 出力値 | 実source→変換→sink | 状態 |
|---|---|---|
| ソース版（build前後） | versioning.__file__→resolved init/root→全候補locate→root直下の実wordfreq.egg-infoのみ除外→通常候補なし→rb TOML→project.version未正規化→main→UTF-8 memoryview→buffer.write全量→stdout.flush→終了0 | FLOWING。01.02.003が実TOMLから出力へ流れる |
| wheel版 | Distribution全列挙→locate一致→限定除外後も残る通常候補→files実所有/identity/単一Version検証→metadata版→同bytes sink | FLOWING。実wheel oracle1.2.3/通常0.1.0 |
| 混在破損 | 正常TOML＋実egg-info＋壊れた通常dist-info→通常候補検証失敗→VersionError→固定診断/1 | FLOWING、ソースfallbackなし。実15破損が証拠 |
| help | 静的epilog→argparse stdout/0 | 許可された静的用途説明。版取得I/Oなし |
| 出力障害 | write/flush例外→失敗stream参照破棄・best-effort close→EPIPE無診断/他固定診断→1 | FLOWING。実pipe終了まで検証 |

### WR-01閉鎖の現物証拠

独立tracerで生成した実root:
`/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch/pytest-of-Yuki/pytest-64/normalized-wheel0`

- `source/pyproject.toml`:7は`version = "01.02.003"`。
- `source/wordfreq.egg-info/PKG-INFO`:3は`Version: 1.2.3`。
- `site/wordfreq-1.2.3.dist-info/METADATA`:3も`Version: 1.2.3`。3ファイルをread_fileで独立確認。
- 実wheelは`wheels/wordfreq-1.2.3-py3-none-any.whl`、ZIP METADATA oracle=1.2.3、uv build exit0（1.067879秒）、正確なwheelの隔離install exit0（0.068319秒）。
- tracerは実egg-info directoryとlocate一致を確認後、source_before/source_after/再実行sourceのstdoutをそれぞれ`b'wordfreq 01.02.003\n'`、wheelを`b'wordfreq 1.2.3\n'`、各stderr空・status0と独立assertして合格。
- 全suiteのbuild済みsource異常32件は実egg-infoを保持したコピーで実CLI失敗を確認。PermissionErrorはPath.open('rb')だけに注入し、markerで到達を確認。実wheel混在15種は自然順/egg先頭/末尾で固定診断とstatus1を確認。
- helperの実パス完全一致・実directory条件は承認済み設計そのもの。任意egg-infoを除外しない。TOML存在、一覧成功、版値でソース分類せず、外向きsymlink/所在解決失敗/providerなしもunitで検証。分類修正を未承認の設計緩和と誤認しない。

## Behavioral Checks — 実挙動検査

共通 `P = timeout 55s env PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest`、`S = -q -p no:cacheprovider`。全suiteは以下の一度だけ。名前付きsubsetは順序/cleanupの証拠であり、全suiteの反復ではない。

| 対象 | 実コマンド | 実結果 |
|---|---|---|
| 全追加/既存要求 | `P tests S` | **389 passed in 19.47s / exit0**。親の18.83sは不使用 |
| 実build前後source/wheel | `P tests/test_version_distribution.py::test_built_source_version_tracer S -s` | **1 passed in 1.49s / exit0**、上記実wheel作成/導入 |
| 順序/入力禁止/遅延取得/cleanup/LF/分類 | 名前付き9関数群、下記 | **52 passed in 0.39s / exit0**、外側timeout10s |
| 実wheel混在のRECORD欠落＋source読取失敗 | `P 'tests/test_version_distribution.py::test_wheel_corruption_with_source_egg_info[record-missing]' tests/test_version_distribution.py::test_built_source_unreadable_definition S` | **2 passed in 2.84s / exit0** |
| 公開CLI sanity | `PYTHONDONTWRITEBYTECODE=1 python3 -m wordfreq --version`、同`--top abc --help --version`、同`--help` | 各exit0。前2件は版1行、helpはfilename/top/formatとshow the version and exitを表示。bytes/空stderrの証明は独立pytest assertによる |

52件の正確な対象:
`tests/test_cli.py::test_version_bypasses_parser_input_and_pipeline`
`tests/test_cli.py::test_version_fifo_never_waits_for_writer`
`tests/test_cli.py::test_help_and_normal_pipeline_do_not_acquire_version`
`tests/test_version_output.py::test_pipe_shutdown_real_cli`
`tests/test_version_output.py::test_pipe_shutdown_flush_failure_with_real_descriptor`
`tests/test_version_output.py::test_newline_text_wrapper_positive_control`
`tests/test_version_output.py::test_newline_real_version_bypasses_crlf_translation`
`tests/test_versioning.py::test_matching_metadata_location_resolve_failure_has_cause`
`tests/test_versioning.py::test_adjacent_build_metadata_uses_source_without_inspecting_files`

試験以外のサーバ起動なし。build/installは既存承認の隔離ローカルwheel用途だけ。追加のinline Python bytes表示はscript execution guardで実行前拒否されたため、承認設定を変えず既存の実CLI/pytest経路で確認した。拒否されたコマンドを成功証拠にしない。

## Probes — プローブ実行

scripts/probe-*.sh探索は0件、全7 PLANに明示probe-*.sh宣言なし。必須shell probeの欠落なし。

| プローブ | 実行結果 | 扱い |
|---|---|---|
| 過去04-04の補助承認照合 `.gsd/plan-evidence/04-04/verify.cjs` | `node .gsd/plan-evidence/04-04/verify.cjs`は**exit1 / FAILED**。10行で現在の配送応答`Skip — mark manual-only`と過去のsetuptools承認文字列が不一致 | 過去実行専用harnessが可変配送記録[0]を参照するため、現在の承認再現手段として非適用。成功と偽称しない。下記説明参照 |
| 文書衛生 | `git diff --check` | exit0。機能・人間受容の証明ではない |

この補助cjsは04-04-SUMMARYの過去監査refであり、PLANの現在のautomated（文書diff検査）や宣言された必須shell probeではない。追補:9は配送記録が実行ごとに入れ替わり恒久参照先にしないと明示し、追補:36と今回の指示はVALIDATION/04-04-SUMMARYの逐語限定承認を再利用する。したがって失敗が示すのは**旧harness入力の陳腐化**であり、承認消失や製品契約違反ではない。過去のPASSを今回のPASSへ流用せず、承認本文とscopeを保存済み文書で照合した。新しい受容/override/代替descriptorを創作していない。

## Requirement Coverage — 要求対応

| 要求 | PLAN | 正式内容 | 判定・根拠 |
|---|---|---|---|
| REQ-01 | 01/02/03/04/05/06/07 | REQUIREMENTS→FR-101、RULE-101/102、SM-101 | **機能SATISFIED／分類判断NEEDS HUMAN**。元失敗3 truthを閉鎖。版一致・優先・取得/出力失敗・実wheelとbuild後sourceを実証。E-04-01と禁止事項は未受容 |
| REQ-02 | 02/05/07 | REQUIREMENTS→FR-102、SM-102 | **機能SATISFIED／分類判断NEEDS HUMAN**。長短helpと既存回帰合格。E-04-02と保証範囲禁止事項は未受容 |

Phase04割当はREQ-01/02のみ、両方全PLAN集合に存在。ORPHANED IDなし。REQUIREMENTSのcheckbox/Pendingは編集しない。

### Decision Coverage

`G query config-get workflow.context_coverage_gate`はfalse。公式decision-coverage gateは設定に従いSKIPPED。honored件数を創作しない。D-01〜13の実挙動は上記truth/データフローで照合した。

### Test Quality Audit — 試験品質

| ファイル | 対応REQ | 有効case | skip/xfail | circular | strongest assertion | 判定 |
|---|---|---:|---:|---|---|---|
| tests/test_cli.py | 01/02 | 175 | 0 | なし | 実CLI bytes/診断/status、禁止spy/FIFO | 有効 |
| tests/test_versioning.py | 01 | 75 | 0 | なし | 値/cause/順序/境界 | 有効 |
| tests/test_version_output.py | 01 | 40 | 0 | なし | write/flush・実pipe終了・CRLF対照 | 有効 |
| tests/test_version_distribution.py | 01/02 | 77 | 0 | なし | 実wheel独立ZIP oracle、source前後、破損bytes/status | 有効、旧source観測欠落は解消 |

上記case数は現物parametrize構成と今回の全389成功を照合。期待値は固定契約文字列または製品とは別のwheel ZIP metadataから取得。tmp fixtureへ入力/破損を作るwriteは期待値の自己生成ではない。test-only GREENをTDD REDと偽称しない。通常wheelをfake所有者で代用しない。

## Anti-Patterns — アンチパターンと負債

変更source/test6ファイルのTBD/FIXME/XXX、TODO/HACK/PLACEHOLDER、skip/xfailを検索し該当なし。未参照debt blockerなし。productionの候補list/owners dictは実列挙で埋まり、静的ユーザー出力stubではない。cleanupのexcept/passは二次例外を抑える意図的なbest-effort処理で、実pipe/二次障害試験がある。

| 対象 | 箇所 | 発見 | 分類 | 影響 |
|---|---|---|---|---|
| 旧補助承認harness | .gsd/plan-evidence/04-04/verify.cjs:9-10 | mutable配送応答の固定indexと過去承認を比較し今回失敗 | INFO（過去harnessの現時点非適用） | 現在の承認は保存済み逐語記録から確認。成功証拠には使わない |

### Advisory — 再検証の新scope・未立証所見

なし。新scopeを根拠なくblockerへ格上げしていない。前回verified以降のgit logはversioning/test_versioning/test_version_distributionに65fd71d、ff8a1bb、2681325、e86a5f6の変更を示し、変更部分を現物・実挙動で確認した。旧harnessへの同期間git logは空（ignoredの実行補助であり改変履歴を証明するものではない）。このharness失敗は製品欠陥を再現せず、承認済み追補が規定した可変記録の性質に一致する。未実証のarchitectural/security懸念をgapに追加しない。

## Human Verification — 人間の明示判断が必要

保存済み **「Skip — mark manual-only」** は自動検証見送りであり、合格・受容・overrideではない。以下すべて **UNCERTAIN (WARNING)**。分類不足はruntimeのPRESENT_BEHAVIOR_UNVERIFIEDと混ぜず、scoreへ加算しない。

### 1. E-04-01 / REQ-01

- **確認:** 既存要求とOpenSpecの対応、分類根拠を人が確認。
- **期待:** category=unclassified、status=unresolved、verification=null、resolution=null、reason=nullを、根拠ある明示判断まで維持。
- **人が必要な理由:** insufficient_spec。機能試験合格だけでは未分類の根拠は生まれない。backstopへ再分類しない。

### 2. E-04-02 / REQ-02

- **確認:** help要求と承認済み範囲を人が照合。
- **期待:** category=unclassified、status=unresolved、verification=null、resolution=null、reason=nullを同様に保持。
- **人が必要な理由:** insufficient_spec。新descriptorやresolutionをモデルが創作しない。

### 3. helpの保証範囲に関するdescriptor-less prohibition

- **原文:** MUST NOT turn version help into new Python/OS support guarantees or public distribution promises.
- **確認:** helpと記録が未承認の対応範囲・公開配布保証に拡張されていないか人がレビュー。
- **期待:** 明示判断までunresolved / flagged-unverified。verification/check descriptorなし。
- **人が必要な理由:** unverified-prohibition。モデルによる見解は非権威的であり、人間承認ではない。

### 4. POSIX/CRLF証拠に関するdescriptor-less prohibition

- **原文:** MUST NOT present POSIX execution or CRLF stream simulation as native Windows measurement.
- **確認:** 実試験とSUMMARYの証拠種別を人が照合。
- **期待:** 今回は**Windows改行変換stream再現（POSIX上）**。native Windows実測なし。明示判断までunresolved / flagged-unverified。
- **人が必要な理由:** descriptorなしの証拠判断。自動テスト合格を受容へ転用しない。

全7 PLANのhuman-checkを走査。auto-taskの延期human-checkは0件。唯一の04-04-02 checkpoint本文は「人による導入前正当性の明示承認が必要。これは機能の目視確認ではなくpackage-legitimacy信頼gate。」で、保存済み逐語応答 **「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」** により既に通過。新規未完了項目として重複させない。setuptoolsの**SUS / unknown-downloadsは維持**し、安全性OKへ昇格しない。

## Gates / Gaps Summary — 判定と残事項

- **WR-01のgap 1件（旧truth失敗3件）は閉鎖。** 元17 truthを保持し17/17、新9 truthを含む26/26。実装・試験のmissing/stub/unwiredや新規製品blockerなし。
- **最終判定はhuman_needed。** failed/blockerなし→人間項目4件あり、の順序で決定。26/26でも人間flagが残るためpassedにしない。人の選択は各flagへの根拠付き明示判断、またはmanual-only未検証の維持。検証器は代行しない。
- 旧補助承認probeはexit1を正直に記録し、現在の承認照合として非適用である理由を追補/保存済み記録から示した。すべての補助probeが成功したとは主張しない。
- 正式verify:post Nyquist partial、security L1 threats_open=0/14closed、code-review gate完了は親から提供された状態。今回verifierが再実行した監査と偽称しない。nyquist_compliant=falseと4未受容flagを保持。
- CLIのみ。frontend/UI hookは非適用。visual点数・capture・native Windows実測を捏造しない。execute:post gateなし/TDDfalse、manifestのgap-closure-artifacts/regression-gate除外を勝手に追加しない。
- report以外の製品・試験・承認済み文書・要件checkbox・STATE/ROADMAP・UATは変更しない。実行用tmp生成物以外の新規成果物なし。commit/公開/PR/merge/kanban/phase.completeなし。親が残工程と受入を所有する。

_検証者: gsd-verifier / goal-backward / 2026-12-02T08:31:37Z_
