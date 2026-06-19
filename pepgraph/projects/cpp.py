import networkx as nx

from pepgraph.ged import NormGraph
from pepgraph.project import Project

prac_state_map: dict[str, str | None] = {}


g_n: NormGraph = nx.DiGraph()

g_n.add_node("$start")


CPP_PROJECT = Project(
    name="cpp",
    display_name="ISO C++ Standardization",
    project_id=4,
    g_n_fn=lambda _: g_n,
    g_p_fn=lambda tr: Project.get_practical_graph(
        project_id=4,
        time_range=tr,
        normalize_status_fn=lambda s: prac_state_map.get(s, s),
    ),
)
