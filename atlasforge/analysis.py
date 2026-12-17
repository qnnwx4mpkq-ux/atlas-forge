"""Atlas occupancy analysis added after the initial release."""
from __future__ import annotations

from typing import Dict, List, Tuple

from .core import PackedItem


def occupancy(items: List[PackedItem], atlas_w: int, atlas_h: int) -> Dict[str, float]:
    """Compute fill statistics for a packed atlas."""
    if atlas_w <= 0 or atlas_h <= 0:
        raise ValueError("atlas dimensions must be positive")
    used = sum(it.w * it.h for it in items)
    total = atlas_w * atlas_h
    if total == 0:
        raise ValueError("atlas area must be positive")
    widest = max((it.x + it.w for it in items), default=0)
    tallest = max((it.y + it.h for it in items), default=0)
    return {
        "fill_ratio": round(used / total, 4),
        "used_area": used,
        "total_area": total,
        "extent_w": widest,
        "extent_h": tallest,
    }


def find_overlaps(items: List[PackedItem]) -> List[Tuple[str, str]]:
    """Return pairs of sprites whose rectangles overlap (should be empty for valid packs)."""
    overlaps = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if (a.x < b.x + b.w and b.x < a.x + a.w and
                    a.y < b.y + b.h and b.y < a.y + a.h):
                overlaps.append((a.name, b.name))
    return overlaps
