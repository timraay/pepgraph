import networkx as nx

from pepgraph.ged import NormGraph
from pepgraph.project import Project

prac_state_map: dict[str, str | None] = {
    "under discussions": "under discussion",
    "accepted?": None,
}


g_n: NormGraph = nx.DiGraph()

g_n.add_edge("draft", "under discussion")
g_n.add_edge("draft", "withdrawn")
g_n.add_edge("under discussion", "accepted")
g_n.add_edge("under discussion", "rejected")
g_n.add_edge("under discussion", "withdrawn")
g_n.add_edge("accepted", "implemented")

g_n.add_edge("$start", "draft")


PANDAS_PROJECT = Project(
    name="pandas",
    display_name="PDEP",
    project_id=1,
    g_n_fn=lambda _: g_n,
    g_p_fn=lambda tr: Project.get_practical_graph(
        project_id=1,
        time_range=tr,
        normalize_status_fn=lambda s: prac_state_map.get(s, s),
    ),
)
