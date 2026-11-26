"""Undirected graph model with deterministic neighbor ordering."""

from __future__ import annotations

from collections import deque
from typing import Iterable

from .models import Edge, Node, Scenario


class Graph:
    """Adjacency-list graph built from a scenario."""

    def __init__(self, nodes: Iterable[Node], edges: Iterable[Edge]) -> None:
        node_list = tuple(nodes)
        self.nodes: dict[str, Node] = {node.id: node for node in node_list}
        if len(self.nodes) != len(node_list):
            raise ValueError("Node IDs must be unique.")

        self.adjacency: dict[str, list[str]] = {node_id: [] for node_id in self.nodes}
        self.edges: list[tuple[str, str]] = []
        seen_edges: set[frozenset[str]] = set()

        for edge in edges:
            if edge.source not in self.nodes or edge.target not in self.nodes:
                raise ValueError(
                    f"Edge references an unknown node: {edge.source!r}, {edge.target!r}."
                )
            if edge.source == edge.target:
                raise ValueError(f"Self-loop is not supported: {edge.source!r}.")
            key = frozenset((edge.source, edge.target))
            if key in seen_edges:
                raise ValueError(f"Duplicate edge: {edge.source!r} - {edge.target!r}.")
            seen_edges.add(key)
            self.adjacency[edge.source].append(edge.target)
            self.adjacency[edge.target].append(edge.source)
            self.edges.append((edge.source, edge.target))

    @classmethod
    def from_scenario(cls, scenario: Scenario) -> "Graph":
        return cls(scenario.nodes, scenario.edges)

    def neighbors(self, node_id: str) -> tuple[str, ...]:
        """Return neighbors in the order supplied by the scenario file."""
        self._require_node(node_id)
        return tuple(self.adjacency[node_id])

    def _require_node(self, node_id: str) -> None:
        if node_id not in self.nodes:
            raise KeyError(f"Unknown node ID: {node_id!r}")

    def connected_components(self) -> list[list[str]]:
        """Return all connected components; useful for validation and teaching."""
        unseen = set(self.nodes)
        components: list[list[str]] = []
        for start in self.nodes:
            if start not in unseen:
                continue
            component: list[str] = []
            queue = deque([start])
            unseen.remove(start)
            while queue:
                current = queue.popleft()
                component.append(current)
                for neighbor in self.adjacency[current]:
                    if neighbor in unseen:
                        unseen.remove(neighbor)
                        queue.append(neighbor)
            components.append(component)
        return components
