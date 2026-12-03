# Phase 09 — UI Review

**Audited:** 2026-12-04（JST）
**対象:** wordfreq `--percent` の text/json 割合出力
**判定:** NOT APPLICABLE — フロントエンド視覚・操作監査は適用対象外（applicability skip）。CLI補足検証とは区別する。
**Baseline:** UI-SPECなし。公式6-pillar基準の適用可否を追跡ツリー・実装・Phase09の確定境界で確認。
**Screenshots:** not captured（対象フロントエンドなし。撮影試行なし）
**Interaction captures:** off（`workflow.ui_interaction_capture`未設定、既定false）
**Overall:** N/A（数値合計・24/24を作らない）

## 適用可否の根拠

- `09-01-PLAN.md`を最初にread_fileで読み、公式`gsd-ui-auditor`全586行・`ui-review.md`全体、必須参照、全3 PLAN・全3 SUMMARY・CONTEXTを読んだ。これは委譲されたleafによる監査であり、別auditorの追加spawnは行っていない。
- `git ls-files`の全追跡ツリーを確認した。さらにtsx/jsx/css/scss/html/vue/svelte、package.json、components.json、UI-SPECのpathspec照会は空だった。単に「スクリーンショットがない」ことを根拠に合格にはしていない。
- `pyproject.toml:5–14`はPython package `wordfreq`のみ、実行依存は空。`wordfreq/__main__.py:81–113,133–162`はargparseとstdout/stderr、`wordfreq/formatters.py:10–29`はtext/JSON文字列の整形であり、画面・DOM・ブラウザ操作を実装していない。
- `09-CONTEXT.md:45–48,74–76`はCLI所有境界を定めGUIを対象外にする。Phase変更対象は下記4ファイルで、frontend変更はない。従来`07-UI-REVIEW.md`のN/Aも読んだが、その判定の流用ではなく今回の現物で適用可否を確認した。
- `HERMES.md`、`.hermes/HERMES.md`、`.hermes/skills/`、`.agents/skills/`は存在しない。公式`query agent-skills gsd-ui-auditor --skills-only`は空、終了0。

## Pillar Scores

| Pillar | Score | 根拠・所見 |
|---|---|---|
| 1. Copywriting | N/A | frontendのCTA・画面文言なし。CLI helpは`__main__.py:108–112`にあり、別枠で検証。 |
| 2. Visuals | N/A | `__main__.py:159–161`は整形済み文字列のstdout出力。画面・component・icon・視覚階層なし。 |
| 3. Color | N/A | 追跡ツリーにCSS等のfrontend資産なし。配色・accent・contrastを評価する製品画面なし。 |
| 4. Typography | N/A | font family/size/weightの製品定義なし。端末側の字体をアプリの設計として採点しない。 |
| 5. Spacing | N/A | layout・padding・breakpointなし。`formatters.py:13–18,29`のtab/LFはCLI出力契約であり画面spacingではない。 |
| 6. Experience Design | N/A | browserのfocus/hover/loading/disabled等なし。CLI引数・終了・空結果の検証を操作画面の合格へ読み替えない。 |

N/Aは4/4・0/4・合格の代用ではない。採点対象がないため、点数を正当化する架空のfindingも作らない。

## Top 3 Priority Fixes

該当なし。今回の適用可否確認と限定CLI補足検証で、新規の具体的なBLOCKER/WARNINGは検出しなかった。これは製品全体の無欠陥や視覚品質の認定ではない。項目数を埋めるためのGUI新設・UI-SPEC作成・仕様変更を要求しない。

## CLI補足所見・今回の実行証拠

- **文言:** `__main__.py:108–112`は百分率単位、全計数語の出現回数、小数2桁、text/json、未指定時の旧出力を静的説明する。`tests/test_cli.py:288–317`のhelp試験で幅40/120、入力なしhelp、標準解析順、単一%と取得未到達を確認した。人間による理解しやすさの受容ではない。
- **出力:** `formatters.py:5–29`と`tests/test_formatters.py:10–96`を照合。共有整数half-up、text中央列、JSON数値・キー順・ASCII/LF、非破壊、空pairsでhelper未呼出しを今回実行した。`test_percent_tracer_outputs`は両形式と既定textの実CLIを検証する。
- **状態:** `tests/test_cli.py:501–516,713–752`の実CLI/実main試験で、真prefixの取得前拒否と完全形の対照、空入力・語なし・各全除外・正分母の全表示消失を確認。空結果へのGUI向けメッセージ追加はCLI契約に反するため提案しない。

実行コマンド:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_cli.py::test_percent_help tests/test_cli.py::test_percent_tracer_outputs tests/test_cli.py::test_percent_empty_cli tests/test_cli.py::test_percent_argument_tracer tests/test_formatters.py -q -p no:cacheprovider
```

**今回の実結果: `64 passed in 1.82s`、終了0。skip/xfailの表示なし。**

全回帰・distributionは今回未実行。SUMMARY中の過去の全回帰結果を今回の独立実行として流用しない。ソースレビューのclean判定も視覚・操作検証の証拠にはしない。

## 撮影・操作・registryの境界と制限

- CLI-onlyを確認したためlocalhost探索、server起動、ブラウザ起動、Playwright/Chrome導入を行っていない。別アプリのlocalhost応答を対象画面と誤認して撮影しない。「dev serverなしを実測した」とも主張しない。
- スクリーンショット安全ゲートは撮影前必須のまま。今回は撮影自体を適用対象外とし、保存ディレクトリ/.gitignoreを新設しない。将来撮影する場合は対象アプリを同定し、公式git-safeゲートを先に実施する。
- interaction captureは既定off。クリック・入力・focus/hover・console・アクセシビリティのブラウザ検証を実施したとは扱わない。
- components.jsonなし、UI-SPECの第三者registry表なしのためregistry監査の実行条件は不成立。shadcn照会・npx・依存取得は行っていない。
- 公式の数値採点・top3・dev server探索様式はfrontend前提。今回の明示CLI-only制約を優先し、根拠付きapplicability skipとして記録する。視覚監査を完了・合格したという意味ではない。

## 手動確認・受容状態の保持

`09-VALIDATION.md:61–75`のmanual-onlyを全て維持する。

| ID | 維持する状態 |
|---|---|
| E-09-01 | REQ-12、unclassified/unresolved、verification/resolution/reason=null、manual-only |
| E-09-02 | REQ-13、同上 |
| E-09-03 | REQ-14、同上 |
| E-09-04 | REQ-15、同上 |
| E-09-05 | REQ-16、同上 |
| P-09-01 | descriptor-less / unresolved / unverified / flagged / tier=null、割合の意味付けは人の確認待ち |
| P-09-02 | descriptor-less / unresolved / unverified / flagged / tier=null、未承認の保証宣伝は人の確認待ち |

CLIの成功はこれらの分類・解消・人間受容ではない。`07-VERIFICATION.md:4,14–31,161–171`の`human_needed`とE-07-01〜04、旧Phase04〜06の未受容、旧UAT/A1/OQ-4、STATE/ROADMAP記録差分を解除しない。Nyquist認定・要件受容・phase完了も行わない。

## Files Audited

変更対象の現物:

- `wordfreq/__main__.py`（全166行）
- `wordfreq/formatters.py`（全29行）
- `tests/test_cli.py:1–1922`（今回変更のpercent群は31–853。全3428行読了とは主張しない）
- `tests/test_formatters.py`（全138行）

適用可否・境界の参照（変更なし）:

- `pyproject.toml`
- `.planning/config.json`
- 本phaseの`09-01-PLAN.md`, `09-02-PLAN.md`, `09-03-PLAN.md`
- 本phaseの`09-01-SUMMARY.md`, `09-02-SUMMARY.md`, `09-03-SUMMARY.md`
- 本phaseの`09-CONTEXT.md`, `09-SOURCE-AUDIT.md`, `09-VALIDATION.md`
- Phase07の`07-UI-REVIEW.md`, `07-VERIFICATION.md`
- 指定profile内の公式role/workflow、ui-brand、agent-skills-bootstrap、gsd-run-resolver、runtime-aware-dispatch、model-profile-resolution

永続成果物の書込みは本書のみ。製品・試験・仕様・設計・設定・既存dirtyを変更せず、commit、board操作、push/PR/mergeを行わない。
