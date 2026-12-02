# Reality-check 更新レビュー

## 判定

**PASS — 指摘なし。** 更新されたAD-1〜AD-6は、既存コード、パッケージ定義、確定PRD、下位feature契約と承認済み追補に根拠を追跡できる。訓練データだけから現在の技術版・API適合・対応環境を断言した決定は見つからなかった。

これは指定された `reality-check` レンズだけの判定である。機能試験、build/install、人間受容、他レンズ、総合Reviewer Gateの合格を意味しない。

## 設定・対象・方法

- 公式設定は、作業rootから `uv run _bmad/scripts/resolve_customization.py --skill /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/skills/bmad-architecture --project-root . --key workflow` を実行して解決した（終了0）。`workflow.finalize_reviewers` 第1項の「every committed decision was web-researched or reality-checked」を適用した。
- 対象は `architecture-product.md` 全文および同階層の `.memlog.md`。とくに今回追加された除外接続AD-6と既存ADへの適用拡大を確認した。
- 直接読解した根拠は `wordfreq/__main__.py`、`sources.py`、`tokenizer.py`、`aggregator.py`、`formatters.py`、`versioning.py`、`pyproject.toml`、`README.md`、製品PRD、版・除外の両feature spine、承認済み `04-AD-102-ADDENDUM.md`、`docs/index.md`。保存済み検証報告の一部も検索で照合した。
- `python3 --version` は **Python 3.14.9**、終了0。追加のモジュール存在照会用 `python3 -c` は承認制限で実行前に拒否されたため、その成功や導入状況は根拠にしていない。
- 機能試験、依存導入、ビルド、文書検査CLI、外部状態更新は行っていない。書込みは本レビューだけで、spineとmemlogは変更していない。

## 採択済み判断の現物照合

| 判断 | 直接の根拠 | 結果 |
| --- | --- | --- |
| Paradigm / AD-1 合成・依存方向 | `__main__.py:7-11,115-129`、各葉モジュールのimportと全文 | CLIだけが各段と版境界を合成する。葉同士やCLIへの逆importはない。入力取得、純粋変換、独立した版取得という分類は現行構成に一致する。 |
| AD-2 段間型・意味の所有 | `sources.py:19-24,31-49`、`tokenizer.py:6-29`、`aggregator.py:7-16`、`formatters.py:5-13` | 本文str、入力順casefold Iterator、除外frozenset、AbstractSet受取、Counter、件数降順・語昇順のtuple列、text/JSON文字列が実在する。集合・Counter・リストの引数破壊や下流の再正規化はない。除外本文の改行維持と先頭BOM一つ除去も一致する。 |
| AD-3 I/O・失敗・終了 | `__main__.py:14-20,92-130`、`sources.py:23-24,48-49` | CLIが検証・出力・終了を所有し、取得側はInputErrorで通知する。版走査はparserより前、除外取得・正規化は入力取得より前。除外失敗2、入力失敗1、引数不正2、通常成功0の区別が現物にある。版の出力失敗処理は通常集計一般の保証へ拡大していない。 |
| AD-4 記録と承認・検証の分離 | 製品PRDのRULE-1〜RULE-3、Success metrics、Change boundary | 現状記録と受入承認を分け、既存能力検証を後続要求整理へ接続する判断に根拠がある。今回の読解を実行合格・人間受容とみなしていない。 |
| AD-5 版メタデータ独立所有 | `versioning.py` 全文、版feature AD-101〜AD-104、承認済み追補 | resolve_version / VersionErrorの単一境界、実行対象に結び付いた版取得、通常集計/helpでの取得分離が確認できる。ソース隣接の実egg-infoだけの限定除外と、通常候補の破損時にソースへfallbackしない条件を独自に緩和していない。 |
| AD-6 除外接続 | `sources.py:27-49`、`tokenizer.py:14-29`、`aggregator.py:7-11`、`__main__.py:115-129`、除外feature AD-101〜AD-106 | 専用読取り、共有casefold、行全体の解釈、正規化集合の完全一致による計数前除外、空集合時の従来1引数互換が現物にある。top選択・形式別整形は共通のまま。除外の診断は役割・指定パス・原因を保持する。 |
| Structural Seed / Deferred | 上記モジュール全文、製品PRDのNon-goals | ローカル単一プロセス、メモリ内変換、ファイル読取り、標準ストリームという構成に一致する。DB、外部API、常駐サーバー、認証や新規starterを持ち込む決定はない。将来の性能・配布・OS保証も追加していない。 |

READMEの除外例、LF/CRLF、strip、BOM、casefold完全一致、除外後top、両形式、役割別失敗の案内は、上記コードと同じ外部契約を説明している。下位featureの旧changeパスは設計当時の参照であり、製品spineは現行 `openspec/specs/word-exclusion/spec.md` を明示している。これを新しい技術や別仕様の採択とは扱わない。

## 技術の存在・版・適合性

| 名前・主張 | 現物で確認した範囲 | 判断の限界 |
| --- | --- | --- |
| wordfreq 0.1.0 | `pyproject.toml:5-8` にローカル配布名・版・dependencies=[]がある | 公開レジストリの同名配布の版とは取り違えていない。 |
| setuptools.build_meta / setuptools>=61 | `pyproject.toml:1-3` に指定、同13-14行にpackages=["wordfreq"] | 下限制約の記録であり、導入済み厳密版、最新版、すべての許容版のPython 3.14互換性やビルド成功は認定しない。 |
| pytest未固定 | `pyproject.toml:10-11` のdev追加依存に版指定なし | 最新pytestや導入済み版を推測せず、試験成功とも読み替えない。 |
| 作業Python 3.14.9 | 今回の `python3 --version` 実出力 | `requires-python` のない現行設定から対応範囲を創作しない。 |
| argparse / re / collections / json | 各モジュールのimportと実利用を直接読解 | 標準ライブラリによる既存処理の継続であり、新ライブラリ・新バージョン採用ではない。 |
| tomllib / importlib.metadata | `versioning.py:2-5,31-98` に配布候補・所有照合とrbによるTOML読取りが実装されている | 作業コードとの用途整合は確認できる。今回はWebを再取得しておらず、公式文書の現在の配信版やAPI最新性を独立認定しない。 |
| casefold / split / strip / strict UTF-8 / removeprefix | `tokenizer.py:14-29` と `sources.py:43-45` に対応する呼出し・引数がある | 今回取得したWeb docsに対象API本文が含まれなかったという制約を維持する。最新API確認や全Unicode・全OS実測とはしない。 |

既存プロジェクトの記録なので、公式レンズの「Web調査 **または** 既存プロジェクトによる現実確認」の後者で判断できる。新規stack・starter採択がなく、starterの現行既定値確認は該当しない。古い可能性のある未固定依存の一般互換性も保証対象に加えていない。

### Web確認の時点と射程

spineのTechnology Baselineにある2026-12-02のtomllib/importlib.metadata確認は、memlogの同日記録および既存レビューに残る過去のWeb確認の記述として読む。今回のstdtypes/functions抽出失敗とは別件である。今回の抽出を使って過去のAPI確認を補完した、最新版を確認した、配信版3.14.10を再確認した、とは主張しない。

`versioning.py` の `_path` 依存は公開API一般の将来保証ではない。既存の承認済み追補が限定分類を明示し、spineはソース/通常wheelの既存契約だけを参照する。新規provider・将来Python全般への互換性保証がないため、本更新の未確認採択とは判定しない。

## 既存レビューからの差分・保留

- 旧レビューのdocs入口に関する指摘は、現spineが「既存リンクがある」と明記し、`docs/index.md:6` の実物と一致しているため再掲しない。
- Phase04/05の試験数と確認数は保存報告からの引用であり、このレビューでは全件の再計数・再実行・freshness再認証を行っていない。人間確認待ちを解除する判断もしていない。
- 対応Python/OS、依存の版固定、配布・運用・性能保証へ範囲を拡大する場合は、このPASSを流用せず、その時点の公式情報と実環境で再検証する。

## Findings

```json
[]
```
