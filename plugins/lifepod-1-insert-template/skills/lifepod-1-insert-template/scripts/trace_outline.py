#!/usr/bin/env python3
"""Trace a dark object on a flattened grid-sheet photo (from rectify_photo.py) into a true-size outline in mm.

    python3 trace_outline.py work/item1 --thickness <mm> --distance <mm> [--threshold 100] [--edge-frac 0.8] [--keep 1]

--thickness  the object's thickness lying flat, mm (calipers, or a published width)
--distance   lens to paper, in mm (a tape measure; 1.8 m is 1800)
--edge-frac  where the silhouette edge sits, as a share of the thickness (0.8 = near the top, right for most items
             with rounded or chamfered sides; use 1.0 for straight-sided boxes)
--threshold  gray level below which a pixel counts as the object (try 80 to 140 and compare the overlays)

The object looks bigger than it is because its edge stands above the paper; the outline is shrunk toward the
camera foot point by (D - h) / D with h = edge-frac * thickness. Then the print-scale correction is applied.

Writes work/item1_outline.csv (x_mm, y_mm, y up, origin at the frame's bottom-left corner: SHEET coordinates, so move
it into pod coordinates before using it as a pocket), work/item1_trace.jpg
(the trace drawn on the photo) and prints the size, to check against calipers or published dimensions.
Requires: opencv-python, numpy.
"""
import argparse
import json

import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("base", help="the out path given to rectify_photo.py")
ap.add_argument("--thickness", type=float, required=True)
ap.add_argument("--distance", type=float, required=True)
ap.add_argument("--threshold", type=int, default=100)
ap.add_argument("--edge-frac", type=float, default=0.8)
ap.add_argument("--keep", type=int, default=1, help="number of objects to trace (largest first)")
a = ap.parse_args()
import os
for f in (a.base + ".json", a.base + ".png"):
    if not os.path.exists(f):
        raise SystemExit(f"{f} not found: run rectify_photo.py with the same output path first")
if a.distance < 300 or a.distance < 20 * a.thickness:
    raise SystemExit(f"--distance {a.distance:g} looks wrong: it is lens to paper in mm (1.8 m = 1800)")
if not 0 < a.thickness < 80:
    raise SystemExit(f"--thickness {a.thickness:g} looks wrong: it is the item's thickness lying flat, in mm")
meta = json.load(open(a.base + ".json"))
S, PAD = meta["px_per_mm"], meta["pad_px"]
fw, fh = meta["frame_mm"]
sx, sy = meta["print_scale"]
foot = np.array(meta["camera_foot_mm"])
im = cv2.imread(a.base + ".png")
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
inner = np.zeros_like(g)
m2, m10 = int(2 * S), int(10 * S)  # inside the frame line; clear of the 8 mm corner blocks
X0, Y0, X1, Y1 = PAD + m2, PAD + m2, PAD + int(fw * S) - m2, PAD + int(fh * S) - m2
inner[Y0:Y1, X0:X1] = 1
for cx in (PAD, PAD + int(fw * S) - m10):
    for cy in (PAD, PAD + int(fh * S) - m10):
        inner[cy:cy + m10, cx:cx + m10] = 0
mask = (((g < a.threshold) | (hsv[..., 1] > 90)) & (inner > 0)).astype(np.uint8)  # dark, or strongly colored (brass)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cs = sorted(cs, key=cv2.contourArea, reverse=True)[:a.keep]
if not cs:
    raise SystemExit("no object found: try a higher --threshold")
h = a.edge_frac * a.thickness
k = (a.distance - h) / a.distance
v = im.copy()
for n, c in enumerate(cs, 1):
    p = (c.reshape(-1, 2).astype(float) - PAD) / S             # frame mm, y down
    p = foot + (p - foot) * k                                  # height correction
    p = np.c_[p[:, 0] * sx, (fh - p[:, 1]) * sy]               # print scale, y up
    tag = "" if a.keep == 1 else f"_{n}"
    np.savetxt(f"{a.base}_outline{tag}.csv", p, delimiter=",", fmt="%.3f", header="x_mm,y_mm", comments="")
    w_, h_ = p.max(0) - p.min(0)
    print(f"object {n}: {w_:.1f} x {h_:.1f} mm (along x x along y), area {cv2.contourArea(c) / S / S * k * k * sx * sy:.0f} mm2, "
          f"height correction {100 * (1 - k):.2f}% -> {a.base}_outline{tag}.csv")
    cv2.drawContours(v, [c], -1, (0, 0, 255), 2)
    bx, by, bw, bh = cv2.boundingRect(c)
    if bx <= X0 + 1 or by <= Y0 + 1 or bx + bw >= X1 - 1 or by + bh >= Y1 - 1:
        print(f"WARNING: object {n} touches the frame edge, so it may be cut off. Retake the photo with it at least "
              f"10 mm inside the frame.")
x, y, w, hh = cv2.boundingRect(np.vstack(cs))
cv2.imwrite(a.base + "_trace.jpg", v[max(0, y - 60):y + hh + 60, max(0, x - 60):x + w + 60])
print(f"check {a.base}_trace.jpg: the red line must follow the edge, with no shadow or glare included or cut off")
