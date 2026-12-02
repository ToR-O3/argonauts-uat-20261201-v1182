# 短語機能・現行コードと更新製品spineの入力突合

## 結論

更新製品spineへの短語機能の取り込みについて、今回の照合範囲で**新たな欠落・矛盾は認めない**。固定長選別の所有・接続、既存除外FILEとの併用、G2の限定上書き、A1/OQ-4と人間確認待ちの区別が反映されている。

ただし、**公開仕様の省略形原文のずれは未解消**であり、**A1は未確認、UATの6項目は全てpending**のまま。これは整合修正済み・受入完了という判定ではない。

## 対象・方法・境界

- 主対象：`_bmad-output/product/architecture-product/architecture-product.md`（以下「製品spine」）。
- 突合入力：短語feature spine、`openspec/specs/short-word-filter/spec.md`、Phase06のCONTEXT / SOURCE-AUDIT / VERIFICATION / UAT、`wordfreq/__main__.py`・`aggregator.py`・`tokenizer.py`、`pyproject.toml`、`tests/test_cli.py`。
- 補助照合：製品PRDのOQ-4、短語PRDのAssumptionsと個別回答、`wordfreq/formatters.py`。
- 文書・コード・試験定義の読取りによる突合。新しい機能試験・全回帰試験・公式freshness照会は実行していない。保存済みVERIFICATIONの数値を今回の実行結果に転用しない。
- 本レビューだけを作成し、製品spine・公開仕様・コード・試験・計画・受容状態は変更しない。Kanban操作は行わない。

## 入力別の突合

| 入力・論点 | 根拠 | 製品spineへの反映・判定 |
| --- | --- | --- |
| feature AD-101：正規化済み語の固定長・純粋な選別 | feature spine:47–51、`aggregator.py:7–11` | 製品AD-7:111–117。`Iterable[str] → Iterator[str]`、`len(token) >= 2`、遅延・単一走査、値・順序・重複保持と追加正規化禁止を保持。 |
| feature AD-102：任意切替とCLI単一所有 | feature spine:63–67、`__main__.py:73–95,115–139` | 製品AD-7:113–119。`store_true` / `default=False`、単一parser、有効時だけ選別、未指定時は直接計数。既存版先行走査は別途維持。 |
| 語抽出・casefold後の文字数 | 公開仕様:31–59、`tokenizer.py:6–22`、`aggregator.py:7–11` | 製品AD-2:77–78、AD-7:113,117。Unicode `\w+` → casefold → コードポイント長の順で一致。casefold後の再抽出やNFC/NFKCは追加されていない。 |
| 数字・混在語・数表記の断片 | 公開仕様:61–77、`tests/test_cli.py:471–511` | 製品AD-7:113–117、能力表FR-11:160。数字専用判定・数値化なしで同条件を適用。`2026`等の表記保持・全出現の計数と一致。 |
| FILE併用・既存計数API | CONTEXT D-08、SOURCE-AUDIT:36,83、`aggregator.py:14–18`、`__main__.py:121–136` | 製品AD-2:75–79、AD-6:107、AD-7:113。正規化済み`excluded`を第二引数で渡し、一引数APIの既定空集合も維持。短語選別でFILE除外を失っていない。 |
| top・順序・text/JSON・空結果 | 公開仕様:79–103、`aggregator.py:21–23`、`formatters.py:5–13`、`tests/test_cli.py:514–585` | 製品AD-2:79–83、AD-7:113とfeature参照:117。選別→計数→top→共通整形、件数降順/語昇順、ASCII escapeと末尾改行、空結果を保持。詳細シナリオを製品側に重複列挙しないことは欠落ではない。 |
| 引数・失敗・取得順とhelp | 公開仕様:105–155、CONTEXT D-05/06、`__main__.py:89–94,115–138`、`tests/test_cli.py:31–238,241–369` | 製品AD-3:89、AD-6:107、AD-7:117–119。引数検査→除外取得/正規化→本文取得、本文失敗1・FILE/引数失敗2を区別。helpの詳細優先関係はfeature AD-102と規約への委譲で保持。明瞭さの受容は別にpending。 |
| CONTEXT D-07 / G2 | CONTEXT:33–37、SOURCE-AUDIT:7,35,57、VERIFICATION:120,247、`tests/test_cli.py:245–336` | 製品AD-7:119。完全一致`--exclude FILE`優先、曖昧prefix終了2、一意`--exclude-s`を標準argparseで許容。alias追加・`allow_abbrev`無効化・既存option改称はない。上書きは旧省略形期待だけに限定。 |
| SOURCE-AUDITの計画時点と後続実績 | SOURCE-AUDIT:3,127–143、VERIFICATION:81–96,108–123 | 製品:190–192。計画時の「新設予定」「試験未実行」は当時の記録であり、現行API確認と後続保存報告を分けている。SOURCE-AUDITのCOVEREDを受容済みとは扱っていない。 |
| 技術・依存・対象外 | `pyproject.toml:1–14`、CONTEXT D-09 / Deferred、SOURCE-AUDIT:42,46 | 製品Technology Baseline:140、Deferred:167–170。0.1.0、実行依存なし、setuptools/pytest未固定を一致確認。可変閾値・数字切替・README短語案内等を新要求にしていない。新しいOS/Python保証もない。 |
| A1とOQ-4 | feature spine:115–117、短語PRD:94,101–102、製品PRD:129,143、VERIFICATION:55–57,240,247 | 製品AD-7:115、OQ-4:188、引継ぎ:192。任意指定・未指定互換の採用判断だけが未確認。固定2文字・数字算入の個別回答を取り消さず、G2やI1をA1承認に転用しない。AD-7に`[ADOPTED]`を付していない。 |
| 動作報告と6人間項目 | VERIFICATION:4–5,54–72,96,106、UAT:19–49 | 製品:192。保存報告の動作10/10と最終`human_needed`を区別。A1、E-06-01/02、P-06-01/02、help/診断明瞭さの6項目を対応付け、全pendingを保持。UATの`result: [pending]`は内容検索でも6件。 |

## 残る指摘・制約（新規欠落とは区別）

### 公開仕様の省略形原文は現行コードと一致しない

- **場所：** `openspec/specs/short-word-filter/spec.md:27–29`、製品spine:119,190。
- **条件：** 公開仕様だけを読めば、`--exclude` / `--ex`が短語切替の成功aliasだと解釈される。
- **現行契約：** CONTEXT D-07とVERIFICATION:247の保存済みG2による限定上書きを適用する。完全一致`--exclude FILE`は既存FILE機能、曖昧prefixは終了2。現行parserと試験定義はこれに一致する。
- **影響・引継ぎ：** 公開原文の単独利用には誤解の余地が残る。製品spineはずれと読み替え範囲を明記しており、取り込み漏れではない。本レビューで公開原文を修正せず、解消済みとしない。

### 下位入力には旧change参照・設計当時の時制が残る

- **場所：** feature spine:16–17,84,119、CONTEXT:55、SOURCE-AUDIT:3,50,143、VERIFICATION:6。
- **条件：** archive前パスや「新設予定」「未実行」を現在の唯一の参照・状態として利用した場合。
- **製品側の扱い：** sources:34–40と本文:190が現行公開仕様・保存版を明示し、設計当時の記録と現行実装を区別している。
- **影響・引継ぎ：** 下位文書単独では旧参照や時制の読み違いが起こり得る。下位入力の参照保守は未実施のままであり、今回の製品取り込みにより下位文書まで修正済みとはしない。

### 人間受容と現在の検証freshnessは認定しない

- **場所：** 製品spine:188–192、VERIFICATION:54–72,247–255、UAT:19–56。
- **条件：** 動作10/10、G2回答、I1のmanual-only処置、あるいは今回の読解結果を受容完了・現在freshの根拠にした場合。
- **維持する境界：** A1/OQ-4は未確認、edge2件はunclassified/unresolved、禁止事項2件はunverified/flagged、UAT6件はpending。既存Phase04/05の人間待ちも解除しない。
- **影響・引継ぎ：** 製品spineは受入時の公式freshness再照会を要求しており、今回その状態を確定していない。文書の整合確認は人の明示判断も機能試験の再実行も代替しない。

## レビュー結果の適用範囲

製品spineに追加の修正要求はない。既知の原文ずれ・旧参照・未受容事項は上記のまま可視化して引き継ぐ。検証報告やUATを更新せず、本書を機能合格・文書採用・Phase完了・公開仕様修正の証拠とは扱わない。
