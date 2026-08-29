import re
import unicodedata
from dataclasses import dataclass


LEGAL_SUFFIXES = {
    "inc",
    "incorporated",
    "llc",
    "ltd",
    "limited",
    "corp",
    "corporation",
    "co",
    "company",
    "plc",
}


def normalize(name):
    """
    Normalize an organization name for deterministic matching.

    Examples:
        OpenAI       -> openai
        Open AI      -> openai
        OpenAI, Inc. -> openai
    """

    name = unicodedata.normalize("NFKC", name).lower().strip()

    # Remove punctuation
    name = re.sub(r"[^\w\s]", " ", name)

    # Remove common legal suffixes
    tokens = [
        token
        for token in name.split()
        if token not in LEGAL_SUFFIXES
    ]

    # Remove spaces so "Open AI" matches "OpenAI"
    return "".join(tokens)


@dataclass
class Mapping:
    raw: str
    canonical: str
    method: str
    score: float


class EntityResolver:
    def __init__(self, canonical_names):
        self.normalized = {
            normalize(name): name
            for name in canonical_names
        }

    def resolve(self, raw):
        key = normalize(raw)

        # Exact normalized match
        if key in self.normalized:
            return Mapping(
                raw=raw,
                canonical=self.normalized[key],
                method="normalized_exact",
                score=1.0,
            )

        # Conservative containment fallback
        candidates = [
            canonical
            for normalized_name, canonical in self.normalized.items()
            if key and (
                key in normalized_name
                or normalized_name in key
            )
        ]

        # Only accept an unambiguous match
        if len(candidates) == 1:
            return Mapping(
                raw=raw,
                canonical=candidates[0],
                method="containment",
                score=0.9,
            )

        # Never guess when ambiguous or unknown
        return Mapping(
            raw=raw,
            canonical=raw.strip(),
            method="unresolved",
            score=0.0,
        )