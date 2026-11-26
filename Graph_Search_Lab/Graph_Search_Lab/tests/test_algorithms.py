"""Unit tests for the BFS and DFS implementations."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from graph_search_lab.algorithms import breadth_first_search, depth_first_search
from graph_search_lab.graph import Graph
from graph_search_lab.models import Edge, Node
from graph_search_lab.scenario_loader import load_all_scenarios


class SearchAlgorithmTests(unittest.TestCase):
    def setUp(self) -> None:
        self.scenario = next(item for item in load_all_scenarios() if item.id == "campus")
        self.campus = Graph.from_scenario(self.scenario)

    def test_bfs_returns_original_campus_shortest_hop_path(self) -> None:
        result = breadth_first_search(self.campus, "dorm", "classrooms")
        self.assertTrue(result.found)
        self.assertEqual(
            result.path,
            ("dorm", "north", "main", "central", "classrooms"),
        )
        self.assertEqual(len(result.path) - 1, 4)

    def test_bfs_start_equals_goal(self) -> None:
        result = breadth_first_search(self.campus, "dorm", "dorm")
        self.assertTrue(result.found)
        self.assertEqual(result.path, ("dorm",))

    def test_dfs_trace_contains_backtracking(self) -> None:
        nodes = [
            Node("A", "A", "Point", 0.1, 0.5),
            Node("B", "B", "Point", 0.3, 0.5),
            Node("C", "C", "Point", 0.5, 0.5),
            Node("D", "D", "Point", 0.8, 0.5),
        ]
        graph = Graph(nodes, [Edge("A", "B"), Edge("A", "C"), Edge("C", "D")])
        result = depth_first_search(graph, "A", "D")
        phases = [step.phase for step in result.steps]
        self.assertTrue(result.found)
        self.assertIn("backtrack", phases)
        self.assertEqual(result.path, ("A", "C", "D"))

    def test_dfs_can_return_a_longer_path_than_bfs(self) -> None:
        nodes = [Node(name, name, "Point", 0.5, 0.5) for name in "ABCDEF"]
        edges = [
            Edge("A", "B"), Edge("A", "C"), Edge("B", "D"),
            Edge("D", "E"), Edge("E", "F"), Edge("C", "F"),
        ]
        graph = Graph(nodes, edges)
        bfs = breadth_first_search(graph, "A", "F")
        dfs = depth_first_search(graph, "A", "F")
        self.assertEqual(len(bfs.path) - 1, 2)
        self.assertEqual(len(dfs.path) - 1, 4)

    def test_search_reports_unreachable_destination(self) -> None:
        nodes = [Node("A", "A", "Point", 0.2, 0.5), Node("B", "B", "Point", 0.8, 0.5)]
        graph = Graph(nodes, [])
        for algorithm in (breadth_first_search, depth_first_search):
            result = algorithm(graph, "A", "B")
            self.assertFalse(result.found)
            self.assertEqual(result.path, ())
            self.assertEqual(result.visited_order, ("A",))

    def test_warehouse_demo_shows_dfs_backtracking_and_longer_path(self) -> None:
        warehouse = next(item for item in load_all_scenarios() if item.id == "warehouse")
        graph = Graph.from_scenario(warehouse)
        bfs = breadth_first_search(graph, warehouse.default_start, warehouse.default_goal)
        dfs = depth_first_search(graph, warehouse.default_start, warehouse.default_goal)
        self.assertTrue(bfs.found)
        self.assertTrue(dfs.found)
        self.assertTrue(any(step.phase == "backtrack" for step in dfs.steps))
        self.assertGreater(len(dfs.path), len(bfs.path))

    def test_unknown_node_is_rejected(self) -> None:
        with self.assertRaises(KeyError):
            breadth_first_search(self.campus, "missing", "classrooms")


if __name__ == "__main__":
    unittest.main()
