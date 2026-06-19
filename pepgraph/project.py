from abc import ABC, abstractmethod
from collections.abc import Callable
from datetime import datetime, timedelta
from functools import cached_property
from typing import ClassVar

from pepgraph.db import get_max_time_range, get_status_paths_from_db
from pepgraph.ged import compute_ged, compute_weight_sum
from pepgraph.types import GedResult, Histogram, NormGraph, PracGraph, TimeRange
from pepgraph.weighted_graph import get_graph_from_paths


class _ProjectView(ABC):
    @property
    @abstractmethod
    def g_n(self) -> NormGraph: ...

    @property
    @abstractmethod
    def g_p(self) -> PracGraph: ...

    def ged(self, *, print_errors: bool = False) -> GedResult:
        ged = int(compute_ged(self.g_n, self.g_p, print_errors=print_errors))
        ged_max = int(compute_weight_sum(self.g_p))
        rate = ged / ged_max if ged_max > 0 else 0.0
        return GedResult(ged=ged, ged_max=ged_max, rate=rate)


class ProjectView(_ProjectView):
    def __init__(
        self,
        g_n: NormGraph,
        g_p: PracGraph,
    ):
        self._g_n = g_n
        self._g_p = g_p

    @cached_property
    def g_n(self) -> NormGraph:
        return self._g_n

    @cached_property
    def g_p(self) -> PracGraph:
        return self._g_p


class Project(_ProjectView):
    _instances: ClassVar[dict[str, "Project"]] = {}

    @staticmethod
    def get_practical_graph(
        project_id: int,
        *,
        time_range: TimeRange | None = None,
        normalize_status_fn: Callable[[str], str | None] = lambda s: s,
    ) -> PracGraph:
        status_paths = get_status_paths_from_db(
            project_id,
            normalize_status_fn=normalize_status_fn,
        )
        return get_graph_from_paths(status_paths, time_range=time_range)

    def __init__(
        self,
        name: str,
        display_name: str,
        project_id: int,
        g_n_fn: Callable[[TimeRange | None], NormGraph],
        g_p_fn: Callable[[TimeRange | None], PracGraph],
    ):
        self.name = name
        self.display_name = display_name
        self.project_id = project_id
        self._g_n_fn = g_n_fn
        self._g_p_fn = g_p_fn
        self._instances[name] = self

    @cached_property
    def g_n(self) -> NormGraph:
        return self._g_n_fn(None)

    @cached_property
    def g_p(self) -> PracGraph:
        return self._g_p_fn(None)

    @classmethod
    def get_by_name(cls, name: str) -> "Project":
        if name not in cls._instances:
            raise ValueError(f"Project with name '{name}' does not exist.")
        return cls._instances[name]

    def time_slice(self, time_range: TimeRange) -> ProjectView:
        return ProjectView(
            g_n=self._g_n_fn(time_range),
            g_p=self._g_p_fn(time_range),
        )

    def ged_histogram(self, bin_size: timedelta | None = None) -> Histogram[GedResult]:
        max_time_range = get_max_time_range(self.project_id)
        histogram: Histogram[GedResult] = []

        if bin_size is None:
            # Default to yearly. Ensure bins go from Jan 1 to Dec 31.
            bin_start = max_time_range[0].replace(month=1, day=1)

            def bin_accumulator(dt: datetime) -> datetime:
                return dt.replace(year=dt.year + 1)

        else:
            bin_start = max_time_range[0]

            def bin_accumulator(dt: datetime) -> datetime:
                return dt + bin_size

        while bin_start < max_time_range[1]:
            bin_end = bin_accumulator(bin_start)
            time_range = (bin_start, bin_end)
            slice = self.time_slice(time_range)
            ged_result = slice.ged()
            histogram.append((time_range, ged_result))
            bin_start = bin_end

        return histogram
