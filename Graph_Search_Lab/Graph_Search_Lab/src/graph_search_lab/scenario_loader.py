"""Load and validate the JSON teaching scenarios."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Edge, Node, Scenario

SCENARIO_DIR = Path(__file__).resolve().parent / "data" / "scenarios"


class ScenarioError(ValueError):
    """Raised when a scenario file is missing required or valid data."""


def _required_text(data: dict[str, Any], key: str, filename: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ScenarioError(f"{filename}: {key!r} must be a non-empty string.")
    return value.strip()


def load_scenario(path: Path) -> Scenario:
    """Read one JSON scenario and validate all node and edge references."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ScenarioError(f"Could not read scenario file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ScenarioError(f"Invalid JSON in {path.name}: {exc}") from exc

    filename = path.name
    nodes_raw = raw.get("nodes")
    edges_raw = raw.get("edges")
    if not isinstance(nodes_raw, list) or not nodes_raw:
        raise ScenarioError(f"{filename}: 'nodes' must be a non-empty list.")
    if not isinstance(edges_raw, list):
        raise ScenarioError(f"{filename}: 'edges' must be a list.")

    nodes: list[Node] = []
    node_ids: set[str] = set()
    for item in nodes_raw:
        if not isinstance(item, dict):
            raise ScenarioError(f"{filename}: each node must be a JSON object.")
        node_id = item.get("id")
        name = item.get("name")
        kind = item.get("kind", "Location")
        if not all(isinstance(value, str) and value.strip() for value in (node_id, name, kind)):
            raise ScenarioError(f"{filename}: every node needs non-empty id, name, and kind fields.")
        if node_id in node_ids:
            raise ScenarioError(f"{filename}: duplicate node ID {node_id!r}.")
        node_ids.add(node_id)
        try:
            x, y = float(item["x"]), float(item["y"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ScenarioError(f"{filename}: node {node_id!r} needs numeric x and y positions.") from exc
        if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
            raise ScenarioError(f"{filename}: node {node_id!r} position must be between 0 and 1.")
        nodes.append(Node(node_id.strip(), name.strip(), kind.strip(), x, y))

    edges: list[Edge] = []
    for item in edges_raw:
        if not isinstance(item, list) or len(item) != 2:
            raise ScenarioError(f"{filename}: each edge must be a two-item list [source, target].")
        source, target = item
        if source not in node_ids or target not in node_ids:
            raise ScenarioError(f"{filename}: edge {item!r} references an unknown node.")
        if source == target:
            raise ScenarioError(f"{filename}: self-connections are not supported.")
        edges.append(Edge(source, target))

    try:
        scenario = Scenario(
            id=_required_text(raw, "id", filename),
            name=_required_text(raw, "name", filename),
            subtitle=_required_text(raw, "subtitle", filename),
            description=_required_text(raw, "description", filename),
            context_note=_required_text(raw, "context_note", filename),
            nodes=tuple(nodes),
            edges=tuple(edges),
            default_start=_required_text(raw, "default_start", filename),
            default_goal=_required_text(raw, "default_goal", filename),
        )
    except KeyError as exc:
        raise ScenarioError(f"{filename}: missing required scenario field {exc}.") from exc

    if scenario.default_start not in node_ids or scenario.default_goal not in node_ids:
        raise ScenarioError(f"{filename}: default_start and default_goal must reference existing nodes.")
    return scenario


def load_all_scenarios(directory: Path = SCENARIO_DIR) -> list[Scenario]:
    """Load every JSON scenario in a directory, ordered by filename."""
    if not directory.is_dir():
        raise ScenarioError(f"Scenario directory does not exist: {directory}")
    files = sorted(directory.glob("*.json"))
    if not files:
        raise ScenarioError(f"No .json scenarios found in {directory}")
    return [load_scenario(path) for path in files]
