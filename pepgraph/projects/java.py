import networkx as nx

from pepgraph.ged import NormGraph
from pepgraph.project import Project

prac_state_map: dict[str, str | None] = {}


g_n: NormGraph = nx.DiGraph()

# Main path
g_n.add_edge("draft", "submitted")
g_n.add_edge("submitted", "candidate")
g_n.add_edge("candidate", "proposed to target")
g_n.add_edge("proposed to target", "targeted")
g_n.add_edge("targeted", "integrated")
g_n.add_edge("integrated", "completed")
g_n.add_edge("completed", "delivered")

# Bidirectional edges
g_n.add_edge("submitted", "draft")
g_n.add_edge("proposed to target", "candidate")
g_n.add_edge("integrated", "targeted")
g_n.add_edge("completed", "integrated")

# Less common transitions
g_n.add_edge("submitted", "draft")
g_n.add_edge("candidate", "draft")
g_n.add_edge("submitted", "rejected")
g_n.add_edge("candidate", "rejected")
g_n.add_edge("draft", "withdrawn")
g_n.add_edge("submitted", "withdrawn")
g_n.add_edge("candidate", "withdrawn")
g_n.add_edge("withdrawn", "draft")
g_n.add_edge("proposed to target", "withdrawn")
g_n.add_edge("targeted", "proposed to drop")
g_n.add_edge("integrated", "proposed to drop")
g_n.add_edge("completed", "proposed to drop")
g_n.add_edge("proposed to drop", "candidate")
g_n.add_edge("proposed to drop", "targeted")
g_n.add_edge("proposed to drop", "integrated")
g_n.add_edge("proposed to drop", "completed")
g_n.add_edge("candidate", "delivered")

# Informational and Process JEPs
g_n.add_edge("submitted", "active")
g_n.add_edge("active", "withdrawn")
g_n.add_edge("active", "delivered")

# Start node
g_n.add_edge("$start", "draft")


JAVA_PROJECT = Project(
    name="java",
    display_name="JEP",
    project_id=6,
    g_n_fn=lambda _: g_n,
    g_p_fn=lambda tr: Project.get_practical_graph(
        project_id=6,
        time_range=tr,
        normalize_status_fn=lambda s: prac_state_map.get(s, s),
    ),
)
