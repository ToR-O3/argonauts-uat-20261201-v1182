"""Composition across the text-source boundary, without CLI coupling."""
import ast
from pathlib import Path

import pytest

from wordfreq.aggregator import count_words
from wordfreq.sources import FileSource, TextSource
from wordfreq.tokenizer import iter_tokens


@pytest.mark.parametrize("set_type", [set, frozenset], ids=["set", "frozenset"])
def test_exclusion_pipeline_purity(monkeypatch, set_type):
    from wordfreq.aggregator import top_words
    from wordfreq.formatters import format_json, format_text
    from wordfreq.sources import ExclusionFileSource
    from wordfreq.tokenizer import iter_exclusion_words

    calls = []

    def forbidden(source):
        calls.append(source)
        raise AssertionError("pure value pipeline must not acquire either file")

    monkeypatch.setattr(FileSource, "read_text", forbidden)
    monkeypatch.setattr(ExclusionFileSource, "read_text", forbidden)
    excluded = set_type(iter_exclusion_words(" APPLE\n # comment\n"))
    original_excluded = excluded.copy()
    counts = count_words(iter_tokens("Apple apple pear pear plum"), excluded)
    assert counts == {"pear": 2, "plum": 1}
    original_counts = counts.copy()
    pairs = top_words(counts, 10)
    assert pairs == [("pear", 2), ("plum", 1)]
    original_pairs = pairs.copy()
    assert format_text(pairs) == "2\tpear\n1\tplum\n"
    assert format_json(pairs) == '[{"word": "pear", "count": 2}, {"word": "plum", "count": 1}]\n'
    assert excluded == original_excluded
    assert counts == original_counts
    assert pairs == original_pairs
    assert calls == []


def test_exclusion_sources_cross_each_value_boundary_once(tmp_path, monkeypatch):
    from wordfreq.sources import ExclusionFileSource
    from wordfreq.tokenizer import iter_exclusion_words

    class FakeSource:
        def __init__(self, text):
            self.text = text
            self.reads = 0

        def read_text(self) -> str:
            self.reads += 1
            return self.text

    fake_input: TextSource = FakeSource("Apple apple pear")
    fake_exclusion: TextSource = FakeSource("APPLE\n")
    excluded = iter_exclusion_words(fake_exclusion.read_text())
    assert count_words(iter_tokens(fake_input.read_text()), excluded) == {"pear": 1}
    assert (fake_input.reads, fake_exclusion.reads) == (1, 1)

    input_path = tmp_path / "input.txt"
    exclusion_path = tmp_path / "exclude.txt"
    input_path.write_bytes(b"Apple apple pear")
    exclusion_path.write_bytes(b"APPLE\n")
    calls = []

    def observe(original):
        def spy(source):
            calls.append(source)
            return original(source)
        return spy

    monkeypatch.setattr(FileSource, "read_text", observe(FileSource.read_text))
    monkeypatch.setattr(ExclusionFileSource, "read_text", observe(ExclusionFileSource.read_text))
    source: TextSource = FileSource(str(input_path))
    exclusion: TextSource = ExclusionFileSource(str(exclusion_path))
    excluded = iter_exclusion_words(exclusion.read_text())
    assert count_words(iter_tokens(source.read_text()), excluded) == {"pear": 1}
    assert calls == [exclusion, source]
    assert input_path.read_bytes() == b"Apple apple pear"
    assert exclusion_path.read_bytes() == b"APPLE\n"


@pytest.mark.parametrize("leaf", ["sources", "tokenizer", "aggregator", "formatters"])
def test_exclusion_leaf_import_independence(leaf):
    # Composition in this test is not permission for production leaf imports.
    path = Path(__file__).resolve().parents[1] / "wordfreq" / f"{leaf}.py"
    imports = [node for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
               if isinstance(node, (ast.Import, ast.ImportFrom))]
    for node in imports:
        if isinstance(node, ast.ImportFrom):
            assert node.level == 0
            assert (node.module or "").split(".")[0] != "wordfreq"
        else:
            assert all(alias.name.split(".")[0] != "wordfreq" for alias in node.names)


def test_aggregation_does_not_acquire_files(monkeypatch):
    calls = []
    original = FileSource.read_text

    def spy(source):
        calls.append(source)
        return original(source)

    monkeypatch.setattr(FileSource, "read_text", spy)
    assert count_words(iter_tokens("Hello hello WORLD")) == {"hello": 2, "world": 1}
    assert calls == []


def test_fake_source_supplies_equivalent_text():
    class FakeSource:
        def read_text(self) -> str:
            return "Hello hello WORLD"

    source: TextSource = FakeSource()
    assert count_words(iter_tokens(source.read_text())) == {"hello": 2, "world": 1}


def test_file_boundary_is_crossed_exactly_once(tmp_path, monkeypatch):
    path = tmp_path / "input.txt"
    path.write_text("Hello hello WORLD", encoding="utf-8")
    calls = []
    original = FileSource.read_text

    def spy(source):
        calls.append(source)
        return original(source)

    monkeypatch.setattr(FileSource, "read_text", spy)
    source: TextSource = FileSource(str(path))
    assert count_words(iter_tokens(source.read_text())) == {"hello": 2, "world": 1}
    assert calls == [source]
