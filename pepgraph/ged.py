from rich import print as rprint

from pepgraph.types import NormGraph, PracGraph


def compute_ged(
    g_n: NormGraph,
    g_p: PracGraph,
    print_errors: bool = False,
) -> float:
    """Compute the exact edit distance between directed labeled graphs.

    Parameters
    ----------
    g_n : NormGraph
        The normative graph
    g_p : PracGraph
        The practical graph

    Returns
    -------
    float
        Total edit distance

    Notes
    -----
    This implementation preserves edge directionality by comparing directed
    node and edge identities directly. Reversed transitions therefore count as
    different edits instead of collapsing into the same undirected edge.
    """
    cost = 0.0
    for node, attrs in g_p.nodes.items():
        if node not in g_n:
            cost += attrs["weight"]
            if print_errors:
                rprint(f"node {node!r} ({attrs['weight']})")

    for edge, attrs in g_p.edges.items():
        if not g_n.has_edge(*edge):
            cost += attrs["weight"]
            if print_errors:
                rprint(f"edge {edge!r} ({attrs['weight']})")

    if print_errors:
        print()

    return cost


def compute_weight_sum(
    g_p: PracGraph,
) -> float:
    """Compute the sum of all node and edge weights in the practical graph.

    Parameters
    ----------
    g_p : PracGraph
        The practical graph

    Returns
    -------
    float
        The sum of all node and edge weights
    """
    node_weight_sum = sum(attrs["weight"] for _, attrs in g_p.nodes.items())
    edge_weight_sum = sum(attrs["weight"] for _, _, attrs in g_p.edges(data=True))
    return node_weight_sum + edge_weight_sum
