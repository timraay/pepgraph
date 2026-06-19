from datetime import datetime

import networkx as nx

from pepgraph.weighted_graph import PracAttrs, add_path_to_graph, get_graph_from_paths
from tests.utils import path


def assert_graph_equality(
    g1: nx.DiGraph[str, PracAttrs],
    g2: nx.DiGraph[str, PracAttrs],
) -> None:
    assert set(g1.nodes) == set(g2.nodes)
    assert set(g1.edges) == set(g2.edges)

    assert nx.is_isomorphic(
        g1,
        g2,
        node_match=lambda n1, n2: n1["weight"] == n2["weight"],
        edge_match=lambda e1, e2: e1["weight"] == e2["weight"],
    )


class TestStatusPath:
    def test_status_path_to_transitions(self):
        p = path("Draft", "Accepted", "Final")
        assert list(p.transitions()) == [
            (None, p.statuses[0]),
            (p.statuses[0], p.statuses[1]),
            (p.statuses[1], p.statuses[2]),
        ]

    def test_status_path_to_transitions_no_start(self):
        p = path("Draft", "Accepted", "Final")
        assert list(p.transitions(add_start=False)) == [
            (p.statuses[0], p.statuses[1]),
            (p.statuses[1], p.statuses[2]),
        ]

    def test_status_path_to_transitions_custom_previous(self):
        p = path("Draft", "Accepted", "Final")
        p.previous_status = p.statuses[0]
        p.statuses = p.statuses[1:]
        assert list(p.transitions(add_start=False)) == [
            (p.previous_status, p.statuses[0]),
            (p.statuses[0], p.statuses[1]),
        ]

    def test_status_path_to_transitions_no_previous(self):
        p = path("Draft", "Accepted", "Final")
        p.previous_status = p.statuses[0]
        p.statuses = p.statuses[1:]
        assert list(p.transitions(include_previous=False)) == [
            (p.statuses[0], p.statuses[1]),
        ]

    def test_status_path_time_slice_start_inclusive(self):
        p = path("Draft", "Accepted", "Final")
        sliced_p = p.time_slice((p.statuses[0].seen_at, p.statuses[1].seen_at))
        assert sliced_p.previous_status is None
        assert sliced_p.statuses == p.statuses[:1]

    def test_status_path_time_slice_start_exclusive(self):
        p = path("Draft", "Accepted", "Final", "Superseded")
        sliced_p = p.time_slice((p.statuses[1].seen_at, p.statuses[3].seen_at))
        assert sliced_p.previous_status == p.statuses[0]
        assert sliced_p.statuses == p.statuses[1:3]


class TestAddPathToGraph:
    def test_empty_path(self):
        g1: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        add_path_to_graph(g1, [])
        assert len(g1.nodes) == 0
        assert len(g1.edges) == 0

    def test_single_status(self):
        g1: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        add_path_to_graph(g1, path("Draft"), add_start=False)

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        g2.add_node("Draft", weight=1)

        assert_graph_equality(g1, g2)

    def test_multiple_statuses(self):
        g1: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        add_path_to_graph(g1, path("Draft", "Accepted", "Final"), add_start=False)

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        g2.add_node("Draft", weight=1)
        g2.add_node("Accepted", weight=1)
        g2.add_node("Final", weight=1)
        g2.add_edge("Draft", "Accepted", weight=1)
        g2.add_edge("Accepted", "Final", weight=1)

        assert_graph_equality(g1, g2)

    def test_existing_nodes(self):
        g1: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        g1.add_node("Draft", weight=2)
        g1.add_node("Accepted", weight=1)
        add_path_to_graph(g1, path("Draft", "Accepted", "Final"), add_start=False)

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        g2.add_node("Draft", weight=3)
        g2.add_node("Accepted", weight=2)
        g2.add_node("Final", weight=1)
        g2.add_edge("Draft", "Accepted", weight=1)
        g2.add_edge("Accepted", "Final", weight=1)

        assert_graph_equality(g1, g2)

    def test_existing_edges(self):
        g1: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        g1.add_node("Draft", weight=1)
        g1.add_node("Accepted", weight=1)
        g1.add_edge("Draft", "Accepted", weight=2)
        add_path_to_graph(g1, path("Draft", "Accepted", "Final"), add_start=False)

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        g2.add_node("Draft", weight=2)
        g2.add_node("Accepted", weight=2)
        g2.add_node("Final", weight=1)
        g2.add_edge("Draft", "Accepted", weight=3)
        g2.add_edge("Accepted", "Final", weight=1)

        assert_graph_equality(g1, g2)

    def test_add_start(self):
        g1: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        add_path_to_graph(g1, path("Draft", "Accepted", "Final"))
        add_path_to_graph(g1, path("Draft", "Withdrawn"))

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        g2.add_node("$start", weight=0)
        g2.add_node("Draft", weight=2)
        g2.add_node("Accepted", weight=1)
        g2.add_node("Final", weight=1)
        g2.add_node("Withdrawn", weight=1)
        g2.add_edge("$start", "Draft", weight=2)
        g2.add_edge("Draft", "Accepted", weight=1)
        g2.add_edge("Accepted", "Final", weight=1)
        g2.add_edge("Draft", "Withdrawn", weight=1)

        assert_graph_equality(g1, g2)

    def test_time_sliced(self):
        time_slice = (datetime(2000, 1, 2), datetime(2000, 1, 4))

        p1 = path("Draft", "Accepted", "Final", "Superseded")
        p2 = path("Draft", "Withdrawn")

        g1: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        add_path_to_graph(g1, p1.time_slice(time_slice))
        add_path_to_graph(g1, p2.time_slice(time_slice))

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        g2.add_node("Draft", weight=0)
        g2.add_node("Accepted", weight=1)
        g2.add_node("Final", weight=1)
        g2.add_node("Withdrawn", weight=1)
        g2.add_edge("Draft", "Accepted", weight=1)
        g2.add_edge("Accepted", "Final", weight=1)
        g2.add_edge("Draft", "Withdrawn", weight=1)

        assert_graph_equality(g1, g2)

    def test_time_sliced_exclude_path(self):
        time_slice = (datetime(2000, 1, 4), datetime(2000, 1, 8))

        p1 = path("Draft", "Accepted", "Final", "Superseded")
        p2 = path("Draft", "Withdrawn")

        g1: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        add_path_to_graph(g1, p1.time_slice(time_slice))
        add_path_to_graph(g1, p2.time_slice(time_slice))

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        g2.add_node("Final", weight=0)
        g2.add_node("Superseded", weight=1)
        g2.add_edge("Final", "Superseded", weight=1)

        assert_graph_equality(g1, g2)

    def test_time_sliced_split_path(self):
        time_slice = (datetime(2000, 1, 2, 1), datetime(2000, 1, 2, 2))

        p1 = path("Draft", "Accepted", "Final", "Superseded")
        p2 = path("Draft", "Withdrawn")

        g1: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        add_path_to_graph(g1, p1.time_slice(time_slice))
        add_path_to_graph(g1, p2.time_slice(time_slice))

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()

        assert_graph_equality(g1, g2)


class TestGetGraphFromPaths:
    def test_no_paths(self):
        g1 = get_graph_from_paths([], add_start=False)
        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        assert_graph_equality(g1, g2)

    def test_one_path(self):
        p1 = path("Draft", "Accepted", "Final")

        g1 = get_graph_from_paths([p1], add_start=False)

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        add_path_to_graph(g2, p1, add_start=False)

        assert_graph_equality(g1, g2)

    def test_multiple_paths(self):
        paths = [
            path("Draft", "Accepted", "Final"),
            path("Draft", "Rejected"),
            path("Draft", "Accepted", "Final"),
        ]

        g1 = get_graph_from_paths(paths, add_start=False)

        g2: nx.DiGraph[str, PracAttrs] = nx.DiGraph()
        for p in paths:
            add_path_to_graph(g2, p, add_start=False)

        assert_graph_equality(g1, g2)
