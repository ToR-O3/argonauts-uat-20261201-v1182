---
name: wordfreq 除外単語ファイル
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipes-and-filters
scope: --exclude FILE の取得・正規化・除外集計・案内を分担する際の一貫性契約
status: final
created: '2026-12-02'
updated: '2026-12-02'
binds: [FR-101, FR-102, FR-103, RULE-101, RULE-102]
sources:
  - ../prd/prd-r-f410a419.md
  - ../../product/architecture-product/architecture-product.md
  - ../../../openspec/changes/r-f410a419/specs/word-exclusion/spec.md
  - ../../../wordfreq/__main__.py
  - ../../../wordfreq/sources.py
  - ../../../wordfreq/tokenizer.py
  - ../../../wordfreq/aggregator.py
  - ../../../wordfreq/formatters.py
  - ../../../pyproject.toml
  - ../../../tests/test_cli.py
  - ../../../tests/test_tokenizer.py
---

# Architecture Spine — wordfreq 除外単語ファイル

## Design Paradigm

**Pipes-and-filters**。既存のCLI合成と4つの独立した葉モジュールを維持し、除外ファイルも取得した値を純粋処理へ渡す。以下の追加APIは後続実装の接続契約であり、実装済みの記録ではない。

## Inherited Invariants

親は `_bmad-output/product/architecture-product/architecture-product.md`。親の番号・規則は変更しない。

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-1 | 親spine・合成と依存方向 | 合成はCLIのみ。4葉は相互importせずCLIに依存しない。純粋段はI/Oしない |
| AD-2 | 親spine・段間データと意味の所有 | 正規化・計数順序・直列化の単一所有、既存段間型、引数非破壊、呼出し内の値所有 |
| AD-3 | 親spine・入出力と終了 | CLIのみ引数・stdout/stderr・終了を決定。既存入力の取得失敗1を維持 |
| AD-4 | 親spine・記録と承認の境界 | 確定仕様と現状記録を区別し、文書検査を機能合格と扱わない |

## Invariants & Rules

### AD-101 — 既存境界のまま除外を合成する

- **Binds:** FR-101、全実行モジュール。
- **Prevents:** 葉同士の依存、CLIへの正規化分散、上位選択後の除外。
- **Rule:** `__main__` が除外取得・除外項目正規化・入力取得・入力語抽出・除外付き計数・上位選択・整形を合成する。除外指定なしは空の除外集合を渡す。取得以外の段は値だけを変換し、CLIだけが出力する。許可するプロジェクト内依存は次図の矢印のみ。

```mermaid
flowchart TD
    CLI[__main__ 合成・検証・出力] --> S[sources 本文取得]
    CLI --> T[tokenizer 抽出・正規化]
    CLI --> A[aggregator 除外・計数・上位選択]
    CLI --> F[formatters 直列化]
```

### AD-102 — 除外取得は専用の取得入口で所有する

- **Binds:** FR-101、RULE-102、sourcesとCLIの境界。
- **Prevents:** 既存入力の改行動作変更、特殊ファイルの読み待ち、復号と行解釈の混在。
- **Rule:** `sources.ExclusionFileSource(path: str).read_text() -> str` を追加する。通常ファイル（通常ファイルへのシンボリックリンクを含む）だけを対象とし、非通常ファイルは内容を読み始めたり待機したりせず拒否する。UTF-8で厳密に復号し先頭BOMを1つだけ除き、改行文字を変換せず返す。既存 `FileSource` の挙動は変更しない。除外取得の `OSError` / `UnicodeDecodeError` と非通常ファイル拒否は、指定パスと原因を持つ `InputError` としてCLIへ伝える。sourcesは行の選別・正規化・終了を行わない。

### AD-103 — 行の解釈と正規化の意味を一か所に置く

- **Binds:** FR-101、RULE-101、tokenizerの両入口。
- **Prevents:** 除外行の再トークン化、lowerとcasefoldの不一致、Unicode正規化やコメント解釈の追加。
- **Rule:** `tokenizer.iter_exclusion_words(text: str) -> frozenset[str]` を追加する。受け取った本文をLFだけで分割し、各行に `str.strip()` を適用し、空行と先頭 `#` の行を捨て、残る行全体を1項目としてcasefoldして集合化する。CRLFのCRは行末空白として除かれる。単独CR・U+2028・U+0085は行内にあれば分割しない。途中のBOM、インラインコメント、ハイフンやアポストロフィを加工しない。入力の `iter_tokens` は既存のUnicode `\w+` 抽出を保ち、両入口はtokenizer内の同じcasefold処理を使用する。NFC/NFD変換は追加しない。

### AD-104 — 正規化済み集合を計数前に適用する

- **Binds:** FR-101、aggregatorとtokenizer・formatterの段間契約。
- **Prevents:** 部分一致除外、上位件数の不足、共有集合の変更、形式別の除外差。
- **Rule:** `aggregator.count_words(tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()) -> Counter[str]` として既存1引数呼出しを維持する。正規化済みの語が集合に完全一致するときだけ計数から除く。aggregatorは再正規化やファイル取得をしない。`top_words(counts, n)`、formatterの既存契約はそのままとし、除外後の件数から件数降順・同数時は語の昇順で上位を選ぶ。集合・Counter・リストを呼出し先で変更せず、プロセス共有キャッシュを設けない。全件除外はtextが空文字列、JSONが `[]` と末尾改行、成功0となる。

### AD-105 — 役割別の失敗と引数の優先順をCLIに閉じる [ADOPTED]

- **Binds:** FR-101、FR-102、RULE-102、CLIとsources。
- **Prevents:** 同一パスの役割混同、除外失敗の終了1への誤変換、失敗前の部分出力、ヘルプでの読込み。
- **Rule:** `--exclude FILE` は省略可能な単一値で、重複時は最後だけを使用し前のパスは検査しない。解析後は `--top` と空文字FILEの妥当性を確認してから、除外ファイル、入力ファイルの順に取得する。FILE不足・空文字は引数エラー2。`-` は通常ファイル名、ハイフン開始名は `--exclude=-x.txt` で指定する。除外取得の `InputError` は除外という役割・指定パス・原因をstderrへ示して2、入力取得の `InputError` は既存どおり1とする。いずれもstdoutとトレースバックは出さず、下位段はprint/exitしない。ヘルプ表示に到達すればI/Oなしでstdoutへ表示し0、ただし `--exclude --help` は先行するFILE不足2を優先する。

### AD-106 — 案内と検証を同じ外部契約に合わせる [ADOPTED]

- **Binds:** FR-101〜FR-103、README・ヘルプ・後続試験。
- **Prevents:** ヘルプとREADMEの指定方法の食違い、設計完了と機能合格の混同。
- **Rule:** 外部動作の詳細の正本は `openspec/changes/r-f410a419/specs/word-exclusion/spec.md` とする。ヘルプは用途・FILE・省略・最後の指定優先に加え、UTF-8、1行1項目、空行・コメント、前後空白、casefold完全一致というファイル規則もREADMEと一致させて案内する。READMEは同仕様のファイル規則、特殊名、引数・失敗の優先順、空結果、入力失敗1と除外失敗2の区別と再現例を説明する。後続実装では取得・行正規化・集合除外の単体試験と、実CLIでの両形式・順序・失敗・ヘルプの試験を行い、除外なしの既存試験も維持する。本設計のlint合格は機能合格を代替しない。

## Structural Seed

実行時は既存のローカル単一プロセス。入力・除外ファイルは読取り専用、本文・除外集合・集計は呼出し内メモリに置く。DB、外部API、サーバー、認証、ホスティング、追加の設定保存は新設しない。

```mermaid
flowchart LR
    EF[除外通常ファイル] --> ES[ExclusionFileSource]
    ES --> EL[iter_exclusion_words]
    EL -->|frozenset| C[count_words]
    IF[入力ファイル] --> FS[FileSource]
    FS --> IT[iter_tokens]
    IT -->|Iterable| C
    C -->|Counter| TOP[top_words]
    TOP -->|list of pairs| F[formatter]
    F -->|str| OUT[CLI stdout]
```

図はCLIが結ぶ実行時の値の流れであり、葉間importの許可ではない。配置の詳細はコードが所有する。

## Technology Baseline

新規技術・starter・実行依存は採用しない。現物 `pyproject.toml` はwordfreq **0.1.0**、実行依存なし、ビルド `setuptools>=61`、開発用 `pytest`。既存Python標準ライブラリによる構成を継続する。Python・pytestの版固定やサポート範囲は宣言されていないため創作しない。Python公式docsへのWeb取得は行ったが抽出に対象API本文が含まれず、最新性や新バージョン採用の根拠にはしない。技術選定の更新は本件に含めない。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-101 / RULE-101 除外項目と一致 | sources、tokenizer、aggregator、CLI | AD-101、AD-102、AD-103、AD-104 |
| FR-101 / RULE-102 読取失敗と終了 | sources、CLI | AD-102、AD-105 |
| FR-102 ヘルプ | build_parser、CLI | AD-105、AD-106 |
| FR-103 利用例・規則・失敗の案内 | README.md の使い方 | AD-106 |
| 除外なしの維持、上位選択、両出力・空結果 | aggregator、formatters、CLI、後続試験 | AD-104、AD-106、親AD-2、親AD-4 |

## Deferred

- **内部実装:** 通常ファイル確認とオープンの具体的手段、競合対策、補助関数名、診断の正確な文言、試験fixture配置は後続実装が選ぶ。非通常ファイルを読み待ちしないこと、公開境界・型・役割別診断は上記に拘束される。
- **配布・環境・運用:** 親のローカルCLIを継続する。対応Python/OS、版固定、CI・配布先・環境分割・監視・性能上限はリリースや運用要求が加わる時点で再検討する。新規プロバイダー・インフラの選定は不要。
- **範囲外拡張:** 複数除外ファイルの併合、正規表現、GUI、外部連携、語抽出変更、ストリーミング化は要求追加時に扱う。今回の接続契約を各担当が独自に拡張しない。
- **採用:** PRDのcompanion登録、docsの入口更新、コード・試験・READMEの変更は本工程の許可外。後続工程で本spineを参照し、要求化された動作を実試験する。

## Open Questions

依頼者にしか決められない未決、製品仮定、親決定との衝突はない。
