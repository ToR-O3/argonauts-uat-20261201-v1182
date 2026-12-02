# 製品PRD更新：rubric・入力reconciliationレビュー

## Verdict

**適合：今回のinitiative能力一覧更新を妨げる所見はなく、指定入力の重要な欠落・矛盾は認めない。** これは文書の判定であり、Phase 05の`human_needed`・7件pendingとPhase 04の既存4件pendingの受容、機能試験の再実行、工程全体の受入を意味しない。

### 優先する修正

必須修正はない。件数を満たすための修正は作らず、後続で維持すべき境界を示す。

1. FR-7〜FR-9は能力の存在の記録にとどめ、詳細な引数・行規則・失敗動作を製品PRDへ重複定義しない。
2. 試験合格と人間受容を分離し、両フェーズのpendingを解除しない。
3. 製品判断が変わらない限り、元記録の保留を製品OQとして重複起票しない。

## 読解対象と方法

以下をツールで全文読解した。

- 対象：`_bmad-output/product/prd/prd-product.md`（以下、製品PRD）。
- 同フォルダの`.memlog.md`、`.template.md`、更新前の`review-rubric.md`。
- 指定入力：`_bmad-output/initiative-r-f410a419/prd/prd-r-f410a419.md`（以下、除外変更PRD）、`_bmad/custom/facilitate-templates/argonauts-line-open-questions.md`、製品PRD自身。
- 補助根拠：Git HEADの製品PRD全文と作業差分、現行`wordfreq/__main__.py`、`README.md`、`openspec/specs/word-exclusion/spec.md`。
- 状態根拠：`.planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/`の`05-VERIFICATION.md`・`05-UAT.md`と、`.planning/phases/04-r-99801ac1-wordfreq-version-wordfreq-0-1-0-1-pyproject-toml/`の`04-VERIFICATION.md`・`04-UAT.md`。

評価は`bmad-facilitate/references/rubric-planning.md`の5観点と、保存済み`.template.md`のinitiative高度・done whenに限定した。strong／adequate／thin／brokenは今回の受入試験用能力台帳という目的に対する評価であり、市場企画や公開製品の準備度ではない。

## Rubric評価

| 観点 | 評価 | 根拠・場所 | 所見の重大度／修正 |
|---|---|---|---|
| Decision-ready | strong | 製品PRD L28–46、L94–98、L118–129。既存能力を記録し、実利用企画に広げないという主題が明確。OQ-1〜OQ-3の回答を保持し、新規の優先順位・リリース判断をしていない。 | 問題なし／不要。 |
| Earned | strong | L32、L42、L59–80、L88–92。除外・help・READMEの追加は除外変更PRDと現物に根拠がある。架空の人物・市場・汎用NFRを補っていない。省略節の理由は.memlog.md L10、L14に残る。 | 問題なし／不要。 |
| Testable | strong | L66–76、L100–108。各FRには能力高度で確認できる結果がある。FR-7は除外語のない結果、FR-8はhelpの用途・指定方法、FR-9はREADMEからの利用方法確認。具体的な試験・維持指標と境界条件は下位文書へ接続する。 | 問題なし／不要。文意の人間受容は未完了のままであり、本評価は代行しない。 |
| Honest scope | strong | L64、L78–86、L88–112。機能存在・文書検査・動作検証・人間受容を分離し、詳細仕様と未承認保証を増やしていない。Phase 05とPhase 04の未受容事項を明示する。 | 問題なし／不要。 |
| Usable downstream | strong | L44–80、L84–86、L104–108、L126–129。用途から全能力へ対応でき、用語と製品IDが一貫する。版変更PRDと除外変更PRDの参照を区別し、詳細化先の正本パスもある。 | 問題なし／不要。外部PRDの番号は製品内で再定義しない。 |

## 指定入力ごとのreconciliation

### 1. 除外変更PRD

| 入力の内容 | 製品PRDへの反映 | 欠落・矛盾の判定 |
|---|---|---|
| 受入試験実施者が元テキストを編集せず除外する価値（Vision、Users and journeys） | Vision L36と利用手順L46に反映。 | 重要な欠落なし。実利用向け企画へ転換していない。 |
| FR-101：ファイルによる除外 | FR-7 L74。入力側の指定語`--exclude FILE`は下位PRD・現行CLI・正本仕様に保持される。 | 能力の欠落なし。製品高度で細かな引数構文を再記述しないのは意図した委譲。 |
| FR-102：helpの用途・指定方法 | FR-8 L75と利用手順L46。 | 欠落なし。 |
| FR-103：READMEの使い方 | FR-9 L76と利用手順L46。 | 欠落なし。 |
| RULE-101：1行1語、空行・コメント、既存と同じcasefold正規化 | 用語L59–60とRules節への参照L80。 | 詳細を省略しているが参照で保持。単純なlowerへの変更や別の照合規則は追加していない。 |
| RULE-102：不存在時の案内・終了2 | Rules節への参照L80。 | 製品能力台帳での不記載は欠落ではなく下位委譲。競合する終了コードを新設していない。 |
| SM-101と対になるSM-102：追加機能確認と除外省略時の既存FR-1〜FR-4維持 | Success metrics L108から同節を参照し、既存利用を悪化させない指標を明記。 | 欠落なし。 |
| Non-goals、Change boundary、Review handoffの未確定詳細 | 製品PRD L80、L86、L90–98、L112で境界を維持し、Review handoffと正本仕様へ接続。 | 下位の詳細・候補案を新たな製品判断として採択していない。 |

**時間差の照合：** 除外変更PRDのSM-101/102は作成時点の「実装前・未測定」を述べ、製品PRD L108は実装後報告を引用している。参照報告の時点を明示しているため矛盾ではなく、変更PRD自体の確定を動作合格へ読み替えてもいない。

### 2. 未決表カスタムテンプレート

- 製品PRD L126–129は最終節に`Open questions`を置き、指定の`ID | 問い | 選択肢 | 推奨 | 止まる物`の5列を維持する。
- 新規の製品判断がないためデータ行はない。空でも表を残す要件に適合し、作成者向けコメントは本文に混入していない。
- 選択肢の連番・推奨の番号・既存要求IDという行内規則は、新規行がないため非該当。決定済みOQの記録は別節で保持する。
- 欠落・矛盾なし。既存フェーズのpendingをこの表へ移し替えない。

### 3. 製品PRD自身と更新前HEAD

- Git差分でFR-1〜FR-6の各行、RULE-1〜RULE-3、OQ-1〜OQ-3の決定行が変更されていないことを確認した。削除・再割当・意味の変更はない。
- OQ-1の受入試験用の位置付け、OQ-2の実施者、OQ-3の既存能力検証を、Vision・Users and journeys・Success metricsが引き続き採用している。
- 追加はFR-7〜FR-9と対応する価値・利用手順・用語・参照・検証状態。目次とMVP scopeもFR-1〜FR-9へ整合している。
- 版表示の参照先は従来のr-99801ac1、除外機能の参照先はr-f410a419と明示され、同名の外部要求番号を混同していない。
- Assumptionsの「未確認の仮定はない」は製品判断の仮定についての記述である。Success metricsが機能受入の保留を別に明示しており、未受容事項がないとの主張にはしていない。
- 内部整合上の重要な欠落・矛盾なし。

### 4. 保存済みtemplate・memlog

- `.template.md` L29のinitiative高度に従い、能力と確認結果を記載し、境界条件・内部設計・実装手順を下位へ残している。
- `.memlog.md` L13–14の「FR-1〜6、RULE-1〜3、OQ-1〜3保持」「FR-7〜9追加」「Phase 05とPhase 04の未受容を分離」「新規未決なし」は対象文書と整合する。
- L12の旧レビュー記録は前回の版表示更新についての履歴であり、今回の除外追加の証拠へ流用しない。
- 追加のAI・UI・組織・規制・SLO等の節やHTMLを作らない理由は既存記録にある。今回の能力台帳に該当しない項目を埋める必要はない。

## Done when確認

| 保存済みtemplateの完了基準 | 判定と根拠 |
|---|---|
| 全FRが高度に応じて確認でき、必要性に対応する | 適合。FR-1〜FR-6は既存検証用途、FR-7〜FR-9は除外とその利用案内に対応し、各行に確認結果がある。 |
| 製品が必要な利用手順にFRがある | 適合。ファイル取得・集計・選択・出力・版確認・help・除外・README案内をL44–46で全て対応付けている。 |
| Non-goalsと対象外が明確 | 適合。新機能実装・市場企画・公開計画・未承認保証へ広げない。 |
| 成功指標と対になる維持指標 | 適合。除外変更PRDのSuccess metricsへの参照により、追加能力の確認と除外省略時の既存利用維持を両立する。事業指標を創作する必要はない。 |
| 製品に合う形・高度・長さ | 適合。単一CLIの受入試験用能力記録として能力中心の形を保つ。架空の人物体験や実装仕様で膨らませていない。 |
| ユーザーの決定を保持し、節を埋めるために創作しない | 保存記録と差分の範囲で適合。OQ-1〜OQ-3の選択・日付を継承しており、新しい依頼者判断は見当たらない。本人の再確認をこのレビューで代行したとは主張しない。 |

## 未受容状態の照合

- **Phase 05：** `05-VERIFICATION.md`の最終判定は`human_needed`、13/15項目確認、独立試験609件合格という報告。`05-UAT.md`のH-05-01〜H-05-07はすべてpendingで、Summaryもtotal 7／passed 0／pending 7。案内文意2件、要求分類3件、禁止事項2件という製品PRD L108の内訳と一致する。
- **Phase 04：** `04-VERIFICATION.md`の26/26項目確認は人間受容とは別。`04-UAT.md`は分類・help要求2件と保証範囲・POSIX/CRLF証拠2件をpendingで保持し、Summaryもtotal 4／passed 0／pending 4。製品PRD L106、L108と一致する。
- 両フェーズの保留は元の検証・UAT記録で管理する。能力一覧更新だけで受容・分類解決・保証承認を行わず、新規製品OQを重複起票する必要はない。
- 正本仕様とREADME/helpの現物の存在は確認したが、案内文意の明示的な人間受容、Python/OS対応保証、native Windows実測、性能・公開保証を成立させる証拠とはしない。

## 実行確認と留保

- 公式`check_ids.py`を製品PRDに実行し、exit 0。undefined・duplicate・withdrawnは空、目次のmissing・stale・out_of_orderも空。`UTF-8`はunknown_prefixとして報告されたが、文字符号化名であって要求IDの欠落ではない。
- 対象PRD・memlog・templateへの`git diff --check`はexit 0。
- `hermes argonauts line check`、機能試験、人間UATは本レビューでは実行していない。文書検査全体や機能受入の合格を主張しない。
- 補助的な広域skill探索は工程scope guardに拒否された。拒否後は指定入口`bmad-agent-pm`と`bmad-facilitate`のrubricを直接読み、探索範囲の迂回・設定変更はしていない。指定入力の読解に欠落はない。
- 開始時のGit状態には許可先外の既存変更・削除・未追跡ファイルがあるため、これらの原因を今回の更新へ帰属しない。
- 本レビューで編集したのはこの`review-rubric.md`のみ。製品PRD、memlog、template、変更要求、正本仕様、コード、試験、UAT、承認記録は変更していない。
