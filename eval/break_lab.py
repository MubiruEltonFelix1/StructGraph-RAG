"""Intentional failure cases for graph and vector retrieval."""


def scenario_circular_references_terminate() -> None:
    """Traversal should terminate when REFERENCES edges contain cycles."""
    # TODO: Assert visited-node tracking prevents infinite traversal.
    raise NotImplementedError


def scenario_hairball_thresholds() -> None:
    """Expansion should remain bounded on highly connected graphs."""
    # TODO: Assert depth, edge filters, and token budgets are respected.
    raise NotImplementedError


def scenario_orphaned_exceptions_are_detected() -> None:
    """Validation should expose exceptions with no discoverable parent path."""
    # TODO: Define an orphan diagnostic and build a failing fixture.
    raise NotImplementedError


def scenario_dot_product_magnitude_bias_is_removed() -> None:
    """Ranking should use normalized similarity rather than raw dot products."""
    # TODO: Compare candidates with identical directions and different magnitudes.
    raise NotImplementedError
