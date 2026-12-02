# Simulation

SPICE simulation generated directly from the schematic sheets in `Vortex Drive.eprj2`.

| File | Purpose |
|------|---------|
| `eda2spice.py` | Extracts parts, values and nets from the project (read-only) |
| `run_sim.py` | Builds the netlists, runs ngspice and plots the results |
| `filter.cir` | Example generated netlist: filter, 10 k frequency setting, full boost |
| `distortion.cir` | Example generated netlist: distortion, 0.3 V input, maximum drive |
| `results/` | Plots |

## Running

Needs Python 3, NumPy, Matplotlib and `ngspice` on the path.

    python3 run_sim.py

`python3 eda2spice.py "../hardware/Vortex Drive.eprj2"` lists the extracted netlist.

## Assumptions and limits

- Op-amps are ideal: no supply rails, bandwidth limit, noise or output loading.
- Diodes use a generic 1N4148 model.
- Vref is treated as signal ground.
- JFET switches are not modelled; their effect is represented by a series resistor.
- Frequency pot settings are given as resistance, so no taper law is assumed.
- Blank capacitor values in the library are read from the part number.
- Only the filter and distortion sheets are simulated, one at a time.
