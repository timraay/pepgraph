import itertools
import os
import sqlite3
import warnings
from collections.abc import Callable
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any

from cachetools import FIFOCache, cached

from pepgraph.types import TimeRange
from pepgraph.weighted_graph import StatusPath

DB_PATHS = os.getenv("DB_PATHS", "").split(" ")
if not any(DB_PATHS):
    DB_PATHS = [os.getenv("DB_PATH", "")]

SQL = """
SELECT proposal_id, raw_status
FROM StageHistory
{conditions}
ORDER BY proposal_id ASC, stage_index ASC;
"""

DB_CONNS = [sqlite3.connect(db_path) for db_path in DB_PATHS if db_path]


def make_timezone_aware(dt: datetime) -> datetime:
    # If no timezone info, assume UTC
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)

    # Convert to UTC
    return dt.astimezone(UTC)


try:
    CUTOFF_DATE = make_timezone_aware(
        datetime.fromisoformat(os.getenv("CUTOFF_DATE", datetime.max.isoformat()))
    )
except ValueError:
    warnings.warn(
        "Invalid CUTOFF_DATE environment variable. Using datetime.max instead.",
        stacklevel=2,
    )
    CUTOFF_DATE = make_timezone_aware(datetime.max)


@contextmanager
def get_cursor(conn: sqlite3.Connection):
    cursor = conn.cursor()
    try:
        yield cursor
    finally:
        cursor.close()


def sanitize_time_range(time_range: TimeRange | None) -> TimeRange:
    if time_range is None:
        return make_timezone_aware(datetime.min), CUTOFF_DATE

    return (
        make_timezone_aware(time_range[0]),
        min(make_timezone_aware(time_range[1]), CUTOFF_DATE),
    )


@cached(FIFOCache(maxsize=128))
def get_status_paths_from_db(
    project_id: int | None = None,
    *,
    normalize_status_fn: Callable[[str], str | None] = lambda x: x,
) -> list[StatusPath]:
    # Fetch all the statuses from the database
    query = "SELECT proposal_id, raw_status, created_at FROM ProposalStatus"
    conditions: list[str] = []
    params: list[Any] = []
    rows: list[tuple[str, str, str]] = []

    # Filter by project
    if project_id is not None:
        conditions.append("project_id = ?")
        params.append(project_id)

    # Filter by cutoff date
    conditions.append("created_at < ?")
    params.append(CUTOFF_DATE.isoformat())

    # Add conditions to query
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    # Sort results
    query += " ORDER BY proposal_id ASC, created_at ASC, status_index ASC"

    for conn in DB_CONNS:
        with get_cursor(conn) as cursor:
            cursor.execute(query, params)
            rows.extend(cursor.fetchall())

    # Create the graph
    paths: list[StatusPath] = []
    for _, group in itertools.groupby(rows, key=lambda x: x[0]):
        path = StatusPath()
        for _, raw_status, seen_at_str in group:
            normalized_status = normalize_status_fn(raw_status.lower())
            if normalized_status is not None:
                path.add(
                    name=normalized_status,
                    seen_at=make_timezone_aware(datetime.fromisoformat(seen_at_str)),
                )

        if path:
            paths.append(path)

    return paths


def get_max_time_range(project_id: int | None = None) -> TimeRange:
    min_time: datetime | None = None
    max_time: datetime | None = None

    query = "SELECT MIN(created_at), MAX(created_at) FROM ProposalStatus"
    params: list[Any] = []
    if project_id is not None:
        query += " WHERE project_id = ?"
        params.append(project_id)

    for conn in DB_CONNS:
        with get_cursor(conn) as cursor:
            cursor.execute(query, params)
            result = cursor.fetchone()
            if any(result):
                min_time_candidate = make_timezone_aware(
                    datetime.fromisoformat(result[0])
                )
                max_time_candidate = make_timezone_aware(
                    datetime.fromisoformat(result[1])
                )
                if min_time is None or min_time_candidate < min_time:
                    min_time = min_time_candidate
                if max_time is None or max_time_candidate > max_time:
                    max_time = max_time_candidate

    if not min_time or not max_time:
        raise ValueError("No data found in the database.")

    return sanitize_time_range((min_time, max_time))
