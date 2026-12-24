# LifePod 1.0 insert template (Claude skill)

A [Claude Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for designing a
3D-printed insert for a **Vaultek LifePod 1.0**. It includes:

- the boundary, fit-tested in a real pod, with the keypad-end notch and reliefs;
- a printable grid sheet and scripts that trace your items from phone photos at true size;
- design rules learned from real prints.

## Install

- **Claude Code:** copy this folder to `~/.claude/skills/lifepod-1-insert-template/`, or to `.claude/skills/` in a
  project.
- **Claude.ai:** zip this folder and upload it under Settings > Capabilities > Skills.

Then ask something like *"Help me design a LifePod 1.0 insert for a flashlight, a multitool and a small first-aid
kit,"* or *"for my Glock 43X with two spare mags."*

## Without Claude

Everything is plain files:

- `assets/`: the boundary as STEP, STL, DXF, SVG and CSV, plus the print-at-100% PDF;
- `references/photo-guide.md`: how to take the photos;
- `references/design-rules.md`: the numbers.

The scripts need Python 3 (macOS's built-in `python3` works). They install nothing system-wide: their libraries go in a
`.venv` folder inside the skill folder.

```bash
cd ~/.claude/skills/lifepod-1-insert-template && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Claude does this on first use. Add `requirements-cad.txt` only to rebuild the template at another height.

## License and credit

CC BY-NC-SA 4.0. The boundary is adapted from
[Vaultek Lifepod Blank Insert](https://makerworld.com/en/models/409992-vaultek-lifepod-blank-insert) by Mike on
MakerWorld (also CC BY-NC-SA 4.0). See [LICENSE.md](LICENSE.md) for what changed. Not affiliated with Vaultek.
