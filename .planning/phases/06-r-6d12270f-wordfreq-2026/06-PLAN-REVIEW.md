# Phase06 計画検証記録

対象: `06-01-PLAN.md`、`06-02-PLAN.md`、`06-03-PLAN.md`。計画のみ。製品コード・試験の編集、新機能の実行、実装開始、受入、公開は含まない。

## 独立ゲート

- researcherを独立contextで再実行し、G2の回答を反映した `06-RESEARCH.md` を更新。既存Quick回帰353件が14.99秒で合格したが、新機能の試験合格ではない。
- pattern mapperを独立contextで実行し、追跡済みanalogと具体的抜粋を記録。
- plannerが3計画・6タスク・3waveを作成。REQ-06/07、D-01〜09、OpenSpecの28 Scenarioを対応付けた。
- checker初回: BLOCKER 0 / WARNING 2。8gのコマンド検証記録不足、全回帰の隔離build/install説明不足。
- fresh planner revisionで両指摘を限定修正。6コマンドのshell層を `bash -n` で検証し、将来作成する12 test symbolの未存在とUNVALIDATABLE範囲を分離記録。既存全回帰の隔離build/install・network依存・保存済み限定承認・SUS維持・導入前停止を明記した。
- fresh checker再検証: `## VERIFICATION PASSED`、BLOCKER 0 / WARNING 0。全適用次元を再照合。実装試験の合格・人間受容・開始承認ではない。

## 実行した計画検査

- `check verify-command-paths 06 --raw`: 終了0、6件ともnot_applicable、blocker/warning 0、readError null。これはPythonコマンドのpath解決済み証拠ではない。
- `check verify-failure-directions 06 --raw`: 終了0、6件すべてok、blocker/warning 0。
- `06-revision-checks.cjs`: 終了0、shellValidated 6、futureTargetsAbsent 12、productTestsExecuted=false、buildInstallNetworkExecuted=false。
- `06-plan-checks.cjs`: 終了0、3計画・6タスク・3wave・28Scenario・12新試験symbol・7一意脅威ID。全plan valid。D-07のone-way構造警告はG2回答と公式Already settled例外に合致すると独立checkerが確認済み。
- `query check.decision-coverage-plan`: configでdisabledのためskipped。0/0を決定網羅の証拠とはしない。D-01〜09はSOURCE-AUDITと独立checkerがactionまで確認した。
- `check gap-analysis-plan-post`: REQ-06/07の2件ともcovered。ただしCONTEXTの決定抽出が0件という形式警告を表示した。これをD決定の自動網羅成功とは扱わず上記独立照合で補った。
- `query state.planned-phase` 実行後、CLIが残した前phaseのPlan/Statusを現phaseの0 of 3・未実装へ訂正し、前phaseの実績を履歴として保持。
- `query roadmap.annotate-dependencies`: 最初は手書きwave見出しを認識できずskip。リストを正規化して再実行しupdated=true、waves=3を確認。
- `git diff --check`: 終了0。
- `hermes argonauts line check`: 計画・許可先・commit検査でerrors空。未公開検査は完了metadataで確定するため事前出力ではpending。
- `git ls-remote --heads origin refs/heads/argonauts/line/r-6d12270f`: 終了0・該当なし。`gh pr list --repo ToR-O3/argonauts-uat-20261201-v1182 --head argonauts/line/r-6d12270f --state all --json number,url,state,headRefName`: 終了0・`[]`。

## 保持した未確認事項

PRD A1の採用時再確認、edge未分類2件、descriptor-less prohibition未検証2件、Phase04/05の人間確認待ちは未解除。VALIDATIONはdraft、nyquist_compliant=false、wave_0_complete=false。新試験・Full suite・build/installは本計画工程で実行していない。

## 終了境界

指定どおり計画作成で停止する。auto-chainはfalse、execute-phaseへ進まない。既存dirty変更を無断で掃除せず、remote write・branch切替・push・PR作成なし。
