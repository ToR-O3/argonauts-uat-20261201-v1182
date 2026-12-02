# Roadmap

## Overview

## Phases

## Phase Details

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 4. r-99801ac1 wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定 | 6/7 | In Progress | - |

### Phase 4: r-99801ac1 wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定

**Goal:** wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定
**Requirements**: REQ-01, REQ-02
**Depends on:** Nothing
**Plans:** 6/7 plans executed — 04-06 complete; 04-07 gap closure and independent phase re-verification pending (WR-01); four human flags unresolved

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
- [ ] 04-07-PLAN.md — 通常wheel破損とegg-info混在のfail-closed、全新旧回帰と未解決flagの分離記録
