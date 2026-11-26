"""Main Tkinter window for Graph Search Lab."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from ..algorithms import breadth_first_search, depth_first_search
from ..graph import Graph
from ..models import Scenario, SearchResult, SearchStep
from ..scenario_loader import load_all_scenarios
from .graph_canvas import GraphCanvas


class GraphSearchApp:
    """Interactive BFS/DFS visualizer with scenario selection and trace playback."""

    COLORS = {
        "navy": "#10233f",
        "blue": "#2563eb",
        "green": "#15803d",
        "orange": "#c2410c",
        "background": "#f1f5f9",
        "surface": "#ffffff",
        "text": "#0f172a",
        "muted": "#64748b",
        "border": "#dbe3ec",
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Graph Search Lab | BFS & DFS Visualizer")
        self.root.geometry("1280x900")
        self.root.minsize(1080, 740)
        self.root.configure(background=self.COLORS["background"])
        self.root.option_add("*Font", ("Segoe UI", 9))

        self.scenarios = load_all_scenarios()
        self.scenario_by_name: dict[str, Scenario] = {item.name: item for item in self.scenarios}
        self.scenario = self.scenarios[0]
        self.graph = Graph.from_scenario(self.scenario)

        self.result: SearchResult | None = None
        self.steps: tuple[SearchStep, ...] = ()
        self.current_step_index = -1
        self.active_algorithm: str | None = None
        self.autoplay_id: str | None = None

        self.scenario_var = tk.StringVar(value=self.scenario.name)
        self.start_var = tk.StringVar()
        self.goal_var = tk.StringVar()
        self.algorithm_hint_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Choose a scenario and run BFS or DFS to begin.")
        self.metric_vars = [tk.StringVar(value="—") for _ in range(3)]

        self._configure_styles()
        self._build_layout()
        self._load_scenario(self.scenario)

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=self.COLORS["background"])
        style.configure("Card.TFrame", background=self.COLORS["surface"])
        style.configure("TLabel", background=self.COLORS["background"], foreground=self.COLORS["text"])
        style.configure("Muted.TLabel", foreground=self.COLORS["muted"])
        style.configure("Header.TLabel", background=self.COLORS["navy"], foreground="#ffffff")
        style.configure("Section.TLabelframe", background=self.COLORS["surface"], bordercolor=self.COLORS["border"])
        style.configure("Section.TLabelframe.Label", background=self.COLORS["surface"], foreground=self.COLORS["navy"], font=("Segoe UI", 10, "bold"))
        style.configure("TCombobox", padding=7, fieldbackground="#ffffff")
        style.configure("TButton", padding=(10, 9), font=("Segoe UI", 9, "bold"))
        style.configure("BFS.TButton", background="#dcfce7", foreground="#166534")
        style.map("BFS.TButton", background=[("active", "#bbf7d0")])
        style.configure("DFS.TButton", background="#ffedd5", foreground="#9a3412")
        style.map("DFS.TButton", background=[("active", "#fed7aa")])
        style.configure("Primary.TButton", background="#dbeafe", foreground="#1d4ed8")
        style.map("Primary.TButton", background=[("active", "#bfdbfe")])

    def _build_layout(self) -> None:
        header = tk.Frame(self.root, bg=self.COLORS["navy"], height=88)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header, text="GRAPH SEARCH LAB", bg=self.COLORS["navy"], fg="#ffffff",
            font=("Segoe UI", 19, "bold"),
        ).pack(anchor="w", padx=22, pady=(14, 0))
        tk.Label(
            header,
            text="An interactive real-world learning laboratory for Breadth-First Search and Depth-First Search",
            bg=self.COLORS["navy"], fg="#cbd5e1", font=("Segoe UI", 10),
        ).pack(anchor="w", padx=23, pady=(2, 12))

        main = ttk.Frame(self.root, padding=(16, 14, 16, 12))
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, minsize=340, weight=0)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        left_outer = ttk.Frame(main, width=340)
        left_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        left_outer.grid_propagate(False)
        left_outer.columnconfigure(0, weight=1)
        left_outer.rowconfigure(0, weight=1)
        left_canvas = tk.Canvas(
            left_outer, background=self.COLORS["background"], highlightthickness=0,
            width=320,
        )
        left_canvas.grid(row=0, column=0, sticky="nsew")
        left_scrollbar = ttk.Scrollbar(left_outer, orient="vertical", command=left_canvas.yview)
        left_scrollbar.grid(row=0, column=1, sticky="ns")
        left_canvas.configure(yscrollcommand=left_scrollbar.set)
        left = ttk.Frame(left_canvas, width=320)
        left_window = left_canvas.create_window((0, 0), window=left, anchor="nw")
        left.bind(
            "<Configure>",
            lambda _event: left_canvas.configure(scrollregion=left_canvas.bbox("all")),
        )
        left_canvas.bind(
            "<Configure>",
            lambda event: left_canvas.itemconfigure(left_window, width=event.width),
        )
        left_canvas.bind_all(
            "<MouseWheel>",
            lambda event: left_canvas.yview_scroll(int(-event.delta / 120), "units"),
        )
        right = ttk.Frame(main)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(2, weight=1)

        # Left panel: setup, algorithm controls, explanation, and legend.
        setup = ttk.LabelFrame(left, text=" 1. SET UP A SEARCH ", style="Section.TLabelframe", padding=12)
        setup.pack(fill="x", pady=(0, 10))
        ttk.Label(setup, text="Real-world scenario", style="Muted.TLabel").pack(anchor="w")
        self.scenario_combo = ttk.Combobox(
            setup, textvariable=self.scenario_var, state="readonly", values=list(self.scenario_by_name),
        )
        self.scenario_combo.pack(fill="x", pady=(4, 10))
        self.scenario_combo.bind("<<ComboboxSelected>>", self._on_scenario_change)

        ttk.Label(setup, text="Starting location", style="Muted.TLabel").pack(anchor="w")
        self.start_combo = ttk.Combobox(setup, textvariable=self.start_var, state="readonly")
        self.start_combo.pack(fill="x", pady=(4, 10))
        ttk.Label(setup, text="Destination", style="Muted.TLabel").pack(anchor="w")
        self.goal_combo = ttk.Combobox(setup, textvariable=self.goal_var, state="readonly")
        self.goal_combo.pack(fill="x", pady=(4, 2))

        algorithms = ttk.LabelFrame(left, text=" 2. CHOOSE AN ALGORITHM ", style="Section.TLabelframe", padding=12)
        algorithms.pack(fill="x", pady=(0, 10))
        buttons = ttk.Frame(algorithms, style="Card.TFrame")
        buttons.pack(fill="x")
        buttons.columnconfigure(0, weight=1)
        buttons.columnconfigure(1, weight=1)
        ttk.Button(buttons, text="Run BFS", style="BFS.TButton", command=lambda: self._run("BFS")).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ttk.Button(buttons, text="Run DFS", style="DFS.TButton", command=lambda: self._run("DFS")).grid(row=0, column=1, sticky="ew", padx=(5, 0))
        ttk.Label(algorithms, textvariable=self.algorithm_hint_var, wraplength=290, justify="left", style="Muted.TLabel").pack(anchor="w", pady=(10, 0))

        playback = ttk.LabelFrame(left, text=" 3. CONTROL THE TRACE ", style="Section.TLabelframe", padding=12)
        playback.pack(fill="x", pady=(0, 10))
        playback.columnconfigure(0, weight=1)
        playback.columnconfigure(1, weight=1)
        self.next_button = ttk.Button(playback, text="Next Step →", style="Primary.TButton", command=self._next_step, state="disabled")
        self.next_button.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.play_button = ttk.Button(playback, text="▶ Auto Play", command=self._toggle_autoplay, state="disabled")
        self.play_button.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        self.reset_button = ttk.Button(playback, text="Reset", command=self._reset)
        self.reset_button.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        notes = ttk.LabelFrame(left, text=" HOW TO READ THE GRAPH ", style="Section.TLabelframe", padding=12)
        notes.pack(fill="x", pady=(0, 10))
        self.context_label = ttk.Label(notes, text="", wraplength=290, justify="left")
        self.context_label.pack(anchor="w", pady=(0, 9))
        legend_items = [
            ("#dcfce7", "Start location"),
            ("#fee2e2", "Destination"),
            ("#dbeafe", "BFS visited location"),
            ("#ffedd5", "DFS visited location"),
            ("#fef3c7", "Queue / stack frontier"),
        ]
        for color, label in legend_items:
            row = ttk.Frame(notes, style="Card.TFrame")
            row.pack(fill="x", pady=1)
            swatch = tk.Canvas(row, width=16, height=16, bg=self.COLORS["surface"], highlightthickness=0)
            swatch.pack(side="left", padx=(0, 7))
            swatch.create_oval(3, 3, 13, 13, fill=color, outline="#94a3b8")
            ttk.Label(row, text=label, style="Muted.TLabel").pack(side="left")

        ttk.Label(
            left,
            text="Learning note: BFS minimizes the number of edges in an unweighted graph. DFS explores deeply and backtracks; its first path is not necessarily the shortest.",
            wraplength=310, justify="left", style="Muted.TLabel",
        ).pack(anchor="w", padx=3, pady=(2, 0))

        # Right panel: metrics, graph diagram, and event trace.
        ttk.Label(right, text="NETWORK VIEW", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 7))
        metrics = ttk.Frame(right)
        metrics.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        for column in range(3):
            metrics.columnconfigure(column, weight=1)
        metric_titles = ("LOCATIONS VISITED", "PATH CONNECTIONS", "DESTINATION")
        for index, title in enumerate(metric_titles):
            card = tk.Frame(metrics, bg=self.COLORS["surface"], highlightbackground=self.COLORS["border"], highlightthickness=1)
            card.grid(row=0, column=index, sticky="ew", padx=(0 if index == 0 else 5, 0 if index == 2 else 5))
            tk.Label(card, text=title, bg=self.COLORS["surface"], fg=self.COLORS["muted"], font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(8, 0))
            tk.Label(card, textvariable=self.metric_vars[index], bg=self.COLORS["surface"], fg=self.COLORS["navy"], font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=12, pady=(0, 8))

        graph_card = ttk.LabelFrame(right, text="  NETWORK DIAGRAM  ", style="Section.TLabelframe", padding=6)
        graph_card.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        graph_card.rowconfigure(0, weight=1)
        graph_card.columnconfigure(0, weight=1)
        self.graph_canvas = GraphCanvas(graph_card, height=480)
        self.graph_canvas.grid(row=0, column=0, sticky="nsew")

        trace_card = ttk.LabelFrame(right, text="  STEP-BY-STEP ALGORITHM TRACE  ", style="Section.TLabelframe", padding=9)
        trace_card.grid(row=3, column=0, sticky="ew")
        trace_card.columnconfigure(0, weight=1)
        self.trace_message = ttk.Label(trace_card, text="Run BFS or DFS to generate an explanation of each algorithm operation.", wraplength=930, justify="left")
        self.trace_message.grid(row=0, column=0, sticky="ew", pady=(0, 7))
        list_frame = ttk.Frame(trace_card, style="Card.TFrame")
        list_frame.grid(row=1, column=0, sticky="ew")
        list_frame.columnconfigure(0, weight=1)
        self.trace_list = tk.Listbox(
            list_frame, height=5, activestyle="dotbox", font=("Consolas", 8),
            bg="#f8fafc", fg=self.COLORS["text"], selectbackground="#dbeafe",
            selectforeground=self.COLORS["text"], relief="flat", highlightthickness=1,
            highlightbackground=self.COLORS["border"], exportselection=False,
        )
        self.trace_list.grid(row=0, column=0, sticky="ew")
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.trace_list.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        horizontal_scrollbar = ttk.Scrollbar(list_frame, orient="horizontal", command=self.trace_list.xview)
        horizontal_scrollbar.grid(row=1, column=0, sticky="ew")
        self.trace_list.configure(
            yscrollcommand=scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set,
        )
        self.trace_list.bind("<<ListboxSelect>>", self._on_trace_select)

        status = tk.Label(
            self.root, textvariable=self.status_var, anchor="w", padx=18, pady=7,
            bg="#e2e8f0", fg="#334155", font=("Segoe UI", 9),
        )
        status.pack(fill="x", side="bottom")

    def _load_scenario(self, scenario: Scenario) -> None:
        self._stop_autoplay()
        self.scenario = scenario
        self.scenario_var.set(scenario.name)
        self.graph = Graph.from_scenario(scenario)
        names = [node.name for node in scenario.nodes]
        self.start_combo.configure(values=names)
        self.goal_combo.configure(values=names)
        self.start_var.set(self.graph.nodes[scenario.default_start].name)
        self.goal_var.set(self.graph.nodes[scenario.default_goal].name)
        self.context_label.configure(text=f"{scenario.description}\n\n{scenario.context_note}")
        self._reset()
        self.status_var.set(f"Loaded {scenario.name}: {len(scenario.nodes)} locations and {len(scenario.edges)} connections.")

    def _on_scenario_change(self, _event: tk.Event[tk.Misc] | None = None) -> None:
        scenario = self.scenario_by_name.get(self.scenario_var.get())
        if scenario is not None:
            self._load_scenario(scenario)

    def _selected_node_id(self, display_name: str) -> str:
        for node in self.scenario.nodes:
            if node.name == display_name:
                return node.id
        raise ValueError(f"Select a valid location: {display_name}")

    def _run(self, algorithm: str) -> None:
        self._stop_autoplay()
        try:
            start = self._selected_node_id(self.start_var.get())
            goal = self._selected_node_id(self.goal_var.get())
            if algorithm == "BFS":
                result = breadth_first_search(self.graph, start, goal)
                self.algorithm_hint_var.set("BFS uses a first-in, first-out queue. It checks the network level by level and finds a path with the fewest connections when all edges have equal cost.")
            else:
                result = depth_first_search(self.graph, start, goal)
                self.algorithm_hint_var.set("DFS uses a stack. It follows one branch as far as possible, then backtracks. The first path it finds is not guaranteed to be the shortest.")
        except (KeyError, ValueError) as exc:
            messagebox.showerror("Cannot run search", str(exc), parent=self.root)
            return

        self.result = result
        self.steps = result.steps
        self.current_step_index = -1
        self.active_algorithm = algorithm
        self.trace_list.delete(0, tk.END)
        for step in self.steps:
            self.trace_list.insert(
                tk.END,
                f"{step.number:03d}  {step.phase.upper():12}  {step.message}",
            )
        self.next_button.configure(state="normal")
        self.play_button.configure(state="normal")
        self._update_metrics(result)
        self.status_var.set(f"{algorithm} ready: {len(result.steps)} trace events. Use Next Step or Auto Play to watch the search.")
        self._show_step(0)

    def _update_metrics(self, result: SearchResult) -> None:
        self.metric_vars[0].set(str(len(result.visited_order)))
        self.metric_vars[1].set(str(max(len(result.path) - 1, 0)) if result.found else "—")
        self.metric_vars[2].set("FOUND" if result.found else "NOT FOUND")

    def _show_step(self, index: int, update_selection: bool = True) -> None:
        if not self.steps or not (0 <= index < len(self.steps)):
            return
        self.current_step_index = index
        step = self.steps[index]
        self.graph_canvas.set_state(
            self.scenario, self.active_algorithm, step,
            self.result.start if self.result else None,
            self.result.goal if self.result else None,
        )
        self.trace_message.configure(text=f"Step {step.number} of {len(self.steps)} — {step.message}")
        if update_selection:
            self.trace_list.selection_clear(0, tk.END)
            self.trace_list.selection_set(index)
            self.trace_list.see(index)
        self.next_button.configure(state="normal" if index < len(self.steps) - 1 else "disabled")
        self.status_var.set(
            f"{self.active_algorithm}: {len(step.visited)} location(s) visited · "
            f"frontier contains {len(step.frontier)} item(s) · event: {step.phase.replace('_', ' ')}"
        )

    def _next_step(self) -> None:
        if self.current_step_index + 1 < len(self.steps):
            self._show_step(self.current_step_index + 1)
        else:
            self.status_var.set("The trace is complete. Reset or choose another algorithm to run a new search.")

    def _on_trace_select(self, _event: tk.Event[tk.Misc] | None = None) -> None:
        selection = self.trace_list.curselection()
        if selection:
            self._show_step(int(selection[0]), update_selection=False)

    def _toggle_autoplay(self) -> None:
        if self.autoplay_id is not None:
            self._stop_autoplay()
            self.status_var.set("Auto Play paused.")
            return
        if not self.steps:
            return
        if self.current_step_index >= len(self.steps) - 1:
            self._show_step(0)
        self.play_button.configure(text="Ⅱ Pause")
        self._autoplay_tick()

    def _autoplay_tick(self) -> None:
        if self.current_step_index + 1 >= len(self.steps):
            self._stop_autoplay()
            self.status_var.set("Auto Play finished. The full search trace is available in the event list.")
            return
        self._show_step(self.current_step_index + 1)
        self.autoplay_id = self.root.after(650, self._autoplay_tick)

    def _stop_autoplay(self) -> None:
        if self.autoplay_id is not None:
            try:
                self.root.after_cancel(self.autoplay_id)
            except tk.TclError:
                pass
            self.autoplay_id = None
        if hasattr(self, "play_button"):
            self.play_button.configure(text="▶ Auto Play")

    def _reset(self) -> None:
        self._stop_autoplay()
        self.result = None
        self.steps = ()
        self.current_step_index = -1
        self.active_algorithm = None
        self.trace_list.delete(0, tk.END)
        self.trace_message.configure(text="Run BFS or DFS to generate an explanation of each algorithm operation.")
        for metric in self.metric_vars:
            metric.set("—")
        self.next_button.configure(state="disabled")
        self.play_button.configure(state="disabled")
        start_id = self._selected_node_id(self.start_var.get())
        goal_id = self._selected_node_id(self.goal_var.get())
        self.graph_canvas.set_state(self.scenario, start=start_id, goal=goal_id)


def main() -> None:
    """Create the application window and enter Tkinter's event loop."""
    try:
        root = tk.Tk()
        GraphSearchApp(root)
        root.mainloop()
    except Exception as exc:  # Give users a helpful startup error instead of a silent crash.
        try:
            messagebox.showerror("Graph Search Lab could not start", str(exc))
        except tk.TclError:
            print(f"Graph Search Lab could not start: {exc}")
        raise
