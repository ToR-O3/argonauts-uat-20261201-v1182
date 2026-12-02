---
phase: "04"
slug: "r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml"
status: validated
nyquist_compliant: false
wave_0_complete: true
created: "2026-12-02"
---

# Phase 04 — 検証戦略

計画時点の検証契約。追加試験はまだ存在せず、機能合格を表さない。

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | pytest 9.2.0（調査時の現環境） |
| Config file | 専用設定なし。既存pytestを使用 |
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider` |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` |
| Observed baseline | quick 21 passed / full 43 passed、各約1.2秒（04-RESEARCH.mdの実行記録） |
| Estimated runtime | 追加後は未測定。通常quick 30秒未満を目安、wheel群は別計測し全体gateから外さない |

## Sampling Rate

- 各task commit後: quickと変更対象のunit群。REDは狙った未実装による失敗を記録し、そのtaskのGREENまで確認。
- 各wave後: full suite、wheel/stream障害群を含める。
- 機能完了前: 全追加要求試験と既存suiteがgreen。新試験0件選択は合格としない。
- feedback latency目標: quick 30秒、wheelを含むfullは実測値を記録し、長い場合もtimeout/明示的上限を定める。

## Per-Task Verification Map

task/脅威の割当を以下に確定。すべて将来実行の対象であり、計画のschema検査を機能合格と扱わない。新対象は各task冒頭で作成してREDを確認してからGREENへ進む（別の空stub Wave 0を作らない）。共通prefixは `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、共通suffixは `-q -p no:cacheprovider`。一時出力は実行環境TMPDIR配下、build/installは承認後だけ。

| Task ID | Requirement | Secure Behavior | Test Type | Automated Target（上記prefix/suffix） | File Exists | Threat Ref | Status |
|---|---|---|---|---|---|---|---|
| 04-01-01 | REQ-01 | 実source CLI→resolver→bytes/LF→終了、所有分類先行 | subprocess/unit | `tests/test_cli.py::test_version_source_tracer tests/test_versioning.py` | CLI既存、新test/versioningはtask内作成 | T-04-01/02 | verified (2026-12-02; 下記再監査参照) |
| 04-01-02 | REQ-01 | TOML/別cwd/別配布/所有全破損をfail-closed、診断1行 | unit/source subprocess | `tests/test_versioning.py tests/test_cli.py` | W0/既存 | T-04-01/02/03 | verified (2026-12-02; 下記再監査参照) |
| 04-02-01 | REQ-01 | 全argv優先/終端/非対応、入力禁止子process・実FIFO timeout | subprocess/unit | `tests/test_cli.py -k version` | file既存、新ケースtask内作成 | T-04-04 | verified (2026-12-02; 下記再監査参照) |
| 04-02-02 | REQ-02 / REQ-01 | 長短help/取得遅延/旧一意省略形/既存回帰 | subprocess/unit | `tests/test_cli.py` | file既存、新ケースtask内作成 | T-04-04 | verified (2026-12-02; 下記再監査参照) |
| 04-03-01 | REQ-01 | write/flush/closed/short/None/stderr/cleanup障害 | stream/unit/subprocess | `tests/test_version_output.py tests/test_cli.py` | outputはtask内作成 | T-04-05/06 | verified (2026-12-02; 下記再監査参照) |
| 04-03-02 | REQ-01 | 実pipe shutdownとCRLF再現対照、証拠種別区別 | real pipe/stream | `tests/test_version_output.py -k 'pipe_shutdown or newline'` | 前taskで作成 | T-04-05/06 | verified (2026-12-02; 下記再監査参照) |
| 04-04-01 | REQ-01 | 導入前監査根拠の追記、build/installなし | docs | `git diff --check -- .planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VALIDATION.md`（pytest対象ではない） | 既存 | T-04-07/SC | verified (2026-12-02; 下記再監査参照) |
| 04-04-02 | REQ-01 | SUS setuptoolsを人が明示承認するまで解決/導入前停止 | blocking-human | 同docs diff検査＋人の原応答が必須、automated 0だけでは未通過 | 既存 | T-04-07/SC | verified (2026-12-02; 下記再監査参照) |
| 04-05-01 | REQ-01 | 実wheel build/install/所有照合、TOMLなし/異cwd | packaging/subprocess | `tests/test_version_distribution.py` | task内作成、04-04承認必須 | T-04-08/09/SC | verified (2026-12-02; 下記再監査参照) |
| 04-05-02 | REQ-01 / REQ-02 | source未正規化/wheel正規化/別配布/所有破損、追加全要求＋既存全suite | full integration | `tests` | 全新対象は先行taskで作成 | T-04-01〜09/SC | verified (2026-12-02; 下記再監査参照) |

各command直後のPLAN内fails_whenに非0/0件収集/契約違反を定義。必須群のskip/xfailと未承認build/installは合格にしない。timeoutはCLI 10秒、FIFO 3秒、pipe 5秒、build/install各120秒、full runner上限600秒。実測件数/時間は実行SUMMARYに残す。01/02のone-wayはD-02〜04とAD-101/103で人が既に固定した公開契約のため新規decision checkpoint不要（構造検査warningはこの根拠で説明）。

## Wave 0 Requirements

- [ ] 版専用bytes subprocess helperと全引数優先/境界ケースを追加する。
- [ ] tests/test_versioning.py、tests/test_version_distribution.py、tests/test_version_output.pyを作成する（提案配置。plannerが最終確定）。
- [ ] 隔離ソース、偽同名配布、異cwd、壊れたmetadata、stream障害のfixtureを用意する。
- [ ] 通常wheelのbuild/backend準備。setuptoolsは既存build依存だが研究のlegitimacy seamがSUS（unknown-downloads）を返したため、導入前にcheckpoint:human-verifyを置く。現在承認済みとはしない。
- [ ] 新ケース収集件数とquick/full実測時間を記録する。

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|---|---|---|---|
| SUS既存build依存の導入前確認 | REQ-01のwheel検証の前提 | 研究規約のhuman gate。人の承認を代行しない | 公式PyPI/setuptools repoとunknown-downloads判定を提示し、導入承認後のみ環境を準備 |

公開動作はすべて自動化する。WindowsのLFは契約で許されたCRLF再現stream試験または実機結果で確認し、証拠種別を明記する。POSIXだけをWindows実測と呼ばない。

## Validation Sign-Off

- [ ] 全taskがautomated verifyまたは明示Wave 0依存を持つ
- [ ] automated verifyなしのtaskが3つ連続しない
- [ ] Wave 0が全新規参照を作成し、空stubのまま残さない
- [ ] watch modeなし
- [ ] 各commandに隣接するfails_whenで非0/0件収集等を定義
- [ ] quick latency実測とfullの上限を記録
- [ ] nyquist_compliantは実行監査で確認した後だけtrueにする

**Approval:** pending（計画用draft。機能検証は未実施）

## 04-04-01 — 導入前監査の実行根拠（2026-12-02 UTC）

- 読取り専用の公式資料取得（`web_extract`）: https://pypi.org/project/setuptools/ は setuptools 84.2.1 と Source `https://github.com/pypa/setuptools`、Documentation `https://setuptools.pypa.io/` を返した。https://github.com/pypa/setuptools は公式build system repositoryと記し、HomepageでPyPIへ、READMEで公式docsへ対応するリンクを返した。
- 公式guide https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html はpyproject対応を「New in 61.0.0」と記し、build-systemの `setuptools.build_meta` を案内する。資料の例は製品設定の変更指示として扱わない。現物 `pyproject.toml` は `setuptools>=61` / `setuptools.build_meta`、wordfreq `0.1.0`、実行依存 `[]` のまま。`git diff --exit-code -- pyproject.toml` はexit 0。
- **setuptools [WARNING: flagged as suspicious — verify before using.] / Verdict=SUS / reason=unknown-downloads を維持。** 04-RESEARCH.mdのPackage Legitimacy Auditと照合した。公式の存在・repo一致だけでOKへ変更しない。取得結果にDownload Statsの数値も含まれたが、既存legitimacy seamのunknown-downloadsを解消した証拠とはせず、再判定・承認を代行しない。
- 現環境の読取り専用確認: `command -v uv` → `/home/Yuki/.local/bin/uv`、`uv --version` → `uv 0.12.5 (x86_64-unknown-linux-gnu)`、`python3 --version` → `Python 3.14.9`。`python3 -B -m pip --version` → `No module named pip`、exit 1。対象venvのsite-packages一覧にはsetuptools本体・dist-infoがなく、pyvenv.cfgの `include-system-site-packages = false` を確認した。研究時未導入の記録を維持し、本taskでも導入していない。backend importは行っていない。
- 実行制約: inline Pythonによる追加環境確認はtoolのscript-execution guardに拒否されたため実行せず、上記の単純なversion照会とファイル読取りに限定した。追加skill読込みも工程scope guardに拒否され、scopeを拡張していない。
- 用途は04-05での隔離コピー内の実通常wheel検証のみ。backendの解決/導入、build/install、setup実行、外部同名wordfreqの取得は未実行。D-11/D-12の実wheel・全要求試験の必須性は維持し、**A1はASSUMED（未検証）、wheel機能合格はpending**。この監査は文書上の材料であり機能合格ではない。
- 当時の停止位置: **04-04-02 / human-verify / Gate: blocking-human / 承認pending（監査task完了時点で人の原応答なし）**。04-04-01のcommitは `ecc05ea73bcf3d3572d28d06f6aa61a29c704cfd`（変更は本書だけ）。その時点では04-05を開始せず停止した。以下に再開時の実応答を別記する。

## 04-04-02 — 導入前の明示的人間承認（2026-12-02 UTC）

- 原記録: `.argonauts-line/framework-answers.json` の `[0].answers[0]`。再開executorが実ファイルを読み、questionとanswerを照合した。原記録に応答時刻はないため推定しない。
- 質問原文: 「この取得元のsetuptoolsを隔離build環境へ解決/導入し、ローカルwheelを検証することを承認しますか。」
- **実際の人の応答原文: 「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」**。モデルの推奨や自動承認ではなく、上記保存済み応答により04-04-02のblocking-human gateを通過した。
- 承認対象: 既存 `setuptools>=61` / `setuptools.build_meta`。公式取得元 https://pypi.org/project/setuptools/ と対応repo https://github.com/pypa/setuptools 、公式guide https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html を監査対象とし、04-05の隔離コピー内でローカルwordfreqの実wheelを検証するためのbackend解決/導入だけを承認したものとする。公開配布・永続環境への導入・外部同名wordfreqの取得・未承認の追加packageは対象外。
- **setuptools [WARNING: flagged as suspicious — verify before using.] / Verdict=SUS / reason=unknown-downloads は変更しない。** 人の信頼判断は自動package判定のOKへの昇格ではない。
- この04-04ではbackend import/setup実行・依存解決/導入・build/install・wheel機能試験を一切実行していない。**A1はASSUMED（未検証）、wheel機能合格はpending、REQ-01は未完了**。D-11/D-12の実wheelと全要求試験を省略しない。
- `git diff --check -- .planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-VALIDATION.md` は文書衛生だけの検査。04-04の承認記録完了と機能試験合格は別である。04-05の承認前提は満たされたが、04-03/04-05自体は未実行であり、本継続では開始しない。

## 2026-12-02 — validate-phase 再監査（現在の判定）

冒頭本文・Wave 0チェックリスト・Approvalおよび04-04節のpendingは各記録時点の履歴。現在の実行状態は本節と更新済みPer-Task Mapによる。機能追加や承認済み要求・仕様・設計の変更はない。

- 公式phase-plan-index: 全5計画にSUMMARYあり、incomplete=[]。all-summarizedはdecision=resume-at-gates / status=missing。4 wavesの実装は完了、独立phase verifierはまだ未実行。
- task map全10行をPLANのautomated/fails_when、SUMMARY coverage、現物の試験と照合。新規3試験ファイルと版bytes helperは実在し、空stubではない。04-04の2行は文書衛生と保存済み人間承認の照合であり自動機能試験ではない。
- 実再実行: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` → **325 passed in 10.97s**, exit 0。wheel build/install・stream・FIFO・既存集計を含み、skip/xfail表示なし。quick/full過去実測と上限は各SUMMARYに保持。watch modeなし。正常wheelが既存GREENだったtaskを偽REDと扱わない。
- 04-05の実wheel成功によりA1のbuild可能性はこの環境に限り実証済み。setuptoolsのSUS / unknown-downloadsは維持し、人の限定承認とpackage安全性の認定を区別する。
- Step 4の質問と選択肢は `.argonauts-line/framework-answers.json` `[1].answers[0]` と一致。人の原応答 **「Skip — mark manual-only」** に従い、以下4件をmanual-onlyへ移す。仕様や未分類根拠をモデルが解決済みにしない。

### Manual-Only 追加（未検証flagを保持）

| Behavior / Flag | Requirement | Why Manual | Test Instructions |
|---|---|---|---|
| E-04-01 spec-less unclassified / unresolved | REQ-01 | 人/検証器の明示確認対象。自動試験を分類判断に代用しない | 既存要求とOpenSpecの対応を人が照合し、分類根拠を確認する |
| E-04-02 spec-less unclassified / unresolved | REQ-02 | 同上 | help要求と承認済み範囲を人が照合する |
| descriptor-less flagged-unverified: helpを未承認support/distribution保証へ広げない | REQ-02 | 保証範囲の証拠判断 | helpは版確認方法だけを案内し、新OS/Python対応・公開配布保証の主張がないことを確認する |
| descriptor-less flagged-unverified: POSIX/CRLF再現をnative Windows実測と称さない | REQ-01 | 証拠種別の人間確認 | SUMMARYのWindows改行変換stream再現（POSIX上）という限定と試験根拠を照合する。native Windows実測を実施済みとしない |

**現在のSign-Off: VALIDATED (PARTIAL)。** 公開機能の自動試験はGREEN、承認gateは実応答に基づく。上記4件はmanual-only / flagged-unverifiedのままなのでnyquist_compliant=false。human acceptance・phase完了・次工程開始を意味しない。

## Validation Audit 2026-12-02

| Metric | Count |
|---|---|
| Gaps found | 4 |
| Resolved | 0 |
| Escalated | 4 |

## WR-01 gap closure — 追加検証戦略（未実行）

04-VERIFICATION.mdのgaps_found/14/17と旧結果を保持し、04-06/07だけを追加。分類規則の限定改訂は04-AD-102-ADDENDUM.mdの人の逐語承認による。以下は将来のexecutor検証契約であり、新機能合格ではない。nyquist_compliant=falseと4 manual-only flagを維持する。

| Task | Requirement | Added verification | Threat | Status |
|---|---|---|---|---|
| 04-06-01 | REQ-01 | 同一sourceの実build前後01.02.003 / 同wheel1.2.3、限定metadata所在分類 | T-04-10/SC | verified（下記gap再監査） |
| 04-06-02 | REQ-01 | 実build済みsourceの欠落/解析/name/type/空/dynamic/読取失敗を三値観測 | T-04-11/SC | verified（下記gap再監査） |
| 04-07-01 | REQ-01 | 実wheel全15破損＋正常TOML＋実source egg-infoの共存/正常対照 | T-04-12/SC | verified（下記gap再監査） |
| 04-07-02 | REQ-01/REQ-02 | 全新旧suite、件数/時間/exitと4人間flag/Windows証拠種別を分離 | T-04-13/SC | verified（下記gap再監査） |

- 最初のtracerは新test本体の公開bytes差分でREDを観測してからresolverを修正する。build後assertをfixture setupに置いてfixture errorを真正REDとしない。後続の既存GREENはtest-only拡張と記録しREDを捏造しない。
- source_before/source_afterとwheelの独立oracleを保持。build済みsourceの異常ケースはmodule共有fixtureを直接壊さずケースごとのコピーを使う。PermissionErrorは対象TOMLのrb読取りだけに子processで注入し、到達を確認する。
- 全automatedはPLAN記載のtimeout55秒。既存module-scope実wheel fixtureを再利用し、ケースごとにbuildしない。0件/skip/xfail/timeout124は失敗。timeout時は子processを回収し、wheel群を除外して合格にしない。
- 既存setuptools>=61/setuptools.build_metaの隔離build/install限定承認は04-04-SUMMARYと本書の原応答を再利用。SUS unknown-downloadsは維持。新package/用途なら解決/導入前にblocking-human停止し、yoloでも承認を代行しない。
- 計画時の既存collect-onlyは2target88件（0.04秒）/全体325件（0.11秒）、各exit0。新ケースは未作成、試験body/build/install未実行。正確な4 automated bodyのbash -nはexit0。これらは静的成立確認だけ。
- E-04-01/02のunclassified/unresolved/null、およびdescriptor-less禁止事項2件はmanual-only/flagged-unverifiedを保持。Windows証拠はPOSIX上のstream再現であり実機測定ではない。原VERIFICATIONと要件checkbox・phase/board完了はこの追記で変更しない。

## 04-06/07 — WR-01 gap群の実行証拠（2026-12-02 UTC）

前節のpending executionと旧325件は計画・過去実行時の履歴として保持。本節は追加群の実測であり、独立phase再検証や人の受容を代行しない。

- 承認の前提を04-04-SUMMARYと本書の逐語記録で確認。**人の原応答「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」**。既存`setuptools>=61` / `setuptools.build_meta`の隔離コピー内ローカルwheel検証だけに同一scopeで再利用（AD-102追補参照）。新package・外部同名wordfreq・公開配布・永続環境導入なし。SUS / unknown-downloadsを維持。
- 04-06実行履歴（同SUMMARY、3task commit `65fd71d` / `ff8a1bb` / `2681325`）: 真正RED 3 failed, 72 passed in 2.17s、修正後75 passed in 1.97s。不正定義拡張は初回133 passed in 8.65sのtest-only GREEN。最終133 passed in 8.50s、exit0。新tracer1・不正定義32・読取障害1と分類unitを含む。
- 本04-07でも再実行した独立oracle: 同一定義`01.02.003`の実source_beforeとsource_afterはともにstdout=`b'wordfreq 01.02.003\n'`、stderr空、status0。同じ実buildのwheel ZIP METADATAは`1.2.3`で導入CLIも`b'wordfreq 1.2.3\n'`、stderr空、status0。egg-infoの版へsourceを代替しない。
- 04-07-01: 実wheel0.1.0のコピーに正常TOMLと実build由来egg-info1.2.3を共存させる。両Distributionのlocateがsite内の実initに一致することと版差を先にassert。全FAILURES15種を通常dist-infoだけに適用し、自然列挙・egg-info先頭・末尾の3通りで公開CLIを実行。各々stdout空、stderr=`b'wordfreq: unable to obtain version\n'`、status1。既存TOMLのみの15破損群は削除せず共有damage helperを使う。
- 正常混在は固定期待`b'wordfreq 0.1.0\n'`・stderr空・status0。egg-info前後×同一metadata重複有無の4対照すべて合格。別所在の所有者複数は同版でも異版でも失敗。期待値は製品出力から生成しない。
- **初回からGREEN**: 下表initial。04-06の修正を消費するtest-only characterizationであり、偽RED・本体変更なし。tracer feedback gateもcommit後再実行して成功。

共通prefix `P = timeout 55s env PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest`、suffix `S = -q -p no:cacheprovider`。実記録はignored `.gsd/plan-evidence/04-07/`。

| 実行 | Command | 実結果 | wall秒 | exit |
|---|---|---|---|---|
| initial | `P tests/test_version_distribution.py S` | 77 passed in 11.12s | 11.294260425 | 0 |
| tracer feedback | 同上 | 77 passed in 11.32s | 11.473101931 | 0 |
| collection | `P tests S --collect-only` | 389 tests collected in 0.11s | 0.274627062 | 0 |
| full exact | `P tests S` | 389 passed in 18.33s | 18.498654824 | 0 |
| full JUnit | `P tests S --junitxml=.gsd/plan-evidence/04-07/full.xml` | 389 passed in 18.98s | 19.182611541 | 0 |

- 全389件は04-06後370件＋混在破損15＋正常/順序/重複対照4。help長短・argv両順序/終端/非対応・入力禁止spy/実FIFO・旧省略形・版なし集計・取得/出力/flush二次障害・実pipe・LF対照を含むtests全体を除外なしで実行。0件/skip/xfail/timeoutによる成功なし。55秒上限を維持。
- Windows証拠は**Windows改行変換stream再現（POSIX上）**。text write対照CRLFとhelper/mainのLFを含む。native Windows実測は実施していない。
- **未解決4 flagはそのまま**: E-04-01/REQ-01、E-04-02/REQ-02のcategory=unclassified、status=unresolved、verification/resolution/reason=null。descriptor-less禁止事項2件はmanual-only/flagged-unverified。新wired-check/backstop descriptorなし、分類の受容/overrideなし。
- **nyquist_compliant=falseを維持**。原VERIFICATIONのgaps_found / 14/17、旧PLAN/SUMMARY、承認済み仕様・設計、REQUIREMENTS checkboxは変更しない。独立再検証と残りgateは親が所有し、本planでphase.complete・phase進行・board遷移・push/PR/mergeは行わない。

## Gap再監査 — 保存済みStep 4回答の適用

今回の `.argonauts-line/framework-answers.json` `[0].answers[0]` は同じ4件のgapに対する人の回答 **「Skip — mark manual-only」** を含む。前回の停止をこの回答で再開し、上記Manual-Only 4行を重複追加せず保持する。E-04-01/02の分類、null根拠、禁止事項2件のflagを受容済みへ変更しない。

全7計画の14 taskの検証先とSUMMARY、現物試験を再照合。追加04-06/07の4 taskをverifiedへ更新した。今回の実再実行 `timeout 55s env PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest tests -q -p no:cacheprovider` は **389 passed in 18.83s / exit 0**。必須wheel/stream/FIFO群を除外せず、skip/xfailなし。公開動作の試験合格と要求分類の人間判断を区別し、status=validated / nyquist_compliant=false / VALIDATED (PARTIAL)を維持する。次工程へは進めない。
