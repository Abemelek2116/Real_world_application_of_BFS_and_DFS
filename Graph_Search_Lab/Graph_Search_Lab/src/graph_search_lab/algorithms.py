"""Breadth-first and depth-first search with educational event traces."""

from __future__ import annotations

from collections import deque
from typing import Iterator

from .graph import Graph
from .models import SearchResult, SearchStep


def _reconstruct_path(parent: dict[str, str | None], goal: str) -> tuple[str, ...]:
    path: list[str] = []
    current: str | None = goal
    while current is not None:
        path.append(current)
        current = parent[current]
    path.reverse()
    return tuple(path)


def breadth_first_search(graph: Graph, start: str, goal: str) -> SearchResult:
    """Find a minimum-edge path with BFS and capture every queue event.

    BFS is optimal when every edge has equal cost. If physical distances,
    travel times, or other edge weights differ, use a weighted algorithm
    such as Dijkstra's algorithm instead.
    """
    graph._require_node(start)
    graph._require_node(goal)

    queue: deque[str] = deque([start])
    discovered = {start}
    visited_order: list[str] = []
    parent: dict[str, str | None] = {start: None}
    tree_edges: list[tuple[str, str]] = []
    steps: list[SearchStep] = [
        SearchStep(
            number=1,
            phase="start",
            current=start,
            frontier=(start,),
            visited=(),
            tree_edges=(),
            path=(),
            message=f"Start BFS. Add {graph.nodes[start].name} to the queue.",
        )
    ]

    found = False
    path: tuple[str, ...] = ()

    while queue:
        current = queue.popleft()
        visited_order.append(current)
        steps.append(
            SearchStep(
                number=len(steps) + 1,
                phase="expand",
                current=current,
                frontier=tuple(queue),
                visited=tuple(visited_order),
                tree_edges=tuple(tree_edges),
                path=(),
                message=f"Dequeue and examine {graph.nodes[current].name}.",
            )
        )

        if current == goal:
            found = True
            path = _reconstruct_path(parent, goal)
            steps.append(
                SearchStep(
                    number=len(steps) + 1,
                    phase="goal_found",
                    current=current,
                    frontier=tuple(queue),
                    visited=tuple(visited_order),
                    tree_edges=tuple(tree_edges),
                    path=path,
                    message=(
                        f"Destination found. The BFS path uses {len(path) - 1} connection(s)."
                    ),
                )
            )
            break

        for neighbor in graph.neighbors(current):
            if neighbor in discovered:
                continue
            discovered.add(neighbor)
            parent[neighbor] = current
            tree_edges.append((current, neighbor))
            queue.append(neighbor)
            steps.append(
                SearchStep(
                    number=len(steps) + 1,
                    phase="discover",
                    current=neighbor,
                    frontier=tuple(queue),
                    visited=tuple(visited_order),
                    tree_edges=tuple(tree_edges),
                    path=(),
                    message=(
                        f"Discover {graph.nodes[neighbor].name} from "
                        f"{graph.nodes[current].name}; add it to the back of the queue."
                    ),
                )
            )

    if not found:
        steps.append(
            SearchStep(
                number=len(steps) + 1,
                phase="not_found",
                current=None,
                frontier=(),
                visited=tuple(visited_order),
                tree_edges=tuple(tree_edges),
                path=(),
                message="The queue is empty. No path exists between these locations.",
            )
        )

    return SearchResult(
        algorithm="BFS",
        start=start,
        goal=goal,
        found=found,
        visited_order=tuple(visited_order),
        path=path,
        tree_edges=tuple(tree_edges),
        steps=tuple(steps),
    )


def depth_first_search(graph: Graph, start: str, goal: str) -> SearchResult:
    """Search with an explicit stack and capture visits and backtracking.

    Neighbors are considered in the order in which connections appear in
    the scenario JSON. DFS returns the first path it discovers, not a
    guaranteed shortest path.
    """
    graph._require_node(start)
    graph._require_node(goal)

    parent: dict[str, str | None] = {start: None}
    discovered = {start}
    visited_order: list[str] = [start]
    tree_edges: list[tuple[str, str]] = []
    stack: list[tuple[str, Iterator[str]]] = [(start, iter(graph.neighbors(start)))]
    steps: list[SearchStep] = [
        SearchStep(
            number=1,
            phase="start",
            current=start,
            frontier=(start,),
            visited=(start,),
            tree_edges=(),
            path=(),
            message=f"Start DFS at {graph.nodes[start].name}. Push it onto the stack.",
        )
    ]

    if start == goal:
        path = (start,)
        steps.append(
            SearchStep(
                number=2,
                phase="goal_found",
                current=start,
                frontier=(start,),
                visited=(start,),
                tree_edges=(),
                path=path,
                message="The start location is already the destination.",
            )
        )
        return SearchResult("DFS", start, goal, True, tuple(visited_order), path, (), tuple(steps))

    found = False
    path: tuple[str, ...] = ()

    while stack:
        current, neighbors = stack[-1]
        next_node: str | None = None
        for neighbor in neighbors:
            if neighbor not in discovered:
                next_node = neighbor
                break

        if next_node is None:
            stack.pop()
            steps.append(
                SearchStep(
                    number=len(steps) + 1,
                    phase="backtrack",
                    current=current,
                    frontier=tuple(node_id for node_id, _ in stack),
                    visited=tuple(visited_order),
                    tree_edges=tuple(tree_edges),
                    path=(),
                    message=(
                        f"No unvisited neighbor remains at {graph.nodes[current].name}. "
                        "Backtrack to the previous location."
                    ),
                )
            )
            continue

        discovered.add(next_node)
        parent[next_node] = current
        tree_edges.append((current, next_node))
        visited_order.append(next_node)
        stack.append((next_node, iter(graph.neighbors(next_node))))

        if next_node == goal:
            found = True
            path = _reconstruct_path(parent, goal)
            steps.append(
                SearchStep(
                    number=len(steps) + 1,
                    phase="goal_found",
                    current=next_node,
                    frontier=tuple(node_id for node_id, _ in stack),
                    visited=tuple(visited_order),
                    tree_edges=tuple(tree_edges),
                    path=path,
                    message=(
                        f"Destination discovered. DFS reached it after visiting "
                        f"{len(visited_order)} location(s). This path is not guaranteed shortest."
                    ),
                )
            )
            break

        steps.append(
            SearchStep(
                number=len(steps) + 1,
                phase="visit",
                current=next_node,
                frontier=tuple(node_id for node_id, _ in stack),
                visited=tuple(visited_order),
                tree_edges=tuple(tree_edges),
                path=(),
                message=(
                    f"Move deeper from {graph.nodes[current].name} to "
                    f"{graph.nodes[next_node].name}. Push it onto the stack."
                ),
            )
        )

    if not found:
        steps.append(
            SearchStep(
                number=len(steps) + 1,
                phase="not_found",
                current=None,
                frontier=(),
                visited=tuple(visited_order),
                tree_edges=tuple(tree_edges),
                path=(),
                message="The stack is empty. No path exists between these locations.",
            )
        )

    return SearchResult(
        algorithm="DFS",
        start=start,
        goal=goal,
        found=found,
        visited_order=tuple(visited_order),
        path=path,
        tree_edges=tuple(tree_edges),
        steps=tuple(steps),
    )
