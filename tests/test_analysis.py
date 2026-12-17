import pytest
from atlasforge.analysis import occupancy, find_overlaps
from atlasforge.core import Rect, PackedItem, pack


def test_occupancy():
    items, w, h = pack([Rect("a", 10, 10)], width=20, padding=0)
    stats = occupancy(items, w, h)
    assert stats["used_area"] == 100
    assert 0 < stats["fill_ratio"] <= 1.0


def test_occupancy_bad_dims():
    with pytest.raises(ValueError):
        occupancy([], 0, 10)


def test_find_overlaps_clean_pack():
    items, _, _ = pack([Rect("a", 10, 10), Rect("b", 10, 10)], 32, 2)
    assert find_overlaps(items) == []


def test_find_overlaps_detects():
    a = PackedItem("a", 0, 0, 10, 10)
    b = PackedItem("b", 5, 5, 10, 10)
    assert ("a", "b") in find_overlaps([a, b])
