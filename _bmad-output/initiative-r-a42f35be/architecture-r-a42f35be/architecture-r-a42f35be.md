---
name: wordfreq 割合表示
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipes-and-filters
scope: FR-101〜FR-105の割合表示追加
status: final
created: '2026-12-03'
updated: '2026-12-03'
binds: [FR-101, FR-102, FR-103, FR-104, FR-105]
sources:
  - ../prd/prd-r-a42f35be.md
  - ../../product/architecture-product/architecture-product.md
  - ../../../openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md
  - ../../../wordfreq/__main__.py
  - ../../../wordfreq/aggregator.py
  - ../../../wordfreq/formatters.py
  - ../../../tests/test_cli.py
  - ../../../pyproject.toml
---

# Architecture Spine — wordfreq 割合表示

## Design Paradigm

**Pipes-and-filters**を継承する。CLIが段を合成し、割合は既存の集計・選択に影響しない出力投影とする。要求の入口はfeature PRD、具体的な受入契約は確定OpenSpecとする。

## Inherited Invariants

親は `_bmad-output/product/architecture-product/architecture-product.md`。以下は読取専用であり再定義しない。

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-1 | 合成と依存方向 | CLIのみ合成。下位段同士のimport禁止、取得以外は純粋変換 |
| AD-2 | 段間データと意味の所有 | Counterと(word,count)リストの維持、非破壊、下流の再集計・再ソート禁止 |
| AD-3 | 入出力・失敗・終了の単一所有 | CLIのみ引数検証・書込み・終了。入力失敗に部分結果を出さない |
| AD-4 | 記録と承認・検証の境界 | 本書は設計。実装・受入合格を主張しない。コード変更は後続工程 |

## Invariants & Rules

### AD-101 — 分母の伝達と出力投影の単一所有

- **Binds:** FR-101〜FR-104、CLIと両formatterの接続。
- **Prevents:** 上位結果からの分母再計算、件数データの拡張による段間不一致、形式ごとの別計算。
- **Rule:** CLIは一度だけ集計した全Counterを保持し、上位選択前の全件数合計Nを取得する。集計・選択の責務と返り値は変更しない。`format_text`と`format_json`の共通呼出し契約は既存の`pairs: list[tuple[str, int]]`にkeyword-onlyの`total: int | None = None`を追加するものとする。`None`は割合無効、整数は割合有効を表す。CLIは`--percent`指定時のみNを渡す。両formatterはformatters内の同じ純粋helperで割合を計算し、受け取ったpairsを変更・再ソート・再集計しない。入力本文やCounterをformatterに渡さない。

```mermaid
flowchart TD
    CLI[__main__ 合成・全件数保持] --> S[sources 読取り]
    CLI --> T[tokenizer 抽出・正規化]
    CLI --> A[aggregator 集計・上位選択]
    CLI --> F[formatters text/json・共通割合計算]
```

矢印は許可するプロジェクト内依存。formatterへの値は選択済みpairsとtotalだけであり、下位段間の依存を追加しない。

### AD-102 — 整数で確定する共通丸めと形式契約 [ADOPTED]

- **Binds:** FR-102、FR-103、formatters内の共有計算と直列化。
- **Prevents:** 二進浮動小数点誤差・偶数丸め、形式間の割合差、空入力の0除算、単位やキーの分岐。
- **Rule:** 共有helperは非負整数cと正整数Nから、百分率をさらに100倍した整数`q = (20000*c + N) // (2*N)`を返す。これは数学的な100×c/Nの非負half-up小数2桁を表し、計算前・途中でfloatへ変換しない。textはqの整数商と余りで固定小数2桁を作り、`件数\t百分率%\t語\n`を返す。jsonはword、count、percentageのキー順で、percentageにq/100のJSON数値を出す。JSONで末尾ゼロの字句保持は不要。両形式で語・件数・順序を保持し、JSONのASCIIエスケープと末尾LFも維持する。各語を独立に丸め、合計補正・閾値文字列・合計行は追加しない。空pairsかつN=0はhelperを呼ばずtext空文字列、json`[]\n`。CLIが保証する有効入力は、空pairsとN=0、または正のNと0<c≤Nのpairsである。

### AD-103 — 明示的有効化と既存CLI互換性 [ADOPTED]

- **Binds:** FR-101、FR-104、FR-105、CLI検証・help・無指定経路。
- **Prevents:** 新フラグの短縮受理、既存引数の短縮拒否、無指定時の出力変更、help書式展開エラー。
- **Rule:** CLIのみが値なし`--percent`を既定無効で解釈し、有効化状態をtotalへ変換する。値付き指定と新フラグの真の接頭辞は引数エラー2とする一方、既存`--top`/`--format`の短縮受理を維持する。一括`allow_abbrev=False`による旧契約変更は禁止する。引数検証後に入力を読み、整形完了後にのみstdoutへ書く。無指定は既存formatter経路の出力バイトを維持し、引数エラー2・入力失敗1・成功0、診断本文と空stdoutの契約を変えない。usageへのフラグ案内追加のみ仕様が許容する。helpはfilename不要で成功し、全単語の出現回数を分母とする百分率・小数2桁・text/json対応を説明する。`--help`と`--percent --help`の両方で文字`%`を安全に表示する。

## Technology Baseline

新規技術、starter、実行依存、版固定は採択しない。現物`pyproject.toml`のwordfreq **0.1.0**、実行依存なし、`setuptools>=61`と開発用pytest未固定を確認した。既存の標準ライブラリによる実装を継続し、最新バージョンの推奨はしない。丸めは整数演算で完結する。

## Structural Seed

CLIがCounterをローカル変数で保持し、選択済みpairsと任意totalをformattersへ渡す。新しい永続モデルや共有状態は持たない。実行は既存のローカル1プロセス、入力は読取りのみ、stdout/stderrを分離する。本文、Counter、出力文字列の一過性メモリという構成を維持する。新しいファイル出力、外部サービス、DB、認証、プロバイダー、環境分割・監視は導入しない。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-101 選択制 | __main__ parser・合成 | AD-101、AD-103、親AD-3 |
| FR-102 text割合 | __main__の全件数、formatters | AD-101、AD-102、親AD-2 |
| FR-103 json割合 | 同上、format_json | AD-101、AD-102、親AD-2 |
| FR-104 無指定互換 | CLI・両formatter・回帰試験 | AD-101、AD-103、親AD-3 |
| FR-105 help | __main__ parser | AD-103 |

## Deferred

- **詳細実装と試験配置:** helper名、parserの厳密名判定方法、試験関数名は後続実装が決める。共有引数・数値単位・責務は上記で固定済み。確定OpenSpec全scenarioを受入条件とし、丸め境界・topで不変の分母・空結果・JSONキー順と数値・Unicode・既存引数と入力失敗・helpを実試験する。特にN=32,c=1とN=20000,c=201/1を両形式で検証し、無指定のstdoutバイト回帰を取る。
- **環境・配布・運用:** OS/Python対応範囲、CI、ビルド版固定、性能上限は本featureで新しく保証しない。親のDeferredを維持し、配布・サービス化・大規模入力が要求化された時に再検討する。
- **対象外の拡張:** 分母・精度の実行時選択、別統計、新形式、GUI、外部連携は追加要求時に再検討する。既存抽出・casefold・上位選択・順序は変更しない。

## Open Questions

依頼者判断が必要な未決、未確認の製品仮定、親決定との衝突はない。文書検査は公式lint、独立reviewer gate、`hermes argonauts line check`で行い、機能の試験合格とは区別する。
