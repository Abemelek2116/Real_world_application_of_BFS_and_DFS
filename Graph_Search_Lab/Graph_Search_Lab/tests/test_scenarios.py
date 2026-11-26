"""Tests for the scenario files shipped with the application."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from graph_search_lab.graph import Graph
from graph_search_lab.scenario_loader import load_all_scenarios


class ScenarioTests(unittest.TestCase):
    def test_four_scenarios_are_available(self) -> None:
        scenarios = load_all_scenarios()
        self.assertEqual({item.id for item in scenarios}, {"campus", "metro", "hospital", "warehouse"})

    def test_every_scenario_is_connected(self) -> None:
        for scenario in load_all_scenarios():
            graph = Graph.from_scenario(scenario)
            self.assertEqual(
                len(graph.connected_components()),
                1,
                msg=f"Scenario {scenario.id} should be connected for the default exercise.",
            )

    def test_default_locations_exist(self) -> None:
        for scenario in load_all_scenarios():
            ids = {node.id for node in scenario.nodes}
            self.assertIn(scenario.default_start, ids)
            self.assertIn(scenario.default_goal, ids)


if __name__ == "__main__":
    unittest.main()
