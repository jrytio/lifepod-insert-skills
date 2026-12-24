#!/usr/bin/env python3
"""Flatten a photo of the grid sheet to true scale (10 px per mm) using its four black corner blocks.

    python3 rectify_photo.py photo.jpg work/item1 [--frame 190x250] [--measured 190.4x249.1]

Writes:
  work/item1.png       the sheet seen from straight above; the frame's top-left corner is at (150, 150) px,
                     10 px = 1 mm, x to the right, y down
  work/item1_grid.jpg  the same with a 10 mm grid drawn over it: the lines must sit on the printed grid
  work/item1.json      the transform, the frame size used, and the camera foot point (for trace_outline.py)

--measured is what the user measured on their print (a printer is often 0.1 to 1 percent off).
Requires: opencv-python, numpy.
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

S = 10.0   # px per mm in the output
PAD = 150  # px of margin around the frame

ap = argparse.ArgumentParser()
ap.add_argument("photo")
ap.add_argument("out")
ap.add_argument("--frame", default="190x250", help="frame size as printed on the sheet, mm (width x height)")
ap.add_argument("--measured", help="frame size the user measured on their print, mm")
a = ap.parse_args()


def size(txt, what):
    try:
        w, h = map(float, txt.lower().replace(" ", "").split("x"))
        return w, h
    except ValueError:
        raise SystemExit(f"{what} must look like 190x250 (mm), got {txt!r}")


FW, FH = size(a.frame, "--frame")
MEAS = size(a.measured, "--measured") if a.measured else None
Path(a.out).parent.mkdir(parents=True, exist_ok=True)

im = cv2.imread(a.photo)
if im is None:
    hint = ""
    if a.photo.lower().endswith((".heic", ".heif")):
        hint = (" (iPhone HEIC: convert it first, for example on a Mac `sips -s format jpeg in.heic --out in.jpg`, or set"
                " Settings > Camera > Formats > Most Compatible)")
    raise SystemExit(f"cannot read {a.photo}{hint}")
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
h_img, w_img = g.shape
# the paper: the large bright region
thr = max(110, int(np.percentile(g, 60)) - 40)
pm = cv2.morphologyEx((g > thr).astype(np.uint8), cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(pm)
big = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 0.02 * g.size]).astype(np.uint8)
if not big.any():
    raise SystemExit("could not find the white sheet: shoot it on a darker table, filling most of the photo")
paper = np.zeros_like(big)
cv2.fillConvexPoly(paper, cv2.convexHull(cv2.findNonZero(big)), 1)
# candidate corner blocks: solid dark squares on the paper, scaled to the photo size
dark0 = ((g < 100) & (paper > 0)).astype(np.uint8)
k = max(5, int(round(min(h_img, w_img) / 120)) | 1)
dark = cv2.morphologyEx(dark0, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(dark)
paper_area = paper.sum()
block_area = paper_area * (8 * 8) / (216 * 279)  # an 8 mm block on a letter page
cands = [(i, cen[i]) for i in range(1, n)
         if 0.3 * block_area < st[i, 4] < 3 * block_area and 0.6 < st[i, 2] / st[i, 3] < 1.6 and st[i, 4] / (st[i, 2] * st[i, 3]) > 0.7]
if len(cands) < 4:
    raise SystemExit(f"found {len(cands)} corner blocks, need 4: keep all four black corners in the shot, avoid glare on them")
corners = [max(cands, key=lambda q: sx * q[1][0] + sy * q[1][1]) for sx in (-1, 1) for sy in (-1, 1)]
ctr = np.mean([p for _, p in corners], axis=0)
pts = {}
r = int(np.sqrt(block_area) * 1.5)
_, lab0 = cv2.connectedComponents(dark0)
for i_blk, p in corners:  # the outer corner of each block is the frame corner
    wm = np.zeros_like(dark0)
    x0, y0 = int(p[0]), int(p[1])
    wm[max(0, y0 - r):y0 + r, max(0, x0 - r):x0 + r] = 1
    own = np.bincount(lab0[lab == i_blk]).argmax()  # only the dark area joined to this block (block + frame line),
    ys, xs = np.nonzero((lab0 == own) & (wm > 0))     # so printed text near a corner can't be taken for it
    d = np.array([np.sign(p[0] - ctr[0]), np.sign(p[1] - ctr[1])])
    j = np.argmax(xs * d[0] + ys * d[1])
    pts[(int(d[0]), int(d[1]))] = (float(xs[j]), float(ys[j]))
src = np.float32([pts[(-1, -1)], pts[(1, -1)], pts[(1, 1)], pts[(-1, 1)]])  # TL, TR, BR, BL in the photo
# map the photo's longer frame side to the frame's longer side
side_x = np.linalg.norm(src[1] - src[0]) + np.linalg.norm(src[2] - src[3])
side_y = np.linalg.norm(src[3] - src[0]) + np.linalg.norm(src[2] - src[1])
fw, fh = (max(FW, FH), min(FW, FH)) if side_x > side_y else (min(FW, FH), max(FW, FH))
dst = np.float32([[0, 0], [fw, 0], [fw, fh], [0, fh]]) * S + PAD
Hm = cv2.getPerspectiveTransform(src, dst)
size = (int(fw * S + 2 * PAD), int(fh * S + 2 * PAD))
out = cv2.warpPerspective(im, Hm, size, flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255))
if not cv2.imwrite(a.out + ".png", out):
    raise SystemExit(f"could not write {a.out}.png")
# print-scale correction: true mm per frame mm
sx = sy = 1.0
if MEAS:
    MW, MH = MEAS
    sx, sy = (MW / FW, MH / FH) if fw == min(FW, FH) else (MH / FH, MW / FW)
# camera foot point (approximation: the photo center, mapped onto the sheet)
c = cv2.perspectiveTransform(np.float32([[[w_img / 2, h_img / 2]]]), Hm)[0, 0]
foot = [float((c[0] - PAD) / S), float((c[1] - PAD) / S)]
json.dump(dict(photo=a.photo, H=Hm.tolist(), px_per_mm=S, pad_px=PAD, frame_mm=[fw, fh], print_scale=[sx, sy],
               camera_foot_mm=foot), open(a.out + ".json", "w"), indent=1)
v = out.copy()
for x in range(0, int(fw) + 1, 10):
    cv2.line(v, (int(PAD + x * S), PAD), (int(PAD + x * S), PAD + int(fh * S)), (0, 0, 255) if x % 50 == 0 else (0, 200, 0), 1)
for y in range(0, int(fh) + 1, 10):
    cv2.line(v, (PAD, int(PAD + y * S)), (PAD + int(fw * S), int(PAD + y * S)), (0, 0, 255) if y % 50 == 0 else (0, 200, 0), 1)
cv2.imwrite(a.out + "_grid.jpg", cv2.resize(v, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
print(f"frame corners found; output {size[0]}x{size[1]} px = {fw:.0f} x {fh:.0f} mm frame at 10 px/mm; "
      f"camera foot about ({foot[0]:.0f}, {foot[1]:.0f}) mm. Check {a.out}_grid.jpg: the drawn grid must sit on the printed one.")
