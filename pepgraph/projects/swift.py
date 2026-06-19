import networkx as nx

from pepgraph.ged import NormGraph
from pepgraph.project import Project

prac_state_map: dict[str, str | None] = {
    "proposal review": "review",
    "short review": "review",
    "withdrawn for revision": "withdrawn",
    "review #2": "review",
    "review #3": "review",
    "returned for revision #2": "returned for revision",
    "accepted with modification": "accepted with modifications",
}


g_n: NormGraph = nx.DiGraph()

g_n.add_edge("draft", "in review")
g_n.add_edge("in review", "accepted")
g_n.add_edge("in review", "rejected")

g_n.add_edge("$start", "draft")


SWIFT_PROJECT = Project(
    name="swift",
    display_name="Swift Evolution",
    project_id=7,
    g_n_fn=lambda _: g_n,
    g_p_fn=lambda tr: Project.get_practical_graph(
        project_id=7,
        time_range=tr,
        normalize_status_fn=lambda s: prac_state_map.get(s, s),
    ),
)
