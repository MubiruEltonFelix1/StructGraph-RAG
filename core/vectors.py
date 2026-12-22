"""Small, dependency-light vector operations for retrieval and deduplication."""

from collections.abc import Sequence


def normalize(vector: Sequence[float]) -> list[float]:
    """Return a unit-length copy of a vector."""
    # TODO: Handle zero vectors and invalid numeric values explicitly.
    raise NotImplementedError


def cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
    """Compute cosine similarity without magnitude bias."""
    # TODO: Check compatible dimensions and handle zero vectors.
    raise NotImplementedError


def project_onto(vector: Sequence[float], basis: Sequence[float]) -> list[float]:
    """Project ``vector`` onto ``basis``."""
    # TODO: Implement projection with zero-vector and dimension checks.
    raise NotImplementedError


def mmr_select(
    candidates: Sequence[Sequence[float]],
    relevance: Sequence[float],
    limit: int,
    diversity: float = 0.5,
) -> list[int]:
    """Select relevant, diverse candidate indices using MMR."""
    # TODO: Iteratively balance relevance against similarity to selected items.
    raise NotImplementedError
