# Roadmap

## Overview

## Phases

## Phase Details

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 4. r-99801ac1 wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定 | 7/7 | In Progress | - |
| 5. r-f410a419 wordfreq に --exclude FILE の選択肢を足す。FILE には集計から外す単語を1行に1語で書く（空行と # で始まる行は読み飛ばす）。大文字と小文字は区別しない（今の集計と同じく小文字にそろえて比べる）。FILE が無 | 4/4 | In Progress | - |
| 6. r-6d12270f wordfreq に、短い単語を集計から外す選択肢を足したい。何文字より短い語を外すのか（決まった値にするか、選択肢で指定させるか）と、数字だけの語（例：2026）を単語として数えるかどうかは、まだ決めていない。 | 3/3 | In Progress | - |
| 7. r-feca686a wordfreq に --min-count N の選択肢を足す。出現回数が N 回より少ない単語を結果から外す（ちょうど N 回の単語は残す）。既定は 1 で、指定しない時の結果は今と同じ。N が 1 より小さい時は、--top と同じく | 0/3 | Planned (execution gated) | - |
| 9. r-a42f35be wordfreq に、結果の各単語に割合も出す選択肢を足したい。割合を何に対する割合にするか（数えた全単語の数に対してか、表示した単語の回数の合計に対してか）と、小数点以下を何桁まで出すかは、まだ決めていない。text と json のどち | 3/3 | Complete    | 2026-12-04 |
| 10. r-45d9515f wordfreq に --sort の選択肢を足す。値は count（既定。今と同じ並び）と word（単語の辞書順）の2つ。--top と一緒に指定された時は、先に今と同じ方法で上位を選んでから、その中を並べ替える。それ以外の値は arg | 3/3 | Complete    | 2026-12-04 |

### Phase 4: r-99801ac1 wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定

**Goal:** wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定
**Requirements**: REQ-01, REQ-02
**Depends on:** Nothing
**Plans:** 7/7 plans executed — 04-06/07 complete; independent phase re-verification pending (WR-01); four human flags unresolved

Plans:
**Wave 1**
- [x] 04-01-PLAN.md — 実CLI tracer、ソース版と所有分類の取得境界

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 04-02-PLAN.md — 全引数優先、入力非取得、helpと旧省略形の維持
- [x] 04-04-PLAN.md — setuptools SUSの導入前blocking-human確認

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 04-03-PLAN.md — バイト出力障害、実pipe終了、CRLF再現

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 04-05-PLAN.md — 通常wheel・正規化・破損境界と全要求/既存試験

**Wave 5** *(gap closure; depends on executed 04-05)*
- [x] 04-06-PLAN.md — WR-01: 実build前後source未正規化版と不正定義、限定egg-info分類のRED→GREEN

**Wave 6** *(gap closure; blocked on 04-06)*
- [x] 04-07-PLAN.md — 通常wheel破損とegg-info混在のfail-closed、全新旧回帰と未解決flagの分離記録

### Phase 5: r-f410a419 wordfreq に --exclude FILE の選択肢を足す。FILE には集計から外す単語を1行に1語で書く（空行と # で始まる行は読み飛ばす）。大文字と小文字は区別しない（今の集計と同じく小文字にそろえて比べる）。FILE が無

**Goal:** wordfreq に --exclude FILE の選択肢を足す。FILE には集計から外す単語を1行に1語で書く（空行と # で始まる行は読み飛ばす）。大文字と小文字は区別しない（今の集計と同じく小文字にそろえて比べる）。FILE が無
**Requirements**: REQ-03, REQ-04, REQ-05
**Depends on:** Phase 4
**Plans:** 4/4 plans executed

Plans:
**Wave 1**
- [x] 05-01-PLAN.md — Wave 1: 実CLI両形式tracer・静的help・README再現例

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 05-02-PLAN.md — Wave 2: 行全体・Unicode完全一致・除外後top・純粋段非破壊

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 05-03-PLAN.md — Wave 3: raw取得・通常性/競合・役割別失敗と取得順

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 05-04-PLAN.md — Wave 4: 引数/help/特殊名/旧互換・案内現物と全体回帰

### Phase 6: r-6d12270f wordfreq に、短い単語を集計から外す選択肢を足したい。何文字より短い語を外すのか（決まった値にするか、選択肢で指定させるか）と、数字だけの語（例：2026）を単語として数えるかどうかは、まだ決めていない。

**Goal:** wordfreq に、短い単語を集計から外す選択肢を足したい。何文字より短い語を外すのか（決まった値にするか、選択肢で指定させるか）と、数字だけの語（例：2026）を単語として数えるかどうかは、まだ決めていない。
**Requirements**: REQ-06, REQ-07
**Depends on:** Phase 5
**Plans:** 3/3 plans executed

Plans:
**Wave 1**
- [x] 06-01-PLAN.md — 固定2文字・数字・FILE併用のproduction tracerと任意/遅延API契約

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06-02-PLAN.md — Unicode/数字の全シナリオとtext/JSON厳密bytes

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06-03-PLAN.md — 引数/入力失敗/helpとG2限定alias上書き・既存全回帰

### Phase 7: r-feca686a wordfreq に --min-count N の選択肢を足す。出現回数が N 回より少ない単語を結果から外す（ちょうど N 回の単語は残す）。既定は 1 で、指定しない時の結果は今と同じ。N が 1 より小さい時は、--top と同じく

**Goal:** wordfreq に --min-count N の選択肢を足す。出現回数が N 回より少ない単語を結果から外す（ちょうど N 回の単語は残す）。既定は 1 で、指定しない時の結果は今と同じ。N が 1 より小さい時は、--top と同じく
**Requirements**: REQ-08, REQ-09, REQ-10, REQ-11
**Depends on:** Phase 6
**Plans:** 3 plans — planning verified; implementation not started; Phase06 dependency/explicit start gate remains

Plans:
**Wave 1**
- [ ] 07-01-PLAN.md — 実CLI・純粋Counter・README原文例のtracerと包含/既定互換/段順

**Wave 2** *(blocked on Wave 1 completion)*
- [ ] 07-02-PLAN.md — 引数・数値文法・反復・省略形・巨大整数・help/version

**Wave 3** *(blocked on Wave 2 completion)*
- [ ] 07-03-PLAN.md — 取得失敗・短語/FILE合成・README保護対照・全回帰

### Phase 9: r-a42f35be wordfreq に、結果の各単語に割合も出す選択肢を足したい。割合を何に対する割合にするか（数えた全単語の数に対してか、表示した単語の回数の合計に対してか）と、小数点以下を何桁まで出すかは、まだ決めていない。text と json のどち

**Goal:** wordfreq に、結果の各単語に割合も出す選択肢を足したい。割合を何に対する割合にするか（数えた全単語の数に対してか、表示した単語の回数の合計に対してか）と、小数点以下を何桁まで出すかは、まだ決めていない。text と json のどち
**Requirements**: REQ-12, REQ-13, REQ-14, REQ-15, REQ-16
**Depends on:** Phase 7
**Plans:** 3/3 plans complete — planning only; Phase07 human_needed / formal start gate preserved

Plans:
**Wave 1**
- [x] 09-01-PLAN.md — 編集前bytes oracle、両形式実CLI tracer・共有half-upと全Counter分母

**Wave 2** *(depends on 09-01; shared CLI/tests)*
- [x] 09-02-PLAN.md — percent厳密名・旧alias/version/filename文脈の保持と安全な静的help

**Wave 3** *(depends on 09-02; shared tests)*
- [x] 09-03-PLAN.md — 入力失敗・未指定互換・連続mainと許可済隔離コピーでの全回帰

### Phase 10: r-45d9515f wordfreq に --sort の選択肢を足す。値は count（既定。今と同じ並び）と word（単語の辞書順）の2つ。--top と一緒に指定された時は、先に今と同じ方法で上位を選んでから、その中を並べ替える。それ以外の値は arg

**Goal:** wordfreq に --sort の選択肢を足す。値は count（既定。今と同じ並び）と word（単語の辞書順）の2つ。--top と一緒に指定された時は、先に今と同じ方法で上位を選んでから、その中を並べ替える。それ以外の値は arg
**Requirements**: REQ-17, REQ-18, REQ-19, REQ-20, REQ-21
**Depends on:** Phase 9
**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 10-01-PLAN.md — Wave 1: 実CLI sort tracer・純粋order・Unicode/top/割合の集合保存

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 10-02-PLAN.md — Wave 2: 静的help tracer・引数/失敗優先・入力非取得/版互換

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 10-03-PLAN.md — Wave 3: 既存日本語README追記・実例tracer・最新隔離全回帰
