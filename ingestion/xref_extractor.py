"""Extract explicit cross-references from document text."""

from collections.abc import Iterable


def extract_references(text: str) -> Iterable[tuple[str, str]]:
    """Yield source/target reference labels detected in text."""
    # TODO: Support section numbers, appendix names, and named definitions.
    # TODO: Resolve extracted labels against parser-generated node metadata.
    raise NotImplementedError
