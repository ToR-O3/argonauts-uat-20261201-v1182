"""Token extraction and case-insensitive normalization."""

import re
from collections.abc import Callable, Iterator

_WORD_RE = re.compile(r"\w+", re.UNICODE)


def default_tokenizer(text: str) -> list[str]:
    """Extract maximal Unicode word-character sequences."""
    return _WORD_RE.findall(text)


def _normalize(word: str) -> str:
    return word.casefold()


def iter_tokens(
    text: str, tokenizer: Callable[[str], list[str]] = default_tokenizer
) -> Iterator[str]:
    """Yield normalized tokens in their input order."""
    return (_normalize(token) for token in tokenizer(text))


def iter_exclusion_words(text: str) -> frozenset[str]:
    """Normalize whole LF-delimited entries, ignoring blank/comment lines."""
    lines = (line.strip() for line in text.split("\n"))
    return frozenset(_normalize(line) for line in lines
                     if line and not line.startswith("#"))
