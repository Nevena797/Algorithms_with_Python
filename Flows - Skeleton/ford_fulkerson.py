"""Algorithms and Datastructures 2 - Ford Fulkerson"""

from collections import deque
from min_heap import MinHeap
from graphs import (
    Graph,
    VertexId,
    EdgeListGraph,
)  # add import for whatever graph implementation works for you


def find_optimal_path(
        graph: Graph, source: VertexId, target: VertexId
) -> list[VertexId]:
    """Returns an optimal path from `source` to `target` in `graph`.

    An optimal path is defined as a path with the maximal minimum capacity among edges in the path.

    Returns:
        list[VertexId]: Every node visited in the path in order. Empty list if no path exists.
    """

    heap = MinHeap()

    best = {source: float("inf")}
    parent = {}

    heap.push((-float("inf"), source))

    while not heap.is_empty():
        priority, vertex = heap.pop()
        current_capacity = - priority

        if current_capacity < best[vertex]:
            continue

        if vertex == target:
            path = []

            while vertex != source:
                path.append(vertex)
                vertex = parent[vertex]

            path.append(source)
            path.reverse()

            return path

        for neighbor, capacity in graph.outgoing_edges(vertex):
            if capacity <= 0:
                continue
            candidate = min(current_capacity, capacity)

            if candidate > best.get(neighbor, 0):
                best[neighbor] = candidate
                parent[neighbor] = vertex

                heap.push((-candidate, neighbor))

    return []


def find_bfs_path(graph: Graph, source: VertexId, target: VertexId) -> list[VertexId]:
    """Returns a path from `source` to `target` in `graph` using bfs.

    Returns:
        list[VertexId]: Every node visited in the path in order. Empty list if no path exists.
    """
    # ! Use this implementation if you don't manage to implement `find_optimal_path`

    queue = deque[VertexId]()
    queue.append(source)
    visited: dict[VertexId, VertexId] = {}
    while len(queue) > 0:
        element = queue.popleft()
        if element == target:
            break
        for neighbor, capacity in graph.outgoing_edges(element):
            if neighbor not in visited and capacity > 0:
                visited[neighbor] = element
                queue.append(neighbor)

    if target not in visited:
        return []
    path = []
    element = target
    while element != source:
        path.append(element)
        element = visited[element]
    path.append(source)
    path.reverse()
    return path


def increase_flow_on_path(
        residual_graph: Graph,
        current_flow: Graph,
        augmenting_path: list[VertexId],
        flow_increase: int,
):
    """Increases the flow among `augmenting_path` by `flow_increase`.

    Updates `residual_graph` and `current_flow` in accordance to the increased flow.
    """
    for u, v in zip(augmenting_path, augmenting_path[1:]):
        forward = residual_graph.edge_weight(u, v)
        backward = residual_graph.edge_weight(v, u)

        residual_graph.set_edge(u, v, forward - flow_increase)
        residual_graph.set_edge(v, u, backward + flow_increase)

        if current_flow.are_connected(u, v):
            flow = current_flow.edge_weight(u, v)
            current_flow.set_edge(u, v, flow + flow_increase)
        else:
            flow = current_flow.edge_weight(v, u)
            current_flow.set_edge(v, u, flow - flow_increase)


def initialize_residual_graph_and_flow(graph: Graph) -> tuple[Graph, Graph]:
    """Initializes a residual and flow graph according matching to the given graph.

    Note that the given graph, residual graph and flow graph are all directed graphs.

    Returns:
        tuple[Graph, Graph]: (residual_graph, flow_graph)
    """
    residual_graph = EdgeListGraph(
        graph.num_vertices, is_directed=True
    )

    flow_graph = EdgeListGraph(
        graph.num_vertices, is_directed=True
    )

    for u, v, capacity in graph.edges():
        residual_graph.set_edge(u, v, capacity)
        residual_graph.set_edge(v, u, 0)

        flow_graph.set_edge(u, v, 0)

    return residual_graph, flow_graph


def calculate_maximal_flow_increase(
        residual_graph: Graph, augmenting_path: list[VertexId]
) -> int:
    """Calculates how much the flow can be increased among `augmenting_path`."""
    # this minimal implementation suffices to get ford-fulkerson to work
    if len(augmenting_path) < 2:
        return 0

    capacities = []

    for u, v in zip(augmenting_path, augmenting_path[1:]):
        capacity = residual_graph.edge_weight(u, v)
        capacities.append(capacity)

    return min(capacities)


def ford_fulkerson(graph: Graph, source: VertexId, sink: VertexId) -> tuple[int, Graph]:
    """Executes the ford-fulkerson algorithm on `graph`.

    Returns:
        tuple[int, Graph]: The maximal flow found and the corresponding flow graph.

    Note:
        The flow graph contains an edge for each edge in `graph`.
        Some edges may have a value of 0.
    """
    residual_graph, current_flow = initialize_residual_graph_and_flow(graph)

    max_flow = 0

    while True:
        augmenting_path = find_optimal_path(
            residual_graph, source, sink
        )

        flow_increase = calculate_maximal_flow_increase(
            residual_graph, augmenting_path
        )

        if flow_increase == 0:
            break

        increase_flow_on_path(
            residual_graph,
            current_flow,
            augmenting_path,
            flow_increase
        )

        max_flow += flow_increase

    return max_flow, current_flow
