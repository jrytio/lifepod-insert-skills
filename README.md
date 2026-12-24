# LifePod 1.0 insert skill for Claude Code

Design a custom 3D-printed insert for a **Vaultek LifePod 1.0** around whatever you carry: a handgun and spare mags, a flashlight and a knife, a first-aid kit, electronics or valuables. The skill starts
from a pod boundary already fit-tested in a real LifePod, gets each item at true size, and walks to a printable insert
for a stock **Bambu Lab P1S with AMS**.

![The process in six steps](docs/overview-process.png)

## Install

In Claude Code:

```
/plugin marketplace add jrytio/lifepod-insert-skills
/plugin install lifepod-1-insert-template@lifepod-insert-skills
```

**Get updates automatically:** third-party marketplaces don't auto-update by default. Turn it on once: run `/plugin`,
open the **Marketplaces** tab, select `lifepod-insert-skills`, and turn on auto-update. Claude Code then checks a few
minutes into each session, and the new version loads the next time you start Claude Code (or after `/reload-plugins`).
Without it, update by hand with `/plugin` > **Installed** > `lifepod-1-insert-template` > **Update now**, or
`claude plugin update lifepod-1-insert-template@lifepod-insert-skills`. What changed is in [CHANGELOG.md](CHANGELOG.md).

Then start a new session and ask, for example: *"Help me design a LifePod 1.0 insert for a flashlight, a multitool and a
small first-aid kit,"* or *"for my Glock 43X with two spare mags."*

The scripts need Python 3 (the one built into macOS works). Nothing is installed system-wide: on first use Claude makes
a `.venv` folder inside the skill's own folder and installs the libraries there. The scripts never use the network.

## The process

1. **Ask first.** Every item and what's attached to it, what's a must-have, small round things to stand in holes,
   which way things sit, and the filament.
2. **Get true-size outlines.** Claude looks for a trusted top-view drawing or CAD model first. If there isn't one, you
   print the grid sheet, photograph each item from above, and the scripts flatten and trace the photos.
3. **Agree on a 2D layout.** Pockets at true size plus clearance, walls as numbers, finger scoops. Changes here cost
   seconds.
4. **Build and check.** Every size is a named setting. The model is checked for one watertight body and no wall under
   1.2 mm, and Claude looks at a render.
5. **Fit tests.** A floorless outline frame you lay over your items and drop in the pod, then the bottom 3 mm as a plate.
   Two walls is fine for these.
6. **Final print.** One 3MF with the base and top as two parts, so each takes its own AMS filament. PETG, 3 or 4 walls,
   stock profiles otherwise.

## Key numbers

These came from a handgun insert, the best-tested case. They carry over to other items.

| Number | What it is | Status |
|---|---|---|
| **1.25 mm** | clearance per side around a complex traced shape (1.0 mm for simple, boxy ones) | printed as a test plate: "mostly good" |
| **3 mm** | minimum wall; anything thinner becomes a rounded gap | |
| **0.07 mm per mm** | taper of a friction-fit hole for any round item (tested: 10.42 mm at the top to 9.5 mm) | tested size proven on another printer; others are an estimate, so print the hole gauge |
| **26.1 mm** | tallest insert printed so far | room under the lid above this not measured |
| **2 to 2.5 mm** | solid base floor, with an 11 mm solid strip at the keypad edge | |
| **2 × walls × 0.4 mm** | base rib width on a 0.4 nozzle: 1.6, 2.4 or 3.2 mm | estimate for stock Bambu profiles |
| **2, then 3 or 4** | walls for test prints, then for the final insert | |
| **PETG** | for the insert; PLA only for fit tests (it softens in a hot car) | PLA and PETG don't bond to each other |

## Base pattern options

![Hex, fish scale, diamond and solid base patterns](docs/overview-patterns.png)

## What's included

- **Assets:** the space the insert can use (STEP and STL), the boundary in 2D (DXF, SVG, CSV), a print-at-100% PDF with
  the photo grid sheet and a true-size outline, and reference drawings.
- **Scripts:** flatten a grid-sheet photo, trace items to true-size outlines, build the outline-test frame, print a
  friction-fit hole gauge, cut the base pattern, join base and top into one AMS 3MF, and rebuild the template at another height.
- **References:** the photo guide and the design rules, with each number marked proven or estimate.
- **[OVERVIEW.html](plugins/lifepod-1-insert-template/skills/lifepod-1-insert-template/OVERVIEW.html):** this page as a one-page visual. Download it and open it in a browser.

All of it is in [`plugins/lifepod-1-insert-template/skills/lifepod-1-insert-template`](plugins/lifepod-1-insert-template/skills/lifepod-1-insert-template/). Everything is plain files, so it's usable without Claude too.

## Safety and privacy

Make any firearm safe before photographing it. Photos of valuables, IDs or firearms can show serial numbers: keep them
out of public repositories and shared design files.

## License and credit

[CC BY-NC-SA 4.0](LICENSE.md). The pod boundary is adapted from
[Vaultek Lifepod Blank Insert](https://makerworld.com/en/models/409992-vaultek-lifepod-blank-insert) by Mike on
MakerWorld, then corrected over three rounds of test prints. Credit both, don't sell it, and share what you make from it
under the same license. Not affiliated with or endorsed by Vaultek.
