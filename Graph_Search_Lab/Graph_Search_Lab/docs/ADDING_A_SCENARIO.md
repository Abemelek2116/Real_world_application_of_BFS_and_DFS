# How to Add Another Scenario

The application's example networks are data-driven. To add another one, create a JSON file inside:

`src/graph_search_lab/data/scenarios/`

Use this structure:

```json
{
  "id": "my_network",
  "name": "My Network",
  "subtitle": "Short explanation shown above the diagram",
  "description": "What this network represents.",
  "context_note": "State clearly whether this is illustrative or operational data.",
  "nodes": [
    {"id": "entrance", "name": "Entrance", "kind": "Start point", "x": 0.1, "y": 0.5},
    {"id": "hall", "name": "Main Hall", "kind": "Corridor", "x": 0.5, "y": 0.5},
    {"id": "exit", "name": "Exit", "kind": "Destination", "x": 0.9, "y": 0.5}
  ],
  "edges": [
    ["entrance", "hall"],
    ["hall", "exit"]
  ],
  "default_start": "entrance",
  "default_goal": "exit"
}
```

## Rules

1. Every node `id` must be unique. Use short IDs without spaces.
2. Every node needs a display `name`, a `kind`, and numeric `x` and `y` positions between `0` and `1`.
3. `x` controls left-to-right placement; `y` controls top-to-bottom placement.
4. Every edge must refer to two existing node IDs and must not connect a node to itself.
5. The graph is undirected: an edge `["A", "B"]` allows movement A-to-B and B-to-A.
6. The order of edges affects the neighbor order, which can affect the DFS traversal order.
7. Set `default_start` and `default_goal` to IDs that exist in the node list.
8. Explain clearly in `context_note` whether the network is illustrative or verified real-world data.

Save the JSON file, restart the application, and the scenario will appear in the dropdown automatically.
