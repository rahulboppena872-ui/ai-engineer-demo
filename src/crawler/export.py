import json
from pathlib import Path

import pandas as pd


def jsonl_to_csv(
    input_file="data/research_papers.jsonl",
    output_file="data/research_papers.csv",
):
    """Convert a JSONL file into a CSV file."""

    input_path = Path(input_file)
    output_path = Path(output_file)

    if not input_path.exists():
        raise FileNotFoundError(
            f"Input file not found: {input_path}"
        )

    rows = []

    with input_path.open(
        "r",
        encoding="utf-8",
    ) as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            rows.append(json.loads(line))

    dataframe = pd.DataFrame(rows)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataframe.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
    )

    return output_path


if __name__ == "__main__":
    output = jsonl_to_csv()

    print(
        f"CSV created: {output}"
    )