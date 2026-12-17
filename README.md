# AtlasForge

> **Texture Atlas Packer** — pack sprite rectangles into a compact atlas using the shelf algorithm, with padding and power-of-two sizing.

## The problem it solves

Game engines expect sprites packed into a single texture atlas. Doing this by hand wastes space and is error-prone. AtlasForge reads a JSON sprite manifest, packs rectangles into shelves, detects overflow, and emits exact pixel coordinates plus fill rate — a deterministic, unit-tested alternative to ad-hoc packing scripts.

## Install

```bash
pip install -e .
```

Python 3.9+, no runtime dependencies.

## Usage

```bash
cat > sprites.json <<'EOF'
[{"name":"hero","w":32,"h":48},{"name":"tile","w":16,"h":16},{"name":"coin","w":12,"h":12}]
EOF

# Human-readable report
atlasforge pack sprites.json --width 128

# JSON layout for the engine, rounded to power of two
atlasforge pack manifest.json --width 256 --pot --format json -o atlas.json

# Build gate: fail if atlas grows past a memory budget
atlasforge pack manifest.json --width 512 --max-height 1024
```

## Features

- Shelf packing sorted by height; deterministic output.
- Configurable padding and optional power-of-two dimensions.
- Fill-rate report and JSON layout export for engine import.

MIT licensed.

## v0.2 — occupancy and overlap checks

`--check-overlap` verifies the pack contains no overlapping rectangles and prints the
atlas fill ratio (backed by `atlasforge.analysis.occupancy` / `find_overlaps`):

```bash
atlasforge pack sprites.json --width 128 --check-overlap
```
