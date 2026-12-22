"""Flat chunking baseline used to compare against graph retrieval."""

from core.graph import Node
from ingestion.embedder import Embedder


class FlatRetriever:
    """Retrieve top matching fixed-size text chunks."""

    def __init__(self, chunks: list[Node], embedder: Embedder) -> None:
        self.chunks = chunks
        self.embedder = embedder

    def retrieve(self, query: str, top_k: int = 5) -> list[Node]:
        """Return the top-k chunks for a query."""
        # TODO: Embed the query and chunks, then rank by cosine similarity.
        raise NotImplementedError
