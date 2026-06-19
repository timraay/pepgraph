import math
import os
from pathlib import Path

import plantuml  # type: ignore

from pepgraph.ged import NormGraph, PracGraph

PLANTUML_URL = os.getenv("PLANTUML_URL", "https://www.plantuml.com/plantuml/img/")
PUML = plantuml.PlantUML(PLANTUML_URL)


def get_node_alias(node: str) -> str:
    """Get a valid PlantUML alias for a node name.

    Parameters
    ----------
    node : str
        The original node name

    Returns
    -------
    str
        A valid PlantUML alias for the node
    """
    # Replace spaces and special characters with underscores
    alias = "".join(c if c.isalnum() else "_" for c in node)
    # Ensure it doesn't start with a digit (PlantUML aliases can't start with digits)
    if alias and alias[0].isdigit():
        alias = "_" + alias
    return alias


def norm_graph_to_plantuml(
    g_n: NormGraph,
    sep: int | None = None,
    no_background: bool = False,
    no_labels: bool = False,
) -> str:
    """Convert a normative graph to a PlantUML state diagram.

    Parameters
    ----------
    g_n : NormGraph
        The normative graph to convert
    sep : int | None, optional
        How much space to leave between nodes (automatic by default)
    no_background : bool, optional
        If True, make the background transparent (default: False)
    no_labels : bool, optional
        If True, do not include node labels in the diagram (default: False)

    Returns
    -------
    str
        The PlantUML representation of the graph
    """

    plantuml = "@startuml\n\nleft to right direction\n"

    if sep is not None:
        plantuml += f"skinparam nodesep {sep}\n"
        plantuml += f"skinparam ranksep {sep}\n"

    if no_background:
        plantuml += "skinparam backgroundColor transparent\n"

    plantuml += "\n"

    # Emit nodes
    for node in g_n.nodes:
        if node.startswith("$"):
            plantuml += '() " "' if no_labels else f"({node})"
            plantuml += f" as {get_node_alias(node)}\n"
        else:
            plantuml += '() " "' if no_labels else f'rectangle "{node}"'
            plantuml += f" as {get_node_alias(node)}\n"

    # Emit edges (unweighted)
    for u, v in g_n.edges:
        plantuml += f'"{get_node_alias(u)}" --> "{get_node_alias(v)}"\n'

    plantuml += "\n@enduml"
    return plantuml


def prac_graph_to_plantuml(
    g_p: PracGraph,
    g_n: NormGraph | None = None,
    sep: int | None = None,
    no_background: bool = False,
    no_labels: bool = False,
    no_weights: bool = False,
) -> str:
    """Convert a practical graph to a PlantUML state diagram.

    Parameters
    ----------
    g_p : PracGraph
        The practical graph to convert
    g_n : NormGraph | None, optional
        An optional normative graph to use for node styling
    sep : int | None, optional
        How much space to leave between nodes (automatic by default)
    no_background : bool, optional
        If True, make the background transparent (default: False)
    no_labels : bool, optional
        If True, do not include node labels in the diagram (default: False)
    no_weights : bool, optional
        If True, do not include edge weights in the diagram (default: False)

    Returns
    -------
    str
        The PlantUML representation of the graph
    """

    plantuml = (
        "@startuml\n\nleft to right direction\nskinparam DefaultTextAlignment center\n"
    )

    if sep is not None:
        plantuml += f"skinparam nodesep {sep}\n"
        plantuml += f"skinparam ranksep {sep}\n"

    if no_background:
        plantuml += "skinparam backgroundColor transparent\n"

    plantuml += "\n"

    # Emit nodes
    for node in g_p.nodes:
        if node.startswith("$"):
            plantuml += '() " "' if no_labels else f"({node})"
            plantuml += f" as {get_node_alias(node)}\n"
        else:
            weight = g_p.nodes[node].get("weight", 0)
            if no_labels:
                plantuml += '() " "'
            # elif no_weights:
            #     plantuml += f'rectangle "{node}"'
            else:
                plantuml += f'rectangle "{node}\\n({weight})"'
            plantuml += f" as {get_node_alias(node)}"
            if g_n and node not in g_n.nodes:
                plantuml += " #FFCCCC;line:red"
            plantuml += "\n"

    # Determine weight range to map to arrow thickness
    weights = [g_p.edges[(u, v)]["weight"] for (u, v) in g_p.edges]
    if weights:
        min_w = min(weights)
        max_w = max(weights)
    else:
        min_w = max_w = 0

    # Map weights to a thickness range
    # Use a log-based concave mapping (non-inverted) so that thickness
    # increases quickly for low-to-mid frequencies but still remains
    # monotonic: higher weights -> thicker lines.

    def map_thickness(w: float) -> int:
        max_thickness = 6
        if max_w == min_w:
            return (max_thickness + 1) // 2

        span = max_w - min_w
        if span <= 0:
            normalized = 0.5
        else:
            # normalized in [0,1]
            normalized = math.log1p(w - min_w) / math.log1p(span)
            normalized = max(0.0, min(1.0, normalized))

        # apply concave boost (gamma < 1) so thickness grows faster at low values
        gamma = 0.9
        normalized = normalized**gamma

        return 1 + int(normalized * (max_thickness - 1))

    # Emit edges, setting `skinparam ArrowThickness` before each edge so
    # thicker lines reflect larger weights.
    for u, v in g_p.edges:
        weight = g_p.edges[(u, v)]["weight"]
        # if weight <= 1:
        #     continue
        thickness = 1 if no_weights else map_thickness(weight)
        plantuml += f"skinparam ArrowThickness {thickness}\n"
        plantuml += f'"{get_node_alias(u)}" --> "{get_node_alias(v)}"'
        if g_n and not g_n.has_edge(u, v):
            plantuml += " #line:AA3333"
        if not no_labels:
            plantuml += f" : {weight}"
        plantuml += "\n"

    plantuml += "\n@enduml"
    return plantuml


def plantuml_to_png(
    plantuml_code: str,
    output_path: Path,
) -> None:
    """Convert PlantUML code to a PNG image.

    Parameters
    ----------
    plantuml_code : str
        The PlantUML code to convert
    output_path : Path
        The path to save the PNG image to
    """
    img_data = PUML.processes(plantuml_code)
    output_path.write_bytes(img_data)
