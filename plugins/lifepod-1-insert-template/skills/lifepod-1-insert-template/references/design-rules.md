# Design rules from the LifePod 1.0 inserts this template came from

What has and hasn't been proven by a print is marked.

These came from a handgun insert (a pistol, two magazines and loose rounds). They carry over to other items: use the
handgun figure for complex shapes and the magazine figure for simple, boxy ones.

- **Pocket clearance:** 1.25 mm per side around a complex outline traced from a photo (the handgun), and
  1.0 mm per side around a simple one (the magazines). *Printed as a 3 mm test plate: "mostly good".*
  - Soft or flexible items (pouches, cables, cloth) can take less or even a slight squeeze; hard items that must drop
    in and lift out easily want the full figure.
- **Finger and thumb room:** leave a scoop beside the part you grab, reaching about 18 to 21 mm out from the item's
  edge. On the handgun that meant a scoop along most of the front strap of the grip, plus open space behind the grip
  for the thumb. *Learned from a test: the first layout was too tight to get a hand around the grip.*
- **Walls:** at least 3 mm. Where a wall between a pocket and the outer edge would come
  out thinner, open it into a gap with rounded ends instead of leaving a fragile sliver.
  Add a 0.85 mm lead-in chamfer on pocket rims.
- **Base:** a solid floor about 2 to 2.5 mm thick that ties all the walls together.
  - It can be a different filament from the top. See "Printing on a stock Bambu P1S with AMS" below.
  - Keep a solid strip about 11 mm wide along the keypad edge for stiffness.
  - **Pattern options** (cut straight through the open floor only, never under raised parts, round holes or the
    keypad strip). Open area at 2 / 3 / 4 walls:
    - **hex:** 15 mm cells, 74 / 65 / 56% open. Our latest insert uses this one.
    - **fish scale:** 7 mm radius, 64 / 51 / 40% open.
    - **diamond:** 9 mm cells, 51 / 35 / 22% open, the stiffest.
    - **solid:** no pattern, the simplest and strongest.
  - **Sizing ribs for the P1S's 0.4 mm nozzle:** a rib is filled by the walls coming from both of its sides, so make
    it **2 x walls x 0.4 mm**. That's 1.6 mm with 2 walls, 2.4 mm with 3, and 3.2 mm with 4. Use the same width for
    the solid band along edges. If you change a cell size or rib, keep the rib on one of those widths, and keep
    openings at least about 2.2 mm across. These widths are an estimate for Bambu Studio's stock 0.4 profiles: check
    the preview for thin gap-fill lines in the ribs and adjust by 0.05 mm if you see them.
- **Round holes, friction fit (for anything that stands in a hole: cartridges, batteries, pens, bits, vials):**
  - **Use a tapered hole, not a straight one.** It narrows by **0.07 mm of diameter per mm of depth** from a top a
    little wider than the item to a narrowest point a little smaller, then runs straight to the floor. The item drops
    in easily and wedges partway down; pushing harder makes it tighter, so it holds when the case is flipped.
  - **The tested profile:** 10.42 mm at the top, 10.0 mm at 6 mm deep, 9.5 mm at 13.1 mm deep, then straight. It was
    the best of five tapers on a printed PETG gauge for a round item about 9.9 mm across. A plain straight 10.0 mm hole
    was a good drop-in but a little loose, and a straight 9.7 mm hole was too tight.
  - **For another size,** start from the item's measured diameter D: top **D + 0.5 mm**, narrowest **D - 0.45 mm**, the
    same taper. *Estimate: only the size above has been printed.*
  - Make the hole deep enough that the item wedges well before its end touches the floor; for a pointed item, measure
    from where it is widest.
  - Keep at least 2 mm between holes.
  - **Always print the hole gauge first** (`scripts/hole_gauge.py`). It's a small block with the suggested taper and
    the same taper 0.1 mm smaller and 0.1 mm larger, numbered by notches, about 20 to 25 g. Add `--straight` holes to
    compare. The user pushes the item into each and reports which holds best upside down; use that one in the insert.
    ```
    python3 scripts/hole_gauge.py work/gauge.stl --dia <item diameter>
    python3 scripts/hole_gauge.py work/gauge.stl --top 10.42 --min 9.5     # the tested profile
    ```
- **Material:**
  - **PETG is the suggestion** for the insert. It's tough, takes some flex, and holds its shape in a hot car.
  - **PLA is fine for fit tests**, such as the 3 mm plate or a round-hole gauge, because it's quick and cheap. It
    won't survive long term: it softens around 55 to 60 C, so it can sag in a car in the sun, and it's brittle where
    a round or a gun is pushed in.
  - **A TPU base is optional.** It adds grip on the pod floor. Only stiff, AMS-rated TPU (such as Bambu's "TPU for
    AMS") can feed from the AMS; ordinary soft TPU jams there. Check Bambu's filament guide before buying. A TPU base
    hasn't been tried on a P1S.
- **Printability:** a flat face on the bed, no overhang steeper than 45 degrees, and no
  walls thinner than 1.2 mm anywhere.

## Printing on a stock Bambu P1S with AMS

- **Don't assume any other custom slicer settings.** Plan for Bambu Studio's stock system profiles: the P1S, its stock
  0.4 mm nozzle, and the stock profile for each filament loaded. Don't hand over G-code or ask for tuning. If a
  feature only works with a custom setting, change the design instead.
- **Wall count (the one slicer setting to change):** test prints such as the outline frame and the 3 mm plate can
  stay at Bambu Studio's default of 2 walls. For the final insert, use **3 or 4 walls**, because two 0.4 mm lines
  are thin for an insert that gets handled every day. Size the base ribs for the wall count you'll print with.
- **Base and top in different filaments:** deliver a 3MF where the base and the top are **two parts of one object**,
  touching at the base height. In Bambu Studio, each part then gets its own AMS slot. If the slicer asks whether to
  load the file as one object with multiple parts, the answer is yes.
  - Also send the two parts as separate STLs, in case they want to set them up by hand: drag both into Bambu Studio
    together, answer Yes to loading them as one object with multiple parts, then give each part its filament.
  - This hasn't been checked in Bambu Studio yet, so tell the user it's the first thing to confirm.
  - There's only one filament change, at the top of the base, so purge waste stays small. The AMS swaps on its own,
    so nobody has to be there.
- **Filament pairs:** two colors of PETG bond best. PLA and PETG don't stick to each other well, so don't mix them in
  one insert.
- **The fit numbers came from a different printer** with a 0.6 mm nozzle. Print the 3 mm fit-test plate and, for
  round holes, a small hole gauge on the P1S before the full insert.

## Why these numbers

- **The clearance assumes a photo trace.** A photo trace is good to about half a millimeter,
  so 1.25 mm per side covers trace error plus easy drop-in. Simpler shapes (the magazines) trace more cleanly, so they
  get 1.0 mm. An outline from a manufacturer's drawing or CAD model is more exact, but keep the same clearance for an
  easy drop-in.
