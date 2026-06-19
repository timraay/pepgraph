import itertools
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from typing import TypedDict

import networkx as nx

from pepgraph.ged import PracGraph
from pepgraph.types import TimeRange


class NormAttrs(TypedDict):
    pass


class PracAttrs(TypedDict):
    weight: float


@dataclass(frozen=True)
class Status:
    name: str
    seen_at: datetime

    def __str__(self) -> str:
        return self.name if self.name else "<empty>"

    def __bool__(self) -> bool:
        return bool(self.name)

    def __hash__(self) -> int:
        return hash((self.name, self.seen_at))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Status):
            return self.name == other.name and self.seen_at == other.seen_at
        if isinstance(other, str):
            return self.name == other
        return NotImplemented

    def is_in_time_range(self, time_range: TimeRange) -> bool:
        start_time, end_time = time_range
        return start_time <= self.seen_at < end_time


class StatusPath:
    def __init__(self, *statuses: Status):
        self.has_start = True
        self.previous_status: Status | None = None
        self.statuses: list[Status] = []

        for status in statuses:
            if not status.seen_at:
                raise ValueError("seen_at cannot be None")
            self.add(status.name, status.seen_at)

    def __iter__(self):
        yield self.previous_status
        yield from self.statuses

    def __len__(self):
        return len(self.statuses)

    def __bool__(self):
        return bool(self.statuses)

    def add(self, name: str, seen_at: datetime) -> None:
        if self.statuses:
            last_status = self.statuses[-1]
            if last_status.seen_at and last_status.seen_at > seen_at:
                raise ValueError(
                    "Statuses must be added in chronological order."
                    f" Last seen_at: {last_status.seen_at}, new seen_at: {seen_at}"
                )

            if last_status.name == name:
                return

        self.statuses.append(Status(name=name, seen_at=seen_at))

    def time_slice(self, time_range: tuple[datetime, datetime]) -> "StatusPath":
        sliced_previous_status = self.previous_status

        for status in self.statuses:
            if time_range[0] <= status.seen_at:
                break

            sliced_previous_status = status

        sliced_statuses = (s for s in self.statuses if s.is_in_time_range(time_range))
        sliced_path = StatusPath(*sliced_statuses)
        sliced_path.previous_status = sliced_previous_status
        return sliced_path

    def nodes(
        self, *, include_previous: bool = True, add_start: bool = True
    ) -> Iterator[Status | None]:
        it = iter(self)
        if (not include_previous) or (self.previous_status is None and not add_start):
            next(it)  # Skip the previous status
        yield from it

    def transitions(
        self, *, include_previous: bool = True, add_start: bool = True
    ) -> Iterator[tuple[Status | None, Status]]:
        yield from itertools.pairwise(
            self.nodes(include_previous=include_previous, add_start=add_start)
        )


def add_path_to_graph(
    g: PracGraph, path: StatusPath, *, add_start: bool = True
) -> None:
    if not path:
        return

    # Add nodes
    for status in path.nodes(add_start=add_start):
        status_name = str(status) if status is not None else "$start"
        if status_name not in g.nodes:
            g.add_node(status_name, weight=0)

    # Add edges between consecutive statuses for the same proposal
    for prev_status, next_status in path.transitions(add_start=add_start):
        # Get weight if existing edge, otherwise default to 0
        edge = (
            str(prev_status) if prev_status is not None else "$start",
            str(next_status),
        )
        weight = g.get_edge_data(*edge, default={"weight": 0})["weight"]
        # Overwrite edge with incremented weight
        g.add_edge(*edge, weight=weight + 1)

    # Increment node weights
    for status in path.statuses:
        weight = g.nodes[str(status)].get("weight", 0)
        g.nodes[str(status)]["weight"] = weight + 1


def get_graph_from_paths(
    status_paths: list[StatusPath],
    *,
    time_range: TimeRange | None = None,
    add_start: bool = True,
) -> PracGraph:
    g: PracGraph = nx.DiGraph()
    for path in status_paths:
        if time_range:
            path = path.time_slice(time_range)
        add_path_to_graph(g, path, add_start=add_start)
    return g
