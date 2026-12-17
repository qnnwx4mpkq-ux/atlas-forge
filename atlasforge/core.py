"""Shelf-based 2D rectangle bin packing for game texture atlases."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple

__all__ = ["Rect", "PackedItem", "pack", "render_report"]


@dataclass(frozen=True)
class Rect:
    name: str
    w: int
    h: int

    def __post_init__(self):
        if self.w <= 0 or self.h <= 0:
            raise ValueError(f"{self.name}: width/height must be positive")


@dataclass
class PackedItem:
    name: str
    x: int
    y: int
    w: int
    h: int

    def as_dict(self):
        return asdict(self)


def _fits(shelf_y: int, shelf_h: int, cursor_x: int, rect: Rect, width: int) -> bool:
    return cursor_x + rect.w <= width and rect.h <= shelf_h


def pack(rects: List[Rect], width: int, padding: int = 1,
         power_of_two: bool = False) -> Tuple[List[PackedItem], int, int]:
    """Pack rectangles into shelves of the given width. Returns (items, used_w, used_h).

    `padding` is applied between adjacent sprites and around the outer edge; it is
    counted exactly once per gap (no double-counting).
    """
    if width <= 0:
        raise ValueError("width must be positive")
    if padding < 0:
        raise ValueError("padding must be >= 0")
    ordered = sorted(rects, key=lambda r: (-r.h, -r.w, r.name))
    items: List[PackedItem] = []
    cursor_x = padding          # x where the next sprite's content begins
    shelf_y = padding           # y of the current shelf's content
    shelf_h = 0
    max_right = 0
    for rect in ordered:
        if rect.w + 2 * padding > width:
            raise ValueError(f"{rect.name}: width {rect.w}+padding exceeds atlas width {width}")
        if cursor_x > padding and cursor_x + rect.w + padding > width:
            # wrap to a new shelf
            shelf_y += shelf_h + padding
            cursor_x = padding
            shelf_h = 0
        px, py = cursor_x, shelf_y
        items.append(PackedItem(rect.name, px, py, rect.w, rect.h))
        cursor_x = px + rect.w + padding
        shelf_h = max(shelf_h, rect.h)
        max_right = max(max_right, px + rect.w + padding)
    used_w = max_right
    used_h = shelf_y + shelf_h + padding
    if power_of_two:
        def pot(n):
            p = 1
            while p < n:
                p *= 2
            return p
        return items, pot(used_w), pot(used_h)
    return items, used_w, used_h


def render_report(items: List[PackedItem], used_w: int, used_h: int) -> str:
    lines = ["AtlasForge Packing Report", "=" * 40,
             f"Atlas size : {used_w} x {used_h}", f"Sprites    : {len(items)}"]
    for it in items:
        lines.append(f"  {it.name:<16} ({it.x:>4},{it.y:>4}) {it.w}x{it.h}")
    area = sum(it.w * it.h for it in items)
    denom = used_w * used_h
    fill = (area / denom * 100) if denom else 0.0
    lines.append(f"Fill rate  : {fill:.1f}%")
    return "\n".join(lines)
