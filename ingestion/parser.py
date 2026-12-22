"""Parse supported source documents into a structured document graph."""

from core.graph import DocumentGraph


def parse_document(text: str, source_format: str = "markdown") -> DocumentGraph:
    """Parse document text and create structural CONTAINS/NEXT edges."""
    # TODO: Start with Markdown headings, paragraphs, lists, and tables.
    # TODO: Add PDF extraction behind an optional dependency/adapter.
    raise NotImplementedError
