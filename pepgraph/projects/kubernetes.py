import networkx as nx

from pepgraph.ged import NormGraph
from pepgraph.project import Project

prac_state_map: dict[str, str | None] = {
    "implementeable": "implementable",
    "implementables": "implementable",
    "provisional|implementable|implemented|deferred|rejected|withdrawn|replaced": None,
    "imlpemented": "implemented",
    "implemented (alpha)": "implemented",
    "implemented (beta)": "implemented",
}


g_n: NormGraph = nx.DiGraph()

g_n.add_node("$start")
g_n.add_node("provisional")
g_n.add_node("implementable")
g_n.add_node("implemented")
g_n.add_node("deferred")
g_n.add_node("rejected")
g_n.add_node("withdrawn")
g_n.add_node("replaced")


KUBERNETES_PROJECT = Project(
    name="kubernetes",
    display_name="KEP",
    project_id=8,
    g_n_fn=lambda _: g_n,
    g_p_fn=lambda tr: Project.get_practical_graph(
        project_id=8,
        time_range=tr,
        normalize_status_fn=lambda s: prac_state_map.get(s, s),
    ),
)
