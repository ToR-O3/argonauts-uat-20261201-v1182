# Phase 06: wordfreq 短い語の除外 - Pattern Map

**Mapped:** 2026-12-03
**Files analyzed（将来の変更候補）:** 5
**Analogs found（対応できた候補）:** 5 / 5
**Distinct tracked analog files:** 5
**Disposition:** 計画用のパターン対応付け完了。新機能の実装・試験合格・受入承認を意味しない。

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `wordfreq/aggregator.py`（変更、新関数追加） | utility | 正規化済みIterableのstreaming / transform、既存batch集計 | 同ファイル:2-16 ＋ `wordfreq/tokenizer.py`:18-22 | exact（既存責務）＋同role/data flowの遅延generator補完 |
| `wordfreq/__main__.py`（変更） | controller | argv → file-I/O → transform → stdout/stderr | 同ファイル:73-130 | exact |
| `tests/test_aggregator.py`（変更） | test | Iterable → transform / batchの単体契約 | 同ファイル:9-83 | exact |
| `tests/test_cli.py`（変更） | test | subprocess / file-I/O、CLI境界の観測 | 同ファイル:17-62,234-375,498-551 | exact |
| `tests/test_tokenizer.py`（裁量による変更候補） | test | Unicode抽出・正規化のtransform単体契約 | `tests/test_aggregator.py`:9-29 | role-match（純粋変換のparameterized試験。抽出APIそのものは別） |

### 対象の抽出根拠と変更しないもの

- CONTEXT D-08とRESEARCH:130-146から、短語選別の所有はaggregator、切替と合成の所有はCLI。新しい製品モジュールは不要。
- RESEARCH:240-250,274-278は既存aggregator/CLI試験への追加を明示し、tokenizer試験へのUnicode境界追加を裁量候補にしている。最後の候補は必須の改変ではない。CLIで全シナリオを担保してtokenizerの既存回帰を維持する分割でもよい。
- `wordfreq/tokenizer.py`は**変更対象でなく参照analog**。`iter_tokens`の注入APIとcasefoldを維持する。`wordfreq/sources.py`、`wordfreq/formatters.py`、`pyproject.toml`も既存境界・依存の維持対象であり、短語機能のための変更候補にはしない。
- RESEARCHにある将来のPLAN分割・waveはplanner裁量で、まだ具体的なPLANファイル名は確定していない。存在しない番号付き計画ファイルを製品変更候補として作らない。
- Deferred、文書採用・索引更新、認証・DB・外部サービスは対象外。元PRD/OpenSpecをこの工程で修正しない。
- 今回実際に書くのは本書だけ。上表は後続実装の候補であり、この実行では製品コード・試験を変更しない。

## Pattern Assignments

### `wordfreq/aggregator.py` — utility / streaming・transform

**主analog:** `wordfreq/aggregator.py`:2-16（同role・同責務）。
**補完analog:** `wordfreq/tokenizer.py`:4,18-22（同role・Iteratorを返す純粋段）。

**Imports・既存の除外付き計数** — `wordfreq/aggregator.py`:2-11:

```python
from collections import Counter
from collections.abc import Iterable
from typing import AbstractSet


def count_words(
    tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()
) -> Counter[str]:
    """Count tokens not exactly present in the normalized exclusion set."""
    return Counter(token for token in tokens if token not in excluded)
```

`Iterable`は既存のcollections.abc系に合わせ、予定APIに必要な`Iterator`も同系統から導入する。`count_words(tokens, excluded)`の第二引数とdefaultを維持し、短語選別をこの計数関数へ埋め込まない。

**遅延返却の実例** — `wordfreq/tokenizer.py`:18-22:

```python
def iter_tokens(
    text: str, tokenizer: Callable[[str], list[str]] = default_tokenizer
) -> Iterator[str]:
    """Yield normalized tokens in their input order."""
    return (_normalize(token) for token in tokenizer(text))
```

このgenerator式の形を新しい`filter_short_words(tokens: Iterable[str]) -> Iterator[str]`へ応用する。新関数は正規化済み入力の`len(token) >= 2`だけを見る。値・順序・重複を保存し、再casefold・再抽出・NFC/NFKC・数字判定をしない。これは予定する差分で、上の実例に短語選別が実装済みという意味ではない。

**順序・非破壊の後段** — `wordfreq/aggregator.py`:14-16:

```python
def top_words(counts: Counter[str], n: int) -> list[tuple[str, int]]:
    """Return up to n pairs by descending count, then ascending word."""
    return sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]
```

**Validation / error handling:** この純粋段にはparser、I/O、stderr、exit、例外の捕捉・置換を追加しない。入力は既存の正規化済み文字列契約。固定条件を満たさない語は通常の選別であってCLI失敗ではない。

**Testing:** `tests/test_aggregator.py`:31-54の単一走査観測、57-83の独立性・非破壊を利用する。生成時未消費・next時必要分だけ消費の直接試験は新規に計画する必要がある。

### `wordfreq/__main__.py` — controller / file-I/O・transform

**Analog:** 同ファイル:7-11,73-130。責務・データフローとも一致し、別controllerを探す必要はない。

**Imports** — `wordfreq/__main__.py`:7-11:

```python
from .aggregator import count_words, top_words
from .formatters import format_json, format_text
from .sources import ExclusionFileSource, FileSource, InputError
from .tokenizer import iter_exclusion_words, iter_tokens
from .versioning import resolve_version, VersionError
```

新関数は既存の相対importへ加える。純粋段同士をimportさせず、CLIが段を合成する依存方向を保つ。

**Parserの型・choices・default** — `wordfreq/__main__.py`:79-83:

```python
    parser.add_argument("filename")
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument(
        "--exclude", metavar="FILE", default=None,
```

既存`build_parser()`内に`--exclude-short`を`action="store_true", default=False`として追加し、`args.exclude_short`を接続選択に使う。このリポジトリの読取対象にはstore_trueの既存実例がないため、actionの値はanalogからの引用ではなくCONTEXT D-08の確定設計に従う。helpは任意指定・正規化後2文字未満・数字にも同条件を説明する。

**取得前検証** — `wordfreq/__main__.py`:109-114:

```python
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be >= 1")
    if args.exclude == "":
        parser.error("--exclude requires a non-empty FILE")
```

**役割別失敗と現在の合成** — `wordfreq/__main__.py`:115-130:

```python
    excluded = frozenset()
    if args.exclude is not None:
        try:
            excluded = iter_exclusion_words(ExclusionFileSource(args.exclude).read_text())
        except InputError as error:
            print(f"wordfreq: exclusion file: {error}", file=sys.stderr)
            sys.exit(2)
    try:
        text = FileSource(args.filename).read_text()
    except InputError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    pairs = top_words(count_words(iter_tokens(text), excluded), args.top)
    output = format_json(pairs) if args.format == "json" else format_text(pairs)
    sys.stdout.write(output)
    sys.exit(0)
```

変更点は`iter_tokens(text)`の結果を受け、有効時だけ短語選別を挟んで`count_words(tokens, excluded)`へ渡す部分。本文失敗1、除外FILE失敗2、引数失敗2を混同しない。`--version`の既存先行分岐（同ファイル:92-108）は触らず、短語用の事前argv走査を増やさない。

**D-07の必須上書き:** CONTEXT:33-37の人のG2回答により、完全一致`--exclude FILE`は既存FILE機能のまま。FILE不足は2、曖昧な`--ex`は標準argparseの2を受け入れる。`--exclude`/`--ex`を短語aliasとして成功させる旧期待値はコピーしない。一意な短語prefixは標準parserに委ね、alias追加・allow_abbrev無効化・既存名変更をしない。

### `tests/test_aggregator.py` — test / streaming契約

**Analog:** 同ファイル:2-6,9-83。標準import、pytest、関数内の製品API importという構造を維持する。

**パラメータ付きの境界と再正規化禁止** — `tests/test_aggregator.py`:13-16:

```python
    pytest.param(["apple", "pear"], {"APPLE"}, {"apple": 1, "pear": 1},
                 id="no-exclusion-recasefold"),
    pytest.param(["APPLE", "apple"], {"apple"}, {"APPLE": 1}, id="no-token-recasefold"),
    pytest.param(["café"], {"cafe\u0301"}, {"café": 1}, id="no-unicode-normalization"),
```

短語APIにも正規化済み値を直接与え、長さ境界・順序・重複・空・呼出し独立性を期待値で固定する。短語関数自体にcasefoldをさせるテストへ変えない。

**単一走査の計測** — `tests/test_aggregator.py`:31-41:

```python
    class OnceIterable:
        def __init__(self):
            self.iterations = 0
            self.yielded = []

        def __iter__(self):
            self.iterations += 1
            assert self.iterations == 1, "tokens must be enumerated only once"
            for token in tokens:
                self.yielded.append(token)
                yield token
```

**既存の観測と非破壊** — `tests/test_aggregator.py`:43-51:

```python
    source = OnceIterable()
    original = excluded.copy()
    result = count_words(source, excluded)
    assert isinstance(result, Counter)
    assert result == Counter(expected)
    assert source.iterations == 1
    assert source.yielded == tokens
    assert excluded == original
    assert count_words(iter(tokens)) == Counter(tokens)  # original one-argument API
```

新試験ではフィルタ作成直後と`next()`の前後で`source.yielded`を観測し、全消費後には単一走査を確認する。既存count_wordsは即時集計なので、上記試験だけで新Iteratorの遅延性が保証済みとはしない。既存の二引数試験と一引数互換試験の双方を残す。

### `tests/test_cli.py` — test / subprocess・file-I/O境界

**Analog:** 同ファイル。importsは:2-12、実subprocess helperは:17-28。CLIの実行・bytes契約・取得禁止の同role/data flowが揃っている。

**Bytes helper** — `tests/test_cli.py`:24-28:

```python
def run_cli_bytes(*args, cwd=ROOT, env=None):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *map(str, args)],
        cwd=cwd, env=env, capture_output=True, timeout=10,
    )
```

**両形式の固定oracleと入力不変性** — `tests/test_cli.py`:49-62:

```python
@pytest.mark.parametrize("output_format,expected", [
    ("text", b"2\tb\n1\tc\n"),
    ("json", b'[{"word": "b", "count": 2}, {"word": "c", "count": 1}]\n'),
])
def test_exclude_tracer_outputs(tmp_path, output_format, expected):
    path = tmp_path / "input.txt"
    exclusion = tmp_path / "exclude.txt"
    path.write_bytes(b"a a b b c")
    exclusion.write_bytes(b"a\n")
    result = run_cli_bytes(path, "--exclude", exclusion, "--top", "2",
                           "--format", output_format)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == b"a a b b c"
    assert exclusion.read_bytes() == b"a\n"
```

これを短語有効/無効/反復、数字、Unicode、top選択前の除外、FILE除外との併用へ展開する。JSONはloadsだけで済ませずASCII escape・空白・末尾改行をbytesで検査。空textと`[]\n`、stderr空、終了0も別oracleにする。製品formatterから期待値を生成しない（同ファイル:115-120）。

**取得禁止・help優先の実例** — `tests/test_cli.py`:523-539:

```python
    with monkeypatch.context() as patcher:
        for source in (cli.FileSource, cli.ExclusionFileSource):
            patcher.setattr(source, "read_text", forbidden)
        # argparse/gettext may stat locale catalogues; prohibit target acquisition,
        # not the parser's unrelated locale discovery.
        patcher.setattr(sources.os, "stat", guarded_stat)
        patcher.setattr(sources.os, "open", forbidden)
        patcher.setattr(sources, "open", forbidden, raising=False)
        patcher.setattr(cli, "resolve_version", forbidden)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (
        result.returncode, result.stdout, result.stderr
    )
    assert result.returncode == code
    assert calls == []
```

同ファイル:512-521に`forbidden`と対象パス限定のstat guardがある。parserのlocale探索まで禁止しない。help時・不正引数時に本文/除外FILEを取得しないことを同じ境界で検証する。top検証先行は:292-310,350-375、本文失敗1は:931-937,987-995、空出力は:1005-1010が補助参照。

追加するCLI oracleはD-05/06/07を反映する：`--exclude-short=2`拒否、余剰位置引数時取得なし、`--exclude-short 2`はファイル名2、先行解析エラーはhelpで抑制しない。完全一致FILE機能・FILE不足・曖昧prefix終了2・短語一意prefixを分ける。既存:876-887はtop/formatの一意prefix試験であり、`--ex`短語成功へ流用しない。

### `tests/test_tokenizer.py` — test / Unicode transform（任意の分割先）

**Analog:** `tests/test_aggregator.py`:9-29（role-match）。この候補自身を新たなanalog探索として読み広げず、純粋段のparameterizationとUnicode非正規化の固定oracleを転用する。

**試験宣言の形** — `tests/test_aggregator.py`:9-10,27-29（間のケース行は省略）:

```python
@pytest.mark.parametrize("tokens,excluded,expected", [
    pytest.param(["apple", "apple", "pear"], {"apple"}, {"pear": 1}, id="exact"),
    # 他の既存ケースは省略
])
def test_excluded_count_contract(tokens, excluded, expected):
    from wordfreq.aggregator import count_words, top_words
```

適用する場合は入力/出力の引数名をtokenizer契約に合わせる。製品側の正確な参照は`wordfreq/tokenizer.py`:6-22（`re.compile(r"\w+", re.UNICODE)`、findall、casefold、順序維持generator）。`ß`/`ﬁ`の拡張、`İ`の結合文字追加、分解アクセントの抽出境界、Unicode数字を固定期待値で捉える。短語選別そのものをtokenizerへ組み込まない。既存iter_tokens注入APIは変更禁止。新ケースをすべてCLI側に置く裁量を選んだ場合、このファイルは回帰実行のみでよい。

## Shared Patterns

### 純粋段とCLI所有の分離

適用先はaggregator・CLI・その試験。`wordfreq/aggregator.py`:7-16と`wordfreq/tokenizer.py`:18-22を純粋段、`wordfreq/__main__.py`:109-130を検証・取得・合成・出力・終了の唯一の所有者として利用する。

予定フロー：`iter_tokens(text)` → 有効時だけ`filter_short_words` → **`count_words(tokens, excluded)`** → `top_words` → 既存formatter → stdout。先にtopを取らず、集合化して重複も落とさない。すべての数表記は同じ`len`条件で処理する。

### 失敗・validation・help

上掲CLI:109-126の実コードを保持する。parse/type/choices → top正値・空FILE検査 → 除外FILE取得 → 本文取得の順番。引数/除外FILE失敗2、本文取得失敗1。純粋選別に例外wrapperやログは追加しない。helpの文章全体一致でなく、`tests/test_cli.py`:540-547のように空白を正規化し意味のある句を確認する。

### 正規化境界と出力oracle

`wordfreq/tokenizer.py`:14-22のcasefoldを一度通した語を渡す。短語関数内の再抽出や数字別分岐は不要。`tests/test_cli.py`:49-62の固定bytes oracleを出力契約の主パターンとし、ASCII escape・改行・stdout/stderr・終了値を同時に検証する。既存入力のread-backは製品の副作用禁止を観測する試験パターン。

### Authentication / authorization

非該当。ローカルCLIにHTTP middleware、認証guard、session、DB接続、サービス権限を新設しない。OSファイル権限の既存失敗処理を維持するだけ。

## No Analog Found

**ファイル単位では0件。** 分類した5候補すべてにexactまたはrole-matchがある。ただし以下は既存実装をコピーできるという意味ではない。

- 新しい短語APIそのものとstore_true切替は未実装。署名・`len >= 2`・`action="store_true", default=False`はCONTEXT D-01/D-08とRESEARCHの確定設計から採る。
- 新Iteratorの生成時未消費と部分消費を完全に検証する既存試験は今回選んだanalogにはない。OnceIterableの観測を拡張して後続で試験を作る。
- tokenizer試験候補には同roleの近似を割り当てた。既存抽出APIの契約を置き換える根拠ではない。

## Metadata

- **Phase:** 06 / REQ-06・REQ-07。
- **Pattern extraction date:** 2026-12-03（`date -I`実測）。
- **初期読取:** 06-CONTEXT.md → 06-RESEARCH.md。その後、指定されたinstalled mapper roleを読取。読み済み範囲の再読取なし。
- **探索範囲:** workspaceの`wordfreq/`、`tests/`、追跡ファイル一覧。role＋data flow一致を最優先し、同ファイルの現行実装を最上位に採用。5つの強いanalogで探索を停止し、recentによるtie-breakは不要。
- **Files scanned（内容検索または全文抽出した製品/試験のdistinct数）:** 8。`wordfreq/`検索が6ファイル（__main__、aggregator、tokenizer、sources、formatters、versioning）、追加全文読取がtests/test_aggregatorとtests/test_cli。うち5ファイルを全文読取してanalogとして採用。単なる一覧表示はこの数に含めない。
- **分類数:** 5（製品2、試験3。試験のうちtokenizerは裁量候補）。exact 4、role-match 1、未対応0。
- **追跡済みanalog数:** distinct 5。`git ls-files wordfreq tests pyproject.toml HERMES.md .hermes .agents`で`wordfreq/__main__.py`、`wordfreq/aggregator.py`、`wordfreq/tokenizer.py`、`tests/test_aggregator.py`、`tests/test_cli.py`の全パスに非空出力を確認。gitignored runtime mirrorは参照していない。
- **プロジェクト追加指示:** `HERMES.md`、`.hermes/skills`、`.agents/skills`は存在しないことを確認。プロジェクト固有SKILL.mdやrulesの発見を主張しない。巨大AGENTS.mdの読取なし。
- **境界:** 今回は試験の実行・作成・編集なし。RESEARCH内のbaseline値を今回の実測として再主張しない。branch/commit/remote/board遷移なし。既存dirtyとPhase04/05のhuman-neededを維持する。
- **計画へ引き継ぐ来歴:** D-07のG2限定上書きを優先する。任意指定・未指定互換の元PRD未確認仮定を追加承認済みへ昇格させない。
- **実際の成果物:** `.planning/phases/06-r-6d12270f-wordfreq-2026/06-PATTERNS.md`のみ。
