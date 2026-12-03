# Phase 05: wordfreq --exclude FILE - Pattern Map

**Mapped:** 2026-12-02 (JST)
**Files analyzed:** 10（後続で変更する既存ファイル。新規ファイルの配置は要求しない）
**Analogs found:** 9 / 10（exact 9、role-match 0、no match 1）

本書はREQ-03/04/05の計画用パターン対応表であり、実装・試験実行・機能合格ではない。CONTEXTのD-01〜D-16、親AD-1〜AD-4、feature AD-101〜AD-106は固定。通常性検査・競合対策・補助関数名・診断文言・fixture配置だけを裁量として扱う。deferredの機能・運用方針は対象に含めない。

## File Classification

`exact` は役割とデータフローの一致を示す。除外機能が既存実装済みという意味ではない。小規模な既存モジュールへの追加なので、同一ファイルの既存入口が最も近い類例となる。READMEは指定分類に文書専用roleがないためutility（利用案内）、flowは利用規則から文書へのtransformとして扱う。

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `wordfreq/__main__.py`（変更） | controller | request-response / file-I/O | 同ファイル `build_parser` / 通常 `main` | exact |
| `wordfreq/sources.py`（変更） | service | file-I/O | 同ファイル `FileSource` / `InputError` | exact |
| `wordfreq/tokenizer.py`（変更） | utility | transform | 同ファイル `iter_tokens` | exact |
| `wordfreq/aggregator.py`（変更） | utility | transform / batch | 同ファイル `count_words` / `top_words` | exact |
| `tests/test_sources.py`（変更） | test | file-I/O | 同ファイルの実FS・原因保持試験 | exact |
| `tests/test_tokenizer.py`（変更） | test | transform | 同ファイルのUnicode・注入試験 | exact |
| `tests/test_aggregator.py`（変更） | test | transform / batch | 同ファイルのiterator・非破壊試験 | exact |
| `tests/test_sources_boundary.py`（変更） | test | file-I/O / transform | 同ファイルの取得spy・FakeSource | exact |
| `tests/test_cli.py`（変更） | test | request-response / file-I/O | 同ファイルのsubprocess・禁止spy・timeout | exact |
| `README.md`（変更） | utility（利用案内） | transform（規則→説明） | なし（現物は見出しと1文のみ） | no match |

### 明示参照だが変更対象ではないファイル

- `wordfreq/formatters.py`：utility / transform。既存の出力契約をそのまま呼ぶ。変更を計画しない。
- `tests/test_formatters.py`：test / transform。既存の空結果・順序・リスト非破壊を回帰確認する。追加変更は必須ではない。
- `pyproject.toml`：config / batch（build・依存定義）。実行依存なし、開発pytestを維持。新規依存・版固定を追加しない。
- CONTEXT/RESEARCH、集約PRD、feature PRD/spec/architecture、親PRD/architecture、ROADMAP/REQUIREMENTS/STATEは読取り専用の要求・工程入力。実装対象やコード類例には数えない。
- fixtureは既存の`tmp_path`中心で配置可能。新しいfixtureファイル、`conftest.py`、新規モジュールは必須と推測しない。

## Pattern Assignments

### 1. `wordfreq/__main__.py` — CLIだけが合成・検証・終了を所有

**Analog:** `wordfreq/__main__.py:2-11,73-82,102-114`（主要類例A）。importはstdlibを先に、葉は相対importで合成する。

```python
from .aggregator import count_words, top_words
from .formatters import format_json, format_text
from .sources import FileSource, InputError
from .tokenizer import iter_tokens
```

出典：`wordfreq/__main__.py:7-10`。

```python
    parser.add_argument("filename")
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--format", choices=["text", "json"], default="text")
```

出典：`wordfreq/__main__.py:79-81`。単一値optionを解析する形だけを流用し、除外取得を`type=`やactionに入れない。

```python
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be >= 1")
    try:
        text = FileSource(args.filename).read_text()
    except InputError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    pairs = top_words(count_words(iter_tokens(text)), args.top)
    output = format_json(pairs) if args.format == "json" else format_text(pairs)
    sys.stdout.write(output)
    sys.exit(0)
```

出典：`wordfreq/__main__.py:103-114`。

**必要な差分:** sources/tokenizerの新入口をCLIでimportする。解析→既存top/空FILE検証→最後の除外FILEだけ取得→行解釈→入力取得→集合付き計数→top→整形→stdoutへ拡張する。省略`None`と空文字を分ける。通常の単一値storeを使い、重複前pathはstatもopenもしない。除外の`InputError`は役割・指定path・原因をstderrに示して終了2、上記入力catchは1のまま別にする。両失敗を同じcatchで1にしない。

helpは`build_parser`の静的説明へ追加し、UTF-8・1行1項目・空行/コメント・前後空白・casefold完全一致・省略/最後優先を説明する。helpの事前一括走査を新設しない。`--exclude missing.txt --help`はhelp成功、`--exclude --help`はFILE不足2となる通常解析順を守る。

**維持:** `_has_version`の完全一致/最初の`--`停止（同ファイル14-20行）と`main`の版先行分岐（85-101行）は既存契約。今回の通常経路追加で迂回・再設計しない。`allow_abbrev`も変更しない。

**試験対応:** `tests/test_cli.py:15-26,139-170,237-260,359-388,456-461`。具体的抜粋は下記5/9およびShared Patterns。

### 2. `wordfreq/sources.py` — 例外を値の境界へ正規化

**Analog:** `wordfreq/sources.py:2-22`（主要類例B）。importは`from typing import Protocol`（2行）、共通例外/構造契約は5-10行。

```python
class FileSource:
    def __init__(self, path: str) -> None:
        self._path = path

    def read_text(self) -> str:
        try:
            with open(self._path, "r", encoding="utf-8") as source:
                return source.read()
        except (OSError, UnicodeDecodeError) as error:
            raise InputError(f"{self._path}: {error}") from error
```

出典：`wordfreq/sources.py:13-22`。

**必要な差分:** 同じファイルに`ExclusionFileSource(path: str).read_text() -> str`を追加する。既存`FileSource`は変更しない。上記`open`の改行既定値をコピーすると単独CRが変換され契約違反になる。新入口では改行非変換・厳密UTF-8・先頭BOM1つだけ除去を満たす。`utf-8-sig`と`newline=""`はRESEARCHの候補であり、選択自体は裁量。`lstrip("\ufeff")`で複数BOMを落とさない。

**validation/error:** 通常性確認はopen前に行い、通常ファイルへのsymlinkは許可する。非通常拒否、OSError、UnicodeDecodeErrorをpath/原因付き`InputError`へ統一。print/exit、行分割、casefoldをここへ入れない。既存コードにはstat→open→fstat競合対策の完成類例はない。RESEARCH:121-125の候補を裁量として参照し、所有descriptorを例外時も解放する。無条件O_NOFOLLOWで通常symlinkを拒否しない。既知特殊対象のopen禁止と差替え後read禁止は別の証拠で示す。

**試験対応:** `tests/test_sources.py:7-61`の実FS/原因保持を流用し、新入口の改行/BOM/通常性は新たなassertが必要（下記6）。

### 3. `wordfreq/tokenizer.py` — 正規化の単一所有

**Analog:** `wordfreq/tokenizer.py:3-18`（主要類例C）。

```python
import re
from collections.abc import Callable, Iterator

_WORD_RE = re.compile(r"\w+", re.UNICODE)
```

出典：`wordfreq/tokenizer.py:3-6`。

```python
def iter_tokens(
    text: str, tokenizer: Callable[[str], list[str]] = default_tokenizer
) -> Iterator[str]:
    """Yield normalized tokens in their input order."""
    return (token.casefold() for token in tokenizer(text))
```

出典：`wordfreq/tokenizer.py:14-18`。

**必要な差分:** `iter_exclusion_words(text: str) -> frozenset[str]`を追加する。両入口がtokenizer内の同じcasefold処理を使うようにする（補助関数名は裁量）。除外行に`default_tokenizer`/`iter_tokens`をかけない。LFのみで分割→Unicode `str.strip()`→空/先頭#を除外→残る行全体をcasefold→frozenset。`splitlines()`、lower、NFC/NFD、インラインコメント除去、単語形のvalidation/警告を足さない。BOM処理はsources側のみで途中BOMを保持する。

**error/validation:** 純粋str変換。I/O/終了/環境例外変換は対象外。行内容を理由とする新たな拒否はない。既存`\w+`抽出と注入tokenizerの受渡しは維持する。

**試験対応:** `tests/test_tokenizer.py:6-12,48-60`のUnicodeと受渡しassertを流用（下記7）。

### 4. `wordfreq/aggregator.py` — 正規化済みiteratorから非破壊で計数

**Analog:** `wordfreq/aggregator.py:2-13`（主要類例D）。

```python
from collections import Counter
from collections.abc import Iterable


def count_words(tokens: Iterable[str]) -> Counter[str]:
    """Count a token iterable without acquiring text."""
    return Counter(tokens)
```

出典：`wordfreq/aggregator.py:2-8`。

```python
    return sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]
```

出典：`wordfreq/aggregator.py:13`。

**必要な差分:** 公開契約を`count_words(tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()) -> Counter[str]`へ拡張する。型名を別APIへ変えず、必要なstdlib型importを追加する。集合への完全一致で計数前に除く。既存1引数呼出し、iterator一度消費、Counter返却を維持する。top側のソート式はそのまま。再casefold、部分一致/regex、top後の除外を行わない。

**error/validation:** 正のtop検証はCLI所有。集合/Counter/listは変更せず、共有キャッシュを作らない。I/Oやprint/exitを追加しない。

**試験対応:** `tests/test_aggregator.py:7-33`の型・空結果・非破壊assertを流用（下記8）。

### 5. `tests/test_cli.py` — 実CLIと禁止spyを併用

**Analog:** `tests/test_cli.py:2-26,120-170,237-260,341-461,471-515`（主要類例E）。importはstdlib群→pytest（2-10行）、`ROOT = Path(__file__).resolve().parents[1]`（12行）。

```python
def run_cli_bytes(*args, cwd=ROOT, env=None):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *map(str, args)],
        cwd=cwd, env=env, capture_output=True, timeout=10,
    )
```

出典：`tests/test_cli.py:22-26`。text版は15-19行で`text=True`を使う。両stream/終了/末尾改行にはbytes版、JSON意味比較には既存json.loadsを使い分ける。

```python
@pytest.mark.parametrize("output_format,expected", [("text", ""), ("json", "[]\n")])
def test_empty_file_is_success(tmp_path, output_format, expected):
    path = tmp_path / "empty.txt"
    path.write_bytes(b"")
    result = run_cli(path, "--format", output_format)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, "")
```

出典：`tests/test_cli.py:456-461`。

**必要な差分:** 空入力の類例を「非空入力だが全除外」に適用する。tracerの両形式は入力`a a b b c`/除外`a`/top2→text `2\tb\n1\tc\n`、JSON b=2,c=1＋改行を固定する。除外後topの補充は別に`a a a b b c d`で確認する。

`test_top_zero_is_usage_error_before_input_read`（359-364行）を除外不存在との優先にも拡張。`test_missing_file_is_single_line_error_without_traceback`（382-388行）の終了1は入力用として維持し、除外用は2と役割/path/原因を別assertにする。同一不存在path・両方不存在も役割を分ける。重複前path未stat/open、help/空値/topエラー時の取得禁止はShared Patternsのspyを利用する。

**help/README差分:** helpの現物試験（237-248行）へ全案内を追加。README既存試験（511-515行）はREADME自体を入力にJSON化するだけで説明を受け入れる試験ではない。隔離fixtureでREADME例を実行する試験と、D-10/D-11/specの全文対照を別に計画する。特殊名`-`/`-x.txt`にはbytes helperのcwd/envと`PYTHONPATH`設定の類例（84-97行）を使う。省略時の回帰、旧省略形（327-338行）、版先行経路を残す。入力と除外のbytes不変は471-499行の前後比較を両ファイルへ適用する。

### 6. `tests/test_sources.py` — 実FS・原因チェーン・読取り専用

**Analog:** 同ファイル7-61行。主要類例Bの対応試験として探索を追加せず利用する。importは`import importlib.util`/`import pytest`（2-4行）、対象importは各試験内。

```python
    path = tmp_path / "invalid.txt"
    data = b"\xff\xfe"
    path.write_bytes(data)
    with pytest.raises(InputError) as caught:
        FileSource(str(path)).read_text()
    assert isinstance(caught.value.__cause__, UnicodeDecodeError)
    assert str(path) in str(caught.value)
    assert path.read_bytes() == data
```

出典：`tests/test_sources.py:36-43`。

**必要な差分:** `ExclusionFileSource`を対象にし、raw bytesでLF/CRLF/単独CR、単/二重/途中BOM、不正UTF-8を作る。通常/通常symlink成功、broken symlink/dir/FIFO/device失敗、PermissionError注入と実権限拒否を追加する。現物33-52行は復号とdirectoryの試験であり、実権限拒否の完成類例ではない。権限結果は実行者依存なのでskipを合格と数えない。非通常のopen/read禁止、差替え、descriptor解放のfixtureは裁量で補う。既存FileSourceの改行動作を除外用に変えるassertは書かない。

### 7. `tests/test_tokenizer.py` — 固定値でUnicode意味を確認

**Analog:** 同ファイル6-12,48-60行。主要類例Cの対応試験。

```python
    assert list(iter_tokens("Hello hello HELLO world Straße STRASSE")) == [
        "hello", "hello", "hello", "world", "strasse", "strasse"
    ]
```

出典：`tests/test_tokenizer.py:10-12`。

**必要な差分:** 新入口の戻り値をfrozensetとして比較し、重複/空/コメント/Unicode strip、行全体保持、行内CR/U+2028/U+0085、途中BOM、NFC入力caféとNFD除外の不一致を検証する。`don't`等を単語に展開するoracleを書かない。入力側の抽出/注入契約（48-60行）は維持。入出力casefoldの共通意味を確認し、aggregator側の再正規化で試験を通さない。

### 8. `tests/test_aggregator.py` — iteratorと非破壊の契約

**Analog:** 同ファイル2-4,7-33行。主要類例Dの対応試験。

```python
    result = count_words(iter(["hello", "world", "hello"]))
    assert isinstance(result, Counter)
    assert result == Counter({"hello": 2, "world": 1})
    assert count_words(iter([])) == Counter()
```

出典：`tests/test_aggregator.py:11-14`。

```python
    counts = Counter({"zoo": 5, "rare": 1, "middle": 3, "apple": 5})
    original = counts.copy()
    assert aggregator.top_words(counts, 3) == [("apple", 5), ("zoo", 5), ("middle", 3)]
    assert counts == original
```

出典：`tests/test_aggregator.py:20-23`。

**必要な差分:** 既存1引数を残し、集合指定時の完全一致・全除外・top前適用を確認。excludedの前後比較、一度しか列挙できないiterator、連続呼出し独立性、再正規化しないことを追加する。top_wordsの既存Counter非破壊試験を変更して新契約に合わせる必要はない。

### 9. `tests/test_sources_boundary.py` — 葉をimportで結ばず試験で合成

**Analog:** 同ファイル2-4,7-42行。主要類例Eのspyパターンを共有し、既存の境界試験内へ適用する。

```python
    def spy(source):
        calls.append(source)
        return original(source)

    monkeypatch.setattr(FileSource, "read_text", spy)
    assert count_words(iter_tokens("Hello hello WORLD")) == {"hello": 2, "world": 1}
    assert calls == []
```

出典：`tests/test_sources_boundary.py:11-17`。

**必要な差分:** 新入口/除外集合を用いた純粋計数でも取得しないことを観測する。29-42行の「1度だけ取得」を除外と入力それぞれの境界に拡張可能。葉間importを追加して合成するのではなく、テスト側が値をつなぐ。FakeSource（20-26行）の構造契約を保ち、sources内にtokenizer/aggregator依存を作らない。

### 10. `README.md` — 利用案内の完成類例なし

**Analog:** なし。現物`README.md:1-3`は次だけである。

```markdown
# argonauts-uat public

Argonauts v1.10 acceptance test repository.
```

**必要な差分:** 既存見出し/製品説明を保ち使い方を追加する。内容の正本はspec:154-162とCONTEXT D-10/D-11。入力`apple apple pear`、除外`APPLE`、`--exclude`＋`--top`、`1\tpear\n`を含む再現例と、UTF-8/先頭BOM1つ/途中保持/Unicode strip/LF・CRLFのみ/行非分割/casefold完全一致/NFC・NFD変換なしを説明する。省略/重複最後/除外後top/全除外両形式/通常ファイル・symlink/特殊名/空FILE/help不足優先/除外失敗2・入力失敗1も落とさない。

**検証:** 主要類例Eの実CLI helperを利用するが、テストコードの書式を文書の構成類例とは扱わない。helpとREADMEの意味の整合を現物で照合し、文字列存在検査だけで代替しない。

## Shared Patterns

### エラー・validation・副作用の所有

- sourcesの`raise InputError(... ) from error`（`wordfreq/sources.py:21-22`）は原因保持の共通形。終了コードや除外役割を決めるのはCLI。
- `parser.error`（`wordfreq/__main__.py:103-105`）をI/O前の引数拒否に使う。FILE不足はargparse、空FILEは解析後の明示検査。省略を空文字と同一視しない。
- 葉は相互importせず、純粋段にはI/O/print/exitを入れない。合成importの根拠は主要類例A:7-10、各葉の全importはsources:2、tokenizer:3-4、aggregator:2-3、formatters:2。
- 認証/DB/ネットワーク/ログ基盤の共通パターンは適用外。新たに導入しない。

### 「I/Oなし」を禁止spyで証明する

出典：`tests/test_cli.py:145-154`。

```python
    calls = []

    def forbidden(*args, **kwargs):
        calls.append((args, kwargs))
        raise AssertionError("version must not construct parser, acquire input, or aggregate")

    monkeypatch.setattr(cli.FileSource, "read_text", forbidden)
    for name in ["FileSource", "build_parser", "iter_tokens", "count_words", "top_words",
                 "format_text", "format_json"]:
        monkeypatch.setattr(cli, name, forbidden)
```

同試験の163-170行はSystemExit/capsysbinaryと`calls == []`を確認する。除外向けは対象を新取得入口・stat/openへ合わせる。help/引数不正でparser自体を禁止すると必要な解析まで壊すため、上記対象リストをそのままコピーしない。重複前pathを検査しない証明はpath別spyとし、最後のpathまで禁止しない。空stdoutは未取得の証明にならない。

### 待機リスクはtimeoutとfinallyで包む

出典：`tests/test_cli.py:127-136`。

```python
    try:
        stdout, stderr = process.communicate(timeout=3)
        assert stdout == b"wordfreq 0.1.0\n"
        assert stderr == b""
        assert process.returncode == 0
    finally:
        if process.poll() is None:
            process.kill()
        process.wait(timeout=3)
        fifo.unlink()
```

形だけ共有し、除外FIFO拒否の期待値はstdout空・役割/path/原因を持つstderr・終了2に置き換える。既知FIFO/deviceはopen未実行spy、競合差替えはread禁止＋bounded childで別確認。O_NONBLOCK等の利用可否を未確認OS全体の保証へ拡張しない。

### 既存formatterは変更せず、空結果/順序/非破壊を守る

出典：`wordfreq/formatters.py:5-13`（補助読解。主要類例探索は増やさない）。

```python
    return "".join(f"{count}\t{word}\n" for word, count in pairs)
```

7行。JSONは12-13行：

```python
    items = [{"word": word, "count": count} for word, count in pairs]
    return json.dumps(items, ensure_ascii=True) + "\n"
```

除外をformatterへ実装しない。`tests/test_formatters.py:11-15`のリスト不変/空text、21-28行の順序/不変/末尾改行、31-35行の`assert format_json([]) == "[]\n"`を回帰利用する。新機能の全除外は実CLIでもbytes確認する。

### 既存stackと受入境界

`pyproject.toml:5-11`は`dependencies = []`、devはpytestのみ。新規依存、設定、環境保証、性能制限を作らない。RESEARCHの197/389 passedは過去の既存ベースラインであり、本マッピング工程では試験を実行していない。後続でunit＋実CLI＋全既存回帰＋help/README現物対照を別々に記録する。

## No Analog Found

| File / Capability | Role | Data Flow | Reason / planner action |
|---|---|---|---|
| `README.md` の使い方 | utility（利用案内） | transform | 現README:1-3に利用例や規則説明がない。spec:154-162、CONTEXT D-10/D-11に基づいて構成し、helpと対照する。ファイル単位のno matchはこの1件のみ。 |
| `wordfreq/sources.py` 内の通常性検査・競合対策 | service | file-I/O | ファイル自体にはexact類例があるが、既存FileSourceにはstat/fstat/特殊ファイル拒否の実装がない。RESEARCH:121-125の裁量候補を使い、既存コードを完成済み対策と誤認しない。追加のno-matchファイルには数えない。 |
| `wordfreq/tokenizer.py` 内のLF限定行パーサ | utility | transform | casefold/純粋関数のexact類例はあるが、行解釈は未実装。spec:9-57/AD-103に従う差分であり、既存語抽出を除外行へコピーしない。追加のno-matchファイルには数えない。 |

## Metadata

- **Scope:** Phase 05 `wordfreq --exclude FILE`、REQ-03/04/05（FR-101/102/103）、SM-101/102。実装は後続工程。
- **Repository:** `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/plugin-data/agent-plugin-argonauts-55aeafc7/line/r-f410a419/work`
- **Analog search scope:** trackedの`wordfreq/`、`tests/`、`README.md`、`pyproject.toml`。ディレクトリ列挙は`git ls-files -- ...`で実施。本文を読んだsource/test/doc/config参照ファイルは13件（変更候補10＋非変更参照3）。要求・工程入力文書とcanonical mapper定義はこの件数に含めない。
- **Primary strong anchors:** 5件（CLI、sources、tokenizer、aggregator、CLI試験）。この時点で探索を停止し、対応単体試験・formatter・README・定義は既知の補助参照として読解。新しい類例を探すための広域走査はしていない。
- **Classification counts:** 10件、exact 9、role-match 0、no match 1。すべて既存ファイルへの後続変更候補。新規ファイルの必須追加0。
- **Tracked-source verification:** 記載した全source/test/README/pyprojectパスは`git ls-files -- wordfreq tests README.md pyproject.toml HERMES.md .hermes .agents`で追跡を確認。runtime/install mirrorは類例にしていない。
- **Recency:** 対象の直近履歴を確認。CLI/CLI試験対象の最新該当commitは`e3c76cc`、sources/tokenizer/aggregatorは`c654371`。同role+flowの実際の変更先を最優先し、直近CLIの版先行契約も維持する。
- **Project context discovery:** repo直下`HERMES.md`、`.hermes/HERMES.md`、`.hermes/skills`、`.agents/skills`はいずれも不存在。大きなAGENTSや他profileのruntime mirrorは参照していない。
- **Required reading:** CONTEXT→RESEARCHを最初に全文読解。その後canonical集約PRD、feature PRD/spec/architecture、親PRD/architecture、ROADMAP/REQUIREMENTS/STATEを確認。各コード範囲の再読なし。
- **Date:** 2026-12-02、terminal実測`2026-12-02T22:06:17+09:00`。
- **Existing gate:** `.planning/STATE.md:3-6,61-64`はPhase 04 `human_needed`、4件の人間判断待ち。`.planning/ROADMAP.md:43-48`のPhase 04依存を解除しない。計画参照は可能だが、実装開始・受入・次工程への自動承認ではない。
- **Execution boundary:** この工程が書くのは本`05-PATTERNS.md`のみ。ソース・試験・README・状態ファイルは未変更。テスト作成/実行、branch変更、公開、board遷移はしていない。
- **Tool issue:** 最初の読取り専用探索コマンドは`python3 -c`を含むため承認制御で拒否された。実行成功扱いにせず、shellの存在確認・date・git読取りへ切り替えて必要情報を取得した。
