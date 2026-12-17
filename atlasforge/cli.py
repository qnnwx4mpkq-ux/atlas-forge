"""Command-line interface for AtlasForge."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

from .core import Rect, pack, render_report

__version__ = "0.2.0"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="atlasforge",
        description="Pack sprite rectangles into a texture atlas (shelf algorithm).",
    )
    parser.add_argument("--version", action="version", version=f"atlasforge {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("pack", help="pack sprites from a JSON manifest")
    p.add_argument("manifest", help='JSON list of {"name","w","h"} sprites')
    p.add_argument("--width", type=int, required=True, help="atlas width in pixels")
    p.add_argument("--padding", type=int, default=1)
    p.add_argument("--pot", action="store_true", help="round dimensions to power of two")
    p.add_argument("-f", "--format", choices=["text", "json"], default="text")
    p.add_argument("-o", "--output", help="write JSON layout to this file")
    p.add_argument("--max-height", type=int, default=None,
                   help="exit 1 if packed height exceeds this (for build gates)")
    p.add_argument("--check-overlap", action="store_true",
                   help="verify no sprites overlap and report occupancy (v0.2)")
    return parser


def main(argv: Optional[list] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        with open(args.manifest, encoding="utf-8") as fh:
            data = json.load(fh)
        rects = [Rect(d["name"], int(d["w"]), int(d["h"])) for d in data]
        items, used_w, used_h = pack(rects, args.width, args.padding, args.pot)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    layout = {"width": used_w, "height": used_h,
              "sprites": [it.as_dict() for it in items]}
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            json.dump(layout, fh, indent=2)
    if args.format == "json":
        print(json.dumps(layout, indent=2))
    else:
        print(render_report(items, used_w, used_h))
    if args.check_overlap:
        from .analysis import find_overlaps, occupancy
        overlaps = find_overlaps(items)
        stats = occupancy(items, used_w, used_h)
        print(f"overlaps={len(overlaps)} fill_ratio={stats['fill_ratio']:.1%}")
        if overlaps:
            return 1
    if args.max_height is not None and used_h > args.max_height:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
