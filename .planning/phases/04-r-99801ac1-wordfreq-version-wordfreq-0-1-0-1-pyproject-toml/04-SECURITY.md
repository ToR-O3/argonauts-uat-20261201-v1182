---
phase: "04"
slug: "r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml"
status: verified
threats_open: 0
asvs_level: 1
register_authored_at_plan_time: true
created: "2026-12-02"
---

# Phase 04 — Security

計画時STRIDE registerの緩和実装をASVS L1の読取り深度で検証した。新しい脅威の網羅探索・package安全性の認定ではない。block_on=high。全PLANにthreat_modelがあり、同一T-04-SCの繰返しは同一制御として集約した。

## Trust Boundaries

| Boundary | Description | Data Crossing |
|---|---|---|
| argv → CLI | 完全一致の版選択を通常parse/inputより先に行う | オプション、入力パス |
| 実行package → metadata/TOML | 実パスに対応する所有配布か固定ソース定義だけを読む | 所有ファイル一覧、版文字列 |
| 版 → stdout/stderr → shutdown | bytes/LFの完了と失敗時の固定診断・終了状態 | 版、出力エラー |
| 人の承認 → 隔離build/install | SUS backendの解決前に限定承認を要求 | setuptools、ローカルwheel |

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation / Evidence | Status |
|---|---|---|---|---|---|---|
| T-04-01 | Spoofing | wordfreq/versioning.py | high | mitigate | _distribution_version: locate実パスで分類後、候補自身filesによる所有検証、metadata所在で重複排除し異所有者拒否。tests/test_versioning.pyと実wheel試験 | closed |
| T-04-02 | Tampering | wordfreq/versioning.py | medium | mitigate | _validate_versionの型/制御文字検査、_source_versionのname/dynamic/TOML検査、重複Version拒否。tests/test_versioning.py、test_version_distribution.py | closed |
| T-04-03 | Information Disclosure | wordfreq/__main__.py | medium | mitigate | VersionErrorを固定取得失敗診断1行・終了1へ写像、例外原因を表示しない。tests/test_cli.pyの不正定義群 | closed |
| T-04-04 | Denial of Service | wordfreq/__main__.py | high | mitigate | _has_versionが最初の--で停止、mainがparse/FileSourceより先に分岐。入力禁止spy/FIFO timeoutを含むtests/test_cli.py | closed |
| T-04-05 | Tampering | wordfreq/__main__.py | high | mitigate | _emit_versionの全bytes書込み・進捗検査・public stdout.flush、_quiet_failed_stdoutのshutdown参照除去。tests/test_version_output.pyの実pipeと障害注入 | closed |
| T-04-06 | Information Disclosure | wordfreq/__main__.py | medium | mitigate | EPIPEは静かに終了1、他出力障害は固定診断、stderr/cleanup二次障害を抑制。tests/test_version_output.py | closed |
| T-04-07 | Repudiation | 04-VALIDATION.md / 04-04-SUMMARY.md | high | mitigate | 導入前の質問/人の原応答を記録し保存済みframework_answersと照合。04-04が04-05の前提。応答時刻は創作しない | closed |
| T-04-08 | Spoofing | wordfreq/versioning.py | high | mitigate | 実wheelのinit/files/locateと実行パスassert、別配布・異cwd・複数所有者失敗試験。tests/test_version_distribution.py | closed |
| T-04-09 | Tampering | tests/test_version_distribution.py | medium | mitigate | 実ZIP METADATAをoracle、導入RECORD破損はfail-closed、-I -Sとtargetだけの探索でソース混入拒否 | closed |
| T-04-10 | Spoofing | wordfreq/versioning.py | high | mitigate | _is_source_build_metadataは実initのsource root直下wordfreq.egg-infoのresolved一致かつ実directoryだけ除外。locate列挙は先に完了し、残る全候補は所有検査。分類unitと実build前後のtracerがGREEN | closed |
| T-04-11 | Tampering | source TOML / resolver | high | mitigate | build済みsourceの不正定義32種と対象rbのPermissionError注入でstdout空/固定診断/1。egg-infoへのfallbackなし。tests/test_version_distribution.py | closed |
| T-04-12 | Spoofing | tests/test_version_distribution.py / resolver | high | mitigate | 正常TOML+実source egg-info+15種実wheel破損を前後順序でfail-closed、正常/重複4対照を固定oracleで検証。全suite389件GREEN | closed |
| T-04-13 | Repudiation | 04-VALIDATION.md | medium | mitigate | 新旧実結果、初回GREENのtest-only、人間flag4件、POSIX上CRLF再現の限定を記録。分類受容やnative Windows実測を創作しない | closed |
| T-04-SC | Tampering | setuptools resolution / install | high | mitigate | 保存済み人の原応答「setuptoolsの公式取得元とSUS理由を確認し、隔離build/installを承認」を導入前に記録。04-05は公式indexから既存backendだけ解決、ローカルwheelをno-index/no-depsで隔離導入。未知package許可なし | closed |

## Accepted Risks Log

No accepted risks added by this audit. closedは計画した制御の存在確認であり、setuptoolsのSUS / unknown-downloadsをOKへ変更しない。人の限定build/install承認は04-VALIDATION.mdと04-04-SUMMARY.mdに保持。公開配布・永続導入・新packageへの承認に拡張しない。

## Summary Threat Flags / Unverified Boundaries

- 04-01/02/03/04/05のcoverageとThreat Flagsを照合。計画した入力、所有、出力、承認の制御は実装・試験または人の原応答で確認した。
- E-04-01/02のspec-less unclassified/unresolved、descriptor-less flagged-unverifiedは04-VALIDATION.mdのmanual-onlyへ保持。脅威緩和のCLOSEDと人の要求分類/受入は別。
- CRLF変換stream再現はPOSIX上の証拠。native Windows実測、新Python/OSサポート、公開配布保証を主張しない。

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open (blocking) | Run By |
|---|---|---|---|---|
| 2026-12-02 | 10 | 10 | 0 | execute-phase orchestrator (ASVS L1) |

実行: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` → 325 passed in 10.97s, exit 0。ソース現物の緩和位置とPLANのregisterを照合。L1 / 計画時registerあり / blocking threats_open=0につき公式secure-phase Step 3のshort-circuitでStep 6へ進んだ。L2/L3監査や独立security auditorを実施済みとはしない。

## Sign-Off

- [x] 全脅威のdispositionは計画通りmitigate
- [x] 自動acceptや新しい受容リスクを追加していない
- [x] threats_open: 0 (high以上の未緩和脅威なし)
- [x] status: verified

**Approval:** verified 2026-12-02 (ASVS L1のみ)。phaseの人間受入・完了判定は別。

## Security Audit 2026-12-02

| Metric | Count |
|---|---|
| Threats found | 14 |
| Closed | 14 |
| Open | 0 |
