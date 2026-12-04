"""Run the CLI in a real subprocess with separate output streams."""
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

ROOT = Path(__file__).resolve().parents[1]


# Independent literal captured from README before plan 10-03 edits.
SORT_README_BEFORE = r'''# argonauts-uat public

Argonauts v1.10 acceptance test repository.

## 使い方

リポジトリのルートから `python3 -m wordfreq 入力ファイル` で単語頻度を集計します。
`--top` は1以上（既定10）、`--format text`（既定）または `--format json` を指定できます。
入力からはUnicodeの連続した単語文字（`\w+`）を抽出します。

### 除外ファイルの例

UTF-8の入力 `apple apple pear` と除外項目 `APPLE` をファイルへ書き、実行します。
以下のコマンドはリポジトリのルートで実行します。既存の同名ファイルを上書きするため、
`input.txt` と `exclude.txt` がないことを確認してから試してください。
ファイル作成後の集計自体は、入力・除外のどちらにも書き込みません。

```sh
python3 -c 'from pathlib import Path; Path("input.txt").write_text("apple apple pear\n", encoding="utf-8"); Path("exclude.txt").write_text("APPLE\n", encoding="utf-8")'
python3 -m wordfreq input.txt --exclude exclude.txt --top 2
```

結果は `pear` が1件だけです。textの出力バイト表現は `1\tpear\n`（件数、タブ、語、改行）です。
同じコマンドに `--format json` を足すと `[{"word": "pear", "count": 1}]` と末尾改行を返します。

### 除外ファイルの書き方

- `--exclude FILE` はUTF-8の通常ファイルを指定します。通常ファイルへのシンボリックリンクも使えます。
  FIFOやデバイスなどの非通常ファイルは、開いて待機・内容読み取りをせず拒否します。
- 1行1語（1項目）です。行境界はLFとCRLFだけです。
  単独CR、U+2028、U+0085は行内では分割しません。
- 各行の前後のUnicode空白を `str.strip()` で除きます。
  U+3000、U+00A0や、行の前後にあるCR・U+2028・U+0085も対象です。
  空行・空白だけの行と、前後空白を除いた後に `#` で始まるコメント行は無視します。
- ファイル先頭のBOM（U+FEFF）は1つだけ除きます。二重BOMの2つ目や途中のBOMは保持します。
- 入力語と除外項目を同じUnicode `casefold()` でそろえ、大文字・小文字を区別せず完全一致で比較します。
  `Straße` と `STRASSE` は一致します。重複項目は結果に影響しません。
  NFC/NFD変換はしません。例えば入力NFCの `café` と除外NFDの `café` は一致しません。
- 行全体を1項目とし、分割、インラインコメント除去、部分一致、正規表現解釈はしません。
  `don't`、`e-mail`、`two words`、`apple # memo` はそれぞれそのまま1項目です。
  入力の `don't e-mail two words apple` から抽出される `don`、`t`、`e`、`mail`、`two`、`words`、`apple` を、これらの除外行で除くことはありません。
  行の内容を理由とした警告やエラーも出しません。

### 指定方法・結果・失敗

- `--exclude` を省略すると除外なしで従来どおり集計します。
  空またはコメントだけの除外ファイルも、指定なしと同じ結果です。
- 複数回指定すると最後のFILEだけを使います。前の指定は検査も読込もせず、併合しません。
- 除外してから計数・`--top` の上位選択を行います。件数降順、同数ならcasefold済みの語の昇順です。
  全語が除外された場合、textは標準出力が空、jsonは `[]` と末尾改行で、いずれも終了コード0です。
- `--exclude -` の `-` は通常のファイル名であり、標準入力ではありません。
  ハイフンで始まる名前は `--exclude=-x.txt` のように指定します。
- FILE不足（末尾の `--exclude`）、`--exclude=`、`--exclude ""` は引数エラーです。
  ファイルを検査せず、標準エラーに案内し、標準出力なしで終了コード2を返します。
- `--help` は除外指定の用途・規則を案内します。`--exclude missing.txt --help` は存在確認せず案内を標準出力へ出し、標準エラーは空で終了コード0です。
  ただし `--exclude --help` は先にFILE不足が見つかるため、ヘルプより引数エラーを優先します（終了2、標準出力なし、ファイル取得なし）。
- 解析と `--top`・`--min-count`・空FILEの検証後、除外ファイル、入力ファイルの順に取得します。
  `--top 0` などの引数エラーは、除外ファイルの不存在より優先します。
- 除外の不存在、非通常ファイル、権限不足、不正UTF-8は、除外ファイルという役割・指定パス・原因を標準エラーへ示し、終了コード2です。
  除外取得成功後の入力取得失敗は従来の終了コード1です。
  両方不存在（同一の不存在パスを指定した場合も含む）なら除外失敗2を先に報告します。
  これらの失敗では標準出力とトレースバックは出しません。

## Usage

Use `--min-count N` to set the minimum count (default: 1): exclude words with count < N,
keep count >= N. N must be >= 1; a smaller value is an argument error (exit code 2).
The filter is applied before top selection, including the default top 10.
Omitting the option or specifying 1 preserves existing text and JSON results.

Prerequisites: `python3` must run a compatible Python and this repository's wordfreq
from the repository root. `sample.txt` must not already exist in that root.
If it exists, do not overwrite it: use a separate working copy containing wordfreq
and this README instead. Save this input as a UTF-8 `sample.txt`:

```text
apple apple apple banana banana cherry
```

Run this single command from that repository root:

```sh
python3 -m wordfreq sample.txt --min-count 2 --top 5
```

Expected standard output (actual tabs and a final newline); exit code 0, empty stderr:

```text
3	apple
2	banana
```

Delete the `sample.txt` you created whether the command succeeds or fails.
Never remove or replace a pre-existing sample file.
'''.encode('utf-8')


SORT_README_START = b'<!-- sort-examples:start -->\n'
SORT_README_END = b'<!-- sort-examples:end -->\n\n'


def _sort_readme_commands(readme):
    import re
    import shlex

    japanese = readme.decode('utf-8').split('## 使い方\n', 1)[1].split('## Usage\n', 1)[0]
    phrases = (
        '`--sort` の既定値は `count`',
        '`--sort count` は件数降順、同件数なら単語昇順',
        '`--sort word` は選択済みの語をUnicodeコードポイントの辞書式昇順',
        '`--top` による上位選択後に並べ替え',
        '上記の頻度順の説明は、`--sort` 省略時と `--sort count` 時に適用',
        'UTF-8', '`z z a`', r'`2\tz\n1\ta\n`', r'`1\ta\n2\tz\n`',
        '標準エラーは空、終了コード0',
    )
    for phrase in phrases:
        assert phrase in japanese, ('missing sort README contract', phrase)
    commands = re.findall(r'^```sh\n([^\n]+)\n```$', japanese, re.MULTILINE)
    expected = [['python', '-m', 'wordfreq', '<file>', '--sort', mode]
                for mode in ('count', 'word')]
    actual = [shlex.split(command) for command in commands]
    assert actual == expected
    return actual


def _sort_readme_run(argv, mode, directory, runner=None):
    # Validate an independent allowlist BEFORE creating files or executing anything.
    assert mode in ('count', 'word')
    assert argv == ['python', '-m', 'wordfreq', '<file>', '--sort', mode]
    interpreter = shutil.which('python')
    assert interpreter is not None, 'README requires python; do not rewrite or install it'
    assert os.path.samefile(interpreter, sys.executable), 'python must be this interpreter'
    runner = subprocess.run if runner is None else runner
    sample = directory / 'sort-input.txt'
    assert not os.path.lexists(sample), 'refuse existing file or symlink'
    created = False
    try:
        with sample.open('xb') as stream:
            created = True
            stream.write(b'z z a')
        args = list(argv)
        args[3] = str(sample)
        result = runner(args, shell=False, cwd=ROOT, env=_sort_env(),
                        capture_output=True, timeout=10)
        expected = b'2\tz\n1\ta\n' if mode == 'count' else b'1\ta\n2\tz\n'
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b'')
        assert sample.read_bytes() == b'z z a'
        return result
    finally:
        if created:
            sample.unlink()


@pytest.mark.parametrize('mode', ['count', 'word'])
def test_sort_readme_tracer(tmp_path, mode):
    commands = _sort_readme_commands((ROOT / 'README.md').read_bytes())
    _sort_readme_run(commands[0 if mode == 'count' else 1], mode, tmp_path)


def _sort_assert_readme_preserved(readme):
    assert readme.count(SORT_README_START) == 1
    assert readme.count(SORT_README_END) == 1
    before, rest = readme.split(SORT_README_START)
    inserted, after = rest.split(SORT_README_END)
    assert before + after == SORT_README_BEFORE
    assert before == SORT_README_BEFORE.split(b'## Usage\n')[0]
    assert after.startswith(b'## Usage\n')
    assert inserted
    for heading in ('## 使い方\n'.encode(), b'## Usage\n'):
        assert readme.splitlines().count(heading.rstrip(b'\n')) == 1
    first_fence = lambda value: value.split(b'```sh\n', 1)[1].split(b'```', 1)[0]
    assert first_fence(readme) == first_fence(SORT_README_BEFORE)
    assert readme.split(b'## Usage\n', 1)[1] == SORT_README_BEFORE.split(b'## Usage\n', 1)[1]


@pytest.mark.parametrize('mutation', [
    'actual', 'synthetic-good', 'old-character', 'old-blank-line', 'english-byte',
    'duplicate-japanese', 'duplicate-english', 'duplicate-insertion', 'missing-end',
])
def test_sort_readme_preservation(mutation):
    actual = (ROOT / 'README.md').read_bytes()
    _sort_assert_readme_preserved(actual)
    # Positive synthetic insertion is not the updated document as its own oracle.
    good = SORT_README_BEFORE.replace(
        b'## Usage\n', SORT_README_START + b'### synthetic addition\n' + SORT_README_END + b'## Usage\n')
    candidates = {
        'actual': actual,
        'synthetic-good': good,
        'old-character': good.replace(b'Argonauts', b'rgonauts', 1),
        'old-blank-line': good.replace(b'public\n\n', b'public\n', 1),
        'english-byte': good.replace(b'Use `--min-count', b'use `--min-count', 1),
        'duplicate-japanese': good.replace(SORT_README_START, SORT_README_START + '## 使い方\n'.encode()),
        'duplicate-english': good.replace(SORT_README_START, SORT_README_START + b'## Usage\n'),
        'duplicate-insertion': good.replace(SORT_README_START, SORT_README_START * 2),
        'missing-end': good.replace(SORT_README_END, b''),
    }
    if mutation in ('actual', 'synthetic-good'):
        _sort_assert_readme_preserved(candidates[mutation])
    else:
        with pytest.raises(AssertionError):
            _sort_assert_readme_preserved(candidates[mutation])


@pytest.mark.parametrize('mode', ['count', 'word'])
@pytest.mark.parametrize('case', [
    'success', 'nonzero', 'wrong-stdout', 'exception',
    'existing-file', 'symlink', 'dangling-symlink',
    'bad-executable', 'bad-module', 'bad-path', 'bad-option', 'bad-mode', 'extra-shell',
])
def test_sort_readme_runner_safety(tmp_path, mode, case):
    argv = ['python', '-m', 'wordfreq', '<file>', '--sort', mode]
    original_argv = argv.copy()
    sample = tmp_path / 'sort-input.txt'
    unrelated = tmp_path / 'keep.txt'
    unrelated.write_bytes(b'owned by somebody else')
    target = tmp_path / 'target.txt'
    if case == 'existing-file':
        sample.write_bytes(b'preexisting')
    elif case in ('symlink', 'dangling-symlink'):
        if case == 'symlink':
            target.write_bytes(b'untouched target')
        sample.symlink_to(target.name)
    bad = {
        'bad-executable': (0, 'sh'), 'bad-module': (2, 'other'),
        'bad-path': (3, 'unapproved.txt'), 'bad-option': (4, '--version'),
        'bad-mode': (5, 'invalid'),
    }
    if case in bad:
        position, value = bad[case]
        argv[position] = value
    if case == 'extra-shell':
        argv += [';', 'touch', str(unrelated)]
    calls = []

    def runner(args, **kwargs):
        calls.append((args, kwargs))
        assert args == ['python', '-m', 'wordfreq', str(sample), '--sort', mode]
        assert kwargs['shell'] is False
        assert kwargs['cwd'] == ROOT
        assert kwargs['capture_output'] is True and kwargs['timeout'] == 10
        assert kwargs['env']['NO_COLOR'] == '1'
        assert kwargs['env']['PYTHONIOENCODING'] == 'utf-8'
        assert 'FORCE_COLOR' not in kwargs['env']
        assert sample.read_bytes() == b'z z a'
        if case == 'exception':
            raise subprocess.TimeoutExpired(args, 10)
        expected = b'2\tz\n1\ta\n' if mode == 'count' else b'1\ta\n2\tz\n'
        return subprocess.CompletedProcess(args, 1 if case == 'nonzero' else 0,
                                           b'wrong' if case == 'wrong-stdout' else expected, b'')

    if case == 'success':
        _sort_readme_run(argv, mode, tmp_path, runner)
    else:
        error = subprocess.TimeoutExpired if case == 'exception' else AssertionError
        with pytest.raises(error):
            _sort_readme_run(argv, mode, tmp_path, runner)
    expected_calls = 1 if case in ('success', 'nonzero', 'wrong-stdout', 'exception') else 0
    assert len(calls) == expected_calls
    assert unrelated.read_bytes() == b'owned by somebody else'
    if case == 'existing-file':
        assert sample.read_bytes() == b'preexisting'
    elif case in ('symlink', 'dangling-symlink'):
        assert sample.is_symlink() and os.readlink(sample) == target.name
        if case == 'symlink':
            assert target.read_bytes() == b'untouched target'
        else:
            assert not target.exists()
    else:
        assert not os.path.lexists(sample)
    if not case.startswith('bad-') and case != 'extra-shell':
        assert argv == original_argv


@pytest.mark.parametrize('reverse', [False, True], ids=['forward', 'reverse'])
def test_sort_consecutive_main(tmp_path, monkeypatch, capsysbinary, reverse):
    from typing import Any
    from wordfreq import __main__ as cli

    monkeypatch.setenv('NO_COLOR', '1')
    monkeypatch.setenv('PYTHONIOENCODING', 'utf-8')
    monkeypatch.delenv('FORCE_COLOR', raising=False)
    path, exclusion = tmp_path / 'input.txt', tmp_path / 'exclude.txt'
    exclusion.write_bytes(b'Z\n')
    # Fixed bytes, not product formatter/order-derived expectations.
    cases = [
        (b'z z a', [], b'2\tz\n1\ta\n', {'z': 2, 'a': 1}, [('z', 2), ('a', 1)], None),
        (b'z z z a a q', ['--sort', 'word', '--percent', '--min-count', '2', '--top', '2'],
         b'2\t33.33%\ta\n3\t50.00%\tz\n', {'z': 3, 'a': 2, 'q': 1}, [('z', 3), ('a', 2)], 6),
        (b'z z a', ['--sort', 'count', '--format', 'json', '--exclude', str(exclusion)],
         b'[{"word": "a", "count": 1}]\n', {'a': 1}, [('a', 1)], None),
        (b'bb bb z a a', ['--sort', 'word', '--format', 'json', '--percent', '--exclude-short'],
         b'[{"word": "bb", "count": 2, "percentage": 100.0}]\n', {'bb': 2}, [('bb', 2)], 2),
        (b'k k k b b a', ['--sort', 'count', '--percent', '--top', '1'],
         b'3\t50.00%\tk\n', {'k': 3, 'b': 2, 'a': 1}, [('k', 3)], 6),
        (b'z z a', ['--sort', 'word', '--format', 'json'],
         b'[{"word": "a", "count": 1}, {"word": "z", "count": 2}]\n',
         {'z': 2, 'a': 1}, [('z', 2), ('a', 1)], None),
        (b'', ['--sort', 'word', '--percent', '--format', 'json'], b'[]\n', {}, [], 0),
    ]
    history, sources = [], []
    original_count, original_top, original_order = cli.count_words, cli.top_words, cli.order_words
    original_read = cli.FileSource.read_text
    original_text, original_json = cli.format_text, cli.format_json
    current: dict[str, Any] = {}

    def read(source):
        text = original_read(source)
        sources.append((source, text))
        assert text.encode('utf-8') == current['data']
        return text

    def count(tokens, excluded):
        result = original_count(tokens, excluded)
        assert dict(result) == current['counts']
        current['counter'] = result
        return result

    def top(counts, n):
        result = original_top(counts, n)
        assert result == current['selected']
        current['pairs'] = result
        return result

    def order(pairs, mode):
        assert pairs is current['pairs']
        assert mode == current['mode']
        current['order_calls'] += 1
        result = original_order(pairs, mode)
        assert result is not pairs
        current['ordered'] = result
        return result

    def format_output(pairs, **kwargs):
        assert pairs is current['ordered']
        assert kwargs == ({'total': current['total']} if current['percent'] else {})
        return (original_json if current['json'] else original_text)(pairs, **kwargs)

    monkeypatch.setattr(cli.FileSource, 'read_text', read)
    for name, function in [('count_words', count), ('top_words', top), ('order_words', order),
                           ('format_text', format_output), ('format_json', format_output)]:
        monkeypatch.setattr(cli, name, function)
    sequence = list(reversed(cases)) if reverse else cases
    for data, args, expected, counts, selected, total in sequence * 2:
        path.write_bytes(data)
        current = dict(data=data, counts=counts, selected=selected, total=total,
                       percent='--percent' in args, json='json' in args,
                       mode=args[args.index('--sort') + 1] if '--sort' in args else 'count',
                       order_calls=0)
        with pytest.raises(SystemExit) as caught:
            cli.main([str(path), *args])
        captured = capsysbinary.readouterr()
        assert (caught.value.code, captured.out, captured.err) == (0, expected, b'')
        assert current['order_calls'] == 1
        for old_counter, snapshot, old_pairs, pair_snapshot, old_order, order_snapshot in history:
            assert old_counter == snapshot and old_pairs == pair_snapshot and old_order == order_snapshot
            assert current['counter'] is not old_counter
            assert current['pairs'] is not old_pairs and current['ordered'] is not old_order
        history.append((current['counter'], current['counter'].copy(), current['pairs'],
                        current['pairs'].copy(), current['ordered'], current['ordered'].copy()))
        assert dict(current['counter']) == counts and current['pairs'] == selected
        assert path.read_bytes() == data and exclusion.read_bytes() == b'Z\n'
    assert len(sources) == len(sequence) * 2
    assert len({id(source) for source, text in sources}) == len(sources)
    for (source, text), case in zip(sources, sequence * 2):
        assert text.encode('utf-8') == case[0]


@pytest.mark.parametrize("output_format,expected", [
    ("text", b"3\ty\n4\tz\n"),
    ("json", b'[{"word": "y", "count": 3}, {"word": "z", "count": 4}]\n'),
])
def test_sort_tracer_outputs(tmp_path, output_format, expected):
    path = tmp_path / "input.txt"
    data = b"a b b y y y z z z z"
    path.write_bytes(data)
    result = run_cli_bytes(path, "--top", "2", "--sort", "word",
                           "--format", output_format, env=_sort_env())
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data


@pytest.mark.parametrize("columns", ["40", "120"])
def test_sort_help_tracer(tmp_path, monkeypatch, capsysbinary, columns):
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.setenv("COLUMNS", columns)
    args = ["--help"]
    result = run_cli_bytes(*args, env=_sort_env())
    observed = _min_count_terminal_main(
        args, {str(tmp_path / "input.txt"), str(tmp_path / "exclude.txt"), ""},
        monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    assert result.stderr == b""
    assert b"\x1b" not in result.stdout
    text = " ".join(result.stdout.decode("utf-8").split())
    for phrase in ("--sort {count,word}", "default: count",
                   "count: descending count then ascending word",
                   "word: lexicographic order", "after top selection"):
        assert phrase in text


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("case,options,diagnostic,last", [
    pytest.param("invalid", ["--sort", "invalid"], b"argument --sort: invalid choice", None, id="invalid"),
    pytest.param("upper", ["--sort", "WORD"], b"argument --sort: invalid choice", None, id="WORD"),
    pytest.param("title", ["--sort", "Word"], b"argument --sort: invalid choice", None, id="Word"),
    pytest.param("prefix", ["--sort", "w"], b"argument --sort: invalid choice", None, id="value-w"),
    pytest.param("empty", ["--sort", ""], b"argument --sort: invalid choice", None, id="empty"),
    pytest.param("missing", ["--sort"], b"argument --sort: expected one argument", None, id="missing-value"),
    pytest.param("no-file", ["--sort", "invalid"], b"argument --sort: invalid choice", None, id="nonexistent-input-invalid"),
    pytest.param("top0", ["--top", "0", "--sort", "invalid"], b"argument --sort: invalid choice", None, id="top0-before-invalid"),
    pytest.param("top-type", ["--top", "abc", "--sort", "invalid"], b"argument --top: invalid int value", None, id="top-type-first"),
    pytest.param("format", ["--format", "xml", "--sort", "invalid"], b"argument --format: invalid choice", None, id="format-first"),
    pytest.param("sort-first", ["--sort", "invalid", "--top", "abc"], b"argument --sort: invalid choice", None, id="sort-before-top-type"),
    pytest.param("repeat-invalid", ["--sort", "invalid", "--sort", "word"], b"argument --sort: invalid choice", None, id="invalid-not-rescued"),
    pytest.param("repeat-cw", ["--sort", "count", "--sort", "word"], None, "word", id="count-word"),
    pytest.param("repeat-wc", ["--sort", "word", "--sort", "count"], None, "count", id="word-count"),
    pytest.param("repeat-cc", ["--sort", "count", "--sort", "count"], None, "count", id="count-count"),
    pytest.param("repeat-ww", ["--sort", "word", "--sort", "word"], None, "word", id="word-word"),
    pytest.param("alias", ["--so", "word"], None, "word", id="option-so"),
    *[pytest.param("top-limit", ["--top", n, "--sort", mode], b"--top must be >= 1", None,
                   id=f"top-{n}-{mode}") for n in ("0", "-1") for mode in ("count", "word")],
    pytest.param("min-count", ["--sort", "word", "--min-count", "0"], b"--min-count must be >= 1", None, id="min-count-lower-bound"),
    pytest.param("top-min-count", ["--sort", "count", "--min-count", "0", "--top", "0"], b"--top must be >= 1", None, id="top-before-min-count-lower-bound"),
])
def test_sort_argument_contract(tmp_path, monkeypatch, capsysbinary, output_format,
                                case, options, diagnostic, last):
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    if case != "no-file":
        path.write_bytes(b"z z a")
    exclusion.write_bytes(b"# no exclusions\n")
    args = [str(path), "--format", output_format, "--exclude", str(exclusion), *options]
    result = run_cli_bytes(*args, env=_sort_env())
    if diagnostic is not None:
        observed = _min_count_terminal_main(args, {str(path), str(exclusion)}, monkeypatch, capsysbinary)
        assert observed == (result.returncode, result.stdout, result.stderr)
        assert observed[:2] == (2, b"")
        errors = [line for line in result.stderr.splitlines() if line.startswith(b"wordfreq: error:")]
        assert len(errors) == 1
        assert errors[0].startswith(b"wordfreq: error: " + diagnostic)
        assert result.stderr.splitlines()[-1] == errors[0]
        assert b"usage:" in result.stderr
        for forbidden in (b"No such file", b"exclusion file:", b"Traceback", b"\x1b"):
            assert forbidden not in result.stderr
    else:
        expected = _sort_two_word_bytes(output_format, last)
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
        complete = run_cli_bytes(path, "--format", output_format, "--sort", last, env=_sort_env())
        assert (complete.returncode, complete.stdout, complete.stderr) == (0, expected, b"")
    if case != "no-file":
        assert path.read_bytes() == b"z z a"
    assert exclusion.read_bytes() == b"# no exclusions\n"


def _sort_two_word_bytes(output_format, mode):
    # Fixed independent bytes, never product order/formatter as an oracle.
    if output_format == "text":
        return b"1\ta\n2\tz\n" if mode == "word" else b"2\tz\n1\ta\n"
    return (b'[{"word": "a", "count": 1}, {"word": "z", "count": 2}]\n' if mode == "word"
            else b'[{"word": "z", "count": 2}, {"word": "a", "count": 1}]\n')


@pytest.mark.parametrize("mode", [None, "count", "word"], ids=["omitted", "count", "word"])
def test_sort_parser_contract(tmp_path, monkeypatch, capsysbinary, mode):
    import argparse
    from wordfreq import __main__ as cli

    parser = cli.build_parser()
    action, = [action for action in parser._actions if "--sort" in action.option_strings]
    assert type(action) is argparse._StoreAction
    assert action.option_strings == ["--sort"]
    assert action.choices == ["count", "word"]
    assert action.default == "count" and action.nargs is None and action.type is None
    assert parser.allow_abbrev is True
    assert parser.parse_args(["input.txt"]).sort == "count"
    path = tmp_path / "input.txt"
    path.write_bytes(b"z z a")
    original, calls = parser.parse_args, []

    def parse(args):
        calls.append(list(args))
        return original(args)

    args = [str(path)] + ([] if mode is None else ["--sort", mode])
    monkeypatch.setattr(parser, "parse_args", parse)
    monkeypatch.setattr(cli, "build_parser", lambda: parser)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    assert calls == [args]
    assert (caught.value.code, captured.out, captured.err) == (0, _sort_two_word_bytes("text", mode), b"")


@pytest.mark.parametrize("columns", ["40", "120"])
@pytest.mark.parametrize("options,code,reason", [
    pytest.param(["--help"], 0, None, id="help-no-filename"),
    pytest.param(["-h"], 0, None, id="short-help-no-filename"),
    pytest.param(["--sort", "invalid", "--help"], 2, b"invalid choice", id="invalid-before-help"),
    pytest.param(["--help", "--sort", "invalid"], 0, None, id="help-before-invalid"),
    pytest.param(["--sort", "--help"], 2, b"expected one argument", id="help-not-a-value"),
])
def test_sort_help_order(tmp_path, monkeypatch, capsysbinary, columns, options, code, reason):
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.setenv("COLUMNS", columns)
    path, exclusion = tmp_path / "missing.txt", tmp_path / "missing-exclusion.txt"
    args = [*options, "--exclude", str(exclusion)]
    result = run_cli_bytes(*args, env=_sort_env())
    observed = _min_count_terminal_main(args, {str(path), str(exclusion), ""}, monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert result.returncode == code
    if code == 0:
        assert result.stderr == b""
        text = " ".join(result.stdout.decode().split())
        for phrase in ("--sort {count,word}", "default: count", "count: descending count then ascending word",
                       "word: lexicographic order", "after top selection"):
            assert phrase in text
    else:
        assert result.stdout == b""
        assert b"argument --sort:" in result.stderr and reason in result.stderr
        assert result.stderr.count(b"wordfreq: error:") == 1
        for forbidden in (b"No such file", b"exclusion file:", b"Traceback"):
            assert forbidden not in result.stderr
    assert b"\x1b" not in result.stdout + result.stderr


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("mode", [None, "count", "word"], ids=["omitted", "count", "word"])
@pytest.mark.parametrize("failure", ["nonexistent", "invalid-utf8"])
def test_sort_input_failures(tmp_path, monkeypatch, capsysbinary, output_format, mode, failure):
    from wordfreq import __main__ as cli

    path = tmp_path / "input.txt"
    if failure == "invalid-utf8":
        path.write_bytes(b"z z a\xff")
    args = [str(path), "--format", output_format] + ([] if mode is None else ["--sort", mode])
    baseline = run_cli_bytes(path, "--format", output_format, env=_sort_env())
    result = run_cli_bytes(*args, env=_sort_env())
    assert (baseline.returncode, baseline.stdout) == (1, b"")
    assert (result.returncode, result.stdout, result.stderr) == (1, b"", baseline.stderr)
    assert str(path).encode() in result.stderr
    assert (b"No such file" if failure == "nonexistent" else b"utf-8") in result.stderr
    assert b"Traceback" not in result.stderr and len(result.stderr.splitlines()) == 1
    original, calls = cli.FileSource.read_text, []

    def read(source):
        try:
            return original(source)
        except cli.InputError as error:
            calls.append((source._path, type(error.__cause__)))
            raise

    def forbidden(*args, **kwargs):
        raise AssertionError("InputError must stop before every downstream stage")

    with monkeypatch.context() as patcher:
        patcher.setattr(cli.FileSource, "read_text", read)
        patcher.setattr(cli.ExclusionFileSource, "read_text", forbidden)
        patcher.setattr(cli, "resolve_version", forbidden)
        for name in ("iter_tokens", "filter_short_words", "count_words", "filter_counts", "top_words",
                     "order_words", "format_text", "format_json"):
            patcher.setattr(cli, name, forbidden)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (1, b"", baseline.stderr)
    assert calls == [(str(path), FileNotFoundError if failure == "nonexistent" else UnicodeDecodeError)]
    if failure == "invalid-utf8":
        assert path.read_bytes() == b"z z a\xff"


@pytest.mark.parametrize("mode", ["count", "word"])
@pytest.mark.parametrize("failure", ["nonexistent", "invalid-utf8"])
def test_sort_exclusion_failures(tmp_path, monkeypatch, capsysbinary, mode, failure):
    from wordfreq import __main__ as cli

    path, exclusion = tmp_path / "missing-input.txt", tmp_path / "exclude.txt"
    if failure == "invalid-utf8":
        exclusion.write_bytes(b"z\xff")
    args = [str(path), "--sort", mode, "--exclude", str(exclusion)]
    baseline = run_cli_bytes(path, "--exclude", exclusion, env=_sort_env())
    result = run_cli_bytes(*args, env=_sort_env())
    assert (result.returncode, result.stdout, result.stderr) == (2, b"", baseline.stderr)
    assert b"wordfreq: exclusion file:" in result.stderr and str(exclusion).encode() in result.stderr
    assert str(path).encode() not in result.stderr and b"Traceback" not in result.stderr
    original, calls = cli.ExclusionFileSource.read_text, []

    def read(source):
        try:
            return original(source)
        except cli.InputError as error:
            calls.append((source._path, type(error.__cause__)))
            raise

    def forbidden(*args, **kwargs):
        raise AssertionError("exclusion acquisition failure must precede input and pipeline")

    with monkeypatch.context() as patcher:
        patcher.setattr(cli.ExclusionFileSource, "read_text", read)
        patcher.setattr(cli.FileSource, "read_text", forbidden)
        patcher.setattr(cli, "resolve_version", forbidden)
        for name in ("iter_exclusion_words", "iter_tokens", "filter_short_words", "count_words",
                     "filter_counts", "top_words", "order_words", "format_text", "format_json"):
            patcher.setattr(cli, name, forbidden)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (2, b"", baseline.stderr)
    assert calls == [(str(exclusion), FileNotFoundError if failure == "nonexistent" else UnicodeDecodeError)]


@pytest.mark.parametrize("options", [
    pytest.param(["--sort", "invalid", "--version"], id="sort-invalid-first"),
    pytest.param(["--version", "--sort", "invalid"], id="version-first"),
])
def test_sort_version_precedence(tmp_path, monkeypatch, capsysbinary, options):
    path, exclusion = tmp_path / "missing.txt", tmp_path / "exclude.txt"
    args = [str(path), *options, "--exclude", str(exclusion)]
    baseline = run_cli_bytes("--version", env=_sort_env())
    result = run_cli_bytes(*args, env=_sort_env())
    observed = _min_count_terminal_main(args, {str(path), str(exclusion)}, monkeypatch, capsysbinary, version=True)
    assert (baseline.returncode, baseline.stdout, baseline.stderr) == (0, b"wordfreq 0.1.0\n", b"")
    assert observed == (result.returncode, result.stdout, result.stderr) == (0, baseline.stdout, b"")


def test_sort_version_after_separator_is_filename(tmp_path, monkeypatch, capsysbinary):
    from wordfreq import __main__ as cli

    path = tmp_path / "--version"
    path.write_bytes(b"z z a")
    env = _sort_env()
    env["PYTHONPATH"] = str(ROOT)
    args = ["--sort", "word", "--", "--version"]
    result = run_cli_bytes(*args, cwd=tmp_path, env=env)
    monkeypatch.chdir(tmp_path)

    def forbidden():
        raise AssertionError("--version after -- must not resolve version")

    monkeypatch.setattr(cli, "resolve_version", forbidden)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (0, b"1\ta\n2\tz\n", b"")
    assert (result.returncode, result.stdout, result.stderr) == (0, b"1\ta\n2\tz\n", b"")
    assert path.read_bytes() == b"z z a"


def _sort_env():
    env = os.environ.copy()
    env.update(NO_COLOR="1", PYTHONIOENCODING="utf-8")
    env.pop("FORCE_COLOR", None)
    return env


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("percent", [False, True])
@pytest.mark.parametrize("data,options,plain_text,percent_text,plain_json,percent_json", [
    ("z z z b b a a", [], b"3\tz\n2\ta\n2\tb\n",
     b"3\t42.86%\tz\n2\t28.57%\ta\n2\t28.57%\tb\n",
     b'[{"word": "z", "count": 3}, {"word": "a", "count": 2}, {"word": "b", "count": 2}]\n',
     b'[{"word": "z", "count": 3, "percentage": 42.86}, {"word": "a", "count": 2, "percentage": 28.57}, {"word": "b", "count": 2, "percentage": 28.57}]\n'),
    ("", [], b"", b"", b"[]\n", b"[]\n"),
    ("é é Z", [], "2\té\n1\tz\n".encode(), "2\t66.67%\té\n1\t33.33%\tz\n".encode(),
     b'[{"word": "\\u00e9", "count": 2}, {"word": "z", "count": 1}]\n',
     b'[{"word": "\\u00e9", "count": 2, "percentage": 66.67}, {"word": "z", "count": 1, "percentage": 33.33}]\n'),
    ("a a zzz zzz zzz bee bee apple apple rare", ["--exclude-short", "--min-count", "2", "--top", "1", "--exclude"],
     b"3\tzzz\n", b"3\t50.00%\tzzz\n", b'[{"word": "zzz", "count": 3}]\n',
     b'[{"word": "zzz", "count": 3, "percentage": 50.0}]\n'),
])
def test_sort_omitted_bytes(tmp_path, output_format, percent, data, options,
                            plain_text, percent_text, plain_json, percent_json):
    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    path.write_bytes(data.encode("utf-8"))
    exclusion.write_bytes(b"APPLE\n")
    args = [str(path), "--format", output_format, *options]
    if options and options[-1] == "--exclude":
        args.append(str(exclusion))
    if percent:
        args.append("--percent")
    expected = ((percent_json if percent else plain_json) if output_format == "json"
                else (percent_text if percent else plain_text))
    result = run_cli_bytes(*args, env=_sort_env())
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data.encode("utf-8")
    assert exclusion.read_bytes() == b"APPLE\n"


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("sort_mode", [None, "count", "word"])
@pytest.mark.parametrize("data,options,count_pairs,word_pairs", [
    ("z z z b b A a", [], [("z", 3), ("a", 2), ("b", 2)], [("a", 2), ("b", 2), ("z", 3)]),
    ("é 2 _a 10 Z", [], [("10", 1), ("2", 1), ("_a", 1), ("z", 1), ("é", 1)],
     [("10", 1), ("2", 1), ("_a", 1), ("z", 1), ("é", 1)]),
    ("e\u0301", [], [("e", 1)], [("e", 1)]),
    ("c b a", ["--top", "2"], [("a", 1), ("b", 1)], [("a", 1), ("b", 1)]),
    ("a b b c c d d e e f f g g h h i i j j k k", [],
     [(w, 2) for w in "bcdefghijk"], [(w, 2) for w in "bcdefghijk"]),
    ("z z a", ["--top", "20"], [("z", 2), ("a", 1)], [("a", 1), ("z", 2)]),
    ("z z a", [], [("z", 2), ("a", 1)], [("a", 1), ("z", 2)]),
    ("", [], [], []),
    ("!? — \u0301", [], [], []),
])
def test_sort_selection_unicode(tmp_path, output_format, sort_mode, data, options,
                                count_pairs, word_pairs):
    path = tmp_path / "input.txt"
    original = data.encode("utf-8")
    path.write_bytes(original)
    pairs = word_pairs if sort_mode == "word" else count_pairs
    # Independent fixture pairs and stdlib serialization, never product helpers.
    expected = ("".join(f"{c}\t{w}\n" for w, c in pairs).encode("utf-8")
                if output_format == "text" else
                (json.dumps([{"word": w, "count": c} for w, c in pairs], ensure_ascii=True) + "\n").encode("ascii"))
    if data == "é 2 _a 10 Z" and output_format == "json":
        assert expected == b'[{"word": "10", "count": 1}, {"word": "2", "count": 1}, {"word": "_a", "count": 1}, {"word": "z", "count": 1}, {"word": "\\u00e9", "count": 1}]\n'
    args = [path, "--format", output_format, *options]
    if sort_mode:
        args += ["--sort", sort_mode]
    result = run_cli_bytes(*args, env=_sort_env())
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == original


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("sort_mode", [None, "count", "word"])
@pytest.mark.parametrize("percent", [False, True])
@pytest.mark.parametrize("composed", [False, True])
def test_sort_composition(tmp_path, monkeypatch, capsysbinary, output_format,
                          sort_mode, percent, composed):
    from collections import Counter
    from wordfreq import __main__ as cli

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    data = (b"zoo zoo zoo bee bee rare a a APPLE apple" if composed else b"z z z b b a")
    path.write_bytes(data)
    exclusion.write_bytes(b"APPLE\n")
    selected = [("zoo", 3), ("bee", 2)] if composed else [("z", 3), ("b", 2)]
    expected_pairs = list(reversed(selected)) if sort_mode == "word" else selected.copy()
    expected_counts = Counter(zoo=3, bee=2, rare=1) if composed else Counter(z=3, b=2, a=1)
    args = [str(path), "--format", output_format, "--min-count", "2", "--top", "2"]
    if composed:
        args += ["--exclude-short", "--exclude", str(exclusion)]
    if sort_mode:
        args += ["--sort", sort_mode]
    if percent:
        args += ["--percent"]
    percentages = {selected[0][0]: "50.00", selected[1][0]: "33.33"}
    if output_format == "text":
        expected = "".join(f"{c}\t{percentages[w]}%\t{w}\n" if percent else f"{c}\t{w}\n"
                           for w, c in expected_pairs).encode()
    else:
        objects = [{"word": w, "count": c, **({"percentage": float(percentages[w])} if percent else {})}
                   for w, c in expected_pairs]
        expected = (json.dumps(objects) + "\n").encode()
    result = run_cli_bytes(*args, env=_sort_env())
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    calls, saved = [], {}
    original_count, original_top, original_order = cli.count_words, cli.top_words, cli.order_words
    original_formatter = getattr(cli, "format_" + output_format)

    def count(tokens, excluded):
        assert excluded == (frozenset({"apple"}) if composed else frozenset())
        saved["excluded"], saved["excluded_snapshot"] = excluded, excluded.copy()
        saved["counts"] = original_count(tokens, excluded)
        assert saved["counts"] == expected_counts
        saved["count_snapshot"] = saved["counts"].copy()
        calls.append("count")
        return saved["counts"]

    def select(counts, n):
        assert counts == Counter(dict(selected)) and n == 2
        saved["selected"] = original_top(counts, n)
        assert saved["selected"] == selected
        saved["selection_snapshot"] = saved["selected"].copy()
        calls.append("top")
        return saved["selected"]

    def order(pairs, mode):
        assert calls == ["count", "top"]
        assert pairs is saved["selected"] and mode == (sort_mode or "count")
        saved["ordered"] = original_order(pairs, mode)
        assert saved["ordered"] is not pairs and saved["ordered"] == expected_pairs
        calls.append("order")
        return saved["ordered"]

    def formatter(pairs, **kwargs):
        assert calls == ["count", "top", "order"]
        assert pairs is saved["ordered"]
        assert kwargs == ({"total": 6} if percent else {})
        calls.append("format")
        return original_formatter(pairs, **kwargs)

    for name, observed in (("count_words", count), ("top_words", select), ("order_words", order),
                           ("format_" + output_format, formatter)):
        monkeypatch.setattr(cli, name, observed)
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
    assert calls == ["count", "top", "order", "format"]
    assert saved["counts"] == saved["count_snapshot"]
    assert saved["selected"] == saved["selection_snapshot"]
    assert saved["excluded"] == saved["excluded_snapshot"]
    assert path.read_bytes() == data and exclusion.read_bytes() == b"APPLE\n"


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *map(str, args)],
        cwd=ROOT, capture_output=True, text=True, timeout=10,
    )


def run_cli_bytes(*args, cwd=ROOT, env=None):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *map(str, args)],
        cwd=cwd, env=env, capture_output=True, timeout=10,
    )


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("role", ["input", "exclude"])
@pytest.mark.parametrize("kind,reason", [
    ("missing", b"No such file"), ("directory", b"directory"),
    ("permission-real", b"Permission denied"),
    ("permission-injected", b"injected permission denied"), ("utf8", b"decode"),
])
def test_percent_failures(tmp_path, monkeypatch, capsysbinary, output_format, role, kind, reason):
    import builtins
    from wordfreq import __main__ as cli, sources

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    path.write_bytes(b"apple apple banana")
    exclusion.write_bytes(b"BANANA\n")
    target = path if role == "input" else exclusion
    if kind == "missing":
        target.unlink()
    elif kind == "directory":
        target.unlink()
        target.mkdir()
        if role == "exclude":
            reason = b"not a regular file"
    elif kind == "utf8":
        target.write_bytes(b"hello\xff")
    snapshots = {p: p.read_bytes() for p in (path, exclusion) if p.is_file()}
    mode = target.stat().st_mode if kind == "permission-real" else None
    args = [str(path), "--exclude", str(exclusion), "--exclude-short",
            "--min-count", "2", "--top", "1", "--format", output_format]
    original_input, original_exclusion = cli.FileSource.read_text, cli.ExclusionFileSource.read_text
    original_open, original_os_open = builtins.open, os.open
    calls, forbidden_calls, denied_calls = [], [], []

    def forbidden(*args, **kwargs):
        forbidden_calls.append(True)
        raise AssertionError("acquisition failure must terminate before downstream work")

    def read_exclusion(source):
        assert calls == []
        calls.append("exclude")
        return original_exclusion(source)

    def read_input(source):
        assert calls == ["exclude"]
        calls.append("input")
        return original_input(source)

    def denied_open(name, *args, **kwargs):
        if not isinstance(name, int) and os.fspath(name) == str(target):
            denied_calls.append("input")
            raise PermissionError("injected permission denied")
        return original_open(name, *args, **kwargs)

    def denied_os_open(name, *args, **kwargs):
        if os.fspath(name) == str(target):
            denied_calls.append("exclude")
            raise PermissionError("injected permission denied")
        return original_os_open(name, *args, **kwargs)

    # Child control injects only the actual target boundary and asserts arrival.
    code = '''
import builtins, os, sys
from wordfreq import sources, __main__ as cli
original_open, original_os_open = builtins.open, os.open
target, role = sys.argv[1:3]
calls = []
def denied_open(name, *args, **kwargs):
    if not isinstance(name, int) and os.fspath(name) == target:
        calls.append("input")
        raise PermissionError("injected permission denied")
    return original_open(name, *args, **kwargs)
def denied_os_open(name, *args, **kwargs):
    if os.fspath(name) == target:
        calls.append("exclude")
        raise PermissionError("injected permission denied")
    return original_os_open(name, *args, **kwargs)
sources.open, sources.os.open = denied_open, denied_os_open
try:
    cli.main(sys.argv[3:])
except SystemExit:
    assert calls == [role], calls
    raise
'''
    try:
        if mode is not None:
            target.chmod(0)
            try:
                with target.open("rb"):
                    pass
            except PermissionError:
                pass
            else:
                pytest.skip("current user bypasses chmod denial; injected control is separate evidence")
        results = []
        for enabled in (False, True):
            current_args = [*args, *(["--percent"] if enabled else [])]
            if kind == "permission-injected":
                result = subprocess.run([sys.executable, "-c", code, str(target), role, *current_args],
                                        cwd=ROOT, capture_output=True, timeout=10)
            else:
                result = run_cli_bytes(*current_args)
            assert result.returncode == (1 if role == "input" else 2)
            assert result.stdout == b""
            assert os.fsencode(target) in result.stderr and reason in result.stderr
            assert len(result.stderr.splitlines()) == 1 and b"Traceback" not in result.stderr
            assert (b"exclusion file:" in result.stderr) == (role == "exclude")
            results.append((result.returncode, result.stdout, result.stderr))
            calls.clear()
            denied_calls.clear()
            with monkeypatch.context() as patcher:
                patcher.setattr(cli.ExclusionFileSource, "read_text", read_exclusion)
                patcher.setattr(cli.FileSource, "read_text", read_input if role == "input" else forbidden)
                if kind == "permission-injected":
                    patcher.setattr(sources, "open", denied_open, raising=False)
                    patcher.setattr(sources.os, "open", denied_os_open)
                for name in ("iter_tokens", "filter_short_words", "count_words", "filter_counts",
                             "top_words", "format_text", "format_json"):
                    patcher.setattr(cli, name, forbidden)
                if role == "exclude":
                    patcher.setattr(cli, "iter_exclusion_words", forbidden)
                with pytest.raises(SystemExit) as caught:
                    cli.main(current_args)
            captured = capsysbinary.readouterr()
            assert (caught.value.code, captured.out, captured.err) == results[-1]
            assert calls == (["exclude", "input"] if role == "input" else ["exclude"])
            assert forbidden_calls == []
            assert denied_calls == ([role] if kind == "permission-injected" else [])
        assert results[0] == results[1]
    finally:
        if mode is not None:
            target.chmod(mode)
        for p, content in snapshots.items():
            assert p.read_bytes() == content
    assert target.is_dir() if kind == "directory" else not target.exists() if kind == "missing" else target.is_file()


@pytest.mark.parametrize("first_format", ["text", "json"])
def test_percent_consecutive_main(tmp_path, monkeypatch, capsysbinary, first_format):
    from wordfreq import __main__ as cli

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    base = b"apple apple apple banana banana cherry"
    extra = b"a a " + base
    saved, observations = [], []
    originals = {name: getattr(cli, name) for name in (
        "count_words", "filter_counts", "top_words", "format_text", "format_json")}
    current = {}

    def remember(value):
        saved.append((value, value.copy()))
        return value

    def count(tokens, excluded):
        assert excluded == current["excluded"]
        saved.append((excluded, frozenset(excluded)))
        return remember(originals["count_words"](tokens, excluded))

    def filtered(counts, threshold):
        return remember(originals["filter_counts"](counts, threshold))

    def top(counts, n):
        return remember(originals["top_words"](counts, n))

    def formatter(name):
        def observed(pairs, **kwargs):
            assert pairs == current["pairs"]
            assert kwargs == ({"total": current["total"]} if current["enabled"] else {})
            observations.append((name, dict(kwargs)))
            return originals[name](pairs, **kwargs)
        return observed

    monkeypatch.setattr(cli, "count_words", count)
    monkeypatch.setattr(cli, "filter_counts", filtered)
    monkeypatch.setattr(cli, "top_words", top)
    for name in ("format_text", "format_json"):
        monkeypatch.setattr(cli, name, formatter(name))
    # Independent fixed oracles; the first three calls use identical apple3/banana2/cherry1.
    steps = [
        (base, True, ["--top", "1"], None, 6, [("apple", 3, "50.00")]),
        (base, False, [], None, None,
         [("apple", 3, None), ("banana", 2, None), ("cherry", 1, None)]),
        (base, True, ["--min-count", "2"], None, 6,
         [("apple", 3, "50.00"), ("banana", 2, "33.33")]),
        (extra, True, ["--exclude-short", "--exclude", str(exclusion)], b"CHERRY\n", 5,
         [("apple", 3, "60.00"), ("banana", 2, "40.00")]),
        (extra, False, [], None, None,
         [("apple", 3, None), ("a", 2, None), ("banana", 2, None), ("cherry", 1, None)]),
        (extra, True, ["--min-count", "2", "--exclude", str(exclusion)], b"BANANA\n", 6,
         [("apple", 3, "50.00"), ("a", 2, "33.33")]),
    ]
    for index, (data, enabled, options, exclusion_bytes, total, rows) in enumerate(steps):
        output_format = first_format if index % 2 == 0 else {"text": "json", "json": "text"}[first_format]
        path.write_bytes(data)
        exclusion.write_bytes(exclusion_bytes or b"UNUSED\n")
        exclusion_snapshot = exclusion.read_bytes()
        current.update(enabled=enabled, total=total, pairs=[(w, c) for w, c, _ in rows],
                       excluded=frozenset() if exclusion_bytes is None else
                       frozenset({"cherry" if exclusion_bytes == b"CHERRY\n" else "banana"}))
        if output_format == "text":
            expected = "".join(f"{c}\t{p}%\t{w}\n" if enabled else f"{c}\t{w}\n"
                               for w, c, p in rows).encode()
        else:
            expected = (json.dumps([dict(word=w, count=c, **({"percentage": float(p)} if enabled else {}))
                                    for w, c, p in rows]) + "\n").encode()
        args = [str(path), "--format", output_format, *options, *(["--percent"] if enabled else [])]
        result = run_cli_bytes(*args)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
        captured = capsysbinary.readouterr()
        assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
        assert observations[-1] == ("format_" + output_format, {"total": total} if enabled else {})
        assert len(observations) == index + 1
        assert all(value == snapshot for value, snapshot in saved)
        assert path.read_bytes() == data and exclusion.read_bytes() == exclusion_snapshot
    assert len(saved) == 24


@pytest.mark.parametrize("output_format", ["text", "json"])
def test_percent_input_failure_tracer(tmp_path, monkeypatch, capsysbinary, output_format):
    from wordfreq import __main__ as cli

    path = tmp_path / "invalid.txt"
    data = b"hello\xff"
    path.write_bytes(data)
    legacy_args = [str(path), "--format", output_format]
    legacy = run_cli_bytes(*legacy_args)
    args = [*legacy_args, "--percent"]
    result = run_cli_bytes(*args)
    assert (result.returncode, result.stdout, result.stderr) == (1, b"", legacy.stderr)
    assert legacy.returncode == 1 and legacy.stdout == b""
    assert os.fsencode(path) in result.stderr and b"decode" in result.stderr
    assert len(result.stderr.splitlines()) == 1 and b"Traceback" not in result.stderr
    calls, forbidden_calls = [], []
    original_read = cli.FileSource.read_text

    def read(source):
        calls.append(source._path)
        return original_read(source)

    def forbidden(*args, **kwargs):
        forbidden_calls.append(True)
        raise AssertionError("input failure must terminate before downstream work")

    monkeypatch.setattr(cli.FileSource, "read_text", read)
    monkeypatch.setattr(cli.ExclusionFileSource, "read_text", forbidden)
    for name in ("iter_exclusion_words", "iter_tokens", "filter_short_words", "count_words",
                 "filter_counts", "top_words", "format_text", "format_json"):
        monkeypatch.setattr(cli, name, forbidden)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (
        result.returncode, result.stdout, result.stderr)
    assert calls == [str(path)] and forbidden_calls == []
    assert path.read_bytes() == data


@pytest.mark.parametrize("columns", ["40", "120"])
@pytest.mark.parametrize("args,code", [
    (["--help"], 0), (["-h"], 0), (["--percent", "--help"], 0),
    (["--help", "--percent"], 0), (["--help", "--percent=1"], 0),
    (["--help", "--per", "--top", "abc"], 0), (["--per", "--help"], 0),
    (["--top", "abc", "--help"], 2),
])
def test_percent_help(monkeypatch, capsysbinary, columns, args, code):
    import re

    monkeypatch.setenv("COLUMNS", columns)
    result = run_cli_bytes(*args)
    observed = _min_count_terminal_main(args, {"missing.txt", "--percent", "--per", ""},
                                        monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert result.returncode == code
    if code == 0:
        assert result.stderr == b""
        text = " ".join(re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", result.stdout.decode()).split())
        assert ("show percentage (%) of all counted word occurrences, rounded to 2 decimal places, "
                "in text and json; omitted: keep existing output") in text
        assert "%%" not in text
        for old in ("--percent", "filename", "--top", "--format", "--min-count N", "--exclude FILE",
                    "--exclude-short", "--version"):
            assert old in text
    else:
        assert result.stdout == b""
        assert result.stderr.splitlines()[-1] == (
            b"wordfreq: error: argument --top: invalid int value: 'abc'")
    assert b"Traceback" not in result.stdout + result.stderr


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("options,diagnostic,no_filename", [
    *[([prefix + suffix], "unrecognized arguments: " + prefix + suffix, False)
      for prefix in ("--p", "--pe", "--per", "--perc", "--perce", "--percen")
      for suffix in ("", "=1", "=value")],
    (["--percent=1"], "argument --percent: ignored explicit argument '1'", False),
    (["--percent=value"], "argument --percent: ignored explicit argument 'value'", False),
    (["--percent"], "the following arguments are required: filename", True),
    (["--percent", "extra.txt"], "unrecognized arguments: extra.txt", False),
    (["--percent", "1"], "unrecognized arguments: 1", False),
    (["--percent", "--top", "abc"], "argument --top: invalid int value: 'abc'", False),
    (["--percent", "--top", "0"], "--top must be >= 1", False),
    (["--percent", "--top", "-1"], "--top must be >= 1", False),
    (["--percent", "--format", "xml"],
     "argument --format: invalid choice: 'xml' (choose from 'text', 'json')", False),
    (["--percent", "--min-count", "abc"], "argument --min-count: invalid int value: 'abc'", False),
    (["--percent", "--min-count", "0"], "--min-count must be >= 1", False),
    (["--percent", "--min-count=-1"], "--min-count must be >= 1", False),
    (["--percent", "--min-count"], "argument --min-count: expected one argument", False),
    (["--percent", "--exclude="], "--exclude requires a non-empty FILE", False),
    (["--percent", "--exclude"], "argument --exclude: expected one argument", False),
    (["--exclude", "--percent"], "argument --exclude: expected one argument", False),
    (["--percent", "--top", "0", "--min-count", "0"], "--top must be >= 1", False),
    (["--percent", "--top", "0", "--min-count", "abc"],
     "argument --min-count: invalid int value: 'abc'", False),
    (["--percent", "--min-count", "0", "--exclude="], "--min-count must be >= 1", False),
])
def test_percent_arguments(tmp_path, monkeypatch, capsysbinary,
                           output_format, options, diagnostic, no_filename):
    path = tmp_path / "missing.txt"
    args = ([] if no_filename else [str(path)]) + ["--format", output_format, *options]
    result = run_cli_bytes(*args)
    observed = _min_count_terminal_main(args, {str(path), "extra.txt", ""}, monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert observed[:2] == (2, b"")
    assert result.stderr.splitlines()[-1] == b"wordfreq: error: " + diagnostic.encode()
    assert result.stderr.count(b"wordfreq: error:") == 1
    assert b"usage:" in result.stderr
    for forbidden in (b"No such file", b"exclusion file:", b"Traceback"):
        assert forbidden not in result.stderr


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("enabled", [False, True])
@pytest.mark.parametrize("case", [
    "--t", "--to", "--f", "--fo", "--for", "--form", "--forma",
    "--m", "--mi", "--min", "--min-c", "--exclude-s", "--exclude", "--ex",
    "before", "after", "repeat", "filename-percent", "filename-prefix", "filename-value",
    "exclude-value", "version", "filename-version",
])
def test_percent_aliases_and_context(tmp_path, monkeypatch, capsysbinary, output_format, enabled, case):
    from wordfreq import __main__ as cli

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    data = b"apple apple banana"
    path.write_bytes(data)
    exclusion.write_bytes(b"banana\n")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    flags = ["--percent"] if enabled else []
    args = [str(path), "--format", output_format, *flags]
    selected = [("apple", 2), ("banana", 1)]
    total = 3
    if case in ("--t", "--to"):
        args += [case, "1"]
        selected = [("apple", 2)]
    elif case in ("--f", "--fo", "--for", "--form", "--forma"):
        args = [str(path), case, output_format, *flags]
    elif case in ("--m", "--mi", "--min", "--min-c"):
        args += [case, "2"]
        selected = [("apple", 2)]
    elif case == "--exclude-s":
        args += [case]
    elif case == "--exclude":
        args += [case, str(exclusion)]
        selected, total = [("apple", 2)], 2
    elif case == "--ex":
        args += [case]
        result = run_cli_bytes(*args)
        observed = _min_count_terminal_main(args, {str(path), str(exclusion)}, monkeypatch, capsysbinary)
        assert observed == (result.returncode, result.stdout, result.stderr)
        assert observed[:2] == (2, b"")
        assert result.stderr.splitlines()[-1] == (
            b"wordfreq: error: ambiguous option: --ex could match --exclude, --exclude-short")
        return
    elif case in ("before", "after", "repeat"):
        # These controls explicitly enable the flag, independent of the alias axis.
        enabled = True
        args = (["--percent", str(path)] if case == "before" else [str(path), "--percent"])
        args += ["--format", output_format]
        if case == "repeat":
            args += ["--percent", "--percent"]
    elif case.startswith("filename-"):
        name = {"filename-percent": "--percent", "filename-prefix": "--per",
                "filename-value": "--percent=1", "filename-version": "--version"}[case]
        (tmp_path / name).write_bytes(data)
        args = ["--format", output_format, *flags, "--", name]
        # Special names are values after --, never implicit flag activation.
    elif case == "exclude-value":
        (tmp_path / "--percent").write_bytes(b"banana\n")
        args += ["--exclude=--percent"]
        selected, total = [("apple", 2)], 2
    elif case == "version":
        for token in ("--percent", "--percent=1", "--percent=value",
                      *(prefix + suffix
                        for prefix in ("--p", "--pe", "--per", "--perc", "--perce", "--percen")
                        for suffix in ("", "=1", "=value"))):
            for companion in ([token], [token, "--help"]):
                for argv in (["--version", *companion], [*companion, "--version"]):
                    result = run_cli_bytes(*argv)
                    observed = _min_count_terminal_main(argv, {str(path), str(exclusion)},
                                                        monkeypatch, capsysbinary, version=True)
                    assert observed == (result.returncode, result.stdout, result.stderr)
                    assert observed == (0, b"wordfreq 0.1.0\n", b"")
        return

    result = run_cli_bytes(*args, cwd=tmp_path, env=env)
    with monkeypatch.context() as patcher:
        patcher.chdir(tmp_path)

        def forbidden():
            raise AssertionError("non-version context must not obtain metadata")

        patcher.setattr(cli, "resolve_version", forbidden)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (
        result.returncode, result.stdout, result.stderr)
    assert (result.returncode, result.stderr) == (0, b"")
    percentages = {"apple": ("100.00" if total == 2 else "66.67"), "banana": "33.33"}
    if output_format == "text":
        expected = "".join(f"{count}\t" + (percentages[word] + "%\t" if enabled else "")
                           + word + "\n" for word, count in selected).encode()
        assert result.stdout == expected
    else:
        expected = [dict(word=word, count=count,
                         **({"percentage": float(percentages[word])} if enabled else {}))
                    for word, count in selected]
        assert json.loads(result.stdout) == expected
        if not enabled:
            legacy = (b'[{"word": "apple", "count": 2}]\n' if len(selected) == 1 else
                      b'[{"word": "apple", "count": 2}, {"word": "banana", "count": 1}]\n')
            assert result.stdout == legacy
    assert path.read_bytes() == data
    assert exclusion.read_bytes() == b"banana\n"


@pytest.mark.parametrize("enabled", [False, True])
def test_percent_parser_contract(tmp_path, monkeypatch, capsysbinary, enabled):
    from wordfreq import __main__ as cli

    parser = cli.build_parser()
    assert parser.allow_abbrev is True
    assert parser.parse_args(["input.txt"]).percent is False
    assert parser.parse_args(["input.txt", "--percent"]).percent is True
    path = tmp_path / "input.txt"
    path.write_bytes(b"apple apple banana")
    original_parse, original_build = parser.parse_args, cli.build_parser
    calls = []

    def parse(args):
        calls.append("parse")
        return original_parse(args)

    def build():
        calls.append("build")
        return parser

    assert callable(original_build)
    monkeypatch.setattr(parser, "parse_args", parse)
    monkeypatch.setattr(cli, "build_parser", build)
    args = [str(path), "--to", "1", *(["--percent"] if enabled else [])]
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    expected = b"2\t66.67%\tapple\n" if enabled else b"2\tapple\n"
    assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
    assert calls == ["build", "parse"]


@pytest.mark.parametrize("output_format", ["text", "json"])
def test_percent_argument_tracer(tmp_path, monkeypatch, capsysbinary, output_format):
    path = tmp_path / "missing.txt"
    args = [str(path), "--per", "--format", output_format]
    result = run_cli_bytes(*args)
    observed = _min_count_terminal_main(args, {str(path)}, monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert observed[:2] == (2, b"")
    assert result.stderr.splitlines()[-1] == b"wordfreq: error: unrecognized arguments: --per"
    assert b"No such file" not in result.stderr
    assert b"Traceback" not in result.stderr
    path.write_bytes(b"apple apple banana")
    control = run_cli_bytes(path, "--percent", "--to", "1", "--fo", output_format)
    expected = (b"2\t66.67%\tapple\n" if output_format == "text" else
                b'[{"word": "apple", "count": 2, "percentage": 66.67}]\n')
    assert (control.returncode, control.stdout, control.stderr) == (0, expected, b"")


@pytest.mark.parametrize("output_format", [None, "text", "json"])
def test_percent_tracer_outputs(tmp_path, output_format):
    path = tmp_path / "input.txt"
    path.write_bytes(b"apple apple apple banana banana cherry")
    options = [] if output_format is None else ["--format", output_format]
    result = run_cli_bytes(path, "--percent", "--min-count", "2", "--top", "1", *options)
    assert result.returncode == 0, result.stderr
    assert result.stderr == b""
    if output_format == "json":
        assert json.loads(result.stdout) == [{"word": "apple", "count": 3, "percentage": 50}]
    else:
        assert result.stdout == b"3\t50.00%\tapple\n"


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("top", [None, 1, 3])
@pytest.mark.parametrize("minimum", [None, 1, 2, 4])
def test_percent_denominator(tmp_path, output_format, top, minimum):
    path = tmp_path / "input.txt"
    path.write_bytes(b"APPLE apple apple banana banana cherry")
    args = [str(path), "--percent", "--format", output_format]
    if top is not None:
        args += ["--top", str(top)]
    if minimum is not None:
        args += ["--min-count", str(minimum)]
    words = [("apple", 3, "50.00"), ("banana", 2, "33.33"), ("cherry", 1, "16.67")]
    words = [(w, c, p) for w, c, p in words if c >= (minimum or 1)][:top or 10]
    result = run_cli_bytes(*args)
    assert (result.returncode, result.stderr) == (0, b"")
    if output_format == "text":
        assert result.stdout == "".join(f"{c}\t{p}%\t{w}\n" for w, c, p in words).encode()
    else:
        assert json.loads(result.stdout) == [
            {"word": w, "count": c, "percentage": float(p)} for w, c, p in words]


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("enabled", [False, True])
@pytest.mark.parametrize("sort_mode", [None, "count", "word"])
def test_percent_pipeline_wiring(tmp_path, monkeypatch, capsysbinary, output_format, enabled, sort_mode):
    from collections import Counter
    from wordfreq import __main__ as cli

    path = tmp_path / "input.txt"
    path.write_bytes(b"APPLE apple apple banana banana cherry")
    calls, saved = [], {}
    original_count, original_filter, original_top = cli.count_words, cli.filter_counts, cli.top_words
    original_formatter = getattr(cli, "format_" + output_format)

    class ObservedCounter(Counter):
        def values(self):
            calls.append("total")
            assert calls == ["count", "total"]
            return super().values()

    def count(tokens, excluded):
        assert calls == [] and excluded == frozenset()
        calls.append("count")
        counts = ObservedCounter(original_count(tokens, excluded))
        assert counts == Counter(apple=3, banana=2, cherry=1)
        saved["counts"], saved["snapshot"] = counts, counts.copy()
        return counts

    def filter_counts(counts, threshold):
        assert calls == (["count", "total"] if enabled else ["count"])
        assert counts is saved["counts"] and counts == saved["snapshot"]
        assert threshold == 2
        calls.append("filter")
        saved["filtered"] = original_filter(counts, threshold)
        return saved["filtered"]

    def top_words(counts, n):
        assert calls[-1] == "filter" and counts is saved["filtered"] and n == 1
        calls.append("top")
        saved["pairs"] = original_top(counts, n)
        saved["pair_snapshot"] = saved["pairs"].copy()
        return saved["pairs"]

    original_order = cli.order_words

    def order(pairs, mode):
        assert calls[-1] == "top" and pairs is saved["pairs"]
        assert pairs == saved["pair_snapshot"] and mode == (sort_mode or "count")
        calls.append("order")
        saved["ordered"] = original_order(pairs, mode)
        assert saved["ordered"] is not pairs
        return saved["ordered"]

    monkeypatch.setattr(cli, "order_words", order)

    def formatter(pairs, **kwargs):
        assert calls[-1] == "order" and pairs is saved["ordered"]
        assert pairs == [("apple", 3)]
        assert kwargs == ({"total": 6} if enabled else {})
        calls.append("format")
        return original_formatter(pairs, **kwargs)

    monkeypatch.setattr(cli, "count_words", count)
    monkeypatch.setattr(cli, "filter_counts", filter_counts)
    monkeypatch.setattr(cli, "top_words", top_words)
    monkeypatch.setattr(cli, "format_" + output_format, formatter)
    args = [str(path), "--format", output_format, "--min-count", "2", "--top", "1"]
    if sort_mode:
        args += ["--sort", sort_mode]
    if enabled:
        args += ["--percent"]
    result = run_cli_bytes(*args)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    expected = (b"3\t50.00%\tapple\n" if enabled else b"3\tapple\n")
    if output_format == "json":
        expected = (b'[{"word": "apple", "count": 3, "percentage": 50.0}]\n' if enabled
                    else b'[{"word": "apple", "count": 3}]\n')
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
    assert calls == ["count", *(["total"] if enabled else []), "filter", "top", "order", "format"]
    assert saved["counts"] == saved["snapshot"]
    assert saved["pairs"] == saved["pair_snapshot"]


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("short", [False, True])
@pytest.mark.parametrize("exclude", [False, True])
@pytest.mark.parametrize("minimum", [1, 2])
@pytest.mark.parametrize("top", [1, 20])
def test_percent_composition(tmp_path, monkeypatch, capsysbinary, output_format, short, exclude, minimum, top):
    from collections import Counter
    from wordfreq import __main__ as cli

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    data = b"a a a APPLE APPLE banana banana 7 7 2026 2026 cherry"
    path.write_bytes(data)
    exclusion.write_bytes(b"APPLE\n")
    # Fixed independent full Counter, and fixed percentages by pre-count exclusions.
    oracle = {"a": 3, "apple": 2, "banana": 2, "7": 2, "2026": 2, "cherry": 1}
    for word in (["a", "7"] if short else []) + (["apple"] if exclude else []):
        del oracle[word]
    total = {(False, False): 12, (False, True): 10, (True, False): 7, (True, True): 5}[short, exclude]
    percentage = {12: {3: "25.00", 2: "16.67", 1: "8.33"},
                  10: {3: "30.00", 2: "20.00", 1: "10.00"},
                  7: {2: "28.57", 1: "14.29"}, 5: {2: "40.00", 1: "20.00"}}[total]
    words = sorted(((w, c) for w, c in oracle.items() if c >= minimum),
                   key=lambda pair: (-pair[1], pair[0]))[:top]
    expected = ("".join(f"{c}\t{percentage[c]}%\t{w}\n" for w, c in words).encode()
                if output_format == "text" else
                (json.dumps([{"word": w, "count": c, "percentage": float(percentage[c])}
                             for w, c in words]) + "\n").encode())
    args = [str(path), "--percent", "--format", output_format, "--min-count", str(minimum), "--top", str(top)]
    if short:
        args += ["--exclude-short"]
    if exclude:
        args += ["--exclude", str(exclusion)]
    calls, saved = [], {}
    original_count = cli.count_words
    original_formatter = getattr(cli, "format_" + output_format)

    def count(tokens, excluded):
        assert calls == []
        calls.append("count")
        assert excluded == (frozenset({"apple"}) if exclude else frozenset())
        saved["counts"] = original_count(tokens, excluded)
        assert saved["counts"] == Counter(oracle)
        saved["snapshot"] = saved["counts"].copy()
        return saved["counts"]

    def formatter(pairs, *, total):
        assert calls == ["count"] and total == sum(oracle.values())
        assert pairs == words
        calls.append("format")
        return original_formatter(pairs, total=total)

    monkeypatch.setattr(cli, "count_words", count)
    monkeypatch.setattr(cli, "format_" + output_format, formatter)
    result = run_cli_bytes(*args)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
    assert saved["counts"] == saved["snapshot"] and calls == ["count", "format"]
    assert path.read_bytes() == data and exclusion.read_bytes() == b"APPLE\n"


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("data,expected", [
    (b"filler " * 31 + b"rare", [("filler", 31, "96.88"), ("rare", 1, "3.13")]),
    (b"filler " * 19798 + b"boundary " * 201 + b"rare",
     [("filler", 19798, "98.99"), ("boundary", 201, "1.01"), ("rare", 1, "0.01")]),
    (b"filler " * 20000 + b"rare", [("filler", 20000, "100.00"), ("rare", 1, "0.00")]),
    (b"cherry banana apple", [("apple", 1, "33.33"), ("banana", 1, "33.33"), ("cherry", 1, "33.33")]),
    (b"apple apple apple", [("apple", 3, "100.00")]),
    ("Straße STRASSE 日本語".encode(), [("strasse", 2, "66.67"), ("日本語", 1, "33.33")]),
])
def test_percent_rounding_cli(tmp_path, output_format, data, expected):
    path = tmp_path / "input.txt"
    path.write_bytes(data)
    result = run_cli_bytes(path, "--percent", "--format", output_format)
    assert (result.returncode, result.stderr) == (0, b"")
    if output_format == "text":
        assert result.stdout == "".join(f"{c}\t{p}%\t{w}\n" for w, c, p in expected).encode()
    else:
        assert json.loads(result.stdout) == [
            {"word": w, "count": c, "percentage": float(p)} for w, c, p in expected]
        assert result.stdout.isascii() and result.stdout.endswith(b"\n")
        assert result.stdout.count(b"\n") == 1
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("case", ["empty", "separators", "file-excluded", "short-excluded", "min-excluded"])
def test_percent_empty_cli(tmp_path, monkeypatch, capsysbinary, output_format, case):
    from wordfreq import __main__ as cli, formatters

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    data = {"empty": b"", "separators": b" \n,.;!\t", "file-excluded": b"APPLE apple",
            "short-excluded": b"a 7", "min-excluded": b"apple apple banana"}[case]
    path.write_bytes(data)
    exclusion.write_bytes(b"APPLE\n")
    args = [str(path), "--percent", "--format", output_format]
    if case == "file-excluded":
        args += ["--exclude", str(exclusion)]
    elif case == "short-excluded":
        args += ["--exclude-short"]
    elif case == "min-excluded":
        args += ["--min-count", "3"]
    seen = []
    original_formatter = getattr(cli, "format_" + output_format)

    def formatter(pairs, *, total):
        assert pairs == []
        assert total == (3 if case == "min-excluded" else 0)
        seen.append(total)
        return original_formatter(pairs, total=total)

    def forbidden(*args):
        raise AssertionError("empty CLI results must not call rounding helper")

    monkeypatch.setattr(cli, "format_" + output_format, formatter)
    monkeypatch.setattr(formatters, "_percentage_hundredths", forbidden)
    result = run_cli_bytes(*args)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    expected = b"" if output_format == "text" else b"[]\n"
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
    assert seen == [3 if case == "min-excluded" else 0]
    assert path.read_bytes() == data


# Captured from unmodified HEAD 6c2c3c5, 2026-12-03T21:00:11Z.
# These literals are observations, not expectations generated by formatters.
PERCENT_OMITTED_CASES = [
    (b"apple apple banana", "text", None, b"2\tapple\n1\tbanana\n"),
    (b"apple apple banana", "text", 1, b"2\tapple\n"),
    (b"apple apple banana", "json", None, b'[{"word": "apple", "count": 2}, {"word": "banana", "count": 1}]\n'),
    (b"apple apple banana", "json", 1, b'[{"word": "apple", "count": 2}]\n'),
    (b"bb aa 12", "text", None, b"1\t12\n1\taa\n1\tbb\n"),
    (b"bb aa 12", "text", 1, b"1\t12\n"),
    (b"bb aa 12", "json", None, b'[{"word": "12", "count": 1}, {"word": "aa", "count": 1}, {"word": "bb", "count": 1}]\n'),
    (b"bb aa 12", "json", 1, b'[{"word": "12", "count": 1}]\n'),
    ("Straße STRASSE 日本語".encode(), "text", None, b"2\tstrasse\n1\t\xe6\x97\xa5\xe6\x9c\xac\xe8\xaa\x9e\n"),
    ("Straße STRASSE 日本語".encode(), "text", 1, b"2\tstrasse\n"),
    ("Straße STRASSE 日本語".encode(), "json", None, b'[{"word": "strasse", "count": 2}, {"word": "\\u65e5\\u672c\\u8a9e", "count": 1}]\n'),
    ("Straße STRASSE 日本語".encode(), "json", 1, b'[{"word": "strasse", "count": 2}]\n'),
    (b"", "text", None, b""), (b"", "text", 1, b""),
    (b"", "json", None, b"[]\n"), (b"", "json", 1, b"[]\n"),
]


@pytest.mark.parametrize("data,output_format,top,expected", PERCENT_OMITTED_CASES)
def test_percent_omitted_bytes(tmp_path, data, output_format, top, expected):
    path = tmp_path / "input.txt"
    path.write_bytes(data)
    args = [str(path), "--format", output_format]
    if top is not None:
        args += ["--top", str(top)]
    result = run_cli_bytes(*args)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data


PERCENT_OMITTED_FAILURES = [
    ("missing", 1, b"input.txt: [Errno 2] No such file or directory: 'input.txt'\n"),
    ("permission-real", 1, b"input.txt: [Errno 13] Permission denied: 'input.txt'\n"),
    ("permission-injected", 1, b"input.txt: injected permission denied\n"),
    ("utf8", 1, b"input.txt: 'utf-8' codec can't decode byte 0xff in position 5: invalid start byte\n"),
    ("no-file", 2, b"wordfreq: error: the following arguments are required: filename\n"),
    ("extra-file", 2, b"wordfreq: error: unrecognized arguments: extra.txt\n"),
    ("top-text", 2, b"wordfreq: error: argument --top: invalid int value: 'abc'\n"),
    ("top-zero", 2, b"wordfreq: error: --top must be >= 1\n"),
    ("format-xml", 2, b"wordfreq: error: argument --format: invalid choice: 'xml' (choose from 'text', 'json')\n"),
]


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("case,code,expected", PERCENT_OMITTED_FAILURES)
def test_percent_omitted_failures(tmp_path, monkeypatch, output_format, case, code, expected):
    path = tmp_path / "input.txt"
    path.write_bytes(b"hello\xff" if case == "utf8" else b"apple apple banana")
    args = ["input.txt", "--format", output_format]
    if case == "missing":
        path.unlink()
    elif case == "no-file":
        args.remove("input.txt")
    elif case == "extra-file":
        args += ["extra.txt"]
    elif case in ("top-text", "top-zero"):
        args += ["--top", "abc" if case == "top-text" else "0"]
    elif case == "format-xml":
        args[-1] = "xml"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    mode = path.stat().st_mode if case == "permission-real" else None
    monkeypatch.chdir(tmp_path)
    try:
        if mode is not None:
            path.chmod(0)
            try:
                with path.open("rb"):
                    pass
            except PermissionError:
                pass
            else:
                pytest.skip("OS bypasses denial; injected control is separate evidence")
        if case == "permission-injected":
            script = '''import builtins, os, sys
from wordfreq import sources, __main__ as cli
original = builtins.open
def denied(name, *args, **kwargs):
    if not isinstance(name, int) and os.fspath(name) == 'input.txt':
        raise PermissionError('injected permission denied')
    return original(name, *args, **kwargs)
sources.open = denied
cli.main(sys.argv[1:])
'''
            result = subprocess.run([sys.executable, "-c", script, *args], cwd=tmp_path,
                                    env=env, capture_output=True, timeout=10)
        else:
            result = run_cli_bytes(*args, cwd=tmp_path, env=env)
        stderr = result.stderr
        if code == 2:
            usage, separator, diagnostic = stderr.partition(b"wordfreq: error:")
            assert usage.startswith(b"usage: wordfreq ") and separator
            stderr = separator + diagnostic
        assert (result.returncode, result.stdout, stderr) == (code, b"", expected)
    finally:
        if mode is not None:
            path.chmod(mode)


@pytest.mark.parametrize("output_format,expected", [
    ("text", b"3\tapple\n2\tbanana\n"),
    ("json", b'[{"word": "apple", "count": 3}, {"word": "banana", "count": 2}]\n'),
])
def test_min_count_tracer_outputs(tmp_path, output_format, expected):
    path = tmp_path / "input.txt"
    data = b"apple apple apple banana banana cherry"
    path.write_bytes(data)
    result = run_cli_bytes(path, "--min-count", "2", "--top", "5", "--format", output_format)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format", ["text", "json"])
def test_min_count_input_failure_tracer(tmp_path, monkeypatch, capsysbinary, output_format):
    from wordfreq import __main__ as cli

    path = tmp_path / "invalid.txt"
    data = b"hello\xff"
    path.write_bytes(data)
    args = [str(path), "--min-count", "2", "--format", output_format]
    result = run_cli_bytes(*args)
    assert result.returncode == 1
    assert result.stdout == b""
    assert os.fsencode(path) in result.stderr
    assert b"decode" in result.stderr
    assert len(result.stderr.splitlines()) == 1
    assert b"Traceback" not in result.stderr
    calls, forbidden_calls = [], []
    original_read = cli.FileSource.read_text

    def read(source):
        calls.append(source._path)
        return original_read(source)

    def forbidden(*args, **kwargs):
        forbidden_calls.append(True)
        raise AssertionError("input failure must terminate before the pipeline")

    monkeypatch.setattr(cli.FileSource, "read_text", read)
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
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("role", ["input", "exclude"])
@pytest.mark.parametrize("kind,reason", [
    ("missing", b"No such file"), ("directory", b"directory"),
    ("permission-real", b"Permission denied"),
    ("permission-injected", b"injected permission denied"), ("utf8", b"decode"),
])
def test_min_count_input_failure_matrix(tmp_path, monkeypatch, capsysbinary,
                                        output_format, role, kind, reason):
    import builtins
    from wordfreq import __main__ as cli, sources

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    path.write_bytes(b"apple apple banana")
    exclusion.write_bytes(b"BANANA\n")
    target = path if role == "input" else exclusion
    if kind == "missing":
        target.unlink()
    elif kind == "directory":
        target.unlink()
        target.mkdir()
        if role == "exclude":
            reason = b"not a regular file"
    elif kind == "utf8":
        target.write_bytes(b"hello\xff")
    snapshots = {p: p.read_bytes() for p in (path, exclusion) if p.is_file()}
    mode = target.stat().st_mode if kind == "permission-real" else None
    args = [str(path), "--min-count", "2", "--exclude", str(exclusion),
            "--exclude-short", "--format", output_format]
    calls, forbidden_calls, denied_calls = [], [], []
    original_input, original_exclusion = cli.FileSource.read_text, cli.ExclusionFileSource.read_text
    original_open, original_os_open = builtins.open, os.open

    def forbidden(*args, **kwargs):
        forbidden_calls.append(True)
        raise AssertionError("acquisition failure must stop before downstream work")

    def read_exclusion(source):
        assert calls == []
        calls.append("exclude")
        return original_exclusion(source)

    def read_input(source):
        assert calls == ["exclude"]
        calls.append("input")
        return original_input(source)

    def denied_open(name, *args, **kwargs):
        if not isinstance(name, int) and os.fspath(name) == str(target):
            denied_calls.append("input")
            raise PermissionError("injected permission denied")
        return original_open(name, *args, **kwargs)

    def denied_os_open(name, *args, **kwargs):
        if os.fspath(name) == str(target):
            denied_calls.append("exclude")
            raise PermissionError("injected permission denied")
        return original_os_open(name, *args, **kwargs)

    try:
        if mode is not None:
            target.chmod(0)
            try:
                with target.open("rb"):
                    pass
            except PermissionError:
                pass
            else:
                pytest.skip("current user bypasses chmod denial; injected control is separate evidence")
        if kind == "permission-injected":
            code = '''
import builtins, os, sys
from wordfreq import sources, __main__ as cli
original_open, original_os_open = builtins.open, os.open
target, role = sys.argv[1:3]
calls = []
def denied_open(name, *args, **kwargs):
    if not isinstance(name, int) and os.fspath(name) == target:
        calls.append("input")
        raise PermissionError("injected permission denied")
    return original_open(name, *args, **kwargs)
def denied_os_open(name, *args, **kwargs):
    if os.fspath(name) == target:
        calls.append("exclude")
        raise PermissionError("injected permission denied")
    return original_os_open(name, *args, **kwargs)
sources.open, sources.os.open = denied_open, denied_os_open
try:
    cli.main(sys.argv[3:])
except SystemExit:
    assert calls == [role], calls
    raise
'''
            result = subprocess.run([sys.executable, "-c", code, str(target), role, *args],
                                    cwd=ROOT, capture_output=True, timeout=10)
        else:
            result = run_cli_bytes(*args)
        assert result.returncode == (1 if role == "input" else 2)
        assert result.stdout == b""
        assert os.fsencode(target) in result.stderr
        assert reason in result.stderr
        assert len(result.stderr.splitlines()) == 1
        assert b"Traceback" not in result.stderr
        assert (b"exclusion file:" in result.stderr) == (role == "exclude")
        with monkeypatch.context() as patcher:
            patcher.setattr(cli.ExclusionFileSource, "read_text", read_exclusion)
            patcher.setattr(cli.FileSource, "read_text", read_input if role == "input" else forbidden)
            if kind == "permission-injected":
                patcher.setattr(sources, "open", denied_open, raising=False)
                patcher.setattr(sources.os, "open", denied_os_open)
            for name in ("iter_tokens", "filter_short_words", "count_words", "filter_counts",
                         "top_words", "format_text", "format_json"):
                patcher.setattr(cli, name, forbidden)
            if role == "exclude":
                patcher.setattr(cli, "iter_exclusion_words", forbidden)
            with pytest.raises(SystemExit) as caught:
                cli.main(args)
        captured = capsysbinary.readouterr()
        assert (caught.value.code, captured.out, captured.err) == (
            result.returncode, result.stdout, result.stderr)
        assert calls == (["exclude", "input"] if role == "input" else ["exclude"])
        assert forbidden_calls == []
        assert denied_calls == ([role] if kind == "permission-injected" else [])
    finally:
        if mode is not None:
            target.chmod(mode)
    for p, content in snapshots.items():
        assert p.read_bytes() == content


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("short_option", [None, "--exclude-short", "--exclude-s"])
@pytest.mark.parametrize("use_exclusion", [False, True])
@pytest.mark.parametrize("minimum", [None, 1, 2])
@pytest.mark.parametrize("top", [None, 1, 5])
@pytest.mark.parametrize("sort_mode", [None, "count", "word"])
def test_min_count_composition(tmp_path, monkeypatch, capsysbinary, output_format,
                               short_option, use_exclusion, minimum, top, sort_mode):
    from wordfreq import __main__ as cli

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    data = b"a a a apple apple banana banana 7 7 2026 2026 cherry"
    path.write_bytes(data)
    exclusion.write_bytes(b"APPLE\n")
    # Independent fixed ordered-pair oracle; never call product formatters here.
    words = [("a", 3), ("2026", 2), ("7", 2), ("apple", 2), ("banana", 2), ("cherry", 1)]
    words = [(w, n) for w, n in words
             if not (short_option and w in ("a", "7"))
             and not (use_exclusion and w == "apple")
             and not (minimum == 2 and w == "cherry")][:10 if top is None else top]
    selected = words.copy()
    if sort_mode == "word":
        words = sorted(selected, key=lambda pair: pair[0])
    expected = ("".join(f"{n}\t{w}\n" for w, n in words).encode() if output_format == "text"
                else (json.dumps([{"word": w, "count": n} for w, n in words]) + "\n").encode())
    args = [str(path), "--format", output_format]
    if short_option:
        args += [short_option]
    if sort_mode:
        args += ["--sort", sort_mode]
    if use_exclusion:
        args += ["--exclude", str(exclusion)]
    if minimum is not None:
        args += ["--min-count", str(minimum)]
    if top is not None:
        args += ["--top", str(top)]
    result = run_cli_bytes(*args)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    calls, saved = [], {}
    originals = {name: getattr(cli, name) for name in (
        "iter_exclusion_words", "iter_tokens", "filter_short_words", "count_words",
        "filter_counts", "top_words", "format_text", "format_json")}
    read_input, read_exclusion = cli.FileSource.read_text, cli.ExclusionFileSource.read_text

    def acquire_exclusion(source):
        assert calls == []
        calls.append("exclude")
        return read_exclusion(source)

    def exclusions(text):
        assert calls == ["exclude"]
        calls.append("exclusions")
        saved["excluded"] = originals["iter_exclusion_words"](text)
        assert saved["excluded"] == frozenset({"apple"})
        return saved["excluded"]

    def acquire_input(source):
        assert calls == (["exclude", "exclusions"] if use_exclusion else [])
        calls.append("input")
        return read_input(source)

    def tokenize(text):
        assert text == data.decode() and calls[-1] == "input"
        calls.append("tokens")
        saved["tokens"] = originals["iter_tokens"](text)
        return saved["tokens"]

    def short(tokens):
        assert short_option and calls[-1] == "tokens" and tokens is saved["tokens"]
        calls.append("short")
        saved["short"] = originals["filter_short_words"](tokens)
        return saved["short"]

    def count(tokens, excluded):
        assert calls[-1] == ("short" if short_option else "tokens")
        assert tokens is saved["short" if short_option else "tokens"]
        assert excluded == (frozenset({"apple"}) if use_exclusion else frozenset())
        if use_exclusion:
            assert excluded is saved["excluded"]
        saved["exclusion_snapshot"] = excluded.copy()
        calls.append("count")
        saved["counts"] = originals["count_words"](tokens, excluded)
        saved["count_snapshot"] = saved["counts"].copy()
        return saved["counts"]

    def filter_counts(counts, threshold):
        assert calls[-1] == "count" and counts is saved["counts"]
        assert threshold == (1 if minimum is None else minimum)
        calls.append("filter")
        saved["filtered"] = originals["filter_counts"](counts, threshold)
        assert saved["filtered"] is not counts
        saved["filter_snapshot"] = saved["filtered"].copy()
        return saved["filtered"]

    def select(counts, n):
        assert calls[-1] == "filter" and counts is saved["filtered"]
        assert n == (10 if top is None else top)
        calls.append("top")
        saved["pairs"] = originals["top_words"](counts, n)
        assert saved["pairs"] == selected
        saved["pair_snapshot"] = saved["pairs"].copy()
        return saved["pairs"]

    original_order = cli.order_words

    def order(pairs, mode):
        assert calls[-1] == "top" and pairs is saved["pairs"]
        assert pairs == saved["pair_snapshot"] and mode == (sort_mode or "count")
        calls.append("order")
        saved["ordered"] = original_order(pairs, mode)
        assert saved["ordered"] is not pairs
        return saved["ordered"]

    monkeypatch.setattr(cli, "order_words", order)

    def format_pairs(pairs):
        assert calls[-1] == "order" and pairs is saved["ordered"]
        assert pairs == words
        calls.append("format")
        return originals["format_" + output_format](pairs)

    monkeypatch.setattr(cli.FileSource, "read_text", acquire_input)
    monkeypatch.setattr(cli.ExclusionFileSource, "read_text", acquire_exclusion)
    for name, observed in (("iter_exclusion_words", exclusions), ("iter_tokens", tokenize),
                           ("filter_short_words", short), ("count_words", count),
                           ("filter_counts", filter_counts), ("top_words", select),
                           ("format_" + output_format, format_pairs)):
        monkeypatch.setattr(cli, name, observed)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
    assert calls == ((["exclude", "exclusions"] if use_exclusion else []) + ["input", "tokens"]
                     + (["short"] if short_option else []) + ["count", "filter", "top", "order", "format"])
    assert saved["pairs"] == saved["pair_snapshot"]
    assert saved["counts"] == saved["count_snapshot"]
    assert saved["filtered"] == saved["filter_snapshot"]
    if use_exclusion:
        assert saved["excluded"] == saved["exclusion_snapshot"]
    assert path.read_bytes() == data
    assert exclusion.read_bytes() == b"APPLE\n"
    ambiguous = run_cli_bytes(path, "--min-count", "2", "--ex", "--format", output_format)
    assert ambiguous.returncode == 2 and ambiguous.stdout == b""
    assert b"ambiguous option: --ex" in ambiguous.stderr


@pytest.mark.parametrize("first_format", ["text", "json"])
def test_min_count_consecutive_main(tmp_path, monkeypatch, capsysbinary, first_format):
    from wordfreq import __main__ as cli

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    data = b"a a a apple apple banana banana 7 7 2026 2026 cherry"
    path.write_bytes(data)
    exclusion.write_bytes(b"APPLE\n")
    retained = []
    real_count, real_filter = cli.count_words, cli.filter_counts

    def count(tokens, excluded):
        result = real_count(tokens, excluded)
        retained.append((result, result.copy(), excluded, excluded.copy()))
        return result

    def filter_counts(counts, minimum):
        result = real_filter(counts, minimum)
        assert result is not counts
        retained.append((result, result.copy(), frozenset(), frozenset()))
        return result

    monkeypatch.setattr(cli, "count_words", count)
    monkeypatch.setattr(cli, "filter_counts", filter_counts)
    cases = [
        (None, False, False, [("a", 3), ("2026", 2), ("7", 2), ("apple", 2), ("banana", 2), ("cherry", 1)]),
        (2, True, True, [("2026", 2), ("banana", 2)]),
        (1, False, True, [("a", 3), ("2026", 2), ("7", 2), ("banana", 2), ("cherry", 1)]),
        (3, True, False, []),
        (None, False, False, [("a", 3), ("2026", 2), ("7", 2), ("apple", 2), ("banana", 2), ("cherry", 1)]),
    ]
    for index, (minimum, short, exclude, words) in enumerate(cases):
        output_format = first_format if index % 2 == 0 else ("json" if first_format == "text" else "text")
        args = [str(path), "--format", output_format]
        if minimum is not None:
            args += ["--min-count", str(minimum)]
        if short:
            args += ["--exclude-short"]
        if exclude:
            args += ["--exclude", str(exclusion)]
        expected = ("".join(f"{n}\t{w}\n" for w, n in words).encode() if output_format == "text"
                    else (json.dumps([{"word": w, "count": n} for w, n in words]) + "\n").encode())
        result = run_cli_bytes(*args)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
        captured = capsysbinary.readouterr()
        assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
        for counts, snapshot, excluded, exclusion_snapshot in retained:
            assert counts == snapshot and excluded == exclusion_snapshot
        assert len({id(item[0]) for item in retained}) == len(retained)
        assert path.read_bytes() == data
        assert exclusion.read_bytes() == b"APPLE\n"


def _min_count_readme_parts(readme):
    import re

    assert "## 使い方\n" in readme
    assert "## Usage\n" in readme, "English Usage section is required"
    usage = readme.split("## Usage\n", 1)[1].split("\n## ", 1)[0]
    normalized = " ".join(usage.split())
    for phrase in ("--min-count N", "default: 1", "exclude words with count < N",
                   "keep count >= N", "N must be >= 1", "applied before top selection",
                   "argument error", "python3", "sample.txt", "UTF-8"):
        assert phrase in normalized
    inputs = re.findall(r"^```text\n(.*?)^```$", usage, re.M | re.S)
    commands = re.findall(r"^```sh\n(.*?)^```$", usage, re.M | re.S)
    assert len(inputs) == 2, "input and raw expected-output fences are required"
    assert len(commands) == 1
    command = commands[0]
    assert command == "python3 -m wordfreq sample.txt --min-count 2 --top 5\n"
    assert inputs[0] == "apple apple apple banana banana cherry\n"
    assert inputs[1].encode("utf-8") == b"3\tapple\n2\tbanana\n"
    return inputs[0].encode("utf-8"), command, inputs[1].encode("utf-8")


def _run_min_count_readme_example(root, fallback, readme, runner=subprocess.run):
    import shlex

    data, command, expected = _min_count_readme_parts(readme)
    sample = root / "sample.txt"
    # lexists also protects a dangling symlink; exclusive creation closes races.
    if os.path.lexists(sample):
        shutil.copytree(root / "wordfreq", fallback / "wordfreq")
        shutil.copy2(root / "README.md", fallback / "README.md")
        root = fallback
        sample = root / "sample.txt"
    created = False
    try:
        with sample.open("xb") as stream:
            created = True
            stream.write(data)
        result = runner(shlex.split(command), shell=False, cwd=root,
                        capture_output=True, timeout=10)
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
        return root
    finally:
        if created:
            sample.unlink()


@pytest.mark.parametrize("existing", [False, True])
@pytest.mark.parametrize("case", [
    "success", "mismatch", "exception", "timeout", "command-semicolon",
    "command-substitution", "expected-spaces", "expected-crlf", "input-data",
])
def test_min_count_readme_safety(tmp_path, monkeypatch, existing, case):
    original_readme = (ROOT / "README.md").read_bytes()
    readme = original_readme.decode("utf-8")
    root, fallback = tmp_path / "root", tmp_path / "fallback"
    shutil.copytree(ROOT / "wordfreq", root / "wordfreq",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    sentinel = b"existing sample\x00\xff\r\n"
    if existing:
        (root / "sample.txt").write_bytes(sentinel)
    if case == "command-semicolon":
        readme = readme.replace("--min-count 2 --top 5\n", "--min-count 2 --top 5; touch PWNED\n")
    elif case == "command-substitution":
        readme = readme.replace("--min-count 2 --top 5\n", "--min-count 2 --top 5 $(touch PWNED)\n")
    elif case == "expected-spaces":
        readme = readme.replace("3\tapple\n2\tbanana\n", "3 apple\n2 banana\n")
    elif case == "expected-crlf":
        readme = readme.replace("3\tapple\n2\tbanana\n", "3\tapple\r\n2\tbanana\r\n")
    (root / "README.md").write_bytes(readme.encode("utf-8"))
    isolated_readme_before = (root / "README.md").read_bytes()
    execution_root = fallback if existing else root
    calls = []
    original_parts = _min_count_readme_parts

    if case in ("mismatch", "input-data"):
        def changed_comparison(document):
            data, command, expected = original_parts(document)
            if case == "mismatch":
                return data, command, expected + b" "
            # This is file data only, never shell or argv interpolation.
            return data + b"$(touch PWNED); touch PWNED\n", command, expected
        monkeypatch.setattr(sys.modules[__name__], "_min_count_readme_parts", changed_comparison)

    def observed_runner(argv, **kwargs):
        calls.append(True)
        assert argv == ["python3", "-m", "wordfreq", "sample.txt", "--min-count", "2", "--top", "5"]
        assert kwargs == {"shell": False, "cwd": execution_root, "capture_output": True, "timeout": 10}
        sample = execution_root / "sample.txt"
        assert sample.exists()
        if case == "exception":
            raise OSError("injected child execution failure")
        if case == "timeout":
            raise subprocess.TimeoutExpired(argv, 10)
        result = subprocess.run(argv, **kwargs)
        assert result.returncode == 0 and result.stderr == b""
        if case != "input-data":
            assert result.stdout == b"3\tapple\n2\tbanana\n"
        else:
            assert b"touch" in result.stdout  # data was tokenized, not executed
        return result

    if case == "success":
        assert _run_min_count_readme_example(root, fallback, readme, observed_runner) == execution_root
    else:
        error = (OSError if case == "exception" else subprocess.TimeoutExpired
                 if case == "timeout" else AssertionError)
        with pytest.raises(error):
            _run_min_count_readme_example(root, fallback, readme, observed_runner)
    rejected_before_execution = case.startswith("command-") or case.startswith("expected-")
    assert calls == ([] if rejected_before_execution else [True])
    assert not os.path.lexists(execution_root / "sample.txt") if not existing else (
        (root / "sample.txt").read_bytes() == sentinel
        and not os.path.lexists(fallback / "sample.txt"))
    if existing:
        assert (root / "sample.txt").read_bytes() == sentinel
    assert not (root / "PWNED").exists() and not (fallback / "PWNED").exists()
    assert (root / "README.md").read_bytes() == isolated_readme_before
    assert (ROOT / "README.md").read_bytes() == original_readme


def test_min_count_readme_example(tmp_path):
    readme = (ROOT / "README.md").read_bytes().decode("utf-8")
    root = _run_min_count_readme_example(ROOT, tmp_path / "copy", readme)
    assert not os.path.lexists(root / "sample.txt")


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("data,top,text_expected,json_expected", [
    (b"Apple apple BANANA", None, b"2\tapple\n", b'[{"word": "apple", "count": 2}]\n'),
    (b"apple apple apple banana banana cherry", 1, b"3\tapple\n",
     b'[{"word": "apple", "count": 3}]\n'),
    (b"apple apple apple banana banana cherry", 5, b"3\tapple\n2\tbanana\n",
     b'[{"word": "apple", "count": 3}, {"word": "banana", "count": 2}]\n'),
    (b"banana apple banana apple cherry", 5, b"2\tapple\n2\tbanana\n",
     b'[{"word": "apple", "count": 2}, {"word": "banana", "count": 2}]\n'),
    (b"apple banana", None, b"", b"[]\n"),
    (b"", None, b"", b"[]\n"),
])
def test_min_count_output_matrix(tmp_path, output_format, data, top, text_expected, json_expected):
    path = tmp_path / "input.txt"
    path.write_bytes(data)
    options = [] if top is None else ["--top", str(top)]
    result = run_cli_bytes(path, "--min-count", "2", "--format", output_format, *options)
    expected = text_expected if output_format == "text" else json_expected
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("case", ["apple-2-banana-1", "tied-top-two", "twelve-words-default-ten"])
def test_min_count_default_compatibility(tmp_path, output_format, case):
    path = tmp_path / "input.txt"
    if case == "apple-2-banana-1":
        data = b"apple apple banana"
        words = [("apple", 2), ("banana", 1)]
        options = []
    elif case == "tied-top-two":
        data = b"banana apple banana apple cherry"
        words = [("apple", 2), ("banana", 2)]
        options = ["--top", "2"]
    else:
        data = b"aa bb cc dd ee ff gg hh ii jj kk ll " * 2
        words = [(word, 2) for word in "aa bb cc dd ee ff gg hh ii jj".split()]
        options = []
    path.write_bytes(data)
    expected = ("".join(f"{count}\t{word}\n" for word, count in words).encode() if output_format == "text"
                else (json.dumps([{"word": w, "count": n} for w, n in words]) + "\n").encode())
    for threshold in ([], ["--min-count", "1"], *([["--min-count", "2"]] if case == "twelve-words-default-ten" else [])):
        result = run_cli_bytes(path, "--format", output_format, *options, *threshold)
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("min_options,threshold", [([], 1), (["--min-count", "1"], 1), (["--min-count", "2"], 2)])
@pytest.mark.parametrize("top", [None, 1])
@pytest.mark.parametrize("sort_mode", [None, "count", "word"])
def test_min_count_pipeline_wiring(tmp_path, monkeypatch, capsysbinary, output_format, min_options, threshold, top, sort_mode):
    from collections import Counter
    from wordfreq import __main__ as cli

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    path.write_bytes(b"APPLE apple apple banana banana cherry pear")
    exclusion.write_bytes(b"PEAR\n")
    calls, saved = [], {}
    original_count, original_filter, original_top = cli.count_words, cli.filter_counts, cli.top_words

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

    def select(counts, n):
        assert calls == ["count", "filter"]
        assert counts is saved["filtered"]
        assert n == (10 if top is None else top)
        calls.append("top")
        saved["pairs"] = original_top(counts, n)
        saved["pair_snapshot"] = saved["pairs"].copy()
        return saved["pairs"]

    original_order = cli.order_words
    original_formatter = getattr(cli, "format_" + output_format)

    def order(pairs, mode):
        assert calls == ["count", "filter", "top"]
        assert pairs is saved["pairs"] and mode == (sort_mode or "count")
        saved["ordered"] = original_order(pairs, mode)
        assert saved["ordered"] is not pairs
        calls.append("order")
        return saved["ordered"]

    def formatter(pairs, **kwargs):
        assert calls == ["count", "filter", "top", "order"]
        assert pairs is saved["ordered"] and kwargs == {}
        calls.append("format")
        return original_formatter(pairs)

    monkeypatch.setattr(cli, "order_words", order)
    monkeypatch.setattr(cli, "format_" + output_format, formatter)

    monkeypatch.setattr(cli, "count_words", count)
    monkeypatch.setattr(cli, "filter_counts", filter_counts)
    monkeypatch.setattr(cli, "top_words", select)
    args = [str(path), "--exclude", str(exclusion), "--format", output_format, *min_options]
    if sort_mode:
        args += ["--sort", sort_mode]
    if top is not None:
        args += ["--top", str(top)]
    result = run_cli_bytes(*args)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    words = [("apple", 3)] if top == 1 else [("apple", 3), ("banana", 2)] + ([ ("cherry", 1)] if threshold == 1 else [])
    expected = ("".join(f"{n}\t{w}\n" for w, n in words).encode() if output_format == "text"
                else (json.dumps([{"word": w, "count": n} for w, n in words]) + "\n").encode())
    assert (caught.value.code, captured.out, captured.err) == (0, expected, b"")
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert calls == ["count", "filter", "top", "order", "format"]
    assert saved["pairs"] == saved["pair_snapshot"]
    assert saved["counts"] == saved["snapshot"]


def _min_count_terminal_main(args, targets, monkeypatch, capsysbinary, *, version=False):
    """Observe real main while forbidding target I/O and downstream stages."""
    import builtins
    from wordfreq import __main__ as cli, sources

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

    with monkeypatch.context() as patcher:
        for source in (cli.FileSource, cli.ExclusionFileSource):
            patcher.setattr(source, "read_text", forbidden)
        patcher.setattr(sources.os, "stat", guard(sources.os.stat))
        patcher.setattr(sources.os, "open", guard(sources.os.open))
        patcher.setattr(sources, "open", guard(builtins.open), raising=False)
        for name in ("iter_exclusion_words", "iter_tokens", "filter_short_words",
                     "count_words", "filter_counts", "top_words", "order_words", "format_text", "format_json"):
            patcher.setattr(cli, name, forbidden)
        if version:
            patcher.setattr(cli, "build_parser", forbidden)
        else:
            patcher.setattr(cli, "resolve_version", forbidden)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
    captured = capsysbinary.readouterr()
    assert calls == []
    return caught.value.code, captured.out, captured.err


@pytest.mark.parametrize("output_format", ["text", "json"])
def test_min_count_argument_tracer(tmp_path, monkeypatch, capsysbinary, output_format):
    path = tmp_path / "missing.txt"
    args = [str(path), "--min-count", "0", "--format", output_format]
    result = run_cli_bytes(*args)
    observed = _min_count_terminal_main(args, {str(path)}, monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert observed[:2] == (2, b"")
    assert b"usage:" in result.stderr
    assert result.stderr.splitlines()[-1] == b"wordfreq: error: --min-count must be >= 1"
    assert b"No such file" not in result.stderr
    assert b"Traceback" not in result.stderr


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("options,reason,no_filename", [
    (["--min-count", "0"], b"--min-count must be >= 1", False),
    (["--min-count=-1"], b"--min-count must be >= 1", False),
    (["--min-count", "-1"], b"--min-count must be >= 1", False),
    (["--min-count", "abc"], b"--min-count: invalid int value: 'abc'", False),
    (["--min-count", "1.5"], b"--min-count: invalid int value: '1.5'", False),
    (["--min-count", ""], b"--min-count: invalid int value: ''", False),
    (["--min-count"], b"--min-count: expected one argument", False),
    (["--min-count", "-abc"], b"--min-count: expected one argument", False),
    (["--min-count=-abc"], b"--min-count: invalid int value: '-abc'", False),
    (["--min-count", "file.txt"], b"--min-count: invalid int value: 'file.txt'", True),
])
def test_min_count_invalid_arguments(tmp_path, monkeypatch, capsysbinary,
                                     output_format, options, reason, no_filename):
    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    path.write_bytes(b"apple apple banana")
    exclusion.write_bytes(b"banana\n")
    args = ([] if no_filename else [str(path)]) + [
        "--format", output_format, "--exclude", str(exclusion), *options]
    result = run_cli_bytes(*args)
    observed = _min_count_terminal_main(args, {str(path), str(exclusion), "file.txt"},
                                        monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert observed[:2] == (2, b"")
    assert b"usage:" in result.stderr
    diagnostic = b"wordfreq: error: " + (b"argument " if b":" in reason else b"") + reason
    assert result.stderr.splitlines()[-1] == diagnostic
    assert result.stderr.count(b"wordfreq: error:") == 1
    for forbidden in (b"No such file", b"exclusion file:", b"Traceback", b"required: filename"):
        assert forbidden not in result.stderr
    assert path.read_bytes() == b"apple apple banana"
    assert exclusion.read_bytes() == b"banana\n"


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("options,diagnostic", [
    (["--min-count", "0"], b"--min-count must be >= 1"),
    (["--top", "0", "--min-count", "0"], b"--top must be >= 1"),
    (["--min-count", "0", "--top", "0"], b"--top must be >= 1"),
    (["--top", "0", "--min-count", "abc"], b"argument --min-count: invalid int value: 'abc'"),
    (["--min-count", "abc", "--top", "xyz"], b"argument --min-count: invalid int value: 'abc'"),
    (["--top", "xyz", "--min-count", "abc"], b"argument --top: invalid int value: 'xyz'"),
    (["--min-count", "0", "--exclude="], b"--min-count must be >= 1"),
])
def test_min_count_argument_precedence(tmp_path, monkeypatch, capsysbinary,
                                       output_format, options, diagnostic):
    path = tmp_path / "missing.txt"
    args = [str(path), "--format", output_format, *options]
    result = run_cli_bytes(*args)
    observed = _min_count_terminal_main(args, {str(path), ""}, monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert observed[:2] == (2, b"")
    errors = [line for line in result.stderr.splitlines() if line.startswith(b"wordfreq: error:")]
    assert errors == [b"wordfreq: error: " + diagnostic]
    assert result.stderr.splitlines()[-1] == errors[0]
    assert b"usage:" in result.stderr
    for forbidden in (b"No such file", b"exclusion file:", b"Traceback"):
        assert forbidden not in result.stderr


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("number", [" 2", "2 ", "+2", "２", "٢", "1_0"])
def test_min_count_numeric_forms(tmp_path, output_format, number):
    path = tmp_path / "input.txt"
    path.write_bytes(b"apple apple banana")
    result = run_cli_bytes(path, "--min-count", number, "--format", output_format)
    expected = (b"" if output_format == "text" else b"[]\n") if number == "1_0" else (
        b"2\tapple\n" if output_format == "text" else b'[{"word": "apple", "count": 2}]\n')
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("option", ["--m", "--mi", "--min", "--min-c"])
def test_min_count_abbreviations(tmp_path, output_format, option):
    path = tmp_path / "input.txt"
    path.write_bytes(b"apple apple banana")
    expected = b"2\tapple\n" if output_format == "text" else b'[{"word": "apple", "count": 2}]\n'
    for spelling in (option, "--min-count"):
        result = run_cli_bytes(path, spelling, "2", "--to", "1", "--fo", output_format)
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("first,last", [("2", "3"), ("0", "2"), ("abc", "2"), ("2", "0")])
def test_min_count_repeated_arguments(tmp_path, monkeypatch, capsysbinary, output_format, first, last):
    path = tmp_path / "input.txt"
    path.write_bytes(b"apple apple apple banana banana")
    args = [str(path), "--format", output_format, "--min-count", first, "--min-count", last]
    result = run_cli_bytes(*args)
    if first == "abc" or last == "0":
        observed = _min_count_terminal_main(args, {str(path)}, monkeypatch, capsysbinary)
        assert observed == (result.returncode, result.stdout, result.stderr)
        assert observed[:2] == (2, b"")
        reason = (b"argument --min-count: invalid int value: 'abc'" if first == "abc" else
                  b"--min-count must be >= 1")
        assert result.stderr.splitlines()[-1] == b"wordfreq: error: " + reason
        assert b"Traceback" not in result.stderr
    else:
        expected = b"3\tapple\n" + (b"2\tbanana\n" if last == "2" else b"")
        if output_format == "json":
            expected = (b'[{"word": "apple", "count": 3}, {"word": "banana", "count": 2}]\n'
                        if last == "2" else b'[{"word": "apple", "count": 3}]\n')
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == b"apple apple apple banana banana"


@pytest.mark.parametrize("output_format", ["text", "json"])
def test_min_count_huge_decimal(tmp_path, output_format):
    path = tmp_path / "input.txt"
    path.write_bytes(b"apple apple banana")
    env = os.environ.copy()
    env["PYTHONINTMAXSTRDIGITS"] = "4300"
    probe = subprocess.run([sys.executable, "-c", "import sys; print(sys.get_int_max_str_digits())"],
                           cwd=ROOT, env=env, capture_output=True, timeout=10)
    assert (probe.returncode, probe.stdout, probe.stderr) == (0, b"4300\n", b"")
    for option in ("--min-count", "--top"):
        result = run_cli_bytes(path, "--format", output_format, option, "9" * 5000, env=env)
        assert (result.returncode, result.stdout) == (2, b"")
        diagnostic = result.stderr.splitlines()[-1]
        assert diagnostic.startswith(b"wordfreq: error: argument " + option.encode() + b": invalid int value:")
        assert b"Traceback" not in result.stderr
        assert result.stderr.count(b"wordfreq: error:") == 1


def test_min_count_parser_contract(tmp_path, monkeypatch, capsysbinary):
    import argparse
    from wordfreq import __main__ as cli

    parser = cli.build_parser()
    action, = [action for action in parser._actions if "--min-count" in action.option_strings]
    assert type(action) is argparse._StoreAction
    assert action.type is int
    assert action.default == 1
    assert action.metavar == "N"
    assert parser.allow_abbrev is True
    assert parser.parse_args(["input.txt"]).min_count == 1
    path = tmp_path / "input.txt"
    path.write_bytes(b"apple apple banana")
    original = parser.parse_args
    calls = []

    def parse(args):
        calls.append(list(args))
        return original(args)

    args = [str(path), "--min-count", "2"]
    monkeypatch.setattr(parser, "parse_args", parse)
    monkeypatch.setattr(cli, "build_parser", lambda: parser)
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    assert calls == [args]
    assert (caught.value.code, captured.out, captured.err) == (0, b"2\tapple\n", b"")


@pytest.mark.parametrize("columns", ["40", "120"])
@pytest.mark.parametrize("args,code", [
    (["--help"], 0), (["-h"], 0), (["--min-count", "abc", "--help"], 2),
    (["--help", "--min-count", "abc"], 0), (["--min-count", "0", "--help"], 0),
])
def test_min_count_help_contract(monkeypatch, capsysbinary, columns, args, code):
    import re

    description = ("minimum count (default: 1); exclude words with count < N, "
                   "keep count >= N; N must be >= 1; applied before top selection")

    def normalize(data):
        decoded = data.decode("utf-8")
        uncolored = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", decoded)
        return " ".join(uncolored.split())

    # Control deliberately splits a word with ANSI: whitespace-only handling fails.
    colored = ("mini\x1b[31mmum\x1b[0m count (default: 1);\n  exclude words with count < N, "
               "keep count >= N; N must be >= 1; applied before top selection").encode()
    assert normalize(colored) == description
    assert " ".join(colored.decode().split()) != description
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
        for old in ("filename", "--top", "--format", "--exclude FILE", "--exclude-short", "--version"):
            assert old in text
        assert b"must be >= 1\n" not in result.stderr
    else:
        assert result.stdout == b""
        assert result.stderr.splitlines()[-1] == (
            b"wordfreq: error: argument --min-count: invalid int value: 'abc'")
        assert b"minimum count (default: 1)" not in result.stderr
        assert b"Traceback" not in result.stderr


@pytest.mark.parametrize("version_first", [True, False])
@pytest.mark.parametrize("companion", [
    ["--min-count", "abc"], ["--min-count", "0"], ["--min-count"],
    ["--min-count", "abc", "--help"], ["missing.txt", "--min-count", "2"],
    ["missing.txt", "--min-count", "abc", "--exclude", "missing-exclusion.txt", "--exclude-short"],
])
def test_min_count_version_compatibility(tmp_path, monkeypatch, capsysbinary, companion, version_first):
    from wordfreq import __main__ as cli

    args = ["--version", *companion] if version_first else [*companion, "--version"]
    result = run_cli_bytes(*args)
    observed = _min_count_terminal_main(args, {"missing.txt", "missing-exclusion.txt"},
                                        monkeypatch, capsysbinary, version=True)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert observed == (0, b"wordfreq 0.1.0\n", b"")
    path = tmp_path / "--version"
    data = b"apple apple banana"
    path.write_bytes(data)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)

    def forbidden():
        raise AssertionError("terminated/nonexact version must not resolve metadata")

    with monkeypatch.context() as patcher:
        patcher.chdir(tmp_path)
        patcher.setattr(cli, "resolve_version", forbidden)
        for suffix, expected_code in ((["--", "--version"], 0), (["--v"], 2), (["--version=xyz"], 2)):
            argv = ["--min-count", "2", *suffix]
            result = run_cli_bytes(*argv, cwd=tmp_path, env=env)
            with pytest.raises(SystemExit) as caught:
                cli.main(argv)
            captured = capsysbinary.readouterr()
            assert (caught.value.code, captured.out, captured.err) == (
                result.returncode, result.stdout, result.stderr)
            assert result.returncode == expected_code
            if expected_code == 0:
                assert (result.stdout, result.stderr) == (b"2\tapple\n", b"")
            else:
                assert result.stdout == b""
                assert b"wordfreq: error:" in result.stderr
                assert b"Traceback" not in result.stderr
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format", ["text", "json"])
def test_short_input_failure_tracer(tmp_path, output_format):
    path = tmp_path / "invalid.txt"
    data = b"hello\xff"
    path.write_bytes(data)
    result = run_cli_bytes(path, "--exclude-short", "--format", output_format)
    assert result.returncode == 1
    assert result.stdout == b""
    assert os.fsencode(path) in result.stderr
    assert b"decode" in result.stderr
    assert b"Traceback" not in result.stderr
    assert len(result.stderr.splitlines()) == 1
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("case", [
    "no-file", "extra-file", "top-zero", "top-negative", "top-text", "format-xml",
    "short-value", "short-two-files", "missing-top-zero",
    "filename2-success", "filename2-missing", "filename2-permission-real",
    "filename2-permission-injected", "filename2-decode",
    "input-missing", "input-permission-real", "input-permission-injected", "input-decode",
    "exclude-missing", "exclude-permission-real", "exclude-permission-injected",
    "exclude-decode", "success-order",
])
def test_short_argument_and_input_matrix(tmp_path, monkeypatch, capsysbinary,
                                         output_format, case):
    import builtins
    from wordfreq import __main__ as cli, sources

    filename = "2" if case.startswith("filename2-") or case == "short-two-files" else "input.txt"
    path, exclusion = tmp_path / filename, tmp_path / "exclude.txt"
    input_data, exclusion_data = b"a 7 12 2026", b"12\n"
    path.write_bytes(input_data)
    exclusion.write_bytes(exclusion_data)
    argument_error = case in {
        "no-file", "extra-file", "top-zero", "top-negative", "top-text", "format-xml",
        "short-value", "short-two-files", "missing-top-zero",
    }
    uses_exclusion = argument_error or case.startswith("exclude-") or case == "success-order"
    options = ["--exclude", str(exclusion)] if uses_exclusion else []
    args = ["--exclude-short", filename, "--format", output_format, *options]
    reason = b""
    if argument_error:
        reason = {
            "no-file": b"filename", "extra-file": b"unrecognized arguments",
            "top-zero": b"--top must be >= 1", "top-negative": b"--top must be >= 1",
            "top-text": b"invalid int value", "format-xml": b"invalid choice",
            "short-value": b"ignored explicit argument", "short-two-files": b"unrecognized arguments",
            "missing-top-zero": b"--top must be >= 1",
        }[case]
        if case == "no-file":
            args.remove(filename)
        elif case in ("extra-file", "short-two-files"):
            args.append("file.txt")
        elif case == "short-value":
            args[0] = "--exclude-short=2"
        elif case == "format-xml":
            args[args.index(output_format)] = "xml"
        else:
            args.extend(["--top", {"top-zero": "0", "top-negative": "-1",
                                         "top-text": "abc", "missing-top-zero": "0"}[case]])
        if case == "missing-top-zero":
            args[1] = "missing.txt"
    target = exclusion if case.startswith("exclude-") else path
    if case.endswith("-missing"):
        target.unlink()
        reason = b"No such file"
    elif case.endswith("-decode"):
        if target == path:
            input_data = b"hello\xff"
        else:
            exclusion_data = b"\xff"
        target.write_bytes(b"hello\xff" if target == path else b"\xff")
        reason = b"decode"
    elif case.endswith("-permission-real"):
        target.chmod(0)
        reason = b"Permission denied"
    elif case.endswith("-permission-injected"):
        reason = b"injected permission denied"
    success = case in ("filename2-success", "success-order")
    expected_code = 0 if success else 2 if argument_error or case.startswith("exclude-") else 1
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    calls, forbidden_calls = [], []
    original_input, original_exclusion = cli.FileSource.read_text, cli.ExclusionFileSource.read_text
    original_stat, original_os_open, original_open = sources.os.stat, sources.os.open, builtins.open
    targets = {filename, str(path), str(exclusion), "missing.txt", "file.txt", "2"}

    def forbidden(*args, **kwargs):
        forbidden_calls.append(True)
        raise AssertionError("argument/acquisition failure must stop before forbidden boundary")

    def guarded_stat(name, *args, **kwargs):
        if not isinstance(name, int) and os.fspath(name) in targets:
            return forbidden(name, *args, **kwargs)
        return original_stat(name, *args, **kwargs)

    def guarded_open(name: str, *args, **kwargs):
        if os.fspath(name) in targets:
            return forbidden(name, *args, **kwargs)
        return original_os_open(name, *args, **kwargs)

    def guarded_text_open(name, *args, **kwargs):
        if not isinstance(name, int) and os.fspath(name) in targets:
            return forbidden(name, *args, **kwargs)
        return original_open(name, *args, **kwargs)

    def denied_open(name, *args, **kwargs):
        if not isinstance(name, int) and os.fspath(name) in (filename, str(target)):
            raise PermissionError("injected permission denied")
        return original_open(name, *args, **kwargs)

    def denied_os_open(name, *args, **kwargs):
        if os.fspath(name) == str(target):
            raise PermissionError("injected permission denied")
        return original_os_open(name, *args, **kwargs)

    def read_exclusion(source):
        assert calls == []
        calls.append("exclude")
        return original_exclusion(source)

    def read_input(source):
        assert calls == (["exclude"] if uses_exclusion else [])
        calls.append("input")
        return original_input(source)

    def assert_result(code, stdout, stderr):
        assert code == expected_code
        if success:
            expected = (b"1\t2026\n" if uses_exclusion else b"1\t12\n1\t2026\n")
            if output_format == "json":
                expected = (b'[{"word": "2026", "count": 1}]\n' if uses_exclusion else
                            b'[{"word": "12", "count": 1}, {"word": "2026", "count": 1}]\n')
            assert (stdout, stderr) == (expected, b"")
        else:
            assert stdout == b""
            assert reason in stderr
            assert b"Traceback" not in stderr
            if argument_error:
                assert b"wordfreq: error:" in stderr
                assert b"exclusion file:" not in stderr
            else:
                assert os.fsencode(str(exclusion) if case.startswith("exclude-") else filename) in stderr
                assert (b"exclusion file:" in stderr) == case.startswith("exclude-")

    try:
        if case.endswith("-permission-real") and os.access(target, os.R_OK):
            pytest.skip("current user bypasses chmod denial; separate injected permission control is mandatory")
        if case.endswith("-permission-injected"):
            code = '''
import builtins, os, sys
from wordfreq import sources, __main__ as cli
original_open, original_os_open = builtins.open, os.open
target = sys.argv[1]
def denied_open(name, *args, **kwargs):
    if not isinstance(name, int) and os.fspath(name) == target:
        raise PermissionError("injected permission denied")
    return original_open(name, *args, **kwargs)
def denied_os_open(name, *args, **kwargs):
    if os.fspath(name) == target:
        raise PermissionError("injected permission denied")
    return original_os_open(name, *args, **kwargs)
sources.open, sources.os.open = denied_open, denied_os_open
cli.main(sys.argv[2:])
'''
            selected = str(exclusion) if case.startswith("exclude-") else filename
            result = subprocess.run([sys.executable, "-c", code, selected, *args], cwd=tmp_path,
                                    env=env, capture_output=True, timeout=10)
        else:
            result = run_cli_bytes(*args, cwd=tmp_path, env=env)
        assert_result(result.returncode, result.stdout, result.stderr)
        with monkeypatch.context() as patcher:
            patcher.chdir(tmp_path)
            patcher.setattr(cli.FileSource, "read_text", forbidden if argument_error or
                            case.startswith("exclude-") else read_input)
            patcher.setattr(cli.ExclusionFileSource, "read_text",
                            forbidden if argument_error else read_exclusion)
            if argument_error:
                patcher.setattr(sources.os, "stat", guarded_stat)
                patcher.setattr(sources.os, "open", guarded_open)
                patcher.setattr(sources, "open", guarded_text_open, raising=False)
            elif case.endswith("-permission-injected"):
                patcher.setattr(sources, "open", denied_open, raising=False)
                patcher.setattr(sources.os, "open", denied_os_open)
            if not success:
                for name in ("iter_tokens", "filter_short_words", "count_words", "top_words",
                             "format_text", "format_json"):
                    patcher.setattr(cli, name, forbidden)
                if argument_error or case.startswith("exclude-"):
                    patcher.setattr(cli, "iter_exclusion_words", forbidden)
            with pytest.raises(SystemExit) as caught:
                cli.main(args)
        captured = capsysbinary.readouterr()
        assert_result(caught.value.code, captured.out, captured.err)
        assert (caught.value.code, captured.out, captured.err) == (
            result.returncode, result.stdout, result.stderr)
        assert calls == ([] if argument_error else ["exclude"] if case.startswith("exclude-")
                         else ["exclude", "input"] if uses_exclusion else ["input"])
        assert forbidden_calls == []
    finally:
        if case.endswith("-permission-real"):
            target.chmod(0o600)
    if path.exists():
        assert path.read_bytes() == input_data
    if exclusion.exists():
        assert exclusion.read_bytes() == exclusion_data


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("case", [
    "help-long", "help-short", "help-missing", "help-top-zero",
    "help-top-text", "help-format-xml", "help-short-value",
    "exact-file", "file-missing-value", "ambiguous-ex", "ambiguous-ex-file",
    "ambiguous-e", "ambiguous-exc", "ambiguous-excl", "ambiguous-exclu", "ambiguous-exclud",
    "full-short", "unique-short", "combined", "old-prefixes", "consecutive-main",
])
def test_short_help_and_alias_contract(tmp_path, monkeypatch, capsysbinary, output_format, case):
    import builtins
    from wordfreq import __main__ as cli, sources

    path, exclusion = tmp_path / "input.txt", tmp_path / "exclude.txt"
    input_data, exclusion_data = b"a a bb bb cc 7 2026", b"BB\n"
    path.write_bytes(input_data)
    exclusion.write_bytes(exclusion_data)
    help_args = {
        "help-long": ["--help"], "help-short": ["-h"],
        "help-missing": ["missing.txt", "--exclude-short", "--help"],
        "help-top-zero": ["missing.txt", "--exclude-short", "--top", "0", "--help"],
        "help-top-text": ["missing.txt", "--exclude-short", "--top", "abc", "--help"],
        "help-format-xml": ["missing.txt", "--exclude-short", "--format", "xml", "--help"],
        "help-short-value": ["missing.txt", "--exclude-short=2", "--help"],
    }
    alias_options = {
        "exact-file": ["--exclude", str(exclusion)], "file-missing-value": ["--exclude"],
        "ambiguous-ex": ["--ex"], "ambiguous-ex-file": ["--ex", str(exclusion)],
        "ambiguous-e": ["--e"], "ambiguous-exc": ["--exc"], "ambiguous-excl": ["--excl"],
        "ambiguous-exclu": ["--exclu"], "ambiguous-exclud": ["--exclud"],
        "full-short": ["--exclude-short"], "unique-short": ["--exclude-s"],
        "combined": ["--exclude-short", "--exclude", str(exclusion)],
        "old-prefixes": ["--exclude-s", "--to", "1", "--fo", output_format],
        "consecutive-main": [],
    }
    args = help_args[case] if case in help_args else [
        str(path), "--format", output_format, *alias_options[case]]
    help_success = case in ("help-long", "help-short", "help-missing", "help-top-zero")
    parse_failure = case in ("help-top-text", "help-format-xml", "help-short-value",
                             "file-missing-value") or case.startswith("ambiguous-")
    no_acquisition = help_success or parse_failure
    calls = []
    original_stat, original_os_open, original_open = sources.os.stat, sources.os.open, builtins.open
    targets = {str(path), str(exclusion), "missing.txt", ""}

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("help/invalid arguments must not resolve version or acquire files/pipeline")

    def guarded_stat(name, *args, **kwargs):
        if not isinstance(name, int) and os.fspath(name) in targets:
            return forbidden(name, *args, **kwargs)
        return original_stat(name, *args, **kwargs)

    def guarded_open(name: str, *args, **kwargs):
        if os.fspath(name) in targets:
            return forbidden(name, *args, **kwargs)
        return original_os_open(name, *args, **kwargs)

    def guarded_text_open(name, *args, **kwargs):
        if not isinstance(name, int) and os.fspath(name) in targets:
            return forbidden(name, *args, **kwargs)
        return original_open(name, *args, **kwargs)

    def expected_output(words):
        return ("".join(f"{count}\t{word}\n" for word, count in words).encode()
                if output_format == "text" else
                (json.dumps([{"word": word, "count": count} for word, count in words]) + "\n").encode())

    def assert_result(code, stdout, stderr):
        if help_success:
            assert (code, stderr) == (0, b"")
            text = " ".join(stdout.decode().split())
            for phrase in ("--exclude-short", "optionally exclude words", "shorter than 2 Unicode code points after normalization",
                           "same length condition to numbers"):
                assert phrase in text
            for existing in ("filename", "--top", "--format", "--exclude FILE", "--version"):
                assert existing in text
        elif parse_failure:
            assert (code, stdout) == (2, b"")
            assert b"wordfreq: error:" in stderr
            assert b"Traceback" not in stderr
            reason = (b"ambiguous option:" if case.startswith("ambiguous-") else
                      b"--exclude: expected one argument" if case == "file-missing-value" else
                      b"invalid int value" if case == "help-top-text" else
                      b"invalid choice" if case == "help-format-xml" else b"ignored explicit argument")
            assert reason in stderr
        else:
            words = ([("a", 2), ("2026", 1), ("7", 1), ("cc", 1)] if case == "exact-file" else
                     [("2026", 1), ("cc", 1)] if case == "combined" else
                     [("bb", 2)] if case == "old-prefixes" else
                     [("bb", 2), ("2026", 1), ("cc", 1)])
            assert (code, stdout, stderr) == (0, expected_output(words), b"")

    with monkeypatch.context() as patcher:
        patcher.setattr(cli, "resolve_version", forbidden)
        assert cli.build_parser().allow_abbrev is True
        if no_acquisition:
            for source in (cli.FileSource, cli.ExclusionFileSource):
                patcher.setattr(source, "read_text", forbidden)
            patcher.setattr(sources.os, "stat", guarded_stat)
            patcher.setattr(sources.os, "open", guarded_open)
            patcher.setattr(sources, "open", guarded_text_open, raising=False)
            for name in ("iter_exclusion_words", "iter_tokens", "filter_short_words", "count_words",
                         "top_words", "format_text", "format_json"):
                patcher.setattr(cli, name, forbidden)
        if case == "consecutive-main":
            # Same imported module, alternating modes: a previous switch cannot leak.
            for enabled in (False, True, False, True, False):
                argv = [str(path), "--format", output_format, *(["--exclude-short"] if enabled else [])]
                result = run_cli_bytes(*argv)
                with pytest.raises(SystemExit) as caught:
                    cli.main(argv)
                captured = capsysbinary.readouterr()
                words = ([("bb", 2), ("2026", 1), ("cc", 1)] if enabled else
                         [("a", 2), ("bb", 2), ("2026", 1), ("7", 1), ("cc", 1)])
                assert (result.returncode, result.stdout, result.stderr) == (0, expected_output(words), b"")
                assert (caught.value.code, captured.out, captured.err) == (0, expected_output(words), b"")
        else:
            result = run_cli_bytes(*args)
            assert_result(result.returncode, result.stdout, result.stderr)
            with pytest.raises(SystemExit) as caught:
                cli.main(args)
            captured = capsysbinary.readouterr()
            assert_result(caught.value.code, captured.out, captured.err)
            assert (caught.value.code, captured.out, captured.err) == (
                result.returncode, result.stdout, result.stderr)
    assert calls == []
    assert path.read_bytes() == input_data
    assert exclusion.read_bytes() == exclusion_data


@pytest.mark.parametrize("case", ["short", "short-value", "ambiguous", "file", "file-shortage", "combined"])
@pytest.mark.parametrize("version_first", [True, False])
def test_short_version_compatibility(tmp_path, monkeypatch, capsysbinary, case, version_first):
    from wordfreq import __main__ as cli

    companion = {
        "short": ["missing.txt", "--exclude-short"],
        "short-value": ["missing.txt", "--exclude-short=2"],
        "ambiguous": ["missing.txt", "--ex"],
        "file": ["missing.txt", "--exclude", "missing-exclusion.txt", "--exclude-short"],
        "file-shortage": ["missing.txt", "--exclude-short", "--exclude"],
        "combined": ["--exclude-short", "--exclude", "missing-exclusion.txt", "--top", "abc", "--help"],
    }[case]
    args = ["--version", *companion] if version_first else [*companion, "--version"]
    result = run_cli_bytes(*args)
    calls, versions = [], []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("exact version must precede parser/sources/short filtering/pipeline")

    def resolve():
        versions.append(True)
        return "0.1.0"

    with monkeypatch.context() as patcher:
        for source in (cli.FileSource, cli.ExclusionFileSource):
            patcher.setattr(source, "read_text", forbidden)
        for name in ("build_parser", "FileSource", "ExclusionFileSource", "iter_exclusion_words",
                     "iter_tokens", "filter_short_words", "count_words", "top_words", "format_text", "format_json"):
            patcher.setattr(cli, name, forbidden)
        patcher.setattr(cli, "resolve_version", resolve)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
    captured = capsysbinary.readouterr()
    assert (result.returncode, result.stdout, result.stderr) == (0, b"wordfreq 0.1.0\n", b"")
    assert (caught.value.code, captured.out, captured.err) == (0, b"wordfreq 0.1.0\n", b"")
    assert calls == []
    assert versions == [True]

    # After the first terminator --version is a filename, never a version action.
    path = tmp_path / "--version"
    data = b"a bb 2026"
    path.write_bytes(data)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    with monkeypatch.context() as patcher:
        patcher.chdir(tmp_path)
        patcher.setattr(cli, "resolve_version", forbidden)
        for suffix, code in ((["--version"], 0), (["--", "--version"], 2)):
            argv = ["--exclude-short", "--", *suffix]
            result = run_cli_bytes(*argv, cwd=tmp_path, env=env)
            with pytest.raises(SystemExit) as caught:
                cli.main(argv)
            captured = capsysbinary.readouterr()
            assert result.returncode == caught.value.code == code
            assert (captured.out, captured.err) == (result.stdout, result.stderr)
            if code == 0:
                assert (result.stdout, result.stderr) == (b"1\t2026\n1\tbb\n", b"")
            else:
                assert result.stdout == b""
                assert b"unrecognized arguments" in result.stderr
                assert b"Traceback" not in result.stderr
    assert calls == []
    assert versions == [True]
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format,use_exclusion,expected", [
    ("text", False, b"2\t2026\n2\tcat\n1\tan\n"),
    ("json", False,
     b'[{"word": "2026", "count": 2}, {"word": "cat", "count": 2}, '
     b'{"word": "an", "count": 1}]\n'),
    ("text", True, b"2\t2026\n1\tan\n"),
    ("json", True, b'[{"word": "2026", "count": 2}, {"word": "an", "count": 1}]\n'),
])
def test_short_tracer_outputs(tmp_path, output_format, use_exclusion, expected):
    path = tmp_path / "input.txt"
    exclusion = tmp_path / "exclude.txt"
    path.write_bytes(b"a I an cat cat 7 2026 2026")
    exclusion.write_bytes(b"CAT\n")
    options = ["--exclude", exclusion] if use_exclusion else []
    result = run_cli_bytes(path, "--exclude-short", "--format", output_format, *options)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == b"a I an cat cat 7 2026 2026"
    assert exclusion.read_bytes() == b"CAT\n"


def test_short_unicode_json_tracer(tmp_path):
    path = tmp_path / "input.txt"
    data = "\u0130 I".encode("utf-8")
    path.write_bytes(data)
    result = run_cli_bytes(path, "--exclude-short", "--format", "json")
    # Preserve both code points added by casefold; do not re-extract plain i.
    expected = b'[{"word": "i\\u0307", "count": 1}]\n'
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("text,enabled,text_bytes,json_bytes", [
    pytest.param("ß ﬁ SS FI", True, b"2\tfi\n2\tss\n",
                 b'[{"word": "fi", "count": 2}, {"word": "ss", "count": 2}]\n',
                 id="casefold-expansion"),
    pytest.param("\u0130 I", True, b"1\ti\xcc\x87\n",
                 b'[{"word": "i\\u0307", "count": 1}]\n', id="combining-dot"),
    pytest.param("é e\u0301", True, b"", b"[]\n", id="accent-boundary"),
    pytest.param("cafe\u0301s cafés", True, "1\tcafe\n1\tcafés\n".encode("utf-8"),
                 b'[{"word": "cafe", "count": 1}, {"word": "caf\\u00e9s", "count": 1}]\n',
                 id="interior-accent"),
    pytest.param("猫、犬 あ", True, b"", b"[]\n", id="single-cjk"),
    pytest.param("_ __ a_b", True, b"1\t__\n1\ta_b\n",
                 b'[{"word": "__", "count": 1}, {"word": "a_b", "count": 1}]\n',
                 id="underscores"),
    pytest.param("7 12 2026 2026 ２０２６ ١٢ ²", True,
                 "2\t2026\n1\t12\n1\t١٢\n1\t２０２６\n".encode("utf-8"),
                 b'[{"word": "2026", "count": 2}, {"word": "12", "count": 1}, '
                 b'{"word": "\\u0661\\u0662", "count": 1}, '
                 b'{"word": "\\uff12\\uff10\\uff12\\uff16", "count": 1}]\n',
                 id="numeric-scripts"),
    pytest.param("2026年 covid19 1_000 1,000 3.14", True,
                 "1\t000\n1\t14\n1\t1_000\n1\t2026年\n1\tcovid19\n".encode("utf-8"),
                 b'[{"word": "000", "count": 1}, {"word": "14", "count": 1}, '
                 b'{"word": "1_000", "count": 1}, {"word": "2026\\u5e74", "count": 1}, '
                 b'{"word": "covid19", "count": 1}]\n', id="numeric-fragments"),
    pytest.param("7 ² 2026", False, "1\t2026\n1\t7\n1\t²\n".encode("utf-8"),
                 b'[{"word": "2026", "count": 1}, {"word": "7", "count": 1}, '
                 b'{"word": "\\u00b2", "count": 1}]\n', id="numeric-omitted"),
])
def test_short_unicode_numeric_matrix(tmp_path, output_format, text, enabled,
                                      text_bytes, json_bytes):
    path = tmp_path / "input.txt"
    data = text.encode("utf-8")
    path.write_bytes(data)
    options = ["--exclude-short"] if enabled else []
    result = run_cli_bytes(path, *options, "--format", output_format)
    # Fixed independent bytes include counts, order, spelling and serialization.
    expected = text_bytes if output_format == "text" else json_bytes
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data


@pytest.mark.parametrize("data,options,expected", [
    pytest.param(b"bb aa 12", [], b"1\t12\n1\taa\n1\tbb\n", id="default-text"),
    pytest.param(b"bb aa 12", ["--format", "text"], b"1\t12\n1\taa\n1\tbb\n",
                 id="explicit-text"),
    pytest.param(b"bb aa 12", ["--format", "json"],
                 b'[{"word": "12", "count": 1}, {"word": "aa", "count": 1}, '
                 b'{"word": "bb", "count": 1}]\n', id="ordered-json"),
    pytest.param("２０２６ 2026年".encode("utf-8"), ["--format", "json"],
                 b'[{"word": "2026\\u5e74", "count": 1}, '
                 b'{"word": "\\uff12\\uff10\\uff12\\uff16", "count": 1}]\n',
                 id="non-ascii-json"),
    pytest.param(b"", ["--format", "text"], b"", id="empty-text"),
    pytest.param(b"", ["--format", "json"], b"[]\n", id="empty-json"),
    pytest.param(b",.! ;\t\n", ["--format", "text"], b"", id="separators-text"),
    pytest.param(b",.! ;\t\n", ["--format", "json"], b"[]\n", id="separators-json"),
    pytest.param(b"a 7", ["--format", "text"], b"", id="all-short-text"),
    pytest.param(b"a 7", ["--format", "json"], b"[]\n", id="all-short-json"),
])
def test_short_output_bytes_matrix(tmp_path, data, options, expected):
    path = tmp_path / "input.txt"
    path.write_bytes(data)
    result = run_cli_bytes(path, "--exclude-short", *options)
    # Compare the entire stream, including JSON spaces, ASCII escapes and LF.
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert path.read_bytes() == data


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("repetitions", [0, 1, 2], ids=["omitted", "once", "repeated"])
@pytest.mark.parametrize("use_exclusion", [False, True], ids=["no-file", "file"])
@pytest.mark.parametrize("case", ["boundary", "top-two", "default-ten"])
def test_short_option_and_top_contract(tmp_path, output_format, repetitions, use_exclusion, case):
    path = tmp_path / "input.txt"
    exclusion = tmp_path / "exclude.txt"
    if case == "boundary":
        data, excluded_data = b"a I an cat cat", b"CAT\n"
        pairs = ([("an", 1)] if use_exclusion else [("cat", 2), ("an", 1)])
        if not repetitions:
            pairs = ([("a", 1), ("an", 1), ("i", 1)] if use_exclusion else
                     [("cat", 2), ("a", 1), ("an", 1), ("i", 1)])
        extra = []
    elif case == "top-two":
        data, excluded_data = b"a a a bb bb cc", b"BB\n"
        pairs = ([("cc", 1)] if use_exclusion else [("bb", 2), ("cc", 1)])
        if not repetitions:
            pairs = ([("a", 3), ("cc", 1)] if use_exclusion else [("a", 3), ("bb", 2)])
        extra = ["--top", "2"]
    else:
        data = b"a a a a aa bb cc dd ee ff gg hh ii jj kk ll"
        excluded_data = b"AA\n"
        # Eleven/twelve eligible words prove the actual default limit of ten;
        # the frequent one-character word must not take a slot when enabled.
        eligible = (["bb", "cc", "dd", "ee", "ff", "gg", "hh", "ii", "jj", "kk", "ll"]
                    if use_exclusion else
                    ["aa", "bb", "cc", "dd", "ee", "ff", "gg", "hh", "ii", "jj", "kk", "ll"])
        pairs = ([(word, 1) for word in eligible[:10]] if repetitions else
                 [("a", 4), *[(word, 1) for word in eligible[:9]]])
        extra = []
    path.write_bytes(data)
    exclusion.write_bytes(excluded_data)
    options = ["--exclude-short"] * repetitions
    if use_exclusion:
        options.extend(["--exclude", exclusion])
    # Omit --format for text to exercise the real default, including default ten.
    if output_format == "json":
        options.extend(["--format", "json"])
    result = run_cli_bytes(path, *options, *extra)
    expected = ("".join(f"{count}\t{word}\n" for word, count in pairs) if output_format == "text"
                else json.dumps([{"word": word, "count": count} for word, count in pairs]) + "\n")
    assert (result.returncode, result.stdout, result.stderr) == (0, expected.encode(), b"")
    assert path.read_bytes() == data
    assert exclusion.read_bytes() == excluded_data


@pytest.mark.parametrize("data", [b"\xef", b"\xef\xbb"])
@pytest.mark.parametrize("output_format", ["text", "json"])
def test_exclude_incomplete_bom_is_decode_error(tmp_path, data, output_format):
    path = tmp_path / "input.txt"
    exclusion = tmp_path / "exclude.txt"
    path.write_bytes(b"apple pear")
    exclusion.write_bytes(data)
    result = run_cli_bytes(path, "--exclude", exclusion, "--format", output_format)
    assert result.returncode == 2
    assert result.stdout == b""
    assert b"exclusion file" in result.stderr
    assert os.fsencode(exclusion) in result.stderr
    assert b"decode" in result.stderr
    assert b"Traceback" not in result.stderr
    assert exclusion.read_bytes() == data
    assert path.read_bytes() == b"apple pear"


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


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("text,exclusion,top,pairs", [
    pytest.param("apple pear", " Apple \n \t\n # comment\n", None,
                 [("pear", 1)], id="lf"),
    pytest.param("apple pear", " Apple \r\n \t\r\n # comment\r\n", None,
                 [("pear", 1)], id="crlf"),
    pytest.param("Apple apple pear", "", None, [("apple", 2), ("pear", 1)], id="empty"),
    pytest.param("Apple apple pear", "\n \t\n # comment\n", None,
                 [("apple", 2), ("pear", 1)], id="comments-only"),
    pytest.param("apple pear", "\u3000Apple\u00a0\n", None, [("pear", 1)], id="unicode-strip"),
    pytest.param("apple pear", "\ufeff\u3000Apple\u00a0\n", None,
                 [("pear", 1)], id="bom-unicode-strip"),
    pytest.param("apple pear", "apple\rpear\n", None,
                 [("apple", 1), ("pear", 1)], id="interior-cr"),
    pytest.param("apple pear", "apple\u2028pear\n", None,
                 [("apple", 1), ("pear", 1)], id="interior-ls"),
    pytest.param("apple pear", "apple\u0085pear\n", None,
                 [("apple", 1), ("pear", 1)], id="interior-nel"),
    pytest.param("apple pear", "\rApple\r\n", None, [("pear", 1)], id="edge-cr"),
    pytest.param("apple pear", "\u2028Apple\u2028\n", None, [("pear", 1)], id="edge-ls"),
    pytest.param("apple pear", "\u0085Apple\u0085\n", None, [("pear", 1)], id="edge-nel"),
    pytest.param("apple pear", "pear\n\ufeffApple\n", None, [("apple", 1)], id="interior-bom"),
    pytest.param("apple pear", "\ufeff\ufeffApple\n", None,
                 [("apple", 1), ("pear", 1)], id="residual-bom"),
    pytest.param("don't e-mail two words apple", "don't\ne-mail\ntwo words\napple # memo\n",
                 None, [("apple", 1), ("don", 1), ("e", 1), ("mail", 1), ("t", 1),
                        ("two", 1), ("words", 1)], id="whole-lines"),
    pytest.param("Apple APPLE Straße STRASSE pear", "apple\nSTRASSE\nAPPLE\n", None,
                 [("pear", 1)], id="casefold-duplicates"),
    pytest.param("apple pineapple pear", "apple\np.*\n", None,
                 [("pear", 1), ("pineapple", 1)], id="literal-pattern"),
    pytest.param("café", "cafe\u0301\n", None, [("café", 1)], id="nfc-input-nfd-exclusion"),
    pytest.param("a a a b b c d", "a\n", 2, [("b", 2), ("c", 1)], id="top-after-exclusion"),
    pytest.param("a a b b c", "a\n", 2, [("b", 2), ("c", 1)], id="both-format-oracle"),
    pytest.param("Apple apple Straße STRASSE", "apple\nstrasse\n", None, [], id="all-excluded"),
    pytest.param("z z a b c d e f g h i j k l", "z\n", None,
                 [("a", 1), ("b", 1), ("c", 1), ("d", 1), ("e", 1), ("f", 1),
                  ("g", 1), ("h", 1), ("i", 1), ("j", 1)], id="default-ten-tied-order"),
])
def test_exclude_semantic_matrix(tmp_path, output_format, text, exclusion, top, pairs):
    path = tmp_path / "input.txt"
    excluded_path = tmp_path / "exclude.txt"
    input_bytes = text.encode("utf-8")
    exclusion_bytes = exclusion.encode("utf-8")
    path.write_bytes(input_bytes)
    excluded_path.write_bytes(exclusion_bytes)
    options = ["--format", output_format]
    if top is not None:
        options.extend(["--top", str(top)])
    result = run_cli_bytes(path, "--exclude", excluded_path, *options)
    # Independent fixed pair oracles above; never call the production formatter.
    expected = ("".join(f"{count}\t{word}\n" for word, count in pairs)
                if output_format == "text" else
                json.dumps([{"word": word, "count": count} for word, count in pairs],
                           ensure_ascii=True) + "\n")
    assert (result.returncode, result.stdout, result.stderr) == (0, expected.encode("utf-8"), b"")
    if exclusion in ("", "\n \t\n # comment\n"):
        baseline = run_cli_bytes(path, *options)
        assert (baseline.returncode, baseline.stdout, baseline.stderr) == (
            result.returncode, result.stdout, result.stderr
        )
    assert path.read_bytes() == input_bytes
    assert excluded_path.read_bytes() == exclusion_bytes


def test_version_source_tracer():
    result = run_cli_bytes("--version")
    assert result.stdout == b"wordfreq 0.1.0\n"
    assert result.stderr == b""
    assert result.returncode == 0


@pytest.mark.parametrize("kind", [
    "regular", "symlink", "broken", "directory", "fifo", "device", "socket",
])
@pytest.mark.parametrize("output_format", ["text", "json"])
def test_exclude_acquisition_matrix(tmp_path, monkeypatch, capsysbinary, kind, output_format):
    path = tmp_path / "input.txt"
    exclusion = tmp_path / "exclude.txt"
    input_data, exclusion_data = b"apple apple pear", b"\xef\xbb\xbfAPPLE\r\n"
    path.write_bytes(input_data)
    exclusion.write_bytes(exclusion_data)
    target = exclusion
    sock = None
    if kind == "symlink":
        target = tmp_path / "link"
        target.symlink_to(exclusion)
    elif kind == "broken":
        target = tmp_path / "broken"
        target.symlink_to(tmp_path / "absent")
    elif kind == "directory":
        target = tmp_path
    elif kind == "fifo":
        if not hasattr(os, "mkfifo"):
            pytest.skip("os.mkfifo unavailable; source mock-fifo remains covered")
        target = tmp_path / "fifo"
        os.mkfifo(target)
    elif kind == "device":
        target = Path("/dev/zero")
        if not target.exists() or not stat.S_ISCHR(target.stat().st_mode):
            pytest.skip("/dev/zero character device unavailable; source mock-char remains covered")
    elif kind == "socket":
        if not hasattr(socket, "AF_UNIX"):
            pytest.skip("Unix sockets unavailable; source mock-socket remains covered")
        target = tmp_path / "socket"
        sock = socket.socket(socket.AF_UNIX)
        with monkeypatch.context() as patcher:
            patcher.chdir(tmp_path)
            sock.bind(target.name)
    try:
        args = [str(path), "--exclude", str(target), "--format", output_format]
        if kind == "fifo":
            process = subprocess.Popen([sys.executable, "-m", "wordfreq", *args],
                                       cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                stdout, stderr = process.communicate(timeout=3)
                result = subprocess.CompletedProcess(process.args, process.returncode, stdout, stderr)
            finally:
                if process.poll() is None:
                    process.kill()
                process.wait(timeout=3)
        else:
            result = run_cli_bytes(*args)
        if kind in ("regular", "symlink"):
            expected = (b"1\tpear\n" if output_format == "text" else
                        b'[{"word": "pear", "count": 1}]\n')
            assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
        else:
            assert result.returncode == 2
            assert result.stdout == b""
            assert b"exclusion file" in result.stderr
            assert os.fsencode(target) in result.stderr
            reason = b"No such file" if kind == "broken" else b"not a regular file"
            assert reason in result.stderr
            assert b"Traceback" not in result.stderr
            from wordfreq import __main__ as cli

            downstream = []

            def forbidden(*args, **kwargs):
                downstream.append(True)
                raise AssertionError("special exclusion failure must stop before input/pipeline")

            with monkeypatch.context() as patcher:
                patcher.setattr(cli.FileSource, "read_text", forbidden)
                for name in ("iter_exclusion_words", "iter_tokens", "count_words", "top_words",
                             "format_text", "format_json"):
                    patcher.setattr(cli, name, forbidden)
                with pytest.raises(SystemExit) as caught:
                    cli.main(args)
            captured = capsysbinary.readouterr()
            assert (caught.value.code, captured.out, captured.err) == (
                2, b"", result.stderr
            )
            assert downstream == []
        assert path.read_bytes() == input_data
        assert exclusion.read_bytes() == exclusion_data
    finally:
        if sock is not None:
            sock.close()
        if kind in ("fifo", "socket"):
            target.unlink(missing_ok=True)


@pytest.mark.parametrize("case", [
    "exclude-missing", "directory", "permission-real", "permission-injected", "decode",
    "both-missing", "same-path", "same-path-without-exclude", "input-missing", "top-zero",
    "success-order",
])
def test_exclude_failure_order(tmp_path, monkeypatch, capsysbinary, case):
    from wordfreq import __main__ as cli, sources

    path = tmp_path / "input.txt"
    exclusion = tmp_path / "exclude.txt"
    input_data, exclusion_data = b"apple apple pear", b"apple\n"
    path.write_bytes(input_data)
    exclusion.write_bytes(exclusion_data)
    expected_code, reason = 2, b"No such file"
    if case == "exclude-missing":
        exclusion.unlink()
    elif case == "directory":
        exclusion.unlink()
        exclusion.mkdir()
        reason = b"not a regular file"
    elif case == "permission-real":
        exclusion.chmod(0)
        reason = b"Permission denied"
    elif case == "permission-injected":
        reason = b"injected permission denied"
    elif case == "decode":
        exclusion_data = b"\xff"
        exclusion.write_bytes(exclusion_data)
        reason = b"decode"
    elif case == "both-missing":
        path.unlink()
        exclusion.unlink()
    elif case in ("same-path", "same-path-without-exclude"):
        path.unlink()
        exclusion = path
        if case == "same-path-without-exclude":
            expected_code = 1
    elif case == "input-missing":
        path.unlink()
        expected_code = 1
    elif case == "top-zero":
        exclusion.unlink()
        reason = b"--top must be >= 1"
    else:
        expected_code, reason = 0, b""
    args = [str(path)]
    if case != "same-path-without-exclude":
        args.extend(["--exclude", str(exclusion)])
    if case == "top-zero":
        args.extend(["--top", "0"])
    calls, downstream, filesystem_calls = [], [], []
    original_exclusion, original_input = cli.ExclusionFileSource.read_text, cli.FileSource.read_text

    def read_exclusion(source):
        assert calls == []
        calls.append("exclude")
        return original_exclusion(source)

    def read_input(source):
        assert calls == ([] if case == "same-path-without-exclude" else ["exclude"])
        calls.append("input")
        return original_input(source)

    def forbidden_pipeline(*args, **kwargs):
        downstream.append(True)
        raise AssertionError("failed acquisition must not tokenize/count/format/output")

    def forbidden_io(*args, **kwargs):
        filesystem_calls.append(True)
        raise AssertionError("top validation must precede stat/open")

    original_stat, original_open = sources.os.stat, sources.os.open

    def guarded_stat(name, *args, **kwargs):
        if os.fspath(name) in (str(path), str(exclusion)):
            return forbidden_io(name, *args, **kwargs)
        return original_stat(name, *args, **kwargs)

    def guarded_open(name, *args, **kwargs):
        if os.fspath(name) in (str(path), str(exclusion)):
            return forbidden_io(name, *args, **kwargs)
        return original_open(name, *args, **kwargs)

    def denied_open(*args, **kwargs):
        raise PermissionError("injected permission denied")

    def assert_result(code, stdout, stderr):
        assert code == expected_code
        if expected_code == 0:
            assert (stdout, stderr) == (b"1\tpear\n", b"")
            return
        assert stdout == b""
        assert b"Traceback" not in stderr
        assert reason in stderr
        assert b"apple apple pear" not in stderr
        if case == "top-zero":
            assert b"exclusion file" not in stderr
        else:
            target = path if expected_code == 1 else exclusion
            assert os.fsencode(target) in stderr
            assert (b"exclusion file" in stderr) == (expected_code == 2)
            if case == "both-missing":
                assert os.fsencode(path) not in stderr

    try:
        if case == "permission-real" and os.access(exclusion, os.R_OK):
            pytest.skip("current user bypasses chmod denial; injected permission path is separate")
        if case == "permission-injected":
            code = '''
import sys
from wordfreq import sources, __main__ as cli
def denied(*args, **kwargs):
    raise PermissionError("injected permission denied")
sources.os.open = denied
cli.main(sys.argv[1:])
'''
            result = subprocess.run([sys.executable, "-c", code, *args], cwd=ROOT,
                                    capture_output=True, timeout=10)
        else:
            result = run_cli_bytes(*args)
        assert_result(result.returncode, result.stdout, result.stderr)
        # Real source methods remain active: only observe boundaries and forbid
        # reaching input/pure stages after errors. This also verifies actual order.
        with monkeypatch.context() as patcher:
            patcher.setattr(cli.ExclusionFileSource, "read_text", read_exclusion)
            patcher.setattr(cli.FileSource, "read_text", read_input)
            if expected_code != 0:
                for name in ("iter_tokens", "count_words", "top_words", "format_text", "format_json"):
                    patcher.setattr(cli, name, forbidden_pipeline)
            if expected_code == 2 and case != "top-zero":
                patcher.setattr(cli, "iter_exclusion_words", forbidden_pipeline)
            if case == "top-zero":
                patcher.setattr(sources.os, "stat", guarded_stat)
                patcher.setattr(sources.os, "open", guarded_open)
                patcher.setattr(sources, "open", forbidden_io, raising=False)
            elif case == "permission-injected":
                patcher.setattr(sources.os, "open", denied_open)
            with pytest.raises(SystemExit) as caught:
                cli.main(args)
        captured = capsysbinary.readouterr()
        assert_result(caught.value.code, captured.out, captured.err)
        expected_calls = ([] if case == "top-zero" else ["input"]
                          if case == "same-path-without-exclude" else ["exclude", "input"]
                          if case in ("input-missing", "success-order") else ["exclude"])
        assert calls == expected_calls
        assert downstream == []
        assert filesystem_calls == []
    finally:
        if case == "permission-real":
            exclusion.chmod(0o600)
    if path.is_file():
        assert path.read_bytes() == input_data
    if exclusion.is_file():
        assert exclusion.read_bytes() == exclusion_data


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("case", [
    "missing-first", "fifo-first", "decode-first", "valid-first", "empty-first",
    "dash", "hyphen", "missing-value", "option-value", "empty-equals", "empty-value",
])
def test_exclude_arguments_matrix(tmp_path, monkeypatch, capsysbinary, case, output_format):
    import builtins
    from wordfreq import __main__ as cli, sources

    path, last, previous = tmp_path / "input.txt", tmp_path / "last.txt", tmp_path / "previous"
    path.write_bytes(b"apple apple pear")
    last.write_bytes(b"APPLE\n")
    snapshots = {path: b"apple apple pear", last: b"APPLE\n"}
    options = ["--exclude", str(last)]
    if case.endswith("-first"):
        if case == "fifo-first":
            os.mkfifo(previous)
        elif case == "decode-first":
            previous.write_bytes(b"\xff")
            snapshots[previous] = b"\xff"
        elif case == "valid-first":
            previous.write_bytes(b"pear\n")
            snapshots[previous] = b"pear\n"
        options = ["--exclude", "" if case == "empty-first" else str(previous), *options]
    elif case in ("dash", "hyphen"):
        last = tmp_path / ("-" if case == "dash" else "-x.txt")
        last.write_bytes(b"APPLE\n")
        snapshots[last] = b"APPLE\n"
        options = ["--exclude", "-"] if case == "dash" else ["--exclude=-x.txt"]
    else:
        options = {"missing-value": ["--exclude"], "option-value": ["--exclude", "--top", "2"],
                   "empty-equals": ["--exclude="], "empty-value": ["--exclude", ""]}[case]
    invalid = case in ("missing-value", "option-value", "empty-equals", "empty-value")
    # Put the incomplete option last rather than accidentally supplying --format as its value.
    args = [str(path), "--format", output_format, *options]
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    process = subprocess.Popen([sys.executable, "-m", "wordfreq", *args], cwd=tmp_path,
                               env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE)
    try:
        # Keep stdin open while waiting: a mistaken stdin read would block and fail.
        process.wait(timeout=3)
        stdout, stderr = process.communicate(timeout=3)
        result = subprocess.CompletedProcess(process.args, process.returncode, stdout, stderr)
    finally:
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=3)
    calls, forbidden_calls = [], []
    original_stat, original_os_open, original_open = sources.os.stat, sources.os.open, builtins.open
    original_exclusion, original_input = cli.ExclusionFileSource.read_text, cli.FileSource.read_text

    def forbidden(*args, **kwargs):
        forbidden_calls.append(True)
        raise AssertionError("unselected file/invalid argv/stdin must not be acquired")

    def guard(function):
        def observed(name, *args, **kwargs):
            if not isinstance(name, int):
                target = os.fspath(name)
                if target in (str(previous), "") or invalid and target in (str(path), str(last)):
                    return forbidden(name, *args, **kwargs)
            return function(name, *args, **kwargs)
        return observed

    def read_exclusion(source):
        assert not invalid
        assert source._path == (last.name if case in ("dash", "hyphen") else str(last))
        calls.append("exclude")
        return original_exclusion(source)

    def read_input(source):
        assert not invalid
        assert calls == ["exclude"]
        calls.append("input")
        return original_input(source)

    class UnreadStdin:
        read = readline = readlines = forbidden

    with monkeypatch.context() as patcher:
        patcher.chdir(tmp_path)
        patcher.setattr(sys, "stdin", UnreadStdin())
        patcher.setattr(sources.os, "stat", guard(original_stat))
        patcher.setattr(sources.os, "open", guard(original_os_open))
        patcher.setattr(sources, "open", guard(original_open), raising=False)
        patcher.setattr(cli.ExclusionFileSource, "read_text", forbidden if invalid else read_exclusion)
        patcher.setattr(cli.FileSource, "read_text", forbidden if invalid else read_input)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (
        result.returncode, result.stdout, result.stderr
    )
    if invalid:
        assert result.returncode == 2
        assert result.stdout == b""
        assert b"wordfreq: error:" in result.stderr
        assert b"--exclude" in result.stderr
        assert b"Traceback" not in result.stderr
        assert calls == []
    else:
        expected = b"1\tpear\n" if output_format == "text" else b'[{"word": "pear", "count": 1}]\n'
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
        assert calls == ["exclude", "input"]
    assert forbidden_calls == []
    for target, data in snapshots.items():
        assert target.read_bytes() == data
    if case == "fifo-first":
        previous.unlink()


@pytest.mark.parametrize("args,code", [
    (["--help"], 0), (["-h"], 0),
    (["--exclude", "missing.txt", "--help"], 0),
    (["missing-input", "--exclude", "missing.txt", "--help"], 0),
    (["--exclude=", "--help"], 0),
    (["--exclude", "--help"], 2),
    (["missing-input", "--exclude", "--help"], 2),
])
def test_exclude_help_contract(monkeypatch, capsysbinary, args, code):
    from wordfreq import __main__ as cli, sources

    result = run_cli_bytes(*args)
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("help and FILE shortage must not acquire either file")

    original_stat = sources.os.stat

    def guarded_stat(name, *args, **kwargs):
        if os.fspath(name) in ("missing.txt", "missing-input", ""):
            return forbidden(name, *args, **kwargs)
        return original_stat(name, *args, **kwargs)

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
    if code == 0:
        assert result.stderr == b""
        text = " ".join(result.stdout.decode().split())
        for phrase in ("--exclude FILE", "exclude matching words", "UTF-8", "one entry per line",
                       "blank lines", "comments starting with #", "Unicode surrounding whitespace",
                       "whole entries by casefold exact match", "Omitted: no exclusions",
                       "Repeated: last FILE only", "--version"):
            assert phrase in text
    else:
        assert result.stdout == b""
        assert b"--exclude: expected one argument" in result.stderr
        assert b"Traceback" not in result.stderr


@pytest.mark.parametrize("companion", [
    ["--exclude", "missing.txt"], ["--exclude"], ["--exclude="], ["--exclude", ""],
    ["missing-input", "--exclude", "input.fifo", "--top", "0"],
    ["--exclude", "--help"], ["--exclude", "first", "--exclude", "last"],
])
@pytest.mark.parametrize("version_first", [True, False])
def test_exclude_version_compatibility(monkeypatch, capsysbinary, companion, version_first):
    from wordfreq import __main__ as cli

    args = ["--version", *companion] if version_first else [*companion, "--version"]
    result = run_cli_bytes(*args)
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("version must bypass exclusion construction/read and parser")

    with monkeypatch.context() as patcher:
        for source in (cli.ExclusionFileSource, cli.FileSource):
            patcher.setattr(source, "read_text", forbidden)
        for name in ("ExclusionFileSource", "FileSource", "build_parser", "iter_exclusion_words",
                     "iter_tokens", "count_words", "top_words", "format_text", "format_json"):
            patcher.setattr(cli, name, forbidden)
        with pytest.raises(SystemExit) as caught:
            cli.main(args)
    captured = capsysbinary.readouterr()
    assert (caught.value.code, captured.out, captured.err) == (0, b"wordfreq 0.1.0\n", b"")
    assert (result.returncode, result.stdout, result.stderr) == (0, b"wordfreq 0.1.0\n", b"")
    assert calls == []


# Every incomplete long spelling, plus unsupported valued/short spellings.
VERSION_NONEXACT = ["--v", "--ve", "--ver", "--vers", "--versi", "--versio",
                    "--version=xyz", "--version=", "-V"]
VERSION_COMPANIONS = [
    ["--help"], ["-h"], ["input.txt", "--top", "2", "--format", "json"],
    ["--top", "abc"], ["--top", "0"], ["--format", "xml"],
    ["--top"], ["--format"], ["--unknown"], ["a", "b"],
    *[[token] for token in VERSION_NONEXACT],
]


@pytest.mark.parametrize("companion", VERSION_COMPANIONS)
@pytest.mark.parametrize("version_first", [True, False])
def test_version_precedes_all_other_arguments(tmp_path, companion, version_first):
    (tmp_path / "input.txt").write_text("apple apple bee", encoding="utf-8")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    args = ["--version", *companion] if version_first else [*companion, "--version"]
    result = run_cli_bytes(*args, cwd=tmp_path, env=env)
    assert result.stdout == b"wordfreq 0.1.0\n"
    assert result.stderr == b""
    assert result.returncode == 0


@pytest.mark.parametrize("token", VERSION_NONEXACT)
@pytest.mark.parametrize("with_filename", [False, True])
def test_version_nonexact_is_usage_error(tmp_path, token, with_filename):
    path = tmp_path / "input.txt"
    path.write_text("apple", encoding="utf-8")
    args = [str(path), token] if with_filename else [token]
    result = run_cli_bytes(*args)
    assert result.stdout == b""
    assert b"wordfreq: error:" in result.stderr
    assert b"Traceback" not in result.stderr
    assert result.returncode == 2


@pytest.mark.parametrize("args", [
    ["--version", "--version"], ["--version", "--", "--help"],
    ["--version", "--", "--version"],
])
def test_version_duplicate_and_before_terminator(args):
    result = run_cli_bytes(*args)
    assert result.stdout == b"wordfreq 0.1.0\n"
    assert result.stderr == b""
    assert result.returncode == 0


@pytest.mark.parametrize("suffix", [["--version"], ["--", "--version"]])
def test_version_after_first_terminator_is_filename(tmp_path, suffix):
    path = tmp_path / "--version"
    path.write_text("Apple apple bee", encoding="utf-8")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    result = run_cli_bytes("--", *suffix, cwd=tmp_path, env=env)
    assert result.stdout == (b"2\tapple\n1\tbee\n" if len(suffix) == 1 else b"")
    assert result.returncode == (0 if len(suffix) == 1 else 2)
    if len(suffix) == 1:
        assert result.stderr == b""
    else:
        assert b"wordfreq: error:" in result.stderr
    assert path.read_text(encoding="utf-8") == "Apple apple bee"


@pytest.mark.parametrize("kind", ["missing", "unreadable", "directory"])
@pytest.mark.parametrize("version_first", [True, False])
def test_version_does_not_acquire_real_input(tmp_path, kind, version_first):
    path = tmp_path / kind
    if kind == "unreadable":
        path.write_text("secret", encoding="utf-8")
        path.chmod(0)
    elif kind == "directory":
        path.mkdir()
    try:
        args = ["--version", path] if version_first else [path, "--version"]
        result = run_cli_bytes(*args)
        assert result.stdout == b"wordfreq 0.1.0\n"
        assert result.stderr == b""
        assert result.returncode == 0
    finally:
        if kind == "unreadable":
            path.chmod(0o600)


@pytest.mark.parametrize("version_first", [True, False])
def test_version_fifo_never_waits_for_writer(tmp_path, version_first):
    fifo = tmp_path / "input.fifo"
    os.mkfifo(fifo)
    args = ["--version", str(fifo)] if version_first else [str(fifo), "--version"]
    process = subprocess.Popen([sys.executable, "-m", "wordfreq", *args],
                               cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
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


@pytest.mark.parametrize("companion", VERSION_COMPANIONS)
@pytest.mark.parametrize("version_first", [True, False])
def test_version_bypasses_parser_input_and_pipeline(monkeypatch, capsysbinary,
                                                       companion, version_first):
    from wordfreq import __main__ as cli

    calls = []

    def forbidden(*args, **kwargs):
        calls.append((args, kwargs))
        raise AssertionError("version must not construct parser, acquire input, or aggregate")

    monkeypatch.setattr(cli.FileSource, "read_text", forbidden)
    for name in ["FileSource", "build_parser", "iter_tokens", "count_words", "top_words",
                 "format_text", "format_json"]:
        monkeypatch.setattr(cli, name, forbidden)
    versions = []

    def resolve():
        versions.append(True)
        return "0.1.0"

    monkeypatch.setattr(cli, "resolve_version", resolve)
    args = ["--version", *companion] if version_first else [*companion, "--version"]
    with pytest.raises(SystemExit) as caught:
        cli.main(args)
    captured = capsysbinary.readouterr()
    assert captured.out == b"wordfreq 0.1.0\n"
    assert captured.err == b""
    assert caught.value.code == 0
    assert calls == []
    assert versions == [True]


@pytest.mark.parametrize("boundary", ["construction", "read_text"])
def test_version_input_permission_error_injection(monkeypatch, capsysbinary, boundary):
    from wordfreq import __main__ as cli

    calls = []

    def denied(*args, **kwargs):
        calls.append(True)
        raise PermissionError("input permission denied")

    if boundary == "construction":
        monkeypatch.setattr(cli, "FileSource", denied)
    else:
        monkeypatch.setattr(cli.FileSource, "read_text", denied)
    monkeypatch.setattr(cli, "resolve_version", lambda: "0.1.0")
    with pytest.raises(SystemExit) as caught:
        cli.main(["unreadable", "--version"])
    captured = capsysbinary.readouterr()
    assert captured.out == b"wordfreq 0.1.0\n"
    assert captured.err == b""
    assert caught.value.code == 0
    assert calls == []


def test_version_input_and_parser_prohibition_in_bounded_child():
    code = '''
import sys
from wordfreq import __main__ as cli

def forbidden(*args, **kwargs):
    raise AssertionError("forbidden version side effect")

cli.FileSource.read_text = forbidden
for name in ("FileSource", "build_parser", "iter_tokens", "count_words", "top_words",
             "format_text", "format_json"):
    setattr(cli, name, forbidden)
cli.resolve_version = lambda: "0.1.0"
cli.main(sys.argv[1:])
'''
    for args in (["--version", "input.fifo", "--top", "abc", "-h"],
                 ["input.fifo", "--top", "abc", "-h", "--version"]):
        result = subprocess.run([sys.executable, "-c", code, *args], cwd=ROOT,
                                capture_output=True, timeout=10)
        assert result.stdout == b"wordfreq 0.1.0\n"
        assert result.stderr == b""
        assert result.returncode == 0


def test_explicit_empty_argv_does_not_reuse_sys_version(monkeypatch, capsys):
    from wordfreq import __main__ as cli

    def forbidden():
        raise AssertionError("empty argv must not acquire version")

    monkeypatch.setattr(sys, "argv", ["wordfreq", "--version"])
    monkeypatch.setattr(cli, "resolve_version", forbidden)
    with pytest.raises(SystemExit) as caught:
        cli.main([])
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "filename" in captured.err
    assert caught.value.code == 2


@pytest.mark.parametrize("option", ["--help", "-h"])
def test_help_documents_version_and_existing_options(option):
    result = run_cli_bytes(option)
    assert result.stderr == b""
    assert result.returncode == 0
    help_text = result.stdout.decode("utf-8").lower()
    for name in ["filename", "--top", "--format", "--version"]:
        assert name in help_text
    version_description = help_text[help_text.rfind("--version"):]
    assert "version" in version_description
    assert "exit" in version_description
    assert "show" in version_description or "display" in version_description


def test_build_parser_does_not_acquire_version(monkeypatch):
    from wordfreq import __main__ as cli

    def forbidden():
        raise AssertionError("parser construction must not acquire version")

    monkeypatch.setattr(cli, "resolve_version", forbidden)
    parser = cli.build_parser()
    assert "--version" in parser.format_help()
    assert parser.allow_abbrev is True


@pytest.mark.parametrize("args,expected", [
    (["--help"], None), (["-h"], None),
    ([], "2\tapple\n1\tbee\n"),
    (["--format", "json"], '[{"word": "apple", "count": 2}, {"word": "bee", "count": 1}]\n'),
])
def test_help_and_normal_pipeline_do_not_acquire_version(tmp_path, monkeypatch,
                                                         capsys, args, expected):
    from wordfreq import __main__ as cli

    path = tmp_path / "input.txt"
    path.write_text("apple apple bee", encoding="utf-8")
    calls = []

    def forbidden():
        calls.append(True)
        raise AssertionError("non-version path must not acquire version")

    monkeypatch.setattr(cli, "resolve_version", forbidden)
    argv = args if expected is None else [str(path), *args]
    with pytest.raises(SystemExit) as caught:
        cli.main(argv)
    captured = capsys.readouterr()
    assert captured.err == ""
    assert caught.value.code == 0
    assert calls == []
    if expected is None:
        assert "--version" in captured.out
        assert "filename" in captured.out
    elif args:
        assert json.loads(captured.out) == json.loads(expected)
    else:
        assert captured.out == expected


@pytest.mark.parametrize("args", [["--help"], ["-h"], [], ["--format", "json"]])
@pytest.mark.parametrize("definition", [None, b"[project"])
def test_help_and_normal_pipeline_ignore_invalid_source_version(tmp_path, args, definition):
    root = tmp_path / "source"
    shutil.copytree(ROOT / "wordfreq", root / "wordfreq",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if definition is not None:
        (root / "pyproject.toml").write_bytes(definition)
    path = root / "input.txt"
    path.write_text("apple apple bee", encoding="utf-8")
    help_requested = args in (["--help"], ["-h"])
    argv = args if help_requested else [str(path), *args]
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    result = run_cli_bytes(*argv, cwd=root, env=env)
    assert result.stderr == b""
    assert result.returncode == 0
    if help_requested:
        assert b"--version" in result.stdout
        assert b"filename" in result.stdout
    elif args:
        assert json.loads(result.stdout) == [{"word": "apple", "count": 2},
                                             {"word": "bee", "count": 1}]
    else:
        assert result.stdout == b"2\tapple\n1\tbee\n"
    assert path.read_text(encoding="utf-8") == "apple apple bee"
    if definition is not None:
        assert (root / "pyproject.toml").read_bytes() == definition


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


def test_default_text_normalizes_sorts_and_limits_to_ten(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("Zoo APPLE apple zoo Hello hello HELLO one, two. one b c d e f g h", encoding="utf-8")
    result = run_cli(path)
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert result.stdout == "3\thello\n2\tapple\n2\tone\n2\tzoo\n1\tb\n1\tc\n1\td\n1\te\n1\tf\n1\tg\n"


def test_top_three_selects_three_sorted_words(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("zoo apple apple bee cat", encoding="utf-8")
    result = run_cli(path, "--top", "3")
    assert result.returncode == 0, result.stderr
    assert result.stdout == "2\tapple\n1\tbee\n1\tcat\n"
    assert result.stderr == ""


def test_top_zero_is_usage_error_before_input_read(tmp_path):
    result = run_cli(tmp_path / "missing", "--top", "0")
    assert result.returncode == 2
    assert result.stdout == ""
    assert "--top must be >= 1" in result.stderr
    assert "Traceback" not in result.stderr


def test_json_is_machine_readable_in_frequency_then_word_order(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("Zoo zoo Apple apple Straße STRASSE 日本語", encoding="utf-8")
    result = run_cli(path, "--format", "json", "--top", "3")
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert json.loads(result.stdout) == [
        {"word": "apple", "count": 2},
        {"word": "strasse", "count": 2},
        {"word": "zoo", "count": 2},
    ]
    assert result.stdout.endswith("\n")
    assert len(result.stdout.splitlines()) == 1


def test_missing_file_is_single_line_error_without_traceback(tmp_path):
    result = run_cli(tmp_path / "missing")
    assert result.returncode == 1
    assert result.stdout == ""
    assert len(result.stderr.splitlines()) == 1
    assert "missing" in result.stderr
    assert "Traceback" not in result.stderr


def test_top_three_outputs_all_when_fewer_words_exist(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("zoo apple apple", encoding="utf-8")
    result = run_cli(path, "--top", "3")
    assert (result.returncode, result.stdout, result.stderr) == (0, "2\tapple\n1\tzoo\n", "")


def test_top_one_is_smallest_allowed_limit(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("zoo apple apple", encoding="utf-8")
    result = run_cli(path, "--top", "1")
    assert (result.returncode, result.stdout, result.stderr) == (0, "2\tapple\n", "")


@pytest.mark.parametrize("options", [("--top", "abc"), ("--top=-1",), ("--top", "-1")])
def test_invalid_top_is_usage_error(tmp_path, options):
    result = run_cli(tmp_path / "missing", *options)
    assert result.returncode == 2
    assert result.stdout == ""
    assert "wordfreq: error:" in result.stderr
    assert "Traceback" not in result.stderr


def test_invalid_format_is_usage_error(tmp_path):
    result = run_cli(tmp_path / "missing", "--format", "xml")
    assert result.returncode == 2
    assert result.stdout == ""
    assert "invalid choice" in result.stderr
    assert "Traceback" not in result.stderr


def test_no_file_is_usage_error():
    result = run_cli()
    assert result.returncode == 2
    assert result.stdout == ""
    assert "filename" in result.stderr
    assert "Traceback" not in result.stderr


def test_two_files_are_usage_error(tmp_path):
    result = run_cli(tmp_path / "first", tmp_path / "second")
    assert result.returncode == 2
    assert result.stdout == ""
    assert "unrecognized arguments" in result.stderr
    assert "Traceback" not in result.stderr


def test_invalid_utf8_is_single_line_input_error(tmp_path):
    path = tmp_path / "invalid.txt"
    path.write_bytes(b"hello\xff")
    result = run_cli(path)
    assert result.returncode == 1
    assert result.stdout == ""
    assert len(result.stderr.splitlines()) == 1
    assert "Traceback" not in result.stderr


def test_unopenable_directory_is_single_line_input_error(tmp_path):
    result = run_cli(tmp_path)
    assert result.returncode == 1
    assert result.stdout == ""
    assert len(result.stderr.splitlines()) == 1
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("output_format,expected", [("text", ""), ("json", "[]\n")])
def test_empty_file_is_success(tmp_path, output_format, expected):
    path = tmp_path / "empty.txt"
    path.write_bytes(b"")
    result = run_cli(path, "--format", output_format)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, "")


def test_explicit_text_format_matches_default(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("hello HELLO world", encoding="utf-8")
    result = run_cli(path, "--format", "text")
    assert (result.returncode, result.stdout, result.stderr) == (0, "2\thello\n1\tworld\n", "")


def test_cli_leaves_input_and_git_worktree_unchanged(tmp_path):
    # A cold package in its own repo prevents earlier tests from hiding writes.
    repo = tmp_path / "repo"
    repo.mkdir()
    shutil.copytree(ROOT / "wordfreq", repo / "wordfreq",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if (ROOT / ".gitignore").exists():
        shutil.copy2(ROOT / ".gitignore", repo / ".gitignore")
    subprocess.run(["git", "init", "--quiet", str(repo)], check=True)
    # Track the baseline so content changes show up, not just new paths.
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    path = inputs / "input.txt"
    content = b"hello HELLO world"
    path.write_bytes(content)
    env = os.environ.copy()
    env.pop("PYTHONDONTWRITEBYTECODE", None)
    before = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo, capture_output=True, check=True).stdout
    result = subprocess.run(
        [sys.executable, "-m", "wordfreq", str(path)], cwd=repo,
        env=env, capture_output=True, text=True, timeout=10,
    )
    after = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo, capture_output=True, check=True).stdout
    assert result.returncode == 0
    assert result.stderr == ""
    assert path.read_bytes() == content
    assert list(inputs.iterdir()) == [path]
    assert after == before


def test_package_declares_only_development_dependencies():
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert config["project"]["name"] == "wordfreq"
    assert config["project"]["dependencies"] == []
    assert config["project"]["optional-dependencies"] == {"dev": ["pytest"]}
    assert config["build-system"]["build-backend"] == "setuptools.build_meta"
    assert config["tool"]["setuptools"]["packages"] == ["wordfreq"]


@pytest.mark.parametrize("output_format,expected", [
    ("text", b"1\tpear\n"),
    ("json", b'[{"word": "pear", "count": 1}]\n'),
])
def test_readme_exclude_example(tmp_path, output_format, expected):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "## 使い方" in readme
    assert "```sh\n" in readme
    example = readme.split("```sh\n", 1)[1].split("```", 1)[0]
    assert "apple apple pear" in example
    assert "APPLE" in example
    command = "python3 -m wordfreq input.txt --exclude exclude.txt --top 2"
    assert command in example
    assert "1\\tpear\\n" in readme
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    result = subprocess.run(
        ["sh", "-c", example], cwd=tmp_path, env=env,
        capture_output=True, timeout=10,
    )
    assert (result.returncode, result.stdout, result.stderr) == (0, b"1\tpear\n", b"")
    assert (tmp_path / "input.txt").read_bytes() == b"apple apple pear\n"
    assert (tmp_path / "exclude.txt").read_bytes() == b"APPLE\n"
    result = run_cli_bytes("input.txt", "--exclude", "exclude.txt", "--top", "2",
                           "--format", output_format, cwd=tmp_path, env=env)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
    assert (tmp_path / "input.txt").read_bytes() == b"apple apple pear\n"
    assert (tmp_path / "exclude.txt").read_bytes() == b"APPLE\n"


@pytest.mark.parametrize("contract,phrases", [
    ("encoding-bom", ["UTF-8", "BOM（U+FEFF）は1つだけ", "二重BOMの2つ目や途中のBOMは保持"]),
    ("unicode-strip", ["Unicode空白", "str.strip()", "U+3000", "U+00A0"]),
    ("line-boundaries", ["行境界はLFとCRLFだけ", "単独CR、U+2028、U+0085は行内では分割しません"]),
    ("empty-comments", ["1行1語（1項目）", "空白だけの行", "`#` で始まるコメント行は無視"]),
    ("casefold", ["casefold()", "完全一致", "Straße", "STRASSE", "重複項目は結果に影響しません"]),
    ("normalization", ["NFC/NFD変換はしません", "café", "café"]),
    ("whole-lines", ["行全体を1項目", "インラインコメント除去、部分一致、正規表現解釈はしません",
                     "don't", "e-mail", "two words", "apple # memo", "警告やエラーも出しません"]),
    ("omitted-empty", ["省略すると除外なし", "空またはコメントだけ", "指定なしと同じ結果"]),
    ("last-only", ["最後のFILEだけ", "前の指定は検査も読込もせず、併合しません"]),
    ("top-order", ["除外してから計数", "上位選択", "件数降順", "casefold済みの語の昇順"]),
    ("empty-output", ["textは標準出力が空", "jsonは `[]` と末尾改行", "終了コード0"]),
    ("regular-symlink", ["通常ファイルへのシンボリックリンク", "FIFOやデバイス", "開いて待機・内容読み取りをせず拒否"]),
    ("special-names", ["--exclude -", "標準入力ではありません", "--exclude=-x.txt"]),
    ("missing-empty-file", ["末尾の `--exclude`", "--exclude=", '--exclude ""', "ファイルを検査せず"]),
    ("help-precedence", ["--exclude missing.txt --help", "存在確認せず", "--exclude --help",
                         "引数エラーを優先", "ファイル取得なし"]),
    ("acquisition-order", ["空FILEの検証後", "除外ファイル、入力ファイルの順", "--top 0", "不存在より優先"]),
    ("failures", ["権限不足、不正UTF-8", "指定パス・原因", "終了コード2", "終了コード1",
                  "同一の不存在パス", "標準出力とトレースバックは出しません"]),
])
def test_readme_exclude_contract_inventory(contract, phrases):
    # A loss-detection inventory, NOT approval of prose meaning or human acceptance.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for phrase in phrases:
        assert phrase in readme, (contract, phrase)


def test_readme_runs_as_json_from_repository_without_installation():
    result = run_cli(ROOT / "README.md", "--format", "json")
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert isinstance(json.loads(result.stdout), list)


@pytest.mark.parametrize("definition", [None, b"", b"[project", b'[project]\nname="wordfreq"',
    b'[project]\nname="wordfreq"\nversion=""',
    b'[project]\nname="wordfreq"\nversion="1"\ndynamic=["version"]',
    b'[project]\nname="wordfreq"\nversion="1"\ndynamic="other"',
    b'[project]\nname="wordfreq"\nversion="secret\\nINJECTED"'])
def test_version_acquisition_failure_is_private_single_line(tmp_path, definition):
    root = tmp_path / "source"
    shutil.copytree(ROOT / "wordfreq", root / "wordfreq",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if definition is not None:
        (root / "pyproject.toml").write_bytes(definition)
    result = run_cli_bytes("--version", cwd=root)
    assert result.stdout == b""
    assert result.stderr == b"wordfreq: unable to obtain version\n"
    assert result.returncode == 1


def test_version_owner_missing_record_cannot_use_nearby_toml(tmp_path):
    root = tmp_path / "source"
    shutil.copytree(ROOT / "wordfreq", root / "wordfreq",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copy2(ROOT / "pyproject.toml", root / "pyproject.toml")
    info = root / "wordfreq-99.dist-info"
    info.mkdir()
    (info / "METADATA").write_text("Metadata-Version: 2.1\nName: wordfreq\nVersion: 99\n", encoding="utf-8")
    result = run_cli_bytes("--version", cwd=root)
    assert result.stdout == b""
    assert result.stderr == b"wordfreq: unable to obtain version\n"
    assert result.returncode == 1
