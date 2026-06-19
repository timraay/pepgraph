from datetime import datetime, timedelta

from pepgraph.types import NormGraph, PracGraph
from pepgraph.weighted_graph import StatusPath


def path(*states: str) -> StatusPath:
    """Helper function to create a status path."""
    p = StatusPath()
    seen_at = datetime(2000, 1, 1)
    for state in states:
        p.add(state, seen_at)
        seen_at += timedelta(days=1)
    return p


def prac_to_norm(g: PracGraph) -> NormGraph:
    """Return a copy of `g` with all node and edge weights removed."""
    g_copy = g.copy()
    for node in g_copy.nodes:
        g_copy.nodes[node].clear()  # type: ignore[attr-defined]
    for edge in g_copy.edges:
        g_copy.edges[edge].clear()  # type: ignore[attr-defined]
    return g_copy  # type: ignore[return-value]
