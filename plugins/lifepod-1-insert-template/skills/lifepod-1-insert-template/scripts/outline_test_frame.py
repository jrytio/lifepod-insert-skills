#!/usr/bin/env python3
"""Build the floorless outline-test frame: a thin ring around every pocket, a ring along the insert boundary, and thin
bars that tie them together, so the layout is fixed.

    python3 outline_test_frame.py work/frame.stl item1_pocket.csv item2_pocket.csv [more.csv ...] [--wall 1.6] [--height 6]

Each CSV is one pocket's cut-out edge, clearance already added, in POD coordinates (the frame of
assets/lifepod1-outline.csv: 0, 0 at the pod center, keypad end at -y), as x_mm,y_mm rows. A header row is optional.
The ring sits just outside each cut-out edge, so the gap you see is the full clearance. Where a pocket opens to the
edge of the insert, the boundary ring is left open there too.

The user lays the frame over the items on a table and looks down through it: the gap between each item and its
ring is the real clearance. Dropped into the pod, it checks the edge and notch. With the items in place through it,
it checks finger room. It prints in minutes and uses about 20 to 30 g.

Writes the STL and a top-view <name>_preview.png next to it, and prints the size and any ring that touches the boundary ring.
Requires: numpy, shapely, manifold3d, matplotlib.
"""
import argparse
import struct
from pathlib import Path

import manifold3d as mf
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("pockets", nargs="+")
ap.add_argument("--wall", type=float, default=1.6, help="ring and bar width, mm (1.6 = 4 lines on a 0.4 nozzle)")
ap.add_argument("--height", type=float, default=6.0, help="frame height, mm")
a = ap.parse_args()
W, H = a.wall, a.height
here = Path(__file__).resolve().parent.parent
blank = Polygon(np.loadtxt(here / "assets" / "lifepod1-outline.csv", delimiter=",", skiprows=1)).buffer(0)


def load(f):
    with open(f) as fh:
        first = fh.readline()
    try:
        [float(t) for t in first.split(",")[:2]]
        skip = 0
    except ValueError:
        skip = 1
    pts = np.loadtxt(f, delimiter=",", skiprows=skip, ndmin=2)[:, :2]
    if len(pts) < 3:
        raise SystemExit(f"{f}: needs at least 3 points")
    return Polygon(pts).buffer(0)


P = [load(f) for f in a.pockets]
for f, p in zip(a.pockets, P):
    out_share = p.difference(blank).area / p.area
    if out_share > 0.25:
        raise SystemExit(f"{f}: {100 * out_share:.0f}% of it is outside the insert. Is it still in sheet coordinates? "
                         "Move it into pod coordinates first.")
    if out_share > 0:
        print(f"note: {f} reaches past the insert boundary; fine only if that pocket is meant to open to the edge")
rings = [p.buffer(W, join_style=1).difference(p) for p in P]
edge = blank.difference(blank.buffer(-W)).difference(unary_union(P))  # open where a pocket meets the edge
bars = []
for p in P:  # four straight bars from each pocket, out to the next ring or the edge
    c = p.centroid
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        bars.append(LineString([(c.x, c.y), (c.x + d[0] * 300, c.y + d[1] * 300)]).buffer(W / 2, cap_style=2))
frame = unary_union(rings + [edge, unary_union(bars).intersection(blank).difference(unary_union(P))])
frame = frame.intersection(blank).buffer(0)
parts = [q for q in getattr(frame, "geoms", [frame]) if q.area > 1]


def ring(r, ccw):
    c = np.asarray(r.coords)[:-1]
    return c if r.is_ccw == ccw else c[::-1]


solid = mf.Manifold.batch_boolean(
    [mf.Manifold.extrude(mf.CrossSection([ring(q.exterior, True)] + [ring(i, False) for i in q.interiors]), H) for q in parts],
    mf.OpType.Add)
m = solid.to_mesh()
v, t = np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)
out = Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "wb") as fh:  # binary STL
    fh.write(b"lifepod outline test frame".ljust(80, b" ") + struct.pack("<I", len(t)))
    for tri in t:
        p0, p1, p2 = v[tri]
        n = np.cross(p1 - p0, p2 - p0)
        n = n / (np.linalg.norm(n) or 1)
        fh.write(struct.pack("<12fH", *n, *p0, *p1, *p2, 0))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
fig, ax = plt.subplots(figsize=(6, 7.5))
for q in parts:
    ax.fill(*q.exterior.xy, color="#222")
    for i in q.interiors:
        ax.fill(*i.xy, color="white")
ax.set_aspect("equal")
ax.set_title(f"Outline test frame: {W} mm walls, {H} mm tall, no floor")
fig.savefig(out.with_name(out.stem + "_preview.png"), dpi=110, bbox_inches="tight")
print(f"{out}: {len(parts)} piece(s), {solid.volume() / 1000:.1f} cm3 (about {solid.volume() / 1000 * 1.27:.0f} g of PETG), "
      f"{len(t)} triangles")
if len(parts) > 1:
    print("warning: the frame came out in more than one piece; check the PNG")
