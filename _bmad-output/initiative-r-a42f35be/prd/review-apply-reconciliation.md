# UPDATE 入力照合

逐次自己点検。独立レビューの実施は主張しない。

- request.md: 選択制、text/json、未指定互換性、help、追加試験を維持。分母・桁数は未決のまま。
- product PRD: 受入試験実施者、FR-1〜FR-4とRULE-1〜RULE-3の継承を維持。製品番号の再定義なし。
- review.json: finding順1→引継ぎ表1行目、2→2行目、3→3行目、4→4行目、5→5行目、6→6行目、7→7行目、8→4行目。8件すべて記録。guard_snippetは提案として扱い、未承認の出力契約を採択しない。
- ask: OQ-101・OQ-102のみ。assumptions配列は空。新規OQ・仮の回答は増やさない。
- conditions/template: FRは利用者の能力と結果のまま。端条件は仕様引継ぎへ分離。既存frontmatterと日付、未決表の形式を維持。
- memlog: 既存推奨理由はAssumptionsに残り、採択済みとはしていない。任意節の不採用理由は既存記録を維持。

抜け・ prior decisionとの衝突なし。詳細仕様が未確定なのは意図した工程境界であり、実装・試験完了は主張しない。
