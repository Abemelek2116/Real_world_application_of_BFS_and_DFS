# Graph Search Lab — BFS & DFS Visual Learning Application

A desktop application that demonstrates **Breadth-First Search (BFS)** and **Depth-First Search (DFS)** on realistic, editable graph scenarios. It is designed as a complete learning project: you can inspect the source code, change the data, watch every step, and run automated tests.

The original MIT Campus Navigator project is retained as the starting example. This expanded version also includes a metro-style station network, a hospital wayfinding model, and a warehouse aisle grid.

> **Important:** The MIT campus graph preserves the seven location names and eight connections from the supplied repository, but its on-screen positions are schematic. The other scenarios are illustrative teaching models. They are not official maps, live transit data, clinical instructions, or operational robot routes.

## 1. What the application does

- Lets you choose one of four network scenarios.
- Lets you select a starting location and destination.
- Runs BFS to find a path with the **fewest edges** in an unweighted graph.
- Runs DFS to explore deeply, backtrack, and return the first path it discovers.
- Draws the explored graph, frontier, discovery tree, and resulting path.
- Records a detailed trace event for each important queue/stack operation.
- Lets you move through the trace one step at a time, auto-play it, or select an event from the trace list.
- Includes automated tests for the algorithms and scenario data.

## 2. Folder organization

```text
Graph_Search_Lab/
│
├── main.py                         # Simple launcher: python main.py
├── README.md                       # Main setup and project guide
├── requirements.txt                # No third-party runtime dependencies
├── pyproject.toml                  # Python package and command configuration
├── .gitignore                      # Files Git should ignore
│
├── src/
│   └── graph_search_lab/
│       ├── __init__.py             # Package version
│       ├── __main__.py              # Enables: python -m graph_search_lab
│       ├── models.py                # Node, Edge, Scenario, SearchStep, SearchResult
│       ├── graph.py                 # Adjacency-list graph and connectivity checks
│       ├── algorithms.py            # BFS, DFS, path reconstruction, trace events
│       ├── scenario_loader.py       # Reads and validates scenario JSON files
│       │
│       ├── data/
│       │   └── scenarios/
│       │       ├── campus.json      # MIT campus teaching graph
│       │       ├── metro.json       # City metro-style network
│       │       ├── hospital.json    # Hospital department wayfinding model
│       │       └── warehouse.json   # Warehouse aisle-intersection grid
│       │
│       └── ui/
│           ├── __init__.py
│           ├── app.py               # Main Tkinter window and controls
│           └── graph_canvas.py      # Draws nodes, edges, frontier, and paths
│
├── docs/
│   ├── ALGORITHMS_EXPLAINED.md      # Detailed BFS/DFS learning notes and examples
│   └── ADDING_A_SCENARIO.md         # How to add a fifth or custom scenario
│
├── tests/
│   ├── test_algorithms.py          # BFS/DFS behavior tests
│   └── test_scenarios.py           # Scenario structure and connectivity tests
│
└── assets/
    └── README.md                   # Notes about optional visual assets
```

## 3. What goes into each file

### Project-root files

| File | What you put in it / what it does |
|---|---|
| `main.py` | The launcher. It adds the `src` directory to Python's import path and starts the desktop app. You normally do not need to edit it. |
| `README.md` | Project overview, folder map, setup, usage, and troubleshooting. |
| `requirements.txt` | Third-party packages needed at runtime. It is intentionally empty apart from comments because this version uses Python's standard library. |
| `pyproject.toml` | Package metadata, supported Python version, install settings, and the `graph-search-lab` command. |
| `.gitignore` | Excludes virtual environments, caches, and generated build files from Git. |

### `src/graph_search_lab/`

| File | Responsibility |
|---|---|
| `models.py` | Defines the data structures used throughout the project. A `Node` is a location; an `Edge` is a connection; a `Scenario` is a complete network; a `SearchStep` is one trace event; and a `SearchResult` is the final algorithm output. |
| `graph.py` | Builds an adjacency-list graph, returns a node's neighbors, checks node IDs, and calculates connected components. |
| `algorithms.py` | Contains the actual BFS and DFS implementations. Both produce the path, visited order, discovery-tree edges, and a full sequence of trace events. |
| `scenario_loader.py` | Reads JSON scenario files and validates node IDs, display names, coordinates, edges, and default start/end locations. |
| `__init__.py` | Marks the folder as a Python package and records the version. |
| `__main__.py` | Allows the app to be started with `python -m graph_search_lab` after installation. |

### `src/graph_search_lab/ui/`

| File | Responsibility |
|---|---|
| `app.py` | Creates the application window, dropdowns, BFS/DFS buttons, step controls, auto-play, metrics, and trace list. It connects the interface to the graph and algorithms. |
| `graph_canvas.py` | Draws the scenario as a node-and-edge diagram. It colors visited nodes, the queue/stack frontier, the search tree, and the final path. |
| `__init__.py` | Marks the UI folder as a Python package. |

### `src/graph_search_lab/data/scenarios/`

These JSON files are the network data. They contain node IDs, display names, categories, normalized drawing positions, connections, and default endpoints. The algorithms do not need to be rewritten when you edit or add scenario data.

### `docs/`, `tests/`, and `assets/`

- `docs/ALGORITHMS_EXPLAINED.md` explains the algorithms, their data structures, trace events, complexity, and limitations.
- `docs/ADDING_A_SCENARIO.md` gives a copyable JSON template for creating another network.
- `tests/` contains automated checks. These are not required to launch the GUI, but they help you confirm that changes have not broken BFS/DFS.
- `assets/` is reserved for optional images or exported diagrams. This application draws its graphs directly, so no image asset is required to run it.

## 4. Requirements

- Python **3.10 or newer**.
- Tkinter, which is included with standard Python installations on most Windows and macOS systems.
- No third-party runtime packages are required.

On some Linux distributions, Tkinter is installed separately. For example, Debian/Ubuntu users may need:

```bash
sudo apt install python3-tk
```

## 5. Installation and running

### Windows

1. Extract `Graph_Search_Lab.zip` into a normal folder, for example `C:\Projects\Graph_Search_Lab`.
2. Open that folder in VS Code, or open Command Prompt / PowerShell in the folder.
3. Check Python:

   ```powershell
   python --version
   ```

4. (Recommended) Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

5. Run the application directly from the project folder:

   ```powershell
   python main.py
   ```

   You do not need to install third-party runtime packages. Creating a virtual environment is optional but recommended for keeping your Python projects separate.

6. Optional: to register the `graph-search-lab` command on your computer, install the local project with `python -m pip install -e .`, then run `graph-search-lab`. This installation step is not necessary when using `python main.py`.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python main.py
```

If `python` is the command for Python 3 on your system, you can use `python` instead of `python3`.

## 6. How to use the application

1. Choose a scenario from the dropdown.
2. Choose a start location and a destination.
3. Click **Run BFS** or **Run DFS**.
4. Click **Next Step** to move through the search one operation at a time, or click **Auto Play**.
5. Select any line in the trace list to inspect that specific state.
6. Compare the visited locations, path, frontier, and backtracking behavior.
7. For the clearest comparison, choose **Warehouse Aisle Grid** and keep its default endpoints (Loading Dock to Dispatch Bay). In this teaching graph, BFS finds a 6-connection path; DFS first explores a dead-end spur, backtracks, and then reaches the destination using a 10-connection path.
8. Click **Reset** or choose another scenario to begin again.

### Visual meaning

- Green node: selected starting location.
- Red node: destination.
- Light blue nodes/edges: BFS explored state.
- Light orange nodes/edges: DFS explored state.
- Yellow nodes: current frontier (queue or stack).
- Thick green line: BFS result path.
- Thick orange line: DFS's first discovered path.

## 7. Application previews

The screenshots below show the Warehouse Aisle Grid after each algorithm completes. The green BFS path uses fewer connections; the orange DFS path shows the longer first-discovered route after exploring the dead-end Packing Area spur.

### BFS result

![Graph Search Lab BFS preview](assets/bfs_warehouse_preview.png)

### DFS result

![Graph Search Lab DFS preview](assets/dfs_warehouse_preview.png)

## 8. Understand the difference

| Question | BFS | DFS |
|---|---|---|
| How does it explore? | Level by level | As deep as possible, then backtracks |
| Main data structure | Queue (FIFO) | Stack (LIFO) |
| Does it find the fewest edges? | Yes, when edges have equal cost | Not guaranteed |
| What does this app display? | Queue expansion and shortest-hop path | Stack path, visits, and backtracking |

**Do not confuse fewest connections with shortest physical distance.** BFS treats every edge as equal. If a route must account for measured distance, time, cost, or risk, the graph needs weighted edges and a suitable weighted search algorithm.

For a deeper explanation, read `docs/ALGORITHMS_EXPLAINED.md`.

## 9. Run the automated tests

From the project root, with Python installed:

```bash
python -m unittest discover -s tests -v
```

The tests verify the original campus BFS path, DFS backtracking, a case where DFS returns a longer path than BFS, unreachable destinations, and scenario-file consistency.

## 10. Customize the project

- To change campus locations or connections, edit `src/graph_search_lab/data/scenarios/campus.json`.
- To change the order in which DFS explores branches, change the order of connections in that scenario's `edges` array.
- To add a new case study, create another `.json` file in `src/graph_search_lab/data/scenarios/`. The app discovers it automatically on restart.
- To change colors, labels, or drawing behavior, edit `src/graph_search_lab/ui/graph_canvas.py`.
- To change the window layout or controls, edit `src/graph_search_lab/ui/app.py`.
- To change search behavior, edit `src/graph_search_lab/algorithms.py` and rerun the tests.

See `docs/ADDING_A_SCENARIO.md` before creating a new scenario.

## 11. Current limitations

This is an educational graph-search application, not a production navigation product. It does not use GPS, live maps, traffic, transit schedules, building access controls, obstacle detection, measured distances, or turn-by-turn directions. The included real-world contexts are deliberately simplified so the graph algorithms remain visible and understandable.
