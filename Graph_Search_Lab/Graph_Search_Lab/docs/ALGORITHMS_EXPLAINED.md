# BFS and DFS — Detailed Learning Notes

## 1. First understand the graph

A graph is a model of objects and the direct connections between them.

- **Vertex / node:** the place or object being represented, such as a campus building, metro station, hospital department, or warehouse junction.
- **Edge:** a direct connection between two nodes.
- **Path:** a sequence of connected nodes from a start to a destination.
- **Frontier:** nodes discovered by the search but not yet fully explored.
- **Visited:** nodes the algorithm has already examined.

This application uses undirected, unweighted graphs. An edge means movement is possible in both directions, and each edge is treated as one equal-cost step.

## 2. Breadth-First Search (BFS)

BFS explores the graph **level by level**. It first examines the start node, then all nodes one connection away, then all nodes two connections away, and so on.

BFS uses a **queue**. A queue follows FIFO: first in, first out.

### BFS procedure

1. Put the start node into the queue.
2. Mark the start node as discovered so it is not added repeatedly.
3. Remove the first node from the queue.
4. If it is the destination, reconstruct and return the path.
5. Otherwise, add each undiscovered neighbor to the back of the queue and record its parent.
6. Repeat until the destination is found or the queue becomes empty.

### Campus example

Start: **MIT Dormitory**. Destination: **Class Rooms**.

The shortest-hop path in the supplied campus graph is:

`MIT Dormitory → Northern Road Junction → MIT Main Academic Area → Central Road Junction → Class Rooms`

This path has four edges. BFS returns a path with the fewest edges because all connections have equal cost in this model.

### Why BFS is useful

- Finding the fewest transfers in an unweighted station network.
- Finding the fewest corridor connections in a simplified building graph.
- Finding the minimum number of moves in an unweighted puzzle or grid.

### Important limitation

BFS does **not** automatically minimize physical distance, time, fuel, fares, or risk. If one edge is 20 metres and another is 2 kilometres, ordinary BFS still counts each as one edge. For weighted routes, consider Dijkstra's algorithm or A* with suitable cost data.

## 3. Depth-First Search (DFS)

DFS follows one branch as deeply as possible. When the current node has no undiscovered neighbor, DFS **backtracks** to the previous node and tries another branch.

DFS uses a **stack** (last in, first out) or recursion. This application uses an explicit stack so that each movement and backtrack can be displayed as an event.

### DFS procedure

1. Put the start node on the stack and mark it discovered.
2. Look at the most recently added node.
3. If it has an undiscovered neighbor, move to that neighbor and push it onto the stack.
4. If it has no undiscovered neighbor, pop it from the stack: this is backtracking.
5. Continue until the destination is reached or the stack becomes empty.

### Warehouse example

The warehouse scenario is deliberately arranged so a depth-first walk can follow a long branch before reaching Dispatch Bay. BFS can compare all nearer branches first and may reach the destination with fewer connections.

The exact DFS order depends on the neighbor order in the scenario JSON file. Changing the order of the `edges` list can change the DFS traversal even when the underlying set of connections is the same.

### Warehouse comparison in this application

Choose **Warehouse Aisle Grid**, with Loading Dock as the start and Dispatch Bay as the destination. The graph includes a short dead-end spur at Packing Area.

- BFS explores by levels and finds a path with **6 connections**.
- DFS follows the configured neighbor order, visits the Packing Area spur, records a **backtrack** event, and then reaches Dispatch Bay with a **10-connection** first-discovered path.

This is a deliberately clear demonstration that DFS explores deeply but does not guarantee the fewest-edge path.

### Why DFS is useful

- Exploring all reachable locations in a network.
- Detecting connected regions and discovering graph structure.
- Traversing file/folder-like hierarchies or dependency graphs.
- Exploring branches in puzzles and backtracking problems.

### Important limitation

DFS does **not** guarantee the shortest path. It can find a destination quickly by chance, or explore a long branch and backtrack before reaching it.

## 4. BFS vs DFS

| Feature | BFS | DFS |
|---|---|---|
| Main structure | Queue | Stack / recursion |
| Exploration pattern | Level by level | Deep branch first |
| Backtracking | Not its defining behavior | Essential behavior |
| Shortest path | Yes, for unweighted/equal-cost edges | Not guaranteed |
| Typical use | Fewest hops/transfers | Exploration and structural traversal |
| Time complexity | O(V + E) | O(V + E) |
| Space complexity | O(V) | O(V) in this implementation's worst case |

`V` is the number of vertices and `E` is the number of edges. These complexity bounds assume an adjacency-list graph.

## 5. Understanding the live trace

Each line in the application trace represents an operation:

- **start:** initializes the queue or stack.
- **discover:** a new node has been found and added to the frontier.
- **expand:** BFS removes a node from the front of its queue and examines it.
- **visit:** DFS moves deeper into a newly discovered node.
- **backtrack:** DFS has exhausted the current node's unvisited neighbors and returns to its parent.
- **goal found:** the destination has been reached and the path is reconstructed.
- **not found:** the frontier became empty before reaching the destination.

The yellow highlight represents the current frontier (queue or stack). The event list lets you select any step and inspect that exact search state.

## 6. Real-world caution

The campus network is based on the location names and connections in the supplied student project. The metro, hospital, and warehouse networks are illustrative training models created for this learning application. None is an official or live navigation source. Before using graph search in a real facility, verify the layout, legal paths, accessibility, one-way restrictions, measured edge costs, and safety requirements.
