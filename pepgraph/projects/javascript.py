import networkx as nx

from pepgraph.ged import NormGraph
from pepgraph.project import Project

prac_state_map: dict[str, str | None] = {}


g_n: NormGraph = nx.DiGraph()

g_n.add_edge("stage 0", "stage 1")
g_n.add_edge("stage 1", "stage 2")
g_n.add_edge("stage 2", "stage 2.7")
g_n.add_edge("stage 2.7", "stage 3")
g_n.add_edge("stage 3", "stage 4")

g_n.add_edge("stage 1", "stage 0")

g_n.add_edge("stage 2", "stage 0")
g_n.add_edge("stage 2", "stage 1")

g_n.add_edge("stage 2.7", "stage 0")
g_n.add_edge("stage 2.7", "stage 1")
g_n.add_edge("stage 2.7", "stage 2")

g_n.add_edge("stage 3", "stage 0")
g_n.add_edge("stage 3", "stage 1")
g_n.add_edge("stage 3", "stage 2")
g_n.add_edge("stage 3", "stage 2.7")

g_n.add_edge("stage 4", "stage 0")
g_n.add_edge("stage 4", "stage 1")
g_n.add_edge("stage 4", "stage 2")
g_n.add_edge("stage 4", "stage 2.7")
g_n.add_edge("stage 4", "stage 3")

g_n.add_edge("$start", "stage 0")


JAVASCRIPT_PROJECT = Project(
    name="javascript",
    display_name="ECMAScript Proposals",
    project_id=3,
    g_n_fn=lambda _: g_n,
    g_p_fn=lambda tr: Project.get_practical_graph(
        project_id=3,
        time_range=tr,
        normalize_status_fn=lambda s: prac_state_map.get(s, s),
    ),
)
