# Phase 09: wordfreq 割合表示 - Pattern Map

**Mapped:** 2026-12-04（JST、`date -Iseconds`実測）  
**Files analyzed:** 後続変更予定4ファイル、新規製品ファイル0  
**Analogs found:** 4 / 4（ファイル単位のrole + data flow一致）  
**Distinct analog sources:** 5（変更対象自身4 + 読取専用aggregator 1）

本書は計画用の現物パターン割当である。`--percent`の実装・新試験・機能受入・公開・phase完了・board task closeは行わない。引用コードはすべて現在の既存コードであり、新機能の完成例ではない。完全一致制限とhalf-upには既存の完全一致実装analogがなく、下記で能力単位のgapを明示する。

## File Classification

CONTEXT D-01〜07とRESEARCH「計画する変更面」「Wave 0 Gaps」から、次の4ファイルを後続変更対象として抽出した。新helperと局所parser拡張は既存モジュール内に置く計画であり、追加モジュール・fixtureファイル・conftestの新設は要求されていない。

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `wordfreq/__main__.py`（変更予定） | controller / CLI composition | request-response + file-I/O + batch | 同ファイル`build_parser`、`main`、`--exclude-short`登録 | exact（role + flow）。percentだけの省略拒否はgap |
| `wordfreq/formatters.py`（変更予定） | utility / formatter | transform（順序付きpairs → 完成文字列） | 同ファイル`format_text`、`format_json` | exact（role + flow）。half-upとtotal APIはgap |
| `tests/test_cli.py`（変更予定） | test / integration + boundary | request-response + file-I/O + batch | 同ファイルbytes runner、min-count delegate、help/旧alias/短語bytes行列 | exact（role + flow） |
| `tests/test_formatters.py`（変更予定） | test / unit | transform | 同ファイル純粋formatter契約試験 | exact（role + flow）。数値境界期待値は新規 |

### 明示参照されるが変更対象ではないファイル

| File / 群 | Role | Data Flow | 扱い |
|---|---|---|---|
| `wordfreq/aggregator.py` | utility / counting + selection | streaming → batch → transform | 5番目の補助analog。Counterと順序の意味を確認するだけ。変更しない |
| `wordfreq/tokenizer.py` | utility / normalization | transform / streaming | RESEARCHで照合済みの計数前段。抽出・casefoldを変更しない |
| `wordfreq/sources.py` | adapter / source | file-I/O | RESEARCH参照の取得境界。CLIのInputError処理を維持し、変更しない |
| `tests/test_aggregator.py` | test / unit | transform | 既存回帰の候補であり、割合用に変更する必要はない |
| `pyproject.toml` | config | build/configuration | `dependencies = []`（8行）、`dev = ["pytest"]`（11行）を直接確認。依存追加・版固定・設定変更なし |
| `README.md`、開発環境・配布・CI定義 | documentation / config | document / build | CONTEXT D-07の対象外。新しい割合案内はCLI helpのみ |
| CONTEXT / RESEARCH、統合PRD、REQ / ROADMAP / STATE、feature・親PRD/architecture、OpenSpec、Phase07保存検証 | planning / specification | document | 読取入力。記録差分の修復や受容更新はしない |

ファイル数の4は変更予定コード/試験だけを数える。上表の参照ファイル、PATTERNS自体、将来のPLAN等を実装ファイル数へ加算しない。

## Pattern Assignments

### `wordfreq/__main__.py`（controller、request-response + file-I/O + batch）

**Analog:** 自身の通常CLI経路。`git ls-files -- wordfreq/__main__.py`で追跡を確認。直近変更`77b4097`（2026-12-03、min-count追加）。他のCLIや導入済みmirrorより、今回の拡張位置と既存引数契約が完全に一致する。

**Imports — `wordfreq/__main__.py:2-11`**

```python
import argparse
import errno
import os
import sys

from .aggregator import count_words, filter_counts, filter_short_words, top_words
from .formatters import format_json, format_text
from .sources import ExclusionFileSource, FileSource, InputError
from .tokenizer import iter_exclusion_words, iter_tokens
from .versioning import resolve_version, VersionError
```

CLIだけが各段を相対importして合成する。percentage helperをCLIへimportしたり、formatterからaggregatorをimportしたりしない。

**Flag / 静的help — `wordfreq/__main__.py:94-100`**

```python
    parser.add_argument(
        "--exclude-short", action="store_true", default=False,
        help=("optionally exclude words shorter than 2 Unicode code points after "
              "normalization; apply the same length condition to numbers. "
              "Omitted: no length exclusions."),
    )
    return parser
```

値なし・既定falseと静的helpの型を踏襲する。ただしそのままpercentへコピーすると標準の一意省略受理も継承するため不十分。`build_parser`は現在通常の`argparse.ArgumentParser`（73〜78行）で、percent限定の候補除外hookは存在しない。一括`allow_abbrev=False`は禁止。RESEARCH 161〜167行の局所subclass案は**新規案**として扱い、private candidate tupleの長さを固定せずactionで絞る。完全一致・等号値拒否は標準parserへ残し、既存単一parserを維持する。別parserや全argv事前検証へ置き換えない。

**Validation — `wordfreq/__main__.py:120-127`**

```python
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be >= 1")
    if args.min_count < 1:
        parser.error("--min-count must be >= 1")
    if args.exclude == "":
        parser.error("--exclude requires a non-empty FILE")
```

`--top`の`type=int`（80行）、`--format`のchoices/default（86行）とこの検証順を保持する。失敗時は入力を読まない。percentの真prefixと値付き指定はexit 2・空stdoutとし、旧引数の原因診断は変えない。

**Errors / 分母挿入点 / 完成後write — `wordfreq/__main__.py:128-147`**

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
    tokens = iter_tokens(text)
    if args.exclude_short:
        tokens = filter_short_words(tokens)
    counts = count_words(tokens, excluded)
    pairs = top_words(filter_counts(counts, args.min_count), args.top)
    output = format_json(pairs) if args.format == "json" else format_text(pairs)
    sys.stdout.write(output)
    sys.exit(0)
```

- 全件数Nの唯一の取得位置は、一度作る`counts`（143行）を保持したCLI内、`filter_counts`/`top_words`（144行）より前。`sum(counts.values())`という取得は後続追加であり現物にはまだない。
- min-countは表示候補選別なのでNを縮めない。短語・FILE除外は計数前のため、現行Counterに入った語だけが分母になる。
- 有効時だけ選択済みpairsへkeyword `total=N`を添える。無指定は145行の一引数呼出し契約を維持する。本文・Counterはformatterへ渡さない。
- stdout書込みと終了はここだけ。formattersにprint/exitを追加せず、途中行を逐次出力しない。入力失敗1と除外失敗2を混同しない。

**既存version優先を局所拡張で壊さない — `wordfreq/__main__.py:14-20`**

```python
def _has_version(argv: list[str]) -> bool:
    for token in argv:
        if token == "--":
            break
        if token == "--version":
            return True
    return False
```

`main`の103〜120行ではこの判定・version終了がparser構築より前。これはversion専用の既存契約であって、percent事前走査のanalogではない。percent拒否をこの分岐より前へ置かない。最初の`--`以後はfilename領域として扱う。

**Testing:** 下記`tests/test_cli.py:568-663`のdelegate / I/O guardと、2325〜2336行の旧alias行列を対応させる。helpは836〜875行を参照する。

### `wordfreq/formatters.py`（utility、transform）

**Analog:** 自身の純粋text/json整形。追跡確認済み。直近変更`c654371`（2026-12-01、初期製品）。新しさより同じ入出力契約を優先し、min-count等の別役割に直列化を移さない。

**Imports / core / 空結果 — `wordfreq/formatters.py:1-13`（全体）**

```python
"""Pure output formatting; callers own writing and exit decisions."""
import json


def format_text(pairs: list[tuple[str, int]]) -> str:
    """Format count-first tab-separated lines, or nothing for no pairs."""
    return "".join(f"{count}\t{word}\n" for word, count in pairs)


def format_json(pairs: list[tuple[str, int]]) -> str:
    """Format ordered word/count objects as one ASCII-safe JSON line."""
    items = [{"word": word, "count": count} for word, count in pairs]
    return json.dumps(items, ensure_ascii=True) + "\n"
```

**Copy / adapt:**

- 両APIへkeyword-only `total: int | None = None`を追加する場所。`total is None`が無効であり、`if total`ではN=0と区別できない。旧一引数経路の文字列・JSON空白・ASCIIエスケープ・LFはそのまま保つ。
- pairsをその順に走査して文字列へ写像する。再集計・再ソート・破壊・ファイルI/Oなし。JSON手結合やencoder新設をしない。
- 共通helperはこのモジュール内に新設する計画。AD-102の`q = (20000*c + N) // (2*N)`は仕様由来であり、上の引用に存在する実装ではない。中間float/`round`禁止、textはqの整数商/余りで2桁と`%`、JSONは整数q確定後のq/100を数値として出す。
- 有効textは`件数\t百分率%\t語\n`、JSONはword/count/percentageの挿入順とする。JSON末尾ゼロの字句固定は不要。
- 空pairsは従来のjoin/内包表記の空写像を踏襲しhelperを呼ばない。N=0だけでなく、min-countが全候補を落としたN>0でも空結果のままにする。

**Error / validation:** 現物にcatch、argv検証、print、exitはない。CLIが有効なデータを渡す境界を保ち、formatterへ入力取得や新しいCLI診断を移さない。空pairsにダミー語や除算を足さない。

**Testing:** `tests/test_formatters.py:7-46`の独立期待値、非破壊、巨大件数、ASCII/LF検査を拡張する。既存試験はtotalもpercentageも検証していない。

### `tests/test_cli.py`（test、request-response + file-I/O + batch）

**Analog:** 自身の最新min-count試験と旧bytes試験。追跡確認済み。直近変更`634469a`（2026-12-03）。ファイルは2603行なので先に定義検索を行い、必要範囲のみ非重複で読んだ。README再現や配布群をこの文書作成のために実行しない。

**Imports / runner — `tests/test_cli.py:2-12,24-28`**

```python
import json
import os
from pathlib import Path
import shutil
import socket
import stat
import subprocess
import sys
import tomllib

import pytest
```

```python
def run_cli_bytes(*args, cwd=ROOT, env=None):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *map(str, args)],
        cwd=cwd, env=env, capture_output=True, timeout=10,
    )
```

旧bytes回帰は`text=True`の別runner（17〜21行）ではなくこれを使う。argv配列、独立stdout/stderr、timeoutを保持する。後続試験の入力は`tmp_path`に作る。

**旧bytesの独立oracle — `tests/test_cli.py:1406-1420,1424-1430`から抜粋**

```python
    pytest.param(b"bb aa 12", [], b"1\t12\n1\taa\n1\tbb\n", id="default-text"),
    pytest.param(b"bb aa 12", ["--format", "json"],
                 b'[{"word": "12", "count": 1}, {"word": "aa", "count": 1}, '
                 b'{"word": "bb", "count": 1}]\n', id="ordered-json"),
    pytest.param(b"", ["--format", "text"], b"", id="empty-text"),
    pytest.param(b"", ["--format", "json"], b"[]\n", id="empty-json"),
```

```python
def test_short_output_bytes_matrix(tmp_path, data, options, expected):
    path = tmp_path / "input.txt"
    path.write_bytes(data)
    result = run_cli_bytes(path, "--exclude-short", *options)
    # Compare the entire stream, including JSON spaces, ASCII escapes and LF.
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data
```

抜粋間の行は省略している。これは`--exclude-short`の試験なので、その有効化をpercent未指定baselineへ無条件にコピーしない。**固定bytes oracleを使う形式**を流用し、非空・同数・Unicode・空 × text/json × 既定/明示topの変更前実CLI出力を後続実装前に固定する。変更後の製品formatterから期待値を生成しない。旧エラーはusage以外の原因診断・終了・空stdoutを厳密比較する。

**分母の単一所有を観測するdelegate — `tests/test_cli.py:581-601,603-608,623-625`から抜粋**

```python
    def count(tokens, excluded):
        assert calls == []
        tokens = list(tokens)
        assert tokens == ["apple", "apple", "apple", "banana", "banana", "cherry", "pear"]
        assert excluded == frozenset({"pear"})
        calls.append("count")
        result = original_count(iter(tokens), excluded)
        assert result == Counter({"apple": 3, "banana": 2, "cherry": 1})
        saved["counts"], saved["snapshot"] = result, result.copy()
        return result

    def filter_counts(counts, min_count):
        assert calls == ["count"]
        assert counts is saved["counts"]
        assert min_count == threshold
        calls.append("filter")
        result = original_filter(counts, min_count)
        assert counts == saved["snapshot"]
        assert result is not counts
        saved["filtered"] = result
        return result
```

```python
    def select(counts, n):
        assert calls == ["count", "filter"]
        assert counts is saved["filtered"]
        assert n == (10 if top is None else top)
        calls.append("top")
        return original_top(counts, n)
```

```python
    assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert calls == ["count", "filter", "top"]
```

実関数へdelegateし、Counter identity/非破壊・一度だけの計数・filter→top段順を検査する方法をコピーする。有効時専用formatter spyで全Counter由来のtotalとpairs identityを観測し、top/min-count違いで割合が不変になることを実CLI両形式でも確認する。無指定経路は既存`def format_pairs(pairs):`（310〜313行）の一引数spyが残るため、常時`total=None`を渡してはならない。339〜391行の連続main試験はpercent有→無→有の状態漏れ回帰のanalogになる。

**help / 終端とI/O禁止 — `tests/test_cli.py:633-643,646-663`から抜粋**

```python
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("terminal argv must not acquire files or run the pipeline")

    def guard(original):
        def observed(name, *args, **kwargs):
            if not isinstance(name, int) and os.fspath(name) in targets:
                return forbidden(name, *args, **kwargs)
            return original(name, *args, **kwargs)
        return observed
```

```python
    with monkeypatch.context() as patcher:
        for source in (cli.FileSource, cli.ExclusionFileSource):
            patcher.setattr(source, "read_text", forbidden)
        patcher.setattr(sources.os, "stat", guard(sources.os.stat))
        patcher.setattr(sources.os, "open", guard(sources.os.open))
        patcher.setattr(sources, "open", guard(builtins.open), raising=False)
        for name in ("iter_exclusion_words", "iter_tokens", "filter_short_words",
                     "count_words", "filter_counts", "top_words", "format_text", "format_json"):
            patcher.setattr(cli, name, forbidden)
```

同helper末尾（659〜663行）は`pytest.raises(SystemExit)`、`capsysbinary.readouterr()`、`assert calls == []`で終了を観測する。入力なし`--help`と`--percent --help`がこのguard下でもexit 0/空stderrとなるよう後続で拡張する。

**helpのレイアウト正規化 — `tests/test_cli.py:847-850,857-866`**

```python
    def normalize(data):
        decoded = data.decode("utf-8")
        uncolored = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", decoded)
        return " ".join(uncolored.split())
```

```python
    monkeypatch.setenv("COLUMNS", columns)
    result = run_cli_bytes(*args)
    observed = _min_count_terminal_main(args, {"missing.txt", ""}, monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert result.returncode == code
    if code == 0:
        assert result.stderr == b""
        text = normalize(result.stdout)
        assert "--min-count N" in text
        assert description in text
```

分母・2桁・text/json・`%`を説明する新descriptionを検査する。ANSI/折返し正規化は**helpの表示照合だけ**に適用する。旧stdout bytesや原因診断の比較をこのnormalizeで緩めない。現物helpに`%%`の実例はないため、RESEARCH 239〜245行のargparse公式規則（help文字列中のliteral `%`は`%%`）を使い、実際のstdoutでは単一`%`とtraceback不在を確認する。

**parser省略形を保持する現物 — `tests/test_cli.py:2325-2336`**

```python
@pytest.mark.parametrize("top_option", ["--t", "--to", "--top"])
@pytest.mark.parametrize("format_option", ["--f", "--fo", "--for", "--form", "--forma", "--format"])
def test_old_unique_abbreviations_match_complete_options(tmp_path, top_option, format_option):
    path = tmp_path / "input.txt"
    path.write_text("zoo apple apple bee", encoding="utf-8")
    result = run_cli_bytes(path, top_option, "2", format_option, "json")
    complete = run_cli_bytes(path, "--top", "2", "--format", "json")
    assert result.stdout == complete.stdout
    assert result.stderr == complete.stderr == b""
    assert result.returncode == complete.returncode == 0
    assert json.loads(result.stdout) == [{"word": "apple", "count": 2},
                                       {"word": "bee", "count": 1}]
```

この正例行列と対になる新負例は`--p`、`--pe`、`--per`、`--perc`、`--perce`、`--percen`、`--percent=1`、`--percent=value`。完全一致の値なし指定を正例にし、旧min-count/短語省略形・exclude曖昧形・version優先・`--`以後filenameも保存する。`--percent`の拒否を理由に全省略形を拒否しない。

**入力失敗の観測 — `tests/test_cli.py:70-80,181-187`**

```python
    for name in ("iter_tokens", "filter_short_words", "count_words", "filter_counts",
                 "top_words", "format_text", "format_json"):
        monkeypatch.setattr(cli, name, forbidden)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (
        result.returncode, result.stdout, result.stderr)
    assert calls == [str(path)]
    assert forbidden_calls == []
```

```python
        assert result.returncode == (1 if role == "input" else 2)
        assert result.stdout == b""
        assert os.fsencode(target) in result.stderr
        assert reason in result.stderr
        assert len(result.stderr.splitlines()) == 1
        assert b"Traceback" not in result.stderr
        assert (b"exclusion file:" in result.stderr) == (role == "exclude")
```

同じパス・localeでpercent有無のInputError診断を比較し、下流未到達を検査する。実権限拒否は143〜152行のようにOSがchmodを迂回した場合skipを明記し、PermissionError注入を実権限拒否の実測と呼ばない。既存のfilename不足・余剰・top不正・format不正・UTF-8・空入力は2403〜2459行にもある。

### `tests/test_formatters.py`（test、transform）

**Analog:** 自身の純粋契約試験。追跡確認済み。直近変更`c654371`（2026-12-01）。2〜4行のimportsは`importlib`、`importlib.util`、`json`。製品関数をテスト内でimportし、文字列/解析結果を独立期待値と比較する。

**textと非破壊 / 空 / Unicode — `tests/test_formatters.py:7-15`**

```python
def test_format_text_count_tab_word_lines():
    assert importlib.util.find_spec("wordfreq.formatters") is not None, "formatting module is required"
    from wordfreq.formatters import format_text

    pairs = [("hello", 3), ("world", 1)]
    assert format_text(pairs) == "3\thello\n1\tworld\n"
    assert pairs == [("hello", 3), ("world", 1)]
    assert format_text([]) == ""
    assert format_text([("日本語", 1)]) == "1\t日本語\n"
```

**JSON数値/巨大整数/LF — `tests/test_formatters.py:18-28`**

```python
def test_format_json_preserves_order_and_integer_counts():
    formatters = importlib.import_module("wordfreq.formatters")
    assert callable(getattr(formatters, "format_json", None)), "format_json is required"
    pairs = [("hello", 10**100), ("world", 1)]
    output = formatters.format_json(pairs)
    assert json.loads(output) == [
        {"word": "hello", "count": 10**100}, {"word": "world", "count": 1}
    ]
    assert output.endswith("\n")
    assert output.count("\n") == 1
    assert pairs == [("hello", 10**100), ("world", 1)]
```

**ASCIIエスケープと往復 — `tests/test_formatters.py:38-46`**

```python
def test_format_json_escapes_unicode_and_round_trips():
    from wordfreq.formatters import format_json

    word = '日本語"\\\n'
    output = format_json([(word, 3)])
    assert "\\u65e5" in output
    assert output.isascii()
    assert output.count("\n") == 1
    assert json.loads(output) == [{"word": word, "count": 3}]
```

**後続で拡張すべき検査:**

- 旧一引数と明示`total=None`は旧出力。有効整数totalでは両形式の意味が一致し、意図的に未整列のpairsでも再ソートしない。
- N=32,c=1のtextは`1\t3.13%\trare\n`、JSON数値は3.13。N=20000,c=201/1の1.01/0.01、微小正数の0.00%/数値0、100%、独立丸めで合計補正なし、巨大整数helperを追加する。これらは既存試験ではなく確定仕様由来の新ケース。
- JSONは解析値と数値型（bool/文字列ではない）を検査し、word/count/percentageのキー順とASCII/LFは別assertにする。100対100.0や0対0.0の字句差だけで不合格にしない。
- 空pairsでtotal=0 / 正のtotalの双方、helperを呼ばないこと、pairs非破壊、両formatterが同じhelperを使うことを検査する。31〜35行の`[]\n`期待値を保つ。
- 例外捕捉で失敗を隠さずpytest assertionで契約を固定する。CLI exit/error契約は前節へ分離する。

## Shared Patterns

### 1. CLIが合成・分母を所有し、各純粋段は意味を重複所有しない

**適用先:** CLI、両formatter、その試験。  
**現物:** `wordfreq/__main__.py:140-147`（上掲）と補助analog `wordfreq/aggregator.py:14-28`。

```python
def count_words(
    tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()
) -> Counter[str]:
    """Count tokens not exactly present in the normalized exclusion set."""
    return Counter(token for token in tokens if token not in excluded)


def filter_counts(counts: Counter[str], min_count: int) -> Counter[str]:
    """Copy counts at or above the validated positive threshold, unchanged."""
    return Counter({word: count for word, count in counts.items() if count >= min_count})


def top_words(counts: Counter[str], n: int) -> list[tuple[str, int]]:
    """Return up to n pairs by descending count, then ascending word."""
    return sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]
```

この5番目のanalogも追跡確認済み、直近変更`77b4097`（2026-12-03）。importsは同ファイル2〜4行の`Counter` / `Iterable, Iterator` / `AbstractSet`。Nを`filter_counts`の新Counterから取得すると既存段順の意味が変わる。countの結果だけをCLIで合計し、formatterは渡されたtotalを使う。aggregator自体には割合引数・丸め・表示を追加しない。

固定反例はRESEARCHの`apple apple apple banana banana cherry`。min-count=2、top=1でも分母は全Counterの6であり、filter後5・表示語だけの3ではない。min-countで全表示が消えてもNを0に作り直さない。これは新しい集計方針ではなく現物段順とD-02の合成である。

### 2. None sentinelと既定互換を、呼び方・bytesの両方で守る

**適用先:** CLI / formatters / 両試験。現物の一引数formatter（`formatters.py:5-13`）と一引数spy（`test_cli.py:310-313`）を維持する。APIの有効/無効はNoneか整数かで表現し、ゼロのtruthinessで決めない。旧bytesは固定独立期待値＋変更前実出力、段順は実delegateで別々に確かめる。

### 3. 失敗・終了・ストリームはCLIの責務

**適用先:** CLI / CLI試験。`__main__.py:120-147`の検証→取得→変換→完成writeという順を保存する。引数2、本文InputError 1、除外取得2、通常成功0。formattersにはログ/診断/exit/catch-allを足さない。helpの表示正規化と、旧診断本文の厳密比較を混同しない。

### 4. 省略形とhelpは別の受入軸

**適用先:** parserとCLI試験。`--exclude-short`のstore_trueだけではpercent厳密名制約を満たさない。旧alias行列は受理、percent真prefixは拒否、完全一致とhelpは成功の三方向で検査する。helpのliteral `%`は`%%`で登録し、表示結果には単一`%`を求める。version先行終端と最初の`--`の境界を変えない。

### 5. 非該当の横断基盤を追加しない

**Auth / authorization / session / database / transaction:** 非該当。ローカル単一プロセスの読取りCLIであり、新設しない（feature architecture 74〜76行）。OS読取権限は既存InputError境界と試験で扱う。Web controller、middleware、CRUD repository、外部API、暗号、永続キャッシュ、監視基盤をanalogとして持ち込まない。

## No Analog Found

**ファイル単位:** 該当なし（4 / 4にrole + flow一致の既存実装/試験あり）。ただしexactはファイルの責務・流れが一致するという意味で、割合機能が既に実装されているという意味ではない。

| File / 能力 | Role | Data Flow | Reason / 後続の根拠 |
|---|---|---|---|
| `wordfreq/__main__.py`内のpercentだけの省略候補除外 | controller / parser | request-response | `wordfreq/`検索でArgumentParser通常生成しかなく、`_get_option_tuples`のoverrideなし。RESEARCH 161〜167行の局所拡張案を出発点に、旧alias/真prefix/値付き/help/versionで確認する。stdlibや導入mirrorを追跡source analogとは数えない |
| 同ファイルhelpのliteral `%` | controller / help | request-response | 現物helpに`%%`実例なし。既存静的helpパターン + RESEARCH 239〜245行の公式argparse規則を用い、両help経路を実測する |
| `wordfreq/formatters.py`内の共通整数half-upとkeyword-only total | utility | transform | 現物13行には丸めhelperもtotalもない。AD-101/102とCONTEXT D-02〜04が実装根拠。新ファイルを作らず同モジュールに置く |
| 両試験ファイルのpercentage境界・型・共通helper観測 | test | transform / request-response | 既存はword/countのみ。構造は上掲analogを流用できるが、3.13・1.01・0.01等の期待値と専用spyは新規に必要 |

## Metadata

- **Scope:** Phase09 / r-a42f35be / REQ-12〜REQ-16（FR-101〜105）。CONTEXT・RESEARCHとactive role全文を最初に読み、canonical refsの統合PRD、要求、roadmap、feature PRD、OpenSpec、feature architecture、親PRD、親AD-1〜8、指定現物を照合した。
- **Workspace:** `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/plugin-data/agent-plugin-argonauts-55aeafc7/line/r-a42f35be/work`。`pwd`で確認。
- **Project instructions:** root `HERMES.md` / `.hermes/HERMES.md` / `.hermes/skills` / `.agents/skills`は直接探索でnot_found。追加ローカル規約を補作しない。
- **Analog search scope:** `wordfreq/`と`tests/test_cli.py`の定義・機能検索、指定小ファイルの全読取。3〜5件ルールに従い、5件のstrong analogで探索終了。mirrorや外部stdlibを既存analogとして採用していない。
- **Files scanned:** analog source 5ファイル（CLI 151行、formatters 13行、aggregator 28行、CLI試験2603行、formatter試験46行）。別途`pyproject.toml`14行は非変更設定の照合。行数は`wc -l`実測。
- **Large-file read coverage:** `tests/test_cli.py`は先行検索後、1〜211、280〜391、560〜663、830〜875、1395〜1444、2320〜2470のみを非重複で読取。同一範囲の再読取なし。
- **Tracked-source verification:** `git ls-files -- wordfreq/__main__.py wordfreq/formatters.py wordfreq/aggregator.py tests/test_cli.py tests/test_formatters.py`が5パスすべてを返した。すべてroot repoの追跡ファイルであり、nested submodule/mirrorの採用なし。
- **Counts:** 変更予定4、新規製品ファイル0、exact 4、role-only 0、flow-only 0、ファイル単位no-analog 0、distinct analog source 5。能力gapはNo Analog Foundの4行に分離した。
- **Pattern extraction date:** 2026-12-04 JST。
- **Verification boundary:** 本工程で製品試験を実行していない。RESEARCH記載の66 passedは研究工程のbaselineであって本mapperの実行結果でも割合受入でもない。ソース/試験/README/pyprojectの作業前diffは空で、既存のplanning等の変更は触らない。
- **Dependency / issues:** `.planning/STATE.md:25-31`と`.planning/ROADMAP.md:83-104`はPhase07を計画・実行ゲートありと記録する一方、現物にmin-countがあり、保存`07-VERIFICATION.md:1-5`は`human_needed`。現物をanalogに使うが記録差分を解決済み・依存受容済みにしない。親PRD OQ-4の未受容も保持する。開始許可は後続担当が照合する。
- **Only artifact written:** `.planning/phases/09-r-a42f35be-wordfreq-text-json/09-PATTERNS.md`。実装、公開、commit、状態更新、別ファイル変更を行わない。
