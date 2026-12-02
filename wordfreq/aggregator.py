"""Pure frequency counting, independent of input and output."""
from collections import Counter
from collections.abc import Iterable
from typing import AbstractSet


def count_words(
    tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()
) -> Counter[str]:
    """Count tokens not exactly present in the normalized exclusion set."""
    return Counter(token for token in tokens if token not in excluded)


def top_words(counts: Counter[str], n: int) -> list[tuple[str, int]]:
    """Return up to n pairs by descending count, then ascending word."""
    return sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]
