# 入力・条件の照合結果

## 結論

指定された `inputs.json`、`learnings.json`、`conditions.txt` をPRDに照合した結果、要求・条件の実質的な取りこぼしは認めない。`inputs.json` が参照する依頼文・親製品PRDも全文確認した。PRDは変更していない。

分母と小数桁数は未決のまま、PRDのOpen questions表に保持されている。推奨を承認済みと扱っていないため、headlessで回答を補う必要はない。文書検査の合格は機能実装・動作検証の合格を意味しない。

## 入力の照合

対象PRD: `prd-r-a42f35be.md`。行番号は照合時点。

| 入力・要素 | PRDの対応箇所 | 判定 |
|---|---|---|
| inputs.json: request参照 | Document purpose（29行）、依頼内容はFR-101〜FR-105等に反映 | 落ちなし |
| 依頼: 各単語への割合表示を選べる | FR-101〜FR-103（60〜62行） | 落ちなし |
| 依頼: textとjsonの両形式 | FR-102・FR-103、MVP scope（74行） | 落ちなし。片方を後回しにしていない |
| 依頼: 未指定時は現状の出力を維持 | FR-104（63行）、SM-102（83行） | 落ちなし |
| 依頼: helpに説明追加 | FR-105（64行） | 落ちなし |
| 依頼: 試験追加 | MVP scope（74行）、SM-101・SM-102、Developer experience（95行） | 落ちなし。実施済みとの主張なし |
| 依頼: 分母が未決 | Glossary、Assumptions、OQ-101（109行） | 元の2候補を保持。推奨は未承認 |
| 依頼: 小数桁数が未決 | Assumptions、OQ-102（110行） | 未決を保持。0〜3桁の候補と2桁推奨は作成者の提案と明示 |
| inputs.json: product参照 | Document purpose（29〜31行）、Users and journeys、Non-goals等 | 親の受入試験用途・利用者、既存能力、推測を承認済みとしない規則を継承。親要求の再定義なし |
| 親製品PRDの詳細化境界 | Non-goals（70行）、Developer experience（95行） | 境界・失敗時詳細を次工程へ引き継いでおり、RULE-3の趣旨と整合。RULE-3の直接引用はないが実質的な欠落ではない |
| inputs.json: specsが空配列 | Document purposeの入力一覧 | 別仕様の取り込み漏れなし |
| inputs.json: UJ・FR・RULE・SM・OQは各101〜200 | FR-101〜FR-105、SM-101〜SM-102、OQ-101〜OQ-102 | 新規定義は割当内。UJ・RULEの新設は必須とされていない |
| inputs.json: languageがja | PRD本文・要求・未決表 | 日本語。英語の節名や形式名は条件違反ではない |
| learnings.json: 空配列 | Document purpose（29行） | 追加学習事項なしと明記。反映すべき項目なし |

依頼文には独自の要求番号がないため、`r-xxxxxxxx/FR-1`形式で引用すべき元番号はない。親のFR-2・FR-3・FR-4、RULE-1・RULE-2は親文書の番号として引用している。

## 条件の照合

`hermes argonauts line check` の実行結果は終了コード0。C1〜C6とskill_readsのすべてが `errors: []`、`pending: []` だった。

| 条件 | 目視・実行による確認 | 結果 |
|---|---|---|
| C1: 公式ID検査、未定義・重複・撤回済み・目次、既知の未知接頭辞 | line checkでエラーなし。親参照を含む検査はこの結果を採用 | 適合 |
| C2: frontmatterと状態・日付の保持 | title、template: prd、status: draft、created/updated: 2026-12-03を保持。今回PRDを更新していない | 適合 |
| C3: ID割当、再定義禁止、引用 | 新規IDは割当内。親IDは引用のみ。依頼文に番号はない | 適合（warn項目も指摘なし） |
| C4: 未決表の列・一意なOQ・選択肢・推奨・阻害要求 | Open questionsに指定5列の表が1つ。OQ-101は選択肢1〜2・推奨1、OQ-102は1〜4・推奨3。双方の阻害先FR-102・FR-103・FR-105は実在 | 適合 |
| C5: 書きかけ印・ひな形説明の除去 | PRD本文に該当する残留なし。line checkも指摘なし | 適合 |
| C6: Git変更の許可先 | 今回の成果物は許可フォルダ内の本報告だけ。PRD・コード・試験・親文書は修正していない | 適合 |
| skill_reads: 定義との照合 | bmad-agent-pmを入口として読み、bmad-facilitateを参照。bmad-agent-poとhermes-agentの読込はパート定義外として拒否され、内容は取得していない。line checkは指摘なし | 入口外の試行を本表に記録。許可された入口に従って実施 |
| FRの粒度 | FR-101〜FR-105はいずれも利用者・能力・確認可能な結果を記述。境界・失敗時詳細は本文で次工程へ移している | 適合 |

### 検査の解釈上の注意

公式 `check_ids.py` を対象PRDだけに直接実行すると、親文書側に定義されたFR-2・FR-3・FR-4を `undefined`、RULE-1・RULE-2を `unknown_prefix` と報告した。重複・撤回済み・目次の指摘はなかった。これは単独ファイル検査の結果であり、親文書で各定義の実在を確認したうえで、条件の正式な入口である `hermes argonauts line check` のC1合格と区別して記録する。親引用をPRD内で再定義する修正は行っていない。

作業開始時の `git status` には `.argonauts-line/` の入力ファイルと作成中のPRD関連ファイルが未追跡として表示されていた。これらは今回の照合で作成・修正したものではない。C6の最終判断はline checkの結果に基づく。

## 未決の保持と引継ぎ

| PRDのID | 残る判断 | 影響 |
|---|---|---|
| OQ-101 | 分母を全単語の出現回数合計とするか、表示対象だけの合計とするか | FR-102・FR-103・FR-105の具体仕様・期待値確定 |
| OQ-102 | 小数点以下の桁数 | FR-102・FR-103・FR-105の具体仕様・期待値確定 |

両項目ともPRD既存表のまま依頼者の個別回答を待つ。追加入力欠落の指摘やPRD修正はない。本報告は入力・条件の照合に限定し、実装・試験の完了を認定しない。
