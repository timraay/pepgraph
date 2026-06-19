import networkx as nx

from pepgraph.ged import NormGraph
from pepgraph.project import Project

prac_state_map: dict[str, str | None] = {
    "replaced": "superseded",
    "complete": "final",
    "finished": "final",
    "implemented": "final",
    "withdrawal": "withdrawn",
    "postponed": "deferred",
    "acepted": "accepted",
    "accepted?": "draft",
    "under discussions": "under discussion",
    "april fool!": None,
}


g_n: NormGraph = nx.DiGraph()

g_n.add_edge("draft", "accepted")
g_n.add_edge("draft", "provisional")
g_n.add_edge("draft", "rejected")
g_n.add_edge("draft", "deferred")
g_n.add_edge("draft", "withdrawn")
g_n.add_edge("deferred", "draft")
g_n.add_edge("accepted", "final")
g_n.add_edge("provisional", "final")
g_n.add_edge("provisional", "rejected")
g_n.add_edge("provisional", "withdrawn")
g_n.add_edge("final", "superseded")
g_n.add_edge("accepted", "rejected")
g_n.add_edge("accepted", "withdrawn")
g_n.add_node("active")

g_n.add_edge("$start", "draft")
g_n.add_edge("$start", "active")


PYTHON_PROJECT = Project(
    name="python",
    display_name="PEP",
    project_id=0,
    g_n_fn=lambda _: g_n,
    g_p_fn=lambda tr: Project.get_practical_graph(
        project_id=0,
        time_range=tr,
        normalize_status_fn=lambda s: prac_state_map.get(s, s),
    ),
)
