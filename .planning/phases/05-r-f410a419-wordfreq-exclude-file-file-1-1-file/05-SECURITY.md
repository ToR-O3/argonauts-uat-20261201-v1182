---
phase: "05"
slug: "r-f410a419-wordfreq-exclude-file-file-1-1-file"
status: verified
# threats_open counts only OPEN threats at or above workflow.security_block_on.
threats_open: 0
asvs_level: 1
security_block_on: high
register_authored_at_plan_time: true
threats_total: 13
threats_closed: 12
threats_open_nonblocking: 1
created: "2026-12-03"
---

# Phase 05 — Security

> 計画時の脅威登録に対するASVS L1相当の限定検証。ASVS認証、全脅威の閉鎖、人間の受容、phase完了を意味しない。

## Verification Scope

- 公式 `secure-phase.md`、`templates/SECURITY.md`、`references/ui-brand.md` を参照し、Phase05の全4 PLAN/SUMMARYと実装・試験を照合した。入力状態はB（SECURITYなし、PLAN/SUMMARYあり）。
- SDK `query init.phase-op 05` はphase_found=true、plan_count=4。`loop render-hooks verify:post --raw` のactiveHooksに `kind=step` / `ref.skill=secure-phase` / `onError=halt` を確認。
- SDK実設定: `workflow.security_asvs_level=1`、`workflow.security_block_on=high`、`workflow.text_mode=false`。response_languageは空だが依頼に従い日本語で記録する。
- 全4 PLANにparseableな `<threat_model>` と同形式の6列STRIDE表がある。16行から同一ID `T-05-SC` の4出現を統合し、一意13件。計画時登録あり。
- 各SUMMARYに独立した `## Threat Flags` 節は存在しない。「Verification / Acceptance Evidence」「Remaining Human Checks / Historical Flags」と本文の脅威記載を確認した。取得・競合・診断・引数の記載は既存IDに対応し、unregistered security flagは検出しなかった。専用節欠落を「実装時の全リスクが存在しない」証拠にはしない。
- 検証対象HEAD: `aefecc239936bcecb0ab568a09dc7d5abcfeccce`。L1は引用ファイルに緩和策が存在することを確認する深度。L2/L3監査は実施していない。
- `threats_open` はblocking-openのみ。OPENのlowが1件あるがhigh未満であり計数しない。公式Step3の `threats_open=0 AND register_authored_at_plan_time=true AND asvs_level=1` によりStep6へ短絡した。Step4で人の選択を代行したのではなく、Step5のauditor起動も不要。

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| argv → CLI検証 | argparseの単一値store、top/空値検証、最後FILEだけの取得 | 利用者指定のpath、top、format |
| 除外path/symlink → OS | open前stat、read-only/nonblocking open、fstat後に本文read | ローカルFSの種別・descriptor・UTF-8 bytes |
| 本文 → 純粋変換 | LF行全体のstrip/casefold、集合完全一致、計数後top | 入力tokens、除外集合、Counter/list |
| 例外/結果 → 出力 | InputErrorを役割別stderr/exitへ変換、結果だけをstdoutへ | path・原因の診断、text/json |
| help/README/証跡 → 人間判断 | 実行例・自動項目検査と文意/受容を分離 | 利用案内、回帰結果、未解決flags |
| package定義 → 実行環境 | 既存stdlib/pytestのみ、新依存を追加しない | pyproject.tomlの依存定義 |

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation / Evidence | Status |
|-----------|----------|-----------|----------|-------------|-----------------------|--------|
| T-05-01 | Tampering | 段間集合/CLI | medium | mitigate | `wordfreq/aggregator.py:7-11` で計数前に完全一致除外、`wordfreq/__main__.py:115-129` で除外→入力→計数→top→既存formatter。`tests/test_cli.py:31-44` の両形式固定byte oracle。 | closed |
| T-05-02 | Repudiation | README/help | low | mitigate | `tests/test_cli.py:1046-1069` はREADME現物の例を実行。`:1094-1098` はinventoryを文意承認と区別。`05-04-SUMMARY.md:141-159,180-186` は現物対応表と文意pending/既存flagsを分離。文意そのものの承認ではなく証跡分離の緩和策を確認した。 | closed |
| T-05-03 | Tampering | 行解釈/集合 | medium | mitigate | `wordfreq/tokenizer.py:14-15,25-29` はLF split→strip→空/先頭#除去→行全体casefold。`tests/test_cli.py:47-109` は非LF/非分割/Unicode/NFC-NFD/除外後top/全除外を両形式で検証。`tests/test_aggregator.py:9-54` は再正規化禁止と一度消費。 | closed |
| T-05-04 | Tampering | 共有引数/連続利用 | medium | mitigate | `wordfreq/aggregator.py:7-16` は新Counter/listを返し共有cacheなし。`tests/test_sources_boundary.py:12-40` は禁止取得spyと集合/Counter/list前後比較。`tests/test_aggregator.py:57-83` は連続条件変更、非破壊、cache不在。 | closed |
| T-05-05 | Denial of Service | FIFO/device | high | mitigate | `wordfreq/sources.py:34-35` は既知非通常対象をopen前拒否。`tests/test_sources.py:239-287` は種別対照とos/text open禁止spy、`tests/test_cli.py:139-181` はFIFOの3秒bounded childとexit2/空stdout。今回skipなし。 | closed |
| T-05-06 | Spoofing | stat後差替え | high | mitigate | `wordfreq/sources.py:38-47` はO_RDONLY、利用可能時O_NONBLOCK、fstat、read前通常性検査、finally close。`tests/test_sources.py:124-183` はFIFO/device/dir差替えでread0とfd閉鎖、`:185-237` は成功/例外解放。全OS・別通常ファイル同一性・任意deviceの保証ではない。 | closed |
| T-05-07 | Information Disclosure | 取得例外 | medium | mitigate | `wordfreq/sources.py:48-49` は原因連鎖付きInputError、`wordfreq/__main__.py:119-126` は除外役割/path/原因とexit2、入力exit1。`tests/test_cli.py:297-314,348-357` は空stdout、traceback/入力本文不在、失敗順を確認。 | closed |
| T-05-08 | Elevation of Privilege | パス処理 | medium | mitigate | `wordfreq/sources.py:34-49` はOS read-only APIのみでshell/権限昇格なし。`tests/test_sources.py:290-361` は実chmod拒否と注入PermissionErrorを分離し原因連鎖/bytes不変。`tests/test_cli.py:358-364` もbytes不変。README例の試験用shell実行はproduction path処理ではない。 | closed |
| T-05-09 | Denial of Service | 大きな通常ファイル | low | accept | 計画はacceptを提案しているが既存SECURITY受容記録も人間の受容証拠もない。`wordfreq/sources.py:43-45` は全件readのままでサイズ制限/streamingなし。`05-03-SUMMARY.md:121` と `05-VALIDATION.md:106` に残留リスク記載。lowはhigh未満。受容を創作せずOPENとして保持する。 | open — below high threshold (non-blocking) |
| T-05-10 | Spoofing | 最後FILEの選択 | medium | mitigate | `wordfreq/__main__.py:82-88,110-118` の単一値storeと解析後の最後FILE取得。`tests/test_cli.py:367-477` は前path stat/open/read禁止spy、最後実取得、非併合、両形式byte oracle。 | closed |
| T-05-11 | Denial of Service | help/特殊名/空値 | high | mitigate | `wordfreq/__main__.py:109-118` の解析/空値検証が取得に先行。`tests/test_cli.py:404-415` はstdinを開いたまま3秒bounded child、`:445-473` はstdin/無効argv禁止取得spy、`:480-533` はhelp無取得とFILE不足優先。 | closed |
| T-05-12 | Repudiation | 案内と証跡 | low | mitigate | `tests/test_cli.py:1094-1098` は自動inventoryを人間承認と明確に分離。`05-04-SUMMARY.md:121-159,180-186` と `05-VALIDATION.md:74-88` に例/回帰の自動証拠と文意pending/flagsを別記。未受容事項の保持という統制の存在を確認し、人間判断は閉鎖していない。 | closed |
| T-05-SC | Tampering | dependency installs | high | mitigate | `pyproject.toml:1-14` は既存build定義、runtime dependencies=[]、dev=[pytest]。phase実装前commit `953ced1be20febc542d94c53bc2ea2f2876e2aa1` 対HEADのpyproject差分なし。`tests/test_cli.py:1033-1039` が依存定義をassert。全SUMMARYのinstallなし報告を確認し、本監査もinstall/ビルド/架空registry監査なし。環境全体のpackage provenance監査は主張しない。 | closed |

*Severity: critical > high > medium > low。closed 12件、OPEN 1件（low）。high/criticalのOPENは0件。Disposition acceptは計画上の提案であって、受容成立を示さない。*

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---------|------------|-----------|-------------|------|

No accepted risks.

`T-05-09` は未受容。人間による明示的受容または別途承認された緩和までOPENのまま。計画やD-16の範囲制限を人間のリスク受容へ読み替えない。

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-12-03 | 13 | 12 | 1（non-blocking）、0 blocking | Hermes / argonauts-uat-builder、L1 artifact/code/test verification |

### Execution Evidence

- 本監査で実行: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q -p no:cacheprovider` → **603 passed in 27.21s**、終了0、fail/skip/timeoutなし。過去SUMMARYや親の独立実行とは別の今回の出力。
- 新規product/test変更なし、installなし。ASVS L1の登録済み緩和策検証であり、新規脅威を探索する深い監査ではない。
- `05-VALIDATION.md` はvalidated / nyquist_compliant=true / audit gap0を保持。Nyquistの人間承認はpendingのまま。

## Residual Human Judgments / Limitations

- Phase04のhuman_neededおよび4件のpending人間判断は変更しない。
- Phase05のfallback edge3件（REQ-03/04/05）はFLAGGED/unresolved/unclassified、verification=nullのまま。descriptor-less prohibition2件はunverified/flagged=trueのまま。合計5件を受容/再分類しない。
- help/README全文とcanonical spec/D-09〜D-11の文意・視認性の一対一確認はmanual-only/pendingのまま。T-05-02/12のclosedは証跡分離統制の確認であり文意受容ではない。
- T-05-09は低重大度の未受容リスク。ファイル全件メモリ方式の性能/サイズ上限、streaming、対応Python/OS/native Windows、任意device/network FSのopen副作用ゼロや競合排除、通常→別通常ファイルの同一性、公開保証を新設しない。
- phase.complete、次workflowの実行、push/PR/merge、公開、Kanban closeは行わない。

## Sign-Off

- [x] 全脅威に計画上のdispositionと検証状態を記録。
- [x] Accepted Risks Logに受容成立なしと明記。人間のリスク受容は代行していない。
- [x] 閾値付き `threats_open: 0` を確認。全OPENが0という意味ではない。
- [x] `status: verified` は本L1技術検証の範囲だけで設定。

**Approval:** verified 2026-12-03（L1技術検証のみ）。人間のリスク受容・文意確認・要求分類・phase受入はpending。
