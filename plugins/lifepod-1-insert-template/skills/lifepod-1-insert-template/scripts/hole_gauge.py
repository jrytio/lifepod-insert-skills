#!/usr/bin/env python3
"""Build a small test block of tapered friction-fit holes, for any round item that stands in a hole (cartridges,
batteries, pens, lip balm, bits, vials). The user prints it, pushes the item into each hole, and reports which one
holds best when the block is turned upside down.

    python3 hole_gauge.py work/gauge.stl --dia 14.5
    python3 hole_gauge.py work/gauge.stl --top 10.42 --min 9.5        # the profile that tested best (see design-rules)

Each hole is a cone that narrows from --top at the surface by --taper mm of diameter per mm of depth until it reaches
--min, then runs straight to the floor. The item wedges at the depth where the hole matches its diameter, and pushing
harder makes it tighter. With --dia, --top defaults to dia + 0.5 and --min to dia - 0.45 (an estimate copied from the
tested profile).

The block has one hole per --steps offset (default -0.1, 0, +0.1 mm, applied to the whole profile), left to right,
plus any --straight plain holes after them. Hole N is marked with N notches on the top of the front edge.

Options: --taper 0.07  --depth 20 (hole depth, mm)  --floor 1.2  --wall 3  --gap 2 (between holes)  --chamfer 0.85
Writes a binary STL. Requires: numpy, manifold3d.
"""
import argparse
import struct
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--dia", type=float, help="the item's measured diameter, mm")
ap.add_argument("--top", type=float, help="hole diameter at the surface, mm")
ap.add_argument("--min", type=float, help="narrowest hole diameter, mm")
ap.add_argument("--taper", type=float, default=0.07, help="mm of diameter lost per mm of depth")
ap.add_argument("--steps", type=float, nargs="+", default=[-0.1, 0.0, 0.1])
ap.add_argument("--straight", type=float, nargs="*", default=[], help="plain straight holes to add, mm")
ap.add_argument("--depth", type=float, default=20.0)
ap.add_argument("--floor", type=float, default=1.2)
ap.add_argument("--wall", type=float, default=3.0)
ap.add_argument("--gap", type=float, default=2.0)
ap.add_argument("--chamfer", type=float, default=0.85)
a = ap.parse_args()

top = a.top if a.top is not None else (a.dia + 0.5 if a.dia else None)
mn = a.min if a.min is not None else (a.dia - 0.45 if a.dia else None)
if top is None or mn is None:
    raise SystemExit("give --dia, or both --top and --min")
if not (0 < mn <= top < 80) or not (0 < a.taper < 1) or a.depth <= 0 or a.floor < 0.6:
    raise SystemExit("sizes look wrong: need 0 < min <= top < 80 mm, 0 < taper < 1, depth > 0, floor >= 0.6")
H = a.floor + a.depth
SEG = 128


def hole(d_top, d_min, straight=False):
    """A solid of revolution to subtract, axis on z, surface at z = H, overshooting it by 1 mm."""
    c = a.chamfer
    pts = [(0, H + 1), (d_top / 2 + c + 1, H + 1), (d_top / 2 + c, H), (d_top / 2, H - c)]
    if not straight and d_min < d_top:
        z_min = H - (d_top - d_min) / a.taper
        if z_min > a.floor:
            pts.append((d_min / 2, z_min))
        else:
            d_min = d_top - a.taper * a.depth
    pts += [(d_min / 2, a.floor), (0, a.floor)]
    return Manifold.revolve(CrossSection([[(r, z) for r, z in pts][::-1]]), SEG), d_min


holes = [(f"taper {s:+.2f}", top + s, mn + s, False) for s in a.steps]
holes += [(f"straight {d:.2f}", d, d, True) for d in a.straight]
widest = max(d for _, d, _, _ in holes) + 2 * a.chamfer
L = 2 * a.wall + len(holes) * widest + (len(holes) - 1) * a.gap
W = widest + 2 * a.wall
block = Manifold.cube((L, W, H)).translate((-L / 2, -W / 2, 0))

print(f"{'hole':>4}  {'kind':<15} {'top':>6} {'narrowest':>9} {'reached at':>10}" + ("  item wedges at" if a.dia else ""))
for i, (name, dt, dm, st) in enumerate(holes):
    x = -L / 2 + a.wall + widest / 2 + i * (widest + a.gap)
    cut, dm_real = hole(dt, dm, st)
    block = block - cut.translate((x, 0, 0))
    for k in range(i + 1):  # i+1 notches, 1 mm wide, 2 mm apart, on the front top edge
        nx = x + (k - i / 2) * 2.0
        block = block - Manifold.cube((1.0, 2.4, 1.6)).translate((nx - 0.5, -W / 2 - 1.2, H - 1.2))
    reach = "-" if st else f"{(dt - dm_real) / a.taper:.1f} mm"
    wedge = ""
    if a.dia:
        wedge = "loose" if dm_real > a.dia else ("at the top" if dt <= a.dia else f"{(dt - a.dia) / a.taper:.1f} mm deep")
        if st:
            wedge = "loose" if dt > a.dia else "tight"
    print(f"{i + 1:>4}  {name:<15} {dt:>6.2f} {dm_real:>9.2f} {reach:>10}" + (f"  {wedge}" if a.dia else ""))

m = block.to_mesh()
v = np.asarray(m.vert_properties)[:, :3].astype(np.float32)
t = np.asarray(m.tri_verts)
tri = v[t]
n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
rec = np.zeros(len(t), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
rec["n"], rec["v"] = n, tri.reshape(-1, 9)
out = Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(b"hole gauge".ljust(80, b" ") + struct.pack("<I", len(t)) + rec.tobytes())
print(f"{out}: {L:.1f} x {W:.1f} x {H:.1f} mm, {block.volume() / 1000:.1f} cm3 (about {block.volume() * 1.27e-3:.0f} g of PETG)")
