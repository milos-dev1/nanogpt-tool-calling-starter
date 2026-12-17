"""Simple local text statistics tool."""


def text_stats(text: str) -> dict[str, int]:
    """Return character, word, and line counts for supplied text."""
    return {
        "characters": len(text),
        "words": len(text.split()),
        "lines": len(text.splitlines()) or (1 if text else 0),
    }
