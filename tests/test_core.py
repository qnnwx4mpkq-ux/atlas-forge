import pytest
from atlasforge.core import Rect, pack, render_report


def test_pack_basic_no_overlap():
    rects = [Rect("a", 10, 10), Rect("b", 10, 10)]
    items, w, h = pack(rects, width=25, padding=0)
    assert len(items) == 2
    # same shelf, side by side
    assert items[0].x == 0 and items[1].x == 10
    assert h == 10


def test_pack_wraps_to_new_shelf():
    rects = [Rect("a", 10, 10), Rect("b", 10, 10)]
    items, w, h = pack(rects, width=10, padding=0)
    assert items[0].y == 0 and items[1].y == 10
    assert h == 20


def test_pack_padding():
    items, w, h = pack([Rect("a", 10, 10), Rect("b", 10, 10)], width=30, padding=2)
    assert items[0].x == 2
    assert items[1].x == 14  # 2 + 10 + 2


def test_pack_power_of_two():
    items, w, h = pack([Rect("a", 10, 12)], width=16, padding=1, power_of_two=True)
    assert (w & (w - 1)) == 0 and (h & (h - 1)) == 0


def test_pack_is_deterministic():
    rects = [Rect("ui", 8, 8), Rect("hero", 32, 48), Rect("tile", 16, 16)]
    a = pack(rects, 64, 1)
    b = pack(rects, 64, 1)
    assert a == b


def test_validation():
    with pytest.raises(ValueError):
        Rect("bad", 0, 5)
    with pytest.raises(ValueError):
        pack([Rect("a", 1, 1)], width=0)
    with pytest.raises(ValueError):
        pack([Rect("wide", 100, 5)], width=32)


def test_render_report():
    items, w, h = pack([Rect("a", 4, 4)], 8, 1)
    txt = render_report(items, w, h)
    assert "Fill rate" in txt and "a" in txt
