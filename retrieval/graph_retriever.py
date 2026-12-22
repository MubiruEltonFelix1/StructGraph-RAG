"""Hybrid vector and graph traversal retrieval strategy."""

from core.graph import DocumentGraph, Node
from ingestion.embedder import Embedder


class GraphRetriever:
    """Retrieve relevant nodes with parent context and references."""

    def __init__(
        self,
        graph: DocumentGraph,
        embedder: Embedder,
        top_k: int = 5,
        token_budget: int = 2_000,
    ) -> None:
        self.graph = graph
        self.embedder = embedder
        self.top_k = top_k
        self.token_budget = token_budget

    def retrieve(self, query: str) -> list[Node]:
        """Return ranked, context-enriched nodes for a query."""
        # TODO: Find vector entry points, climb CONTAINS, then expand REFERENCES.
        # TODO: Apply token budget, diversity selection, and reading-order repair.
        raise NotImplementedError
