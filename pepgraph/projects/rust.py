import networkx as nx

from pepgraph.ged import NormGraph
from pepgraph.project import Project

prac_state_map: dict[str, str | None] = {
    "created": "open",
    "closed": "rejected",
}


g_n: NormGraph = nx.DiGraph()

g_n.add_edge("open", "merged")
g_n.add_edge("open", "rejected")
g_n.add_edge("open", "postponed")
g_n.add_edge("postponed", "open")

g_n.add_edge("$start", "open")


RUST_PROJECT = Project(
    name="rust",
    display_name="Rust RFCs",
    project_id=5,
    g_n_fn=lambda _: g_n,
    g_p_fn=lambda tr: Project.get_practical_graph(
        project_id=5,
        time_range=tr,
        normalize_status_fn=lambda s: prac_state_map.get(s, s),
    ),
)
