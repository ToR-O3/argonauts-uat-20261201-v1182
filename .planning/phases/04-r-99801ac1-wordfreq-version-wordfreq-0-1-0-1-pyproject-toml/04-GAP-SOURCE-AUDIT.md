# Phase 04 — WR-01 gap closure source audit

## Scope and authority

対象は04-VERIFICATION.md `gaps[0].missing` の3項だけ。同じ失敗truth 01-T2/01-T3/05-T2をWR-01へ集約した元報告を保持する。旧04-01〜05は実行済みのまま、新規04-06/07だけを追加。ユーザーの `Add more plans` とD-07限定改訂の逐語根拠は04-AD-102-ADDENDUM.mdに保存。元architecture/OpenSpecを改変せず、分類部分だけ追補がsupersedeする。

## Needs / Creates / waves

| Task | Needs | Creates / user result | checkpoint |
|---|---|---|---|
| 04-06-01 | 04-05の実wheel fixture、resolver、04-04の限定承認、AD-102追補 | 同じsourceの実build前後01.02.003 / wheel1.2.3の垂直tracerと限定分類 | 既存回答を消費、新規質問なし |
| 04-06-02 | 同planの分類修正と実build済みsource | 不正/欠落/読取不能TOMLをmetadataで隠さない公開失敗群 | scope変化時のみ停止 |
| 04-07-01 | 04-06の修正とfixture | 実wheel全15破損と正常TOML/egg-info混在の公開fail-closed証拠 | 同上 |
| 04-07-02 | 新規全群と既存全suite | 実合格記録と未解決manual-only判断の分離 | 新規の判定を代行しない |

04-05 wave4 → 04-06 wave5 → 04-07 wave6。distribution試験ファイルを共有するので同wave並列は不可。循環/前方依存なし。SUMMARY参照はfixture・resolver・信頼承認を実際に消費するものだけ。各task最大3変更files、各plan2tasks、単一resolver契約のconcern。将来生成SUMMARYは依存成果物として明記し、現存入力と混同しない。

## Goal-backward multi-source audit

COVEREDは計画への割当であり実行合格ではない。過去に実装された部分は維持先と再実行taskを併記する。

| SOURCE | ID | Feature / constraint | Coverage | Status |
|---|---|---|---|---|
| GOAL | Phase4 | wordfreq --version、0.1.0の1行、TOML一致、help、追加試験、併用 | 04-06-01/02修正＋04-07-02全回帰 | COVERED |
| REQ | REQ-01 / FR-101 | 版確認、RULE-101/102、SM-101 | 04-06全task、04-07-01/02 | COVERED |
| REQ | REQ-02 / FR-102 | helpの選択肢と用途、SM-102 | 実装済み04-02、04-07-02で再実行 | COVERED |
| CONTEXT | D-01 | helpから方法を知り入力不要 | 04-07-02、既存CLI群 | COVERED |
| CONTEXT | D-02 | UTF-8/半角空白/LF/三値 | 04-06-01、04-07-02 | COVERED |
| CONTEXT | D-03 | 完全一致/終端/重複/未対応形 | 実装済み04-02、04-07-02 | COVERED |
| CONTEXT | D-04 | 全argv順序非依存/入力禁止/FIFO | 実装済み04-02、04-07-02 | COVERED |
| CONTEXT | D-05 | 静的長短help/遅延取得 | 実装済み04-02、04-07-02 | COVERED |
| CONTEXT | D-06 | 固定root静的TOML未正規化/失敗 | 04-06-01/02、04-07-02 | COVERED |
| CONTEXT | D-07 amended | 限定egg-info分類、通常wheel所有検証/fail-closed、resolver単一所有 | 追補、04-06-01/02、04-07-01 | COVERED |
| CONTEXT | D-08 | stdout空/取得診断1行/1、別配布代替なし | 04-06-02、04-07-01 | COVERED |
| CONTEXT | D-09 | binary write/flush/終了/EPIPE | 実装済み04-03、04-07-02 | COVERED |
| CONTEXT | D-10 | 全旧動作/一意省略形/段間非混入 | 既存実装非変更、04-07-02全suite | COVERED |
| CONTEXT | D-11 | source/wheel実CLI、bytes、異cwd/別配布、権限/stream/pipe/FIFO | 04-06全task、04-07全task | COVERED |
| CONTEXT | D-12 | Windows証拠種別、追加全要求＋既存の実合格 | 04-07-02、4人間flagは未解決保持 | COVERED |
| CONTEXT | D-13 | 標準lib/既存setuptools wheel、0.1.0/build/runtime依存/保証の非変更 | 全新task、既存限定承認precondition | COVERED |
| RESEARCH | responsibility map / patterns1-4 | argv/出力CLI、取得resolver、既存段は非変更 | 04-06-01/02、04-07-02 | COVERED |
| RESEARCH | source/wheel classification / pitfalls3,8 | TOML存在を分類に使わず通常所有検証失敗はfallbackしない | 追補が旧分類だけsupersede、04-06-01、04-07-01 | COVERED |
| RESEARCH | Don't Hand-Roll | tomllib/metadata/std subprocess/backend oracle、独自正規化なし | 04-06-01/02、04-07-01 | COVERED |
| RESEARCH | argv pitfalls1,2 | stock version action/全省略無効化を避ける | 現在の先行走査を非変更、04-07-02 | COVERED |
| RESEARCH | output pitfalls4,5,6 | bytes/flush/shutdown/競合なし実pipe | 実装済み04-03、04-07-02 | COVERED |
| RESEARCH | permission/FIFO pitfall7 | chmodに依存しないPermissionError、有限timeout | 04-06-02、04-07-02 | COVERED |
| RESEARCH | environment/pitfall9 | pip環境取り違え防止、sys.executable/uv、tmp build | 既存fixtureを維持、04-06/07 precondition | COVERED |
| RESEARCH | Package Legitimacy Audit | setuptools SUS unknown-downloads、公式取得元、人の限定承認 | 04-04-SUMMARY/VALIDATIONを再利用、全新task precondition | COVERED |
| RESEARCH | A1 / open questions | 実wheel成功を仮定やモックで置換しない | 04-05の実証は歴史、新群は実build必須 | COVERED |
| RESEARCH | validation architecture/Wave0 | 新対象先に作成、0件/skipを合格にしない、全suite/件数/時間 | 04-06のRED→GREEN、04-07全gate | COVERED |
| RESEARCH | security | ASVS1、高以上block、所有/偽成功/出力注入/漏洩/DoS/供給元 | 新PLAN threat T-04-10〜13/SC、既存群も全再実行 | COVERED |
| GAP | missing1 | source生成物と通常wheelの具体的分類 | 追補6手順、04-06-01 | COVERED |
| GAP | missing2 | 同じsourceのbuild後01.02.003 / wheel1.2.3 | 04-06-01 tracer、04-07-02 | COVERED |
| GAP | missing3 | build後source欠落/不正/dynamic等、真のwheel破損fail-closed | 04-06-02、04-07-01/02 | COVERED |

canonical OpenSpec全scenarioは既存04-01〜05の対応を保持し、新source-build状態だけを上記へ追加。FR-1〜4、親AD-1〜4、AD-101/103/104は非変更で全suite再実行。source/wheel分類の変更は人の限定承認範囲のみ。

除外はCONTEXTのDeferredのみ（新サポート表、固定、CI、新配布形式、公開方式、GUI/サービス/DB/認証/外部接続/キャッシュ）。今回必要なsource/通常wheel/全追加要求試験は除外しない。未計画機能項目なし。4 manual-only flagは機能の除外でも受容でもなく、未解決の人間判断としてそのまま引き継ぐ。

## Probes / discovery / static validation evidence

- 最初にCONTEXT全文、その次にinstalled gsd-planner全文をread。指定references、canonical PRD/spec/feature/product architecture、現物source/test、全既存PLAN/SUMMARY、RESEARCH/PATTERNS/VALIDATION/VERIFICATIONを読んだ。統合PRDは未追跡入力なので将来planの恒久sourceはtracked canonical原本を使用する。
- `query init.plan-phase 04`: Executed、plan_count5、REQ-01/02、commit_docs=true。`query state.load`: gaps_found/WR-01、5実行済み、4人間flag未検証。`query agent-skills gsd-planner --skills-only`: 成功・空。`query history-digest`: 関連はphase04だけなので全5SUMMARYを全文読んだ。
- Level0: 新依存/新形式なし、既存resolverと実wheel fixtureを再利用。git ls-filesで全既存参照source/test/canonical原本をtracked確認。runtime mirrorを参照先にしない。HERMES.md/.hermes/HERMES.md/.hermes/skills/.agents/skills/コードベースmapは存在チェックで不在。`graphify status`: disabled。有効化しない。
- `query estimate-calibration`: factor1、sample_count0、confidence low。06 raw24000、07 raw17000にfactorを乗じる。confidenceはこの実結果を使用し自己評価しない。
- installed `loop render-hooks plan:pre --raw`を読んだ。API detectorへ全旧PLAN本文＋新PLAN全文（git diff --no-indexで取得）＋ROADMAP当phase節を渡した実結果はdetected=true、skippedなし、signal integration/api。既存04-01内の検出説明がsignalのsnippet。製品はローカルresolver/CLI/filesystemだけで外部機能接続なし。既存COVERAGE.mdの理由付き `No external API integration:` 宣言が同scopeを引き続き正確に表すため維持し、存在しないcapabilityを創作しない。
- `query assumption-delta scan 04 --json`: detected=false、signals=[]、skippedではない。advisory checkpoint非発火。ORM pathsをCONTEXT/RESEARCH/全PLAN含むphase文書で検索し一致0。DB/schema pushは非適用。AI/UI goalなし。researchは--gaps指定と既存結果により再起動しない。
- 現物versioning/distribution testのsignatureをreadで確認。`command -v python3/uv/bash/timeout`全解決。正確な4 automated bodyをstdinとして `bash -n`へ与えてexit0。shell構文だけの証拠で、未来のpytest動作の検証ではない。
- 既存2targetのcollect-only: 88 tests collected in 0.04s、exit0。全tests collect-only: 325 tests collected in 0.11s、exit0。PYTHONDONTWRITEBYTECODE=1、PYTEST_DISABLE_PLUGIN_AUTOLOAD=1、no:cacheprovider。fixture/body/build/installなし。新test名は未作成なので明示UNVALIDATABLE。実装/試験body/導入を計画時に行わない。
- 新06/07の `frontmatter.validate --schema plan-gap-closure`: 両方valid=true、missing/invalidValue空。`verify.plan-structure`: 両方valid=true、errors/warnings空、task_count2。両fileは閉じたoutput要素で完結、継続sentinelなし。
- 複合コマンド中のinline Pythonによる存在確認はscript-execution guardに実行前拒否された。設定を変えず、以後通常のtest存在チェックとread/searchを使用。graphifyは単独queryで実行済み。拒否を成功証拠にしていない。

## Unresolved flags — no acceptance / override

E-04-01/REQ-01、E-04-02/REQ-02: category unclassified、status unresolved、verification/resolution/reason=null、probe `unclassified — review manually`。coverage applicable2/resolved0/unresolved2/unclassified2。分類根拠を新試験でbackstopへ変更しない。

descriptor-less prohibition 2件（helpを新Python/OS保証や公開配布保証へ広げない、POSIX/CRLF再現をnative Windows実測と称さない）はmanual-only/flagged-unverifiedのまま。新check_kind/target/fixtureは創作しない。既存回答を再質問せず、人の判断をモデルが選ばない。計画完成はWR-01解決、14/17の変更、nyquist green、REQ完了、phase/board完了ではない。
