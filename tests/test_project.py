from datetime import datetime

from pepgraph.db import sanitize_time_range
from pepgraph.project import Project

PYTHON_PROJECT = Project.get_by_name("python")


def test_ged_histogram_equal_sum():
    ged_results = PYTHON_PROJECT.ged()
    histogram = PYTHON_PROJECT.ged_histogram()
    histogram_ged = sum(r.ged for _, r in histogram)
    histogram_ged_max = sum(r.ged_max for _, r in histogram)
    assert histogram_ged == ged_results.ged
    assert histogram_ged_max == ged_results.ged_max


def test_ged_large_time_slice_equal_sum():
    expected = PYTHON_PROJECT.ged()
    actual = PYTHON_PROJECT.time_slice(
        sanitize_time_range((datetime(1999, 1, 1), datetime(2100, 1, 1)))
    ).ged()
    assert actual.ged == expected.ged
    assert actual.ged_max == expected.ged_max
