"""Canvas renderer for the scenario graph and current search state."""

from __future__ import annotations

import tkinter as tk
from textwrap import fill

from ..models import Scenario, SearchStep


class GraphCanvas(tk.Canvas):
    """Draw a clean, schematic graph without requiring map-image assets."""

    COLORS = {
        "background": "#f8fafc",
        "edge": "#cbd5e1",
        "bfs_edge": "#60a5fa",
        "dfs_edge": "#f59e0b",
        "bfs_node": "#dbeafe",
        "dfs_node": "#ffedd5",
        "frontier": "#fef3c7",
        "start": "#dcfce7",
        "goal": "#fee2e2",
        "path_bfs": "#16a34a",
        "path_dfs": "#ea580c",
        "current": "#1e293b",
        "text": "#0f172a",
        "muted": "#64748b",
        "white": "#ffffff",
    }

    def __init__(self, parent: tk.Misc, **kwargs: object) -> None:
        super().__init__(
            parent,
            background=self.COLORS["background"],
            highlightthickness=0,
            **kwargs,
        )
        self.scenario: Scenario | None = None
        self.algorithm: str | None = None
        self.step: SearchStep | None = None
        self.start: str | None = None
        self.goal: str | None = None
        self.bind("<Configure>", lambda _event: self.redraw())

    def set_state(
        self,
        scenario: Scenario,
        algorithm: str | None = None,
        step: SearchStep | None = None,
        start: str | None = None,
        goal: str | None = None,
    ) -> None:
        self.scenario = scenario
        self.algorithm = algorithm
        self.step = step
        self.start = start
        self.goal = goal
        self.redraw()

    def redraw(self) -> None:
        self.delete("all")
        if self.scenario is None:
            return

        width = max(self.winfo_width(), 500)
        height = max(self.winfo_height(), 420)
        left, right, top, bottom = 72, width - 72, 66, height - 94
        graph_width = max(right - left, 100)
        graph_height = max(bottom - top, 100)

        def point(node_id: str) -> tuple[float, float]:
            node = next(item for item in self.scenario.nodes if item.id == node_id)
            return left + node.x * graph_width, top + node.y * graph_height

        visited = set(self.step.visited) if self.step else set()
        frontier = set(self.step.frontier) if self.step else set()
        tree_edges = {
            frozenset(edge) for edge in (self.step.tree_edges if self.step else ())
        }
        path = self.step.path if self.step else ()
        path_edges = {
            frozenset((path[index], path[index + 1]))
            for index in range(len(path) - 1)
        }
        current = self.step.current if self.step else None

        # A faint grid helps distinguish the diagram from a geographic map.
        for fraction in (0.25, 0.5, 0.75):
            x = left + fraction * graph_width
            y = top + fraction * graph_height
            self.create_line(x, top - 18, x, bottom + 18, fill="#edf2f7", dash=(2, 5))
            self.create_line(left - 18, y, right + 18, y, fill="#edf2f7", dash=(2, 5))

        # Draw connections before nodes so that the node circles sit on top.
        for edge in self.scenario.edges:
            source, target = edge.source, edge.target
            x1, y1 = point(source)
            x2, y2 = point(target)
            edge_key = frozenset((source, target))
            color = self.COLORS["edge"]
            line_width = 2
            if edge_key in tree_edges:
                color = self.COLORS["bfs_edge"] if self.algorithm == "BFS" else self.COLORS["dfs_edge"]
                line_width = 3
            if edge_key in path_edges:
                color = self.COLORS["path_bfs"] if self.algorithm == "BFS" else self.COLORS["path_dfs"]
                line_width = 5
            self.create_line(x1, y1, x2, y2, fill=color, width=line_width, capstyle=tk.ROUND)

        for node in self.scenario.nodes:
            x, y = point(node.id)
            radius = 17
            fill_color = self.COLORS["white"]
            outline = "#94a3b8"
            outline_width = 2

            if node.id in visited:
                fill_color = self.COLORS["bfs_node"] if self.algorithm == "BFS" else self.COLORS["dfs_node"]
            if node.id in frontier:
                fill_color = self.COLORS["frontier"]
            if node.id == self.start:
                fill_color = self.COLORS["start"]
                outline = "#16a34a"
                outline_width = 3
            if node.id == self.goal:
                fill_color = self.COLORS["goal"]
                outline = "#dc2626"
                outline_width = 3
            if node.id == current:
                outline = self.COLORS["current"]
                outline_width = 4
                radius = 19

            self.create_oval(
                x - radius, y - radius, x + radius, y + radius,
                fill=fill_color, outline=outline, width=outline_width,
            )
            self.create_text(
                x, y, text=node.id[:2].upper(), fill=self.COLORS["text"],
                font=("Segoe UI", 8, "bold"),
            )

            label = fill(node.name, width=19)
            label_y = y + 30
            self.create_text(
                x + 1, label_y + 1, text=label, fill="#ffffff", width=148,
                font=("Segoe UI", 9, "bold"), justify=tk.CENTER,
            )
            self.create_text(
                x, label_y, text=label, fill=self.COLORS["text"], width=148,
                font=("Segoe UI", 9, "bold"), justify=tk.CENTER,
            )
            self.create_text(
                x, label_y + 31, text=node.kind, fill=self.COLORS["muted"],
                font=("Segoe UI", 8),
            )

        self.create_text(
            18, 18, anchor="nw", text=self.scenario.subtitle,
            fill=self.COLORS["muted"], font=("Segoe UI", 9, "italic"),
        )
        if self.step:
            step_label = f"STEP {self.step.number}  ·  {self.step.phase.replace('_', ' ').upper()}"
            self.create_text(
                width - 18, 18, anchor="ne", text=step_label,
                fill=self.COLORS["muted"], font=("Segoe UI", 9, "bold"),
            )
