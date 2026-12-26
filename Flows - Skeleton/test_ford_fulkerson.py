"""Unit tests for Algorithms and Data Structures 2 AI - Ford Fulkerson."""

import ast
import importlib.util
import pkgutil
import sys
from pathlib import Path

import pytest
from ford_fulkerson import (
    calculate_maximal_flow_increase,
    find_optimal_path,
    ford_fulkerson,
    increase_flow_on_path,
    initialize_residual_graph_and_flow,
)
from graphs import Graph, VertexId, Weight

try:
    from conftest import assignment, course, points  # type: ignore

    course("Algorithms and Data Structures 2")
    assignment("Ford Fulkerson")
except ImportError:

    def points(points: float):
        return lambda function: function


#! Change the imported Graph type depending on what you've successfully implemented
from graphs import EdgeListGraph as ImplementedGraphType


def build_graph(edges: list[tuple[VertexId, VertexId, Weight]]) -> Graph:
    num_vertices = max(max(edge[0], edge[1]) for edge in edges) + 1
    graph = ImplementedGraphType(num_vertices, is_directed=True)
    for edge in edges:
        graph.set_edge(*edge)
    return graph


@points(0)
def test_environment():
    allowed_modules = set(sys.stdlib_module_names) | {
        "pytest",
        "pytest_timeout",
        "conftest"
    }
    for module in pkgutil.iter_modules([str(Path.cwd())]):
        allowed_modules.add(module.name)

    for python_file in Path.cwd().rglob("*.py"):
        for node in ast.walk(ast.parse(python_file.read_text())):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                modules = [node.module] if node.module else []
            else:
                continue
            for module in modules:
                assert module.split(".")[0] in allowed_modules, (
                    f"{python_file}:{node.lineno}: import of external library detected.\n"
                    f"The module {module.split(".")[0]} is not available during grading"
                    " possibly resulting in a non-executable script."
                )
    
    assert sys.version_info < (3, 15), (
        "Python version higher than in grading. We use python 3.14, your version: "
        f"{sys.version_info.major}.{sys.version_info.minor}. "
        "Your script might crash during grading when using new features."
    )


@points(1)
def test_increase_flow_on_path_forward():

    residual_graph = build_graph([(0, 1, 3), (1, 0, 0), (1, 2, 3), (2, 1, 0)])
    flow_graph = build_graph([(0, 1, 0), (1, 2, 0)])
    increase_flow_on_path(residual_graph, flow_graph, [0, 1, 2], 3)
    assert set(residual_graph.edges()) == {
        (0, 1, 0),
        (1, 0, 3),
        (1, 2, 0),
        (2, 1, 3),
    }, "`increase_flow_on_path` must update the residual graph accordingly"
    assert set(flow_graph.edges()) == {
        (0, 1, 3),
        (1, 2, 3),
    }, "`increase_flow_on_path` must update the current flow graph accordingly"


@points(1.5)
def test_increase_flow_on_path_backward():

    residual_graph = build_graph([(0, 1, 0), (1, 0, 3), (1, 2, 0), (2, 1, 3)])
    flow_graph = build_graph([(0, 1, 3), (1, 2, 3)])
    increase_flow_on_path(residual_graph, flow_graph, [2, 1, 0], 3)
    assert set(residual_graph.edges()) == {
        (0, 1, 3),
        (1, 0, 0),
        (1, 2, 3),
        (2, 1, 0),
    }, "`increase_flow_on_path` must update the residual graph accordingly"
    assert set(flow_graph.edges()) == {
        (0, 1, 0),
        (1, 2, 0),
    }, "`increase_flow_on_path` must update the current flow graph accordingly"


@points(3)
def test_increase_flow_on_path_on_lecture_example():
    # fmt: off
    residual_graph = build_graph([
        (0, 1, 5), (1, 0, 0),
        (0, 2, 4), (2, 0, 0),
        (1, 3, 3), (3, 1, 0),
        (2, 4, 3), (4, 2, 0),
        (3, 2, 3), (2, 3, 0),
        (3, 5, 3), (5, 3, 0),
        (4, 5, 5), (5, 4, 0),
    ])
    flow_graph = build_graph([
        (0, 1, 0),
        (0, 2, 0),
        (1, 3, 0),
        (2, 4, 0),
        (3, 2, 0),
        (3, 5, 0),
        (4, 5, 0)
    ])

    increase_flow_on_path(residual_graph, flow_graph, [0, 1, 3, 5], 1)
    assert set(residual_graph.edges()) == {
            (0, 1, 4), (1, 0, 1),
            (0, 2, 4), (2, 0, 0),
            (1, 3, 2), (3, 1, 1),
            (2, 4, 3), (4, 2, 0),
            (3, 2, 3), (2, 3, 0),
            (3, 5, 2), (5, 3, 1),
            (4, 5, 5), (5, 4, 0),
        }
    assert set(flow_graph.edges()) == {
            (0, 1, 1),
            (0, 2, 0),
            (1, 3, 1),
            (2, 4, 0),
            (3, 2, 0),
            (3, 5, 1),
            (4, 5, 0)
        }

    increase_flow_on_path(residual_graph, flow_graph, [0, 2, 4, 5], 1)
    assert set(residual_graph.edges()) == {
            (0, 1, 4), (1, 0, 1),
            (0, 2, 3), (2, 0, 1),
            (1, 3, 2), (3, 1, 1),
            (2, 4, 2), (4, 2, 1),
            (3, 2, 3), (2, 3, 0),
            (3, 5, 2), (5, 3, 1),
            (4, 5, 4), (5, 4, 1),
        }
    assert set(flow_graph.edges()) == {
            (0, 1, 1),
            (0, 2, 1),
            (1, 3, 1),
            (2, 4, 1),
            (3, 2, 0),
            (3, 5, 1),
            (4, 5, 1)
        }

    increase_flow_on_path(residual_graph, flow_graph, [0, 1, 3, 2, 4, 5], 1)
    assert set(residual_graph.edges()) == {
            (0, 1, 3), (1, 0, 2),
            (0, 2, 3), (2, 0, 1),
            (1, 3, 1), (3, 1, 2),
            (2, 4, 1), (4, 2, 2),
            (3, 2, 2), (2, 3, 1),
            (3, 5, 2), (5, 3, 1),
            (4, 5, 3), (5, 4, 2),
        }
    assert set(flow_graph.edges()) == {
            (0, 1, 2),
            (0, 2, 1),
            (1, 3, 2),
            (2, 4, 2),
            (3, 2, 1),
            (3, 5, 1),
            (4, 5, 2)
        }

    increase_flow_on_path(residual_graph, flow_graph, [0, 2, 3, 5], 1)
    assert set(residual_graph.edges()) == {
            (0, 1, 3), (1, 0, 2),
            (0, 2, 2), (2, 0, 2),
            (1, 3, 1), (3, 1, 2),
            (2, 4, 1), (4, 2, 2),
            (3, 2, 3), (2, 3, 0),
            (3, 5, 1), (5, 3, 2),
            (4, 5, 3), (5, 4, 2),
        }
    assert set(flow_graph.edges()) == {
            (0, 1, 2),
            (0, 2, 2),
            (1, 3, 2),
            (2, 4, 2),
            (3, 2, 0),
            (3, 5, 2),
            (4, 5, 2)
        }


    increase_flow_on_path(residual_graph, flow_graph, [0, 1, 3, 2, 4, 5], 1)
    assert set(residual_graph.edges()) == {
            (0, 1, 2), (1, 0, 3),
            (0, 2, 2), (2, 0, 2),
            (1, 3, 0), (3, 1, 3),
            (2, 4, 0), (4, 2, 3),
            (3, 2, 2), (2, 3, 1),
            (3, 5, 1), (5, 3, 2),
            (4, 5, 2), (5, 4, 3),
        }
    assert set(flow_graph.edges()) == {
            (0, 1, 3),
            (0, 2, 2),
            (1, 3, 3),
            (2, 4, 3),
            (3, 2, 1),
            (3, 5, 2),
            (4, 5, 3)
        }

    increase_flow_on_path(residual_graph, flow_graph, [0, 2, 3, 5], 1)
    assert set(residual_graph.edges()) == {
            (0, 1, 2), (1, 0, 3),
            (0, 2, 1), (2, 0, 3),
            (1, 3, 0), (3, 1, 3),
            (2, 4, 0), (4, 2, 3),
            (3, 2, 3), (2, 3, 0),
            (3, 5, 0), (5, 3, 3),
            (4, 5, 2), (5, 4, 3),
        }
    assert set(flow_graph.edges()) == {
            (0, 1, 3),
            (0, 2, 3),
            (1, 3, 3),
            (2, 4, 3),
            (3, 2, 0),
            (3, 5, 3),
            (4, 5, 3)
        }
    # fmt: on


@points(3)
def test_find_optimal_path():

    graph = build_graph(
        [(0, 2, 1), (0, 1, 4), (1, 3, 3), (2, 4, 2), (3, 4, 4), (3, 2, 1)]
    )
    assert find_optimal_path(graph, 0, 4) == [0, 1, 3, 4]

    graph = build_graph(
        [(0, 2, 1), (0, 1, 4), (1, 3, 3), (2, 4, 2), (3, 4, 1), (3, 2, 2)]
    )
    assert find_optimal_path(graph, 0, 4) == [0, 1, 3, 2, 4]

    graph = build_graph(
        [(0, 2, 1), (0, 1, 4), (1, 3, 3), (2, 4, 2), (3, 4, 0), (3, 2, 0)]
    )
    assert find_optimal_path(graph, 0, 4) == [0, 2, 4]


@points(1)
def test_initialize_residual_graph_and_flow():

    graph = build_graph([(0, 1, 3), (1, 2, 3)])
    residual_graph, flow_graph = initialize_residual_graph_and_flow(graph)

    assert set(residual_graph.edges()) == {(0, 1, 3), (1, 0, 0), (1, 2, 3), (2, 1, 0)}
    assert set(flow_graph.edges()) == {(0, 1, 0), (1, 2, 0)}

    graph = build_graph(
        [(0, 1, 5), (0, 2, 4), (1, 3, 3), (2, 4, 3), (3, 2, 3), (3, 5, 3), (4, 5, 5)],
    )
    residual_graph, flow_graph = initialize_residual_graph_and_flow(graph)
    assert set(residual_graph.edges()) == {
        (0, 1, 5),
        (1, 0, 0),
        (0, 2, 4),
        (2, 0, 0),
        (1, 3, 3),
        (3, 1, 0),
        (2, 4, 3),
        (4, 2, 0),
        (3, 2, 3),
        (2, 3, 0),
        (3, 5, 3),
        (5, 3, 0),
        (4, 5, 5),
        (5, 4, 0),
    }
    assert set(flow_graph.edges()) == {
        (0, 1, 0),
        (0, 2, 0),
        (1, 3, 0),
        (2, 4, 0),
        (3, 2, 0),
        (3, 5, 0),
        (4, 5, 0),
    }


@points(1.5)
def test_calculate_maximal_flow_increase():

    residual_graph = build_graph([(0, 1, 2), (1, 0, 1), (1, 2, 2), (2, 1, 1)])

    assert calculate_maximal_flow_increase(residual_graph, [0, 1, 2]) == 2

    assert calculate_maximal_flow_increase(residual_graph, []) == 0
    assert calculate_maximal_flow_increase(residual_graph, [2, 1, 0]) == 1
    assert calculate_maximal_flow_increase(residual_graph, [0, 1, 0, 1, 2]) == 1


@points(1.5)
def test_ford_fulkerson_with_lecture_example():

    graph = build_graph(
        [(0, 1, 5), (0, 2, 4), (1, 3, 3), (2, 4, 3), (3, 2, 3), (3, 5, 3), (4, 5, 5)],
    )
    flow, flow_graph = ford_fulkerson(graph, 0, 5)
    assert flow == 6
    assert set(flow_graph.edges()) == {
        (0, 1, 3),
        (0, 2, 3),
        (1, 3, 3),
        (2, 4, 3),
        (3, 2, 0),
        (3, 5, 3),
        (4, 5, 3),
    }


@points(1.5)
def test_ford_fulkerson_with_wiki_example():
    # https://en.wikipedia.org/wiki/Edmonds%E2%80%93Karp_algorithm

    graph = build_graph(
        [
            (0, 3, 3),
            (0, 1, 3),
            (1, 2, 4),
            (2, 0, 3),
            (2, 3, 1),
            (2, 4, 2),
            (3, 4, 2),
            (3, 5, 6),
            (4, 6, 1),
            (5, 6, 9),
        ],
    )
    flow, flow_graph = ford_fulkerson(graph, 0, 6)
    assert flow == 5
    assert set(flow_graph.edges()) == {
        (0, 3, 3),
        (0, 1, 2),
        (1, 2, 2),
        (2, 0, 0),
        (2, 3, 1),
        (2, 4, 1),
        (3, 4, 0),
        (3, 5, 4),
        (4, 6, 1),
        (5, 6, 4),
    }


if __name__ == "__main__":
    pytest_timeout_installed = importlib.util.find_spec("pytest_timeout") is not None

    if pytest_timeout_installed:
        pytest.main([__file__, "-rA", "--timeout=2"])
    else:
        print(
            "Consider installing pytest-timeout to execute all tests even if some test hangs."
        )
        pytest.main([__file__, "-rA"])
