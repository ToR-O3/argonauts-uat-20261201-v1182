"""Standalone frequency aggregation contracts; no input source involved."""
from collections import Counter
import importlib
import importlib.util

import pytest


@pytest.mark.parametrize("tokens,excluded,expected", [
    pytest.param(["apple", "apple", "pear"], {"apple"}, {"pear": 1}, id="exact"),
    pytest.param(["apple", "pineapple", "pear"], {"apple", "p.*"},
                 {"pineapple": 1, "pear": 1}, id="no-pattern-or-substring"),
    pytest.param(["apple", "pear"], {"APPLE"}, {"apple": 1, "pear": 1},
                 id="no-exclusion-recasefold"),
    pytest.param(["APPLE", "apple"], {"apple"}, {"APPLE": 1}, id="no-token-recasefold"),
    pytest.param(["café"], {"cafe\u0301"}, {"café": 1}, id="no-unicode-normalization"),
    pytest.param(["don", "t", "e", "mail", "two", "words", "apple"],
                 {"don't", "e-mail", "two words", "apple # memo"},
                 {"don": 1, "t": 1, "e": 1, "mail": 1, "two": 1, "words": 1,
                  "apple": 1}, id="whole-line-items"),
    pytest.param(["apple", "pear"], {"apple\rpear", "apple\u2028pear", "apple\u0085pear"},
                 {"apple": 1, "pear": 1}, id="interior-non-lf"),
    pytest.param(["apple", "pear"], {"\ufeffapple", "pear"}, {"apple": 1}, id="bom-preserved"),
    pytest.param(["apple", "pear"], {"apple", "pear"}, {}, id="all-excluded"),
    pytest.param([], {"apple"}, {}, id="empty-input"),
    pytest.param(["apple", "apple", "pear"], set(), {"apple": 2, "pear": 1}, id="empty-set"),
])
def test_excluded_count_contract(tokens, excluded, expected):
    from wordfreq.aggregator import count_words, top_words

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

    source = OnceIterable()
    original = excluded.copy()
    result = count_words(source, excluded)
    assert isinstance(result, Counter)
    assert result == Counter(expected)
    assert source.iterations == 1
    assert source.yielded == tokens
    assert excluded == original
    assert count_words(iter(tokens)) == Counter(tokens)  # original one-argument API
    assert top_words(count_words(iter("a a a b b c d".split()), {"a"}), 2) == [
        ("b", 2), ("c", 1)
    ]


@pytest.mark.parametrize("set_type", [set, frozenset], ids=["set", "frozenset"])
def test_excluded_count_isolation(set_type):
    from wordfreq.aggregator import count_words, top_words

    tokens = ["apple", "apple", "pear", "plum"]
    first = set_type({"apple"})
    other = set_type({"pear"})
    snapshots = (first.copy(), other.copy(), tokens.copy())
    result = count_words(iter(tokens), first)
    assert result == Counter({"pear": 1, "plum": 1})
    saved = result.copy()
    assert count_words(iter(tokens)) == Counter({"apple": 2, "pear": 1, "plum": 1})
    assert count_words(iter(tokens), other) == Counter({"apple": 2, "plum": 1})
    assert count_words(iter(tokens), first) == saved
    assert result == saved
    assert first == snapshots[0]
    assert other == snapshots[1]
    assert tokens == snapshots[2]
    assert top_words(result, 1) == [("pear", 1)]
    assert result == saved
    # Mutating a caller-owned set between calls must not hit a stale cache.
    if isinstance(first, set):
        first.clear()
        first.add("plum")
        assert count_words(iter(tokens), first) == Counter({"apple": 2, "pear": 1})
        assert first == {"plum"}
        assert result == saved


@pytest.mark.parametrize("tokens,expected", [
    ([], []),
    (["", "a", "an", "cat"], ["an", "cat"]),
    (["7", "12", "2026", "2026"], ["12", "2026", "2026"]),
    (["cat", "an", "cat", "a", "an"], ["cat", "an", "cat", "an"]),
    (["ß", "SS", "i\u0307", "e\u0301", "é"], ["SS", "i\u0307", "e\u0301"]),
    (["A", "CAT", "__", "a_b"], ["CAT", "__", "a_b"]),
])
def test_short_filter_contract(tokens, expected):
    from wordfreq.aggregator import filter_short_words

    snapshot = tokens.copy()
    result = filter_short_words(tokens)
    assert iter(result) is result
    assert list(result) == expected
    assert list(result) == []
    assert tokens == snapshot


def test_short_filter_lazy_once():
    from wordfreq.aggregator import filter_short_words

    tokens = ["", "a", "an", "b", "cat", "cat", "7"]

    class OnceShortIterable:
        def __init__(self):
            self.iterations = 0
            self.yielded = []

        def __iter__(self):
            self.iterations += 1
            assert self.iterations == 1, "short filtering must scan only once"
            for token in tokens:
                self.yielded.append(token)
                yield token

    source = OnceShortIterable()
    result = filter_short_words(source)
    assert iter(result) is result
    assert source.yielded == []
    assert source.iterations == 0
    assert next(result) == "an"
    assert source.yielded == ["", "a", "an"]
    assert next(result) == "cat"
    assert source.yielded == ["", "a", "an", "b", "cat"]
    assert list(result) == ["cat"]
    assert source.yielded == tokens
    assert source.iterations == 1
    assert list(result) == []
    assert source.iterations == 1


def test_short_filter_purity_and_isolation(monkeypatch, capsys):
    import builtins
    import io
    from wordfreq.aggregator import filter_short_words

    first = ["a", "CAT", "CAT", "an"]
    second = ["7", "2026", "i\u0307", "ß"]
    snapshots = (first.copy(), second.copy())
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("short filtering must not perform I/O")

    # Only the actual filter creation/consumption interval forbids I/O.
    with monkeypatch.context() as patcher:
        patcher.setattr(builtins, "open", forbidden)
        patcher.setattr(io, "open", forbidden)
        patcher.setattr(builtins, "input", forbidden)
        patcher.setattr(builtins, "print", forbidden)
        left = filter_short_words(first)
        right = filter_short_words(second)
        assert next(left) == "CAT"
        assert next(right) == "2026"
        assert next(left) == "CAT"
        assert next(right) == "i\u0307"
        assert list(left) == ["an"]
        assert list(right) == []
        assert list(filter_short_words(first)) == ["CAT", "CAT", "an"]
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "")
    assert calls == []
    assert (first, second) == snapshots


def test_min_count_filter_boundary():
    from wordfreq import aggregator

    assert callable(getattr(aggregator, "filter_counts", None)), "filter_counts is required"
    counts = Counter({"apple": 3, "banana": 2, "cherry": 1})
    snapshot = counts.copy()
    result = aggregator.filter_counts(counts, 2)
    assert isinstance(result, Counter)
    assert result == Counter({"apple": 3, "banana": 2})
    assert result is not counts
    assert counts == snapshot


@pytest.mark.parametrize("values,threshold,expected", [
    ({"below": 1, "equal": 2, "above": 3}, 2, {"equal": 2, "above": 3}),
    ({"apple": 3, "banana": 1}, 1, {"apple": 3, "banana": 1}),
    ({}, 2, {}),
    ({"apple": 1, "banana": 2}, 3, {}),
    ({"below": 10**100 - 1, "equal": 10**100, "above": 10**100 + 1},
     10**100, {"equal": 10**100, "above": 10**100 + 1}),
])
def test_min_count_filter_contract(values, threshold, expected):
    from wordfreq.aggregator import filter_counts

    counts = Counter(values)
    snapshot = counts.copy()
    result = filter_counts(counts, threshold)
    assert isinstance(result, Counter)
    assert result is not counts
    assert dict(result) == expected
    assert counts == snapshot
    result["caller-mutation"] = 17
    assert counts == snapshot


def test_min_count_filter_purity_isolation(monkeypatch, capsys):
    import builtins
    import io
    import sys
    from wordfreq.aggregator import filter_counts

    first, second = Counter({"apple": 3, "banana": 2}), Counter({"pear": 1, "plum": 4})
    snapshots = first.copy(), second.copy()
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("frequency filtering must not perform I/O")

    with monkeypatch.context() as patcher:
        patcher.setattr(builtins, "open", forbidden)
        patcher.setattr(io, "open", forbidden)
        patcher.setattr(builtins, "input", forbidden)
        patcher.setattr(builtins, "print", forbidden)
        patcher.setattr(sys.stdout, "write", forbidden)
        left = filter_counts(first, 2)
        right = filter_counts(second, 4)
        assert left == snapshots[0] and left is not first
        assert right == Counter({"plum": 4}) and right is not second
        assert filter_counts(first, 4) == Counter()
        assert filter_counts(second, 1) == snapshots[1]
        assert filter_counts(first, 2) == left
        assert (first, second) == snapshots
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "")
    assert calls == []


def test_count_words_counts_an_iterator():
    assert importlib.util.find_spec("wordfreq.aggregator") is not None, "aggregation module is required"
    from wordfreq.aggregator import count_words

    result = count_words(iter(["hello", "world", "hello"]))
    assert isinstance(result, Counter)
    assert result == Counter({"hello": 2, "world": 1})
    assert count_words(iter([])) == Counter()


def test_top_words_sorts_frequency_then_word():
    aggregator = importlib.import_module("wordfreq.aggregator")
    assert callable(getattr(aggregator, "top_words", None)), "top_words is required"
    counts = Counter({"zoo": 5, "rare": 1, "middle": 3, "apple": 5})
    original = counts.copy()
    assert aggregator.top_words(counts, 3) == [("apple", 5), ("zoo", 5), ("middle", 3)]
    assert counts == original


def test_top_words_handles_result_limits_and_empty_input():
    from wordfreq.aggregator import top_words

    counts = Counter({"zoo": 5, "apple": 5})
    assert top_words(counts, 10) == [("apple", 5), ("zoo", 5)]
    assert top_words(counts, 2) == [("apple", 5), ("zoo", 5)]
    assert top_words(counts, 1) == [("apple", 5)]
    assert top_words(Counter(), 10) == []


@pytest.mark.parametrize("mode,expected", [
    ("count", [("z", 1), ("a", 3), ("b", 2)]),
    ("word", [("a", 3), ("b", 2), ("z", 1)]),
])
def test_order_words_contract(mode, expected):
    from wordfreq import aggregator

    order = getattr(aggregator, "order_words", None)
    assert callable(order), "order_words is required"
    pairs = [("z", 1), ("a", 3), ("b", 2)]
    snapshot = pairs.copy()
    result = order(pairs, mode)
    assert isinstance(result, list) and result is not pairs
    assert result == expected
    assert pairs == snapshot


@pytest.mark.parametrize("mode", ["count", "word"])
@pytest.mark.parametrize("pairs,word_order", [
    ([], []),
    ([("only", 9)], [("only", 9)]),
    ([("z", 1), ("a", 5), ("b", 2), ("a", 5)],
     [("a", 5), ("a", 5), ("b", 2), ("z", 1)]),
    ([("é", 2), ("2", 3), ("_a", 4), ("10", 1), ("z", 7), ("e\u0301", 8)],
     [("10", 1), ("2", 3), ("_a", 4), ("e\u0301", 8), ("z", 7), ("é", 2)]),
    ([("z", 10**100), ("a", 10**100 + 1)], [("a", 10**100 + 1), ("z", 10**100)]),
])
def test_order_words_purity_isolation(monkeypatch, capsys, mode, pairs, word_order):
    import builtins
    import io
    import sys
    from wordfreq.aggregator import order_words

    snapshot = pairs.copy()
    counts = Counter(dict(pairs))
    count_snapshot = counts.copy()
    other = [("unrelated", 17)]
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("ordering must not perform I/O")

    with monkeypatch.context() as patcher:
        for owner, name in ((builtins, "open"), (io, "open"), (builtins, "input"),
                            (builtins, "print"), (sys.stdout, "write"), (sys.stderr, "write")):
            patcher.setattr(owner, name, forbidden)
        result = order_words(pairs, mode)
        again = order_words(pairs, mode)
        assert type(result) is list and result is not pairs and again is not result
        assert result == (word_order if mode == "word" else snapshot)
        assert Counter(result) == Counter(snapshot)
        assert order_words(other, mode) == [("unrelated", 17)]
        result.append(("caller", 42))
        assert pairs == snapshot
        assert again == (word_order if mode == "word" else snapshot)
        assert counts == count_snapshot
        assert order_words(pairs, mode) == again
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "") and calls == []
    assert other == [("unrelated", 17)]


def test_top_words_preserves_large_integer_counts():
    from wordfreq.aggregator import top_words

    huge = 10**100
    assert top_words(Counter({"zoo": huge, "apple": huge + 1}), 2) == [
        ("apple", huge + 1), ("zoo", huge)
    ]
