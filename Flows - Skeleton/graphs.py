from collections.abc import Sequence
from typing import Final, Protocol, overload, override

type VertexId = int
type Weight = int


class Graph(Protocol):
    """Abstract base class for different graph implementations.

    Attributes:
        num_vertices (int, const): The number of vertices stored in the graph.
        is_directed (bool, const): Whether the graph is a directed or undirected graph.
    """

    num_vertices: Final[int]
    is_directed: Final[bool]

    def __init__(self, num_vertices: int, is_directed: bool = False) -> None:
        """Initialize a graph.

        Args:
            num_vertices (int): The number of vertices to be handled in the graph.
            is_directed (bool, optional): If the graph is directed. Defaults to False.
        """
        self.num_vertices = num_vertices
        self.is_directed = is_directed

    def set_edge(self, source: VertexId, target: VertexId, weight: Weight | None = 1):
        """Sets or removes an edge connecting `source` and `target`.

        If weight is None: then the edge connecting `source` and `target` is removed.
        Else a new edge is added or the already existing edge is updated.

        Raises:
            ValueError: If source/target is out of bounds or weight is negative.
        """
        ...

    def are_connected(self, source: VertexId, target: VertexId) -> bool:
        """Returns whether `source` and `target` are directly connected.

        Raises:
            ValueError: If the given vertex ids are out of bounds.
        """
        self._raise_for_out_of_bounds(source, target)
        try:
            self.edge_weight(source, target)
            return True
        except ValueError:
            return False

    def edge_weight(self, source: VertexId, target: VertexId) -> Weight:
        """Returns the weight of the edge connecting the vertices `source` and `target`.

        Raises:
            ValueError: If the given vertex ids are out of bounds or \
                the given vertices aren't connected.
        """
        ...

    def outgoing_edges(self, vertex: VertexId) -> list[tuple[VertexId, Weight]]:
        """Returns all outgoing edges of the given vertex as a list of (neighbor, weight).

        Raises:
            ValueError: If the given vertex ids are out of bounds.
        """
        ...

    def edges(self) -> list[tuple[VertexId, VertexId, Weight]]:
        """Returns the edges of this graph."""
        ...

    def adjacency_list(self) -> list[list[tuple[VertexId, Weight]]]:
        """Returns an adjacency list for this graph.

        Returns for each vertex in the graph a list of (neighbor, weight).
        """
        ...

    def adjacency_matrix(self) -> list[list[Weight | None]]:
        """Returns an adjacency matrix (`num_vertices` X `num_vertices`) for this graph.

        The first index in the adjacency matrix is the `source`, the
        second one is `target` and the value in the matrix is either `None` if
        there is no edge between `source` and `target` or it is the weight of the edge.
        """
        ...

    def _raise_for_out_of_bounds(self, *vertices: VertexId):
        """Raises ValueError if any of the given vertices is out of bounds."""
        for vertex in vertices:
            if vertex < 0 or vertex >= self.num_vertices:
                raise ValueError(
                    f"Vertex id {vertex} is out of bounds for this graph. "
                    f"(num_vertices={self.num_vertices})."
                )


class EdgeListGraph(Graph):
    """Implementation of a graph using an edge list as internal data structure."""

    @overload
    def __init__(self, num_vertices: int, is_directed: bool = False) -> None:
        """Initializes a new EdgeListGraph."""

    @overload
    def __init__(
        self,
        num_vertices: int,
        is_directed: bool,
        edges: list[tuple[VertexId, VertexId, Weight]],
    ):
        """Initializes a new EdgeListGraph using the given edges.

        Used for testing.
        """

    def __init__(
        self,
        num_vertices: int,
        is_directed: bool = False,
        edges: list[tuple[VertexId, VertexId, Weight]] | None = None,
    ):
        super().__init__(num_vertices, is_directed)
        self._edges = edges or []

    @override
    def set_edge(self, source: VertexId, target: VertexId, weight: Weight | None = 1):
        """Sets or removes an edge connecting `source` and `target`.

        If weight is None: then the edge connecting `source` and `target` is removed.
        Else a new edge is added or the already existing edge is updated.

        Raises:
            ValueError: If source/target is out of bounds or weight is negative.
        """
        self._raise_for_out_of_bounds(source, target)
        if weight is not None and weight < 0:
            raise ValueError("Cannot have negative edge weights.")

        edge_idx = _idx_first_prefix_match(self._edges, (source, target))
        if edge_idx is None and not self.is_directed:
            edge_idx = _idx_first_prefix_match(self._edges, (target, source))

        if edge_idx is not None:
            del self._edges[edge_idx]

        if weight is not None:
            self._edges.append((source, target, weight))

    @override
    def edge_weight(self, source: VertexId, target: VertexId) -> Weight:
        """Returns the weight of the edge connecting the vertices `source` and `target`.

        Raises:
            ValueError: If the given vertex ids are out of bounds or \
                the given vertices aren't connected.
        """
        self._raise_for_out_of_bounds(source, target)

        edge_idx = _idx_first_prefix_match(self._edges, (source, target))
        if edge_idx is not None:
            return self._edges[edge_idx][2]
        if not self.is_directed:
            edge_idx = _idx_first_prefix_match(self._edges, (target, source))
            if edge_idx is not None:
                return self._edges[edge_idx][2]

        raise ValueError(f"Vertices {source}, {target} aren't connected")

    @override
    def outgoing_edges(self, vertex: VertexId) -> list[tuple[VertexId, Weight]]:
        """Returns all outgoing edges of the given vertex as a list of (neighbor, weight).

        Raises:
            ValueError: If the given vertex ids are out of bounds.
        """
        self._raise_for_out_of_bounds(vertex)

        rv = []
        for source, target, weight in self._edges:
            if source == vertex:
                rv.append((target, weight))
            elif not self.is_directed and target == vertex:
                rv.append((source, weight))

        return rv

    @override
    def edges(self) -> list[tuple[VertexId, VertexId, Weight]]:
        """Returns the edges of this graph."""
        return self._edges

    @override
    def adjacency_list(self) -> list[list[tuple[VertexId, Weight]]]:
        """Returns an adjacency list for this graph.

        Returns for each vertex in the graph a list of (neighbor, weight).
        """
        adj_list = [[] for _ in range(self.num_vertices)]
        for source, target, weight in self._edges:
            adj_list[source].append((target, weight))
            if not self.is_directed and source != target:
                adj_list[target].append((source, weight))
        return adj_list

    @override
    def adjacency_matrix(self) -> list[list[Weight | None]]:
        """Returns an adjacency matrix (`num_vertices` X `num_vertices`) for this graph.

        The first index in the adjacency matrix is the `source`, the
        second one is `target` and the value in the matrix is either `None` if
        there is no edge between `source` and `target` or it is the weight of the edge.
        """
        adj_matrix: list[list[int | None]] = [
            [None] * self.num_vertices for _ in range(self.num_vertices)
        ]
        for source, target, weight in self._edges:
            adj_matrix[source][target] = weight
            if not self.is_directed:
                adj_matrix[target][source] = weight

        return adj_matrix


class AdjacencyListGraph(Graph):
    """Implementation of a graph using an adjacency list as an internal data structure."""

    @overload
    def __init__(self, num_vertices: int, is_directed: bool = False):
        """Initializes a new AdjacencyListGraph."""

    @overload
    def __init__(
        self,
        num_vertices: int,
        is_directed: bool,
        adjacency_list: list[list[tuple[VertexId, Weight]]],
    ):
        """Initializes a new AdjacencyListGraph using given adjacency list.

        Used for testing.
        """

    def __init__(
        self,
        num_vertices: int,
        is_directed: bool = False,
        adjacency_list: list[list[tuple[VertexId, Weight]]] | None = None,
    ):
        super().__init__(num_vertices, is_directed)
        self._adjacency_list: list[list[tuple[VertexId, Weight]]]
        if adjacency_list is None:
            self._adjacency_list = [[] for _ in range(num_vertices)]
        else:
            assert len(adjacency_list) == num_vertices
            self._adjacency_list = adjacency_list

    @override
    def set_edge(self, source: VertexId, target: VertexId, weight: Weight | None = 1):
        """Sets or removes an edge connecting `source` and `target`.

        If weight is None: then the edge connecting `source` and `target` is removed.
        Else a new edge is added or the already existing edge is updated.

        Raises:
            ValueError: If source/target is out of bounds or weight is negative.
        """
        self._raise_for_out_of_bounds(source, target)
        if weight is not None and weight < 0:
            raise ValueError("Cannot have negative edge weights.")

        edge_idx = _idx_first_prefix_match(self._adjacency_list[source], (target,))
        if edge_idx is not None:
            del self._adjacency_list[source][edge_idx]

        if not self.is_directed and source != target:
            edge_idx = _idx_first_prefix_match(self._adjacency_list[target], (source,))
            if edge_idx is not None:
                del self._adjacency_list[target][edge_idx]

        if weight is not None:
            self._adjacency_list[source].append((target, weight))
            if not self.is_directed and source != target:
                self._adjacency_list[target].append((source, weight))

    @override
    def edge_weight(self, source: VertexId, target: VertexId) -> Weight:
        """Returns the weight of the edge connecting the vertices `source` and `target`.

        Raises:
            ValueError: If the given vertex ids are out of bounds or \
                the given vertices aren't connected.
        """
        self._raise_for_out_of_bounds(source, target)

        for neighbor, weight in self._adjacency_list[source]:
            if neighbor == target:
                return weight

        raise ValueError(f"Vertices {source}, {target} aren't connected")

    @override
    def outgoing_edges(self, vertex: VertexId) -> list[tuple[VertexId, Weight]]:
        """Returns all outgoing edges of the given vertex as a list of (neighbor, weight).

        Raises:
            ValueError: If the given vertex ids are out of bounds.
        """
        self._raise_for_out_of_bounds(vertex)

        return self._adjacency_list[vertex]

    @override
    def edges(self) -> list[tuple[VertexId, VertexId, Weight]]:
        """Returns the edges of this graph."""
        rv = []
        for vertex in range(self.num_vertices):
            for neighbor, weight in self._adjacency_list[vertex]:
                if self.is_directed or vertex <= neighbor:
                    rv.append((vertex, neighbor, weight))

        return rv

    @override
    def adjacency_list(self) -> list[list[tuple[VertexId, Weight]]]:
        """Returns an adjacency list for this graph.

        Returns for each vertex in the graph a list of (neighbor, weight).
        """
        return self._adjacency_list

    @override
    def adjacency_matrix(self) -> list[list[Weight | None]]:
        """Returns an adjacency matrix (`num_vertices` X `num_vertices`) for this graph.

        The first index in the adjacency matrix is the `source`, the
        second one is `target` and the value in the matrix is either `None` if
        there is no edge between `source` and `target` or it is the weight of the edge.
        """
        adj_matrix: list[list[int | None]] = [
            [None] * self.num_vertices for _ in range(self.num_vertices)
        ]
        for vertex in range(self.num_vertices):
            for neighbor, weight in self._adjacency_list[vertex]:
                adj_matrix[vertex][neighbor] = weight

        return adj_matrix


class AdjacencyMatrixGraph(Graph):
    """Implementation of a graph using an adjacency matrix as an internal data structure."""

    @overload
    def __init__(self, num_vertices: int, is_directed: bool = False):
        """Initializes a new AdjacencyMatrixGraph."""

    @overload
    def __init__(
        self,
        num_vertices: int,
        is_directed: bool,
        adjacency_matrix: list[list[Weight | None]],
    ):
        """Initializes a new AdjacencyMatrixGraph using given adjacency matrix.

        Used for testing.
        """

    def __init__(
        self,
        num_vertices: int,
        is_directed: bool = False,
        adjacency_matrix: list[list[Weight | None]] | None = None,
    ):
        super().__init__(num_vertices, is_directed)
        self._adjacency_matrix: list[list[int | None]]
        if adjacency_matrix is None:
            self._adjacency_matrix = [
                [None] * num_vertices for _ in range(num_vertices)
            ]
        else:
            self._adjacency_matrix = adjacency_matrix

    @override
    def set_edge(self, source: VertexId, target: VertexId, weight: Weight | None = 1):
        """Sets or removes an edge connecting `source` and `target`.

        If weight is None: then the edge connecting `source` and `target` is removed.
        Else a new edge is added or the already existing edge is updated.

        Raises:
            ValueError: If source/target is out of bounds or weight is negative.
        """
        self._raise_for_out_of_bounds(source, target)
        if weight is not None and weight < 0:
            raise ValueError("Cannot have negative edge weights.")

        self._adjacency_matrix[source][target] = weight
        if not self.is_directed:
            self._adjacency_matrix[target][source] = weight

    @override
    def edge_weight(self, source: VertexId, target: VertexId) -> Weight:
        """Returns the weight of the edge connecting the vertices `source` and `target`.

        Raises:
            ValueError: If the given vertex ids are out of bounds or \
                the given vertices aren't connected.
        """
        self._raise_for_out_of_bounds(source, target)
        weight = self._adjacency_matrix[source][target]
        if weight is None:
            raise ValueError(f"Vertices {source}, {target} aren't connected")

        return weight

    @override
    def outgoing_edges(self, vertex: VertexId) -> list[tuple[VertexId, Weight]]:
        """Returns all outgoing edges of the given vertex as a list of (neighbor, weight).

        Raises:
            ValueError: If the given vertex ids are out of bounds.
        """
        self._raise_for_out_of_bounds(vertex)
        return [
            (neighbor, weight)
            for neighbor, weight in enumerate(self._adjacency_matrix[vertex])
            if weight is not None
        ]

    @override
    def edges(self) -> list[tuple[VertexId, VertexId, Weight]]:
        """Returns the edges of this graph."""
        rv = []
        for vertex in range(self.num_vertices):
            for neighbor, weight in enumerate(self._adjacency_matrix[vertex]):
                if weight is not None and (self.is_directed or vertex <= neighbor):
                    rv.append((vertex, neighbor, weight))

        return rv

    @override
    def adjacency_list(self) -> list[list[tuple[VertexId, Weight]]]:
        """Returns an adjacency list for this graph.

        Returns for each vertex in the graph a list of (neighbor, weight).
        """
        return [
            [
                (neighbor, weight)
                for neighbor, weight in enumerate(row)
                if weight is not None
            ]
            for row in self._adjacency_matrix
        ]

    @override
    def adjacency_matrix(self) -> list[list[Weight | None]]:
        """Returns an adjacency matrix (`num_vertices` X `num_vertices`) for this graph.

        The first index in the adjacency matrix is the `source`, the
        second one is `target` and the value in the matrix is either `None` if
        there is no edge between `source` and `target` or it is the weight of the edge.
        """
        return self._adjacency_matrix


def _idx_first_prefix_match(lst: Sequence[Sequence], match_to: Sequence) -> int | None:
    """Returns the index of the first element whose prefix is equal to `match_to`.

    The prefix of a sequence is in this case just the first `len(match_to)` elements.
    """
    for i, element in enumerate(lst):
        if all(a == b for a, b in zip(element, match_to)):
            return i
    return None
