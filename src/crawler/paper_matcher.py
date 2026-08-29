import re
import unicodedata
from difflib import SequenceMatcher


def normalize_title(title):
    """Make paper titles easier to compare."""

    if not title:
        return ""

    title = unicodedata.normalize(
        "NFKC",
        title
    ).lower()

    title = re.sub(
        r"[^a-z0-9\s]",
        " ",
        title
    )

    return " ".join(
        title.split()
    )


def title_similarity(first, second):
    """Return a similarity score between two titles."""

    first = normalize_title(first)
    second = normalize_title(second)

    if not first or not second:
        return 0.0

    return SequenceMatcher(
        None,
        first,
        second
    ).ratio()


def find_best_match(
    arxiv_title,
    candidates,
    threshold=0.90
):
    """
    Find the strongest title match.

    Candidates should contain:
        title
        url
    """

    best_match = None
    best_score = 0.0

    for candidate in candidates:

        score = title_similarity(
            arxiv_title,
            candidate.get("title", "")
        )

        if score > best_score:
            best_score = score
            best_match = candidate

    if best_match is None:
        return None

    if best_score < threshold:
        return None

    return {
        "title": best_match["title"],
        "url": best_match["url"],
        "score": round(
            best_score,
            4
        )
    }