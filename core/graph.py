"""Document graph data structures and traversal primitives."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

EdgeType = Literal["CONTAINS", "NEXT", "REFERENCES"]


@dataclass(slots=True)
class Node:
    """A structured document element stored in the graph."""

    id: str
    kind: str
    text: str
    title: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    embedding: list[float] | None = None


@dataclass(frozen=True, slots=True)
class Edge:
    """A directed, typed relationship between two document nodes."""

    target_id: str
    edge_type: EdgeType
    weight: float = 1.0


class DocumentGraph:
    """A document graph backed by node and adjacency dictionaries."""

    def __init__(self) -> None:
        self.nodes: dict[str, Node] = {}
        self.adj: dict[str, list[Edge]] = {}

    def add_node(self, node: Node) -> None:
        """Add a node and initialize its outgoing adjacency list."""
        # TODO: Define duplicate-ID behavior and validate node invariants.
        self.nodes[node.id] = node
        self.adj.setdefault(node.id, [])

    def add_edge(
        self, source_id: str, target_id: str, edge_type: EdgeType, weight: float = 1.0
    ) -> None:
        """Add a directed typed edge between existing nodes."""
        # TODO: Validate endpoints, edge type, and weight.
        self.adj.setdefault(source_id, []).append(Edge(target_id, edge_type, weight))

    def bfs_expand(
        self,
        start_ids: list[str],
        max_depth: int = 1,
        token_budget: int | None = None,
        edge_types: set[EdgeType] | None = None,
    ) -> list[str]:
        """Return reachable node IDs in BFS order within depth/budget limits."""
        # TODO: Track visited nodes and charge a documented token estimate.
        raise NotImplementedError

    def reconstruct_order(self, node_ids: list[str]) -> list[str]:
        """Return selected nodes in document reading order."""
        # TODO: Use NEXT relationships with a deterministic fallback for cycles.
        raise NotImplementedError
