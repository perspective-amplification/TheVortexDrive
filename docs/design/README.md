# Design notes

Taken from the schematic sheets in `Vortex Drive.eprj2` on 30 November 2026. References are PCB references. Figures are calculated or [simulated](../../sim/README.md) with ideal op-amps; nothing here has been measured.

## Signal path

```mermaid
flowchart LR
    IN[Input buffer U27A] --> SW{JFET order switching}
    SW <--> D[Distortion U37B]
    SW <--> F[Filter U35B, U36]
    SW --> V[Volume VR1] --> B[Buffer U27B] --> OUT[Output]
```

## Filter

### Principle: a function and its inverse

Put a network with transfer function F in the feedback path of an op-amp, from its output to its inverting input, and drive the non-inverting input. The op-amp holds F(output) equal to the input, so the stage computes the inverse, F⁻¹.

![Op-amp with a network in its feedback path](../../assets/Inverse.svg)

Call the wiper of the gain pot Vx. Three stages follow:

1. U35B produces F⁻¹(Vx).
2. U36B, a difference amplifier, produces Vy = F⁻¹(Vx) − Vx.
3. U36A, an inverting summer, produces Vout = −(Vin + Vy).

VR3 places Vx anywhere between Vin and Vout.

| Wiper position | Vx | Result |
|----------------|----|--------|
| Input end | Vin | Vout = −F⁻¹(Vin) |
| Output end | Vout | Vin = −F⁻¹(Vout), so Vout = −F(Vin) |

The two extremes are exact inverses of each other, apart from the polarity inversion. This holds for any F that gives a stable circuit, so the arrangement is a general way to turn one filter into a matching boost and cut.

At the centre of an ideal linear pot, Vout = −Vin satisfies the equations with Vx = 0. The filter then receives no signal, so the response is flat and the frequency control has no effect.

### The network used

R128, VR7 and R129 form two equal resistances R (2.2 k to 102.2 k) from U35B's output to its inverting input. C65 and C66 (33 nF each, 66 nF together) connect their junction to Vref. C64 (4.7 nF) bridges the pair.

With C1 = C64 and C2 = C65 + C66:

    F⁻¹(s) = 1 + B(s)
    B(s)   = sRC2 / (1 + 2sRC1 + s²R²C1C2)

F⁻¹ is a band-pass added to unity, and F is the matching dip.

| Property | Expression | Value |
|----------|------------|-------|
| Centre frequency | 1 / (2πR√(C1·C2)) | about 88 Hz to 4.1 kHz |
| Q of B | ½√(C2/C1) | 1.87 |
| Maximum boost or cut | 1 + C2/(2·C1) | 8.0, or 18.1 dB |

Q and maximum gain do not change with R, so the shape stays the same across the sweep.

R116 to R122 are all 20 k, so U36B has unity difference gain and U36A adds its two inputs equally.

![Boost and cut across the frequency range](../../sim/results/filter-range.png)

The low end of this plot falls short because of C58; see [Open issues](#open-issues).

### Gain control travel

The pot is loaded by R116, which changes its taper slightly but keeps boost and cut symmetrical. At the middle frequency setting, a quarter of the travel from either end gives about 7.7 dB of the 18 dB available, so the control is gentle near flat and quicker towards the ends.

![Gain control travel](../../sim/results/filter-gain.png)

### Changing the shape

- Q is set by the ratio C2/C1. Scaling both capacitors moves the frequency range and leaves Q alone.
- With equal summing resistors, Q and maximum gain are linked.
- To separate them, change R120: the band-pass term is scaled by a = 20 k / R120. Maximum gain becomes 1 + a·C2/(2·C1). Boost and cut stay symmetrical. This variation has not been simulated.

### Compared with the OD-05

Values from the [Aion FX trace](../reference/README.md):

| | OD-05 | Vortex Drive |
|--|-------|--------------|
| C2 | 68 nF | 66 nF (2 × 33 nF) |
| Difference amplifier | 22 k | 20 k |
| Summer | 10 k, with 470 pF across the feedback resistor | 20 k, no capacitor |
| Band-pass coupling into the summer | 100 nF (C8) | Direct |
| Input coupling | 1 uF from an emitter follower | 1 uF (C58) through the JFET switching |

Removing C8 improves the low end. A separate ideal calculation (not part of `sim/`), including each circuit's input capacitor, gives full boost at the lowest setting of about 9 dB for the OD-05 and 15.4 dB for the Vortex Drive.

## Distortion

U37B is a non-inverting soft-clipping stage.

| Property | Parts | Value |
|----------|-------|-------|
| Pass-band gain before clipping | R123, VR2 (250 k), R125 | 2 to about 55 |
| Low-frequency corner | R125, C63 (4.7 k, 47 nF) | about 720 Hz |
| High-frequency corner | R123 + VR2, C62 (100 pF) | about 6 kHz at maximum drive |
| Clipping | D23 and D24 in series, D25 opposite | Asymmetric, adding second harmonics |

In simulation at 740 Hz and maximum drive, a 0.3 V peak input gives about +0.73 V and −1.16 V.

![Distortion stage output](../../sim/results/distortion.png)

## Order switching

Six MMBFJ201 JFETs route the signal. A JFET conducts when its control line is high (the gate diode is reverse biased) and is off when the line is pulled to ground.

| Control line | JFETs | Path |
|--------------|-------|------|
| WA high | U28, U31, U33 | Input, distortion, filter, volume |
| WB high | U29, U34, U32 | Input, filter, distortion, volume |

The toggle U30 grounds one side of a resistor network (R109, R110, R126, R127). C52 to C57 give each control line 14.1 nF, and with 330 k the time constant is about 5 ms, which softens the changeover. This replaces a bulky and awkward-to-route 3PDT switch with an SPDT toggle.

## Input, output and power

- U27A buffers the input. R3 and C51 (33 k, 220 pF) filter high frequencies, with a corner of about 22 kHz.
- VR1 (volume) feeds U27B, a unity-gain buffer, then C27 and R14.
- The pedal runs from a single 9 V supply. R105 and R106 (33 k) with C48 (10 uF) make the half-supply point, buffered by U35A.
- U26 is a five-pin header: 1 effect input, 2 and 4 ground, 3 LED return, 5 effect output.

## Secret Freq

Fulltone has not made the Secret Freq easy to study. The working interpretation behind this design is a soft-clipping distortion followed by a band boost with variable frequency and level. That is **unverified** and still to be checked against the designer's schematics. Published accounts differ on where its variable filter sits.

The Vortex Drive offers cut as well as boost, and either order.

## Design history

- The first filter used a simpler swept band-pass based on Merlin Blencowe's parametric middle control, after a mistake in the SPICE simulation of the OD-05 circuit. Its range was narrower and its gain varied with frequency.
- The current design returns to the OD-05 topology, which is much better.
- A split supply made with an ICL7660 was tried for extra headroom. It produced a whistle, and the design went back to a single 9 V supply.
- A 3PDT order switch gave way to JFET switching.

## Open issues

- **Input impedance and C58:** at full boost on resonance the filter input falls to about 1 k. C58 (1 uF) is in series with it, so full boost at the lowest setting is about 15.4 dB at 111 Hz. With 10 uF the simulation gives 18.0 dB at 91 Hz. At the centre of the gain control C58 also costs about 7 dB at 20 Hz and 0.9 dB at 82 Hz.

  ![Effect of C58](../../sim/results/filter-c58.png)

- **JFET series resistance:** one JFET is always in series with the filter input. With an assumed 700 ohm to 1.5 k of on-resistance, peak boost at the middle setting falls from 18 dB to between 14.2 and 11.2 dB. The JFET may also add distortion. U37A is an unused follower (its input is tied to Vref); using it to buffer the filter input would remove this effect.

  ![Effect of series resistance](../../sim/results/filter-source.png)

- **Headroom:** with the distortion first, its output (up to about 1.9 V peak to peak in simulation) can be boosted by up to 18 dB. On a 9 V supply the filter is likely to clip at high boost settings. The simulation does not model supply rails.

## Known differences

- The White Cottage article describes the earlier filter, and component references there may not match this design.
- No full documentation schematic exists yet.

## To confirm

- Schematic sheets against the PCB: these notes follow the schematic.
- JFET switching: the gates have no resistor to their sources, so turn-on relies on leakage and capacitance.
- Which toggle position selects which order.
- Direction of the frequency control.
- Reverse polarity protection: none was identified on the schematic.
- Control names against `Legend.dxf`.
