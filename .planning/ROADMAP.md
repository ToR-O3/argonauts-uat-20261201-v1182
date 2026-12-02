# Roadmap

## Overview

## Phases

## Phase Details

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 4. r-99801ac1 wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定 | 7/7 | In Progress | - |
| 5. r-f410a419 wordfreq に --exclude FILE の選択肢を足す。FILE には集計から外す単語を1行に1語で書く（空行と # で始まる行は読み飛ばす）。大文字と小文字は区別しない（今の集計と同じく小文字にそろえて比べる）。FILE が無 | 4/4 | In Progress | - |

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
