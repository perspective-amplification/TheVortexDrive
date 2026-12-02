# Agent guide

The Vortex Drive is one pedal in a range of open-hardware guitar pedals from Perspective Amplification. This repository holds the design and content for this pedal only; overall web content belongs to a separate project.

Conventions shared by all the pedal repositories are in the [hardware repository standard](https://github.com/perspective-amplification/standards/blob/main/hardware-repo-standard.md). The rules below are the essential ones and apply even if that document cannot be read.

## Layout

- `hardware/Vortex Drive.eprj2` - EasyEDA Pro project. Schematic sheets: Input Output, Filter, Distortion, Switching.
- `mechanical/Legend.dxf` - enclosure legend
- `docs/circuits/` - documentation schematic sources
- `docs/design/` - design notes in Markdown
- `docs/reference/` - index of third-party documents
- `sim/` - netlist extraction and simulation; rerun `run_sim.py` after changing the project
- `assets/` - exported images (SVG, PNG)

## Rules

- Treat `*.eprj2`, `*.schematic` and `*.dxf` as design sources. Do not edit them unless explicitly asked; `.eprj2` files are SQLite databases, so open them read-only.
- Do not hand-edit exported schematic SVGs. Change the source in `docs/circuits/` and re-export to `assets/` under the same base name.
- Do not edit `sim/*.cir`; `run_sim.py` generates them.
- Do not invent component values, measurements or behaviour. Check the design files, and say when something is unverified.
- The current design uses the OD-05 filter topology and JFET switching. Earlier versions are history only.
- In the filter analysis, F is the feedback network and U35B realises its inverse. Keep that convention.
- Claims about the Secret Freq circuit are unverified. Do not present them as fact.
- Quote PCB references. Record mismatches with documentation schematics under "Known differences" in `docs/design/README.md`.
- Do not commit third-party datasheets, manuals or build documents. Keep them ignored and list them in `docs/reference/README.md`.
- Use relative links.
- Write in British English.
- The licence is CERN-OHL-S v2. Keep `LICENSE` unmodified and preserve copyright notices. Check the licence of any third-party material before adding it.
- Commit or push only when asked.
