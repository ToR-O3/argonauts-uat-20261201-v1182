"""Pure output formatting; callers own writing and exit decisions."""
import json


def _percentage_hundredths(count: int, total: int) -> int:
    """Return percentage hundredths using exact nonnegative half-up rounding."""
    return (20000 * count + total) // (2 * total)


def format_text(pairs: list[tuple[str, int]], *, total: int | None = None) -> str:
    """Format count-first lines, optionally with a percentage middle column."""
    if total is None:
        return "".join(f"{count}\t{word}\n" for word, count in pairs)
    lines = []
    for word, count in pairs:
        q = _percentage_hundredths(count, total)
        lines.append(f"{count}\t{q // 100}.{q % 100:02d}%\t{word}\n")
    return "".join(lines)


def format_json(pairs: list[tuple[str, int]], *, total: int | None = None) -> str:
    """Format ordered objects as one ASCII-safe JSON line."""
    if total is None:
        items = [{"word": word, "count": count} for word, count in pairs]
    else:
        items = [{"word": word, "count": count,
                  "percentage": _percentage_hundredths(count, total) / 100}
                 for word, count in pairs]
    return json.dumps(items, ensure_ascii=True) + "\n"
