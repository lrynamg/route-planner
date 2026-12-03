from datetime import datetime

import pytest

from arrival import eta, format_eta


def test_eta_adds_duration():
    start = datetime(2026, 12, 1, 8, 0)
    assert eta(start, 5400) == datetime(2026, 12, 1, 9, 30)   # 5400 s = 90 min


def test_eta_crosses_midnight():
    start = datetime(2026, 12, 1, 23, 30)
    assert eta(start, 3600) == datetime(2026, 12, 2, 0, 30)


def test_zero_duration_returns_start():
    start = datetime(2026, 12, 1, 8, 0)
    assert eta(start, 0) == start


def test_negative_duration_rejected():
    with pytest.raises(ValueError):
        eta(datetime(2026, 12, 1, 8, 0), -1)


def test_format_eta_text():
    start = datetime(2026, 12, 1, 8, 0)
    assert format_eta(start, 5400) == "09:30 AM on Dec 01, 2026"
