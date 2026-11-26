"""Typed data structures shared by the graph-search application."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Node:
    """A named point in a scenario, positioned on a normalized 0..1 canvas."""

    id: str
    name: str
    kind: str
    x: float
    y: float


@dataclass(frozen=True)
class Edge:
    """An undirected connection between two node IDs."""

    source: str
    target: str


@dataclass(frozen=True)
class Scenario:
    """A complete example network loaded from a JSON scenario file."""

    id: str
    name: str
    subtitle: str
    description: str
    context_note: str
    nodes: Tuple[Node, ...]
    edges: Tuple[Edge, ...]
    default_start: str
    default_goal: str


@dataclass(frozen=True)
class SearchStep:
    """One explainable event in a BFS or DFS run."""

    number: int
    phase: str
    current: str | None
    frontier: Tuple[str, ...]
    visited: Tuple[str, ...]
    tree_edges: Tuple[tuple[str, str], ...]
    path: Tuple[str, ...]
    message: str


@dataclass(frozen=True)
class SearchResult:
    """The final result and the full sequence of algorithm events."""

    algorithm: str
    start: str
    goal: str
    found: bool
    visited_order: Tuple[str, ...]
    path: Tuple[str, ...]
    tree_edges: Tuple[tuple[str, str], ...]
    steps: Tuple[SearchStep, ...]
