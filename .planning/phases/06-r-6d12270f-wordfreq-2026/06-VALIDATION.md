---
phase: "06"
slug: "r-6d12270f-wordfreq-2026"
status: validated
nyquist_compliant: false
wave_0_complete: true
created: "2026-12-03"
---

# Phase 06 — Validation Strategy

計画段階の検証契約を実行後に監査した記録。動作試験合格と人の受容・承認は別である。2026-12-03の再開ではframework_answersのI1最新回答「Skip — mark manual-only」とnotesを照合し、E-06-01/02・P-06-01/02を手動確認のみとして保持する。nyquist_compliantはfalse（partial）のまま。以下の計画時記録は履歴として残す。

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | pytest 9.2.0（研究時実測、版固定の要求なし） |
| Config file | pyproject.toml（既存。pytestはCLI指定） |
| Quick run command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_tokenizer.py tests/test_cli.py -q -p no:cacheprovider` |
| Full suite command | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` |
| Observed runtime | Quick既存353件は14.99秒。新試験追加後の所要時間は未計測 |

この工程内で既存試験を再実行する場合のみ `.planning/research/06-test-tmp` を専用TMPDIR/basetempとして使い、製品コード・試験を編集しない。将来の実装工程の試験はその工程の許可範囲を使う。

## 全回帰の副作用・供給網前提

Full suiteは既存 `tests/test_version_distribution.py` を除外しない。これは製品CLIの外部連携追加ではなく、既存配布契約の試験用副作用である。新しい実行依存なしとbuild/installなしを同一視しない。

- 現物根拠: 同file 19-25行のclean_environment、39-75行のbuild_wheel/wheel_install、108行以降の通常試験、160-162行のnormalized_install。module-scope fixtureは専用tmp_path_factory配下へwordfreq/とpyproject.tomlをコピーし、source/wheels/siteとbackend生成物を書き込む。既存実行環境やrepo本体へinstallするものではない。通常CLI試験にもtmp入力生成・subprocessがあり、PYTHONDONTWRITEBYTECODE/no:cacheproviderだけで全試験が副作用なしになるわけではない。
- buildは `uv build --wheel --python sys.executable --out-dir … --no-config --no-cache --default-index https://pypi.org/simple`。既存 `setuptools>=61` / `setuptools.build_meta` の隔離環境への解決/導入とbuild backend実行があり、公式PyPIおよび配布artifact取得先へのnetworkが必要になり得る（cache無効、offline保証なし）。clean_environmentはPYTHON*/UV_*/PIP_*を除去し、UV_PYTHON_DOWNLOADS=never。既存uv/対象Pythonが必要で、自動runtime downloadに代替しない。
- installは生成したローカルwheelの正確なパスを `uv pip install --python sys.executable --target site --no-deps --no-index --no-config --no-cache` へ渡す。外部同名wordfreqの取得、公開配布、永続環境導入、依存追加/版固定はしない。build/install各timeout120秒、CLI各10秒は既存fixtureの境界であり、本計画が試験時間を実測した主張ではない。
- 既存承認の直接根拠: `.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/04-04-SUMMARY.md` 66-74行と同dir `04-VALIDATION.md` 89-97/142/150行。保存済み人の原応答は「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」。対象は既存backendによる隔離コピー内ローカルwheel検証のみ。同scopeの再利用を既存04-VALIDATIONが明記する。Phase04 D-11〜13、Phase05 D-16、Phase06 D-09の既存回帰維持と新規依存禁止に整合する。Phase06で新たな人間承認を得たとは記録しない。
- T-06-SC: 実行者はFullの前に上記原応答・対象package/用途・現物fixture・公式取得元・専用一時領域・network可否を照合する。setuptoolsのSUS / unknown-downloadsは維持し、無条件のpackage安全認定としない。新package、用途拡大、承認根拠不確認なら解決/導入前にblocking-humanで停止し、既存監査を参照/必要な監査を追加する。networkまたはtoolが使えなければ未実行理由を報告してFull未完了とする。配布試験の削除/除外、失敗のskip化、別indexへの切替で合格にしない。計画工程では上記body/build/install/networkを実行しない。

## 計画時のコマンドvalidate-only実測（revision 1）

`node .planning/phases/06-r-6d12270f-wordfreq-2026/06-revision-checks.cjs` は各taskのexact automated bodyをデータとして `bash -n` のstdinへ渡す。実測は全6コマンドexit 0、stdout/stderrとも空。shell層だけをVALIDATEDとし、各verifyのfails_when後へ記録した。pytest自体・収集・fixture・試験bodyは実行しない。現物2試験ファイルの読取りで新12symbolの未存在を確認し、各task W0で作成するtarget body/collectionは具体的symbolを示してUNVALIDATABLEと併記した。既存ファイルの存在やfailure-direction probeを未来の試験検証に代用しない。Per-Task Statusはpending、draft/falseを維持する。

## Sampling Rate

- 各タスク：対象のunit/CLI試験、タスクcommit後にQuick。
- 各wave：Full。
- 独立検証前：新しい受入試験とFullの合格が必要。
- フィードバック目標：Quick30秒以内（追加後に再計測し、超えるならunit/CLIで分割）。性能保証ではない。
- 実行コマンドごとに直後の `<fails_when>` へ非ゼロ終了・未収集等の観測可能な失敗条件を記す。

## Per-Task Verification Map

実Task IDとPLANのautomatedを同期済み。計画時には新symbolは未作成だったが、実行後は全symbolの存在と収集を確認済み。前回独立監査のFullは788 passed / 49.68s、短語selectorは179件収集。今回のStep4回答は機械分類や禁止事項の専用検証の代わりではない。

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---|---|---|---|---|---|---|---|---|---|
| 06-01-01 | 06-01 | 1 | REQ-06, REQ-07 | T-06-01, T-06-SC | 実取得から短語/数字/FILE併用を両形式へ接続 | e2e tracer | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_short_tracer_outputs -q -p no:cacheprovider` | ファイル既存、新nodeは本task W0 | COVERED |
| 06-01-02 | 06-01 | 1 | REQ-06, REQ-07 | T-06-01, T-06-02 | 遅延単一走査/非破壊・任意/反復/top | unit/integration | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider` | 新test_short_filter_contract/test_short_filter_lazy_once/test_short_filter_purity_and_isolation/test_short_option_and_top_contractをW0追加 | COVERED |
| 06-02-01 | 06-02 | 2 | REQ-06, REQ-07 | T-06-03 | casefold後長さ・数字表記保持、再抽出なし | e2e tracer + matrix | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_short_unicode_json_tracer tests/test_cli.py::test_short_unicode_numeric_matrix -q -p no:cacheprovider` | ファイル既存、新nodeは本task W0 | COVERED |
| 06-02-02 | 06-02 | 2 | REQ-06, REQ-07 | T-06-04 | strict bytes/空結果/ASCII escape、stderr空 | integration/regression | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_short_output_bytes_matrix tests/test_tokenizer.py -q -p no:cacheprovider` | 新matrixはW0、tokenizer既存 | COVERED |
| 06-03-01 | 06-03 | 3 | REQ-06, REQ-07 | T-06-05, T-06-06 | 取得前argv検証、失敗stdout空、本文1/FILE2 | e2e tracer + spy | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_short_input_failure_tracer tests/test_cli.py::test_short_argument_and_input_matrix -q -p no:cacheprovider` | ファイル既存、新nodeは本task W0 | COVERED |
| 06-03-02 | 06-03 | 3 | REQ-06, REQ-07 | T-06-05, T-06-06, T-06-07, T-06-SC | help/alias/version非取得、既存source/全回帰 | integration/spy | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py -q -p no:cacheprovider` | test_short_help_and_alias_contract/test_short_version_compatibilityをW0追加 | COVERED |

各planの先頭tracer（06-01-01/06-02-01/06-03-01）は単独GREENを確認してから同planの行列や後続taskへ進む。各wave終端とphase gateはFull suite commandを実行。全automated直後のfails_whenは非ゼロ・0件収集・新node/param信号欠落を不合格とする。REDを要求する先頭実装は未実装契約の実失敗が必要で、収集エラーを成功にしない。既にGREENの試験拡張に偽REDを作らない。

全正本Scenario→Task/新symbolは06-SOURCE-AUDIT.mdへ同期。Security ASVS L1/high blockは各PLANのthreat_modelへ同期し、T-06-01〜07はphase全体で一意、T-06-SCのみ予約共有。high T-06-05/06の証拠がない限り安全性合格にしない。

## Wave 0 Requirements

- [ ] 新filter APIの境界・空・順序・重複・遅延・単一走査・非破壊・独立性・再正規化なしの試験。
- [ ] CLI両形式、任意/反復、Unicode/数字、top、strict bytes、空、引数・help・取得禁止の試験。
- [ ] G2回答による限定上書き：完全一致 `--exclude FILE` 維持、FILE欠落終了2、曖昧 `--ex` 終了2、一意な短語prefix成功、FILE除外併用。
- frameworkの新規導入は不要。W0は各実装タスクのRED段階に含め、tracerの前に横断的な実装をしない。

## Manual-Only Verifications

新機能の動作契約は自動検証可能。PRDの任意選択に関する未確認仮定の来歴と、Phase04/05の既存人間確認待ちは別管理し、試験合格で受容済みに変えない。

- E-06-01/02: REQ-06/07のedge-probeは両方unclassified/unresolved、verification=null。正本のbehavior試験を計画しても分類済みにはしない（flagged assumptions）。
- P-06-01/02: 06-01/03のmust_haves.prohibitionsは公式projectProhibitionsによるdescriptor-less unresolved。dispositionは両方unverified/flagged=true。check_*を創作せず後続人間レビューへ引き継ぐ。
- PRD A1: 任意選択と未指定互換の採用時再確認の来歴を保持、追加承認済みとはしない。aliasのG2回答は確定済みで再質問しない。
- 各flagの根拠、no-silent-dropの対応、全OpenSpecシナリオ対照は06-SOURCE-AUDIT.mdを参照。

## Validation Sign-Off

- [ ] 全taskにautomated検証またはW0依存。
- [ ] 3連続taskで検証欠落しない。
- [ ] W0で未作成test参照を用意。
- [ ] watchフラグなし。
- [ ] 新試験のフィードバック時間を計測。
- [ ] 独立validate-phase前にnyquist_compliantをtrueにしない。

**Approval:** 自動動作mapは検証済み、手動確認・人間受容はpending（Nyquist partial）。

## 実行後の監査・保存済み回答

全6 taskはCOVERED。各tracer、Unicode/数字行列、厳密bytes、引数/取得禁止、help/alias/versionの証拠は各SUMMARYと現物試験を対応付けた。Per-Task Mapのpending欄およびW0記述は計画時の履歴であり、現在の判定は次表。

| Task ID | File Exists | Audit Status |
|---|---|---|
| 06-01-01 | yes | COVERED |
| 06-01-02 | yes | COVERED |
| 06-02-01 | yes | COVERED |
| 06-02-02 | yes | COVERED |
| 06-03-01 | yes | COVERED |
| 06-03-02 | yes | COVERED |

Step4原文「Call AskUserQuestion with gap table and options:」、選択肢順「Fix all gaps」「Skip — mark manual-only」「Cancel」がframework_answers I1 sourceと一致。最新のsource_answerを適用し、追加テストの生成は選択しない。E-06-01/02はunclassified/unresolved、verification=null、P-06-01/02はunverified/flaggedのままManual-Onlyへ記録済み。A1およびPhase04/05の既存human_neededも未受容のまま。機械的に検証できない項目をgreenに変更していない。

## Validation Audit 2026-12-02

| Metric | Count |
|---|---|
| Gaps found | 4 |
| Resolved | 0 |
| Escalated | 4 |
