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


def test_top_words_preserves_large_integer_counts():
    from wordfreq.aggregator import top_words

    huge = 10**100
    assert top_words(Counter({"zoo": huge, "apple": huge + 1}), 2) == [
        ("apple", huge + 1), ("zoo", huge)
    ]
