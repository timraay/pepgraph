from datetime import datetime
from typing import NamedTuple, TypedDict

import networkx as nx

TimeRange = tuple[datetime, datetime]


class NormAttrs(TypedDict):
    pass


class PracAttrs(TypedDict):
    weight: float


type NormGraph = nx.DiGraph[str, NormAttrs, NormAttrs]


type PracGraph = nx.DiGraph[str, PracAttrs, PracAttrs]


type GraphPair = tuple[NormGraph, PracGraph]


class GedResult(NamedTuple):
    ged: int
    ged_max: int
    rate: float


type Histogram[T] = list[tuple[TimeRange, T]]
