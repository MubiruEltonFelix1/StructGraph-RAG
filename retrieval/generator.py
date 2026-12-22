"""Grounded prompt construction and optional language-model invocation."""

from collections.abc import Sequence

from core.graph import Node


def build_grounded_prompt(query: str, context: Sequence[Node]) -> str:
    """Build a prompt that requires answers to cite source node IDs."""
    # TODO: Include compact node labels, source metadata, and refusal behavior.
    raise NotImplementedError


def generate_answer(query: str, context: Sequence[Node]) -> str:
    """Return an answer using a configured LLM adapter or a local mock."""
    # TODO: Keep provider integrations outside the retrieval core.
    raise NotImplementedError
