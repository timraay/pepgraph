import re

import networkx as nx

from pepgraph.ged import NormGraph
from pepgraph.project import Project

prac_state_map: dict[str, str | None] = {
    "** in progress": "in progress",
    "in discussion": "public discussion",
    "public review": "public discussion",
    "design discussion": "public discussion",
    "under discussion": "public discussion",
    "keep discussion": "public discussion",
    "draft, submitted": "submitted",
    "release": "stable",
    "unknown": "<unknown>",
}
prac_state_pattern_map: dict[re.Pattern, str | None] = {
    re.compile(r"implemented as experimental"): "experimental",
    re.compile(r"implemented in [\d\.]+ as experimental"): "experimental",
    re.compile(r"implemented (in|by|since) "): "implemented",
    re.compile(r"partially stable (in|by|since) "): "partially stable",
    re.compile(r"stable (in|by|since) "): "stable",
    re.compile(r"release (in|by|since) "): "stable",
    re.compile(r"beta (in|by|since) "): "beta",
    re.compile(r"experimental (in|by|since|expected) "): "experimental",
    re.compile(r"preview (in|by|since) "): "preview",
    re.compile(r"prototyped in .+ as a preview for "): "preview",
    re.compile(r"available (in|by|since) "): "available",
    re.compile(r"prototype available (in|by|since) "): "prototype available",
    re.compile(r"superseded by "): "superseded",
    re.compile(r"rejected in favor of "): "declined",
    re.compile(r"working on the implementation"): "working on implementation",
    re.compile(r"^\[declined\]"): "declined",
}


def normalize_status(status: str) -> str | None:
    status = status.lower()

    if status in prac_state_map:
        return prac_state_map[status]

    for pattern, replacement in prac_state_pattern_map.items():
        if pattern.search(status):
            return replacement

    return status


g_n: NormGraph = nx.DiGraph()

g_n.add_edge("public discussion", "in progress")
g_n.add_edge("in progress", "experimental")
g_n.add_edge("experimental", "stable")
g_n.add_edge("public discussion", "declined")

g_n.add_edge("$start", "public discussion")


KOTLIN_PROJECT = Project(
    name="kotlin",
    display_name="KEEP",
    project_id=9,
    g_n_fn=lambda _: g_n,
    g_p_fn=lambda tr: Project.get_practical_graph(
        project_id=9,
        time_range=tr,
        normalize_status_fn=normalize_status,
    ),
)
