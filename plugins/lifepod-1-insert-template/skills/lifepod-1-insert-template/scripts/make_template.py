#!/usr/bin/env python3
"""Rebuild the LifePod 1.0 template files from assets/lifepod1-outline.csv, at any height.

    python3 make_template.py <output folder> [--height 26.11]

Writes the same files as assets/, with the same names: lifepod1-envelope-<H>mm.step and .stl, lifepod1-outline.dxf,
.svg and .csv (counterclockwise), outline-drawing.png, and print-at-100-percent.pdf (page 1: photo grid sheet,
page 2: the outline at true size). base-patterns.png comes from base_pattern.py.
Requires: numpy, shapely>=2, build123d, ezdxf, matplotlib.
"""
from pathlib import Path

import ezdxf
import matplotlib
import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402


import argparse
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--height', type=float, default=26.11)
args = ap.parse_args()
OUT = Path(args.out)
OUT.mkdir(parents=True, exist_ok=True)
H = args.height    # 26.11 = the tallest inserts printed for this pod so far
H_STOCK = 16.11    # height of the downloaded stock blank
pts = np.loadtxt(Path(__file__).resolve().parent.parent / "assets" / "lifepod1-outline.csv", delimiter=",", skiprows=1)  # pod center at 0,0; keypad end -y
poly = orient(Polygon(pts).buffer(0), 1)  # counterclockwise, as CAD libraries such as manifold3d expect
xy = np.round(np.array(poly.exterior.coords)[:-1], 3)
xy = xy[np.r_[True, np.any(np.diff(xy, axis=0) != 0, axis=1)]]  # drop points that repeat after rounding
if np.all(xy[0] == xy[-1]):
    xy = xy[:-1]
poly = Polygon(xy)
assert poly.is_valid and poly.exterior.is_ccw
x0, y0, x1, y1 = poly.bounds
print("outline %.2f x %.2f mm, x %.2f..%.2f, y %.2f..%.2f, %d points" % (x1 - x0, y1 - y0, x0, x1, y0, y1, len(xy)))

# STEP (a real solid in Fusion 360 / any CAD): polyline face extruded
from build123d import BuildPart, BuildSketch, Polyline, make_face, extrude, export_step, export_stl, BuildLine  # noqa: E402
with BuildPart() as bp:
    with BuildSketch():
        with BuildLine():
            Polyline(*[tuple(p) for p in xy], close=True)
        make_face()
    extrude(amount=H)
export_step(bp.part, str(OUT / f"lifepod1-envelope-{H:.1f}mm.step"))
export_stl(bp.part, str(OUT / f"lifepod1-envelope-{H:.1f}mm.stl"), tolerance=0.01)
print("step volume %.0f vs %.0f" % (bp.part.volume, poly.area * H))

# 2D outline
doc = ezdxf.new(units=ezdxf.units.MM)
doc.modelspace().add_lwpolyline([tuple(p) for p in xy], close=True)
doc.saveas(OUT / "lifepod1-outline.dxf")
np.savetxt(OUT / "lifepod1-outline.csv", xy, delimiter=",", fmt="%.3f", header="x_mm,y_mm (pod center at 0,0; keypad/latch end toward -y; closed loop, counterclockwise)", comments="")
pad = 2
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" viewBox="%.2f %.2f %.2f %.2f">'
       '<path d="M %s Z" fill="none" stroke="black" stroke-width="0.3"/></svg>\n') % (
    x1 - x0 + 2 * pad, y1 - y0 + 2 * pad, x0 - pad, -y1 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad,
    " L ".join("%.3f %.3f" % (p[0], -p[1]) for p in xy))
(OUT / "lifepod1-outline.svg").write_text(svg)

# dimensioned drawing
fig, a = plt.subplots(figsize=(8.5, 10.5))
a.fill(*poly.exterior.xy, fc="#dfe9fb", ec="k", lw=1.2)
a.plot([0], [0], "k+", ms=12)
a.annotate("origin (0, 0) = pod center", (0, 0), (8, 8), fontsize=9)
a.annotate("", (x0, y1 + 6), (x1, y1 + 6), arrowprops=dict(arrowstyle="<->"))
a.text(0, y1 + 8, "%.2f mm" % (x1 - x0), ha="center", fontsize=10)
a.annotate("", (x1 + 6, y0), (x1 + 6, y1), arrowprops=dict(arrowstyle="<->"))
a.text(x1 + 8, 0, "%.2f mm" % (y1 - y0), rotation=90, va="center", fontsize=10)
a.text(0, y0 - 9, "KEYPAD / LATCH END (-y): notch and two reliefs\nmust stay exactly as drawn", ha="center", va="top", fontsize=9, color="#b03030")
a.text(0, y1 - 8, "HINGE END (+y)", ha="center", fontsize=9)
a.set_aspect("equal"); a.set_xlim(x0 - 12, x1 + 16); a.set_ylim(y0 - 22, y1 + 14)
a.set_xticks(range(-80, 81, 20)); a.set_yticks(range(-100, 101, 20)); a.grid(alpha=.35)
a.set_title("LifePod 1.0 insert boundary, from above (mm). Height: %.2f (ours) / %.2f (stock blank)" % (H, H_STOCK), fontsize=10)
fig.savefig(OUT / "outline-drawing.png", dpi=130, bbox_inches="tight")
plt.close(fig)

# PDF: page 1 photo grid sheet, page 2 the outline at true size
W, HP = 215.9, 279.4  # US Letter (fits A4 too: everything stays inside 200 x 265)
FW, FH = 190.0, 250.0


def frame(a):
    for x in np.arange(-FW / 2, FW / 2 + .1, 10):
        major = round(x + FW / 2) % 50 == 0
        a.plot([x, x], [-FH / 2, FH / 2], c="#707070" if major else "#b8b8b8", lw=.7 if major else .35)
    for y in np.arange(-FH / 2, FH / 2 + .1, 10):
        major = round(y + FH / 2) % 50 == 0
        a.plot([-FW / 2, FW / 2], [y, y], c="#707070" if major else "#b8b8b8", lw=.7 if major else .35)
    a.plot([-FW / 2, FW / 2, FW / 2, -FW / 2, -FW / 2], [-FH / 2, -FH / 2, FH / 2, FH / 2, -FH / 2], c="k", lw=1.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.fill([sx * FW / 2, sx * (FW / 2 - 8), sx * (FW / 2 - 8), sx * FW / 2], [sy * FH / 2, sy * FH / 2, sy * (FH / 2 - 8), sy * (FH / 2 - 8)], fc="k")


def page(pdf, title, foot, draw):
    fig = plt.figure(figsize=(W / 25.4, HP / 25.4))
    a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(-W / 2, W / 2); a.set_ylim(-HP / 2, HP / 2); a.axis("off")
    draw(a)
    a.text(0, FH / 2 + 7.5, title, ha="center", va="center", fontsize=8.5, wrap=True)  # kept narrow and clear of
    a.text(0, -FH / 2 - 7.5, foot, ha="center", va="center", fontsize=7.5)  # the frame, so it can't look like a corner
    pdf.savefig(fig); plt.close(fig)


FOOT = 'Print at 100% ("Actual size"). Check: frame 190 x 250 mm, squares 10 mm.'
with PdfPages(OUT / "print-at-100-percent.pdf") as pdf:
    page(pdf, "Photo sheet: items inside the frame, 10 mm clear of it", FOOT, frame)

    def tpl(a):
        a.plot(*poly.exterior.xy, c="#1f5fd0", lw=1.0)
        for x in range(-70, 71, 10):
            a.plot([x, x], [y0 - 6, y0 - 3], c="#999999", lw=.4)
        a.text(0, y0 - 9, "keypad / latch end", ha="center", fontsize=8, color="#b03030")
        a.text(0, 0, "+", ha="center", va="center", fontsize=10)
        a.text(-60, y1 - 12, "Insert boundary at true size (%.2f x %.2f mm)" % (x1 - x0, y1 - y0), fontsize=7.5, color="#444444")
        a.plot([-50, 50], [y0 - 16, y0 - 16], c="k", lw=1.2)  # 100 mm scale bar to check the print
        for x in (-50, 50):
            a.plot([x, x], [y0 - 18, y0 - 14], c="k", lw=1.2)
        a.text(0, y0 - 20, "100 mm", ha="center", va="top", fontsize=7.5)
    page(pdf, "True-size boundary: lay your items on it", 'Print at 100% ("Actual size"). Check: the bar is 100 mm.', tpl)
print("wrote", OUT)
