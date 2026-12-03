"""Pure frequency counting, independent of input and output."""
from collections import Counter
from collections.abc import Iterable, Iterator
from typing import AbstractSet


def filter_short_words(tokens: Iterable[str]) -> Iterator[str]:
    """Yield normalized tokens of at least two code points, unchanged."""
    for token in tokens:
        if len(token) >= 2:
            yield token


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


def order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]:
    """Copy selected pairs, ordering by word only when requested."""
    if mode == "word":
        return sorted(pairs, key=lambda pair: pair[0])
    return list(pairs)
