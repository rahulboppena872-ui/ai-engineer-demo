import json

import pandas as pd

from src.crawler.export import jsonl_to_csv


def test_jsonl_to_csv(tmp_path):
    input_file = tmp_path / "papers.jsonl"
    output_file = tmp_path / "papers.csv"

    records = [
        {
            "title": "Test Paper One",
            "authors": ["Alice", "Bob"],
            "paper_url": "https://arxiv.org/abs/1234.5678",
            "published_date": "2026-08-27T10:00:00Z",
            "github_url": None,
            "github_stars": None,
            "arxiv_id": "1234.5678",
            "paperswithcode_url": None,
            "collectedAt": "2026-08-29T10:00:00+00:00",
        },
        {
            "title": "Test Paper Two",
            "authors": ["Charlie"],
            "paper_url": "https://arxiv.org/abs/2345.6789",
            "published_date": "2026-08-27T11:00:00Z",
            "github_url": "https://github.com/example/test",
            "github_stars": 100,
            "arxiv_id": "2345.6789",
            "paperswithcode_url": None,
            "collectedAt": "2026-08-29T10:00:00+00:00",
        },
    ]

    with input_file.open(
        "w",
        encoding="utf-8",
    ) as file:
        for record in records:
            file.write(
                json.dumps(record)
                + "\n"
            )

    result = jsonl_to_csv(
        input_file=input_file,
        output_file=output_file,
    )

    assert result == output_file
    assert output_file.exists()

    dataframe = pd.read_csv(
        output_file,
        dtype={"arxiv_id": str},
    )

    assert len(dataframe) == 2

    assert dataframe["title"].tolist() == [
        "Test Paper One",
        "Test Paper Two",
    ]

    assert dataframe["arxiv_id"].tolist() == [
        "1234.5678",
        "2345.6789",
    ]