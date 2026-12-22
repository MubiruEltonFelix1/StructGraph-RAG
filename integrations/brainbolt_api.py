"""Decoupled public integration boundary for BrainBolt quiz generation."""

from core.graph import DocumentGraph


def build_graph(document_text: str) -> DocumentGraph:
    """Parse and prepare a document graph for quiz context selection."""
    # TODO: Compose parsing, cross-reference linking, and optional embeddings.
    raise NotImplementedError


def select_quiz_contexts(
    graph: DocumentGraph,
    num_questions: int = 10,
    difficulty: str = "mixed",
) -> list[str]:
    """Select node IDs spanning requested difficulty and graph depth."""
    # TODO: Map difficulty to leaf, parent-child, and multi-hop contexts.
    raise NotImplementedError
