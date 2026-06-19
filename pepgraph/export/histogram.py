from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib import cm, colors

from pepgraph.types import GedResult, Histogram


def ged_histogram_to_image(
    histogram: Histogram[GedResult],
    output_path: Path,
    format: str | None = None,
    date_format: str = "%Y-%m-%d",
    title: str | None = None,
    scale: tuple[float, float] = (1.0, 1.0),
    no_background: bool = False,
) -> None:
    """Export a histogram of GED results into an image using matplotlib.

    Parameters
    ----------
    histogram : Histogram[GedResult]
        A list of (time_range, ged_result) tuples.
    output_path : Path
        The path where the image will be saved.
    format : str, optional
        The image format to use (e.g., "png", "jpg"). Infers from output_path if not
        provided.
    date_format : str, optional
        The format for displaying dates on the x-axis, defaults to "%Y-%m-%d".
    title : str, optional
        An optional title for the plot, defaults to "GED Over Time (bin size = Xd)".
    scale : tuple[float, float], optional
        A scaling factor for the size of the output image, defaults to (1.0, 1.0).
    no_background : bool, optional
        If True, make the background transparent, defaults to False.
    """
    if not histogram:
        raise ValueError("Histogram is empty")

    bin_size = histogram[0][0][1] - histogram[0][0][0]

    # Extract time ranges and GED values
    time_ranges = [tr[0] for tr, _ in histogram]
    ged_vals = [gr.ged for _, gr in histogram]
    ged_totals = [gr.ged_max for _, gr in histogram]
    rates = [gr.rate for _, gr in histogram]

    # Create the stacked bar chart: bottom = ged, top = ged_max - ged
    fig, ax = plt.subplots(figsize=(10 * scale[0], 5 * scale[1]))
    # Convert datetime objects to matplotlib numeric format
    x = mdates.date2num(time_ranges)
    if len(x) > 1:
        diffs = [x[i + 1] - x[i] for i in range(len(x) - 1)]
        width = min(diffs) * 0.8
    else:
        width = 0.8

    bottom = ged_vals
    top = [max(0, total - val) for total, val in zip(ged_totals, ged_vals, strict=True)]

    # Map rates to colors (clip rates to [0,1])
    cmap = cm.get_cmap("viridis")
    norm = colors.Normalize(vmin=0.0, vmax=1.0)
    bottom_colors = [cmap(norm(max(0.0, min(1.0, r)))) for r in rates]

    ax.bar(x, bottom, width=width, color=bottom_colors, align="center", label="ged")
    ax.bar(
        x,
        top,
        width=width,
        bottom=bottom,
        color="lightgray",
        align="center",
        label="remaining",
    )

    ax.set_xlabel("Year" if 364 <= bin_size.days <= 366 else "Time Range")
    ax.set_ylabel("GED Total")
    ax.set_title(title or f"GED Over Time (bin size = {bin_size.days}d)")
    ax.xaxis_date()
    ax.xaxis.set_major_formatter(mdates.DateFormatter(date_format))
    fig.autofmt_xdate()
    plt.tight_layout()

    # Add a colorbar showing rate mapping
    sm = cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    # fig.colorbar(sm, ax=ax, label="Rate")

    # Overlay rate as a red line with red markers (no border) on a secondary y-axis
    ax2 = ax.twinx()
    ax2.plot(
        x,
        rates,
        color="#e33653",
        marker="o",
        linestyle="-",
        markeredgecolor="none",
        zorder=5,
        label="rate",
    )
    ax2.set_ylabel("Rate")
    ax2.set_ylim(0.0, 1.0)

    # Legends for bars and scatter
    ax.legend(loc="upper left")
    ax2.legend(loc="upper right")

    # Make room on the right so the secondary y-axis label isn't clipped
    fig.subplots_adjust(right=0.88)

    # Set the background color
    if no_background:
        ax.set_facecolor("none")
        ax2.set_facecolor("none")

    # Save the plot to a bytes buffer
    plt.savefig(
        output_path,
        format=format,
        bbox_inches="tight",
        facecolor="none" if no_background else "auto",
    )
    plt.close(fig)

    return None
