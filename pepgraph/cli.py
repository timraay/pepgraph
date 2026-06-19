import logging
from datetime import timedelta
from pathlib import Path
from typing import Annotated

import typer
from rich import print as rprint

from pepgraph.export.histogram import ged_histogram_to_image
from pepgraph.export.plantuml import (
    norm_graph_to_plantuml,
    plantuml_to_png,
    prac_graph_to_plantuml,
)
from pepgraph.project import Project

app = typer.Typer()
graph_app = typer.Typer()
app.add_typer(graph_app, name="graph")


def setup_logging():
    logging.basicConfig(
        format="[%(asctime)s][%(levelname)s] %(message)s",
        level=logging.INFO,
    )


@app.command()
def ged(
    project_name: str,
    out: Annotated[str | None, typer.Option("--out", "-o")] = None,
    format: Annotated[
        str | None, typer.Option("--format", "-f", show_default=True)
    ] = None,
    scale: Annotated[
        tuple[float, float], typer.Option("--scale", "-s", show_default=True)
    ] = (1.0, 1.0),
    no_background: Annotated[bool, typer.Option("--no-bg", show_default=True)] = False,
    bin_size: Annotated[
        int | None, typer.Option("--bin-size", "-b", show_default=True)
    ] = None,
) -> None:
    project = Project.get_by_name(project_name)
    result = project.ged(print_errors=True)

    rprint(
        "[bright_black]Error rate:[/bright_black]",
        f"[bold]{result.ged} / {result.ged_max}[/bold]",
        f"[red]({result.rate:.2%})[/red]",
    )

    if out:
        if bin_size:
            bin_size_td = timedelta(days=bin_size)
            date_format = "%Y-%m-%d"
            title = None
        else:
            bin_size_td = None
            date_format = "%Y"
            title = f"{project.display_name} GED by year"
        histogram = project.ged_histogram(bin_size=bin_size_td)
        ged_histogram_to_image(
            histogram,
            Path(out),
            format=format,
            date_format=date_format,
            title=title,
            scale=scale,
            no_background=no_background,
        )


def _graph_output(plantuml_str: str, out: str | None, format: str | None) -> None:
    if not out:
        rprint("[bright_black italic]" + plantuml_str + "[/bright_black italic]")
        return

    out_path = Path(out)
    out_format = (format or out_path.suffix.lstrip(".")).lower()
    match out_format:
        case "png":
            plantuml_to_png(plantuml_str, out_path)
        case "puml" | "txt":
            out_path.write_text(plantuml_str)
        case _:
            rprint(f"[red]Unsupported format: {out_format}[/red]")


@graph_app.command(name="norm")
def graph_normative(
    project_name: str,
    out: Annotated[str | None, typer.Option("--out", "-o")] = None,
    format: Annotated[
        str | None, typer.Option("--format", "-f", show_default=True)
    ] = None,
    sep: Annotated[int | None, typer.Option("--sep", "-s", show_default=True)] = None,
    no_background: Annotated[bool, typer.Option("--no-bg", show_default=True)] = False,
    no_labels: Annotated[
        bool, typer.Option("--no-labels", "-l", show_default=True)
    ] = False,
) -> None:
    project = Project.get_by_name(project_name)
    plantuml_str = norm_graph_to_plantuml(
        project.g_n,
        sep=sep,
        no_background=no_background,
        no_labels=no_labels,
    )
    _graph_output(plantuml_str, out, format)


@graph_app.command(name="prac")
def graph_practical(
    project_name: str,
    out: Annotated[str | None, typer.Option("--out", "-o")] = None,
    format: Annotated[
        str | None, typer.Option("--format", "-f", show_default=True)
    ] = None,
    sep: Annotated[int | None, typer.Option("--sep", "-s", show_default=True)] = None,
    no_background: Annotated[bool, typer.Option("--no-bg", show_default=True)] = False,
    no_labels: Annotated[
        bool, typer.Option("--no-labels", "-l", show_default=True)
    ] = False,
    no_color: Annotated[
        bool, typer.Option("--no-color", "-n", show_default=True)
    ] = False,
    no_weights: Annotated[
        bool, typer.Option("--no-weights", "-w", show_default=True)
    ] = False,
) -> None:
    project = Project.get_by_name(project_name)
    plantuml_str = prac_graph_to_plantuml(
        project.g_p,
        None if no_color else project.g_n,
        sep=sep,
        no_background=no_background,
        no_labels=no_labels,
        no_weights=no_weights,
    )
    _graph_output(plantuml_str, out, format)


def main():
    setup_logging()
    app()


if __name__ == "__main__":
    main()
