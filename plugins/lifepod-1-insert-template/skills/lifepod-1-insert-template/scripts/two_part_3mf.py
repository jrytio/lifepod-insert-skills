#!/usr/bin/env python3
"""Put the base and the top of an insert into one 3MF as one object made of two parts, so that each part can get its
own AMS filament in Bambu Studio.

    python3 two_part_3mf.py work/insert.3mf work/base.stl work/top.stl

Both STLs must be binary, in the same coordinates (as exported from one design), touching at the base height.
Not yet checked in Bambu Studio. If it opens as two separate objects instead, use the by-hand way:
  1. drag both STLs into Bambu Studio together;
  2. answer Yes to "load these files as a single object with multiple parts?";
  3. in the object list, give the base part one filament and the top part another.
Requires: numpy.
"""
import argparse
import struct
import zipfile
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("base")
ap.add_argument("top")
a = ap.parse_args()


def read_stl(f):
    if not Path(f).is_file():
        raise SystemExit(f"{f} not found")
    b = Path(f).read_bytes()
    if len(b) < 84:
        raise SystemExit(f"{f}: not an STL")
    n = struct.unpack("<I", b[80:84])[0]
    if len(b) != 84 + 50 * n:
        raise SystemExit(f"{f}: not a binary STL (re-export it as binary)")
    tri = np.frombuffer(b[84:], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), count=n)["v"]
    v, inv = np.unique(np.round(tri.reshape(-1, 3), 5), axis=0, return_inverse=True)
    return v, inv.reshape(-1, 3)


def mesh_xml(oid, name, v, t):
    vs = "".join(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in v)
    ts = "".join(f'<triangle v1="{i}" v2="{j}" v3="{k}"/>' for i, j, k in t)
    return f'<object id="{oid}" name="{name}" type="model"><mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh></object>'


parts = [("base", *read_stl(a.base)), ("top", *read_stl(a.top))]
objs = "".join(mesh_xml(i + 1, n, v, t) for i, (n, v, t) in enumerate(parts))
model = ('<?xml version="1.0" encoding="UTF-8"?>'
         '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
         f'<resources>{objs}<object id="3" name="insert" type="model"><components>'
         '<component objectid="1"/><component objectid="2"/></components></object></resources>'
         '<build><item objectid="3"/></build></model>')
types = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
out = Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", types)
    z.writestr("_rels/.rels", rels)
    z.writestr("3D/3dmodel.model", model)
zb = [p[1][:, 2] for p in parts]
print(f"{out}: one object, parts 'base' (z {zb[0].min():.2f}..{zb[0].max():.2f}) and 'top' "
      f"(z {zb[1].min():.2f}..{zb[1].max():.2f})")
if abs(zb[0].max() - zb[1].min()) > 0.01:
    print("note: the top doesn't start where the base ends; check that the two parts touch")
