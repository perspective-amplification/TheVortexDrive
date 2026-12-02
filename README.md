# Vortex Drive

An open-hardware guitar pedal from Perspective Amplification: a soft-clipping distortion and a swept boost/cut filter, in either order. The filter is based on the one in the Pearl OD-05. The idea of pairing it with this style of distortion was inspired by the Fulltone Secret Freq.

The filter is the heart of the design. One op-amp network and its inverse give matching boost and cut, a flat response at the centre of the gain control, and a constant shape as it sweeps. See [how it works](docs/design/README.md#filter).

> **Status: work in progress.** The full documentation schematics are still to be drawn.
>
> **Open design issue:** the filter's low input impedance reduces boost. See [Open issues](docs/design/README.md#open-issues).

## Controls

Names describe function and may not match the enclosure legend.

| Control | PCB ref | Function |
|---------|---------|----------|
| Drive | VR2 | Gain of the distortion stage |
| Filter frequency | VR7 (dual) | Sweeps the filter from about 100 Hz to 4 kHz |
| Filter gain | VR3 | Boost to cut, flat at the centre |
| Volume | VR1 | Output level |
| Order | U30 (toggle) | Distortion into filter, or filter into distortion |

## Repository layout

| Path | Contents |
|------|----------|
| `hardware/` | EasyEDA Pro project (`Vortex Drive.eprj2`: schematic and PCB) |
| `mechanical/` | `Legend.dxf`, the enclosure legend artwork |
| `docs/circuits/` | Source files for the documentation schematics |
| `docs/design/` | [Design notes](docs/design/README.md) |
| `docs/reference/` | [Third-party reference documents](docs/reference/README.md) (not included) |
| `sim/` | [SPICE simulation](sim/README.md) and results |
| `assets/` | Exported schematics, plots and photos |

## Trademarks

Pearl and Fulltone are trademarks of their owners. This project is not affiliated with or endorsed by either.

## Licence

Copyright (c) 2026 Oliver Gardiner.

This source describes Open Hardware and is licensed under the CERN-OHL-S v2. You may redistribute and modify it under the terms of the [CERN Open Hardware Licence Version 2 - Strongly Reciprocal](LICENSE).

This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-S v2 for applicable conditions.

Source location: https://github.com/olivergardiner/TheVortexDrive
