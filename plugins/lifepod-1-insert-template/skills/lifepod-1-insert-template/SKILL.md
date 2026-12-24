---
name: lifepod-1-insert-template
description: Design a custom 3D-printed insert for a Vaultek LifePod 1.0 case from a proven boundary template, for whatever the user wants to carry in it (a handgun and magazines, a knife, flashlight, multitool, medical or first-aid kit, electronics, cables, chargers, a camera, keys, cash, documents, jewelry, watches), with grid-sheet photos traced at true size when no drawing exists. Use this whenever someone wants a LifePod 1.0 insert, foam replacement, organizer, tray or cutout layout, wants the LifePod 1.0 template, outline, dimensions or boundary, or wants to photograph an object to trace its outline for a case insert, even if they only say "Vaultek", "LifePod" or "case insert" and name the things going in it.
---

# LifePod 1.0 insert template

Use this skill to design a printable insert for a **Vaultek LifePod 1.0**. The boundary is already solved: it was
corrected over three test prints in a real pod, and it includes the notch and two reliefs at the keypad end. The
remaining work is getting the user's items at true size, laying them out, and printing a fit test before the long
print. The items can be anything that fits: a handgun and spare mags, a knife and a light, a first-aid kit,
electronics, valuables. The rules here came from a handgun insert, so the handgun-specific parts are kept in their own
section near the end.

Most rework on inserts like this came from guessed sizes. A wrong number costs the user a print of several hours, so
the steps below are ordered to remove doubt cheaply first.

## What's bundled

| Path | Use |
|---|---|
| `assets/lifepod1-envelope-26.1mm.step` / `.stl` | The space the insert can use, as a solid. Intersect the design with it, or design inside it. |
| `assets/lifepod1-outline.csv` / `.dxf` / `.svg` | The outline in 2D: 154.89 x 201.30 mm, (0, 0) at the pod center, keypad end at -y. |
| `assets/print-at-100-percent.pdf` | Page 1: the photo grid sheet (190 x 250 mm frame, 10 mm grid, four black corner blocks). Page 2: the outline at true size. |
| `assets/outline-drawing.png` | Dimensioned drawing of the outline. Show it to the user. |
| `scripts/rectify_photo.py` | Flattens a grid-sheet photo to 10 px per mm using the corner blocks. |
| `scripts/trace_outline.py` | Traces each item into a true-size outline in mm, with the height and print-scale corrections. |
| `scripts/outline_test_frame.py` | Builds the floorless outline-test frame from the pocket outlines. |
| `scripts/base_pattern.py` | Cuts the base pattern (`hex`, `scale` for fish scale, or `diamond`), with ribs sized for the wall count and the keypad strip left solid. |
| `assets/base-patterns.png` | The three base patterns on the template outline. Show it when the user picks one. |
| `scripts/hole_gauge.py` | Builds a test block of tapered friction-fit holes for any round item, with the suggested size and two variants. |
| `scripts/two_part_3mf.py` | Joins the base and top STLs into one 3MF object with two parts, for two AMS filaments. |
| `scripts/make_template.py` | Rebuilds the outline, envelope, drawing and PDF assets from the CSV, at another height if needed. |
| `references/photo-guide.md` | Step-by-step photo instructions for the user. Send it to them as-is. |
| `references/design-rules.md` | Clearances, walls, base, round holes, materials and P1S/AMS printing, each marked proven or estimate. Read it before laying anything out. |
| `OVERVIEW.html` | One-page visual summary of this skill for the user. |

### Python setup: inside this skill's folder only

Don't install anything system-wide (no `brew`, no global `pip`, no Docker). The scripts get their own environment in
a `.venv` folder inside this skill's folder, so deleting the skill removes everything. On first use, from this skill's
folder (the one holding this SKILL.md):

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Add `.venv/bin/pip install -r requirements-cad.txt` only if you need `make_template.py`. Then run every script with
`.venv/bin/python` (written `PY` below), using full paths, for example
`<skill folder>/.venv/bin/python <skill folder>/scripts/rectify_photo.py ...`. If `.venv` already exists, reuse it.

- The macOS built-in `python3` (3.9 or later) is enough: every script was run on it with these requirement files.
- If macOS asks to install the Command Line Tools when `python3` first runs, that's Apple's own installer. Tell the
  user what it is and let them choose. If they decline, stop and say the scripts can't run without a Python 3.
- The scripts don't use the network, so a "find devices on local networks" prompt never comes from them.

## Fixed facts about the boundary

- **Don't offset, scale or smooth the outline.** Its clearance to the pod is already built in: a version that was
  0.25 mm bigger per side was too snug.
- **Keep the keypad edge exactly as drawn,** at least for the bottom 5 mm. The notch fits a feature in the pod, and
  the two shallow reliefs clear a battery-door tab and a small knob.
- **Height:** 26.11 mm is the tallest insert printed for this pod so far. The stock blank is 16.11 mm. Nobody has
  measured whether a taller insert still lets the lid close with the items in, so don't go above 26.11 mm unless the user
  measures the space. If the user needs a different envelope height, run `scripts/make_template.py <dir> --height H`.

## Workflow

### 0. Show the overview once

On the first use with a user, offer to open `OVERVIEW.html` from this skill's folder: a one-page picture of the whole
process, the key numbers and the base patterns. On macOS, `open "<skill folder>/OVERVIEW.html"` opens it in their
browser straight from the file. Don't start a local web server for it.

### 1. Ask first, all at once

Ask only what changes the geometry:

1. Every item that goes in, with its exact make and model where it has one, and anything attached to it (a case, a
   clip, a mounted light or optic). Ask whether anything is a must-have and what can be left out if space runs short.
2. Any small round things to hold upright in holes (cartridges, batteries, lip balm, pens), and how many.
3. How things should sit: which way each one points, which side faces up, and what they grab first.
4. Their printer and filament. Don't assume any slicer settings. The setup this skill is written for is an
   **out-of-the-box Bambu Lab P1S with AMS** on stock Bambu Studio profiles; follow "Printing on a stock Bambu P1S
   with AMS" in `references/design-rules.md` for it, and adapt for anything else.
   - Suggest 2 walls for test prints and **3 or 4 walls** for the final insert, and size the base ribs to match.
   - Suggest **PETG** for the insert, and **PLA** for quick fit tests only, because PLA softens in a hot car and
     won't last. The base and the top can be different filaments from the AMS.

### 2. Get true-size outlines

You need each item's outline as seen from above, at true size, as the user will carry it, with anything attached to
it. Choose the source, and tell the user which one you used and why.

1. **Search first.** For the exact model and accessories, look for a dimensioned top-view drawing or a CAD model:
   - the manufacturer's site, spec sheet or manual;
   - an accessory, case or holster maker that publishes drawings;
   - a well-documented community model.

   Simple boxy items (a phone, a power bank, a tin) may only need the user's ruler or calipers: length, width,
   corner radius.

   If one gives the full outline and you trust it, it's good enough to use. Say where it came from.
2. **Overall sizes alone aren't enough.** Length, height and width describe the envelope, not the shape. Use them
   only to check a trace. Retailer listings often disagree by about 1 mm, so prefer the maker's own figures.
3. **Otherwise, ask for photos.** Do this whenever no trustworthy outline turns up, the shape is irregular, or the item
   carries accessories a drawing wouldn't show.
   1. Send the user `references/photo-guide.md` and the PDF. The guide covers:
      - making any firearm safe first;
      - printing at 100% and checking with a ruler;
      - low-shadow light;
      - shooting from 1.5 to 2 m with the telephoto lens;
      - measuring the camera distance.
   2. For each photo:
      ```
      PY scripts/rectify_photo.py photo.jpg work/item1 --measured <their frame measurement, e.g. 190.2x249.4>
      PY scripts/trace_outline.py work/item1 --thickness <mm> --distance <mm, e.g. 1800 for 1.8 m>
      ```
      - iPhone photos are often HEIC: convert to JPEG first (the script says how).
      - Use `--keep 2` (or more) when several items share one photo; the outlines come out as
        `work/item1_outline_1.csv`, `_2.csv` and so on.
   3. **Look at both check images every time.**
      - In `_grid.jpg`, the drawn grid must sit on the printed one.
      - In `_trace.jpg`, the red line must follow the real edge.
      - A shadow makes the outline grow, and glare on a shiny surface makes it shrink. Retry with `--threshold` between 80
        and 140, or ask for a better photo.
   4. Compare the traced size with the user's caliper numbers, or with overall sizes you found. More than about
      1.5 mm off means something is wrong, such as print scale, distance or a shadow, so find it before going on.

   On an earlier insert, these scripts traced a handgun and two magazines to within about 1 mm of an independently corrected
   trace, and a known 120 x 60 mm shape on a skewed photo of the bundled sheet came back to within about 0.5 mm.
4. **Move each outline into pod coordinates.** The traces are in sheet coordinates (origin at the frame's bottom-left
   corner, y up). Rotate and move each one to its place in the layout, in the frame of `assets/lifepod1-outline.csv`
   (0, 0 at the pod center, keypad end at -y). If the side facing up in the pod is the other side from the photo,
   mirror it.
5. **Redraw each outline cleanly** with straight lines and true arcs, then add the clearance. A raw trace prints as
   wavy walls. Keep the trace or source drawing, so you can show the clean outline over it.
6. Say plainly which numbers are estimates, and make those features forgiving.

### 3. Agree on a 2D layout before any 3D

- Draw from above: the boundary, each pocket at true size with its clearance, the walls, any round holes and the
  finger scoops.
- Give the walls between pockets, and from each pocket to the edge, as numbers.
- Let the user move things now. A 2D change takes seconds, and a 3D rebuild doesn't.
- Leave finger room to lift each item out, because an earlier layout was too tight to get a hand around the item:
  a scoop beside the part they grab, about 18 to 21 mm out from the item's edge, or a thumb notch for small items.
  See the handgun section for the version that was tested.

### 4. Build

- Use whatever CAD route is available. Code CAD such as build123d gives a STEP the user can keep editing, and
  shapely plus manifold3d works well for outline-driven pockets.
- Keep every size as a named parameter, so feedback like "a bit more room" is a single number.
- Do the planning in 2D where the walls are vertical, then extrude.
- Make cutters overshoot by at least 1 mm, so no paper-thin film is left behind.
- Follow `references/design-rules.md` for walls, base, ribs and round holes. For a patterned base, use
  `scripts/base_pattern.py` with the wall count of the final print.

### 5. Check every export, then look at it

- Check that it's watertight and a single body, with no wall thinner than 1.2 mm and no overhang steeper than 45
  degrees.
- Section it at several heights, and render it and actually look at the picture. A valid mesh can still be the wrong
  part.
- After any change, compare it with the previous version to prove nothing else moved.

### 6. Fit tests, then the full print

1. **Outline-test frame first.** Save each pocket's cut-out edge (clearance included, pod coordinates) as an
   `x_mm,y_mm` CSV, then:
   ```
   PY scripts/outline_test_frame.py work/frame.stl work/item1_pocket.csv work/item2_pocket.csv ...
   ```
   It makes a floorless frame, 6 mm tall with 1.6 mm walls, about 25 g: a ring around each pocket, a ring along the
   boundary, and bars tying them together. Tell the user to:
   - lay it over the items on a table and look down through it: the gap to each ring is the real clearance;
   - drop it into the pod to check the edge and notch;
   - put the items in through it, in the pod, and try lifting them out, to check finger room.
2. Then export the **bottom 3 mm** as a fit-test plate. The user lays the items on it and tries it in the pod.
   If there are round holes, also send a hole gauge (`PY scripts/hole_gauge.py work/gauge.stl --dia <mm>`) and use the
   hole the user picks.
3. Make changes based only on what the user reports from the real print, and log each result. If a number came from a
   photo of the print, say it's an estimate.
4. Then deliver the full insert: a 3MF with the base and the top as two parts of one object (so each gets its own
   AMS filament in Bambu Studio), separate STLs of each part, STEP if it's a CAD solid, and a preview.
   ```
   PY scripts/two_part_3mf.py work/insert.3mf work/base.stl work/top.stl
   ```
   That 3MF hasn't been checked in Bambu Studio yet, so also give the user the by-hand way from the script's help.
   - Don't send G-code or custom slicer settings. The user slices with stock profiles.
   - List what is still unproven.

## If the items include a handgun

This is where the template came from, so these numbers are the best tested:

- Ask for the exact model and version (for example "G43X MOS" rather than "Glock"), any optic, light or laser, the
  spare magazines (how many, what capacity, extended base plates), and which way the muzzle points.
- Search holster makers and the manufacturer for a top-view drawing; with an optic or light mounted, photos are
  usually needed.
- The gun gets 1.25 mm clearance per side and magazines get 1.0 mm (see `references/design-rules.md`).
- Grip room: a scoop along most of the front strap, reaching about 18 to 21 mm out from the grip's edge, and open space
  behind the grip for the thumb.
- Loose 9 mm cartridges: start from the tested profile in `references/design-rules.md`
  (`--top 10.42 --min 9.5`), tip down, at least about 24 mm deep so the case wedges before the bullet tip reaches the
  floor (an estimate), and print the hole gauge first.
- The photo guide's first step is to unload and check the chamber. Repeat it if they skipped the guide.

## Privacy

- Photos of valuables, IDs or firearms can show serial numbers, account numbers or the room around them. Keep them, and
  the flattened and traced images made from them, out of any public repository or shared design files.
