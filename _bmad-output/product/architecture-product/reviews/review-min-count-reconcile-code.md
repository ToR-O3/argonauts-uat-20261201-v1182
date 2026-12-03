# 最小出現回数・製品spine入力突合レビュー

## Verdict

**PASS（静的突合の範囲）**。反映漏れ・矛盾として修正を要する指摘はない。機能試験合格・人間受容・verificationの現在のfreshnessを認定する判定ではない。

対象は `_bmad-output/product/architecture-product/architecture-product.md`。指定されたfeature spine、CLI、aggregator、README、パッケージ定義、公開OpenSpec、Phase07のVERIFICATION/UATを読解し、製品spineのHEAD対作業木差分も照合した。

## 照合結果

| 観点 | 製品spineの反映箇所 | 入力根拠・結果 |
| --- | --- | --- |
| 頻度選別の責務・API・包含境界・非破壊 | AD-2:84–86、AD-8:131 | feature AD-101:50、`wordfreq/aggregator.py:21–28`。`>=`による新Counter、元件数保持、選別後top、同数時語昇順が一致。空入力・全件除外も記載あり。 |
| 短語・除外との合成、省略時1、形式共通 | AD-7:119、AD-8:131 | `wordfreq/__main__.py:128–146`。任意短語選別→除外集合付き計数→頻度選別→top→共通formatter。省略時もfilter_countsを通し、既存計数APIを維持する。 |
| 引数・失敗・優先順・help | AD-8:133–135 | feature AD-102:56、`wordfreq/__main__.py:73–100,120–139`、公開仕様:41–143,171–191。同一parserのint/default/store、top→min_count→空FILE→除外取得→入力取得、下限診断・終了2が一致。数値表記・省略形・反復・help照合の詳細は下位契約へ明示委譲されており、上位での全文再掲は不要。 |
| READMEの契約 | AD-8:133–135、FR-16:181 | feature AD-103:62、`README.md:64–94`、公開仕様:193–205。英語Usage、包含・既定・下限・top前適用、原文コマンド、期待出力、既存sample保護と成否によらない自作sample削除を反映。今回は例を実行せず、bytes完全一致の再試験も行っていない。 |
| 公開正本と設計当時の記録 | sources:41–45、AD-8:135 | 現行 `openspec/specs/minimum-count-filter/spec.md` を直接参照。feature spine:15,31,112の旧change参照・Usage新設対象という記述は、設計当時の記録として扱う限定があり、現在の欠落と取り違えていない。 |
| 技術基盤 | Technology Baseline:156 | `pyproject.toml:1–14` の0.1.0、実行依存なし、setuptools>=61、pytest未固定、packages指定と一致。対応Python/OS保証を新設していない。 |
| 能力の割当 | scope/binds、AD-8、Capability Map:178–181 | feature FR-101〜104の責務を製品FR-13〜16へ対応付け、下位番号を置換しないことも明記。 |
| Phase07の未受容 | Open Questions:214–216 | `07-VERIFICATION.md:4–18,64–66,121,161–171` と `07-UAT.md:19–46` に一致。13/13・独立279ケースと親工程1067試験を区別し、human_needed、E-07-01〜04の全4件pendingとunclassified/unresolved/nullを保持。 |
| AD-1〜7・旧未決事項の安定性 | AD-1〜7、Open Questions:198–212 | HEAD差分では番号・既存方針を保持。AD-1〜4のbind範囲、AD-2の段間接続、AD-7のfilter_counts接続のみを新能力に合わせて更新。既存OQ-4、AD-7未採用、Phase04の4件・Phase05の7件・Phase06の6件の未受容記述は削除・受容化されていない。旧phaseの元記録は今回の指定入力に含まれないため、件数の新規認証ではなく既存記述の保持確認とする。 |

## 指摘

```json
[]
```

## 範囲・制約

- 指定のルート直下 `aggregator.py` は存在しない。feature spineとCLIの参照先である `wordfreq/aggregator.py` を実体として照合した。
- 追加の読取り用Pythonコマンドは実行承認ポリシーによりブロックされた。設定変更や迂回は行わず、ファイル読解と成功した `git diff` による静的突合を根拠とした。
- 機能・試験・README例・line check・人間受容・phase完了は実行していない。試験数は既存報告の引用との一致のみを確認した。
- 本レビューだけを新規作成し、製品spine、コード、試験、下位文書、既存作業木の変更には手を加えていない。
