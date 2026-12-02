# Roadmap

## Overview

## Phases

## Phase Details

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 4. r-99801ac1 wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定 | 4/5 | In Progress | - |

### Phase 4: r-99801ac1 wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定

**Goal:** wordfreq に --version の選択肢を足す。表示は「wordfreq 0.1.0」の1行で、版は pyproject.toml の version と同じにする。--help に説明を足し、試験を足す。ほかの選択肢と一緒に指定
**Requirements**: REQ-01, REQ-02
**Depends on:** Nothing
**Plans:** 4/5 plans executed

Plans:
**Wave 1**
- [x] 04-01-PLAN.md — 実CLI tracer、ソース版と所有分類の取得境界

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 04-02-PLAN.md — 全引数優先、入力非取得、helpと旧省略形の維持
- [x] 04-04-PLAN.md — setuptools SUSの導入前blocking-human確認

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 04-03-PLAN.md — バイト出力障害、実pipe終了、CRLF再現

**Wave 4** *(blocked on Wave 3 completion)*
- [ ] 04-05-PLAN.md — 通常wheel・正規化・破損境界と全要求/既存試験
