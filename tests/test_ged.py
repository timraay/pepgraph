from pepgraph.ged import compute_ged
from pepgraph.project import Project
from pepgraph.weighted_graph import get_graph_from_paths
from tests.utils import path, prac_to_norm

PYTHON_NORMATIVE_GRAPH = Project.get_by_name("python").g_n


class TestGED:
    def test_equal_two_nodes(self):
        g_p = get_graph_from_paths([path("draft", "accepted")], add_start=False)
        g_n = prac_to_norm(g_p)
        assert compute_ged(g_n, g_p) == 0

    def test_directionality(self):
        g_p = get_graph_from_paths([path("draft", "accepted")], add_start=False)
        g_n = prac_to_norm(
            get_graph_from_paths([path("accepted", "draft")], add_start=False)
        )
        assert compute_ged(g_n, g_p) == 1

    def test_same_graphs(self):
        g_p = get_graph_from_paths(
            [
                path("draft", "accepted", "final"),
                path("draft", "rejected"),
                path("draft", "deferred", "draft", "accepted", "final"),
            ],
            add_start=False,
        )
        g_n = prac_to_norm(g_p)

        assert compute_ged(g_n, g_p) == 0

    def test_valid_subset(self):
        g_p = get_graph_from_paths(
            [
                path("draft", "accepted", "final"),
                path("draft", "rejected"),
                path("draft", "deferred", "draft", "accepted", "final"),
            ],
            add_start=False,
        )
        g_n = PYTHON_NORMATIVE_GRAPH

        assert compute_ged(g_n, g_p) == 0

    def test_invalid_edge(self):
        g_p = get_graph_from_paths(
            [
                path("draft", "accepted", "final"),
                path("draft", "accepted", "draft"),  # invalid
                path("accepted", "draft"),  # invalid
                path("accepted", "draft"),  # invalid
                path("draft", "deferred", "draft", "accepted", "final"),
            ],
            add_start=False,
        )
        g_n = PYTHON_NORMATIVE_GRAPH

        assert compute_ged(g_n, g_p) == 3

    def test_invalid_node(self):
        g_p = get_graph_from_paths(
            [
                path("draft", "accepted", "final"),
                path("draft", "not a real node", "rejected"),
                path("draft", "deferred", "draft", "accepted", "final"),
            ],
            add_start=False,
        )
        g_n = PYTHON_NORMATIVE_GRAPH

        assert compute_ged(g_n, g_p) == 3

    def test_multiple_invalid_nodes(self):
        g_p = get_graph_from_paths(
            [
                path("draft", "accepted", "final"),
                path("draft", "not a real node", "rejected"),  # 3
                path("draft", "not a real node"),  # 2
                path("another fake node"),  # 1
                path("another fake node"),  # 1
                path("another fake node"),  # 1
                path("draft", "deferred", "draft", "accepted", "final"),
            ],
            add_start=False,
        )
        g_n = PYTHON_NORMATIVE_GRAPH

        assert compute_ged(g_n, g_p) == 8

    def test_equal_node_edge_weights(self):
        g_p = get_graph_from_paths(
            [
                path("draft", "accepted", "final"),
                path("draft", "rejected"),
                path("draft", "deferred", "draft", "accepted", "final"),
            ],
            add_start=True,
        )

        node_weight_sum = sum(attrs["weight"] for _, attrs in g_p.nodes.items())
        edge_weight_sum = sum(attrs["weight"] for _, _, attrs in g_p.edges(data=True))
        assert node_weight_sum == edge_weight_sum
