from src.crawler.paper_matcher import (
    normalize_title,
    title_similarity,
    find_best_match,
)


def test_title_normalization():
    assert normalize_title(
        "Large Language Models!"
    ) == "large language models"


def test_identical_titles_match():
    score = title_similarity(
        "Large Language Models",
        "Large Language Models"
    )

    assert score == 1.0


def test_best_match():
    candidates = [
        {
            "title": "Computer Vision Methods",
            "url": "https://example.com/vision",
        },
        {
            "title": "Large Language Models",
            "url": "https://example.com/llm",
        },
    ]

    result = find_best_match(
        "Large Language Models",
        candidates,
    )

    assert result is not None
    assert result["url"] == "https://example.com/llm"