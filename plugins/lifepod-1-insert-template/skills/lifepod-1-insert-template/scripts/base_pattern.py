#!/usr/bin/env python3
"""Open patterns for the base of a LifePod 1.0 insert: hex, fish scale or diamond.

The base ties the raised parts together, so it stays solid under every raised part and round hole, and keeps a solid
band along every edge. Only the open floor (pocket floors, gaps between raised parts) gets the pattern, cut straight
through, so it prints with no overhang.

Use from a build script (put this scripts folder on sys.path first):
    from base_pattern import pattern_cuts
    cuts = pattern_cuts(open_floor, "hex", walls=3)   # kind: "hex", "scale" (fish scale) or "diamond"
`open_floor` is in pod coordinates. The 11 mm strip along the keypad edge is always left solid.

Or run it to draw all three on the template outline:
    python3 base_pattern.py out.png [--walls 3]

Rib width: a rib is filled by the walls from both of its sides, so make it 2 x walls x 0.4 mm on a 0.4 nozzle
(2 walls: 1.6 mm, 3 walls: 2.4 mm, 4 walls: 3.2 mm). Then the slicer lays whole lines with no thin gap fill.
These widths are an estimate for Bambu Studio's stock 0.4 profiles: check the ribs in the slicer preview.
Requires: numpy, shapely (matplotlib to draw).
"""

import math

import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

NOZZLE = 0.4          # P1S stock nozzle, mm


def rib_width(walls, nozzle=NOZZLE):
    """Rib that the walls from both sides fill exactly: 2 x walls lines of about one nozzle width."""
    return round(2 * walls * nozzle, 2)


MIN_OPEN = 2.2        # a clipped opening at an edge must still be this wide somewhere, or it is dropped (mm)
MIN_AREA_FRAC = 0.15  # and keep at least this share of a full cell's area
HEX_FLATS = 15.0      # hexagon cell, across the flats, center to center (mm); 10 was used first, 15 on the later insert
SCALE_R = 7.0         # fish scale radius (mm)
DIAMOND = 9.0         # diamond cell, center to center (mm)
KEYPAD_Y = -99.65     # the keypad edge of the outline, pod coordinates (mm)
KEYPAD_STRIP = 11.0   # solid strip kept along the keypad edge for stiffness (mm)


def _grid_cells(bounds, kind):
    x0, y0, x1, y1 = bounds
    x0 -= 20; y0 -= 20; x1 += 20; y1 += 20
    cells = []
    if kind == "hex":
        p = HEX_FLATS  # centre spacing across flats
        r = p / math.sqrt(3)  # corner radius of the full (rib-less) cell
        hexagon = Polygon([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 60)])
        dx, dy = 1.5 * r, p
        for i, x in enumerate(np.arange(x0, x1, dx)):
            for y in np.arange(y0 + (p / 2 if i % 2 else 0), y1, dy):
                cells.append(affinity.translate(hexagon, x, y))
    elif kind == "scale":
        # Rows of circles; each row overlaps the one above. A scale is the part
        # of a circle not covered by the next row up: rounded bottom, pointed top.
        R = SCALE_R
        dx, dy = 2 * R, R
        rows = {}
        for j, y in enumerate(np.arange(y0, y1 + 2 * R, dy)):
            rows[j] = [Point(x + (R if j % 2 else 0), y).buffer(R, quad_segs=24) for x in np.arange(x0, x1, dx)]
        for j in rows:
            if j + 1 not in rows:
                continue
            above = unary_union(rows[j + 1])
            for c in rows[j]:
                cells.append(c.difference(above))
    elif kind == "diamond":
        p = DIAMOND
        d = Polygon([(p / 2, 0), (0, p / 2), (-p / 2, 0), (0, -p / 2)])
        for i, x in enumerate(np.arange(x0, x1, p / 2)):
            for y in np.arange(y0 + (p / 2 if i % 2 else 0), y1, p):
                cells.append(affinity.translate(d, x, y))
    else:
        raise ValueError(kind)
    return cells


def pattern_cuts(open_floor, kind, walls=3, rib=None, edge=None, keypad_strip=KEYPAD_STRIP):
    """Openings to cut through the base inside `open_floor` (a shapely area). Rib and edge band default to rib_width(walls)."""
    rib = rib_width(walls) if rib is None else rib
    edge = rib if edge is None else edge
    zone = open_floor.buffer(-edge, join_style="mitre").buffer(0)
    zone = zone.difference(box(-500, -500, 500, KEYPAD_Y + keypad_strip))
    if zone.is_empty:
        return Polygon()
    out = []
    for c in _grid_cells(open_floor.bounds, kind):
        full = c.buffer(-rib / 2, join_style="mitre")
        if full.is_empty or not full.intersects(zone):
            continue
        q = full.intersection(zone)
        for part in getattr(q, "geoms", [q]):
            if part.geom_type != "Polygon" or part.area < MIN_AREA_FRAC * full.area:
                continue
            if part.buffer(-MIN_OPEN / 2).is_empty:
                continue
            out.append(part)
    return unary_union(out)


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--walls", type=int, default=3)
    a = ap.parse_args()
    blank = Polygon(np.loadtxt(Path(__file__).resolve().parent.parent / "assets" / "lifepod1-outline.csv",
                               delimiter=",", skiprows=1)).buffer(0)
    fig, ax = plt.subplots(1, 3, figsize=(13, 6.2))
    for axi, (kind, label) in zip(ax, [("hex", f"hex, {HEX_FLATS:g} mm cells"), ("scale", f"fish scale, {SCALE_R:g} mm radius"),
                                       ("diamond", f"diamond, {DIAMOND:g} mm cells")]):
        cuts = pattern_cuts(blank, kind, walls=a.walls)
        axi.fill(*blank.exterior.xy, color="#2f6fd6")
        for q in getattr(cuts, "geoms", [cuts]):
            axi.fill(*q.exterior.xy, color="white")
        axi.set_aspect("equal"); axi.axis("off")
        axi.set_title(f"{label}\n{rib_width(a.walls)} mm ribs ({a.walls} walls), {100 * cuts.area / blank.area:.0f}% open", fontsize=10)
    fig.suptitle("Base pattern options (the real base stays solid under raised parts and round holes)", fontsize=11)
    fig.savefig(a.out, dpi=110, bbox_inches="tight")
    print("wrote", a.out)
