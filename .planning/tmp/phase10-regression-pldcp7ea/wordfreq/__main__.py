"""Command-line argument parsing and component composition."""
import argparse
import errno
import os
import sys

from .aggregator import count_words, filter_counts, filter_short_words, order_words, top_words
from .formatters import format_json, format_text
from .sources import ExclusionFileSource, FileSource, InputError
from .tokenizer import iter_exclusion_words, iter_tokens
from .versioning import resolve_version, VersionError


def _has_version(argv: list[str]) -> bool:
    for token in argv:
        if token == "--":
            break
        if token == "--version":
            return True
    return False


def _emit_version(version: str) -> None:
    pending = memoryview(f"wordfreq {version}\n".encode("utf-8"))
    stream = sys.stdout.buffer
    while pending:
        written = stream.write(pending)
        if not isinstance(written, int) or not 0 < written <= len(pending):
            raise OSError("stdout made no write progress")
        pending = pending[written:]
    # Flush the public stream too: a replacement wrapper can fail independently
    # of its binary buffer. Writes stay binary, so newline translation is bypassed.
    sys.stdout.flush()


def _quiet_failed_stdout() -> None:
    # Real stdout can retain buffered bytes after EPIPE. Redirect its descriptor
    # before interpreter shutdown retries the flush; do not alter injected fds.
    stream = sys.stdout
    try:
        if stream is sys.__stdout__:
            with open(os.devnull, "wb") as sink:
                os.dup2(sink.fileno(), stream.fileno())
            # Redirection repairs fd-backed buffers, not every wrapper's flush.
            # Remove both shutdown references even when dup2 succeeded.
    except Exception:
        pass
    sys.stdout = None
    if stream is sys.__stdout__:
        sys.__stdout__ = None
    try:
        stream.close()
    except Exception:
        pass


def _version_diagnostic(message: str) -> None:
    try:
        sys.stderr.write(message + "\n")
        sys.stderr.flush()
    except Exception:
        # A failed diagnostic stream must not replace the specified exit code.
        stream = sys.stderr
        sys.stderr = None
        if stream is sys.__stderr__:
            sys.__stderr__ = None
        try:
            stream.close()
        except Exception:
            pass


class _PercentArgumentParser(argparse.ArgumentParser):
    """Keep legacy abbreviations while requiring the complete percent flag."""

    def _get_option_tuples(self, option_string):
        return [candidate for candidate in super()._get_option_tuples(option_string)
                if "--percent" not in candidate[0].option_strings]


def build_parser() -> argparse.ArgumentParser:
    # Version selection belongs to the exact-token scan, not argparse actions.
    # Document it statically without introducing a new abbreviation candidate.
    parser = _PercentArgumentParser(
        prog="wordfreq", epilog="--version: show the version and exit."
    )
    parser.add_argument("filename")
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument(
        "--min-count", type=int, default=1, metavar="N",
        help=("minimum count (default: 1); exclude words with count < N, "
              "keep count >= N; N must be >= 1; applied before top selection"),
    )
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument(
        "--sort", choices=["count", "word"], default="count",
        help=("result order (default: count); count: descending count then ascending word; "
              "word: lexicographic order; applied after top selection"),
    )
    parser.add_argument(
        "--exclude", metavar="FILE", default=None,
        help=("exclude matching words using a UTF-8 file, one entry per line; "
              "ignore blank lines and comments starting with # after trimming "
              "Unicode surrounding whitespace; compare whole entries by casefold "
              "exact match. Omitted: no exclusions. Repeated: last FILE only."),
    )
    parser.add_argument(
        "--exclude-short", action="store_true", default=False,
        help=("optionally exclude words shorter than 2 Unicode code points after "
              "normalization; apply the same length condition to numbers. "
              "Omitted: no length exclusions."),
    )
    parser.add_argument(
        "--percent", action="store_true", default=False,
        help=("show percentage (%%) of all counted word occurrences, rounded to "
              "2 decimal places, in text and json; omitted: keep existing output"),
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if _has_version(argv):
        try:
            version = resolve_version()
        except VersionError:
            _version_diagnostic("wordfreq: unable to obtain version")
            sys.exit(1)
        try:
            _emit_version(version)
        except Exception as error:
            _quiet_failed_stdout()
            if not (isinstance(error, BrokenPipeError)
                    or isinstance(error, OSError) and error.errno == errno.EPIPE):
                _version_diagnostic("wordfreq: unable to output version")
            sys.exit(1)
        sys.exit(0)
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be >= 1")
    if args.min_count < 1:
        parser.error("--min-count must be >= 1")
    if args.exclude == "":
        parser.error("--exclude requires a non-empty FILE")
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
    total = sum(counts.values()) if args.percent else None
    pairs = top_words(filter_counts(counts, args.min_count), args.top)
    pairs = order_words(pairs, args.sort)
    formatter = format_json if args.format == "json" else format_text
    output = formatter(pairs, total=total) if args.percent else formatter(pairs)
    sys.stdout.write(output)
    sys.exit(0)


if __name__ == "__main__":
    main()
