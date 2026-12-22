"""Embedding interface with offline and optional model-backed adapters."""

from collections.abc import Sequence
from typing import Protocol


class Embedder(Protocol):
    """Minimal interface implemented by interchangeable embedding backends."""

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Convert text inputs to vectors in a shared vector space."""
        ...


class OfflineEmbedder:
    """Dependency-free baseline embedder placeholder for local experiments."""

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Return deterministic vectors suitable for tests and demos."""
        # TODO: Implement a documented BoW/TF-IDF baseline.
        raise NotImplementedError
