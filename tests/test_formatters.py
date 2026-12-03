"""Pure text and JSON output contracts."""
import importlib
import importlib.util
import json
import inspect

import pytest


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("pairs,total,percentages", [
    ([("apple", 3)], 6, ["50.00"]),
    ([("rare", 1)], 32, ["3.13"]),
    ([("rare", 1), ("boundary", 201)], 20000, ["0.01", "1.01"]),
    ([("rare", 1)], 20001, ["0.00"]),
    ([("apple", 3)], 3, ["100.00"]),
    ([("z", 1), ("a", 1), ("m", 1)], 3, ["33.33", "33.33", "33.33"]),
    ([('日本語"\\\n', 1), ("apple", 2)], 3, ["33.33", "66.67"]),
])
def test_percent_formatter_contract(output_format, pairs, total, percentages, monkeypatch):
    from wordfreq import formatters

    formatter = getattr(formatters, "format_" + output_format)
    assert "total" in inspect.signature(formatter).parameters, "keyword-only total API is required"
    assert inspect.signature(formatter).parameters["total"].kind is inspect.Parameter.KEYWORD_ONLY
    with pytest.raises(TypeError):
        formatter(pairs, total)
    snapshot = pairs.copy()
    legacy = formatter(pairs)
    assert formatter(pairs, total=None) == legacy
    if output_format == "text":
        assert legacy == "".join(f"{count}\t{word}\n" for word, count in snapshot)
    else:
        assert json.loads(legacy) == [{"word": w, "count": c} for w, c in snapshot]
    calls = []
    original = formatters._percentage_hundredths

    def observe(count, denominator):
        calls.append((count, denominator))
        return original(count, denominator)

    monkeypatch.setattr(formatters, "_percentage_hundredths", observe)
    output = formatter(pairs, total=total)
    assert calls == [(count, total) for _, count in snapshot]
    assert pairs == snapshot
    if output_format == "text":
        assert output == "".join(f"{count}\t{p}%\t{word}\n"
                                 for (word, count), p in zip(snapshot, percentages))
    else:
        assert output.isascii()
        assert output.endswith("\n") and output.count("\n") == 1
        items = json.loads(output)
        assert [(item["word"], item["count"]) for item in items] == snapshot
        assert [item["percentage"] for item in items] == [float(p) for p in percentages]
        for item in items:
            assert list(item) == ["word", "count", "percentage"]
            assert type(item["word"]) is str
            assert type(item["count"]) is int
            assert type(item["percentage"]) in (int, float)
            assert 0 <= item["percentage"] <= 100
        if "日本語" in snapshot[0][0]:
            assert "\\u65e5" in output


@pytest.mark.parametrize("count,total,expected", [
    (0, 32, 0), (1, 32, 313), (201, 20000, 101), (1, 20000, 1),
    (1, 20001, 0), (1, 1, 10000), (1, 3, 3333),
    (10**100, 32 * 10**100, 313),
    (201 * 10**400, 20000 * 10**400, 101),
    (10**400, 20000 * 10**400 + 1, 0),
    (10**400, 10**400, 10000),
])
def test_percent_rounding_helper(count, total, expected):
    from wordfreq.formatters import _percentage_hundredths

    result = _percentage_hundredths(count, total)
    assert type(result) is int
    assert result == expected


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("total", [0, 6])
def test_percent_empty_without_helper(monkeypatch, output_format, total):
    from wordfreq import formatters

    calls = []

    def forbidden(*args):
        calls.append(args)
        raise AssertionError("empty pairs must not divide")

    monkeypatch.setattr(formatters, "_percentage_hundredths", forbidden)
    pairs = []
    formatter = getattr(formatters, "format_" + output_format)
    assert formatter(pairs, total=total) == ("" if output_format == "text" else "[]\n")
    assert calls == [] and pairs == []


def test_format_text_count_tab_word_lines():
    assert importlib.util.find_spec("wordfreq.formatters") is not None, "formatting module is required"
    from wordfreq.formatters import format_text

    pairs = [("hello", 3), ("world", 1)]
    assert format_text(pairs) == "3\thello\n1\tworld\n"
    assert pairs == [("hello", 3), ("world", 1)]
    assert format_text([]) == ""
    assert format_text([("日本語", 1)]) == "1\t日本語\n"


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


def test_format_json_empty_array_has_one_newline():
    from wordfreq.formatters import format_json

    assert format_json([]) == "[]\n"
    assert json.loads(format_json([])) == []


def test_format_json_escapes_unicode_and_round_trips():
    from wordfreq.formatters import format_json

    word = '日本語"\\\n'
    output = format_json([(word, 3)])
    assert "\\u65e5" in output
    assert output.isascii()
    assert output.count("\n") == 1
    assert json.loads(output) == [{"word": word, "count": 3}]
