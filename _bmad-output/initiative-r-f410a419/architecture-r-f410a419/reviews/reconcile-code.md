# 既存コードとArchitecture Spineの入力照合

## 範囲・結論

対象spine: `architecture-r-f410a419.md`。以下の位置はリポジトリルート相対、spineの位置は同文書の行番号。

**結論: 既存実装の記述と追加APIの区別に矛盾は認めない。追加後の互換性は設計上維持可能だが、実装・実行試験による確認は未実施。** spine行30は追加APIを「後続実装の接続契約」と明示している。除外機能が現コードにないことは、この設計文書の現状誤認や実装不備とは判定しない。

入力照合のみ実施。対象コード・試験・pyproject・spineの変更、機能実装、テスト実行はしていない。README、親spine、外部仕様の本文は今回の照合対象外。

## 各入力の照合結果

| 入力・根拠 | 現物の既存API／挙動 | spineとの対応・結果 |
| --- | --- | --- |
| `wordfreq/__init__.py:1` | パッケージ説明のみ。再公開API・初期化処理なし。 | AD-101（行45–57）のCLI合成・葉分離を妨げない。追加APIをここから再公開する契約はない。整合。 |
| `wordfreq/__main__.py:5–8,11–32` | CLIが4葉をimport。既存の`build_parser()`と`main(argv: list[str] \| None = None) -> None`、必須filename、top既定10、text/json選択。top検証後に入力取得。入力失敗1、成功0、出力はCLIが所有。 | AD-101・AD-105と既存境界は整合。現状に`--exclude`や除外取得経路はない。spineの除外取得→入力取得、空文字FILE検証、除外失敗2、最後の指定優先、ヘルプ契約は追加動作であり未実装。既存top検証・入力失敗1・出力形式を維持できる構成。 |
| `wordfreq/sources.py:2–22` | `TextSource` Protocol、`InputError`、`FileSource(path: str).read_text() -> str`が既存。UTF-8読取りでOSError/UnicodeDecodeErrorをパスと原因付きInputErrorへ変換。通常のテキストopenなので改行変換あり。通常ファイル限定・先頭BOM除去は行わない。 | AD-102（行59–63）はこれらを既存FileSourceへ変更適用せず、`ExclusionFileSource`を別途追加するため整合。新入口のみ通常ファイル判定・読取り待ち回避・改行保持・先頭BOM一つ除去が必要。InputErrorを共用しても終了値の役割分離はCLIで実施可能。既存TextSource/InputError/FileSourceを置換・削除する記載はない。 |
| `wordfreq/tokenizer.py:6–18` | `default_tokenizer(text) -> list[str]`はUnicode `\w+`抽出。`iter_tokens(text, tokenizer=default_tokenizer) -> Iterator[str]`は注入先を呼び、結果をcasefoldしたジェネレータを返す。除外行解釈APIなし。 | AD-103（行65–69）の既存抽出維持と整合。`iter_exclusion_words(text) -> frozenset[str]`と両入口で共有するcasefold処理は追加。既存の任意tokenizer引数、注入先への元本文の受渡し、返却Iterator、語順、カスタムトークンのcasefoldを維持する必要がある。行全体を除外項目にする新入口へ既存トークン抽出を流用してはならない。 |
| `wordfreq/aggregator.py:2–13` | `count_words(tokens: Iterable[str]) -> Counter[str]`、`top_words(counts, n) -> list[tuple[str,int]]`。Counter生成後、件数降順・同数時は語昇順で新しいリストを生成。I/Oや葉間importなし。 | AD-104（行71–75）と既存の型・順序・非破壊性は整合。`excluded: AbstractSet[str] = frozenset()`は既存関数への任意第2引数追加で、既存の1引数呼出しを維持する契約。現コードには除外なし。除外をtop_words後へ置かず、count_words内の計数前へ追加すれば既存順序を維持可能。 |
| `wordfreq/formatters.py:5–13` | `format_text(pairs)`はcount→TAB→word→LF、空リストは空文字列。`format_json(pairs)`はword/countオブジェクト配列をASCII-safe JSON化し末尾LF付与、空リストは`[]\n`。どちらも出力I/O・入力変更なし。 | AD-104・Structural Seed（行93–106）の既存契約維持と整合。除外専用APIは不要。全件除外時も空pairsを渡すだけで指定形式になる。成功0はformatterではなく既存CLIの責務。 |
| `tests/test_cli.py:15–196` | 実サブプロセスで既定上位10、top境界・引数エラー2、順序、両形式、入力失敗1、空入力成功、読取り専用性、依存設定等を確認する既存試験。 | AD-105・AD-106（行77–87）の維持対象と整合。除外試験・ヘルプ試験は現ファイルにないため、追加動作の合格根拠にはできない。空入力試験（行137–142）は空結果形式の既存根拠だが、全件除外の試験を代替しない。引数エラー2と入力失敗1を維持し、除外失敗2・取得優先順等は後続で追加検証する必要がある。 |
| `tests/test_tokenizer.py:6–60` | casefold、句読点分割、数字・underscore、日本語、空入力、カスタムtokenizer注入とIterator性を確認する既存試験。 | AD-103・AD-106と整合。特に行48–60の注入APIはspineで再列挙されていないが、既存入口維持の対象として残す。LF限定分割、strip、コメント行、BOM、CR/U+2028/U+0085、行全体の集合化など新入口の規則は未試験。既存試験だけで新入口を承認しない。 |
| `pyproject.toml:1–14` | wordfreq 0.1.0、実行依存`[]`、build `setuptools>=61`/`setuptools.build_meta`、dev `pytest`、配布パッケージwordfreq。requires-pythonやpytest版固定はない。 | Technology Baseline（行108–110）の現物記録と一致。新APIは標準ライブラリで構成可能であり依存追加を前提としない。ビルド依存の下限指定をPython/pytestの版固定やサポート範囲と混同していない。 |

## 既存／追加の接続契約と互換性

- **純追加**: `sources.ExclusionFileSource(path: str).read_text() -> str`、`tokenizer.iter_exclusion_words(text: str) -> frozenset[str]`、CLIの`--exclude FILE`。いずれも現物に存在しない。
- **既存関数の後方互換拡張**: `count_words`への既定が空の`excluded`引数。既存`count_words(tokens)`とCLIの除外なし実行を維持する。既存の関数署名そのものは変わるが、既存呼出しを必須第2引数で破壊する設計ではない。
- **変更しない既存契約**: FileSourceの改行等の取得挙動、TextSource/InputError、iter_tokensの注入可能性・Unicode抽出・Iterator、top_wordsの順序と非破壊性、formatterの出力、CLIの入力失敗1と引数エラー2。
- **内部共通化のみ**: casefold共有の補助関数名はspine行124で後続に委ねられている。新たな公開API名を補って解釈しない。
- **依存方向**: 現コードはCLIのみが葉をimportし、葉同士のimportはない。新APIの値の受渡し図を葉間importの許可と誤読しなければ、AD-101を維持できる。

## 後続で確認すべき事項（本照合の未実施範囲）

1. 既存両試験ファイルを維持し、追加API実装後にも回帰試験を通すこと。
2. 新取得入口の通常ファイル／symlink・非通常ファイル拒否、UTF-8・BOM・改行保持と、行解釈・完全一致除外・引数非破壊を単体で検証すること。
3. 実CLIで除外後の上位選択、両出力、全件除外、最後の指定優先、特殊名、エラー・取得順序・ヘルプのI/O抑止を検証すること。

本結果は静的な入力照合であり、機能合格・試験合格・実装完了の宣言ではない。
